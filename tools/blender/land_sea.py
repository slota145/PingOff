"""The bottom of the sea (docs/references/battle_map_sea.jpg): a map of the snowball battle, see land_kit.py. An open shell with a pearl in the
middle, vents whose bubbles throw to the other side, ruins, a deep trench with two bridges; a turtle and a crab go round the whole map.
tools/blender/build.sh land_sea.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from land_kit import *  # noqa: E402,F401,F403
from furniture_kit import fish  # noqa: E402

SAND, SAND_LIGHT, SAND_DARK = "#efcb8c", "#fae0a8", "#dba766"
CLIFF, CLIFF_LIGHT, CLIFF_DARK = "#5d93ad", "#8fc3cc", "#35648a"
TEAL, MOSS, MOSS_LIGHT = "#62bfb4", "#8fcb6c", "#c6df83"
PAVE, PAVE_LIGHT, PAVE_DARK = "#dccba4", "#f3e8c8", "#a8977c"
WEED, WEED_LIGHT, WEED_DARK = "#4cad45", "#a5e25c", "#1f7a4e"
CORAL, PINK, VIOLET, YELLOW, ORANGE, RED = "#f4695a", "#f27aa8", "#a673dc", "#f2be42", "#f58a35", "#ea4f45"
BLUE = "#3aaed2"

SHELL = (0.0, -0.8)
VENTS = [((0.0, -7.0), (0.0, 3.0)), ((-9.6, -0.2), (4.0, 1.6)), ((9.6, -0.2), (-4.0, 1.6)), ((0.0, 8.2), (0.0, -4.4))]
STAGES = [(-19.4, 0.0), (0.0, -12.6), (19.4, 0.0), (0.0, 12.6)]
RUIN, RUIN_HALF = (-7.6, -5.2), 2.4  # a square standing on its corner
MIDDLE = curve([px(985, 730), px(1030, 630), px(1130, 560), px(1290, 535), px(1450, 560), px(1550, 640), px(1580, 730), px(1520, 800), px(1430, 850), px(1290, 868), px(1130, 850), px(1030, 805)])
DUNES = [MIDDLE, curve([px(1400, 420), px(1480, 370), px(1600, 380), px(1690, 430), px(1690, 490), px(1600, 535), px(1480, 530), px(1405, 480)]),
         curve([px(1700, 560), px(1760, 480), px(1890, 450), px(2030, 490), px(2070, 570), px(2010, 625), px(1880, 640), px(1760, 625)]),
         curve([px(440, 930), px(500, 880), px(620, 890), px(730, 960), px(730, 1040), px(640, 1075), px(510, 1060), px(450, 1000)]),
         curve([px(900, 1140), px(955, 1075), px(1075, 1070), px(1165, 1130), px(1145, 1215), px(1010, 1235), px(915, 1195)]),
         curve([px(1770, 1080), px(1860, 1000), px(2010, 990), px(2100, 1050), px(2090, 1120), px(1960, 1160), px(1820, 1140)])]
RIFT = [(-12.2, 1.5), (-10.3, 2.15), (-8.6, 3.2), (-6.6, 4.1), (-3.4, 4.9), (0.0, 5.3), (3.4, 4.9), (6.6, 4.1), (8.6, 3.2), (10.3, 2.15), (12.2, 1.5)]
BRIDGES = [((-5.75, 2.35), (-7.5, 5.95), 2.7), ((5.75, 2.35), (7.5, 5.95), 2.7)]
# the round way of the turtle and the crab
ROAD = curve([(-16.0, 0), (-15.5, -3.4), (-13.6, -6.5), (-10.9, -9.0), (-7.6, -10.2), (-4, -10.0), (0, -9.4), (4.2, -9.7), (8.2, -9.2), (12, -7.6), (15, -4.2), (16, 0), (15.6, 3.6), (14.4, 7.2), (11.8, 9.3), (8.2, 10.2), (4, 10.4),
              (0, 10.1), (-4, 10.4), (-8.4, 10.0), (-12.2, 8.7), (-15.2, 6.2), (-16.1, 3.2)], 1.6)


def away(line, k):
    """The direction (x, z) out of a closed line at its point k; the line must come from turning()."""
    n = len(line)
    d = np.array(line[(k + 1) % n]) - np.array(line[k - 1])
    d /= max(np.linalg.norm(d), 1e-6)
    return np.array((d[1], -d[0]))


def turning(line):
    """The points in the order in which away() points outwards."""
    return line if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(line, line[1:] + line[:1])) > 0 else line[::-1]


def band(line, half):
    """A closed line round an open one; half(t) = half its width."""
    p = [np.array(q) for q in line]
    left, right = [], []
    for k, q in enumerate(p):
        d = p[min(k + 1, len(p) - 1)] - p[max(k - 1, 0)]
        d /= np.linalg.norm(d)
        n, w = np.array((-d[1], d[0])), half(k / (len(p) - 1))
        left.append(tuple(map(float, q + n * w)))
        right.append(tuple(map(float, q - n * w)))
    return turning(left + right[::-1])


TRENCH = band(curve(RIFT, 0.7, closed=False), lambda t: (0.95 + 0.10 * math.sin(t * 31)) * smooth(-0.05, 0.10, t) * smooth(1.05, 0.90, t))
PLAZA = [(RUIN[0] + (RUIN_HALF + 0.45) * 1.4142 * a, RUIN[1] + (RUIN_HALF + 0.45) * 1.4142 * b) for a, b in ((-1, 0), (0, -1), (1, 0), (0, 1))]
PLAZA = [tuple(np.array(a) + (np.array(b) - np.array(a)) * k / 6) for a, b in zip(PLAZA, PLAZA[1:] + PLAZA[:1]) for k in range(6)]


def kind(x, z):
    if inside(x, z, TRENCH):
        return "deep"
    if inside(x, z, PLAZA):
        return "pave"
    return "dune" if any(inside(x, z, q) for q in DUNES) else "sand"


def sea_blue(x, z, c):
    """Everything far away gets blue."""
    far = outside(x, z)
    return mix(mix(c, "#58c0cf", 0.85 * smooth(1.5, 7.5, far)), BLUE, smooth(6, 22, far))


def floor():
    def sand(x, z):
        c = mix(SAND_LIGHT, SAND, 0.45 + 0.6 * noise(x * 0.7, z * 0.9))
        return sea_blue(x, z, mix(c, SAND_DARK, 0.35 * smooth(0.45, 0.9, noise(x * 0.5 + 9, z * 0.6))))

    def dune(x, z):
        near = min(to_line(x, z, q) for q in DUNES if inside(x, z, q)) if any(inside(x, z, q) for q in DUNES) else 0.0
        return mix(mix(SAND, SAND_DARK, 0.42), mix(SAND, SAND_DARK, 0.10), smooth(0.0, 1.1, near))
    parts = ground(kind, {"sand": (0.0, sand), "dune": (0.055, dune, "#d2a462"), "pave": (0.05, lambda x, z: mix(PAVE_DARK, "#8fae7a", 0.35 + 0.5 * noise(x * 2, z * 2)), PAVE_DARK), "deep": (None, None)}, DUNES + [TRENCH, PLAZA])
    return parts + trench()


def trench():
    """A crack: a border of sand, walls of dark rock, blue at the bottom. No water: everything here is under it."""
    n = len(TRENCH)
    rows = ((0.0, 0.0, "#e2bf82"), (0.03, -0.30, "#b98a5a"), (0.12, -0.36, "#80746f"), (0.06, -0.42, "#4a93b6"), (0.16, -0.95, "#2b6795"), (0.30, -1.7, "#174a7c"))
    v = []
    for r, (inn, h, _colour) in enumerate(rows):
        for k, (x, z) in enumerate(TRENCH):
            d = away(TRENCH, k)
            j = (0.10 * math.sin(k * 2.1 + r) + 0.06 * math.sin(k * 5.3)) * (r > 1)
            v.append(up(x - d[0] * (inn + j), z - d[1] * (inn + j), h + (0.02 * noise(x, z) if r == 0 else 0.0)))
    f = [(r * n + k, r * n + (k + 1) % n, (r + 1) * n + (k + 1) % n, (r + 1) * n + k) for r in range(len(rows) - 1) for k in range(n)]
    o = mesh_of("crack", v, f, look("#ffffff"))
    # the sides look into the crack
    m = np.mean([np.dot(np.array(p.normal)[:2], (away(TRENCH, p.index % n)[0], -away(TRENCH, p.index % n)[1])) for p in o.data.polygons])
    if m > 0:
        o.data.flip_normals()
    for p in o.data.polygons:
        p.use_smooth = False
    of = [mix(q[2], q[2], 0) for q in rows]
    heights = [q[1] for q in rows]
    dye(o, lambda p, m, _c: mix(of_height(p.z, heights, of), "#7cc6dc", 0.10 + 0.10 * math.sin(3.1 * p.x)) if p.z < -0.40 else of_height(p.z, heights, of))
    low = mesh_of("bottom", [up(x, z, -1.6) for x, z in TRENCH], [tuple(range(n))], look("#174a7c"))
    if low.data.polygons[0].normal.z < 0:
        low.data.flip_normals()
    return [o, dye(low)]


def of_height(z, heights, colours):
    for a, b, p, q in zip(heights, heights[1:], colours, colours[1:]):
        if z >= b:
            return mix(q, p, (z - b) / max(a - b, 1e-6))
    return colours[-1]


def ledge(line, high, seed=0, fine=0.62, pale=lambda x, z, c: c):
    """A flat rock with steep blue sides and soft weeds on it. high(x, z) = how high."""
    line = turning(line)
    n, rnd = len(line), random.Random(seed)
    jag = [rnd.uniform(-0.10, 0.12) for _k in line]
    rows = ((0.16, 0.0), (0.02, 0.42), (0.13, 0.80), (0.05, 0.95), (-0.14, 1.0))
    v = []
    for r, (out, h) in enumerate(rows):
        for k, (x, z) in enumerate(line):
            d, q = away(line, k), out + jag[(k + 3 * r) % n] * (0.4 if r in (0, 4) else 1.0)
            v.append(up(x + d[0] * q, z + d[1] * q, h * high(x, z)))
    f = [(r * n + (k + 1) % n, r * n + k, (r + 1) * n + k, (r + 1) * n + (k + 1) % n) for r in range(len(rows) - 1) for k in range(n)]
    o = mesh_of("cliff", v, f, look(CLIFF))
    if np.mean([p.normal.x * away(line, p.index % n)[0] - p.normal.y * away(line, p.index % n)[1] for p in o.data.polygons]) < 0:
        o.data.flip_normals()
    for p in o.data.polygons:
        p.use_smooth = p.index >= 2 * n
    parts = [dye(o, lambda p, m, c: pale(p.x, -p.y, mix(mix(CLIFF_DARK, CLIFF, smooth(-0.1, 0.75, p.z / high(p.x, -p.y))), mix(CLIFF_LIGHT, TEAL, 0.5), 0.9 * smooth(0.80, 0.97, p.z / high(p.x, -p.y)) + 0.22 * smooth(0.0, 0.9, math.sin(3.7 * p.x + 2.3 * p.y)) * (m.z < 0.6))))]
    edge = [(q[0], -q[1]) for q in v[-n:]]
    xs, zs = [q[0] for q in edge], [q[1] for q in edge]
    points = [Vector(q) for q in edge]
    for i in range(int((max(xs) - min(xs)) / fine) + 1):
        for j in range(int((max(zs) - min(zs)) / fine) + 1):
            x, z = min(xs) + fine * (i + 0.5 * (j % 2)), min(zs) + fine * j
            if inside(x, z, edge) and to_line(x, z, edge) > 0.3 * fine:
                points.append(Vector((x, z)))
    p2, _e, faces, *_rest = delaunay_2d_cdt(points, [(k, (k + 1) % n) for k in range(n)], [], 0, 1e-5)
    keep = [q for q in faces if inside(*(sum((p2[k] for k in q), Vector((0, 0))) / 3), edge)]
    o = mesh_of("top", [up(q.x, q.y, high(q.x, q.y) + (0.03 + 0.05 * noise(q.x * 1.3, q.y * 1.3) if k >= n else 0.0)) for k, q in enumerate(p2)], keep, look(TEAL))
    if sum(p.normal.z for p in o.data.polygons) < 0:
        o.data.flip_normals()

    def top(p, m, c):
        x, z = p.x, -p.y
        return pale(x, z, mix(mix(TEAL, "#9adfcb", 0.5 + 0.6 * noise(x * 1.1, z)), "#4a9fae", 0.7 * smooth(0.3, 0.8, noise(x * 1.6 + 4, z * 1.4))))
    parts.append(dye(o, top))
    return parts


# --- what grows ---

def coral(x, z, s, color, low=0.0, seed=1):
    """A little tree with round fingers, flat to the camera."""
    rnd = random.Random(seed)
    parts = []

    def shade(p, n, c):
        return mix(mix(color, "#8a2a5a", 0.35 * smooth(0.5, 0.0, p.z)), "#ffffff", 0.04 + 0.26 * smooth(0.5, 1.4, p.z) * max(0.0, 0.4 + n.z))

    def finger(a, b, r0, r1):
        parts.append(stick(a, b, r0, color, around=6, end=r1))
        parts.append(ball(b, r1 * 1.12, color, around=6, rings=4))
    for k in range(4):
        t = (-0.95, -0.32, 0.30, 0.92)[k] + rnd.uniform(-0.1, 0.1)
        y = rnd.uniform(-0.16, 0.16)
        a, long = (0.05 * t, 0, 0.05), rnd.uniform(0.95, 1.25) - 0.25 * abs(t)
        m = (0.40 * math.sin(t), y, 0.12 + 0.52 * long * math.cos(t * 0.8))
        b = (0.78 * math.sin(t), y * 1.6, 0.12 + 1.12 * long * math.cos(t * 0.6))
        parts.append(stick(a, m, 0.17, color, around=6, end=0.13))
        finger(m, b, 0.13, 0.10)
        for side in (-1, 1):
            q = tuple(m[i] + (b[i] - m[i]) * (0.15 if side == 1 else 0.45) for i in range(3))
            finger(q, (q[0] + side * rnd.uniform(0.16, 0.24), q[1], q[2] + rnd.uniform(0.24, 0.36)), 0.095, 0.08)
    return [place(size(dye(o, shade), s), up(x, z, low)) for o in parts]


def size(o, s):
    for p in o.data.vertices:
        p.co *= s
    return o


def tubes(x, z, s, color, low=0.0, seed=1, count=6):
    """Sponges like pipes, dark inside."""
    rnd = random.Random(seed)
    parts = []
    for k in range(count):
        a, q = TAU * k / (count - 1) + 0.5, 0.0 if k == 0 else rnd.uniform(0.34, 0.46)
        r, h = rnd.uniform(0.17, 0.22), 1.05 if k == 0 else rnd.uniform(0.45, 0.85)
        o = turned([(r * 0.72, -0.05), (r * 0.85, h * 0.6), (r * 1.08, h * 0.93), (r * 1.0, h), (r * 0.72, h), (r * 0.60, h * 0.80), (0.01, h * 0.78)], (0, 0, 0), color, around=10, sharp=80)
        dye(o, lambda p, n, c, r=r, h=h: mix(color, "#5a1f3a", 0.72) if math.hypot(p.x, p.y) < r * 0.70 and p.z > h * 0.7 else mix(mix(color, "#6a2a5a", 0.35 * smooth(0.4, 0.0, p.z)), "#ffffff", 0.40 * smooth(0.8, 1.0, p.z / h)))
        place(o, (q * math.cos(a), q * math.sin(a), 0), (-0.30 * math.sin(a) * (q > 0), 0.30 * math.cos(a) * (q > 0), 0))
        parts.append(place(size(o, s), up(x, z, low)))
    return parts


def bloom(x, z, s, color, low=0.0, seed=1, count=26):
    """A round coral of many fat fingers."""
    parts = [dye(blob("heart", (0.40, 0.36, 0.30), (0, 0, 0.12), look(color), around=9, rings=5), lambda p, n, c: mix(color, "#5a2050", 0.45))]
    for k in range(count):
        t = 1.35 * math.sqrt((k + 0.4) / count)
        a = k * 2.39996
        d = np.array((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)))
        o = ball((0, 0, 0), (0.085, 0.085, 0.21), color, around=6, rings=4)
        dye(o, lambda p, n, c: mix(mix(color, "#6a2050", 0.30 * smooth(0.05, -0.2, p.z)), "#ffffff", 0.45 * smooth(0.02, 0.2, p.z)))
        parts.append(place(o, tuple(d * 0.42 + np.array((0, 0, 0.13))), (0, t, a)))
    return [place(size(dye(o), s), up(x, z, low)) for o in parts]


def leaves(roots, high, wide, seed, low_color, top_color, steps=3):
    """Long wavy leaves that stand up, one mesh."""
    rnd = random.Random(seed)
    v, f = [], []
    for x, y, grow in roots:
        h, own, w = high * grow * rnd.uniform(0.82, 1.15), rnd.uniform(0, TAU), wide * rnd.uniform(0.85, 1.15)
        t0 = rnd.uniform(-0.5, 0.5)
        dx, dy = math.cos(t0), math.sin(t0)
        lx, ly = rnd.uniform(-0.18, 0.18) * high, rnd.uniform(-0.10, 0.06) * high
        n = len(v)
        for k in range(steps + 1):
            t = k / steps * (1 - 0.35 / steps)
            q = 0.10 * high ** 0.5 * math.sin(own + t * 5.2) * (0.3 + t)
            r = w * (0.75 + 0.6 * math.sin(math.pi * min(1, t * 1.25 + 0.08))) * 0.72
            v += [(x + lx * t + q - r * dx, y + ly * t - r * dy, h * t), (x + lx * t + q + r * dx, y + ly * t + r * dy, h * t)]
        v.append((x + lx + 0.10 * high ** 0.5 * math.sin(own + 5.2) * 1.3, y + ly, h))
        f += [(n + 2 * k, n + 2 * k + 1, n + 2 * k + 3, n + 2 * k + 2) for k in range(steps)] + [(n + 2 * steps, n + 2 * steps + 1, n + 2 * steps + 2)]
    o = mesh_of("leaves", v, f, look(low_color))
    for p in o.data.polygons:
        if p.normal.y > 0:
            p.flip()
    o.data.update()
    o.data.use_auto_smooth = True
    o.data.normals_split_custom_set_from_vertices([Vector((p.co.x * 0.25, p.co.y * 0.25 - 0.35, 1)).normalized() for p in o.data.vertices])
    return dye(o, lambda p, n, c: mix(mix(low_color, WEED_DARK, 0.6 * smooth(0.3, 0.0, p.z / high)), top_color, smooth(0.15, 1.0, p.z / high)))


def clump(r=1.12, count=36, high=1.12):
    """Seaweed to hide in."""
    roots = []
    for i in range(count):
        q, a = r * 0.92 * math.sqrt((i + 0.5) / count), i * 2.39996
        roots.append((q * math.cos(a), q * math.sin(a), 1.0 - 0.18 * (q / r) ** 2))
    disc = mesh_of("spot", [(1.0 * r * math.cos(TAU * k / 14), 0.92 * r * math.sin(TAU * k / 14), 0.075) for k in range(14)], [tuple(range(14))], look("#6fae5a"))
    return [leaves(roots, high, 0.095, 5, WEED, WEED_LIGHT), dye(disc)]


def kelp(x, z, s, low=0.0, seed=1, count=8):
    rnd = random.Random(seed)
    roots = [(0.36 * (k - (count - 1) / 2) / count * 2 + rnd.uniform(-0.05, 0.05), rnd.uniform(-0.15, 0.15), 1.0 - 0.45 * abs(k - (count - 1) / 2) / count * 2) for k in range(count)]
    return [place(size(leaves(roots, 1.65, 0.075, seed, "#3f9f48", "#a2e25a", 6), s), up(x, z, low))]


# --- small things on the sand ---

def star(x, z, r, color=CORAL, low=0.03, seed=0):
    v, f = [(0, 0, 0.26 * r)], []
    for i in range(20):
        a = TAU * i / 20
        q = r * (0.40, 0.72, 1.0, 0.72)[i % 4]
        v.append((q * math.cos(a + (0.13 if i % 4 == 1 else -0.13 if i % 4 == 3 else 0)), q * math.sin(a + (0.13 if i % 4 == 1 else -0.13 if i % 4 == 3 else 0)), 0.02))
        f.append((0, i + 1, (i + 1) % 20 + 1))
    n = len(v)
    for i in range(5):
        a = TAU * (4 * i + 2) / 20
        v.append((0.62 * r * math.cos(a), 0.62 * r * math.sin(a), 0.20 * r))
        k = 4 * i + 3
        f = [q for q in f if k not in q]
        f += [(0, k - 1, n + i), (k - 1, k, n + i), (k, k + 1, n + i), (k + 1, 0, n + i)]
    o = mesh_of("star", v, f, look(color))
    if sum(p.normal.z for p in o.data.polygons) < 0:
        o.data.flip_normals()
    dye(o, lambda p, m, c: mix(mix(c, "#a02a2a", 0.30 * smooth(0.06, 0.0, p.z)), "#ffffff", 0.38 * smooth(0.10 * r, 0.26 * r, p.z)))
    return [place(o, up(x, z, low), (0, 0, seed * 1.3))]


def scallop(x, z, r, color=PINK, low=0.03, turn=0.0):
    """A small shell that lies on the sand, its ribs to the camera."""
    n = 15
    v = [(0, 0.62 * r, 0.06 * r)]
    for q in (0.55, 1.0):
        for i in range(n):
            a = math.radians(-18 + 216 * i / (n - 1))
            w = q * r * (1.0 + (0.05 if i % 2 else -0.06) * q)
            v.append((w * math.cos(a) * 1.05, 0.30 * r - w * math.sin(a) * 0.95 + (0.2 * r * (1 - q)), (0.42 if q < 1 else 0.02) * r + (0.05 * r if i % 2 else 0)))
    f = [(0, i, i + 1) for i in range(1, n)] + [(i, n + i, n + i + 1, i + 1) for i in range(1, n)]
    o = mesh_of("scallop", v, f, look(color))
    for p in o.data.polygons:
        if p.normal.z < 0:
            p.flip()
    i_of = lambda p: round((math.degrees(math.atan2(0.30 * r - p.y, p.x)) + 18) / 216 * (n - 1))  # noqa: E731
    dye(o, lambda p, m, c: mix(c, "#ffffff", (0.62 if i_of(p) % 2 else 0.14) if math.hypot(p.x, p.y - 0.62 * r) > 0.1 * r else 0.0))
    return [place(o, up(x, z, low), (0.25, 0, turn))]


def pebble(x, z, r, color="#8fb3bd", low=0.0):
    return [place(dye(blob("pebble", (r, r * 0.8, r * 0.45), (0, 0, 0.1 * r), look(color), around=8, rings=5), lambda p, n, c: mix(mix(c, CLIFF_DARK, 0.35 * max(0.0, 0.3 - n.z)), "#ffffff", 0.35 * max(0.0, n.z))), up(x, z, low))]


def snail(x, z, r, color="#eec27c", low=0.0, turn=0.0):
    """A round snail shell that shows its spiral."""
    line, radii = [], []
    for k in range(34):
        t = k / 33
        a = 2.15 * TAU * t - 0.6
        q = 0.60 * r * (1 - t) ** 0.85
        line.append((q * math.cos(a), -0.12 * r * t, r * 0.95 + q * math.sin(a)))
        radii.append(r * (0.42 * (1 - t) ** 0.8 + 0.05))
    o = tube_of(line, radii, color)
    dye(o, lambda p, n, c: mix(mix(c, "#a8663a", 0.55 * (math.sin(9 * math.atan2(p.z - r * 0.95, p.x)) > 0.55) + 0.25 * max(0.0, -n.z)), "#fff6dc", 0.45 * max(0.0, n.z)))
    return [place(o, up(x, z, low), (-0.15, 0, turn))]


def tube_of(line, radii, color, around=9):
    return shapes.tube("spiral", line, radii, look(color), around=around, up=(0, 1, 0))


def boulder(x, z, r, high=0.8, seed=0):
    """Blue-grey rock with weeds on its head."""
    return [rock(x, z, r, high, "#7fa3b4", seed, moss=tone(TEAL, CLIFF_LIGHT, 0.5))]


def slabs(x, z, seed=0):
    """Old flat stones in the sand."""
    rnd = random.Random(seed)
    out = []
    for i in range(-2, 3):
        for j in range(-1, 2):
            if (abs(i) == 2 and j and rnd.random() < 0.75):
                continue
            w, d = rnd.uniform(0.60, 0.80), rnd.uniform(0.50, 0.62)
            o = box((0, 0, 0.0), (w, d, 0.09), "#8cc4bd", bevel=0.03, segments=1, edge="#b5dcd0")
            dye(o, lambda p, n, c, t=rnd.uniform(0, 0.35): mix(c, "#6fa9a8", t))
            out.append(place(o, up(x + 0.86 * i + 0.30 * j, z + 0.66 * j - 0.16 * i, 0.03), (0, 0, 0.18 + rnd.uniform(-0.08, 0.08))))
    return out


def swirl(points, wide, color="#fce8bb"):
    """A light line that the water drew into the sand."""
    line = curve(points, 0.8, closed=False)
    v, f = [], []
    for k, (x, z) in enumerate(line):
        a, b = np.array(line[max(k - 1, 0)]), np.array(line[min(k + 1, len(line) - 1)])
        d = (b - a) / np.linalg.norm(b - a)
        w = wide * math.sin(math.pi * k / (len(line) - 1)) ** 0.7 / 2 + 0.004
        for s in (-1, 1):
            q = (x - d[1] * w * s, z + d[0] * w * s)
            v.append(up(*q, 0.02 * noise(*q) + 0.017))
    f = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(line) - 1)]
    o = mesh_of("swirl", v, f, look(color))
    for p in o.data.polygons:
        if p.normal.z < 0:
            p.flip()
    return dye(o)


# --- what people made ---

def rings(x, z, tiles, color, light, dark, height=0.07, seed=0):
    """A round floor of stones: tiles = [(inner radius, outer radius, how many)]."""
    rnd = random.Random(seed)
    big = max(q[1] for q in tiles)
    parts = [place(dye(turned([(big + 0.03, -0.02), (big + 0.03, height - 0.018), (0.01, height - 0.018)], (0, 0, 0), dark, around=36)), up(x, z))]
    v, f, c = [], [], []
    for r0, r1, n in tiles:
        own = rnd.uniform(0, 1)
        for k in range(n):
            t = rnd.uniform(0.0, 1.0)
            m = max(1, round(TAU * r1 / n / 0.7))
            gap0, gap1 = 0.022 / max(r0, 0.3), 0.022 / r1
            a0, a1 = TAU * (k + own) / n, TAU * (k + 1 + own) / n
            b = len(v)
            for i in range(m + 1):
                for r, g, h in ((r0 + 0.022, gap0, height), (r1 - 0.022, gap1, height), (r1 - 0.0, gap1 * 0.3, 0.0)):
                    a = a0 + g + (a1 - a0 - 2 * g) * i / m
                    v.append((r * math.cos(a), r * math.sin(a), h))
                    c.append(t)
            for i in range(m):
                f += [(b + 3 * i, b + 3 * i + 1, b + 3 * i + 4, b + 3 * i + 3), (b + 3 * i + 1, b + 3 * i + 2, b + 3 * i + 5, b + 3 * i + 4)]
    o = mesh_of("tiles", v, f, look(color))
    for p in o.data.polygons:
        if p.normal.z < 0:
            p.flip()
        p.use_smooth = False
    me = o.data
    layer = me.color_attributes.new("Color", "BYTE_COLOR", "CORNER")
    for p in me.polygons:
        for k in p.loop_indices:
            q = c[me.loops[k].vertex_index]
            layer.data[k].color = (*(mix(mix(color, light, q), dark, 0.0 if p.normal.z > 0.9 else 0.35)), 1.0)
    spare = dye(box((0, 0, -1), (0.01,) * 3, color, bevel=0))  # brings the material of the game
    me.materials.clear()
    me.materials.append(spare.data.materials[0])
    parts.append(place(o, up(x, z)))
    return parts + [spare]


def worn(p, n, c, seed=0.0):
    """Old light stone: darker below, green here and there."""
    q = mix(mix(c, PAVE_DARK, 0.50 * max(0.0, 0.4 - n.z)), PAVE_LIGHT, 0.55 * max(0.0, n.z))
    return mix(q, "#86b48c", 0.55 * smooth(0.25, 0.7, noise(p.x * 2.3 + seed, p.y * 2.1 + p.z * 1.7)))


def column(high, top=True, seed=0.0, r=0.31):
    """With its foot; top = the square head, else it is broken off."""
    parts = [box((0, 0, 0.12), (0.92, 0.92, 0.26), PAVE, bevel=0.04, segments=1, edge=PAVE_LIGHT)]
    parts.append(turned([(r * 1.32, 0.24), (r * 1.36, 0.31), (r * 1.12, 0.40), (r, 0.46)], (0, 0, 0), PAVE, around=16))
    n, m = 20, 5
    v, end = [], high - (0.40 if top else 0.0)
    for i in range(m + 1):
        for k in range(n):
            a = TAU * k / n
            q = r * (1.0 - 0.10 * i / m) * (1.0 if k % 2 else 0.90)
            h = 0.44 + (end - 0.44) * i / m + (0.0 if top or i < m else 0.17 * math.cos(a + 2 + seed) + 0.04 * (k % 3 == 0))
            v.append((q * math.cos(a), q * math.sin(a), h))
    v.append((0, 0, end + (0 if top else 0.02)))
    f = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(m) for k in range(n)] + [(m * n + k, m * n + (k + 1) % n, len(v) - 1) for k in range(n)]
    o = mesh_of("shaft", v, f, look(PAVE_LIGHT))
    for p in o.data.polygons:
        p.use_smooth = False
    parts.append(dye(o, lambda p, m_, c: mix(worn(p, m_, c, seed), PAVE_DARK, 0.30 * (math.hypot(p.x, p.y) < r * 0.93 and m_.z < 0.6))))
    if top:
        parts.append(turned([(r * 0.92, high - 0.42), (r * 1.25, high - 0.30), (r * 1.25, high - 0.22)], (0, 0, 0), PAVE, around=16))
        parts.append(box((0, 0, high - 0.11), (0.90, 0.90, 0.24), PAVE_LIGHT, bevel=0.04, segments=1, edge="#f6f0dc"))
    return [dye(q, lambda p, m_, c: worn(p, m_, c, seed)) for q in parts]


def masonry(p, q, high, seed=0):
    """A wall of blocks from p to q that fell down on one side: high(t) = how many rows stay at that place."""
    a, b, rnd = np.array(p, float), np.array(q, float), random.Random(seed)
    long, row = float(np.linalg.norm(b - a)), 0.32
    turn = math.atan2(-(b - a)[1], (b - a)[0])
    parts = []
    for r in range(6):
        n = max(1, round(long / 0.62))
        for k in range(n + r % 2):
            x0, x1 = max(0.0, (k - 0.5 * (r % 2)) / n), min(1.0, (k + 1 - 0.5 * (r % 2)) / n)
            if high((x0 + x1) / 2) < r + 0.5:
                continue
            o = box((0, 0, 0), ((x1 - x0) * long - 0.02, 0.50 - 0.02 * (r % 2), row - 0.02), PAVE, bevel=0.035, segments=1, edge=PAVE_LIGHT)
            dye(o, lambda w, m, c, s=rnd.uniform(0, 9), t=rnd.uniform(0, 0.3): mix(worn(w, m, c, s), PAVE_DARK, t))
            m = a + (b - a) * (x0 + x1) / 2
            parts.append(place(o, up(float(m[0]), float(m[1]), row * (r + 0.5)), (0, 0, turn + rnd.uniform(-0.02, 0.02))))
    return parts


def ruins(L):
    """The square: a gate at the left, walls that fell down, columns whole and broken. Its near sides are open."""
    s = RUIN_HALF

    def at(u, v):  # u to the lower right, v to the upper right, -1..1
        return (RUIN[0] + (u + v) * s * 0.7071, RUIN[1] + (u - v) * s * 0.7071)
    rnd = random.Random(4)
    n = 6
    for i in range(n):
        for j in range(n):
            if rnd.random() < 0.07:
                continue
            w = 2 * (s + 0.38) / n
            shift = 0.5 * (i % 2)  # like a wall: every other row is moved by half a stone
            if i % 2 and j == n - 1:
                x, z = at((2 * i + 1 - n) / n * 1.15, (2 * j + 1.5 - n) / n * 1.15)
            else:
                x, z = at((2 * i + 1 - n) / n * 1.15, (2 * (j + shift) + 1 - n) / n * 1.15)
            o = box((0, 0, 0.0), ((w * (0.5 if i % 2 and j == n - 1 else 1.0)) - 0.05, w - 0.05, 0.10), PAVE, bevel=0.02, segments=1, edge=PAVE_LIGHT)
            dye(o, lambda p, m, c, t=rnd.uniform(0, 0.6), g=rnd.random(): mix(mix(PAVE, PAVE_LIGHT, t), "#93b787", 0.30 * (g < 0.16)))
            L.add(place(o, up(x, z, 0.035), (0, 0, math.pi / 4)))
    W, N, E, S = at(-1, -1), at(-1, 1), at(1, 1), at(1, -1)
    # the gate stands on the upper left side: two columns and a beam
    gate2 = at(-1, 0.12)
    mid = ((W[0] + gate2[0]) / 2, (W[1] + gate2[1]) / 2)
    L.prop("gate", *mid, 45, fade=True)
    for q, r in ((W, 0.47), (gate2, 0.47), (N, 0.47), (E, 0.47), (S, 0.47)):
        L.round(round(q[0], 3), round(q[1], 3), r, 2.4 if q is not S else 1.0)
    L.prop("column", *N, 45, fade=True)
    L.prop("broken", *E, 45, fade=True)
    L.add([place(o, up(*S), (0, 0, math.pi / 4)) for o in column(1.05, False, 2.0)])
    L.walls([gate2, N], 0.5, 1.3, masonry(gate2, N, lambda t: 3.0 + 1.2 * t, 1))
    half = at(0.02, 1)
    L.walls([N, half], 0.5, 1.2, masonry(N, half, lambda t: 4.3 - 2.6 * t, 2))
    end = at(-0.42, -1)
    L.walls([W, end], 0.5, 0.8, masonry(W, end, lambda t: 3.1 - 1.4 * t, 3))
    L.add(kelp(W[0] - 0.55, W[1] - 0.1, 0.62, 0.0, 21, 5) + kelp(E[0] + 0.42, E[1] - 0.35, 0.62, 0.0, 22, 5))
    # steps at the open side and stones that fell off
    for k in range(5):
        x, z = at(1.24, -0.62 + 0.32 * k)
        o = box((0, 0, 0.02), (0.36, 0.74, 0.09), PAVE, bevel=0.02, segments=1, edge=PAVE_LIGHT)
        L.add(place(dye(o, lambda p, m, c, k=k: mix(worn(p, m, c, k), PAVE_DARK, 0.1 * (k % 3))), up(x, z), (0, 0, -math.pi / 4)))
    for x, z, t in ((-10.75, -3.55, 0.3), (-8.55, -1.55, 0.9), (-6.55, -1.75, 0.2)):
        L.add(place(dye(box((0, 0, 0.10), (0.36, 0.30, 0.22), PAVE, bevel=0.03, segments=1, edge=PAVE_LIGHT), worn), up(x, z), (0, 0, t)))


def gate():
    parts = []
    half = RUIN_HALF * 0.56
    for s in (-1, 1):
        parts += [place(o, (s * half, 0, 0)) for o in column(2.35, True, s)]
    for k in range(3):
        o = box((0, 0, 0), (0.98 if k != 1 else 1.02, 0.86, 0.36), PAVE, bevel=0.05, segments=1, edge="#f6f0dc")
        parts.append(place(dye(o, lambda p, n, c, k=k: worn(p, n, c, 3 * k)), ((k - 1) * 1.14, 0, 2.52), (0, 0.02 * (k - 1), 0)))
    return parts


def stone_bridge(a, b, wide):
    """Bowed, of blocks, with railings and square posts."""
    a, b = np.array(a, float), np.array(b, float)
    long, turn = float(np.linalg.norm(b - a)), math.atan2(-(b - a)[1], (b - a)[0])

    def bow(t):
        return 0.05 + 0.24 * math.sin(math.pi * t)
    parts, n = [], 8
    for k in range(n):
        t = (k + 0.5) / n
        lean = math.atan2(bow(min(1, t + 0.05)) - bow(max(0, t - 0.05)), 0.1 * long)
        cuts = (-0.5, -0.17, 0.17, 0.5) if k % 2 else (-0.5, 0.0, 0.5)
        for p, q in zip(cuts, cuts[1:]):
            o = box((long * t, (p + q) / 2 * (wide - 0.3), bow(t) - 0.06), (long / n - 0.02, (q - p) * (wide - 0.3) - 0.03, 0.16), PAVE, bevel=0.025, segments=1, edge=PAVE_LIGHT, turn=(0, -lean, 0))
            parts.append(dye(o, lambda w, m, c, s=k + p * 3: mix(mix(c, PAVE_DARK, 0.4 * max(0.0, 0.4 - m.z)), PAVE_LIGHT, max(0.0, m.z) * (0.35 + 0.3 * math.sin(s * 5)))))
    for s in (-1, 1):
        y = s * (wide / 2 - 0.12)
        arch = [(long * t, y, bow(t) - 0.02) for t in np.linspace(0.04, 0.96, 8)]
        parts.append(rope(arch, 0.15, PAVE, around=4, steps=1, wide=0.8))
        parts.append(rope([(x, y, h + 0.50) for x, _y, h in arch], 0.105, PAVE_LIGHT, around=5, steps=1, wide=1.1))
        for t in (0.22, 0.40, 0.60, 0.78):
            parts.append(box((long * t, y, bow(t) + 0.24), (0.15, 0.14, 0.46), PAVE, bevel=0.02, segments=1))
        for t in (0.0, 1.0):
            parts.append(box((long * t, y, 0.34), (0.36, 0.36, 0.74), PAVE, bevel=0.03, segments=1, edge=PAVE_LIGHT))
            parts.append(box((long * t, y, 0.76), (0.46, 0.46, 0.14), PAVE_LIGHT, bevel=0.03, segments=1, edge="#f6f0dc"))
    return [place(dye(o, worn), up(*map(float, a)), (0, 0, turn)) for o in parts]


def vent(x, z):
    """A low ring of stones with coral between them, dark and blue inside. Flat, so that one can step on it."""
    parts = [dye(turned([(1.12, 0.0), (1.02, 0.045), (0.6, 0.045)], (0, 0, 0), "#b48f60", around=24))]
    hole = mesh_of("hole", [(0, 0, 0.056)] + [(r * math.cos(TAU * k / 20), r * math.sin(TAU * k / 20), h) for r, h in ((0.42, 0.057), (0.72, 0.060)) for k in range(20)],
                   [(0, k + 1, (k + 1) % 20 + 1) for k in range(20)] + [(k + 1, k + 21, (k + 1) % 20 + 21, (k + 1) % 20 + 1) for k in range(20)], look("#123f6e", "glow"))
    parts.append(dye(hole, lambda p, n, c: mix("#35c4e8", "#0f3d70", smooth(0.0, 0.62, math.hypot(p.x, p.y)))))
    for k in range(11):
        a = TAU * k / 11
        o = box((0, 0, 0), (0.30, 0.46, 0.15), "#a9b8b4", bevel=0.045, segments=1, edge="#d5dfd3")
        for p in o.data.vertices:  # narrower inside
            p.co.y *= 1.0 + 0.75 * p.co.x
        parts.append(place(dye(o, lambda p, n, c, k=k: mix(mix(c, CLIFF, 0.45 * max(0.0, 0.5 - n.z)), PAVE_LIGHT, 0.35 * (k * 7 % 3) / 2)), (0.86 * math.cos(a), 0.86 * math.sin(a), 0.012), (0, 0, a)))
    for k in range(6):
        a = TAU * (k + 0.3) / 6
        parts.append(dye(ball((1.10 * math.cos(a), 1.10 * math.sin(a), 0.02), (0.10, 0.10, 0.06), (CORAL, YELLOW, VIOLET)[k % 3], around=7, rings=4), lambda p, n, c: mix(c, "#ffffff", 0.35 * max(0.0, n.z))))
    return [place(o, up(x, z)) for o in parts]


def clam():
    """The great open shell; the middle of its bowl at 0, looks to -Y."""
    n, m, ribs, R = 45, 5, 7, 2.0
    back = 0.95

    def wave(a):
        return math.cos(2 * ribs * a)

    def lid(a, q, thick=0.0):
        r = q * R * (1 + 0.055 * wave(a) * q)
        x, h = r * math.cos(a) * 1.02, r * math.sin(a) * 1.0 + 0.22 * q
        y = 0.50 * math.sin(math.pi * min(1, q * 0.93)) + 0.05 * wave(a) * q + thick
        t = 0.30  # leans back
        return (x, back + y * math.cos(t) + h * math.sin(t) * 0.9, 0.62 + h * math.cos(t) - y * math.sin(t))

    def bowl(a, q, thick=0.0):
        r = q * R * (1 + 0.055 * wave(a) * q)
        return (r * math.cos(a) * 1.02, back - (r * math.sin(a) + 0.2 * q) * 1.0, 0.62 - 0.46 * math.sin(math.pi * min(1, q * 0.90) ** 0.8) + 0.06 * q + (0.045 * wave(a) * q) - thick)
    parts = []
    for one, inner in ((lid, True), (bowl, True), (bowl, False)):
        v = [one(math.pi * (-0.05 + 1.10 * i / (n - 1)), 0.03 + 0.97 * j / m, 0.0 if inner else 0.10) for j in range(m + 1) for i in range(n)]
        f = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(m) for i in range(n - 1)]
        o = mesh_of("shell", v, f, look("#ffd6dc"))
        for p in o.data.polygons:
            p.use_smooth = True
        eye = Vector((0, -5.0, 3.0)) if inner else Vector((0, -6, -4.0))
        if sum((eye - p.center).dot(p.normal) for p in o.data.polygons) < 0:
            o.data.flip_normals()
        colours = []
        for j in range(m + 1):
            for i in range(n):
                a, q = math.pi * (-0.05 + 1.10 * i / (n - 1)), 0.03 + 0.97 * j / m
                if inner:
                    c = mix(mix("#fff6da", "#fbc3d2", smooth(0.15, 0.62, q)), mix("#c9a7ec", "#f39ab8", 0.5 + 0.5 * math.sin(a * 2.2 + 1)), 0.75 * smooth(0.5, 0.95, q))
                    colours.append(mix(c, "#ffffff", 0.42 * max(0.0, wave(a)) * q))
                else:
                    colours.append(mix("#d9764f", "#ffd0a8", 0.5 + 0.5 * wave(a)))
        near = {tuple(round(k, 4) for k in p): c for p, c in zip(v, colours)}
        parts.append(dye(o, lambda p, m_, c: near.get(tuple(round(k, 4) for k in p), colours[0])))
        line = [one(math.pi * (-0.05 + 1.10 * i / (n - 1)), 1.0) for i in range(n)]
        if inner:
            parts.append(dye(rope(line, 0.085, "#ffe3cf", around=5, steps=1), lambda p, m_, c: mix(c, "#f0a07a", 0.75 * smooth(0.3, -0.5, m_.z + (-m_.y) * 0.3))))
    # what carries it
    parts.append(dye(turned([(1.0, 0.0), (1.12, 0.09), (0.5, 0.14)], (0, 0.0, 0), "#c9704c", around=20)))
    parts.append(dye(ball((0, back + 0.10, 0.52), (1.80, 0.34, 0.24), "#f0a3bb", around=14, rings=6), lambda p, n, c: mix(c, "#ffd6d0", 0.6 * max(0.0, n.z))))
    pearl = ball((0, -0.12, 0.95), 0.70, "#fff4e6", "shine", around=18, rings=10)
    parts.append(dye(pearl, lambda p, n, c: mix(mix(mix("#fff6e8", "#f3cfe6", smooth(0.1, -0.9, n.z)), "#cfe3fb", 0.7 * max(0.0, n.x)), "#ffffff", 0.9 * smooth(0.55, 0.95, -0.35 * n.x - 0.55 * n.y + 0.76 * n.z))))
    parts.append(dye(ball((-0.24, -0.60, 1.36), (0.13, 0.08, 0.10), "#ffffff", "glow", around=8, rings=5, rot=(0.7, 0, 0))))
    return parts


def anchor():
    """An old anchor that leans in the sand, a rope round it. Looks to -Y."""
    iron = "#7a6a70"
    parts = [stick((0, 0, 0.12), (0, 0, 2.15), 0.15, iron, around=8, end=0.11), stick((-0.72, 0, 1.78), (0.72, 0, 1.78), 0.09, iron, around=8)]
    parts += [ball((s * 0.76, 0, 1.78), 0.14, iron, around=9, rings=6) for s in (-1, 1)]
    parts.append(ring((0, 0, 2.38), 0.24, 0.075, iron, count=14, around=6, flat="y"))
    parts.append(shapes.tube("arms", [(-1.10, 0, 1.00), (-1.02, 0, 0.62), (-0.68, 0, 0.26), (0, 0, 0.12), (0.68, 0, 0.26), (1.02, 0, 0.62), (1.10, 0, 1.00)], [0.07, 0.11, 0.15, 0.20, 0.15, 0.11, 0.07], look(iron), around=8, steps=2, up=(0, 1, 0)))
    for s in (-1, 1):
        tip = slab([(s * 1.16, 1.28), (s * 0.74, 0.72), (s * 0.98, 0.76), (s * 1.30, 0.60)][::s], -0.13, 0.13, iron, bevel=0.03)
        parts.append(tip)
    for o in parts:
        dye(o, lambda p, n, c: mix(mix(c, "#3c3650", 0.45 * max(0.0, 0.2 - n.z)), mix("#c6b7ae", "#7fb8a4", 0.7 * (noise(p.x * 3, p.z * 3) > 0.35)), 0.55 * max(0.0, 0.3 + 0.7 * n.z) + 0.12))
    line = [(0.20, -0.06, 2.22), (0.16, -0.22, 1.80), (-0.10, -0.24, 1.45), (-0.22, 0.10, 1.25), (0.12, 0.22, 1.10), (0.24, -0.16, 0.92), (-0.2, -0.30, 0.72), (-0.85, -0.34, 0.42), (-1.10, -0.50, 0.08), (-0.55, -0.72, 0.06), (0.25, -0.62, 0.06), (0.75, -0.80, 0.06), (0.62, -1.05, 0.05)]
    parts.append(dye(rope(line, 0.055, "#cfa567", around=6, steps=4), lambda p, n, c: mix(mix(c, "#8f6638", 0.45 * (math.sin(24 * (p.x + p.z)) > 0.2)), "#ffffff", 0.2 * max(0.0, n.z))))
    return [place(o, (0, 0, 0), (0, 0.24, 0)) if k < len(parts) else o for k, o in enumerate(parts)]


# --- who lives here ---

def eyes(parts, at, r, wide, out):
    for s in (-1, 1):
        x, y, h = at[0] + s * wide, at[1], at[2]
        parts.append(dye(ball((x, y, h), r, "#ffffff", around=9, rings=6)))
        parts.append(dye(ball((x + out[0] * r * 0.55, y + out[1] * r * 0.55, h + 0.1 * r), r * 0.62, "#23263a", "shine", around=8, rings=6)))
        parts.append(dye(ball((x + out[0] * r * 1.02 - 0.2 * r, y + out[1] * r * 1.02, h + 0.42 * r), r * 0.2, "#ffffff", "glow", around=5, rings=3)))


def turtle():
    skin, skin_light = "#7cc65a", "#b8e67c"
    parts = []

    parts.append(dye(blob("back", (0.66, 0.74, 0.44), (0, 0.06, 0.40), look("#23747c"), around=20, rings=10), lambda p, n, c: mix(c, "#185a6a", 0.6 * smooth(0.5, 0.0, n.z))))
    for x, y, r, lean in [(0, 0, 0.27, 0.0)] + [(math.sin(TAU * k / 6), math.cos(TAU * k / 6), 0.235, 0.84) for k in range(6)]:  # plates
        o = blob("plate", (r, r * 1.05, 0.055), (0, 0, 0), look("#45a894"), around=8, rings=5)
        dye(o, lambda p, n, c: mix("#3a9c90", "#a5ebb8", 0.9 * smooth(0.035, 0.055, p.z)))
        q = Vector((x * math.sin(lean) * 0.66, y * math.sin(lean) * 0.74, math.cos(lean) * 0.44))
        d = Vector((q.x / 0.66 ** 2, q.y / 0.74 ** 2, q.z / 0.44 ** 2)).normalized()
        o.data.transform(d.to_track_quat("Z", "Y").to_matrix().to_4x4())
        parts.append(place(o, tuple(q + d * 0.005 + Vector((0, 0.06, 0.40)))))
    parts.append(dye(rope([(0.68 * math.cos(TAU * k / 20), 0.06 + 0.76 * math.sin(TAU * k / 20), 0.36) for k in range(20)], 0.085, "#f0cf7a", around=6, steps=1, closed=True), lambda p, n, c: mix(c, "#ffffff", 0.3 * max(0.0, n.z))))
    green = lambda p, n, c: mix(mix(skin, "#4a9a4a", 0.4 * max(0.0, -n.z)), skin_light, 0.6 * max(0.0, n.z))  # noqa: E731
    parts.append(dye(stick((0, -0.55, 0.38), (0, -0.86, 0.52), 0.17, skin, around=8), green))
    parts.append(dye(ball((0, -0.98, 0.62), (0.27, 0.29, 0.26), skin, around=16, rings=10), green))
    eyes(parts, (0, -1.10, 0.74), 0.105, 0.145, (0.15, -0.95))
    for s in (-1, 1):
        parts.append(dye(ball((s * 0.17, -1.17, 0.55), (0.05, 0.03, 0.035), "#f59a9a", around=6, rings=4)))
        parts.append(dye(ball((s * 0.80, -0.42, 0.20), (0.40, 0.17, 0.06), skin, around=12, rings=6, rot=(0, s * 0.30, s * 0.55)), green))
        parts.append(dye(ball((s * 0.56, 0.66, 0.16), (0.26, 0.13, 0.055), skin, around=10, rings=6, rot=(0, s * 0.2, -s * 0.75)), green))
    parts.append(dye(rope([(-0.10, -1.245, 0.545), (0, -1.262, 0.52), (0.10, -1.245, 0.545)], 0.016, "#3c6a3a", around=4, steps=2)))
    parts.append(dye(stick((0, 0.72, 0.26), (0, 0.98, 0.18), 0.09, skin, around=6, end=0.015), green))
    return parts


def crab():
    """It walks sideways: to -Y, and looks to -X (to the middle of the map). Modelled looking to -Y, then turned."""
    red, light = "#f0593f", "#ffb088"
    parts = []
    tone_ = lambda p, n, c: mix(mix(red, "#a82c3a", 0.55 * max(0.0, 0.1 - n.z)), light, 0.55 * smooth(0.45, 1.0, n.z))  # noqa: E731
    parts.append(dye(blob("body", (0.62, 0.44, 0.34), (0, 0, 0.44), look(red), around=22, rings=12), tone_))
    for x, y in ((-0.25, 0.05), (0.22, 0.12), (0.0, -0.10), (0.36, -0.08), (-0.38, -0.12)):
        h = 0.44 + 0.34 * math.sqrt(max(0.0, 1 - (x / 0.62) ** 2 - (y / 0.44) ** 2))
        parts.append(dye(ball((x, y, h - 0.01), (0.065, 0.055, 0.03), "#ffd0a8", around=7, rings=4)))
    for s in (-1, 1):
        parts.append(dye(stick((s * 0.17, -0.26, 0.66), (s * 0.20, -0.34, 0.90), 0.05, red, around=6), tone_))
        for k in range(3):
            y = -0.12 + 0.22 * k
            parts.append(dye(rope([(s * 0.50, y, 0.40), (s * 0.80, y * 1.5, 0.46), (s * 0.96, y * 1.9, 0.02)], 0.062, red, around=5, steps=2), tone_))
        parts.append(dye(rope([(s * 0.48, -0.25, 0.42), (s * 0.74, -0.46, 0.40), (s * 0.66, -0.66, 0.46)], 0.085, red, around=6, steps=2), tone_))
        parts.append(dye(ball((s * 0.60, -0.78, 0.52), (0.21, 0.23, 0.18), red, around=12, rings=8, rot=(0.3, 0, s * 0.3)), tone_))
        for q in (-1, 1):
            parts.append(dye(stick((s * 0.60 + q * 0.12, -0.86, 0.56), (s * 0.60 + q * 0.055, -1.12, 0.66), 0.088, light, around=7, end=0.03), lambda p, n, c: mix(c, red, 0.35)))
    eyes(parts, (0, -0.36, 0.95), 0.13, 0.20, (0.0, -1.0))
    parts.append(dye(rope([(-0.15, -0.425, 0.44), (0, -0.455, 0.39), (0.15, -0.425, 0.44)], 0.02, "#7a1f2a", around=4, steps=3)))
    return [place(o, (0, 0, 0), (0, 0, -math.pi / 2)) for o in parts]


def shoal(name, x, z, low, r, colours, seed=1):
    """Small fish that swim round and round behind the edge."""
    rnd = random.Random(seed)
    parts = []
    for k, (body, stripe) in enumerate(colours):
        a = TAU * k / len(colours) + rnd.uniform(-0.3, 0.3)
        q, h = r * rnd.uniform(0.8, 1.15), low + rnd.uniform(-0.4, 0.4)
        for o in as_list(fish((0, 0, 0), 0.85, body, stripe)):
            parts.append(place(dye(o), up(x + q * math.cos(a), z - q * math.sin(a), h), (0, 0, a - math.pi / 2)))
    made(name, parts, up(x, z, low))


def as_list(o):
    return o if isinstance(o, list) else [o]


def grotto():
    """The arch of rock behind the far start."""
    parts = []
    x0, z0 = 0.0, -16.6
    arch = [(x0 + 3.9 * math.cos(a), z0, 4.3 * math.sin(a) - 0.2) for a in np.linspace(0, math.pi, 13)]
    for k, (x, z, h) in enumerate(arch):
        r = 1.15 + 0.22 * math.sin(k * 2.3)
        o = blob("arch", (r, r * 1.25, r), (0, 0, 0), look(CLIFF), around=10, rings=7)
        for i, p in enumerate(o.data.vertices):
            p.co *= 1 + 0.07 * math.sin(i * 1.9 + k)
        for p in o.data.polygons:
            p.use_smooth = False
        parts.append(place(dye(o, lambda p, n, c: mix(mix(CLIFF, "#4aa3c0", 0.3), mix(TEAL, "#9adcd0", 0.4), 0.85 * smooth(0.35, 0.85, n.z))), up(x, z, h)))
    deep = mesh_of("cave", [up(x0 + 3.9 * math.cos(a), z0 - 0.8, 4.3 * math.sin(a) - 0.2) for a in np.linspace(0, math.pi, 13)], [tuple(range(13))], look("#2f93bd"))
    if deep.data.polygons[0].normal.y > 0:
        deep.data.flip_normals()
    parts.append(dye(deep, lambda p, n, c: mix("#5cc6d8", "#2a86b4", smooth(0.0, 3.4, p.z))))
    return parts


def rim_height(x, z):
    return 1.10 - 0.72 * smooth(-5.0, 4.0, z)


def shore():
    """The four long rocks round the map, open where the teams start."""
    out = []
    for i in range(4):
        a0 = TAU * i / 4
        inner, outer = [], []
        for k in range(61):
            a = a0 + math.pi / 2 * k / 60
            w = 0.24 * math.sin(a * 13 + i) + 0.16 * math.sin(a * 29 + 2 * i)
            p, q = rim(a, 0.62 + w), rim(a, 3.9 + 0.55 * math.sin(a * 11 + 2 * i) + 0.3 * math.sin(a * 23))
            if min(math.dist(p, s) for s in STAGES) > 3.05 and k % 2 == 0:
                inner.append(p)
            if min(abs(q[0]), abs(q[1])) > 3.3 and k % 3 == 0:
                outer.append(q)
        out.append(turning(inner + outer[::-1]))
    return out


def grow(what, x, z, s, color, low, seed):
    return {"coral": coral, "tubes": tubes, "bloom": bloom}[what](x, z, s, color, low, seed) if what != "kelp" else kelp(x, z, s, low, seed)


# on the rocks round the map: what, place in the picture, size, colour
GARDEN = [("coral", 410, 215, 1.25, CORAL), ("bloom", 508, 215, 0.75, YELLOW), ("coral", 250, 350, 1.05, VIOLET), ("tubes", 105, 475, 1.0, YELLOW), ("coral", 170, 470, 0.6, ORANGE), ("kelp", 150, 330, 1.4, WEED),
          ("coral", 62, 385, 0.85, "#c05a7a"), ("kelp", 720, 135, 1.05, WEED), ("tubes", 1005, 100, 0.95, "#f0a640"), ("tubes", 1580, 95, 0.95, PINK), ("kelp", 1838, 130, 1.05, WEED), ("coral", 2125, 215, 1.2, CORAL),
          ("bloom", 2190, 268, 0.7, "#f09a86"), ("kelp", 2290, 310, 1.15, WEED), ("kelp", 2415, 320, 1.45, WEED), ("bloom", 2400, 440, 0.95, YELLOW), ("tubes", 2475, 500, 0.95, VIOLET), ("coral", 2535, 385, 0.95, VIOLET),
          ("kelp", 70, 880, 0.75, WEED), ("bloom", 118, 990, 0.85, ORANGE), ("coral", 330, 1155, 0.85, RED), ("bloom", 478, 1215, 0.78, VIOLET), ("coral", 190, 1290, 1.15, ORANGE), ("kelp", 60, 1230, 1.35, WEED),
          ("tubes", 300, 1400, 1.05, VIOLET), ("tubes", 372, 1385, 1.0, RED), ("kelp", 775, 1345, 0.62, WEED), ("tubes", 968, 1395, 0.62, ORANGE), ("coral", 1605, 1385, 0.66, PINK), ("kelp", 1745, 1330, 0.60, WEED), ("bloom", 1845, 1345, 0.70, VIOLET),
          ("coral", 2505, 860, 0.85, PINK), ("bloom", 2135, 1210, 0.75, ORANGE), ("coral", 2245, 1165, 0.80, YELLOW), ("bloom", 2222, 1225, 0.5, "#e8c070"), ("coral", 2350, 1290, 1.10, RED), ("tubes", 2260, 1395, 1.15, YELLOW),
          ("tubes", 2430, 1340, 0.85, VIOLET), ("kelp", 2500, 1240, 1.3, WEED), ("kelp", 560, 1330, 0.5, WEED), ("kelp", 895, 1410, 0.45, WEED), ("kelp", 1560, 1420, 0.5, WEED), ("kelp", 2075, 1300, 0.5, WEED), ("kelp", 2370, 1120, 0.6, WEED), ("kelp", 2520, 1010, 0.7, WEED), ("kelp", 215, 1180, 0.6, WEED), ("kelp", 40, 1050, 0.8, WEED),
          ("coral", 640, 1430, 0.9, PINK), ("bloom", 2020, 1440, 1.0, CORAL)]


def main():
    L = Land("sea", {"sky": ["#1f86c4", "#49c3dd"], "ground": "#f3dfae", "sun": "#fff4e6", "light": "#cfe2f4", "leaf": "#7fd35a"})
    for name, parts, cut in (("weed", clump, False), ("clam", clam, True), ("gate", gate, False), ("column", lambda: column(2.5, True, 1.0), False), ("broken", lambda: column(1.75, False, 0.7), False), ("anchor", anchor, False),
                             ("turtle", turtle, False), ("crab", crab, False)):
        reset()
        L.save(name, parts(), cut=cut)
    reset()
    L.floor = floor()
    for q, w in (([(-15.8, 2.0), (-14.9, -3.0), (-13.2, -6.2), (-10.6, -8.8)], 0.30), ([(-16.6, 3.0), (-15.6, -2.6), (-14.0, -6.3), (-11.9, -8.6)], 0.16), ([(-9, -10.7), (-5, -10.6), (-1.5, -9.2), (2, -9.3), (6, -10.2)], 0.26), ([(-3, -8.6), (-2.6, -6), (-3.1, -3.6), (-5.4, -1.3), (-7.4, 0.9)], 0.24),
                 ([(2.2, -8.4), (1.9, -5.6), (3.0, -3.9), (6.2, -3.2), (7.2, -0.8), (6.3, 1.4)], 0.26), ([(8.0, -8.6), (11.4, -7.5), (14.2, -4.8), (15.2, -1.0), (15.0, 2.4)], 0.30), ([(9.0, -9.6), (12.6, -7.8), (15.3, -4.6), (16.2, 0), (15.8, 3.4)], 0.16), ([(14.2, 4.0), (13.8, 7.0), (11.4, 9.2), (7.6, 9.6), (4.2, 10.3)], 0.28),
                 ([(9.0, 5.0), (8.6, 7.4), (5.0, 9.0), (2.4, 9.8)], 0.22), ([(-15.0, 5.4), (-12.6, 8.0), (-9.2, 9.0), (-7.6, 8.0), (-7.8, 6.6)], 0.28), ([(-13.4, 9.0), (-9.4, 10.6), (-5.4, 10.6), (-2.6, 11.0)], 0.20), ([(-5.6, 1.7), (-3.4, 2.7), (0, 3.2), (3.4, 2.7), (5.6, 1.7)], 0.24), ([(-7.6, 1.6), (-6.2, -0.4), (-5.3, -1.0)], 0.16), ([(-2.6, 3.7), (0, 4.0), (2.6, 3.7)], 0.13)):
        L.floor.append(swirl(q, w))
    for k, (x, z) in enumerate(STAGES):
        L.floor += rings(x, z, [(0.02, 1.0, 1), (1.0, 1.75, 9), (1.75, 2.35, 13), (2.35, 2.78, 26)], PAVE, PAVE_LIGHT, "#9c9480", seed=k)
        for i, (a, what) in enumerate(((0.8, "star"), (2.5, "shell"), (4.0, "star"), (5.4, "shell"))):
            q = (x + 1.75 * math.cos(a + k), z + 1.75 * math.sin(a + k))
            L.add(star(*q, 0.30, (CORAL, ORANGE)[i // 2], 0.075, k + i) if what == "star" else scallop(*q, 0.27, (PINK, "#b79ae6")[(k + i // 2) % 2], 0.075, 0.4 * k - 0.3))

    # the shell on its round floor of green stones
    x, z = SHELL
    L.floor += rings(x, z, [(0.02, 1.5, 6), (1.5, 2.25, 14), (2.25, 2.95, 20)], "#6fbcb0", "#a2dccb", "#3f8a8a", 0.095, seed=9)
    L.prop("clam", x, z + 0.15, fade=True)
    for q in (-0.85, 0.0, 0.85):
        L.round(x + q, z + 0.05, 1.22, 2.5)
    L.round(-2.45, -2.0, 0.55, 1.0, kelp(-2.55, -2.2, 0.75, 0.08, 3) + snail(-2.55, -1.75, 0.36, "#d9b45e", 0.08, 0.3))
    L.round(2.45, -2.0, 0.55, 1.0, coral(2.4, -2.25, 0.85, CORAL, 0.08, 5) + bloom(2.75, -1.75, 0.62, "#8f7ae6", 0.08, 4))
    for q in ((-3.25, -0.2, 0.33, CORAL), (2.55, 1.45, 0.42, "#f7a48e"), (1.95, 2.05, 0.30, YELLOW)):
        L.add(scallop(q[0], q[1], q[2], q[3], 0.09))
    L.add(snail(-2.95, 0.72, 0.24, VIOLET, 0.05, 0.2))
    for (vx, vz), to in VENTS:
        L.pad(vx, vz, 0.85, to, "bubbles")
        L.add(vent(vx, vz))
    ruins(L)

    # the trench between two rocks, its bridges
    L.pond([(x, z) for x, z in TRENCH], BRIDGES)
    for a, b, wide in BRIDGES:
        L.add(stone_bridge(a, b, wide))
        d = np.array(b) - np.array(a)
        n = np.array((-d[1], d[0])) / np.linalg.norm(d) * (wide / 2 - 0.12)
        for s in (-1, 1):
            L.wall(np.array(a) + n * s, np.array(b) + n * s, 0.34, 0.55)
    for s, things in ((-1, ((-12.85, -1.75, "bloom", 0.75, PINK),)), (1, ((12.85, -1.6, "bloom", 0.8, RED),))):
        line = [(s * 12.75, -2.1), (s * 13.05, -0.5), (s * 12.45, 1.35)]
        L.walls(line, 1.15, 1.0, ledge(band(curve(line, 0.5, closed=False), lambda t: 0.66 * (0.55 + 0.6 * math.sin(math.pi * (0.12 + 0.76 * t)) ** 0.6)), lambda x, z: 0.95, s + 5, 0.4))
        for x, z, what, size_, color in things:
            L.add(grow(what, x, z, size_, color, 0.92, 3))
        for x, z, r in ((12.95, 0.05, 0.42), (12.60, 0.62, 0.36), (12.85, 0.75, 0.22), (13.15, -0.75, 0.24)):
            L.add(place(dye(blob("moss", (r, r * 1.15, 0.10), (0, 0, 0), look(MOSS), around=10, rings=4), lambda p, n, c: mix(MOSS, MOSS_LIGHT, 0.75 * smooth(0.5, 1.0, n.z))), up(s * x, z, 0.99), (0, 0, x * 7)))

    # seaweed to hide in: four big spots, small ones at the edge
    for patch, spots in enumerate(([(2.95, -6.9), (4.2, -7.3), (5.5, -7.3), (6.6, -6.7), (3.0, -5.7), (5.9, -6.0)],
                                   [(8.3 + 1.28 * k, -5.0 + 0.1 * (k % 2)) for k in range(4)] + [(7.9 + 1.28 * k, -3.8) for k in range(5)],
                                   [(-13.9, 3.6), (-12.7, 3.4), (-11.4, 3.9), (-13.6, 4.8), (-12.3, 4.7), (-11.0, 5.2), (-12.4, 6.0)],
                                   [(-5.4, 7.6), (-4.2, 7.3), (-3.0, 7.7), (-4.9, 8.8), (-3.6, 8.9)],
                                   [(-6.3, -12.2), (-5.1, -12.6)], [(7.0, -12.0), (8.2, -11.6)], [(-17.3, -6.2), (-16.4, -7.2)], [(17.4, -6.0), (16.6, -7.0)], [(-18.3, 4.9), (-17.6, 6.0)], [(18.2, 4.9), (17.5, 6.1)])):
        L.hide(spots, "weed", 1.0, patch + 1)
    L.round(4.5, -5.55, 0.78, 0.9, boulder(4.4, -5.6, 0.85, 0.85, 2) + boulder(5.05, -5.2, 0.45, 0.8, 3) + coral(5.45, -5.45, 0.55, CORAL, 0.03, 8))

    # the anchor, a snail's house, rocks
    x, z = px(1955, 1060)
    L.prop("anchor", x, z, -14, fade=True)
    L.block(x, z, 2.5, 0.75, -14, 1.6, [dye(blob("heap", (1.5, 0.75, 0.16), up(x, z, 0.03), look(SAND), around=16, rings=5), lambda p, n, c: mix(SAND, SAND_DARK, 0.1))])
    L.round(14.1, -8.75, 0.62, 1.1, snail(14.1, -8.75, 0.72, "#eebf6e", 0.0, 0.25))
    L.round(12.7, -9.6, 0.85, 1.0, boulder(12.7, -9.6, 0.95, 0.9, 5))
    L.round(-13.6, -9.0, 0.85, 1.0, boulder(-13.6, -9.0, 0.98, 0.9, 7) + boulder(-12.95, -10.0, 0.5, 0.8, 8) + boulder(-13.2, -8.1, 0.28, 0.7, 9))
    L.round(5.9, 7.7, 0.62, 0.55, boulder(5.9, 7.7, 0.62, 0.62, 10) + boulder(5.38, 7.98, 0.32, 0.6, 11))
    for x, z, r, k in ((-20.1, -4.7, 0.6, 1), (20.1, -4.7, 0.65, 2), (3.9, -14.0, 0.55, 3), (4.75, -13.85, 0.42, 4), (-3.95, -14.0, 0.45, 5), (17.0, -8.7, 0.5, 6), (-10.6, -12.4, 0.5, 7), (11.2, -12.2, 0.45, 8)):
        L.add(boulder(x, z, r, 0.8, k + 20))
    for q in ((1900, 395), (610, 1165), (2185, 925)):
        L.add(slabs(*px(*q), q[0]))

    # all kinds of small things that lie about
    for x, y, r, c in ((1160, 355, 0.36, CORAL), (830, 800, 0.36, ORANGE), (1733, 822, 0.24, ORANGE), (1940, 1250, 0.40, CORAL)):
        L.add(star(*px(x, y), r, c, 0.02, x))
    for x, y, r, c in ((285, 602, 0.22, "#c08be0"), (1108, 242, 0.20, "#b79ae6"), (1725, 645, 0.28, "#f6b8a6"), (2150, 462, 0.22, "#d59ae0"), (2270, 615, 0.25, "#f79a86"), (313, 857, 0.25, "#7fc6dc"), (1112, 900, 0.22, "#7fc6dc"), (1075, 1293, 0.30, PINK), (1495, 1290, 0.22, "#7fc6dc"), (190, 890, 0.2, "#e0a0a0"),
                       (1098, 545, 0.32, "#f7a48e")):
        L.add(scallop(*px(x, y), r, c, 0.02, 0.5 * math.sin(x)))
    for x, y, r in ((603, 362, 0.2), (425, 558, 0.12), (1458, 243, 0.13), (1608, 258, 0.22), (680, 578, 0.1), (1500, 520, 0.12), (2130, 1130, 0.16), (1140, 760, 0.0), (880, 1290, 0.14), (1660, 1240, 0.16), (380, 1010, 0.14), (2290, 860, 0.15), (1420, 885, 0.12)):
        if r:
            L.add(pebble(*px(x, y), r))

    # the edge: rocks with a garden of corals, beyond it only blue
    rocks = shore()
    for k, line in enumerate(rocks):
        L.add(ledge(line, rim_height, 30 + k, 0.70, lambda x, z, c: mix(c, "#4fb4cc", 0.45 * smooth(3.2, 5.5, outside(x, z)))))
    for k, (what, x, y, s, c) in enumerate(GARDEN):
        p = px(x, y)
        on = next((True for line in rocks if inside(*p, line) and to_line(*p, line) > 0.25), False)
        far = outside(*p)
        if far < 0.95:
            p = tuple(np.array(p) * (1 + (0.95 - far) / math.hypot(*p)))
            on = True
        L.add(grow(what, *p, s * (1.45 if p[1] < 2 else 1.25), c, rim_height(*p) if on else 0.0, k))
    rnd = random.Random(12)
    for k in range(150):
        a = rnd.uniform(0, TAU)
        p = rim(a, rnd.uniform(0.9, 3.7))
        if not any(inside(*p, line) and to_line(*p, line) > 0.35 for line in rocks):
            continue
        h, r = rim_height(*p), rnd.uniform(0.20, 0.62) * (1 if k % 7 else 0.45)
        color, light = (MOSS, MOSS_LIGHT) if k % 7 else ("#d98aa6", "#f0b6c4")
        L.add(place(dye(blob("moss", (r * 1.3, r * 0.9, 0.09), (0, 0, 0), look(color), around=9, rings=4), lambda q, n, c, color=color, light=light: mix(color, light, 0.75 * smooth(0.5, 1.0, n.z))), up(*p, h + 0.03), (0, 0, rnd.uniform(0, 3))))
        if k % 6 == 0:
            L.add(pebble(p[0] + 0.7, p[1] + 0.2, rnd.uniform(0.16, 0.30), "#7fa3b4", h + 0.02))
    for x, y, c in ((823, 62, ORANGE), (1965, 105, YELLOW), (150, 432, ORANGE), (625, 1370, ORANGE)):
        p = px(x, y)
        L.add(star(*p, 0.38, c, rim_height(*p) + 0.05, x))
    L.add(scallop(*px(1765, 72), 0.34, "#d8a0a8", rim_height(*px(1765, 72)) + 0.04))
    L.add(snail(*px(2435, 985), 0.62, "#e3bb7c", rim_height(*px(2435, 985)), 0.3))
    L.add(grotto())
    for k, (x, z, r, h) in enumerate(((-27, -11, 3.2, 1.3), (-24, -16, 2.6, 1.6), (-13, -21, 3.4, 1.2), (10, -21, 3.0, 1.5), (25, -15, 3.2, 1.4), (29, -8, 2.6, 1.6), (-30, 4, 2.6, 0.9), (30, 6, 2.6, 0.9), (-24, 15, 2.4, 0.7), (25, 15.5, 2.4, 0.7), (-9, 21, 2.6, 0.5), (11, 21, 2.6, 0.5))):
        o = blob("hill", (r * 1.3, r, r * h * 0.55), (0, 0, 0), look(CLIFF), around=12, rings=8)
        for i, q in enumerate(o.data.vertices):
            q.co *= 1 + 0.06 * math.sin(i * 1.7 + k)
        dye(o, lambda p, n, c: mix(mix(mix(CLIFF, TEAL, 0.8 * smooth(0.4, 0.9, n.z)), BLUE, 0.55), "#5cc4dc", 0.5 * smooth(0.6, 0.0, p.z)))  # far away: nearly the colour of the water
        L.add(place(o, up(x, z)))
    shoal("SpinYShoalA", -15.5, -13.8, 2.3, 1.5, [("#f59a3c", "#ffd88a"), ("#4fb4e0", "#c8f0ff"), ("#f5c84a", "#fff0b0")], 1)
    shoal("SpinYMShoalB", 15.8, -13.6, 2.3, 1.6, [("#5cc0e0", "#d8f6ff"), ("#f0866a", "#ffd0b8"), ("#f5b040", "#fff0b0")], 2)
    L.mover(ROAD, 0.75, 0.9, 1.3, "turtle", 0.0, roll=False)
    L.mover(ROAD, 0.75, 0.9, 1.3, "crab", 0.5, roll=False)
    L.write()


if __name__ == "__main__":
    main()
