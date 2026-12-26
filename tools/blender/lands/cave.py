"""The crystal cave (docs/references/island_3.jpg): an icy hill with a dark blue inside and big shining crystals to play on."""
import math

import numpy as np

from place_base import Land, blob, ease, material, turned
from shapes import _object, crystal

FRONT, BACK = 0.05, -2.95
# where they stand (x, z), and for each its crystals: x, z, tilt to the side and to the front, length, width, colour
CRYSTALS = [
    ((-1.75, 1.45), [(-2.10, 0.75, -0.10, 0.10, 1.60, 0.31, "pink"), (-2.55, 0.95, -0.45, 0.25, 0.90, 0.20, "blue"), (-1.68, 0.86, 0.42, 0.25, 0.80, 0.17, "blue")]),
    ((-1.0, -0.15), [(-1.45, -0.85, -0.25, 0.10, 0.95, 0.19, "violet"), (-1.20, -0.70, 0.35, 0.3, 0.55, 0.13, "pink")]),
    ((-0.50, -0.90), [(-0.42, -1.75, 0.02, 0.05, 1.95, 0.34, "blue"), (-0.92, -1.62, -0.38, 0.15, 1.20, 0.24, "blue")]),
    ((0.45, -0.70), [(0.42, -1.55, 0.22, 0.10, 1.50, 0.29, "pink"), (0.12, -1.28, -0.12, 0.35, 0.75, 0.18, "pink"), (0.90, -1.42, 0.50, 0.25, 0.85, 0.19, "violet")]),
    ((1.10, -0.10), [(1.48, -0.85, 0.22, 0.10, 0.90, 0.19, "blue"), (1.28, -0.68, -0.30, 0.3, 0.50, 0.12, "violet")]),
    ((1.60, 1.30), [(1.95, 0.62, -0.20, 0.15, 0.85, 0.18, "blue"), (1.68, 0.74, -0.55, 0.3, 0.50, 0.12, "blue")]),
    ((2.60, 1.45), [(2.55, 0.62, 0.08, 0.10, 1.50, 0.29, "violet"), (2.95, 0.80, 0.55, 0.25, 0.75, 0.16, "pink")]),
]
COLORS = {"blue": ("#8fe6ff", "#5cc6f5", "#3a9fe6", "#d6f7ff"), "pink": ("#f9b4f5", "#e885e6", "#c65fd2", "#ffe0fb"),
          "violet": ("#c3aaff", "#9f7cf0", "#7b59d6", "#e9ddff")}


def facets(name, verts, faces, colors, look):
    """A shape with hard edges, every face in its own colour: colors = names from look."""
    o = _object(name, verts, faces, look[colors[0]])
    kinds = list(dict.fromkeys(colors))
    for k in kinds[1:]:
        o.data.materials.append(look[k])
    for p, c in zip(o.data.polygons, colors):
        p.use_smooth = False
        p.material_index = kinds.index(c)
    return o


def arch(a, wide, high, power=0.8):
    """a = 0 the left foot, 0.5 the top, 1 the right foot."""
    t = math.pi * (1 - a)
    c, s = math.cos(t), math.sin(t)
    return math.copysign(abs(c) ** power, c) * wide, max(s, 0.0) ** power * high


def outer(a, v):
    """The outside of the hill; v = 0 in front, 1 at the back. Returns x, z, height."""
    wide = 2.62 * (1 - 0.62 * v ** 2.6)
    high = (3.22 + 0.34 * math.sin(math.pi * min(v * 1.5, 1)) + 0.10 * math.sin(a * 13 + 1.0) * math.sin(v * 5)) * (1 - 0.50 * v ** 4)
    x, h = arch(a, wide, high)
    return x - 0.28 * h / 3.3, FRONT + (BACK - FRONT) * v, h


def inner(a, v):
    x, h = arch(a, 2.02 - 0.72 * v, 2.72 - 0.95 * v, 0.75)
    return x - 0.12 * h / 2.7, FRONT + (BACK + 0.55 - FRONT) * v, h


def hill(land):
    rng = np.random.default_rng(4)
    look = {k: material(k, c, r) for k, c, r in (
        ("ice0", "#c9ecf8", 0.4), ("ice1", "#a9dcf0", 0.4), ("ice2", "#8fcce8", 0.4), ("ice3", "#78b9de", 0.4),
        ("in0", "#4a6fc0", 0.6), ("in1", "#3b51a4", 0.6), ("in2", "#3a3f8e", 0.6), ("in3", "#2b2c6c", 0.6), ("in4", "#5d47a6", 0.6), ("in5", "#8a5cc4", 0.6))}
    n, rows = 14, 5
    verts, faces, colors = [], [], []

    def add(point):
        x, z, h = point
        verts.append((x, -z, float(land.height(x, z)) - 0.12 + h if h > 0.02 else float(land.height(x, z)) - 0.15))
        return len(verts) - 1
    out = [[add(np.array(outer(i / n, j / rows)) + rng.uniform(-1, 1, 3) * (0.13, 0.12 if j else 0.05, 0.10 if 0 < i < n else 0)) for i in range(n + 1)] for j in range(rows + 1)]
    ins = [[add(np.array(inner(i / n, j / 4)) + rng.uniform(-1, 1, 3) * (0.09, 0.12 if j else 0.05, 0.09 if 0 < i < n else 0)) for i in range(n + 1)] for j in range(5)]
    # half way from the outer to the inner edge the front sticks out a little
    mid = []
    for i in range(n + 1):
        p = (np.array(outer(i / n, 0)) + np.array(inner(i / n, 0))) / 2 + rng.uniform(-1, 1, 3) * (0.08, 0.06, 0.06)
        mid.append(add((p[0], p[1] + 0.22, p[2] if 0 < i < n else 0)))

    def grid(rows_, pick, turn):
        for j in range(len(rows_) - 1):
            for i in range(n):
                q = [rows_[j][i], rows_[j][i + 1], rows_[j + 1][i + 1], rows_[j + 1][i]]
                for tri in ([q[0], q[1], q[2]], [q[0], q[2], q[3]]) if (i + j) % 2 else ([q[0], q[1], q[3]], [q[1], q[2], q[3]]):
                    faces.append(tri if turn else tri[::-1])
                    colors.append(pick(i, j))
    ice = lambda i, j: "ice%d" % rng.choice([0, 1, 1, 2, 3])  # noqa: E731
    grid(out, ice, False)
    grid([out[0], mid, ins[0]], lambda i, j: "ice%d" % rng.choice([0, 0, 1, 2] if j == 0 else [1, 2, 3, 3]), True)

    def deep(i, j):
        if j == 0:
            return rng.choice(["in0", "in1"] if i < 9 else ["in5", "in4"])
        if i > 9:
            return rng.choice(["in4", "in5", "in2"])
        return rng.choice(["in1", "in2"]) if j == 1 else rng.choice(["in2", "in3"])
    grid(ins, deep, True)
    for row, names, turn in ((ins[-1], ["in2", "in3", "in4"], False), (out[-1], ["ice1", "ice2"], True)):  # the walls at the back
        centre = np.mean([verts[k] for k in row], axis=0)
        verts.append((centre[0], centre[1] + 0.1, verts[row[0]][2] - 0.1))
        for i in range(n):
            tri = [row[i], row[i + 1], len(verts) - 1]
            faces.append(tri if turn else tri[::-1])
            colors.append(rng.choice(names))
    facets("hill", verts, faces, colors, look)
    return look


def snow_cap(land):
    """Thick snow on the hill: hangs over the opening in soft drops."""
    n, rows = 44, 15

    def drip(a):
        return 0.14 + 0.24 * math.sin(a * 17.0 + 0.6) ** 2 * (1 if a < 0.75 else 0.6) + 0.42 * math.exp(-((a - 0.23) / 0.045) ** 2) + 0.30 * math.exp(-((a - 0.80) / 0.04) ** 2)

    def point(u, v, inside):
        far = v ** 1.15
        wave = 0.045 * math.sin(far * 21 + 1) + 0.03 * math.sin(far * 9)
        a0, a1 = 0.150 + wave, 0.850 - wave * 0.8
        a = a0 + (a1 - a0) * u
        reach = drip(a) * min(1, 7 * min(u, 1 - u) + 0.45)
        long = (BACK - FRONT) * -0.93
        w = -reach + (long + reach) * v  # the way from the lower edge in front, over the corner, to the back
        x, z, h = outer(a, max(w, 0) / (FRONT - BACK))
        x1, _, h1 = outer(min(a + 0.01, 1), max(w, 0) / (FRONT - BACK))
        x0, _, h0 = outer(max(a - 0.01, 0), max(w, 0) / (FRONT - BACK))
        side = np.array((-(h1 - h0), 0.0, x1 - x0))
        side /= np.linalg.norm(side)
        if w < 0:  # down the face
            x, h = x + side[0] * w, h + side[2] * w
            z += 0.16 * min(1, -w / 0.2)
        k = float(ease((w + 0.22) / 0.55))
        way = side * k + np.array((0, 1.0, 0)) * (1 - k)
        way /= np.linalg.norm(way)
        thick = 0.30 * (max(0, 1 - abs(2 * u - 1) ** 7) * max(0, 1 - abs(2 * v - 1) ** 9)) ** 0.5
        thick = thick * (1 + 0.42 * math.sin(a * 11 + far * 5)) if not inside else -0.12
        return np.array((x, -z, h)) + np.array((way[0], -way[1], way[2])) * thick + np.array((0, 0, float(land.height(x, z)) - 0.12))
    verts = [tuple(point(i / n, (j / rows) ** 1.25, False)) for j in range(rows + 1) for i in range(n + 1)]
    faces = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(rows) for i in range(n)]
    # the edge goes back under the snow
    rim = [i for i in range(n)] + [j * (n + 1) + n for j in range(rows)] + [rows * (n + 1) + n - i for i in range(n)] + [(rows - j) * (n + 1) for j in range(rows)]
    uv = [(k % (n + 1) / n, (k // (n + 1) / rows) ** 1.25) for k in rim]
    base = len(verts)
    verts += [tuple(point(u, v, True)) for u, v in uv]
    faces += [(rim[(k + 1) % len(rim)], rim[k], base + k, base + (k + 1) % len(rim)) for k in range(len(rim))]
    _object("snow_cap", verts, faces, land.snow)


def boulder(land, x, z, r, tall, look, seed, snow=True):
    """A block of ice with a snowy top."""
    rng = np.random.default_rng(seed)
    n = 6
    at = land.at(x, z)
    turn = rng.uniform(0, 1)
    rings = []
    for h, k in ((-0.2, 1.08), (tall * 0.62, 0.98), (tall, 0.72)):
        rings.append([(at[0] + r * k * math.cos(turn + math.tau * i / n) * rng.uniform(0.92, 1.08), at[1] + r * k * math.sin(turn + math.tau * i / n) * rng.uniform(0.92, 1.08),
                       at[2] + h + rng.uniform(-0.04, 0.04)) for i in range(n)])
    verts = [p for ring in rings for p in ring]
    faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(2) for i in range(n)] + [tuple(2 * n + i for i in range(n))]
    facets("boulder", verts, faces, ["ice%d" % rng.choice([0, 1, 1, 2, 3]) for _ in faces], look)
    if snow:
        turned("boulder_snow", [(r * 0.80, tall - 0.10), (r * 0.90, tall - 0.02), (r * 0.82, tall + 0.10), (r * 0.5, tall + 0.17), (0.02, tall + 0.18)], at, land.snow, 9)


def build():
    spots = []
    for _, group in CRYSTALS:
        for c in group:
            spots.append((c[0], c[1], c[6]))

    def paint(x, z):
        inside = ease((2.05 - np.abs(x)) / 0.35) * ease((0.70 - z + 0.25 * np.sin(x * 2.6)) / 0.7) * ease((z + 3.3) / 0.2)
        layers = [(inside * 0.9, "#8cc4ea"), (inside * ease((-0.4 - z) / 2.0) * 0.8, "#5a78cc")]
        for px, pz, c in spots:  # coloured light round the crystals
            near = np.exp(-((x - px) ** 2 + (z - pz - 0.12) ** 2) / 0.20)
            layers.append((near * 0.55, {"blue": "#7fdcff", "pink": "#f0a6f5", "violet": "#b79bff"}[c]))
        return layers
    land = Land("cave", paint=paint)
    look = hill(land)
    snow_cap(land)
    for i, (x, z, r, tall, snow) in enumerate(((-2.95, -0.75, 0.62, 1.75, True), (-2.72, 0.12, 0.50, 1.05, True), (2.62, -0.62, 0.62, 1.55, True), (3.02, 0.02, 0.36, 0.62, True),
                                               (-3.02, 1.05, 0.30, 0.42, True))):
        boulder(land, x, z, r, tall, look, 20 + i, snow)
    for x, z, r in ((-0.6, 1.9, 0.13), (0.9, 2.2, 0.17), (2.9, 2.0, 0.14), (-2.9, 2.0, 0.12)):  # lumps of snow
        blob("lump", (r * 1.3, r, r * 0.7), land.at(x, z, 0.01), land.snow, around=9, rings=5)
    icicle = material("icicle", "#d3f2fc", 0.35)
    for a, long in ((0.27, 0.62), (0.335, 0.32), (0.44, 0.26), (0.62, 0.30), (0.695, 0.58), (0.76, 0.30)):
        x, z, h = inner(a, 0)
        top = (x, -(z + 0.10), float(land.height(x, z)) + h + 0.12)
        turned("icicle", [(0.01, -long), (0.05, -long * 0.55), (0.13, 0.0), (0.12, 0.12)], top, icicle, 6, True)
    # the crystals: seven clusters, each a part with one note
    shades = {c: [material("%s%d" % (c, i), code, 0.4) for i, code in enumerate(codes)] for c, codes in COLORS.items()}
    for k, (stand, group) in enumerate(CRYSTALS):
        gems = []
        for x, z, side, front, long, wide, color in group:
            gem = crystal("gem", land.at(x, z, -0.12), (side, -front, 1.0), long + 0.12, wide, shades[color][0], 6)
            for m in shades[color][1:]:
                gem.data.materials.append(m)
            for p in gem.data.polygons:
                i = p.index
                p.material_index = (0, 1, 2, 1, 0, 2)[i % 6] if i < 6 else (3, 0, 1, 0, 3, 1)[i % 6] if i < 12 else 0
            gems.append(gem)
        x, z = group[0][0], group[0][1]
        land.part("Gem%d" % k, gems, land.at(x, z))
        land.mark("stand%d" % k, *stand)
        land.mark("gem%d" % k, x, z, group[0][4] * 0.55)
        for c in group:
            blob("pebble", (0.13, 0.11, 0.08), land.at(c[0] + 0.24, c[1] + 0.20, 0.02), look["ice2" if c[1] > 0 else "in0"], around=6, rings=4)
            land.block(c[0], c[1], c[5] * 0.7)
    # walls: the inside is free
    for side in (-1, 1):
        land.block_box(side * 2.25, -0.9, 0.75, 1.9)
        land.block(side * 1.5, -2.1, 0.5)
    land.block_box(0, -2.60, 2.2, 0.5)
    for x, z, r in ((-2.95, -0.75, 0.5), (-2.72, 0.12, 0.45), (2.62, -0.62, 0.5), (3.02, 0.02, 0.3), (-3.02, 1.05, 0.2)):
        land.block(x, z, r)
    land.finish(care=(0.3, 2.5), tap=(0.0, -0.8, 1.4, 2.7))
