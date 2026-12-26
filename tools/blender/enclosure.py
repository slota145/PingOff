"""Builds the first enclosure, the ice bay from docs/references/enclosure.jpg: assets/models/enclosure.glb, the map
of the shore for the water (enclosure_shore.png) and enclosure.json with everything penguins need to find their way.
The bay grows (the shop): "enclosure.py 1" adds the pine meadow in the east, "enclosure.py 2" the hot spring in the west too;
they are written to enclosure_1.* and enclosure_2.*. The old land stays exactly where it was.
Run through tools/blender/build.sh. Points below are (x, z) as in Godot: x right, z towards the camera, metres."""
import json
import math
import os
import random
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapes import OUT, _object, blob, export, linear, material, reset, rgb  # noqa: E402

LEVEL = int(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv else 0
NAME = "enclosure" + ("_%d" % LEVEL if LEVEL else "")
OUTLINE = [(-6.2, -3.7), (-3.5, -4.7), (0, -4.9), (3.4, -4.6), (6.4, -3.7), (8.0, -1.9), (8.1, 0.1), (6.9, 1.5), (5.0, 1.4),
           (3.9, 0.4), (2.6, -0.7), (0.8, -1.2), (-0.9, -0.9), (-1.5, 0.2), (-0.9, 1.2), (0.6, 1.6), (2.0, 2.3), (2.5, 3.5),
           (1.6, 4.7), (-0.8, 5.2), (-4.0, 4.9), (-7.0, 3.6), (-8.4, 1.4), (-8.0, -1.6)]
if LEVEL >= 1:
    a, b = OUTLINE.index((6.4, -3.7)), OUTLINE.index((0.8, -1.2))
    OUTLINE[a:b] = [(6.4, -3.9), (8.6, -4.6), (11.5, -5.0), (14.4, -4.3), (16.0, -2.2), (15.9, 0.7), (14.2, 2.5), (11.4, 2.9), (9.0, 2.2),
                    (7.0, 1.9), (5.2, 1.7), (3.9, 1.1), (2.9, 0.5), (2.2, -0.4)]
if LEVEL >= 2:
    a = OUTLINE.index((-7.0, 3.6))
    OUTLINE[a:] = [(-7.0, 4.2), (-9.4, 4.5), (-12.4, 4.5), (-14.9, 3.2), (-16.1, 0.8), (-15.6, -1.8), (-13.2, -3.6), (-10.4, -4.0), (-8.2, -3.5)]
SPRING = (-12.3, -0.4, 1.75)  # x, z, radius of the hot spring
SPRING_Y = -0.14
HILL = (-3.9, -2.7, 2.0, 1.75, 1.95)  # x, z, half width, half depth, height
HOLE = (-5.0, 2.3, 0.72)
SLIDE = [(-3.75, -2.75), (-3.2, -2.35), (-2.5, -1.75), (-1.75, -1.05), (-1.05, -0.4), (-0.45, 0.05)]
SLIDE_Y = [2.02, 1.90, 1.32, 0.68, 0.10, -0.30]
CLIMB = [(-6.3, -1.0), (-6.0, -2.1), (-5.3, -2.9), (-4.5, -3.0), (-3.75, -2.75)]
IGLOO = (4.6, -2.4, 1.35)
BALL = (5.75, 0.2) if LEVEL == 0 else (5.9, 1.0)
LANTERNS = [(7.2, 0.35)] if LEVEL == 0 else [(7.5, 1.2)]
PINES = [(8.9, -3.7, 1.0), (10.3, -4.2, 1.35), (12.1, -4.3, 1.1), (13.7, -3.7, 1.45), (15.0, -2.3, 1.15), (15.2, -0.5, 1.3), (14.7, 1.1, 1.0)] if LEVEL else []
STUMPS = [(9.3, 0.9, 0.30), (10.0, 1.3, 0.24)] if LEVEL else []
if LEVEL >= 2:
    PINES += [(-9.2, -3.2, 1.2), (-10.7, -3.3, 0.95), (-14.9, -1.9, 1.25), (-15.2, 1.9, 1.05)]
    LANTERNS += [(-9.7, -1.6), (-14.2, 2.4)]
# where the bridges to the big island begin (assets/models/places/island.json): no fence and no trees there
with open(os.path.join(OUT, "places/island.json")) as plan_file:
    plan = json.load(plan_file)
grown = {link[1] for link in plan["links"] if link[0] == "bay" and link[2]}  # here the neighbour is not over a bridge but on the same land
GATES = [(x, z, 2.5 if name in grown else 1.25) for name, (_side, x, z) in plan["bay"].items()] if LEVEL >= 2 else []
PINES = [p for p in PINES if all(math.hypot(p[0] - x, p[1] - z) > r + 0.05 for x, z, r in GATES)]
OBSTACLES = [(HILL[0], HILL[1], 2.35), (-2.0, -1.2, 1.1), (HOLE[0], HOLE[1], 1.15), (IGLOO[0], IGLOO[1], 1.6 if LEVEL else 1.85), (6.9, -1.5, 0.75),
             (LANTERNS[0][0], LANTERNS[0][1], 0.5), (-6.7, 0.6, 0.6), (-6.7, 2.4, 0.7), (-3.6, 3.0, 0.45), (BALL[0], BALL[1], 0.55)]
OBSTACLES += [(x, z, 0.45 * s) for x, z, s in PINES] + [(x, z, w) for x, z, w in STUMPS] + [(x, z, 0.4) for x, z in LANTERNS[1:]]
if LEVEL >= 2:
    OBSTACLES.append((SPRING[0], SPRING[1], SPRING[2] + 0.35))
WATER_Y = -0.62

random.seed(3)
reset()
WOOD = material("wood", "#9a6038", 0.85)
CUT = material("cut", "#d2a06c", 0.85)
ROPE = material("rope", "#c9a87a", 0.95)
SNOW = material("snow", "#f6faff", 0.85)
BLOCK = material("block", "#e3f1fb", 0.6)
DARK = material("dark", "#3d5f8a", 0.9)
STONE = material("stone", "#8d949d", 0.85)
SLIDE_ICE = material("slide", "#8fe0f2", 0.12)


def smooth(points, steps=8, closed=True):
    """Catmull-Rom through the points."""
    p = np.array(points, float)
    n = len(p)
    out = []
    for i in range(n if closed else n - 1):
        a, b, c, d = (p[k % n] if closed else p[min(max(k, 0), n - 1)] for k in (i - 1, i, i + 1, i + 2))
        for s in range(steps):
            t = s / steps
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed:
        out.append(p[-1])
    return np.array(out)


SHORE = smooth(OUTLINE)


def distance(x, z):
    """Distance to the shore, positive on the ice."""
    best = np.full(x.shape, 1e9)
    inside = np.zeros(x.shape, bool)
    for a, b in zip(SHORE, np.roll(SHORE, -1, axis=0)):
        d = b - a
        t = np.clip(((x - a[0]) * d[0] + (z - a[1]) * d[1]) / (d @ d), 0, 1)
        best = np.minimum(best, np.hypot(x - a[0] - t * d[0], z - a[1] - t * d[1]))
        if a[1] != b[1]:
            inside ^= ((a[1] > z) != (b[1] > z)) & (x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) + a[0])
    return np.where(inside, best, -best)


def ease(v):
    v = np.clip(v, 0, 1)
    return v * v * (3 - 2 * v)


def height(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float)
    d = np.minimum(distance(x, z), np.hypot(x - HOLE[0], z - HOLE[1]) - HOLE[2])
    if LEVEL >= 2:
        d = np.minimum(d, np.hypot(x - SPRING[0], z - SPRING[1]) - SPRING[2])
    # ice wall, then a rounded snowy edge
    h = -1.3 + 1.10 * ease((d + 0.16) / 0.24) + 0.20 * np.sin(np.clip(d / 0.4, 0, 1) * math.pi / 2)
    land = ease((d - 0.1) / 0.8)
    h += land * 0.05 * (np.sin(x * 1.1 + 0.5) * np.sin(z * 1.4) + 0.5 * np.sin(x * 2.3 + z * 1.7))
    r = np.hypot((x - HILL[0]) / HILL[2], (z - HILL[1]) / HILL[3])
    h += land * HILL[4] * ease((1.18 - r) / 0.85) * (1 + 0.05 * np.sin(x * 5) * np.sin(z * 4))
    return h


# --- the island: snow on top, blue ice on the sides ---
STEP = 0.11 if LEVEL == 0 else 0.13
xs, zs = np.arange(-9.2 if LEVEL < 2 else -17.0, 9.0 if LEVEL == 0 else 16.9, STEP), np.arange(-5.8, 6.1, STEP)
gx, gz = np.meshgrid(xs, zs)
gh = height(gx, gz)
nx = len(xs)
used = {}
verts, faces = [], []


def vertex(j, i):
    if (j, i) not in used:
        used[(j, i)] = len(verts)
        verts.append((float(gx[j, i]), float(-gz[j, i]), float(gh[j, i])))
    return used[(j, i)]


for j in range(len(zs) - 1):
    for i in range(nx - 1):
        if gh[j:j + 2, i:i + 2].max() > -1.25:
            faces.append((vertex(j, i), vertex(j + 1, i), vertex(j + 1, i + 1), vertex(j, i + 1)))
island_mat = material("island", "#ffffff", 0.8)
island = _object("Island", verts, faces, island_mat)
gradz, gradx = np.gradient(gh, STEP)
steep = ease((np.hypot(gradx, gradz) - 1.0) / 1.6)
colors = island.data.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
snow, ice, deep = (np.array(linear(c)) for c in ("#f7faff", "#9fdcf0", "#4fb3d6"))
for (j, i), k in used.items():
    t = max(steep[j, i], float(ease((-0.12 - gh[j, i]) / 0.08)))
    low = float(ease((-0.35 - gh[j, i]) / 0.45))
    colors.data[k].color = (*(snow * (1 - t) + (ice * (1 - low) + deep * low) * t), 1.0)
tree = island_mat.node_tree
attr = tree.nodes.new("ShaderNodeVertexColor")
attr.layer_name = "Color"
tree.links.new(attr.outputs["Color"], tree.nodes["Principled BSDF"].inputs["Base Color"])

parts = []


def put(x, z, y=None):
    return (x, -z, float(height(x, z)) if y is None else y)


def ball(size, x, z, up, mat, **kw):
    parts.append(blob("part", size, (x, -z, float(height(x, z)) + up), mat, **kw))


def tube(points, radius, mat, around=6):
    """A rope or a rounded edge along 3D points (Blender axes)."""
    p = np.array(points, float)
    v, f = [], []
    for i, c in enumerate(p):
        along = p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]
        along /= np.linalg.norm(along)
        side = np.cross(along, (0, 0, 1.0))
        side /= max(np.linalg.norm(side), 1e-6)
        up = np.cross(side, along)
        for k in range(around):
            a = 2 * math.pi * k / around
            v.append(tuple(c + radius * (math.cos(a) * side + math.sin(a) * up)))
    for i in range(len(p) - 1):
        for k in range(around):
            m = (k + 1) % around
            f.append((i * around + k, (i + 1) * around + k, (i + 1) * around + m, i * around + m))
    parts.append(_object("tube", v, f, mat))


def cylinder(x, y, z0, z1, radius, mat, around=12):
    v = [(x + radius * math.cos(2 * math.pi * k / around), y + radius * math.sin(2 * math.pi * k / around), z) for z in (z0, z1) for k in range(around)]
    f = [(k, (k + 1) % around, around + (k + 1) % around, around + k) for k in range(around)]
    parts.append(_object("cyl", v, f, mat))
    top = _object("cap", v[around:], [tuple(range(around))], CUT)
    for p in top.data.polygons:
        p.use_smooth = False
    parts.append(top)


def box(x, z, size, up, mat, turn=0.0, y=None):
    c, s = math.cos(turn), math.sin(turn)
    base = (float(height(x, z)) if y is None else y) + up
    v = [(x + c * a * size[0] - s * b * size[1], -z + s * a * size[0] + c * b * size[1], base + h * size[2])
         for h in (-1, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    f = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = _object("box", v, f, mat)
    for p in o.data.polygons:
        p.use_smooth = False
    parts.append(o)


# --- the slide: an icy channel with snowy edges ---
path = smooth([(x, y, z) for (x, z), y in zip(SLIDE, SLIDE_Y)], 8, closed=False)
v, f = [], []
WIDTH, AROUND = 0.62, 10
edges = ([], [])
for i, (x, y, z) in enumerate(path):
    d = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]
    side = np.array((-d[2], 0, d[0])) / math.hypot(d[0], d[2])
    for k in range(AROUND + 1):
        t = k / AROUND * 2 - 1
        q = np.array((x, y, z)) + side * t * WIDTH + np.array((0, 0.30 * t ** 4 + 0.04, 0))
        v.append((q[0], -q[2], q[1]))
    for e, t in ((0, -1), (1, 1)):
        q = np.array((x, y + 0.27, z)) + side * t * (WIDTH + 0.10)
        edges[e].append((q[0], -q[2], q[1]))
for i in range(len(path) - 1):
    for k in range(AROUND):
        a = i * (AROUND + 1) + k
        f.append((a, a + 1, a + AROUND + 2, a + AROUND + 1))
slide = _object("slide", v, f, SLIDE_ICE)
if slide.data.polygons[0].normal.z < 0:
    slide.data.flip_normals()
parts.append(slide)
for e in edges:
    tube(e, 0.17, SNOW, 10)
    q = e[-1]
    parts.append(blob("end", (0.18, 0.18, 0.18), q, SNOW))
    under = [(p[0], p[1], p[2] - 0.22) for p in e]
    tube(under, 0.15, material("under", "#bfe9f6", 0.3), 8)

# --- the fence round the back, the right and the left side ---
posts = []
arc = SHORE
length = 0.0
last = None
for i in range(len(arc)):
    x, z = arc[i]
    if -1.6 < x < 5.5 and -3.0 < z < 2.0:
        continue  # the pool stays open
    if (z > -0.5 and x > -5.8) and not (x > 7.4):
        last = None
        if not (x < 1.2 and z > 4.4):
            continue
    n = np.array((arc[(i + 1) % len(arc)] - arc[i - 1]))
    n = np.array((-n[1], n[0])) / np.linalg.norm(n)
    q = np.array((x, z)) + n * 0.42
    if distance(q[0:1], q[1:2])[0] < 0:
        q = np.array((x, z)) - n * 0.42
    if any(math.hypot(q[0] - gx_, q[1] - gz_) < r for gx_, gz_, r in GATES):
        continue
    if posts and np.hypot(*(q - posts[-1][:2])) < 1.15:
        continue
    posts.append((q[0], q[1], i))
for x, z, _ in posts:
    y = float(height(x, z))
    cylinder(x, -z, y - 0.2, y + 0.78, 0.155, WOOD)
    ring = [(x + 0.175 * math.cos(a), -z + 0.175 * math.sin(a), y + 0.56) for a in np.linspace(0, 2 * math.pi, 13)]
    tube(ring, 0.042, ROPE, 5)
for (x0, z0, i0), (x1, z1, i1) in zip(posts, posts[1:] + posts[:1]):
    if math.hypot(x1 - x0, z1 - z0) > 2.2:
        continue
    y0, y1 = float(height(x0, z0)) + 0.54, float(height(x1, z1)) + 0.54
    tube([(x0 + (x1 - x0) * t, -(z0 + (z1 - z0) * t), y0 + (y1 - y0) * t - 0.22 * 4 * t * (1 - t)) for t in np.linspace(0, 1, 9)], 0.035, ROPE, 5)

# --- the igloo ---
ix, iz, R = IGLOO
base = float(height(ix, iz)) - 0.05
parts.append(blob("igloo", (R * 0.95, R * 0.95, R * 0.95), (ix, -iz, base), material("joint", "#a9cfe6", 0.8), around=24, rings=14))
ROWS = 5
for row in range(ROWS):
    lat0, lat1 = (math.radians(4 + 76 * k / ROWS) for k in (row, row + 1))
    count = max(5, round(13 * math.cos((lat0 + lat1) / 2)))
    for k in range(count):
        a0 = 2 * math.pi * (k + 0.5 * (row % 2)) / count
        a1 = a0 + 2 * math.pi / count
        g = 0.022
        v, f = [], []
        N = 4
        for m in range(N + 1):
            for n_ in range(N + 1):
                lat = lat0 + g + (lat1 - lat0 - 2 * g) * m / N
                a = a0 + g / math.cos(lat) + (a1 - a0 - 2 * g / math.cos(lat)) * n_ / N
                edge = 0.0 if m in (0, N) or n_ in (0, N) else 1.0
                r = R * (0.955 + 0.055 * edge)
                v.append((ix + r * math.cos(lat) * math.sin(a), -iz - r * math.cos(lat) * math.cos(a), base + r * math.sin(lat)))
        for m in range(N):
            for n_ in range(N):
                q = m * (N + 1) + n_
                f.append((q, q + 1, q + N + 2, q + N + 1))
        parts.append(_object("block", v, f, BLOCK))
parts.append(blob("cap", (0.86, 0.80, 0.34), (ix, -iz, base + R * 0.90), SNOW, around=20))
for k in range(7):
    a = 2 * math.pi * k / 7 + 0.3
    s = random.uniform(0.22, 0.34)
    parts.append(blob("drip", (s, s, 0.20), (ix + 0.72 * math.cos(a), -iz + 0.70 * math.sin(a), base + R * 0.80), SNOW))
door = (ix - 0.35, -iz - R * 0.93)
for k in range(9):
    a = math.pi * k / 8
    for back in (0.0, 0.26):
        parts.append(blob("arch", (0.15, 0.20, 0.15), (door[0] + 0.52 * math.cos(a), door[1] - 0.12 + back, base + 0.10 + 0.60 * math.sin(a)), BLOCK, around=10, rings=6))
parts.append(blob("door", (0.47, 0.10, 0.60), (door[0], door[1] - 0.10, base + 0.08), DARK))
parts.append(blob("bank", (1.75, 1.6, 0.16), (ix, -iz, base + 0.02), SNOW, around=24))

# --- little things ---
for x, z, s in ((7.15, -1.7, 1.15), (6.35, -1.25, 0.85)):  # snowmen
    ball((0.36 * s,) * 3, x, z, 0.28 * s, SNOW)
    ball((0.25 * s,) * 3, x, z, 0.76 * s, SNOW)
    ball((0.035 * s, 0.13 * s, 0.035 * s), x, z + 0.30 * s, 0.76 * s, material("carrot", "#ff8a2a"), taper=0.6)
    coal = material("coal", "#2b2e37", 0.6)
    for dx, up, out in ((-0.09, 0.84, 0.225), (0.09, 0.84, 0.225), (0, 0.42, 0.33), (0, 0.27, 0.355)):
        ball((0.032 * s,) * 3, x + dx * s, z + out * s, up * s, coal, around=8, rings=6)
    for side in (-1, 1):
        y = float(height(x, z)) + 0.42 * s
        tube([(x + side * 0.30 * s, -z, y), (x + side * 0.62 * s, -z, y + 0.22 * s)], 0.022 * s, WOOD, 5)
light = material("light", "#ffd98a", 0.4)
light.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (*linear("#ffc55e"), 1)
light.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.8
for x, z in LANTERNS:
    y = float(height(x, z))
    cylinder(x, -z, y - 0.1, y + 0.62, 0.075, WOOD)
    box(x, z, (0.22, 0.22, 0.035), 0.64, WOOD)
    box(x, z, (0.15, 0.15, 0.16), 0.83, light)
    for a in (-1, 1):
        for b in (-1, 1):
            box(x + a * 0.16, z + b * 0.16, (0.026, 0.026, 0.17), 0.83, WOOD, y=y)
    box(x, z, (0.27, 0.27, 0.035), 1.02, WOOD)
    box(x, z, (0.17, 0.17, 0.05), 1.09, WOOD)
for x, z, stack in ((-6.75, 0.55, ((0.36, 0.15), (0.27, 0.12), (0.19, 0.10), (0.13, 0.08))), (-6.15, 0.95, ((0.22, 0.10), (0.15, 0.08)))):  # stones
    up = 0.05
    for w, h in stack:
        ball((w, w * 0.8, h), x, z, up, STONE)
        up += h * 1.6
for x, z, w in ((3.4, -0.75, 0.34), (2.9, -1.15, 0.24), (3.55, -1.2, 0.20)):
    ball((w * 1.3, w, 0.06), x, z, 0.01, STONE)
x, z, turn = -6.75, 2.35, 0.35  # the crate
box(x, z, (0.42, 0.42, 0.34), 0.32, CUT, turn)
y = float(height(x, z))
for up in (0.06, 0.58):
    box(x, z, (0.45, 0.45, 0.055), up, WOOD, turn)
c, s = math.cos(turn), math.sin(turn)
for a in (-1, 1):
    for b in (-1, 1):
        dx, dy = c * a * 0.41 - s * b * 0.41, s * a * 0.41 + c * b * 0.41
        box(x + dx, z - dy, (0.055, 0.055, 0.32), 0.32, WOOD, turn, y=y)
x, z = -3.6, 3.0  # the bucket
y = float(height(x, z))
cylinder(x, -z, y - 0.05, y + 0.42, 0.27, WOOD, 14)
parts.append(blob("water", (0.225, 0.225, 0.03), (x, -z, y + 0.42), SLIDE_ICE, around=14))
for up in (0.10, 0.32):
    tube([(x + 0.28 * math.cos(a), -z + 0.28 * math.sin(a), y + up) for a in np.linspace(0, 2 * math.pi, 15)], 0.022, STONE, 5)
rod = [(-3.75, -1.9, 0.05), (-4.0, -2.0, 0.55), (-4.35, -2.13, 0.95), (-4.72, -2.25, 1.12)]  # the fishing rod
tube(rod, 0.03, WOOD, 6)
tube([rod[-1], (-4.75, -2.26, -0.4)], 0.008, material("line", "#ffffff"), 4)
PINE = material("pine", "#2f8f80", 0.9)
BULBS = [material("bulb%d" % i, c, 0.3) for i, c in enumerate(("#ff5f6d", "#ffd23c", "#5fd0ff"))]
for k, (x, z, s) in enumerate(PINES):
    ball((0.12 * s, 0.12 * s, 0.4 * s), x, z, 0.2 * s, WOOD, around=8, rings=6)
    for w, up in ((0.74, 0.62), (0.57, 1.10), (0.38, 1.55)):
        ball((w * s, w * s, 0.50 * s), x, z, up * s, PINE, taper=0.75, axis=2, around=12)
        ball((w * 0.74 * s, w * 0.74 * s, 0.34 * s), x, z, (up + 0.22) * s, SNOW, taper=0.7, axis=2, around=12)
        if k % 2:  # little lights
            for n in range(6):
                a = 2 * math.pi * (n + up) / 6
                parts.append(blob("bulb", (0.05 * s,) * 3, (x + 0.70 * w * s * math.cos(a), -z + 0.70 * w * s * math.sin(a), float(height(x, z)) + (up - 0.10) * s),
                                  BULBS[n % 3], around=8, rings=6))
for x, z, w in STUMPS:
    y = float(height(x, z))
    cylinder(x, -z, y - 0.1, y + 0.36, w, WOOD, 14)
if LEVEL >= 2:  # the hot spring: warm water in a ring of stones
    sx, sz, sr = SPRING
    parts.append(blob("spring", (sr + 0.16, sr + 0.16, 0.02), (sx, -sz, SPRING_Y), material("warm", "#79ead6", 0.15), around=32, rings=4))
    for k in range(17):
        a = 2 * math.pi * k / 17
        w = random.uniform(0.24, 0.36)
        parts.append(blob("rock", (w, w * 0.85, w * 0.62), (sx + (sr + 0.12) * math.cos(a), -sz + (sr + 0.12) * math.sin(a), 0.02), STONE if k % 4 else SNOW,
                          rot=(0, 0, a), around=10, rings=7))
floes = [(-9.9, 4.4, 0.7), (4.6, 5.2, 0.5), (-10.6, -3.6, 1.2), (9.6, 3.2, 0.8), (10.5, -3.0, 1.1), (5.6, -7.2, 1.0), (-4.0, -7.6, 1.2)]
if LEVEL >= 1:
    floes = floes[:3] + [(11.0, 5.4, 0.8), (18.6, -3.4, 1.1), (5.6, -7.2, 1.0), (-4.0, -7.6, 1.2), (12.5, -7.6, 1.2), (18.8, 2.2, 0.7)]
if LEVEL >= 2:
    floes = [(-18.2, -6.2, 0.8), (18.0, -6.4, 0.9), (-18.0, 6.4, 0.7), (18.2, 6.2, 0.6), (5.9, 6.4, 0.5), (-5.8, -7.0, 0.8), (6.0, -7.2, 0.7), (-6.0, 6.8, 0.5)]  # between the places of the big island
for x, z, s in floes:  # ice floes
    parts.append(blob("floe", (s, s * 0.7, 0.22), (x, -z, WATER_Y + 0.02), SNOW, around=9, rings=6))
    parts.append(blob("floe_ice", (s * 1.03, s * 0.74, 0.2), (x, -z, WATER_Y - 0.07), SLIDE_ICE, around=9, rings=6))
bpy.ops.object.select_all(action="DESELECT")
for o in parts:
    o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
parts[0].name = "Things"
bpy.ops.object.join()
# the beach ball stands alone: penguins may kick it
colours = [material("ball%d" % i, c, 0.35) for i, c in enumerate(("#f2503f", "#ffd23c", "#3f8fe0", "#ffd23c", "#f2503f", "#3f8fe0"))]
beach = blob("Ball", (0.42, 0.42, 0.42), (0, 0, 0), colours[0], around=24, rings=12)
for m in colours[1:]:
    beach.data.materials.append(m)
for p in beach.data.polygons:
    c = p.center
    p.material_index = int((math.atan2(c.y, c.x) + math.pi) / (2 * math.pi) * 6) % 6
beach.rotation_euler = (0.35, 0.3, 0)
beach.location = put(*BALL, float(height(*BALL)) + 0.40)
export(NAME)

# --- the shore for the water shader: brightness = closeness to the ice, WIDE x WIDE m around the middle ---
SIZE = 256 if LEVEL == 0 else 384
WIDE = 24 if LEVEL == 0 else 40
u = (np.arange(SIZE) + 0.5) / SIZE * WIDE - WIDE / 2
wx, wz = np.meshgrid(u, u)
d = np.minimum(distance(wx, wz), np.hypot(wx - HOLE[0], wz - HOLE[1]) - HOLE[2])
near = np.clip(1 + d / 3.0, 0, 1)
pixels = np.ones((SIZE, SIZE, 4), np.float32)
pixels[..., :3] = near[::-1, :, None]  # Blender keeps pictures bottom up
image = bpy.data.images.new("shore", SIZE, SIZE, is_data=True)
image.pixels.foreach_set(pixels.ravel())
image.filepath_raw = os.path.join(OUT, NAME + "_shore.png")
image.file_format = "PNG"
image.save()

# --- where penguins may walk: rows of 0/1, and the ground height in centimetres ---
CELL = 0.3
cx, cz = np.arange(-8.4 if LEVEL < 2 else -16.2, 8.4 if LEVEL == 0 else 16.2, CELL), np.arange(-4.8, 5.1, CELL)
mx, mz = np.meshgrid(cx, cz)
free = distance(mx, mz) > 0.62
for x, z, r in OBSTACLES:
    free &= np.hypot(mx - x, mz - z) > r + 0.25
for x, z, _ in posts:
    free &= np.hypot(mx - x, mz - z) > 0.55
climb = smooth(CLIMB, 5, closed=False)
data = {
    "cell": CELL, "origin": [float(cx[0]), float(cz[0])],
    "free": ["".join("1" if v else "0" for v in row) for row in free],
    "height": [[int(round(v * 100)) for v in row] for row in height(mx, mz)],
    "water": WATER_Y,
    "laps": [0.6, 2.7, -0.1, 0.9] if LEVEL == 0 else [0.3, 1.8, 0.1, 0.9],  # where they swim: x from, to, z from, to
    "shore_size": WIDE,
    "left": float(SHORE[:, 0].min()), "right": float(SHORE[:, 0].max()),
    # where a penguin jumps in and out: [on the ice, in the water]
    "banks": [[[2.2, -2.0], [1.9, 0.3]] if LEVEL == 0 else [[1.7, -2.0], [1.3, 0.2]], [[0.5, 2.6], [0.9, 0.7]]],
    "slide": [[round(float(c), 3) for c in p] for p in path],
    "climb": [[round(float(x), 3), round(float(height(x, z)), 3), round(float(z), 3)] for x, z in climb],
}
if LEVEL >= 2:
    data["outline"] = [[round(float(c), 3) for c in p] for p in SHORE]  # for island_plan.py
    data["spring"] = [SPRING[0], SPRING_Y, SPRING[1], SPRING[2]]
with open(os.path.join(OUT, NAME + ".json"), "w") as out:
    json.dump(data, out, separators=(",", ":"))
print("model map: %d free cells, %d posts" % (free.sum(), len(posts)))
print("\n".join("model |" + "".join("." if v else "#" for v in row) for row in free))
