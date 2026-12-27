"""The cave of crystals on the island of "the last one on the floe" and the ice in the sea round it (docs/references/floe_map.jpg, floe_scene.jpg);
tools and rules as in floe_south.py. The passage of the cave is free as FloeLayout.KINDS says: 1.8 m to each side, 3.1 m high.
Usage: tools/blender/build.sh "floe_south_2.py [name ...]" """
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arena import TAU, smooth  # noqa: E402
from floe_kit import build  # noqa: E402
from floe_south import lump, whole  # noqa: E402
from slide_paint import dye, facing, look, mesh_of, mix  # noqa: E402

ICE, ICE_LIGHT, ICE_DARK, VIOLET = "#7fd8ee", "#d9f8ff", "#3f9fd0", "#9a7cf0"
KINDS = {"blue": ("#4fc4f2", "#a8f0ff", "#3f7fe8"), "violet": ("#a77bff", "#dcc4ff", "#6a5cf0"), "pink": ("#f08cf0", "#ffd2ff", "#9a6cf5")}


def flat(name, v, f, color, kind="soft"):
    """Hard edges, every face with a colour of its own (shade gets the normal of the face)."""
    o = mesh_of(name, [tuple(p) for p in v], f, look(color, kind))
    for p in o.data.polygons:
        p.use_smooth = False
    return o


def outside(o, middle):
    """All faces of a round thing look away from its middle."""
    for p in o.data.polygons:
        if sum(p.normal[k] * (p.center[k] - middle[k]) for k in range(3)) < 0:
            p.flip()
    o.data.update()
    return o


def gem(at, toward, long_, width, kind="blue", sides=6, seed=0, bottom=0.3):
    """A crystal: a prism with a slanted point, light from inside: every face another shade, brighter above."""
    main, light, dark = KINDS[kind]
    d = np.array(toward, float) / np.linalg.norm(toward)
    x = np.cross(d, (0.3, 1.0, 0.2))
    x /= np.linalg.norm(x)
    y = np.cross(d, x)
    at = np.array(at, float)
    turn = seed * 1.7
    v = []
    for h, w in ((-bottom, 0.72), (long_ * 0.68, 1.0)):
        for i in range(sides):
            a = TAU * i / sides + turn
            v.append(at + d * (h + (0.10 * long_ * math.sin(i * 2.4 + seed) if h > 0 else 0)) + (x * math.cos(a) + y * math.sin(a)) * w * width)
    v.append(at + d * long_ + x * width * 0.12)
    f = [[i, (i + 1) % sides, sides + (i + 1) % sides, sides + i] for i in range(sides)] + [[sides + i, sides + (i + 1) % sides, 2 * sides] for i in range(sides)]
    o = outside(flat("gem", v, f, main, "glow"), at + d * long_ * 0.5)

    def shade(p, n, c):
        up = float(np.dot(np.array(p) - at, d)) / long_
        c = mix(mix(c, dark, 0.75 * (1 - smooth(-0.1, 0.65, up))), light, 0.65 * smooth(0.45, 1.0, up))
        side = n.x * -0.45 + n.y * -0.55 + n.z * 0.55
        return mix(c, "#ffffff", 0.60 * max(0.0, side) ** 1.5) if side > 0 else mix(c, "#4a3fb0", 0.45 * -side)
    return dye(o, shade)


def cluster(name, plan, foot):
    """plan: (x, y, lean x, lean y, length, width, kind)."""
    parts = [gem((x, y, 0), (a, b, 1.0), long_, wide, kind, 6 if long_ > 1.2 else 5, k) for k, (x, y, a, b, long_, wide, kind) in enumerate(plan)]
    parts.append(lump((foot, foot * 0.92, 0.26), (0, 0, 0), 12, 2, "#f4f6ff", "#b9b4f0", sink=0.35))
    for x, y, r in ((foot * 0.75, -foot * 0.45, 0.30), (-foot * 0.70, -foot * 0.55, 0.24)):
        parts.append(lump((r, r, r * 0.8), (x, y, 0), 7, 2, low="#c3c8f4", sink=0.3))
    return whole(name, parts)


def crystal():
    return cluster("crystal", [(0, 0.05, 0.04, 0.0, 4.2, 0.66, "violet"), (-0.55, -0.10, -0.26, -0.06, 2.9, 0.48, "blue"), (0.58, 0.0, 0.30, 0.0, 2.5, 0.46, "pink"), (0.10, -0.58, 0.05, -0.28, 1.75, 0.38, "blue"),
                               (-0.10, 0.55, -0.10, 0.30, 2.1, 0.42, "blue"), (0.62, -0.58, 0.50, -0.45, 1.15, 0.26, "violet"), (-0.70, -0.60, -0.55, -0.40, 1.05, 0.25, "pink"), (-0.75, 0.50, -0.6, 0.3, 1.1, 0.26, "violet")], 1.35)


def crystal_small():
    return cluster("crystal_small", [(0, 0.05, 0.06, 0.0, 1.75, 0.38, "blue"), (-0.40, -0.05, -0.38, -0.05, 1.25, 0.29, "violet"), (0.42, 0.0, 0.42, 0.05, 1.10, 0.28, "pink"), (0.05, -0.42, 0.05, -0.45, 0.80, 0.23, "violet"), (-0.05, 0.42, -0.1, 0.45, 0.9, 0.25, "blue")], 0.98)


# --- the cave ---

def cave():
    """A hill of ice, 9 x 7 m, with a passage from its front to its back; snow on top, crystals grow round both mouths and it shines inside."""
    rnd = random.Random(8)
    parts = []
    # the mouth: the same line for the skin and for the passage. Nothing inside |x| < 1.8, z < 3.1
    mouth = [(-1.86, -0.4), (-1.98, 1.0), (-1.90, 2.1), (-1.84, 3.10), (-1.05, 3.55), (0.10, 3.95), (1.10, 3.60), (1.84, 3.12), (1.95, 2.2), (1.90, 0.9), (1.86, -0.4)]
    n = len(mouth)
    # the skin of the hill as arches from the left foot over the top to the right foot, one behind the other
    outline = [(-4.55, -0.4), (-4.65, 1.5), (-4.35, 3.4), (-3.60, 5.0), (-2.10, 6.05), (0.10, 6.55), (2.20, 6.00), (3.65, 4.9), (4.40, 3.3), (4.62, 1.4), (4.55, -0.4)]
    arches = ((-3.72, 0.90), (-2.55, 0.985), (-0.9, 1.05), (0.9, 1.06), (2.5, 0.99), (3.72, 0.90))
    grid = []
    for j, (y, k) in enumerate(arches):
        row = []
        for i, (x, z) in enumerate(outline):
            q = 0.0 if i in (0, n - 1) else 0.22
            row.append(np.array((x * k + rnd.uniform(-q, q), y + rnd.uniform(-1, 1) * (0.0 if j in (0, 5) else 0.30), z * (k if z > 0 else 1) + rnd.uniform(-q, q))))
        grid.append(row)
    f, v = [], [p for row in grid for p in row]
    for j in range(5):
        for i in range(n - 1):
            a, b, c, d = j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i
            f += [[a, b, c], [a, c, d]] if (i + j) % 2 else [[a, b, d], [b, c, d]]
    skin = outside(flat("skin", v, f, ICE), (0, 0, 0))

    def ice(p, m, c):
        c = mix(mix(c, ICE_DARK, 0.65 * (1 - smooth(-0.3, 3.8, p.z))), VIOLET, 0.55 * smooth(0.2, 3.6, p.x + 0.4 * p.y) * (1 - 0.5 * smooth(2.5, 6, p.z)))
        side = m.x * -0.5 + m.y * -0.35 + m.z * 0.6
        return mix(c, ICE_LIGHT, 0.75 * max(0.0, side)) if side > 0 else mix(c, "#3c5cc0", 0.35 * -side)
    parts.append(dye(skin, ice))
    # both fronts between the outline and the mouth, bulging like blocks of ice
    for s, row in ((-1, grid[0]), (1, grid[-1])):
        mid = []
        for i in range(n):
            a, b = np.array(row[i]), np.array((mouth[i][0], s * 3.72, mouth[i][1]))
            t = 0.52 + 0.10 * (-1) ** i
            mid.append(a * (1 - t) + b * t + (0, s * (0.55 if i % 2 else 0.12) * (0.6 if i in (0, n - 1) else 1), 0))
        inner = [np.array((x, s * 3.62, z)) for x, z in mouth]
        v = list(row) + mid + inner
        f = []
        for j in range(2):
            for i in range(n - 1):
                a, b, c, d = j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i
                f += [[a, b, c], [a, c, d]] if i % 2 else [[a, b, d], [b, c, d]]
        o = flat("front", v, f, "#5cc6e6", "glow")  # it shines a little: often the sun is behind it
        for p in o.data.polygons:
            if p.normal.y * s < 0:
                p.flip()
        o.data.update()
        parts.append(dye(o, lambda p, m, c: mix(ice(p, m, c), "#b79cff", 0.60 * (1 - smooth(1.9, 3.1, math.hypot(p.x, max(0.0, p.z - 1.6)))))))
        # icicles hang from the brim above the way
        for x, z, long_ in ((-1.35, 3.62, 0.50), (-0.65, 3.88, 0.70), (0.15, 4.05, 0.92), (0.80, 3.88, 0.60), (1.40, 3.60, 0.46)):
            w = 0.15
            v = [(x + w * math.cos(a), s * 3.72 + w * math.sin(a), z) for a in (0.3, 2.4, 4.5)] + [(x, s * 3.72, z - long_)]
            parts.append(dye(outside(flat("icicle", v, [[0, 1, 3], [1, 2, 3], [2, 0, 3]], "#bff2ff", "glow"), (x, s * 3.72, z - 0.1)), lambda p, m, c: mix(c, "#ffffff", 0.5 * max(0.0, -m.x))))
    # the passage: facets of light, violet in the middle, turquoise at both ends
    ys = (-3.62, -2.0, -0.6, 0.9, 2.2, 3.62)
    v = []
    for j, y in enumerate(ys):
        for i, (x, z) in enumerate(mouth):
            out = 0.0 if j in (0, 5) or i in (0, n - 1) else rnd.uniform(0.0, 0.30)
            v.append((x + math.copysign(out, x) * (z < 3.2), y + (rnd.uniform(-0.3, 0.3) if 0 < j < 5 else 0), z + out * (z > 3.0)))
    f = []
    for j in range(5):
        for i in range(n - 1):
            a, b, c, d = j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i
            f += [[a, b, c], [a, c, d]] if (i + j) % 2 else [[a, b, d], [b, c, d]]
    o = flat("inside", v, f, "#a45cf5", "glow")
    for p in o.data.polygons:
        if p.normal.x * -p.center.x + p.normal.z * (1.6 - p.center.z) < 0:
            p.flip()
    o.data.update()
    tones = {}

    def light(p, m, c):
        key = (round(m.x, 3), round(m.y, 3), round(m.z, 3))
        t = tones.setdefault(key, rnd.uniform(0, 1))
        c = mix(mix(c, "#5a4be0", 0.8 * t), "#4fd8f0", 0.85 * smooth(1.6, 3.7, abs(p.y)) * (0.5 + 0.5 * t))
        return mix(mix(c, "#ff9cf5", 0.45 * (t > 0.72)), "#2f2a90", 0.35 * (1 - smooth(-0.4, 1.4, p.z)))
    parts.append(dye(o, light))
    # crystals round the mouths and on the slopes
    for k, (x, y, a, b, long_, wide, kind) in enumerate((
            (-2.75, -3.9, -0.16, -0.30, 2.3, 0.44, "blue"), (-3.5, -3.75, -0.40, -0.25, 3.7, 0.62, "violet"), (-4.5, -3.0, -0.55, -0.15, 2.2, 0.48, "blue"), (-2.35, -4.2, -0.05, -0.45, 1.05, 0.28, "pink"),
            (2.65, -3.9, 0.14, -0.28, 1.9, 0.42, "blue"), (3.45, -3.8, 0.34, -0.28, 3.1, 0.58, "pink"), (4.45, -3.1, 0.50, -0.10, 3.9, 0.66, "violet"), (2.35, -4.25, 0.25, -0.50, 0.95, 0.27, "violet"), (3.4, -4.4, 0.3, -0.6, 1.2, 0.30, "blue"),
            (-4.6, 0.6, -0.55, 0.05, 2.6, 0.55, "pink"), (4.65, 0.9, 0.55, 0.10, 2.4, 0.55, "blue"), (-2.9, 3.8, -0.2, 0.30, 2.6, 0.52, "violet"), (-3.8, 3.4, -0.5, 0.3, 1.9, 0.42, "blue"),
            (2.8, 3.8, 0.2, 0.32, 3.3, 0.58, "blue"), (3.8, 3.3, 0.5, 0.3, 2.2, 0.46, "pink"), (2.4, 4.15, -0.02, 0.5, 1.0, 0.28, "violet"), (-2.4, 4.15, 0.0, 0.5, 1.1, 0.28, "pink"))):
        parts.append(gem((x, y, 0), (a, b, 1.0), long_, wide, kind, 6 if long_ > 1.5 else 5, k))
    for k, (x, y, z, a, b, long_, wide, kind) in enumerate(((-3.3, -1.6, 4.6, -0.45, -0.30, 2.0, 0.42, "violet"), (3.5, -1.2, 4.3, 0.55, -0.35, 2.1, 0.44, "pink"), (3.4, 1.9, 4.5, 0.5, 0.3, 1.6, 0.38, "blue"), (-3.4, 1.7, 4.4, -0.5, 0.35, 1.7, 0.38, "blue"))):
        parts.append(gem((x, y, z), (a, b, 1.0), long_, wide, kind, 6, k + 3))
    parts.append(hood(grid, n))
    for x, y, r in ((-3.4, -4.7, 0.55), (4.3, -4.3, 0.6), (-5.0, -1.2, 0.8), (5.0, -0.9, 0.75), (-4.7, 2.6, 0.8), (4.8, 2.6, 0.8)):
        parts.append(lump((r * 1.3, r, r * 0.5), (x, y, 0), 9, 2, low="#b9c4f0", sink=0.35))
    return whole("cave", parts)


def hood(grid, n):
    """Thick snow on the top of the hill, hanging over the ice in tongues."""
    rows = []
    cols = 15
    for j, t in enumerate((0.0, 0.10, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 4.90, 5.0)):
        row = []
        for i in range(cols):
            wave = 0.55 * math.sin(1.9 * j + 0.6) + 0.35 * math.sin(3.3 * j)
            e = -1 + 2 * i / (cols - 1)
            x = 5.0 + e * (2.15 + 0.32 * wave * abs(e))              # along the arch, in points of the outline
            y = min(max(t + (0.10 * math.sin(2.1 * i) if j not in (0, 12) else 0), 0), 5)
            a, b = int(min(x, n - 1.001)), int(min(y, 4.999))
            p = (grid[b][a] * (1 - x + a) + grid[b][a + 1] * (x - a)) * (1 - y + b) + (grid[b + 1][a] * (1 - x + a) + grid[b + 1][a + 1] * (x - a)) * (y - b)
            away = np.array((p[0] * 0.8, p[1] * 0.35, p[2] - 1.0))
            away /= np.linalg.norm(away)
            thick = 0.42 if 0 < i < cols - 1 else 0.02
            if j in (0, 12):  # tongues in front and behind
                s = -1 if j == 0 else 1
                p = p + (0, s * 0.34, -0.20 - 0.38 * (0.5 + 0.5 * math.sin(2.35 * i + j)))
                thick = 0.10
            elif j in (1, 11):
                p = p + (0, (-1 if j == 1 else 1) * 0.40, 0)
            row.append(p + away * thick)
        rows.append(row)
    v = [p for row in rows for p in row]
    f = [(j * cols + i, j * cols + i + 1, (j + 1) * cols + i + 1, (j + 1) * cols + i) for j in range(len(rows) - 1) for i in range(cols - 1)]
    o = facing(mesh_of("hood", [tuple(p) for p in v], f, look("#fbfdff")), (0, 0, 1))
    return dye(o, lambda p, m, c: mix(c, "#b4cdf0", 0.85 * max(0.0, 0.62 - m.z) + 0.12 * max(0.0, m.x)))


# --- the sea ---

def berg(name, peaks, seed):
    """Soft toy ice in the sea: peaks = (x, y, half x, half y, height, how far the top leans); the water is at 0."""
    rnd = random.Random(seed)
    parts = []
    for x, y, a, b, high, lean in peaks:
        n = 8 if a > 2.5 else 6
        k = [rnd.uniform(0.84, 1.12) for _ in range(n)]
        up = [rnd.uniform(-0.05, 0.05) * high for _ in range(n)]
        turn = rnd.uniform(0, 1)
        rings = ((1.0, -1.0), (1.03, 0.30), (0.86, high * 0.48), (0.66, high * 0.90))
        slant = 0.32 * high / a
        v = []
        for j, (q, h) in enumerate(rings):
            for i in range(n):
                t = TAU * (i + turn) / n
                w = max(0.0, h) / high
                v.append((x + a * q * k[i] * math.cos(t) + lean * w, y + b * q * k[i] * math.sin(t), h + w * (slant * a * q * math.cos(t) * math.copysign(1, lean) + up[i])))
        f = []
        for j in range(len(rings) - 1):
            for i in range(n):
                f.append([j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i])
        o = outside(flat("berg", v, f, "#a9e4f2"), (x, y, high * 0.3))
        parts.append(dye(o, lambda p, m, c: mix(mix(mix(c, "#1fb6c4", 0.95 * (1 - smooth(-0.4, high * 0.5, p.z))), "#eefbff", 0.55 * max(0.0, -0.6 * m.x - 0.4 * m.y + 0.5 * m.z)), "#5f9fd8", 0.30 * max(0.0, m.x))))
        # a thick soft hat of snow
        v = []
        for q, h in ((0.80, -0.30), (0.78, 0.12), (0.52, 0.42)):
            v += [(x + a * q * k[i] * math.cos(TAU * (i + turn) / n) + lean * 0.9, y + b * q * k[i] * math.sin(TAU * (i + turn) / n), high * 0.90 + slant * 0.9 * a * min(q, 0.7) * math.cos(TAU * (i + turn) / n) * math.copysign(1, lean) + up[i] + h * (0.6 + 0.16 * a) - (0.45 * (i % 2) if h < 0 else 0)) for i in range(n)]
        f = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(2) for i in range(n)] + [[2 * n + i for i in range(n)]]
        o = facing(mesh_of("hat", v, f, look("#fbfdff")), (0, 0, 1))
        parts.append(dye(o, lambda p, m, c: mix(c, "#b9d6f0", 0.7 * max(0.0, 0.6 - m.z))))
    return whole(name, parts)


def floe(name, a, b, seed, n=9):
    """A flat piece of ice."""
    rnd = random.Random(seed)
    k = [(0.80, 1.12, 1.02, 0.86, 1.15)[(i * 2 + seed) % 5] * rnd.uniform(0.95, 1.06) for i in range(n)]
    v = []
    for q, h in ((0.94, -1.0), (1.03, 0.06), (1.0, 0.42), (0.90, 0.55)):
        v += [(a * q * k[i] * math.cos(TAU * i / n), b * q * k[i] * math.sin(TAU * i / n), h) for i in range(n)]
    f = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(3) for i in range(n)] + [[3 * n + i for i in range(n)]]
    o = outside(flat("floe", v, f, "#a4e2f0"), (0, 0, -0.2))
    return whole(name, [dye(o, lambda p, m, c: mix("#fbfdff", "#e6f1fb", 0.5 + 0.5 * math.sin(p.x + p.y)) if m.z > 0.3 else mix(mix(c, "#35b6cb", 0.85 * (1 - smooth(-0.5, 0.35, p.z))), "#ecfbff", 0.4 * max(0.0, -m.x - 0.3 * m.y)))])


if __name__ == "__main__":
    build({"cave": cave, "crystal": crystal, "crystal_small": crystal_small,
           "iceberg_0": lambda: berg("iceberg_0", ((0, 0, 4.2, 3.2, 6.6, 0.7), (4.3, -0.8, 2.4, 2.0, 2.9, -0.2), (-3.9, -0.6, 2.2, 1.9, 1.8, 0.1)), 3),
           "iceberg_1": lambda: berg("iceberg_1", ((-0.6, 0, 3.1, 2.7, 4.4, -0.6), (2.6, 0.5, 1.9, 1.8, 2.2, 0.2)), 5),
           "iceberg_2": lambda: berg("iceberg_2", ((0, 0, 3.5, 2.8, 3.1, 0.4),), 9),
           "floe_0": lambda: floe("floe_0", 2.5, 2.2, 4, 10), "floe_1": lambda: floe("floe_1", 1.8, 1.5, 11, 7)})
