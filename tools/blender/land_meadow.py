"""The meadow with the windmill (docs/references/battle_map_meadow.jpg): a map of the snowball battle, see land_kit.py. Hay bales roll round the
mill, the sails turn. tools/blender/build.sh land_meadow.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from land_kit import *  # noqa: E402,F401,F403

GRASS, GRASS_LIGHT, GRASS_DARK = "#74b843", "#98d158", "#4a8c38"
SAND, SAND_LIGHT, SAND_DARK = "#dfba74", "#edcf92", "#c39a58"
HEDGE, HEDGE_LIGHT, HEDGE_DARK = "#3f8f42", "#79c557", "#2a6638"
HAY, HAY_LIGHT, HAY_DARK = "#ecc04e", "#ffe28a", "#bd8a2c"
SOIL = "#8a5a38"
PETALS = ["#ffffff", "#ff8fb4", "#ffd23c", "#ff6f6f", "#c79bff"]

HILL = curve([px(955, 725), px(1010, 645), px(1150, 598), px(1290, 588), px(1430, 598), px(1560, 645), px(1625, 725), px(1560, 825), px(1400, 872), px(1300, 868), px(1130, 855), px(990, 800)])
NORTH = curve([px(1090, 240), px(1290, 262), px(1490, 238), px(1545, 300), px(1480, 380), px(1500, 420), px(1590, 455), px(1560, 488), px(1290, 478), px(1010, 486), px(985, 455), px(1090, 410), px(1090, 380), px(1035, 300)])
SOUTH = curve([px(965, 1000), px(1090, 1005), px(1290, 1008), px(1490, 1002), px(1610, 1000), px(1560, 1060), px(1490, 1110), px(1500, 1170), px(1545, 1215), px(1420, 1250), px(1290, 1240), px(1140, 1248), px(1030, 1215), px(1085, 1130), px(1060, 1060)])
WEST = curve([px(390, 610), px(500, 580), px(620, 635), px(760, 640), px(845, 650), px(815, 740), px(835, 830), px(740, 850), px(600, 845), px(470, 885), px(375, 850), px(410, 740)])
EAST = [(-x, z) for x, z in WEST][::-1]
ORCHARD = curve([px(60, 640), px(160, 640), px(290, 600), px(440, 545), px(640, 565), px(800, 520), px(790, 470), px(950, 460), px(1005, 400), px(960, 330), px(975, 250), px(1100, 195), px(1120, 60), px(980, 20), px(560, 80), px(200, 260), px(20, 500)])
GARDEN = [(-x, z) for x, z in ORCHARD][::-1]
POOL = curve([px(60, 850), px(180, 850), px(290, 850), px(370, 925), px(500, 915), px(680, 905), px(760, 960), px(900, 985), px(985, 1080), px(945, 1180), px(985, 1290), px(1080, 1330), px(1090, 1420), px(900, 1460), px(560, 1420), px(260, 1260), px(80, 1040)])
STRAW = [(-x, z) for x, z in POOL][::-1]
POND = curve([px(345, 1040), px(400, 975), px(520, 950), px(640, 970), px(690, 1040), px(790, 1085), px(880, 1090), px(920, 1160), px(880, 1225), px(760, 1245), px(640, 1200), px(560, 1130), px(440, 1110)], 0.5)
YARD = curve([px(1790, 1070), px(1900, 985), px(2040, 980), px(2160, 1040), px(2210, 1130), px(2130, 1230), px(1960, 1280), px(1790, 1240), px(1700, 1160)])
RIM = [rim(TAU * k / 72, 0.35) for k in range(72)]
STAGES = [circle(x, z, 2.75, 22) for x, z in ((-19.4, 0), (0, -12.6), (19.4, 0), (0, 12.6))]
BRIDGES = [(px(655, 1090), px(850, 1020), 2.1), (px(480, 1145), px(668, 1110), 2.1)]


def kind(x, z):
    if any(inside(x, z, q) for q in STAGES):
        return "sand"
    if inside(x, z, POND):
        return "bottom"
    if inside(x, z, YARD):
        return "straw"
    if outside(x, z) > 0.35 or any(inside(x, z, q) for q in (HILL, NORTH, SOUTH, WEST, EAST, ORCHARD, GARDEN, POOL, STRAW)):
        return "grass"
    return "sand"


def grass(x, z):
    c = mix(GRASS, GRASS_LIGHT, 0.45 + 0.55 * noise(x * 0.55, z * 0.7))
    far = outside(x, z)
    return mix(mix(c, GRASS_DARK, 0.30 * smooth(0.3, 0.9, noise(x * 0.4 + 5, z * 0.45))), "#9ccf82", smooth(6, 40, far) * 0.6)


def floor():
    sand = lambda x, z: mix(mix(SAND, SAND_LIGHT, 0.5 + 0.5 * noise(x * 0.8, z * 0.9)), SAND_DARK, 0.4 * smooth(0.4, 0.9, noise(x * 0.5 + 9, z * 0.6)))  # noqa: E731
    straw = lambda x, z: mix(HAY_LIGHT, HAY, 0.5 + 0.8 * noise(x * 2.1, z * 1.9))  # noqa: E731
    return ground(kind, {"grass": (0.07, grass, "#4f8a36"), "sand": (0.0, sand), "straw": (0.075, straw, HAY_DARK), "bottom": (-0.55, lambda x, z: mix("#2f86a8", "#2f86a8", 0), "#7a5a3a")},
                  [HILL, NORTH, SOUTH, WEST, EAST, ORCHARD, GARDEN, POOL, STRAW, POND, YARD, RIM] + STAGES)


def bale(r=0.80, wide=1.3):
    """Lying along x, middle at 0."""
    rows = [(0.0, -wide / 2), (r * 0.92, -wide / 2), (r, -wide / 2 + 0.07), (r * 1.02, 0), (r, wide / 2 - 0.07), (r * 0.92, wide / 2), (0.0, wide / 2)]
    o = turned([(max(q, 0.01), h) for q, h in rows], (0, 0, 0), HAY, around=18)
    place(o, turn=(0, math.pi / 2, 0))

    def shade(p, n, c):
        q = math.hypot(p.y, p.z) / r
        if abs(n.x) > 0.7:
            return mix(HAY_LIGHT, HAY_DARK, 0.7 * q * (math.sin(q * 2 + math.atan2(p.z, p.y)) > 0.0))
        return mix(HAY, HAY_LIGHT, 0.6 + 0.5 * math.sin(9 * math.atan2(p.z, p.y)))
    parts = [dye(o, shade)]
    for s in (-0.32, 0.32):
        parts.append(ring((s, 0, 0), r * 1.0, 0.035, HAY_DARK, count=18, around=4, flat="x"))
    # the winding on the ends
    for s in (-1, 1):
        line = [(s * (wide / 2 + 0.005), r * 0.86 * (1 - k / 22) * math.cos(k * 0.75), r * 0.86 * (1 - k / 22) * math.sin(k * 0.75)) for k in range(20)]
        parts.append(rope(line, 0.026, HAY_DARK, around=4, steps=1))
    return parts


def cube(x, z, turn, low=0.0, size=(1.25, 0.8, 0.72)):
    o = box((0, 0, size[2] / 2), size, HAY, bevel=0.06, segments=1, edge=HAY_LIGHT)
    parts = [dye(o, lambda p, n, c: mix(mix(c, HAY_DARK, 0.45 * (1 - p.z / size[2]) * (n.z < 0.6)), HAY_LIGHT, 0.5 * max(0.0, n.z)))]
    for s in (-0.3, 0.3):
        parts.append(box((s * size[0], 0, size[2] / 2), (0.05, size[1] + 0.03, size[2] + 0.03), HAY_DARK, bevel=0))
    return [place(o, up(x, z, low), (0, 0, math.radians(turn))) for o in [dye(q) for q in parts]]


def tree(crown=1.0, apples=True, seed=1):
    rnd = random.Random(seed)
    parts = [stick((0, 0, -0.05), (0, 0.02, 1.15), 0.20, WOOD, around=8, end=0.13)]
    for a in range(4):
        parts.append(stick((0, 0, 0.12), (0.34 * math.cos(a * 1.57 + 0.4), 0.34 * math.sin(a * 1.57 + 0.4), -0.03), 0.09, WOOD, around=5, end=0.04))
    lumps = [(0, 0, 1.75, 0.86), (-0.48, -0.10, 1.55, 0.58), (0.50, -0.06, 1.58, 0.58), (0.05, -0.32, 1.48, 0.56), (0.02, 0.1, 2.2, 0.55)]
    for i, (x, y, h, r) in enumerate(lumps):
        o = blob("crown", (r * crown, r * crown * 0.92, r * crown * 0.86), (x * crown, y * crown, h), look("#58ab43"), around=12, rings=8)
        parts.append(dye(o, lambda p, n, c: mix(mix("#58ab43", "#2f7a3a", smooth(1.75, 1.05, p.z)), "#a5dc62", 0.75 * max(0.0, n.z) * smooth(1.4, 2.4, p.z))))
    if apples:
        for x, y, h in ((-0.62, -0.62, 1.50), (0.12, -0.86, 1.42), (0.72, -0.52, 1.62), (-0.18, -0.74, 1.95), (0.42, -0.62, 2.12)):
            parts.append(ball((x * crown, y * crown, h), 0.145, "#e3342f", "shine", around=9, rings=6))
            parts.append(stick((x * crown, y * crown, h + 0.12), (x * crown + 0.03, y * crown, h + 0.22), 0.02, WOOD_DARK, around=3))
    del rnd
    return parts


def hedge(points, r=0.42, high=0.95, blooms=0):
    """A soft green wall along the points."""
    parts = []
    line = curve(points, 0.75, closed=False)
    for i, (a, b) in enumerate(zip(line, line[1:])):
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        turn = math.atan2(-(b[1] - a[1]), b[0] - a[0])
        o = blob("hedge", (math.dist(a, b) * 0.70, r * 1.08, high * 0.60), (0, 0, 0), look(HEDGE), around=9, rings=6)
        for p in o.data.vertices:  # boxy
            p.co.y = math.copysign(min(abs(p.co.y) * 1.25, r), p.co.y)
            p.co.z = min(p.co.z * 1.15, high * 0.52)
            p.co += Vector((0, 0, 0.03 * math.sin(9 * p.co.x + i)))
        place(o, up(*m, high * 0.46), (0, 0, turn))
        parts.append(dye(o, lambda p, n, c: mix(mix(HEDGE, HEDGE_DARK, smooth(high * 0.7, 0.0, p.z)), HEDGE_LIGHT, 0.72 * smooth(0.35, 0.95, n.z) + 0.12 * noise(p.x * 5, p.y * 5))))
    rnd = random.Random(round(points[0][0] * 9))
    for k in range(blooms):
        a = line[rnd.randrange(len(line) - 1)]
        q = rnd.uniform(-0.8, 0.8)
        parts.append(ball(up(a[0] + rnd.uniform(-0.3, 0.3), a[1] + r * (0.4 + q * 0.6), high * (0.98 - 0.35 * max(0, q))), (0.10, 0.10, 0.06), rnd.choice(PETALS), around=6, rings=3))
    return parts


def bed(L, x, z, wide, deep, turn, plants):
    """A box of earth with vegetables; low: snowballs fly over it."""
    parts = [dye(box((0, 0, 0.16), (wide - 0.1, deep - 0.1, 0.34), SOIL, bevel=0.02, segments=1), lambda p, n, c: mix(c, "#5d3a24", 0.4 * (0.5 + noise(p.x * 6, p.y * 6))))]
    for s in (-1, 1):
        parts.append(box((0, s * deep / 2, 0.20), (wide + 0.12, 0.13, 0.42), WOOD, bevel=0.02, segments=1, edge=WOOD_LIGHT))
        parts.append(box((s * wide / 2, 0, 0.20), (0.13, deep, 0.42), WOOD, bevel=0.02, segments=1, edge=WOOD_LIGHT))
    for what, a, b, size in plants:
        if what == "pumpkin":
            for k in range(7):
                t = TAU * k / 7
                parts.append(dye(blob("p", (size * 0.40, size * 0.40, size * 0.42), (a + size * 0.30 * math.cos(t), b + size * 0.30 * math.sin(t), 0.33 + size * 0.36), look("#f08a24"), around=8, rings=6), lambda p, n, c: mix(mix(c, "#b9541a", 0.5 * max(0.0, 0.3 - n.z)), "#ffc061", 0.5 * max(0.0, n.z))))
            parts.append(stick((a, b, 0.33 + size * 0.6), (a + 0.07, b, 0.33 + size * 0.98), 0.055, "#5f8f35", around=5, end=0.035))
        else:  # carrot
            parts.append(dye(turned([(0.10, 0.28), (size * 0.30, 0.42), (size * 0.33, 0.33 + size * 0.55), (size * 0.20, 0.33 + size * 0.78), (0.02, 0.33 + size * 0.80)], (a, b, 0), "#ef7f2b", around=10), lambda p, n, c: mix(mix(c, "#c65a16", 0.35 * (math.sin(p.z * 22) > 0.6)), "#ffb066", 0.4 * max(0.0, n.z))))
            for k in range(5):
                t = TAU * k / 5
                parts.append(stick((a, b, 0.33 + size * 0.74), (a + 0.22 * math.cos(t), b + 0.22 * math.sin(t), 0.33 + size * 1.32), 0.07, "#4fae3c", around=5, end=0.02))
    for o in parts:
        place(dye(o), up(x, z), (0, 0, math.radians(turn)))
    L.block(x, z, wide + 0.1, deep + 0.1, turn, 0.5, parts)


def cart(x, z, turn):
    parts = [box((0, 0, 0.62), (1.9, 1.1, 0.10), WOOD, bevel=0.02, segments=1, edge=WOOD_LIGHT)]
    for s in (-1, 1):
        parts.append(box((0, s * 0.58, 0.86), (2.0, 0.09, 0.46), WOOD, bevel=0.02, segments=1, edge=WOOD_LIGHT))
        parts.append(box((s * 0.98, 0, 0.86), (0.09, 1.1, 0.46), WOOD, bevel=0.02, segments=1, edge=WOOD_LIGHT))
        parts.append(ring((0.25, s * 0.74, 0.48), 0.44, 0.07, WOOD_DARK, count=16, around=5, flat="y"))
        for k in range(4):
            a = k * math.pi / 4
            parts.append(stick((0.25 - 0.42 * math.cos(a), s * 0.74, 0.48 - 0.42 * math.sin(a)), (0.25 + 0.42 * math.cos(a), s * 0.74, 0.48 + 0.42 * math.sin(a)), 0.035, WOOD_LIGHT, around=4))
        parts.append(stick((-0.9, s * 0.42, 0.58), (-2.0, s * 0.42, 0.10), 0.055, WOOD_LIGHT, around=5))
    return [place(dye(o, lambda p, n, c: mix(mix(c, WOOD_DARK, 0.35 * max(0.0, 0.4 - n.z)), "#ffffff", 0.14 * max(0.0, n.z))), up(x, z), (0, 0, math.radians(turn))) for o in parts]


def can(x, z, color, turn):
    parts = [turned([(0.20, 0.0), (0.24, 0.05), (0.22, 0.42), (0.15, 0.44)], (0, 0, 0), color, "shine", around=12), stick((0.18, 0, 0.12), (0.52, 0, 0.46), 0.045, color, "shine", around=6), ball((0.55, 0, 0.49), (0.05, 0.10, 0.10), color, around=6, rings=4), ring((-0.22, 0, 0.27), 0.14, 0.028, color, count=10, around=4, flat="y")]
    return [place(dye(o), up(x, z), (0, 0, math.radians(turn))) for o in parts]


def lily(x, z, r, bloom=False, seed=0):
    o = turned([(0.01, 0.0), (r, 0.0), (r * 0.98, 0.03), (0.01, 0.025)], (0, 0, 0), "#4fae4a", around=14)
    parts = [dye(o, lambda p, n, c: mix(c, "#8fd86a", 0.6 * (math.sin(6 * math.atan2(p.y, p.x)) > 0.3)))]
    if bloom:
        for k in range(8):
            a = TAU * k / 8
            parts.append(dye(ball((0.15 * math.cos(a), 0.15 * math.sin(a), 0.14), (0.13, 0.075, 0.05), "#ff9ac6", around=7, rings=4, rot=(0, -0.6, a)), lambda p, n, c: mix(c, "#ffffff", 0.45 * smooth(0.10, 0.25, p.z))))
        parts.append(ball((0, 0, 0.17), 0.08, "#ffd84d", around=7, rings=4))
    return [place(p, up(x, z, -0.16), (0, 0, seed)) for p in parts]


def reeds(x, z, seed=0):
    out = []
    rnd = random.Random(seed)
    for k in range(6):
        a = rnd.uniform(0, TAU)
        p, h = (x + 0.25 * math.cos(a), z + 0.2 * math.sin(a)), rnd.uniform(0.6, 1.1)
        out.append(stick(up(*p, -0.1), up(p[0] + 0.12 * math.cos(a), p[1], h), 0.035, "#6fae44", around=4, end=0.015))
        if k % 2 == 0:
            out.append(stick(up(p[0] + 0.12 * math.cos(a), p[1], h - 0.05), up(p[0] + 0.14 * math.cos(a), p[1], h + 0.28), 0.06, "#8a4f2a", around=6))
    return out


def sunflower(x, z, h=1.0):
    parts = [stick(up(x, z), up(x, z, h), 0.035, "#5b9a3a", around=4)]
    for k in range(10):
        a = TAU * k / 10
        parts.append(ball(up(x + 0.19 * math.cos(a), z + 0.05, h + 0.19 * math.sin(a)), (0.10, 0.03, 0.10), "#ffc52e", around=6, rings=3))
    parts.append(ball(up(x, z + 0.09, h), (0.14, 0.05, 0.14), "#7a4a24", around=9, rings=4))
    return parts


def mill():
    """The body and the sails (node SpinZSails). Modelled looking to -Y."""
    white, brick = "#f5efe2", "#d9683a"
    body = turned([(1.42, -0.05), (1.42, 0.42), (1.30, 0.44), (1.05, 2.35), (1.0, 2.45)], (0, 0, 0), white, around=20)
    parts = [dye(body, lambda p, n, c: mix(mix(mix(STONE, STONE_LIGHT, 0.5 + 0.5 * math.sin(7 * math.atan2(p.y, p.x))) if p.z < 0.43 else mix(white, "#ffffff", 0), "#b9b0c8", 0.45 * max(0.0, n.x)), "#cbbfae", 0.25 * smooth(1.2, 0.4, p.z)))]
    for k in range(4):
        r0, r1, h = 1.30 - 0.31 * k, 1.30 - 0.31 * (k + 1), 2.40 + 0.33 * k
        parts.append(dye(turned([(r0 * 0.96, h - 0.04), (r0 + 0.03, h), (r1, h + 0.40), (0.01, h + 0.42)], (0, 0, 0), brick, around=20), lambda p, n, c, k=k: mix(mix(c, "#a8432a", 0.55 * (math.sin(14 * math.atan2(p.y, p.x) + 3 * k) > 0.3)), "#ffa36b", 0.35 * max(0.0, n.z))))
    parts.append(ball((0, 0, 3.85), 0.13, "#e8b04a", "shine", around=8, rings=6))
    door = slab([(-0.42, 0.0), (0.42, 0.0), (0.42, 0.72)] + [(0.42 * math.cos(a), 0.72 + 0.42 * math.sin(a)) for a in np.linspace(0, math.pi, 8)[1:-1]] + [(-0.42, 0.72)], -1.46, -1.2, WOOD)
    parts.append(dye(door, lambda p, n, c: mix(c, WOOD_DARK, 0.6 * (math.sin(p.x * 26) > 0.6))))
    parts.append(rope([(-0.50, -1.44, 0.0), (-0.50, -1.44, 0.75), (-0.36, -1.42, 1.12), (0, -1.40, 1.28), (0.36, -1.42, 1.12), (0.50, -1.44, 0.75), (0.50, -1.44, 0.0)], 0.09, STONE, around=6, steps=2))
    parts.append(ball((0.26, -1.48, 0.55), 0.045, "#e8b04a", around=5, rings=3))
    parts.append(slab([(-0.18, 1.62), (0.18, 1.62), (0.18, 1.86), (0.0, 2.06), (-0.18, 1.86)], -1.22, -1.0, "#4a4458"))
    parts.append(box((0, -1.20, 1.60), (0.5, 0.18, 0.08), WOOD_LIGHT, bevel=0))
    parts.append(stick((0, -0.8, 2.62), (0, -1.75, 2.62), 0.12, WOOD_DARK, around=8))
    made("Mill", parts)
    sails = [dye(ball((0, -1.78, 2.62), (0.2, 0.12, 0.2), WOOD, around=10, rings=6))]
    for k, colour in enumerate(("#e85a5a", "#ffd04a", "#4aa3d8", "#f4f1ea")):
        blade = [box((0, 0, 1.05), (0.10, 0.08, 2.1), WOOD, bevel=0), box((0.30, 0.02, 1.25), (0.52, 0.03, 1.55), colour, bevel=0)]
        for h in (0.50, 0.88, 1.26, 1.64, 2.02):
            blade.append(box((0.30, -0.01, h), (0.60, 0.06, 0.05), WOOD, bevel=0))
        blade.append(box((0.58, 0, 1.26), (0.05, 0.06, 1.56), WOOD, bevel=0))
        for o in blade:
            place(dye(o), (0, -1.74, 2.62), (0, k * math.pi / 2 + 0.6, 0))
        sails += blade
    made("SpinZSails", sails, (0, -1.74, 2.62))


def main():
    L = Land("meadow", {"sky": ["#6fc0ee", "#d8f0c8"], "ground": "#e8d3a0", "sun": "#fff2dc", "light": "#cfe0f4", "leaf": "#a6db68"})
    # the props first, every one in a scene of its own
    reset()
    L.save("grass", blades(1.12, 64, 1.05, "#5c9c38", "#c4ea74", base="#6fae44"))
    reset()
    L.save("tree", tree())
    reset()
    L.save("oak", tree(1.15, apples=False, seed=3))
    reset()
    mill()
    export("battle/meadow_mill")
    reset()
    L.save("bale", bale(), cut=False)
    reset()
    L.floor = floor()
    L.floor.append(water(POND, "#2f9fd0", "#7fdcf0"))
    # the mill on its hill
    L.prop("mill", -0.1, -2.2, fade=True)
    L.round(-0.1, -2.2, 1.45, 3.0)
    for q in ([px(1095, 645), px(1130, 715)], [px(1335, 740), px(1480, 700)], [px(1400, 612), px(1490, 655)]):
        L.walls(q, 0.24, 0.8, fence(q))
    L.add(rock(*px(1505, 755), 0.62))
    L.round(*px(1505, 755), 0.6, 0.6)
    # the four islands: high grass, a hedge with flowers, fences
    for patch, spots in enumerate(([(-2.6 + 1.3 * k, z) for z in (-9.1, -7.8) for k in range(5)], [(-2.6 + 1.3 * k, z) for z in (7.4, 8.8) for k in range(5)],
                                   [(-14.4 + 1.35 * k, z) for z in (-1.4, -0.2, 1.0) for k in range(3)], [(11.7 + 1.35 * k, z) for z in (-1.4, -0.2, 1.0) for k in range(3)])):
        L.hide(spots, "grass", 1.0, patch + 1)
    for q in ([px(1020, 452), px(1180, 436)], [px(1395, 1040), px(1575, 1022)], [px(785, 650), px(780, 800)], [px(1800, 650), px(1805, 800)]):
        L.walls(q, 0.85, 1.0, hedge(q, blooms=9))
    for q in ([px(1400, 440), px(1550, 458)], [px(1005, 1022), px(1180, 1040)], [px(610, 615), px(745, 645)], [px(580, 825), px(742, 808)], [px(1835, 650), px(1965, 640)], [px(1840, 808), px(2000, 825)]):
        L.walls(q, 0.24, 0.9, fence(q))
    for x, y, c in ((430, 800, 7), (490, 820, 6), (1080, 270, 4), (1440, 265, 8), (1100, 1180, 8), (1480, 1175, 7), (2130, 820, 8), (1040, 770, 5), (1010, 680, 4), (1570, 650, 5)):
        L.add(flowers(*px(x, y), 0.7, PETALS, c, x))
    L.add(sunflower(*px(1066, 285)) + sunflower(*px(1112, 275), 1.15) + sunflower(*px(2165, 790), 1.1))
    # the orchard
    for x, y in ((545, 270), (780, 265), (420, 395), (660, 345), (890, 335), (535, 455), (770, 425), (645, 520)):
        p = px(x, y)
        L.prop("tree", *p, scale=1.0, fade=True)
        L.round(*p, 0.30, 1.6)
        L.add([dye(blob("soil", (0.75, 0.6, 0.05), up(*p, 0.07), look("#a5713f"), around=12, rings=4))])
    for q in ([px(310, 415), px(462, 480)], [px(880, 440), px(990, 385)]):
        L.walls(q, 0.24, 0.9, fence(q))
    x, z = px(275, 520)
    L.block(x, z, 1.7, 0.95, 0, 0.95, crate(x - 0.45, z, 0.85, 8) + crate(x + 0.45, z + 0.05, 0.85, -6) + crate(x, z - 0.02, 0.8, 12, low=0.85))
    x, z = px(745, 505)
    L.round(x + 0.15, z, 0.45, 1.0, barrel(x + 0.15, z))
    # the garden
    bed(L, *px(1725, 355), 2.5, 1.5, 0, [("carrot", -0.75, 0.0, 0.8), ("carrot", 0.1, 0.25, 0.85), ("carrot", 0.8, -0.2, 0.75)])
    bed(L, *px(1880, 262), 2.7, 1.6, 0, [("carrot", -0.8, 0.1, 0.85), ("carrot", 0.0, -0.25, 0.8), ("carrot", 0.75, 0.15, 0.85)])
    bed(L, *px(2085, 372), 2.6, 1.6, 0, [("pumpkin", -0.75, 0.25, 0.75), ("pumpkin", 0.75, 0.30, 0.72), ("pumpkin", 0.1, -0.35, 0.85)])
    bed(L, *px(1905, 488), 2.4, 1.5, 0, [("pumpkin", 0, 0, 1.25)])
    L.add(can(*px(2010, 270), "#6f93b8", -20) + can(*px(1845, 560), "#6f93b8", 160) + can(*px(1615, 420), "#d86a5a", 20))
    q = [px(1595, 345), px(1600, 400), px(1705, 440)]
    L.walls(q, 0.24, 0.9, fence(q))
    p = px(2290, 500)
    L.round(p[0], p[1], 0.8, 0.9, [rock(*p, 0.85), rock(p[0] - 0.9, p[1] + 0.25, 0.35, seed=2), rock(p[0] + 0.55, p[1] + 0.7, 0.32, seed=3)])
    x, z = px(1655, 235)
    L.block(x, z, 1.5, 0.95, 0, 0.9, cube(x - 0.3, z - 0.15, 25) + cube(x + 0.45, z + 0.25, -15))
    # the pond
    L.pond(POND, BRIDGES)
    for a, b, wide in BRIDGES:
        L.add(bridge(a, b, wide))
    for x, y, r, bloom in ((437, 1025, 0.42, True), (515, 1020, 0.38, False), (585, 1000, 0.26, False), (420, 1050, 0.45, False), (840, 1160, 0.50, True), (750, 1205, 0.48, False), (795, 1150, 0.3, False)):
        L.add(lily(*px(x, y), r, bloom, x))
    for x, y in ((372, 985), (895, 1105), (665, 1215)):
        L.add(reeds(*px(x, y), x))
    p = px(240, 948)
    L.round(p[0], p[1], 0.75, 0.9, [rock(*p, 0.8, seed=5), rock(p[0] + 0.85, p[1] + 0.3, 0.36, seed=6)])
    p = px(885, 1290)
    L.round(p[0], p[1], 0.6, 0.7, [rock(*p, 0.62, seed=8), rock(p[0] + 0.6, p[1] + 0.25, 0.32, seed=9)])
    # the hay yard
    for x, y, t in ((1770, 1095, 28), (1965, 985, 12), (1940, 1195, 25)):
        p = px(x, y)
        L.block(*p, 1.6, 1.75, t, 1.6, [place(dye(o), up(*p, 0.88), (0, 0, math.radians(t))) for o in bale(0.92, 1.45)])
    p = px(2150, 1095)
    L.block(*p, 2.1, 1.3, -20, 1.0, cart(*p, -20))
    for x, y, t in ((1765, 1255, 15), (2345, 975, 5)):
        p = px(x, y)
        L.block(*p, 1.25, 0.85, t, 0.75 if y > 1000 else 1.4, cube(*p, t) + (cube(p[0] + 0.1, p[1] - 0.05, t + 14, 0.72) if y < 1000 else []))
    for q in ([px(1640, 1090), px(1640, 1130), px(1735, 1185)], [px(1785, 1195), px(1885, 1275)], [px(1860, 1010), px(1965, 945), px(2120, 1015)], [px(2175, 1000), px(2280, 1075)]):
        L.walls(q, 0.24, 0.9, fence(q))
    # the edge: a hedge and a white fence behind it, open where the teams start
    for a0, a1 in ((0.17, 1.36), (1.78, 2.97), (3.31, 4.52), (4.90, 6.11)):
        front = a0 < math.pi
        L.add(hedge(rim_line(a0 + 0.04, a1 - 0.04, 0.55, 1.6), 0.5, 0.62 if front else 1.0))
        L.add(fence(rim_line(a0, a1, 1.5 if not front else 1.45, 1.7), "#f3efe6", 0.95 if not front else 0.6, gap=2.0))
    # low stones round the four starting places
    for x, z in ((-19.4, 0), (0, -12.6), (19.4, 0), (0, 12.6)):
        for k in range(26):
            a = TAU * k / 26
            q = (x + 2.85 * math.cos(a), z + 2.85 * math.sin(a))
            if outside(*q) > 0.5:
                o = box((0, 0, 0.05), (0.62, 0.30, 0.22), STONE_LIGHT, bevel=0.05, segments=1)
                L.add([place(dye(o, lambda p, n, c, k=k: mix(c, STONE, 0.25 * (k % 3) * 0.5 + 0.4 * max(0.0, 0.4 - n.z))), up(*q), (0, 0, -a + math.pi / 2))])
    for x, z, s in ((-22.5, -8.4, 1.3), (-23.6, -5.2, 1.2), (22.6, -8.2, 1.3), (23.8, -5.4, 1.2), (-4.6, -15.4, 1.2), (7.6, -15.6, 1.35), (-13.5, -13.6, 1.2), (16.2, -13.0, 1.2), (-24.0, 8.0, 1.3), (24.0, 8.2, 1.3), (-21.0, 11.5, 1.2), (21.2, 11.4, 1.2)):
        L.prop("oak", x, z, scale=s)
    L.add(grass_tufts([px(*q) for q in ((700, 200), (240, 700), (330, 880), (1010, 760), (1420, 860), (2230, 660), (2260, 590), (1560, 215), (2080, 930), (560, 890), (1290, 890), (1650, 960), (980, 1300), (1560, 1330))]))
    # hay bales roll round the mill
    ring_road = [(7.35 * math.cos(TAU * k / 28), -0.15 + 4.2 * math.sin(TAU * k / 28)) for k in range(28)]
    for k in range(3):
        L.mover(ring_road, 0.82, 1.5, 1.5, "bale", k / 3)
    L.write()


if __name__ == "__main__":
    main()
