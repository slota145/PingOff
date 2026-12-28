"""Snowball battle, things of domka (powder puff, mirror and its wave), gocha (spell orb, portal in the sky) and kacha (fried egg, dumplings,
the giant pan). Like battle_props.py: they look and fly to -Y; what flies has the origin in the middle.
tools/blender/build.sh battle_ladies.py, only some: "battle_ladies.py spell_orb dumpling"."""
import math
import os
import random
import sys

import numpy as np
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
from battle_props import GOLD, GOLD_DARK, GOLD_LIGHT, TAU, ball, blob, dye, look, made, mix, place, rope, sheet, smooth, star_points, slab, turned, unit  # noqa: E402

ROSE, ROSE_DARK, ROSE_LIGHT = "#f79ac0", "#d85c90", "#ffe0ea"
VIOLET, NIGHT, LILAC = "#9a4df5", "#35137f", "#ecd3ff"
IRON, IRON_DARK, IRON_LIGHT = "#494c55", "#26282e", "#8b8f99"


def rosy(p, n, c):
    return mix(mix(c, ROSE_DARK, 0.45 * max(0.0, 0.1 - n.z)), "#ffffff", 0.45 * max(0.0, n.z - 0.3))


def little_heart(at, size, turn=0.0, color="#f0407c", tilt=0.0):
    n = 14
    line = [(0.0155 * 15.2 * math.copysign(abs(math.sin(t)) ** 2.3, math.sin(t)), 0.0155 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) + 0.035) for t in np.arange(n) * TAU / n]

    def point(u, v):
        x, z = line[round(u * n) % n]
        k = (0.0, 0.8, 1.0, 0.8, 0.0)[round(v * 4)]
        return (x * k * size, (-0.10, -0.075, 0, 0.075, 0.10)[round(v * 4)] * size, z * k * size)
    o = sheet("heart", point, n, 4, look(color, "shine"), closed=True)
    return place(dye(o, lambda p, m, c: mix(c, "#ffb3cb", 0.55 * max(0.0, m.z))), at, (tilt, turn, 0))


def little_star(at, size, turn=0.0, tilt=0.0, color="#ffd84a"):
    o = slab([(x * size, z * size) for x, z in reversed(star_points(1.0, 0.36, 4))], -0.10 * size, 0.10 * size, color, "glow")
    return place(dye(o), at, (tilt, turn, 0))


def satin_bow(at, size, tilt=0.0):
    parts = [ball((0, -0.02, 0), (0.055, 0.045, 0.055), ROSE_DARK, "shine", 8, 5)]
    for s in (-1, 1):
        def wing(u, v, s=s):
            a, k = TAU * u, (0.25, 0.75, 1.0, 0.9)[round(v * 3)]
            return s * (0.02 + 0.20 * v), 0.045 * math.sin(a) * k * (1.2 - v), 0.125 * k * math.cos(a) + 0.02 * v
        parts.append(sheet("loop", wing, 8, 3, look("#f4709a", "shine"), closed=True, caps=True))
        parts.append(rope([(s * 0.02, -0.01, -0.02), (s * 0.07, -0.02, -0.10), (s * 0.14, 0.0, -0.17)], [0.022, 0.036, 0.030], "#f4709a", "shine", around=5, steps=1, wide=0.4))
    for o in parts:
        o.data.transform(Matrix.Scale(size, 4))
        place(dye(o, rosy), at, (tilt, 0, 0))
    return parts


# --- domka ---

def powder_puff():
    """Her powder puff with the bow. Radius 0.22 m."""
    parts = [dye(ball((0, 0, 0), (0.17, 0.165, 0.105), ROSE_LIGHT, around=10, rings=6), rosy)]
    for count, r, z, k in ((8, 0.140, 0.0, 0.074), (5, 0.078, 0.080, 0.070), (5, 0.078, -0.080, 0.070)):
        for i in range(count):
            a = TAU * (i + 0.5 * (z != 0)) / count
            parts.append(dye(ball((math.sin(a) * r, -math.cos(a) * r, z), k, ROSE if i % 2 else ROSE_LIGHT, around=6, rings=4), rosy))
    made("Puff", parts + satin_bow((0, -0.05, 0.155), 0.80, -0.75))


def powder_cloud():
    """The cloud of powder where it bursts, 1 m wide, half a metre high, on the snow; hearts and glitter ride on it."""
    rnd = random.Random(4)
    parts = [dye(ball(at, k, color, around=9, rings=6), rosy) for at, k, color in (((-0.10, 0.06, 0.26), 0.23, ROSE_LIGHT), ((0.14, -0.04, 0.23), 0.21, "#ffc6d9"), ((0.02, -0.18, 0.17), 0.18, ROSE_LIGHT))]
    for i in range(9):
        a, k = TAU * i / 9, 0.10 + 0.10 * rnd.random()
        r = 0.28 + 0.12 * rnd.random()
        parts.append(dye(ball((r * math.sin(a), r * math.cos(a), 0.10 + 0.20 * rnd.random()), k, (ROSE, ROSE_LIGHT, "#ffc6d9")[i % 3], around=7, rings=5), rosy))
    for i in range(4):
        a = TAU * (i + 0.3) / 4
        parts.append(little_heart((0.34 * math.sin(a), 0.30 * math.cos(a) - 0.05, 0.44 + 0.08 * (i % 2)), 0.36, 0.3 * (-1) ** i, tilt=-0.7))
        parts.append(little_star((0.42 * math.sin(a + 0.8), 0.40 * math.cos(a + 0.8), 0.36 + 0.14 * (i % 2)), 0.075, 0.4 * i, -0.7))
    made("Cloud", parts)


def domka_mirror():
    """The great golden mirror, 2.35 m high; it stands on the snow and looks to -Y."""
    def gold(p, n, c):
        return mix(mix(c, GOLD_DARK, 0.65 * max(0.0, 0.2 - n.z)), GOLD_LIGHT, 0.75 * smooth(0.5, 1.0, n.z - 0.3 * n.y))
    middle, half, high = 1.52, 0.60, 0.78
    around = [(math.sin(t) * half, 0, middle + math.cos(t) * high) for t in np.arange(26) * TAU / 26]
    parts = [dye(rope(around, 0.092, GOLD, "shine", around=8, steps=1, closed=True, up=(0, 1, 0)), gold)]
    for k in range(20):
        t = TAU * (k + 0.5) / 20
        parts.append(dye(ball((math.sin(t) * (half + 0.075), -0.03, middle + math.cos(t) * (high + 0.075)), 0.055 if k % 2 else 0.075, GOLD, "shine", 7, 5), gold))
    parts.append(dye(rope([(0, 0, middle - high), (0, 0, 0.55), (0, 0, 0.30), (0, 0, 0.0)], [0.085, 0.125, 0.080, 0.13], GOLD, "shine", around=9, steps=3, up=(0, 1, 0)), gold))
    for s in (-1, 1):  # curls below and on its head
        for z, up in ((middle - high - 0.02, -1), (middle + high + 0.07, 1)):
            parts.append(dye(rope([(0, 0, z), (s * 0.13, -0.02, z + 0.09 * up), (s * 0.26, -0.02, z + 0.03 * up), (s * 0.24, -0.02, z - 0.06 * up), (s * 0.17, -0.02, z - 0.02 * up)], [0.055, 0.050, 0.042, 0.035, 0.030], GOLD, "shine", around=6, steps=2, up=(0, 1, 0)), gold))
    parts += satin_bow((0, -0.06, middle + high + 0.18), 1.35)
    frame = made("Frame", parts)
    glass = sheet("glass", lambda u, v: (math.sin(TAU * u) * (half - 0.05) * max(v, 0.001), -0.02, middle + math.cos(TAU * u) * (high - 0.05) * max(v, 0.001)), 24, 4, look("#ffc3da", "glow"), closed=True, both=True)

    def shine(p, n, c):  # it glows pink, white in the middle, with two bands of light
        r = math.hypot(p.x / half, (p.z - middle) / high)
        return mix(mix("#ffffff", "#ff9cc6", smooth(0.0, 0.75, r)), "#c9f0ff", smooth(0.75, 1.0, r))
    glints = [sheet("glint", lambda u, v, x=x, w=w: (x + (u - 0.5) * w + (v - 0.5) * 0.42, -0.04, middle + (v - 0.5) * 0.85), 1, 1, look("#ffffff", "glow"), both=True) for x, w in ((-0.14, 0.13), (0.07, 0.05))]
    made("Glass", [dye(glass, shine)] + [dye(g) for g in glints], (0, 0, middle), frame)


def mirror_wave():
    """A wave of glitter 3.4 m wide that rolls to -Y: ribbons of light, hearts and golden stars. The origin on the snow in the middle."""
    rnd = random.Random(8)
    parts = []
    for row, (y, z, r, color) in enumerate(((0.0, 0.30, 0.17, "#ff8fbd"), (0.30, 0.52, 0.15, "#ffc4da"), (0.62, 0.30, 0.13, "#ff6fa8"), (0.95, 0.55, 0.10, "#ffe3ee"))):
        def crest(u, v, y=y, z=z, r=r, row=row):  # bent back at the ends, thin there, up and down
            x = (2 * u - 1) * (1.70 - 0.16 * row)
            k = max(0.06, 1 - abs(2 * u - 1) ** 2.4)
            a = TAU * v
            return x, y + 0.85 * (x / 1.7) ** 2 + r * k * 1.5 * math.cos(a) + 0.10 * math.sin(4 * u * math.pi + row), max(0.03, z * (0.35 + 0.65 * k) + 0.13 * math.sin(6.5 * u * math.pi + 1.7 * row) * k + r * k * math.sin(a))
        o = sheet("crest", crest, 20, 6, look(color, "glow"))
        parts.append(dye(o, lambda p, n, c: mix(mix(c, "#ffffff", 0.75 * smooth(0.2, 0.9, n.z)), "#e0508c", 0.5 * max(0.0, -n.z))))
    for i in range(9):
        x = -1.45 + 2.9 * i / 8 + 0.1 * rnd.random()
        y = 0.75 * (x / 1.7) ** 2 + 0.15 + 0.5 * rnd.random()
        if i % 3 != 1:
            parts.append(little_heart((x, y, 0.75 + 0.28 * rnd.random()), 0.62 + 0.2 * rnd.random(), 0.5 * (rnd.random() - 0.5), tilt=-0.5))
        parts.append(little_star((x + 0.17, y + 0.2, 0.62 + 0.42 * rnd.random()), 0.10 + 0.05 * rnd.random(), rnd.random(), -0.6))
    made("Wave", parts)


# --- gocha ---

def bolt(way, start, long, seed, thick=0.016, color=LILAC):
    """A short crooked lightning outwards."""
    rnd = random.Random(seed)
    way = unit(way)
    side = unit(np.cross(way, (0.3, 0.9, 0.2)))
    pts = [way * (start + long * t) + side * (0.0 if t in (0, 1) else long * 0.30 * (1 if k % 2 else -1) * (0.7 + 0.5 * rnd.random())) for k, t in enumerate((0, 0.3, 0.5, 0.75, 1))]
    return dye(rope([tuple(q) for q in pts], [thick * 1.5, thick * 1.2, thick, thick * 0.8, 0.003], color, "glow", around=4, steps=1))


def spell_orb():
    """A ball of violet glass, a bright light in its middle (seen from -Y and above) and little lightnings. Radius 0.22 m."""
    eye = unit((0, -0.75, 0.66))
    r = 0.20

    def glass(p, n, c):
        d = float(np.dot(unit(p), eye))
        rim = smooth(0.30, -0.10, d)
        return mix(mix(mix(VIOLET, "#ff9dff", smooth(0.45, 0.86, d)), "#ffffff", smooth(0.82, 0.97, d)), "#5a1fc0", 0.8 * rim)
    parts = [dye(blob("orb", (r, r, r), (0, 0, 0), look(VIOLET, "glow"), around=20, rings=14), glass)]
    parts.append(dye(ball(tuple(unit((-0.55, -0.45, 0.75)) * (r - 0.004)), (0.045, 0.030, 0.026), "#ffffff", "glow", 7, 4, (0.5, -0.5, 0.3))))
    rnd = random.Random(3)
    for k in range(7):  # out of the rim
        a = TAU * k / 7 + 0.2
        up = np.cross(eye, (1.0, 0, 0))
        parts.append(bolt(np.array((1.0, 0, 0)) * math.cos(a) + up * math.sin(a) + eye * 0.15, r * 0.97, 0.10 + 0.05 * rnd.random(), k))
    for k in range(4):  # over the glass
        a = TAU * k / 4 + 0.7
        line = []
        for i, t in enumerate((0.25, 0.55, 0.85, 1.15)):
            b = a + 0.25 * (1 if i % 2 else -1)
            q = eye * math.cos(t) + (np.array((1.0, 0, 0)) * math.cos(b) + np.cross(eye, (1.0, 0, 0)) * math.sin(b)) * math.sin(t)
            line.append(tuple(q * (r + 0.004)))
        parts.append(dye(rope(line, [0.013, 0.011, 0.009, 0.003], "#fbe9ff", "glow", around=4, steps=1)))
    made("Orb", parts)


def sky_portal():
    """A swirl of violet light, radius 1 m, flat round the origin and the same from below: Deep, Swirl (turns), Rim (turns the other way)."""
    def deep(u, v):
        a, k = TAU * u, max(0.01, v)
        return math.cos(a) * k, math.sin(a) * k, -0.16 * (1 - v) ** 2
    disc = sheet("deep", deep, 28, 5, look(NIGHT, "glow"), closed=True, both=True)
    base = made("Deep", [dye(disc, lambda p, n, c: mix("#1b0a4a", "#6a2fd0", smooth(0.2, 1.0, math.hypot(p.x, p.y))))])
    arms = []
    for arm in range(6):
        a0 = TAU * arm / 6
        for z in (0.035, -0.045):
            line = [((0.10 + 0.86 * k) * math.cos(a0 + 3.0 * k), (0.10 + 0.86 * k) * math.sin(a0 + 3.0 * k), z - 0.12 * (1 - k) ** 2) for k in np.linspace(0, 1, 10)]
            arms.append(dye(rope(line, [0.006 + 0.040 * math.sin(math.pi * i / 9) for i in range(10)], (VIOLET, LILAC, "#c56bff")[arm % 3], "glow", around=4, steps=1, wide=1.6)))
    made("Swirl", arms, (0, 0, 0), base)
    rim = [dye(rope([(math.cos(t), math.sin(t), 0.03 * math.sin(5 * t)) for t in np.arange(30) * TAU / 30], 0.085, "#b465ff", "glow", around=7, steps=1, closed=True), lambda p, n, c: mix(mix(c, "#f3dcff", 0.8 * smooth(0.3, 1.0, n.z)), "#5a1fc0", 0.6 * max(0.0, -n.z)))]
    for k in range(9):
        a = TAU * k / 9
        rim.append(bolt((math.cos(a), math.sin(a), 0.25 * (-1) ** k), 1.03, 0.26 + 0.08 * (k % 3), 20 + k, 0.026))
    made("Rim", rim, (0, 0, 0), base)


# --- kacha ---

def fried_egg():
    """A sunny egg that lies flat; radius 0.32 m, the origin in the middle."""
    def edge(a):
        return 0.300 * (1 + 0.12 * math.sin(3 * a + 0.4) + 0.08 * math.sin(5 * a + 2.0) + 0.04 * math.sin(2 * a))

    def flat(u, v):
        a = TAU * u
        k, z = ((0.02, -0.030), (0.90, -0.032), (1.0, 0.000), (0.93, 0.034), (0.60, 0.045), (0.02, 0.050))[round(v * 5)]
        return math.cos(a) * edge(a) * k, math.sin(a) * edge(a) * k, z
    white = dye(sheet("egg", flat, 26, 5, look("#fffdf6", "shine"), closed=True, caps=True), lambda p, n, c: mix(c, "#e2b468", 0.75 * smooth(0.86, 1.02, math.hypot(p.x, p.y) / edge(math.atan2(p.y, p.x))) * (0.5 + 0.5 * math.sin(7 * math.atan2(p.y, p.x))) + 0.25 * max(0.0, -n.z)))
    yolk = dye(ball((-0.015, 0.015, 0.045), (0.135, 0.135, 0.095), "#ffb01c", "shine", 16, 9), lambda p, n, c: mix(mix(c, "#f07f06", 0.7 * max(0.0, 0.4 - n.z)), "#ffe27a", 0.55 * smooth(0.5, 1.0, n.z)))
    made("Egg", [white, yolk, dye(ball((-0.065, 0.055, 0.125), (0.032, 0.022, 0.012), "#ffffff", "shine", 7, 4, (0.4, -0.4, 0)))])


def pleated(size=1.0, around=9):
    """A half-moon dumpling: the round edge with its pleats is up, the flat side below."""
    wide = 0.30 * size
    pleats = 7

    def dough(u, v):
        # u = along the half moon from tip to tip, v = round its belly
        a = math.pi * u
        k = max(0.05, math.sin(a)) ** 0.62
        t = TAU * v
        belly = 0.135 * size * k
        x = wide * math.cos(a)
        rise = 0.150 * size * k
        return x, belly * math.cos(t) * (1.0 if math.sin(t) < 0 else 1 - 0.80 * math.sin(t)), rise * math.sin(t) * (1.0 if math.sin(t) > 0 else 0.55)
    body = sheet("dough", dough, 12, around, look("#f3d08c"), closed=False)
    seam = []
    for i in range(2 * pleats + 1):
        a = math.pi * (0.04 + 0.92 * i / (2 * pleats))
        big = i % 2
        seam.append((-(wide + 0.012 * size) * math.cos(a), 0.017 * size * (1 if big else -1), (0.150 * max(0.05, math.sin(a)) ** 0.62 + (0.030 if big else 0.012)) * size))
    edge = rope(seam, [0.020 * size] + [0.036 * size] * (2 * pleats - 1) + [0.020 * size], "#fbe3ae", around=5, steps=1)

    def baked(p, n, c):  # golden below, where it was fried
        return mix(mix(c, "#d98f35", 0.85 * smooth(0.02, -0.085, p.z / size) + 0.25 * max(0.0, -n.z)), "#fff7e2", 0.5 * smooth(0.6, 1.0, n.z))
    return [dye(body, baked), dye(edge, baked)]


def dumpling():
    """A steaming half-moon dumpling, 0.62 m wide; the origin in the middle."""
    made("Dumpling", pleated())


def dumpling_pan():
    """The giant pan, 1.05 m radius, open to the top, full of dumplings; the handle goes to +X. The origin in the middle of its bottom."""
    prof = [(0.80, 0.0), (0.86, 0.02), (1.02, 0.34), (1.06, 0.38), (1.04, 0.42), (0.98, 0.39), (0.84, 0.08), (0.02, 0.07)]

    def iron(p, n, c):
        return mix(mix(c, IRON_DARK, 0.7 * max(0.0, 0.3 - n.z) + 0.3 * (p.z < 0.10)), IRON_LIGHT, 0.75 * smooth(0.36, 0.42, p.z))
    parts = [dye(turned(prof, (0, 0, 0), IRON, "shine", 22, 50), iron)]
    parts.append(dye(rope([(0.98, 0, 0.30), (1.16, 0, 0.42), (1.32, 0, 0.47)], [0.10, 0.07, 0.085], IRON, "shine", around=8, steps=2), iron))
    parts.append(dye(rope([(1.28, 0, 0.46), (1.40, 0, 0.485), (1.80, 0, 0.56), (2.05, 0, 0.60), (2.12, 0, 0.61)], [0.085, 0.115, 0.105, 0.125, 0.07], "#a5633a", "shine", around=10, steps=2), lambda p, n, c: mix(mix(c, "#6b3b20", 0.6 * max(0.0, 0.1 - n.z)), "#e0a06a", 0.5 * smooth(0.6, 1.0, n.z))))
    pan = made("Pan", parts)
    food = []
    for k, (x, y, z, turn) in enumerate(((-0.45, -0.38, 0.19, 0.4), (0.12, -0.52, 0.19, -0.2), (0.55, -0.12, 0.19, 1.2), (0.40, 0.42, 0.19, 2.4), (-0.18, 0.50, 0.19, 0.1), (-0.60, 0.12, 0.19, 1.8), (0.0, -0.05, 0.27, 0.7), (-0.28, -0.02, 0.36, 2.2), (0.22, 0.12, 0.38, -0.5))):
        food += [place(o, (x, y, z), (1.05 + 0.2 * (-1) ** k, 0, turn)) for o in pleated(1.25, 6)]
    made("Food", food, (0, 0, 0), pan)


ALL = (powder_puff, powder_cloud, domka_mirror, mirror_wave, spell_orb, sky_portal, fried_egg, dumpling, dumpling_pan)

if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for piece in ALL:
        if not names or piece.__name__ in names:
            shapes.reset()
            piece()
            shapes.export("battle/" + piece.__name__)
