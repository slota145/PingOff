"""What the four lands of the snowy trail share (docs/references/trail_lands.jpg, trail_scene.jpg): the ground with the path, streams, rocks and placing.
Models: assets/models/trail/<name>.glb, one mesh and one material each, painted like the things of floe_kit.py.
The plan is made in the axes of the GAME: x along the trail 0..40, z to the player (Blender y = -z); the middle of the path is way(x).
|z - way(x)| < 4.6 stays flat and empty: the game puts the prizes there. All lands meet at x = 0 and x = 40 with the same ground."""
import json
import math
import os
import random
import sys

import bmesh
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import floe_north  # noqa: E402
from floe_kit import M, SNOW, put  # noqa: E402
from floe_north import LOGS, PLANKS, TAU, done, lantern, mark, soft, turned  # noqa: E402
from shapes import OUT, _object, blob, export, join, linear, material, reset, tube  # noqa: E402
from slide_kit import bpy, log  # noqa: E402

LONG, BACK, FRONT, EMPTY = 40.0, -18.0, 12.0, 4.6
ICE0, ICE1, ICE2 = ("tice0", "#a4d8f2"), ("tice1", "#8cc8ea"), ("tice2", "#c3e8fa")
SNOWY = {"snow": "#eff5ff", "shade": "#bfd4f3", "path": "#a3cdeb", "edge": "#7fb2dc", "lip": "#9fc3e6", "bank": "#ffffff", "far": "#c3cdee"}


def way(x):
    return 2.4 * math.sin(TAU * x / 20)


def smooth(k):
    k = min(1.0, max(0.0, k))
    return k * k * (3 - 2 * k)


def mix(a, b, k):
    return np.array(a) * (1 - k) + np.array(b) * k


def build(models):
    os.makedirs(os.path.join(OUT, "trail"), exist_ok=True)
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for name in names or models:
        reset()
        random.seed(5)
        obj = models[name]()
        obj.name = obj.data.name = name
        while obj.data.uv_layers:  # painted with vertex colours only: a third of the size to download
            obj.data.uv_layers.remove(obj.data.uv_layers[0])
        export("trail/" + name)


def note(key, what):
    """Keeps a part of lands.json (things that move, places of steam) without touching the rest."""
    path = os.path.join(OUT, "trail", "lands.json")
    own = json.load(open(path)) if os.path.exists(path) else {}
    where = own
    *upper, last = key.split("/")
    for k in upper:
        where = where.setdefault(k, {})
    where[last] = what
    with open(path, "w") as f:
        json.dump(own, f, indent=1, sort_keys=True)
        f.write("\n")


def wave(x, z, seed=0.0):
    """Soft spots, -1..1."""
    return (math.sin(x * 0.9 + z * 0.35 + seed) + math.sin(z * 0.8 - x * 0.4 + seed * 2.1) + math.sin(x * 0.37 + z * 1.3 + seed * 0.7)) / 3


class Land:
    """Things are added at places of the game; the ground is made last, with dips under the water and soft shadows under the things."""

    def __init__(self, colors, hills=None, spots=0.5, seed=0.0):
        self.colors = {k: np.array(linear(v)) for k, v in {**SNOWY, **colors}.items()}
        self.common = {k: np.array(linear(v)) for k, v in SNOWY.items()}
        self.hills, self.spots, self.seed = hills, spots, seed
        self.parts, self.dips, self.shadows, self.cache = [], [], [], {}

    def height(self, x, z):
        far = 3.1 * smooth((-z - 8.5) / 9.5)
        near = smooth(min(x, LONG - x) / 4.0)
        return far + (near * max(-far, self.hills(x, z)) if self.hills and abs(z - way(x)) > EMPTY else 0.0)

    def add(self, thing, x, z, turn=0.0, size=1.0, shadow=0.0, up=0.0, dark=0.42):
        """A finished model (or its maker, then it is made only once) stands on the ground at (x, z)."""
        if callable(thing):
            if thing not in self.cache:
                self.cache[thing] = thing()
                self.cache[thing].hide_set(True)
            old = self.cache[thing]
            thing = bpy.data.objects.new("copy", old.data.copy())
            bpy.context.collection.objects.link(thing)
        put(thing, (x, -z, self.height(x, z) + up), turn, size)
        self.parts.append(thing)
        if shadow:
            self.shadows.append((x, z, shadow, dark))
        return thing

    def raw(self, name, parts, **more):
        """Parts made where they belong already (Blender axes)."""
        obj = done(name, parts, 0.0, **more)
        self.parts.append(obj)
        return obj

    def dip(self, line, wide, deep=0.95):
        self.dips.append((np.array(line, float), wide, deep))

    def sunk(self, x, z):
        most = 0.0
        for line, wide, deep in self.dips:
            w = np.broadcast_to(np.asarray(wide, float), len(line))
            d = np.hypot(line[:, 0] - x, line[:, 1] - z) - w
            most = max(most, deep * (1 - smooth((float(d.min()) - 0.42) / 0.36)))
        return most

    def channel(self, points, wide, colors, deep=0.38, flat_end=0.0, steps=5, lip=0.17, name="channel"):
        """A stream from the far edge of the land to a round end: water, a wall and a soft lip. colors: middle, water, edge, wall, lip, outer (hex),
        names that begin with * shine. wide: half the width at each point."""
        pts = [np.array(p, float) for p in points]
        line, ws = [], []
        for i in range(len(pts) - 1):
            q = [pts[min(max(i + k, 0), len(pts) - 1)] for k in (-1, 0, 1, 2)]
            for k in range(steps):
                t = k / steps
                line.append(0.5 * (2 * q[1] + (q[2] - q[0]) * t + (2 * q[0] - 5 * q[1] + 4 * q[2] - q[3]) * t * t + (3 * q[1] - q[0] - 3 * q[2] + q[3]) * t ** 3))
                ws.append(wide[i] + (wide[i + 1] - wide[i]) * t)
        line.append(pts[-1])
        ws.append(wide[-1])
        n = len(line)
        ways = [line[min(i + 1, n - 1)] - line[max(i - 1, 0)] for i in range(n)]
        ways = [w / np.linalg.norm(w) for w in ways]
        round_ = [(i, np.array((-ways[i][1], ways[i][0]))) for i in range(n)]
        a0 = math.atan2(round_[-1][1][1], round_[-1][1][0])
        fan = [(n - 1, np.array((math.cos(a0 - math.pi * k / 9), math.sin(a0 - math.pi * k / 9)))) for k in range(1, 9)]
        rim = round_ + fan + [(i, -v) for i, v in reversed(round_)]
        columns = ((-1.0, -deep, 0), (-0.5, -deep, 1), (-0.10, -deep, 2), (-0.05, -deep * 0.9, 3), (0.03, 0.0, 3), (0.10, lip * 0.75, 4), (0.42, lip, 4), (0.80, lip * 0.55, 4), (1.25, 0.012, 5))
        verts, paint = [], []
        cs = [(linear(c.strip("*")), 0.85 if c[0] == "*" else 0.0) for c in colors]
        for j, (i, v) in enumerate(rim):
            w = ws[i] * (1 + 0.10 * math.sin(j * 1.1) * (0 < i < n - 1))
            base = self.height(*line[i])
            for off, h, c in columns:
                r = w * (1 + off) if off < -0.2 else w + off
                p = line[i] + v * max(r, 0.0)
                near = smooth(min(p[0], LONG - p[0]) / 2.0)
                ground = self.height(p[0], p[1])
                y = (base if off < 0 else ground) + h
                if off < 0:
                    y = min(y, ground + h + 0.25)
                verts.append((p[0], -max(BACK, min(FRONT, p[1])), y))
                own, shine = cs[c]
                if off >= 0.03 and c != 3:
                    own = self.paint_of(p[0], p[1])[0] if c == 5 else mix(self.colors["snow"], own, max(near, 0.5))
                paint.append((*own, shine))
        m = len(columns)
        faces = [(j * m + k, (j + 1) * m + k, (j + 1) * m + k + 1, j * m + k + 1) for j in range(len(rim) - 1) for k in range(m - 1)]
        obj = _object(name, verts, faces, M(SNOW))
        if sum(p.normal.z for p in obj.data.polygons) < 0:
            obj.data.flip_normals()
        painted(obj, paint)
        self.parts.append(obj)
        self.dip(line, ws)
        return line, ws

    def paint_of(self, x, z, row=None):
        d = abs(z - way(x)) if row is None else abs(row)
        near = smooth(min(x, LONG - x) / 3.0)
        out = []
        for c, own in ((self.common, 0), (self.colors, 1)):
            if d <= 1.15:
                col = mix(c["path"], c["bank"], 0.10 + 0.10 * wave(x * 2.2, z * 2.2, 1.0))
            elif d <= 1.45:
                col = c["edge"]
            elif d <= 1.60:
                col = c["lip"]
            elif d <= 2.3:
                col = c["bank"]
            else:
                k = smooth(0.5 + 0.9 * wave(x, z, self.seed * own)) * (self.spots if own else 0.5)
                col = mix(c["snow"], c["shade"], k)
                far = smooth((-z - 11.0) / 7.0) * 0.8
                col = mix(col, c["far"], far)
            out.append(col)
        return mix(out[0], out[1], near), near

    def ground(self, columns=80):
        spots = self.shadows + [(1.5 + 1.9 * i, way(1.5 + 1.9 * i), 0.80, 0.30) for i in range(20)]  # under the stones of the game too
        inner = (0.6, 1.1, 1.42, 1.57, 1.78, 2.1, 2.7, 3.6, 4.6)
        rows = [(-1, k / 22) for k in range(22, 0, -1)] + [(0, -d) for d in reversed(inner)] + [(0, 0.0)] + [(0, d) for d in inner] + [(1, k / 9) for k in range(1, 10)]
        verts, paint = [], []
        lift = {1.57: 0.07, 1.78: 0.14, 2.1: 0.11, 2.7: 0.03}
        for side, d in rows:
            for i in range(columns + 1):
                x = LONG * i / columns
                mid = way(x)
                if side:
                    a, b = (mid - EMPTY, BACK) if side < 0 else (mid + EMPTY, FRONT)
                    z, row, h = a + (b - a) * d, None, 0.0
                else:
                    row, near = d, max(0.0, 1 - abs(abs(d) - 1.6) / 0.6)
                    s = 0.0 if d < 0 else 1.7
                    z = mid + d + math.copysign(near, d) * (0.11 * math.sin(TAU * x / 40 * 13 + s) + 0.07 * math.sin(TAU * x / 40 * 23 + s * 2))
                    h = lift.get(abs(d), 0.0) * (1 + 0.25 * math.sin(TAU * x / 40 * 9 + s))
                y = self.height(x, z) + h - self.sunk(x, z)
                c, _ = self.paint_of(x, z, row)
                dark = 0.0
                for sx, sz, r, k in spots:
                    q = math.hypot(x - sx - 0.25 * r, z - sz - 0.10 * r) / r
                    if q < 1.6:
                        dark = max(dark, k * (1 - smooth((q - 0.45) / 1.1)))
                c = np.array(c) * (1 - dark * np.array((1.0, 0.86, 0.62)))
                verts.append((x, -z, y))
                paint.append((*c, 0.0))
        n = columns + 1
        faces = [(j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1, j * n + i + 1) for j in range(len(rows) - 1) for i in range(columns)]
        obj = _object("ground", verts, faces, M(SNOW))
        for v, c in zip(obj.data.vertices, paint):  # slopes turn blue, as on every snow of the game
            up = 0.5 + 0.5 * v.normal.z
            k = min(1.0, (1 - up) * 3.0)
            c = list(c)
            paint[v.index] = (c[0] * (1 - 0.30 * k), c[1] * (1 - 0.22 * k), c[2] * (1 - 0.07 * k), 0.0)
        return painted(obj, paint)

    def finish(self):
        parts = [self.ground()] + self.parts
        for old in self.cache.values():
            bpy.data.objects.remove(old)
        join(parts[0], parts[1:])
        obj = parts[0]
        obj.data.color_attributes.active_color = obj.data.color_attributes["Color"]
        for p in obj.data.polygons:
            p.material_index = 0
        obj.data.materials.clear()
        obj.data.materials.append(material("paint", "#ffffff", 0.9))
        low = [min(v.co[k] for v in obj.data.vertices) for k in range(3)]
        high = [max(v.co[k] for v in obj.data.vertices) for k in range(3)]
        print("model   box", [round(v, 2) for v in low], [round(v, 2) for v in high])
        guard(obj)
        return obj


def guard(obj):
    """Nothing may stand in the empty strip along the path or be tall in front of it."""
    bad = {}
    for v in obj.data.vertices:
        x, z, y = v.co.x, -v.co.y, v.co.z
        d = z - way(min(max(x, 0), LONG))
        if abs(d) < EMPTY - 0.1 and y > 0.25:
            bad[(round(x), round(z))] = round(y, 1)
        if d > EMPTY and y > 1.15:
            bad[(round(x), round(z), "front")] = round(y, 1)
    if bad:
        print("model   IN THE WAY:", dict(list(bad.items())[:12]))


def painted(obj, paint):
    mesh = obj.data
    layer = mesh.color_attributes.new(name="Color", type="FLOAT_COLOR", domain="POINT")
    layer.data.foreach_set("color", np.clip(np.array(paint, np.float32), 0, 1).ravel())
    mesh.color_attributes.active_color = layer
    mesh.materials.clear()
    mesh.materials.append(material("paint", "#ffffff", 0.9))
    return obj


# --- things of more than one land ---

fir = floe_north.fir(4.8, ((1.70, 0.72, 2.40, 12), (1.38, 1.68, 3.25, 12), (1.03, 2.58, 4.05, 9), (0.70, 3.40, 5.0, 6)), 0.26)


def far_fir():
    """For the slope at the back: three floors, 200 triangles."""
    return floe_north.fir(2.8, ((1.16, 0.42, 1.55, 9), (0.86, 1.12, 2.22, 9), (0.56, 1.78, 3.05, 6)), 0.15)()


def split(part):
    form = bmesh.new()
    form.from_mesh(part.data)
    bmesh.ops.split_edges(form, edges=form.edges)
    form.to_mesh(part.data)
    form.free()
    return part


def crag(r, tall, what, seed=0, n=9, cap=1.0, crack=None):
    """A rock like a stump with flat sides and a thick soft cap of snow. crack: colour of the glow in one of its folds."""
    rnd = random.Random(seed)
    wob = [rnd.uniform(0.90, 1.12) * (1.0 if i % 2 else 0.90) for i in range(n)]
    shift = rnd.uniform(0, TAU)
    rows = ((1.26, -0.4), (1.16, 0.14 * tall), (1.02, 0.58 * tall), (0.78, tall))
    lean = (rnd.uniform(-0.10, 0.10) * tall, rnd.uniform(-0.06, 0.06) * tall)

    def at(i, k, z):
        a = TAU * i / n + shift
        return (r * k * wob[i % n] * math.cos(a) + lean[0] * max(z, 0) / tall, r * k * wob[i % n] * math.sin(a) + lean[1] * max(z, 0) / tall, z)
    verts, faces, shade = [], [], []
    for i in range(n):
        for j in range(3):
            b = len(verts)
            verts += [at(i, *rows[j]), at(i + 1, *rows[j]), at(i + 1, *rows[j + 1]), at(i, *rows[j + 1])]
            faces.append((b, b + 1, b + 2, b + 3))
            tone = 0.20 * ((i * 5 + seed) % 4) / 3
            shade += [tone + 0.22 * (j == 0)] * 2 + [tone - 0.10 * (j == 2)] * 2
    body = _object("crag", verts, faces, M(what))
    body.data.attributes.new("shade", "FLOAT", "POINT").data.foreach_set("value", shade)
    parts = [body]
    if cap:
        m = n * 2
        rim = []
        f = rnd.uniform(0, 6)
        drop = [0.16 + 0.15 * math.sin(3 * TAU * i / m + f) + 0.10 * math.sin(5 * TAU * i / m + 2 * f) for i in range(m)]
        for k, h in ((0.90, -0.10), (1.10, -0.26), (1.18, 0.02), (1.02, 0.30), (0.58, 0.48)):
            for i in range(m):
                q = (wob[i // 2] + wob[((i + 1) // 2) % n]) / 2
                hang = drop[i] if k == 1.10 else drop[i] * 0.5 if k == 1.18 else 0.0
                a = TAU * i / m + shift
                rim.append((r * 0.84 * k * q * math.cos(a) + lean[0], r * 0.84 * k * q * math.sin(a) + lean[1], tall + (h - hang) * min(1.0, r) * cap))
        rim.append((*lean, tall + 0.54 * min(1.0, r) * cap))
        faces = [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(4) for i in range(m)] + [(4 * m + i, 4 * m + (i + 1) % m, 5 * m) for i in range(m)]
        parts.append(mark(_object("cap", rim, faces, M(SNOW)), "shade", lambda p: 0.10 if p.z < tall else 0.0))
    if crack:
        i = 1
        line = [np.mean([at(i, k, z), at(i + 1, k, z)], axis=0) * (1.03, 1.03, 1) + (s * 0.12 * r, s * 0.05 * r, 0) for k, z, s in ((1.0, 0.45 * tall, 0), (0.94, 0.60 * tall, 1), (0.89, 0.74 * tall, -0.4), (0.84, 0.88 * tall, 0.5))]
        parts.append(tube("crack", [tuple(p) for p in line], [0.02, 0.07 * r, 0.09 * r, 0.03], M(crack), around=4, steps=1))
    return done("crag", parts, 0.25)


def boulder(r, what, seed=0, snowy=True):
    """A small rock, 60 triangles, with snow on it."""
    rnd = random.Random(seed)
    form = bmesh.new()
    for i in range(7):
        a = TAU * i / 7 + rnd.uniform(-0.2, 0.2)
        for q, z in ((1.0, -0.2), (0.95, 0.3), (0.62, 0.62 + rnd.uniform(-0.08, 0.08))):
            form.verts.new((r * q * math.cos(a) * 1.15, r * q * math.sin(a) * 0.9, r * z))
    bmesh.ops.convex_hull(form, input=form.verts)
    bmesh.ops.split_edges(form, edges=form.edges)
    mesh = bpy.data.meshes.new("boulder")
    form.to_mesh(mesh)
    form.free()
    mesh.materials.append(M(what))
    obj = bpy.data.objects.new("boulder", mesh)
    bpy.context.collection.objects.link(obj)
    parts = [obj]
    if snowy:
        parts.append(turned([(0.86 * r, 0.42 * r), (0.90 * r, 0.56 * r), (0.62 * r, 0.80 * r), (0.0, 0.90 * r)], SNOW, 10, 0.12, 4))
        put(parts[-1], (0, 0, 0), 0, (1.12, 0.90, 1))
    return done("boulder", parts, 0.3)


def lantern_post():
    """A wooden post with an arm and a lamp on it, as in trail_scene.jpg; the arm looks to +X."""
    parts = [soft((0.24, 0.24, 3.2), (0, 0, 1.2), LOGS[1], 0.06), soft((1.25, 0.17, 0.17), (0.42, 0, 2.48), LOGS[0], 0.05), log((0.08, 0, 1.92), (0.56, 0, 2.42), 0.07, LOGS[2], 5)]
    parts += [blob("cap", (0.20, 0.20, 0.13), (0, 0, 2.82), M(SNOW), around=8, rings=4), blob("cap", (0.36, 0.12, 0.08), (0.62, 0, 2.58), M(SNOW), around=7, rings=4)]
    parts += lantern((0.86, 0, 1.38), 1.35)
    parts += [log((0.86, 0, 2.14), (0.86, 0, 2.44), 0.03, ("iron", "#4a4a5c"), 4), turned([(0.46, -0.06), (0.32, 0.10), (0.08, 0.17)], SNOW, 8)]
    return done("lantern_post", parts)


def short_fence():
    parts = []
    for x in (-0.95, 0.95):
        parts += [soft((0.20, 0.20, 1.25), (x, 0, 0.28), LOGS[1], 0.05), blob("cap", (0.17, 0.17, 0.11), (x, 0, 0.92), M(SNOW), around=7, rings=4), put(turned([(0.34, -0.05), (0.22, 0.07), (0.05, 0.12)], SNOW, 6), (x, 0, 0))]
    for z, k in ((0.62, 0), (0.30, 1)):
        parts.append(soft((2.15, 0.10, 0.17), (0, -0.02, z), PLANKS[k], 0.04, roll=0.03 * (1 - 2 * k)))
        parts.append(blob("snow", (0.62, 0.06, 0.045), (-0.1 + 0.2 * k, -0.02, z + 0.09), M(SNOW), around=5, rings=4))
    return done("short_fence", parts)


def bridge(long_=4.2, wide=1.9, rise=0.55, planks=None, posts=None, cap=SNOW, rail=0.62):
    """A humped bridge along X. planks: colours of the boards; posts: colour of the posts and the rails; cap: snow on the posts, or None."""
    planks, posts = planks or PLANKS, posts or LOGS
    n = 9

    def top(x):
        return 0.10 + rise * (1 - (2 * x / long_) ** 2)
    parts = []
    for i in range(n):
        x = -long_ / 2 + long_ * (i + 0.5) / n
        slope = math.atan2(top(x + 0.1) - top(x - 0.1), 0.2)
        parts.append(soft((long_ / n + 0.02, wide, 0.16), (x, 0, top(x) + 0.02), planks[i % len(planks)], 0.04, roll=-slope))
    for s in (-1, 1):
        y = s * wide / 2
        parts.append(tube("beam", [(x, y, top(x) - 0.10) for x in np.linspace(-long_ / 2, long_ / 2, 7)], 0.13, M(posts[1]), around=5, steps=1))
        for x in (-long_ / 2 + 0.1, 0.0, long_ / 2 - 0.1):
            parts.append(soft((0.22, 0.22, rail + 0.55), (x, y, top(x) + rail / 2 - 0.10), posts[0], 0.05))
            if cap:
                parts.append(blob("cap", (0.18, 0.18, 0.11), (x, y, top(x) + rail + 0.19), M(cap), around=7, rings=4))
        parts.append(tube("rail", [(x, y, top(x) + rail) for x in np.linspace(-long_ / 2 + 0.1, long_ / 2 - 0.1, 7)], 0.075, M(posts[2 % len(posts)]), around=5, steps=1))
        if cap:
            parts.append(tube("snow", [(x, y, top(x) + rail + 0.07) for x in np.linspace(-long_ / 2 + 0.5, long_ / 2 - 0.5, 7)], [0.02, 0.06, 0.05, 0.02, 0.06, 0.06, 0.02], M(cap), around=5, steps=1))
    return done("bridge", parts, 0.1)


def tuft(what=("grass", "#8fa3b5"), n=5):
    parts = []
    for i in range(n):
        a = TAU * i / n
        parts.append(_object("blade", [(0.05 * math.cos(a + 1.5), 0.05 * math.sin(a + 1.5), 0), (-0.05 * math.cos(a + 1.5), -0.05 * math.sin(a + 1.5), 0), (0.20 * math.cos(a), 0.20 * math.sin(a), 0.32 + 0.1 * (i % 2))], [(0, 1, 2), (2, 1, 0)], M(what)))
    return done("tuft", parts, 0.0)


def garland(a, b, sag, kinds, hang, thick=0.022, rope=("wire", "#4c5a68")):
    """A line from a to b (Blender axes) with things on it: hang(point, slope angle, kind) -> parts."""
    a, b = np.array(a, float), np.array(b, float)

    def at(t):
        return a + (b - a) * t - (0, 0, sag * 4 * t * (1 - t))
    parts = [tube("line", [tuple(at(t)) for t in np.linspace(0, 1, 8)], thick, M(rope), around=3, steps=1)]
    n = len(kinds)
    for i, kind in enumerate(kinds):
        parts += hang(at((i + 0.5) / n), kind)
    return parts


def little_flag(way_, r=0.17, long_=0.42):
    def hang(p, what):
        tri = [tuple(p - np.array(way_) * r), tuple(p + np.array(way_) * r), (p[0], p[1], p[2] - long_)]
        return [mark(_object("flag", tri + tri, [(0, 1, 2), (5, 4, 3)], M(what)), "alpha", lambda q, low=p[2] - long_ * 0.8: 0.3 if q.z < low else 0.0)]
    return hang


def gate_turn():
    """Gates are made with their width along X and turned here once: across the path at x = 39.6, turned a little towards the camera (4 m wide inside)."""
    return math.radians(35)


def gate_place(obj):
    put(obj, (0, 0, 0), gate_turn())
    return obj
