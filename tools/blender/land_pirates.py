"""The island of the pirates (docs/references/battle_map_pirates.jpg): a map of the snowball battle, see land_kit.py. Barrels roll round the
wreck in the middle, four fat cannons (pads) throw penguins over half the island, one hides in the ferns.
tools/blender/build.sh land_pirates.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from land_factory import line, matt, strip  # noqa: E402
from land_kit import *  # noqa: E402,F401,F403
from land_meadow import lily  # noqa: E402
from land_sea import scallop, star  # noqa: E402

SAND, SAND_LIGHT, SAND_DARK, SAND_WET = "#efcf90", "#f8e2b0", "#d9b06c", "#cf9f60"
GRASS, GRASS_LIGHT, GRASS_DARK = "#86c03e", "#a9d956", "#5a9c38"
FOAM, SHALLOW, SEA, SEA_DEEP = "#ffffff", "#7fe0d6", "#37b4d8", "#2b8fcf"
FERN, FERN_LIGHT = "#2c8a42", "#97dc55"
HULL, HULL_LIGHT, HULL_DARK, PLANK = "#a9693a", "#c98a50", "#744326", "#d2a066"
GREY, GREY_DARK, GREY_LIGHT = "#a3a69f", "#73777a", "#c9cbc0"
GOLD, RED = "#ffc526", "#dd3a34"
PETALS = ["#ff5f6d", "#ffd23c", "#ff9fc4", "#fff3e0"]

COAST = [rim(TAU * k / 110, 1.15 + 0.38 * math.sin(TAU * k / 110 * 9) + 0.22 * math.sin(TAU * k / 110 * 5 + 1.3)) for k in range(110)]


def shape(*points):
    return curve([px(*q) for q in points])


GREENS = [
    shape((290, 480), (300, 585), (400, 630), (560, 590), (700, 540), (715, 490), (600, 430), (490, 360), (390, 380)),
    shape((810, 440), (930, 495), (1040, 525), (1160, 505), (1240, 440), (1230, 370), (1110, 325), (1150, 250), (1060, 205), (900, 215), (820, 300), (860, 390)),
    shape((470, 660), (600, 705), (760, 700), (850, 650), (850, 590), (780, 545), (640, 560), (520, 600)),
    shape((1400, 230), (1340, 350), (1400, 430), (1500, 490), (1640, 510), (1700, 440), (1720, 370), (1900, 320), (2030, 300), (1880, 230), (1720, 220), (1560, 205)),
    shape((2110, 450), (2240, 430), (2310, 510), (2270, 625), (2160, 620), (2080, 550)),
    shape((1720, 700), (1790, 650), (1900, 640), (2050, 660), (2110, 740), (2040, 810), (1900, 830), (1770, 800)),
    shape((1720, 900), (1800, 860), (1950, 865), (2080, 880), (2260, 850), (2290, 920), (2230, 1000), (2240, 1070), (2150, 1130), (2050, 1130), (2080, 1050), (2060, 960), (1950, 930), (1810, 960)),
    shape((1370, 1000), (1420, 940), (1560, 930), (1690, 970), (1720, 1040), (1720, 1100), (1840, 1120), (1920, 1180), (1860, 1250), (1660, 1275), (1500, 1250), (1470, 1180), (1500, 1120), (1400, 1080)),
    shape((290, 890), (370, 830), (480, 850), (580, 830), (700, 800), (830, 835), (895, 900), (1010, 935), (1120, 950), (1190, 1010), (1190, 1080), (1100, 1130), (1040, 1180), (1000, 1235), (860, 1235), (740, 1225), (600, 1200), (480, 1150), (370, 1090), (320, 1010)),
    shape((900, 760), (960, 690), (1090, 690), (1210, 780), (1230, 850), (1130, 870), (1000, 835)),
    shape((1350, 800), (1430, 740), (1560, 660), (1650, 650), (1680, 730), (1610, 800), (1460, 850)),
]
POND = curve([px(505, 965), px(560, 910), px(690, 885), px(790, 910), px(880, 965), px(1000, 990), px(1075, 1035), px(1060, 1090), px(970, 1125), px(920, 1180), px(800, 1180), px(690, 1145), px(620, 1090), px(535, 1040)], 0.5)
BRIDGES = [((-11.1, 2.5), (-11.3, 8.2), 2.1), ((-6.1, 4.0), (-6.3, 9.5), 2.1)]
STAGES = [(-18.0, 0.0), (0.0, -11.4), (18.0, 0.0), (0.0, 11.4)]
STAGE = 2.35
# where one steps on, where one lands
CANNONS = [((-15.2, -5.0), (-4.7, -10.5)), ((5.5, -11.0), (14.9, -2.5)), ((15.2, 5.0), (4.3, 10.6)), ((-9.4, 10.4), (1.2, 8.3))]


# --- the floor ---

def kind(x, z):
    if any(math.dist((x, z), q) < STAGE for q in STAGES):
        return "stone"
    if inside(x, z, POND):
        return "bottom"
    if any(math.dist((x, z), q) < 1.35 for q, _to in CANNONS):  # the plates lie on sand: grass would grow through
        return "sand"
    if outside(x, z) > 0.3 and not inside(x, z, COAST):
        return "sea"
    return "grass" if any(inside(x, z, q) for q in GREENS) else "sand"


def floor():
    def sand(x, z):
        c = mix(SAND, SAND_LIGHT, 0.5 + 0.6 * noise(x * 0.7, z * 0.9))
        c = mix(c, SAND_DARK, 0.30 * smooth(0.45, 0.9, noise(x * 0.5 + 9, z * 0.6)))
        return mix(c, SAND_WET, 0.8 * smooth(0.95, 0.1, to_line(x, z, COAST))) if outside(x, z) > -1.2 else c

    def grass(x, z):
        c = mix(GRASS, GRASS_LIGHT, 0.45 + 0.6 * noise(x * 0.7, z * 0.8))
        return mix(c, GRASS_DARK, 0.3 * smooth(0.3, 0.9, noise(x * 0.6 + 5, z * 0.55)))

    def sea(x, z):
        far = outside(x, z) - 1.0
        c = mix(mix(SHALLOW, SEA, smooth(0.2, 4.5, far)), SEA_DEEP, smooth(4.0, 14.0, far))
        return mix(c, "#ffffff", 0.07 * smooth(0.2, 0.8, noise(x * 0.6, z * 1.1)))
    return ground(kind, {"sand": (0.0, sand, SAND_WET), "grass": (0.07, grass, "#5b8f38"), "stone": (0.05, lambda x, z: mix("#d9cfb8", "#c9bfa8", 0.5 + 0.6 * noise(x, z)), "#a89f8c"),
                         "bottom": (-0.55, lambda x, z: mix("#2f86a8", "#2f86a8", 0), "#a87f4e"), "sea": (-0.10, sea)},
                  GREENS + [POND, COAST] + [circle(x, z, STAGE, 24) for x, z in STAGES] + [circle(*q, 1.35, 16) for q, _to in CANNONS])


def paint(L):
    # foam at the beach and broken lines farther out
    def out(k, far):
        a = TAU * k / 220
        return rim(a, 1.15 + 0.38 * math.sin(a * 9) + 0.22 * math.sin(a * 5 + 1.3) + far + 0.07 * math.sin(a * 47))
    L.floor.append(strip([out(k, 0.16) for k in range(220)], 0.34, FOAM, -0.075, True))
    L.floor.append(strip([out(k, 0.62) for k in range(220)], 0.5, "#a9eee4", -0.082, True))
    for far, wide, long, step in ((1.15, 0.16, 15, 23), (2.2, 0.12, 9, 27)):
        for k in range(0, 220 - long, step):
            L.floor.append(strip([out(k + i, far + 0.2 * math.sin(i * 0.5)) for i in range(long)], wide, "#dcfaf4", -0.075))
    rnd = random.Random(4)
    for _k in range(46):
        a, far = rnd.uniform(0, TAU), rnd.uniform(3.6, 15)
        x, z = rim(a, far)
        n = rnd.uniform(0.7, 1.5)
        L.floor.append(strip([(x + n * t, z + 0.13 * math.cos(t * 3.1)) for t in np.linspace(-1, 1, 7)], 0.09, "#a5e4ec", -0.07))
    # round stone floors with shells
    for i, (x, z) in enumerate(STAGES):
        seam = "#a39a86"
        for r in (STAGE - 0.36, 1.35, 0.72):
            L.floor.append(strip(circle(x, z, r, 32), 0.05, seam, 0.066, True))
        for k in range(20):
            a = TAU * k / 20
            L.floor.append(strip([(x + q * math.cos(a), z + q * math.sin(a)) for q in (STAGE - 0.36, STAGE)], 0.05, seam, 0.066))
        for k in range(8):
            a = TAU * (k + 0.5) / 8
            L.floor.append(strip([(x + q * math.cos(a), z + q * math.sin(a)) for q in (0.72, 1.35, STAGE - 0.36)], 0.045, seam, 0.066))
        for k, (a, c) in enumerate(((0.8, "#ff7a4a"), (2.4, "#ffb03c"), (3.9, "#ff9fc0"), (5.4, "#c79bf0"))):
            q = (x + 1.45 * math.cos(a + i), z + 1.45 * math.sin(a + i))
            L.add(star(*q, 0.26, c, 0.06, k) if k < 2 else scallop(*q, 0.24, c, 0.07, k * 70))
    for x, z, c, r in ((-17.2, 4.0, "#ff9fc0", 0.26), (16.9, -2.9, "#ffb48a", 0.24), (18.2, 5.6, "#ff7a4a", 0.3), (11.6, 10.6, "#8fc4f4", 0.28), (-12.9, -3.9, "#c79bf0", 0.26), (2.6, 4.9, "#ffb03c", 0.24), (-9.6, 11.3, "#ff7a4a", 0.26), (8.6, -11.4, "#ff9fc0", 0.24)):
        L.add(star(x, z, r, c, 0.02, 2) if c in ("#ff7a4a", "#ffb03c") else scallop(x, z, r, c, 0.02, x * 20))


# --- plants ---

def fronds(roots, pairs, low_color, top_color, wide=0.36, seed=1, dark_from=0.0, light_at=1.1):
    """Feathery leaves: roots = [(x, y, z, angle, length, rise, droop)]; every leaf is pairs of thin triangles along a bent line."""
    rnd = random.Random(seed)
    v, f = [], []
    for x, y, h, a, long, rise, droop in roots:
        d, s = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))

        def at(t):
            q = np.array((x, y)) + d * long * t * (1 - 0.12 * t)
            return np.array((q[0], q[1], h + rise * math.sin(min(t * 1.9, 1.9)) - droop * t * t))
        for k in range(pairs):
            t0, t1 = 0.10 + 0.86 * k / pairs, 0.10 + 0.86 * (k + 1.25) / pairs
            w = wide * (0.55 + 0.9 * math.sin(math.pi * (0.12 + 0.80 * k / pairs))) * rnd.uniform(0.9, 1.1)
            p, q, m = at(t0), at(min(t1, 1.0)), at(min(1.06, t1 + 0.13))
            for e in (1, -1):
                tip = m + np.array((*(s * e * w), -0.30 * w))
                n = len(v)
                v += [tuple(p), tuple(q), tuple(tip)]
                f.append((n, n + 1, n + 2) if e > 0 else (n, n + 2, n + 1))
        n = len(v)
        p, q = at(0.0), at(0.5)
        v += [tuple(p + np.array((*(s * 0.045), 0))), tuple(p - np.array((*(s * 0.045), 0))), tuple(q)]
        f.append((n + 1, n + 2, n))
        p = at(0.90)
        q = at(1.12)
        n = len(v)
        v += [tuple(p + np.array((*(s * 0.09), 0))), tuple(p - np.array((*(s * 0.09), 0))), tuple(q)]
        f.append((n + 1, n + 2, n))
    o = mesh_of("fronds", v, f, look(low_color))
    for p in o.data.polygons:
        if p.normal.z < 0:
            p.flip()
    o.data.update()
    o.data.use_auto_smooth = True
    o.data.normals_split_custom_set_from_vertices([Vector((p.co.x * 0.3, p.co.y * 0.3 - 0.25, 1)).normalized() for p in o.data.vertices])
    # every triangle its own tone: that shows the leaflets
    tones = [rnd.uniform(-0.12, 0.12) for _q in v]
    spot = {tuple(round(k, 4) for k in p): t for p, t in zip(v, tones)}
    return dye(o, lambda p, n, c: mix(low_color, top_color, smooth(dark_from, light_at, p.z) + spot.get(tuple(round(k, 4) for k in p), 0.0)))


def fern(seed=1):
    """A clump to hide in: high in the middle, hanging all round."""
    roots = [(0.12 * math.cos(a), 0.12 * math.sin(a), 0.05, a, 1.30, 0.75, 0.50) for a in (TAU * (k + 0.2) / 9 for k in range(9))]
    roots += [(0.05 * math.cos(a), 0.05 * math.sin(a), 0.25, a, 0.95, 0.95, 0.35) for a in (TAU * (k + 0.6) / 7 for k in range(7))]
    parts = [fronds(roots, 6, "#1f6f3c", FERN_LIGHT, 0.34, seed, 0.05, 1.15)]
    parts.append(dye(blob("base", (0.95, 0.9, 0.55), (0, 0, 0.0), look("#2a7a40"), around=9, rings=4), lambda p, n, c: mix("#1d6238", "#43a04a", smooth(0.1, 0.55, p.z))))
    return parts


def palm(bend=0.5, high=2.55, seed=1):
    rnd = random.Random(seed)
    way = [(0, 0, -0.05), (bend * 0.12, 0, high * 0.33), (bend * 0.45, 0, high * 0.68), (bend, 0, high)]
    trunk = rope(way, [0.22, 0.16, 0.14, 0.13], "#a8764a", around=8, steps=4)
    parts = [dye(trunk, lambda p, n, c: mix(mix(c, "#6f4728", 0.55 * (math.sin(p.z * 15) > 0.3)), "#d9a873", 0.3 * max(0.0, n.z)))]
    roots = [(bend, 0, high, TAU * k / 8 + rnd.uniform(-0.1, 0.1), rnd.uniform(1.45, 1.7), 0.42, 0.95) for k in range(8)]
    roots += [(bend, 0, high + 0.06, TAU * (k + 0.5) / 5, 1.1, 0.55, 0.45) for k in range(5)]
    parts.append(fronds(roots, 8, "#2a8a3c", "#a6e05a", 0.42, seed, high - 0.55, high + 0.50))
    for k in range(3):
        a = TAU * k / 3 - 1.2
        parts.append(dye(ball((bend + 0.18 * math.cos(a), 0.18 * math.sin(a), high - 0.10), 0.14, "#7d4a28", around=8, rings=6)))
    return parts


# --- rocks: the arch and the head ---

def stony(p, n, c, moss=0.72):
    c = mix(mix(c, "#4e5560", 0.7 * max(0.0, 0.35 - n.z)), GREY_LIGHT, 0.5 * max(0.0, n.z))
    return mix(c, "#7cbb40", 0.85) if n.z > moss and p.z > 1.5 else c


def arch():
    """The arch of the cave: two feet, moss and vines; penguins walk through below."""
    rnd = random.Random(5)
    n, m = 15, 9
    v, f = [], []
    for i in range(n):
        t = math.pi * i / (n - 1)
        x, h = -2.35 * math.cos(t), 2.35 * math.sin(t) ** 0.72
        thick = 0.62 + 0.32 * abs(math.cos(t)) ** 2
        deep = 0.80 + 0.22 * abs(math.cos(t))
        out = np.array((-math.cos(t), math.sin(t) * 0.9 + 0.001))
        out /= np.linalg.norm(out)
        for k in range(m):
            a = TAU * k / m
            q = rnd.uniform(0.86, 1.16)
            u, y = math.cos(a) * thick * q, math.sin(a) * deep * q
            v.append((x + out[0] * u, y, max(-0.1, h + out[1] * u) if 0 < i < n - 1 else -0.1))
    for i in range(n - 1):
        for k in range(m):
            f.append((i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k))
    o = mesh_of("arch", v, f, look(GREY))
    o.data.update()
    top = max(o.data.polygons, key=lambda p: p.center.z)
    if top.normal.z < 0:
        o.data.flip_normals()
    parts = [dye(o, lambda p, q, c: stony(p, q, c, 0.62))]
    for x, y, r in ((-2.95, -0.55, 0.52), (-2.0, -0.85, 0.40), (2.9, -0.55, 0.48), (2.15, -0.88, 0.36), (3.05, 0.45, 0.5), (-3.05, 0.5, 0.45)):
        parts.append(rock(x, -y, r, 1.1, GREY, seed=int(x * 9)))
    for pts in (((-2.4, -0.95, 1.5), (-1.7, -1.0, 1.55), (-1.05, -0.95, 2.35)), ((-1.05, -0.95, 2.35), (-0.5, -1.0, 1.95), (0.25, -0.95, 2.6)), ((0.25, -0.95, 2.6), (0.9, -1.0, 1.75), (1.7, -0.95, 1.95)), ((1.7, -0.95, 1.95), (2.0, -1.05, 1.5), (2.5, -0.95, 1.4)),
                ((-0.45, -0.85, 2.3), (-0.42, -0.95, 1.8), (-0.48, -0.92, 1.5)), ((0.95, -0.9, 2.2), (1.0, -1.0, 1.8), (0.92, -0.95, 1.55))):
        parts.append(rope(pts, 0.05, "#4f9a34", around=5, steps=3))
        for t in (0.3, 0.7):
            q = np.array(pts[0]) * (1 - t) + np.array(pts[1]) * t
            parts.append(ball((q[0], q[1] - 0.05, q[2]), (0.12, 0.05, 0.10), "#8fd04c", around=6, rings=3))
    roots = [(x, y, 2.8, a, 0.75, 0.32, 0.30) for x, y in ((-0.8, 0.1), (0.7, 0.2)) for a in (TAU * k / 6 for k in range(6))]
    parts.append(fronds(roots, 5, FERN, FERN_LIGHT, 0.2, 3, 2.6, 3.2))
    for x, h in ((-1.45, 2.55), (0.0, 3.0), (1.3, 2.6)):
        parts.append(ball((x, -0.55, h), (0.11, 0.11, 0.07), "#ff7fae", around=7, rings=3))
    return parts


def bloom(x, y, h, r, color, tilt=0.9):
    """A flower with five petals looking to the front."""
    out = []
    for k in range(5):
        a = TAU * k / 5
        o = ball((r * 0.62 * math.cos(a), r * 0.62 * math.sin(a), 0), (r * 0.52, r * 0.42, r * 0.16), color, around=6, rings=4, rot=(0, 0, a))
        out.append(o)
    out.append(ball((0, 0, r * 0.12), r * 0.30, GOLD if color != GOLD else "#ff8a3c", around=6, rings=4))
    return [place(dye(o), (x, y, h), (tilt, 0, 0)) for o in out]


def tiki():
    """A friendly head of stone; it leans back a little and laughs at the camera."""
    stone, dark, light = "#a9aca4", "#5c6168", "#d2d4c9"

    def shade(p, n, c):
        return mix(mix(c, dark, 0.55 * max(0.0, 0.25 - n.z)), light, 0.55 * max(0.0, n.z))
    parts = []
    for x, y, w, d, h in ((-0.62, -0.42, 0.98, 0.95, 0.50), (0.55, -0.45, 1.10, 0.92, 0.46), (0.0, 0.45, 2.15, 0.90, 0.52)):
        parts.append(dye(box((x, y, h / 2), (w, d, h), stone, bevel=0.08, segments=1, edge=light), shade))
    head = []
    rows = [(0.80, 0.0), (0.95, 0.25), (0.98, 0.70), (0.93, 1.30), (0.90, 1.62), (0.98, 1.70), (0.96, 2.02), (0.78, 2.16), (0.01, 2.20)]
    o = turned(rows, (0, 0, 0), stone, around=18, deep=0.88)
    for q in o.data.vertices:  # a rounded block
        q.co.y = max(q.co.y * 1.12, -0.78) if q.co.z < 1.66 else q.co.y
    head.append(dye(o, shade))
    front = -0.78
    head.append(dye(box((0, front - 0.02, 1.40), (1.50, 0.26, 0.17), stone, bevel=0.06, segments=1, edge=light), shade))
    for s in (-1, 1):
        head.append(rope([(s * 0.20, front - 0.05, 1.12), (s * 0.42, front - 0.10, 1.25), (s * 0.66, front - 0.02, 1.12)], 0.055, "#3f444c", around=6, steps=4))
        head.append(dye(ball((s * 0.60, front + 0.02, 0.86), (0.24, 0.14, 0.18), "#b9bbb0", around=9, rings=6), shade))
        head.append(dye(box((s * 0.98, 0.0, 1.0), (0.20, 0.42, 0.72), stone, bevel=0.07, segments=1, edge=light), shade))
    head.append(dye(slab([(-0.12, 1.36), (-0.24, 0.84), (0.24, 0.84), (0.12, 1.36)], front - 0.22, front + 0.1, stone, bevel=0.05, edge=light), shade))
    mouth = [(-0.62, 0.62), (-0.40, 0.30), (0.0, 0.20), (0.40, 0.30), (0.62, 0.62), (0.0, 0.52)]
    head.append(slab(mouth, front - 0.07, front + 0.1, "#3f444c"))
    head.append(slab([(x * 0.86, 0.045 + h * 0.93) for x, h in mouth], front - 0.12, front, "#fff6e2"))
    for k in range(-2, 3):
        head.append(box((k * 0.19, front - 0.13, 0.40 + 0.035 * k * k), (0.025, 0.03, 0.30 - 0.035 * k * k), "#a39a8a", bevel=0))
    head.append(rope([(-0.70, front - 0.04, 0.66), (-0.42, front - 0.09, 0.24), (0, front - 0.10, 0.12), (0.42, front - 0.09, 0.24), (0.70, front - 0.04, 0.66)], 0.07, light, around=6, steps=3))
    head.append(ring((0, 0, 1.66), 0.94, 0.09, "#4f9a34", count=16, around=5))
    for k, a in enumerate(np.linspace(-1.15, 1.15, 7)):
        head += bloom(0.98 * math.sin(a), -0.90 * math.cos(a), 1.68, 0.20, PETALS[k % 4])
    head.append(dye(blob("moss", (0.62, 0.55, 0.10), (0.15, 0.1, 2.17), look("#7cbb40"), around=10, rings=4)))
    for o in head:
        parts.append(place(dye(o), (0, 0.02, 0.44), (-0.20, 0, 0)))
    return parts


# --- the wreck ---

def hull(long, half, top, rows=6, seed=1, stern=False):
    """The planks of half a ship: x = 0 at the crack, long at the end; half(t), top(t) = half width, height."""
    rnd = random.Random(seed)
    parts = []
    n = 9

    def at(t, r, s):  # r = 0 below .. 1 at the rail
        w = half(t) * (0.50 + 0.50 * math.sin(math.pi / 2 * min(1.0, r * 1.25)))
        return (long * t, s * w, -0.12 + (top(t) + 0.12) * r)
    for s in (-1, 1):
        for j in range(rows):
            r0, r1 = j / rows, (j + 1) / rows
            t0 = rnd.uniform(-0.10, 0.06)
            v, f = [], []
            for i in range(n):
                t = t0 + (1 - t0) * i / (n - 1)
                for r in (r0 + 0.012, r1):
                    q = at(max(t, 0.0), r, s)
                    v.append((long * t, q[1] * (1.0 + 0.012 * (j % 2)), q[2]))
            f = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) if s < 0 else (2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)]
            c = (HULL_DARK, "#8f5630", HULL, HULL_LIGHT, HULL, HULL_LIGHT)[j]
            c = "#5d6b7a" if j == 0 else c
            parts.append(dye(mesh_of("plank", v, f, look(c)), lambda p, m, c, r1=r1: mix(c, HULL_DARK, 0.18 + 0.18 * math.sin(p.x * 5 + r1 * 40))))
    # the dark inside
    q = [at(0.06, r, -1)[1:] for r in np.linspace(0, 1, 7)] + [at(0.06, r, 1)[1:] for r in np.linspace(1, 0, 7)]
    v = [(long * 0.06, y * 0.97, h) for y, h in q]
    o = mesh_of("inside", v, [tuple(range(len(v)))], look("#4a2c1e"))
    if o.data.polygons[0].normal.x > 0:
        o.data.flip_normals()
    parts.append(dye(o, lambda p, m, c: c))
    return parts


def deck(long, half, height, t0, t1, seed, boards=7):
    """Planks lengthwise, the broken ends are ragged."""
    rnd = random.Random(seed)
    parts = []
    wide = max(half(t0), half((t0 + t1) / 2))
    for k in range(boards):
        y0, y1 = -wide + 2 * wide * k / boards, -wide + 2 * wide * (k + 1) / boards
        a = t0 + (rnd.uniform(-0.09, 0.05) if t0 < 0.1 else 0)
        v = []
        for i in range(6):
            t = a + (t1 - a) * i / 5
            w = half(min(max(t, 0), 1)) - 0.02
            v += [(long * t, min(max(y0 + 0.012, -w), w), height), (long * t, min(max(y1 - 0.012, -w), w), height)]
        o = mesh_of("deck", v, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(5)], look(PLANK if k % 2 else "#c08c55"))
        parts.append(dye(o, lambda p, m, c, k=k: mix(c, HULL_DARK, 0.10 + 0.10 * math.sin(p.x * 4 + k))))
    parts.append(dye(mesh_of("under", [(long * t, s * (half(min(max(t, 0), 1)) - 0.03), height - 0.02) for t in np.linspace(max(t0, 0.03), t1, 6) for s in (-1, 1)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(5)], look("#6b4128")), lambda p, m, c: c))
    return parts


def railing(long, half, top, ts, high=0.30):
    parts = []
    for s in (-1, 1):
        q = [(long * t, s * half(t), top(t)) for t in ts]
        parts.append(rope([(x, y, h + 0.03) for x, y, h in q], 0.07, HULL_DARK, around=5, steps=1))
        parts.append(rope([(x, y, h + high) for x, y, h in q], 0.055, HULL_LIGHT, around=5, steps=1))
        for x, y, h in q:
            parts.append(stick((x, y, h), (x, y, h + high), 0.045, HULL, around=5))
    return parts


def portholes(long, half, spots):
    parts = []
    for t, h in spots:
        for s in (-1, 1):
            y = s * (half(t) * 0.985 + 0.01)
            parts.append(ring((long * t, y, h), 0.17, 0.045, "#7d8794", "shine", count=10, around=4, flat="y"))
            parts.append(ball((long * t, y, h), (0.15, 0.03, 0.15), "#2c2a3a", around=8, rings=3))
    return parts


def moved(parts, by):
    return [place(dye(o), by) for o in parts]


def bow(long=3.7):
    half = lambda t: 1.12 * math.sqrt(max(0.0, 1 - max(0.0, t) ** 2.6)) + 0.03  # noqa: E731
    top = lambda t: 1.02 + 0.42 * max(0.0, t) ** 2  # noqa: E731
    parts = hull(long, half, top, seed=3) + deck(long, half, 0.92, 0.0, 0.95, 4) + railing(long, half, top, (0.12, 0.28, 0.44, 0.60, 0.75, 0.88, 0.97)) + portholes(long, half, ((0.30, 0.62), (0.58, 0.66)))
    parts.append(rope([(long * 0.86, 0, 1.30), (long * 1.0, 0, 1.55), (long * 1.0 + 0.95, 0, 2.0)], [0.13, 0.12, 0.07], HULL, around=8, steps=2))
    parts.append(rope([(long * 1.01, 0, -0.1), (long * 1.03, 0, 0.7), (long * 1.02, 0, 1.45)], 0.09, HULL_DARK, around=6, steps=2))
    parts.append(ball((long * 1.05, 0, 1.40), 0.15, GOLD, "shine", around=9, rings=6))
    parts.append(stick((1.45, 0, 0.9), (1.75, 0.1, 2.75), 0.12, HULL, around=8, end=0.09))
    for h in (1.05, 1.95):
        parts.append(ring((1.45 + (h - 0.9) * 0.16, (h - 0.9) * 0.05, h), 0.14, 0.05, "#d9c08c" if h > 1.5 else "#7d8794", count=10, around=5))
    parts.append(stick((1.30, -0.35, 2.25), (2.05, 0.50, 2.45), 0.06, HULL_LIGHT, around=6))
    parts.append(rope([(1.70, 0.08, 2.6), (2.7, 0.0, 1.95), (long + 0.55, 0, 1.80)], 0.028, "#e6cf9c", around=4, steps=4))
    return moved(parts, (-long / 2, 0, 0))


def aft(long=3.7):
    half = lambda t: 1.13 - 0.16 * max(0.0, t) ** 2  # noqa: E731
    top = lambda t: 1.02 + (0.58 * smooth(0.50, 0.60, t)) + 0.12 * max(0.0, t) ** 2  # noqa: E731
    parts = hull(long, half, top, seed=8) + deck(long, half, 0.92, 0.0, 0.56, 5) + deck(long, half, 1.52, 0.56, 1.0, 6) + railing(long, half, top, (0.60, 0.70, 0.80, 0.90, 1.0)) + portholes(long, half, ((0.25, 0.60), (0.52, 0.66), (0.80, 0.80)))
    w = half(1.0)
    parts.append(dye(slab([(-w * 0.62, -0.1), (w * 0.62, -0.1), (w, 0.7), (w, 1.75), (-w, 1.75), (-w, 0.7)], -0.05, 0.05, HULL), lambda p, n, c: mix(c, HULL_DARK, 0.4 * (math.sin(p.z * 22) > 0.4))))
    place(parts[-1], (long, 0, 0), (0, 0, math.pi / 2))
    parts.append(rope([(long, -w, 1.98), (long, w, 1.98)], 0.055, HULL_LIGHT, around=5, steps=1))
    parts.append(box((long * 0.56, 0, 1.22), (0.08, 2.1, 0.62), HULL, bevel=0))
    parts.append(box((long * 0.55 - 0.03, 0.45, 1.20), (0.08, 0.5, 0.52), HULL_DARK, bevel=0))
    for k in range(3):
        parts.append(box((long * 0.56 - 0.12 - 0.16 * k, -0.45, 1.36 - 0.19 * k), (0.20, 0.62, 0.07), HULL_LIGHT, bevel=0))
    parts.append(stick((1.05, 0, 0.9), (1.05, 0, 3.15), 0.13, HULL, around=8, end=0.09))
    parts.append(ring((1.05, 0, 1.02), 0.16, 0.06, "#7d8794", count=10, around=5))
    parts.append(dye(turned([(0.24, 2.62), (0.38, 2.68), (0.44, 2.98), (0.38, 2.98), (0.32, 2.72), (0.01, 2.72)], (1.05, 0, 0), HULL, around=12), lambda p, n, c: mix(c, HULL_DARK, 0.4 * (math.sin(12 * math.atan2(p.y, p.x - 1.05)) > 0.5))))
    parts.append(stick((1.0, -1.15, 2.35), (1.0, 1.15, 2.15), 0.065, HULL_LIGHT, around=6))
    for k in range(4):  # the sail is rolled up
        y = -0.86 + 0.57 * k
        parts.append(ball((0.98, y, 2.16 - 0.05 * k), (0.12, 0.29, 0.15), "#fff6e4", around=8, rings=5))
        if k < 3:
            parts.append(ring((0.98, y + 0.285, 2.20 - 0.05 * k), 0.11, 0.03, "#d9b06c", count=8, around=4, flat="y"))
    for y in (-0.45, 0.45):
        parts.append(rope([(1.05, y * 0.3, 2.6), (0.55, y * 2.0, 1.05)], 0.028, "#e6cf9c", around=4, steps=1))
    return moved(parts, (-long / 2, 0, 0))


# --- things ---

def tent():
    """Red and white stripes; the door looks to -Y."""
    w, d, h = 1.05, 1.0, 1.62
    parts = []
    n = 7
    for s in (-1, 1):
        for k in range(n):
            y0, y1 = -d + 2 * d * k / n, -d + 2 * d * (k + 1) / n
            v = [(0, y0, h), (0, y1, h), (s * w * 0.55, y1, h * 0.40), (s * w * 0.55, y0, h * 0.40), (s * w, y1, 0.0), (s * w, y0, 0.0)]
            o = mesh_of("cloth", v, [(0, 3, 2, 1), (3, 5, 4, 2)] if s > 0 else [(0, 1, 2, 3), (3, 2, 4, 5)], look(RED if k % 2 == 0 else "#fff4e2"))
            parts.append(dye(o, lambda p, m, c: mix(c, "#8a5a78", 0.22 * smooth(0.7, 0.0, p.z))))
    for y, s in ((-d + 0.02, -1), (d, 1)):
        o = mesh_of("end", [(-w * 0.97, y, 0), (w * 0.97, y, 0), (w * 0.53, y, h * 0.40), (0, y, h * 0.98), (-w * 0.53, y, h * 0.40)], [(0, 1, 2, 3, 4) if s < 0 else (4, 3, 2, 1, 0)], look("#5a3440" if s < 0 else "#fff4e2"))
        parts.append(dye(o, lambda p, m, c: c))
    for s in (-1, 1):  # flaps
        v = [(0, -d - 0.02, h), (s * w * 0.55, -d - 0.02, h * 0.40), (s * w, -d - 0.02, 0), (s * w * 0.52, -d - 0.16, 0), (s * w * 0.20, -d - 0.05, h * 0.52)]
        parts.append(dye(mesh_of("flap", v, [(0, 4, 3, 2, 1) if s > 0 else (1, 2, 3, 4, 0)], look("#fff4e2")), lambda p, m, c: mix(c, RED, 0.0 if abs(p.x) > 0.5 else 0.55)))
        parts.append(rope([(s * w * 0.75, -d, h * 0.22), (s * (w + 0.30), -d - 0.25, 0.02)], 0.022, "#e6cf9c", around=4, steps=1))
        parts.append(stick((s * (w + 0.30), -d - 0.25, -0.02), (s * (w + 0.34), -d - 0.27, 0.20), 0.045, WOOD, around=5))
    parts.append(stick((0, -d - 0.08, h - 0.05), (0, d + 0.08, h - 0.05), 0.05, WOOD, around=6))
    parts.append(stick((0, -d - 0.04, h - 0.1), (0, -d - 0.04, h + 0.42), 0.035, WOOD, around=5))
    parts.append(slab([(0.02, h + 0.18), (0.36, h + 0.29), (0.02, h + 0.40)], -d - 0.055, -d - 0.025, RED))
    return parts


def fire():
    """Stones, logs, stools; the flames (SpinY3Flame) turn."""
    parts = []
    for k in range(9):
        a = TAU * k / 9
        parts.append(rock(0.50 * math.cos(a), 0.50 * math.sin(a), 0.19, 0.9, GREY, seed=k))
    for k in range(4):
        a = TAU * (k + 0.3) / 4
        parts.append(stick((0.36 * math.cos(a), 0.36 * math.sin(a), 0.06), (-0.10 * math.cos(a), -0.10 * math.sin(a), 0.34), 0.08, WOOD_DARK, around=6))
    parts.append(ball((0, 0, 0.05), (0.36, 0.36, 0.10), "#ff7a2a", "glow", around=10, rings=4))
    for k in range(3):
        a = TAU * k / 3 + 0.5
        x, y = 0.98 * math.cos(a), 0.98 * math.sin(a)
        parts.append(dye(turned([(0.23, 0.26), (0.24, 0.36), (0.21, 0.40), (0.01, 0.40)], (x, y, 0), "#c08a52", around=11), lambda p, n, c: mix(c, "#efc68c", 0.6 * max(0.0, n.z))))
        for i in range(3):
            b = TAU * i / 3
            parts.append(stick((x + 0.18 * math.cos(b), y + 0.18 * math.sin(b), 0), (x + 0.12 * math.cos(b), y + 0.12 * math.sin(b), 0.3), 0.05, WOOD, around=5))
    made("Fire", parts)
    flames = []
    for k, (r, a, h, c) in enumerate(((0.0, 0, 0.92, "#ffb42a"), (0.17, 0.4, 0.62, "#ff7a2a"), (0.17, 2.5, 0.70, "#ff7a2a"), (0.17, 4.5, 0.55, "#ff8f2a"), (0.07, 1.2, 0.55, "#fff0a0"))):
        q = 0.20 if k else 0.23
        o = turned([(q * 0.6, 0.10), (q, 0.10 + h * 0.22), (q * 0.75, 0.10 + h * 0.5), (q * 0.3, 0.10 + h * 0.8), (0.01, 0.10 + h)], (r * math.cos(a), r * math.sin(a), 0), c, "glow", around=8)
        for p in o.data.vertices:
            p.co.x += 0.10 * (p.co.z / 0.9) ** 2 * math.sin(k * 2.0)
        flames.append(dye(o))
    made("SpinY3Flame", flames)


def coin(x, y, h, turn=(0, 0, 0), r=0.15):
    return place(dye(turned([(r, 0.0), (r, 0.045), (r * 0.8, 0.05), (0.01, 0.04)], (0, 0, 0), GOLD, "shine", around=9), lambda p, n, c: mix(c, "#fff0a0", 0.35 * max(0.0, n.z))), (x, y, h), turn)


def chest():
    """Open and full of gold. It looks to -Y."""
    wood, trim_ = "#a8623a", "#f2b63a"
    parts = [dye(box((0, 0, 0.42), (1.8, 1.05, 0.80), wood, bevel=0.03, segments=1), lambda p, n, c: mix(c, HULL_DARK, 0.4 * (math.sin(p.z * 17) > 0.5)))]
    for x in (-0.86, -0.30, 0.30, 0.86):
        parts.append(box((x, 0, 0.42), (0.14 if abs(x) > 0.5 else 0.10, 1.13, 0.86), trim_, "shine", bevel=0.02, segments=1))
    for h in (0.05, 0.80):
        parts.append(box((0, 0, h), (1.88, 1.14, 0.10), trim_, "shine", bevel=0.02, segments=1))
    parts.append(box((0, -0.58, 0.62), (0.32, 0.08, 0.36), trim_, "shine", bevel=0.03, segments=1))
    parts.append(ball((0, -0.63, 0.62), (0.06, 0.02, 0.08), "#5a3420", around=7, rings=4))
    parts.append(dye(blob("gold", (0.80, 0.44, 0.34), (0, 0, 0.80), look(GOLD, "shine"), around=14, rings=6), lambda p, n, c: mix(c, "#fff0a0" if math.sin(p.x * 21) * math.sin(p.y * 19) > 0 else "#d9912a", 0.35)))
    rnd = random.Random(3)
    for k in range(13):
        a, q = k * 2.4, 0.95 * math.sqrt((k + 0.5) / 13)
        x, y = 0.66 * q * math.cos(a), 0.34 * q * math.sin(a)
        parts.append(coin(x, y, 0.80 + 0.33 * math.sqrt(max(0.0, 1 - q * q * 0.8)), (rnd.uniform(-0.5, 0.7), rnd.uniform(-0.5, 0.5), 0)))
    for x, y, c in ((-0.40, -0.18, "#7fe0ff"), (0.42, -0.08, "#ff6f9f")):
        parts.append(blob("gem", (0.13, 0.13, 0.15), (x, y, 1.14), look(c, "shine"), around=6, rings=3))
    # the lid leans back
    arc = [(0.55 * math.cos(a), 0.42 * math.sin(a)) for a in np.linspace(0, math.pi, 8)]
    lid = [dye(slab([(x, h) for x, h in arc], -0.86, 0.86, wood), lambda p, n, c: mix(c, HULL_DARK, 0.35 * (math.sin(p.x * 20) > 0.4)))]
    for y in (-0.84, -0.30, 0.30, 0.84):
        lid.append(slab([(x * 1.06, h * 1.08) for x, h in arc], y - 0.07, y + 0.07, trim_, "shine"))
    lid.append(box((0, 0, -0.03), (1.0, 1.62, 0.06), "#6b3a26", bevel=0))
    for o in lid:
        place(dye(o), (0, 0, 0), (0, 0, math.pi / 2))
        place(o, (0, 0.50, 0), (0, 0, 0))
        parts.append(place(o, (0, 0.52, 0.86), (1.05, 0, 0)))
    return parts


def cannon():
    """Fat and friendly, it points to +X and up."""
    iron, dark, light = "#4f6f9f", "#2f4468", "#86a8d6"
    tube_ = turned([(0.01, -0.62), (0.20, -0.58), (0.38, -0.42), (0.44, -0.15), (0.42, 0.20), (0.36, 0.62), (0.36, 0.66), (0.45, 0.70), (0.45, 0.88), (0.38, 0.92), (0.27, 0.92), (0.24, 0.60), (0.01, 0.60)], (0, 0, 0), iron, "shine", around=16)
    gun = [dye(tube_, lambda p, n, c: mix("#1c2338", "#1c2338", 0) if p.z > 0.55 and math.hypot(p.x, p.y) < 0.28 else c)]
    for h, r in ((-0.10, 0.445), (0.34, 0.41)):
        gun.append(ring((0, 0, h), r, 0.045, GOLD, "shine", count=16, around=5))
    gun.append(ball((0, 0, -0.68), 0.12, GOLD, "shine", around=8, rings=6))
    for o in gun:
        dye(o)
        place(o, (0.05, 0, 0.62), (0, math.radians(48), 0))
    parts = gun
    for s in (-1, 1):
        parts.append(dye(slab([(-0.62, 0.12), (0.52, 0.12), (0.52, 0.34), (0.22, 0.62), (-0.12, 0.62), (-0.62, 0.34)], s * 0.50 - 0.07, s * 0.50 + 0.07, WOOD, bevel=0.02, edge=WOOD_LIGHT)))
        for x in (-0.38, 0.32):
            w = [turned([(0.01, 0.0), (0.24, 0.0), (0.24, 0.12), (0.01, 0.12)], (0, 0, 0), RED, around=12), turned([(0.09, 0.12), (0.07, 0.16), (0.01, 0.16)], (0, 0, 0), GOLD, around=7)]
            parts += [place(dye(o), (x, s * 0.57, 0.24), (-s * math.pi / 2, 0, 0)) for o in w]
    parts.append(box((-0.05, 0, 0.18), (1.1, 0.95, 0.12), WOOD, bevel=0.02, segments=1))
    del dark, light
    return parts


def plate(x, z):
    """Round and wooden: here one steps on. The rings are drawn by the game."""
    parts = []
    n = 7
    r = 1.05
    for k in range(n):
        x0, x1 = -r + 2 * r * k / n + 0.012, -r + 2 * r * (k + 1) / n - 0.012
        q = []
        for a, b in ((x0, x1),):
            pts = [a, (a + b) / 2, b]
            q = [(u, -math.sqrt(max(0.0, r * r - u * u))) for u in pts] + [(u, math.sqrt(max(0.0, r * r - u * u))) for u in reversed(pts)]
        o = mesh_of("board", [(a, b, 0.06) for a, b in q], [tuple(range(6))], look(PLANK if k % 2 else WOOD_LIGHT))
        parts.append(dye(o, lambda p, m, c: c))
    parts.append(dye(turned([(r + 0.12, -0.02), (r + 0.12, 0.05), (r + 0.08, 0.08), (r - 0.04, 0.08), (r - 0.06, 0.03), (0.01, 0.03)], (0, 0, 0), "#7d4e2b", around=26), lambda p, m, c: mix(c, RED if math.sin(8 * math.atan2(p.y, p.x)) > 0 else "#fff4e2", 0.95 * (math.hypot(p.x, p.y) > r - 0.05))))
    return [place(o, up(x, z)) for o in parts]


def rolling():
    """A big barrel lying along x."""
    r, w = 0.74, 1.5
    o = turned([(0.01, -w / 2 + 0.05), (r * 0.72, -w / 2 + 0.05), (r * 0.74, -w / 2), (r * 0.84, -w / 2), (r * 0.96, -w / 4), (r, 0), (r * 0.96, w / 4), (r * 0.84, w / 2), (r * 0.74, w / 2), (r * 0.72, w / 2 - 0.05), (0.01, w / 2 - 0.05)], (0, 0, 0), "#b5713c", around=18)
    parts = [dye(o, lambda p, n, c: mix(c, "#7a4524" if abs(n.z) < 0.6 else "#e0ab6c", 0.55 if abs(n.z) >= 0.6 else 0.55 * (math.sin(9 * math.atan2(p.y, p.x)) > 0)))]
    for h, q in ((-0.52, 0.89), (-0.22, 0.985), (0.22, 0.985), (0.52, 0.89)):
        parts.append(ring((0, 0, h), r * q, 0.045, "#5f7390", count=18, around=4))
    for s in (-1, 1):
        parts.append(ball((0.2, 0, s * (w / 2 - 0.04)), (0.10, 0.10, 0.05), "#5a3420", around=7, rings=3))
    return [place(o, turn=(0, math.pi / 2, 0)) for o in parts]


def anchor():
    iron = "#5a6f8c"
    parts = [stick((0, 0, 0.12), (0, 0, 1.55), 0.10, iron, around=8), ring((0, 0, 1.72), 0.18, 0.055, iron, count=12, around=5, flat="y"), stick((-0.48, 0, 1.28), (0.48, 0, 1.28), 0.075, WOOD, around=7),
             rope([(-0.78, 0, 0.62), (-0.58, 0, 0.22), (0, 0, 0.06), (0.58, 0, 0.22), (0.78, 0, 0.62)], 0.10, iron, around=7, steps=3)]
    for s in (-1, 1):
        parts.append(slab([(s * 0.78 - 0.18, 0.55), (s * 0.78 + 0.18, 0.55), (s * 0.84, 0.90)], -0.06, 0.06, iron))
    parts.append(rope([(0, -0.05, 1.60), (0.35, -0.16, 1.1), (-0.15, -0.20, 0.7), (0.35, -0.3, 0.08), (0.95, -0.45, 0.05)], 0.05, "#e6cf9c", around=5, steps=4))
    return [place(dye(o), (0, 0, 0), (-0.32, 0.12, 0)) for o in parts]


def islet():
    """A little island for the sea around."""
    parts = [dye(turned([(1.75, -0.4), (1.55, 0.05), (1.40, 0.42), (1.30, 0.60)], (0, 0, 0), "#c08f5c", around=14, sharp=20), lambda p, n, c: mix(c, "#e4bd80" if math.sin(6 * math.atan2(p.y, p.x)) > 0 else "#94683f", 0.4)),
             dye(blob("green", (1.48, 1.40, 0.50), (0, 0, 0.60), look(GRASS), around=14, rings=6), lambda p, n, c: mix(mix(c, GRASS_DARK, smooth(0.8, 0.45, p.z)), GRASS_LIGHT, 0.6 * max(0.0, n.z)))]
    parts.append(fronds([(0.3, 0.1, 0.95, TAU * k / 7, 0.8, 0.45, 0.35) for k in range(7)], 5, FERN, FERN_LIGHT, 0.24, 2, 0.9, 1.5))
    return parts


def around(L):
    """The sea: islets and rocks with foam round them, palms on the beach."""
    for x, z, s, turn in ((-21.5, -12.4, 1.0, 0), (22.4, -12.8, 1.45, 40), (27.0, -9.2, 0.7, 10), (-22.0, 13.6, 1.1, 80), (-31.0, -5.0, 1.3, 20), (31.5, 6.0, 1.2, 60), (10.5, -21.5, 1.2, 30), (-9.0, -22.5, 1.5, 70), (23.5, 13.8, 0.75, 0)):
        L.prop("islet", x, z, turn, s, -0.1)
        for r, w in ((1.85, 0.16), (2.45, 0.09)):
            L.floor.append(strip([(x + s * r * (1 + 0.05 * math.sin(5 * a)) * math.cos(a), z + s * r * math.sin(a)) for a in np.linspace(0, TAU, 25)[:-1]], w, "#dcfaf4", -0.07, True))
    for x, z, r in ((-24.8, -4.6, 0.8), (24.8, 3.6, 0.6), (17.5, -15.2, 0.5), (-18.8, 15.4, 0.5), (12.8, 16.6, 0.55), (-26.5, 4.5, 0.55)):
        L.add(rock(x, z, r, 0.9, GREY, seed=int(x)))
        L.floor.append(strip(circle(x, z, r * 1.5, 18), 0.11, "#dcfaf4", -0.07, True))
    for a, turn, s in ((-2.42, 200, 1.0), (-2.13, 160, 1.1), (-0.98, 20, 1.05), (-1.13, 100, 0.95), (-0.62, -20, 1.1), (-1.88, 30, 0.95), (-0.40, 10, 0.9)):
        L.prop("palm", *rim(a, 0.62), turn, s)


def main():
    L = Land("pirates", {"sky": ["#4fb3e6", "#a9e4e6"], "ground": "#f3dcae", "sun": "#fff2dc", "light": "#d3e2f2", "leaf": "#8fd650"})
    for name, make in (("fern", fern), ("palm", palm), ("arch", arch), ("tiki", tiki), ("bow", bow), ("aft", aft), ("tent", tent), ("chest", chest), ("cannon", cannon), ("barrel", rolling), ("islet", islet)):
        reset()
        L.save(name, make(), cut=name in ("tiki", "islet"))
    reset()
    fire()
    export("battle/pirates_fire")
    reset()
    L.floor = floor()
    paint(L)
    L.floor.append(water(POND, "#2fb0d0", "#8ff0e4"))
    # the wreck: one can run through between the halves
    for name, x, z, turn in (("bow", -3.5, 0.1, 156), ("aft", 3.6, -0.1, 28)):
        L.prop(name, x, z, turn, fade=True)
        d = np.array((math.cos(math.radians(turn)), -math.sin(math.radians(turn))))
        if name == "bow":
            q = np.array((x, z)) - 0.45 * d
            L.block(round(float(q[0]), 3), round(float(q[1]), 3), 2.7, 2.2, turn - 180, 1.4)
            q = np.array((x, z)) + 1.30 * d
            L.block(round(float(q[0]), 3), round(float(q[1]), 3), 1.0, 1.4, turn - 180, 1.4)
        else:
            L.block(x, z, 3.75, 2.2, turn, 1.6)
    for x, z, t in ((-0.7, 0.9, 20), (0.5, 0.2, 70), (-0.2, -0.7, -30)):
        L.floor.append(place(dye(box((0, 0, 0.03), (0.6, 0.17, 0.05), HULL, bevel=0.01, segments=1)), up(x, z), (0, 0, math.radians(t))))
    # barrels roll round it
    way = [(7.5 * math.cos(TAU * k / 32), 4.65 * math.sin(TAU * k / 32)) for k in range(32)]
    for k in range(2):
        L.mover(way, 0.8, 1.4, 1.5, "barrel", k / 2)
    # the cave, the head
    L.prop("arch", -9.9, -6.9, 6, fade=True)
    for s in (-1, 1):
        L.round(round(-9.9 + s * 2.45, 3), round(-6.9 - s * 0.25, 3), 1.0, 2.0)
    L.prop("tiki", 4.6, -7.4, fade=True)
    L.block(4.6, -7.4, 2.2, 1.85, 0, 2.5)
    # the camp
    for x, z, turn in ((8.9, -8.5, 14), (13.0, -7.7, -16)):
        L.prop("tent", x, z, turn, fade=True)
        L.block(x, z, 2.1, 2.05, turn, 1.5)
    L.prop("fire", 10.6, -4.5)
    L.round(10.6, -4.5, 1.2, 0.5)
    x, z = 16.9, -6.6
    L.round(x, z, 0.75, 1.0, barrel(x - 0.36, z - 0.15, 0.40, 0.95) + barrel(x + 0.38, z + 0.2, 0.40, 0.95, "#b8643a"))
    # crates
    x, z = -9.7, -1.9
    L.block(x, z, 1.75, 0.9, 0, 1.5, crate(x - 0.42, z + 0.05, 0.80, 6, color="#e6b26c") + barrel(x + 0.48, z + 0.05, 0.40, 0.95, "#b8643a") + crate(x - 0.36, z, 0.70, -10, 0.80, "#efc07e"))
    x, z = 3.6, 6.7
    L.block(x, z, 1.75, 0.9, 0, 1.5, crate(x - 0.42, z, 0.80, -6, color="#e6b26c") + barrel(x + 0.48, z + 0.05, 0.40, 0.95) + crate(x - 0.40, z, 0.70, 12, 0.80, "#efc07e"))
    # the treasure
    x, z = 11.2, 5.9
    L.prop("chest", x, z, -14, fade=True)
    L.block(x, z, 1.95, 1.35, -14, 1.2)
    for k, (a, q) in enumerate(((1.0, 1.5), (1.9, 1.35), (2.6, 1.7), (0.3, 1.6), (1.5, 1.8), (3.0, 1.45), (2.2, 2.0))):
        L.floor.append(coin(*up(x + q * math.cos(a), z + 0.8 * q * math.sin(a), 0.02), r=0.17))
    # cannons
    for (x, z), to in CANNONS:
        d = np.array(to) - np.array((x, z))
        d = d / np.linalg.norm(d)
        q = np.array((x, z)) - 1.80 * d
        q = (round(float(q[0]), 3), round(float(q[1]), 3))
        turn = round(math.degrees(math.atan2(-d[1], d[0])), 1)
        L.pad(x, z, 0.85, to, "cannon")
        L.floor += plate(x, z)
        L.prop("cannon", *q, turn)
        L.block(*q, 1.25, 1.2, turn, 0.9)
    # the lagoon
    L.pond(POND, BRIDGES)
    for a, b, wide in BRIDGES:
        L.add(bridge(a, b, wide))
    for x, y, r, bloom_ in ((545, 985, 0.40, True), (575, 1015, 0.34, False), (780, 960, 0.36, False), (820, 1130, 0.42, True), (770, 1100, 0.32, False), (1030, 1030, 0.34, True), (1010, 1070, 0.36, False)):
        L.add(lily(*px(x, y), r, bloom_, x))
    # rocks and palms on the island
    for x, z, r in ((-3.0, 7.6, 0.75), (-17.7, -6.3, 0.7), (18.7, -3.7, 0.65)):
        L.round(x, z, r * 0.95, 0.9, [rock(x, z, r, 0.95, GREY, seed=3, moss=None), rock(x + r * 0.95, z + 0.25, r * 0.45, 0.9, GREY, seed=5), rock(x - r * 0.8, z + r * 0.6, r * 0.40, 0.9, GREY, seed=6)])
    for x, z, turn, s in ((-15.6, 6.4, 40, 1.0), (14.3, 9.5, 150, 1.0), (-6.6, -10.9, 60, 1.05)):
        L.prop("palm", x, z, turn, s, fade=True)
        L.round(x, z, 0.28, 1.6)
        L.add([dye(blob("tuft", (0.55, 0.5, 0.10), up(x, z, 0.05), look(GRASS_DARK), around=10, rings=4))])
    L.round(-9.4, -11.2, 0.55, 1.2, [place(dye(o), up(-9.4, -11.2), (0, 0, 0.2)) for o in anchor()])
    # ferns to hide in
    for k, (x, z) in enumerate(((-3.7, -7.5), (10.6, 0.1), (6.9, 10.0), (-12.8, -1.5))):
        w = 1.0 if k != 3 else 0.85
        L.hide([(x + w * a, z + b) for a, b in ((-1.5, -0.75), (0.0, -0.95), (1.5, -0.75), (-0.75, 0.0), (0.8, 0.05), (-1.5, 0.75), (0.05, 0.95), (1.5, 0.8))], "fern", 1.0, k + 1)
        for a, b, c in ((-2.5 * w, 0.9, 5), (2.45 * w, -0.5, 4)):
            L.add(flowers(x + a, z + b, 0.45, PETALS, c, k * 3 + c, 0.30))
    for x, z, c in ((16.4, -3.0, 6), (15.4, -4.6, 5), (-15.6, -8.0, 4), (-13.4, 8.2, 6), (-15.3, 3.6, 4), (8.6, 3.0, 6), (15.2, 7.3, 5), (2.4, 5.2, 4), (5.4, 1.4, 5), (-5.3, 1.9, 4), (-8.1, -3.1, 4), (-3.3, 9.4, 5), (2.0, -9.4, 4)):
        L.add(flowers(x, z, 0.5, PETALS, c, c, 0.28))
    L.add(flowers(5.9, -6.0, 0.4, PETALS, 5, 2) + flowers(3.2, -6.1, 0.35, PETALS, 4, 5))
    L.add(grass_tufts([px(*q) for q in ((880, 230), (1180, 440), (1420, 380), (1580, 500), (2230, 460), (2270, 590), (2140, 830 + 60), (2230, 900), (1420, 1050), (1560, 1240), (1880, 1200), (330, 940), (440, 860), (1150, 1060), (900, 1220), (560, 1160), (560, 660), (960, 730), (1600, 780), (340, 560))], "#a6db52"))
    around(L)
    L.write()


if __name__ == "__main__":
    main()
