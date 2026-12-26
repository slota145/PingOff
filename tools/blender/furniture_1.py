"""Furniture of the ice house, sheet 1 (docs/references/house_furniture_1.jpg): assets/models/house/<id>.glb. How to: furniture_kit.py.
Run through tools/blender/build.sh, only some: "furniture_1.py clock tv"."""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import furniture_kit as kit  # noqa: E402
import shapes  # noqa: E402
from furniture_kit import (BRASS, COAL, DARK, DEEP, LIGHT, STEEL, WOOD, ball, build, dye, lie, look, made, mesh_of, mix, place, quilt, ring, rope,  # noqa: E402
                           sheet, sit, soft, stand, stick, turned)

PI = math.pi


# --- shapes ---

def even(o):
    """The big faces stay flat, only the edges are round."""
    m = o.modifiers.new("w", "WEIGHTED_NORMAL")
    m.keep_sharp = True
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier="w")
    return o


def box(at, size, color, kind="soft", bevel=0.03, turn=(0, 0, 0), segments=2, edge=None):
    return place(even(kit.box((0, 0, 0), size, color, kind, bevel, (0, 0, 0), segments, edge)), at, turn)


def slab(*args, **more):
    return even(kit.slab(*args, **more))


def wooden(o, along="x", light=LIGHT, seed=0.0, floor=0.0):
    """Soft stripes along the board, lighter on top, a little darker near the floor (floor = the height at which the object will stand)."""
    i, j, k = {"x": (1, 2, 0), "y": (0, 2, 1), "z": (0, 1, 2)}[along]

    def shade(p, n, c):
        s = math.sin(23 * p[i] + 17 * p[j] + 1.3 * math.sin(3 * p[k] + seed) + seed)
        c = mix(mix(c, light if s > 0 else DARK, 0.20 * abs(s)), light, 0.45 * max(0.0, n.z))
        return mix(c, DEEP, 0.30 * max(0.0, -n.z) + 0.14 * min(1.0, max(0.0, 0.25 - p.z - floor) / 0.25))
    return dye(o, shade)


def plank(at, size, color=WOOD, bevel=0.02, turn=(0, 0, 0), seed=None):
    """A wooden board that costs little; the grain goes along its longest side."""
    o = wooden(box((0, 0, 0), size, color, bevel=bevel, segments=1), "xyz"[int(np.argmax(size))], seed=sum(at) * 7 if seed is None else seed, floor=at[2])
    return place(o, at, turn)


def clear(o, alpha):
    """Glass that is still more see-through than the material."""
    for d in dye(o).data.color_attributes["Color"].data:
        d.color = (*d.color[:3], alpha)
    return o


def pillow(at, size, color, turn=(0, 0, 0), n=8, crease="#8a5a5a"):
    """A plump pillow with four little ears and a crease in the middle; size = width, depth, thickness."""
    def point(side):
        def f(u, v):
            x, y = math.sin(PI * (u - 0.5)), math.sin(PI * (v - 0.5))
            h = ((1 - x ** 4) * (1 - y ** 4)) ** 0.45
            hollow = 0.42 * math.exp(-(x * x + y * y) * 14) if side > 0 else 0.0
            return x * size[0] / 2 * (1 - 0.07 * (1 - y * y)), y * size[1] / 2 * (1 - 0.07 * (1 - x * x)), side * size[2] / 2 * h * (1 - hollow)
        return f
    out = []
    for side in (1, -1):
        o = sheet("pillow", point(1) if side > 0 else lambda u, v: point(-1)(1 - u, v), n, n, look(color))

        def shade(p, m, c):
            x, y = 2 * p.x / size[0], 2 * p.y / size[1]
            c = mix(mix(c, "#ffffff", 0.14 * max(0.0, m.z)), "#6a4a6a", 0.20 * max(0.0, -m.z) + 0.16 * min(1.0, max(0.0, max(abs(x), abs(y)) - 0.75) * 4))
            return mix(c, crease, 0.34 * math.exp(-(x * x + y * y) * 40)) if side > 0 else c
        out.append(place(dye(o, shade), at, turn))
    return out


def knob(at, radius, color=WOOD, kind="soft"):
    o = ball(at, radius, color, kind, 11, 7)
    return wooden(o, "z") if kind == "soft" else o


def curve(points, count):
    """A smooth line of count points through the given ones."""
    p = [np.array(q, float) for q in points]
    out = []
    for t in np.linspace(0, len(p) - 1, count):
        i = min(int(t), len(p) - 2)
        t -= i
        q = [p[min(max(i + k, 0), len(p) - 1)] for k in (-1, 0, 1, 2)]
        out.append(0.5 * (2 * q[1] + (q[2] - q[0]) * t + (2 * q[0] - 5 * q[1] + 4 * q[2] - q[3]) * t * t + (3 * q[1] - q[0] - 3 * q[2] + q[3]) * t ** 3))
    return out


def beam(points, wide, high, color=WOOD, side=(1, 0, 0), closed=False, kind="soft", ends=None):
    """A bent beam with soft edges; side = the direction of its width (None: level, across the way); wide and high may be lists."""
    n = len(points)
    wide, high = (x if isinstance(x, (list, tuple, np.ndarray)) else [x] * n for x in (wide, high))
    pts = [np.array(p, float) for p in points]
    cut = ((1, -0.6), (1, 0.6), (0.6, 1), (-0.6, 1), (-1, 0.6), (-1, -0.6), (-0.6, -1), (0.6, -1))
    v, f = [], []
    for i in range(n):
        d = pts[(i + 1) % n] - pts[i - 1] if closed else pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]
        s = np.cross(d, (0, 0, 1.0)) if side is None else np.array(side, float)
        s /= np.linalg.norm(s)
        u = np.cross(s, d)
        u /= np.linalg.norm(u)
        r = min(wide[i], high[i]) / 2
        for a, b in cut:
            x = math.copysign(wide[i] / 2 - (r * 0.32 if abs(a) < 1 else 0), a)
            y = math.copysign(high[i] / 2 - (r * 0.32 if abs(b) < 1 else 0), b)
            v.append(tuple(pts[i] + s * x + u * y))
    for i in range(n if closed else n - 1):
        k = (i + 1) % n
        f += [[i * 8 + j, k * 8 + j, k * 8 + (j + 1) % 8, i * 8 + (j + 1) % 8] for j in range(8)]
    if not closed:
        f += [list(range(8)), [(n - 1) * 8 + j for j in reversed(range(8))]]
    o = mesh_of("beam", v, shapes._outwards(v, f), look(color, kind))
    o.data.use_auto_smooth, o.data.auto_smooth_angle = True, math.radians(50)
    return o


def arch(half, low, high, top, n=10, power=1.0):
    """The outline of a board with a round top: high at the sides, top in the middle."""
    return [(-half, low), (half, low)] + [(half * math.cos(a), high + (top - high) * math.sin(a) ** power) for a in np.linspace(0, PI, n)]


def grained(o, along, light, dark, low="#2d5f6b", much=0.12):
    """Like wood, but painted another colour."""
    i, j, k = {"x": (1, 2, 0), "y": (0, 2, 1), "z": (0, 1, 2)}[along]

    def shade(p, n, c):
        s = math.sin(21 * p[i] + 17 * p[j] + 1.2 * math.sin(3 * p[k]))
        return mix(mix(mix(c, light if s > 0 else dark, much * abs(s)), light, 0.5 * max(0.0, n.z)), low, 0.25 * max(0.0, -n.z) + 0.18 * min(1.0, max(0.0, 0.4 - p.z) / 0.4))
    return dye(o, shade)


def pane_of(half, high, r, turn=5):
    """A square with round corners."""
    out = []
    for q, (a, b) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        out += [(a * (half - r) + r * math.cos(t), b * (high - r) + r * math.sin(t)) for t in np.linspace(q * PI / 2, (q + 1) * PI / 2, turn)]
    return out


def face_of(half, high, power=4.0, n=28):
    """A square with round sides, points against the clock seen from the front."""
    out = []
    for a in np.linspace(0, 2 * PI, n, endpoint=False):
        c, s = math.cos(a), math.sin(a)
        q = (abs(c) ** power + abs(s) ** power) ** (-1 / power)
        out.append((half * q * c, high * q * s))
    return out


def disc(at, radius, deep, color, kind="soft", around=20, bevel=0.0):
    """A coin looking to -Y."""
    p = [(radius, 0.0), (radius, deep)] if not bevel else [(radius, 0.0), (radius, deep - bevel), (radius - bevel, deep)]
    return place(turned(p, (0, 0, 0), color, kind, around), at, (PI / 2, 0, 0))


FISH = [(-0.50, 0.02), (-0.40, -0.14), (-0.16, -0.24), (0.10, -0.17), (0.25, -0.05), (0.50, -0.22), (0.42, 0.0), (0.50, 0.24), (0.25, 0.07), (0.10, 0.19), (-0.16, 0.26), (-0.40, 0.17)]


def printed(target, at, out, size, color="#ffd57c", roll=0.0, up=(0, 0, 1), shape=FISH, lift=0.007):
    """A flat picture (a fish) lying on the surface of an object near the point at; out = the direction it is seen from."""
    tree = BVHTree.FromPolygons([v.co for v in target.data.vertices], [tuple(p.vertices) for p in target.data.polygons])
    out = Vector(out).normalized()
    x = Vector(up).cross(out).normalized()
    y = out.cross(x)
    v = []
    for a, b in [(-0.1, 0.0)] + list(shape):
        a, b = a * math.cos(roll) - b * math.sin(roll), a * math.sin(roll) + b * math.cos(roll)
        start = Vector(at) + (x * a + y * b) * size
        hit, normal, _i, _d = tree.ray_cast(start + out * 0.3, -out)
        if hit is None:
            return []
        v.append(tuple(hit + normal * lift))
    n = len(shape)
    o = mesh_of("print", v, [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)], look(color))
    if o.data.polygons[2].normal.dot(out) < 0:
        o.data.flip_normals()
    eye = mesh_of("eye", [tuple(Vector(v[0]) + x * (-0.24 * math.cos(roll) + a) * size + y * (0.05 - 0.24 * math.sin(roll) + b) * size + out * 0.004)
                          for a, b in ((-0.035, 0), (0, -0.035), (0.035, 0), (0, 0.035))], [(0, 1, 2, 3)], look("#b5553f"))
    return [o, eye] if shape is FISH else [o]


# --- beds ---

def cover(half, y0, y1, z0, high, lump=0.0, foot=0.6):
    """The upper side of a quilt for quilt(): half(y) = half its width, z0 = its hem, high = how far the top lies above it, lump = somebody inside."""
    def point(u, v):
        y = y0 + (y1 - y0) * v
        a = PI * (1 - u)
        c, s = math.cos(a), max(0.0, math.sin(a))
        x = half(y) * math.copysign(abs(c) ** 0.6, c)
        inside = lump * math.exp(-(x / 0.66) ** 4) * min(1.0, v / 0.2) ** 0.5 * (0.82 + 0.18 * math.sin(PI * v)) if lump else 0.0
        return x, y, z0 + high * s ** 0.45 * (foot + (1 - foot) * min(1.0, v * 5) ** 0.5) + inside
    return point


def bedding(name, point, colors, squares, trim, pivot, to, stitch="#5a4a6a"):
    """A quilt with the turned back edge of the sheet."""
    parts = quilt(point, squares[0], squares[1], colors, 3, stitch, 0.028, both=False)

    def edge(u, v):
        p = np.array(point(u, 0.80 + 0.23 * v))
        a = PI * (1 - u)
        return tuple(p + np.array((0.35 * math.cos(a), 0, max(0.0, math.sin(a)))) * 0.078 * math.sin(PI * min(v, 0.94)) ** 0.4)
    fold = sheet("fold", edge, 14, 7, look(trim))
    if sum(p.normal.z for p in fold.data.polygons) < 0:
        fold.data.flip_normals()
    return made(name, parts + [fold], pivot, to)


def bunkbed():
    w, y0, y1 = 0.72, -1.16, 1.16
    parts = []
    for x in (-w, w):
        for y, tall in ((y1, 2.32), (y0, 2.10)):
            parts += [plank((x, y, tall / 2), (0.17, 0.17, tall), bevel=0.03), knob((x, y, tall + 0.085), 0.115), wooden(turned([(0.07, 0.0), (0.05, 0.04)], (x, y, tall - 0.01), DARK, around=10), "z")]
        for z in (0.36, 1.50):
            parts.append(plank((x, 0, z), (0.08, 2.24, 0.24)))
    for y, low, high, top in ((y0, 0.16, 0.60, 0.84), (y0, 1.32, 1.76, 2.00), (y1, 0.16, 0.74, 0.98), (y1, 1.32, 2.02, 2.30)):
        parts.append(wooden(slab(arch(w - 0.05, low, high, top), y - 0.05, y + 0.05, WOOD, bevel=0.022, edge=LIGHT), "x", seed=low))
    body = made("Body", parts)
    side = []  # the ladder leans on the upper bed
    foot, head = np.array((1.06, 0, 0.0)), np.array((0.80, 0, 1.94))
    for y in (0.32, 0.86):
        side.append(beam([foot + (0, y, 0), head + (0, y, 0)], 0.075, 0.095, side=(0, 1, 0)))
        wooden(side[-1], "z", seed=y)
    for t in (0.16, 0.34, 0.52, 0.70, 0.88):
        p = foot + (head - foot) * t
        side.append(wooden(stick(p + (0, 0.27, 0), p + (0, 0.91, 0), 0.036, LIGHT, around=8), "y"))
    made("Ladder", side, tuple(foot + (0, 0.59, 0)), body)
    low = ("#e2736a", "#64b5a8", "#a9bf62", "#64b5a8", "#df8a78", "#7fb8c9", "#e2736a")
    high = ("#7cc0d4", "#6c9fd0", "#e98577", "#7cc0d4", "#f4c667", "#79b9c9", "#5f93c9")
    for k, (z, colors) in enumerate(((0.42, low), (1.58, high))):
        bed = made("Mattress%d" % k, [box((0, 0, z), (1.22, 2.18, 0.26), "#f3ead9", bevel=0.07, segments=2)], (0, 0, z), body)
        made("Pillow%d" % k, pillow((0, 0.80, z + 0.24), (1.02, 0.58, 0.28), "#f6e9d2", (0.28, 0, 0), n=8), (0, 0.8, z + 0.13), bed)
        for name, lump in (("Quilt", 0.0), ("QuiltUp", 0.70)):  # QuiltUp: with somebody inside
            bedding("%s%d" % (name, k), cover(lambda y: 0.70, -1.08, 0.36, z - 0.06, 0.23, lump), colors, (4, 5), "#f6e9d2", (0, 0, z + 0.1), bed)
        lie((0, 0.02, z + 0.13), 0, body)
    body.location.x = -0.12  # the middle of everything, with the ladder


def boatbed():
    ys = [-1.40, -1.35, -1.20, -1.00, -0.78, -0.62, -0.50, -0.38, -0.10, 0.28, 0.42, 0.54, 0.66, 0.92, 1.22]
    ws = [0.09, 0.24, 0.46, 0.61, 0.71, 0.745, 0.77, 0.79, 0.82, 0.82, 0.81, 0.80, 0.78, 0.73, 0.62]

    def half(y):
        return float(np.interp(y, ys, ws))

    def rail(y):
        """The height of the side: high at both ends, low in the middle."""
        step = lambda t: t * t * (3 - 2 * t)  # noqa: E731
        lift = step(min(max((-0.36 - y) / 0.27, 0), 1)) * (0.19 + 0.09 * max(0, -y - 0.7)) + step(min(max((y - 0.36) / 0.28, 0), 1)) * (0.24 + 0.16 * max(0, y - 0.66))
        return 0.70 + lift
    way = [(half(y), y) for y in ys] + [(0.3, 1.26), (-0.3, 1.26)] + [(-half(y), y) for y in reversed(ys)]
    n = len(way)
    levels = [(0.0, 0.0)]
    for k in range(4):  # planks lying over each other
        levels += [(k / 4 + 0.01, 0.028), ((k + 1) / 4, 0.0)]

    def point(k, v, out):
        x, y = way[k]
        q = 1 - (1 - v) ** 2.6
        s = math.hypot(x, y) or 1
        z = v * 0.70 * (1 + 0.20 * (y / 1.3) ** 2) if v < 1 else rail(y)
        return x * (0.56 + 0.44 * q) + out * x / s, y * (0.80 + 0.20 * q) + out * y / s, z
    v = [point(k, a, b) for a, b in levels for k in range(n)]
    f = [[j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k] for j in range(len(levels) - 1) for k in range(n)]
    hull = mesh_of("hull", v, shapes._outwards(v + [(0, 0, 0)], f + [[0, k + 1, k] for k in range(1, n - 1)])[:len(f)], look(WOOD))
    hull.data.use_auto_smooth, hull.data.auto_smooth_angle = True, math.radians(38)
    low = {tuple(round(c, 4) for c in v[j * n + k]): (levels[j][0] * 4) % 1 for j in range(len(levels)) for k in range(n)}

    def planks(q, m, c):
        t = low.get(tuple(round(x, 4) for x in q), 0.5)
        return mix(mix(c, LIGHT, 0.30 * (t < 0.01) + 0.4 * max(0.0, m.z)), DEEP, 0.55 * (0.01 < t < 0.1) + 0.3 * max(0.0, -m.z - 0.2))
    parts = [dye(hull, planks)]
    v = [(x * 0.915, y * 0.95, rail(y)) for x, y in way] + [(x * 0.84, y * 0.90, 0.34) for x, y in way]
    f = [[k, (k + 1) % n, n + (k + 1) % n, n + k] for k in range(n)]
    inner = mesh_of("inner", v, f, look(DARK))
    if inner.data.polygons[7].normal.x > 0:
        inner.data.flip_normals()
    parts.append(wooden(inner, "y"))
    line = [np.array((x * 0.965, y * 0.98, rail(y) + 0.02)) for x, y in way]
    parts.append(wooden(beam(line, 0.13, 0.085, LIGHT, None, True), "y"))
    bow = [(-1.40 * (0.80 + 0.20 * (1 - (1 - v) ** 2.6)), z) for v, z in ((0.0, -0.0), (0.15, 0.13), (0.35, 0.30), (0.6, 0.51), (1.0, 0.86))] + [(-1.42, 1.10)]
    stem = [(y - 0.075, z) for y, z in bow] + [(y + 0.07, z) for y, z in reversed(bow)]
    o = slab([(x, z) for x, z in reversed(stem)], -0.075, 0.075, WOOD, bevel=0.02, edge=LIGHT)
    parts.append(wooden(place(o, (0, 0, 0), (0, 0, PI / 2)), "z"))
    parts += [plank((0.17 * k, 1.12, 0.95), (0.165, 0.22, 0.90), bevel=0.012, seed=k * 2.0) for k in (-2, -1, 0, 1, 2)]
    parts.append(plank((0, 1.12, 1.44), (1.06, 0.36, 0.11), LIGHT, 0.03))
    parts += [wooden(stick((0.0, 1.12, 1.46), (0.0, 1.12, 2.10), 0.045, WOOD, around=8), "z"), knob((0.0, 1.12, 2.13), 0.07, LIGHT)]
    ground = [(x * 0.86, y * 0.91, 0.0) for x, y in way]
    v = [(x, y, 0.46) for x, y, _z in ground] + [(x, y, 0.58) for x, y, _z in ground] + [(x * 0.93, y * 0.95, 0.62) for x, y, _z in ground]
    f = [[j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k] for j in range(2) for k in range(n)] + [list(range(2 * n, 3 * n))]
    bed = mesh_of("bed", v, f, look("#f3efe9"))
    if bed.data.polygons[-1].normal.z < 0:
        bed.data.flip_normals()
    parts.append(bed)
    body = made("Body", parts)
    cloth = sheet("flag", lambda u, v: (0.03 + 0.54 * u, 1.12 + 0.05 * math.sin(u * 6.0), 2.06 - 0.06 * math.sin(u * 5.0) - (0.36 - 0.22 * u) * v - 0.05 * u), 9, 2, look("#f3dfb9"), both=True)
    for p in cloth.data.polygons:
        p.use_smooth = True
    dye(cloth, lambda p, m, c: mix(c, "#e2c08e", 0.9 if 0.13 < p.x < 0.24 else 0.12 * max(0.0, math.sin(p.x * 12))))
    made("Flag", [cloth], (0, 1.12, 1.9), body)
    made("Pillow", pillow((0, 0.76, 0.82), (0.98, 0.56, 0.32), "#a8d2ee", (0.40, 0, 0), n=8), (0, 0.76, 0.6), body)
    blues = ("#6fa6d8", "#8fc3e6", "#5688c2", "#8fc3e6", "#f4cb72", "#6fa6d8", "#8fc3e6", "#5688c2")
    for name, lump in (("Quilt", 0.0), ("QuiltUp", 0.68)):
        bedding(name, cover(lambda y: half(y) * 0.86, -1.22, 0.34, 0.56, 0.27, lump, 0.7), blues, (4, 5), "#c4e1f4", (0, 0, 0.62), body, "#33507e")
    lie((0, 0.0, 0.63), 0, body)


def hammock():
    parts = []
    for s, top in ((-1, 1.60), (1, 1.82)):
        line = curve([(s * 0.84, 0, 0.10), (s * 1.10, 0, 0.42), (s * 1.34, 0, 0.95), (s * 1.50, 0, top)], 9)
        parts.append(wooden(beam(line, 0.15, 0.17, side=(0, 1, 0)), "z", seed=s))
        parts.append(plank((s * 0.95, 0, 0.09), (0.24, 1.34, 0.16), bevel=0.03, seed=s * 2.0))
        parts.append(disc((s * 1.07 - s * 0.02, -0.07, 0.36), 0.03, 0.025, BRASS, "shine", 8))
    parts.append(wooden(beam(curve([(-1.06, 0, 0.36), (-0.5, 0, 0.20), (0, 0, 0.155), (0.5, 0, 0.20), (1.06, 0, 0.36)], 11), 0.13, 0.15, DARK, side=(0, 1, 0)), "x"))
    body = made("Body", parts)
    high = 1.46

    def cloth(u, v):
        x, y = 2 * v - 1, 2 * u - 1
        mid = 1 - abs(x) ** 2.4
        return x * 1.0, y * (0.50 - 0.04 * mid), 1.16 - 0.52 * mid + 0.20 * mid * (abs(y) ** 2.2)
    o = sheet("cloth", cloth, 18, 14, look("#58b7aa"), both=True)
    o.data.materials.append(look("#f6d77c"))
    for i, p in enumerate(o.data.polygons):
        p.material_index = 1 if (i % 252 % 18) // 2 % 2 else 0
    dye(o, lambda p, m, c: mix(mix(c, "#2d5f7b", 0.30 * max(0.0, -m.z)), "#ffffff", 0.14 * max(0.0, m.z)))
    parts = [o]
    for y in (-1, 1):  # hems
        parts.append(rope([cloth((y + 1) / 2, v) for v in np.linspace(0, 1, 9)], 0.022, "#3f9d92", around=5, steps=1))
    for s in (-1, 1):
        parts.append(wooden(stick((s * 1.02, -0.58, 1.17), (s * 1.02, 0.58, 1.17), 0.038, WOOD, around=8), "y"))
        for y in (-0.48, -0.24, 0, 0.24, 0.48):
            parts.append(stick((s * 1.02, y, 1.19), (s * 1.355, 0, high), 0.012, "#ecd2a0", around=4))
        parts.append(ring((s * 1.375, 0, high), 0.055, 0.018, "#6fae9a", "shine", count=12, around=5, flat="y"))
    swing = made("Cloth", parts, (0, 0, high), body)
    made("Pillow", pillow((0.66, 0, 0.98), (0.50, 0.70, 0.22), "#f6e9d2", (0, -0.62, 0), n=8), (0.66, 0, 0.9), swing)
    lie((0, 0, 0.67), -PI / 2, swing)
    stand((0, -1.45, 0), PI)


def cushions():
    ringed = ("#f3cd72", "#e9746c", "#f3cd72", "#e9746c", "#5fb3a2", "#f2968a", "#f3cd72", "#6b9fd6", "#f2968a", "#5fb3a2")
    count = len(ringed)
    parts = []
    each, around = 8, 12

    def bags(u, v):
        """Ten bags of beans in a ring, sewn together where they are thin."""
        bow = abs(math.sin(PI * u * count)) ** 0.55
        a, b = 2 * PI * u - PI / 2, 2 * PI * v - PI / 2
        c, d = math.cos(b), math.sin(b)
        r = 0.90 + 0.33 * (0.62 + 0.38 * bow) * c
        return r * math.cos(a), r * math.sin(a), 0.25 + 0.25 * (0.60 + 0.40 * bow) * d - 0.03 * (1 - bow)
    o = sheet("bags", lambda u, v: bags(u, v % 1.0), each * count, around, look(ringed[0]), closed=True)
    names = list(dict.fromkeys(ringed))
    for c in names[1:]:
        o.data.materials.append(look(c))
    for i, p in enumerate(o.data.polygons):
        p.material_index = names.index(ringed[i % (each * count) // each])

    def fold(p, n, c):
        bow = abs(math.sin((math.atan2(p.y, p.x) + PI / 2) / 2 * count)) ** 0.55
        return mix(mix(c, "#ffffff", 0.22 * max(0.0, n.z) ** 2), "#6a3f5a", 0.28 * max(0.0, -n.z) + 0.30 * (1 - bow))
    parts.append(dye(o, fold))
    parts.append(soft(turned([(0.86, 0.0), (0.86, 0.22), (0.70, 0.27), (0.0, 0.28)], (0, 0, 0.02), "#d9695f", around=16)))
    body = made("Body", parts)
    flat = ((-0.30, -0.36, "#e9746c", 0.5), (0.26, -0.38, "#6b9fd6", 0.35), (-0.02, -0.66, "#f6d77c", 0.8), (-0.02, -0.04, "#f6d77c", 0.75), (0.58, -0.10, "#9fc37a", 0.2), (-0.54, -0.02, "#f2968a", 0.3))
    back = ((-0.60, 0.70, 0.54, "#e9746c", 0.62, 0.45), (0.0, 0.86, 0.60, "#f6e9d2", 0.66, 0.0), (0.60, 0.68, 0.54, "#6b9fd6", 0.62, -0.50),
            (-0.70, 0.26, 0.47, "#f6d77c", 0.56, 0.80), (-0.27, 0.48, 0.50, "#5fb3a2", 0.54, 0.25), (0.28, 0.46, 0.50, "#f2968a", 0.56, -0.25))
    k = 0
    for x, y, c, a in flat:
        made("Pillow%d" % k, pillow((x, y, 0.33), (0.58, 0.58, 0.28), c, (0, 0, a), crease=dark(c, 0.55), n=6), (x, y, 0.28), body)
        k += 1
    for x, y, z, c, size, a in back:
        made("Pillow%d" % k, pillow((x, y, z), (size, size, 0.32), c, (0.90, 0, a), crease=dark(c, 0.55), n=6), (x, y, 0.32), body)
        k += 1
    sit((0, -0.22, 0.40), 0, body)
    lie((0, -0.05, 0.42), 0, body)


def dark(color, much=0.72):
    return "#" + "".join("%02x" % int(int(color[i:i + 2], 16) * much) for i in (1, 3, 5))


# --- the wardrobe and the bookshelf ---

SCARF = ("#ea7a62", "#8fa9c4", "#f3c765", "#ea7a62", "#8fa9c4", "#f3c765")


def wardrobe():
    teal, light, deep = "#58b3ab", "#86d3c8", "#3f8f90"

    def paint(o, along="z"):
        return grained(o, along, light, deep)

    def wave(x):
        """The top line of the front."""
        return 1.90 + 0.21 * (0.5 + 0.5 * math.cos(PI * min(1.0, abs(x) / 0.62)))
    parts = [paint(box((x, 0.03, 1.12), (0.07, 0.72, 1.80), teal, bevel=0.012, segments=1)) for x in (-0.665, 0.665)]
    parts.append(slab([(-0.66, 0.24), (0.66, 0.24)] + [(x, wave(x)) for x in np.linspace(0.66, -0.66, 11)], 0.34, 0.385, "#33707a"))
    dye(parts[-1], lambda p, n, c: mix(c, teal, 1.0 if n.y > 0.5 else 0.0))
    parts += [paint(box((0, 0.03, 0.24), (1.40, 0.74, 0.08), teal, bevel=0.015, segments=1), "x"), paint(box((0, 0.03, 0.60), (1.30, 0.70, 0.05), teal, bevel=0.01, segments=1), "x")]
    for x in (-0.58, 0.58):
        for y in (-0.24, 0.30):
            foot = box((0, 0, 0), (0.18, 0.18, 0.22), teal, bevel=0.02, segments=1)
            for p in foot.data.vertices:
                if p.co.z < 0:
                    p.co.x, p.co.y = p.co.x * 0.74, p.co.y * 0.74
            parts.append(paint(place(foot, (x, y, 0.11))))
    xs = np.linspace(-1, 1, 17)
    front = [(x * 0.70, wave(x * 0.70) + 0.02) for x in xs[::-1]]
    frame = [(-0.70, 1.80)] + [(x * 0.62, wave(x * 0.62) - 0.115) for x in xs] + [(0.70, 1.80)] + front  # the board over the doors
    parts.append(paint(slab(frame, -0.335, -0.27, teal), "x"))
    crown = [(x * 0.80, wave(x * 0.80) + 0.005) for x in xs] + [(x * 0.80, wave(x * 0.80) + 0.13) for x in xs[::-1]]
    parts.append(paint(slab(crown, -0.42, 0.43, "#66c0b6", bevel=0.022, edge=light), "x"))
    parts.append(wooden(stick((-0.64, 0.04, 1.76), (0.64, 0.04, 1.76), 0.022, WOOD, around=6), "x"))
    for x in (-0.72, 0.72):
        parts += [stick((x * 0.955, -0.36, z), (x * 0.955, -0.36, z + 0.15), 0.024, "#d08a45", "shine", 7) for z in (0.82, 1.52)]
    body = made("Body", parts)

    clothes = []
    for x, c, long, puff in ((-0.42, "#ee8f5f", 0.70, 0.17), (-0.12, "#6b9fd6", 0.84, 0.18), (0.18, "#f3c765", 0.62, 0.16), (0.42, "#c78bd0", 0.76, 0.13)):
        o = turned([(0.035, 0.0), (0.05, -0.04), (0.17, -0.10), (0.145, -0.34), (0.22, -long)][::-1], (0, 0, 0), c, around=12, sharp=100)
        for p in o.data.vertices:
            p.co.x *= puff / 0.17 * 0.68
        clothes.append(place(o, (x, 0.06, 1.72)))
        clothes.append(rope([(x, 0.04, 1.71), (x, 0.04, 1.79), (x, 0.09, 1.775)], 0.009, STEEL, around=4, steps=2, up=(1, 0, 0)))
    made("Clothes", clothes, (0, 0.04, 1.76), body)
    grey, white = "#8e94a3", "#f8f4ec"
    toy = [ball((0, 0.02, 0.78), (0.17, 0.16, 0.17), grey, around=12, rings=8), ball((0, -0.10, 0.76), (0.115, 0.07, 0.125), white, around=10, rings=6), ball((0, 0, 1.02), 0.155, COAL, around=12, rings=8)]
    for s in (-1, 1):
        toy += [ball((s * 0.055, -0.085, 1.03), (0.07, 0.075, 0.08), white, around=9, rings=6), ball((s * 0.055, -0.160, 1.04), 0.018, COAL, around=6, rings=4), place(ball((0, 0, 0), (0.035, 0.06, 0.11), grey, around=7, rings=5), (s * 0.175, 0, 0.80), (0, -s * 0.35, 0)),
                ball((s * 0.075, -0.09, 0.64), (0.06, 0.085, 0.03), "#f2a24b", around=8, rings=5)]
    toy.append(ball((0, -0.175, 0.995), (0.035, 0.05, 0.022), "#f2a24b", around=7, rings=5))
    made("Toy", toy, (0, 0, 0.62), body)  # somebody is hiding inside

    def door(s):
        a, b = sorted((s * 0.66, s * 0.006))
        line = [(a, 0.65), (b, 0.65)] + [(x, wave(x) - 0.10) for x in np.linspace(b, a, 9)]
        inner = [(a + 0.075, 0.74), (b - 0.075, 0.74)] + [(x, wave(x) - 0.195) for x in np.linspace(b - 0.075, a + 0.075, 9)]
        return [paint(slab(line, -0.375, -0.325, teal, bevel=0.014, edge=light)), paint(slab(inner, -0.392, -0.37, "#62bcb2", bevel=0.01, edge=light)),
                ball((s * 0.115, -0.425, 1.20), 0.052, "#c07a3c", "shine", 11, 7), stick((s * 0.115, -0.36, 1.20), (s * 0.115, -0.42, 1.20), 0.024, "#c07a3c", "shine", 7)]
    made("DoorL", door(-1), (-0.655, -0.35, 1.2), body)
    right = made("DoorR", door(1), (0.655, -0.35, 1.2), body)
    made("Drawer", [paint(box((0, -0.345, 0.45), (1.24, 0.06, 0.27), "#62bcb2", bevel=0.02, segments=1, edge=light), "x"), box((0, -0.03, 0.42), (1.14, 0.58, 0.16), "#33707a", bevel=0.0),
                    ball((0, -0.425, 0.45), 0.05, "#c07a3c", "shine", 11, 7), stick((0, -0.36, 0.45), (0, -0.42, 0.45), 0.024, "#c07a3c", "shine", 7)], (0, -0.34, 0.45), body)
    line = curve([(0.44, -0.30, 1.50), (0.44, -0.315, 1.78), (0.44, -0.35, wave(0.44) - 0.075), (0.44, -0.405, 1.78), (0.43, -0.425, 1.42), (0.43, -0.42, 1.02)], 19)
    o = beam(line, 0.20, 0.035, SCARF[0], side=(1, 0, 0))
    for c in SCARF[1:3]:
        o.data.materials.append(look(c))
    for i, p in enumerate(o.data.polygons):
        p.material_index = (i // 8 // 2) % 3 if len(p.vertices) == 4 else 0
    made("Scarf", [o] + [stick((0.355 + 0.03 * k, -0.42, 1.03), (0.35 + 0.032 * k, -0.42, 0.94), 0.011, SCARF[k % 3], around=4) for k in range(6)], (0.44, -0.35, wave(0.44) - 0.12), right)
    stand((-0.95, -1.45, 0), PI - 0.55)


def book(x, z, wide, high, color, lean=0.0, deep=0.36):
    """Stands on z with its back to the front; x = its left side at the foot."""
    out = [box((wide / 2, 0, high / 2), (wide, deep, high), color, bevel=0.012, segments=1), box((wide / 2, 0.012, high / 2 + 0.006), (wide * 0.70, deep - 0.05, high), "#f6ecd6", bevel=0.0)]
    for t in (0.14, 0.80):
        out.append(box((wide / 2, -deep / 2 - 0.002, high * t), (wide - 0.026, 0.006, high * 0.05), "#f0cf8e", bevel=0.0))
    for o in out:
        soft(o, much=0.15)
        place(o, (x + (high * math.sin(lean) if lean < 0 else 0) * -1, -0.04, z + (wide * math.sin(lean) if lean > 0 else 0)), (0, lean, 0))
    return out


def dial(at, radius, thick, marks=12):
    """The face of a clock looking to -Y with its rim."""
    x, y, z = at
    out = [disc((x, y, z), radius, thick, "#fdf3dc", around=24), ring((x, y - thick * 0.6, z), radius, radius * 0.11, "#b9783f", count=24, around=6, flat="y")]
    for k in range(marks):
        a = 2 * PI * k / marks
        big = k % 3 == 0
        r = radius * 0.78
        out.append(box((x + r * math.sin(a), y - thick - 0.001, z + r * math.cos(a)), (radius * (0.075 if big else 0.05), 0.006, radius * (0.17 if big else 0.11)), COAL, bevel=0.0, turn=(0, a, 0)))
    return out


def hands(at, radius, hour, minute, to, names=("Hour", "Minute")):
    """Both hands point to twelve and are turned to the time: rotation about the axis of the clock."""
    x, y, z = at
    for name, far, wide, angle, k in ((names[0], 0.48, 0.075, hour / 12 * 2 * PI, 0), (names[1], 0.72, 0.055, minute / 60 * 2 * PI, 1)):
        d = y - 0.006 - 0.008 * k
        line = [(x - wide * radius * 0.6, z - radius * 0.12), (x + wide * radius * 0.6, z - radius * 0.12), (x + wide * radius, z + far * radius * 0.6), (x, z + far * radius), (x - wide * radius, z + far * radius * 0.6)]
        o = made(name, [slab(line, d - 0.006, d, "#3d2c28"), disc((x, d, z), radius * 0.075, 0.01 + 0.004 * k, "#c78a45", around=8)], at, to)
        o.rotation_euler = (0, angle, 0)


def bookshelf():
    w, y0, y1 = 0.90, -0.27, 0.27
    parts = []
    for x in (-w, w):
        n = 6
        line = [(y1, 0.0), (y1, 1.47)] + [(y1 - 0.10 + 0.10 * math.cos(a), 1.42 + 0.10 * math.sin(a)) for a in np.linspace(0, PI / 2, n)] + \
               [(y0 + 0.10 - 0.10 * math.sin(a), 1.42 + 0.10 * math.cos(a)) for a in np.linspace(0, PI / 2, n)] + [(y0, 0.0), (y0 + 0.13, 0.0), (y0 + 0.17, 0.10), (y1 - 0.17, 0.10), (y1 - 0.13, 0.0)]
        o = slab(line, -0.06, 0.06, WOOD, bevel=0.024, edge=LIGHT)
        parts.append(wooden(place(o, (x, 0, 0), (0, 0, PI / 2)), "z", seed=x))
    parts.append(box((0, 0.235, 0.78), (1.72, 0.03, 1.24), "#8a5230", bevel=0.0))
    for z, thick in ((0.20, 0.10), (0.77, 0.075), (1.38, 0.085)):
        parts.append(plank((0, 0.0, z), (1.70, 0.50, thick), LIGHT if z > 1 else WOOD, 0.012))
    parts.append(plank((0, -0.20, 0.12), (1.70, 0.05, 0.12), DARK, 0.01))
    red, gold, blue, teal, green = "#dd6a62", "#efbf62", "#5b8fc4", "#4d9aa6", "#5aa872"
    loose = []
    for row, z, things in ((0, 0.808, ((-0.82, 0.12, 0.40, red, 0), (-0.69, 0.11, 0.42, gold, 0), (-0.57, 0.12, 0.41, teal, 0), (-0.44, 0.12, 0.42, blue, -0.30), (0.09, 0.15, 0.43, red, 0.34), (0.44, 0.13, 0.41, gold, 0), (0.58, 0.12, 0.43, teal, 0), (0.71, 0.10, 0.39, blue, 0))),
                           (1, 0.252, ((-0.82, 0.12, 0.41, red, 0), (-0.69, 0.09, 0.38, gold, 0), (-0.59, 0.12, 0.42, blue, 0), (-0.46, 0.11, 0.38, green, -0.32), (0.06, 0.15, 0.43, red, 0.30), (0.36, 0.12, 0.42, blue, 0), (0.49, 0.13, 0.40, gold, 0), (0.63, 0.12, 0.43, green, 0)))):
        for x, wide, high, c, lean in things:
            if lean:
                loose.append((book(x if lean < 0 else x, z, wide, high, c, lean), (x + wide / 2, -0.04, z)))
            else:
                parts += book(x, z, wide, high, c)
    body = made("Body", parts)
    for k, (things, at) in enumerate(loose):
        made("Book%d" % k, things, at, body)
    top = 1.4225
    clay = "#c4714a"
    pot = turned([(0.12, 0.0), (0.155, 0.17), (0.18, 0.175), (0.185, 0.24), (0.16, 0.245), (0.15, 0.21), (0.0, 0.21)], (-0.42, 0, top), clay, around=14)
    dye(pot, lambda p, n, c: mix(c, "#5a3626" if top + 0.19 < p.z < top + 0.215 else "#e59a6c", 0.9 if top + 0.19 < p.z < top + 0.215 else 0.3 * max(0.0, n.z)))
    leaves = []
    for k in range(11):
        up = k >= 7
        a = 2 * PI * k / (4 if up else 7) + (0.5 if up else 0)
        long, rise = (0.34, 1.0) if up else (0.32, 0.38)

        def leaf(u, v, long=long, rise=rise):
            s = 2 * u - 1
            wide = 0.062 * math.sin(PI * min(1.0, 0.12 + 0.88 * v)) ** 0.7
            return long * v * math.cos(rise) + 0.03, s * wide, long * v * math.sin(rise) * (1.35 - 0.65 * v) + abs(s) * wide * 0.5
        o = sheet("leaf", leaf, 2, 4, look("#5fae5a"), both=True)
        dye(o, lambda p, n, c: mix(mix(c, "#3d8a4a", 0.6 * max(0.0, 1 - abs(p.y) * 60) + 0.2 * max(0.0, -n.z)), "#a4d873", min(0.7, 2.0 * math.hypot(p.x, p.z) ** 1.6)))
        leaves.append(place(o, (-0.42, 0, top + 0.20), (0, 0, a)))
    plant = made("Plant", [pot], (-0.42, 0, top), body)
    made("Leaves", leaves, (-0.42, 0, top + 0.20), plant)
    x, z, r = 0.36, top + 0.17, 0.105
    small = [plank((x, 0, top + 0.02), (0.36, 0.20, 0.04), WOOD, 0.01), wooden(slab([(x + p, q + top) for p, q in arch(0.145, 0.03, 0.17, 0.33, 9)], -0.075, 0.075, WOOD, bevel=0.018, edge=LIGHT), "x")] + dial((x, -0.074, z), r, 0.012, 4)
    clock = made("Clock", small, (x, 0, top), body)
    hands((x, -0.086, z), r, 3, 0, clock)
    stand((-0.55, -1.05, 0), PI)
    stand((0.65, -1.05, 0), PI)


# --- chairs ---

def armchair():
    c, seat_c, deep = "#ee7462", "#f2806c", "#cc5648"
    under = box((0, 0.04, 0.36), (1.12, 1.02, 0.36), c, bevel=0.06, segments=2)
    back = kit.slab([(x * (0.92 + 0.08 * min(1.0, (z + 0.53) / 0.8)), z) for x, z in arch(0.62, -0.53, 0.28, 0.72, 13, 0.75)], -0.17, 0.17, c, bevel=0.12, segments=3)
    place(back, (0, 0.44, 0.98), (-0.17, 0, 0))
    parts, prints = [under, back], []
    for x, z in ((-0.32, 1.34), (0.05, 1.50), (0.38, 1.28), (-0.10, 1.16), (-0.42, 1.02), (0.24, 0.98), (-0.08, 0.84), (0.45, 0.80)):
        prints += printed(back, (x, 0.2, z), (0, -1, 0.17), 0.19, roll=0.12)
    for x, z in ((-0.30, 1.28), (0.25, 1.30), (0.0, 1.05), (-0.35, 0.80), (0.34, 0.86), (0.02, 0.62)):
        prints += printed(back, (x, 0.7, z), (0, 1, 0), 0.19, roll=0.12)
    for x in (-0.32, 0.28):
        prints += printed(under, (x, -0.5, 0.30), (0, -1, 0), 0.18, roll=0.15)
    for x in (-0.62, 0.62):
        s = 1 if x > 0 else -1
        arm = box((x, 0.0, 0.46), (0.27, 1.10, 0.56), c, bevel=0.08, segments=2)
        roll = place(turned([(0.10, 0.0), (0.165, 0.025), (0.185, 0.08), (0.185, 1.04), (0.165, 1.10), (0.10, 1.13)], (0, 0, 0), c, around=16, sharp=60), (s * 0.645, 0.565, 0.79), (PI / 2, 0, 0))
        parts += [arm, roll, ball((s * 0.645, -0.57, 0.79), (0.06, 0.028, 0.06), deep, around=10, rings=5)]
        for y, z in ((-0.30, 0.50), (0.08, 0.34), (0.38, 0.56), (-0.32, 0.24)):
            prints += printed(arm, (s * 0.76, y, z), (s, 0, 0), 0.19, roll=0.15)
        for y in (-0.34, 0.02, 0.36):
            prints += printed(roll, (s * (0.645 + (0.06 if y == 0.02 else -0.05)), y, 0.97), (s * 0.35 if y == 0.02 else -s * 0.3, 0, 1), 0.18, roll=0.1 + y, up=(0, 1, 0))
        prints += printed(arm, (x, -0.55, 0.42), (0, -1, 0), 0.15, roll=PI / 2)
    for x in (-0.56, 0.56):
        for y in (-0.40, 0.46):
            parts.append(wooden(turned([(0.055, 0.0), (0.085, 0.20)], (x, y, 0.0), WOOD, around=10), "z"))
    body = made("Body", parts + prints)
    seat = box((0, 0, 0), (0.98, 0.98, 0.25), seat_c, bevel=0.09, segments=3)
    for p in seat.data.vertices:
        p.co.z += 0.05 * (1 - (p.co.x / 0.49) ** 2) if p.co.z > 0 else 0
    place(seat, (0, -0.10, 0.59))
    on = []
    for x, y in ((-0.26, 0.02), (0.16, 0.10), (0.28, -0.28), (-0.12, -0.34)):
        on += printed(seat, (x, y, 0.75), (0, 0, 1), 0.18, roll=0.2, up=(0, 1, 0))
    for x in (-0.22, 0.22):
        on += printed(seat, (x, -0.6, 0.59), (0, -1, 0), 0.15, roll=0.1)
    made("Seat", [seat] + on, (0, -0.10, 0.48), body)
    sit((0, -0.16, 0.74), 0, body)


def rockingchair():
    far = 1.55  # the radius of the runners: Rock turns round the middle of their circle and stays on the floor
    parts = []
    lean = lambda z: 0.36 + 0.27 * (z - 0.55)  # noqa: E731  the back leans
    for s in (-1, 1):
        x = s * 0.47
        line = [(x * 1.06, far * math.sin(a), 0.055 + far * (1 - math.cos(a))) for a in np.linspace(-0.60, 0.66, 13)]
        parts.append(wooden(beam(line, 0.10, [0.075] + [0.11] * 11 + [0.075], WOOD), "y", seed=s))
        for y, top in ((-0.36, -0.30), (0.42, 0.32)):
            parts.append(wooden(stick((x * 1.06, y, 0.12), (x * 0.92, top, 0.54), 0.042, WOOD, around=8, end=0.052), "z"))
        parts.append(wooden(stick((x * 1.0, -0.34, 0.28), (x * 1.0, 0.37, 0.28), 0.028, LIGHT, around=7), "y"))
        # the posts of the back: turned wood
        a, b = np.array((s * 0.45, lean(0.55), 0.55)), np.array((s * 0.52, lean(1.62), 1.62))
        for t0, t1, r0, r1 in ((0.0, 0.42, 0.045, 0.058), (0.56, 1.0, 0.060, 0.062)):
            parts.append(wooden(stick(a + (b - a) * t0, a + (b - a) * t1, r0, WOOD, around=9, end=r1), "z"))
        parts += [knob(tuple(a + (b - a) * 0.49), 0.068, LIGHT), wooden(stick(a + (b - a) * 0.40, a + (b - a) * 0.58, 0.035, DARK, around=7), "z"), knob(tuple(b + (0, 0.02, 0.07)), 0.090, LIGHT)]
        # an arm with a round end and what carries it
        line = curve([(s * 0.49, lean(0.98), 0.98), (s * 0.54, 0.16, 0.95), (s * 0.60, -0.16, 0.95), (s * 0.60, -0.36, 0.955), (s * 0.60, -0.44, 0.90)], 9)
        parts.append(wooden(beam(line, [0.08, 0.09, 0.10, 0.11, 0.125, 0.14, 0.15, 0.15, 0.13], 0.07, LIGHT, None), "y"))
        for y0, y1 in ((-0.22, -0.28), (0.02, 0.0)):
            parts.append(wooden(stick((s * 0.50, y0, 0.58), (s * 0.58, y1, 0.93), 0.030, WOOD, around=7), "z"))
    for y in (-0.33, 0.38):
        parts.append(wooden(stick((-0.46, y, 0.36), (0.46, y, 0.36), 0.028, LIGHT, around=7), "x"))
    seat = slab([(0.56 * q[0], 0.41 * q[1]) for q in face_of(1, 1, 5.0, 24)], -0.045, 0.045, WOOD, bevel=0.022, edge=LIGHT)
    parts.append(wooden(place(seat, (0, 0.0, 0.57), (-PI / 2, 0, 0)), "x"))
    top = [(-0.47, 1.28), (-0.2, 1.33), (0.2, 1.33), (0.47, 1.28)] + [(0.47 * math.cos(a), 1.50 + 0.17 * (0.5 - 0.5 * math.cos(2 * min(a, PI - a))) ** 0.8) for a in np.linspace(0, PI, 13)]
    crest = slab(top, -0.035, 0.035, WOOD, bevel=0.016, edge=LIGHT)
    for p in crest.data.vertices:
        p.co.y += lean(p.co.z) + 0.05 * (1 - (p.co.x / 0.47) ** 2)
    parts.append(wooden(crest, "x"))
    for x in (-0.27, -0.09, 0.09, 0.27):
        parts.append(wooden(stick((x * 0.95, lean(0.58) - 0.01, 0.58), (x * 1.06, lean(1.32) + 0.04, 1.32), 0.030, WOOD, around=7), "z"))
    rock = made("Rock", parts, (0, 0, far))
    dents = [(-0.22, -0.15), (0.22, -0.15), (-0.22, 0.15), (0.22, 0.15), (0, 0)]

    def pad(side):
        def point(u, v):
            x, y = 2 * u - 1, 2 * v - 1
            h = ((1 - x ** 6) * (1 - y ** 6)) ** 0.5
            px, py = x * 0.48 * (1 - 0.13 * y ** 6), y * 0.37 * (1 - 0.13 * x ** 6)
            return px, py, side * 0.105 * h - (0.095 * sum(math.exp(-((px - a) ** 2 + (py - b) ** 2) / 0.0045) for a, b in dents) if side > 0 else 0)
        return point
    cushion = [sheet("pad", pad(1), 16, 14, look("#f8dc92")), sheet("pad", lambda u, v: pad(-1)(1 - u, v), 6, 6, look("#f8dc92"))]
    for o in cushion:
        dye(o, lambda p, n, c: mix(c, "#c98a4a", min(0.6, 1.5 * max(0.0, 0.97 - n.z))))
        place(o, (0, -0.02, 0.70))
    cushion += [ball((a, b - 0.02, 0.732), (0.022, 0.022, 0.012), "#dba95c", around=7, rings=4) for a, b in dents]
    made("Cushion", cushion, (0, 0, 0.62), rock)
    sit((0, -0.08, 0.77), 0, rock)


# --- the television ---

def tv():
    teal = "#62b9a8"
    parts = [box((0, 0.035, 0.83), (1.56, 0.73, 1.08), teal, "shine", 0.10, segments=3), box((0, 0.44, 0.83), (1.10, 0.24, 0.80), "#5f6b7d", bevel=0.08, segments=2)]
    dye(parts[0], lambda p, n, c: mix(mix(c, "#9fe0cf", 0.45 * max(0.0, n.z)), "#2f6f74", 0.25 * max(0.0, 0.7 - p.z)))
    for x in (-0.58, 0.58):
        for y in (-0.26, 0.28):
            parts.append(wooden(stick((x * 1.12, y * 1.15, 0.0), (x, y, 0.32), 0.05, WOOD, around=9, end=0.085), "z"))
    mx, mz, hx, hz = -0.185, 0.85, 0.475, 0.40
    outer, inner = pane_of(hx + 0.075, hz + 0.075, 0.09, 7), pane_of(hx, hz, 0.15, 7)
    n = 28
    v = [(mx + a, -0.32, mz + b) for a, b in outer] + [(mx + a * 0.985, -0.365, mz + b * 0.985) for a, b in outer] + [(mx + a, -0.338, mz + b) for a, b in inner]
    frame = mesh_of("frame", v, [[j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k] for j in range(2) for k in range(n)], look("#5d6878"))
    frame.data.use_auto_smooth, frame.data.auto_smooth_angle = True, math.radians(35)
    if frame.data.polygons[n].normal.y > 0:
        frame.data.flip_normals()
    dye(frame, lambda p, m, c: mix(mix(c, "#8d99a8", 0.7 * max(0.0, m.z)), "#3b4454", 0.7 * max(0.0, -m.z)))
    parts.append(frame)
    for k in range(5):
        parts.append(box((0.555, -0.332, 0.67 - k * 0.043), (0.24, 0.02, 0.018), "#34646b", bevel=0.006, segments=1))
    parts += [ball((0.50 + 0.11 * k, -0.335, 0.42), (0.032, 0.022, 0.032), "#d99a55", "shine", 8, 5) for k in (0, 1)]
    parts.append(ball((0, 0, 1.37), (0.21, 0.17, 0.10), "#98a3b2", "shine", 14, 7))
    body = made("Body", parts)
    grid = 10  # the screen: a material of its own, uv 0..1 (left to right, top to bottom)
    v, uv, f = [], [], []
    for j in range(grid // 2 + 1):
        r = j / (grid / 2)
        for a, b in inner:
            v.append((mx + a * r, -0.342 - 0.03 * (1 - r * r), mz + b * r))
            uv.append((0.5 + a * r / hx / 2, 0.5 + b * r / hz / 2))
    for j in range(grid // 2):
        for k in range(n):
            q = [j * n + k, (j + 1) * n + k, (j + 1) * n + (k + 1) % n, j * n + (k + 1) % n]
            f.append(q if j else q[:3])
    screen = mesh_of("Screen", v, f, look("#bcd9d2", "glow"), uv)
    if screen.data.polygons[-1].normal.y > 0:
        screen.data.flip_normals()

    def shine(p, m, c):
        x, z = (p.x - mx) / hx, (p.z - mz) / hz
        c = mix(c, "#7fa8a8", 0.75 * min(1.0, max(abs(x), abs(z)) ** 5 + 0.25 * max(0.0, x - z)))
        return mix(c, "#f4fffb", 0.95 * math.exp(-((x + 0.62) ** 2 * 26 + (z - 0.52) ** 2 * 9)))
    dye(screen, shine)
    made("Screen", [screen], (mx, -0.34, mz), body)
    for name, z, a in (("KnobUp", 1.10, 0.2), ("KnobLow", 0.86, -0.9)):
        thing = [disc((0, 0, 0), 0.092, 0.03, "#66717f", around=18), disc((0, -0.02, 0), 0.075, 0.035, "#c3ccd6", "shine", 18, 0.012), box((0, -0.062, 0), (0.028, 0.03, 0.135), "#7c8896", "shine", 0.008, segments=1)]
        for o in thing:
            soft(o)
            place(o, (0.555, -0.33, z))
        made(name, thing, (0.555, -0.33, z), body).rotation_euler = (0, a, 0)
    for name, s in (("AntennaL", -1), ("AntennaR", 1)):
        foot = np.array((s * 0.075, 0, 1.44))
        end = foot + (s * 0.30, 0, 0.52)
        made(name, [stick(foot, end, 0.022, "#8b95a3", "shine", 7, 0.014), knob(tuple(end), 0.048, "#a7b1be", "shine"), knob(tuple(foot), 0.035, "#8b95a3", "shine")], tuple(foot), body)
    stand((-1.10, -1.45, 0), PI - 0.75)
    stand((1.10, -1.45, 0), PI + 0.75)


# --- the fireplace of ice ---

def fireplace():
    rnd = np.random.default_rng(4)
    half, spring = 0.44, 0.66  # the opening: half its width, where the arch begins

    def warm(p, n):
        """How much light of the fire falls on a point."""
        d = math.hypot(p.x * 0.95, (p.z - 0.55) * 0.85)
        return max(0.0, 1 - (d - 0.36) / 0.34) * max(0.0, min(1.0, 0.55 - n.y * 0.25)) if p.y < 0.35 else 0.0

    def ice(o, tone=0.0):
        def shade(p, n, c):
            c = mix(mix(c, "#7fc0dd", tone * 0.45 + 0.35 * max(0.0, -n.z) + 0.10 * max(0.0, 0.5 - p.z)), "#f2fbff", 0.35 * max(0.0, n.z))
            return mix(c, "#ffdca4", 0.9 * warm(p, n))
        return dye(o, shade)

    def brick(at, size, bevel=0.035, turn=(0, 0, 0)):
        o = box((0, 0, 0), size, "#b4e2ee", "shine", bevel, segments=1, edge="#ecfbff")
        return ice(place(o, at, turn), rnd.uniform(0, 1))
    parts = []
    # what is between the bricks, with the tunnel of the fire
    line = [(-0.76, 0.16), (-half, 0.16)] + [(-half * math.cos(a), spring + half * math.sin(a)) for a in np.linspace(0, PI, 13)] + [(half, 0.16), (0.76, 0.16), (0.76, 1.36), (-0.76, 1.36)]
    core = slab(line, -0.27, 0.36, "#79b4d8")

    def inside(p, n, c):
        if abs(p.x) < half + 0.01 and p.z < spring + half + 0.01 and abs(n.y) < 0.5:
            return mix("#e98a45", "#7a3a2c", 0.15 + 0.85 * max(0.0, (p.y + 0.27) / 0.63))
        return c
    parts.append(dye(core, inside))
    back = box((0, 0.36, 0.64), (0.96, 0.04, 0.98), "#a14b30", bevel=0.0)
    dye(back, lambda p, n, c: mix(c, "#79b4d8", 1.0 if n.y > 0.5 else 0.0))
    parts += [back, box((0, 0.02, 0.155), (0.92, 0.70, 0.06), "#e9b97c", bevel=0.0)]
    for z, wide in ((0.30, 0.56), (0.58, 0.30), (0.86, 0.50), (1.14, 0.34)):  # rows of the corners: long and short in turn
        for s in (-1, 1):
            w = 0.26
            parts.append(brick((s * 0.70, -0.30 + wide / 2 - 0.02, z), (w, wide, 0.265)))
            rest = 0.72 - wide
            parts.append(brick((s * 0.70, 0.40 - rest / 2, z), (w, rest - 0.012, 0.265)))
    for x, z, w in ((-0.36, 1.235, 0.40), (0.36, 1.235, 0.40)):
        parts.append(brick((x, -0.255, z), (w, 0.12, 0.15), 0.03))
    for s in (-1, 1):  # the round frame of the fire
        for z, h in ((0.29, 0.25), (0.545, 0.25)):
            parts.append(brick((s * 0.52, -0.27, z), (0.175, 0.20, h), 0.032))
    count = 7
    for k in range(count):
        a0, a1 = PI * k / count + 0.018, PI * (k + 1) / count - 0.018
        r0, r1 = half - 0.005, half + 0.17
        pts = [(r1 * math.cos(a), spring + 0.012 + r1 * math.sin(a)) for a in (a0, (a0 + a1) / 2, a1)] + [(r0 * math.cos(a), spring + 0.012 + r0 * math.sin(a)) for a in (a1, (a0 + a1) / 2, a0)]
        parts.append(ice(slab(pts, -0.38, -0.18, "#bfe8f2", "shine", bevel=0.028, edge="#f0fcff"), rnd.uniform(0, 0.6)))
    for z, xs in ((0.30, (-0.30, 0.30)), (0.58, (-0.42, 0.18)), (0.86, (-0.18, 0.42)), (1.14, (-0.30, 0.30))):  # the back
        parts += [brick((x, 0.37, z), (0.59 if abs(x) == 0.30 else (0.35 if abs(x) == 0.42 else 0.83), 0.10, 0.265)) for x in xs]
    for x, y, w, d in ((-0.74, -0.31, 0.44, 0.48), (-0.74, 0.22, 0.44, 0.56), (0.0, -0.04, 1.02, 1.02), (0.74, -0.26, 0.44, 0.58), (0.74, 0.27, 0.44, 0.46)):  # the shelf
        parts.append(brick((x, y - 0.0, 1.49), (w - 0.01, d - 0.01, 0.27), 0.055))
    for x, y, w, d in ((-0.80, -0.36, 0.60, 0.54), (-0.80, 0.18, 0.40, 0.52), (0.0, -0.36, 0.98, 0.54), (0.80, -0.36, 0.60, 0.54), (0.80, 0.18, 0.40, 0.52)):
        parts.append(brick((x, y, 0.08), (w - 0.01, d - 0.01, 0.165), 0.04))
    body = made("Body", parts)
    logs = []
    for x0, y0, z0, x1, y1, z1 in ((-0.30, -0.12, 0.25, 0.22, 0.10, 0.25), (0.30, -0.14, 0.25, -0.20, 0.12, 0.27), (-0.26, 0.14, 0.36, 0.26, 0.04, 0.38), (-0.05, -0.24, 0.24, 0.06, 0.12, 0.38)):
        logs.append(wooden(stick((x0, y0, z0), (x1, y1, z1), 0.065, "#8a4f2a", around=8), "x"))
        a, d = np.array((x0, y0, z0)), np.array((x1 - x0, y1 - y0, z1 - z0))
        d /= np.linalg.norm(d)
        logs.append(stick(a - d * 0.004, a + d * 0.01, 0.050, "#e2ab6e", around=8))
    logs += [ball((x, y, 0.20), (0.07, 0.06, 0.035), c, "glow", 7, 4) for x, y, c in ((-0.12, -0.10, "#ff8a3a"), (0.10, -0.06, "#ffb04a"), (0.0, 0.10, "#ff7030"), (-0.20, 0.05, "#ff8a3a"), (0.19, 0.08, "#ffa040"))]
    made("Logs", logs, (0, 0, 0.18), body)

    def flame(name, at, wide, high, low, tip, bend):
        prof = ((0.0, 0.42), (0.10, 0.80), (0.24, 1.0), (0.40, 0.90), (0.58, 0.62), (0.76, 0.34), (0.90, 0.13), (1.0, 0.0))

        def point(u, v):
            t, r = prof[int(round(v * (len(prof) - 1)))]
            a = 2 * PI * u
            return (at[0] + r * wide * math.cos(a) + bend * math.sin(t * 5.0) * t, at[1] + r * wide * 0.55 * math.sin(a), at[2] + t * high)
        o = sheet("flame", point, 9, len(prof) - 1, look(low, "glow"), closed=True)
        dye(o, lambda p, n, c: mix(c, tip, ((p.z - at[2]) / high) ** 1.1))
        made(name, [o], at, body)
    for k, args in enumerate((((0.0, 0.0, 0.28), 0.27, 0.66, "#ffb23a", "#f4622c", 0.10), ((-0.19, 0.02, 0.28), 0.14, 0.40, "#ffb23a", "#f2702e", -0.07), ((0.20, 0.02, 0.28), 0.14, 0.44, "#ffb23a", "#f2702e", 0.06),
                              ((-0.02, -0.10, 0.28), 0.20, 0.44, "#ffe27a", "#ffa632", -0.05), ((0.02, -0.17, 0.28), 0.12, 0.27, "#fff6c4", "#ffd65a", 0.03))):
        flame("Flame%d" % k, *args)
    body.location.y = 0.06
    stand((-1.05, -1.35, 0), PI - 0.80)
    stand((1.05, -1.35, 0), PI + 0.80)


# --- the piano ---

def piano():
    parts = [plank((0, 0.62, 0.74), (1.80, 0.54, 1.44), WOOD, 0.02), plank((0, 0.60, 1.49), (1.94, 0.68, 0.09), LIGHT, 0.028)]
    parts.append(plank((0, 0.345, 1.18), (1.60, 0.03, 0.44), LIGHT, 0.01))
    cheek = [(0.36, 0.62), (0.36, 1.12), (0.24, 1.08), (0.18, 0.97), (0.05, 0.93), (-0.12, 0.92), (-0.20, 0.87), (-0.21, 0.66), (-0.17, 0.62)]
    for s in (-1, 1):
        o = slab(cheek, -0.055, 0.055, WOOD, bevel=0.02, edge=LIGHT)
        parts.append(wooden(place(o, (s * 0.845, 0, 0), (0, 0, PI / 2)), "z", seed=s))
        parts.append(plank((s * 0.82, -0.10, 0.35), (0.10, 0.10, 0.56), WOOD, 0.02))
        parts.append(plank((s * 0.82, 0.10, 0.06), (0.15, 0.60, 0.12), DARK, 0.025))
    parts.append(plank((0, 0.08, 0.68), (1.60, 0.54, 0.11), WOOD, 0.02))
    parts.append(plank((0, -0.165, 0.755), (1.58, 0.045, 0.085), LIGHT, 0.012))
    lid = [(0.36, 1.13), (0.31, 1.14), (0.17, 0.90), (0.18, 0.86), (0.36, 0.86)]  # the slanting board over the keys
    o = slab([(x, z) for x, z in lid], -0.79, 0.79, WOOD, bevel=0.015, edge=LIGHT)
    parts.append(wooden(place(o, (0, 0, 0), (0, 0, PI / 2)), "x"))
    parts.append(wooden(stick((-0.79, 0.30, 1.13), (0.79, 0.30, 1.13), 0.026, LIGHT, around=7), "x"))
    parts.append(plank((0, 0.215, 1.00), (0.72, 0.10, 0.035), LIGHT, 0.012))
    parts.append(plank((0, 0.34, 0.22), (0.44, 0.03, 0.16), DARK, 0.01))
    body = made("Body", parts)
    tilt = -0.36
    pages = []
    for s in (-1, 1):
        def page(u, v, s=s):
            return s * 0.27 * u, -0.035 * math.sin(PI * u ** 0.6) - 0.004, 0.36 * v
        o = sheet("page", page, 5, 3, look("#fdf6e4"), both=True)
        pages.append(place(o, (0, 0, 0), (0, 0, 0)))
        for k in range(5):
            z = 0.30 - k * 0.055
            line = [np.array(page(u, 0, s)) + (0, -0.006, z + 0.008 * math.sin(u * 19 + k)) for u in np.linspace(0.18, 0.86 - 0.2 * (k == 4), 6)]
            m = mesh_of("line", [tuple(p + (0, 0, d)) for d in (0.005, -0.005) for p in line], [[i, i + 1, 7 + i, 6 + i] for i in range(5)], look("#a79a94"))
            if m.data.polygons[0].normal.y > 0:
                m.data.flip_normals()
            pages.append(m)
    pages.append(box((0, 0.012, 0.18), (0.57, 0.012, 0.38), "#d9b98c", bevel=0.0))
    for o in pages:
        soft(o, much=0.05)
        place(o, (0, 0.215, 1.02), (tilt, 0, 0))
    made("Notes", pages, (0, 0.23, 1.02), body)
    keys, first = 21, -0.777
    wide = 2 * 0.777 / keys
    for g in range(7):  # Keys0..Keys6 from the left: three white keys and their black ones, they turn round their back end
        things = []
        for i in range(3):
            k = g * 3 + i
            x = first + (k + 0.5) * wide
            things.append(dye(box((x, 0.015, 0.775), (wide - 0.008, 0.33, 0.055), "#fffaf0", bevel=0.0), lambda p, n, c: mix(c, "#8d7f86", 0.75 if n.z < 0.5 and n.y > -0.5 else 0.12 * max(0.0, -n.y))))
            if k % 7 not in (2, 6) and k < keys - 1:
                things.append(dye(box((x + wide / 2, 0.075, 0.822), (wide * 0.56, 0.21, 0.055), "#383640", bevel=0.010, segments=1), lambda p, n, c: mix(c, "#8b8896", 0.6 * max(0.0, n.z) * (p.y < 0.0))))
        made("Keys%d" % g, things, (first + (g * 3 + 1.5) * wide, 0.18, 0.775), body)
    pedals = []
    for x in (-0.12, 0, 0.12):
        pedals.append(rope([(x, 0.36, 0.20), (x, 0.24, 0.20), (x, 0.13, 0.17), (x, 0.08, 0.15)], [0.022, 0.024, 0.036, 0.030], "#e0b04c", "shine", 7, 2))
    made("Pedals", pedals, (0, 0.34, 0.20), body)
    top = [wooden(turned([(0.24, 0.0), (0.28, 0.02), (0.285, 0.07), (0.26, 0.095), (0.0, 0.10)], (0, -0.80, 0.46), LIGHT, around=18), "x")]
    for a in (0.8, 2.35, 3.92, 5.5):
        top.append(wooden(stick((0.25 * math.cos(a), -0.80 + 0.25 * math.sin(a), 0.0), (0.17 * math.cos(a), -0.80 + 0.17 * math.sin(a), 0.48), 0.042, WOOD, around=8, end=0.050), "z"))
    stool = made("Stool", top, (0, -0.80, 0))
    sit((0, -0.82, 0.56), PI, stool)
    stand((1.45, -0.55, 0), -PI / 4)


# --- the aquarium ---

def little_fish(size, body, fin):
    """Looks to -Y; its middle is the origin. Not shaded, so that it stays bright behind the glass."""
    o = ball((0, 0, 0), (0.15, 0.40, 0.27), body, "glow", around=9, rings=7)
    for p in o.data.vertices:
        p.co.x *= 1 - 0.55 * max(0.0, p.co.y / 0.40)
        p.co.z *= 1 - 0.45 * max(0.0, p.co.y / 0.40)
    out = [dye(o, lambda p, n, c: mix(mix(c, "#fff3cf", 0.55 * max(0.0, -n.z)), fin, 0.45 * max(0.0, n.z)))]
    for line in ([(0.30, 0.0), (0.62, -0.24), (0.55, 0.0), (0.62, 0.26)], [(-0.12, 0.22), (0.26, 0.12), (0.22, 0.34), (0.06, 0.42)], [(-0.02, -0.22), (0.08, -0.38), (0.20, -0.30), (0.20, -0.12)]):
        out.append(place(slab(line, -0.02, 0.02, fin, "glow"), (0, 0, 0), (0, 0, PI / 2)))
    for s in (-1, 1):
        out.append(ball((s * 0.115, -0.22, 0.05), (0.035, 0.06, 0.06), "#fdfcfa", "glow", around=7, rings=4))
        out.append(ball((s * 0.142, -0.235, 0.05), (0.02, 0.035, 0.035), COAL, "glow", around=6, rings=4))
        out.append(place(slab([(0.0, 0.02), (0.16, -0.12), (0.20, 0.03)], -0.012, 0.012, fin, "glow"), (s * 0.13, -0.02, -0.05), (0, 0, PI / 2 - s * 0.6)))
    for o in out:
        soft(o, much=0.10)
        o.data.transform(Matrix.Scale(size, 4))
    return out


def aquarium():
    rnd = np.random.default_rng(12)
    parts = [plank((0, 0.02, 0.36), (1.70, 0.80, 0.50), WOOD, 0.015), plank((0, 0, 0.655), (1.96, 1.02, 0.09), LIGHT, 0.028)]
    for x in (-0.86, 0.86):
        for y in (-0.42, 0.42):
            parts.append(plank((x, y, 0.31), (0.15, 0.13, 0.62), WOOD, 0.018))
    for s in (-1, 1):
        parts += [plank((s * 0.375, -0.395, 0.37), (0.72, 0.03, 0.40), LIGHT, 0.012, seed=s * 2.0), knob((s * 0.09, -0.43, 0.40), 0.036, DARK)]
    parts.append(plank((0, -0.40, 0.13), (1.60, 0.05, 0.07), DARK, 0.012))
    x1, y1, z0, z1, wl = 0.90, 0.44, 0.71, 1.62, 1.50  # the tank and the level of the water
    parts.append(box((0, 0, z0 + 0.02), (2 * x1 - 0.02, 2 * y1 - 0.02, 0.05), "#4a93b0", bevel=0.0))

    def ground(u, v):
        x, y = (2 * u - 1), (2 * v - 1)
        h = 0.10 + 0.055 * math.sin(x * 3.1 + 0.8) * math.cos(y * 1.7) + 0.05 * y
        return x * (x1 - 0.02), y * (y1 - 0.02), z0 + 0.04 + h
    sand = sheet("sand", ground, 14, 6, look("#e2c796"))
    dye(sand, lambda p, n, c: mix(mix(c, "#b99a74", 0.5 * (0.5 + 0.5 * math.sin(p.x * 17 + 9 * math.sin(p.y * 13)))), "#fbe9c0", 0.3 * max(0.0, p.z - z0 - 0.14) * 10))
    parts.append(sand)
    for s, low in ((-1, True), (1, True)):  # the sand seen through the panes
        front = [ground(u, 0 if s < 0 else 1) for u in np.linspace(0, 1, 9)]
        m = mesh_of("cut", front + [(x, y, z0) for x, y, _z in front], [[i, i + 1, 10 + i, 9 + i] for i in range(8)], look("#c9ab7e"))
        if m.data.polygons[0].normal.y * s < 0:
            m.data.flip_normals()
        parts.append(m)
        front = [ground(0 if s < 0 else 1, u) for u in np.linspace(0, 1, 5)]
        m = mesh_of("cut", front + [(x, y, z0) for x, y, _z in front], [[i, i + 1, 6 + i, 5 + i] for i in range(4)], look("#c9ab7e"))
        if m.data.polygons[0].normal.x * s < 0:
            m.data.flip_normals()
        parts.append(m)
    for k in range(13):
        u, v, r = rnd.uniform(0.06, 0.94), rnd.uniform(0.08, 0.9), rnd.uniform(0.022, 0.055)
        x, y, z = ground(u, v)
        parts.append(ball((x * 0.94, y * 0.88, z), (r * 1.2, r, r * 0.7), ("#8fb8b4", "#7d9fb2", "#b9c9b4", "#a8a3b8")[k % 4], around=8, rings=5))
    x, y, z = ground(0.90, 0.35)
    parts.append(ball((x - 0.04, y, z + 0.03), (0.13, 0.10, 0.09), "#6f93ac", around=9, rings=6))
    x, y, z = ground(0.12, 0.62)
    parts += [ball((x + 0.12, y, z), (0.17, 0.12, 0.12), "#a98a83", around=9, rings=6)]
    # the frame of the glass
    for z, r in ((z1, 0.034), (z0 + 0.01, 0.028)):
        line = [(x1, -y1 + 0.05, z), (x1, y1 - 0.05, z), (x1 - 0.05, y1, z), (-x1 + 0.05, y1, z), (-x1, y1 - 0.05, z), (-x1, -y1 + 0.05, z), (-x1 + 0.05, -y1, z), (x1 - 0.05, -y1, z)]
        parts.append(dye(rope(line, r, "#a8dcf0" if z > 1 else "#4f9fc0", "shine", around=6, steps=1, closed=True), lambda p, n, c: mix(c, "#f0fcff", 0.6 * max(0.0, n.z))))
    for x in (-1, 1):
        for y in (-1, 1):
            parts.append(stick((x * (x1 - 0.012), y * (y1 - 0.012), z0), (x * (x1 - 0.012), y * (y1 - 0.012), z1), 0.017, "#bfe8f6", "shine", 6))
    body = made("Body", parts)
    greens = ("#4f9d63", "#3f8a72", "#69b06a", "#4f9d63", "#3f8a72")
    for k, (u, v, high) in enumerate(((0.10, 0.25, 0.50), (0.60, 0.88, 0.46), (0.92, 0.55, 0.48), (0.22, 0.80, 0.42), (0.27, 0.22, 0.36))):
        x, y, z = ground(u, v)
        things = []
        for i in range(3 if k < 4 else 1):
            a, h = i * 2.1 + k, high * (1 - 0.2 * i)
            dx, dy = 0.06 * math.cos(a) * (k < 4), 0.05 * math.sin(a) * (k < 4)
            line = [(x + dx + 0.035 * math.sin(t * 6 + a), y + dy, z - 0.02 + h * t) for t in np.linspace(0, 1, 7)]
            things.append(dye(rope(line, [0.018, 0.022, 0.022, 0.020, 0.016, 0.011, 0.004] if k < 4 else 0.007, greens[k], around=5, steps=1, wide=1.7 if k < 4 else 1.0, up=(0, 1, 0)), lambda p, n, c, z=z: mix(c, "#a5d680", 0.6 * (p.z - z) / high)))
            if k == 4:  # little leaves in pairs
                for t in np.linspace(0.25, 1, 5):
                    for s in (-1, 1):
                        things.append(place(ball((0, 0, 0), (0.035, 0.012, 0.018), greens[k], around=6, rings=4), (x + dx + 0.035 * math.sin(t * 6 + a) + s * 0.035, y, z + h * t), (0, -s * 0.5, 0)))
        made("Weed%d" % k, things, (x, y, z), body)
    for k, (x, y, z, size, c, fin, a) in enumerate(((0.52, -0.02, 1.36, 0.30, "#ee7a5c", "#d9503f", -1.7), (-0.02, 0.06, 1.24, 0.24, "#f3a06a", "#e2704a", 1.8), (0.22, -0.22, 1.08, 0.27, "#f7c44e", "#e79a35", -1.4),
                                                    (-0.42, -0.20, 1.02, 0.25, "#dfd460", "#b9a63d", 1.3), (-0.62, 0.10, 1.26, 0.15, "#b7cf5f", "#8aa840", -2.0), (-0.28, 0.12, 1.44, 0.16, "#f0b552", "#d98f3a", -1.0))):
        o = made("Fish%d" % k, little_fish(size * 1.2, c, fin), (0, 0, 0), body)
        o.location, o.rotation_euler = (x, y, z), (0, 0, a)
    for k, (x, y, z, r) in enumerate(((-0.55, -0.1, 1.30, 0.022), (0.66, 0.1, 1.18, 0.026), (0.10, -0.05, 1.42, 0.018))):
        made("Bubble%d" % k, [ball((x, y, z), r, "#eafaff", "glow", 7, 5)], (x, y, z), body)

    def panes(z_low, z_high, color, light):
        """Four walls, seen from both sides."""
        v = [(a * (x1 - 0.01), b * (y1 - 0.01), z) for z in (z_low, z_high) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        f = [[k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k] for k in range(4)]
        out = []
        for flip in (False, True):
            o = mesh_of("pane", v, [q[::-1] for q in f] if flip else f, look(color, "glass"))
            for p in o.data.polygons:
                p.use_smooth = False
            out.append(clear(dye(o, lambda p, n, c: mix(c, light, (p.z - z_low) / (z_high - z_low))), 0.9 if flip else 0.45))
        return out
    made("Glass", panes(z0 + 0.03, wl, "#3f9fd0", "#74cdea") + panes(wl, z1, "#c9eefa", "#e6f9ff"), (0, 0, z0), body)
    water = sheet("water", lambda u, v: ((2 * u - 1) * (x1 - 0.015), (2 * v - 1) * (y1 - 0.015), wl + 0.012 * math.sin(u * 9) * math.cos(v * 5)), 12, 6, look("#7fd6ee", "glass"), both=True)
    dye(water, lambda p, n, c: mix(c, "#f4fdff", 0.55 * max(0.0, math.sin(p.x * 8 + 5 * p.y)) ** 3))
    made("Surface", [clear(water, 0.8)], (0, 0, wl), body)
    stand((-1.15, -1.05, 0), PI - 0.75)
    stand((1.15, -1.05, 0), PI + 0.75)


# --- the rug, the lamp, the clock ---

def roundrug():
    big, small = 1.50, 1.24
    rnd = np.random.default_rng(9)

    def layer(radius, waves, deep, rings, low, wool, hem):
        """A fluffy round piece with a wavy edge: rings = (distance from the edge, height); wool, hem = its colours."""
        n = waves * 4

        def point(u, v):
            q, z = rings[int(round(v * (len(rings) - 1)))]
            a = 2 * PI * u
            r = radius - q - deep + deep * abs(math.sin(a * waves / 2)) ** 0.7 * max(0.0, 1 - q / 0.3)
            return r * math.cos(a), r * math.sin(a), low + z
        o = sheet("rug", point, n, len(rings) - 1, look(wool), closed=True)
        if sum(p.normal.z * p.area for p in o.data.polygons) < 0:
            o.data.flip_normals()

        def shade(p, m, c):
            bow = abs(math.sin(math.atan2(p.y, p.x) * waves / 2)) ** 0.7
            q = radius - math.hypot(p.x, p.y)
            return mix(mix(c, hem, 0.45 * (1 - bow) * max(0.0, 1 - q / 0.3) + 0.35 * max(0.0, 1 - q / 0.22)), hem, 0.6 * max(0.0, 1 - (p.z - low) / 0.03))
        return dye(o, shade), n
    edge, _n = layer(big, 32, 0.05, ((0.0, 0.0), (0.0, 0.045), (0.05, 0.075), (0.16, 0.078), (0.30, 0.066), (0.42, 0.05)), 0.0, "#b9dfe6", "#7db3cc")
    rim, n = layer(small, 28, 0.045, ((0.0, 0.0), (0.0, 0.040), (0.05, 0.062), (0.17, 0.066), (0.29, 0.060), (0.34, 0.060)), 0.052, "#fbf1dc", "#dcbd98")
    r = small - 0.34 - 0.045
    v = [(r * math.cos(2 * PI * k / n), r * math.sin(2 * PI * k / n), 0.112) for k in range(n)]
    parts = [edge, rim, dye(mesh_of("middle", [(0, 0, 0.112)] + v, [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)], look("#fbf1dc")))]
    spots = [(q * math.cos(b), q * math.sin(b)) for q, b in ((0.05, 0.4), (0.42, 0.9), (0.40, 2.6), (0.45, 4.1), (0.40, 5.5), (0.74, 0.1), (0.78, 1.3), (0.75, 2.1), (0.78, 3.1), (0.74, 3.8), (0.76, 4.8), (0.80, 5.7))]
    for x, y in spots:  # little curls of wool
        x, y = x + rnd.uniform(-0.06, 0.06), y + rnd.uniform(-0.06, 0.06)
        for k in range(3):
            w = (0.075, 0.095, 0.075)[k]
            parts.append(dye(ball((x + (k - 1) * 0.095, y + 0.03 * (k == 1), 0.106), (w, w * 0.8, 0.022), "#fdf5e4", around=8, rings=4), lambda p, m, c: mix(c, "#dfc29c", 0.75 * max(0.0, -m.y) ** 1.5 + 0.25 * max(0.0, 0.6 - m.z))))
    made("Body", parts)
    lie((-0.45, 0.0, 0.12), 0.35)
    sit((0.60, 0.35, 0.12), 0.0)
    sit((0.55, -0.60, 0.12), -0.4)


def jellylamp():
    base = [wooden(turned([(0.30, 0.0), (0.315, 0.02), (0.315, 0.08), (0.295, 0.10), (0.0, 0.105)], (0, 0, 0), LIGHT, around=22), "x")]
    base.append(wooden(rope([(0.03, 0, 0.09), (-0.03, 0, 0.45), (0.0, 0, 0.85), (0.035, 0, 1.15), (0.0, 0, 1.52)], [0.055, 0.050, 0.045, 0.042, 0.038], LIGHT, around=9, steps=4, up=(0, 1, 0)), "z"))
    body = made("Body", base)
    ribs, n = 8, 48
    rows = ((0.0, 0.63), (0.15, 0.628), (0.17, 0.645), (0.19, 0.625), (0.31, 0.585), (0.42, 0.51), (0.50, 0.41), (0.55, 0.30), (0.58, 0.19), (0.595, 0.10), (0.58, 0.035), (0.54, 0.025), (0.46, 0.08))
    low = 1.40

    def point(u, v):
        j = min(int(round(v * (len(rows) - 1))), len(rows) - 1)
        r, z = rows[j]
        a = 2 * PI * u
        bow = abs(math.sin(a * ribs / 2))
        t = min(1.0, max(0.0, (r - 0.22) / 0.3)) if j < 10 else 1.0
        return r * (0.93 + 0.07 * bow ** 0.6 * t + 0.07 * (1 - t)) * math.cos(a), r * (0.93 + 0.07 * bow ** 0.6 * t + 0.07 * (1 - t)) * math.sin(a), low + z + (0.055 * (1 - bow) * (j >= 9))
    bell = sheet("bell", point, n, len(rows) - 1, look("#f3b4dc", "glow"), closed=True)
    if sum(p.normal.dot(p.center - Vector((0, 0, low + 0.2))) for p in bell.data.polygons) < 0:
        bell.data.flip_normals()

    def glow(p, m, c):
        z = (p.z - low) / 0.63
        a = math.atan2(p.y, p.x)
        bow = abs(math.sin(a * ribs / 2))
        c = mix("#f6a9cb", "#cfa6e6", 0.35 - 0.35 * math.sin(a * 2 + 0.6))
        c = mix(c, "#a4e4f2", min(1.0, max(0.0, (z - 0.62) / 0.24)))  # blue on top and along the hem
        c = mix(c, "#fff3b8", 0.85 * math.exp(-((z - 0.44) / 0.17) ** 2) * bow ** 0.7)  # the light inside
        c = mix(c, "#8fd6ee", max(0.0, 1 - max(0.0, z - 0.09) / 0.26) * 0.95)
        c = mix(c, "#cfa0dd" if z < 0.75 else "#7cc4e2", 0.65 * max(0.0, 1 - bow * 5))
        if z > 0.985:
            c = mix(c, "#e9fdff" if math.hypot(p.x, p.y) > 0.13 else "#8fdcea", 0.9)
        return mix(c, "#e58cbc", 0.6) if m.z < -0.5 else c
    dye(bell, glow)
    spots = [bell]
    for a, z in ((-1.9, 0.47), (-1.2, 0.50), (-0.5, 0.46), (0.4, 0.5), (1.2, 0.46), (2.0, 0.5), (2.8, 0.47), (-2.6, 0.5)):  # shiny spots
        r = float(np.interp(z, [0.30, 0.41, 0.51], [0.55, 0.50, 0.42])) * 0.985
        spots.append(place(ball((0, 0, 0), (0.016, 0.030, 0.052), "#ffffff", "glow", 7, 5), (r * math.cos(a), r * math.sin(a), low + z), (0, -0.7, a)))
        a += 0.22
        spots.append(ball((r * 1.12 * math.cos(a), r * 1.12 * math.sin(a), low + z - 0.19), (0.016, 0.016, 0.016), "#fff0fa", "glow", 6, 4))
    bell = made("Bell", spots, (0, 0, low + 0.10), body)
    for k in range(8):
        a = 2 * PI * (k + 0.5) / 8
        r, long = 0.42 if k % 2 else 0.33, 0.56 if k % 2 else 0.44
        side = (-math.sin(a), math.cos(a))
        line = []
        for t in np.linspace(0, 1, 6):
            s = 0.035 * math.sin(t * 5.0 + k)
            q = r + 0.05 * t + 0.02 * math.sin(t * 4)
            line.append((q * math.cos(a) + s * side[0], q * math.sin(a) + s * side[1], low + 0.12 - long * t))
        o = rope(line, [0.040, 0.038, 0.034, 0.032, 0.034, 0.024], "#f2a3cc", "glow", around=7, steps=2, up=(-math.sin(a), math.cos(a), 0))
        dye(o, lambda p, m, c, long=long: mix(mix(c, "#ffd0e4", 0.5 * max(0.0, m.z * 0.5 - m.y * 0.5)), "#a9c6f0", max(0.0, min(1.0, (low + 0.05 - p.z) / long)) ** 1.6))
        made("Arm%d" % k, [o], (r * math.cos(a), r * math.sin(a), low + 0.10), bell)
    stand((-0.90, -0.75, 0), PI - 0.85)


def clock():
    w, d = 0.37, 0.24  # the case: half its width and depth
    parts = []
    foot = [(-0.47, 0.0), (-0.33, 0.0), (-0.29, 0.07), (-0.20, 0.075), (-0.12, 0.11), (0.12, 0.11), (0.20, 0.075), (0.29, 0.07), (0.33, 0.0), (0.47, 0.0), (0.47, 0.22), (-0.47, 0.22)]
    parts.append(wooden(slab(foot, -0.33, -0.27, WOOD, bevel=0.014, edge=LIGHT), "x"))
    for s in (-1, 1):
        o = slab([(0.31, 0.0), (0.31, 0.22), (-0.28, 0.22), (-0.28, 0.0), (-0.18, 0.0), (-0.12, 0.08), (0.12, 0.08), (0.18, 0.0)], -0.03, 0.03, WOOD, bevel=0.0)
        parts.append(wooden(place(o, (s * 0.44, 0, 0), (0, 0, PI / 2)), "y"))
    parts += [plank((0, 0, 0.235), (0.90, 0.62, 0.07), LIGHT, 0.02), plank((0, 0, 0.295), (0.82, 0.55, 0.06), WOOD, 0.015)]
    # the lower case with a window
    parts += [plank((s * (w - 0.03), 0, 0.80), (0.06, 2 * d, 0.98), WOOD, 0.006) for s in (-1, 1)]
    parts += [box((0, d - 0.02, 0.80), (2 * w - 0.13, 0.03, 0.98), "#4a2c20", bevel=0.0), plank((0, d, 0.80), (2 * w - 0.02, 0.03, 0.98), WOOD, 0.0)]
    top = [(0.225, 1.29), (0.225, 1.10), (0.17, 1.10), (0.155, 1.145), (0.08, 1.18), (0, 1.19), (-0.08, 1.18), (-0.155, 1.145), (-0.17, 1.10), (-0.225, 1.10), (-0.225, 1.29)]
    parts.append(wooden(slab(top[::-1], -d - 0.02, -d + 0.02, WOOD), "x"))
    parts += [plank((s * 0.28, -d, 0.80), (0.115, 0.04, 0.98), WOOD, 0.006) for s in (-1, 1)] + [plank((0, -d, 0.37), (0.48, 0.04, 0.10), WOOD, 0.006)]
    parts += [plank((s * 0.21, -d - 0.022, 0.76), (0.022, 0.02, 0.70), LIGHT, 0.006) for s in (-1, 1)] + [plank((0, -d - 0.022, 0.42), (0.44, 0.02, 0.022), LIGHT, 0.006)]
    parts += [plank((0, 0, 1.30), (0.88, 0.62, 0.05), LIGHT, 0.016), plank((0, 0, 1.345), (0.80, 0.55, 0.05), WOOD, 0.012)]
    # the upper case and the round roof
    line = lambda r, z: [(x, z + 0.26 * max(0.0, 1 - (x / 0.31) ** 2) ** 0.55) for x in np.linspace(r, -r, 23)]  # noqa: E731
    parts.append(wooden(slab([(-w, 1.36), (w, 1.36)] + line(w, 1.93), -d, d, WOOD), "z"))
    parts.append(plank((0, d - 0.01, 1.60), (0.70, 0.02, 0.44), DARK, 0.0))
    roof = line(0.47, 1.93)[::-1]
    parts.append(wooden(slab(roof + [(x, z + 0.075) for x, z in roof[::-1]], -0.33, 0.30, LIGHT, bevel=0.014), "x"))
    inner = [(x * 0.90, z - 0.045 * max(0.0, 1 - (x / 0.33) ** 2)) for x, z in line(0.40, 1.92)[::-1]]
    parts.append(wooden(slab(inner + [(x, z + 0.05) for x, z in inner[::-1]], -0.285, -0.22, WOOD), "x"))
    for s in (-1, 1):  # columns
        for z, high in ((0.33, 0.93), (1.375, 0.50)):
            r = 0.032
            parts.append(wooden(turned([(r * 1.6, 0.0), (r * 1.6, 0.05), (r, 0.07), (r, high - 0.07), (r * 1.6, high - 0.05), (r * 1.6, high)], (s * 0.35, -d - 0.035, z), LIGHT, around=8), "z"))
    parts += dial((0, -d, 1.65), 0.235, 0.025)
    body = made("Body", parts)
    hands((0, -d - 0.025, 1.65), 0.235, 10.15, 9, body)
    swing = [stick((0, -0.10, 1.13), (0, -0.10, 0.60), 0.013, "#dcae4c", "shine", 6), disc((0, -0.09, 0.57), 0.088, 0.035, "#e6b94f", "shine", 18, 0.012), disc((0, -0.118, 0.57), 0.058, 0.016, "#f8dc85", "shine", 16, 0.008)]
    made("Pendulum", swing, (0, -0.10, 1.13), body)
    pane = slab([(-0.215, 0.42), (0.215, 0.42), (0.215, 1.12), (0.0, 1.19), (-0.215, 1.12)], -d - 0.004, -d, "#b9d4e2", "glass")
    streaks = []
    for x, wide in ((-0.10, 0.07), (0.05, 0.035)):
        streaks.append(slab([(x - 0.10, 0.56), (x - 0.10 + wide, 0.56), (x + 0.10 + wide, 0.92), (x + 0.10, 0.92)], -d - 0.008, -d - 0.005, "#ffffff", "glass"))
    made("Glass", [clear(pane, 0.18)] + [clear(o, 0.55) for o in streaks], (0, -d, 0.8), body)
    gold, pale = "#c98a4e", "#e8b67a"  # a little penguin of wood over the face
    bird = [ball((0, 0, 0), (0.072, 0.045, 0.090), gold, around=11, rings=7), ball((0, -0.026, -0.008), (0.050, 0.030, 0.068), pale, around=9, rings=6), ball((0, 0.0, 0.105), (0.056, 0.045, 0.052), gold, around=10, rings=7), ball((0, -0.045, 0.097), (0.013, 0.026, 0.010), "#f0a040", around=6, rings=4)]
    for s in (-1, 1):
        bird += [ball((s * 0.021, -0.028, 0.106), (0.023, 0.020, 0.027), pale, around=7, rings=5), ball((s * 0.021, -0.047, 0.110), 0.0068, "#3d2c28", around=5, rings=4), place(ball((0, 0, 0), (0.014, 0.022, 0.058), gold, around=6, rings=5), (s * 0.077, -0.005, 0.0), (0, -s * 0.35, 0)),
                 ball((s * 0.032, -0.030, -0.088), (0.026, 0.034, 0.012), "#e0953f", around=6, rings=4)]
    for o in bird:
        soft(o, much=0.12)
        o.data.transform(Matrix.Scale(1.15, 4))
        place(o, (0, -d - 0.036, 2.012))
    made("Penguin", bird, (0, -d - 0.032, 1.91), body)
    stand((-0.90, -1.05, 0), PI - 0.70)


if __name__ == "__main__":
    build((bunkbed, boatbed, hammock, cushions, wardrobe, armchair, rockingchair, bookshelf, tv, fireplace, piano, aquarium, roundrug, jellylamp, clock))
