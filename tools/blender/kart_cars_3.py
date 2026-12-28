"""The karts of the four champions (docs/references/kart_champions.jpg): plow of ice, blocks of wood, log with bones, hover without wheels.
How they are made: kart_cars.py. tools/blender/build.sh "kart_cars_3.py [id ...]"
hover has two more nodes: Glow (lamps, the game gives it a paint that needs no light) and Glass (its windscreen)."""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import furniture_kit  # noqa: E402
import shapes  # noqa: E402
from kart_cars import *  # noqa: E402,F401,F403
from kart_cars import both, body_shade, one_surface, smooth, tree  # noqa: E402

FOUR = {}


def kart(make):
    FOUR[make.__name__] = make
    return make


# --- blocks with any eight corners, and flat marks on their faces ---

FACES = {"low": (3, 2, 1, 0), "top": (4, 5, 6, 7), "front": (0, 1, 5, 4), "left": (1, 2, 6, 5), "back": (2, 3, 7, 6), "right": (3, 0, 4, 7)}


def corners(at, size, turn=(0, 0, 0), top=(1.0, 1.0), shift=0.0):
    """The eight corners of a block; top = how much narrower and shorter its upper side is, shift = how far it is pushed back."""
    x, y, z = (s / 2 for s in size)
    v = [np.array((a * x * (top[0] if c > 0 else 1), b * y * (top[1] if c > 0 else 1) + (shift if c > 0 else 0), c * z)) for c in (-1, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    o = mesh_of("c", [tuple(p) for p in v], [FACES["low"]], look("#ffffff"))
    place(o, at, turn)
    v = [tuple(p.co) for p in o.data.vertices]
    bpy.data.objects.remove(o)
    return v


def block(v, color, edge=None, bevel=0.03, shade=None):
    o = furniture_kit.finish(mesh_of("block", v, shapes._outwards(v, [list(f) for f in FACES.values()]), look(color)), bevel, 1, edge)
    return dye(o, shade) if shade else o


def on_face(v, face, quads, color, out=0.006):
    """Flat marks on one face of a block: quads = lists of four (u, w), 0 .. 1 along the face, w goes up."""
    q = [np.array(v[k], float) for k in FACES[face]]
    n = np.cross(q[1] - q[0], q[3] - q[0])
    n /= np.linalg.norm(n)
    if np.dot(n, np.mean(q, axis=0) - np.mean(np.array(v), axis=0)) < 0:
        n = -n
    pts, faces = [], []
    for quad in quads:
        faces.append(tuple(range(len(pts), len(pts) + len(quad))))
        pts += [tuple((q[0] * (1 - a) + q[1] * a) * (1 - b) + (q[3] * (1 - a) + q[2] * a) * b + n * out) for a, b in quad]
    o = mesh_of("marks", pts, faces, look(color))
    for p in o.data.polygons:
        if np.dot(np.array(p.normal), n) < 0:
            p.flip()
    o.data.update()
    return o


def coat(r, w, a0, a1, color, light, seed, n=9, thick=0.035, drip=0.12, reach=1.0):
    """Snow or moss lying over a wheel from the angle a0 to a1 (0 = its top), hanging down on both sides in waves."""
    rnd = random.Random(seed)
    hang = [drip * rnd.uniform(0.25, 1.0) for _ in range(n + 1)]
    lump = [thick * rnd.uniform(0.7, 1.4) for _ in range(n + 1)]

    def at(u, v):
        k = round(u * n)
        end = math.sin(math.pi * u) ** 0.5
        a = a0 + (a1 - a0) * u
        row = round(v * 6)
        x = (-1.02, -1.09, -0.84, 0.0, 0.84, 1.09, 1.02)[row] * w * (1 if row in (0, 6) else 0.55 + 0.45 * end)
        q = r + lump[k] * end * (1.0, 0.4, 0.8, 1.15, 0.8, 0.4, 1.0)[row] - 0.008
        if row in (0, 6):
            q = r - 0.03 - hang[k if row else n - k] * end * reach
        elif row in (1, 5):
            q = r - 0.03 * end
        return (x, q * math.sin(a), q * math.cos(a))
    o = sheet("coat", at, n, 6, look(color))
    if sum(p.normal.y * p.center.y + p.normal.z * p.center.z for p in o.data.polygons) < 0:
        o.data.flip_normals()
    for p in o.data.polygons:
        p.use_smooth = True
    return dye(o, lambda p, n_, c: mix(c, light, 0.5 + 0.5 * math.sin(p.x * 23 + p.y * 17 + p.z * 13 + seed)))


def rows_on(points, wide, color, light, seed, thick=0.05, up=(0, 0, 1)):
    """A heap or a patch along a line, thick in the middle, ragged at its sides."""
    rnd = random.Random(seed)
    points = [np.array(p, float) for p in points]
    n = len(points) - 1
    up = np.array(up, float)
    side = np.cross(points[-1] - points[0], up)
    side /= np.linalg.norm(side)
    v = []
    for k, p in enumerate(points):
        s = math.sin(math.pi * (k + 0.35) / (n + 0.7)) ** 0.6
        for j in range(5):
            t = (j - 2) / 2
            q = p + side * t * wide / 2 * s * rnd.uniform(0.75, 1.15) + up * thick * (0.0 if abs(t) == 1 else 0.8 if t else 1.0) * s * rnd.uniform(0.7, 1.2) - up * 0.012 * (abs(t) == 1)
            v.append(tuple(q))
    f = [(5 * k + j, 5 * k + j + 1, 5 * k + j + 6, 5 * k + j + 5) for k in range(n) for j in range(4)]
    o = mesh_of("patch", v, f, look(color))
    if sum(np.dot(np.array(p.normal), up) for p in o.data.polygons) < 0:
        o.data.flip_normals()
    for p in o.data.polygons:
        p.use_smooth = True
    return dye(o, lambda p, n_, c: mix(c, light, 0.5 + 0.5 * math.sin(p.x * 31 + p.y * 27 + p.z * 19 + seed)))


# --- plow ---

ICE, ICE_LIGHT, ICE_DEEP, ICE_DARK = "#7ccbf0", "#d6f3ff", "#3f9fd6", "#256fa8"
SNOW, SNOW_BLUE = "#ffffff", "#d3e8f8"


def icy(p, n, c):
    """Ice: every corner has its own blue, the upper sides are light."""
    s = math.sin(p.x * 11 + p.y * 7.3 + p.z * 13)
    c = mix(c, ICE_DEEP, 0.60 * max(0.0, s) + 0.30 * smooth(0.6, 0.1, p.z))
    c = mix(c, ICE_LIGHT, 0.40 * max(0.0, -s) + 0.38 * max(0.0, n.z) ** 2)
    return mix(c, ICE_DARK, 0.45 * max(0.0, -n.z))


GLINTS = ([[(0.10, 0.30), (0.20, 0.30), (0.52, 0.92), (0.40, 0.92)], [(0.28, 0.30), (0.32, 0.30), (0.60, 0.84), (0.56, 0.84)]], [[(0.50, 0.12), (0.62, 0.12), (0.92, 0.72), (0.82, 0.76)]], [[(0.08, 0.55), (0.14, 0.50), (0.34, 0.88), (0.26, 0.90)], [(0.62, 0.10), (0.72, 0.10), (0.90, 0.44), (0.84, 0.48)]])


def ice(v, faces=(), bevel=0.035, seed=0):
    parts = [block(v, ICE, "#e2f7ff", bevel, icy)]
    for k, face in enumerate(faces):
        parts.append(on_face(v, face, GLINTS[(seed + k) % 3], "#c4ecfc" if (seed + k) % 2 else "#aee2f8"))
        dye(parts[-1])
    return parts


def ice_wheel(r, wide):
    w = wide / 2
    prof = [(-w * 0.8, r * 0.55, ICE_DARK), (-w, r * 0.78, ICE), (-w * 0.72, r * 0.97, ICE), (w * 0.72, r * 0.97, ICE), (w, r * 0.80, "#b5e4f8"), (w * 1.0, r * 0.58, ICE_DEEP), (w * 0.72, r * 0.50, ICE_DARK), (w * 0.40, r * 0.46, ICE_DEEP), (w * 0.40, r * 0.30, "#8fd0ee"), (w * 0.86, r * 0.24, "#b5e4f8"), (w * 0.92, r * 0.10, ICE_DEEP)]
    jag = [1.0, 0.965, 1.01, 0.985, 1.0, 0.96, 1.015, 0.98, 0.99, 1.01, 0.965, 1.0, 0.99]
    o = spun(prof, 13, sharp=24, wave=lambda k: jag[k])
    parts = [dye(o, lambda p, n, c: mix(mix(c, ICE_LIGHT, 0.65 * max(0.0, math.sin(5 * math.atan2(p.z, p.y) + p.x * 9))), ICE_DEEP, 0.30 * max(0.0, math.sin(3 * math.atan2(p.z, p.y) + 2))))]
    parts += [coat(r * 0.98, w, -1.25, 1.35, SNOW, SNOW_BLUE, 3, 10, 0.045, 0.13), coat(r * 0.98, w, 2.0, 3.3, SNOW, SNOW_BLUE, 8, 5, 0.035, 0.09), coat(r * 0.98, w, 3.9, 4.6, SNOW, SNOW_BLUE, 11, 4, 0.03, 0.06)]
    return parts


@kart
def plow():
    parts = ice(corners((0, 0.05, 0.22), (1.16, 2.2, 0.14)))
    # the sides: a low beam, steps up to the back of the seat, a big cube between the wheels
    for s in (-1, 1):
        out = "left" if s > 0 else "right"
        parts += ice(corners((s * 0.65, -0.28, 0.42), (0.19, 0.72, 0.27)), ("top",), seed=1)
        parts += ice(corners((s * 0.655, 0.29, 0.44), (0.20, 0.42, 0.31)), ("top",), seed=2)
        parts += ice(corners((s * 0.655, 0.60, 0.60), (0.20, 0.27, 0.56), top=(1.0, 0.72), shift=0.04), (out,), seed=s)
        parts += ice(corners((s * 0.62, 0.84, 0.68), (0.22, 0.25, 0.72)), (out,), seed=s + 1)
        parts += ice(corners((s * 0.83, 0.03, 0.34), (0.27, 0.66, 0.30)), (out, "top"), seed=1 + s)
        # behind: a pillar for the spoiler
        parts += ice(corners((s * 0.36, 1.10, 0.66), (0.24, 0.22, 0.66), turn=(-0.12, 0, 0)), ("back",), seed=s)
        parts += [dye(stick((s * 0.20, 1.05, 0.33), (s * 0.20, 1.40, 0.35), 0.085, "#b5e4f8", around=6), icy), dye(stick((s * 0.20, 1.39, 0.35), (s * 0.20, 1.41, 0.35), 0.055, ICE_DARK, around=6))]
    parts += ice(corners((0, 0.98, 0.46), (1.08, 0.24, 0.50)), ("back",), seed=0)
    parts += ice(corners((0, 0.80, 0.84), (0.78, 0.15, 0.42), turn=(-0.16, 0, 0)), ("front", "back"), seed=1)
    # the spoiler: five cubes, none like the other
    for x, w, h, d, y in ((-0.69, 0.33, 0.35, 0.40, 1.14), (-0.355, 0.33, 0.23, 0.30, 1.17), (0.0, 0.38, 0.25, 0.33, 1.15), (0.365, 0.34, 0.22, 0.30, 1.17), (0.70, 0.33, 0.35, 0.40, 1.14)):
        parts += ice(corners((x, y, 1.05), (w, d, h), turn=(-0.10, 0, 0.03 * math.sin(x * 9))), ("back", "top") + (("left" if x > 0 else "right",) if abs(x) > 0.6 else ()), seed=round(abs(x) * 7))
    parts += [rows_on([(x, 1.13, 1.215 + 0.04 * (abs(x) > 0.55)) for x in np.linspace(a, b, 5)], 0.24, SNOW, SNOW_BLUE, q, 0.055) for a, b, q in ((-0.80, -0.36, 2), (0.05, 0.42, 5))]
    # the bonnet: one great piece, cut slanting
    hood = [(-0.56, -1.16, 0.26), (0.56, -1.16, 0.26), (0.56, -0.50, 0.26), (-0.56, -0.50, 0.26), (-0.42, -1.05, 0.70), (0.42, -1.05, 0.70), (0.44, -0.55, 0.97), (-0.44, -0.55, 0.97)]
    parts += ice(hood, ("top", "left", "right"), 0.05, 0)
    parts.append(dye(on_face(hood, "top", [[(0.62, 0.08), (0.74, 0.08), (0.96, 0.60), (0.88, 0.66)], [(0.06, 0.10), (0.16, 0.08), (0.14, 0.26), (0.07, 0.32)], [(0.52, 0.10), (0.55, 0.10), (0.86, 0.88), (0.81, 0.90)]], "#d9f5ff", 0.008)))
    parts += ice(corners((0, -1.24, 0.36), (0.50, 0.36, 0.26)), ("top",), seed=2)
    parts += both(lambda s: dye(stick((s * 0.30, -1.10, 0.34), (s * 0.55, -1.38, 0.28), 0.06, "#b5e4f8", around=6), icy))
    # the blade: hollow to the front, a thick frame round it
    curve = [(-1.72, 0.045), (-1.57, 0.10), (-1.475, 0.22), (-1.445, 0.36), (-1.465, 0.50), (-1.53, 0.63), (-1.61, 0.71)]
    half = 0.94

    def blade(back):
        d = 0.07 if back else 0.0
        o = sheet("blade", lambda u, v: ((u * 2 - 1) * half, curve[round(v * 6)][0] + d, curve[round(v * 6)][1] - (0.0 if not back or v else 0.02)), 8, 6, look(ICE))
        if (sum(p.normal.y for p in o.data.polygons) > 0) != back:
            o.data.flip_normals()
        for p in o.data.polygons:
            p.use_smooth = True
        streak = lambda p: max(0.0, math.sin(p.x * 6.5 + p.z * 6 + 0.6)) ** 2  # noqa: E731
        return dye(o, lambda p, n, c: mix(mix("#66bfe8", "#a5dff7", smooth(0.1, 0.75, p.z)), ICE_LIGHT, 0.85 * streak(p)))
    parts += [blade(False), blade(True)]
    for a, b in ((0, None), (6, None)):
        y, z = curve[a]
        parts.append(dye(box((0, y + 0.035, z), (half * 2 + 0.04, 0.10, 0.055), "#e4f7ff", bevel=0.015, segments=1)))
    for s in (-1, 1):
        rim = curve + [(y + 0.12, z) for y, z in curve[::-1]]
        v = [(s * half + dx, y, z) for dx in (-0.045, 0.045) for y, z in rim]
        m = len(rim)
        f = [tuple(range(m)), tuple(range(m, 2 * m))] + [(k, (k + 1) % m, m + (k + 1) % m, m + k) for k in range(m)]
        plate = mesh_of("plate", v, f, look("#c4ebfa"))
        bpy.context.view_layer.objects.active = plate
        bpy.ops.object.select_all(action="DESELECT")
        plate.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.mesh.normals_make_consistent(inside=False)
        bpy.ops.object.mode_set(mode="OBJECT")
        parts.append(dye(plate, lambda p, n, c: mix(c, "#f2fcff" if abs(n.x) < 0.5 else ICE_DEEP, 0.8 if abs(n.x) < 0.5 else 0.35 * smooth(0.7, 0.1, p.z))))
    rnd = random.Random(5)
    heap = [ball((x, -1.56 + rnd.uniform(-0.03, 0.03), 0.08 + 0.05 * rnd.random()), (0.20, 0.15, 0.12 + 0.14 * math.exp(-((x - 0.12) / 0.42) ** 2) + 0.04 * rnd.random()), SNOW, around=10, rings=8) for x in np.linspace(-0.76, 0.76, 12)]
    heap += [ball((x, -1.70, 0.07), (rnd.uniform(0.11, 0.20), 0.11, rnd.uniform(0.06, 0.12)), SNOW, around=8, rings=6) for x in (-0.72, -0.50, -0.27, -0.04, 0.16, 0.38, 0.62)]
    parts.append(dye(melt(heap, 0.035, 4, 560), lambda p, n, c: mix(c, "#a9d0ee", 0.80 * smooth(0.75, -0.3, n.z) * (0.75 + 0.25 * math.sin(p.x * 17)))))
    steer((0, -0.42, 1.07), color="#8fd2f0", metal="#c4ebfa", body=parts)
    return finish(parts, wheels=ice_wheel(0.40, 0.33), front=(0.76, -0.84, 0.37), back=(0.80, 0.94, 0.40), exhaust=((0.20, 1.42, 0.35), (-0.20, 1.42, 0.35)), axles=ICE_DEEP)


# --- blocks ---

RED, YELLOW, BLUE, GREEN = "#e23b34", "#f8bd35", "#2f7fd0", "#3fa845"
BEECH, BEECH_LIGHT, BEECH_DARK = "#d69a55", "#f0c388", "#a86a30"


def painted(p, n, c):
    s = math.sin(p.x * 9 + p.y * 12 + p.z * 7)
    return mix(mix(c, "#ffffff", 0.13 * max(0.0, n.z) + 0.05 * s), "#3a1f4a", 0.16 * max(0.0, -n.z) + 0.07 * max(0.0, -s))


GRAIN = [[(0.08, 0.30), (0.62, 0.34), (0.62, 0.37), (0.08, 0.335)], [(0.40, 0.62), (0.93, 0.68), (0.93, 0.71), (0.40, 0.655)], [(0.10, 0.80), (0.36, 0.82), (0.36, 0.85), (0.10, 0.835)]]


def paler(color, much=0.20):
    return "#%02x%02x%02x" % tuple(round(255 * (c + (1 - c) * much)) for c in shapes.rgb(color))


def wood_block(v, color, faces=("top",), bevel=0.028):
    """A painted toy block: lighter soft edges, a few lines of the wood under the paint."""
    parts = [block(v, color, paler(color), bevel, painted)]
    for k, face in enumerate(faces):
        parts.append(dye(on_face(v, face, GRAIN if k % 2 == 0 else [[(1 - a, b) for a, b in q] for q in GRAIN[:2]], deeper(color, 0.13), 0.004)))
    return parts


def half_round(at, r, deep, color, flat="y"):
    """A half round block standing on its flat side; its round face looks along y (or x)."""
    line = [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, math.pi, 9)]
    o = slab(line, -deep / 2, deep / 2, color, bevel=0.022, edge=paler(color))
    return dye(place(o, at, (0, 0, math.pi / 2 if flat == "x" else 0)), painted)


def disc_wheel(r, wide):
    w = wide / 2
    prof = [(-w, r * 0.30, BEECH), (-w, r * 0.92, BEECH_LIGHT), (-w * 0.80, r, BEECH), (w * 0.80, r, BEECH_LIGHT), (w, r * 0.92, BEECH), (w, r * 0.60, "#dfa562"), (w, r * 0.24, BEECH_DARK), (w * 1.02, r * 0.23, BEECH_DARK), (w * 1.02, r * 0.19, BEECH), (w * 1.45, r * 0.19, BEECH_LIGHT), (w * 1.55, r * 0.14, "#e6b374")]
    o = dye(spun(prof, 22, sharp=35), lambda p, n, c: mix(c, BEECH_DARK if math.sin(p.y * 26 + p.z * 9) > 0 else BEECH_LIGHT, 0.22 * abs(math.sin(p.y * 26 + p.z * 9))))
    lines = []
    for q in (-0.72, -0.48, -0.30, 0.34, 0.52, 0.76):  # the grain crosses the disc aslant
        e = math.sqrt(0.86 ** 2 - q * q)
        a, b = (-e, e * 0.8) if abs(q) > 0.4 else (-e, -0.30) if q < 0 else (0.30, e)
        pts = [np.array((w + 0.004, r * (q + d + 0.0), r * t)) for t, d in ((a, -0.012), (b, -0.012), (b, 0.012), (a, 0.012))]
        turn = 0.55
        pts = [(p[0], p[1] * math.cos(turn) - p[2] * math.sin(turn), p[1] * math.sin(turn) + p[2] * math.cos(turn)) for p in pts]
        m = mesh_of("line", pts, [(0, 1, 2, 3)], look("#b57a3e"))
        if m.data.polygons[0].normal.x < 0:
            m.data.flip_normals()
        lines.append(dye(m))
    return [o] + lines


@kart
def blocks():
    beech = lambda p, n, c: mix(c, BEECH_DARK if math.sin(p.x * 21 + p.z * 17) > 0 else BEECH_LIGHT, 0.2)  # noqa: E731
    parts = [block(corners((0, 0, 0.235), (1.14, 2.34, 0.11)), BEECH, BEECH_LIGHT, 0.02, beech)]
    # in front: three across, higher ones behind them, the slide of two wedges in the middle
    for x, w, c in ((-0.52, 0.42, RED), (0.0, 0.60, BLUE), (0.52, 0.42, YELLOW)):
        parts += wood_block(corners((x, -1.36, 0.33), (w - 0.01, 0.34, 0.27)), c, ("top", "front"))
    parts += wood_block(corners((0, -1.00, 0.43), (0.42, 0.36, 0.30)), GREEN, ("front",))
    parts += wood_block([(-0.21, -1.18, 0.585), (0.21, -1.18, 0.585), (0.21, -0.72, 0.585), (-0.21, -0.72, 0.585), (-0.21, -1.15, 0.61), (0.21, -1.15, 0.61), (0.21, -0.76, 0.86), (-0.21, -0.76, 0.86)], YELLOW, ("top",))
    parts += wood_block(corners((0, -0.70, 0.43), (0.42, 0.22, 0.30)), BLUE, ())
    parts += wood_block([(-0.21, -0.755, 0.59), (0.21, -0.755, 0.59), (0.21, -0.53, 0.59), (-0.21, -0.53, 0.59), (-0.21, -0.75, 0.875), (0.21, -0.75, 0.875), (0.21, -0.54, 1.02), (-0.21, -0.54, 1.02)], RED, ("top",))
    parts += wood_block(corners((0.385, -0.94, 0.44), (0.27, 0.30, 0.32)), BLUE, ("front", "top"))
    parts += wood_block(corners((-0.385, -0.94, 0.44), (0.27, 0.30, 0.32)), GREEN, ("front", "top"))
    parts += [half_round((0.385, -0.94, 0.605), 0.13, 0.22, YELLOW), half_round((-0.385, -0.94, 0.605), 0.13, 0.22, RED)]
    # the sides, not the same left and right
    for s in (-1, 1):
        out = "left" if s > 0 else "right"
        one, two, three = (RED, GREEN, YELLOW) if s > 0 else (BLUE, YELLOW, RED)
        parts += wood_block(corners((s * 0.72, -0.19, 0.38), (0.30, 0.36, 0.33)), one, (out, "top"))
        parts += wood_block(corners((s * 0.72, 0.18, 0.38), (0.30, 0.36, 0.33)), two, (out, "top"))
        parts += wood_block(corners((s * 0.635, 0.66, 0.42), (0.17, 0.56, 0.28)), three, ("top",))
        parts.append(half_round((s * 0.72, 0.18, 0.548), 0.12, 0.20, one, "x"))
        parts += wood_block(corners((s * 0.635, 0.70, 0.66), (0.17, 0.34, 0.20)), one, (out,))
    # behind: big blocks, an arch, the spoiler on its post
    for x, c in ((-0.36, GREEN), (0.36, BLUE)):
        parts += wood_block(corners((x, 1.09, 0.44), (0.70, 0.30, 0.34)), c, ("back", "top"))
    parts += wood_block(corners((0, 1.09, 0.73), (0.62, 0.28, 0.23)), RED, ("back",))
    parts += [half_round((s * 0.50, 1.09, 0.615), 0.17, 0.24, YELLOW) for s in (-1, 1)]
    parts += wood_block(corners((0, 1.10, 0.935), (0.20, 0.20, 0.19)), YELLOW, ("back",))
    for x, w, c in ((-0.36, 0.36, GREEN), (0.0, 0.36, YELLOW), (0.36, 0.36, BLUE)):
        parts += wood_block(corners((x, 1.14, 1.11), (w - 0.008, 0.28, 0.17)), c, ("back", "top"))
    parts += [p for s in (-1, 1) for p in wood_block(corners((s * 0.65, 1.14, 1.13), (0.22, 0.38, 0.31)), RED, ("back", "left" if s > 0 else "right"))]
    parts += both(lambda s: [dye(stick((s * 0.36, 1.15, 0.38), (s * 0.36, 1.38, 0.38), 0.095, BEECH, around=10), beech), dye(stick((s * 0.36, 1.375, 0.38), (s * 0.36, 1.387, 0.38), 0.062, "#5a3417", around=10))])
    parts.append(dye(place(box((0, 0, 0), (0.70, 0.10, 0.42), BEECH, bevel=0.03, segments=1, edge=BEECH_LIGHT), (0, 0.80, 0.80), (-0.15, 0, 0)), beech))
    steer((0, -0.40, 1.12), color="#b97f42", metal=BEECH, body=parts)
    return finish(parts, "soft", wheels=disc_wheel(0.40, 0.25), front=(0.80, -0.86, 0.37), back=(0.84, 0.88, 0.40), exhaust=((0.36, 1.39, 0.38), (-0.36, 1.39, 0.38)), axles=BEECH_DARK)


# --- log ---

BARK = ("#8a5a34", "#6f4325", "#a2714a", "#5a341c")
CUT, CUT_RING, CUT_DARK = "#e6bd82", "#d2a469", "#a87443"
MOSS, MOSS_LIGHT, MOSS_DARK = "#6aa336", "#9ccb4e", "#477f2b"
STONE, STONE_LIGHT, STONE_DARK = "#868d86", "#a9aea3", "#5b6361"
BONE, CORD = "#f3e3bd", "#8c5f3b"


def log(a, b, r, around=10, bands=3, rows=3, seed=0, rough=0.10, torn=0.02):
    """A piece of a tree: plates of bark along it, rings on both ends."""
    rnd = random.Random(seed)
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    s = np.cross(d, (0, 0, 1.0) if abs(d[2]) < 0.95 else (1.0, 0, 0))
    s /= np.linalg.norm(s)
    u = np.cross(s, d)
    plate = [rnd.randrange(4) for _ in range(around)]
    size = [1 - rough * (0.2 if k % 2 else 0.9) * rnd.uniform(0.6, 1.3) for k in range(around)]
    v, f, slots, colors = [], [], [], [*BARK, CUT, CUT_RING, CUT_DARK]
    ray = lambda k: math.cos(TAU * k / around) * s + math.sin(TAU * k / around) * u  # noqa: E731
    for j in range(rows + 1):
        for k in range(around):
            v.append(tuple(a + (b - a) * j / rows + ray(k + (0.12 * math.sin(j * 2.1 + seed))) * r * size[k] * rnd.uniform(0.97, 1.03) + d * ((-1 if j == 0 else 1) * torn * rnd.uniform(0, 1.3) if j in (0, rows) else 0)))
    for j in range(rows):
        for k in range(around):
            f.append([j * around + k, j * around + (k + 1) % around, (j + 1) * around + (k + 1) % around, (j + 1) * around + k])
            slots.append((plate[k] + (rnd.random() < 0.25)) % 4)
    for end, base, way in ((a, 0, -1), (b, rows * around, 1)):
        before = [base + k for k in range(around)]
        for q in range(bands):
            t = 0.86 * (1 - q / bands) if q else 0.88
            now = list(range(len(v), len(v) + around))
            v += [tuple(end + ray(k) * r * t * (size[k] if q == 0 else 0.93 + 0.07 * size[k]) + d * way * (0.012 if q else 0.0)) for k in range(around)]
            for k in range(around):
                f.append([before[k], before[(k + 1) % around], now[(k + 1) % around], now[k]])
                slots.append(3 if q == 0 else (4, 5)[q % 2 == 0])
            before = now
        f.append(before)
        slots.append(4 if bands % 2 else 5)
    for q in f:  # all sides to the outside: away from the axis, or out of the ends
        p = [np.array(v[k]) for k in q]
        n = np.cross(p[1] - p[0], p[2] - p[0])
        m = np.mean(p, axis=0) - a
        t = np.dot(m, d)
        length = np.linalg.norm(b - a)
        way = d * np.sign(t - length / 2) if min(abs(t), abs(length - t)) < 0.08 and abs(np.dot(n, d)) > 0.6 * np.linalg.norm(n) else m - d * t
        if np.dot(n, way) < 0:
            q.reverse()
    o = mesh_of("log", v, f, look(BARK[0]))
    o.data.materials.clear()
    for c in colors:
        o.data.materials.append(look(c))
    for p, k in zip(o.data.polygons, slots):
        p.material_index = k
    o.data.use_auto_smooth, o.data.auto_smooth_angle = True, math.radians(8)
    return dye(o, lambda p, n, c: mix(mix(c, "#c08a56", 0.30 * max(0.0, n.z) + 0.10 * math.sin(p.x * 21 + p.y * 9 + p.z * 17)), "#3a2030", 0.30 * max(0.0, -n.z)))


def bone(a, b, r, knob=1.55):
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    side = np.cross(d, (0, 1.0, 0))
    side /= np.linalg.norm(side)
    parts = [stick(a, b, r, BONE, around=7)]
    for end, way in ((a, -1), (b, 1)):
        parts += [ball(end + side * k * r * 1.12 + d * way * r * 0.5, r * knob, BONE, around=7, rings=5) for k in (-1, 1)]
    return [dye(o, lambda p, n, c: mix(mix(c, "#fffaf0", 0.45 * max(0.0, n.z)), "#b9925f", 0.6 * smooth(0.2, -0.9, n.z))) for o in parts]


def tie(at, way, r, turns=2, thick=0.022, lean=0.0):
    """A cord wound round something that runs along way."""
    way = np.array(way, float) / np.linalg.norm(way)
    s = np.cross(way, (0, 0, 1.0) if abs(way[2]) < 0.9 else (1.0, 0, 0))
    s /= np.linalg.norm(s)
    u = np.cross(way, s)
    parts = []
    for k in range(turns):
        m = np.array(at, float) + way * (k - (turns - 1) / 2) * thick * 1.9
        parts.append(rope([tuple(m + (s * math.cos(TAU * i / 8) + u * math.sin(TAU * i / 8)) * r + way * lean * r * math.cos(TAU * i / 8) * (1 if k % 2 else -1)) for i in range(8)], thick, CORD, around=3, steps=1, closed=True, up=tuple(way)))
    return parts


def stone_wheel(r, wide):
    w = wide / 2
    jag = [1.0, 0.955, 0.99, 1.01, 0.96, 0.985, 1.01, 0.965, 1.0, 0.975, 1.015, 0.96, 0.99]
    prof = [(-w * 0.9, r * 0.50, STONE_DARK), (-w, r * 0.84, STONE), (-w * 0.78, r * 0.98, STONE_LIGHT), (w * 0.78, r * 0.98, STONE), (w, r * 0.84, STONE_LIGHT), (w * 1.02, r * 0.56, STONE_DARK), (w * 0.80, r * 0.50, STONE_DARK), (w * 0.35, r * 0.48, "#43302a")]
    o = dye(spun(prof, 13, sharp=20, wave=lambda k: jag[k]), lambda p, n, c: mix(c, STONE_LIGHT if math.sin(p.x * 19 + 4 * math.atan2(p.z, p.y)) > 0 else STONE_DARK, 0.35 * abs(math.sin(p.x * 19 + 4 * math.atan2(p.z, p.y)))))
    parts = [o] + [dye(p) for p in spokes(4, r * 0.10, r * 0.52, w * 0.60, r * 0.15, "#94592f", 0.05)]
    parts.append(log((w * 0.3, 0, 0), (w * 1.28, 0, 0), r * 0.20, 8, 2, 1, 4, 0.05))
    # cracks in the stone
    for a, k in ((2.3, 1), (3.9, -1), (0.4, 1)):
        pts = [(w * 1.025 + 0.004, r * q * math.sin(a + k * t), r * q * math.cos(a + k * t)) for q, t in ((0.58, 0.0), (0.70, 0.07), (0.80, 0.02), (0.80, -0.03), (0.70, 0.03), (0.58, -0.02))]
        m = mesh_of("crack", pts, [(0, 1, 4, 5), (1, 2, 3, 4)], look("#4c5453"))
        if m.data.polygons[0].normal.x < 0:
            m.data.flip_normals()
        parts.append(dye(m))
    parts += [coat(r * 0.985, w, -1.05, 1.15, MOSS, MOSS_LIGHT, 5, 9, 0.035, 0.12), coat(r * 0.985, w, 2.2, 3.2, MOSS_DARK, MOSS, 9, 4, 0.03, 0.09)]
    return parts


@kart
def log_():
    parts = [log((x, -0.95, 0.24), (x, 0.96, 0.24), 0.13, 6, 1, 1, 20 + k) for k, x in enumerate((-0.42, -0.14, 0.14, 0.42))]
    # the bonnet: a thick trunk with a wide crack, the cut end looks to the front
    trunk = log((0, -1.42, 0.56), (0, -0.52, 0.60), 0.45, 20, 6, 2, 2, 0.13, 0.055)
    on = tree(trunk)
    parts.append(trunk)
    parts += [stripe(on, [(x, y, 2) for x, y in zip(np.linspace(x0, x1, 5), np.linspace(-1.40, y1, 5))], w, (0, 0, -1), "#3f2415", (1, 0, 0), 0.006) for x0, x1, y1, w in ((0.13, 0.17, -0.56, 0.030), (-0.17, -0.12, -0.8, 0.022))]
    parts += [rows_on([(x + 0.02 * math.sin(k * 2.0), y0 + 0.075 * k, on.ray_cast(Vector((x, y0 + 0.075 * k, 3)), Vector((0, 0, -1)))[0].z - 0.004) for k in range(5)], w, MOSS, MOSS_LIGHT, q, 0.05, (x * 1.6, 0, 1)) for x, y0, w, q in ((-0.10, -0.86, 0.26, 1), (0.27, -1.28, 0.16, 6), (-0.31, -1.30, 0.13, 3))]
    # the twig
    x, y, z = 0.31, -1.06, 0.86
    twig = [stick((x, y, z), (x + 0.12, y - 0.02, z + 0.17), 0.022, BARK[1], around=5, end=0.014), stick((x + 0.12, y - 0.02, z + 0.17), (x + 0.10, y, z + 0.27), 0.012, BARK[1], around=4), stick((x + 0.10, y - 0.02, z + 0.14), (x + 0.24, y - 0.03, z + 0.19), 0.012, BARK[1], around=4)]
    for at, way, size in (((x + 0.10, y, z + 0.26), (-0.25, 0, 1), 0.17), ((x + 0.13, y - 0.02, z + 0.20), (0.7, 0.1, 0.75), 0.15), ((x + 0.22, y - 0.03, z + 0.185), (1, -0.1, 0.05), 0.18)):
        d = np.array(way, float) / np.linalg.norm(way)
        s = np.cross(d, (0, 1.0, 0.25))
        s /= np.linalg.norm(s)
        n = np.cross(s, d)
        q = [np.array(at) + d * size * t + s * size * w + n * size * h for t, w, h in ((0, 0, 0), (0.35, 0.27, 0.06), (0.75, 0.19, 0.05), (1.05, 0, 0), (0.75, -0.19, 0.05), (0.35, -0.27, 0.06), (0.5, 0, -0.04))]
        v = [tuple(p) for p in q] + [tuple(p - n * 0.006) for p in q]
        f = [(6, k, (k + 1) % 6) for k in range(6)] + [(13, 7 + (k + 1) % 6, 7 + k) for k in range(6)]
        twig.append(dye(mesh_of("leaf", v, f, look("#6cc234")), lambda p, n_, c, at=at: mix(c, "#b9ea6a", 0.6 * smooth(0.02, 0.2, np.linalg.norm(np.array(p) - np.array(at))))))
    made("SwayTwig", twig, pivot=(x, y, z))
    for s in (-1, 1):
        # two trunks on each side with moss, one more at the seat
        parts += [log((s * 0.66, -0.52, 0.29), (s * 0.68, 1.16, 0.29), 0.125, 8, 2, 2, 5 + s), log((s * 0.655, -0.46, 0.49), (s * 0.67, 1.12, 0.51), 0.115, 8, 2, 2, 9 + s)]
        parts.append(rows_on([(s * (0.66 + 0.03 * math.sin(k * 1.7)), 0.02 + 0.10 * k, 0.60) for k in range(6)], 0.25, MOSS, MOSS_LIGHT, 4 + s, 0.05))
        parts.append(rows_on([(s * 0.785, -0.25 + 0.09 * k, 0.33 + 0.02 * math.sin(k * 2)) for k in range(5)], 0.12, MOSS_DARK, MOSS, 7 + s, 0.03, (s, 0, 0.3)))
        # the posts that carry the log behind
        parts.append(log((s * 0.52, 0.86, 0.46), (s * 0.60, 1.16, 1.10), 0.075, 7, 1, 2, 14 + s))
        parts += [log((s * 0.24, 1.0, 0.32), (s * 0.24, 1.40, 0.34), 0.095, 8, 1, 1, 30 + s), dye(stick((s * 0.24, 1.40, 0.34), (s * 0.24, 1.418, 0.34), 0.062, "#2c1a12", around=8))]
    parts += [log((-0.70, 1.02, 0.45 + 0.17 * k), (0.70, 1.02, 0.45 + 0.17 * k), 0.095, 8, 2, 1, 40 + k) for k in range(2)]
    parts.append(log((-0.92, 1.17, 1.10), (0.92, 1.17, 1.10), 0.115, 10, 3, 3, 17))
    parts += [rows_on([(x, 1.17, 1.20) for x in np.linspace(a, b, 4)], 0.17, MOSS, MOSS_LIGHT, q, 0.04) for a, b, q in ((-0.12, 0.26, 2), (0.70, 0.88, 5))]
    parts += tie((0.60, 1.17, 1.10), (1, 0, 0), 0.128, 2, 0.02, 0.5)
    # the bone behind lies across the log, a small one sticks out beside the seat
    parts += bone((-0.70, 1.31, 0.93), (-0.50, 1.31, 1.36), 0.066)
    parts += tie((-0.60, 1.21, 1.12), (0.9, 0, 0.42), 0.165, 2, 0.022, 0.55)
    parts += bone((0.32, 1.17, 0.52), (-0.32, 1.17, 0.58), 0.050)
    parts += tie((0, 1.12, 0.55), (1, 0, -0.1), 0.115, 2, 0.02)
    # the seat: a board
    parts.append(dye(place(box((0, 0, 0), (0.72, 0.10, 0.50), "#a5693a", bevel=0.045, segments=1, edge="#c98c57"), (0, 0.80, 0.80), (-0.16, 0, 0)), lambda p, n, c: mix(c, "#7c4a26", 0.35 * abs(math.sin(p.x * 17)))))
    # the bumper
    parts += bone((-0.50, -1.57, 0.36), (0.50, -1.57, 0.40), 0.080)
    parts += both(lambda s: tie((s * 0.24, -1.57, 0.38 + s * 0.01), (1, 0, 0.04), 0.093, 2, 0.022) + [stick((s * 0.24, -1.36, 0.36), (s * 0.24, -1.53, 0.38), 0.035, BARK[1], around=5)])
    steer((0, -0.42, 1.10), color="#8a552d", metal=BARK[1], body=parts)
    return finish(parts, "soft", wheels=stone_wheel(0.40, 0.29), front=(0.76, -0.88, 0.37), back=(0.86, 0.94, 0.40), exhaust=((0.24, 1.42, 0.34), (-0.24, 1.42, 0.34)), axles="#7a4c2a", springy=1.2)


FOUR["log"] = FOUR.pop("log_")

# --- hover ---

PURPLE, PURPLE_LIGHT, PURPLE_DEEP, CYAN, CYAN_LIGHT = "#8447c2", "#c79af0", "#43217f", "#3fe3f7", "#d4fcff"


@kart
def hover():
    keys = [(-1.56, 0.08, 0.52, 0.60), (-1.50, 0.33, 0.41, 0.72), (-1.32, 0.54, 0.34, 0.82), (-0.95, 0.68, 0.29, 0.93), (-0.45, 0.73, 0.27, 0.97), (0.1, 0.73, 0.27, 0.96), (0.6, 0.68, 0.28, 0.98), (1.0, 0.52, 0.33, 0.98), (1.28, 0.30, 0.42, 0.93), (1.38, 0.10, 0.55, 0.82)]
    inside = "#3a3350"
    o = hull(keys, PURPLE, around=24, full=2.3)
    on = tree(o)

    def skin(p, n, c):  # painted gloss: a light band on the shoulders, deep below
        c = mix(c, PURPLE_LIGHT, 0.65 * smooth(0.45, 0.85, n.z) + 0.25 * max(0.0, 1 - abs(p.z - 0.70) / 0.07) * abs(n.x))
        return mix(c, PURPLE_DEEP, 0.85 * smooth(0.56, 0.34, p.z))
    cut(o, 0.36, inside)
    dark_in = np.array(shapes.linear(inside))
    parts = [dye(o, lambda p, n, c: mix(c, "#15131c", 0.6 * (1 - smooth(0.36, 0.95, p.z))) if np.abs(np.array(c) - dark_in).max() < 1e-4 else skin(p, n, c)), lip(on, 0.040, "#b07af0")]
    glow, glass = [], []
    gloss = lambda p, n, c: mix(mix(c, PURPLE_LIGHT, 0.55 * max(0.0, n.z)), PURPLE_DEEP, 0.6 * max(0.0, -n.z))  # noqa: E731
    # the grille and the lamps
    mouth = [(0.33 * math.copysign(abs(math.cos(a)) ** 0.8, math.cos(a)), 0.085 * math.sin(a)) for a in np.arange(16) * TAU / 16]
    parts += [decal(on, [(x * 1.12, z * 1.35) for x, z in mouth], (0, -3, 0.495), (0, 1, 0), "#c69af5", out=0.012), decal(on, mouth, (0, -3, 0.495), (0, 1, 0), "#251a45", out=0.022)]
    for z, half in ((0.535, 0.20), (0.495, 0.265), (0.455, 0.20)):
        glow.append(stripe(on, [(x, -3, z) for x in np.linspace(-half, half, 7)], 0.017, (0, 1, 0), CYAN, (0, 0, 1), 0.032))
    for s in (-1, 1):
        oval = [(0.150 * math.cos(a), 0.095 * math.sin(a)) for a in np.arange(14) * TAU / 14]
        oval = [(x * math.cos(0.35 * s) - z * math.sin(0.35 * s), x * math.sin(0.35 * s) + z * math.cos(0.35 * s)) for x, z in oval]
        at, way = (s * 0.80, -2.8, 0.70), (-s * 0.27, 1, 0)
        parts.append(decal(on, [(x * 1.20, z * 1.24) for x, z in oval], at, way, "#dcc0ff", out=0.012))
        lamp = decal(on, oval, at, way, CYAN, out=0.024)
        middle = np.mean([np.array(v.co) for v in lamp.data.vertices], axis=0)
        glow.append(dye(lamp, lambda p, n, c, middle=middle: mix("#19b8e6", CYAN_LIGHT, smooth(0.16, 0.03, np.linalg.norm(np.array(p) - middle)))))
        glow.append(decal(on, round_line(0.036, 9), (at[0] + 0.02, at[1], at[2] + 0.015), way, "#ffffff", out=0.034, rings=1))
        # a line of light along the side
        glow.append(stripe(on, [(s * 3, y, 0.56) for y in np.linspace(-0.92, 0.0, 9)], 0.038, (-s, 0, 0), CYAN, (0, 0, 1), 0.014))
        parts.append(stripe(on, [(s * 3, y, 0.50) for y in np.linspace(-1.1, 0.9, 13)], 0.014, (-s, 0, 0), PURPLE_DEEP, (0, 0, 1), 0.009))
        # the wing with its bright tip
        v = [(s * x, y, z) for x, y, z in ((0.58, -0.02, 0.50), (1.00, 0.50, 0.545), (1.00, 0.88, 0.545), (0.52, 0.94, 0.50), (0.58, 0.02, 0.60), (1.00, 0.52, 0.590), (1.00, 0.86, 0.590), (0.52, 0.90, 0.60))]
        parts.append(block(v, PURPLE, "#b885f2", 0.018, gloss))
        glow.append(on_face(v, "top", [[(0.45, 0.38), (0.86, 0.38), (0.86, 0.74), (0.45, 0.66)]], CYAN, 0.006))
        parts.append(on_face(v, "top", [[(0.42, 0.34), (0.89, 0.34), (0.89, 0.78), (0.42, 0.70)]], "#dcc0ff", 0.003))
        tip = rope([(s * 1.035, 0.42, 0.568), (s * 1.045, 0.50, 0.568), (s * 1.045, 0.86, 0.568), (s * 1.035, 0.95, 0.568)], [0.018, 0.048, 0.048, 0.022], CYAN, around=7, steps=1)
        glow.append(dye(tip, lambda p, n, c: mix(CYAN, "#1fb4de" if n.z < 0 else CYAN_LIGHT, 0.7 * abs(n.z))))
        # the tail fin leans to the outside and backwards
        v = [(s * x, y, z) for x, y, z in ((0.33, 0.78, 0.90), (0.42, 0.78, 0.90), (0.42, 1.18, 0.88), (0.33, 1.18, 0.88), (0.555, 1.16, 1.33), (0.605, 1.16, 1.33), (0.605, 1.37, 1.35), (0.555, 1.37, 1.35))]
        parts.append(block(v, PURPLE, "#c295f7", 0.016, gloss))
        for face in ("left", "right", "back"):
            wide = (0.45, 0.80) if (face == "left") else (0.20, 0.55)
            glow.append(on_face(v, face, [[(wide[0], 0.34), (wide[1], 0.34), (wide[1], 0.86), (wide[0], 0.86)]] if face != "back" else [[(0.25, 0.25), (0.75, 0.25), (0.75, 0.88), (0.25, 0.88)]], CYAN, 0.006))
        # the jet beside the tail
        x, y, z = s * 0.56, 0.86, 0.75
        jet = turned([(0.075, 0.0), (0.135, 0.03), (0.155, 0.10), (0.125, 0.12), (0.125, 0.20), (0.185, 0.22), (0.20, 0.30), (0.195, 0.46), (0.175, 0.52)], (0, 0, 0), PURPLE, around=14)
        parts.append(dye(place(jet, (x, y, z), (-math.pi / 2, 0, 0)), gloss))
        nozzle = turned([(0.165, 0.50), (0.178, 0.53), (0.165, 0.65), (0.135, 0.65), (0.12, 0.56)], (0, 0, 0), "#5a5f74", around=14)
        parts.append(dye(place(nozzle, (x, y, z), (-math.pi / 2, 0, 0)), lambda p, n, c, x=x, z=z: mix(c, "#c3cbe0", 0.5 + 0.5 * math.sin(math.atan2(p.z - z, p.x - x) * 7) if n.y < 0.5 else 0.3)))
        ribs = [place(box((0, 0.129, 0.16), (0.022, 0.02, 0.075), CYAN, bevel=0.0), (0, 0, 0), (0, 0, TAU * k / 9)) for k in range(9)]
        glow += [place(r, (x, y, z), (-math.pi / 2, 0, 0)) for r in ribs]
        fire = place(turned([(0.128, 0.0), (0.075, 0.006), (0.02, 0.009)], (0, 0, 0.60), CYAN, around=12), (x, y, z), (-math.pi / 2, 0, 0))
        glow.append(dye(fire, lambda p, n, c, x=x, z=z: mix("#ffffff", "#2fd0ee", smooth(0.02, 0.125, math.hypot(p.x - x, p.z - z)))))
        glow.append(place(box((0, 0, 0), (0.012, 0.17, 0.045), CYAN, bevel=0.0), (x + s * 0.196, y + 0.37, z + 0.02)))
    parts.append(stripe(on, [(x, 0.93 + 0.10 * (1 - (x / 0.36) ** 2), 3) for x in np.linspace(-0.36, 0.36, 9)], 0.02, (0, 0, -1), PURPLE_DEEP, (0, 1, 0), 0.007))
    # behind: a lamp across the tail; below: the plate it floats on
    glow.append(stripe(on, [(x, 3, 0.70) for x in np.linspace(-0.25, 0.25, 7)], 0.05, (0, -1, 0), CYAN, (0, 0, 1), 0.014))
    parts.append(stripe(on, [(x, 3, 0.70) for x in np.linspace(-0.27, 0.27, 7)], 0.09, (0, -1, 0), "#251a45", (0, 0, 1), 0.008))
    for y, size in ((-0.70, 0.27), (0.62, 0.30)):
        glow.append(decal(on, round_line(size, 14), (0, y, -2), (0, 0, 1), CYAN_LIGHT, up=(0, 1, 0), out=0.012))
        parts.append(decal(on, round_line(size * 1.2, 14), (0, y, -2), (0, 0, 1), "#251a45", up=(0, 1, 0), out=0.006))
    # the windscreen
    cx, cy, cz, rx, ry, rz = 0.0, -0.56, 0.90, 0.42, 0.62, 0.36
    dome = lambda u, v: (cx + rx * math.cos(math.pi * u) * math.cos(v * math.pi / 2) ** 0.8, cy - ry * math.sin(math.pi * u) * math.cos(v * math.pi / 2) ** 0.8, cz + rz * math.sin(v * math.pi / 2))  # noqa: E731
    pane = sheet("glass", dome, 12, 5, look("#ffffff"))
    if sum(p.normal.z for p in pane.data.polygons) < 0:
        pane.data.flip_normals()
    for p in pane.data.polygons:
        p.use_smooth = True
    glass.append(dye(pane, lambda p, n, c: mix("#a9dcf5", "#ffffff", 0.9 * max(0.0, math.sin(p.x * 8.5 + p.z * 5 + 0.4)) ** 3)))
    parts.append(rope([(rx * math.cos(a), cy + 0.005, cz + rz * math.sin(a)) for a in np.linspace(0.0, math.pi, 11)], 0.017, "#9fe6f7", around=5, steps=1, up=(0, 1, 0)))
    parts.append(rope([tuple(np.array(dome(u, 0.10)) + np.array((0, -0.004, 0.0))) for u in np.linspace(0, 1, 13)], 0.018, "#6b36b5", around=4, steps=1))
    parts += backrest(0.76, 1.00, "#4a4663", 0.58, 0.32)
    for o in glow + glass:
        dye(o)
    made("Glow", glow)
    made("Glass", glass)
    steer((0, -0.42, 1.12), color="#4a4663", metal="#7d7799", body=parts)
    return finish(parts, seat=(0, 0.15, 0.38), sparks=((0.46, 1.10, 0.10), (-0.46, 1.10, 0.10)), exhaust=((0.56, 1.51, 0.75), (-0.56, 1.51, 0.75)), axles=None, springy=1.5)


if __name__ == "__main__":
    run(FOUR, sys.argv)
