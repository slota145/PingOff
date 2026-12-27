"""The south of the island of "the last one on the floe" (docs/references/floe_map.jpg): the land of sweets and the bay of the pirates; the cave of
crystals and the sea are in floe_south_2.py. The points are painted with the tools of the furniture (furniture_kit.py), whole() makes one mesh with
one material of the parts, as floe_kit.py wants it. Sizes: FloeLayout.KINDS; here x is x of the game and -y is z.
Usage: tools/blender/build.sh "floe_south.py [name ...]" """
import math
import os
import random
import sys

import bmesh
import numpy as np
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
import arena  # noqa: E402
from arena import SNOW, TAU, smooth  # noqa: E402
from floe_kit import TINT, build  # noqa: E402
from slide_paint import ball, blob, box, dye, facing, look, made, mesh_of, mix, place, rope, sheet, slab, stick, turned  # noqa: E402

SPRINKLES = ("#f2647a", "#5cb8ea", "#ffd152", "#6fcf74", "#b487e0", "#ff9d52")
SPONGE, CREAM, ICING, PINK = "#ffc970", "#ff9fc0", "#fff6f2", "#ff9cc4"
WAFER, WAFER_DARK, CHERRY, DUSK = "#eab868", "#c4873a", "#ee3a56", "#a0609c"
RED_WHITE = ("#fffaf8", "#ee3f55")
WOOD, WOOD_DARK, WOOD_LIGHT, ROPE = "#a86f40", "#74462a", "#cf9c62", "#cda66d"
SAIL, NAVY, GOLD, IRON = "#f4e6cb", "#2f4a86", "#ffc83d", "#4f5870"


# --- one mesh of all parts ---

def marked(o, alpha):
    """Every point of a painted part gets this alpha (TINT, or how much it moves in the wind: a number up to 0.5 or a function of the point)."""
    dye(o)
    layer = o.data.color_attributes["Color"]
    for loop in o.data.loops:
        layer.data[loop.index].color[3] = alpha(o.data.vertices[loop.vertex_index].co) if callable(alpha) else alpha
    o["marked"] = True
    return o


def whole(name, parts):
    """Joins painted parts; what glows gets the alpha that shines, all the rest 0."""
    for o in parts:
        if "marked" not in o:
            dye(o)
            kinds = [m.name for m in o.data.materials]
            layer = o.data.color_attributes["Color"]
            for p in o.data.polygons:
                for k in p.loop_indices:
                    layer.data[k].color[3] = 0.9 if kinds[p.material_index] == "paint_glow" else 0.0
    if os.environ.get("TALLY"):  # which kinds of parts cost most
        count = {}
        for o in parts:
            key = o.name.split(".")[0]
            count[key] = count.get(key, 0) + sum(len(p.vertices) - 2 for p in o.data.polygons)
        print("model  ", sorted(count.items(), key=lambda q: -q[1]))
    obj = made(name, parts)
    mesh = obj.data
    for p in mesh.polygons:
        p.material_index = 0
    mesh.materials.clear()
    mesh.materials.append(shapes.material("paint", "#ffffff", 0.9))
    mesh.color_attributes.active_color = mesh.color_attributes["Color"]
    return obj


def sweet(o, low=0.0, high=1.0, much=0.30):
    """Painted light of the sweets: pink in the shade, nearly white above."""
    return dye(o, lambda p, n, c: mix(mix(c, DUSK, much * max(0.0, 0.25 - n.z) + 0.5 * much * (1 - smooth(low, high, p.z))), "#ffffff", 0.20 * max(0.0, n.z)))


def candy(*points, **more):
    """The cane of the arenas; its ends far from the middle of the model look outside too."""
    o = arena.candy(*points, **more)
    b = bmesh.new()
    b.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(o.data)
    b.free()
    return o


def scaled(x, y, z=1.0):
    return Matrix.Diagonal((x, y, z, 1.0))


def lump(size, at, around=10, rings=2, color=SNOW, low="#b9d3ec", rot=(0, 0, 0), sink=0.0):
    """The upper half of a soft heap, open below; sink = how far its edge goes under the ground."""
    def point(u, v):
        t = math.pi / 2 * v
        q = math.cos(t) if v < 0.99 else 0.0
        return size[0] * q * math.cos(TAU * u), size[1] * q * math.sin(TAU * u), size[2] * math.sin(t) - (sink if v == 0 else 0.0)
    o = facing(sheet("lump", point, around, rings, look(color), closed=True), (0, 0, 1))
    dye(o, lambda p, n, c: mix(c, low, 0.75 * (1 - smooth(0.0, size[2] * 0.75, p.z)) + 0.15 * max(0.0, n.x)))
    return place(o, at, rot)


# --- sweets ---

def icing(at, r, drop, color=ICING, seed=1, drips=9, dome=0.07, hole=0.0):
    """Icing on something round that runs down over the edge in tongues of different length; hole: no icing in the middle, where the next floor stands."""
    rnd = random.Random(seed)
    long_ = [rnd.uniform(0.45, 1.0) for _ in range(drips)]
    around = drips * 4
    x, y, h = at
    rows = [(hole, dome), (0.90, dome), (1.0, dome * 0.2), (1.038, -0.3), (0.99, -1.0)]

    def point(u, k):
        i = round(u * around)
        u += (0.0, -0.42, 0.0, 0.42)[i % 4] / around  # broad tongues, narrow gaps
        q, z = rows[round(k * 4)]
        tongue = (0.0, 0.85, 1.0, 0.80)[i % 4] * long_[(i // 4) % drips] + 0.14
        return (x + q * r * math.cos(TAU * u), y + q * r * math.sin(TAU * u), h + (z if z > 0 else z * drop * tongue))
    o = facing(sheet("icing", point, around, 4, look(color), closed=True), (0, 0, 1))
    return dye(o, lambda p, n, c: mix(mix(c, DUSK, 0.16 * smooth(0.0, drop * 1.3, h - p.z)), "#ffffff", 0.35 * max(0.0, n.z)))


def dots(count, at, long, seed=1):
    """Sprinkles as flat leaves of two triangles. at(rnd) -> point, normal."""
    rnd = random.Random(seed)
    parts = []
    for k in range(count):
        p, n = (np.array(q, float) for q in at(rnd))
        n /= np.linalg.norm(n)
        d = np.cross(n, (rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))
        d /= np.linalg.norm(d)
        s = np.cross(n, d) * long * 0.19
        d = d * long / 2
        parts.append(dye(facing(mesh_of("dot", [tuple(p + n * 0.02 + q) for q in (-d - s, d - s, d + s, -d + s)], [(0, 1, 2, 3)], look(SPRINKLES[k % len(SPRINKLES)])), n)))
    return parts


def around_on(r0, r1, z):
    def at(rnd):
        a, q = rnd.uniform(0, TAU), rnd.uniform(r0, r1)
        return (q * math.cos(a), q * math.sin(a), z), (0, 0, 1)
    return at


def cherry(at, r):
    x, y, z = at
    return [dye(ball((x, y, z + r * 0.8), r, CHERRY, around=7, rings=5), lambda p, n, c: mix(mix(c, "#ffffff", 0.75 * smooth(0.80, 0.98, float(np.dot(n, (-0.45, -0.5, 0.74))))), "#8a1030", 0.4 * max(0.0, -n.z))),
            rope([(x, y, z + r * 1.6), (x + r * 0.2, y, z + r * 2.4), (x + r * 0.8, y, z + r * 3.0)], r * 0.10, "#5f8a34", around=4, steps=1)]


def puff(at, r, high, color):
    o = sheet("puff", lambda u, v: (lambda q: (at[0] + r * q[0] * math.cos(TAU * u), at[1] + r * q[0] * math.sin(TAU * u), at[2] + high * q[1]))(((1.0, 0.0), (0.92, 0.38), (0.45, 0.62), (0.0, 1.0))[round(v * 3)]), 6, 3, look(color), closed=True)
    return sweet(facing(o, (0, 0, 1)), at[2] - 0.6, at[2] + high)


def drift(r, high=0.22, around=12, sink=0.25):
    """The snow of this land round the foot of a thing."""
    return lump((r, r, high), (0, 0, 0), around, 2, "#fff0f6", "#f2bcd6", sink=sink)


def cake():
    """The landmark: three floors of sponge with cream between, icing that runs down, a door of candy, a strawberry with candles on top."""
    parts = [drift(5.5, 0.35, around=26)]
    floors = ((4.6, 0.0, 2.6, "#ffc6da", 14, 1.5), (3.2, 2.6, 5.0, ICING, 11, 1.25), (1.9, 5.0, 7.0, PINK, 8, 1.0))
    for i, (r, z0, z1, ice, drips, drop) in enumerate(floors):
        n = (32, 26, 18)[i]
        h = z1 - z0
        inner = floors[i + 1][0] - 0.1 if i < 2 else 0.0
        for a, b, c, out in ((-0.4 if i == 0 else 0.0, h * 0.36, SPONGE, 0.975), (h * 0.36, h * 0.54, CREAM if i != 1 else "#fff0da", 1.0), (h * 0.54, h, SPONGE, 0.975)):
            # the sponge meets the cream at its edge: no slits
            wide = lambda v: 1.0 if out < 1 and (v > 0.5) == (a < h * 0.3) else out  # noqa: E731
            o = facing(sheet("sponge", lambda u, v: (r * wide(v) * math.cos(TAU * u), r * wide(v) * math.sin(TAU * u), z0 + a + (b - a) * v), n, 1, look(c), closed=True), (0, -1, 0))
            if sum(p.normal.x * p.center.x + p.normal.y * p.center.y for p in o.data.polygons) < 0:
                o.data.flip_normals()
            crumb = c == SPONGE
            parts.append(dye(o, lambda p, m, q: mix(mix(q, "#c98444" if crumb else DUSK, 0.42 * (1 - smooth(z0 - 0.2, z0 + h * 0.8, p.z))), "#ffe0a0" if crumb else "#ffffff", 0.35 * (crumb and math.sin(37 * p.x + 11 * p.z) * math.sin(29 * p.y) > 0.15))))
        parts.append(icing((0, 0, z1), r, drop, ice, i + 3, drips, 0.07, inner / r))
        if i < 2:  # whipped cream along the wall of the next floor, a cherry on every third
            q = floors[i + 1][0] + 0.34
            m = (16, 10)[i]
            for k in range(m):
                a = TAU * (k + 0.5) / m
                at = (q * math.cos(a), q * math.sin(a), z1 + 0.03)
                if k % 3 == 0:
                    parts += [puff(at, 0.36, 0.42, ICING if i == 0 else CREAM)] + cherry((at[0], at[1], at[2] + 0.22), 0.24)[:1]
                else:
                    parts.append(puff(at, 0.36, 0.55, ICING if i == 0 else CREAM))
            parts += dots((44, 26)[i], around_on(q + 0.35, r * 0.97, z1 + 0.09), 0.36, i + 2)
        # sprinkles that slid down with the icing
        parts += dots((20, 14, 8)[i], lambda rnd: (lambda a: ((r * 1.04 * math.cos(a), r * 1.04 * math.sin(a), z1 - rnd.uniform(0.12, 0.40)), (math.cos(a), math.sin(a), 0)))(rnd.uniform(0, TAU)), 0.34, i + 7)
    for k in range(13):  # sweets round its foot, not before the door
        a = -math.pi / 2 + TAU * (k + 1.1) / 15.2
        c = ("#ff8fb0", "#8fd0ff", "#ffd45c", "#8fe08c", "#c9a0f5")[k % 5]
        parts.append(lump((0.46, 0.46, 0.62), (4.8 * math.cos(a), 4.8 * math.sin(a), 0.05), 8, 2, c, "#8a5a9a", sink=0.25))
    # the door
    line = [(-0.72, 0.0)] + [(-0.72 * math.cos(a), 1.05 + 0.72 * math.sin(a)) for a in np.linspace(0, math.pi, 8)] + [(0.72, 0.0)]
    parts.append(dye(slab([(x, z) for x, z in reversed(line)], -4.66, -4.2, "#8a4f32"), lambda p, n, c: mix(c, "#5e321f", 0.5 * (math.sin(9 * p.x) > 0.2))))
    parts += [candy([(x * 1.16, -4.66, z if z == 0 else z + 0.04) for x, z in line], 0.18, around=6, rows=16, colors=("#fff3f6", "#ff6f9c")), ball((0.42, -4.72, 0.85), 0.08, GOLD, around=6, rings=4)]
    heart = [(0, -0.30), (0.30, 0.02), (0.28, 0.20), (0.14, 0.26), (0, 0.14), (-0.14, 0.26), (-0.28, 0.20), (-0.30, 0.02)]
    parts.append(slab([(x * 0.7, z * 0.7 + 1.35) for x, z in heart], -4.72, -4.64, "#ffb3ce"))
    # rolled wafers behind the second floor, a slice of wafer in front
    for x, y, high, lean in ((2.75, 2.7, 3.3, 0.12), (3.25, 2.1, 2.3, 0.2), (-3.2, 2.2, 2.7, -0.16)):
        parts.append(candy([(x, y, 2.5), (x + lean * high, y + 0.1 * high, 2.5 + high)], 0.34, around=8, rows=4, colors=("#f3cb84", "#b9783a"), wide=4))
    # on top
    straw = turned([(0.42, 0.0), (0.66, 0.30), (0.56, 0.72), (0.26, 1.10), (0.02, 1.24)], (0, 0, 7.02), "#f04a5e", around=12, sharp=180)
    parts.append(dye(straw, lambda p, n, c: mix(mix(c, "#ffe08a", 0.7 * (math.sin(17 * p.z + 5) * math.sin(8 * math.atan2(p.y, p.x)) > 0.55)), "#ffffff", 0.6 * smooth(0.8, 0.98, float(np.dot(n, (-0.45, -0.5, 0.74)))))))
    for k in range(7):
        parts.append(puff((0.78 * math.cos(TAU * k / 7), 0.78 * math.sin(TAU * k / 7), 7.03), 0.28, 0.34, ICING))
    for k, c in enumerate(("#5cb8ea", "#ffd152", "#6fcf74", "#b487e0", "#ff9d52", "#5cb8ea")):
        a = TAU * (k + 0.5) / 6
        x, y = 1.42 * math.cos(a), 1.42 * math.sin(a)
        parts += [candy([(x, y, 7.0), (x, y, 8.0)], 0.12, around=6, rows=4, colors=("#ffffff", c)),
                  dye(turned([(0.03, 0.0), (0.16, 0.20), (0.10, 0.40), (0.01, 0.66)], (x, y, 8.05), "#ffd24a", "glow", around=6, sharp=180), lambda p, n, q: mix(q, "#ff8a2e", 0.7 * smooth(8.5, 8.05, p.z)))]
    return whole("cake", parts)


def cupcake():
    n = 24

    def paper(u, v):
        k = (0.98 + 0.34 * v) * (1 + 0.045 * (-1) ** round(u * n))
        return k * math.cos(TAU * u), k * math.sin(TAU * u), -0.4 + 1.35 * v
    o = facing(sheet("paper", paper, n, 1, look("#7fcdf0"), closed=True, flat=True), (0, 0, -1))
    parts = [dye(o, lambda p, m, c: mix(mix(c, "#4a7fc0", 0.45 * (1 - smooth(-0.1, 0.9, p.z))), "#ffffff", 0.40 * (math.cos(math.atan2(p.y, p.x) * n / 2) > 0) * (p.z > 0)))]
    parts.append(sweet(turned([(1.28, 0.84), (1.40, 0.97), (1.30, 1.12)], (0, 0, 0), "#e7a760", around=18, sharp=180), 0, 1))
    r = [(1.28, 1.02), (1.40, 1.24), (1.00, 1.46), (1.04, 1.63), (0.64, 1.82), (0.66, 1.96), (0.30, 2.14), (0.06, 2.26)]

    def swirl(u, v):
        q, z = r[round(v * 7)]
        return q * math.cos(TAU * u), q * math.sin(TAU * u), z + 0.09 * math.sin(TAU * u) * (v < 0.95)
    o = facing(sheet("cream", swirl, 18, 7, look("#ff9dc3"), closed=True), (0, 0, 1))
    parts.append(dye(o, lambda p, m, c: mix(mix(c, "#fff0f6", 0.9 * max(0.0, m.z)), DUSK, 0.45 * max(0.0, 0.05 - m.z))))

    def spot(rnd):
        q = np.array(swirl(rnd.uniform(0, 1), rnd.choice((1, 3, 5)) / 7)) + (0, 0, 0.06)
        return q * (1.0, 1.0, 1.0), (q[0], q[1], 1.1)
    parts += dots(22, spot, 0.24, 4) + cherry((0, 0, 2.16), 0.28) + [drift(1.55)]
    return whole("cupcake", parts)


def lollipop():
    """Its middle is 3.9 m high; every second arm of the swirl takes the colour of the game."""
    r, high, n = 1.3, 3.75, 24
    rings = (0.0, 0.18, 0.38, 0.58, 0.77, 0.92, 1.0)
    parts = [dye(stick((0, 0, -0.4), (0, 0, high - r + 0.2), 0.17, "#fffaf2", around=8, end=0.14), lambda p, m, c: mix(c, "#e4b9cf", 0.4 * max(0.0, m.x)))]
    for s in (-1, 1):
        for kind in (0, 1):
            v, f, at = [], [], {}
            for j in range(6):
                for k in range(n):
                    if (k // 3) % 2 != kind:
                        continue
                    face = []
                    for jj, kk in ((j, k), (j, k + 1), (j + 1, k + 1), (j + 1, k)):
                        if (jj, kk) not in at:
                            q = rings[jj]
                            a = TAU * kk / n + 4.2 * (1 - min(q, 0.92)) ** 1.25
                            at[jj, kk] = len(v)
                            v.append((r * q * math.cos(a), s * (0.36 * math.sqrt(1 - q ** 4) + 0.0), high + r * q * math.sin(a)))
                        face.append(at[jj, kk])
                    f.append(face[1:] if j == 0 else face)
            o = facing(mesh_of("swirl", v, f, look("#fffdfb")), (0, s, 0))
            dye(o, lambda p, m, c: mix(mix(c, "#8a7fb0", 0.22 * smooth(0.2, -1.0, (p.z - high) / r)), "#ffffff", 0.5 * kind))
            parts.append(marked(o, TINT) if kind else o)
    for s in (-1, 1):  # a bow
        parts.append(marked(sweet(blob("bow", (0.36, 0.13, 0.21), (s * 0.32, -0.16, high - r - 0.12), look("#ffffff"), rot=(0, s * 0.35, 0), around=7, rings=4), high - 2, high), TINT))
        parts.append(marked(sweet(slab([(s * 0.03, 0), (s * 0.42, -0.52), (s * 0.24, -0.60), (s * -0.05, -0.05)][::s], -0.21, -0.14, "#ffffff"), -0.5, 0), TINT))
        place(parts[-1], (0, 0, high - r - 0.14))
    parts += [marked(ball((0, -0.20, high - r - 0.12), (0.13, 0.12, 0.14), "#ffffff", around=7, rings=5), TINT), drift(0.62, 0.3, around=10)]
    return whole("lollipop", parts)


def cane():
    pts = [(0, 0, -0.4), (0, 0, 2.55)] + [(0.52 * (1 - math.cos(a)), 0, 2.55 + 0.52 * math.sin(a)) for a in np.linspace(0, math.pi, 7)[1:]] + [(1.04, 0, 2.25)]
    return whole("cane", [candy(pts, 0.23, around=8, rows=22, colors=RED_WHITE), drift(0.60, 0.28, around=10),
                          lump((0.34, 0.17, 0.09), (0.42, 0, 3.26), 8)])


def gumdrop():
    prof = [(0.90, -0.3), (0.97, 0.12), (0.93, 0.40), (0.78, 0.80), (0.52, 1.06), (0.24, 1.17), (0.01, 1.19)]
    o = turned(prof, (0, 0, 0), "#f4f0f4", around=16, sharp=180)

    def sugar(p, n, c):
        k = 0.75 * (math.sin(41 * p.x + 3) * math.sin(37 * p.y) * math.sin(43 * p.z + 1) > 0.02)
        shine = smooth(0.86, 0.97, float(np.dot(n, (-0.45, -0.5, 0.74))))
        return mix(mix(mix(c, "#b9a8c4", 0.75 * (1 - smooth(0.0, 0.9, p.z))), "#ffffff", k * 0.7), "#ffffff", shine)
    return whole("gumdrop", [marked(dye(o, sugar), TINT), drift(1.12, 0.20)])


def wafer():
    """Three thick slices with cream, 3 m wide and 1.7 m high, a wall to hide behind."""
    parts = []
    nx, nz = 10, 6
    for k, y in enumerate((-0.27, 0.27)):
        s = -1 if k == 0 else 1
        parts.append(dye(box((0, y, 0.62), (2.98, 0.24, 2.04), WAFER, bevel=0.05, segments=1), lambda p, n, c: mix(c, WAFER_DARK, 0.45 * (1 - smooth(-0.2, 1.4, p.z)) + 0.25 * (abs(n.y) < 0.5))))
        for i in range(nx):  # squares pressed into it
            for j in range(nz):
                x0, z0, d = -1.42 + 0.284 * i, 0.02 + 0.27 * j, 0.235
                v = [(x0 + 0.02, s * 0.405, z0), (x0 + d, s * 0.405, z0), (x0 + d, s * 0.405, z0 + d), (x0 + 0.02, s * 0.405, z0 + d)]
                o = facing(mesh_of("square", v, [(0, 1, 2, 3)], look("#d29a4c")), (0, s, 0))
                parts.append(dye(o, lambda p, n, c: mix(mix(c, "#a8692c", 0.8 * (p.z > z0 + d / 2)), WAFER_DARK, 0.35 * (1 - smooth(0, 1.4, p.z)))))
    # cream between them wells out above and at the ends
    parts.append(sweet(rope([(x, 0.03 * math.sin(5 * x), 1.62 + 0.05 * math.sin(7 * x)) for x in np.linspace(-1.45, 1.45, 9)], [0.24, 0.27, 0.23, 0.28, 0.25, 0.28, 0.23, 0.27, 0.22], "#ffd3e4", around=8, steps=1), 0.8, 1.7))
    for x in (-1.46, 1.46):
        parts.append(sweet(rope([(x, 0, -0.2), (x * 1.02, 0, 0.6), (x, 0, 1.6)], 0.20, "#ffd3e4", around=7, steps=2), 0, 1.4))
    for x in (-0.95, 0.95, 0.0):
        parts += cherry((x, 0, 1.78), 0.20)[: 2 if x == 0 else 1]
    parts += dots(14, lambda rnd: ((rnd.uniform(-1.4, 1.4), rnd.uniform(-0.14, 0.14), 1.90), (0, 0, 1)), 0.22, 3)
    f = drift(1.0, 0.20, around=16)
    f.data.transform(scaled(1.75, 0.8))
    return whole("wafer", parts + [f])


# --- the bay of the pirates ---

def plank(at, size, color=WOOD, turn=(0, 0, 0)):
    o = box((0, 0, 0), size, color, bevel=0)
    dye(o, lambda p, n, c: mix(mix(c, WOOD_LIGHT, 0.40 * max(0.0, n.z) + 0.15 * (n.y < -0.5)), WOOD_DARK, 0.45 * max(0.0, -n.z)))
    return place(o, at, turn)


def chunk(at, r, high, seed=1, n=6, low=-0.6, turn=0.0, lean=0.0):
    """A broken block of ice with a white top."""
    rnd = random.Random(seed)
    k = [rnd.uniform(0.78, 1.15) for _ in range(n)]
    lift = [rnd.uniform(-0.12, 0.12) * high for _ in range(n)]
    x, y, z = at
    v = []
    for q, h in ((1.05, low), (1.0, 0.0), (0.80, 1.0)):
        v += [(x + r * q * k[i] * math.cos(TAU * i / n + turn), y + r * q * k[i] * math.sin(TAU * i / n + turn), z + (h if h <= 0 else high + lift[i])) for i in range(n)]
    f = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(2) for i in range(n)] + [[2 * n + i for i in range(n)]]
    v = [(p[0] + lean * max(0.0, p[2] - z), p[1], p[2]) if j < 2 * n else (x + (p[0] - x) * (0.62 if lean else 1.0) + lean * high, y + (p[1] - y) * (0.62 if lean else 1.0), p[2] + lean * 0.9 * (p[0] - x)) for j, p in enumerate(v)]
    o = facing(mesh_of("chunk", v, f, look("#8fd6ea")), (0, 0, 1))
    o.data.update()
    if sum(p.normal.x * (p.center.x - x) + p.normal.y * (p.center.y - y) for p in o.data.polygons) < 0:
        o.data.flip_normals()
    for p in o.data.polygons:
        p.use_smooth = False
    return dye(o, lambda p, m, c: mix("#f8fcff", "#d8ecf8", rnd.random() * 0.5) if m.z > 0.8 else mix(mix(c, "#4fb4d2", 0.7 * (1 - smooth(z + low, z + high, p.z))), "#d8f6fc", 0.30 * max(0.0, -m.x) + 0.35 * max(0.0, m.z)))


FISH = [[(-0.42, 0.0), (-0.34, -0.12), (-0.15, -0.20), (0.05, -0.17), (0.22, -0.04), (0.22, 0.04), (0.05, 0.17), (-0.15, 0.20), (-0.34, 0.12)],
        [(0.18, 0.0), (0.44, -0.20), (0.37, 0.0), (0.44, 0.20)]]


def fish_sign(on, color, ground, way):
    """A fat fish on cloth: on(x, z, lift) -> a point of the cloth, x and z from -0.5 to 0.5; it swims to -x."""
    eye = [(-0.24 + 0.035 * math.cos(a), 0.05 + 0.035 * math.sin(a)) for a in np.arange(6) * TAU / 6]
    parts = []
    for shape, c, lift in [(q, color, 1) for q in FISH] + [(eye, ground, 2)]:
        n = len(shape)  # a fan from the middle: it follows the bent cloth
        middle = tuple(sum(q[k] for q in shape) / n for k in (0, 1))
        parts.append(dye(facing(mesh_of("fish", [on(x, z, lift) for x, z in shape + [middle]], [(k, (k + 1) % n, n) for k in range(n)], look(c)), way)))
    return parts


def lantern(at, size=1.0):
    parts = [turned([(0.13, 0.0), (0.20, 0.36)], (0, 0, 0), "#ffd878", "glow", around=6), turned([(0.10, -0.07), (0.17, 0.0), (0.15, 0.04)], (0, 0, 0), IRON, around=6),
             turned([(0.26, 0.35), (0.23, 0.41), (0.06, 0.56), (0.02, 0.62)], (0, 0, 0), IRON, around=6), lump((0.24, 0.24, 0.17), (0, 0, 0.47), 6)]
    for o in parts:
        dye(o)
        o.data.transform(scaled(size, size, size))
        place(o, at)
    return parts


def ship():
    """The wreck in the ice: its bow is at +x, the deck at 2.1, the castle of the stern at 3.5, the mast at x = 0.5."""
    parts = []
    half, bow = 2.1, 6.2

    def wide(x):
        """Half of the width at the height of the deck: nearly a box, so that its solid shape can be felt everywhere."""
        return half * (1 - max(0.0, (x - 2.2) / (bow - 2.2)) ** 2.8) ** (1 / 2.2) if x < bow - 1e-3 else 0.0

    def skin(x, z, s, out=0.0):
        k = 0.74 + 0.26 * smooth(-1.9, 1.1, z)
        rake = 0.55 * smooth(3.0, bow, x) * (z - 2.1) * 0.35
        return x + rake + (0.12 * out if x > bow - 0.2 else 0.0), s * (wide(x) * k + out), z
    xs = [-6.2, -4.7, -3.2, -1.6, 0.0, 1.4, 2.6, 3.6, 4.5, 5.2, 5.75, 6.08, 6.2]
    n = len(xs) - 1
    bands = ((-1.5, -0.35, WOOD_DARK, 0.0), (-0.35, 0.30, "#8a5634", 0.0), (0.30, 0.85, WOOD, 0.0), (0.85, 1.40, "#9a6238", 0.0), (1.40, 1.90, WOOD, 0.0), (1.90, 2.14, WOOD_LIGHT, 0.09))
    for s in (-1, 1):
        for i, (a, b, c, out) in enumerate(bands):
            o = facing(sheet("hull", lambda u, v: skin(xs[round(u * n)], a + (b - a) * v, s, out * v), n, 1, look(c)), (0, s, 0))
            parts.append(dye(o, lambda p, m, q: mix(mix(q, "#4a2c1a", 0.55 * (1 - smooth(-0.6, 1.2, p.z)) + 0.22 * (abs(p.z - a) < 0.01)), WOOD_LIGHT, 0.20 * (math.sin(3.1 * p.x + 2 * i) > 0.5))))
        # what is left of the bulwark: a low wall with gaps; behind it one can look out
        for x0, x1, high in ((-3.2, -1.7, 0.42), (2.3, 3.7, 0.36), (3.9, 6.2, 0.55)) if s < 0 else ((-3.2, -0.3, 0.42), (3.0, 6.2, 0.55)):
            m = 3 if x1 < 6 else 6
            def rail(u, v):
                x = x0 + (x1 - x0) * u
                x = min(x, bow) if x1 < 6 else x0 + (x1 - x0) * (1 - (1 - u) ** 1.8)
                return skin(x, (2.12 if v > 0 else 1.95) + high * v * (1 + 0.5 * smooth(3.8, bow, x)) - (0.16 * (v > 0.5) if (u in (0.0,) and x0 > -3) else 0.0), s, -0.02)
            o = sheet("rail", rail, m, 1, look("#8a5634"), both=False)
            other = facing(sheet("rail", rail, m, 1, look(WOOD_DARK)), (0, -s, 0))
            parts += [dye(facing(o, (0, s, 0)), lambda p, q, c: mix(c, WOOD_LIGHT, 0.4 * smooth(2.1, 2.7, p.z))), dye(other)]
            m2 = m * 4
            drip = [rail(k / m2, 1.0) for k in range(m2 + 1)]
            v = [(q[0], q[1] + s * 0.10, q[2] + 0.02) for q in drip] + [(q[0], q[1] + s * 0.07, q[2] - (0.10, 0.34, 0.16, 0.46, 0.22, 0.12, 0.30)[(k * 3 + m) % 7]) for k, q in enumerate(drip)]
            parts.append(dye(facing(mesh_of("drip", v, [(k, k + 1, m2 + k + 2, m2 + k + 1) for k in range(m2)], look(SNOW)), (0, s, 0)), lambda p, q, c: mix(c, "#cfe2f4", 0.5 * (1 - smooth(2.1, 2.6, p.z)))))
            top = [tuple(np.array(rail(k / m, 1.0)) + (0, 0, 0.03)) for k in range(m + 1)]
            parts.append(dye(rope(top, 0.11, SNOW, around=5, steps=1, wide=1.25), lambda p, q, c: mix(c, "#b9d3ec", 0.8 * max(0.0, -q.z + 0.2))))
        for x in (-2.0, -0.6, 0.8) if s > 0 else (-2.0, -0.6, 4.3):  # round windows
            y = skin(x, 1.12, s)[1]
            way = -math.pi / 2 if s > 0 else math.pi / 2
            ring_ = turned([(0.36, -0.02), (0.36, 0.09), (0.25, 0.10)], (0, 0, 0), GOLD if x != 0.8 else IRON, around=9)
            glass = turned([(0.24, 0.0), (0.24, 0.115)], (0, 0, 0), "#26364f", around=7)
            for o in (ring_, glass):
                dye(o, lambda p, m, c: mix(c, "#ffffff", 0.25 * (p.x < 0 and p.y > 0)))
                turn = 0.45 if x > 4 else 0.0
                parts.append(place(o, (x, y, 1.12), (way, 0, turn)))
    # the stern
    w0 = half * 0.80
    parts.append(facing(mesh_of("stern", [(-6.2, -w0, -1.5), (-6.2, w0, -1.5), (-6.2, half, 0.8), (-6.2, half, 2.14), (-6.2, -half, 2.14), (-6.2, -half, 0.8)], [(0, 1, 2, 3, 4, 5)], look("#8a5634")), (-1, 0, 0)))
    parts.append(dye(facing(mesh_of("bowtop", [(6.2, 0, -1.5), (6.3, 0, 2.2), (6.2, 0, 2.1)], [(0, 1, 2)], look(WOOD_DARK)), (0, 1, 0))))
    # the deck: planks along, snow lies on it
    rows = 8
    for k in range(rows):
        a, b = -1 + 2 * k / rows, -1 + 2 * (k + 1) / rows
        v = [(x, (wide(x) + 0.09) * q, 2.12) for x in xs[2:] for q in (a, b)]
        m = len(xs) - 2
        o = facing(mesh_of("deck", v, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(m - 1)], look((WOOD_LIGHT, "#c08a52")[k % 2])), (0, 0, 1))
        parts.append(dye(o, lambda p, q, c: mix(c, WOOD, 0.45 * (math.sin(2.3 * p.x + 5 * k) > 0.3))))
    for x, y, a, b, h in ((-2.3, 0.9, 0.85, 0.85, 0.10), (1.9, -1.0, 1.1, 0.75, 0.09), (4.9, 0.3, 0.75, 1.0, 0.12), (0.6, 0.0, 0.75, 0.7, 0.16), (-1.0, -1.45, 0.9, 0.45, 0.09), (2.6, 1.5, 0.8, 0.42, 0.09)):
        parts.append(lump((a, b, h), (x, y, 2.12), 11))
    # the castle of the stern with windows
    parts.append(dye(box((-4.7, 0, 2.80), (3.0, 4.2, 1.42), WOOD, bevel=0), lambda p, m, c: mix(c, WOOD_DARK, 0.5 * (1 - smooth(2.0, 3.4, p.z)))))
    for z in (2.12, 3.44):
        parts.append(box((-4.7, 0, z), (3.16, 4.36, 0.16), WOOD_LIGHT, bevel=0))
    for y in (-1.25, 0.0, 1.25):
        parts += [box((-6.22, y, 2.80), (0.10, 0.86, 0.86), WOOD_LIGHT, bevel=0), box((-6.25, y, 2.80), (0.10, 0.64, 0.64), "#ffd878", "glow", bevel=0), box((-6.29, y, 2.80), (0.06, 0.07, 0.66), WOOD_LIGHT, bevel=0), box((-6.29, y, 2.80), (0.06, 0.66, 0.07), WOOD_LIGHT, bevel=0)]
    for s in (-1, 1):
        for x in (-5.4, -4.1):
            parts += [box((x, s * 2.12, 2.80), (0.80, 0.10, 0.80), WOOD_LIGHT, bevel=0), box((x, s * 2.15, 2.80), (0.58, 0.10, 0.58), "#ffd878", "glow", bevel=0), box((x, s * 2.19, 2.80), (0.07, 0.06, 0.6), WOOD_LIGHT, bevel=0), box((x, s * 2.19, 2.80), (0.6, 0.06, 0.07), WOOD_LIGHT, bevel=0)]
        parts += lantern((-6.05, s * 1.95, 4.12))
        parts.append(stick((-6.05, s * 1.95, 3.5), (-6.05, s * 1.95, 4.1), 0.07, WOOD_DARK, around=5))
    parts += [box((-3.18, 0.0, 2.72), (0.10, 0.84, 1.24), WOOD_LIGHT, bevel=0), dye(box((-3.15, 0.0, 2.68), (0.10, 0.66, 1.14), WOOD_DARK, bevel=0)), ball((-3.06, 0.2, 2.68), 0.06, GOLD, around=6, rings=4)]
    # its roof: snow, a rail at the stern and the wheel
    o = sheet("roof", lambda u, v: (-6.15 + 2.9 * u, -2.05 + 4.1 * v, 3.57 + 0.08 * abs(math.sin(3 * u + 5 * v)) * (0 < u < 1) * (0 < v < 1)), 5, 5, look(SNOW))
    parts.append(dye(facing(o, (0, 0, 1)), lambda p, m, c: mix(c, "#c3d8ee", 0.35 + 0.4 * math.sin(2.1 * p.x) * math.sin(1.7 * p.y))))
    line = [(-3.9, -2.0, 4.02), (-6.1, -2.0, 4.10), (-6.1, 2.0, 4.10), (-3.9, 2.0, 4.02)]
    for a, b in zip(line, line[1:]):
        parts.append(rope([a, b], 0.10, SNOW, around=6, steps=1, wide=1.2))
        m = 4 if a[0] == b[0] else 3
        for k in range(m):
            t = (k + 0.3) / m
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            parts.append(stick((x, y, 3.5), (x, y, 4.05), 0.065, WOOD, around=5))
    parts += [stick((-3.75, 0, 3.5), (-3.75, 0, 4.3), 0.10, WOOD, around=6)]
    parts.append(rope([(-3.62, 0.42 * math.cos(a), 4.35 + 0.42 * math.sin(a)) for a in np.arange(10) * TAU / 10], 0.06, WOOD_LIGHT, around=5, steps=1, closed=True, up=(1, 0, 0)))
    for k in range(3):
        a = math.pi * k / 3 + 0.3
        parts.append(stick((-3.62, -0.58 * math.cos(a), 4.35 - 0.58 * math.sin(a)), (-3.62, 0.58 * math.cos(a), 4.35 + 0.58 * math.sin(a)), 0.04, WOOD_LIGHT, around=4))
    # the mast with its basket, a torn sail and the flag
    parts.append(dye(turned([(0.29, 2.0), (0.24, 5.0), (0.15, 9.4)], (0.5, 0, 0), WOOD, around=9), lambda p, m, c: mix(c, WOOD_DARK, 0.4 * max(0.0, m.x) + 0.2 * (math.sin(5 * p.z) > 0.6))))
    for z in (3.0, 6.0):
        parts.append(turned([(0.27, z), (0.33, z + 0.10), (0.27, z + 0.20)], (0.5, 0, 0), ROPE, around=8, sharp=180))
    basket = turned([(0.30, 7.72), (0.56, 7.80), (0.68, 8.42), (0.58, 8.42), (0.50, 7.90), (0.1, 7.90)], (0.5, 0, 0), WOOD, around=10)
    parts += [dye(basket, lambda p, m, c: mix(c, WOOD_LIGHT, 0.6 * (math.sin(5 * math.atan2(p.y, p.x - 0.5)) > 0.2))), rope([(0.5 + 0.64 * math.cos(a), 0.64 * math.sin(a), 8.44) for a in np.arange(10) * TAU / 10], 0.09, SNOW, around=5, steps=1, closed=True)]
    parts.append(stick((0.78, -2.9, 6.95), (0.78, 2.9, 7.25), 0.13, WOOD_DARK, around=7))
    for y, q in ((-1.9, 0.75), (0.9, 0.95), (2.4, 0.4)):
        parts.append(lump((0.17, q, 0.17), (0.78, y, 7.10 + 0.052 * y + 0.07), 7))
    low = [0.35, 0.0, 0.62, 0.15, 0.95, 0.30, 0.10, 0.55, 0.05, 0.75, 0.30]
    cols, rows = 10, 5

    def cloth(u, v):
        y = (2 * u - 1) * (2.35 + 0.12 * v)
        top = 7.02 + 0.052 * y
        bottom = 3.9 + 1.0 * low[round(u * cols)] if v == 0 else 3.9 + 0.35 * low[round(u * cols)]
        belly = 0.85 * math.sin(math.pi * min(1.0, 0.15 + 0.9 * v)) * (0.35 + 0.65 * math.sin(math.pi * u))
        return 0.86 + belly, y, bottom + (top - bottom) * v
    v = [cloth(i / cols, j / rows) for j in range(rows + 1) for i in range(cols + 1)]
    holes = ((7, 1), (8, 2), (8, 1), (1, 1))
    f = [(j * 11 + i, j * 11 + i + 1, (j + 1) * 11 + i + 1, (j + 1) * 11 + i) for j in range(rows) for i in range(cols) if (i, j) not in holes]
    sway = lambda p: 0.22 * smooth(6.9, 4.2, p.z)  # noqa: E731
    for s in (-1, 1):
        o = facing(mesh_of("sail", v, f, look(SAIL)), (s, 0, 0))
        dye(o, lambda p, m, c: mix(mix(c, "#b98f6a", 0.35 * (1 - smooth(3.9, 5.6, p.z))), "#ffffff", 0.35 * (math.sin(4.2 * p.y) > 0.5)))
        parts.append(marked(o, sway))
        for q in fish_sign(lambda x, z, k: tuple(np.array(cloth_at(cloth, 0.44 + x * 0.56, 0.60 + z * 0.74, cols, rows)) + (s * (0.03 + 0.03 * k), 0, 0)), NAVY, SAIL, (s, 0, 0)):
            parts.append(marked(q, sway))

    def flag(u, v):
        return 0.55 - 1.9 * u, 0.16 * math.sin(5 * u) * u, 9.95 - 1.15 * v - 0.12 * math.sin(4 * u) + (0.20 * (0.5 - v) * u)
    parts += [stick((0.5, 0, 9.3), (0.5, 0, 10.1), 0.07, WOOD_DARK, around=6), ball((0.5, 0, 10.15), 0.12, GOLD, around=7, rings=5)]
    wave = lambda p: 0.48 * smooth(0.5, -1.4, p.x)  # noqa: E731
    for s in (-1, 1):
        parts.append(marked(dye(facing(sheet("flag", flag, 5, 2, look(NAVY)), (0, s, 0)), lambda p, m, c: mix(c, "#6f9be0", 0.35 * max(0.0, math.sin(2.8 * p.x + 1)))), wave))
        for q in fish_sign(lambda x, z, k: tuple(np.array(flag(0.5 - x * 0.82, 0.5 - z * 1.5)) + (0, s * 0.025 * k, 0)), GOLD, NAVY, (0, s, 0)):
            parts.append(marked(q, wave))
    # the bow: a spar with a lantern, a rag of the front sail, nets of rope
    parts.append(rope([(5.3, 0, 2.35), (6.6, 0, 2.95), (8.3, 0, 3.65)], [0.20, 0.17, 0.09], WOOD, around=7, steps=1))
    parts += [lump((0.7, 0.17, 0.16), (6.9, 0, 3.17), 7, rot=(0, -0.42, 0)), stick((7.9, 0, 3.45), (7.9, 0, 3.02), 0.03, ROPE, around=4)] + lantern((7.9, 0, 2.42))
    rag = [(7.7, 0, 3.62), (6.2, 0.18, 4.6), (4.6, 0.34, 5.65), (3.3, 0.15, 6.35), (3.9, 0.42, 5.1), (4.7, 0.5, 4.3), (5.3, 0.45, 4.15), (6.4, 0.25, 3.55)]
    tri = [(0, 1, 7), (1, 6, 7), (1, 2, 6), (2, 5, 6), (2, 4, 5), (2, 3, 4)]
    for s in (-1, 1):
        parts.append(marked(dye(facing(mesh_of("rag", rag, tri, look("#4f7fb8")), (0, s, 0)), lambda p, m, c: mix(c, "#8fb8e2", 0.6 * smooth(3.6, 6.2, p.z))), lambda p: 0.2 * smooth(6.2, 4.2, p.z)))
        for d in (-0.75, 0.75):
            parts.append(rope([(0.5 + d, s * 2.02, 2.15), (0.5, s * 0.18, 7.0)], 0.045, "#7a5f40", around=4, steps=1))
        for k in (0.10, 0.22, 0.34, 0.46, 0.58, 0.70):
            y, z = 2.02 + (0.18 - 2.02) * k, 2.15 + 4.85 * k
            parts.append(rope([(0.5 - 0.75 * (1 - k), s * y, z), (0.5 + 0.75 * (1 - k), s * y, z)], 0.04, ROPE, around=4, steps=1))
    parts += [rope([(8.2, 0, 3.6), (0.5, 0, 7.7)], 0.045, "#7a5f40", around=4, steps=1), rope([(-6.0, 0, 4.1), (0.5, 0, 7.7)], 0.045, "#7a5f40", around=4, steps=1)]
    # the ice has broken it: a hole in the side with splinters, blocks pushed against it
    y = -skin(2.0, 0.8, 1)[1] - 0.03
    hole = [(1.0, 0.45), (1.35, 0.12), (1.9, -0.1), (2.7, 0.0), (3.1, 0.5), (2.75, 1.05), (2.3, 1.2), (2.0, 1.62), (1.6, 1.15), (1.15, 1.2)]
    parts.append(facing(mesh_of("hole", [(x, -skin(x, z, 1)[1] - 0.02, z) for x, z in hole], [tuple(range(len(hole)))], look("#2e1c14")), (0, -1, 0)))
    for x, z, long_, turn in ((1.05, 1.02, 0.8, 0.35), (3.0, 0.75, 0.75, -0.25), (2.5, 1.28, 0.65, 0.9)):
        parts.append(plank((x, y - 0.06, z), (long_, 0.09, 0.22), WOOD_LIGHT, (0.0, turn, 0.12)))
    ice = ((2.3, -3.0, 1.35, 0.22, 0.0), (1.2, -2.45, 0.60, 0.85, 0.30), (3.3, -2.5, 0.65, 1.15, -0.25), (5.1, -2.5, 1.30, 0.30, 0.0), (5.7, -1.55, 0.80, 1.05, 0.2), (7.0, -0.3, 1.20, 0.35, 0.0), (6.3, 0.75, 0.70, 0.95, -0.2), (5.6, 2.1, 1.20, 0.28, 0.0),
           (4.6, 1.95, 0.65, 0.80, 0.25), (-0.6, 2.8, 1.10, 0.20, 0.0), (0.9, 2.45, 0.55, 0.70, -0.2), (-3.4, -2.75, 1.15, 0.24, 0.0), (-2.5, -2.3, 0.50, 0.65, 0.25), (-6.9, 0.6, 1.15, 0.26, 0.0), (-6.6, -1.3, 0.60, 0.80, -0.2))
    for i, (x, q, r, high, lean) in enumerate(ice):
        parts.append(chunk((x, q, 0.0), r, high, i + 2, 6 + i % 2, turn=i, lean=lean))
    return whole("ship", parts)


def cloth_at(cloth, u, v, cols, rows):
    """A point between the points of a sheet of cloth."""
    x, y = min(max(u, 0), 0.999) * cols, min(max(v, 0), 0.999) * rows
    i, j = int(x), int(y)
    a, b, c, d = (np.array(cloth((i + p) / cols, (j + q) / rows)) for p, q in ((0, 0), (1, 0), (0, 1), (1, 1)))
    return tuple((a * (1 - x + i) + b * (x - i)) * (1 - y + j) + (c * (1 - x + i) + d * (x - i)) * (y - j))


def palm():
    """4.6 m to its crown of leaves with snow on them, three coconuts."""
    high, long_ = 4.5, 2.4
    parts = []
    line = [np.array((0.42 * math.sin(math.pi * t) * 0.6 + 0.12 * t, 0.10 * t, high * t - 0.4 * (1 - t))) for t in np.linspace(0, 1, 8)]
    for k, (a, b) in enumerate(zip(line, line[1:])):
        q = 0.36 - 0.022 * k
        o = shapes.tube("ring", [tuple(a), tuple(b + (b - a) * 0.10)], [q * 0.92, q * 1.06], look(("#a8764c", "#8f5f3c")[k % 2]), around=8, steps=1)
        parts.append(dye(o, lambda p, n, c: mix(c, "#5f3d24", 0.45 * max(0.0, n.x) + 0.2 * (1 - smooth(0, 1.2, p.z)))))
    top = line[-1]
    for a in (3.6, 4.9, 1.2):
        parts.append(dye(ball(tuple(top + (0.27 * math.cos(a), 0.27 * math.sin(a), -0.12)), 0.21, "#7a4c2a", around=7, rings=5), lambda p, n, c: mix(c, "#b98a5c", 0.6 * max(0.0, n.z))))
    n = 7
    for k in range(11):  # seven long leaves hang down, four short ones above
        upper = k >= 7
        a = TAU * (k - 7) / 4 + 0.6 if upper else TAU * k / 7 + 0.2
        q = long_ * (0.66 if upper else 1 + 0.10 * math.sin(3 * k))
        droop = 0.45 if upper else 0.80 + 0.12 * math.sin(2 * k)
        d, s = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
        v = []
        for i in range(n + 1):
            t = i / n
            mid = top + d * q * t * (1 - 0.18 * t * t) + (0, 0, q * (0.62 * math.sin(math.pi * 0.70 * t) - droop * t ** 2.0) + (0.20 if upper else 0.02))
            w = q * 0.24 * math.sin(math.pi * (0.10 + 0.88 * t) ** 0.95) * (0.58 if i % 2 else 1.2) * (1.15 if upper else 1.0) if i < n else 0.02
            v += [tuple(mid + s * w * e + (0, 0, -0.32 * w * abs(e)) + d * (0.06 * abs(e) * (1 if i % 2 == 0 else -1) * q)) for e in (-1, 0, 1)]
        f = [(3 * i + e, 3 * i + e + 1, 3 * i + e + 4, 3 * i + e + 3) for i in range(n) for e in (0, 1)]
        far = lambda p: float(np.dot(np.array(p) - top, d)) / q  # noqa: E731
        for side in (1, -1):
            o = facing(mesh_of("leaf", v, f, look("#3fae58")), (0, 0, side))
            dye(o, lambda p, m, c: mix(c, "#2a7a48", 0.7) if side < 0 else mix(mix(mix(c, "#2c8a4c", 0.45), "#93dc72", 0.75 * (abs(float(np.dot(np.array(p) - top, s))) < 0.02) + 0.2 * smooth(0.6, 1.0, far(p))), "#fbfdff", 0.95 * smooth(0.62, 0.36, far(p))))
            parts.append(marked(o, lambda p: 0.30 * smooth(0.1, 1.0, far(p))))
    parts += [lump((0.66, 0.66, 0.42), tuple(top + (0, 0, 0.16)), 9, 3), lump((0.80, 0.74, 0.26), (0, 0, 0.0), 10, sink=0.3)]
    return whole("palm", parts)


if __name__ == "__main__":
    build({"cake": cake, "cupcake": cupcake, "lollipop": lollipop, "cane": cane, "gumdrop": gumdrop, "wafer": wafer, "ship": ship, "palm": palm})
