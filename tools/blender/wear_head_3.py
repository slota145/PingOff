"""Even more for heads, from docs/references/things_wear_3.jpg: bunny, cat, antlers, frog, unicorn, bee, icecream, earmuffs, bobble, umbrella.
Run through tools/blender/build.sh "wear_head_3.py [ids]".

Everything is modelled round the middle of the head of Kaniek. Headbands go over the head from cheek to cheek, a little in front of the tuft."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wear_head as w  # noqa: E402
from shapes import blob, material, parent, tube  # noqa: E402
from wear_head import TAU, curve, ease, grid, paint, sharp, unit  # noqa: E402
from wear_head_2 import dome, outside, ray, strip  # noqa: E402

LEAN = -0.050  # how far in front of the top the bands go
X, UP, FRONT = np.array((1.0, 0, 0)), np.array((0, 0, 1.0)), np.array((0, -1.0, 0))


# --- headbands ---

def over(t, out=0.0, x=0.0):
    """On the line of the band: t = angle from the top to the right (+X), x = along the skin to the back."""
    return ray(math.pi / 2, math.pi / 2 - t, out, x + LEAN * max(0.0, math.cos(t)))


def hoop(mat, wide=0.034, reach=1.74, n=20, thick=0.023):
    """The band with round ends: the ends reach the cheeks. Straps and glasses go under it."""
    rows = []
    for k in range(n + 1):
        t = -math.cos(math.pi * k / n) * 0.12 * reach + reach * 0.88 * (2 * k / n - 1)
        end = min(k, n - k)
        size = (0.42, 0.86, 1.0)[min(end, 2)]
        rows.append([over(t, 0.018 + thick * size * math.sin(q), wide * size * math.cos(q)) for q in np.arange(8) * TAU / 8])
    return grid("band", rows, mat, closed=True, caps=True)


def ear(path, side, wide, deep, inner, mat, pink, steps=2):
    """An ear along a path with a hollow front. side = its right edge; wide, deep and inner (how much of the width is pink) for each point."""
    line = curve(path, steps)
    at = np.arange(len(line)) / steps
    wide, deep, inner = (np.interp(at, range(len(path)), v) for v in (wide, deep, inner))
    rows = []
    for i, c in enumerate(line):
        d = unit(line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)])
        s = unit(np.array(side, float) - d * d.dot(side))
        f = np.cross(s, d)
        k = max(inner[i], 0.02)
        rim = 1.05 - 0.3 * min(1.0, k * 3)
        pit = rim - 0.75 * min(1.0, k * 2.2)
        cut = [(1, 0), ((1 + k) / 2, 1), (k, rim), (0, pit), (-k, rim), (-(1 + k) / 2, 1), (-1, 0), (-0.62, -0.85), (0, -1.1), (0.62, -0.85)]
        rows.append([c + s * x * wide[i] + f * y * deep[i] for x, y in cut])
    o = grid("ear", rows, mat, closed=True, caps=True)
    o.data.materials.append(pink)
    for i, face in enumerate(o.data.polygons):
        row = i // 10
        if i % 10 in (2, 3) and row < len(rows) - 1 and max(inner[row], inner[row + 1]) > 0.03:
            face.material_index = 1
    return sharp(o, 60)


def hang(name, parts, at, root, rough=0.7):
    """A part that bends round its own point."""
    paint(name, parts, rough=rough)
    parts[0].location = at
    parent(parts[0], bpy.data.objects[root])


def bunny():
    white, pink = material("fur", "#fbf9fc"), material("inside", "#ff9fae")
    paint("Bunny", [hoop(white)], rough=0.8)
    straight = ear([(0.012, 0, -0.045), (0, 0, 0.020), (-0.026, 0.004, 0.130), (-0.058, 0.014, 0.260), (-0.086, 0.026, 0.370), (-0.100, 0.034, 0.440), (-0.105, 0.036, 0.462)], (0.96, -0.12, 0.22),
                   (0.052, 0.060, 0.092, 0.112, 0.098, 0.060, 0.014), (0.034, 0.036, 0.036, 0.034, 0.030, 0.024, 0.008), (0, 0.10, 0.60, 0.64, 0.56, 0, 0), white, pink, 3)
    hang("SwayEarR", [straight], over(-0.40, 0.030), "Bunny", 0.8)
    # the other one is folded over: outwards, forward and down
    folded = ear([(-0.012, 0, -0.045), (0, 0, 0.020), (0.030, 0.012, 0.120), (0.066, 0.010, 0.215), (0.112, -0.028, 0.262), (0.168, -0.078, 0.226), (0.204, -0.108, 0.140), (0.216, -0.116, 0.062), (0.218, -0.117, 0.040)],
                 (0.80, 0.56, -0.20), (0.052, 0.060, 0.092, 0.106, 0.110, 0.108, 0.094, 0.052, 0.012), (0.034, 0.036, 0.036, 0.034, 0.032, 0.032, 0.030, 0.024, 0.008),
                 (0, 0.10, 0.60, 0.56, 0, 0, 0, 0, 0), white, pink, 3)
    hang("SwayEarL", [folded], over(0.40, 0.030), "Bunny", 0.8)


def cat():
    black, pink = material("fur", "#43434e"), material("inside", "#ff97a3")
    parts = [hoop(black, 0.036)]
    for s in (-1, 1):
        c = over(0.60 * s, 0.0)
        out = unit((0.62 * s, 0, 0.90))
        flat = np.array((0.88 * s, 0.10, -0.47)) * s
        path = [c + out * h for h in (-0.030, 0.022, 0.032, 0.062, 0.092, 0.122, 0.152, 0.180, 0.205, 0.226, 0.240, 0.248)]
        parts.append(ear(path, flat, (0.100, 0.126, 0.130, 0.118, 0.102, 0.086, 0.069, 0.053, 0.038, 0.026, 0.016, 0.006), (0.018, 0.026, 0.028, 0.032, 0.034, 0.032, 0.030, 0.027, 0.024, 0.020, 0.014, 0.006),
                         (0, 0, 0.66, 0.67, 0.67, 0.65, 0.62, 0.55, 0.42, 0, 0, 0), black, pink, 1))
    paint("Cat", parts, rough=0.75)


def holly(c, out, s, parts):
    green, dark, red = material("holly", "#4fa552"), material("holly_dark", "#3a8644"), w.RED
    side = unit(np.cross(UP, out))
    up = np.cross(out, side)
    for way, size, mat in ((side * -s * 0.75 + up * 0.75, 0.100, green), (side * s * 1.0 + up * 0.10, 0.090, dark)):
        way = unit(way)
        flat = np.cross(way, out)
        rows = []
        for t, wide, high in ((0.0, 0.10, 0.0), (0.22, 0.42, 0.10), (0.38, 0.24, 0.10), (0.58, 0.40, 0.12), (0.74, 0.20, 0.09), (1.0, 0.02, 0.0)):  # points at the edge
            rows.append([c + way * size * t + flat * size * wide * k + out * size * (high + (0.0 if k else 0.12)) for k in (-1, 0, 1)])
        parts.append(grid("leaf", rows, mat, both=True))
    for a in (0.4, 2.5, 4.6):
        parts.append(blob("berry", (0.027, 0.027, 0.027), c + (side * math.cos(a) + up * math.sin(a)) * 0.024 + out * 0.022, red, around=7, rings=4))


def antlers():
    brown, horn, pink = material("band", "#9c6238"), material("horn", "#a9703f"), material("inside", "#f3bf90")
    parts = [hoop(brown)]
    for s in (-1, 1):
        def turn(p):
            return np.array((p[0] * s, p[1], p[2]))
        base = over(0.34, 0.010)
        beam = [(0, 0, 0), (0.030, 0.004, 0.090), (0.082, 0.012, 0.170), (0.118, 0.016, 0.260), (0.112, 0.010, 0.350), (0.096, 0.004, 0.410), (0.093, 0.003, 0.424)]
        parts.append(tube("beam", [turn(base + p) for p in beam], [0.038, 0.034, 0.033, 0.031, 0.027, 0.022, 0.008], horn, around=6, steps=2, up=(0, 1, 0)))
        for line, fat in (([(0.052, 0.008, 0.130), (0.012, -0.012, 0.180), (-0.006, -0.020, 0.222), (-0.007, -0.020, 0.234)], 0.025),
                          ([(0.092, 0.014, 0.185), (0.160, 0.004, 0.210), (0.206, -0.004, 0.262), (0.211, -0.005, 0.274)], 0.027),
                          ([(0.116, 0.016, 0.275), (0.166, 0.020, 0.312), (0.186, 0.022, 0.360), (0.187, 0.022, 0.372)], 0.024)):
            parts.append(tube("tine", [turn(base + p) for p in line], [fat, fat, fat * 0.84, fat * 0.3], horn, around=6, steps=2, up=(0, 1, 0)))
        c = over(0.86, 0.016)
        way = np.array((0.95, 0.10, 0.18))
        path = [turn(c + way * q + UP * z) for q, z in ((-0.02, 0), (0.022, 0.004), (0.060, 0.007), (0.102, 0.008), (0.146, 0.004), (0.184, -0.004), (0.206, -0.010))]
        parts.append(ear(path, (0.05, -0.30 * s, -0.95 * s), (0.034, 0.052, 0.072, 0.077, 0.063, 0.036, 0.009), (0.024, 0.026, 0.026, 0.025, 0.022, 0.016, 0.006), (0, 0.40, 0.60, 0.62, 0.58, 0, 0), brown, pink, 1))
        c = over(0.40 * s, 0.050, -0.030)
        holly(c, unit((0.35 * s, -0.90, 0.45)), s, parts)
    paint("Antlers", parts, rough=0.75)


def unicorn():
    band, white, pink = material("band", "#f7b2d9"), material("fur", "#fdfbff"), material("inside", "#ff9db4")
    gold, light = material("horn", "#ffc93c"), material("horn_light", "#ffdf7a")
    lilac, rose = material("lilac", "#b79bf0"), material("rose", "#ff8fb4")
    parts = [hoop(band)]
    base, way = over(0.0, 0.004), unit((0, -0.20, 1.0))
    side = np.cross(way, X)
    rows, n, k = [], 20, 10
    for i in range(n + 1):  # a rope of two strands, thinner and thinner: the edges of the faces go round with them
        t = i / n
        r = 0.080 * (1 - t) ** 0.85 + 0.010
        row = []
        for j in range(k):
            q = TAU * (j + i) / k
            row.append(base + way * 0.385 * t + (X * math.cos(q) + side * math.sin(q)) * r * (0.72 + 0.34 * abs(math.sin(TAU * j / k)) ** 0.6))
        rows.append(row)
    horn = grid("horn", rows, gold, closed=True, caps=True)
    horn.data.materials.append(light)
    for i, f in enumerate(horn.data.polygons):
        f.material_index = int(i < n * k and i % (k // 2) == 2)
    parts.append(horn)
    for s in (-1, 1):
        c = over(0.66 * s, 0.0)
        out = np.array((0.52 * s, 0, 0.85))
        flat = np.array((0.85 * s, 0.10, -0.52)) * s
        path = [c + out * h for h in (0.0, 0.026, 0.032, 0.062, 0.092, 0.122, 0.152, 0.178, 0.200, 0.214, 0.221)]
        parts.append(ear(path, flat, (0.030, 0.076, 0.082, 0.089, 0.088, 0.079, 0.063, 0.046, 0.029, 0.016, 0.006), (0.010, 0.022, 0.028, 0.032, 0.032, 0.030, 0.028, 0.024, 0.020, 0.013, 0.006),
                         (0, 0, 0.56, 0.64, 0.67, 0.65, 0.60, 0.46, 0, 0, 0), white, pink, 1))
        c = over(0.31 * s, 0.040, -0.036)
        out = unit((0.30 * s, -0.86, 0.55))
        parts += w.flower(c + out * 0.012, out, 0.082 if s > 0 else 0.070, w.SUN, rose if s > 0 else lilac, math.pi / 2, 20)
        for a, size in ((0.95, 0.105), (-0.55, 0.085)) if s > 0 else ((-0.50, 0.090),):
            parts.append(w.leaf(c - out * 0.022, X * s * math.cos(a) + UP * math.sin(a), out, size))
    paint("Unicorn", parts, rough=0.5)


def bee():
    brown, wire, ball = material("band", "#6a4a38"), material("wire", "#54392b"), material("ball", "#ffd23c")
    light = material("shine", "#fff2b0")
    paint("Bee", [hoop(brown)], rough=0.6)
    for s, tag in ((-1, "R"), (1, "L")):
        way = unit((0.62 * s, -0.04, 0.80))
        a, b = unit(np.cross(way, FRONT)), None
        b = np.cross(way, a)
        path = [way * -0.020, way * 0.030]
        n = 22
        for k in range(n + 1):
            t = k / n
            wide = 0.042 * min(1.0, 4 * t, 4 * (1 - t))
            q = TAU * 2.75 * t
            path.append(way * (0.045 + 0.150 * t) + (a * math.cos(q) + b * math.sin(q)) * wide)
        path += [way * 0.215, way * 0.250]
        c = way * 0.290
        parts = [tube("spring", path, 0.0125, wire, around=5, steps=1, up=(0.3, 1, 0.2)), blob("ball", (0.080, 0.080, 0.080), c, ball, around=16, rings=11),
                 blob("shine", (0.020, 0.005, 0.015), c + np.array((-0.030, -0.0665, 0.034)), light, rot=(-0.5, 0.4, -0.42), around=8, rings=4)]
        hang("SwayBall" + tag, parts, over(0.40 * s, 0.030), "Bee", 0.35)


# --- warm things ---

def fluffy(name, at, size, mat, around=18, rings=10, deep=0.16, waves=9):
    """A ball of wool."""
    o = blob(name, (size, size, size), (0, 0, 0), mat, around=around, rings=rings)
    for v in o.data.vertices:
        a, e = math.atan2(v.co.y, v.co.x), math.asin(max(-1, min(1, v.co.z / size)))
        k = 1.0 + deep * math.cos(waves * a) * math.cos(e) ** 0.7 * (1 if round((e / math.pi + 0.5) * rings) % 2 else -1)
        v.co = [v.co[i] * k + at[i] for i in range(3)]
    return o


def earmuffs():
    blue, dark, wool, shade = material("band", "#62bdec"), material("band_dark", "#3f97cc"), material("wool", "#fbfaf6"), material("wool_dark", "#cfd6e6")
    rows, n = [], 20
    for k in range(n + 1):
        t = 1.46 * (2 * k / n - 1)
        r = 0.430
        c = np.array((r * math.sin(t), LEAN * 1.2 * max(0.0, math.cos(t)), r * math.cos(t) + 0.006))
        out = np.array((math.sin(t), 0, math.cos(t)))
        rows.append([c + UP * 0 + np.array((0, y * 0.046, 0)) + out * h for y, h in ((-1, -0.012), (-0.86, 0.014), (0.86, 0.014), (1, -0.012), (0.8, -0.020), (-0.8, -0.020))])
    band = grid("band", rows, blue, closed=True, caps=True)
    band.data.materials.append(dark)
    for i, f in enumerate(band.data.polygons):
        if i < n * 6 and i % 6 in (3, 4, 5):
            f.material_index = 1
    parts = [sharp(band, 50)]
    for s in (-1, 1):  # two rolls of wool, one on the ear and one outside, with a hollow in the middle
        rolls = [(0.050, 0.372), (0.112, 0.366), (0.148, 0.392), (0.150, 0.422), (0.126, 0.444), (0.142, 0.464), (0.134, 0.500), (0.096, 0.524), (0.056, 0.514), (0.030, 0.494)]
        rows, m = [], 24
        for i, (r, x) in enumerate(rolls):
            row = []
            for j, q in enumerate(np.arange(m) * TAU / m):
                puff = (0.010 if (2 * j + 3 * i) % 6 < 2 else -0.004) * (0 < i < 8)  # lumps in every second place of the next row
                row.append(np.array(((x + puff * 0.7) * s, (r + puff) * math.cos(q), 0.010 + (r + puff) * math.sin(q))))
            rows.append(row)
        o = grid("wool", rows, wool, closed=True, caps=True)
        o.data.materials.append(shade)
        for i, f in enumerate(o.data.polygons):
            if i // m >= 8 or i // m == 0:
                f.material_index = 1
        parts.append(o)
    paint("Earmuffs", parts, rough=0.9)


def brim(a):
    """The lower edge of woollen hats: over the eyes, lower at the back."""
    return 0.40 + 0.15 * math.cos(a)


def cuff(mat, dark, ribs=14):
    """The turned-up edge with grooves between its ribs."""
    turns = [TAU * (k // 3 + (0.0, 0.10, 0.90)[k % 3] + 0.5) / ribs for k in range(ribs * 3 + 1)]
    cut = [(0.0, -0.006), (-0.030, 0.038), (0.0, 0.066), (0.14, 0.088), (0.29, 0.092), (0.31, 0.030)]
    rows = []
    for k, a in enumerate(turns):
        dent = 0.78 if k % 3 == 0 else 1.0
        rows.append([ray(a, brim(a) + x, h if h < 0 else h * dent) for x, h in cut])
    o = outside(grid("cuff", rows, mat))
    o.data.materials.append(dark)
    for i, f in enumerate(o.data.polygons):
        if i % 5 == 0 or i // 5 % 3 != 1 and i % 5 < 4:
            f.material_index = 1
    return o


def bobble():
    red, deep, blue, white = material("wool", "#e8453f"), material("wool_dark", "#c23434"), material("blue", "#3f6fb8"), material("white", "#fbf6ee")
    around = 32

    def out(a, t):
        rib = 0.0045 * (1 if round(a / TAU * around) % 2 else -1) * (1 - t)
        return 0.040 + 0.150 * t ** 1.4 + rib
    hat = dome("hat", brim, out, red, around, 10)
    for m in (blue, white):
        hat.data.materials.append(m)
    rings = [0, 0, 0, 1, 1, 2, 0, 0, 2, 1, 1, 1]
    for i, f in enumerate(hat.data.polygons):
        f.material_index = rings[min(i // around, 11)]
    paint("Bobble", [hat, cuff(red, deep)], rough=0.9)
    top = ray(0, math.pi / 2, 0.172)
    hang("SwayPompom", [fluffy("ball", (0, 0, 0.075), 0.108, material("pompom", "#f04c48"), 20, 10, 0.10, 10)], top, "Bobble", 0.9)


def disc(at, out, size, mat, squash=1.0, bulge=0.25, around=12):
    """A spot that lies on something."""
    out = unit(out)
    x = unit(np.cross(UP, out))
    y = np.cross(out, x)
    rows = [[at + (x * math.cos(q) + y * math.sin(q) * squash) * size * r + out * size * h for q in np.arange(around) * TAU / around] for r, h in ((1.0, 0.0), (0.7, bulge * 0.6), (0.02, bulge))]
    o = grid("spot", [r + r[:1] for r in rows], mat)
    return outside(o, at - out)


def frog():
    green, deep, light = material("wool", "#7cc355"), material("wool_dark", "#5a9c3c"), material("cuff", "#8fd062")
    ink, blush, spot = material("ink", "#26331f"), material("blush", "#ff9a8c"), material("spot", "#b4e08a")

    def lift(t):
        return 0.040 + 0.110 * ease(t * 1.2)

    def on(a, up, more=0.0):
        e = brim(a)
        return ray(a, up, lift((up - e) / (math.pi / 2 - 0.03 - e)) + more)

    def normal(a, up):
        return unit(on(a, up, 0.3) - on(a, up))
    parts = [dome("hat", brim, lambda a, t: lift(t), green, 24, 7), cuff(light, deep)]
    for s in (-1, 1):
        parts.append(disc(on(0.52 * s, 1.00, 0.006), normal(0.52 * s, 1.00), 0.044, blush, 0.72, 0.06, 10))
        parts.append(disc(on(0.10 * s, 1.22, 0.005), normal(0.10 * s, 1.22), 0.0105, ink, 1.2, 0.1, 7))
    smile = [on(a, 1.065 + 0.62 * a * a, 0.004) for a in np.linspace(-0.32, 0.32, 9)]
    parts.append(tube("smile", smile, [0.004] + [0.0085] * 7 + [0.004], ink, around=5, steps=1))
    paint("Frog", parts, rough=0.85)
    for s, tag in ((-1, "R"), (1, "L")):
        c = np.array((0.030 * s, -0.020, 0.062))
        look = unit((0.10 * s, -0.95, 0.16))
        eye = [blob("lid", (0.112, 0.100, 0.112), c, green, around=13, rings=9),
               disc(c + look * 0.080, look, 0.080, w.WHITE, 1.0, 0.42, 14), disc(c + look * 0.1065, look, 0.046, ink, 1.0, 0.22, 12)]
        eye.append(disc(c + look * 0.1190 + np.array((-0.014, 0, 0.016)), look, 0.0135, w.WHITE, 1.0, 0.2, 7))
        hang("SwayLid" + tag, eye, ray(math.pi / 2 * s, 1.05, 0.088, -0.05 * s), "Frog", 0.6)


# --- for laughs ---

def icecream():
    pink, cream, waffle, line = material("berry", "#ff9cbb"), material("cream", "#fff4dc"), material("waffle", "#f0b765"), material("waffle_dark", "#c98838")
    red, stem = material("cherry", "#e0313f"), material("stem", "#8a4a35")

    def melt(a):
        """The edge runs down in drops."""
        return 0.60 + 0.07 * math.cos(a) + 0.075 * math.cos(6 * a + 0.4) + 0.045 * math.cos(3 * a + 2.0)

    def body(up, edge):
        """How thick the ice is: a fat edge, a waist and the ball."""
        d = up - edge
        return float(np.interp(d, (0, 0.05, 0.13, 0.22, 0.32, 0.46, 0.65, 0.98), (0.020, 0.046, 0.054, 0.046, 0.056, 0.092, 0.122, 0.140)))
    turns = np.arange(36) * TAU / 36
    rows = [[ray(a, melt(a) + 0.03, -0.006) for a in turns], [ray(a, melt(a) - 0.01, 0.012) for a in turns]]
    for d in (0.05, 0.13, 0.22, 0.32, 0.46, 0.62):
        rows.append([ray(a, melt(a) + d * (1.0 if d < 0.2 else 1 + (0.60 - melt(a)) * d * 0.9), body(melt(a) + d, melt(a))) for a in turns])
    rows.append([ray(a, 1.45, 0.130) for a in turns])
    ice = grid("ice", rows, pink, closed=True)
    parts = [ice]

    def top(a, up, more=0.0):
        return ray(a, up, 0.118 + 0.050 * ease((up - 0.95) / 0.5) + more)

    def sauce(a):
        return 1.03 + 0.055 * math.cos(7 * a) + 0.035 * math.cos(4 * a + 1)
    rows = [[ray(a, sauce(a) + 0.02, 0.085) for a in turns[::1]], [top(a, sauce(a) - 0.01, -0.006) for a in turns], [top(a, sauce(a) + 0.04, 0.012) for a in turns]]
    rows += [[top(a, sauce(a) + (1.54 - sauce(a)) * t, 0.012) for a in turns] for t in (0.45, 1.0)]
    parts.append(outside(grid("sauce", [r + r[:1] for r in rows], cream), (0, 0, 0.2)))
    # the cone, upside down and crooked
    root, way = np.array((0.055, 0.020, 0.480)), unit((0.36, 0.10, 0.93))
    x = unit(np.cross(way, FRONT))
    y = np.cross(way, x)
    wide, tall = 0.160, 0.430

    def cone(q, t, out=0.0):
        r = wide * (1 - t) + 0.016 * t + out
        return root + way * tall * t + (x * math.cos(q) + y * math.sin(q)) * r
    rows = [[cone(q, t, out) for q in np.arange(16) * TAU / 16] for t, out in ((-0.03, 0.0), (-0.02, 0.012), (0.075, 0.012), (0.09, 0.0), (0.96, 0.0), (1.0, -0.010))]
    parts.append(sharp(grid("cone", rows, waffle, closed=True, caps=True), 50))
    for k in range(7):  # lines both ways round it
        for s in (-1, 1):
            strips = []
            for i in range(8):
                t = 0.10 + 0.82 * i / 7
                q = TAU * k / 7 + s * 2.1 * t
                strips.append([cone(q - s * 0.0, t - 0.015, 0.0035), cone(q, t + 0.015, 0.0035)])
            parts.append(outside(grid("line", strips, line), root + way * 0.2))
    colours = [w.SKY, w.RED, w.SUN, material("mint", "#5ccba0"), material("violet", "#a87be0")]
    for k in range(13):
        a, up = k * 2.399, 1.12 + 0.13 * ((k * 0.618) % 1.0)
        c, n = top(a, up, 0.014), unit(top(a, up, 0.3) - top(a, up))
        s = unit(np.cross(n, (math.cos(k * 1.7), math.sin(k * 1.7), 0.3)))
        parts.append(tube("sprinkle", [c - s * 0.024, c + s * 0.024], 0.0105, colours[k % 5], around=5, steps=1, up=n))
    c = top(-0.62, 1.22, 0.058)
    parts.append(blob("cherry", (0.066, 0.066, 0.062), c, red, around=14, rings=9))
    parts.append(blob("shine", (0.016, 0.004, 0.011), c + np.array((-0.022, -0.054, 0.030)), material("shine", "#ffb3b8"), rot=(-0.5, 0.4, -0.4), around=7, rings=4))
    parts.append(tube("stem", [c + UP * 0.050, c + np.array((-0.004, 0, 0.100)), c + np.array((0.022, 0, 0.150))], [0.008, 0.007, 0.010], stem, around=5, steps=3))
    paint("Icecream", parts, rough=0.5)


def umbrella():
    """On a ring over the head; the canopy turns. High and small enough to see the eyes from above."""
    yellow, blue, under_y, under_b = material("yellow", "#ffd043"), material("blue", "#4a90e0"), material("yellow_dark", "#e0a92c"), material("blue_dark", "#356fb8")
    ring, gold = material("ring", "#d9cdb8"), material("tip", "#e8b45a")
    turns = np.linspace(0, TAU, 25)
    cut = [(-0.070, -0.006), (-0.076, 0.026), (0, 0.032), (0.076, 0.030), (0.070, -0.006)]
    parts = [strip("ring", [lambda x, h, a=a: ray(a, 0.90 + 0.06 * math.cos(a) + x, h) for a in turns], cut, ring)]
    high = 0.770
    for a in np.arange(4) * TAU / 4 + TAU / 8:
        parts.append(tube("arm", [ray(a, 0.93, 0.016), ray(a, 1.15, 0.060), (0.020 * math.sin(a), -0.020 * math.cos(a), 0.500)], 0.0125, ring, around=5, steps=3))
    parts.append(tube("pole", [(0, 0, 0.470), (0, 0, high - 0.02)], 0.020, ring, around=7, steps=1))
    paint("Umbrella", parts, rough=0.5)
    n, rings, wide, drop = 24, 5, 0.560, 0.255

    def roof(j, t, low=0.0):
        a = TAU * j / n
        bay = (0.0, 1.0, 1.0)[j % 3]  # the cloth hangs between the ribs, its edge is cut in curves
        r = wide * math.sin(1.25 * t) / math.sin(1.25) * (1 - 0.075 * bay * t ** 2)
        z = -drop * (1 - math.cos(1.25 * t)) / (1 - math.cos(1.25)) + 0.034 * bay * t ** 4 - 0.010 * bay * math.sin(math.pi * t)
        return np.array((r * math.sin(a), -r * math.cos(a), z - low))
    parts = []
    for low, mats in ((0.0, (yellow, blue)), (0.007, (under_y, under_b))):
        rows = [[roof(j, 0.02 + 0.98 * i / rings, low) for j in range(n + 1)] for i in range(rings + 1)]
        cloth = outside(grid("cloth", rows, mats[0]), (0, 0, -1.0))
        cloth.data.materials.append(mats[1])
        for i, f in enumerate(cloth.data.polygons):
            f.material_index = (i % n) // 3 % 2
        if low:
            cloth.data.flip_normals()
        parts.append(sharp(cloth, 80))
    for j in range(0, n, 3):
        parts.append(blob("tip", (0.0165, 0.0165, 0.0165), roof(j, 1.0) * np.array((1.012, 1.012, 1)) - UP * 0.004, gold, around=6, rings=4))
    parts.append(sharp(tube("top", [(0, 0, -0.03), (0, 0, 0.018), (0, 0, 0.070), (0, 0, 0.078)], [0.034, 0.030, 0.017, 0.007], gold, around=8, steps=1), 60))
    hang("SpinCanopy", parts, (0, 0, high), "Umbrella", 0.55)


THINGS = {"bunny": bunny, "cat": cat, "antlers": antlers, "frog": frog, "unicorn": unicorn, "bee": bee, "icecream": icecream, "earmuffs": earmuffs, "bobble": bobble,
          "umbrella": umbrella}
if __name__ == "__main__":
    w.build(THINGS)
