"""Soft shapes for the wild worlds of the kart racing (kart_dino.py, kart_space.py): models are heaps of triangles with painted corners that can be set down
again and again into one big mesh. The melted skins come from football_keepers.py. Blender axes for a model: Z up, front -Y; places are given as in
Godot: (x, y, z), y up; turn = the rotation.y of the game."""
import math
import os
import random
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from football_keepers import Piece, ball, cone, curve, cut, ell, melt, paint_soft, rope, skin, slope, turn  # noqa: E402,F401
from shapes import linear, material  # noqa: E402

A = np.array
TAU = 2 * math.pi


def lin(c):
    return A(linear(c) if isinstance(c, str) else c, float)[:3]


def mix(a, b, k):
    k = np.clip(np.asarray(k, float), 0, 1)[..., None]
    return lin(a) * (1 - k) + lin(b) * k


def smooth(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Heap:
    """Triangles with a normal and a colour in every corner. kind = name of the material."""

    def __init__(self):
        self.parts = {}

    def put(self, kind, v, t, n, c):
        """v (points, 3), t (triangles, 3), n and c (triangles, 3, 3)."""
        self.parts.setdefault(kind, []).append((np.asarray(v, float), np.asarray(t, int), np.asarray(n, float), np.asarray(c, float)))
        return self

    def pieces(self, *pieces, kind="paint", field=None, soft=()):
        for p in pieces:
            if not hasattr(p, "soft"):
                paint_soft(p, field, soft) if kind != "glow" else setattr(p, "soft", [])
            c = p.c[:, None] * p.shade[p.t]
            for mask, color in p.soft:
                c = c * (1 - mask[p.t]) + color * mask[p.t]
            self.put(kind, p.v, p.t, p.n[p.t], c)
        return self

    def faces(self, v, faces, colors, kind="paint", flat=False, normals=None, shade=0.0):
        """A mesh from points and faces (of 3 or 4); one colour for every point (or for every face, if there are as many)."""
        v = np.asarray(v, float)
        t, own = [], []
        for i, f in enumerate(faces):
            for k in range(1, len(f) - 1):
                t.append((f[0], f[k], f[k + 1]))
                own.append(i)
        t = A(t)
        cr = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
        if normals is None:
            pn = np.zeros_like(v)
            for k in range(3):
                np.add.at(pn, t[:, k], cr)
            pn /= np.maximum(np.linalg.norm(pn, axis=1, keepdims=True), 1e-9)
        else:
            pn = np.asarray(normals, float)
        n = pn[t]
        if flat:
            n = np.repeat((cr / np.maximum(np.linalg.norm(cr, axis=1, keepdims=True), 1e-9))[:, None], 3, 1)
        colors = [lin(c) for c in colors] if isinstance(colors, (list, tuple)) else colors
        colors = A(colors)
        c = colors[t] if len(colors) == len(v) else np.repeat(colors[own][:, None], 3, 1)
        if shade:
            up = (0.5 + 0.5 * n[..., 2:])
            c = c * (1 - shade + shade * (A((0.62, 0.68, 0.86)) * (1 - up) + A((1.05, 1.03, 1.0)) * up))
        return self.put(kind, v, t, n, c)

    def set(self, other, at=(0, 0, 0), turn=0.0, size=1.0, tint=None, tilt=0.0, roll=0.0):
        """Another heap put down here; at in Godot axes. tint: colour factor."""
        s = A(size if hasattr(size, "__len__") else (size,) * 3, float)
        rot = turn_(tilt, roll, turn)
        move = A((at[0], -at[2], at[1]), float)
        for kind, parts in other.parts.items():
            for v, t, n, c in parts:
                m = (n / s) @ rot.T
                m = m / np.maximum(np.linalg.norm(m, axis=2, keepdims=True), 1e-9)
                self.put(kind, (v * s) @ rot.T + move, t, m, c * A(tint) if tint is not None else c)
        return self

    def count(self):
        return sum(len(t) for parts in self.parts.values() for _, t, _, _ in parts)

    def paint(self, f):
        """Changes the colours: f(points (n, 3) in Blender axes, normals, colours) -> colours."""
        for parts in self.parts.values():
            for i, (v, t, n, c) in enumerate(parts):
                parts[i] = (v, t, n, f(v[t].reshape(-1, 3), n.reshape(-1, 3), c.reshape(-1, 3)).reshape(-1, 3, 3))
        return self


def turn_(tilt, roll, yaw):
    return turn(tilt, roll, yaw)


ROUGH = {"paint": 0.62, "glow": 1.0, "shiny": 0.25}


def look(kind):
    new = kind not in bpy.data.materials
    mat = material(kind, "#ffffff", ROUGH.get(kind.split("_")[0], 0.62))
    if new:
        mat.use_backface_culling = not kind.endswith("both") and kind != "glowfar"
        if kind.startswith("glow"):
            nodes, links = mat.node_tree.nodes, mat.node_tree.links
            back = nodes.new("ShaderNodeBackground")
            back.inputs["Color"].default_value = (1, 1, 1, 1)
            links.new(back.outputs[0], nodes["Material Output"].inputs["Surface"])
    return mat


def node(name, heap, at=(0, 0, 0), parent=None, turned=0.0):
    """One object of a heap; at = its origin in Godot axes (the heap is already round it)."""
    verts, tris, normals, colors, slots = [], [], [], [], []
    n = 0
    for k, (kind, parts) in enumerate(heap.parts.items()):
        for v, t, nn, c in parts:
            verts.append(v)
            tris.append(t + n)
            normals.append(nn.reshape(-1, 3))
            colors.append(c.reshape(-1, 3))
            slots.append(np.full(len(t), k))
            n += len(v)
    verts, tris, normals, colors, slots = (np.concatenate(q) for q in (verts, tris, normals, colors, slots))
    # no triangles without any area: they would lose their corners
    area = np.linalg.norm(np.cross(verts[tris[:, 1]] - verts[tris[:, 0]], verts[tris[:, 2]] - verts[tris[:, 0]]), axis=1)
    keep = area > 1e-9
    corner = np.repeat(keep, 3)
    tris, slots, normals, colors = tris[keep], slots[keep], normals[corner], colors[corner]
    mesh = bpy.data.meshes.new(name)
    mesh.vertices.add(len(verts))
    mesh.vertices.foreach_set("co", verts.ravel())
    mesh.loops.add(len(tris) * 3)
    mesh.loops.foreach_set("vertex_index", tris.ravel())
    mesh.polygons.add(len(tris))
    mesh.polygons.foreach_set("loop_start", np.arange(len(tris)) * 3)
    mesh.polygons.foreach_set("loop_total", np.full(len(tris), 3))
    for kind in heap.parts:
        mesh.materials.append(look(kind))
        if kind == "glowfar":  # may have been made by the kit
            mesh.materials[-1].use_backface_culling = False
    mesh.polygons.foreach_set("material_index", slots)
    mesh.polygons.foreach_set("use_smooth", np.ones(len(tris), bool))
    mesh.update(calc_edges=True)
    layer = mesh.color_attributes.new(name="Color", type="FLOAT_COLOR", domain="CORNER")
    mesh.color_attributes.active_color = layer
    layer.data.foreach_set("color", np.hstack([np.clip(colors, 0, 1), np.ones((len(colors), 1))]).ravel())
    mesh.use_auto_smooth = True
    mesh.normals_split_custom_set(normals.tolist())
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = (at[0], -at[2], at[1])
    obj.rotation_euler = (0, 0, turned)
    if parent:
        obj.parent = parent
    print("model   %s: %d" % (name, len(tris)))
    return obj


def empty(name, at=(0, 0, 0), parent=None, turned=0.0):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.location = (at[0], -at[2], at[1])
    obj.rotation_euler = (0, 0, turned)
    obj.parent = parent
    return obj


# --- shapes ---

def dots(f, places, color, up=0.012, sides=8):
    """Round spots laid on a skin: places = [(x, y, z, radius)]; they are pulled onto it."""
    h = Heap()
    for x, y, z, r in places:
        p = A([[x, y, z]], float)
        for _ in range(12):
            p = p - slope(f, p) * np.clip(f(p), -0.08, 0.08)[:, None]
        n = slope(f, p)[0]
        a = np.cross(n, (0.0, 0.0, 1.0) if abs(n[2]) < 0.9 else (1.0, 0, 0))
        a /= np.linalg.norm(a)
        b = np.cross(n, a)
        ring = p + [r * (a * math.cos(TAU * i / sides) + b * math.sin(TAU * i / sides)) for i in range(sides)]
        v = np.concatenate([p, ring])
        for _ in range(4):
            v = v - slope(f, v) * np.clip(f(v), -0.08, 0.08)[:, None]
        n = slope(f, v)
        piece = Piece(v + n * up, A([(0, 1 + i, 1 + (i + 1) % sides) for i in range(sides)]), n, color)
        h.pieces(piece, field=f)
    return h


def lathe(profile, colors, around=14, wobble=None, kind="paint", shade=0.8):
    """Turned round Z from (radius, z) from below to the top; colors: one for every point of the profile or a function (a, k) -> colour."""
    v, c, f = [], [], []
    for k, (r, z) in enumerate(profile):
        for i in range(around):
            a = TAU * i / around
            q = r * (wobble(a, k) if wobble else 1.0)
            v.append((q * math.cos(a), q * math.sin(a), z))
            c.append(lin(colors(a, k) if callable(colors) else colors[k]))
    for k in range(len(profile) - 1):
        for i in range(around):
            j = (i + 1) % around
            f.append((k * around + i, k * around + j, (k + 1) * around + j, (k + 1) * around + i))
    return Heap().faces(v, f, A(c), kind, shade=shade if kind != "glow" else 0)


def frond(length, rise, droop, wide, teeth, low, high, sweep=0.5, fold=0.35, bare=0.12):
    """A leaf like a feather with notched edges, from (0, 0, 0) towards -Y. rise: how steep it starts, droop: how far its tip hangs down."""
    t = np.linspace(0, 1, teeth + 1)
    mid = np.stack([0 * t, -length * (t * math.cos(rise) ** 0.6), length * (t * math.sin(rise) - droop * t ** 2.2)], 1)
    v, c, n, f = [], [], [], []
    d = np.gradient(mid, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    for i, p in enumerate(mid):
        up = np.cross(A((-1.0, 0, 0)), d[i])
        v.append(p)
        n.append(up)
        c.append(mix(low, high, 0.15 + 0.5 * t[i]))
    for s in (-1, 1):
        k = len(v)
        v.append(mid[0] + A((s * wide * 0.25 * bare, 0, 0)))
        n.append(n[0])
        c.append(mix(low, high, 0.1))
        for i in range(teeth):
            a, up = (t[i] + 0.5 / teeth), n[i]
            w = wide * (math.sin(math.pi * min(1, (a + bare) / (1 + bare)) ** 0.8) ** 0.7)
            tip = mid[i] + A((s * w, 0, 0)) + d[i] * length / teeth * (1 + sweep) - up * w * fold
            w2 = w * 0.62 if i < teeth - 1 else 0.0
            notch = mid[i + 1] + A((s * w2, 0, 0)) - n[i + 1] * w2 * fold
            v += [tip, notch]
            side = up + A((s * 0.45, 0, 0))
            n += [side, side]
            c += [mix(low, high, 0.55 + 0.5 * a), mix(low, high, 0.10 + 0.4 * a)]
            j = k + i * 2  # the notch before, the tip, the notch behind
            f += [(i, j, j + 1), (i, j + 1, j + 2)] + ([(i, j + 2, i + 1)] if i < teeth - 1 else [])
    n = A(n)
    return Heap().faces(v, f, A(c), "paint_both", normals=n / np.linalg.norm(n, axis=1, keepdims=True))


def tuft(blades, tall, low, high, seed=1, wide=0.10, spread=0.5):
    """Grass: single triangles."""
    rnd = random.Random(seed)
    v, c, n, f = [], [], [], []
    for i in range(blades):
        a = TAU * i / blades + rnd.uniform(-0.3, 0.3)
        x, y = math.cos(a), math.sin(a)
        h = tall * rnd.uniform(0.65, 1.1)
        k = len(v)
        v += [(x * 0.06 - y * wide, y * 0.06 + x * wide, 0), (x * 0.06 + y * wide, y * 0.06 - x * wide, 0), (x * h * spread, y * h * spread, h)]
        n += [(x * 0.4, y * 0.4, 0.8)] * 3
        c += [lin(low), lin(low), lin(high)]
        f.append((k, k + 1, k + 2))
    return Heap().faces(v, f, A(c), "paint_both", normals=n)


def lump(size, color, dark, seed=1, around=9, rings=5, rough=0.12, flat=False, kind="paint", low=-0.1):
    """A rounded stone or bush standing on the ground: its lower half is missing."""
    rnd = random.Random(seed)
    waves = [(rnd.randint(2, 4), rnd.uniform(0, 6), rnd.uniform(0.4, 1)) for _ in range(3)]
    v, c, f = [], [], []
    for k in range(rings):
        b = low + (math.pi / 2 - low) * k / rings
        for i in range(around):
            a = TAU * (i + 0.5 * (k % 2)) / around
            r = 1 + rough * sum(w * math.sin(m * a + h + b * 2) for m, h, w in waves) / 1.5
            v.append((size[0] * r * math.cos(b) * math.cos(a), size[1] * r * math.cos(b) * math.sin(a), size[2] * r * math.sin(b)))
            c.append(mix(dark, color, 0.10 + 1.15 * math.sin(max(b, 0)) ** 0.8 + rnd.uniform(-0.08, 0.08)))
    v.append((0, 0, size[2]))
    c.append(lin(color))
    for k in range(rings - 1):
        for i in range(around):
            j = (i + 1) % around
            a, b, p, q = k * around + i, k * around + j, (k + 1) * around + i, (k + 1) * around + j
            f += [(a, b, p), (b, q, p)] if k % 2 == 0 else [(a, b, q), (a, q, p)]
    top = (rings - 1) * around
    f += [(top + i, top + (i + 1) % around, len(v) - 1) for i in range(around)]
    return Heap().faces(v, f, A(c), kind, flat=flat, shade=0.4)


def ringed(inner, outer, bands, around=48, kind="paint_both", thick=0.0):
    """The flat ring of a planet; bands: colours from inside to outside, hard edges."""
    h = Heap()
    for k, color in enumerate(bands):
        r0, r1 = (inner + (outer - inner) * q / len(bands) for q in (k, k + 1))
        v = [(r * math.cos(TAU * i / around), r * math.sin(TAU * i / around), 0) for r in (r0, r1) for i in range(around)]
        f = [(i, around + i, around + (i + 1) % around, (i + 1) % around) for i in range(around)]
        h.faces(v, f, [color] * len(v), kind)
    return h


def star(size, color, light, kind="glow", deep=0.32):
    """A chubby star that stands upright, front -Y."""
    v, c, f = [(0, -deep * size, 0), (0, deep * size, 0)], [lin(light), lin(light)], []
    for i in range(10):
        a = TAU * i / 10
        r = size * (1.0 if i % 2 == 0 else 0.52)
        v.append((r * math.sin(a), 0, r * math.cos(a)))
        c.append(lin(color))
    # blunt tips
    for i in range(10):
        j = (i + 1) % 10
        f += [(0, 2 + j, 2 + i), (1, 2 + i, 2 + j)]
    return Heap().faces(v, f, A(c), kind, shade=0)


# --- the world ---

def read(obj):
    """A part of the kit (kart_road.py) as a heap, with its colours and soft or hard edges."""
    mesh = obj.data
    mesh.calc_loop_triangles()
    mesh.calc_normals_split()
    m = len(mesh.loop_triangles)
    t, loops, slot = np.empty(m * 3, int), np.empty(m * 3, int), np.empty(m, int)
    mesh.loop_triangles.foreach_get("vertices", t)
    mesh.loop_triangles.foreach_get("loops", loops)
    mesh.loop_triangles.foreach_get("material_index", slot)
    v = np.empty(len(mesh.vertices) * 3)
    mesh.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3)
    if obj.matrix_world.translation.length or obj.location.length:
        v = v + A(obj.location)
    n = np.empty(len(mesh.loops) * 3)
    mesh.loops.foreach_get("normal", n)
    layer = mesh.color_attributes.active_color
    c = np.empty(len(layer.data) * 4)
    layer.data.foreach_get("color", c)
    c = c.reshape(-1, 4)[:, :3]
    c = c[t] if layer.domain == "POINT" else c[loops]
    return Heap().put(mesh.materials[0].name, v, t.reshape(-1, 3), n.reshape(-1, 3)[loops].reshape(-1, 3, 3), c.reshape(-1, 3, 3))


def one_kind(heap, kind):
    out = Heap()
    out.parts[kind] = sum(heap.parts.values(), [])
    return out


def wild(track, kind_="paint_both", **options):
    """A World of kart_road.py that also takes heaps: world.set(heap, (x, y, z), turn, size). Everything of a piece is one mesh with one two-sided material."""
    from kart_road import World

    class Wild(World):
        def __init__(self):
            super().__init__(track, **options)
            self.heaps = [Heap() for _ in range(self.pieces)]
            self.simple = [Heap() for _ in range(self.pieces)]
            self.shine = Heap()

        def set(self, heap, at, turn=0.0, size=1.0, s=None, tint=None, tilt=0.0, roll=0.0, low=None):
            """low: what stands there when the piece is far away: another heap, False = nothing, None = the same."""
            who = sys._getframe(1).f_code.co_name
            caller = sys._getframe(2).f_code.co_name if who == "set_" else who
            if caller not in ("mossy_barrier", "cane_barrier", "shell_barrier", "fence", "ramparts", "barrier", "glass", "deck", "hull", "belly", "bars", "fork") and not self.free:
                all_ = [v for parts in Heap().set(heap, at, turn, size, None, tilt, roll).parts.values() for v, *_ in parts]
                if all_ and self.dropped(caller, np.vstack(all_)[:, [0, 2, 1]] * A((1, 1, -1))):
                    return
            s = self.track.near(at[0], at[2])[0] if s is None else s
            for k, (one, homes) in enumerate(((heap, self.heaps), (heap if low is None else low, self.simple))):
                if not one:
                    continue
                self.tally[who + " low" * k] = self.tally.get(who + " low" * k, 0) + one.count()
                for kind, parts in Heap().set(one, at, turn, size, tint, tilt, roll).parts.items():
                    if not kind.startswith("glow"):
                        homes[self.piece(s)].parts.setdefault(kind_, []).extend(parts)
                    elif k == 0:
                        self.shine.parts.setdefault("glow", []).extend(parts)

        def distance(self, heap):
            """More things without light. They are drawn together with everything that glows: one draw call."""
            self.shine.set(heap)

        def check(self):
            super().check()
            for k, heap in enumerate(self.heaps + [self.shine]):
                for v, *_ in sum(heap.parts.values(), []):
                    gap, near, level = self.track.gaps(np.stack([v[:, 0], -v[:, 1]], 1))
                    bad = (gap < -0.03) & (v[:, 2] < self.track.y[near] + 6.0) & (v[:, 2] > self.track.y[near] - 0.05)
                    if bad.any():
                        i = int(np.argmin(np.where(bad, gap, 9)))
                        print("model   ERROR? heap %d on the road at (%.1f, %.1f, %.1f), s %d, gap %.1f" % (k, v[i][0], v[i][2], -v[i][1], near[i], gap[i]))

        def save(self, data):
            """Also prints how many triangles every function has put down."""
            self.second_roads()
            self.check()
            self.check = lambda: None
            for name, lists, heaps in (("Part", self.parts, self.heaps), ("Low", self.low, self.simple)):
                for k, parts in enumerate(lists):
                    for p in parts:
                        heaps[k].set(one_kind(read(p), kind_))
                        bpy.data.objects.remove(p)
                    lists[k] = []
                    if heaps[k].parts:
                        node("%s%d" % (name, k), heaps[k])
            for p in self.glow:
                self.shine.set(one_kind(read(p), "glow"))
                bpy.data.objects.remove(p)
            self.glow = []
            for p in self.far:
                self.shine.set(read(p))
                bpy.data.objects.remove(p)
            self.far = []
            if self.shine.parts:
                node("Far", one_kind(self.shine, "glowfar"))
            super().save(data)
    return Wild()
