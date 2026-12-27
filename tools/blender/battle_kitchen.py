"""Snowball battle, things of the chef, lava, sleepy, beanie, ice, dragon, firefighter, bottle and gold: assets/models/battle/<name>.glb,
made like those of battle_props.py: they look to -Y. tools/blender/build.sh battle_kitchen.py, only some: "battle_kitchen.py volcano pompom"."""
import math
import os
import random
import sys

import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
from battle_props import ICE, ICE_DARK, SHADE, SNOW, TAU, ball, blob, box, dye, look, lumpy, made, mix, place, ring, rope, sheet, slab, smooth, snow_shade, sparkle, stick, turned, unit  # noqa: E402,F401
from furniture_kit import pillow  # noqa: E402

HONEY, HONEY_LIGHT, HONEY_DARK = "#f7a516", "#ffd868", "#d67c0c"
LAVA, LAVA_HOT, CRUST = "#ff5a14", "#ffd23a", "#5b3a34"
WATER, WATER_DARK, FOAM = "#6fcdf7", "#2f93dc", "#ffffff"


# --- the chef ---

def cake(r, high, seed, around=24):
    """One pancake lying flat, its bottom at z = 0: pale edge, baked face."""
    def q(a):
        return 1 + 0.022 * math.sin(3 * a + seed) + 0.014 * math.sin(5 * a + 2 * seed)
    o = turned([(r * 0.86, 0.0), (r * 0.98, high * 0.22), (r, high * 0.5), (r * 0.97, high * 0.80), (r * 0.86, high), (r * 0.45, high * 1.05), (r * 0.02, high * 1.04)], (0, 0, 0), "#ffe0a0", around=around, sharp=80)
    for p in o.data.vertices:
        k = q(math.atan2(p.co.y, p.co.x))
        p.co = (p.co.x * k, p.co.y * k, p.co.z)
    o.data.update()

    def shade(p, n, c):
        far = math.hypot(p.x, p.y) / r
        brown = mix("#d98534", "#b05f1c", 0.7 * smooth(0.5, 0.95, far) + 0.3 * math.sin(7 * p.x / r + seed) * math.sin(6 * p.y / r))
        return mix(mix(c, "#f3c878", 0.4 * max(0.0, -n.z)), brown, smooth(0.30, 0.62, abs(n.z)))
    return dye(o, shade)


def honey_top(r, z, seed, drips, low):
    """Honey poured on a round thing: tongues hang over the edge."""
    parts = [dye(turned([(r * 0.62, 0.0), (r * 0.68, 0.016), (r * 0.55, 0.035), (r * 0.02, 0.040)], (0, 0, z), HONEY, "shine", 20, 80), lambda p, n, c: mix(c, HONEY_LIGHT, 0.6 * max(0.0, n.z) * smooth(0.3, -0.4, p.x + p.y)))]
    rnd = random.Random(seed)
    for k in range(drips):
        a = TAU * (k + rnd.uniform(-0.2, 0.2)) / drips
        c, s, h = math.cos(a), math.sin(a), low * rnd.uniform(0.45, 1.0)
        o = rope([(r * 0.45 * c, r * 0.45 * s, z + 0.012), (r * 0.90 * c, r * 0.90 * s, z + 0.012), (r * 1.035 * c, r * 1.035 * s, z - 0.035), (r * 1.045 * c, r * 1.045 * s, z - h)], [0.045, 0.045, 0.040, 0.050], HONEY, "shine", 6, 2)
        parts += [dye(o, lambda p, n, c_: mix(c_, HONEY_DARK, 0.6 * max(0.0, -n.z))), ball((r * 1.045 * c, r * 1.045 * s, z - h), (0.055, 0.055, 0.062), HONEY, "shine", 7, 4)]
    return parts


def butter(at, w, turn=0.4):
    o = box((0, 0, 0), (w, w * 0.82, w * 0.55), "#ffe777", "shine", w * 0.14, segments=2)
    return place(dye(o, lambda p, n, c: mix(mix(c, "#fffbd0", 0.7 * max(0.0, n.z)), "#f0b93a", 0.55 * max(0.0, 0.2 - n.z))), at, (0, 0, turn))


def pancake():
    """Flies lying flat and turns round z; radius 0.36 m, the origin in the middle."""
    parts = [place(cake(0.36, 0.105, 1.0, 18), (0, 0, -0.05))] + honey_top(0.27, 0.055, 3, 0, 0.06) + [dye(ball((0.20 * math.cos(a), 0.20 * math.sin(a), 0.066), (0.085, 0.065, 0.02), HONEY, "shine", 9, 4, (0, 0, a))) for a in (0.5, 2.4, 3.9, 5.3)] + [butter((0.02, 0.0, 0.125), 0.17)]
    made("Pancake", parts)


def pancaketower():
    """A tower of seven pancakes, 1.5 m high, on the snow: P0 ... P6 lie one on another (pivots: their middles), Top = honey and butter."""
    z, high = 0.0, 0.185
    for k in range(7):
        r = 0.74 - 0.035 * k
        x, y = 0.045 * math.sin(2.1 * k), 0.04 * math.cos(1.7 * k)
        made("P%d" % k, [place(cake(r, high, k * 1.3, 20), (x, y, z))], (x, y, z))
        z += high * 0.97
    top = honey_top(0.50, z, 5, 9, 0.75)
    top += [butter((0.02, -0.02, z + 0.10), 0.30), butter((-0.20, 0.10, z + 0.075), 0.17, 1.2)]
    made("Top", top, (0, 0, z))


# --- lava ---

def lava_paint(p, n, c):
    k = 0.5 + 0.5 * math.sin(9 * p.x + 3 * math.sin(7 * p.y)) * math.sin(8 * p.y + 2 * p.x)
    return mix(mix(LAVA, "#d92c0a", 0.7 * (1 - k)), LAVA_HOT, 0.85 * smooth(0.62, 0.95, k))


def lavablob():
    """A drop of lava with bits of crust, flies to -Y with a tail; radius 0.24 m, the origin in the middle."""
    r = 0.24
    o = blob("b", (r, r * 1.08, r * 0.95), (0, 0, 0), look(LAVA, "glow"), around=16, rings=10)
    parts = [dye(o, lambda p, n, c: mix(lava_paint(p * 1.4, n, c), "#ffb52e", 0.7 * smooth(0.5, 1.0, float(np.dot(n, unit((-0.3, -0.5, 0.8)))))))]
    tail = rope([(0, 0.02, 0), (0, 0.20, 0.02), (0.02, 0.36, 0.05), (0, 0.52, 0.03)], [0.20, 0.15, 0.075, 0.008], LAVA, "glow", 10, 3)
    parts.append(dye(tail, lambda p, n, c: mix("#ff8a22", "#c8290a", smooth(0.08, 0.42, p.y))))
    for x, y, z, s in ((0.13, 0.42, 0.10, 0.045), (-0.12, 0.38, -0.05, 0.040), (0.03, 0.62, 0.05, 0.035)):
        parts.append(ball((x, y, z), s, "#ffb02a", "glow", 6, 4))
    rnd = random.Random(2)
    for k in range(13):  # big plates of crust, close together: a rock with glowing cracks (small spots look like a football)
        z = 1 - 2 * (k + 0.5) / 13
        a, q = k * 2.399963 + rnd.uniform(-0.12, 0.12), math.sqrt(1 - z * z)
        d = np.array((q * math.cos(a), q * math.sin(a), z))
        o = ball((0, 0, 0), (rnd.uniform(0.150, 0.185), rnd.uniform(0.112, 0.128), 0.042), CRUST, around=5 + k % 3, rings=4)
        o.data.transform(Matrix.Rotation(rnd.uniform(0, 3), 4, "Z"))
        o.data.transform(Vector((0, 0, 1)).rotation_difference(Vector(d)).to_matrix().to_4x4())
        parts.append(place(dye(o, lambda p, n, c: mix(mix(c, "#3e2624", 0.6 * max(0.0, -n.z)), "#94604c", 0.6 * max(0.0, n.z))), tuple(d * r * 0.965)))
    made("Blob", parts)


def lavapool():
    """A puddle of lava in a crater of melted snow, radius 1 m (its lava 0.86), nearly flat; the origin on the snow."""
    around = 26

    def edge(a):
        return 1 + 0.07 * math.sin(3 * a + 1) + 0.05 * math.sin(5 * a)

    def rim(u, v):
        a = TAU * u
        rr, z = [(1.10, 0.0), (1.03, 0.09), (0.93, 0.15), (0.84, 0.12), (0.80, 0.02)][round(v * 4)]
        return rr * edge(a) * math.cos(a), rr * edge(a) * math.sin(a), z * (1 + 0.35 * math.sin(7 * a) * math.sin(4 * a + 1))
    parts = [dye(sheet("rim", rim, around, 4, look(SNOW), closed=True), lambda p, n, c: mix(mix(c, SHADE, 0.35 * max(0.0, 0.7 - n.z)), "#ffb27a", 0.8 * smooth(0.93, 0.82, math.hypot(p.x, p.y))))]

    def lake(u, v):
        a = TAU * u
        return 0.85 * v * edge(a) * math.cos(a), 0.85 * v * edge(a) * math.sin(a), 0.055 + 0.015 * math.sin(6 * v + 3 * a)
    parts.append(dye(sheet("lake", lake, around, 9, look(LAVA, "glow"), closed=True), lambda p, n, c: mix(lava_paint(p, n, c), "#a92408", 0.55 * smooth(0.66, 0.86, math.hypot(p.x, p.y)))))
    rnd = random.Random(4)
    for x, y, s in ((0.10, -0.16, 0.15), (-0.30, 0.20, 0.10), (0.34, 0.26, 0.08)):  # few bubbles, many would be a pizza
        parts.append(dye(ball((x, y, 0.05), (s, s, s * 0.7), LAVA, "glow", 10, 6), lambda p, n, c: mix("#ff6a18", LAVA_HOT, smooth(0.3, 1.0, n.z))))
    for k in range(7):  # floating crust along the shore
        a, q = TAU * k / 7 + rnd.uniform(-0.25, 0.25), rnd.uniform(0.52, 0.68)
        o = ball((0, 0, 0), (rnd.uniform(0.08, 0.13), rnd.uniform(0.17, 0.26), 0.045), CRUST, around=6, rings=4)
        parts.append(place(dye(o, lambda p, n, c: mix(c, "#94604c", 0.5 * max(0.0, n.z))), (q * math.cos(a), q * math.sin(a), 0.065), (0, 0, a)))
    for k in range(8):
        a = TAU * k / 8 + 0.3
        parts.append(dye(ball((1.05 * math.cos(a), 1.05 * math.sin(a), 0.02), (0.12, 0.10, 0.075), SNOW, around=7, rings=5), snow_shade(0.0, 0.1)))
    made("Pool", parts)


def volcano():
    """A small volcano, 1.75 m high, 2.6 m wide, snow round its foot; the glowing mouth is open. The origin on the snow."""
    prof = [(1.18, 0.0), (0.98, 0.16), (0.80, 0.42), (0.62, 0.76), (0.47, 1.12), (0.38, 1.42), (0.37, 1.60), (0.31, 1.66), (0.24, 1.56), (0.02, 1.48)]
    around = 40

    def ridge(a, z):
        return 1 + (0.085 * math.sin(7 * a + 0.5) + 0.055 * math.sin(11 * a + 2)) * smooth(1.62, 0.7, z)

    def hill(u, v):
        a = TAU * u
        r, z = prof[round(v * (len(prof) - 1))]
        q = r * ridge(a, z)
        return q * math.cos(a), q * math.sin(a), z + (0.06 * math.sin(4 * a + 1) if 1.4 < z < 1.7 else 0.0)

    def rock(p, n, c):
        a, r = math.atan2(p.y, p.x), math.hypot(p.x, p.y)
        c = mix(mix("#8a5a48", "#54332f", 0.55 + 0.45 * math.sin(7 * a + 0.5 + math.pi)), "#c08667", 0.35 * max(0.0, n.z))
        c = mix(c, "#fbfdff", smooth(0.34, 0.16, p.z + 0.10 * math.sin(6 * a)))
        return mix(c, "#ffcf3a" if r < 0.27 else "#ff7a1c", smooth(1.50, 1.62, p.z) if r > 0.33 else 1.0 if p.z > 1.4 else 0.0)
    parts = [dye(sheet("hill", hill, around, len(prof) - 1, look("#7a4c3e"), closed=True), rock)]
    parts.append(dye(turned([(0.31, 0.0), (0.28, 0.03), (0.02, 0.05)], (0, 0, 1.55), LAVA_HOT, "glow", 16, 80), lambda p, n, c: mix("#fff0a0", "#ff9a22", smooth(0.05, 0.30, math.hypot(p.x, p.y)))))
    for a, low, w in ((-1.75, 0.34, 0.090), (-0.9, 0.62, 0.070), (-2.7, 0.55, 0.075), (0.3, 0.50, 0.075), (1.5, 0.45, 0.080), (2.6, 0.75, 0.065)):  # lava runs down
        pts = []
        for z in np.linspace(1.66, low, 6):
            r = float(np.interp(z, [q[1] for q in prof[:8]], [q[0] for q in prof[:8]]))
            b = a + 0.10 * math.sin(5 * z + a)
            pts.append((r * ridge(b, z) * math.cos(b), r * ridge(b, z) * math.sin(b), z))
        parts.append(dye(rope(pts, [w * 1.25, w, w * 0.9, w * 0.85, w * 0.9, w * 1.05], LAVA, "glow", 8, 3), lambda p, n, c: mix(mix("#ff4a10", "#ffb52a", smooth(0.5, 1.7, p.z)), "#fff0a0", 0.6 * smooth(0.75, 1.0, float(np.dot(n, unit((-0.3, -0.7, 0.6))))))))
        parts.append(ball(pts[-1], (w * 1.25, w * 1.25, w * 1.3), "#ff5a14", "glow", 9, 6))
    for k in range(11):
        a = TAU * k / 11 + 0.15
        s = 0.20 + 0.06 * math.sin(5 * k)
        parts.append(dye(ball((1.18 * math.cos(a), 1.18 * math.sin(a), 0.02), (s * 1.25, s, s * 0.62), SNOW, around=9, rings=6), snow_shade(0.0, 0.16)))
    made("Volcano", parts)


# --- sleepy ---

def softpillow():
    """0.72 m wide, the origin in the middle, lies flat."""
    parts = pillow((0, 0, 0), (0.74, 0.54, 0.30), "#f4f8ff", n=9, puff=1.0)
    for k, (x, y) in enumerate(((-0.335, -0.235), (0.335, -0.235), (0.335, 0.235), (-0.335, 0.235))):
        parts.append(ball((x, y, 0), (0.045, 0.045, 0.035), "#7f9ff0", around=7, rings=5))
    line = [(-0.33, -0.23, 0), (0, -0.248, 0), (0.33, -0.23, 0), (0.342, 0, 0), (0.33, 0.23, 0), (0, 0.248, 0), (-0.33, 0.23, 0), (-0.342, 0, 0)]
    parts.append(rope(line, 0.024, "#7f9ff0", around=5, steps=2, closed=True))
    made("Pillow", parts)


def dreamcloud():
    """A lilac cloud with a sleeping moon, three pillows and stars, 2.7 m wide; its belly is at z = 0."""
    parts = []
    for x, y, z, r in ((0, 0, 0.38, 0.56), (-0.62, 0.02, 0.32, 0.46), (0.64, 0.0, 0.32, 0.47), (-1.08, 0.0, 0.26, 0.32), (1.10, 0.02, 0.27, 0.33), (-0.32, -0.36, 0.26, 0.38), (0.36, -0.38, 0.26, 0.40), (0.02, 0.38, 0.34, 0.44), (-0.80, -0.26, 0.20, 0.30), (0.84, -0.26, 0.20, 0.30)):
        parts.append(dye(ball((x, y, z), (r, r * 0.86, r * 0.62), "#e9ddff", around=14, rings=9), lambda p, n, c: mix(mix("#b79af0", "#f6efff", smooth(-0.5, 0.7, n.z + 0.3 * p.z)), "#ffd6ef", 0.35 * smooth(0.2, 1.0, n.x))))
    n = 22  # the moon: a thick crescent, asleep
    out = [(0.50 * math.cos(a), 0.50 * math.sin(a)) for a in np.linspace(math.radians(62), math.radians(298), n)]
    inn = [(0.19 + 0.385 * math.cos(a), 0.385 * math.sin(a)) for a in np.linspace(math.radians(290), math.radians(70), n)]
    moon = [(-x, z) for x, z in out + inn][::-1]
    o = slab(moon, -0.12, 0.12, "#ffd95e", "soft", 0.05, segments=2)
    parts.append(place(dye(o, lambda p, m, c: mix(mix(c, "#fff3b0", 0.6 * max(0.0, m.z) + 0.25 * (p.y < -0.1)), "#eda92c", 0.6 * smooth(0.0, -0.45, p.z))), (0.16, 0.02, 1.12), (-0.25, 0.30, 0)))
    for x, z in ((0.395, 1.20),):
        parts.append(rope([(x - 0.07, -0.175, z + 0.02), (x, -0.155, z - 0.025), (x + 0.07, -0.175, z + 0.02)], 0.016, "#8a5a1c", around=5, steps=3))
        parts.append(rope([(x - 0.10, -0.12, z - 0.24), (x - 0.03, -0.11, z - 0.27), (x + 0.03, -0.13, z - 0.24)], 0.014, "#8a5a1c", around=5, steps=3))
    for x, y, z, t, c in ((-0.62, -0.28, 0.72, (0.5, 0.25, 0.3), "#cfe2ff"), (0.78, -0.24, 0.70, (0.55, -0.2, -0.35), "#ffd9ec"), (-0.12, -0.52, 0.52, (0.7, 0.0, 0.1), "#ffffff")):
        parts += pillow((x, y, z), (0.62, 0.44, 0.24), c, t, n=6)
    for x, y, z, r in ((-1.20, -0.25, 0.85, 0.15), (-0.55, 0, 1.45, 0.13), (1.15, -0.1, 1.05, 0.17), (0.95, -0.4, 0.05, 0.12), (-0.55, -0.55, 0.0, 0.13)):
        parts.append(sparkle((x, y, z), r, "#ffe27a"))
    made("Cloud", parts)


def zzz():
    """A fat letter Z, 0.4 m high, looks to -Y; the origin in the middle."""
    pts = [(-0.17, 0.20), (-0.17, 0.10), (0.03, 0.10), (-0.18, -0.12), (-0.18, -0.20), (0.18, -0.20), (0.18, -0.10), (-0.03, -0.10), (0.18, 0.12), (0.18, 0.20)]
    back = [(x * 1.0 + (0.035 if x > 0 else -0.035), z + (0.035 if z > 0 else -0.035)) for x, z in pts]
    front = slab(pts, -0.05, 0.0, "#8a7bff", "glow", 0.0)
    made("Z", [front, place(slab(back, 0.0, 0.03, "#ffffff", "glow"), (0, 0, 0))])


# --- beanie ---

def pompom():
    """A woollen ball with a red ring for the band; radius 0.27 m, the origin in the middle."""
    r = 0.255
    rnd = random.Random(8)
    parts = [ball((0, 0, 0), r * 0.92, "#f3ead9", around=12, rings=8)]
    n = 30
    for k in range(n):
        z = 1 - 2 * (k + 0.5) / n
        a = k * 2.399963
        q = math.sqrt(1 - z * z)
        d = np.array((q * math.cos(a), q * math.sin(a), z))
        s = rnd.uniform(0.080, 0.100)
        parts.append(dye(ball(tuple(d * r * rnd.uniform(0.90, 1.0)), s, "#fffaf0", around=6, rings=4), lambda p, m, c, d=d: mix(c, "#c9b99f", 0.75 * smooth(0.45, -0.5, float(np.dot(m, d))))))
    parts.append(ring((0, 0.30, 0), 0.062, 0.022, "#d8323a", count=12, around=5, flat="x"))
    made("Pompom", parts)


def bighat():
    """A huge knitted hat lying in the air: its opening looks to -Y, the pompom to +Y; 1.9 m wide, 1.9 m long, the origin in the middle of the opening."""
    around, r = 36, 0.86

    def cap(u, v):
        a, t = TAU * u, v * math.pi / 2
        q = r * math.cos(t) ** 0.72 if v < 1 else 0.02
        knit = 1 + 0.030 * math.cos(12 * a) * (1 - v) ** 0.3
        return q * knit * math.cos(a), 0.12 + 1.12 * math.sin(t), q * knit * math.sin(a)

    def wool(p, n, c):
        a, k = math.atan2(p.z, p.x), p.y
        stitch = abs(math.sin(15 * k + 1.6 * abs(math.sin(6 * a))))
        c = mix(c, "#a3202b", 0.55 * smooth(0.2, -0.9, math.cos(12 * a)) + 0.35 * smooth(0.75, 1.0, stitch))
        return mix(c, "#ff7d78", 0.35 * smooth(0.1, 0.9, n.z))
    parts = [dye(sheet("cap", cap, around, 11, look("#dc3540"), closed=True), wool)]
    inside = sheet("in", lambda u, v: (0.80 * (1 - v * 0.75) * math.cos(-TAU * u), 0.02 + 0.75 * v, 0.80 * (1 - v * 0.75) * math.sin(-TAU * u)), 24, 3, look("#7c1420"), closed=True)
    inside.data.flip_normals()
    parts.append(dye(inside, lambda p, n, c: mix("#8fdcff", "#7c1420", smooth(0.55, 0.05, p.y))))
    parts.append(dye(ball((0, 0.72, 0), (0.36, 0.05, 0.36), "#dff6ff", "glow", 14, 5), None))

    def brim(u, v):
        a, b = TAU * u, TAU * v
        k = 1 + 0.10 * math.cos(24 * a)
        return (r + 0.02 + 0.125 * k * math.cos(b)) * math.cos(a), 0.06 + 0.20 * math.sin(b), (r + 0.02 + 0.125 * k * math.cos(b)) * math.sin(a)
    parts.append(dye(sheet("brim", brim, 72, 6, look("#e94650"), closed=True), lambda p, n, c: mix(mix(c, "#a3202b", 0.6 * smooth(0.0, -0.8, math.cos(24 * math.atan2(p.z, p.x)))), "#ff8f88", 0.3 * max(0.0, n.z))))
    rnd = random.Random(5)
    for k in range(34):
        z = 1 - 2 * (k + 0.5) / 34
        a, q = k * 2.399963, math.sqrt(1 - z * z)
        d = np.array((q * math.cos(a), q * math.sin(a), z))
        parts.append(dye(ball(tuple(np.array((0, 1.42, 0)) + d * 0.25), rnd.uniform(0.10, 0.125), "#fffaf0", around=7, rings=5), lambda p, m, c, d=d: mix(c, "#c9b99f", 0.6 * smooth(0.4, -0.5, float(np.dot(m, d))))))
    parts.append(ball((0, 1.42, 0), 0.24, "#efe4d0", around=8, rings=6))
    made("Hat", parts)


# --- ice ---

def gem(at, toward, long, wide, sides=6):
    d = unit(toward)
    o = shapes.crystal("gem", at, toward, long, wide, look(ICE, "shine"), sides)

    def shade(p, n, c):
        t = float(np.dot(np.array(p) - np.array(at), d)) / long
        c = mix(mix("#2583dd", "#8fdcff", smooth(0.0, 0.65, t)), "#f4fdff", 0.7 * smooth(0.6, 1.0, t))
        return mix(c, "#ffffff", 0.55 * smooth(0.15, 0.8, float(np.dot(n, unit((-0.75, -0.35, 0.45))))) + 0.0) if n.x < 0.35 else mix(c, "#2f86cf", 0.38)
    return dye(o, shade)


def icespikes():
    """Points of ice that have come out of the snow, 1.15 m high, 0.9 m wide; the origin on the snow."""
    parts = [gem((0, 0, -0.05), (0.02, -0.03, 1), 1.20, 0.150)]
    for x, y, a, b, long, w in ((0.20, -0.06, 0.22, -0.05, 0.86, 0.115), (-0.20, -0.04, -0.20, -0.06, 0.94, 0.120), (0.36, 0.06, 0.42, 0.05, 0.56, 0.090), (-0.35, 0.05, -0.40, 0.05, 0.60, 0.092), (0.08, -0.22, 0.08, -0.35, 0.56, 0.090), (-0.10, 0.20, -0.08, 0.30, 0.74, 0.100)):
        parts.append(gem((x, y, -0.05), (a, b, 1), long, w))
    for x, y, s in ((0.30, -0.18, 0.20), (-0.28, -0.20, 0.22), (0, -0.32, 0.17), (0.42, 0.10, 0.17), (-0.42, 0.08, 0.17), (0.05, 0.28, 0.20)):
        parts.append(dye(ball((x, y, 0), (s * 0.95, s * 0.8, s * 0.42), SNOW, around=8, rings=5), snow_shade(0.0, 0.12)))
    made("Spikes", parts)


def bigcrystal():
    """A bunch of great crystals, 2.5 m high and 2.6 m wide; the origin on the snow."""
    parts = [gem((0, 0.05, -0.1), (0.02, 0, 1), 2.60, 0.40, 7)]
    for x, y, a, b, long, w in ((0.40, -0.10, 0.34, -0.10, 1.75, 0.27), (-0.40, -0.08, -0.32, -0.08, 1.95, 0.29), (0.62, 0.10, 0.75, 0.05, 1.35, 0.22), (-0.62, 0.10, -0.78, 0.05, 1.40, 0.22), (0.16, -0.40, 0.15, -0.40, 1.25, 0.22),
                             (-0.25, -0.42, -0.28, -0.62, 0.95, 0.18), (0.48, -0.40, 0.62, -0.60, 0.90, 0.16), (0.85, -0.05, 1.3, -0.1, 0.85, 0.15), (-0.86, -0.06, -1.35, -0.1, 0.85, 0.15), (0.1, 0.45, 0.1, 0.45, 1.55, 0.25)):
        parts.append(gem((x, y, -0.05), (a, b, 1), long, w))
    for k in range(10):
        a = TAU * k / 10
        s = 0.24 + 0.05 * math.sin(3 * k)
        parts.append(dye(ball((0.88 * math.cos(a), 0.75 * math.sin(a), 0), (s * 1.25, s, s * 0.65), SNOW, around=9, rings=5), snow_shade(0.0, 0.16)))
    for x, y, z, r in ((0.30, -0.45, 1.85, 0.20), (-0.55, -0.40, 1.55, 0.15), (0.85, -0.3, 1.15, 0.14)):
        parts.append(sparkle((x, y, z), r, "#ffffff"))
    made("Crystal", parts)


# --- the dragon ---

def fire_paint(front, back):
    """White-yellow in front, then orange, red at the tips behind."""
    def shade(p, n, c):
        t = (p.y - front) / (back - front)
        c = mix(mix("#fff7c4", "#ffcf3a", smooth(0.0, 0.28, t)), "#ff8a1c", smooth(0.22, 0.58, t))
        return mix(c, "#f04a16", smooth(0.55, 1.0, t))
    return shade


def dragonfire():
    """A flame flying to -Y with curling tongues behind, 0.95 m long, radius of its head 0.24 m; the origin in the head."""
    parts = [ball((0, -0.02, 0), (0.235, 0.26, 0.225), "#ffcf3a", "glow", 14, 9)]
    for pts, r in ((((0, 0.0, 0.02), (0, 0.30, 0.08), (0.03, 0.52, 0.02), (0.0, 0.72, 0.14)), (0.20, 0.155, 0.085, 0.006)), (((0.08, 0.02, 0.10), (0.16, 0.24, 0.23), (0.10, 0.40, 0.36), (0.02, 0.44, 0.27)), (0.13, 0.100, 0.050, 0.006)),
                   (((-0.10, 0.02, 0.04), (-0.25, 0.24, 0.08), (-0.31, 0.46, 0.00), (-0.23, 0.56, 0.06)), (0.13, 0.095, 0.045, 0.006)), (((0.10, 0.02, -0.03), (0.26, 0.22, -0.01), (0.33, 0.42, 0.08), (0.27, 0.54, 0.02)), (0.12, 0.090, 0.045, 0.006))):
        parts.append(rope(pts, list(r), "#ff8a1c", "glow", 9, 4))
    made("Flame", [dye(o, fire_paint(-0.26, 0.68)) for o in parts])


def dragonbreath():
    """A long flame out of a mouth at the origin, 1 m long to -Y, 0.55 m wide at its end (stretched in the game)."""
    parts = []

    def body(u, v):
        a = TAU * u
        r = 0.045 + 0.20 * v ** 0.8 * (1 - 0.55 * smooth(0.80, 1.0, v)) * (1 + 0.16 * math.sin(4 * a + 9 * v))
        return r * math.cos(a), -0.88 * v, r * math.sin(a) + 0.04 * v

    def paint(p, n, c):
        t = -p.y
        c = mix(mix("#fffbd8", "#ffd640", smooth(0.05, 0.35, t)), "#ff8f1e", smooth(0.30, 0.72, t))
        return mix(c, "#f2501a", 0.85 * smooth(0.70, 1.0, t) + 0.0)
    parts.append(sheet("body", body, 20, 12, look("#ffcf3a", "glow"), closed=True, caps=True))
    for k in range(8):
        a = TAU * k / 8 + 0.2
        x, z, s = math.cos(a), math.sin(a), 0.80 + 0.2 * (k % 2)
        parts.append(rope([(0.13 * x, -0.50, 0.03 + 0.13 * z), (0.22 * x, -0.72, 0.04 + 0.22 * z), (0.23 * x, -0.90 * s - 0.05, 0.06 + 0.24 * z), (0.16 * x, -1.08 * s, 0.10 + 0.20 * z)], [0.07, 0.085, 0.05, 0.004], "#ff8a1c", "glow", 7, 3))
    made("Breath", [dye(o, paint) for o in parts])


def littledragon():
    """A small friendly dragon in the air, 1.2 m high, looks to -Y; WingL and WingR beat (they turn round y), the origin under its feet."""
    green, dark, light, cream, horn = "#4fb54a", "#2f8436", "#7fd36a", "#f6e6a6", "#f7dca0"
    skin = lambda p, n, c: mix(mix(c, light, 0.45 * max(0.0, n.z)), dark, 0.45 * max(0.0, 0.1 - n.z))  # noqa: E731
    parts = [dye(ball((0, 0.02, 0.42), (0.255, 0.235, 0.32), green, around=16, rings=11), lambda p, n, c: mix(skin(p, n, c), mix(cream, "#dcbf72", 0.5 * smooth(0.6, 1.0, abs(math.sin(24 * p.z)))), smooth(0.55, 0.75, -n.y - 0.25 * abs(n.x)))),
             dye(ball((0, -0.06, 0.90), (0.285, 0.265, 0.255), green, around=16, rings=11), skin), dye(ball((0, -0.27, 0.835), (0.185, 0.175, 0.125), light, around=14, rings=8), skin),
             ball((0, -0.405, 0.785), (0.090, 0.050, 0.052), "#8c2436", around=10, rings=6)]
    for s in (-1, 1):
        parts += [ball((s * 0.125, -0.255, 0.985), (0.082, 0.060, 0.100), "#ffffff", "shine", 11, 7), ball((s * 0.122, -0.300, 0.985), (0.052, 0.030, 0.070), "#3a2a20", "shine", 9, 6), ball((s * 0.122 + 0.018, -0.328, 1.015), (0.020, 0.010, 0.024), "#ffffff", "glow", 6, 4),
                  ball((s * 0.060, -0.425, 0.885), (0.020, 0.014, 0.016), dark, around=6, rings=4), ball((s * 0.215, -0.225, 0.86), (0.045, 0.028, 0.032), "#ff9d8a", around=7, rings=4),
                  rope([(s * 0.13, 0.0, 1.10), (s * 0.20, 0.04, 1.24), (s * 0.17, 0.08, 1.36)], [0.055, 0.040, 0.008], horn, around=8, steps=3), dye(ball((s * 0.275, 0.02, 0.94), (0.10, 0.03, 0.06), green, around=8, rings=5, rot=(0, -s * 0.5, 0)), skin),
                  dye(ball((s * 0.14, -0.08, 0.10), (0.095, 0.14, 0.085), green, around=10, rings=6), skin), dye(rope([(s * 0.21, -0.06, 0.54), (s * 0.31, -0.17, 0.46), (s * 0.27, -0.27, 0.49)], [0.065, 0.055, 0.050], green, around=8, steps=3), skin)]
        for q in (-1, 0, 1):
            parts.append(ball((s * 0.14 + q * 0.050, -0.205, 0.085), (0.022, 0.030, 0.024), horn, around=6, rings=4))
    parts.append(dye(rope([(0, 0.16, 0.26), (0.06, 0.38, 0.12), (0.24, 0.52, 0.12), (0.36, 0.46, 0.28)], [0.14, 0.095, 0.060, 0.030], green, around=9, steps=4), skin))
    parts.append(ball((0.38, 0.45, 0.33), (0.075, 0.03, 0.085), "#ffb03a", around=7, rings=5))
    for y, z, w in ((0.06, 1.16, 0.07), (0.17, 1.06, 0.075), (0.21, 0.92, 0.07), (0.24, 0.64, 0.075), (0.26, 0.46, 0.075)):
        parts.append(ball((0, y, z), (0.020, w * 0.8, w), "#ffb03a", around=6, rings=5, rot=(0.7, 0, 0)))
    body = made("Dragon", parts)
    for s, name in ((1, "WingL"), (-1, "WingR")):
        wing = [(0.12, 0.60), (0.40, 0.96), (0.78, 0.98), (0.70, 0.76), (0.60, 0.72), (0.55, 0.55), (0.42, 0.58), (0.34, 0.44), (0.20, 0.50)]
        pts = [(s * x, z) for x, z in wing][::-s]
        o = [dye(slab(pts, 0.17, 0.20, "#8fd36a", "soft", 0.008), lambda p, n, c: mix("#ffd27a", "#79c45a", smooth(0.25, 0.75, abs(p.x))))]
        for b in (2, 4, 6):
            o.append(stick((s * 0.40, 0.185, 0.94), (s * wing[b][0], 0.185, wing[b][1]), 0.020, dark, around=6, end=0.010))
        o.append(rope([(s * 0.12, 0.185, 0.60), (s * 0.30, 0.185, 0.80), (s * 0.40, 0.185, 0.96)], 0.030, dark, around=7, steps=2))
        made(name, o, (s * 0.14, 0.185, 0.62), body)


# --- the firefighter ---

def hosenozzle():
    """A brass nozzle on a red hose, points to -Y, the tip at the origin, 0.95 m long."""
    brass, bd = "#e9b03c", "#a8701c"
    prof = [(0.055, 0.0), (0.075, 0.01), (0.075, 0.05), (0.058, 0.07), (0.085, 0.26), (0.115, 0.28), (0.115, 0.36), (0.095, 0.38), (0.095, 0.44), (0.02, 0.45)]
    o = dye(turned(prof, (0, 0, 0), brass, "shine", 16), lambda p, n, c: mix(mix(c, "#fff0b0", 0.6 * smooth(0.5, 1.0, n.y * -0.9 + 0.1)), bd, 0.7 * smooth(0.2, 0.9, n.y)))
    parts = [place(o, (0, 0, 0), (-math.pi / 2, 0, 0))]
    parts.append(ball((0, -0.004, 0), (0.05, 0.012, 0.05), "#3f6f9c", around=10, rings=4))
    hose = rope([(0, 0.40, 0), (0, 0.60, -0.03), (0.05, 0.78, -0.16), (0.12, 0.88, -0.42), (0.16, 0.92, -0.62)], 0.085, "#dd3b34", around=10, steps=4)
    parts.append(dye(hose, lambda p, n, c: mix(mix(c, "#ff8a74", 0.5 * max(0.0, n.z)), "#a3201e", 0.45 * smooth(0.7, 1.0, abs(math.sin(38 * p.y + 20 * p.z))))))
    made("Nozzle", parts)


def waterjet():
    """A piece of a stream of water flying to -Y, 1.2 m long, radius 0.2 m; the origin in its middle."""
    def body(u, v):
        a = TAU * u
        r = 0.175 * math.sin(math.pi * min(1.0, 0.10 + 0.86 * v)) ** 0.6 * (1 + 0.14 * math.sin(3 * a + 11 * v))
        return r * math.cos(a), -0.62 + 1.24 * v, r * math.sin(a)
    o = sheet("jet", body, 12, 9, look(WATER, "glow"), closed=True, caps=True)
    parts = [dye(o, lambda p, n, c: mix(mix("#4ab4f0", "#ffffff", 0.75 * smooth(0.55, 1.1, n.z + 0.35 * math.sin(9 * p.y))), WATER_DARK, 0.6 * smooth(0.0, -0.8, n.z)))]
    for x, y, z, s in ((0.16, -0.30, 0.10, 0.065), (-0.17, 0.05, 0.12, 0.055), (0.05, -0.50, 0.17, 0.05), (0.15, 0.36, 0.06, 0.05), (-0.13, -0.42, -0.05, 0.06)):
        parts.append(ball((x, y, z), s, "#dff5ff", "glow", 7, 5))
    made("Jet", parts)


def waterdrop():
    """A fat drop of water with little ones behind, flies to -Y; radius 0.2 m, the origin in the middle."""
    parts = []
    for x, y, z, s in ((0, 0, 0, 0.20), (0.03, 0.25, 0.05, 0.125), (-0.04, 0.42, 0.00, 0.085), (0.02, 0.56, 0.06, 0.055), (0.17, 0.10, 0.12, 0.05), (-0.17, 0.05, 0.10, 0.045)):
        parts.append(dye(ball((x, y, z), s, "#4ab4f0", "glow", 12 if s > 0.1 else 7, 8 if s > 0.1 else 5), lambda p, n, c: mix(mix(c, "#2384d6", 0.8 * smooth(0.1, -0.8, n.z)), "#ffffff", 0.95 * smooth(0.80, 0.90, float(np.dot(n, unit((-0.4, -0.2, 0.9))))) + 0.35 * max(0.0, n.z))))
    made("Drop", parts)


def arcs(parts, count, high, out, wide, turn=0.0, low=0.05, gap=2.0):
    """Water that rises in the middle and falls outwards in bows; gap = leaves out those towards -Y (below 1), so that one sees what is under it."""
    for k in range(count):
        a = TAU * k / count + turn
        if -math.sin(a) > gap:
            continue
        c, s = math.cos(a), math.sin(a)
        pts = [(0.04 * c, 0.04 * s, high * 0.55), (out * 0.18 * c, out * 0.18 * s, high * 0.95), (out * 0.50 * c, out * 0.50 * s, high), (out * 0.82 * c, out * 0.82 * s, high * 0.72), (out * c, out * s, high * 0.30 + low)]
        o = rope(pts, [wide * 0.9, wide, wide * 1.05, wide * 0.8, wide * 0.25], WATER, "glow", 6, 3, wide=1.5)
        parts.append(dye(o, lambda p, n, c_: mix(mix(WATER, "#ffffff", 0.85 * smooth(0.1, 0.9, n.z + 0.3 * math.sin(14 * math.hypot(p.x, p.y)))), WATER_DARK, 0.6 * smooth(0.0, -0.8, n.z))))
        for q, d in ((1.06, 0.12), (0.92, 0.42)):
            parts.append(ball((out * q * c, out * q * s, high * d), wide * 0.62, "#dff5ff", "glow", 6, 4))


def hydrant():
    """A red hydrant, 1.15 m high; the origin on the snow. Water = its fountain (scale it), pivot at the top."""
    red, dark, light = "#e23a35", "#9f1d22", "#ff7a66"
    prof = [(0.30, 0.0), (0.31, 0.05), (0.27, 0.09), (0.22, 0.12), (0.215, 0.66), (0.29, 0.69), (0.30, 0.75), (0.27, 0.79), (0.255, 0.90), (0.19, 1.00), (0.09, 1.06), (0.085, 1.14), (0.02, 1.15)]
    def paint(p, n, c):
        return mix(mix(c, light, 0.55 * smooth(0.45, 0.95, float(np.dot(n, unit((-0.5, -0.6, 0.6)))))), dark, 0.6 * smooth(0.0, 0.9, 0.4 * n.x - 0.7 * n.z + 0.2))
    parts = [dye(turned(prof, (0, 0, 0), red, "shine", 20), paint)]
    for d, r in (((0, -1), 0.125), ((1, 0), 0.105), ((-1, 0), 0.105)):
        x, y = d
        parts += [dye(stick((x * 0.18, y * 0.18, 0.46), (x * 0.32, y * 0.32, 0.46), r, red, "shine", 14), paint), stick((x * 0.32, y * 0.32, 0.46), (x * 0.37, y * 0.37, 0.46), r * 0.78, "#f2b83c", "shine", 6)]
    for k in range(8):
        a = TAU * k / 8 + 0.2
        parts.append(ball((0.27 * math.cos(a), 0.27 * math.sin(a), 0.765), 0.030, "#f2b83c", "shine", 6, 4))
    for k in range(7):
        a = TAU * k / 7
        parts.append(dye(ball((0.36 * math.cos(a), 0.36 * math.sin(a), 0), (0.17, 0.15, 0.10), SNOW, around=8, rings=5), snow_shade(0.0, 0.1)))
    body = made("Hydrant", parts)
    w = [dye(rope([(0, 0, 0), (0, 0, 0.35), (0, 0, 0.75)], [0.085, 0.12, 0.17], WATER, "glow", 10, 4), lambda p, n, c: mix(c, "#ffffff", 0.7 * smooth(0.2, 0.9, math.sin(9 * p.z + 3 * n.x))))]
    arcs(w, 11, 1.05, 1.15, 0.085, 0.14, gap=0.55)
    arcs(w, 7, 1.35, 0.55, 0.075, 0.22, gap=0.55)
    for o in w:
        o.data.transform(__import__("mathutils").Matrix.Translation((0, 0, 1.10)))
    made("Water", w, (0, 0, 1.10), body)


# --- the bottle ---

def sportbottle():
    """A turquoise drinking bottle held slanting: its nozzle points to -Y; the tip at the origin, 0.8 m long."""
    teal, dark, light = "#25b8b0", "#137c86", "#8ff0e6"
    prof = [(0.13, 0.0), (0.165, 0.02), (0.17, 0.06), (0.17, 0.20), (0.150, 0.25), (0.150, 0.31), (0.17, 0.36), (0.168, 0.44), (0.12, 0.49), (0.02, 0.50)]
    cap = [(0.125, 0.47), (0.135, 0.48), (0.135, 0.57), (0.115, 0.59), (0.055, 0.62), (0.050, 0.69), (0.066, 0.70), (0.066, 0.75), (0.035, 0.79), (0.02, 0.79)]
    parts = [dye(turned(prof, (0, 0, 0), teal, "shine", 18, 60), lambda p, n, c: mix(mix(c, light, 0.75 * smooth(0.55, 0.95, float(np.dot(n, unit((-0.6, 0.7, 0.1)))))), dark, 0.55 * smooth(0.0, 1.0, n.x))),
             turned(cap, (0, 0, 0), "#1f6fc4", "shine", 16)]
    parts.append(rope([(0.05, 0.165, 0.10), (-0.02, 0.172, 0.14), (0.0, 0.172, 0.06), (0.05, 0.165, 0.10)], 0.012, "#ffffff", around=5, steps=2))
    for o in parts:
        dye(o)
        place(place(o, (0, 0, -0.79)), (0, 0, 0), (math.pi / 2, 0, 0))
    made("Bottle", parts)


def geyser():
    """A ring of stones, 1.7 m wide, on the snow; Water = the column that shoots up out of it, 2.3 m high (scale it), pivot on the snow."""
    rnd = random.Random(11)
    parts = []
    for k in range(9):
        a = TAU * k / 9 + rnd.uniform(-0.1, 0.1)
        s = rnd.uniform(0.20, 0.29)
        o = blob("s", (s * 1.15, s, s * 0.85), (0.60 * math.cos(a), 0.60 * math.sin(a), 0.05), look("#8c95a5"), rot=(rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), a), around=8, rings=5)
        parts.append(dye(o, lambda p, n, c: mix(mix(c, "#5c6577", 0.8 * max(0.0, 0.25 - n.z)), "#ffffff", 0.95 * smooth(0.70, 0.85, n.z + 0.1 * math.sin(20 * p.x)))))
    for k in range(9):
        a = TAU * (k + 0.5) / 9
        parts.append(dye(ball((0.86 * math.cos(a), 0.86 * math.sin(a), 0), (0.20, 0.17, 0.11), SNOW, around=8, rings=5), snow_shade(0.0, 0.1)))
    parts.append(dye(turned([(0.52, 0.0), (0.50, 0.05), (0.02, 0.06)], (0, 0, 0.02), WATER_DARK, "glow", 18, 80), lambda p, n, c: mix(c, "#bfeaff", smooth(0.45, 0.1, math.hypot(p.x, p.y)))))
    body = made("Stones", parts)

    def col(u, v):
        a = TAU * u
        r = float(np.interp(v, (0, 0.12, 0.45, 0.80, 1.0), (0.42, 0.28, 0.22, 0.32, 0.46))) * (1 + 0.10 * math.sin(5 * a + 6 * v))
        return r * math.cos(a), r * math.sin(a), 1.75 * v
    w = [dye(sheet("col", col, 20, 12, look(WATER, "glow"), closed=True, caps=True), lambda p, n, c: mix(mix(WATER, "#ffffff", 0.8 * smooth(0.25, 0.95, math.sin(5 * math.atan2(p.y, p.x) + 3.4 * p.z))), WATER_DARK, 0.45 * smooth(0.3, 1.0, n.x)))]
    arcs(w, 8, 2.05, 0.95, 0.12)
    for k in range(9):
        a = k * 2.4
        q = 0.34 * math.sqrt(k / 9)
        w.append(ball((q * math.cos(a), q * math.sin(a), 1.85 + 0.12 * (k % 3)), 0.20, "#f2fbff", "glow", 8, 5))
    made("Water", w, (0, 0, 0), body)


# --- gold ---

def goldorb():
    """A smooth golden ball, radius 0.25 m, the origin in the middle; stars engraved on it show how it rolls."""
    from battle_props import on_ball, star_points
    r = 0.25
    o = blob("b", (r,) * 3, (0, 0, 0), look("#ffbf2e", "shine"), around=22, rings=14)
    parts = [dye(o, lambda p, n, c: mix(mix(c, "#fff3b0", 0.85 * smooth(0.35, 0.98, float(np.dot(n, unit((-0.4, -0.5, 0.75)))))), "#d98a10", 0.65 * smooth(0.15, -0.9, n.z)))]
    for turn, tilt in ((0.3, 0.0), (0.3 + math.pi, 0.0), (0.3, math.pi / 2), (0.3, -math.pi / 2), (0.3 + math.pi / 2, 0.0), (0.3 - math.pi / 2, 0.0)):
        parts.append(on_ball(star_points(0.105, 0.046), r + 0.007, turn, "#fff6c8", "glow", tilt))
    made("Ball", parts)


ALL = (pancake, pancaketower, lavablob, lavapool, volcano, softpillow, dreamcloud, zzz, pompom, bighat, icespikes, bigcrystal, dragonfire, dragonbreath, littledragon, hosenozzle, waterjet, waterdrop, hydrant, sportbottle, geyser, goldorb)

if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for piece in ALL:
        if not names or piece.__name__ in names:
            shapes.reset()
            piece()
            shapes.export("battle/" + piece.__name__)
