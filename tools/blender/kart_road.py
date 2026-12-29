"""What the four worlds of the kart race share (kart_town.py, kart_room.py, kart_dino.py, kart_space.py): the road, the barriers, the land beside it, the cutting
into pieces and the saving. Importing it builds nothing. Everything is painted with vertex colours (functions of stadium_snow.py: C, paint, raw, mix, move ...).

    track = Track("town")                     reads assets/models/kart/track_town.json
    world = World(track, pieces=8, floors=4)
    road(world, colour, marks=[...]); cloth_barrier(world, ...) or block_barrier(world, ...); land(world, height, colour, bounds)
    world.add(parts)                          things beside the road; the piece is found by their place
    world.save({"sky": {...}, ...})           assets/models/kart/world_town.glb and .json

Places are written as in Godot (x, y up, z). Along the lap: s = metres (samples) from the start line, u = metres to the right of the middle of the road.
Shortcuts: track.cut (or None) is a second road, a Lane with own metres 0..n; road(), the barriers and land() build it by themselves with its mouths, places near it are
found by gap() and near() like all others. Bridges: track.lift(from, to) and track.cut.lift(from, to) say that the land goes on below the road there (the ones of
kart_shape.gd are known); then the script builds what carries it: skirt(), pillars, a roof, the back of a dinosaur. track.jump = (from, to): no road there.
Second roads (KartShape.WAYS): track.ways, lanes like the shortcut; track.sides = all of them. They get their own surface, barriers and set pieces from kart_ways.py
(World.save() calls it); scenery that would stand on them is left out by World.add() and printed as "dropped".
Every piece exists twice: Part0.. (near, casts shadows) and Low0.. (the same from far away, simpler: see World.add), Ground0.. (road and land, no shadows), Glow (everything that shines by itself, material "glow"), Far (horizon, no light, material "glowfar");
moving things keep their own node (world.moving): Spin*, Bob*, Sway*, Drive*, Cloth*, Sea, Lava. What they do: scripts/world/kart/kart_world.gd."""
import json
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils.geometry import delaunay_2d_cdt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapes import OUT, _object, blob, join, linear, reset, sheet, tube  # noqa: E402,F401
from slide_kit import M, box, log, put, turned  # noqa: E402,F401
from stadium_snow import C, TAU, again, cap_line, count, group, look, lump, mix, move, outward, paint, raw, smooth, turn_at, upward  # noqa: E402,F401

FOLDER = os.path.join(OUT, "kart")
EDGE = 0.30                     # the land begins this far outside of the road, hidden below the barrier
FREE = 6.0                      # nothing hangs lower than this over the road


def rgb(c):
    """Any colour ("#rrggbb" or linear) as linear numbers."""
    return np.array(linear(c) if isinstance(c, str) else c, float)


class Lane:
    """A road as a row of samples (x, y, z, way x, way z, half, bend), one every metre. n = its length in samples."""
    closed = True

    def _set(self, samples):
        self.all = np.array(samples, float)
        self.n = len(self.all) if self.closed else len(self.all) - 1
        self.xz = self.all[:, [0, 2]]
        self.y = self.all[:, 1]
        self.half_ = self.all[:, 5]
        self.lifted = []

    def _mix(self, s):
        if self.closed:
            s = s % self.n
        else:
            s = min(max(s, 0.0), self.n - 1e-6)
        i = int(s)
        t = s - i
        return self.all[i % len(self.all)] * (1 - t) + self.all[(i + 1) % len(self.all)] * t

    def at(self, s, u=0.0, up=0.0):
        """The point u metres right of the middle, up metres over the road (without ramps)."""
        p = self._mix(s)
        return p[0] - p[4] * u, p[1] + up, p[2] + p[3] * u

    def way(self, s):
        """The direction of driving (x, z)."""
        p = self._mix(s)
        k = math.hypot(p[3], p[4])
        return p[3] / k, p[4] / k

    def yaw(self, s, side=0):
        """rotation.y of something that looks along the road (side 0) or, standing on the right (1) or on the left (-1), looks at it."""
        x, z = self.way(s)
        return math.atan2(x, z) + (0 if side == 0 else side * math.pi / 2)

    def half(self, s):
        return self._mix(s)[5]

    def bend(self, s):
        return self._mix(s)[6]

    def rise(self, s):
        """How much a ramp adds to the height of the road."""
        for r in self.ramps:
            t = 1 - (((r - s) % self.n) if self.closed else (r - s if r >= s else 1e9)) / self.ramp[0]
            if t >= 0:
                return self.ramp[1] * t ** 1.6
        return 0.0

    def beside(self, s, side, out):
        """(x, z) of a place "out" metres outside of the edge of the road, on the right (1) or on the left (-1). Its true gap() can be smaller: ask."""
        x, _, z = self.at(s, side * (self.half(s) + out))
        return x, z

    def _low(self):
        """Which samples lie on the land."""
        keep = np.ones(len(self.all), bool)
        for a, b in self.lifted:
            keep[int(a):int(b) + 1] = False
        return keep


class Cut(Lane):
    """The shortcut: metres from the place where it is still the main road (0..split_) over its own way (split_..join_) to where it is the main road again."""
    closed = False

    def __init__(self, data, main):
        self._set([q[:5] + [data["half"], q[5]] for q in data["samples"]])
        self.main, self.side = main, data["side"]
        self.on_ = np.array([q[6] for q in data["samples"]], float)
        self.start, self.end, self.split, self.join = data["from"], data["to"], data["split"], data["join"]      # samples of the main road
        self.split_, self.join_ = (float(np.interp(q, self.on_, range(len(self.on_)))) for q in (self.split, self.join))  # its own metres
        self.ramps, self.ramp = data["ramps"], main.ramp
        self.kind = data.get("kind", "")
        self.tips = (self.split_, self.join_)   # its inner wall stands between these two metres, see _part()
        self.bare = []                  # places without the walls of the world [(from, to)], in its own metres

    def _part(self, room=1.35):
        """The walls of a second road begin where there is room for both of them."""
        a = self.main.all
        free = np.array([(np.hypot(a[:, 0] - x, a[:, 2] - z) - a[:, 5]).min() for x, z in self.xz]) - self.half_
        apart = np.flatnonzero(free > room)
        self.tips = (float(apart[0]), float(apart[-1]))

    def on(self, s):
        """The place of the main road that belongs to it."""
        return float(np.interp(s, range(len(self.on_)), self.on_))

    def sink(self, s):
        """Where the two roads are one, the shortcut lies a finger below the other."""
        return -0.035 * (1 - smooth(self.split_ - 1, self.split_ + 4, s) * (1 - smooth(self.join_ - 4, self.join_ + 1, s)))

    def lift(self, a, b):
        self.lifted.append((a, b))
        self.main._collect()


class Track(Lane):
    """The shape of a lap. n = its length in samples (about metres)."""

    def __init__(self, which):
        self.id = which
        with open(os.path.join(FOLDER, "track_%s.json" % which)) as f:
            self.data = json.load(f)
        self._set(self.data["samples"])
        self.ramps = self.data["ramps"]
        self.ramp = self.data["ramp"]
        self.lifted = [tuple(q) for q in self.data.get("lifted", [])]
        self.jump = tuple(self.data["jump"]) if "jump" in self.data else None
        self.cut = Cut(self.data["cut"], self) if "cut" in self.data else None
        self.ways = [Cut(q, self) for q in self.data.get("ways", [])]
        for q in self.ways:
            q._part()
        self.sides = ([self.cut] if self.cut else []) + self.ways
        import kart_ways
        kart_ways.prepare(self)
        self._collect()

    def on(self, s):
        return s

    def sink(self, s):
        return 0.0

    def lift(self, a, b):
        """The road is a bridge from a to b: the land does not know it."""
        self.lifted.append((a, b))
        self._collect()

    def _collect(self):
        """All samples that lie on the land, of all roads."""
        lanes = [self] + self.sides
        keep = [q._low() for q in lanes]
        if self.jump:
            keep[0][self.jump[0]:self.jump[1] + 1] = False
        self.sum_ = np.vstack([q.all[k] for q, k in zip(lanes, keep)])
        self.sum_on = np.concatenate([(np.arange(len(q.all)) if q is self else np.round(q.on_).astype(int) % self.n)[k] for q, k in zip(lanes, keep)])
        self.high_ = np.vstack([q.all[~k] for q, k in zip(lanes, keep)])

    def opened(self, s, side):
        """Is there no wall on this side, because a side road begins or ends here?"""
        return any(side == c.side and (c.start <= s % self.n <= c.split or c.join <= s % self.n <= c.end) for c in self.sides)

    def on_way(self, points):
        """Which of the points (x, y, z) stand on a second road or hang too low over it (not the ones over the main road)."""
        p = np.asarray(points, float).reshape(-1, 3)
        bad = np.zeros(len(p), bool)
        for c in self.ways:
            a = c.all
            near = np.flatnonzero((p[:, 0] > a[:, 0].min() - 7) & (p[:, 0] < a[:, 0].max() + 7) & (p[:, 2] > a[:, 2].min() - 7) & (p[:, 2] < a[:, 2].max() + 7))
            if len(near):
                d = np.hypot(p[near, None, 0] - a[None, :, 0], p[near, None, 2] - a[None, :, 2])
                k = d.argmin(1)
                bad[near] |= (d.min(1) < a[0, 5] + 0.85) & (p[near, 1] > a[k, 1] - 0.4) & (p[near, 1] < a[k, 1] + FREE + 2.5)
        some = np.flatnonzero(bad)
        for i in range(0, len(some), 500):
            q, a = some[i:i + 500], self.all
            bad[q] = (np.hypot(p[q, None, 0] - a[None, :, 0], p[q, None, 2] - a[None, :, 2]) - a[None, :, 5]).min(1) > 0.9
        return bad

    def empty(self, s):
        return bool(self.jump and self.jump[0] < s % self.n < self.jump[1])

    def gap(self, x, z):
        """How far a point is from the edge of the nearest road (below zero: on it). Bridges do not count."""
        a = self.sum_
        return float((np.hypot(a[:, 0] - x, a[:, 2] - z) - a[:, 5]).min())

    def gaps(self, points):
        """The same for many points [(x, z)]: gaps, nearest samples, heights of the land there (softly between all the roads around)."""
        points = np.asarray(points, float).reshape(-1, 2)
        a = self.sum_
        gap, near, level = np.empty(len(points)), np.empty(len(points), int), np.empty(len(points))
        for k in range(0, len(points), 400):
            p = points[k:k + 400]
            d = np.hypot(p[:, None, 0] - a[None, :, 0], p[:, None, 1] - a[None, :, 2]) - a[None, :, 5]
            near[k:k + 400] = self.sum_on[d.argmin(1)]
            gap[k:k + 400] = d.min(1)
            w = 1 / np.maximum(d, 0.2) ** 4
            level[k:k + 400] = (w * a[None, :, 1]).sum(1) / w.sum(1)
        return gap, near, level

    def near(self, x, z):
        """The nearest place of the road: s, side (1 right, -1 left)."""
        a = self.sum_
        i = int((np.hypot(a[:, 0] - x, a[:, 2] - z) - a[:, 5]).argmin())
        p = a[i]
        return int(self.sum_on[i]), 1 if (x - p[0]) * -p[4] + (z - p[2]) * p[3] > 0 else -1

    def level(self, x, z):
        return float(self.gaps([(x, z)])[2][0])


class World:
    def __init__(self, track, pieces=8, floors=4, gloss="paint"):
        self.track, self.pieces, self.floors, self.gloss = track, pieces, floors, gloss
        self.parts = [[] for _ in range(pieces)]
        self.low = [[] for _ in range(pieces)]
        self.glow, self.far, self.own = [], [], []
        self.flat = [[], [], [], 0]          # vertices, faces, colours of the ground, how many vertices
        self.tally = {}
        self.bars = []                       # xylophones: [which side road (1 = the shortcut), from, to (metres on it), how many bars], the game plays them
        self.gone = []                       # boxes round the stands that were left out: nobody sits there
        self.free = False                    # True: what comes now belongs on the second roads

    def dropped(self, name, points):
        """Would it stand on a second road? Then it is left out, unless it is something long that follows the road."""
        if self.free or not self.track.ways or name in ("barrier", "skirt", "ramp", "allowed") or not len(points):
            return False
        bad = self.track.on_way(points)
        if not bad.any():
            return False
        if name == "stand":
            self.gone.append((points.min(0) - 1.0, points.max(0) + 1.5))
        size, i = float(np.ptp(points, axis=0).max()), int(np.argmax(bad))
        print("model   %s: %s at (%.0f, %.0f, %.0f), %.0f m big" % ("dropped" if size < 45 else "ERROR? on a second road", name, *points[i], size))
        return size < 45

    def piece(self, s):
        return int((s % self.track.n) * self.pieces / self.track.n) % self.pieces

    def add(self, parts, s=None, name=None, fine=(), coarse=None):
        """Things beside the road. s: the piece they belong to; without it the nearest road counts, for every part alone. From far away (about 100 m) only the simple
        version of a piece is drawn: fine = names of parts (the first word before a dot) that are left out there, or True for all of them;
        coarse = a list of simple parts that stand there instead of all these."""
        parts = parts if isinstance(parts, list) else [parts]
        if parts and self.dropped(name or parts[0].name.split(".")[0], np.array([(v.co.x, v.co.z, -v.co.y) for p in parts for v in p.data.vertices])):
            for p in parts + (coarse or []):
                bpy.data.objects.remove(p)
            return
        for p in coarse or []:
            where = s if s is not None else self.track.near(p.data.vertices[0].co.x, -p.data.vertices[0].co.y)[0]
            self.low[self.piece(where)].append(p)
        for p in parts:
            key = name or p.name.split(".")[0]
            self.tally[key] = self.tally.get(key, 0) + count([p])
            if p.data.materials[0].name.startswith("glow"):
                self.glow.append(p)
                continue
            where = s
            if where is None:
                v = p.data.vertices[0].co
                where = self.track.near(v.x, -v.y)[0]
            self.parts[self.piece(where)].append(p)
            if coarse is None and fine is not True and p.name.split(".")[0] not in fine:
                twin = bpy.data.objects.new(p.name, p.data.copy())
                bpy.context.collection.objects.link(twin)
                self.low[self.piece(where)].append(twin)

    def horizon(self, parts):
        """Far things in their own colours, without light: raw(..., kind="glowfar")."""
        self.far += parts if isinstance(parts, list) else [parts]

    def moving(self, name, parts, at):
        """An own node with its origin at (x, y, z): see kart_world.gd for the names. Every one is a draw call. Build the parts at their real place;
        for the ones that turn (Sway, Drive) build them around the origin and use placed()."""
        node = group(name, parts, at)
        self.own.append(node)
        return node

    def placed(self, name, parts, at=(0, 0, 0), turn=0.0):
        node = group(name, parts)
        node.location = (at[0], -at[2], at[1])
        node.rotation_euler = (0, 0, turn)
        self.own.append(node)
        return node

    def floor(self, verts, faces, colors):
        """Flat ground (Godot axes), looking up, without shadows."""
        base = self.flat[3]
        self.flat[0].append(np.asarray(verts, float).reshape(-1, 3))
        self.flat[1] += [tuple(base + i for i in f) for f in faces]
        self.flat[2].append(np.array([rgb(c) for c in colors]).reshape(-1, 3))
        self.flat[3] += len(verts)

    def _grounds(self):
        verts, colors = np.vstack(self.flat[0]), np.vstack(self.flat[2])
        tris = []
        for f in self.flat[1]:
            tris += [(f[0], f[i], f[i + 1]) for i in range(1, len(f) - 1)]
        tris = np.array(tris)
        a, b, c = (verts[tris[:, i]] for i in range(3))
        cross = np.cross(b - a, c - a)
        wrong = (cross[:, 1] < -1e-9)
        tris[wrong] = tris[wrong][:, ::-1]
        cross[wrong] *= -1
        normals = np.zeros_like(verts)
        for i in range(3):
            np.add.at(normals, tris[:, i], cross)
        normals /= np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-9)
        near = self.track.gaps(((a + b + c) / 3)[:, [0, 2]])[1]
        for k in range(self.floors):
            mine = tris[(near * self.floors // self.track.n) == k]
            if not len(mine):
                continue
            used, back = np.unique(mine, return_inverse=True)
            part = raw(verts[used], [tuple(int(i) for i in t) for t in back.reshape(-1, 3)], colors[used])
            part.data.use_auto_smooth = True
            part.data.normals_split_custom_set_from_vertices([(n[0], -n[2], n[1]) for n in normals[used]])
            part.name = part.data.name = "Ground%d" % k
            print("model   Ground%d: %d" % (k, len(mine)))

    def check(self):
        """Warns about everything that stands on the road or hangs too low over it."""
        for o in sum(self.parts, []) + self.glow:
            pts = np.array([(o.matrix_world @ v.co)[:] for v in o.data.vertices])
            gap, _, level = self.track.gaps(np.stack([pts[:, 0], -pts[:, 1]], 1))
            bad = (gap < -0.03) & (pts[:, 2] < level + FREE) & (pts[:, 2] > level - 0.05) & np.array([not o.name.startswith("allowed")] * len(pts))
            if len(self.track.high_) and not o.name.startswith("allowed"):  # the bridges
                a = self.track.high_
                d = np.hypot(pts[:, None, 0] - a[None, :, 0], -pts[:, None, 1] - a[None, :, 2]) - a[None, :, 5]
                k = d.argmin(1)
                over = (d.min(1) < -0.03) & (pts[:, 2] < a[k, 1] + FREE) & (pts[:, 2] > a[k, 1] + 0.02)
                if over.any():
                    i = int(np.argmax(over))
                    print("model   ERROR? on a bridge: %s at (%.1f, %.1f, %.1f)" % (o.name, pts[i][0], pts[i][2], -pts[i][1]))
            if bad.any():
                i = int(np.argmin(np.where(bad, gap, 9)))
                print("model   ERROR? on the road: %s at (%.1f, %.1f, %.1f), gap %.1f" % (o.name, pts[i][0], pts[i][2], -pts[i][1], gap[i]))

    def second_roads(self):
        """The set pieces of the second roads, once."""
        if self.track.ways and not self.free:
            import kart_ways
            self.free = True
            kart_ways.build(self)

    def save(self, data):
        self.second_roads()
        self.free = False
        for o in [o for o in bpy.data.objects if o.type == "MESH" and not o.parent and o.name.startswith(("Late", "Cloth", "Spin", "Bob", "Sway"))]:
            if self.dropped(o.name, np.array([(q.x, q.z, -q.y) for q in (o.location + v.co for v in o.data.vertices)])):
                self.own = [q for q in self.own if q != o]
                bpy.data.objects.remove(o)
        self.free = True
        if self.bars:
            data["bars"] = self.bars
        if data.get("seats"):
            data["seats"] = [q for q in data["seats"] if not self.track.ways or not (self.track.on_way([q[:3]])[0] or any((a <= q[:3]).all() and (q[:3] <= b).all() for a, b in self.gone))]
        print("model   ", sorted(self.tally.items(), key=lambda q: -q[1]))
        self.check()
        for k, parts in enumerate(self.parts):
            if parts:
                group("Part%d" % k, parts)
        for k, parts in enumerate(self.low):
            if parts:
                group("Low%d" % k, parts)
        if self.glow:
            group("Glow", self.glow)
        if self.far:
            group("Far", self.far)
        self._grounds()
        for o in bpy.data.objects:  # nobody needs the places on pictures: smaller files
            while o.type == "MESH" and o.data.uv_layers:
                o.data.uv_layers.remove(o.data.uv_layers[0])
        name = "world_" + self.track.id
        bpy.ops.export_scene.gltf(filepath=os.path.join(FOLDER, name + ".glb"), export_format="GLB", export_yup=True, export_apply=False, export_animations=False)
        with open(os.path.join(FOLDER, name + ".json"), "w") as f:
            f.write("{\n" + ",\n".join('"%s": %s' % (k, json.dumps(v)) for k, v in data.items()) + "\n}\n")
        print("model kart/%s: %d triangles near, %d far" % (name, *(sum(len(p.vertices) - 2 for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith(skip) for p in o.data.polygons)
                                                              for skip in ("Low", "Part"))))


# --- the road ---

def rows_of(track, step=2.0, fine=1.25, start=1.2):
    """Where the road is cut across: [(s, how high a ramp is there)]; the end of a ramp comes twice, high and low."""
    if not track.closed:
        start = 0.0
    n = max(4, round((track.n - 2 * start) / step))
    rows = [(start + (track.n - 2 * start) * k / n, None) for k in range(n + 1)]
    if track.closed and track.jump:
        rows.append((track.jump[1], None))
    for r in track.ramps:
        rows = [q for q in rows if not (r - track.ramp[0] - 0.6 < q[0] < r + 0.8)]
        k = max(2, round(track.ramp[0] / fine))
        rows += [(r - track.ramp[0] * (1 - i / k), track.ramp[1] * (i / k) ** 1.6) for i in range(k + 1)] + [(r + 1e-4, 0.0)]
    return [(s, h or 0.0) for s, h in sorted(rows)]


def road(world, colour, marks=(), columns=8, step=2.0, shoulder=None, checks=("#ffffff", "#3b3f55"), sides=("#ff8fb0", "#ffd257", "#5fb8e8"), lip="#ffffff", arrows="#ff9cc0", cut_colour=None, cut_marks=None, wedge=None):
    """The surface, exactly where the game drives. colour(s, u, half) -> colour, painted softly (one point every step metres along and 2 metres across).
    marks: painted lines (from where: "mid" or "edge", metres to the right of the middle or inside of the edge, width, colour, painted metres, free metres; 0 = no gaps);
    "edge" is painted on both sides. checks: the two colours of the start line. sides: stripes on the sides of the ramps, from below; lip: the colour of their upper edge; arrows: painted on them, pointing up.
    wedge: the colour of the ground between two roads where they part, too narrow for land().
    cut_colour, cut_marks: the same for the shortcut, with its own metres as s; without them it looks like the road beside it."""
    main = world.track
    _checks(world, checks)
    _surface(world, main, colour, marks, columns, step, shoulder, (sides, lip, arrows))
    import kart_ways
    for c in main.sides if wedge else []:
        for a, b in ((c.start, c.split + 14), (c.join - 14, c.end)):
            verts = [main.at(s, c.side * (main.half(s) + q), -0.12) for s in range(int(a) - 6, int(b) + 7, 2) for q in (-0.8, 0.7)]
            world.floor(verts, [(i, i + 1, i + 3, i + 2) for i in range(0, len(verts) - 2, 2)], [wedge] * len(verts))
            verts = []
            for s in range(int(a), int(b) + 1, 2):
                m = float(np.interp(s, c.on_, range(len(c.on_))))
                verts += [main.at(s, c.side * (main.half(s) - 0.8), -0.10), c.at(m, -c.side * (c.half(m) - 0.8), -0.10)]
            world.floor(verts, [(i, i + 1, i + 3, i + 2) for i in range(0, len(verts) - 2, 2)], [wedge] * len(verts))
    for c in main.ways:
        _surface(world, c, kart_ways.surface(c, colour), (), 6, step, shoulder, (sides, lip, arrows))
    if main.cut:
        c = main.cut
        _surface(world, c, cut_colour or (lambda s, u, h: colour(c.on(s), u, h)), marks if cut_marks is None else cut_marks, max(4, round(columns * 0.65)), step, shoulder, (sides, lip, arrows))


def _surface(world, track, colour, marks, columns, step, shoulder, ramps):
    sides, lip, arrows = ramps
    rows = rows_of(track, step)
    lines = []
    for kind, off, wide, what, on, free in marks:
        if kind == "mid":
            lines.append((lambda h, o=off, w=wide: (o - w / 2, o + w / 2), rgb(what), on, free))
        else:
            lines.append((lambda h, o=off, w=wide: (-h + o, -h + o + w), rgb(what), on, free))
            lines.append((lambda h, o=off, w=wide: (h - o - w, h - o), rgb(what), on, free))
    lines.sort(key=lambda q: q[0](7.0)[0])
    # the bands across the road: [(from, to, line or None)], every one with its own points so that the lines have sharp edges
    bands, last = [], lambda h: -h
    for line in lines:
        bands.append((last, lambda h, f=line[0]: f(h)[0], None))
        bands.append((lambda h, f=line[0]: f(h)[0], lambda h, f=line[0]: f(h)[1], line))
        last = lambda h, f=line[0]: f(h)[1]  # noqa: E731
    bands.append((last, lambda h: h, None))

    def shade(s, u, h, _high):
        return rgb(colour(s, u, h))
    for a, b, line in bands:
        if line:
            world.floor(*_line(track, rows, a, b, line, shade))
            continue
        n = max(1, round((b(7.5) - a(7.5)) / (15.0 / columns))) if track.closed else max(1, round((b(4.6) - a(4.6)) / (9.2 / columns)))
        verts, colors, faces = [], [], []
        for i, (s, high) in enumerate(rows):
            h = track.half(s)
            for k in range(n + 1):
                u = a(h) + (b(h) - a(h)) * k / n
                verts.append(track.at(s, u, high + track.sink(s)))
                colors.append(shade(s, u, h, high))
            if i and not (rows[i - 1][1] > 0.5 and high == 0.0) and not (track.closed and track.empty((s + rows[i - 1][0]) / 2)):
                faces += [((i - 1) * (n + 1) + k, (i - 1) * (n + 1) + k + 1, i * (n + 1) + k + 1, i * (n + 1) + k) for k in range(n)]
        world.floor(verts, faces, colors)
    # under the barriers
    for side in (-1, 1):
        verts, colors, faces = [], [], []
        flat = [q for i, q in enumerate(rows) if not (i and q[1] == 0.0 and rows[i - 1][1] > 0.5)]
        for i, (s, high) in enumerate(flat + ([flat[0]] if track.closed else [])):
            h = track.half(s)
            for out in (0.0, 0.42):
                verts.append(track.at(s, side * (h + out), track.sink(s) - 0.004))
                colors.append(rgb(shoulder) if shoulder else rgb(colour(s, side * h, h)) * 0.8)
            if i and not (track.closed and (track.opened(s, side) or track.opened(flat[i - 1][0], side) or track.empty((s + flat[i - 1][0]) / 2))) and not (not track.closed and side != track.side and not track.split_ < s < track.join_):
                faces.append((i * 2 - 2, i * 2 - 1, i * 2 + 1, i * 2))
        world.floor(verts, faces, colors)
    for r in track.ramps:
        _ramp(world, track, r, [rgb(c) for c in sides], rgb(lip), rgb(arrows))


def _line(track, rows, a, b, line, shade):
    """A painted line: every quad has its own four points."""
    verts, colors, faces = [], [], []
    for (s0, h0), (s1, h1) in zip(rows, rows[1:]):
        if h0 > 0.5 and h1 == 0.0:
            continue
        u = a(track.half(s0))
        if track.closed and track.empty((s0 + s1) / 2):
            continue
        white = not (track.closed and abs(u) > 3 and track.opened(s0, 1 if u > 0 else -1)) and (not line[2] or ((s0 + s1) / 2) % (line[2] + line[3]) < line[2])
        base = len(verts)
        for s, high in ((s0, h0), (s1, h1)):
            h = track.half(s)
            for f in (a, b):
                verts.append(track.at(s, f(h), high + track.sink(s)))
                under = shade(s, f(h), h, high)
                colors.append(mix(line[1], under, 0.12) if white else under)
        faces.append((base, base + 1, base + 3, base + 2))
    return verts, faces, colors


def _checks(world, colors, start=1.2, along=3, wide=1.0):
    track, one = world.track, [rgb(c) for c in colors]
    h = track.half(0)
    n = round(2 * h / wide)
    verts, faces, paints = [], [], []
    for i in range(along):
        for k in range(n):
            base = len(verts)
            for a, b in ((i, k), (i, k + 1), (i + 1, k + 1), (i + 1, k)):
                verts.append(track.at(-start + 2 * start * a / along, -h + 2 * h * b / n))
                paints.append(one[(i + k) % 2])
            faces.append((base, base + 1, base + 2, base + 3))
    world.floor(verts, faces, paints)


def _ramp(world, track, r, stripes, lip, arrows):
    """The coloured sides and the back of a ramp, and its bright upper edges."""
    k = round(track.ramp[0] / 1.25)
    parts = []
    verts, faces, colors = [], [], []
    for u0 in (-track.half(r) * 0.56, 0.0, track.half(r) * 0.56):
        for first in (0.24, 0.48, 0.72):
            for side in (-1, 1):
                for j in range(3):
                    base = len(verts)
                    for q, fore in ((j / 3, 0.0), ((j + 1) / 3, 0.0), ((j + 1) / 3, 0.12), (j / 3, 0.12)):
                        t = first + 0.10 * (1 - q) + fore
                        verts.append(track.at(r - track.ramp[0] * (1 - t), u0 + side * q * 1.5, track.ramp[1] * t ** 1.6 + 0.035))
                        colors.append(mix(arrows, "#ffffff", 0.35 * (1 - first)))
                    faces.append((base, base + 1, base + 2, base + 3))
    world.floor(verts, faces, colors)
    for side in (-1, 1):
        verts, faces, colors = [], [], []
        for i in range(1, k):
            for j, c in enumerate(stripes):
                base = len(verts)
                for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                    s = r - track.ramp[0] * (1 - a / k)
                    verts.append(track.at(s, side * (track.half(s) + 0.01), track.ramp[1] * (a / k) ** 1.6 * b / len(stripes)))
                    colors.append(c * (0.8 + 0.2 * b / len(stripes)))
                q = (base, base + 1, base + 2, base + 3)
                faces.append(q if side > 0 else q[::-1])
        parts.append(raw(verts, faces, colors, soft=False))
        # a soft roll on the edge
        way = [track.at(r - track.ramp[0] * (1 - i / k), side * (track.half(r) - 0.02), track.ramp[1] * (i / k) ** 1.6 + 0.02) for i in range(k + 1)]
        parts.append(paint(tube("allowed", [(x, -z, y) for x, y, z in way], 0.13, M(("rampedge", "#ffffff")), around=5, steps=1), tint=lambda p, n, c: lip))
    verts, faces, colors = [], [], []
    h = track.half(r)
    n = 10
    for j, c in enumerate(stripes):
        for i in range(n):
            base = len(verts)
            for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                verts.append(track.at(r, -h + 2 * h * a / n, track.ramp[1] * b / len(stripes)))
                colors.append(c)
            faces.append((base + 3, base + 2, base + 1, base))
    parts.append(raw(verts, faces, colors, soft=False))
    for p in parts:
        p.name = "allowed"
    world.add(parts, track.on(r - 1), "ramp")


# --- barriers ---

def _walls(world, skip, skip_cut):
    """All walls: [(road, side, places without one)]."""
    track = world.track
    out = []
    for side in (-1, 1):
        gone = list(skip) + ([track.jump] if track.jump else [])
        for c in track.sides:
            if side == c.side:
                gone += [(c.start, c.on(c.tips[0]) if c.kind else c.split), (c.on(c.tips[1]) if c.kind else c.join, c.end)]
        out.append((track, side, gone))
    for c in track.sides:
        mine = list(skip_cut) if c is track.cut else c.bare
        out.append((c, c.side, mine))
        out.append((c, -c.side, mine + [(-1, c.tips[0]), (c.tips[1], c.n + 1)]))
    return out


def _spans(track, long, skip):
    """The lap cut into equal lengths of about long metres: [(from, to, number)], without the places in skip [(from, to)]."""
    n = round(track.n / long)
    n -= n % 2
    out = []
    for k in range(n):
        a, b = track.n * k / n, track.n * (k + 1) / n
        if not any(f < b - 0.1 and a + 0.1 < t for f, t in skip):
            out.append((a, b, k))
    return out


def cloth_barrier(world, colors, cap="#fbfdff", cap_low="#b9d3ee", panel=2.7, high=0.9, out=0.06, skip=(), seed=0.0, skip_cut=()):
    """Low walls of coloured cloth with a thick roll of snow on them, on both sides. skip: [(from, to)] where something else stands; skip_cut: the same in metres of the shortcut."""
    colors, cap, cap_low = [rgb(c) for c in colors], rgb(cap), rgb(cap_low)
    for track, side, gone in _walls(world, skip, skip_cut):
        for piece in range(world.pieces):
            verts, faces, paints = [], [], []

            def strip(rows, flip):
                """rows: for every place along the wall its points across, [(point, colour)]."""
                base, w = len(verts), len(rows[0])
                for row in rows:
                    for p, c in row:
                        verts.append(p)
                        paints.append(c)
                for i in range(len(rows) - 1):
                    for j in range(w - 1):
                        q = (base + i * w + j, base + (i + 1) * w + j, base + (i + 1) * w + j + 1, base + i * w + j + 1)
                        faces.append(q if flip else q[::-1])
            roll = []

            def flush():
                if len(roll) > 1:
                    strip(list(roll), side > 0)
                roll.clear()
            last = None
            for a, b, k in _spans(track, panel, gone):
                if world.piece(track.on((a + b) / 2)) != piece:
                    continue
                if last is not None and k != last + 1:
                    flush()
                last = k
                c = colors[(k + (1 if side > 0 else 0)) % len(colors)]
                front, back = [], []
                for i in range(3):
                    s = a + (b - a) * i / 2
                    h = track.half(s) + out
                    belly = 0.05 if i == 1 else 0.0
                    dark = 0.84 if i != 1 else 1.0
                    front.append([(track.at(s, side * (h + 0.08 - belly), -0.05), c * 0.80 * dark), (track.at(s, side * (h + 0.06 - belly), 0.34), c * (1.08 if i == 1 else 0.94)),
                                  (track.at(s, side * (h + 0.10), 0.66), c * 0.80)])
                    back.append([(track.at(s, side * (h + 0.52), 0.6), c * 0.8), (track.at(s, side * (h + 0.56), -0.25), c * 0.6)])
                    w1, w2 = lump(s * 1.5, seed + side), lump(s * 1.1 + 3, seed - side)
                    top = high + 0.05 * w1
                    if i or not roll:
                        roll.append([(track.at(s, side * (h + 0.09), 0.52 + 0.09 * w2), mix(cap, cap_low, 0.55)), (track.at(s, side * (h - 0.03), 0.66 + 0.05 * w2), mix(cap, cap_low, 0.10)),
                                         (track.at(s, side * (h + 0.09), top - 0.02), cap), (track.at(s, side * (h + 0.34), top + 0.06), cap),
                                         (track.at(s, side * (h + 0.60), top - 0.10), mix(cap, cap_low, 0.25)), (track.at(s, side * (h + 0.58), 0.52 + 0.05 * w1), mix(cap, cap_low, 0.8))])
                strip(front, side > 0)
                strip(back, side > 0)
            flush()
            if faces:
                world.add(raw(verts, faces, paints, world.gloss), (piece + 0.5) * world.track.n / world.pieces, "barrier", coarse=[])
            verts, faces, paints = [], [], []  # from far away: a front, a top, a back
            for a, b, k in _spans(track, panel, gone):
                if world.piece(track.on((a + b) / 2)) == piece:
                    c = colors[(k + (1 if side > 0 else 0)) % len(colors)]
                    rows = []
                    for s in (a, b):
                        h = track.half(s) + out
                        rows.append([track.at(s, side * (h + q), y) for q, y in ((0.05, 0.0), (0.0, 0.58), (0.0, 0.58), (0.3, high + 0.05), (0.6, 0.5), (0.6, -0.2))])
                    for j, tone in ((0, c * 0.95), (2, cap), (3, mix(cap, cap_low, 0.3)), (4, c * 0.7)):
                        base = len(verts)
                        verts += [rows[0][j], rows[1][j], rows[1][j + 1], rows[0][j + 1]]
                        paints += [tone] * 4
                        faces.append((base, base + 1, base + 2, base + 3) if side < 0 else (base + 3, base + 2, base + 1, base))
            if faces:
                world.add([], (piece + 0.5) * world.track.n / world.pieces, coarse=[raw(verts, faces, paints, world.gloss, soft=False)])


def block_barrier(world, colors, long=2.4, high=0.9, thick=0.7, gap=0.10, bevel=0.10, out=0.06, skip=(), lift=lambda s: 0.0, kind=None, light=0.35, vary=0.0, skip_cut=()):
    """Big rounded blocks one behind the other on both sides. colors: a list, or colour(k, side). light: how bright the bevelled edges are;
    vary: how unequal the heights are (never lower than high)."""
    pick = colors if callable(colors) else lambda k, side: colors[(k + (len(colors) // 2 if side > 0 else 0)) % len(colors)]
    buckets = [([], [], []) for _ in range(world.pieces)]
    simple = [([], [], []) for _ in range(world.pieces)]
    rnd = random.Random(5)
    for track, side, gone in _walls(world, skip, skip_cut):
        for a, b, k in _spans(track, long, gone):
            verts, faces, paints = buckets[world.piece(track.on((a + b) / 2))]
            c = rgb(pick(k, side))
            a, b = a + gap / 2, b - gap / 2
            ds = b - a
            low, top = lift((a + b) / 2) - 0.06, lift((a + b) / 2) + high + vary * rnd.random()

            def at(p, q, h):
                """p 0..1 along, q 0..1 from the road outwards."""
                s = a + ds * p
                return track.at(s, side * (track.half(s) + out + thick * q), h)
            e, f = bevel / ds, bevel / thick

            def quad(pts, shade):
                base = len(verts)
                verts.extend(at(*p) for p in pts)
                paints.extend(np.clip(shade(p) if callable(shade) else shade, 0, 1) for p in pts)
                faces.append(tuple(range(base, base + len(pts))) if side < 0 else tuple(range(base + len(pts) - 1, base - 1, -1)))
            edge = mix(c, "#ffffff", light)
            near, (verts, faces, paints) = (verts, faces, paints), simple[world.piece(track.on((a + b) / 2))]
            quad([(0, 0, low), (1, 0, low), (1, 0, top), (0, 0, top)], c * 0.9)
            quad([(0, 0, top), (1, 0, top), (1, 1, top), (0, 1, top)], mix(c, "#ffffff", 0.15))
            quad([(1, 1, low), (0, 1, low), (0, 1, top), (1, 1, top)], c * 0.75)
            verts, faces, paints = near
            wall = lambda p: c * (0.62 + 0.36 * smooth(low, top, p[2]))  # noqa: E731
            t = top - bevel
            quad([(e, 0, low), (1 - e, 0, low), (1 - e, 0, t), (e, 0, t)], wall)
            quad([(1 - e, 1, low), (e, 1, low), (e, 1, t), (1 - e, 1, t)], wall)
            quad([(0, 1 - f, low), (0, f, low), (0, f, t), (0, 1 - f, t)], lambda p: wall(p) * 0.85)
            quad([(1, f, low), (1, 1 - f, low), (1, 1 - f, t), (1, f, t)], lambda p: wall(p) * 0.85)
            quad([(e, f, top), (1 - e, f, top), (1 - e, 1 - f, top), (e, 1 - f, top)], mix(c, "#ffffff", 0.10))
            quad([(e, 0, t), (1 - e, 0, t), (1 - e, f, top), (e, f, top)], edge)
            quad([(1 - e, 1, t), (e, 1, t), (e, 1 - f, top), (1 - e, 1 - f, top)], edge)
            quad([(0, 1 - f, t), (0, f, t), (e, f, top), (e, 1 - f, top)], edge)
            quad([(1, f, t), (1, 1 - f, t), (1 - e, 1 - f, top), (1 - e, f, top)], edge)
            pale = lambda p: mix(wall(p), "#ffffff", light * 0.5)  # noqa: E731
            quad([(0, f, low), (e, 0, low), (e, 0, t), (0, f, t)], pale)
            quad([(1 - e, 0, low), (1, f, low), (1, f, t), (1 - e, 0, t)], pale)
            quad([(0, f, t), (e, 0, t), (e, f, top)], edge)
            quad([(1 - e, 0, t), (1, f, t), (1 - e, f, top)], edge)
    for k, (verts, faces, paints) in enumerate(buckets):
        if faces:
            world.add(raw(verts, faces, paints, kind or world.gloss, soft=False), (k + 0.5) * world.track.n / world.pieces, "barrier", coarse=[raw(*simple[k], kind or world.gloss, soft=False)])


def skirt(world, colour, s0, s1, bottom=0.0, out=EDGE + 0.1, step=2.4, layers=4, soft=False, lane=None):
    """The walls below a road that lies higher than the land, from the edge down to the height bottom (a number or bottom(x, z)).
    colour(k, layer, side) -> colour of a piece (k counts along the road); every piece is one flat quad with its own colour.
    lane=track.cut: below the shortcut, in its own metres."""
    track = lane or world.track
    for piece in range(world.pieces):
        verts, faces, paints = [], [], []
        n = max(1, round((s1 - s0) / step))
        for k in range(n):
            a, b = s0 + (s1 - s0) * k / n, s0 + (s1 - s0) * (k + 1) / n
            if world.piece(track.on((a + b) / 2)) != piece:
                continue
            for side in (-1, 1):
                ends = []
                for s in (a, b):
                    x, y, z = track.at(s, side * (track.half(s) + out))
                    ends.append((x, y, z, bottom(x, z) if callable(bottom) else bottom))
                if max(e[1] - e[3] for e in ends) < 0.04:
                    continue
                for j in range(layers):
                    base = len(verts)
                    c = rgb(colour(k, j, side))
                    for e, v in ((0, j), (1, j), (1, j + 1), (0, j + 1)):
                        x, y, z, low = ends[e]
                        verts.append((x, low + (y - low) * v / layers, z))
                        paints.append(c * (0.62 + 0.38 * (v / layers)))
                    q = (base, base + 1, base + 2, base + 3)
                    faces.append(q if side > 0 else q[::-1])
        if faces:
            world.add(raw(verts, faces, paints, world.gloss, soft=soft), (piece + 0.5) * world.track.n / world.pieces, "skirt")


# --- the land ---

def ring(points, step=3.0):
    """A closed line through (x, z) points, cut into short pieces."""
    out = []
    for a, b in zip(points, points[1:] + points[:1]):
        n = max(1, round(math.hypot(b[0] - a[0], b[1] - a[1]) / step))
        out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    return out


def land(world, height, colour, bounds, lines=(), inside=None, spacing=lambda x, z, gap: min(20.0, max(3.0, 1.6 + 0.35 * gap)), cut=True, step=2.0, seed=1, cuts=(), sharp=False):
    """The ground as a net of triangles that is fine near the road and joins its edge exactly.
    height(x, z, gap, level) -> y; gap = metres from the edge of the nearest road, level = the soft height of the roads around (return it near the road);
    colour(x, z, gap, y, normal) -> colour; bounds = (x0, x1, z0, z1); lines = closed lines [(x, z), ...] that shall be sharp (shores, carpets);
    inside(x, z) -> bool: only there; cut=False: no hole for the road (it lies higher); cuts = open lines [(x, z), ...] that shall be sharp too; sharp=True: every triangle has its own colours and
    colour gets two more numbers, the middle (x, z) of the triangle: ask with them what is there (planks, patterns), with the others for soft shadows."""
    track = world.track
    rnd = random.Random(seed)
    pts, edges = [], []

    def loop(points):
        base = len(pts)
        pts.extend(points)
        edges.extend((base + i, base + (i + 1) % len(points)) for i in range(len(points)))
    def rail(points, closed):
        """The edge of a road, without what lies on another road."""
        keep = track.gaps(points)[0] > EDGE - 0.06
        if closed and keep.all():
            return loop(points)
        first = int(np.argmin(keep)) if closed else 0
        order = [(first + i) % len(points) for i in range(len(points))]
        run = []
        for i in order + [None]:
            if i is not None and keep[i]:
                run.append(points[i])
                continue
            if len(run) > 1:
                base = len(pts)
                pts.extend(run)
                edges.extend((base + k, base + k + 1) for k in range(len(run) - 1))
            run = []
    if cut:
        for lane in [track] + track.sides:
            n = round(lane.n / step)
            for side in (-1, 1):
                way = []
                for k in range(n + (0 if lane.closed else 1)):
                    s = lane.n * k / n
                    x, _, z = lane.at(s, side * (lane.half(s) + EDGE))
                    way.append((x, z))
                rail(way, lane.closed)
    for line in lines:
        loop(list(line))
    for line in cuts:
        base = len(pts)
        pts.extend(line)
        edges.extend((base + i, base + i + 1) for i in range(len(line) - 1))
    x0, x1, z0, z1 = bounds
    loop(ring([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], 18.0))
    fixed = np.array(pts)
    cell = 3.0
    while cell < 40:
        spots = [(x0 + (i + 0.5 * (j % 2) + rnd.uniform(-0.2, 0.2)) * cell, z0 + (j + rnd.uniform(-0.2, 0.2)) * cell * 0.87)
                 for i in range(int((x1 - x0) / cell) + 1) for j in range(int((z1 - z0) / cell / 0.87) + 1)]
        gap = track.gaps(spots)[0]
        for (x, z), g in zip(spots, gap):
            wish = spacing(x, z, max(g, 0.0))
            if not (cell <= wish < cell * 1.5) or (cut and g < EDGE + cell * 0.4) or not (x0 + 1 < x < x1 - 1 and z0 + 1 < z < z1 - 1):
                continue
            if np.hypot(fixed[:, 0] - x, fixed[:, 1] - z).min() > cell * 0.45:
                pts.append((x, z))
        cell *= 1.5
    flat, _, faces, *_ = delaunay_2d_cdt([(float(x), float(z)) for x, z in pts], edges, [], 0, 1e-4)
    flat = np.array([tuple(v) for v in flat])
    faces = [f for f in faces if len(f) == 3]
    middle = np.array([flat[list(f)].mean(0) for f in faces])
    mid = track.gaps(middle)[0]
    faces = [f for f, m, g in zip(faces, middle, mid) if (not cut or g > EDGE - 0.02) and (inside is None or inside(*m))]
    gap, near, level = track.gaps(flat)
    ys = np.array([height(x, z, max(g - EDGE, 0.0), lv) for (x, z), g, lv in zip(flat, gap, level)])
    verts = np.stack([flat[:, 0], ys, flat[:, 1]], 1)
    normals = np.zeros_like(verts)
    for f in faces:
        q = np.cross(verts[f[1]] - verts[f[0]], verts[f[2]] - verts[f[0]])
        q = q if q[1] > 0 else -q
        for i in f:
            normals[i] += q
    normals /= np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-9)
    if sharp:
        many, colors = [], []
        for f in faces:
            m = flat[list(f)].mean(0)
            for i in f:
                many.append(verts[i])
                colors.append(rgb(colour(verts[i][0], verts[i][2], max(gap[i] - EDGE, 0.0), verts[i][1], normals[i], m[0], m[1])))
        world.floor(many, [(i, i + 1, i + 2) for i in range(0, len(many), 3)], colors)
    else:
        world.floor(verts, faces, [rgb(colour(v[0], v[2], max(g - EDGE, 0.0), v[1], m)) for v, g, m in zip(verts, gap, normals)])
    print("model   land: %d" % len(faces))


def places(world, count_, near, far, size, seed=3, sides=(-1, 1), start=0, end=None, clear=(), apart=1.6):
    """Free places beside the road: [(x, z, size)], at least near and at most far metres from ALL roads. size = (least, most), clear = [(x, z, radius)] that stay empty."""
    track, rnd = world.track, random.Random(seed)
    out, tries = [], 0
    while len(out) < count_ and tries < count_ * 60:
        tries += 1
        s = rnd.uniform(start, end or track.n)
        x, z = track.beside(s, rnd.choice(sides), rnd.uniform(near, far))
        r = rnd.uniform(*size)
        if track.gap(x, z) < near or any(math.hypot(x - a, z - b) < q + r for a, b, q in clear) or any(math.hypot(x - a, z - b) < (q + r) * apart for a, b, q in out):
            continue
        out.append((x, z, r))
    return out


# --- the horizon ---

def dome(sky, radius=330.0, around=40, low=-0.12, rows=(-0.12, -0.02, 0.0, 0.03, 0.07, 0.12, 0.18, 0.26, 0.36, 0.5, 0.75, 1.2, 1.57)):
    """A sky painted with colours: sky(angle, up) -> colour; angle: 0 = Godot +z, a quarter to +x; up = radians over the horizon. For World.horizon()."""
    verts, colors, faces = [], [], []
    for e in rows:
        for k in range(around):
            a = TAU * k / around
            verts.append((radius * math.sin(a) * math.cos(e), radius * math.sin(e), radius * math.cos(a) * math.cos(e)))
            colors.append(rgb(sky(a, e)))
    for j in range(len(rows) - 1):
        for k in range(around):
            m = (k + 1) % around
            faces.append((j * around + k, (j + 1) * around + k, (j + 1) * around + m, j * around + m))
    return raw(verts, faces, colors, "glowfar")


def ridge(far, high, colour, seed=1, start=0.0, end=TAU, count_=90, low=-6.0, middle=(0, 0)):
    """A row of hills or mountains far away. high(angle) -> metres, colour(angle, 0 foot .. 1 top) -> colour."""
    verts, colors, faces = [], [], []
    for k in range(count_ + 1):
        a = start + (end - start) * k / count_
        h = high(a)
        for v in (0.0, 0.45, 1.0):
            verts.append((middle[0] + far * math.sin(a), low + (h - low) * v, middle[1] + far * math.cos(a)))
            colors.append(rgb(colour(a, v)))
    for k in range(count_):
        for j in range(2):
            q = (k * 3 + j, k * 3 + j + 1, k * 3 + j + 4, k * 3 + j + 3)
            faces.append(q)
    return raw(verts, faces, colors, "glowfar")
