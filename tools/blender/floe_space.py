"""The space base of "the last one on the floe" (docs/references/floe_space.jpg, the upper right of floe_big_map.jpg).
Usage: tools/blender/build.sh "floe_space.py [name ...]". Sizes: FloeLayout.KINDS; front = -Y (the z of KINDS is -y here)."""
import math
import os
import random
import sys

import bmesh
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from floe_kit import M, SNOW, build, put  # noqa: E402
from floe_north import TAU, done, mark, soft  # noqa: E402
from floe_port import look_to  # noqa: E402
from floe_toys import glass, spin  # noqa: E402
from shapes import _object, _outwards, blob, sheet, tube  # noqa: E402
from slide_kit import bpy, box  # noqa: E402

WHITE = ("white", "#fbf7ef")
PALE = ("pale", "#dedfe2")
SEAM = ("seam", "#a3a8b2")
CONCRETE = ("concrete", "#cbc8c4")
CONCRETE2 = ("concrete2", "#bab8b7")
GREY = ("grey", "#8b939f")
LIGHTGREY = ("lightgrey", "#b3bac4")
DARK = ("dark", "#59606d")
BLACK = ("black", "#3a3c46")
RED = ("red", "#e5473f")
YELLOW = ("yellow", "#fcc33a")
GOLD = ("gold", "#eda62d")
ORANGE = ("orange", "#f5922f")
BLUE = ("blue", "#4b82bd")
SLATE = ("slate", "#7d93ad")
GLASS = ("glowglass", "#7fdcfb")
SHINE = ("glowshine", "#e8fbff")
WARM = ("glowwarm", "#ffcf85")


# --- tools ---

def out(name, parts, **more):
    """done(), but warm colours stay warm in the shade (yellow would turn olive under the blue light of the snow)."""
    obj = done(name, parts, **more)
    layer = obj.data.color_attributes[0]
    for v in obj.data.vertices:
        r, g, b, a = layer.data[v.index].color
        if a > 0.76 or r < 0.02:
            continue
        warm = min(1.0, max(0.0, (r - b) / r * 1.3 - 0.2)) * (0.5 - 0.5 * v.normal.z)
        layer.data[v.index].color = (min(1.0, r * (1 + 0.7 * warm)), g, b * (1 - 0.25 * warm), a)
    return obj


def aim(part, at, way):
    """What was built upwards (+Z) looks that way; its own Y stays as high as possible."""
    turn = Vector(way).to_track_quat("Z", "Y").to_matrix().to_4x4()
    part.data.transform(Matrix.Translation(at) @ turn)
    return part


def pipe(a, b, r, what, around=4, r2=None):
    """A bar without ends (2 * around triangles)."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    x = np.cross(d, (0, 0, 1) if abs(d[2]) < 0.9 else (0, 1, 0))
    x /= np.linalg.norm(x)
    y = np.cross(x, d)
    turn = math.pi / 4 if around == 4 else 0.0
    ring = [math.cos(TAU * i / around + turn) * x + math.sin(TAU * i / around + turn) * y for i in range(around)]
    verts = [tuple(a + p * r) for p in ring] + [tuple(b + p * (r2 or r)) for p in ring]
    faces = [(i, (i + 1) % around, around + (i + 1) % around, around + i) for i in range(around)]
    part = _object("pipe", verts, faces, M(what))
    return look_to(part, lambda c: Vector(np.array(c) - a - d * np.dot(np.array(c) - a, d)))


def stud(at, way, r=0.06, what=GREY, sides=5):
    """The head of a rivet."""
    return aim(spin([(what, [(r, -0.01), (r * 0.7, r * 0.55), (0.0, r * 0.65)])], sides), at, way)


def prism(points, wide, what, r=0.05):
    """A shape drawn as (x, z) points, "wide" thick along Y, with round edges."""
    p = [np.array(q, float) for q in points]
    n = len(p)
    if sum(p[i][0] * p[(i + 1) % n][1] - p[(i + 1) % n][0] * p[i][1] for i in range(n)) < 0:
        p.reverse()
    inner = []
    for i in range(n):
        d = p[(i + 1) % n] - p[i - 1]
        inner.append(p[i] + np.array((-d[1], d[0])) / np.linalg.norm(d) * r)
    w = wide / 2
    verts = [(q[0], y, q[1]) for ring, y in ((inner, -w), (p, -w + r), (p, w - r), (inner, w)) for q in ring]
    faces = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(3) for i in range(n)]
    faces += [list(range(n))[::-1], [3 * n + i for i in range(n)]]
    return _object("prism", verts, _outwards(verts, faces), M(what))


def flat(points, what, way):
    """One flat painted shape."""
    return look_to(_object("flat", [tuple(p) for p in points], [tuple(range(len(points)))], M(what)), way)


def line(points, ways, wide, what=SEAM, lift=0.015):
    """A painted line on a surface: its points and where the surface looks there."""
    pts, ways = [np.array(p, float) for p in points], [np.array(w, float) / np.linalg.norm(w) for w in ways]
    verts = []
    for i, (p, w) in enumerate(zip(pts, ways)):
        d = np.cross(w, pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)])
        d *= wide / 2 / np.linalg.norm(d)
        verts += [tuple(p + d + w * lift), tuple(p - d + w * lift)]
    return look_to(_object("line", verts, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(pts) - 1)], M(what)), Vector(sum(ways)))


def level(x, y, z, turn=0.0):
    """Places for snow(): lying on a flat top."""
    c, s = math.cos(turn), math.sin(turn)
    return lambda a, b, h: (x + a * c - b * s, y + a * s + b * c, z + h)


def rim(r, z, angle, thin=0.35):
    """Places for snow(): over the edge of something round; b > 0 lies on the top (thin, one walks there), b < 0 hangs down."""
    def place(a, b, h):
        t = angle + a / r
        q, up = (r - b, h * thin) if b > 0.01 else (r + h, b + (h * thin if b > -0.01 else 0.0))
        return q * math.cos(t), q * math.sin(t), z + up
    return place


def edge(x, y, z, way, thin=0.5):
    """Places for snow(): over the straight edge of a floor that looks in the direction way (degrees)."""
    t = math.radians(way)
    ox, oy = math.cos(t), math.sin(t)

    def place(a, b, h):
        q, up = (-b, h * thin) if b > 0.01 else (h, b + (h * thin if b > -0.01 else 0.0))
        return x + ox * q - oy * a, y + oy * q + ox * a, z + up
    return place


def snow(place, wide, deep, high=0.12, seed=1, n=10, rough=0.16, soft_=False):
    """A soft patch of snow with a wavy outline on any surface: place(a, b, height)."""
    rnd = random.Random(seed)
    k = [1 + rough * ((1 if i % 2 else -1) * rnd.uniform(0.3, 1.0) if n > 10 else rnd.uniform(-0.8, 0.8)) for i in range(n)]
    rows = ((1.0, -0.02), (0.90, high * 0.75), (0.5, high)) if soft_ else ((1.0, -0.02), (0.80, high * 0.80))
    verts = []
    for q, h in rows:
        for i in range(n):
            t = TAU * i / n
            verts.append(tuple(place(wide * q * k[i] * math.cos(t), deep * q * k[i] * math.sin(t) if i % (n // 2) else 0.0, h)))
    verts.append(tuple(place(0, 0, high * 1.12)))
    m, last = len(rows), (len(rows) - 1) * n
    faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)]
    faces += [(last + i, last + (i + 1) % n, m * n) for i in range(n)]
    part = _object("snow", verts, faces, M(SNOW))
    up = Vector(place(0, 0, 0.1)) - Vector(place(0, 0, 0))
    if sum((part.data.polygons[-1 - i].normal.dot(up) for i in range(n))) < 0:
        part.data.flip_normals()
    edge_ = {i for i in range(n)}
    layer = part.data.attributes.new("shade", "FLOAT", "POINT")
    for i in range(len(verts)):
        layer.data[i].value = 0.16 if i in edge_ else 0.0
    return part


def drift(x, y, wide, deep, high=0.2, seed=1, turn=0.0, n=8):
    """Snow lying on the ground at the foot of a thing."""
    place = level(x, y, 0.0, turn)
    return snow(lambda a, b, h: place(a * (1.0 if h > 0 else 1.22), b * (1.0 if h > 0 else 1.22), h if h > 0 else -0.18), wide, deep, high, seed, n)


def round_window(at, way, r, around=14, frame=GREY, bolts=0):
    """A round glowing window with a thick frame."""
    ring = spin([(frame, [(r * 1.34, -0.12), (r * 1.36, 0.08), (r * 1.22, 0.15), (r, 0.12)]), (DARK, [(r, 0.12), (r * 0.97, 0.05)])], around)
    pane = spin([(GLASS, [(r * 0.98, 0.05), (r * 0.55, 0.09), (0.0, 0.11)])], around)
    mark(pane, "shade", lambda p: 0.30 * min(1.0, max(0.0, (0.35 * p.x - p.y) / r + 0.35)) + 0.10 * min(1.0, math.hypot(p.x, p.y) / r))
    streak = [flat([(x * r, y * r, 0.125) for x, y in q], SHINE, (0, 0, 1)) for q in (((-0.62, 0.02), (-0.42, 0.02), (-0.02, 0.50), (-0.10, 0.62)), ((-0.28, -0.05), (-0.18, -0.05), (0.18, 0.40), (0.10, 0.44)))]
    parts = [ring, pane] + streak
    for i in range(bolts):
        t = TAU * (i + 0.5) / bolts
        parts.append(stud((r * 1.22 * math.cos(t), r * 1.22 * math.sin(t), 0.135), (0, 0, 1), 0.045, LIGHTGREY, 4))
    return [aim(p, at, way) for p in parts]


# --- the launch pad and the rocket ---

def launch_pad():
    pad = spin([(CONCRETE2, [(4.22, -0.4), (4.2, 0.40), (4.12, 0.5)]), (CONCRETE, [(4.12, 0.5), (3.42, 0.5)]), (SEAM, [(3.42, 0.5), (3.32, 0.5)]),
                (CONCRETE, [(3.32, 0.5), (2.3, 0.5), (1.45, 0.5), (0.0, 0.5)])], 24)

    def burnt(p):
        r, t = math.hypot(p.x, p.y), math.atan2(p.y, p.x)
        if p.z < 0.49:
            return 0.0
        if r > 2.2:
            return 0.05 + 0.05 * math.sin(3 * t + 1) if r < 3.4 else 0.03 * math.sin(5 * t)
        return 0.30 + 0.16 * math.sin(6 * t) if r > 1.5 else 0.74
    mark(pad, "shade", burnt)
    parts = [pad]
    for k in range(4):
        t = TAU * k / 4
        clamp = [prism([(4.72, -0.4), (4.66, 0.10), (4.44, 0.18), (4.38, 0.52), (4.28, 0.62), (3.74, 0.62), (3.74, 0.44), (4.1, 0.40), (4.1, -0.4)], 0.50, GREY, 0.05),
                 box((0.80, 0.92, 0.5), (4.52, 0, -0.17), DARK), put(spin([(DARK, [(0.12, 0.60), (0.11, 0.70), (0.0, 0.71)])], 6), (4.02, 0, 0))]
        parts += [put(p, (0, 0, 0), t) for p in clamp]
    for t, wide, deep, seed in ((-62, 0.95, 0.42, 3), (-118, 1.15, 0.45, 8), (30, 0.8, 0.40, 5), (128, 1.1, 0.42, 2)):
        parts.append(snow(rim(4.2, 0.5, math.radians(t)), wide, deep, 0.11, seed))
    for t, seed in ((-52, 4), (-130, 6), (52, 9)):
        parts.append(drift(4.35 * math.cos(math.radians(t)), 4.35 * math.sin(math.radians(t)), 0.95, 0.45, 0.20, seed, math.radians(t + 90)))
    return out("launch_pad", parts)


def rocket_r(z):
    return 1.7 * (1 - (abs(z - 4.0) / (5.0 if z > 4.0 else 4.73)) ** (2.2 if z > 4.0 else 2.0))


def rocket_at(angle, z):
    """A point of the hull (angle in degrees, -90 = front) and where the hull looks there."""
    t = math.radians(angle)
    slope = (rocket_r(z + 0.01) - rocket_r(z - 0.01)) / 0.02
    return (rocket_r(z) * math.cos(t), rocket_r(z) * math.sin(t), z), (math.cos(t), math.sin(t), -slope)


def rocket():
    around = 28

    def hull(*heights, more=0.0):
        return [(rocket_r(z) + more, z) for z in heights]
    parts = [spin([(WHITE, hull(1.15, 1.6, 2.1)), (SEAM, hull(2.1, 2.15)), (WHITE, hull(2.15, 2.9, 3.6, 4.3, 5.0, 5.7, 6.3, 6.78)), (SEAM, hull(6.78, 6.84)),
                   (RED, hull(6.84, 7.3, 7.75, 8.2, more=0.035)), (YELLOW, [(rocket_r(8.2) + 0.045, 8.2), (0.42, 8.52), (0.24, 8.80), (0.10, 8.95), (0.0, 9.0)])], around)]
    parts.append(spin([(DARK, [(0.0, 0.62), (0.62, 0.55), (0.80, 0.30)]), (GOLD, [(0.80, 0.30), (0.93, 0.28), (0.95, 0.44), (0.88, 0.52)]), (DARK, [(0.88, 0.52), (0.80, 0.78)]),
                       (GREY, [(0.98, 0.78), (1.06, 0.90), (1.04, 1.12), (1.12, 1.18)])], 18))
    parts += round_window(*(lambda at, way: ((at[0], at[1] - 0.02, at[2]), way))(*rocket_at(-90, 4.95)), 0.56, 18, GREY, 8)
    for angle, z0, z1 in ((-42, 2.15, 6.78), (48, 2.15, 6.78), (150, 2.15, 6.78)):
        spots = [rocket_at(angle, z) for z in np.linspace(z0, z1, 8)]
        parts.append(line([s[0] for s in spots], [s[1] for s in spots], 0.045))
    for a0, a1, z in ((-42, 48, 4.6), (150, 228, 3.6)):
        spots = [rocket_at(a, z) for a in np.linspace(a0, a1, 7)]
        parts.append(line([s[0] for s in spots], [s[1] for s in spots], 0.045))
    for k in range(12):
        at, way = rocket_at(k * 30 - 75, 7.02)
        parts.append(stud(np.array(at) + np.array(way) * 0.03, way, 0.07, LIGHTGREY))
    for angle, z in ((-50, 6.45), (-50, 4.3), (-50, 2.45), (-34, 4.85), (-34, 2.45), (40, 6.45), (40, 2.45), (-138, 2.45), (-138, 6.45), (142, 6.45)):
        parts.append(stud(*rocket_at(angle, z), 0.06, GREY, 4))
    shape = [(1.46, 3.35), (1.78, 3.20), (2.12, 2.75), (2.42, 2.05), (2.58, 1.2), (2.60, 0.45), (2.52, 0.04), (2.28, 0.0), (2.14, 0.35), (1.92, 0.90), (1.55, 1.35), (1.05, 1.55), (1.1, 2.6)]
    for k in range(4):
        fin = prism(shape, 0.42, RED, 0.11)
        for v in fin.data.vertices:  # thick at the hull, thin outside
            v.co.y *= 1.15 - 0.35 * max(0.0, (v.co.x - 1.2) / 1.4)
        mark(fin, "shade", lambda p: 0.22 * max(0.0, 1 - (p.x - 1.2) / 0.8) * (p.z < 3.0))
        parts.append(put(fin, (0, 0, 0), TAU * (k + 0.5) / 4))
    return out("rocket", parts, foot=0.05)


# --- the tower with the stairs ---

def banded(a, b, r, colors):
    a, b = np.array(a, float), np.array(b, float)
    n = len(colors)
    return [pipe(a + (b - a) * i / n, a + (b - a) * (i + 1) / n, r, c) for i, c in enumerate(colors)]


def railing(corners, step=0.62):
    """Two rails and their posts on a floor (or a slope): corners at the height of the feet."""
    parts = []
    pts = [np.array(c, float) for c in corners]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        parts.append(pipe(a + (0, 0, 0.9), b + (0, 0, 0.9), 0.055, LIGHTGREY, 6))
        parts.append(pipe(a + (0, 0, 0.48), b + (0, 0, 0.48), 0.035, GREY, 3))
        n = max(1, round(np.linalg.norm(b - a) / step))
        for k in range(n + (i == len(pts) - 2)):
            p = a + (b - a) * k / n
            parts.append(pipe(p - (0, 0, 0.05), p + (0, 0, 0.9), 0.04, GREY, 4))
    for p in pts:
        parts.append(blob("knob", (0.065,) * 3, tuple(p + (0, 0, 0.9)), M(LIGHTGREY), around=5, rings=3))
    return parts


def stairs(y, x0, z0, x1, z1, count=24):
    """A ramp with fine steps: their edges stay within 6 cm of the slope."""
    parts, half, line_ = [], 0.90, []
    for i in range(count):
        xa, xb = x0 + (x1 - x0) * i / count, x0 + (x1 - x0) * (i + 1) / count
        z = z0 + (z1 - z0) * (i + 0.5) / count
        line_.append(((xa, z), (xb, z)))
    treads, risers = [], []
    for i, (a, b) in enumerate(line_):
        treads.append([(a[0], y - half, a[1]), (b[0], y - half, b[1]), (b[0], y + half, b[1]), (a[0], y + half, a[1])])
        low = line_[i - 1][1][1] if i else z0 - 0.05
        risers.append([(a[0], y - half, low), (a[0], y + half, low), (a[0], y + half, a[1]), (a[0], y - half, a[1])])
    for quads, what, way in ((treads, LIGHTGREY, (0, 0, 1)), (risers, DARK, (x0 - x1, 0, 0))):
        verts = [p for q in quads for p in q]
        parts.append(look_to(_object("steps", verts, [tuple(range(4 * i, 4 * i + 4)) for i in range(len(quads))], M(what)), way))
    under = [(x0, y - half, z0 - 0.3), (x1, y - half, z1 - 0.3), (x1, y + half, z1 - 0.3), (x0, y + half, z0 - 0.3)]
    parts.append(flat(under, DARK, (0, 0, -1)))
    for s in (-1, 1):
        beam = box((abs(x1 - x0), 0.09, 0.40), ((x0 + x1) / 2, y + s * half, 0), GREY)
        for v in beam.data.vertices:
            v.co.z += z0 + (z1 - z0) * (v.co.x - x0) / (x1 - x0) - 0.13
        parts.append(beam)
    return parts


def floor(x, z, half_x, half_y, thick=0.3):
    """A floor of the tower: grey, with a red frame."""
    parts = [box((2 * half_x, 2 * half_y, thick), (x, 0, z - thick / 2), RED)]
    parts.append(flat([(x + a * (half_x - 0.13), b * (half_y - 0.13), z + 0.006) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], CONCRETE, (0, 0, 1)))
    return parts


def cross(a, b, low, high, r, what, flat_=True):
    """An X between two posts; a, b = (x, y)."""
    parts = [pipe((*a, low), (*b, high), r, what), pipe((*b, low), (*a, high), r, what)]
    return parts + ([pipe((*a, high), (*b, high), r, what)] if flat_ else [])


def service_tower():
    parts = [box((8.9, 4.5, 0.44), (0, 0, -0.19), CONCRETE2), box((2.0, 1.8, 0.44), (-3.2, 2.6, -0.185), CONCRETE2)]
    parts += stairs(-1.0, -2.4, 0.0, 2.4, 2.5) + stairs(1.0, 2.4, 2.5, -2.4, 5.0)
    parts += floor(3.2, 2.5, 0.85, 1.9) + floor(-3.2, 5.0, 0.85, 1.9)
    parts += railing([(2.42, -1.84, 2.5), (3.99, -1.84, 2.5), (3.99, 1.84, 2.5), (2.42, 1.84, 2.5)])
    parts += railing([(-2.42, -1.84, 5.0), (-3.99, -1.84, 5.0), (-3.99, 1.84, 5.0), (-2.42, 1.84, 5.0)])
    parts += railing([(-2.3, -1.9, 0.052), (2.35, -1.9, 2.474)], 0.95) + railing([(2.3, 1.9, 2.552), (-2.35, 1.9, 4.974)], 0.95)
    for s in (-1, 1):
        parts += banded((3.9, 1.7 * s, -0.3), (3.9, 1.7 * s, 2.25), 0.17, (RED, WHITE, RED))
        parts += banded((-3.9, 1.7 * s, -0.3), (-3.9, 1.7 * s, 4.75), 0.17, (RED, WHITE, RED, WHITE, RED))
        parts += [pipe((3.9, 1.7 * s, 1.55), (3.9, 0.95 * s, 2.25), 0.06, RED), pipe((3.9, 1.7 * s, 1.55), (3.1, 1.7 * s, 2.25), 0.06, RED),
                  pipe((-3.9, 1.7 * s, 4.05), (-3.1, 1.7 * s, 4.75), 0.06, RED)]
    parts += cross((-3.9, -1.7), (-3.9, 1.7), 1.75, 3.2, 0.06, WHITE) + cross((-3.9, -1.7), (-3.9, 1.7), 3.2, 4.7, 0.06, RED, False)
    parts.append(pipe((-3.9, -1.7, 1.75), (-3.9, 1.7, 1.75), 0.06, WHITE))
    # the mast
    x, y, h, bays = -3.2, 2.6, 0.58, 5
    spots = [(x - h, y - h), (x + h, y - h), (x + h, y + h), (x - h, y + h)]
    colors = (RED, WHITE, WHITE, RED, RED)
    for k in range(bays):
        low, high = 0.05 + 7.75 * k / bays, 0.05 + 7.75 * (k + 1) / bays
        for i in range(4):
            parts.append(pipe((*spots[i], low - 0.3 * (k == 0)), (*spots[i], high), 0.13, colors[k]))
            parts += cross(spots[i], spots[(i + 1) % 4], low, high, 0.068, colors[k])
    parts += [soft((1.75, 1.75, 0.22), (x, y, 7.9), GREY, 0.05), soft((0.90, 0.80, 0.85), (x, y, 8.42), RED, 0.09), aim(spin([(GREY, [(0.17, 0.0), (0.15, 0.06), (0.0, 0.07)])], 8), (x, y - 0.40, 8.45), (0, -1, 0))]
    tip = 1.15
    for z in (8.24, 8.62):
        for s in (-1, 1):
            parts.append(pipe((x + 0.4, y + 0.17 * s, z), (tip, y + 0.17 * s, z), 0.05, GREY))
    n = 7
    for s in (-1, 1):
        for k in range(n):
            a, b = x + 0.4 + (tip - x - 0.4) * k / n, x + 0.4 + (tip - x - 0.4) * (k + 1) / n
            parts.append(pipe((a, y + 0.17 * s, 8.24 if k % 2 else 8.62), (b, y + 0.17 * s, 8.62 if k % 2 else 8.24), 0.032, LIGHTGREY, 3))
    parts += [aim(spin([(GREY, [(0.0, -0.25), (0.33, -0.25), (0.36, 0.0), (0.33, 0.25)]), (LIGHTGREY, [(0.14, 0.27), (0.0, 0.29)])], 12), (tip + 0.1, y, 8.42), (0, -1, 0)),
              pipe((tip + 0.1, y, 8.2), (tip + 0.1, y, 7.0), 0.035, DARK), blob("weight", (0.21, 0.21, 0.25), (tip + 0.1, y, 6.95), M(GOLD), around=9, rings=6),
              tube("hook", [(tip + 0.1 + a, y, 6.72 + b) for a, b in ((0, 0), (0, -0.16), (0.14, -0.28), (0.02, -0.44), (-0.15, -0.34))], [0.05, 0.05, 0.055, 0.05, 0.02], M(GREY), around=5, steps=1, up=(0, 1, 0))]
    parts += [snow(level(x, y, 8.84), 0.44, 0.40, 0.17, 3), snow(edge(x + 0.87, y + 0.35, 8.0, 0), 0.40, 0.20, 0.10, 4), snow(edge(x - 0.2, y - 0.87, 8.0, -90), 0.5, 0.20, 0.10, 5),
              snow(level(-1.2, y, 8.66), 0.55, 0.20, 0.10, 6, 8), snow(level(tip + 0.1, y, 8.74), 0.34, 0.25, 0.12, 7, 8),
              snow(edge(3.3, -1.9, 2.5, -90, 0.3), 0.6, 0.24, 0.09, 8, 8), snow(edge(-3.4, -1.9, 5.0, -90, 0.3), 0.55, 0.26, 0.09, 9, 8), snow(edge(4.05, 0.9, 2.5, 0, 0.3), 0.6, 0.24, 0.09, 10, 8),
              snow(level(3.5, -1.95, 0.02), 0.8, 0.35, 0.10, 12, 8), snow(level(-1.0, -2.2, 0.0), 0.8, 0.25, 0.10, 13, 8), snow(level(3.9, 1.8, 0.0), 0.7, 0.5, 0.12, 14, 8)]
    return out("service_tower", parts, foot=0.08)


# --- the dome ---

def geodesic(parts_of_edge):
    """The points (on a flat icosahedron), triangles and edges of a ball of triangles, one point straight up."""
    top = [np.array((0, 0, 1.0))] + [np.array((math.cos(TAU * (i + 0.5 * (s < 0)) / 5) * 2 / math.sqrt(5), math.sin(TAU * (i + 0.5 * (s < 0)) / 5) * 2 / math.sqrt(5), s / math.sqrt(5)))
                                     for s in (1, -1) for i in range(5)] + [np.array((0, 0, -1.0))]
    big = [(0, 1 + i, 1 + (i + 1) % 5) for i in range(5)] + [(1 + i, 6 + i, 1 + (i + 1) % 5) for i in range(5)]
    big += [(1 + (i + 1) % 5, 6 + i, 6 + (i + 1) % 5) for i in range(5)] + [(11, 6 + (i + 1) % 5, 6 + i) for i in range(5)]
    n, index, points, faces, edges = parts_of_edge, {}, [], [], set()

    def at(f, i, j):
        p = (top[f[0]] * (n - i - j) + top[f[1]] * i + top[f[2]] * j) / n
        key = tuple(np.round(p, 5) + 0.0)
        if key not in index:
            index[key] = len(points)
            points.append(p)
        return index[key]
    for f in big:
        for i in range(n):
            for j in range(n - i):
                small = [(at(f, i, j), at(f, i + 1, j), at(f, i, j + 1))]
                if i + j < n - 1:
                    small.append((at(f, i + 1, j), at(f, i + 1, j + 1), at(f, i, j + 1)))
                for t in small:
                    faces.append(t)
                    edges |= {tuple(sorted((t[k], t[(k + 1) % 3]))) for k in range(3)}
    return points, faces, edges


def cut(part, z):
    form = bmesh.new()
    form.from_mesh(part.data)
    bmesh.ops.bisect_plane(form, geom=form.verts[:] + form.edges[:] + form.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1), clear_inner=True)
    form.to_mesh(part.data)
    form.free()
    return part


def dome():
    r, middle = 3.55, 0.36
    unit = lambda p: p / np.linalg.norm(p)  # noqa: E731
    ball = lambda p, h=0.0: tuple(unit(p) * (r + h) + (0, 0, middle))  # noqa: E731
    points, faces, _ = geodesic(6)
    shell = look_to(_object("shell", [ball(p) for p in points], faces, M(WHITE)), lambda c: c)
    parts = [cut(shell, 0.45)]
    points, _, edges = geodesic(3)
    for a, b in sorted(edges):
        spots = [points[a], (points[a] + points[b]) / 2, points[b]]
        if max(s[2] for s in spots[::2]) < 0.05 or min(unit(s)[2] for s in spots[::2]) > 0.90:
            continue
        strip = line([ball(s) for s in spots], [unit(s) for s in spots], 0.065, SEAM, 0.02)
        parts.append(cut(strip, 0.5))
    n = 18
    base = spin([(SLATE, [(3.66, -0.4), (3.66, 0.44), (3.56, 0.54)]), (SNOW, [(3.56, 0.54), (3.40, 0.58)])], n)
    parts.append(base)
    for k in range(10):
        t = TAU * (k + 0.5) / 10
        parts.append(flat([(3.675 * math.cos(t + s), 3.675 * math.sin(t + s), z) for s, z in ((-0.009, -0.3), (0.009, -0.3), (0.009, 0.44), (-0.009, 0.44))], DARK, (math.cos(t), math.sin(t), 0)))

    def on(angle, high):
        t, e = math.radians(angle), math.radians(high)
        way = np.array((math.cos(t) * math.cos(e), math.sin(t) * math.cos(e), math.sin(e)))
        return way

    def shell_place(way, h0=0.0):
        side = unit(np.cross((0, 0, 1), way)) if abs(way[2]) < 0.99 else np.array((1.0, 0, 0))
        up = np.cross(way, side)

        def place(a, b, h):
            return ball(way + side * a / r + up * b / r, h + h0)
        return place
    for i, angle in enumerate((-135, -45, 0, 180, 90)):
        way = on(angle, 20)
        parts += round_window(ball(way), way, 0.48, 10, SLATE)
        parts.append(snow(shell_place(on(angle, 20 + 9.5), 0.10), 0.44, 0.17, 0.12, 20 + i, 8, 0.10))
    parts.append(snow(shell_place(np.array((0.0, 0.0, 1.0))), 1.85, 1.75, 0.17, 5, 16, 0.13, True))
    for k, (angle, high, size) in enumerate(((-115, 46, 0.36), (-62, 42, 0.42), (-20, 48, 0.3), (150, 45, 0.4))):
        parts.append(snow(shell_place(on(angle, high)), size, size * 0.55, 0.09, 30 + k, 8))
    # the door
    front, back, count = -4.02, -2.7, 10

    def arch(half, high):
        return [(-half, 0.0)] + [(-half * math.cos(math.pi * i / count), high - half + half * math.sin(math.pi * i / count)) for i in range(count + 1)] + [(half, 0.0)]
    big, small = arch(1.05, 2.30), arch(0.70, 1.88)
    n = len(big)

    def ribbon(a, ya, b, yb, what, way):
        return look_to(_object("ribbon", [(x, ya, z) for x, z in a] + [(x, yb, z) for x, z in b], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], M(what)), way)
    lip = arch(0.99, 2.24)
    parts += [ribbon(big, front + 0.07, big, -3.62, WHITE, lambda c: (c.x, 0, c.z - 1.1)), ribbon(big, -3.62, big, back, SLATE, lambda c: (c.x, 0, c.z - 1.1)),
              ribbon(big, front + 0.07, lip, front, WHITE, (0, -1, 0)), ribbon(lip, front, small, front, WHITE, (0, -1, 0)), ribbon(small, front, small, -3.72, GOLD, lambda c: (-c.x, 0, 1.1 - c.z))]
    inside = mark(flat([(x, -3.72, z) for x, z in small], WARM, (0, -1, 0)), "shade", lambda p: 0.05 + 0.35 * max(0.0, p.z / 1.88))
    parts += [inside, flat([(-0.02, -3.73, 0.04), (0.60, -3.73, 0.04), (0.60, -3.73, 1.35), (0.42, -3.73, 1.68), (-0.02, -3.73, 1.80)], ("wood", "#b87440"), (0, -1, 0)),
              flat([(0.10, -3.74, 0.95), (0.46, -3.74, 0.95), (0.46, -3.74, 1.42), (0.10, -3.74, 1.42)], WARM, (0, -1, 0)), box((1.5, 0.62, 0.42), (0, -3.84, -0.16), GREY)]

    def roof(a, b, h):
        t = a / 1.05
        return (1.05 + h) * math.sin(t), -3.50 - b * 1.0, 1.25 + (1.05 + h) * math.cos(t)
    parts.append(snow(roof, 1.25, 0.50, 0.16, 7, 12, 0.10, True))
    for k, (t, size) in enumerate(((-62, 0.85), (-118, 0.9), (-160, 0.8), (-10, 0.8))):
        t = math.radians(t)
        parts.append(drift(3.75 * math.cos(t), 3.75 * math.sin(t), size, 0.42, 0.26, 40 + k, t + math.pi / 2, 8))
    return out("dome", parts)


# --- the dish ---

def dish():
    parts = [box((2.9, 2.9, 0.75), (0, 0, -0.05), GREY)]
    foot = soft((2.2, 2.2, 1.45), (0, 0, 1.0), WHITE, 0.10)
    for v in foot.data.vertices:
        k = 1.0 - 0.34 * (v.co.z - 0.3) / 1.4
        v.co.x, v.co.y = v.co.x * k, v.co.y * k
    parts.append(foot)
    lean = 1.1 * 0.34 / 1.4
    for turn in (0, 1, 2, 3):
        wall = lambda x, z, off=0.012: (x, -(1.1 - lean * (z - 0.3)) - off, z)  # noqa: E731
        plates = [flat([wall(x, z, 0.012) for x, z in ((-0.62, 0.48), (0.62, 0.48), (0.50, 1.38), (-0.50, 1.38))], SEAM, (0, -1, 0)),
                  flat([wall(x, z, 0.02) for x, z in ((-0.58, 0.52), (0.58, 0.52), (0.465, 1.34), (-0.465, 1.34))], WHITE, (0, -1, 0))]
        plates += [flat([wall(x, z, 0.03) for x, z in ((-0.40, c), (-0.02, c), (-0.02, c + 0.06), (-0.40, c + 0.06))], DARK, (0, -1, 0)) for c in (0.96, 1.08, 1.20)]
        parts += [put(p, (0, 0, 0), TAU * turn / 4) for p in plates]
    parts.append(spin([(SLATE, [(0.80, 1.66), (0.82, 1.86), (0.72, 1.94)]), (GREY, [(0.60, 1.94), (0.56, 2.25), (0.0, 2.27)])], 12))
    # the bowl: its own Z looks to the sky in front
    e = math.radians(40)
    way, size, deep = np.array((0, -math.cos(e), math.sin(e))), 3.3, 0.95
    centre = np.array((0, 0.10, 4.05))
    bowl = lambda q: deep * (q / size) ** 2  # noqa: E731
    for s in (-1, 1):
        parts.append(put(prism([(-0.45, 2.1), (0.45, 2.1), (0.36, 3.35), (0.15, 3.75), (-0.15, 3.75), (-0.36, 3.35)], 0.30, WHITE, 0.05), (0.46 * s, 0.35, 0), math.pi / 2))
        parts.append(aim(spin([(GREY, [(0.30, 0.0), (0.28, 0.10), (0.0, 0.12)])], 8), (0.60 * s, 0.35, 3.3), (s, 0, 0)))
    n = 21
    rows = (0.0, 1.0, 1.9, 2.65, 3.2)
    own = [spin([(WHITE, [(q, bowl(q)) for q in rows][::-1])], n),
           spin([(GREY, [(0.0, -0.45), (0.55, -0.42), (0.8, -0.12)]), (WHITE, [(0.8, -0.10), (1.8, bowl(1.8) - 0.13), (2.9, bowl(2.9) - 0.13)]), (RED, [(2.9, bowl(2.9) - 0.135), (3.12, bowl(3.12) - 0.13)]),
                 (BLUE, [(3.12, bowl(3.12) - 0.13), (3.32, bowl(3.3) - 0.06), (3.36, bowl(3.3) + 0.04), (3.28, bowl(3.3) + 0.11), (3.12, bowl(3.12))])], n)]
    mark(own[0], "shade", lambda p: 0.13 * (0.5 + 0.5 * p.y / size) * (math.hypot(p.x, p.y) / size) + 0.05 * (math.hypot(p.x, p.y) < 0.5))
    slope = lambda q: 2 * deep * q / size ** 2  # noqa: E731
    for k in range(12):
        t = TAU * k / 12
        qs = [0.5, 1.0, 1.9, 2.65, 3.14]
        own.append(line([(q * math.cos(t), q * math.sin(t), bowl(q)) for q in qs], [(-slope(q) * math.cos(t), -slope(q) * math.sin(t), 1) for q in qs], 0.045, SEAM, 0.03))
    own.append(spin([(SEAM, [(1.93, bowl(1.93) + 0.03), (1.88, bowl(1.88) + 0.03)])], n))
    own += [spin([(BLUE, [(0.50, 0.0), (0.46, 0.14), (0.30, 0.16)]), (LIGHTGREY, [(0.27, 0.16), (0.17, 1.05), (0.11, 1.10), (0.11, 1.62)]), (GREY, [(0.24, 1.62), (0.27, 1.75), (0.20, 1.90)]),
                  (LIGHTGREY, [(0.08, 1.90), (0.06, 2.55)]), (WHITE, [(0.13, 2.55), (0.15, 2.66), (0.0, 2.79)])], 7)]
    for k in range(3):
        t = math.radians(90 + 120 * k)
        a = (2.3 * math.cos(t), 2.3 * math.sin(t), bowl(2.3) + 0.02)
        own += [pipe(a, (0.2 * math.cos(t), 0.2 * math.sin(t), 1.74), 0.05, LIGHTGREY, 5), blob("foot", (0.11, 0.11, 0.08), a, M(GREY), around=6, rings=4)]

    def lip(angle):
        t0 = math.radians(angle)

        def place(a, b, h):
            t = t0 + a / size
            if b < -0.01:  # close to the rim, down behind it
                q, z = size + 0.05 + max(h, 0.0), bowl(size) + 0.10 + 0.6 * b
            else:
                q, z = size - b, bowl(size - b) + (0.10 if b < 0.16 else 0.02) + h
            return q * math.cos(t), q * math.sin(t), z
        return place
    own += [snow(lip(118), 0.85, 0.34, 0.16, 3, 10), snow(lip(20), 0.55, 0.22, 0.13, 4, 8), snow(lip(-62), 0.95, 0.30, 0.15, 6, 10), snow(lip(-150), 0.55, 0.22, 0.13, 5, 8)]
    parts += [aim(p, centre, way) for p in own]
    parts += [snow(edge(0.95, -1.45, 0.32, -90), 0.5, 0.26, 0.11, 7, 8), snow(level(-1.15, -1.1, 0.32), 0.32, 0.36, 0.13, 8, 8), snow(edge(1.45, 0.7, 0.32, 0), 0.5, 0.26, 0.11, 9, 8)]
    return out("dish", parts)


# --- the glass tunnel ---

def tunnel_line(half, count=12):
    """The shape of the tunnel: straight walls with half a circle on them; every point and where it looks."""
    low = 1.0
    out_ = [((half, -0.3), (1, 0)), ((half, low * 0.5), (1, 0))]
    out_ += [((half * math.cos(math.pi * i / count), low + half * math.sin(math.pi * i / count)), (math.cos(math.pi * i / count), math.sin(math.pi * i / count))) for i in range(count + 1)]
    return out_ + [((-half, low * 0.5), (-1, 0)), ((-half, -0.3), (-1, 0))]


def foot(s, y):
    """A block that is narrower above, under a ring."""
    part = box((0.40, 0.80, 0.80), (0, 0, 0), CONCRETE)
    for v in part.data.vertices:
        if v.co.z > 0:
            v.co.x, v.co.y = (v.co.x if v.co.x * s < 0 else v.co.x * 0.3), v.co.y * 0.75
    return put(part, (2.06 * s, y, 0.0))


def glass_tunnel():
    parts, panes = [], []
    ys = (-3.76, 0.0, 3.76)
    wide = 0.24
    profile = ((1.70, -wide, 0), (2.06, -wide, 1), (2.13, -wide + 0.07, 1), (2.13, wide - 0.07, 1), (2.06, wide, 1), (1.70, wide, 0))
    for j, y in enumerate(ys):
        m = len(profile)
        n = len(tunnel_line(2.0))
        verts = [(p[0], y + q, p[1]) for half, q, _ in profile for p, _ in tunnel_line(half)]
        faces = [(k * n + i, k * n + i + 1, ((k + 1) % m) * n + i + 1, ((k + 1) % m) * n + i) for k in range(m) for i in range(n - 1)]
        ring = _object("ring", verts, _outwards(verts, faces), M(WHITE))
        parts.append(mark(ring, "shade", lambda p: 0.16 if math.hypot(p.x, max(0.0, p.z - 1.0)) < 1.72 else 0.0))
        front = y - wide - 0.005 if j < 2 else y + wide + 0.005
        way = (0, -1 if j < 2 else 1, 0)
        for s in (-1, 1):
            parts += [foot(s, y), stud((1.90 * s, front, 1.10), way, 0.055, GREY, 4), stud((1.90 * s, front, 0.80), way, 0.055, GREY, 4),
                      flat([(x * s, front, z) for x, z in ((1.74, 0.93), (2.06, 0.93), (2.06, 0.965), (1.74, 0.965))], SEAM, way)]
            parts.append(drift(2.25 * s, y + 0.1 * s, 0.36, 0.60, 0.17, 3 * j + s, 0.0, 8))

        def roof(a, b, h, y=y):
            t = a / 2.13
            return (2.13 + h) * math.sin(t), y + b, 1.0 + (2.13 + h) * math.cos(t)
        parts.append(snow(lambda a, b, h, roof=roof, j=j: roof(a + (-0.45, 0.15, 0.35)[j], b, h), (1.5, 1.35, 1.55)[j], 0.30, 0.15, 11 + j, 12, 0.10))
    for s in (-1, 1):  # low walls under the glass
        for y in (-1.88, 1.88):
            parts.append(box((0.30, 3.3, 0.62), (1.90 * s, y, 0.03), PALE))
    parts.append(box((3.52, 7.96, 0.44), (0, 0, -0.17), GREY))
    for k in range(5):
        y = -3.2 + 1.6 * k
        parts.append(flat([(-1.68, y - 0.03, 0.058), (1.68, y - 0.03, 0.058), (1.68, y + 0.03, 0.058), (-1.68, y + 0.03, 0.058)], DARK, (0, 0, 1)))
    for y0, y1 in ((ys[0] + wide, ys[1] - wide), (ys[1] + wide, ys[2] - wide)):
        def pane(half, first, last, a=y0, b=y1):
            spots = tunnel_line(half)[first:last]
            spots = [(x, max(z, 0.30)) for (x, z), _ in spots]
            return _object("pane", [(x, y, z) for y in (a, b) for x, z in spots], [(i, i + 1, len(spots) + i + 1, len(spots) + i) for i in range(len(spots) - 1)], M(SNOW))
        whole = pane(1.90, 1, -1)
        panes += [look_to(whole, lambda c: (c.x, 0, c.z - 1.0))]
        for first, last in ((4, 6), (11, 13)):  # light on the glass
            panes.append(look_to(pane(1.93, first, last, y0 + 0.05, y1 - 0.05), lambda c: (c.x, 0, c.z - 1.0)))
    obj = out("glass_tunnel", parts, foot=0.10)
    return glass(obj, panes, "Tunnel", "#c4e9fb", 0.21)


# --- the rover ---

def wheel(side):
    """A wheel with thick treads, its axle along X; the hub looks outwards."""
    n, r = 14, 0.52
    rows = ((-0.20, 0.40, 0), (-0.18, r, 1), (0.0, r + 0.015, 2), (0.18, r, 1), (0.20, 0.29, 0))
    verts = []
    for x, q, tread in rows:
        for i in range(n):
            q_ = q - (0.035 if tread and (i + tread) % 2 else 0.0)
            t = TAU * (i + (0.35 if tread == 2 else 0)) / n
            verts.append((x, q_ * math.cos(t), q_ * math.sin(t)))
    if side < 0:  # the hub looks to -X
        verts = [(-x, y, z) for x, y, z in verts]
    faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(rows) - 1) for i in range(n)]
    faces.append(tuple(reversed(range(n))))
    tyre = look_to(_object("tyre", verts, faces, M(BLACK)), lambda c: (c.x * 2, c.y, c.z) if abs(c.x) < 0.195 else (c.x, 0, 0))
    mark(tyre, "shade", lambda p: 0.0 if math.hypot(p.y, p.z) > 0.50 else 0.25)
    hub = spin([(LIGHTGREY, [(0.31, 0.20), (0.22, 0.13), (0.10, 0.13)]), (GREY, [(0.10, 0.13), (0.09, 0.21), (0.0, 0.22)])], 8)
    return [tyre, aim(hub, (0, 0, 0), (side, 0, 0))]


def rover():
    parts = []
    # the body lies along Y: rows from the nose to the tail (y, half width, half height, height of the middle)
    rows = ((-1.80, 0.20, 0.07, 0.92), (-1.70, 0.56, 0.30, 1.02), (-1.45, 0.80, 0.40, 1.06), (-0.95, 0.90, 0.48, 1.14), (-0.40, 0.92, 0.64, 1.26), (0.6, 0.92, 0.66, 1.28), (1.30, 0.88, 0.62, 1.28), (1.66, 0.70, 0.48, 1.28), (1.76, 0.42, 0.28, 1.28))

    def body(t, row):
        y, w, h, z = row
        c, s = math.cos(t), math.sin(t)
        return w * math.copysign(abs(c) ** 0.75, c), y, z + h * math.copysign(abs(s) ** 0.75, s)
    for what, a, b, n in ((WHITE, 0.08, math.pi - 0.08, 9), (BLUE, math.pi - 0.08, TAU + 0.08, 8)):
        ts = np.linspace(a, b, n + 1)
        verts = [body(t, r) for r in rows for t in ts]
        faces = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(len(rows) - 1) for i in range(n)]
        part = _object("body", verts, faces, M(what))
        parts.append(look_to(part, lambda c: (c.x, c.y * 0.3, c.z - 1.2)))
    parts += [flat([body(t, rows[0]) for t in np.linspace(0, TAU, 9)[:-1]], BLUE, (0, -1, 0)), flat([body(t, rows[-1]) for t in np.linspace(0, TAU, 9)[:-1]], WHITE, (0, 1, 0))]
    for y_, k in ((-0.26, 5), (0.98, 6)):  # painted bands over the back
        band = [body(t, (y_, 0.935, 0.665 - 0.01 * (k == 6), 1.27)) for t in np.linspace(0.08, math.pi - 0.08, 11)]
        if k == 5:
            parts.append(line(band, [(p[0], 0, p[2] - 1.0) for p in band], 0.11, BLUE, 0.015))
    # the cockpit
    glass_ = blob("cockpit", (0.78, 0.90, 0.72), (0, -0.90, 1.40), M(("cockpit", "#9fd4ee")), around=12, rings=6)
    mark(glass_, "shade", lambda p: 0.32 * max(0.0, min(1.0, (1.75 - p.z) / 0.6)) - 0.10 * (p.z > 1.8))
    parts.append(glass_)
    frame = []
    for t in np.linspace(0.0, math.pi, 9):
        z = 1.56 - 0.24 * math.sin(t)
        k = 1.015 * math.sqrt(1 - ((z - 1.40) / 0.72) ** 2)
        frame.append((0.78 * k * math.cos(t), -0.90 - 0.90 * k * math.sin(t) + 0.28 * (1 - math.sin(t)), z))
    parts.append(tube("frame", frame, 0.060, M(BLUE), around=4, steps=1))
    hoop = [(0.755 * math.cos(t), -0.62, 1.40 + 0.70 * math.sin(t)) for t in np.linspace(0.15, math.pi - 0.15, 8)]
    parts.append(tube("hoop", hoop, 0.065, M(BLUE), around=4, steps=1, up=(0, 1, 0)))
    ell = lambda a, h: ((0.80 * math.cos(h) * math.sin(a), -0.90 - 0.92 * math.cos(h) * math.cos(a), 1.40 + 0.74 * math.sin(h)))  # noqa: E731
    for quad in (((-0.75, 0.35), (-0.55, 0.30), (-0.45, 0.80), (-0.65, 0.88)), ((-0.42, 0.29), (-0.34, 0.28), (-0.22, 0.72), (-0.30, 0.76))):
        parts.append(flat([ell(a, h) for a, h in quad], ("glint", "#f4fcff"), (0, -1, 0.6)))
    # a hatch, stripes and a lamp on both sides
    for s in (-1, 1):
        parts += [soft((0.07, 0.78, 0.50), (0.895 * s, 0.42, 1.52), WHITE, 0.03, roll=-0.20 * s), box((0.05, 0.20, 0.07), (0.945 * s, 0.56, 1.54), GREY, roll=-0.2 * s)]
        parts += [flat([(0.925 * s, 0.86 + k * 0.13 + a, z) for a, z in ((0, 1.36), (0.07, 1.36), (0.11, 1.50), (0.04, 1.50))], ORANGE, (s, 0, 0)) for k in (0, 1)]
        parts.append(aim(spin([(GREY, [(0.12, -0.12), (0.15, 0.06), (0.12, 0.09)]), (("glowlamp", "#ffe58a"), [(0.12, 0.08), (0.07, 0.13), (0.0, 0.14)])], 8), (0.60 * s, -1.62, 1.08), (0.25 * s, -1, 0.05)))
        for y, hinge in ((-1.32, -0.98), (0.0, 0.02), (1.32, 0.98)):
            parts += [put(p, (1.17 * s, y, 0.50)) for p in wheel(s)]
            a, b = np.array((0.86 * s, hinge, 0.98)), np.array((0.93 * s, y, 0.50))
            d = b - a
            parts.append(pipe(a, b + d * 0.1, 0.12, GOLD, 6, 0.09))
            parts.append(aim(spin([(GOLD, [(0.17, -0.10), (0.16, 0.10)]), (DARK, [(0.10, 0.11), (0.0, 0.13)])], 6), tuple(a), (s, 0, 0)))
    parts.append(aim(spin([(GREY, [(0.50, -0.14), (0.40, 0.03)]), (DARK, [(0.32, 0.03), (0.31, 0.14), (0.22, 0.14), (0.0, 0.06)])], 7), (0, 1.74, 1.32), (0, 1, 0)))
    parts += [put(spin([(GREY, [(0.17, 1.88), (0.15, 1.98), (0.055, 2.0), (0.05, 2.30)])], 7), (0, 0.15, 0))]
    small = [spin([(GOLD, [(0.0, -0.02), (0.22, 0.03), (0.40, 0.17), (0.38, 0.19), (0.20, 0.07), (0.0, 0.03)])], 10), pipe((0, 0, 0.03), (0, 0, 0.32), 0.03, GOLD, 4), blob("tip", (0.07,) * 3, (0, 0, 0.35), M(GOLD), around=6, rings=4)]
    parts += [aim(p, (0, 0.13, 2.36), (-0.35, -0.80, 0.55)) for p in small]
    top = lambda a, b, h: (a * 0.9 + 0.1, 0.95 + b, 1.93 + h - 0.30 * (a * 0.9 + 0.1) ** 2 - 0.18 * max(0.0, b) ** 2)  # noqa: E731
    parts += [snow(top, 0.46, 0.44, 0.13, 4, 8), snow(lambda a, b, h: (0.12 + a, -0.85 + b, 2.09 + h - 0.60 * (a + 0.12) ** 2 - 0.45 * (b - 0.05) ** 2), 0.36, 0.22, 0.09, 6, 8)]
    return out("rover", parts, foot=0.05)


# --- boxes ---

def corner_cap(s, c, x, y, z, up):
    """The three outer sides of an orange corner (6 triangles)."""
    w, h = 0.24, 0.085
    a, b, m, n, top = s * x, c * y, s * (x - w), c * (y - w), z + h * up
    return [flat([(a, b, z - h), (m, b, z - h), (m, b, z + h), (a, b, z + h)], ORANGE, (0, c, 0)), flat([(a, b, z - h), (a, n, z - h), (a, n, z + h), (a, b, z + h)], ORANGE, (s, 0, 0)),
            flat([(a, b, top), (m, b, top), (m, n, top), (a, n, top)], ORANGE, (0, 0, up))]


def crate(wide, deep, high, straps=(-0.27, 0.27)):
    """A white box with orange corners and stripes, standing on 0."""
    x, y = wide / 2, deep / 2
    seam = high * 0.70
    parts = [soft((wide, deep, seam), (0, 0, seam / 2), WHITE, 0.06), soft((wide, deep, high - seam + 0.02), (0, 0, (high + seam) / 2), WHITE, 0.06)]
    for s in (-1, 1):
        for c in (-1, 1):
            parts += corner_cap(s, c, x + 0.006, y + 0.006, 0.07, -1) + corner_cap(s, c, x + 0.006, y + 0.006, high - 0.07, 1)
    for s in (-1, 1):
        face = lambda a, z, s=s: (a * -s, s * (y + 0.012), z)  # noqa: E731
        for z in (0.06, high - 0.21):
            for k in range(5):
                a = -0.56 + k * 0.23
                parts.append(flat([face(a, z), face(a + 0.12, z), face(a + 0.20, z + 0.15), face(a + 0.08, z + 0.15)], ORANGE, (0, s, 0)))
        fish = [(-0.36, 0.0), (-0.24, 0.10), (-0.05, 0.155), (0.12, 0.09), (0.22, 0.03), (0.36, 0.15), (0.32, 0.0), (0.36, -0.15), (0.22, -0.03), (0.12, -0.10), (-0.05, -0.15), (-0.24, -0.10)]
        middle = 0.24 + (high - 0.45) * 0.42
        lift = 0.012
        parts.append(look_to(_object("fish", [face(a, middle + b) for a, b in fish], [(0, 1, 2, 3, 4, 8, 9, 10, 11), (4, 5, 6, 7, 8)], M(GREY)), (0, s, 0)))
        parts.append(flat([tuple(np.array(face(-0.20 + 0.03 * math.cos(t), middle + 0.03 + 0.03 * math.sin(t))) + (0, s * lift, 0)) for t in np.linspace(0, TAU, 6)[:-1]], WHITE, (0, s, 0)))
        parts += [box((0.13, 0.05, 0.20), (a * wide, s * (y + 0.02), seam + 0.01), DARK) for a in straps]
        # handles at the ends
        side = lambda a, z, off, s=s: (s * (x + off), a, z)  # noqa: E731
        parts += [flat([side(a * 0.27, high * 0.42 + b * 0.13, 0.012) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], GREY, (s, 0, 0)),
                  flat([side(a * 0.20, high * 0.42 + b * 0.075, 0.022) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], BLACK, (s, 0, 0))]
    parts += [flat([(a * wide + p * 0.085, q * (y - 0.05), high + 0.012) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))], ORANGE, (0, 0, 1)) for a in straps]
    return parts


def supply():
    parts = [box((1.9, 1.7, 0.4), (0, 0, -0.18), PALE)] + crate(2.0, 1.8, 1.14)
    parts += [put(p, (0.0, 0.0, 1.14), 0.07) for p in crate(1.84, 1.62, 1.05)]
    for k, (x, y, z, size) in enumerate(((0.60, -0.48, 2.17, 0.29), (-0.64, -0.50, 2.17, 0.25), (0.50, 0.45, 2.17, 0.34))):
        corner = lambda a, b, h, x=x, y=y, z=z: (x + a, y + b, z + h - 1.6 * max(0.0, abs(x + a) - (0.88 if z > 2 else 0.98)) - 1.6 * max(0.0, abs(y + b) - (0.78 if z > 2 else 0.88)))  # noqa: E731
        parts.append(snow(corner, size, size * 0.8, 0.10, k + 2, 8))
    parts += [drift(0.95, -0.85, 0.42, 0.30, 0.16, 3, 0.6, 8), drift(-1.0, 0.5, 0.28, 0.5, 0.16, 5, 0.0, 8)]
    return out("supply", parts)


# --- the landing pad ---

def landing_pad():
    pad = spin([(SLATE, [(3.62, -0.4), (3.60, 0.12)]), (SNOW, [(3.60, 0.12), (3.54, 0.25), (3.06, 0.25)]), (DARK, [(3.06, 0.25), (1.95, 0.25)]), (WHITE, [(1.95, 0.25), (1.78, 0.25)]),
                (DARK, [(1.78, 0.25), (0.58, 0.25)]), (WHITE, [(0.58, 0.25), (0.0, 0.25)])], 24)
    for v in pad.data.vertices:  # the snow at the edge hangs down unevenly
        if abs(v.co.z - 0.12) < 0.001:
            v.co.z -= 0.10 + 0.09 * math.sin(5 * math.atan2(v.co.y, v.co.x) + 1)
    parts = [pad]
    paint = ("mark", "#f3f1ec")
    for k in range(4):
        t = TAU * (k + 0.5) / 4
        bars = [flat([(1.5, -0.08, 0.262), (2.35, -0.08, 0.262), (2.35, 0.08, 0.262), (1.5, 0.08, 0.262)], paint, (0, 0, 1))]
        parts += [put(p, (0, 0, 0), t) for p in bars]
        parts.append(put(flat([(2.62, -0.09, 0.262), (2.88, -0.09, 0.262), (2.88, 0.09, 0.262), (2.62, 0.09, 0.262)], paint, (0, 0, 1)), (0, 0, 0), TAU * k / 4))
    lamps = (("glowred", "#ff6157"), ("glowyellow", "#ffd84a"), ("glowgreen", "#5fdf6a"), ("glowblue", "#4fb4ff"))
    for k in range(8):
        t = TAU * (k + 0.5) / 8
        lamp = spin([(GREY, [(0.22, 0.24), (0.19, 0.31)]), (lamps[k % 4], [(0.15, 0.31), (0.13, 0.46), (0.0, 0.56)])], 6)
        parts.append(put(lamp, (3.32 * math.cos(t), 3.32 * math.sin(t), 0)))
    y = 3.7
    parts += [spin([(GREY, [(0.17, -0.3), (0.15, 0.36), (0.055, 0.40)]), (LIGHTGREY, [(0.055, 0.40), (0.05, 3.1)])], 6), blob("ball", (0.10,) * 3, (0, 0, 3.16), M(GOLD), around=6, rings=3)]
    for p in parts[-2:]:
        put(p, (0, y, 0))
    # the sock: open in front, hanging a little at its end
    rows = ((0.10, 0.30, 2.80), (0.42, 0.275, 2.80), (0.74, 0.25, 2.79), (1.06, 0.225, 2.75), (1.36, 0.19, 2.68))
    n = 8
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        verts = [(x, y + r * math.cos(TAU * k / n), z + r * math.sin(TAU * k / n)) for x, r, z in (a, b) for k in range(n)]
        band = _object("sock", verts, [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)], M((ORANGE, WHITE)[i % 2]))
        parts.append(look_to(band, lambda c: (0, c.y - y, c.z - 2.77)))
    end = rows[-1]
    parts.append(flat([(end[0], y + end[1] * math.cos(TAU * k / n), end[2] + end[1] * math.sin(TAU * k / n)) for k in range(n)], ORANGE, (1, 0, 0)))
    parts.append(flat([(0.11, y + 0.28 * math.cos(TAU * k / n), 2.80 + 0.28 * math.sin(TAU * k / n)) for k in range(n)], ("inside", "#a8541c"), (-1, 0, 0)))
    for p in parts[-6:]:
        mark(p, "alpha", lambda c: 0.02 + 0.40 * max(0.0, (c.x - 0.10) / 1.26))
    parts += [pipe((0, y, z), (0.12, y, z), 0.03, GREY, 3) for z in (2.55, 3.05)]
    for k, t in enumerate((-70, -145, 25)):
        t = math.radians(t)
        parts.append(drift(3.7 * math.cos(t), 3.7 * math.sin(t), 1.2, 0.42, 0.13, 50 + k, t + math.pi / 2, 8))
    return out("landing_pad", parts, foot=0.10)


if __name__ == "__main__":
    build({"launch_pad": launch_pad, "rocket": rocket, "service_tower": service_tower, "dome": dome, "dish": dish, "glass_tunnel": glass_tunnel, "rover": rover, "supply": supply,
           "landing_pad": landing_pad})
