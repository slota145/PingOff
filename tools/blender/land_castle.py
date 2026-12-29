"""The castle square (docs/references/battle_map_castle.jpg): a map of the snowball battle, see land_kit.py. A fountain with hearts in the middle,
two hay carts go round it, a moat with two stone bridges and three drawbridges, a smithy, tents, gardens. tools/blender/build.sh land_castle.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from furniture_kit import _paint, pillow  # noqa: E402
from land_kit import *  # noqa: E402,F401,F403
from land_meadow import cube, hedge, tree  # noqa: E402

GRASS, GRASS_LIGHT, GRASS_DARK = "#86bd48", "#a9d75f", "#5b9a3c"
SAND, SAND_LIGHT, SAND_DARK = "#e6c386", "#f3d9a4", "#cfa566"
WALL, WALL_LIGHT, WALL_DARK = "#d6bd98", "#f3e3c6", "#a5876a"
SLAB = ["#e6d3ae", "#dcc59d", "#eedfc0", "#d3ba92"]
GREY = ["#d6c8b0", "#cbbda4", "#e0d4bd", "#dcc7a2"]
ROOF, ROOF_DARK, ROOF_LIGHT = "#d9503c", "#a83630", "#f58a68"
HAY, HAY_LIGHT, HAY_DARK = "#ecc04e", "#ffe28a", "#bd8a2c"
SACK, SACK_LIGHT = "#c08f52", "#dcb67c"
SACKS = ["#d8b074", "#efd6a4", "#c4955a"]
RED, BLUE, YELLOW, CREAM = "#e5483f", "#3f8fdc", "#ffc53a", "#fff6e4"
IRON = "#5d6b80"
PETALS = ["#ffffff", "#ff8fb4", "#ffd23c", "#ff6f6f", "#ffa648"]
MID = (0.0, -0.4)  # the fountain


# --- the plan ---

LEFT = [(-8.9, -5.5), (-9.5, -4.6), (-10.2, -2.6), (-10.4, -0.3), (-10.0, 2.2), (-8.6, 4.4), (-6.4, 5.9), (-3.4, 6.7)]
FLOW = curve(LEFT + [(0.0, 6.95)] + [(-x, z) for x, z in LEFT[::-1]], 0.35, closed=False)
FAR = np.concatenate([[0], np.cumsum([math.dist(a, b) for a, b in zip(FLOW, FLOW[1:])])])
LONG = float(FAR[-1])


def flow(s):
    """The middle of the moat s metres from its west end, and the way it runs there."""
    x, z = np.interp(s, FAR, [q[0] for q in FLOW]), np.interp(s, FAR, [q[1] for q in FLOW])
    a, b = ([np.interp(np.clip(s + d, 0, LONG), FAR, [q[k] for q in FLOW]) for k in (0, 1)] for d in (-0.3, 0.3))
    d = np.subtract(b, a)
    return np.array((x, z)), d / np.linalg.norm(d)


def narrow(q):
    """The round ends of the moat, q metres from the end."""
    return math.sqrt(max(0.02, 1 - (1 - min(1.0, q)) ** 2))


def strip(s0, s1, inner, outer, soft_ends=(False, False), step=0.55):
    """A closed line along a part of the moat; inner = towards the square."""
    n = max(2, round((s1 - s0) / step))
    one, two = [], []
    for k in range(n + 1):
        s = s0 + (s1 - s0) * k / n
        p, d = flow(s)
        m = narrow(min([1.0] + [q for q, yes in zip((s - s0, s1 - s), soft_ends) if yes]))
        side = np.array((d[1], -d[0]))
        one.append(tuple(map(float, p + side * inner * m)))
        two.append(tuple(map(float, p - side * outer * m)))
    return one + two[::-1]


def near(x, z):
    return min((math.dist(q, (x, z)), s) for q, s in zip(FLOW, FAR))[1]


WIDE, TIP = 1.0, 1.05  # half of the moat; where its water begins
CROSS = [(near(-10.4, -0.3), 1.80), (near(-7.6, 5.2), 1.30), (LONG / 2, 1.25), (LONG - near(-7.6, 5.2), 1.30), (LONG - near(-10.4, -0.3), 1.80)]
MOAT = strip(TIP, LONG - TIP, WIDE, WIDE, (True, True))
BAND = strip(0, LONG, 1.25, 2.5, (True, True))


def verge(a):
    """How wide the grass at the edge is."""
    return 2.3 + 0.7 * math.sin(6 * a + 0.6) + 0.35 * math.sin(17 * a)


def way(s, w):
    """The road over a bridge, wider at its outer end: round corners of the grass."""
    p, d = flow(s)
    n = np.array((-d[1], d[0]))
    ends = [(-2.4, w), (1.2, w)] + [(1.2 + 1.4 * math.sin(a), w + 1.4 * (1 - math.cos(a))) for a in np.linspace(0.3, 1.45, 5)]
    return [tuple(map(float, p + n * t + d * k)) for t, k in ends] + [tuple(map(float, p + n * t - d * k)) for t, k in ends[::-1]]


WAYS = [way(s, w - 0.35 * (w > 1.5)) for s, w in CROSS]
PLAZA = circle(*MID, 6.4, 40, 0.72)
STAGES = [circle(x, z, 2.65, 26) for x, z in ((-19.4, 0), (0, -12.6), (19.4, 0), (0, 12.6))]
RIM = [rim(TAU * k / 72, 0.3) for k in range(72)]
VERGE = [rim(TAU * k / 110, -verge(TAU * k / 110)) for k in range(110)]
BEHIND = curve([(-6.5, -5.9), (-6.0, -7.3), (-4.4, -8.3), (-1.9, -8.6), (-1.55, -7.2), (-1.75, -5.9), (-3.6, -5.2), (-5.4, -5.1)])
BEFORE = [(-x, z) for x, z in BEHIND][::-1]
BEDS = curve([(-18.7, 4.7), (-17.2, 4.4), (-15.6, 4.7), (-15.2, 6.0), (-15.3, 7.6), (-16.2, 8.1), (-17.6, 6.9)])
BEDS_2 = [(-x, z) for x, z in BEDS][::-1]
YARD = curve([(-15.0, -9.2), (-13.4, -6.9), (-11.0, -6.2), (-8.9, -7.2), (-8.2, -9.6), (-9.0, -12.0), (-11.6, -11.5)])
LISTS = curve([(7.0, -10.9), (7.2, -8.2), (9.6, -6.5), (13.0, -5.9), (15.2, -6.6), (15.6, -8.6), (12.6, -11.2), (9.4, -12.3)])
OUT_W, OUT_E = math.pi - 0.86, 0.86


def way_out(a):
    """The road to a wooden gate and on into the country."""
    (x0, z0), (x1, z1), (x2, z2) = rim(a, -0.1 - verge(a)), rim(a, 2.0), rim(a - 0.1 if a < 1.5 else a + 0.1, 24)
    way_, long = np.array((x1 - x0, z1 - z0)), math.dist((x0, z0), (x1, z1))
    way_, d = way_ / long, np.array((z1 - z0, x0 - x1)) / long
    side = [(1.6 * (1 - math.sin(t)) - 0.4, 1.25 + 1.6 * (1 - math.cos(t))) for t in np.linspace(1.35, 0.2, 5)] + [(long, 1.25)]
    left, right = ([(x0 + way_[0] * f + s * d[0] * w, z0 + way_[1] * f + s * d[1] * w) for f, w in side] for s in (1, -1))
    return left + [(x2 + 2.5 * d[0], z2 + 2.5 * d[1]), (x2 - 2.5 * d[0], z2 - 2.5 * d[1])] + right[::-1]


ROADS = [way_out(OUT_W), way_out(OUT_E)]


def kind(x, z):
    if inside(x, z, MOAT):
        return "bottom"
    if any(inside(x, z, q) for q in STAGES) or inside(x, z, PLAZA):
        return "slabs"
    if any(inside(x, z, q) for q in WAYS + ROADS):
        return "sand"
    if outside(x, z) > 0.3:
        return "grass"
    if inside(x, z, BEDS) or inside(x, z, BEDS_2):
        return "soil"
    if inside(x, z, YARD) or inside(x, z, LISTS):
        return "sand"
    if any(inside(x, z, q) for q in (BAND, BEHIND, BEFORE)) or not inside(x, z, VERGE):
        return "grass"
    return "sand"


def grass(x, z):
    c = mix(GRASS, GRASS_LIGHT, 0.45 + 0.55 * noise(x * 0.55, z * 0.7))
    return mix(mix(c, GRASS_DARK, 0.30 * smooth(0.3, 0.9, noise(x * 0.4 + 5, z * 0.45))), "#a9d48a", smooth(6, 40, outside(x, z)) * 0.6)


def floor():
    sand = lambda x, z: mix(mix(SAND, SAND_LIGHT, 0.5 + 0.5 * noise(x * 0.8, z * 0.9)), SAND_DARK, 0.4 * smooth(0.4, 0.9, noise(x * 0.5 + 9, z * 0.6)))  # noqa: E731
    soil = lambda x, z: mix("#9a6640", "#7d4f30", 0.5 + 0.5 * math.sin(z * 5.0))  # noqa: E731
    return ground(kind, {"grass": (0.07, grass, "#6f9a3c"), "sand": (0.0, sand, WALL_DARK), "slabs": (0.0, lambda x, z: mix("#c3a67c", "#b89a70", 0.5 + 0.5 * noise(x, z)), WALL_DARK),
                         "soil": (0.05, soil), "bottom": (-0.85, lambda x, z: mix("#2f86a8", "#2f86a8", 0))},
                  [MOAT, BAND, PLAZA, VERGE, BEHIND, BEFORE, BEDS, BEDS_2, YARD, LISTS, RIM] + STAGES + WAYS + ROADS)


# --- stones ---

def tiles(shapes_, height=0.045, low=0.0, gap=0.022):
    """Flat stones: [(points of (x, z), colour)], one mesh, every stone in one colour with a darker rim."""
    v, f, c = [], [], []
    for points, colour in shapes_:
        q = np.array(points, float)
        if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, np.roll(q, -1, 0))) > 0:
            q = q[::-1]
        m, n, at = q.mean(0), len(q), len(v)
        for h, k in ((height, gap + 0.035), (low, gap)):
            for p in q:
                d = p - m
                p = p - d / max(np.linalg.norm(d), 1e-6) * k * 1.25
                v.append(up(float(p[0]), float(p[1]), h))
        f.append(tuple(range(at, at + n)))
        c.append(mix(colour, "#ffffff", 0.06))
        for i in range(n):
            j = (i + 1) % n
            f.append((at + i, at + n + i, at + n + j, at + j))
            c.append(mix(colour, "#8a6443", 0.26))
    o = mesh_of("tiles", v, f, look("#ffffff"))
    layer = o.data.color_attributes.new("Color", "BYTE_COLOR", "CORNER")
    for p, one in zip(o.data.polygons, c):
        p.use_smooth = False
        for k in p.loop_indices:
            layer.data[k].color = (*one, 1.0)
    o.data.materials.clear()
    o.data.materials.append(_paint("soft"))
    return o


def paving(x, z, rings, colours, flat=1.0, seed=1):
    """Round paving: rings = [(from radius, to radius, stones[, colours])]."""
    rnd = random.Random(seed)
    out = []
    for i, (r0, r1, count, *own) in enumerate(rings):
        for k in range(count):
            a0, a1 = (TAU * (k + t + 0.5 * (i % 2)) / count for t in (0, 1))
            n = max(1, round((a1 - a0) * r1 / 0.55))
            arc = [a0 + (a1 - a0) * j / n for j in range(n + 1)]
            q = [(r1 * math.cos(a), r1 * math.sin(a)) for a in arc] + ([(r0 * math.cos(a), r0 * math.sin(a)) for a in arc[::-1]] if r0 > 0.01 else [(0.0, 0.0)])
            out.append(([(x + a, z + b * flat) for a, b in q], rnd.choice(own[0] if own else colours)))
    return tiles(out)


def flagstones(count, seed=4):
    """Loose stones in the sand of the roads."""
    rnd = random.Random(seed)
    spots, out = [], []
    for _ in range(9000):
        if len(spots) >= count:
            break
        x, z, r = rnd.uniform(-21, 21), rnd.uniform(-14, 14), rnd.uniform(0.28, 0.52)
        if outside(x, z) > -0.3 or any(math.dist((x, z), q[:2]) < r + q[2] + 0.10 for q in spots):
            continue
        ring_ = [(x + r * 1.35 * math.cos(a), z + r * 0.95 * math.sin(a)) for a in np.linspace(0, TAU, 9)[:-1]]
        if any(kind(*q) != "sand" for q in ring_ + [(x, z)]) or (inside(x, z, LISTS) and rnd.random() < 0.8):
            continue
        # stones keep together
        if spots and min(math.dist((x, z), q[:2]) for q in spots) > 1.3 and rnd.random() < 0.93:
            continue
        spots.append((x, z, r))
        t, n = rnd.uniform(0, 1), rnd.choice((6, 7))
        out.append(([(x + r * 1.22 * rnd.uniform(0.85, 1.1) * math.cos(a), z + r * 0.85 * rnd.uniform(0.85, 1.1) * math.sin(a)) for a in [t + TAU * k / n for k in range(n)]], rnd.choice(GREY)))
    return tiles(out, 0.05, gap=0.0)


def masonry(o, high):
    return dye(o, lambda p, n, c: mix(mix(c, WALL_DARK, 0.42 * (1 - smooth(0.0, 0.9 * high, p.z)) * (n.z < 0.6) + 0.18 * max(0.0, n.x)), WALL_LIGHT, 0.75 * max(0.0, n.z)))


def bricks(long, high, y, count, rnd, low=0.12):
    """A few stones that stand out on the side of a wall (local: x along, front at y)."""
    out = []
    for _ in range(count):
        w, row = rnd.uniform(0.26, 0.44), rnd.randrange(max(1, int((high - low) / 0.23)))
        o = box((rnd.uniform(-long / 2 + w, long / 2 - w), y, low + 0.11 + 0.23 * row), (w, 0.05, 0.17), rnd.choice((WALL_LIGHT, "#c4a57e", "#e2cba6")), bevel=0)
        out.append(dye(o, lambda p, n, c: mix(c, WALL_DARK, 0.25 * (n.z < -0.5))))
    return out


def battlement(points, thick=0.55, high=1.1, low=0.0, tooth=0.30, rough=1.4, heights=None, soft_=True):
    """A stone wall with teeth along the points; high = with the teeth; heights = one for each piece."""
    parts = []
    for i, (a, b) in enumerate(zip(points, points[1:])):
        rnd = random.Random(round(a[0] * 31 + a[1] * 17))
        top = heights[i] if heights else high
        t = min(tooth, top * 0.45)
        long, turn = math.dist(a, b), math.atan2(-(b[1] - a[1]), b[0] - a[0])
        body = top - t
        mine = [masonry(box((0, 0, (body + low) / 2), (long + thick * 0.35, thick, body - low), WALL, bevel=0.03, segments=1), top)]
        n = max(1, round(long / 0.85))
        for k in range(n):
            o = box((long * ((k + 0.5) / n - 0.5), 0, body + t / 2 - 0.02), (long / n * 0.58, thick + 0.06, t + 0.04), WALL, bevel=0.05 if soft_ else 0, segments=1, edge=WALL_LIGHT if soft_ else None)
            mine.append(dye(o, lambda p, m, c: mix(c, WALL_LIGHT, 0.8 * max(0.0, m.z))))
        side = -1 if math.cos(turn) >= 0 else 1
        mine += bricks(long, body, side * thick / 2, round(long * body * rough), rnd)
        parts += [place(o, up((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), (0, 0, turn)) for o in mine]
    return parts


def pillar(x, z, wide=0.55, high=1.35, low=0.0):
    parts = [masonry(box((0, 0, (high + low) / 2), (wide, wide, high - low), WALL, bevel=0.04, segments=1), high)]
    parts.append(box((0, 0, high), (wide + 0.14, wide + 0.14, 0.16), WALL_LIGHT, bevel=0.04, segments=1))
    parts.append(ball((0, 0, high + 0.17), 0.15, WALL_LIGHT, around=8, rings=5))
    return [place(o, up(x, z)) for o in parts]


# --- props ---

def cloth(color, at, long=0.85, high=0.5):
    """A little flag that waves in the game: one for every prop."""
    v, f = [], []
    for side in (0, 1):
        for i in range(6):
            for j in (0, 1):
                t = i / 5
                v.append((long * t, 0, (j - 0.5) * high * (1 - 0.92 * t)))
        for i in range(5):
            q = [side * 12 + k for k in (2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1)]
            f.append(q[::-1] if side else q)
    o = mesh_of("cloth", v, f, look(color))
    dye(o, lambda p, n, c: mix(c, "#ffffff", 0.30 if 0.25 < p.x / long < 0.5 else 0.0))
    place(o, at)
    made("Cloth", [o], at)


def cone(r, z0, z1, rows, around, color=ROOF):
    """A tiled round roof."""
    parts = []
    for k in range(rows):
        t0, t1 = k / rows, (k + 1) / rows
        r0, r1 = r * (1 - t0) + 0.02, r * (1 - t1) + 0.02
        o = turned([(r0 * 0.9, z0 + (z1 - z0) * t0 - 0.02), (r0 + 0.05, z0 + (z1 - z0) * t0), (r1, z0 + (z1 - z0) * t1 + 0.02)], (0, 0, 0), color, around=around)
        parts.append(dye(o, lambda p, n, c, k=k: mix(mix(c, ROOF_DARK, 0.55 * (round(around * math.atan2(p.y, p.x) / TAU + 60) % 2 == k % 2)), ROOF_LIGHT, 0.30 * max(0.0, -n.x) + 0.25 * max(0.0, n.z))))
    return parts


def tower(flag):
    high = 3.0
    rows = [(1.16, -0.1), (1.16, 0.32), (1.04, 0.40), (0.98, high - 0.45), (1.20, high - 0.2), (1.20, high + 0.1), (0.9, high + 0.1)]
    parts = [masonry(turned(rows, (0, 0, 0), WALL, around=18), high)]
    for k in range(10):
        a = TAU * (k + 0.5) / 10
        parts.append(place(dye(box((0, 0, high + 0.24), (0.24, 0.42, 0.32), WALL, bevel=0.04, segments=1, edge=WALL_LIGHT), lambda p, n, c: mix(c, WALL_LIGHT, 0.8 * max(0.0, n.z))), (1.09 * math.cos(a), 1.09 * math.sin(a), 0), (0, 0, a)))
    parts += cone(1.0, high + 0.15, high + 1.65, 5, 18)
    rnd = random.Random(3)
    for k in range(12):
        a, h = rnd.uniform(-2.9, -0.2), 0.55 + 0.24 * rnd.randrange(8)
        r = 1.03 - 0.03 * h
        parts.append(place(box((0, 0, h), (0.05, 0.34, 0.17), rnd.choice((WALL_LIGHT, "#c4a57e", "#e6d0ad")), bevel=0), (r * math.cos(a), r * math.sin(a), 0), (0, 0, a)))
    arch = [(-0.17, 0.0), (0.17, 0.0), (0.17, 0.42), (0.10, 0.58), (0.0, 0.64), (-0.10, 0.58), (-0.17, 0.42)]
    parts += [place(slab(arch, -0.05, 0.1, "#5a4660"), (0, -1.01, 1.45)), place(slab([(x * 1.55, z * 1.2 - 0.06) for x, z in arch], -0.03, 0.1, WALL_LIGHT), (0, -0.99, 1.45))]
    parts += [stick((0, 0, high + 1.6), (0, 0, high + 2.55), 0.04, WOOD_DARK, around=5), ball((0, 0, high + 2.58), 0.075, "#ffd04a", "shine", around=7, rings=5)]
    cloth(flag, (0.04, 0, high + 2.25))
    return parts


def gate():
    """The arch over the road, 2.4 m wide."""
    w, half, top = 2.18, 1.2, 2.25
    arc = [(half * math.cos(a), 0.85 + half * 0.92 * math.sin(a)) for a in np.linspace(math.pi, 0, 11)]
    line = [(-w, 0.0), (-half, 0.0)] + arc + [(half, 0.0), (w, 0.0), (w, top), (-w, top)]
    parts = [masonry(slab(line, -0.40, 0.40, WALL), top)]
    for y in (-0.42,):
        for a in np.linspace(math.pi, 0, 10)[0:]:
            o = box((0, 0, 0), (0.26, 0.10, 0.36), WALL_LIGHT, bevel=0.02, segments=1)
            parts.append(place(o, ((half + 0.12) * math.cos(a), y, 0.85 + (half * 0.92 + 0.12) * math.sin(a)), (0, -a, 0)))
    for s in (-1, 1):
        x = s * 1.72
        parts.append(masonry(box((x, 0, top / 2 + 0.05), (0.96, 1.0, top + 0.1), WALL, bevel=0.05, segments=1), top))
        parts.append(box((x, 0, 0.12), (1.08, 1.12, 0.26), WALL_LIGHT, bevel=0.05, segments=1))
        parts.append(box((x, 0, top + 0.10), (1.10, 1.14, 0.14), WALL_LIGHT, bevel=0.04, segments=1))
        for dx in (-0.36, 0.36):
            for y in (-0.38, 0.38):
                parts.append(box((x + dx, y, top + 0.32), (0.32, 0.32, 0.34), WALL, bevel=0.05, segments=1, edge=WALL_LIGHT))
        parts += [place(o, (x, -0.51, 0)) for o in bricks(0.95, 2.1, 0, 7, random.Random(5 + s), 0.3)]
        parts += [box((x - s * 0.1, -0.60, 1.50), (0.07, 0.2, 0.07), IRON, bevel=0), box((x - s * 0.1, -0.68, 1.32), (0.18, 0.18, 0.26), "#ffd766", "glow", bevel=0.02, segments=1), box((x - s * 0.1, -0.68, 1.48), (0.25, 0.25, 0.06), IRON, bevel=0), box((x - s * 0.1, -0.68, 1.17), (0.22, 0.22, 0.05), IRON, bevel=0)]
    for k in range(3):
        parts.append(box((-0.72 + 0.72 * k, 0, top + 0.13), (0.42, 0.86, 0.32), WALL, bevel=0.05, segments=1, edge=WALL_LIGHT))
    shield = [(0, -0.30), (0.20, -0.12), (0.24, 0.20), (-0.24, 0.20), (-0.20, -0.12)]
    parts += [place(slab([(x * 1.3, z * 1.25) for x, z in shield], -0.02, 0.08, "#ffd04a", "shine"), (0, -0.52, 2.08)), place(slab(shield, -0.06, 0.05, BLUE, "shine"), (0, -0.52, 2.08)), ball((0, -0.58, 2.10), (0.11, 0.04, 0.11), "#ffffff", around=8, rings=4)]
    return parts


def awning(wide, y0, z0, y1, z1, colors, stripes=9):
    """A striped roof sloping to the front (y0 = front), with scallops."""
    groups = {}
    for k in range(stripes):
        a, b = (-wide / 2 + wide * (k + t) / stripes for t in (0, 1))
        v, f = groups.setdefault(k % 2, ([], []))
        rows = [(y1, z1), (y1 * 0.35 + y0 * 0.65, z0 * 0.5 + z1 * 0.5 + 0.07), (y0, z0)]
        n = len(v)
        for y, z in rows:
            v += [(a, y, z), (b, y, z)]
        for i in range(2):
            f.append((n + 2 * i + 2, n + 2 * i + 3, n + 2 * i + 1, n + 2 * i))
        m = len(v)
        v += [(a, y0, z0), (b, y0, z0)] + [((a + b) / 2 + (b - a) / 2 * math.cos(t), y0 - 0.03, z0 - 0.09 - 0.12 * math.sin(t)) for t in np.linspace(0, math.pi, 5)]
        f.append((m, m + 6, m + 5, m + 4, m + 3, m + 2, m + 1))
    out = []
    for k, (v, f) in groups.items():
        o = mesh_of("awning", v, f, look(colors[k]))
        out.append(dye(o, lambda p, n, c: mix(mix(c, "#8a1f3a" if colors[0] == RED and k == 0 else "#ffffff", 0.10), "#5a3a5e", 0.20 * (p.z < z0 - 0.02))))
    back = box((0, (y0 + y1) / 2, (z0 + z1) / 2 - 0.05), (wide - 0.06, math.hypot(y1 - y0, z1 - z0), 0.03), WOOD, bevel=0, turn=(math.atan2(z1 - z0, y1 - y0), 0, 0))
    return out + [back]


def stall(color, seed):
    """Looks to -Y; 2.3 x 1.3 m."""
    rnd = random.Random(seed)
    parts = [box((0, -0.25, 0.38), (2.0, 0.74, 0.76), WOOD, bevel=0.03, segments=1, edge=WOOD_LIGHT), box((0, -0.27, 0.78), (2.24, 0.90, 0.09), WOOD_LIGHT, bevel=0.02, segments=1)]
    for k in range(6):
        parts.append(box((-0.83 + 0.332 * k, -0.63, 0.38), (0.27, 0.04, 0.62), WOOD_LIGHT if k % 2 else "#bb8248", bevel=0.01, segments=1))
    for s in (-1, 1):
        parts += [stick((s * 1.05, -0.62, 0), (s * 1.05, -0.62, 1.72), 0.055, WOOD_DARK, around=6), stick((s * 1.05, 0.55, 0), (s * 1.05, 0.55, 2.1), 0.055, WOOD_DARK, around=6)]
    parts += awning(2.36, -0.72, 1.70, 0.68, 2.18, (color, CREAM))
    goods = [("#e8443a", 0.105), ("#7cc142", 0.135), ("#ff9a2e", 0.11), ("#ffd23c", 0.10), ("#b04fc0", 0.10)]
    rnd.shuffle(goods)
    for k, x in enumerate((-0.72, 0.0, 0.72)):
        parts.append(box((x, -0.36, 0.87), (0.62, 0.50, 0.12), WOOD_DARK, bevel=0.01, segments=1))
        c, r = goods[k]
        for i in range(6):
            parts.append(dye(ball((x - 0.19 + 0.19 * (i % 3), -0.46 + 0.20 * (i // 3), 0.97 + 0.03 * (i // 3)), r, c, "shine", around=8, rings=5), lambda p, n, q: mix(q, "#ffffff", 0.25 * max(0.0, n.z))))
    return parts


def fountain():
    """The basin (1.6 m), two bowls; the falling water turns (SpinYWater)."""
    rows = [(1.62, 0.0), (1.62, 0.16), (1.52, 0.20), (1.50, 0.52), (1.62, 0.58), (1.62, 0.74), (1.36, 0.74), (1.34, 0.50)]
    parts = [dye(turned(rows, (0, 0, 0), WALL, around=24), lambda p, n, c: mix(mix(c, WALL_DARK, 0.35 * (n.z < 0.5) * (0.6 + 0.4 * (round(14 * math.atan2(p.y, p.x) / TAU + 60) % 2))), WALL_LIGHT, 0.85 * max(0.0, n.z)))]
    parts.append(dye(turned([(1.36, 0.60), (0.9, 0.60), (0.35, 0.62), (0.02, 0.62)], (0, 0, 0), "#48b9e6", "shine", around=24), lambda p, n, c: mix(c, "#c9f4ff", 0.65 * smooth(0.6, 1.3, math.hypot(p.x, p.y)))))
    stem = [(0.42, 0.55), (0.46, 0.72), (0.24, 0.86), (0.20, 1.12), (0.34, 1.22), (0.86, 1.38), (0.94, 1.46), (0.90, 1.54), (0.80, 1.50)]
    parts.append(dye(turned(stem, (0, 0, 0), WALL, around=22), lambda p, n, c: mix(mix(c, WALL_DARK, 0.4 * (n.z < 0)), WALL_LIGHT, 0.8 * max(0.0, n.z))))
    parts.append(turned([(0.82, 1.49), (0.02, 1.50)], (0, 0, 0), "#7fdcf5", "shine", around=20))
    stem = [(0.18, 1.48), (0.13, 1.60), (0.12, 1.78), (0.22, 1.84), (0.44, 1.94), (0.48, 2.0), (0.44, 2.05), (0.38, 2.02)]
    parts.append(dye(turned(stem, (0, 0, 0), WALL, around=16), lambda p, n, c: mix(mix(c, WALL_DARK, 0.4 * (n.z < 0)), WALL_LIGHT, 0.8 * max(0.0, n.z))))
    parts.append(turned([(0.40, 2.01), (0.02, 2.02)], (0, 0, 0), "#a5ecfb", "shine", around=14))
    wet = []
    for k in range(8):
        a = TAU * k / 8
        path = [(r * math.cos(a), r * math.sin(a), h) for r, h in ((0.80, 1.53), (0.98, 1.50), (1.08, 1.20), (1.12, 0.64))]
        wet.append(rope(path, 0.055, "#c4f2ff", "shine", around=5, steps=2))
        wet.append(ball((1.12 * math.cos(a), 1.12 * math.sin(a), 0.64), (0.15, 0.15, 0.05), "#ffffff", around=7, rings=3))
    for k in range(5):
        a = TAU * k / 5 + 0.3
        wet.append(rope([(r * math.cos(a), r * math.sin(a), h) for r, h in ((0.36, 2.04), (0.52, 2.0), (0.58, 1.75), (0.60, 1.52))], 0.04, "#d8f7ff", "shine", around=4, steps=1))
        wet.append(rope([(r * math.cos(a), r * math.sin(a), h) for r, h in ((0.03, 2.02), (0.07, 2.42), (0.18, 2.52), (0.27, 2.36), (0.30, 2.08))], 0.05, "#e4faff", "shine", around=5, steps=1))
    wet.append(ball((0, 0, 2.46), (0.12, 0.12, 0.14), "#ffffff", around=8, rings=5))
    made("SpinYWater", wet)
    return parts


def wheel(x, r, count=18):
    """Turned round x, middle at (x, 0, 0)."""
    parts = [ring((x, 0, 0), r - 0.05, 0.06, WOOD_DARK, count=count, around=5, flat="x"), dye(stick((x - 0.08, 0, 0), (x + 0.08, 0, 0), 0.10, WOOD_LIGHT, around=8))]
    for k in range(4):
        a = k * math.pi / 4
        parts.append(stick((x, -(r - 0.08) * math.cos(a), -(r - 0.08) * math.sin(a)), (x, (r - 0.08) * math.cos(a), (r - 0.08) * math.sin(a)), 0.035, WOOD_LIGHT, around=4))
    return parts


def planks(o):
    return dye(o, lambda p, n, c: mix(mix(c, WOOD_DARK, 0.35 * max(0.0, 0.4 - n.z)), "#ffffff", 0.16 * max(0.0, n.z)))


def haycart(load="hay", moving=False):
    """Its front looks to -Y. The box is 1.05 x 1.5 m. Returns the parts; moving = with wheels that turn and a key to wind it up."""
    parts = [box((0, 0, 0.55), (1.0, 1.5, 0.10), WOOD, bevel=0.02, segments=1, edge=WOOD_LIGHT)]
    for s in (-1, 1):
        for h in (0.70, 0.90):
            parts.append(box((s * 0.52, 0, h), (0.07, 1.56, 0.17), WOOD if h < 0.8 else "#bb8248", bevel=0.02, segments=1, edge=WOOD_LIGHT))
            parts.append(box((0, s * 0.77, h), (1.0, 0.07, 0.17), WOOD if h < 0.8 else "#bb8248", bevel=0.02, segments=1, edge=WOOD_LIGHT))
        for y in (-0.76, 0.76):
            parts.append(box((s * 0.53, y, 0.78), (0.12, 0.12, 0.56), WOOD_DARK, bevel=0.02, segments=1))
        if not moving:
            parts.append(stick((s * 0.42, -0.72, 0.52), (s * 0.40, -1.65, 0.08), 0.05, WOOD_LIGHT, around=6))
            parts += [place(o, (0, 0.1, 0.45)) for o in wheel(s * 0.66, 0.45)]
    if load == "hay":
        rnd = random.Random(2)
        for x, y, h, r in ((0, 0, 0.98, 0.52), (-0.18, -0.42, 0.92, 0.36), (0.20, 0.40, 0.94, 0.38), (0.16, -0.34, 0.98, 0.34), (-0.16, 0.36, 0.98, 0.34)):
            o = blob("hay", (r, r * 1.1, r * 0.72), (x, y, h), look(HAY), around=11, rings=7)
            for p in o.data.vertices:
                p.co += Vector((rnd.uniform(-0.03, 0.03), rnd.uniform(-0.03, 0.03), rnd.uniform(-0.04, 0.04)))
            parts.append(dye(o, lambda p, n, c: mix(mix(c, HAY_DARK, 0.55 * max(0.0, 0.35 - n.z)), HAY_LIGHT, (0.35 + 0.4 * math.sin(19 * p.x + 13 * p.y)) * max(0.0, n.z))))
        for _ in range(16):
            a, r = rnd.uniform(0, TAU), rnd.uniform(0.1, 0.5)
            x, y = r * 0.8 * math.cos(a), r * 1.2 * math.sin(a)
            parts.append(stick((x, y, 1.12), (x + rnd.uniform(-0.22, 0.22), y + rnd.uniform(-0.22, 0.22), 1.42 - 0.3 * r), 0.022, HAY_LIGHT, around=3, end=0.008))
    else:
        for (x, y, h, t), c in zip(((-0.02, -0.42, 0.92, 0.1), (0.05, 0.05, 1.02, -0.15), (-0.04, 0.45, 0.92, 0.2)), SACKS):
            parts += sack(x, y, h, t, color=c)
    for o in parts:
        planks(o)
    if moving:
        for name, y in (("SpinX4Front", -0.48), ("SpinX4Back", 0.48)):
            made(name, [place(planks(o), (0, y, 0.38)) for s in (-1, 1) for o in wheel(s * 0.66, 0.38, 12)], (0, y, 0.38))
        gold = [stick((0, 0.78, 0.72), (0, 1.02, 0.72), 0.05, "#ffc83c", "shine", around=8)]
        gold += [ring((s * 0.17, 1.02, 0.72), 0.13, 0.05, "#ffc83c", "shine", count=12, around=5, flat="y") for s in (-1, 1)]
        made("SpinZ2Key", gold, (0, 1.0, 0.72))
    return parts


def sack(x, y, h, t, lying=True, size=1.0, color=SACK):
    if lying:
        parts = pillow((0, 0, 0), (0.98 * size, 0.70 * size, 0.56 * size), color, n=6)
    else:
        parts = [blob("sack", (0.30 * size, 0.28 * size, 0.36 * size), (0, 0, 0), look(SACK), around=11, rings=7)]
        parts += [turned([(0.10, 0.28), (0.07, 0.36), (0.16, 0.48), (0.01, 0.45)], (0, 0, 0), SACK_LIGHT, around=9), ring((0, 0, 0.35), 0.085, 0.025, WOOD_DARK, count=9, around=4)]
    return [place(dye(q, lambda p, n, c: mix(mix(c, WOOD, 0.45 * max(0.0, 0.2 - n.z)), SACK_LIGHT, 0.8 * max(0.0, n.z))), (x, y, h), (0, 0, t)) for q in parts]


def panels(profile, around, colors, turn=0.0):
    """A round striped cloth: every stripe with its own points."""
    out = []
    for i, colour in enumerate(colors):
        v, f = [], []
        for k in range(i, around, len(colors)):
            n = len(v)
            for r, h in profile:
                for a in (TAU * k / around + turn, TAU * (k + 1) / around + turn):
                    v.append((r * math.cos(a), r * math.sin(a), h))
            f += [(n + 2 * j, n + 2 * j + 1, n + 2 * j + 3, n + 2 * j + 2) for j in range(len(profile) - 1)]
        o = mesh_of("panels", v, f, look(colour))
        out.append(dye(o, lambda p, m, c: mix(mix(c, "#5a3a5e", 0.22 * smooth(1.0, 0.0, p.z)), "#ffffff", 0.04 * max(0.0, m.z))))
    return out


def tent(r, high, color, flag):
    around = 16
    wall = high * 0.52
    parts = panels([(r, 0.0), (r * 0.93, wall)], around, (color, CREAM))
    parts += panels([(r * 1.10, wall - 0.05), (r * 0.52, wall + (high - wall) * 0.42), (0.03, high)], around, (color, CREAM))
    parts += panels([(r * 1.10, wall - 0.22), (r * 1.11, wall - 0.05)], around, (CREAM, color))
    door = [(-0.32 * r, 0.0), (0.32 * r, 0.0), (0.02, wall * 0.92), (-0.02, wall * 0.92)]
    parts.append(place(slab(door, -0.04, 0.05, "#6a3a4c"), (0, -r * 0.985, 0), (-0.05, 0, 0)))
    for s in (-1, 1):
        flap = [(0.02 * s, wall * 0.92), (s * 0.50 * r, 0.0), (s * 0.30 * r, 0.0)]
        parts.append(place(slab(flap if s < 0 else flap[::-1], -0.12, -0.05, mix_name(color)), (0, -r * 0.97, 0), (-0.05, 0, 0)))
    parts += [stick((0, 0, high - 0.05), (0, 0, high + 0.65), 0.035, WOOD_DARK, around=5), ball((0, 0, high + 0.67), 0.06, "#ffd04a", around=6, rings=4)]
    cloth(flag, (0.035, 0, high + 0.45), 0.6, 0.36)
    return parts


def mix_name(color):
    return tone(color, "#ffffff", 0.25)


def forge():
    parts = [masonry(box((0, 0.1, 0.35), (2.0, 1.5, 0.70), STONE, bevel=0.05, segments=1, edge=STONE_LIGHT), 0.7)]
    dome = [(-0.86, 0.68)] + [(0.86 * math.cos(a), 1.0 + 0.72 * math.sin(a)) for a in np.linspace(math.pi, 0, 11)] + [(0.86, 0.68)]
    parts.append(dye(slab(dome[::-1], -0.45, 0.8, STONE, bevel=0.06, edge=STONE_LIGHT), lambda p, n, c: mix(c, STONE_LIGHT, 0.6 * max(0.0, n.z))))
    hole = [(-0.46, 0.0), (0.46, 0.0)] + [(0.46 * math.cos(a), 0.22 + 0.42 * math.sin(a)) for a in np.linspace(0, math.pi, 8)]
    parts.append(place(slab(hole, -0.03, 0.05, "#59312e"), (0, -0.46, 0.80)))
    parts.append(place(slab([(x * 0.78, z * 0.74 + 0.03) for x, z in hole], -0.06, 0.05, "#ff8a2a", "glow"), (0, -0.46, 0.80)))
    parts.append(place(slab([(x * 0.45, z * 0.45 + 0.05) for x, z in hole], -0.09, 0.05, "#ffe07a", "glow"), (0, -0.46, 0.80)))
    for a in np.linspace(0, math.pi, 8):
        parts.append(place(box((0, 0, 0), (0.22, 0.12, 0.20), STONE_LIGHT, bevel=0.03, segments=1), (0.56 * math.cos(a), -0.48, 1.02 + 0.52 * math.sin(a)), (0, -a, 0)))
    parts.append(dye(box((0, 0.35, 2.05), (0.78, 0.7, 1.1), STONE, bevel=0.05, segments=1, edge=STONE_LIGHT), lambda p, n, c: mix(c, STONE_DARK, 0.35 * (math.sin(p.z * 9) > 0.3))))
    parts += [box((0, 0.35, 2.62), (0.96, 0.88, 0.16), STONE_LIGHT, bevel=0.04, segments=1), box((0, 0.35, 2.71), (0.55, 0.48, 0.04), "#4a4458", bevel=0)]
    for k in range(9):
        parts.append(ball((-0.36 + 0.09 * k, -0.60, 0.74), 0.075, "#4d4456" if k % 3 else "#ff7a30", around=6, rings=4))
    return parts


def shed():
    """A small workshop with a weathercock."""
    parts = [box((0, -0.15, 0.40), (2.0, 0.9, 0.8), WOOD, bevel=0.03, segments=1, edge=WOOD_LIGHT), box((0, -0.17, 0.82), (2.2, 1.05, 0.09), WOOD_LIGHT, bevel=0.02, segments=1)]
    for x in (-1.02, 1.02):
        parts += [stick((x, -0.70, 0), (x, -0.70, 1.62), 0.075, WOOD_DARK, around=6), stick((x, 0.62, 0), (x, 0.62, 2.05), 0.075, WOOD_DARK, around=6)]
    lean = math.atan2(0.52, 1.75)
    for k in range(8):
        o = box((-1.15 + 0.329 * k, -0.02, 1.90), (0.315, 1.95, 0.08), WOOD if k % 2 else "#bb8248", bevel=0.015, segments=1, edge=WOOD_LIGHT, turn=(lean, 0, 0))
        parts.append(o)
    for x, c in ((-0.6, "#8fa2b8"), (0.0, "#ffc53a"), (0.6, "#c97a4a")):
        parts += [turned([(0.13, 0.0), (0.19, 0.06), (0.17, 0.22), (0.10, 0.28), (0.13, 0.33)], (x, -0.38, 0.86), c, "shine", around=12)]
    parts = [planks(o) for o in parts]
    parts.append(stick((0, 0.5, 2.0), (0, 0.5, 2.62), 0.035, IRON, around=5))
    gold = "#ffc83c"
    bird = [stick((-0.42, 0, 0), (0.42, 0, 0), 0.03, gold, "shine", around=5), slab([(0.36, -0.10), (0.58, 0.0), (0.36, 0.10)], -0.02, 0.02, gold, "shine"), slab([(-0.55, -0.12), (-0.36, 0.0), (-0.55, 0.12), (-0.40, 0.12), (-0.24, 0.0), (-0.40, -0.12)][::-1], -0.02, 0.02, gold, "shine"),
            slab([(-0.24, 0.10), (-0.06, 0.04), (0.10, 0.06), (0.20, 0.20), (0.18, 0.40), (0.06, 0.40), (0.02, 0.24), (-0.12, 0.24), (-0.30, 0.42), (-0.36, 0.28)], -0.03, 0.03, gold, "shine"), ball((0.13, 0, 0.44), (0.05, 0.03, 0.05), RED, around=6, rings=4)]
    made("SpinYVane", [place(o, (0, 0.5, 2.62)) for o in bird], (0, 0.5, 2.62))
    return parts


def grinder():
    """A grindstone in a wooden frame."""
    parts = []
    for y in (-0.28, 0.28):
        for s in (-1, 1):
            parts.append(stick((s * 0.42, y, 0), (0, y, 0.70), 0.06, WOOD_DARK, around=6))
    parts.append(box((0, 0, 0.22), (0.9, 0.5, 0.16), WOOD, bevel=0.03, segments=1, edge=WOOD_LIGHT))
    disc = dye(stick((0, 0.13, 0.70), (0, -0.13, 0.70), 0.42, STONE_LIGHT, around=18), lambda p, n, c: mix(c, STONE_DARK, 0.40 * (n.y < -0.5 and math.hypot(p.x, p.z - 0.7) > 0.3 and round(18 * math.atan2(p.z - 0.7, p.x) / TAU + 60) % 6 < 2)))
    made("SpinZM3Stone", [disc, box((0, -0.15, 0.70), (0.62, 0.04, 0.09), WOOD_LIGHT, bevel=0), box((0, -0.15, 0.70), (0.09, 0.04, 0.62), WOOD_LIGHT, bevel=0), stick((0, 0.3, 0.70), (0, -0.34, 0.70), 0.05, IRON, around=6)], (0, 0, 0.70))
    return parts


def cottage(roof=ROOF):
    """One of the houses outside."""
    parts = [dye(box((0, 0, 0.8), (2.6, 2.0, 1.6), "#fbeed2", bevel=0.04, segments=1), lambda p, n, c: mix(c, WALL_DARK, 0.35 * smooth(0.8, 0, p.z)))]
    parts.append(slab([(-1.3, 1.6), (1.3, 1.6), (0, 2.75)], -1.0, 1.0, "#fbeed2"))
    for s in (-1, 1):
        for k in range(4):
            t = (k + 0.5) / 4
            o = box((s * 1.55 * (1 - t), 0, 1.45 + 1.42 * t), (0.60, 2.5, 0.12), roof if k % 2 else tone(roof, ROOF_DARK, 0.35), bevel=0.02, segments=1, turn=(0, s * 0.74, 0))
            parts.append(o)
        parts.append(box((s * 1.24, -1.01, 0.8), (0.14, 0.08, 1.6), WOOD, bevel=0))
        parts += [box((s * 0.75, -1.02, 0.95), (0.42, 0.06, 0.46), "#8fd3ee", bevel=0), box((s * 0.75, -1.04, 0.68), (0.56, 0.12, 0.08), WOOD, bevel=0)]
    parts += [box((0, -1.02, 0.5), (0.56, 0.08, 1.0), WOOD, bevel=0.01, segments=1), box((0, -1.02, 1.62), (2.6, 0.08, 0.14), WOOD, bevel=0), box((0.75, 0.3, 2.6), (0.4, 0.4, 0.9), WALL, bevel=0.03, segments=1)]
    return parts


def bloom(petals, seed):
    """High flowers to hide in, one round clump."""
    rnd = random.Random(seed)
    parts = blades(1.08, 38, 0.92, "#3f8a3c", "#9bd45a", thick=0.12, seed=seed, base="#5a9a3c")
    for k in range(9):
        q, a = 0.92 * math.sqrt((k + 0.4) / 9), k * 2.4 + seed
        x, y, h = q * math.cos(a), q * math.sin(a), rnd.uniform(0.92, 1.12) - 0.15 * q
        o = mesh_of("flower", [(x, y - 0.02, h + 0.06)] + [(x + (0.19 if i % 2 else 0.12) * math.cos(TAU * i / 10), y + (0.19 if i % 2 else 0.12) * math.sin(TAU * i / 10), h + (0.03 if i % 2 else 0)) for i in range(10)], [(0, 1 + i, 1 + (i + 1) % 10) for i in range(10)], look(petals[k % len(petals)]))
        parts.append(dye(o, lambda p, n, c, x=x, y=y: mix(c, "#ffd23c" if petals[0] != "#ffd23c" else "#a8542a", 0.9 if math.hypot(p.x - x, p.y - y) < 0.05 else 0.0)))
    return parts


# --- what stands in the scene ---

def moat():
    """The water, darker in the middle, with streaks of light."""
    n, m = round(LONG / 0.45), 6
    v, f = [], []
    for k in range(n + 1):
        s = TIP + (LONG - 2 * TIP) * k / n
        p, d = flow(s)
        wide = 1.06 * narrow(min(s, LONG - s) - TIP)
        for j in range(m + 1):
            q = p + np.array((d[1], -d[0])) * wide * (1 - 2 * j / m)
            v.append(up(float(q[0]), float(q[1]), -0.38))
    f = [(k * (m + 1) + j, k * (m + 1) + j + 1, (k + 1) * (m + 1) + j + 1, (k + 1) * (m + 1) + j) for k in range(n) for j in range(m)]
    o = mesh_of("water", v, f, look("#39a9dd", "shine"))
    if o.data.polygons[0].normal.z < 0:
        o.data.flip_normals()
    lines = [dye(o, lambda p, _n, c: mix("#38a6dc", "#a5ebf8", smooth(0.45, 1.05, math.dist((p.x, -p.y), flow(near(p.x, -p.y))[0])) * 0.85))]
    # streaks of light that run with the water
    rnd = random.Random(6)
    v, f = [], []
    for k in range(46):
        s, q, long, thick = 1.8 + (LONG - 4.6) * (k + rnd.random()) / 46, rnd.uniform(-0.7, 0.7), rnd.uniform(0.5, 1.1), rnd.uniform(0.02, 0.04)
        at = len(v)
        for i in range(6):
            t = i / 5
            p, d = flow(min(s + long * t, LONG))
            for side in (1, -1):
                w = p + np.array((d[1], -d[0])) * (q + 0.025 * math.sin(5 * t + k) + side * thick * math.sin(math.pi * (0.05 + 0.9 * t)))
                v.append(up(float(w[0]), float(w[1]), -0.365))
        f += [(at + 2 * i, at + 2 * i + 1, at + 2 * i + 3, at + 2 * i + 2) for i in range(5)]
    o = mesh_of("streaks", v, f, look("#a9e6f8", "shine"))
    for p in o.data.polygons:
        if p.normal.z < 0:
            p.flip()
    return lines + [dye(o)]


def drawbridge(s, wide, reach):
    """Flat planks over the moat at s; posts with ropes."""
    p, d = flow(s)
    turn = math.atan2(-d[1], d[0])
    parts = []
    n = 9
    for k in range(n):
        o = box((wide * 2 * ((k + 0.5) / n - 0.5), 0, 0.045), (wide * 2 / n - 0.03, reach, 0.10), WOOD if k % 2 else "#bb8248", bevel=0.015, segments=1, edge=WOOD_LIGHT)
        parts.append(planks(o))
    for y in (-reach * 0.36, reach * 0.36):
        parts.append(planks(box((0, y, 0.105), (wide * 2, 0.16, 0.05), WOOD_DARK, bevel=0.01, segments=1)))
    for x in (-wide, wide):
        tops = []
        for y in (-reach / 2 + 0.1, 0, reach / 2 - 0.1):
            parts.append(planks(stick((x, y, -0.3), (x, y, 0.72), 0.10, WOOD, around=8)))
            parts.append(ball((x, y, 0.74), (0.13, 0.13, 0.08), WOOD_LIGHT, around=8, rings=4))
            tops.append((x, y, 0.60))
        for a, b in zip(tops, tops[1:]):
            c = [(a[i] + b[i]) / 2 - (0.13 if i == 2 else 0) for i in range(3)]
            parts.append(rope([a, tuple(c), b], 0.035, "#e2c48c", around=5, steps=3))
    return [place(o, up(*map(float, p)), (0, 0, turn)) for o in parts]


def stone_bridge(L, side):
    """Over the moat in the west (-1) or the east (1): walls with teeth on both sides, a dark arch where the water comes out."""
    x, z = side * 10.4, -0.3
    rows = [([(min(max(x - 2.0 + 0.5 * i + 0.25 * (j % 2) + dx, x - 1.75), x + 1.75), z - 1.35 + 0.675 * j + dz) for dx, dz in ((0, 0), (0.5, 0), (0.5, 0.675), (0, 0.675))], SLAB[(i * 3 + j * 2) % 4]) for i in range(8) for j in range(4) if i < 7 + (j % 2 == 0)]
    L.add([box((x, -z, -0.16), (3.5, 3.4, 0.34), WALL_DARK, bevel=0), tiles(rows, 0.055)])
    for s in (-1, 1):
        q = [(x - 1.55, z + s * 1.58), (x + 1.55, z + s * 1.58)]
        L.walls(q, 0.44, 0.95, battlement(q, 0.44, 0.95, low=-0.8))
        for k in (-1, 1):
            L.add(pillar(x + k * 1.62, z + s * 1.58, 0.56, 1.12, -0.8 if s > 0 else 0))
    front = -(z + 1.58) - 0.23
    arc = [(-0.8, -0.8), (0.8, -0.8)] + [(0.8 * math.cos(a), -0.42 + 0.66 * math.sin(a)) for a in np.linspace(0, math.pi, 10)]
    L.add([place(slab(arc, -0.02, 0.05, "#2f6d94"), (x, front, 0))])
    for a in np.linspace(0.05, math.pi - 0.05, 9):
        L.add(place(box((0, 0, 0), (0.18, 0.12, 0.25), WALL_LIGHT, bevel=0.02, segments=1), (x + 0.9 * math.cos(a), front, -0.42 + 0.76 * math.sin(a)), (0, -a, 0)))


def bunting(a, b, high, seed=0):
    """Little flags between two points (x, z)."""
    colours = [RED, YELLOW, BLUE, "#ff9a3a", "#6cc04a"]
    n = max(3, round(math.dist(a, b) / 0.5))
    line = []
    for k in range(2 * n + 1):
        t = k / (2 * n)
        line.append(up(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, high - 0.40 * 4 * t * (1 - t)))
    parts = [rope(line[::2], 0.025, WOOD_DARK, around=4, steps=1)]
    turn = math.atan2(-(b[1] - a[1]), b[0] - a[0])
    for k in range(n):
        parts.append(place(slab([(-0.18, 0), (0, -0.42), (0.18, 0)], -0.015, 0.015, colours[(k + seed) % 5]), line[2 * k + 1], (0, 0, turn)))
    return parts


def anvil(x, z):
    parts = [dye(turned([(0.44, 0), (0.40, 0.05), (0.38, 0.38), (0.36, 0.42), (0.02, 0.42)], (0, 0, 0), WOOD, around=14), lambda p, n, c: mix(c, WOOD_LIGHT, 0.9 * max(0.0, n.z) * (math.sin(30 * math.hypot(p.x, p.y)) > -0.5)))]
    side = [(-0.24, 0), (0.24, 0), (0.12, 0.12), (0.12, 0.22), (0.40, 0.30), (0.40, 0.46), (-0.30, 0.46), (-0.62, 0.42), (-0.30, 0.30), (-0.12, 0.22), (-0.12, 0.12)]
    parts.append(place(dye(slab(side, -0.17, 0.17, IRON, "shine", bevel=0.02, edge="#a9b8cc"), lambda p, n, c: mix(c, "#c7d4e4", 0.5 * max(0.0, n.z))), (0, 0, 0.42)))
    parts += [box((0.12, -0.02, 0.96), (0.26, 0.15, 0.15), "#8494a8", "shine", bevel=0.02, segments=1), stick((0.12, -0.02, 0.96), (-0.38, -0.12, 0.92), 0.03, WOOD_LIGHT, around=5)]
    return [place(o, up(x, z), (0, 0, 0.2)) for o in parts]


def rack(x, z, turn):
    """Hammers and tongs on a board."""
    parts = [box((0, 0, 0.62), (1.6, 0.12, 0.70), WOOD, bevel=0.02, segments=1, edge=WOOD_LIGHT), box((0, -0.18, 0.30), (1.7, 0.45, 0.10), WOOD_LIGHT, bevel=0.02, segments=1)]
    for s in (-1, 1):
        parts.append(box((s * 0.82, -0.05, 0.55), (0.11, 0.4, 1.1), WOOD_DARK, bevel=0.02, segments=1))
    for k in range(5):
        a = -0.58 + 0.29 * k
        parts.append(stick((a, -0.12, 0.38), (a, -0.10, 1.0), 0.03, WOOD_LIGHT, around=5))
        parts.append(box((a, -0.11, 1.02), (0.20, 0.12, 0.12), "#8494a8", "shine", bevel=0.02, segments=1) if k % 2 else ball((a, -0.11, 1.03), (0.09, 0.05, 0.13), IRON, "shine", around=7, rings=5))
    return [place(planks(o) if o.name.startswith("box") else o, up(x, z), (0, 0, math.radians(turn))) for o in parts]


def target(x, z):
    parts = [stick((s * 0.42, 0.1, 0), (0.0, 0.1, 1.25), 0.05, WOOD_DARK, around=5) for s in (-1, 1)]
    for r, c, y in ((0.52, RED, 0.0), (0.40, CREAM, -0.03), (0.28, BLUE, -0.05), (0.14, "#ffd23c", -0.07)):
        parts.append(place(turned([(r, 0), (r, 0.12), (0.01, 0.12)], (0, 0, 0), c, around=18), (0, 0.06 + y, 0.78), (math.pi / 2 - 0.25, 0, 0)))
    parts.append(stick((0.05, -0.12, 0.82), (0.20, -0.62, 1.02), 0.022, WOOD_LIGHT, around=4))
    parts.append(ball((0.20, -0.62, 1.02), (0.06, 0.06, 0.06), RED, around=6, rings=4))
    return [place(o, up(x, z)) for o in parts]


def lists_fence(a, b):
    """The striped barrier the knights ride along."""
    n, turn, parts = 9, math.atan2(-(b[1] - a[1]), b[0] - a[0]), []
    long = math.dist(a, b)
    for k in range(n):
        for h, first in ((0.42, RED), (0.72, CREAM)):
            c = first if k % 2 else (CREAM if first == RED else RED)
            parts.append(box((long * ((k + 0.5) / n - 0.5), 0, h), (long / n, 0.12, 0.26), c, bevel=0.0))
    for k in range(4):
        x = long * (k / 3 - 0.5)
        parts += [box((x, 0, 0.46), (0.18, 0.18, 0.92), WOOD, bevel=0.03, segments=1, edge=WOOD_LIGHT), ball((x, 0, 0.98), 0.11, "#ffd04a", around=8, rings=5)]
    return [place(o, up((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), (0, 0, turn)) for o in parts]


def bush(x, z, r, seed=0):
    rnd = random.Random(seed)
    parts = []
    for k in range(4):
        a = TAU * k / 4 + rnd.uniform(0, 1)
        q = r * (0.75 if k else 1.0)
        o = blob("bush", (q, q * 0.9, q * 0.72), (r * 0.45 * math.cos(a) * (k > 0), r * 0.35 * math.sin(a) * (k > 0), q * 0.45), look("#58a83f"), around=10, rings=6)
        parts.append(place(dye(o, lambda p, n, c: mix(mix(c, "#2f7a36", smooth(r * 0.7, 0, p.z) * 0.8), "#a4dc5c", 0.7 * max(0.0, n.z))), up(x, z, 0.05)))
    return parts


def outer_wall(L):
    """The wall round everything: high behind, low in front, with two ways out."""
    def high(a):
        return 2.3 - 1.68 * smooth(0.05, 0.42, math.sin(a))
    gap = 0.075
    for a0, a1 in ((OUT_E + gap, OUT_W - gap), (OUT_W + gap, TAU + OUT_E - gap)):
        n = round((a1 - a0) * 17.5 / 1.7)
        points = [rim(a0 + (a1 - a0) * k / n, 1.55) for k in range(n + 1)]
        L.add(battlement(points, 0.7, tooth=0.32, rough=1.0, heights=[high(a0 + (a1 - a0) * (k + 0.5) / n) for k in range(n)]))
    for i, a in enumerate((4.712 - 0.175, 4.712 + 0.175, 5.29, 5.70, 4.13, 3.72, 6.03, 3.39, 0.25, math.pi - 0.25)):
        L.prop("tower%d" % (i % 3), *rim(a, 1.75))
    for a in (0.55, math.pi - 0.55, OUT_E - gap - 0.03, OUT_E + gap + 0.03, OUT_W - gap - 0.03, OUT_W + gap + 0.03, math.pi / 2 - 0.185, math.pi / 2 + 0.185):
        x, z = rim(a, 1.6)
        L.add([masonry(turned([(0.82, -0.05), (0.78, 0.30), (0.88, 0.36), (0.88, 0.50), (0.62, 0.50), (0.62, 0.40), (0.02, 0.40)], up(x, z), WALL, around=16), 0.6)])
        for k in range(8):
            t = TAU * k / 8
            L.add(place(box((0, 0, 0.55), (0.22, 0.30, 0.18), WALL, bevel=0.03, segments=1, edge=WALL_LIGHT), up(x + 0.76 * math.cos(t), z - 0.76 * math.sin(t)), (0, 0, t)))
    # low wooden gates: nobody goes out here
    for a in (OUT_E, OUT_W):
        p, q = rim(a - gap * 0.75, 1.55), rim(a + gap * 0.75, 1.55)
        turn = math.atan2(-(q[1] - p[1]), q[0] - p[0])
        L.add(place(planks(box((0, 0.02, 0.36), (math.dist(p, q), 0.10, 0.12), WOOD_DARK, bevel=0.02, segments=1)), up((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), (0, 0, turn)))
        for k in range(8):
            t = (k + 0.5) / 8
            L.add(place(planks(box((0, 0, 0.29), (0.27, 0.09, 0.5), WOOD if k % 2 else "#bb8248", bevel=0.02, segments=1, edge=WOOD_LIGHT)), up(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t), (0, 0, turn)))
    for k, (a, b) in enumerate(((4.80 - 0.62, 4.53 - 0.03), (4.90, 5.24), (3.76, 4.08), (5.34, 5.65))):
        L.add(bunting(rim(a, 1.12), rim(b, 1.12), 1.85, k))
    # two long banners between the northern towers
    for a, c in ((4.712 - 0.075, RED), (4.712 + 0.075, BLUE)):
        x, z = rim(a, 1.17)
        for size, colour, y in ((1.0, "#ffd04a", 0.0), (0.84, c, 0.03)):
            L.add(place(slab([(0, -0.72 * size), (0.42 * size, -0.42 * size), (0.42 * size, 0.72 * size), (-0.42 * size, 0.72 * size), (-0.42 * size, -0.42 * size)], -0.03 - y, 0.03, colour), up(x, z, 1.10)))
        L.add(ball(up(x, z + 0.07, 1.22), (0.17, 0.04, 0.17), CREAM, around=10, rings=5))
        L.add(stick(up(x - 0.55, z, 1.86), up(x + 0.55, z, 1.86), 0.04, WOOD_DARK, around=5))
    # bushes and flowers at the foot of the wall
    for k, a in enumerate((3.55, 3.95, 4.36, 5.06, 5.47, 5.86, 0.42, 0.70, 1.05, 1.28, 1.84, 2.12, 2.44, 2.72)):
        low = 0.05 < a < 3.1
        L.add(bush(*rim(a, 0.72 if not low else 0.62), 0.36 if low else 0.52, k))
    for k, a in enumerate((3.64, 3.84, 4.27, 5.13, 5.40, 5.95, 0.36, 0.62, 1.14, 1.98, 2.52, 2.80)):
        L.add(flowers(*rim(a, 0.6), 0.45, PETALS, 5, k, 0.30))


def main():
    L = Land("castle", {"sky": ["#6fc0ee", "#d6efc4"], "ground": "#ead3a4", "sun": "#fff1d8", "light": "#d3e0f2", "leaf": "#a6db68"})
    # the props first, every one in a scene of its own
    models = {"grass": lambda: blades(1.12, 64, 1.05, "#5c9c38", "#c4ea74", base="#6fae44"), "roses": lambda: bloom(["#ff4f92", "#ff8fc0", "#e8305c"], 1), "daisies": lambda: bloom(["#ffffff", "#ffb03a", "#ffffff"], 4),
              "tower0": lambda: tower(RED), "tower1": lambda: tower(BLUE), "tower2": lambda: tower(YELLOW), "gate": gate, "fountain": fountain, "forge": forge, "oak": lambda: tree(1.15, apples=False, seed=3)}
    for name, make in models.items():
        reset()
        L.save(name, make())
    models = {"stall_red": lambda: stall(RED, 1), "stall_yellow": lambda: stall("#ffa81c", 2), "stall_blue": lambda: stall(BLUE, 5), "tent_red": lambda: tent(1.25, 2.7, RED, RED), "tent_blue": lambda: tent(1.0, 2.2, BLUE, RED),
              "tent_yellow": lambda: tent(0.95, 2.0, "#ffbe3c", BLUE), "shed": shed, "grinder": grinder, "cart": lambda: haycart(moving=True), "cottage": cottage}
    for name, make in models.items():
        reset()
        L.save(name, make(), cut=False)
    reset()
    L.floor = floor() + moat()
    # paving
    L.add(paving(*MID, [(1.55, 2.05, 12), (2.05, 2.52, 16), (2.52, 2.98, 20, ["#fff6e2", "#fdeed2"])], SLAB))
    L.add(oval_paving())
    for k, (x, z) in enumerate(((-19.4, 0), (0, -12.6), (19.4, 0), (0, 12.6))):
        L.add(paving(x, z, [(0, 0.95, 6), (0.95, 1.75, 10), (1.75, 2.35, 16), (2.35, 2.65, 22, ["#f1e4c8", "#e9d9b8"])], ["#ddcaa6", "#d3bd97", "#e4d4b4"], seed=k))
    L.add(flagstones(230))
    # the fountain
    L.prop("fountain", *MID, fade=True)
    L.round(*MID, 1.6, 1.6)
    L.spring(*MID, 2.9)
    # the gates in the north and the south, their walls
    L.prop("gate", 0, -7.0, fade=True)
    L.prop("gate", 0, 8.45, fade=True)
    for s in (-1, 1):
        for z in (-7.0, 8.45):
            L.block(s * 1.72, z, 0.98, 1.0, 0, 2.2)
        for q in ([(s * 2.2, -7.0), (s * 3.9, -6.85), (s * 5.5, -6.2)], [(s * 2.2, 8.45), (s * 3.6, 8.3), (s * 5.0, 7.9)]):
            L.walls(q, 0.5, 1.1, battlement(q, 0.5, 1.1))
        # low walls beside the stone bridges
        q = [(s * 12.35, -2.35), (s * 12.1, -3.6), (s * 11.1, -4.9)]
        L.walls(q, 0.5, 1.0, battlement(q, 0.5, 1.0))
        stone_bridge(L, s)
    # the moat: water is left between the bridges
    ends = [TIP] + [q for s, w in CROSS for q in (s - w, s + w)] + [LONG - TIP]
    for a, b in zip(ends[::2], ends[1::2]):
        L.pond(strip(a, b, WIDE, WIDE, (a == TIP, b == LONG - TIP)))
    for s, w in CROSS[1:4]:
        L.add(drawbridge(s, w, 2.9 if w != 1.25 else 2.5))
    for s in (-1, 1):
        a, b = up(s * 1.32, 8.0, 1.75), up(s * 1.32, 5.95, 0.2)
        L.add(rope([a, b], 0.03, IRON, around=4, steps=1))
        L.add([ball(tuple(a[i] + (b[i] - a[i]) * (k + 0.5) / 12 for i in range(3)), (0.05, 0.09, 0.09) if k % 2 else (0.08, 0.05, 0.05), "#8494a8", "shine", around=6, rings=4) for k in range(12)])
    # the market
    for x, z, turn, name in ((-3.6, -5.7, 8, "red"), (3.6, -5.7, -8, "yellow"), (-7.6, -3.3, 28, "red"), (7.6, -3.3, -28, "blue"), (3.7, 4.85, -6, "red"), (17.0, -5.7, -28, "blue")):
        L.prop("stall_" + name, x, z, turn, fade=True)
        L.block(x, z, 2.3, 1.35, turn, 1.0)
    L.prop("shed", -17.0, -5.7, 28, fade=True)
    L.block(-17.0, -5.7, 2.3, 1.45, 28, 1.0)
    L.round(-7.7, 2.45, 0.75, 1.0, crate(-8.0, 2.6, 0.85, 12) + crate(-7.25, 2.75, 0.7, -14) + crate(-7.95, 2.55, 0.7, -8, low=0.85))
    static(L, 7.75, 2.5, 25, "hay")
    q = [(-5.0, 4.55), (-2.7, 5.05)]
    L.walls(q, 0.6, 1.0, battlement(q, 0.55, 0.55, tooth=0.12, rough=2.5))
    for k in range(3):
        L.add([place(o, up(-4.6 + 0.72 * k, 4.62 + 0.16 * k), (0, 0, -0.2)) for o in sack(0, 0, 0.72, 0.25 * (k - 1), color=SACKS[k])])
    for k in range(2):
        L.add([place(o, up(-4.25 + 0.72 * k, 4.70 + 0.16 * k), (0, 0, -0.2)) for o in sack(0, 0, 1.08, 0.2 - 0.4 * k, color=SACKS[2 - k])])
    # the smithy
    L.prop("forge", -11.5, -10.75, fade=True)
    L.block(-11.5, -10.75, 2.05, 1.7, 0, 1.6)
    L.round(-11.4, -7.5, 0.48, 0.9, anvil(-11.4, -7.5))
    L.prop("grinder", -9.6, -10.3, 14)
    L.round(-9.6, -10.3, 0.5, 1.0)
    L.block(-14.0, -9.35, 1.8, 0.55, 28, 1.0, rack(-14.0, -9.35, 28))
    L.round(-9.35, -11.6, 0.42, 1.0, barrel(-9.35, -11.6))
    q = [(-15.3, -7.9), (-13.7, -6.7)]
    L.walls(q, 0.24, 0.9, fence(q))
    # the tournament
    for name, x, z, r in (("tent_blue", 10.3, -10.95, 1.0), ("tent_red", 12.9, -9.85, 1.25), ("tent_yellow", 15.5, -8.0, 0.95)):
        L.prop(name, x, z, -12 if x > 11 else 0, fade=True)
        L.round(x, z, r * 1.02, 1.6)
    q = [(8.6, -8.0), (12.1, -6.7)]
    L.walls(q, 0.24, 0.9, lists_fence(*q))
    L.round(8.1, -12.0, 0.5, 1.1, target(8.1, -12.0))
    static(L, 5.3, -11.2, -35, "hay")
    # hay, barrels, sacks between the roads
    static(L, -12.1, 3.9, 30, "hay")
    p = (12.1, 3.9)
    L.round(*p, 0.95, 1.0, barrel(p[0] - 0.42, p[1] - 0.42, 0.44) + barrel(p[0] + 0.48, p[1] - 0.35, 0.42) + barrel(p[0] + 0.05, p[1] - 0.95, 0.40) + [place(o, up(p[0] + x, p[1] + z)) for x, z, s in ((-0.35, 0.42, 1.0), (0.45, 0.45, 1.1)) for o in sack(0, 0, 0.32, s, False)])
    static(L, -7.9, 10.5, 62, "sacks")
    L.round(-9.75, 10.35, 0.42, 1.0, barrel(-9.75, 10.35))
    L.round(5.1, 11.1, 0.6, 0.9, barrel(4.85, 11.0, 0.40, 0.9) + [place(o, up(5.5, 11.25)) for o in sack(0, 0, 0.32, 0.4, False)])
    # four places to hide: two gardens, two meadows
    for patch, (name, spots) in enumerate((("roses", [(-17.0 + 1.3 * i + 0.1 * j, 5.2 + 1.2 * j) for j in range(3) for i in range(-1, 2)]), ("daisies", [(17.0 - 1.3 * i - 0.1 * j, 5.2 + 1.2 * j) for j in range(3) for i in range(-1, 2)]),
                                           ("grass", [(-7.7 + 1.25 * i, -11.9 + 1.2 * j) for j in range(2) for i in range(4)]), ("grass", [(7.0 + 1.25 * i, 10.2 + 1.2 * j) for j in range(2) for i in range(4)]))):
        L.hide([q for q in spots if outside(*q) < -0.55], name, 1.0, patch + 1)
    for s in (-1, 1):
        for q in ([(s * 17.8, 3.7), (s * 15.6, 3.75)], [(s * 14.6, 5.0), (s * 14.4, 7.2)]):
            L.walls(q, 0.24, 0.9, fence(q))
    q = [(7.2, 9.0), (10.0, 8.7)]
    L.walls(q, 0.24, 0.9, fence(q))
    for x, z, c in ((-12.9, -3.0, 6), (12.9, -2.8, 6), (-8.0, -5.2, 5), (8.3, -5.2, 5), (-4.6, -7.6, 6), (4.6, -7.7, 6), (-3.4, 9.0, 7), (3.4, 9.0, 7), (-10.6, 5.9, 6), (10.5, 5.9, 6), (-12.6, 2.4, 5), (3.6, -12.2, 5), (-10.8, 11.2, 6), (6.0, 12.2, 5), (17.0, -8.0, 5), (-16.4, -8.2, 5)):
        L.add(flowers(x, z, 0.6, PETALS, c, round(x)))
    for x, z, r in ((-5.0, -8.1, 0.42), (5.2, -7.6, 0.45)):
        L.add(bush(x, z, r, 3))
        L.round(x, z, r + 0.1, 0.5)
    outer_wall(L)
    for x, z, s in ((-24.6, -8.6, 1.3), (-26.6, -4.0, 1.2), (24.8, -8.4, 1.3), (26.8, -4.4, 1.2), (-6.6, -18.6, 1.2), (9.6, -18.2, 1.35), (-15.5, -16.0, 1.2), (17.2, -15.4, 1.2), (-25.6, 7.4, 1.3), (25.6, 7.6, 1.3), (-23.0, 11.6, 1.2), (23.2, 11.4, 1.2), (-9.6, 18.8, 1.2), (8.6, 19.0, 1.2), (-2.2, -20.0, 1.2), (21.0, -13.0, 1.3), (-20.5, -13.4, 1.3)):
        L.prop("oak", x, z, scale=s)
    for x, z, t, s in ((-11.0, -19.2, 12, 1.2), (4.2, -19.6, -8, 1.2), (13.6, -18.6, -16, 1.15), (-27.5, 0.8, 35, 1.2), (27.6, 1.4, -35, 1.2)):
        L.prop("cottage", x, z, t, s)
    rnd = random.Random(12)
    spots = [(rnd.uniform(-20, 20), rnd.uniform(-13.4, 13.4)) for _ in range(420)]
    L.add(grass_tufts([q for q in spots if outside(*q) < 0 and kind(*q) == "grass"][:70], "#8fcb4c"))
    # two hay carts go round the square
    path = [(MID[0] + 4.95 * math.cos(TAU * k / 32), MID[1] + 3.72 * math.sin(TAU * k / 32)) for k in range(32)]
    for k in range(2):
        L.mover(path, 0.85, 1.3, 1.4, "cart", k / 2, roll=False)
    L.write()


def oval_paving():
    """The rest of the square, out to its oval edge."""
    rnd = random.Random(8)
    out = []
    rows = 5
    for i in range(rows):
        def at(t, a):
            return MID[0] + (3.02 + (6.4 - 3.02) * t) * math.cos(a), MID[1] + (3.02 + (6.4 * 0.72 - 3.02) * t) * math.sin(a)
        t0, t1, count = i / rows, (i + 1) / rows, 24 + 5 * i
        for k in range(count):
            a0, a1 = (TAU * (k + t + 0.5 * (i % 2)) / count for t in (0, 1))
            m = (a0 + a1) / 2
            out.append(([at(t1, a0), at(t1, m), at(t1, a1), at(t0, a1), at(t0, m), at(t0, a0)], rnd.choice(SLAB)))
    return tiles(out)


def static(L, x, z, turn, load):
    """A cart that stands."""
    L.block(x, z, 1.35, 1.65, turn, 1.1, [place(o, up(x, z), (0, 0, math.radians(turn))) for o in haycart(load)])


if __name__ == "__main__":
    main()
