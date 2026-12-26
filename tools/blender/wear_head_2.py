"""More for heads and faces, from docs/references/things_wear_2.jpg: cowboy, viking, knight, sailor, hardhat, sunhat, clownnose, moustache,
heartglasses, monocle. Run through tools/blender/build.sh "wear_head_2.py [ids]".

Hats are modelled round the middle of the head of Kaniek. Face things are bent to other heads as in wear_head.py; parts called Beak... are
modelled round their point on the top of the beak and only moved and scaled, SwayEye... hangs from the frame round the eye."""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wear_head as w  # noqa: E402
from shapes import blob, egg_normal, material, parent, tube  # noqa: E402
from wear_head import EYE_A, HEAD, TAU, band, bind, curve, ease, grid, lens_frame, paint, pane, rim, ribbon, sharp, skin, streak, turned, unit  # noqa: E402


def ray(a, up, out=0.0, x=0.0):
    """The skin seen from the middle of the head: a = angle from the front, up = angle over the horizon (over pi/2: down the other side),
    x = a step to the side along the skin."""
    d = unit((math.cos(up) * math.sin(a), -math.cos(up) * math.cos(a), math.sin(up)))
    d = unit(d + np.array((math.cos(a), math.sin(a), 0)) * x / HEAD[0])
    far, step = 0.0, 0.25
    for _ in range(18):
        z = d[2] * (far + step) / HEAD[1]
        if abs(z) < 1 and (far + step) * math.hypot(d[0], d[1] / HEAD[4]) < HEAD[0] * (1 - z * z) ** (HEAD[3] / 2) * (1 - HEAD[2] * z):
            far += step
        step *= 0.5
    v = math.acos(max(-0.9999, min(0.9999, -d[2] * far / HEAD[1]))) / math.pi
    side = math.atan2(d[0], -d[1] / HEAD[4])
    n = egg_normal(side, v, *HEAD) if abs(d[2]) < 0.995 else d
    return d * far + n * out


def outside(o, middle=(0, 0, 0)):
    """Turns an open surface away from a point."""
    if sum((f.center - Vector(middle)).dot(f.normal) * f.area for f in o.data.polygons) < 0:
        o.data.flip_normals()
    return o


def hollow(name, rows, mat):
    """Closed at the top, open below: nothing in front of a face that looks out of it."""
    o = grid(name, rows, mat, closed=True, caps=True)
    mesh = bmesh.new()
    mesh.from_mesh(o.data)
    mesh.faces.ensure_lookup_table()
    mesh.faces.remove(mesh.faces[-2])
    mesh.to_mesh(o.data)
    mesh.free()
    return o


def dome(name, edge, out, mat, around=28, rings=7, skirt=()):
    """A shell on the head from the edge(a) up to the top. skirt: more rows of points under it, functions of a."""
    turns = np.arange(around) * TAU / around
    rows = [[f(a) for a in turns] for f in skirt] + [[ray(a, edge(a), -0.006) for a in turns]] * (not skirt)
    for k in range(rings + 1):
        t = k / rings
        rows.append([ray(a, edge(a) + (math.pi / 2 - 0.03 - edge(a)) * t, out(a, t) if callable(out) else out) for a in turns])
    return hollow(name, rows, mat)


def strip(name, path, cut, mat):
    """A raised band: path = functions (across, out) -> point, cut = its cross-section."""
    return sharp(outside(grid(name, [[p(x, h) for x, h in cut] for p in path], mat)), 50)


def shield(at, x, y, out, points, thick, mat, small=0.75):
    """A plate with a raised middle: points = (x, y) round it."""
    points = np.array(points, float)
    rows = [[at + x * p[0] * k + y * p[1] * k + out * h for p in points] for k, h in ((1.0, -thick), (1.0, thick * 0.4), (small, thick * 0.55), (small * 0.92, thick), (0.02, thick * 1.5))]
    return sharp(grid("plate", rows, mat, closed=True, caps=True), 40)


# --- hats with a brim ---

def cowboy():
    felt, dark = material("felt", "#a86a35"), material("felt_dark", "#6d3f1e")
    r = 0.335
    profile = [(r - 0.05, 0.205, 0), (r + 0.04, 0.200, 0), (r + 0.11, 0.196, 0), (r + 0.185, 0.194, 0), (r + 0.205, 0.206, 0), (r + 0.185, 0.220, 0), (r + 0.11, 0.222, 0),
               (r + 0.04, 0.226, 0), (r + 0.002, 0.236, 0), (r + 0.010, 0.240, 1), (r + 0.004, 0.298, 1), (r - 0.008, 0.302, 0), (r - 0.020, 0.38, 0), (r - 0.040, 0.47, 0),
               (r - 0.062, 0.535, 0), (r - 0.100, 0.566, 0), (0.170, 0.572, 0), (0.105, 0.572, 0), (0.045, 0.572, 0), (0.01, 0.572, 0)]

    def warp(p):
        x, y, z = p
        q = math.hypot(x, y)
        if z < 0.2262:  # the brim: high at the sides, a little down in front
            far = max(0.0, q - r) / 0.2
            side = (x / q) ** 2
            up = 0.215 * side ** 1.1 * far ** 1.7 - 0.014 * far * (1 - side)
            long = (1.0 - 0.16 * far * side) * (1 - 0.06 * far * (1 - side))
            return np.array((x * long, y * long * 0.98, z + up))
        high = ease((z - 0.36) / 0.18)
        dent = 0.090 * math.exp(-(x / 0.075) ** 2) * high * (1 - 0.35 * ease((y + 0.02) / 0.25))
        pinch = sum(math.exp(-((math.atan2(x, -y) - s * 0.72) / 0.34) ** 2) for s in (-1, 1)) * high * min(1.0, q / 0.2)
        return np.array((x * (1 - 0.20 * pinch) * (1 - 0.05 * high), y * (1 - 0.20 * pinch) * 0.98 - 0.02 * high, z - dent + 0.018 * high * (y / 0.3)))
    hat = sharp(turned("hat", profile, [felt, dark], 32, warp), 55)
    r += 0.010
    at = np.array((0, -r * 0.985, 0.272))
    badge = shield(at, np.array((1.0, 0, 0)), np.array((0, 0, 1.0)), np.array((0, -1.0, 0)),
                   [(0, 0.056), (0.022, 0.046), (0.046, 0.050), (0.050, 0.010), (0.034, -0.032), (0, -0.056), (-0.034, -0.032), (-0.050, 0.010), (-0.046, 0.050), (-0.022, 0.046)],
                   0.013, w.GOLD)
    paint("Cowboy", [hat, badge], rough=0.75)


def sunhat():
    straw, weave = material("straw", "#f3d391"), material("weave", "#dfb767")
    r = 0.345
    profile = [(r - 0.05, 0.196, 0), (r + 0.05, 0.194, 0), (r + 0.19, 0.192, 1), (r + 0.205, 0.202, 1), (r + 0.19, 0.210, 0), (r + 0.145, 0.211, 1), (r + 0.135, 0.212, 0),
               (r + 0.085, 0.214, 1), (r + 0.075, 0.215, 0), (r + 0.004, 0.220, 0), (r + 0.012, 0.226, 2), (r + 0.004, 0.296, 2), (r - 0.010, 0.300, 0), (r - 0.026, 0.345, 1),
               (r - 0.030, 0.352, 0), (r - 0.066, 0.405, 1), (r - 0.074, 0.412, 0), (r - 0.130, 0.452, 1), (r - 0.142, 0.458, 0), (0.105, 0.480, 1), (0.094, 0.482, 0), (0.01, 0.490, 0)]

    def warp(p):
        """A soft wavy brim, shorter over the face."""
        x, y, z = p
        q = math.hypot(x, y)
        far = max(0.0, q - r) / 0.2 if z < 0.2162 else 0.0
        a = math.atan2(x, -y)
        front = 0.5 + 0.5 * math.cos(a)
        long = 1 - far * (0.15 * front ** 2 + 0.03 * math.sin(a) ** 2)
        lift = far ** 1.5 * (0.022 * math.cos(3 * a + 0.5) - 0.050 * (1 - front) - 0.016 + 0.05 * front ** 2)
        return np.array((x * long, y * long * 0.97, z + lift))
    parts = [sharp(turned("hat", profile, [straw, weave, w.RED], 28, warp), 60)]
    # the bow on the band, at the side of the face
    a = 0.80
    out, side, up = np.array((math.sin(a), -math.cos(a), 0)), np.array((math.cos(a), math.sin(a), 0)), np.array((0, 0, 1.0))
    c = np.array((math.sin(a) * r, -math.cos(a) * r * 0.97, 0.268)) + out * 0.030
    dark = material("red_dark", "#c9352f")
    for s in (-1, 1):
        rows = []
        for t, wide, deep in ((0.0, 0.020, 0.016), (0.28, 0.046, 0.026), (0.62, 0.064, 0.030), (0.90, 0.062, 0.022), (1.0, 0.044, 0.010)):
            rows.append([c + side * s * (0.012 + 0.118 * t) + up * (math.sin(q) * wide + 0.030 * t) + out * (math.cos(q) * deep - 0.050 * t * t) for q in np.arange(9) * TAU / 9])
        parts.append(grid("loop", rows, w.RED, closed=True, caps=True))
        line = curve([(0, 0, 0, 0.016), (0.024, 0, -0.036, 0.026), (0.052, 0, -0.054, 0.032), (0.088, 0, -0.058, 0.034)], 3)
        rows = []
        for i, (q, _, z, wide) in enumerate(line):  # lies down on the brim
            drop = ease(i / 5)
            mid = c + side * s * q * 0.9 + up * (z + 0.006) + out * (0.006 + 0.105 * i / 9)
            rows.append([mid + side * wide * k * (1 - 0.3 * drop) - out * (0.030 * max(0.0, i / 3 - 2) * (1 - abs(k)) - 0.012 * (1 if lower else 0)) + up * (-0.008 if lower else 0.006)
                         for k, lower in ((-1, 0), (0, 0), (1, 0), (1, 1), (0, 1), (-1, 1))])
        parts.append(grid("end", rows, w.RED, closed=True, caps=True))
    parts.append(blob("knot", (0.030, 0.030, 0.034), c + out * 0.008, dark, rot=(0, 0, a), around=10, rings=7))
    paint("Sunhat", parts, rough=0.8)


def sailor():
    """A white cap with the brim turned up; ribbons at the back."""
    white, shade, navy = material("cap", "#f3f5fa"), material("seam", "#c3d0e4"), material("navy", "#2f5fa8")
    r = 0.345

    def warp(p):
        return np.array((p[0], p[1] * 0.96, p[2]))
    inside = [(0.300, 0.186, 0), (r - 0.004, 0.180, 0), (r + 0.012, 0.194, 0), (r + 0.052, 0.318, 1), (r + 0.064, 0.354, 0), (r + 0.074, 0.384, 0), (r + 0.066, 0.396, 0),
              (r + 0.050, 0.388, 0), (r + 0.018, 0.300, 2), (r - 0.012, 0.296, 0), (r - 0.026, 0.370, 0), (r - 0.066, 0.440, 0), (r - 0.140, 0.492, 0), (0.115, 0.517, 0), (0.030, 0.527, 0)]
    cap = sharp(turned("cap", inside, [white, navy, shade], 32, warp), 55)
    parts = [cap, blob("button", (0.034, 0.034, 0.016), (0, 0, 0.528), white, around=10, rings=5)]
    for i in range(6):  # the seams of the crown
        a = TAU * (i + 0.5) / 6
        d, s = np.array((math.sin(a), -math.cos(a), 0)), np.array((math.cos(a), math.sin(a), 0))
        rows = [[warp(d * q + s * k * 0.005 + np.array((0, 0, z + 0.004))) for k in (-1, 1)] for q, z, _ in inside[10:]]
        parts.append(outside(grid("seam", rows, shade)))

    def front(x, z, out=0.005):
        """On the outer side of the brim: x along it, z over its lower edge."""
        q = r + 0.012 + (z / 0.124) * 0.040 + out
        return warp(np.array((q * math.sin(x / 0.37), -q * math.cos(x / 0.37), 0.194 + z)))

    def line(points, wide):
        points = np.array(points, float)
        rows = []
        for i, p in enumerate(points):
            d = unit(points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)])
            half = wide if isinstance(wide, float) else wide[i]
            rows.append([front(*(p + np.array((-d[1], d[0])) * half * s)) for s in (-1, 1)])
        return outside(grid("line", rows, navy))
    parts += [line([(0, 0.006), (0, 0.045), (0, 0.092)], 0.0070), line([(-0.026, 0.080), (0.026, 0.080)], 0.0060)]
    parts.append(line([(0.014 * math.sin(t), 0.105 + 0.014 * math.cos(t)) for t in np.linspace(0, TAU, 11)], 0.0050))
    parts.append(line([(0.050 * math.sin(t), 0.056 - 0.050 * math.cos(t)) for t in np.linspace(-1.25, 1.25, 9)], [0.004, 0.007, 0.008, 0.009, 0.010, 0.009, 0.008, 0.007, 0.004]))
    for s in (-1, 1):  # the points of the anchor
        parts.append(line([(s * 0.0440, 0.034), (s * 0.0530, 0.064)], [0.017, 0.001]))
    a = 2.45  # where the ribbons come out
    knot = warp(np.array((math.sin(a) * (r + 0.010), -math.cos(a) * (r + 0.010), 0.214)))
    parts.append(blob("knot", (0.036, 0.026, 0.028), knot, navy, rot=(0, 0, a), around=8, rings=6))
    paint("Sailor", parts, rough=0.7)
    for tag, turn, points in (("L", 0.0, [(0, 0, 0, 0.018), (0.060, 0.016, -0.018, 0.030), (0.125, 0.018, -0.052, 0.040), (0.185, 0.010, -0.066, 0.042)]),
                              ("R", 0.0, [(0, 0.006, 0, 0.018), (0.034, 0.026, -0.050, 0.030), (0.066, 0.036, -0.110, 0.040), (0.085, 0.034, -0.170, 0.042)])):
        end = ribbon(curve(points, 3), 1, navy, 0.007, 0.035, (0.45, 0, 1) if tag == "L" else (1, 0, 0.5))
        paint("SwayRibbon" + tag, [end], rough=0.7)
        end.location = knot + np.array((0.006, 0.008, -0.004))
        parent(end, bpy.data.objects["Sailor"])


# --- helmets ---

def hardhat():
    yellow, deep = material("hull", "#ffc72e"), material("hull_dark", "#f0ab1c")

    def edge(a):
        return 0.52 + 0.16 * math.cos(a)

    def long(a):
        """How far the brim goes: a peak in front."""
        return 0.036 + 0.105 * ease((math.cos(a) - 0.25) / 0.75)

    def lip(high, more):
        def at(a):
            p = ray(a, edge(a), 0.040)
            d = unit((p[0], p[1], 0))
            return p + d * (long(a) + more) + np.array((0, 0, high - 0.16 * (long(a) - 0.036)))
        return at
    hull = dome("hull", edge, lambda a, t: 0.046 + 0.018 * t, yellow, 32, 7,
                (lambda a: ray(a, edge(a), -0.01) - np.array((0, 0, 0.012)), lip(-0.022, -0.012), lip(-0.012, 0.002), lip(0.002, -0.004)))
    parts = [sharp(hull, 60)]

    def over(up):
        return lambda x, h: ray(0, up, 0.046 + 0.018 * ease(min(up - 0.5, math.pi - 0.36 - up) / 0.7) + h, x)
    # the wide ridge from the front to the back and a rib on each side of it
    ups = np.linspace(0.80, math.pi - 0.50, 13)
    parts.append(strip("ridge", [lambda x, h, u=u, k=k: over(u)(x, h * min(1.0, 0.1 + min(k, 12 - k) * 0.8)) for k, u in enumerate(ups)],
                       [(-0.072, -0.004), (-0.060, 0.026), (0, 0.030), (0.060, 0.026), (0.072, -0.004)], yellow))
    for s in (-1, 1):
        ribs = [lambda x, h, u=u, k=k, s=s: over(u)((x + s * 0.150), h * min(1.0, 0.1 + min(k, 12 - k) * 0.8)) for k, u in enumerate(np.linspace(0.90, math.pi - 0.62, 13))]
        parts.append(strip("rib", ribs, [(-0.026, -0.004), (-0.018, 0.016), (0.018, 0.016), (0.026, -0.004)], yellow))
        for a in (0.98, 1.72, 2.4):
            c = ray(a * s, edge(a) + 0.13, 0.050)
            n = unit(ray(a * s, edge(a) + 0.13, 1.0) - ray(a * s, edge(a) + 0.13))
            x = unit(np.cross((0, 0, 1), n))
            parts.append(shield(c, x, np.cross(n, x), n, [(0.036, 0.026), (0.028, 0.034), (-0.028, 0.034), (-0.036, 0.026), (-0.036, -0.034), (0.036, -0.034)], 0.014, deep))
    paint("Hardhat", parts, rough=0.4)


def studs(where, size, mat):
    parts = []
    for p, n in where:
        x = unit(np.cross(n, (0.1, 0.2, 1.0)))
        y = np.cross(n, x)
        rows = [[p + (x * math.cos(t) + y * math.sin(t)) * size * k + n * size * h for t in np.arange(7) * TAU / 7] for k, h in ((1.0, -0.2), (0.62, 0.62))]
        parts.append(grid("stud", rows, mat, closed=True, caps=True))
    return parts


def viking():
    steel, gold, light = material("steel", "#a3a9b4"), material("brass", "#f4b93a"), material("brass_light", "#ffd566")
    ivory, tip = material("ivory", "#fff3d9"), material("tip", "#d9b98a")

    def edge(a):
        return 0.42 + 0.13 * math.cos(a)
    parts = [dome("shell", edge, lambda a, t: 0.034 + 0.050 * t ** 0.7, steel, 24, 6)]
    turns = np.linspace(0, TAU, 25)
    cut = [(-0.060, -0.004), (-0.064, 0.050), (-0.050, 0.060), (0.085, 0.056), (0.098, 0.046), (0.098, 0.020)]
    parts.append(strip("band", [lambda x, h, a=a: ray(a, edge(a) + x, h) for a in turns], cut, gold))
    ups = np.linspace(0.62, math.pi - 0.34, 15)
    parts.append(strip("arch", [lambda x, h, u=u: ray(0, u, 0.034 + 0.050 * ((min(u, math.pi - u) - 0.45) / 1.12) ** 0.7 + h, x) for u in ups],
                       [(-0.050, -0.006), (-0.044, 0.016), (0.044, 0.016), (0.050, -0.006)], gold))
    spots = [(ray(a, edge(a) + 0.018, 0.058), unit(ray(a, edge(a), 1.0) - ray(a, edge(a)))) for a in np.arange(12) * TAU / 12]
    spots += [(ray(0, u, 0.034 + 0.050 * ((min(u, math.pi - u) - 0.45) / 1.12) ** 0.7 + 0.014), unit(ray(0, u, 1.0) - ray(0, u))) for u in (0.86, 1.14, math.pi - 1.12, math.pi - 0.80)]
    parts += studs(spots, 0.020, light)
    spike = [(0.050, 0.450, 0), (0.052, 0.474, 0), (0.030, 0.500, 0), (0.016, 0.547, 0), (0.002, 0.584, 0)]
    parts.append(sharp(turned("spike", spike, [light], 10), 50))
    for s in (-1, 1):
        path = curve([(0.330 * s, 0, 0.250), (0.440 * s, 0, 0.292), (0.520 * s, -0.004, 0.370), (0.545 * s, -0.012, 0.470), (0.500 * s, -0.022, 0.570)], 3)
        rad = np.interp(np.arange(len(path)) / (len(path) - 1), (0, 0.25, 0.5, 0.75, 1), (0.078, 0.071, 0.056, 0.035, 0.006))
        horn = tube("horn", path, list(rad), ivory, around=9, steps=1, up=(0, 1, 0))
        horn.data.materials.append(tip)
        for f in horn.data.polygons:
            f.material_index = 1 if f.center.z > 0.505 else 0
        parts.append(horn)
        d = unit(path[3] - path[1])
        parts.append(tube("collar", [path[1] - d * 0.012, path[1] + d * 0.010, path[2] + d * 0.012, path[2] + d * 0.020], [0.074, 0.093, 0.090, 0.066], gold, around=12, steps=1, up=(0, 1, 0)))
    paint("Viking", parts, rough=0.4)


LIFT = 0.96  # how far the visor is turned up
PIVOT = np.array((0, 0.0, 0.055))


def knight():
    steel, light, dark = material("steel", "#a6adb8"), material("steel_light", "#c6ccd5"), material("slit", "#3d4656")

    def low(a):
        """The edge of the helmet: over the forehead in front, down to the neck at the sides and the back."""
        a = abs((a + math.pi) % TAU - math.pi)
        return 0.56 - 1.00 * ease((a - 0.98) / 0.26)
    # points close together where the edge of the opening falls
    quarter = [0.0, 0.30, 0.60, 0.86, 0.98, 1.05, 1.11, 1.17, 1.24, 1.42, 1.72, 2.05, 2.40, 2.76]
    turns = quarter + [math.pi] + [-a for a in quarter[:0:-1]]
    rows = [[ray(a, low(a), 0.012) for a in turns], [ray(a, low(a), 0.046) for a in turns]]
    for k in range(1, 7):
        t = k / 6
        rows.append([ray(a, low(a) + (math.pi / 2 - 0.03 - low(a)) * t, 0.050 + 0.014 * t) for a in turns])
    parts = [sharp(hollow("shell", rows, steel), 60)]
    # a raised edge round the opening
    line = [a for a in np.linspace(-1.24, 1.24, 18)]
    parts.append(tube("edge", [ray(a, low(a) + 0.01, 0.046) for a in line], 0.018, light, around=4, steps=1))
    # the collar at the neck
    back = np.linspace(1.22, TAU - 1.22, 17)
    cut = ((-0.42, 0.030), (-0.43, 0.056), (-0.53, 0.084), (-0.555, 0.076), (-0.52, 0.028))
    parts.append(sharp(outside(grid("collar", [[ray(a, u, h) for u, h in cut] for a in back], light)), 50))
    # the comb over the top
    ups = np.linspace(1.02, math.pi - 0.05, 11)
    parts.append(strip("comb", [lambda x, h, u=u, k=k: ray(0, u, 0.060 + h * min(1.0, k * 0.5, (10 - k) * 0.5), x) for k, u in enumerate(ups)],
                       [(-0.034, -0.008), (-0.014, 0.034), (0.014, 0.034), (0.034, -0.008)], light))
    # the visor with its slits, turned up round the hinges
    c, s = math.cos(LIFT), math.sin(LIFT)

    def visor(a, t, out=0.0):
        """a = -1.38..1.38, t = 0 (the lower edge) .. 1; the middle is pointed like a beak."""
        k = abs(a) / 1.38
        nose = (1 - k) ** 1.6
        z0, z1 = -0.120 * (1 - k ** 1.5) + 0.018 * k, 0.215 * (1 - k ** 1.7) + 0.092 * k
        z = z0 + (z1 - z0) * t
        far = 0.482 + 0.090 * nose * math.sin(math.pi * (0.22 + 0.62 * t)) + out
        p = np.array((math.sin(a) * far, -math.cos(a) * far * 0.95, z)) - PIVOT
        return PIVOT + np.array((p[0], p[1] * c + p[2] * s, -p[1] * s + p[2] * c))
    turns = [-1.38, -1.15, -0.9, -0.65, -0.4, -0.18, -0.05, 0.05, 0.18, 0.4, 0.65, 0.9, 1.15, 1.38]
    rows = [[visor(a, t, h) for a in turns] for t, h in ((0.0, -0.014), (0.0, 0.006), (0.13, 0.010), (0.14, 0), (0.86, 0), (0.87, 0.010), (1.0, 0.006), (1.0, -0.014), (0.0, -0.014))]
    front = grid("visor", rows, light)
    mid = np.mean([visor(a, 0.5) for a in turns], axis=0)
    parts.append(sharp(outside(front, mid * 0.6), 45))
    for a in (0.23, 0.42, 0.61, 0.80):
        for q in (-a, a):
            rows = [[visor(q + d * (0.052 if t not in (0.26, 0.74) else 0.030), t, 0.0045) for d in (-1, 1)] for t in (0.26, 0.32, 0.68, 0.74)]
            parts.append(outside(grid("slit", rows, dark), PIVOT))
    for q in (-1, 1):
        a = 1.50 * q
        n = np.array((math.sin(a), -math.cos(a), 0))
        hub = np.array((math.sin(a) * 0.455, -math.cos(a) * 0.44, PIVOT[2]))
        parts.append(tube("hinge", [hub, hub + n * 0.036, hub + n * 0.044], [0.062, 0.062, 0.050], steel, around=10, steps=1))
        parts.append(blob("bolt", (0.030, 0.018, 0.030), hub + n * 0.044, light, rot=(0, 0, a), around=7, rings=4))
    top = np.array((0, 0.050, 0.440))
    parts.append(tube("holder", [top, top + np.array((0, 0.004, 0.050)), top + np.array((0, 0.005, 0.062))], [0.050, 0.038, 0.046], steel, around=8, steps=1))
    paint("Knight", parts, rough=0.35)
    # the feather: up, back and down again, made of locks
    red, deep = w.RED, material("red_dark", "#d23a36")
    spine = curve([(0, 0, 0), (0, 0.000, 0.115), (0, 0.090, 0.200), (0, 0.215, 0.185), (0, 0.300, 0.080), (0, 0.330, -0.035), (0, 0.395, -0.095), (0, 0.440, -0.060)], 2)
    n = len(spine) - 1
    rows = []
    for i, p in enumerate(spine):
        t = i / n
        d = unit(spine[min(i + 1, n)] - spine[max(i - 1, 0)])
        over_, side = np.cross((1.0, 0, 0), d), np.array((1.0, 0, 0))
        if over_.dot(np.array((0, 0.10, 0.02)) - p) > 0:
            over_ = -over_
        fat = float(np.interp(t, (0, 0.15, 0.4, 0.62, 0.8, 0.93, 1), (0.022, 0.062, 0.088, 0.078, 0.048, 0.022, 0.003)))
        lock = 1 + 0.22 * ((i * 0.51) % 1.0) * math.sin(math.pi * min(1, t * 1.4) if t < 0.72 else 0)
        rows.append([p + over_ * math.sin(q) * fat * (lock if math.sin(q) > 0.5 else 1.0) + side * math.cos(q) * fat * 0.62 for q in np.arange(8) * TAU / 8])
    feather = grid("feather", rows, red, closed=True, caps=True)
    locks = [feather]
    for t, up, size in ((0.14, 1, 0.105), (0.29, 1, 0.120), (0.43, 1, 0.120), (0.58, 1, 0.100), (0.46, -1, 0.090), (0.64, -1, 0.080)):
        i = round(t * n)
        d = unit(spine[i + 1] - spine[i - 1])
        out = np.cross((1.0, 0, 0), d)
        if out.dot(np.array((0, 0.10, 0.02)) - spine[i]) > 0:
            out = -out
        for s in (1 if i % 2 else -1,):
            base = spine[i] + out * up * 0.040 + np.array((0.022 * s, 0, 0))
            locks.append(tube("lock", [base - d * 0.04, base + out * up * 0.018 + d * size * 0.45 + np.array((0.010 * s, 0, 0)), base + out * up * 0.020 + d * size * 1.15], [0.026, 0.036, 0.003], deep if s * up > 0 else red, around=6, steps=2))
    paint("SwayPlume", locks, rough=0.8)
    feather.location = top + np.array((0, 0.005, 0.045))
    parent(feather, bpy.data.objects["Knight"])


# --- faces ---

def clownnose():
    """The ball stands on the base of the beak, a rubber band goes round the head under the eyes."""
    rubber = material("rubber", "#efe6d4")
    path = [skin(a, z, 0.006) for a, z in ((0.30, -0.080), (0.52, -0.096), (0.80, -0.086), (1.15, -0.050), (1.6, -0.010), (2.1, 0.022), (2.65, 0.036), (math.pi, 0.040),
                                           (-2.65, 0.036), (-2.1, 0.022), (-1.6, -0.010), (-1.15, -0.050), (-0.80, -0.086), (-0.52, -0.096), (-0.30, -0.080))]
    string = tube("string", path, 0.0075, rubber, around=5, steps=2)
    bind([string], 0.5, 0.0)
    paint("Clownnose", [string], rough=0.7)
    ball = blob("ball", (0.078, 0.078, 0.078), (0, 0, 0), w.RED, around=20, rings=14)
    shine = [blob("shine", (0.020, 0.004, 0.014), (-0.030, -0.0625, 0.036), material("shine", "#ffd9d3"), rot=(-0.55, 0.5, -0.42), around=10, rings=5),
             blob("shine", (0.007, 0.004, 0.007), (-0.050, -0.058, 0.010), material("shine", "#ffd9d3"), rot=(0, 0, -0.7), around=7, rings=4)]
    paint("BeakNose", [ball] + shine, rough=0.25)
    parent(ball, bpy.data.objects["Clownnose"])


def moustache():
    """Lies over the beak, the tips curl up beside it under the eyes."""
    hair, light = material("hair", "#34323a"), material("hair_light", "#6c6977")
    parts = []
    for s in (-1, 1):
        path = curve([(-0.004, -0.012, 0.004), (0.050, -0.016, 0.010), (0.110, -0.006, -0.022), (0.170, 0.012, -0.058), (0.228, 0.030, -0.062), (0.272, 0.044, -0.030), (0.268, 0.048, 0.008),
                      (0.240, 0.046, 0.010)], 3)
        n = len(path) - 1
        rows, shine = [], [[], []]
        for i, p in enumerate(path):
            t = i / n
            d = unit(path[min(i + 1, n)] - path[max(i - 1, 0)])
            y = unit(np.array((0.16, -1.0, 0)) - d * d.dot(np.array((0.16, -1.0, 0))))
            up = np.cross(y, d) if np.cross(y, d)[0] * d[2] <= 0 or i < n / 2 else np.cross(y, d)
            fat = float(np.interp(t, (0, 0.12, 0.30, 0.48, 0.66, 0.82, 0.94, 1), (0.030, 0.043, 0.050, 0.042, 0.027, 0.017, 0.010, 0.003)))
            rows.append([p + up * math.sin(q) * fat + y * math.cos(q) * fat * 0.62 for q in np.arange(10) * TAU / 10])
            for k, (q0, a0, a1) in enumerate(((0.55, 0.14, 0.60), (-0.25, 0.22, 0.52))):
                if a0 <= t <= a1:
                    thin = 0.13 * math.sin(math.pi * (t - a0) / (a1 - a0))
                    shine[k].append([p + up * math.sin(q) * fat * 1.04 + y * (math.cos(q) * fat * 0.62 + 0.002) for q in (q0 - thin - 0.01, q0 + thin + 0.01)])
        lobes = [grid("lobe", rows, hair, closed=True, caps=True)] + [outside(grid("light", r, light), (0.12, 0.05, -0.02)) for r in shine]
        # loose hair along the lower edge
        for x, z, size in ((0.075, -0.034, 0.040), (0.120, -0.062, 0.044), (0.165, -0.088, 0.040)):
            lobes.append(tube("tuft", [(x - 0.020, -0.012 + x * 0.12, z + 0.024), (x + 0.004, -0.012 + x * 0.12, z), (x + size * 0.75, -0.008 + x * 0.14, z - 0.012)], [0.020, 0.017, 0.002], hair, around=6, steps=2))
        if s < 0:
            for o in lobes:
                for v in o.data.vertices:
                    v.co.x = -v.co.x
                o.data.flip_normals()
        parts += lobes
    paint("BeakMoustache", parts, rough=0.7)
    root = bpy.data.objects.new("Moustache", None)
    bpy.context.collection.objects.link(root)
    parent(bpy.data.objects["BeakMoustache"], root)


def heartglasses():
    w.PINKISH = material("frame", "#ff6fa5")
    half = [(0.0, 0.066), (0.022, 0.100), (0.062, 0.122), (0.104, 0.112), (0.131, 0.060), (0.096, -0.030), (0.050, -0.086), (0.014, -0.122)]
    line = curve(half + [(0.0, -0.130)] + [(-x, z) for x, z in half[:0:-1]], 2, closed=True) * np.array((1.08, 1.10)) + np.array((0, 0.006))
    lights = [band((-0.080, 0.000), (-0.022, 0.082), 0.012, 0.012, 2), band((-0.040, -0.012), (0.012, 0.062), 0.005, 0.005, 2)]
    w.spectacles("Heartglasses", line, lights, w.PINKISH, material("rose", "#ffb3d4"), 0.24, 0.026, 0.0180, (0.146, 0.046), (0.130, 0.050, 0.010), 0.105)


def link(c, along, flat, long, wide, thick, mat, around=8, sides=4):
    """One link of a chain."""
    along, flat = unit(along), unit(np.array(flat, float) - unit(along) * np.dot(flat, unit(along)))
    n = np.cross(along, flat)
    rows = []
    for t in np.arange(around) * TAU / around:
        d = along * math.cos(t) * long + flat * math.sin(t) * wide
        out = unit(along * math.cos(t) * wide + flat * math.sin(t) * long)
        rows.append([c + d + out * thick * math.cos(q) + n * thick * math.sin(q) for q in np.arange(sides) * TAU / sides])
    return grid("link", rows + rows[:1], mat, closed=True)


def monocle():
    gold, light = material("frame", "#f5b833"), material("frame_light", "#ffdc72")
    at = lens_frame(1, 0.010, 0.056)
    c, x, y, z = at
    r = 0.128
    ring = np.array([(r * math.cos(t), r * math.sin(t)) for t in np.arange(26) * TAU / 26])
    solid = [rim(at, ring, 0.0205, 0.026, gold, 6), rim((c + z * 0.021, x, y, z), ring * 0.985, 0.0075, 0.010, light, 4)]
    a = -0.12
    hook = c + (x * math.cos(a) + y * math.sin(a)) * (r + 0.034) + z * 0.004
    solid.append(link(hook, x, y, 0.024, 0.021, 0.0080, gold, 10, 5))
    bind(solid, 1.0, 1.0)
    paint("Monocle", solid, rough=0.3)
    shine = [[(q * math.cos(t), q * math.sin(t)) for q in (0.078, 0.078 + 0.020 * math.sin(math.pi * k / 5) + 0.001)] for k, t in enumerate(np.linspace(1.95, 2.95, 6))]
    low = [[(q * math.cos(t), q * math.sin(t)) for q in (0.094 - 0.012 * math.sin(math.pi * k / 4) - 0.001, 0.094)] for k, t in enumerate(np.linspace(-1.05, -0.30, 5))]
    tint = material("tint", "#bfe6ff")
    paint("Glass", bind([pane(at, ring, tint)] + [streak(at, s, w.WHITE) for s in (shine, low)], 1.0, 1.0), {"tint": 0.035, "white": 0.6})
    parent(bpy.data.objects["Glass"], bpy.data.objects["Monocle"])
    path = curve([(0, 0, 0), (0.006, 0, -0.070), (0.012, 0, -0.140), (0.034, 0, -0.192), (0.070, 0, -0.196), (0.094, 0, -0.160), (0.104, 0, -0.120)], 6)
    chain, far, side = [], 0.0, 0
    step = 0.034
    for p, q in zip(path, path[1:]):
        far += np.linalg.norm(q - p)
        if far >= step * (len(chain) + 0.6) and len(chain) < 10:
            chain.append(link(q, q - p, (1, 0, 0.3) if side else (0, 1, 0), 0.0220, 0.0140, 0.0056, gold, 6, 4))
            side = 1 - side
    end = path[-1] + np.array((0.004, 0, 0.026))
    chain.append(link(end, (0.25, 0, 1), (1, 0, 0), 0.036, 0.021, 0.0078, light, 9, 4))
    paint("SwayEyeChain", chain, rough=0.3)
    chain[0].location = hook + np.array((0.010, -0.006, -0.020))
    parent(chain[0], bpy.data.objects["Monocle"])


THINGS = {"cowboy": cowboy, "viking": viking, "knight": knight, "sailor": sailor, "hardhat": hardhat, "sunhat": sunhat, "clownnose": clownnose, "moustache": moustache,
          "heartglasses": heartglasses, "monocle": monocle}
if __name__ == "__main__":
    w.build(THINGS)
