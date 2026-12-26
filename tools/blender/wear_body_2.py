"""More clothes from eggs for necks, backs and bellies, see docs/references/things_wear_2.jpg and things_wear_3.jpg. Run through
tools/blender/build.sh "wear_body_2.py [names]". The names of the parts say how scripts/world/wear_body.gd lays them on a penguin (see
wear_body.py), and besides:
SwayHang..., Hang... = a stiff thing hanging down the front from its own origin, turned to lie on the chest
Each... = a string of small things that keep their shape; the UV map holds where the middle of each is (angle, height)
Ring... = a swimming ring: z = 0 is its middle, y = 0 on the skin
SwayCape = cloth from the neck (z = 0) down to z = -HEM, not far above the ground"""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapes import _object, blob, join, material, sheet, tube  # noqa: E402
from wear_body import POLE, TAU, build, on_pole, one, pad, pivoted, power, ribbon, scarf, straps, striped, turned  # noqa: E402

HEM = 0.60
GOLD, GOLD_DARK = "#f7bd3a", "#d9922a"


def shiny(rough):
    """How glossy everything painted in this model is."""
    bpy.data.materials["paint"].node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = rough


def away(verts, faces, middle):
    """Turns the faces so that they look away from the middle: a point, or a function of the middle of the face."""
    out = []
    for f in faces:
        p = [np.array(verts[i], float) for i in f]
        at = sum(p) / len(p)
        n = sum((np.cross(p[i] - at, p[(i + 1) % len(p)] - at) for i in range(len(p))), np.zeros(3))
        out.append(f if np.dot(n, at - np.array(middle(at) if callable(middle) else middle)) >= 0 else f[::-1])
    return out


def smooth_way(points, steps):
    """A round line through the points."""
    p = [np.array(q, float) for q in points]
    out = []
    for i in range(len(p) - 1):
        q = [p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]]
        for k in range(steps):
            t = k / steps
            out.append(0.5 * (2 * q[1] + (q[2] - q[0]) * t + (2 * q[0] - 5 * q[1] + 4 * q[2] - q[3]) * t * t + (3 * q[1] - q[0] - 3 * q[2] + q[3]) * t ** 3))
    return out + [p[-1]]


# --- necks ---

def rainbow():
    colors = ("#e0463f", "#f48b34", "#fbcb45", "#5fb246", "#3f8fd2", "#9058b8")
    scarf(colors, 36, 3, (0, 0, 0, 0, 1, 1), ("#e0463f", "#9058b8", "#3f8fd2", "#fbcb45", "#5fb246"), 1.12)


def coin_star(r, at, depth, mat):
    """A star standing out of a disc, facing -Y."""
    verts, faces = [], []
    for lift, k in ((0.0, 1.0), (depth * 0.7, 0.93)):
        for i in range(10):
            t, q = TAU * i / 10, r * k * (1 if i % 2 == 0 else 0.50)
            verts.append((at[0] + q * math.sin(t), at[1] - lift, at[2] + q * math.cos(t)))
    verts.append((at[0], at[1] - depth * 1.5, at[2]))
    faces = [(i, (i + 1) % 10, 10 + (i + 1) % 10, 10 + i) for i in range(10)] + [(10 + i, 10 + (i + 1) % 10, 20) for i in range(10)]
    return _object("star", verts, away(verts, faces, (at[0], at[1] + 0.03, at[2])), mat)


def disc(profile, mats, at, around=24):
    """A round thing facing -Y: profile = [(radius, forward, material of the ring before it)]."""
    def point(u, v):
        r, y, _ = profile[round(v * (len(profile) - 1))]
        return (at[0] + r * math.sin(TAU * u), at[1] - y, at[2] + r * math.cos(TAU * u))
    o = sheet("disc", point, around, len(profile) - 1, mats[0], closed=True)
    return striped(o, mats[1:], lambda f: profile[f.index // around + 1][2])


def loop(points, radius, mat, around=6):
    return tube("loop", points, radius, mat, around=around, steps=1, closed=True, up=(0, 1, 0))


def medal():
    red, white, blue = material("red", "#dd3f3f", 0.8), material("white", "#fbf8f2", 0.8), material("blue", "#3b78c4", 0.8)
    gold, dark, light = material("gold", GOLD, 0.4), material("gold_dark", "#e09c2c", 0.4), material("gold_light", "#ffd65c", 0.4)
    low, wide = -0.215, 0.047
    turns = np.concatenate([np.linspace(0.075, 1.15, 9), np.linspace(1.15, math.pi, 7)[1:]])
    line = [(a, low + (0.205 - 0.010) * min(1.0, (a - 0.075) / 1.10) ** 0.85) for a in turns]
    line = [on_pole(a, 0.012, z) for a, z in line] + [on_pole(-a, 0.012, z) for a, z in line[-2::-1]]
    n = len(line)
    across = [-1, -0.34, 0.34, 1]  # three stripes

    def band(u, v):
        i = min(int(round(v * (n - 1))), n - 1)
        d = line[min(i + 1, n - 1)] - line[max(i - 1, 0)]
        out = np.array((line[i][0], line[i][1], 0)) / math.hypot(line[i][0], line[i][1])
        side = np.cross(out, d)
        side /= np.linalg.norm(side)
        k = int(round(u * 8)) % 8
        x = across[k] if k < 4 else across[7 - k]
        return line[i] + side * x * wide + out * ((0.007 if abs(x) < 0.5 else 0.004) if k < 4 else -0.012)
    o = striped(sheet("band", band, 8, n - 1, red, closed=True, caps=True), [white, blue],
                lambda f: {0: 0, 1: 1, 2: 2}.get(f.index % 8, 0 if f.index % 8 > 5 else 2) if len(f.vertices) == 4 and f.index < 8 * (n - 1) else 0)
    one("Skin", [o])
    r, z = 0.122, -0.160
    parts = [disc([(0.0, -0.014, 0), (r * 0.94, -0.014, 0), (r, -0.004, 0), (r, 0.012, 0), (r * 0.94, 0.021, 0), (r * 0.84, 0.020, 2), (r * 0.78, 0.010, 1), (r * 0.40, 0.011, 0), (0.0, 0.011, 0)], [gold, dark, light], (0, 0, z)),
             coin_star(r * 0.62, (0, -0.010, z), 0.012, light)]
    bail = [(-0.044, 0, z + r - 0.012), (-0.052, 0, 0.0), (-0.044, 0, 0.014), (0.044, 0, 0.014), (0.052, 0, 0.0), (0.044, 0, z + r - 0.012)]
    parts.append(tube("bail", bail, 0.0095, gold, around=6, steps=1, up=(0, 1, 0)))
    o = pivoted(one("SwayHangMedal", parts), (0, 0, 0))
    o.location = on_pole(0, 0.034, low + 0.012)
    shiny(0.42)


def bell():
    red, dark, gold, gold_dark = material("red", "#d8403f", 0.6), material("dark", "#a52d32", 0.7), material("gold", GOLD, 0.35), material("gold_dark", "#dd992c", 0.4)
    hole = material("hole", "#5a3518", 0.7)
    profile = [(-0.008, -0.036), (0.016, -0.041), (0.024, -0.034), (0.024, 0.034), (0.016, 0.041), (-0.008, 0.036)]

    def band(u, v):
        out, z = profile[int(round(u * 6)) % 6]
        return on_pole(TAU * v, out, z - 0.012)
    parts = [striped(sheet("band", band, 6, 36, red, closed=True), [dark], lambda f: 1 if f.index % 6 in (4, 5) else 0)]
    at = 2.55  # the buckle, behind on the side
    for a, z in ((at - 0.17, 0.0), (at - 0.32, 0.0), (0.42, 0), (-0.42, 0)):  # holes at the buckle, rivets at the bell
        parts.append(blob("dot", (0.010, 0.010, 0.010), on_pole(a, 0.022, z - 0.012), hole if a > 1 else gold, around=6, rings=4))
    frame = [on_pole(at + x, 0.036, z - 0.012) for x, z in ((-0.085, -0.050), (0.085, -0.050), (0.085, 0.050), (-0.085, 0.050))]
    parts.append(tube("buckle", frame, 0.0095, gold, around=5, steps=1, closed=True))
    parts.append(tube("pin", [on_pole(at - 0.085, 0.040, -0.012), on_pole(at + 0.10, 0.034, -0.012)], 0.007, gold, around=5, steps=1))
    one("Fold", parts)
    r, z = 0.092, -0.142
    ring = [(0.026 * math.sin(t), 0, 0.034 * math.cos(t) - 0.018) for t in np.linspace(0, TAU, 9)[:-1]]
    rings = 9

    def ball(u, v):
        t = math.pi * v
        return (r * math.sin(t) * math.cos(TAU * u), r * math.sin(t) * math.sin(TAU * u), z - r * math.cos(t))
    parts = [sheet("ball", ball, 16, rings, gold, closed=True), loop(ring, 0.0095, gold),
             blob("cap", (0.026, 0.026, 0.014), (0, 0, z + r * 0.97), gold_dark, around=8, rings=4)]
    belt = [(0.0, -0.016), (0.011, -0.011), (0.011, 0.007), (0.0, 0.012)]

    def rim(u, v):
        out, h = belt[int(round(u * 4)) % 4]
        return ((r + out - 0.002) * math.sin(TAU * v), -(r + out - 0.002) * math.cos(TAU * v), z + h)
    parts.append(sheet("rim", rim, 4, 18, gold_dark, closed=True))

    def on_ball(a, down, out=0.002):
        return ((r + out) * math.cos(down) * math.sin(a), -(r + out) * math.cos(down) * math.cos(a), z - (r + out) * math.sin(down))
    parts.append(blob("hole", (0.017, 0.007, 0.017), on_ball(0, 0.50, -0.001), hole, rot=(0.50, 0, 0), around=10, rings=4))
    parts.append(tube("slit", [on_ball(0, d, 0.0) for d in (0.5, 0.8, 1.1, 1.4)], [0.0075, 0.0065, 0.006, 0.004], hole, around=5, steps=1, up=(1, 0, 0)))
    o = one("SwayHangBell", parts)
    o.location = on_pole(0, 0.050, -0.044)
    shiny(0.38)


def beads():
    colors = ["#f0628f", "#3fb8a4", "#f58f45", "#a273d0", "#fbd04e"]
    order = [0, 1, 2, 3, 4, 0, 1, 4, 0, 1]  # from the middle to the clasp

    def hang(a):
        return -0.012 - 0.150 * max(0.0, math.cos(a)) ** 1.5
    fine = np.linspace(0, math.pi, 721)
    line = np.array([on_pole(a, 0.034, hang(a)) for a in fine])
    way = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))))
    half = 11
    sizes = [0.052 - 0.0190 * min(1.0, i / (half - 2)) for i in range(half)]
    middles = [sizes[0] * 0.98]
    for i in range(1, half):
        middles.append(middles[-1] + (sizes[i - 1] + sizes[i]) * 0.99)
    stretch = (way[-1] - 0.045) / (middles[-1] + sizes[-1])
    parts = []
    for i in range(half):
        a = float(np.interp(middles[i] * stretch, way, fine))
        for side in (1, -1):
            look = order[(i + (0 if side > 0 else 1)) % len(order)]
            size = sizes[i] * stretch * 1.02
            o = blob("bead", (size,) * 3, on_pole(side * a, 0.034, hang(a)), material("bead%d" % look, colors[look], 0.3), around=8, rings=6)
            for loop_ in o.data.uv_layers["UVMap"].data:
                loop_.uv = (side * a / TAU + 0.5, 0.5 + hang(a))
            parts.append(o)
    join(parts[0], parts[1:])
    parts[0].name = "EachBead"
    from place_base import _bake
    _bake(parts[0])
    metal = material("metal", "#a9a3a0", 0.4)
    links = [tube("string", [on_pole(a, 0.030, hang(a)) for a in np.linspace(0, TAU, 24, endpoint=False)], 0.008, material("string", "#d9a93f", 0.6), around=4, steps=1, closed=True)]
    for x in (-0.055, 0.055):
        links.append(tube("link", [on_pole(math.pi + x + 0.050 * math.cos(t), 0.040, -0.012 + 0.014 * math.sin(t)) for t in np.linspace(0, TAU, 7)[:-1]], 0.0055, metal, around=4, steps=1, closed=True))
    one("Skin", links)
    shiny(0.28)


# --- a belly ---

def donut():
    dough, base, pink, light = material("dough", "#fbc778", 0.6), material("base", "#f3b15c", 0.6), material("pink", "#f583a8", 0.4), material("light", "#fba3bf", 0.4)
    r, high, around = 0.120, 0.108, 48

    def edge(a, inner):  # where the icing ends: the angle on the cross-section, 0 = outside, pi / 2 = on top
        if inner:
            return math.pi + 0.10 + 0.20 * math.sin(6 * a)
        return -0.12 + 0.24 * math.sin(7 * a + 1.0) + 0.13 * math.sin(11 * a)

    def at(a, t, out):
        return on_pole(a, r - 0.022 + (r + out) * math.cos(t), (high + out) * math.sin(t))

    def point(u, v):
        a = TAU * v
        k = int(round(u * 14)) % 14
        first, last = edge(a, False), edge(a, True)
        if k < 9:  # the icing with thick lips
            t = first + (last - first) * (0.0, 0.035, 0.16, 0.33, 0.5, 0.67, 0.84, 0.965, 1.0)[k]
            return at(a, t, (-0.003, 0.011, 0.014, 0.013, 0.012, 0.012, 0.013, 0.011, -0.003)[k])
        t = last + (first + TAU - last) * (k - 8) / 6
        return at(a, t, 0.0)
    ring = striped(sheet("ring", point, 14, around, pink, closed=True), [dough, base], lambda f: 0 if f.index % 14 < 8 else 2 if f.index % 14 in (9, 10) else 1)
    parts = [ring]
    dyes = [material("s%d" % i, c, 0.5) for i, c in enumerate(("#4fb3e0", "#ffd84d", "#e8406f", "#fff4e2"))]
    rng = np.random.default_rng(5)
    count = 34
    for i in range(count):
        a, t = TAU * (i + rng.uniform(-0.18, 0.18)) / count, (0.36, 1.05, 1.75, 0.60, 1.38)[i % 5] + rng.uniform(-0.12, 0.12)
        turn = rng.uniform(0, math.pi)
        here = np.array(at(a, t, 0.015))
        side = np.array((math.cos(a), math.sin(a), 0)) / 1.25  # the ring gets wider on a belly
        along = np.array(at(a, t + 0.1, 0.015)) - np.array(at(a, t - 0.1, 0.015))
        along /= np.linalg.norm(along)
        d, w = side * math.cos(turn) + along * math.sin(turn), side * -math.sin(turn) + along * math.cos(turn)
        n = np.cross(side, along)
        n /= np.linalg.norm(n)
        if np.dot(n, here - np.array(on_pole(a, r - 0.022, 0))) < 0:
            n = -n
        verts = [here - d * 0.032, here + d * 0.032]
        for x in (-0.022, 0.022):
            verts += [here + d * x - w * 0.0115, here + d * x + n * 0.0105, here + d * x + w * 0.0115]
        faces = [(2, 3, 6, 5), (3, 4, 7, 6), (0, 2, 3), (0, 3, 4), (1, 5, 6), (1, 6, 7)]
        verts = [tuple(v) for v in verts]
        parts.append(_object("sprinkle", verts, away(verts, faces, here - n * 0.02), dyes[i % 4]))
    for i in range(5):  # a little shine
        a = TAU * (i + 0.4) / 5
        parts.append(blob("shine", (0.024, 0.012, 0.005), at(a, 1.05, 0.012), light, rot=(-0.5, 0, a), around=6, rings=3))
    one("Ring", parts)
    shiny(0.45)


# --- backs ---

def cape():
    red, dark = material("cape", "#de3b3c", 0.85), material("inside", "#a82731", 0.9)
    around = 40

    def collar(u, v):  # v round the neck, u across the cloth: soft folds that meet at the clasp
        a = TAU * v
        back = 0.5 - 0.5 * math.cos(a)  # 0 in front
        s = min(1.0, back * 2.2)
        s = s * s * (3 - 2 * s)
        drop = 0.050 + 0.115 * s
        c = TAU * u
        h = 0.5 + 0.5 * power(math.cos(c), 0.8)  # 1 at the upper edge
        ripple = 0.014 * s * math.sin(h * 11.0 + 1.5 * math.cos(a)) + 0.006 * math.sin(9 * a) * s
        front = math.sin(c) > 0
        thick = (0.034 + 0.018 * s + ripple) * abs(math.sin(c)) ** 0.7 if front else -0.012 * abs(math.sin(c))
        return on_pole(a, 0.006 + thick + 0.018 * s * (1 - h), 0.012 + 0.012 * s - 0.018 * (1 - s) - drop * (1 - h))
    one("Skin", [sheet("collar", collar, 12, around, red, closed=True)])
    wide, down = 14, 9

    def cloth(u, v):
        k = int(round(u * 2 * (wide + 1))) % (2 * (wide + 1))
        inner = k > wide
        x = (k if not inner else 2 * wide + 1 - k) / wide * 2 - 1  # -1 .. 1 from edge to edge
        s = v
        fold = math.cos(x * 10.5) * 0.65 + math.cos(x * 17.0 + 1.0) * 0.35
        a = math.pi - x * (1.36 + 0.06 * s)
        hem = 0.86 + 0.14 * abs(x) ** 3 + 0.030 * math.cos(x * 10.5)  # longer at the corners
        out = 0.032 + 0.066 * s ** 1.2 + 0.044 * fold * s ** 0.8 + 0.055 * s * abs(x) ** 3 + 0.030 * s * (1 - abs(x)) ** 2
        thin = 0.016 * (1 - s ** 6)
        return on_pole(a, out - (thin if inner else 0), -0.045 - (HEM * hem - 0.045) * s)
    # the numbers of the points across are 0 .. 2 * wide + 1: outside there, inside back
    o = sheet("cloth", cloth, 2 * (wide + 1), down, red, closed=True)
    # cut into triangles the same way on both sides, or the inside would show through in the folds
    faces = []
    for f in o.data.polygons:
        p, q, r, t = f.vertices
        faces += [(p, q, r), (p, r, t)] if f.index % (2 * (wide + 1)) <= wide else [(p, q, t), (q, r, t)]
    whole, o = o, _object("cut", [tuple(v.co) for v in o.data.vertices], faces, red)
    bpy.data.objects.remove(whole)
    striped(o, [dark], lambda f: 1 if f.index // 2 % (2 * (wide + 1)) > wide else 0)
    pivoted(one("SwayCape", [o]), on_pole(math.pi, 0.0, -0.045))
    gold, rim = material("gold", GOLD, 0.35), material("gold_dark", "#dd992c", 0.4)
    light = material("gold_light", "#ffdc72", 0.35)
    o = one("HangClasp", [disc([(0.048, -0.030, 1), (0.056, 0.004, 1), (0.052, 0.014, 1), (0.042, 0.012, 1), (0.038, 0.012, 0), (0.028, 0.024, 0), (0.0, 0.028, 0)], [gold, rim], (0, 0, 0), 18),
                          blob("shine", (0.011, 0.004, 0.008), (-0.013, -0.024, 0.013), light, around=6, rings=3)])
    o.location = on_pole(0, 0.050, -0.030)
    shiny(0.7)


def turned_round(point, a):
    x, y, z = point
    return np.array((x * math.cos(a) - z * math.sin(a), y, x * math.sin(a) + z * math.cos(a)))


def ladybug():
    red, black, soft = material("red", "#df3f36", 0.45), material("black", "#393a42", 0.6), material("spot", "#33333a", 0.6)
    rim = material("rim", "#b06a86", 0.6)
    gauze = material("gauze", "#f5dfee", 0.4)
    gauze.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.78
    gauze.blend_method = "BLEND"
    vein = material("vein", "#e3bdd2", 0.6)
    a, b, deep = 0.142, 0.200, 0.085
    for side, tag in ((-1, "L"), (1, "R")):
        middle = np.array((side * 0.098, 0.0, -0.150))

        def dome(x, z, out=0.0, side=side, middle=middle):
            """The hard wing hanging straight down, x, z = -1 .. 1: straighter inside, rounder outside and wider below."""
            r2 = min(1.0, x * x + z * z)
            w = a * (1.0 - 0.10 * z) * (0.80 if x < 0 else 1.0)
            return (middle[0] + side * x * w, 0.020 + (deep + out) * math.sqrt(1 - r2 * 0.985) ** 0.85 + out * 0.3, middle[2] + z * b)
        rings, around = 4, 18
        verts = [dome(math.sin(math.pi / 2 * i / rings) * math.sin(TAU * k / around), math.sin(math.pi / 2 * i / rings) * math.cos(TAU * k / around)) for i in range(1, rings + 1) for k in range(around)]
        verts += [dome(0, 0), (middle[0], 0.012, middle[2])]
        verts += [(v[0], 0.006, v[2]) for v in verts[(rings - 1) * around:rings * around]]
        top, low = rings * around, rings * around + 1
        faces = [(i * around + k, i * around + (k + 1) % around, (i + 1) * around + (k + 1) % around, (i + 1) * around + k) for i in range(rings - 1) for k in range(around)]
        faces += [(top, k, (k + 1) % around) for k in range(around)]
        edge = low + 1
        faces += [((rings - 1) * around + k, (rings - 1) * around + (k + 1) % around, edge + (k + 1) % around, edge + k) for k in range(around)]
        faces += [(low, edge + k, edge + (k + 1) % around) for k in range(around)]
        o = _object("case", verts, away(verts, faces, (middle[0], 0.03, middle[2])), red)
        parts = [striped(o, [black], lambda f: 1 if f.index >= (rings - 1) * around + 2 * around else 0)]
        for x, z, r in ((0.02, 0.60, 0.25), (0.60, 0.42, 0.22), (-0.42, 0.10, 0.22), (0.30, -0.05, 0.27), (0.62, -0.42, 0.22), (-0.10, -0.55, 0.26)):
            verts = [dome(x + r * math.sin(TAU * k / 9), z + r * 0.72 * math.cos(TAU * k / 9), 0.003) for k in range(9)] + [dome(x, z, 0.007)]
            parts.append(_object("spot", verts, away(verts, [(9, k, (k + 1) % 9) for k in range(9)], (middle[0], -0.1, middle[2])), soft))
        for o in parts:
            for v in o.data.vertices:
                v.co = turned_round(v.co, side * 0.50)
        o = one("Case" + tag, parts)
        o.location = (side * 0.040, 0.040, 0.120)
        # the thin wing under it
        line = smooth_way([(0.0, 0.0), (0.060, -0.10), (0.090, -0.22), (0.070, -0.335), (0.015, -0.365), (-0.045, -0.31), (-0.055, -0.18), (-0.030, -0.06), (0.0, 0.0)], 2)[:-1]

        def film_at(q, out=0.0, side=side):
            return turned_round((side * q[0], 0.012 * math.sin(q[1] * 12) + out, q[1]), side * 0.32)
        n = len(line)
        verts = [film_at(q) for q in line] + [film_at((0.015, -0.20), 0.012)]
        film = _object("film", [tuple(v) for v in verts], away(verts, [(n, k, (k + 1) % n) for k in range(n)], (0, -1, 0)), gauze)
        things = [tube("rim", [film_at(q) for q in line], 0.0065, rim, around=4, steps=1, closed=True, up=(0, 1, 0))]
        for x, z in ((0.055, -0.27), (0.012, -0.31), (-0.030, -0.25)):
            things.append(tube("vein", [film_at((0, -0.03), 0.004), film_at((x * 0.7, z * 0.55), 0.010), film_at((x, z), 0.006)], [0.005, 0.0045, 0.002], vein, around=3, steps=1, up=(0, 1, 0)))
        o = one("Flutter" + tag, things)
        join(o, [film])
        o.name = "Flutter" + tag
        o.location = (side * 0.030, 0.022, 0.100)
    parts = [pad("back", 0.115, 0.275, 0.062, black, at=(0, 0, 0.040), arch=0.6, inward=0.07, around=14)]
    for s in (-1, 1):
        parts.append(blob("lobe", (0.030, 0.034, 0.064), (s * 0.066, 0.052, 0.172), black, rot=(0, s * 0.75, 0), around=9, rings=6))
    parts.append(blob("neck", (0.050, 0.040, 0.040), (0, 0.035, 0.150), black, around=10, rings=5))
    parts.append(tube("belt", [(x, 0.030 - 1.1 * x * x, -0.135) for x in np.linspace(-0.13, 0.13, 5)], 0.022, black, around=6, steps=1, up=(0, 1, 0)))
    one("Frame", parts)
    straps("#43444d", "#43444d", 0.024, 0.013)
    shiny(0.5)


def basket():
    tans = [material("tan%d" % i, c, 0.85) for i, c in enumerate(("#dba058", "#c88843", "#e8b56e", "#b87a3a"))]
    rope, dark, cord = material("rope", "#a86d34", 0.85), material("dark", "#5e3a1e", 0.95), material("cord", "#8a5426", 0.85)
    at = np.array((0, 0.105, -0.02))
    around, rows = 16, 6

    def radius(z):  # z = 0 .. 1 from the bottom to the rim
        return 0.86 + 0.30 * math.sin(math.pi * min(1.0, 0.12 + z * 0.80)) - 0.10 * z

    def pot(a, z, out=0.0):
        r = radius(z)
        return at + np.array(((0.158 * r + out) * math.sin(a), max(-0.115, (0.118 * r + out) * -math.cos(a)), -0.185 + 0.345 * z))

    def weave(u, v):
        j = int(round(v * rows * 2))
        k = int(round(u * around)) % around
        a = TAU * k / around
        z = (j // 2 + (0.0 if j % 2 == 0 else 0.86)) / rows  # every row has a low and a high edge
        if j == 2 * rows:
            z = 1.0
        bulge = 0.006 if ((k // 2 + j // 2) % 2 == 0) else -0.004
        return pot(a, z, bulge if j < 2 * rows else 0.0)
    o = sheet("pot", weave, around, rows * 2, tans[0], closed=True)

    def shade(f):
        j, k = f.index // around, f.index % around
        if j % 2 == 1:
            return 3
        brick = (k // 2 + j // 2) % 2
        return (0, 2)[(k // 4 + j) % 2] if brick == 0 else 1
    parts = [striped(o, tans[1:], shade)]
    parts.append(blob("bottom", (0.150, 0.112, 0.022), at + (0, 0, -0.180), tans[3], around=12, rings=4))
    parts.append(tube("rim", [pot(TAU * k / 14, 1.0, 0.004) for k in range(14)], 0.017, rope, around=5, steps=1, closed=True))
    parts.append(blob("inside", (0.138, 0.100, 0.006), at + (0, 0, 0.158), dark, around=12, rings=3))
    # the lid lies askew: the fish holds it open
    tilt, lean = 0.34, 0.12

    def lid(q):
        x, y, z = q
        x, z = x * math.cos(tilt) + z * math.sin(tilt), -x * math.sin(tilt) + z * math.cos(tilt)
        y, z = y * math.cos(lean) - z * math.sin(lean), y * math.sin(lean) + z * math.cos(lean)
        return np.array((x - 0.012, y + at[1], z + 0.192))

    def plate(u, v):
        r, z = ((1.0, -0.012), (1.06, 0.0), (1.0, 0.012), (0.72, 0.022), (0.38, 0.029), (0.0, 0.032))[int(round(v * 5))]
        return lid((0.150 * r * math.sin(TAU * u), -0.114 * r * math.cos(TAU * u), z))
    parts.append(striped(sheet("lid", plate, 16, 5, tans[0], closed=True, caps=False), [tans[1], tans[2], rope],
                         lambda f: 3 if f.index < 32 else (0, 2, 1)[(f.index % 16 // 2 + f.index // 16) % 3]))
    parts.append(_object("under", [tuple(lid((0.150 * math.sin(TAU * k / 12), -0.114 * math.cos(TAU * k / 12), -0.012))) for k in range(12)], [list(range(12))], dark))
    if parts[-1].data.polygons[0].normal.z > 0:
        parts[-1].data.flip_normals()
    knot = pot(math.pi - 0.35, 0.93, 0.022)
    parts.append(blob("knot", (0.016, 0.014, 0.016), knot, cord, around=7, rings=4))
    for x, z, r in ((-0.030, -0.075, 0.0065), (0.022, -0.085, 0.0065), (-0.034, 0.030, 0.0065), (0.034, 0.028, 0.0065)):
        parts.append(tube("cord", [knot, knot + (x * 0.8, 0.012, z * 0.45), knot + (x, 0.006, z)], [r, r, r * 0.8], cord, around=5, steps=1, up=(0, 1, 0)))
    one("Pot", parts)
    # the fish dives into the basket, its tail wags
    blue, pale, fin = material("fish", "#79b3cd", 0.5), material("pale", "#b9dbe6", 0.5), material("fin", "#4f8fb0", 0.5)
    body = [(0.0, 0.0), (0.004, 0.07), (0.014, 0.125), (0.026, 0.165)]
    parts = [striped(tube("body", [(x, 0, z - 0.03) for x, z in [(-0.006, -0.05)] + body], [0.058, 0.056, 0.043, 0.027, 0.019], blue, around=10, steps=2, up=(0, 1, 0), wide=0.72), [pale],
                     lambda f: 1 if len(f.vertices) == 4 and (f.index % 10 in (0, 1, 8, 9)) else 0)]
    for turn, long in ((-0.55, 0.125), (0.75, 0.115)):
        d, w = np.array((math.sin(turn), 0, math.cos(turn))), np.array((math.cos(turn), 0, -math.sin(turn)))
        root = np.array((0.026, 0, 0.125))

        def lobe(u, v):
            t = TAU * u
            width = 0.014 + 0.026 * math.sin(math.pi * min(1.0, 0.15 + v * 0.78)) - 0.018 * v
            return root + d * long * v + w * math.cos(t) * width + np.array((0, 1, 0)) * math.sin(t) * 0.012 * (1 - 0.6 * v)
        parts.append(sheet("lobe", lobe, 8, 4, fin, closed=True, caps=True))
    o = one("Wag", parts)
    o.rotation_euler = (0, 0, 0)
    o.location = at + (0.080, 0.012, 0.172)
    straps("#9a6636", "#9a6636", 0.030, 0.013)


def fin():
    blue, dark, light, metal = material("blue", "#5595cc", 0.55), material("dark", "#3c6ea6", 0.7), material("light", "#74b0de", 0.55), material("metal", "#aab4c0", 0.5)
    lead = smooth_way([(0.020, 0.185), (0.150, 0.150), (0.265, 0.090), (0.355, 0.005), (0.405, -0.105)], 3)  # (away, along the back)
    trail = smooth_way([(0.020, -0.130), (0.100, -0.082), (0.200, -0.062), (0.300, -0.078), (0.385, -0.128)], 3)
    n = len(lead)

    def blade(u, v):
        i = int(round(v * (n - 1)))
        p, q = lead[i], trail[i]
        notch = 0.020 if i in (5, 7) else 0.0
        c, s = math.cos(TAU * u), math.sin(TAU * u)
        k = 0.5 - 0.5 * c  # 0 = the front edge
        at = p + (q + (0, notch) - p) * k
        thick = (0.046 * (1 - v) ** 0.7 + 0.012) * (1.0 + 0.55 * (1 - v) ** 6)
        return (power(s, 0.85) * thick * (1 - 0.35 * k), at[0], at[1])
    parts = [striped(sheet("blade", blade, 12, n - 1, blue, closed=True, caps=True), [dark], lambda f: 1 if len(f.vertices) == 4 and f.index < 12 * (n - 1) and f.index % 12 in (5, 6) else 0)]

    def saddle(u, v):  # a plate with four soft corners round the back
        c, s = math.cos(TAU * u), math.sin(TAU * u)
        r, y = ((0.93, -0.055), (1.0, -0.006), (0.985, 0.012), (0.70, 0.020), (0.0, 0.026))[int(round(v * 4))]
        x, z = power(c, 0.55) * 0.185 * r * (1 - 0.12 * power(s, 1)), power(s, 0.55) * 0.205 * r
        x *= 1 - 0.10 * (1 - min(1.0, abs(z) / 0.2))
        return (x, y - 1.25 * x * x + 0.004, z + 0.018)
    parts.append(striped(sheet("saddle", saddle, 28, 4, light, closed=True), [dark, blue], lambda f: 1 if f.index < 28 else 2 if f.index < 56 else 0))
    one("Fin", parts)
    o = straps("#3f70a8", "#3f70a8", 0.030, 0.013)
    more = []
    for a, z in ((1.45, 0.047),):
        for s in (-1, 1):
            corner = [on_pole(s * (a + x), 0.014, z + y) for x, y in ((-0.07, -0.026), (0.07, -0.026), (0.07, 0.026), (-0.07, 0.026))]
            more.append(tube("frame", corner, 0.007, metal, around=4, steps=1, closed=True))
    extra = one("extra", more)
    join(o, [extra])
    o.name = "Strap"


def clip(poly, at, n):
    """The part of a polygon on the side of a line opposite to n."""
    out = []
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]
        dp, dq = np.dot(p - at, n), np.dot(q - at, n)
        if dp <= 0:
            out.append(p)
        if dp * dq < 0:
            out.append(p + (q - p) * dp / (dp - dq))
    return out


def shell():
    green, light, line, rim = material("green", "#5fae52", 0.6), material("light", "#7cc463", 0.6), material("line", "#3a7a3b", 0.8), material("rim", "#a9cc62", 0.6)
    under = material("under", "#d9c98a", 0.8)
    a, b, deep = 0.190, 0.232, 0.120

    def dome(x, z, out=0.0):
        r2 = min(1.0, (x / a) ** 2 + (z / b) ** 2)
        n = np.array((x / a * 0.6, 0.75, z / b * 0.6))
        return tuple(np.array((x, 0.040 + deep * math.sqrt(1 - r2 * 0.97) ** 0.9, z)) + n * out)
    parts = [sheet("base", lambda u, v: dome(a * math.sin(TAU * u) * math.cos(v * math.pi / 2), b * math.cos(TAU * u) * math.cos(v * math.pi / 2)), 24, 4, line, closed=True)]
    seeds = [np.array(s, float) for s in ((0, 0), (0, 0.135), (0, -0.135), (0.118, 0.068), (-0.118, 0.068), (0.118, -0.068), (-0.118, -0.068), (0.105, 0.185), (-0.105, 0.185), (0.105, -0.185), (-0.105, -0.185))]
    for i, seed in enumerate(seeds):
        poly = [np.array((a * 0.93 * math.sin(TAU * k / 28), b * 0.93 * math.cos(TAU * k / 28))) for k in range(28)]
        for other in seeds:
            if other is not seed:
                poly = clip(poly, (seed + other) / 2, other - seed)
        middle = sum(poly) / len(poly)
        fine = []
        for k in range(len(poly)):  # no long straight edges on a round shell, no tiny ones either
            p, q = poly[k], poly[(k + 1) % len(poly)]
            if np.linalg.norm(q - p) < 0.018:
                continue
            fine += [p, (p + q) / 2] if np.linalg.norm(q - p) > 0.06 else [p]
        m = len(fine)
        verts = []
        for inset, lift in ((0.006, -0.004), (0.017, 0.012)):
            for p in fine:
                d = middle - p
                verts.append(dome(*(p + d * min(0.5, inset / np.linalg.norm(d))), lift))
        verts.append(dome(*middle, 0.020))
        faces = [(k, (k + 1) % m, m + (k + 1) % m, m + k) for k in range(m)] + [(m + k, m + (k + 1) % m, 2 * m) for k in range(m)]
        parts.append(_object("scute", verts, away(verts, faces, (middle[0] * 0.6, -0.12, middle[1] * 0.6)), light if i in (0, 3, 6, 8, 9) else green))
    blocks = 20
    turns = [TAU * (k // 2 + (0.0 if k % 2 == 0 else 0.14)) / blocks for k in range(2 * blocks)]
    cut = [(0.90, 0.064, 0.0), (0.99, 0.070, 1), (1.10, 0.052, 1), (1.13, 0.026, 1), (1.04, -0.012, 0.0), (0.86, -0.05, 0.0)]

    def edge(u, v):
        k = int(round(v * 2 * blocks)) % (2 * blocks)
        r, y, _ = cut[int(round(u * 6)) % 6]
        return (a * r * math.sin(turns[k]), y - 0.9 * (a * r * math.sin(turns[k])) ** 2, b * r * math.cos(turns[k]))
    parts.append(striped(sheet("rim", edge, 6, 2 * blocks, rim, closed=True), [line, under], lambda f: 2 if f.index % 6 in (4, 5) else 1 if (f.index // 6) % 2 == 0 else 0))
    parts.append(tube("handle", [(0.045 * math.cos(t), 0.020, 0.225 + 0.062 * math.sin(t)) for t in np.linspace(0, math.pi, 7)], 0.014, material("strap", "#8f6238", 0.85), around=5, steps=1, up=(0, 1, 0)))
    one("Shell", parts)
    straps("#8f6238", "#8f6238", 0.030, 0.013)
    shiny(0.6)


if __name__ == "__main__":
    build({"rainbowscarf": rainbow, "medal": medal, "bell": bell, "beads": beads, "donut": donut, "cape": cape, "ladybug": ladybug, "basket": basket, "fin": fin, "shell": shell})
