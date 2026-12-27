"""The pirate port, a small arena of "the last one on the floe" (docs/references/floe_port.jpg).
Usage: tools/blender/build.sh "floe_port.py [name ...]". Sizes: FloeArena.KINDS; front = -Y (the z of KINDS is -y here)."""
import math
import os
import sys

import bmesh
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import floe_kit  # noqa: E402
from floe_kit import M, SNOW, build, put  # noqa: E402
from floe_north import BEAM, DARK, TAU, arch, block, done, door, mark, soft, strip, turned, window  # noqa: E402
from shapes import _object, blob, sheet, tube  # noqa: E402
from slide_kit import ROPE, box, log  # noqa: E402

HULL = (("hull0", "#b06f3e"), ("hull1", "#a26336"), ("hull2", "#bb7a46"))
DECK = (("deck0", "#d9a266"), ("deck1", "#cd9459"), ("deck2", "#e2ae73"))
TRIM = ("trim", "#e6ac4e")
RAIL = ("rail", "#cb8a4c")
POST = ("post", "#a86d3f")
SAIL = ("sail", "#fff0cf")
METAL = ("metal", "#66615e")
HOOP = ("hoop", "#98938f")
HOLE = ("hole", "#23212c")
BLACK = ("black", "#34323f")
WHITE = ("white", "#ffffff")
CORK = ("cork", "#f0563f")
SAND = ("sandstone", "#f3d6a6")
STONE = ("warmstone", "#b5aca4")
STONE2 = ("warmstone2", "#9c928b")


# --- tools ---

def look_to(part, way):
    """Turns an open surface so that it looks that way (a direction, or a point -> direction)."""
    total = 0.0
    for p in part.data.polygons:
        total += p.normal.dot(way(p.center) if callable(way) else way) * p.area
    if total < 0:
        part.data.flip_normals()
    return part


def board(a, b, y0, y1, top, what, groove=0.045, thick=0.25, sides=True):
    """One board of a floor from x = a to b, lying across it from y0 to y1; top(x) = its exact height, only its long edges are lower."""
    e = min(0.05, (b - a) * 0.2)
    line = [(a, top(a) - groove), (a + e, top(a + e)), (b - e, top(b - e)), (b, top(b) - groove)]
    face = _object("board", [(x, y, z) for x, z in line for y in (y0, y1)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(3)], M(what))
    look_to(face, (0, 0, 1))
    mark(face, "shade", lambda p: 0.42 if min(abs(p.x - a), abs(p.x - b)) < 0.01 else 0.0)
    out = [face]
    if sides:
        for y, way in ((y0, -1), (y1, 1)):
            rim = [(x, y, z) for x, z in line] + [(b, y, top(b) - thick), (a, y, top(a) - thick)]
            out.append(mark(look_to(_object("rim", rim, [tuple(range(6))], M(what)), (0, way, 0)), "shade", 0.12))
    return out


def around_x(parts):
    """Boards that lie along x instead of across: swaps x and y."""
    for p in parts:
        for v in p.data.vertices:
            v.co.x, v.co.y = v.co.y, v.co.x
        p.data.flip_normals()
        p.data.update()
    return parts


def wraps(x, y, z, r, count=2, around=6):
    """Rope wound round a post."""
    step = 0.075
    line = []
    for k in range(count):
        line += [(r + 0.005, z + step * k), (r + 0.05, z + step * (k + 0.5))]
    line.append((r + 0.005, z + step * count))
    return mark(put(turned(line, ROPE, around), (x, y, 0)), "shade", lambda p: 0.0 if math.hypot(p.x - x, p.y - y) > r + 0.02 else 0.4)


def post(x, y, low, high, r=0.16, what=POST, rope=None, around=6, count=2):
    """A round post with a pale, slightly domed top."""
    parts = [put(turned([(r * 1.06, low), (r, high - 0.05), (r * 0.82, high)], what, around), (x, y, 0)), put(turned([(r * 0.82, high), (0.0, high + 0.025)], DECK[2], around), (x, y, 0))]
    if rope is not None:
        parts.append(wraps(x, y, rope, r, count, around))
    return parts


def batten(x, y, top, wide=0.14, high=0.05):
    """A low bar across a sloping way, for the feet (10 triangles)."""
    w = wide / 2
    line = [(x - w, top(x - w) - 0.02), (x - w * 0.6, top(x - w * 0.6) + high), (x + w * 0.6, top(x + w * 0.6) + high), (x + w, top(x + w) - 0.02)]
    verts = [(a, b, z) for a, z in line for b in (-y, y)]
    return look_to(_object("batten", verts, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(3)] + [(0, 2, 4, 6), (1, 7, 5, 3)], M(POST)), (0, 0, 1))


def rope_line(a, b, sag, r=0.045, around=3, steps=5):
    a, b = np.array(a, float), np.array(b, float)
    return tube("line", [tuple(a + (b - a) * t - (0, 0, sag * 4 * t * (1 - t))) for t in np.linspace(0, 1, steps + 1)], r, M(ROPE), around=around, steps=1)


def cord(a, b, r=0.03, what=ROPE):
    """A thin rope of three sides, without ends (6 triangles)."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    s = np.cross(d, (0.13, 0.21, 0.97) if abs(d[2]) < 0.9 else (1, 0.1, 0))
    s /= np.linalg.norm(s)
    t = np.cross(d, s)
    ring = [s * math.cos(TAU * k / 3 + 0.5) * r + t * math.sin(TAU * k / 3 + 0.5) * r for k in range(3)]
    o = _object("cord", [tuple(p + q) for p in (a, b) for q in ring], [(k, (k + 1) % 3, 3 + (k + 1) % 3, 3 + k) for k in range(3)], M(what))
    middle = (a + b) / 2
    return look_to(o, lambda c: tuple(np.array(c) - middle - d * np.dot(np.array(c) - middle, d)))


def little_fish(at, size, what, turn=0.0, roll=0.0):
    parts = [blob("fish", (0.5, 0.16, 0.26), (0, 0, 0), M(what), around=6, rings=4)]
    tail = [(0.40, 0, 0), (0.80, 0, 0.28), (0.70, 0, 0.0), (0.80, 0, -0.28)]
    for s in (-1, 1):
        parts.append(look_to(_object("tail", [(x, y + 0.03 * s, z) for x, y, z in tail], [(0, 1, 2), (0, 2, 3)], M(what)), (0, s, 0)))
        parts.append(look_to(_object("eye", [(-0.29 + 0.06 * math.cos(a), 0.145 * s, 0.05 + 0.06 * math.sin(a)) for a in np.linspace(0, TAU, 6)[:-1]], [tuple(range(5))], M(BLACK)), (0, s, 0)))
    return [put(p, at, turn, size, 0.0, roll) for p in parts]


# --- the ship ---

LEVEL = (1.5, 1.2, 0.85, 0.4, -0.1, -0.7, -1.4, -3.0)
WIDE = (2.32, 2.42, 2.50, 2.56, 2.55, 2.45, 2.20, 1.50)
BOW = (0.0, 0.05, 0.88, 1.18, 1.14, 0.92, 0.50, 0.0)
STERN = (0.0, 0.05, 0.20, 0.28, 0.26, 0.18, 0.05, 0.0)
END = 6.6


def hull_at(k, z):
    """The outside of the hull seen from above, at the height z: k = 0..16 from the stern along the right side round the bow and back."""
    w, bow, stern = (float(np.interp(-z, [-v for v in LEVEL], t)) for t in (WIDE, BOW, STERN))
    side = -1 if k <= 8 else 1
    k = min(k, 16 - k)
    if k <= 4:
        return np.array((END + stern + (-END * 2 - stern) * k / 4, side * w, z))
    a = math.pi / 2 * (k - 4) / 4
    return np.array((-END - bow * math.sin(a), side * w * math.cos(a) ** 0.85 if k < 8 else 0.0, z))


def hull_out(k, z):
    if k in (0, 16):
        return np.array((0, -1.0 if k == 0 else 1.0, 0))
    d = hull_at(k + 1, z) - hull_at(k - 1, z)
    n = np.array((d[1], -d[0], 0.0))
    if abs(k - 8) > 4:
        n = np.array((0.0, math.copysign(1.0, k - 8), 0.0))
    n = n / np.linalg.norm(n)
    return n if np.dot(n, hull_at(k, z) - (-5.0 if 4 <= k <= 12 else hull_at(k, z)[0], 0, z)) > 0 else -n


def hull():
    """Rows of boards; the straight sides need no points between their ends."""
    parts = []
    ks = (0, 4, 5, 6, 7, 8, 9, 10, 11, 12, 16)
    n = len(ks)

    def at(k, z, d):
        return tuple(hull_at(k, z) + hull_out(k, z) * d + ((d, 0, 0) if k in (0, 16) else (0, 0, 0)))
    for j in range(6):
        high, low = LEVEL[j], LEVEL[j + 1]
        what = RAIL if j == 0 else HULL[(j * 2) % 3]
        deep = 0.05
        rows = ((high, 0.0), (high - (high - low) * 0.18, deep), (low + (high - low) * 0.18, deep), (low, 0.0))
        verts = [at(k, z, d) for z, d in rows for k in ks]
        part = _object("row", verts, [(r * n + k, r * n + k + 1, r * n + k + n + 1, r * n + k + n) for r in range(3) for k in range(n - 1)], M(what))
        look_to(part, lambda c: (min(0.0, c.x + 5.5), c.y, 0))
        layer = part.data.attributes.new("shade", "FLOAT", "POINT")
        for i in range(len(verts)):
            layer.data[i].value = 0.42 if i < n or i >= 3 * n else 0.0
        parts.append(part)
        stern = []
        for z, d in rows:
            stern += [at(0, z, d), at(16, z, d)]
        part = look_to(_object("stern", stern, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(3)], M(what)), (1, 0, 0))
        layer = part.data.attributes.new("shade", "FLOAT", "POINT")
        for i in range(8):
            layer.data[i].value = 0.42 if i < 2 or i > 5 else 0.0
        parts.append(part)
    low = [tuple(hull_at(k, z)) for z in (-1.4, -3.0) for k in ks]
    parts.append(look_to(_object("keel", low, [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)], M(DARK)), lambda c: (min(0.0, c.x + 5.5), c.y, 0)))
    # a golden band, the stem with its curl
    z = 0.86
    parts.append(tube("band", [tuple(hull_at(k, z) + hull_out(k, z) * 0.05) for k in ks], 0.085, M(TRIM), around=5, steps=1))
    parts.append(log((hull_at(0, z)[0] + 0.04, -hull_at(16, z)[1] - 0.09, z), (hull_at(0, z)[0] + 0.04, hull_at(16, z)[1] + 0.09, z), 0.085, TRIM, 5))
    stem = [(-END - BOW[k] - 0.05, 0, LEVEL[k]) for k in (6, 5, 4)] + [(-7.88, 0, 0.22), (-8.10, 0, 0.44), (-8.32, 0, 0.40), (-8.36, 0, 0.18), (-8.20, 0, 0.08), (-8.10, 0, 0.20)]
    parts.append(tube("stem", stem, [0.13, 0.15, 0.15, 0.14, 0.13, 0.115, 0.10, 0.09, 0.08], M(TRIM), around=6, steps=1, up=(0, 1, 0)))
    return parts


def cannon(x, side):
    """A gun port in the side of the ship with a short round muzzle."""
    z = 0.38
    parts = [soft((0.74, 0.14, 0.66), (0, -2.60, z), RAIL, 0.05), look_to(_object("port", [(a * 0.26, -2.675, z + b * 0.23) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], M(HOLE)), (0, -1, 0))]
    barrel = turned([(0.15, 0.0), (0.14, 0.34), (0.20, 0.40), (0.12, 0.50)], METAL, 8)
    parts += [put(barrel, (0, -2.62, z), 0, 1, math.pi / 2), put(turned([(0.12, 0.50), (0.0, 0.42)], HOLE, 8), (0, -2.62, z), 0, 1, math.pi / 2)]
    return [put(p, (x, 0, 0), 0.0 if side < 0 else math.pi) for p in parts]


def bulwark(x0, x1, side, rich=0):
    """The low wall of the deck: x0..x1, 0.28 thick, up to 2.2."""
    y = 2.2 * side
    parts = [box((x1 - x0 - 0.1, 0.18, 0.7), ((x0 + x1) / 2, y, 1.82), DARK)]
    for s in (-1, 1):
        for j in range(2):
            low, high = 1.5 + 0.30 * j, 1.8 + 0.30 * j
            face = [(x0 + 0.05, y + 0.09 * s, low), (x1 - 0.05, y + 0.09 * s, low), (x0 + 0.05, y + 0.125 * s, low + 0.05), (x1 - 0.05, y + 0.125 * s, low + 0.05),
                    (x0 + 0.05, y + 0.125 * s, high - 0.05), (x1 - 0.05, y + 0.125 * s, high - 0.05), (x0 + 0.05, y + 0.09 * s, high), (x1 - 0.05, y + 0.09 * s, high)]
            part = look_to(_object("side", face, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(3)], M(HULL[(2 * j) % 3])), (0, s, 0))
            parts.append(mark(part, "shade", lambda p: 0.4 if abs(p.y - y) < 0.11 else 0.0))
    if rich:  # 1 the stern, -1 the bow: the rail climbs in a curve and ends in a curl
        line = [(x0, y, 2.14), (x0 + 1.0, y, 2.16), (x1 - 0.7, y, 2.24), (x1 - 0.18, y, 2.40), (x1 + 0.02, y, 2.62), (x1 + 0.16, y, 2.60), (x1 + 0.14, y, 2.44)]
        if rich < 0:
            line = [(x0 + x1 - x, y, z) for x, y, z in line]
        parts.append(tube("cap", line, [0.10, 0.10, 0.11, 0.12, 0.12, 0.10, 0.08], M(TRIM), around=6, steps=1, wide=1.3))
        n = 5 if rich > 0 else 0
        for i in range(n):
            x = x0 + 0.3 + (x1 - x0 - 0.75) * i / (n - 1)
            for s in (-1, 1):
                parts.append(box((0.13, 0.05, 0.48), (x, y + 0.13 * s, 1.80), TRIM))
    else:
        parts.append(soft((x1 - x0, 0.36, 0.15), ((x0 + x1) / 2, y, 2.14), RAIL, 0.05))
    for x in (x0 + 0.09, x1 - 0.09):
        parts.append(box((0.19, 0.33, 0.74), (x, y, 1.84), RAIL))
    return parts


def sail(corners, belly, cols=6, rows=5, dip=0.0, seams=3, way=(-1, 0, 0)):
    """Cloth between four corners (upper left, upper right, lower right, lower left), blown out towards "way"; both sides."""
    a, b, c, d = (np.array(p, float) for p in corners)
    way = np.array(way, float)

    def at(u, v):
        p = (a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + c * u) * v
        full = math.sin(math.pi * u) ** 0.7 * math.sin(math.pi * min(1.0, 0.04 + 0.86 * v)) ** 0.8
        return p + way * belly * full + np.array((0, 0, dip * v * math.sin(math.pi * u)))
    verts = [tuple(at(i / cols, j / rows)) for j in range(rows + 1) for i in range(cols + 1)]
    n = cols + 1
    faces = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(rows) for i in range(cols)]
    out = []
    for s in (-1, 1):
        part = look_to(_object("sail", verts, faces, M(SAIL)), tuple(way * s))
        shade, wind = part.data.attributes.new("shade", "FLOAT", "POINT"), part.data.attributes.new("alpha", "FLOAT", "POINT")
        for k in range(len(verts)):
            i, j = k % n, k // n
            shade.data[k].value = (0.07 if i % 2 else 0.0) + (0.13 if i in (0, cols) else 0.0) + 0.16 * abs(j / rows - 0.45) * 2
            wind.data[k].value = 0.85  # sails glow a little, so that they stay warm and light from both sides
        out.append(part)
    return out


def yard(a, b, r=0.10):
    a, b = np.array(a, float), np.array(b, float)
    parts = [tube("yard", [tuple(a), tuple((a + b) / 2), tuple(b)], [r * 0.7, r * 1.15, r * 0.7], M(POST), around=5, steps=1, up=(0.3, 0.2, 0.9))]
    for t in (0.06, 0.94):
        parts.append(blob("end", (r * 1.05,) * 3, tuple(a + (b - a) * (0.0 if t < 0.5 else 1.0)), M(TRIM), around=6, rings=3))
    for t in (0.25, 0.75):  # the ropes the sail hangs on
        parts.append(put(turned([(r * 1.15, -0.05), (r * 1.55, 0.0), (r * 1.15, 0.05)], ROPE, 5), tuple(a + (b - a) * t), 0, 1, math.pi / 2 if abs(b[1] - a[1]) > abs(b[0] - a[0]) else 0, math.pi / 2 if abs(b[0] - a[0]) > abs(b[1] - a[1]) else 0))
    return parts


def galleon():
    def flat(x0, x1, y0, y1, z, what):
        return look_to(_object("flat", [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], M(what)), (0, 0, 1))

    parts = hull() + [box((13.2, 4.64, 0.2), (0, 0, 1.35), DARK)]
    # the deck: boards along the ship, of three pieces each
    n = 9
    for i in range(n):
        a, b = -2.3 + 4.6 * i / n, -2.3 + 4.6 * (i + 1) / n
        cuts = [-END, -2.4 - 1.1 * (i % 3), 2.9 - 1.3 * (i % 2), END]
        for k in range(3):
            parts += around_x(board(a, b, cuts[k] + 0.012, cuts[k + 1] - 0.012, lambda x: 1.5, DECK[(i * 2 + k) % 3], 0.035, sides=False))
    for t in (-1, 1):  # its edge
        parts.append(flat(-END, END, *sorted((2.245 * t, 2.33 * t)), 1.5, DECK[1]))
        parts.append(flat(*sorted(((END - 0.03) * t, (END + 0.01) * t)), -2.3, 2.3, 1.499, DECK[1]))
    # a grating over the hold, as flat as the deck
    x, wide, deep = -3.5, 0.95, 0.75
    parts.append(flat(x - wide, x + wide, -deep, deep, 1.505, HOLE))
    for s in (-1, 1):
        parts += [box((2 * wide + 0.24, 0.15, 0.10), (x, s * deep, 1.50), RAIL), box((0.15, 2 * deep, 0.10), (x + s * wide, 0, 1.50), RAIL)]
    for k in range(1, 6):
        parts.append(flat(x - wide + 2 * wide * k / 6 - 0.055, x - wide + 2 * wide * k / 6 + 0.055, -deep, deep, 1.530, POST))
    for k in range(1, 5):
        parts.append(flat(x - wide, x + wide, -deep + 2 * deep * k / 5 - 0.055, -deep + 2 * deep * k / 5 + 0.055, 1.532, POST))
    for side in (-1, 1):
        parts += bulwark(-6.4, -3.6, side, -1) + bulwark(-1.0, 1.0, side) + bulwark(3.6, 6.4, side, 1)
        for x in (-3.0, -0.4, 2.2):
            parts += cannon(x, side)
        for x in (4.35, 5.55):
            parts += window(0.50, 0.52, (x, side * 2.60, 0.36), 0 if side < 0 else math.pi, False)
        # a round window with a golden ring near the bow
        ring = [turned([(0.34, 0.0), (0.34, 0.12), (0.22, 0.14)], TRIM, 9), turned([(0.23, 0.10), (0.0, 0.13)], ("glass", "#5fb7e6"), 9)]
        parts += [put(p, (-5.3, side * 2.58, 0.38), 0, 1, -math.pi / 2 * side) for p in ring]
        # rope ladders
        foot, top = 2.24, 0.24
        for x in (-0.72, 0.0, 0.72):
            parts.append(cord((x, side * foot, 2.16), (x * 0.2, side * top, 8.9), 0.035))
        for k in range(1, 10):
            t = 0.075 * k
            y, z, w = foot + (top - foot) * t, 2.16 + 6.74 * t, 0.72 * (1 - 0.8 * t)
            parts.append(cord((-w - 0.04, side * y, z), (w + 0.04, side * y, z), 0.028))
    for y in (-1.45, 1.45):
        parts += window(0.66, 0.56, (END + 0.36, y, 0.32), math.pi / 2, False)
    # the mast
    parts += [turned([(0.50, 1.50), (0.50, 1.62), (0.40, 1.70), (0.36, 1.90)], METAL, 10), turned([(0.34, 1.5), (0.32, 5.0), (0.22, 9.6), (0.12, 11.9)], POST, 9), blob("ball", (0.17, 0.17, 0.17), (0, 0, 11.95), M(TRIM), around=7, rings=4)]
    for z, r in ((2.75, 0.33), (4.7, 0.325), (7.0, 0.28)):
        parts.append(wraps(0, 0, z, r, 1, 9))
    # the crow's nest
    z = 9.45
    parts += [turned([(0.25, z - 0.35), (0.62, z), (0.70, z + 0.02)], RAIL, 10), turned([(0.70, z), (0.86, z + 0.68)], HULL[0], 10), turned([(0.80, z + 0.70), (0.64, z + 0.05), (0.0, z + 0.05)], DARK, 10)]
    parts += [turned([(0.74, z + 0.14), (0.80, z + 0.18), (0.78, z + 0.26)], TRIM, 10), turned([(0.86, z + 0.60), (0.95, z + 0.66), (0.93, z + 0.76), (0.80, z + 0.78), (0.76, z + 0.68)], RAIL, 10)]
    parts.append(tube("snow", [(0.86 * math.cos(a), 0.86 * math.sin(a), z + 0.80) for a in np.linspace(0.4, 2.7, 5)], [0.02, 0.10, 0.12, 0.10, 0.02], M(SNOW), around=5, steps=1))
    # sails: the big one, the small one above, one towards the stern and one towards the bow; nothing lower than 2.9 m over the deck
    parts += yard((-0.42, -3.0, 7.35), (-0.42, 3.0, 7.35), 0.12) + sail(((-0.5, -2.75, 7.3), (-0.5, 2.75, 7.3), (-0.75, 3.05, 4.55), (-0.75, -3.05, 4.55)), 1.05, 6, 5, 0.45)
    parts += yard((-0.36, -2.05, 9.15), (-0.36, 2.05, 9.15), 0.10) + sail(((-0.42, -1.85, 9.1), (-0.42, 1.85, 9.1), (-0.5, 2.4, 7.55), (-0.5, -2.4, 7.55)), 0.6, 6, 3, 0.25)
    for s in (-1, 1):  # sheets of the big sail
        parts.append(cord((-0.75, 3.05 * s, 4.55), (0.9, 2.2 * s, 2.2)))
    parts += yard((0.2, 0, 4.75), (5.5, 0, 5.05), 0.10) + yard((0.2, 0, 6.9), (4.3, 0, 8.5), 0.09)
    parts += sail(((0.45, 0, 6.9), (4.1, 0, 8.3), (5.2, 0, 5.12), (0.45, 0, 4.85)), 0.40, 6, 4, 0, way=(0, -1, 0))
    parts += sail(((-0.92, 0, 8.72), (-0.88, 0, 8.72), (-2.25, 0, 5.0), (-5.6, 0, 4.75)), 0.40, 4, 5, 0, way=(0, -1, 0))
    for s in (-1, 1):
        parts += [cord((-5.6, 0, 4.75), (-6.3, 2.2 * s, 2.2)), cord((5.45, 0, 5.05), (6.2, 2.2 * s, 2.3))]
    parts += [cord((-0.3, 0, 9.2), (-5.65, 0, 4.72)), cord((0.15, 0, 9.3), (4.3, 0, 8.5))]
    # the black flag with a white fish
    n = 6

    def cloth(t, z):
        return (0.12 + 1.75 * t, 0.16 * math.sin(t * 5.2) * t ** 0.5, 11.72 - 0.16 * t + z)
    for s in (-1, 1):
        verts = [cloth(i / n, z * (1 - 0.18 * i / n) + (0.0)) for i in range(n + 1) for z in (0.0, -0.98)]
        verts[-2:] = [cloth(1.0, -0.02), cloth(1.0, -0.82)]
        verts.append(cloth(0.80, -0.44))
        verts = [(x, y + 0.004 * s, z) for x, y, z in verts]
        k = 2 * (n - 1)
        part = _object("flag", verts, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)] + [(k, 2 * n + 2, k + 2), (k, k + 1, 2 * n + 2), (k + 1, k + 3, 2 * n + 2)], M(BLACK))
        fish = [cloth(0.38 + 0.21 * math.cos(a), -0.46 + 0.20 * math.sin(a)) for a in np.linspace(0, TAU, 9)[:-1]] + [cloth(0.56, -0.46), cloth(0.73, -0.30), cloth(0.73, -0.62)]
        mesh = _object("fish", [(x, y + 0.05 * s, z) for x, y, z in fish], [tuple(range(8)), (8, 10, 9)], M(WHITE))
        eye = _object("eye", [(x, y + 0.065 * s, z) for x, y, z in (cloth(0.27 + 0.022 * math.cos(a), -0.42 + 0.036 * math.sin(a)) for a in np.linspace(0, TAU, 6)[:-1])], [tuple(range(5))], M(BLACK))
        for one in (part, mesh, eye):
            look_to(one, (0, s, 0))
            parts.append(mark(one, "alpha", lambda p: 0.001 + 0.42 * max(0.0, p.x - 0.12) / 1.75))
    return done("galleon", parts, 0.08)


# --- ways up ---

def plank():
    lean = 0.2963

    def top(x):
        return 0.75 + lean * x
    parts, n = [], 11
    for i in range(n):
        parts += board(-2.7 + 5.4 * i / n, -2.7 + 5.4 * (i + 1) / n, -1.0, 1.0, top, DECK[(i * 2) % 3], thick=0.2)
    a = -math.atan(lean)
    long_ = 5.36 / math.cos(a)
    under = 0.125
    parts.append(box((long_, 1.96, 0.05), (0, 0, 0.75 - 0.20), DARK, roll=a))
    for y in (-0.72, 0.72):
        parts.append(soft((long_, 0.18, 0.16), (0.02, y, 0.75 - under - 0.09), POST, 0.04, roll=a))
    for i in range(7):  # battens for the feet
        x = -2.25 + 0.75 * i
        parts.append(batten(x, 0.86, top))
    for s in (-1, 1):
        for x in (-2.52, 2.52):
            parts.append(put(turned([(0.07, 0.0), (0.045, 0.045), (0.0, 0.055)], METAL, 6), (x, 0.8 * s, top(x) - 0.01), 0, 1, 0, a))
    return done("plank", parts, 0.1)


def dock():
    parts, n = [], 15
    for i in range(n):
        far = 0.05 * ((i * 7) % 3 - 1)
        parts += board(-6.0 + 0.8 * i, -5.2 + 0.8 * i, -1.7 + min(0, far), 1.7, lambda x: 1.8, DECK[(i * 2) % 3])
    parts.append(box((11.9, 3.3, 0.04), (0, 0, 1.57), DARK))
    for y in (-1.25, 1.25):
        parts.append(soft((11.9, 0.26, 0.28), (0, y, 1.44), POST, 0.05))
    xs = (-5.75, -1.95, 1.95, 5.75)
    for x in xs:
        parts += post(x, 1.62, -3.8, 2.82, 0.17, rope=2.40)
        parts += post(x, -1.72, -3.8, 1.93, 0.17, rope=1.30, count=1)
        parts.append(box((0.22, 3.2, 0.22), (x, 0, 1.28), POST))
    parts.append(soft((11.7, 0.12, 0.26), (0, 1.62, 1.93), RAIL, 0.04))
    for a, b in zip(xs, xs[1:]):
        for z, sag in ((2.55, 0.12), (2.32, 0.12)):
            parts.append(rope_line((a, 1.60, z), (b, 1.60, z), sag, 0.05))
        parts.append(rope_line((a, -1.80, 1.42), (b, -1.80, 1.42), 0.28, 0.045))  # hangs under the front edge
    for x, y, w in ((-4.6, 1.45, 0.5), (3.4, 1.42, 0.7), (0.2, 1.48, 0.4)):
        parts.append(blob("snow", (w, 0.20, 0.10), (x, y, 1.79), M(SNOW), around=8, rings=4))
    for x in (xs[0], xs[2]):
        parts.append(blob("cap", (0.18, 0.18, 0.10), (x, 1.62, 2.85), M(SNOW), around=8, rings=4))
    return done("dock", parts, 0.08)


def dock_ramp():
    lean = 0.3462

    def top(x):
        return 0.9 + lean * x
    parts, n = [], 10
    for i in range(n):
        parts += board(-2.6 + 0.52 * i, -2.08 + 0.52 * i, -1.7, 1.7, top, DECK[(i * 2) % 3], thick=0.16)
    for i in range(7):
        x = -2.08 + 0.52 * (i + 1)
        parts.append(batten(x, 1.35, top))
    # both sides: standing planks under a beam
    m = 8
    for s in (-1, 1):
        for i in range(m):
            a, b = -2.6 + 5.2 * i / m, -2.6 + 5.2 * (i + 1) / m
            line = [(a, 1.60), (a + 0.05, 1.65), (b - 0.05, 1.65), (b, 1.60)]
            part = _object("side", [(x, y * s, z) for x, y in line for z in (-0.35, top(x) - 0.10)], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(3)], M(HULL[(i * 2) % 3]))
            parts.append(mark(look_to(part, (0, s, 0)), "shade", lambda p: 0.4 if abs(p.y) < 1.62 else 0.0))
        a, b = (-2.55, 1.68 * s, top(-2.55) - 0.15), (2.55, 1.68 * s, top(2.55) - 0.15)
        parts.append(soft((math.dist(a, b), 0.14, 0.22), (0, 1.68 * s, 0.75), RAIL, 0.045, roll=-math.atan(lean)))
        parts += post(2.42, 1.72 * s, -0.4, 1.95, 0.15, rope=1.38) + post(-2.2, 1.72 * s, -0.4, 0.27, 0.13)
    for i in range(4):  # the high end
        a, b = -1.65 + 3.3 * i / 4, -1.65 + 3.3 * (i + 1) / 4
        part = _object("end", [(2.56, a, -0.35), (2.56, b, -0.35), (2.56, b, 1.72), (2.56, a, 1.72)], [(0, 1, 2, 3)], M(HULL[(i * 2) % 3]))
        parts.append(look_to(part, (1, 0, 0)))
    for x, y in ((-1.4, -1.72), (0.9, 1.72)):
        parts.append(blob("snow", (0.6, 0.18, 0.16), (x, y, 0.0), M(SNOW), around=9, rings=4))
    return done("dock_ramp", parts)


# --- the watch tower ---

def lookout():
    parts = [turned([(1.98, -0.4), (1.93, 0.6), (1.78, 1.8), (1.70, 3.0), (1.76, 3.95)], SAND, 14)]

    def wall(z):
        return float(np.interp(z, (-0.4, 0.6, 1.8, 3.0, 3.95), (1.98, 1.93, 1.78, 1.70, 1.76)))
    n = 13
    for i in range(n):  # grey stones round the foot
        a, b = TAU * (i + 0.5) / n, TAU * (i + 1.5) / n
        mid = (a + b) / 2 % TAU
        if min(mid, TAU - mid) < 0.4:
            continue
        high = 0.45 + 0.14 * (i * 5 % 3)
        parts.append(block([(r * math.sin(q), -r * math.cos(q), z) for q, r, z in ((a, 1.98, -0.3), (b, 1.98, -0.3), (b, 1.95, high), (a, 1.95, high))], (0, 0, high / 2), (STONE, STONE2)[i % 2], 0.07))
    for a, z, w, h in ((0.75, 1.35, 0.5, 0.30), (1.3, 2.4, 0.42, 0.28), (2.1, 1.5, 0.5, 0.32), (2.7, 2.7, 0.45, 0.28), (3.5, 1.7, 0.5, 0.3), (4.2, 2.6, 0.42, 0.3), (4.9, 1.4, 0.45, 0.3), (5.6, 2.35, 0.5, 0.3), (0.35, 3.0, 0.45, 0.26)):
        d = w / 2 / wall(z)
        parts.append(block([((wall(q) - 0.02) * math.sin(p), -(wall(q) - 0.02) * math.cos(p), q) for p, q in ((a - d, z), (a + d, z), (a + d, z + h), (a - d, z + h))], (0, 0, z + h / 2), (("sand2", "#cdb795"), STONE)[int(a * 10) % 2], 0.05))
    # the door with an arch of stones
    parts += [put(p, (0, -1.90, 0)) for p in door(1.0, 1.75, HULL, -0.02, 3) if not p.name.startswith("arch")]
    m, w0, w1 = 7, 0.54, 0.84
    for k in range(m):
        def at(q, w):
            foot = 0.24
            if q < foot:
                return (-w, -0.1 + 1.33 * q / foot)
            if q > 1 - foot:
                return (w, -0.1 + 1.33 * (1 - q) / foot)
            r = math.pi * (q - foot) / (1 - 2 * foot)
            return (-w * math.cos(r), 1.23 + w * math.sin(r))
        c = [at(k / m, w0), at((k + 1) / m, w0), at((k + 1) / m, w1), at(k / m, w1)]
        parts.append(block([(x, -1.93 + 0.03 * z, z) for x, z in c], None, (STONE2, STONE)[k % 2], 0.10, out=(0, -1, 0)))
        rim = [(c[3][0], -1.94, c[3][1]), (c[2][0], -1.94, c[2][1]), (c[2][0], -1.5, c[2][1]), (c[3][0], -1.5, c[3][1])]
        parts.append(look_to(_object("rim", rim, [(0, 1, 2, 3)], M(STONE2)), lambda p: (p.x, 0, max(0.0, p.z - 1.2))))
    # the gallery
    parts += [turned([(1.74, 3.70), (2.10, 3.98), (2.10, 4.10)], DARK, 14), turned([(2.10, 4.02), (2.0, 4.12), (0.0, 4.12)], DECK[1], 16)]
    k = 14
    for i in range(k):
        a, b = TAU * i / k, TAU * (i + 1) / k
        for r, z in ((2.09, 1), (1.98, -1)):
            quad = [(r * math.cos(a), r * math.sin(a), 4.05), (r * math.cos(b), r * math.sin(b), 4.05), (r * math.cos(b), r * math.sin(b), 4.78), (r * math.cos(a), r * math.sin(a), 4.78)]
            parts.append(look_to(_object("board", quad, [(0, 1, 2, 3)], M(HULL[(i * 2) % 3])), lambda p: (p.x * z, p.y * z, 0)))
    for z, r in ((4.10, 2.12), (4.80, 2.08)):
        parts.append(turned([(r - 0.14, z - 0.09), (r + 0.06, z - 0.09), (r + 0.09, z), (r - 0.15, z + 0.09)], RAIL, 14))
    for i in range(6):
        a = TAU * (i + 0.5) / 6
        c, s = math.cos(a), math.sin(a)
        parts += [log((1.96 * c, 1.96 * s, 4.1), (1.88 * c, 1.88 * s, 5.95), 0.12, POST, 5), log((1.68 * c, 1.68 * s, 3.35), (2.08 * c, 2.08 * s, 3.95), 0.11, POST, 4)]
    # the roof: straw in sheaves, a thick cap of snow
    n = 16
    straw = []
    for i in range(n):
        a, b = TAU * i / n - 0.03, TAU * (i + 1) / n + 0.03
        low = 0.10 * (i * 5 % 3 - 1)
        pts = []
        for r, z, d in ((2.42, 5.52 + low, 0.0), (2.46, 5.62 + low, 0.0), (1.45, 6.42, 0.0), (0.45, 7.2, 0.0)):
            for t, up in ((0.0, 0.0), (0.5, 0.08), (1.0, 0.0)):
                q = a + (b - a) * t
                pts.append(((r + up) * math.cos(q), (r + up) * math.sin(q), z + up + 0.03 * (i % 2)))
        part = _object("straw", pts, [(3 * j + e, 3 * j + e + 1, 3 * j + e + 4, 3 * j + e + 3) for j in range(3) for e in (0, 1)], M((("straw0", "#d39a55"), ("straw1", "#c48a48"), ("straw2", "#dfab68"))[(i * 2) % 3]))
        look_to(part, lambda p: (p.x, p.y, 2.5))
        layer = part.data.attributes.new("shade", "FLOAT", "POINT")
        for v in range(12):
            layer.data[v].value = 0.38 if v % 3 != 1 else 0.0
        straw.append(part)
    parts += straw
    parts.append(look_to(turned([(2.44, 5.47), (1.43, 6.33), (0.0, 7.1)], DARK, 16), (0, 0, -1)))
    parts.append(turned([(1.62, 6.18), (1.72, 6.36), (1.42, 6.78), (0.86, 7.12), (0.42, 7.50), (0.0, 7.70)], SNOW, 15, 0.12, 5))
    for a in (1.9, 3.3, 5.6):
        parts.append(blob("drift", (0.7, 0.24, 0.24), (2.05 * math.cos(a), 2.05 * math.sin(a), -0.02), M(SNOW), rot=(0, 0, a + math.pi / 2), around=8, rings=4))
    return done("lookout", parts)


# --- things to hide behind ---

def one_crate(half, high, planks=4, tone=0):
    """A chunky crate: broad frames with rounded edges, sunken planks and a slanting board on each side."""
    frame, parts = (RAIL, ("frame1", "#d59a5c"))[tone % 2], []
    e, wide, sunk = 0.045, 0.15, 0.06
    mid = high / 2
    verts, faces, corner = [], [], {}
    sides = [((1, 0, 0), (0, 1, 0), half), ((-1, 0, 0), (0, -1, 0), half), ((0, 1, 0), (-1, 0, 0), half), ((0, -1, 0), (1, 0, 0), half), ((0, 0, 1), (1, 0, 0), mid)]
    for w, (out, across, far) in enumerate(sides):
        o, x = np.array(out, float), np.array(across, float)
        y = np.cross(o, x)
        a, b = half, half if out[2] else mid
        for ring, k in ((e, 0.0), (wide, 0.0), (wide + 0.02, sunk)):
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                if ring == e:
                    corner[(w, sx, sy)] = len(verts)
                verts.append(o * (far - k) + x * sx * (a - ring) + y * sy * (b - ring) + (0, 0, mid))
        n = len(verts) - 12
        faces += [(n + r + i, n + r + (i + 1) % 4, n + r + 4 + (i + 1) % 4, n + r + 4 + i) for r in (0, 4) for i in range(4)]
        r = wide + 0.02
        for i in range(planks):
            p0, p1 = -a + r + 2 * (a - r) * i / planks, -a + r + 2 * (a - r) * (i + 1) / planks
            quad = [tuple(o * (far - sunk) + x * p + y * q + (0, 0, mid)) for p, q in ((p0, r - b), (p1, r - b), (p1, b - r), (p0, b - r))]
            parts.append(mark(look_to(_object("plank", quad, [(0, 1, 2, 3)], M(HULL[(i * 2 + w) % 3])), tuple(o)), "shade", 0.06 if i % 2 else 0.16))
        c = np.array((a - r, b - r))
        d = c / np.linalg.norm(c)
        s = np.array((-d[1], d[0])) * 0.085
        line = [-c - s, -c + s, c + s, c - s]
        lift = far - 0.012
        top = [o * lift + x * p[0] * 0.98 + y * p[1] * 0.98 + (0, 0, mid) for p in line]
        low = [p - o * 0.05 for p in top]
        slant = _object("slant", [tuple(p) for p in top + low], [(0, 1, 2, 3), (0, 1, 5, 4), (2, 3, 7, 6)], M(frame))
        for f in slant.data.polygons:
            f.use_smooth = False
        parts.append(slant)
        look_to(slant, lambda p, q=o: tuple(np.array(p) - np.array((0, 0, mid)) - q * (far - 0.3)))
    part = _object("frame", [tuple(v) for v in verts], faces, M(frame))
    where = [verts[i] for i in corner.values()]
    part_mesh = part.data
    for f in part_mesh.polygons:
        f.use_smooth = False
    edges = bmesh.new()  # the rounded edges between the sides
    for p in where:
        edges.verts.new(p)
    for s1 in (-1, 1):
        for s2 in (-1, 1):  # the bottom, not seen
            edges.verts.new((s1 * (half - e), s2 * half, 0.0))
            edges.verts.new((s1 * half, s2 * (half - e), 0.0))
    bmesh.ops.convex_hull(edges, input=edges.verts)
    drop = [f for f in edges.faces if max(abs(f.normal.x), abs(f.normal.y), abs(f.normal.z)) > 0.98]
    bmesh.ops.delete(edges, geom=drop, context="FACES_ONLY")
    bmesh.ops.recalc_face_normals(edges, faces=edges.faces)
    mesh = part_mesh.copy()
    edges.to_mesh(mesh)
    edges.free()
    rim = _object("edge", [tuple(v.co) for v in mesh.vertices], [tuple(p.vertices) for p in mesh.polygons], M(DECK[2]))
    look_to(rim, lambda p: (p.x, p.y, p.z - mid))
    return parts + [part, rim]


def crates():
    parts = [put(p, (-0.62, 0, 0)) for p in one_crate(0.6, 1.2)] + [put(p, (0.64, -0.05, 0)) for p in one_crate(0.6, 1.2, 4, 1)]
    parts += [put(p, (0, 0, 1.2), 0.0) for p in one_crate(0.6, 1.15, 4, 1)]
    parts += [blob("snow", (0.50, 0.44, 0.13), (0.06, 0.04, 2.33), M(SNOW), around=11, rings=5), blob("snow", (0.24, 0.40, 0.09), (-0.90, 0.05, 1.2), M(SNOW), around=8, rings=4)]
    return done("crates", parts)


def one_barrel(r, high, snow, turn=0.0, n=8):
    parts = []
    line = [(0.84, -0.1), (0.87, 0.06), (1.0, 0.5), (0.87, 0.94), (0.82, 1.0)]
    for i in range(n):
        pts = []
        for w, t in line:
            for q, k in ((0.0, 0.965), (0.5, 1.0), (1.0, 0.965)):
                a = TAU * (i + q) / n + turn
                pts.append((r * w * k * math.cos(a), r * w * k * math.sin(a), high * t))
        part = _object("stave", pts, [(3 * j + e, 3 * j + e + 1, 3 * j + e + 4, 3 * j + e + 3) for j in range(4) for e in (0, 1) if j < 4], M(HULL[(i * 2) % 3]))
        look_to(part, lambda p: (p.x, p.y, 0))
        layer = part.data.attributes.new("shade", "FLOAT", "POINT")
        for v in range(15):
            layer.data[v].value = 0.32 if v % 3 != 1 else 0.0
        parts.append(part)
    for t in (0.24, 0.76):
        w = r * float(np.interp(t, [p[1] for p in line], [p[0] for p in line]))
        parts.append(put(turned([(w - 0.01, high * t - 0.08), (w + 0.03, high * t), (w - 0.01, high * t + 0.08)], HOOP, 2 * n), turn=turn))
    q = r * 0.82
    parts.append(put(turned([(q, high - 0.02), (0.0, high - 0.05)], DECK[1], 2 * n), turn=turn))
    if snow:
        parts.append(turned([(q - 0.02, high - 0.04), (q + 0.05, high + 0.03), (q * 0.75, high + 0.12), (0.0, high + 0.17)], SNOW, 12, 0.12, 4))
    return parts


def barrels():
    parts = []
    for x, y, r, snow in ((-0.6, 0.0, 0.58, True), (0.62, -0.1, 0.58, False), (0.0, -0.95, 0.55, True)):
        parts += [put(p, (x, y, 0)) for p in one_barrel(r, 1.3, snow, x)]
    parts.append(blob("drift", (0.7, 0.3, 0.16), (0.1, 0.42, 0.0), M(SNOW), around=8, rings=4))
    return done("barrels", parts)


def net():
    half, low, high = 1.72, 0.10, 1.36
    parts = []
    for s in (-1, 1):
        parts += post(1.76 * s, 0, -0.4, 1.58, 0.15, rope=1.18)
        parts.append(blob("snow", (0.17, 0.17, 0.10), (1.76 * s, 0, 1.61), M(SNOW), around=8, rings=3))
        parts.append(blob("drift", (0.42, 0.34, 0.16), (1.7 * s, 0.02, 0.0), M(SNOW), around=8, rings=3))
    parts += [log((-1.8, 0, 1.40), (1.8, 0, 1.40), 0.09, RAIL, 7), log((-1.7, 0, 0.12), (1.7, 0, 0.12), 0.08, RAIL, 6)]
    for i in range(5):  # boards behind the net, so that it hides whoever stands behind
        z = 0.14 + 0.246 * i
        parts.append(box((2 * half, 0.08, 0.235), (0, 0, z + 0.12), (("back0", "#6f4a35"), ("back1", "#7d553c"))[i % 2]))

    def bulge(x, z, s):
        t = (z - low) / (high - low)
        return s * (0.07 + 0.10 * math.sin(math.pi * min(1.0, max(0.0, 1.05 - t))) * (0.75 + 0.25 * math.sin(x * 3.1 + s)))
    step = 0.48
    tall = high - low
    for s in (-1, 1):
        for way in (-1, 1):
            c = -half - tall
            while c < half + 0.01:
                a = max(-half, c)
                b = min(half, c + tall)
                if b - a > 0.12:
                    line = []
                    for t in ((0.0, 0.5, 1.0) if b - a > 0.6 else (0.0, 1.0)):
                        x = a + (b - a) * t
                        z = low + (x - c)
                        line.append((x * way, bulge(x * way, z, s), z))
                    parts += [cord(p, q, 0.030) for p, q in zip(line, line[1:])]
                c += step
        for x, z in ((-1.32, 0.52), (-0.72, 0.90), (-0.12, 0.50), (0.48, 0.92), (1.08, 0.54), (-0.12, 1.12)):
            parts.append(blob("knot", (0.075, 0.06, 0.075), (x, bulge(x, z, s) * 1.12, z), M(ROPE), around=4, rings=2))
        for i in range(3):  # floats along the upper edge
            x = -1.0 + 1.0 * i
            parts.append(blob("float", (0.13, 0.085, 0.10), (x, 0.12 * s, 1.33), M((CORK, WHITE)[i % 2]), around=6, rings=4))
        what = ((("fish0", "#5bb4e8"), (-0.80, 0.52), 0.3), (("fish1", "#ffb33f"), (0.72, 0.62), -0.35)) if s < 0 else ((("fish1", "#ffb33f"), (-0.6, 0.55), 0.3), (("fish0", "#5bb4e8"), (0.75, 0.66), -0.3))
        for colour, (x, z), roll in what:
            parts += little_fish((x, 0.125 * s, z), 0.52, colour, 0.0, roll)
    return done("net", parts)


def rope():
    """A thick coil: four turns lying on each other, one end hanging down."""
    turns, r, high = 4, 0.70, 0.85
    step = high / turns
    line = []
    for k in range(turns):
        wide = r + (0.02 if k % 2 else 0.0) - 0.025 * k
        line += [(wide - 0.06, step * k + 0.004), (wide + 0.06, step * (k + 0.25)), (wide + 0.06, step * (k + 0.75))]
    line += [(r - 0.18, high), (r - 0.32, high - 0.06), (r - 0.34, high - 0.25), (r - 0.34, 0.25)]
    around = 16
    part = turned(line, ROPE, around)
    parts = [mark(part, "shade", lambda p: 0.42 if any(abs(p.z - step * k - 0.004) < 0.002 for k in range(1, turns)) and math.hypot(p.x, p.y) > 0.45
                  else 0.55 if math.hypot(p.x, p.y) < 0.40 and p.z < 0.4 else 0.34 * (int(round(math.atan2(p.y, p.x) / TAU * around) + int(p.z / step * 1.99)) % 2))]
    parts.append(turned([(0.38, 0.22), (0.0, 0.24)], ("well", "#6d4a31"), 10))
    parts.append(tube("end", [(0.40, -0.42, 0.80), (0.50, -0.56, 0.84), (0.54, -0.64, 0.62), (0.52, -0.68, 0.30), (0.42, -0.76, 0.10), (0.18, -0.86, 0.08)], 0.085, M(ROPE), around=6, steps=2, up=(1, 0, 0)))
    parts += [put(turned([(0.10, -0.05), (0.115, 0.0), (0.10, 0.05)], CORK, 7), (0.24, -0.835, 0.08), 0.35, 1, 0, math.pi / 2), blob("snow", (0.34, 0.16, 0.08), (-0.25, 0.46, 0.84), M(SNOW), rot=(0, 0, 0.5), around=8, rings=4)]
    return done("rope", parts)


def base_wall_port():
    parts = [box((3.6, 0.36, 1.1), (0, 0, 0.33), DARK)]
    for turn in (0.0, math.pi):
        for j, (z, h) in enumerate(((-0.1, 0.42), (0.32, 0.46))):
            for i in range(2):
                a, b = ((-1.8, 0.0), (0.0, 1.8))[i]
                parts.append(put(strip((((a, z), (b, z)), ((a, z + h), (b, z + h))), HULL[(j + 2 * i) % 3], 0.07), (0, -0.23 if turn == 0 else 0.23, 0), turn))
    for i in range(3):  # the heavy beam on top, of three pieces
        parts.append(soft((1.24, 0.72, 0.24), (-1.23 + 1.23 * i, 0, 0.88), (RAIL, DECK[1], RAIL)[i], 0.07))
    for x in (-1.72, 0.0, 1.72):
        parts.append(soft((0.26, 0.74, 1.0), (x, 0, 0.30), POST, 0.05))
    parts += [blob("snow", (0.62, 0.32, 0.12), (-0.95, 0.03, 0.98), M(SNOW), around=9, rings=4), blob("snow", (0.36, 0.26, 0.10), (-0.35, -0.04, 0.98), M(SNOW), around=9, rings=4), blob("snow", (0.40, 0.28, 0.10), (1.25, 0.0, 0.98), M(SNOW), around=9, rings=4)]
    for x, y, w in ((-0.9, -0.36, 0.55), (0.9, 0.36, 0.65)):
        parts.append(blob("drift", (w, 0.20, 0.17), (x, y, -0.02), M(SNOW), around=8, rings=4))
    return done("base_wall_port", parts)


if __name__ == "__main__":
    build({"galleon": galleon, "plank": plank, "dock": dock, "dock_ramp": dock_ramp, "lookout": lookout, "crates": crates, "barrels": barrels, "net": net, "rope": rope,
           "base_wall_port": base_wall_port})
