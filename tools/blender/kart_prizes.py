"""The prizes of the kart career (docs/references/kart_career_icons.jpg, kart_champions_2.jpg): assets/models/kart/{cup_snow,cup_room,cup_dino,cup_space,cup_candy,cup_sea,cup_castle,cup_gold}.glb, 1.2 m high,
the origin in the middle of the bottom, and screw.glb, the golden screw, 0.9 m long, the origin in its middle (many of them spin over the road).
Painted like kart_things.py; the front is -Y. Usage: tools/blender/build.sh "kart_prizes.py [name ...]" """
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector, noise

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from football_things import GOLD, GOLD_DARK, GOLD_LIGHT, ICE, ICE_LIGHT, blob, gold, icy, log, star, tube, turned  # noqa: E402
from shapes import _object, linear, reset, sheet  # noqa: E402
from slide_kit import M, box, put  # noqa: E402
from stadium_snow import C, OUT, TAU, group, mix, outward, paint, smooth  # noqa: E402

INK = "#26344f"
# (radius, height) of the outside from the bottom to the brim, then the inside down again
CUP = ((0.0, 0.0), (0.275, 0.0), (0.290, 0.030), (0.285, 0.085), (0.235, 0.115), (0.150, 0.165), (0.100, 0.235), (0.092, 0.310), (0.125, 0.335), (0.125, 0.375), (0.095, 0.395),
       (0.200, 0.440), (0.300, 0.530), (0.352, 0.660), (0.372, 0.820), (0.382, 1.000), (0.412, 1.015), (0.418, 1.050), (0.405, 1.085), (0.365, 1.085), (0.350, 1.040), (0.330, 0.800), (0.230, 0.640), (0.0, 0.600))
BRIM = 18  # the number of the highest point


def bowl(z):
    """The radius of the outside of the bowl."""
    return float(np.interp(z, [q[1] for q in CUP[11:16]], [q[0] for q in CUP[11:16]]))


def on(x, z, out=0.0, prof=bowl):
    r = prof(z) + out
    return x, -math.sqrt(max(0.0, r * r - x * x)), z


def edges(part, rows, which):
    """Hard edges at some rows of a turned thing."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(part.data)
    where = [rows[i] for i in which]
    bmesh.ops.split_edges(bm, edges=[e for e in bm.edges if any(all(abs(v.co.z - z) < 1e-4 and abs(math.hypot(v.co.x, v.co.y) - r) < 1e-4 for v in e.verts) for r, z in where)])
    bm.to_mesh(part.data)
    bm.free()
    part.data.update()
    return part


def body(color, kind, tint, around=24, rows=CUP, dark=None, sharp=(3, 4, 5, 8, 9, 10, 15, 19), shade=0.55):
    """The turned cup; dark: how the hollow is painted."""
    n = len(rows) - 1

    def inside(p, nn, c):
        c = tint(p, nn, c) if tint else c
        if dark and p.z > 0.55 and nn.x * p.x + nn.y * p.y < 0.02 and math.hypot(p.x, p.y) < 0.372:
            c = mix(c, dark, 0.35 + 0.6 * smooth(1.08, 0.75, p.z))
        return c
    part = sheet("cup", lambda u, v: (rows[round(v * n)][0] * math.cos(TAU * u), rows[round(v * n)][0] * math.sin(TAU * u), rows[round(v * n)][1]), around, n, M(C(color)), closed=True)
    return paint(edges(outward(part), rows, sharp), kind, inside, shade)


SLIM = 0.90  # the turned cups are higher than wide


def slim(parts):
    return [put(p, (0, 0, 0), 0, (SLIM, SLIM, 1.0)) for p in parts]


def handles(color, kind, tint, radius=0.040):
    """Two handles with curled ends."""
    way = [(0.375, 0.875), (0.405, 0.835), (0.462, 0.850), (0.452, 0.920), (0.480, 0.965), (0.565, 0.950), (0.620, 0.860), (0.605, 0.740), (0.530, 0.630), (0.440, 0.565), (0.395, 0.505), (0.430, 0.455), (0.480, 0.470), (0.475, 0.515)]
    k = np.array((0.75, 0.80, 0.90, 1.0, 1.0, 1.05, 1.1, 1.1, 1.0, 0.95, 0.90, 0.85, 0.85, 0.7)) * radius
    parts = [paint(tube("handle", [(x * s, 0, z) for x, z in way], list(k), M(C(color)), around=7, steps=2, up=(0, 1, 0)), kind, tint, 0.5) for s in (-1, 1)]
    for s in (-1, 1):  # where they hold the bowl
        parts.append(paint(blob("root", (0.060, 0.050, 0.050), (0.350 * s, 0, 0.575), M(C(color)), around=7, rings=5), kind, tint, 0.5))
    return parts


def icicle(at, long, r):
    x, y, z = at
    return paint(put(turned([(0.0, -long), (r * 0.45, -long * 0.55), (r, -long * 0.08), (r * 0.7, r * 0.6), (0.0, r * 0.7)], C("#d6f2ff"), 6), (x, y, z)), "ice", None, 0.4)


# --- the cup of the snow world ---

def cup_snow():
    def frost(p, n, c):
        a = math.atan2(p.y, p.x)
        c = mix(icy(p, n, c), "#6fb8e4", 0.35 * smooth(0.95, 0.45, p.z) * (p.z > 0.4))
        c = mix(c, "#effbff", 0.55 * (math.sin(a * 3 + p.z * 9) > 0.72))
        return mix(c, "#f4fcff", 0.7 * smooth(1.0, 1.06, p.z))
    parts = [body("#86caee", "ice", frost, 20, dark="#5ba6d6")]
    for s in (-1, 1):  # handles with corners, like cut ice
        way = [(0.350, 0.925), (0.500, 0.955), (0.620, 0.870), (0.590, 0.720), (0.490, 0.590), (0.330, 0.560)]
        verts, faces, m = [], [], 6
        for i, (x, z) in enumerate(way):
            d = np.array(way[min(i + 1, 5)]) - np.array(way[max(i - 1, 0)])
            d = d / np.linalg.norm(d)
            r = (0.050, 0.058, 0.062, 0.058, 0.052, 0.046)[i]
            for j in range(m):
                a = TAU * (j + 0.5) / m
                q = math.cos(a) * r
                verts.append(((x - d[1] * q) * s, math.sin(a) * r, z + d[0] * q))
        for i in range(5):
            faces += [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for j in range(m)]
        loose = [verts[k] for f in faces for k in f]
        part = outward_from(_object("handle", loose, [tuple(range(i * 4, i * 4 + 4)) for i in range(len(faces))], M(C("#a9dcf5"))), [(x * s, 0, z) for x, z in way])
        parts.append(paint(part, "ice", lambda p, n, c: mix(icy(p, n, c), "#f2fcff", 0.5 * max(0.0, n.z)), 0.7))
        for x, z, long, r in ((0.600, 0.735, 0.150, 0.032), (0.545, 0.660, 0.100, 0.026), (0.440, 0.575, 0.155, 0.032), (0.385, 0.560, 0.085, 0.024)):
            parts.append(icicle((x * s, 0, z), long, r))
    for a, long, r in ((-1.15, 0.13, 0.034), (-0.86, 0.21, 0.040), (-0.58, 0.10, 0.030), (0.50, 0.12, 0.032), (0.80, 0.20, 0.040), (1.12, 0.11, 0.030), (2.2, 0.17, 0.038), (2.6, 0.11, 0.032), (3.1, 0.20, 0.040), (3.6, 0.13, 0.034), (4.0, 0.18, 0.038)):
        parts.append(icicle((0.408 * math.sin(a), -0.408 * math.cos(a), 1.022), long, r))
    # the snowflake, front and back
    for turn in (0, math.pi):
        for k in range(6):
            a = TAU * k / 6
            arms = [((0, 0), (0, 0.225))] + [((0, h), (s * 0.070 * w, h + 0.060 * w)) for h, w in ((0.080, 0.8), (0.140, 1.0)) for s in (-1, 1)]
            for p, q in arms:
                ends = []
                for x, h in (p, q):
                    ends.append(on(x * math.cos(a) + h * math.sin(a), 0.745 - x * math.sin(a) + h * math.cos(a), 0.008))
                parts.append(put(paint(tube("arm", ends, 0.0125, M(C("#ffffff")), around=5, steps=1, up=(0, 1, 0)), "ice", None, 0.2), (0, 0, 0), turn))
    group("Cup", slim(parts))


def outward_from(part, line):
    """The faces round a line look away from it."""
    line = np.array(line)
    for f in part.data.polygons:
        f.use_smooth = False
        c = np.array(f.center)
        best = min((np.linalg.norm(c - (a + (b - a) * t)), tuple(a + (b - a) * t)) for a, b in zip(line, line[1:]) for t in np.linspace(0, 1, 5))[1]
        if np.dot(f.normal, c - np.array(best)) < 0:
            f.flip()
    part.data.update()
    return part


# --- the cup of the toy room ---

RED, YELLOW, BLUE, GREEN = "#e4483f", "#ffc52f", "#3d86dc", "#44b050"


_seed = [0]


def brick(size, at, color):
    """A wooden block with cut edges."""
    _seed[0] += 1
    k, phase = 0.012, _seed[0] * 1.7
    x, y, z = (s / 2 - 0.002 for s in size)
    verts, faces = [], []
    for axis in range(3):  # six big faces
        for s in (-1, 1):
            quad = []
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                q = [0, 0, 0]
                q[axis] = s * (x, y, z)[axis]
                q[(axis + 1) % 3] = a * ((x, y, z)[(axis + 1) % 3] - k)
                q[(axis + 2) % 3] = b * ((x, y, z)[(axis + 2) % 3] - k)
                quad.append(tuple(q))
            quad = quad if s > 0 else quad[::-1]
            faces.append(tuple(range(len(verts), len(verts) + 4)))
            verts += quad
    for axis in range(3):  # twelve cut edges
        b_, c_ = (axis + 1) % 3, (axis + 2) % 3
        for s in (-1, 1):
            for t in (-1, 1):
                quad = []
                for a, first in ((-1, True), (1, True), (1, False), (-1, False)):
                    q = [0, 0, 0]
                    q[axis] = a * ((x, y, z)[axis] - k)
                    q[b_] = s * ((x, y, z)[b_] - (0 if first else k))
                    q[c_] = t * ((x, y, z)[c_] - (k if first else 0))
                    quad.append(tuple(q))
                n = np.cross(np.array(quad[1]) - quad[0], np.array(quad[2]) - quad[1])
                faces.append(tuple(range(len(verts), len(verts) + 4)))
                verts += quad if np.dot(n, np.mean(quad, axis=0)) > 0 else quad[::-1]
    part = _object("brick", [(a + at[0], b + at[1], c + at[2]) for a, b, c in verts], faces, M(C(color)))
    for f in part.data.polygons:
        f.use_smooth = False
    long = 0 if size[0] >= size[1] else 1
    light = {RED: "#ff8a7a", YELLOW: "#ffe48a", BLUE: "#8cc0f8", GREEN: "#93dc92"}[color]
    mesh = part.data
    bright = {i for f in mesh.polygons[6:] for i in f.vertices}  # the edges shine
    colors = iter(range(len(mesh.vertices)))

    def wood(p, n, c):
        i = next(colors)
        if i in bright:
            return mix(c, light, 0.75)
        return mix(c, light, 0.30 * (0.5 + 0.5 * math.sin((p[1 - long] + p.z) * 23 + p[long] * 3 + phase)))
    return paint(part, "ice", wood, 0.6)


def cup_room():
    parts, colors = [], (RED, YELLOW, BLUE, GREEN)
    h = 0.120

    def course(z, half, order, start, hollow=0.0, tall=h):
        """A square layer: four blocks that go round, each ending at the side of the next."""
        w = 2 * half
        deep = half if not hollow else half - hollow
        for k in range(4):
            a = k * math.pi / 2
            long = w - deep
            x, y = -half + long / 2, -half + deep / 2
            if order % 2:
                x = -x
            c = brick((long, deep, tall), (x, y, 0), colors[(start + k) % 4]) if long > 0.02 else None
            parts.append(put(c, (0, 0, z + tall / 2), a))
    course(0.000, 0.300, 0, 0)
    course(0.120, 0.205, 1, 1, 0, 0.095)
    parts.append(brick((0.200, 0.200, 0.110), (0, 0, 0.270), RED))
    parts.append(brick((0.180, 0.180, 0.090), (0, 0, 0.370), BLUE))
    course(0.415, 0.200, 0, 2, 0, 0.105)
    course(0.520, 0.285, 1, 3)
    for i in range(4):
        z = 0.640 + i * 0.140
        half = 0.365
        # a long and a short block on every side, their joints change from layer to layer
        w, deep = 2 * half, 0.115
        for k in range(4):
            long = w - deep
            cut = long * (0.36 if i % 2 else 0.64)
            for x0, x1, c in ((0, cut, k + i), (cut, long, k + i + 2 + (i % 2))):
                parts.append(put(brick((x1 - x0, deep, 0.140), (-half + (x0 + x1) / 2, -half + deep / 2, 0), colors[c % 4]), (0, 0, z + 0.070), k * math.pi / 2))
    parts.append(paint(box((0.52, 0.52, 0.02), (0, 0, 0.80), C("#a8323a")), "ice", None, 0.6))
    for s in (-1, 1):
        for size, at, c in (((0.235, 0.130, 0.105), (0.478, 0, 1.025), BLUE if s < 0 else RED), ((0.110, 0.130, 0.130), (0.540, 0, 0.9075), RED if s < 0 else YELLOW), ((0.110, 0.130, 0.130), (0.540, 0, 0.7775), YELLOW if s < 0 else GREEN),
                            ((0.235, 0.130, 0.105), (0.478, 0, 0.660), GREEN if s < 0 else BLUE)):
            parts.append(brick(size, (at[0] * s, at[1], at[2]), c))
    group("Cup", parts)


# --- the cup of the dinosaurs ---

def flat_on(outline, middle, out, color, kind="paint"):
    """A shape bent round the bowl: outline (x, z), fanned from its middle."""
    n = len(outline)
    rows = [middle] + [(middle[0] + (x - middle[0]) * 0.5, middle[1] + (z - middle[1]) * 0.5) for x, z in outline] + list(outline)
    area = sum(outline[i][0] * outline[(i + 1) % n][1] - outline[(i + 1) % n][0] * outline[i][1] for i in range(n))
    faces = []
    for i in range(n):
        j = (i + 1) % n
        for f in ((0, 1 + i, 1 + j), (1 + i, 1 + n + i, 1 + n + j, 1 + j)):
            faces.append(f if area > 0 else f[::-1])
    return paint(_object("flat", [on(x, z, out) for x, z in rows], faces, M(C(color))), kind, None, 0.0)


def footprint(grow, out, color):
    def leaf(root, tip, wide):
        root, tip = np.array(root), np.array(tip)
        d = tip - root
        d = d / np.linalg.norm(d)
        s = np.array((-d[1], d[0]))
        root, tip = root - d * grow, tip + d * grow * 1.6
        long = np.linalg.norm(tip - root)
        w = wide + grow
        return [tuple(root + d * long * t + s * w * k * q) for t, k, q in ((0.0, 0.55, 1), (0.35, 0.72, 1), (0.58, 1.0, 1), (0.76, 0.80, 1), (1.0, 0.0, 1), (0.76, 0.80, -1), (0.58, 1.0, -1), (0.35, 0.72, -1), (0.0, 0.55, -1))]
    parts = []
    for i, (root, tip, wide) in enumerate((((0.0, 0.680), (0.004, 0.978), 0.046), ((-0.020, 0.670), (-0.222, 0.862), 0.042), ((0.020, 0.670), (0.226, 0.856), 0.042))):
        o = leaf(root, tip, wide)
        parts.append(flat_on(o, tuple(np.mean(o, axis=0)), out + 0.0006 * i, color))
    heel = [((0.078 + grow) * math.cos(a), 0.655 + (0.070 + grow) * math.sin(a) * (1.0 if math.sin(a) > 0 else 1.35)) for a in np.linspace(0, TAU, 14, endpoint=False)]
    parts.append(flat_on(heel, (0, 0.655), out + 0.002, color))
    return parts


def bone_way(points, radius, ends, around=8):
    """A bone along points: thinner in the middle, two knobs at the ends given."""
    white, shade = "#f3e6c4", "#cdb88c"

    def old(p, n, c):
        return mix(c, shade, 0.55 * smooth(0.2, -0.8, n.z) + 0.3 * (noise.noise(p * 14) > 0.25))
    pts = np.array(points, float)
    n = len(pts)
    size = [radius * (1.0 + 0.45 * abs(2 * i / (n - 1) - 1) ** 3) for i in range(n)]
    parts = [paint(tube("bone", pts, size, M(C(white)), around=around, steps=2, up=(0, 1, 0.01)), "paint", old, 0.6)]
    for end, other in ends:
        d = pts[end] - pts[other]
        d = d / np.linalg.norm(d)
        side = np.cross(d, (0, 1, 0))
        for s in (-1, 1):
            parts.append(paint(blob("knob", (radius * 1.35,) * 3, pts[end] + side * s * radius * 1.05 + d * radius * 0.35, M(C(white)), around=8, rings=6), "paint", old, 0.6))
    return parts


def cup_dino():
    stone, moss, dark = "#a3ac90", "#7fb043", "#4b5c3b"

    def mossy(p, n, c):
        k = noise.noise(p * 5.5) + 0.55 * noise.noise(p * 13)
        c = mix(c, "#b9c4a0", 0.6 * smooth(0.05, 0.4, k))
        c = mix(c, "#6d7f58", 0.6 * smooth(-0.05, -0.4, k))
        green = noise.noise(p * 4.0 + Vector((3.1, 1.7, 0.4)))
        return mix(c, moss, 0.80 * smooth(0.26, 0.40, green + 0.22 * max(0.0, n.z)))
    rows = [(0.0, 0.0), (0.285, 0.0), (0.305, 0.040), (0.295, 0.110), (0.245, 0.145), (0.0, 0.150)]
    foot = body(stone, "paint", mossy, 11, rows, None, ())
    for f in foot.data.polygons:
        f.use_smooth = False
    upper = [(0.0, 0.395), (0.110, 0.400), (0.200, 0.440), (0.300, 0.530), (0.352, 0.660), (0.372, 0.820), (0.385, 0.990), (0.418, 1.005), (0.432, 1.050), (0.425, 1.110), (0.360, 1.115), (0.345, 1.040), (0.320, 0.800), (0.220, 0.640), (0.0, 0.600)]
    cup = body(stone, "paint", mossy, 26, upper, "#37452b", (6, 9, 10))
    for v in cup.data.vertices:  # chips in the brim, dents in the stone
        p = v.co
        if p.z > 0.98:
            a = math.atan2(p.y, p.x)
            p.z -= 0.030 * max(0.0, math.sin(a * 3 + 0.9)) ** 4 + 0.006 * math.sin(a * 7)
        elif math.hypot(p.x, p.y) > 0.2 and (p.y > -0.2 or abs(p.x) > 0.23):
            k = 1 + 0.030 * noise.noise(p * 6)
            p.x, p.y = p.x * k, p.y * k
    parts = [foot, cup]
    parts += bone_way([(0, 0, 0.170), (0, 0, 0.235), (0, 0, 0.305), (0, 0, 0.375)], 0.068, ((0, 1), (3, 2)), 10)
    for s in (-1, 1):
        parts += bone_way([(0.395 * s, 0, 0.935), (0.500 * s, 0, 0.965), (0.585 * s, 0, 0.900), (0.590 * s, 0, 0.780), (0.510 * s, 0, 0.665), (0.400 * s, 0, 0.590)], 0.040, ((0, 1), (5, 4)))
    for turn in (0, math.pi):
        parts += [put(p, (0, 0, 0), turn) for p in footprint(0.014, 0.010, "#c3cda9") + footprint(0.0, 0.0145, dark)]
    for line in ([(1.05, 1.0), (1.12, 0.93), (1.04, 0.87), (1.10, 0.80)], [(-1.0, 0.98), (-0.92, 0.91), (-1.02, 0.85)], [(2.3, 1.0), (2.42, 0.90), (2.30, 0.80), (2.36, 0.72)], [(-2.2, 0.72), (-2.32, 0.64), (-2.2, 0.57)]):
        pts = [((bowl(z) + 0.004) * math.sin(a), -(bowl(z) + 0.004) * math.cos(a), z) for a, z in line]
        parts.append(paint(tube("crack", pts, [0.009] * (len(pts) - 1) + [0.003], M(C(dark)), around=4, steps=2), "paint", None, 0.0))
    for a, z, r, k in ((0.75, 1.085, 0.085, 0.42), (0.98, 1.05, 0.060, 0.6), (-1.9, 1.09, 0.100, 0.4), (-2.25, 1.06, 0.065, 0.6), (3.0, 1.09, 0.080, 0.4), (-0.9, 0.135, 0.085, 0.35), (1.6, 0.120, 0.095, 0.4), (2.9, 0.130, 0.080, 0.4)):
        q = 0.395 if z > 0.5 else 0.235
        parts.append(paint(blob("moss", (r, r * 0.85, r * k), (q * math.sin(a), -q * math.cos(a), z), M(C("#8cc24a")), around=9, rings=5), "paint", lambda p, n, c: mix(c, "#5f9434", 0.6 * smooth(0.3, -0.6, n.z)), 0.5))
    group("Cup", slim(parts))


# --- the cup of space ---

def cup_space():
    def night(p, n, c):
        side = 0.5 + 0.5 * math.sin(math.atan2(n.y, n.x) * 2.0 + 2.2 + n.z * 1.5)
        c = mix(c, "#c79bff", 0.60 * side ** 4 + 0.45 * max(0.0, n.z))
        return mix(c, "#4b2a9c", 0.65 * smooth(0.0, -0.9, n.z) + 0.25 * (1 - side) ** 4)
    # lower than the others: the planet needs room above
    parts = [put(body("#8a4fe0", "ice", night, 24, dark="#2d1a66"), (0, 0, 0), 0, (0.96, 0.96, 0.80))]
    parts += [put(p, (0, 0, 0), 0, (0.96, 0.96, 0.80)) for p in handles("#9358e6", "ice", night)]

    def shape(z):
        return bowl(z / 0.80) * 0.96
    for turn in (0, math.pi):
        for x, z, r, points in ((0, 0.605, 0.140, 5), (-0.215, 0.725, 0.048, 4), (0.215, 0.725, 0.048, 4), (-0.185, 0.520, 0.036, 4), (0.185, 0.520, 0.036, 4), (-0.10, 0.765, 0.022, 4), (0.115, 0.770, 0.020, 4)):
            place = on(x, z, 0.004, shape)
            a = math.asin(max(-1.0, min(1.0, x / shape(z))))
            one = star(r, r * 0.30, "#ffb21c", "#fff1a0", "gold", points, 0.50 if points == 5 else 0.34)
            parts.append(put(put(one, place, a, 1.0, -0.16), (0, 0, 0), turn))
    middle = (0.0, 0, 1.000)

    def bands(p, n, c):
        k = math.sin((p.z - 1.0) * 34 + 0.5 * math.sin(p.x * 14) + p.x * 8)
        return mix(mix(c, "#f3c4ff", 0.75 * (k > 0.35)), "#9a5ae0", 0.65 * (k < -0.6))
    parts = slim(parts)
    parts.append(paint(blob("planet", (0.192, 0.192, 0.192), middle, M(C("#cf86f2")), around=18, rings=14), "ice", bands, 0.6))
    ring = paint(tube("ring", [(0.285 * math.cos(a), 0.285 * math.sin(a), 0) for a in np.linspace(0, TAU, 28, endpoint=False)], 0.012, M(C("#ffd27a")), around=6, steps=1, wide=4.0, closed=True), "gold",
                 lambda p, n, c: mix(c, "#fff0b8", 0.6 * (math.hypot(p.x, p.y) > 0.30)), 0.4)
    parts.append(put(ring, middle, 0, 1.0, 0.02, -0.36))
    group("Cup", parts)


# --- the cup of the sweet world ---

def spiral(p, twist, times, back=0.0):
    return math.sin(times * (math.atan2(p.y, p.x) - twist * p.z) + back)


def cup_candy():
    red, white, choco = "#e8283c", "#fffaf4", "#6b3a22"
    rows = [q for a, b in zip(CUP[:16], CUP[1:16]) for q in ((a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)) if b[1] - a[1] > 0.06 else (a,))] + list(CUP[15:])
    n = len(rows) - 1

    def candy(p, nn, c):
        return mix(white, red, smooth(-0.15, 0.15, spiral(p, 3.0, 5)))
    skin = sheet("cup", lambda u, v: (rows[round(v * n)][0] * math.cos(TAU * u + 3.0 * rows[round(v * n)][1]), rows[round(v * n)][0] * math.sin(TAU * u + 3.0 * rows[round(v * n)][1]), rows[round(v * n)][1]), 50, n, M(C(white)), closed=True)
    parts = [paint(outward(skin), "paint", candy, 0.45)]
    way = [(0.375, 0.875), (0.405, 0.835), (0.462, 0.850), (0.452, 0.920), (0.480, 0.965), (0.565, 0.950), (0.620, 0.860), (0.605, 0.740), (0.530, 0.630), (0.440, 0.565), (0.395, 0.505), (0.430, 0.455), (0.480, 0.470), (0.475, 0.515)]
    for s in (-1, 1):
        parts.append(paint(tube("handle", [(x * s, 0, z) for x, z in way], 0.044, M(C(white)), around=8, steps=5, up=(0, 1, 0)), "paint", lambda p, nn, c: mix(white, red, smooth(-0.2, 0.2, math.sin((abs(p.x) * 0.5 - p.z) * 46 + math.atan2(p.y, abs(p.x) - 0.5) * 0.8))), 0.4))
    parts.append(paint(turned([(0.112, 0.325), (0.138, 0.335), (0.138, 0.375), (0.112, 0.385)], C(GOLD), 18), "gold", gold, 0.3))
    # melted chocolate runs over the brim
    rim = ((0.0, 1.075), (0.20, 1.078), (0.345, 1.085), (0.400, 1.112), (0.446, 1.095), (0.452, 1.040), (0.424, 0.985))
    k = 48

    def run(u, v):
        a, j = TAU * u, round(v * (len(rim) - 1))
        r, z = rim[j]
        drop = (0.5 + 0.5 * math.sin(a * 7 + 0.8 * math.sin(a * 2 + 1.0))) ** 2 * (0.16 + 0.07 * math.sin(a * 3))
        if j >= 5:
            z -= drop * (0.35 if j == 5 else 1.0)
            r = max(r, 0.0) if j == 5 else bowl(max(0.6, z)) + 0.020 if z < 0.98 else r
        return r * math.cos(a), r * math.sin(a), z
    parts.append(paint(outward(sheet("choco", run, k, len(rim) - 1, M(C(choco)), closed=True)), "ice", lambda p, nn, c: mix(mix(c, "#a5694a", 0.75 * max(0.0, nn.z) ** 2 * (math.hypot(p.x, p.y) > 0.33)), "#3f1f12", 0.45 * smooth(0.32, 0.1, math.hypot(p.x, p.y))), 0.4))
    # a wafer and a sweet
    wafer = paint(box((0.150, 0.045, 0.440), (0, 0, 0), C("#eab766")), "paint", lambda p, nn, c: mix(c, "#c98a3c", 0.4 * max(0.0, -nn.z)), 0.3)
    group_ = [wafer]
    for i in range(-3, 4):
        for s in (-1, 1):
            z0 = i * 0.075
            ends = [(-0.070, z0 - s * 0.070), (0.070, z0 + s * 0.070)]
            if max(abs(q[1]) for q in ends) < 0.23:
                group_ += [paint(tube("line", [(x, y, z) for x, z in ends], 0.0075, M(C("#b87a30")), around=4, steps=1, up=(0, 1, 0)), "paint", None, 0.0) for y in (-0.024, 0.024)]
    parts += [put(q, (-0.150, 0.06, 1.240), 0.15, 1.0, 0.10, -0.42) for q in group_]
    sweet = paint(turned([(0.0, -0.055), (0.050, -0.054), (0.090, -0.050), (0.125, -0.038), (0.150, -0.015), (0.150, 0.015), (0.125, 0.038), (0.090, 0.050), (0.050, 0.054), (0.0, 0.055)], C(white), 40), "ice",
                  lambda p, nn, c: mix(white, red, smooth(-0.25, 0.25, math.sin(5 * math.atan2(p.y, p.x) + 13 * math.hypot(p.x, p.y)))), 0.2)
    parts.append(put(sweet, (0.155, -0.080, 1.215), 0.10, 1.0, math.radians(74)))
    group("Cup", slim(parts))


# --- the cup of the sea ---

def cup_sea():
    pink, light, deep = "#f58f96", "#ffc4bd", "#c9505f"

    def reef(p, n, c):
        k = noise.noise(p * 9.0)
        return mix(mix(mix(c, light, 0.65 * smooth(0.05, 0.45, k) + 0.25 * max(0.0, n.z)), deep, 0.55 * smooth(0.0, -0.9, n.z)), "#ee6f7c", 0.4 * smooth(-0.05, -0.4, k))
    rows = ((0.0, 0.0), (0.285, 0.0), (0.300, 0.030), (0.270, 0.070), (0.170, 0.120), (0.110, 0.220), (0.105, 0.330), (0.150, 0.440), (0.225, 0.560), (0.295, 0.700), (0.345, 0.840), (0.385, 0.930), (0.405, 0.955), (0.375, 0.960), (0.330, 0.850), (0.240, 0.720), (0.0, 0.660))
    cup = body(pink, "paint", reef, 32, rows, "#b04050", (3,))
    for v in cup.data.vertices:  # a frilled brim
        a, r = math.atan2(v.co.y, v.co.x), math.hypot(v.co.x, v.co.y)
        if v.co.z > 0.80:
            k = smooth(0.80, 0.95, v.co.z)
            v.co.z += 0.030 * math.sin(a * 9) * k
            v.co.x, v.co.y = v.co.x * (1 + 0.05 * math.sin(a * 9 + 1.2) * k), v.co.y * (1 + 0.05 * math.sin(a * 9 + 1.2) * k)
    parts = [cup]

    def twig(points, r, last=True):
        size = list(np.linspace(r, r * (0.62 if last else 0.78), len(points)))
        top = points[-1][2]
        parts.append(paint(tube("twig", points, size, M(C(pink)), around=7, steps=2), "paint", lambda p, n, c: mix(reef(p, n, c), light, 0.6 * smooth(top - 0.11, top, p.z) * last), 0.4))
        parts.append(paint(blob("knob", (size[-1] * 1.04,) * 3, points[-1], M(C(light if last else pink)), around=8, rings=6), "paint", None, 0.2))

    def tree(a, foot, high, out, r):
        """A branch from the stem along the bowl, its twigs stand away from it."""
        side = np.array((-math.sin(a), math.cos(a), 0.0))
        way = np.array((math.cos(a), math.sin(a), 0.0))
        line = [way * (0.08 + out * t ** 1.3) + side * 0.05 * math.sin(t * 5 + a * 3) + np.array((0, 0, foot + (high - foot) * t)) for t in np.linspace(0, 1, 5)]
        twig([tuple(q) for q in line], r, False)
        for t, s in ((1, 1), (2, -1), (3, 1)):
            q = line[t]
            twig([tuple(q), tuple(q + side * s * 0.075 + way * 0.045 + (0, 0, 0.055)), tuple(q + side * s * 0.095 + way * 0.060 + (0, 0, 0.150))], r * 0.72)
        q = line[4]
        for s in (-1, 1):
            more = 0.16 + 0.05 * math.sin(a * 5 + s * 2)
            twig([tuple(q), tuple(q + side * s * 0.055 + way * 0.02 + (0, 0, more * 0.45)), tuple(q + side * s * (0.115 if s > 0 else 0.080) + way * 0.03 + (0, 0, more))], r * 0.72)
    for a, high, out in ((0.0, 0.93, 0.50), (math.pi, 0.93, 0.50), (-math.pi / 2, 0.62, 0.23), (math.pi / 2, 0.62, 0.23), (0.9, 0.78, 0.36), (math.pi - 0.9, 0.78, 0.36), (-0.9, 0.78, 0.36), (math.pi + 0.9, 0.78, 0.36)):
        tree(a, 0.30, high, out, 0.050)
    for s in (-1, 1):
        tree(0.0 if s > 0 else math.pi, 0.80, 1.19, 0.26, 0.044)

    def shine(p, n, c):
        k = 0.5 + 0.5 * math.sin(n.x * 2.6 - n.z * 3.4 + 0.6)
        c = mix(mix(c, "#ff9fd0", 0.75 * k ** 2), "#8fc0ff", 0.75 * (1 - k) ** 2)
        return mix(c, "#ffffff", smooth(0.86, 0.95, float(n @ Vector((-0.42, -0.62, 0.66)))))
    parts.append(paint(blob("pearl", (0.245, 0.245, 0.245), (0, 0, 1.055), M(C("#fff4ec")), around=32, rings=22), "ice", shine, 0.35))
    for a, big in ((-2.15, 0.105), (-1.02, 0.135)):  # scallops at the foot
        v, f, m = [(0, 0, 0)], [], 7
        for i in range(2 * m + 1):
            b = -1.15 + 2.3 * i / (2 * m)
            for q, y in ((0.55, -0.42), (1.0, -0.20)):
                k = (1.0 if i % 2 else 0.90) * q
                v.append((big * 1.05 * k * math.sin(b), big * (y - (0.10 if i % 2 else 0.0)), big * 1.35 * k * math.cos(b)))
        for i in range(2 * m):
            f += [(0, 1 + 2 * i, 3 + 2 * i), (1 + 2 * i, 2 + 2 * i, 4 + 2 * i, 3 + 2 * i)]
        fan = _object("fan", v, f, M(C("#ffe9d2")))
        if sum(g.normal.y for g in fan.data.polygons) > 0:
            fan.data.flip_normals()
        back = _object("back", [(x, y + 0.012, z) for x, y, z in v], [tuple(reversed(q.vertices)) for q in fan.data.polygons], M(C("#f0b8a4")))
        paint(fan, "paint", lambda p, n, c, big=big: mix(c, "#f0a49a", 0.7 * smooth(0.6, 1.0, math.hypot(p.x, p.z) / (big * 1.35))), 0.2)
        parts += [put(q, (0.300 * math.cos(a), 0.300 * math.sin(a), 0.020), a + math.pi / 2, 1.0, -0.45) for q in (fan, paint(back, "paint", None, 0.2))]
    group("Cup", slim(parts))


# --- the cup of the castle ---

def cup_castle():
    def night(p, n, c):
        side = 0.5 + 0.5 * math.sin(math.atan2(n.y, n.x) * 2.0 + 2.2 + n.z * 1.5)
        c = mix(c, "#b98cff", 0.65 * side ** 4 + 0.45 * max(0.0, n.z))
        return mix(c, "#41208a", 0.65 * smooth(0.0, -0.9, n.z) + 0.25 * (1 - side) ** 4)
    size = (0.98, 0.98, 0.84)
    parts = [put(body("#7a3fd2", "ice", night, 24, dark="#26124e"), (0, 0, 0), 0, size)]
    parts += [put(p, (0, 0, 0), 0, size) for p in handles("#8447dc", "ice", night)]

    def shape(z):
        return bowl(z / 0.84) * 0.98
    for turn in (0, math.pi):
        for x, z, r, points in ((0, 0.640, 0.125, 5), (-0.215, 0.745, 0.052, 4), (0.215, 0.745, 0.052, 4), (-0.185, 0.545, 0.038, 4), (0.185, 0.545, 0.038, 4)):
            place = on(x, z, 0.004, shape)
            a = math.asin(max(-1.0, min(1.0, x / shape(z))))
            one = star(r, r * 0.30, "#ffb21c", "#fff1a0", "gold", points, 0.50 if points == 5 else 0.30)
            parts.append(put(put(one, place, a, 1.0, -0.16), (0, 0, 0), turn))
    parts = slim(parts)
    # a small ghost looks out of it
    rows = ((0.020, 0.80), (0.130, 0.82), (0.185, 0.90), (0.200, 1.00), (0.196, 1.12), (0.180, 1.22), (0.140, 1.31), (0.075, 1.365), (0.001, 1.38))
    n = len(rows) - 1

    def ghost(u, v):
        r, z = rows[round(v * n)]
        return r * math.cos(TAU * u), r * 0.92 * math.sin(TAU * u), z
    veil = lambda p, nn, c: mix(mix(c, "#9fdcf4", 0.75 * smooth(1.10, 0.84, p.z)), "#bfe6fa", 0.5 * smooth(0.6, 0.1, abs(nn.y)))  # noqa: E731
    parts.append(paint(outward(sheet("ghost", ghost, 22, n, M(C("#ffffff")), closed=True)), "ice", veil, 0.25))
    for s in (-1, 1):
        parts.append(paint(blob("arm", (0.100, 0.046, 0.048), (s * 0.225, -0.02, 1.085), M(C("#ffffff")), rot=(0, -0.55 * s, 0), around=9, rings=6), "ice", veil, 0.25))
        parts.append(paint(blob("eye", (0.026, 0.014, 0.042), (s * 0.066, -0.166, 1.195), M(C("#2a3550")), rot=(0.16, 0, 0.30 * s), around=9, rings=6), "ice", None, 0.0))
        parts.append(paint(blob("glint", (0.009, 0.006, 0.011), (s * 0.066 - 0.007, -0.181, 1.212), M(C("#ffffff")), around=5, rings=4), "ice", None, 0.0))
        parts.append(paint(blob("cheek", (0.022, 0.008, 0.014), (s * 0.115, -0.158, 1.135), M(C("#ffb4c0")), rot=(0, 0, 0.65 * s), around=7, rings=4), "ice", None, 0.0))
        parts.append(paint(blob("bow", (0.052, 0.024, 0.036), (s * 0.050, -0.196, 1.020), M(C("#8a5fe0")), rot=(0, 0.25 * s, 0.2 * s), taper=0.0, around=8, rings=5), "ice", None, 0.4))
    parts.append(paint(blob("mouth", (0.034, 0.014, 0.030), (0, -0.181, 1.130), M(C("#2a3550")), around=10, rings=6), "ice", None, 0.0))
    parts.append(paint(blob("tongue", (0.020, 0.010, 0.012), (0, -0.189, 1.116), M(C("#ff7f8f")), around=8, rings=5), "ice", None, 0.0))
    parts.append(paint(blob("knot", (0.020, 0.022, 0.024), (0, -0.206, 1.020), M(C("#6a3fc0")), around=7, rings=5), "ice", None, 0.4))
    group("Cup", parts)


# --- the big golden cup ---

def cup_gold():
    def shine(p, n, c):
        """Painted reflections: bright and dark stripes from above to below."""
        a = math.atan2(p.y, p.x)
        k = 0.5 + 0.5 * math.sin(a * 2 + 0.9)
        c = mix(mix("#ffc02a", "#ffe98c", 0.9 * k ** 4 + 0.35 * max(0.0, n.z)), "#e0901a", 0.6 * (1 - k) ** 3 + 0.55 * smooth(0.0, -0.9, n.z))
        return mix(c, "#fffbe0", 0.8 * smooth(0.965, 0.99, 0.5 + 0.5 * math.sin(a * 2 + 1.9)))
    size = (1.0, 1.0, 0.76)
    parts = [put(body(GOLD, "gold", shine, 22, dark="#b06a12", shade=0.15), (0, 0, 0), 0, size)] + [put(p, (0, 0, 0), 0, size) for p in handles("#ffc02a", "gold", gold, 0.044)]
    parts.append(paint(put(turned([(0.352, 0.0), (0.0, 0.002)], C("#e0962a"), 20), (0, 0, 0.768)), "gold", lambda p, n, c: mix("#c07a1c", "#ffd05a", smooth(0.34, 0.10, math.hypot(p.x, p.y))), 0.0))
    # a happy penguin stands in it
    coat, white, orange = "#3c4152", "#ffffff", "#ff9a26"

    def lump(size, at, color, around=10, rings=7, shade=0.5, **more):
        who.append(paint(blob("part", size, at, M(C(color)), around=around, rings=rings, **more), "ice", None, shade))
    who = []
    lump((0.150, 0.132, 0.165), (0, 0, 0.925), coat, 16, 10)
    lump((0.116, 0.094, 0.138), (0, -0.056, 0.912), white, 14, 9)
    lump((0.128, 0.118, 0.115), (0, 0, 1.095), coat, 18, 12)
    lump((0.100, 0.070, 0.058), (0, -0.056, 1.058), white, 12, 8, 0.3)
    for s in (-1, 1):
        lump((0.052, 0.050, 0.064), (0.046 * s, -0.072, 1.108), white, 10, 7, 0.3)
        lump((0.019, 0.011, 0.025), (0.050 * s, -0.119, 1.108), "#1b1d28", 9, 6, 0.0, rot=(0, 0, 0.30 * s))
        lump((0.008, 0.005, 0.009), (0.050 * s - 0.006, -0.130, 1.117), white, 5, 4, 0.0)
        lump((0.018, 0.007, 0.011), (0.078 * s, -0.103, 1.062), "#ffaaa0", 7, 4, 0.0, rot=(0, 0, 0.75 * s))
        lump((0.032, 0.054, 0.110), (0.198 * s, 0.0, 1.005), coat, 8, 6, 0.5, rot=(0, 0.95 * s, 0))
        lump((0.058, 0.080, 0.022), (0.070 * s, -0.095, 0.785), orange, 9, 5, 0.5, rot=(0, 0, 0.25 * s))
    lump((0.030, 0.046, 0.016), (0, -0.138, 1.078), orange, 8, 5, 0.3, taper=0.6)
    lump((0.021, 0.030, 0.012), (0, -0.128, 1.062), "#d9542e", 7, 4, 0.2, taper=0.5)
    group("Cup", slim(parts) + who)


# --- the screw ---

def screw():
    """At most 500 triangles. It lies along X, the head up at +X."""
    def shine(p, n, c):
        k = 0.5 + 0.5 * math.sin(math.atan2(n.y, n.z) * 2 + 0.6)
        return mix(mix(GOLD, GOLD_LIGHT, 0.85 * k ** 3), GOLD_DARK, 0.5 * (1 - k) ** 3)

    def groove(p, n, c):
        r = math.hypot(p.x, p.y)
        return mix(mix(shine(p, n, c), GOLD_LIGHT, 0.35 * smooth(0.135, 0.150, r)), "#b8640a", 0.85 * smooth(0.140, 0.118, r))
    rows, turns, low, high = [(0.0, -0.450), (0.095, -0.450)], 7, -0.425, 0.165
    for i in range(turns):
        z = low + (high - low) * i / turns
        step = (high - low) / turns
        rows += [(0.115, z), (0.152, z + step * 0.5)]
    rows += [(0.115, high), (0.115, 0.190)]
    n = len(rows) - 1
    lean = 0.10 / 0.152  # the thread climbs

    def thread(u, v):
        r, z = rows[round(v * n)]
        a = TAU * u
        climb = 0.018 * lean * math.cos(a) * r / 0.152 if 2 <= round(v * n) <= n - 2 else 0.0
        return r * math.cos(a), r * math.sin(a), z + climb
    parts = [paint(outward(sheet("thread", thread, 10, n, M(C(GOLD)), closed=True)), "gold", groove, 0.12)]
    # the head: six sides, cut corners above and below
    hexa = [(0.110, 0.185), (0.235, 0.185), (0.285, 0.215), (0.285, 0.385), (0.235, 0.440), (0.0, 0.450)]
    verts, faces = [], []
    for (r0, z0), (r1, z1) in zip(hexa, hexa[1:]):
        for k in range(6):
            a, b = TAU * k / 6, TAU * (k + 1) / 6
            quad = [(r0 * math.cos(a), r0 * math.sin(a), z0), (r0 * math.cos(b), r0 * math.sin(b), z0), (r1 * math.cos(b), r1 * math.sin(b), z1), (r1 * math.cos(a), r1 * math.sin(a), z1)][: 3 if r1 == 0 else 4]
            faces.append(tuple(range(len(verts), len(verts) + len(quad))))
            verts += quad
    head = _object("head", verts, faces, M(C(GOLD)))
    for f in head.data.polygons:
        f.use_smooth = False
    parts.append(paint(head, "gold", lambda p, nn, c: mix(shine(p, nn, c), GOLD_LIGHT, 0.55 * max(0.0, nn.z) + 0.75 * (0.25 < nn.z < 0.9)), 0.12))
    slot = paint(box((0.400, 0.066, 0.012), (0, 0, 0.4475), C("#9a560c")), "gold", None, 0.0)
    parts.append(slot)
    group("Screw", [put(p, (0, 0, 0), 0.35, 1.0, 0, math.radians(52)) for p in parts])


THINGS = {f.__name__: f for f in (cup_snow, cup_room, cup_dino, cup_space, cup_candy, cup_sea, cup_castle, cup_gold, screw)}

if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for one in names or THINGS:
        reset()
        THINGS[one]()
        bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "kart", one + ".glb"), export_format="GLB", export_yup=True, export_apply=False, export_animations=False)
        print("model kart/%s: %d triangles" % (one, sum(len(p.vertices) - 2 for o in bpy.data.objects if o.type == "MESH" for p in o.data.polygons)))
