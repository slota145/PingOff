"""adelie, chef, sleepy (docs/references/penguins_5.jpg), rich, goofy (penguins_9.jpg): each one has its own look in the eyes."""
import math

import bpy
import numpy as np
from mathutils import Matrix

from penguin_base import lay, oval, plain, smooth
from shapes import blob, egg_radius, join, material, sheet, tube
from species.colorful import body_paint, feather, head_paint, zigzag
from species.dressed import Hat, power, unit
from species.special import ribbon, turned

TAU = 2 * math.pi
GOLD, BRONZE = "#eaa42a", "#c07c1a"


# --- places and eyes ---

def skin(p, a, z, out=0.0):
    """The outermost skin of the body or the head at the height z over the ground, in the space of the body: for things round the neck."""
    way = np.array((math.sin(a), -math.cos(a), 0.0))
    far = 0.0
    low = z - p.body_z
    if abs(low) < p.h:
        q = p.at("Body", a, math.acos(-low / p.h) / math.pi)
        far = math.hypot(q[0], q[1])
    radius, half, pear, full, depth = p.head_shape
    up = z - p.s["head_z"]
    if abs(up) < half:
        r = egg_radius(math.acos(-up / half), radius, pear, full)
        far = max(far, r * math.hypot(math.sin(a), depth * math.cos(a)))
    return way * (far + out) + np.array((0, 0, low))


def new_mesh(part, objects):
    """Gives a part of the skeleton a new shape; the objects are modelled round its origin."""
    join(objects[0], objects[1:])
    part.data = objects[0].data
    bpy.data.objects.remove(objects[0])


def gaze(p, tag, ball=(1.33, 1.51), bulge=0.35, pupil=(0.0, 0.0), size=(1.0, 1.16), lid=None, lid_color="#ffffff", tilt=0.0):
    """Another eye: the pupil (in units of the eye, x = towards the beak) and a heavy lid that closes the ball down to this height (-1..1)."""
    side = -1 if tag == "L" else 1
    e, turn = p.s["eye"], p.s["eye_at"][0] * side
    c, n = math.cos(turn), math.sin(turn)

    def place(x, y, z):  # y = towards the viewer
        return np.array((x * c + y * n, x * n - y * c, z)) * e

    def disc(name, wide, high, thick, x, z, y, mat, around=22, rings=6):  # nobody sees the back of an eye
        def point(u, v):
            a, t = -TAU * u, -0.6 + (math.pi / 2 + 0.599) * v
            return place(x + wide * math.cos(t) * math.cos(a), y + thick * math.sin(t), z + high * math.cos(t) * math.sin(a))
        return sheet(name, point, around, rings, mat, closed=True, caps=True)

    def front(x, z):
        return bulge * math.sqrt(max(0.05, 1 - (x / ball[0]) ** 2 - (z / ball[1]) ** 2))
    px, pz = -pupil[0] * side, pupil[1]
    y = front(px, pz) - 0.12
    k = size[0]
    parts = [disc("eye", size[0], size[1], 0.28, px, pz, y, material("eye", "#15110f", 0.12)),
             disc("line", ball[0] + 0.09, ball[1] + 0.09, 0.28, 0, 0, -0.10, material("line", "#4c4650")),
             disc("white", *ball, bulge, 0, 0, 0, material("white", "#ffffff", 0.3)),
             disc("iris", 0.80 * k, 0.62 * k, 0.24, px, pz - 0.38 * k, y + 0.10, material("iris", p.s["iris"], 0.15)),
             disc("shine", 0.32 * k, 0.36 * k, 0.12, px - 0.26 * k, pz + (0.44 if lid is None else 0.0) * k, y + 0.24, material("shine", "#ffffff", 0.2), 12, 4)]
    if lid is not None:
        wide, high, deep = ball[0] + 0.13, ball[1] + 0.13, bulge + 0.36

        def edge(x, z, y):
            return place(x * math.cos(tilt * side) - z * math.sin(tilt * side), y, x * math.sin(tilt * side) + z * math.cos(tilt * side))

        def cover(u, v):
            a, t = (u - 0.5) * math.pi, lid + (0.999 - lid) * math.sin(math.pi / 2 * v)
            r = math.sqrt(1 - t * t)
            return edge(wide * r * math.sin(a), high * t, deep * r * math.cos(a) - 0.05)
        r = math.sqrt(1 - lid * lid)
        lash = [edge(wide * 1.02 * r * math.sin(a), high * lid, deep * r * math.cos(a) - 0.05) for a in np.linspace(-math.pi / 2, math.pi / 2, 13)]
        parts += [sheet("lid", cover, 14, 6, material("lid", lid_color, 0.8)),
                  tube("lash", lash, [e * w for w in np.interp(range(13), (0, 2, 10, 12), (0.03, 0.11, 0.11, 0.03))], material("arc", "#2b2830"), around=6, steps=1)]
    new_mesh(p.parts["Eye" + tag], parts)


def fluff(at, size, count, mat, seed=0.0):
    """A woolly ball of many little balls."""
    parts = [blob("fluff", [k * 0.96 for k in size], at, mat)]
    for i in range(count):
        z = 1 - 2 * (i + 0.5) / count
        a = i * 2.39996 + seed
        way = np.array((math.cos(a) * math.sqrt(1 - z * z), math.sin(a) * math.sqrt(1 - z * z), z))
        k = min(size) * (0.36 + 0.06 * math.sin(i * 1.7))
        parts.append(blob("fluff", (k, k, k), np.array(at) + way * size * (0.74 + 0.04 * math.sin(i * 2.9)), mat, around=7, rings=5))
    return parts


def wings(p):
    """Seen from the front: the dark back of the wing comes round its front edge, the light side shows next to the body."""
    for side, tag in ((-1, "L"), (1, "R")):
        mesh = p.parts["Wing" + tag].data
        for f in mesh.polygons:
            if f.material_index == 1 and math.sin(TAU * (f.index % 16 + 0.5) / 16) < -0.25:
                f.material_index = 0
        mesh.transform(Matrix.Rotation(0.22 * side, 4, "Z"))


# --- adelie ---

def adelie_head(p, a, v, s):
    aa, z = np.abs(a), p[..., 2]
    c = plain(p, s["back"])
    white = plain(p, s["belly"]) * (1 - 0.10 * np.clip((-0.50 - z) / 0.4, 0, 1))[..., None]
    c = lay(c, white, np.maximum(oval(aa, z, 0.665, 0.10, 0.535, 0.475, 0.022), oval(aa, z, 0.0, -0.43, 1.36, 0.45, 0.022)))
    return lay(c, s["back"], oval(aa, z, 0.60, 0.085, 0.385, 0.335, 0.022))


def adelie_dress(p):
    wings(p)
    mat = material("tuft", p.s["back"])
    for a, v, up, long, wide in ((math.pi, 0.90, (-0.42, 0.42, 1.0), 0.165, 0.036), (-2.6, 0.89, (-1.0, 0.45, 0.62), 0.125, 0.032), (2.5, 0.90, (0.22, 0.30, 1.0), 0.110, 0.028),
                                 (math.pi, 0.86, (0.10, 1.0, 0.50), 0.130, 0.036), (3.0, 0.82, (-0.12, 1.0, 0.12), 0.105, 0.032)):
        up = unit(up)
        side = unit(np.cross(up, (0.6, 1.0, 0.0)) if v > 0.88 else np.cross(up, (1.0, 0.0, 0.0)))
        p.add("Head", feather("tuft", p.at("Head", a, v, -0.020) - up * 0.030, up, side, (long * 1.25 + 0.03, wide * 1.2, 0.030), 0.55, mat, across=np.cross(up, side)))


# --- chef ---

def chef_hat(p):
    hat = Hat(p, 0.170, 0.19)
    white, shade = material("cotton", "#f8f4ee", 0.85), material("cotton_edge", "#c9ccd6", 0.85)
    high = 0.165
    middle = np.mean([hat.at(a, 0, 0.014) for a in np.linspace(0, TAU, 24, endpoint=False)], axis=0)

    def band(a, h, out=0.0):
        q = hat.at(a, 0, 0.014 + out)
        return q + hat.up * h + (q - middle) * 0.05 * h / high

    p.add("Head", sheet("band", lambda u, v: band(TAU * u, high * v - 0.004), 32, 3, white, closed=True),
          tube("edge", [band(TAU * i / 32, 0.0) for i in range(32)], 0.0075, shade, around=6, steps=1, closed=True),
          sheet("lining", lambda u, v: band(TAU * u, 0.0, -0.030 * v), 32, 1, white, closed=True, both=True))
    top = middle + hat.up * (high + 0.060)
    x = np.array((1.0, 0, 0))
    puffs = [((0, 0, 0.060), (0.285, 0.285, 0.190))]
    for i in range(7):  # the front one is the biggest
        a = TAU * i / 7
        k = 1.0 + 0.16 * math.cos(a)
        puffs.append(((math.sin(a) * 0.250, math.cos(a) * 0.225, 0.010 + 0.040 * math.cos(a)), (0.180 * k, 0.180 * k, 0.138 * k)))
    for (dx, dy, dz), size in puffs:
        p.add("Head", blob("puff", size, top + x * dx + hat.front * dy + hat.up * dz, white, around=18, rings=10))
    # a pancake is hiding in the hat: in the signature trick (channel "flame") it flies out
    cake, light = material("pancake", "#d98f3e", 0.7), material("pancake_side", "#f6d28c", 0.8)

    def slab(name, r, low, tall, mat):
        return turned(name, (0, 0, low), (0, 0, 1), ((-0.012, 0), (0, tall * 0.3), (0, tall * 0.7), (-0.012, tall)), mat, (r, r), up=(0, 1, 0), around=20)
    p.flame("Pancake", "Head", middle + hat.up * 0.05, [slab("cake", 0.120, 0.185, 0.020, cake), slab("rim", 0.124, 0.1890, 0.012, light), slab("cake", 0.095, 0.2045, 0.0025, cake),
                                                         turned("butter", (0.012, 0, 0.2060), (0, 0, 1), ((0, 0), (0, 0.004), (-0.006, 0.005)), material("butter", "#fff0a0", 0.4), (0.030, 0.030), up=(0.5, 1, 0), corner=0.4)])


def kerchief(p):
    red, dark = material("kerchief", "#d23c3c", 0.85), material("kerchief_fold", "#a62a30", 0.85)
    front = 0.835

    def place(a, t, out):
        """t = -1 (lower edge) .. 1 (upper edge)."""
        k = (1 - math.cos(a)) / 2
        point = 0.050 * max(0.0, 1 - abs(abs(a) - math.pi) / 0.55) ** 1.2  # the corner of the cloth at the back
        low, up = front - 0.042 + 0.040 * k ** 0.7 - point, front + 0.036 + 0.150 * k ** 0.8
        z = low + (up - low) * (t + 1) / 2
        around = max(math.hypot(*skin(p, a, h)[:2]) for h in (z - 0.02, z, z + 0.02))
        return np.array((math.sin(a) * (around + out), -math.cos(a) * (around + out), z - p.body_z))

    def cloth(u, v):
        s, a = TAU * u, TAU * v - math.pi
        fold = 0.006 * math.cos(3.0 * math.sin(s) * 3)
        return place(a, power(math.sin(s), 0.8), 0.012 + 0.030 * power(math.cos(s), 0.6) + fold)
    p.add("Body", sheet("cloth", cloth, 16, 48, red, closed=True))
    for t in (-0.35, 0.30):
        turns = np.linspace(0.12, TAU - 0.12, 40)
        p.add("Body", tube("fold", [place(a if a < math.pi else a - TAU, t + 0.12 * math.sin(2 * a), 0.0440) for a in turns], 0.0045, dark, around=4, steps=1))
    knot = skin(p, 0, front - 0.020, 0.050)
    slope = (skin(p, 0, front - 0.20, 0.045)[1] - knot[1]) / 0.18  # the belly pushes the ends forward
    p.add("Body", blob("knot", (0.050, 0.040, 0.050), knot, red, around=14, rings=10), blob("knot", (0.012, 0.012, 0.030), knot + (0.012, -0.034, 0.0), dark, rot=(0, 0.3, 0), around=8))
    ends = []
    for side in (-1, 1):
        way = unit((side * 0.58, slope, -1.0))
        across = unit(np.cross(way, (0, 1, 0)))

        def leaf(u, v, way=way, across=across, side=side):
            s = TAU * u
            w = 0.064 * math.sin(math.pi * min(1.0, 0.16 + v * 0.84) ** 0.75) + 0.003
            return way * 0.245 * v + across * math.cos(s) * w + np.array((0, 1, 0)) * (math.sin(s) * 0.013 - 0.020 * math.sin(math.pi * v)) + np.array((side * 0.012, 0, 0))
        ends += [sheet("leaf", leaf, 12, 9, red, closed=True, caps=True),
                 tube("crease", [way * d + (side * 0.012, -0.020 * math.sin(math.pi * d / 0.245) - 0.0125, 0) for d in (0.03, 0.09, 0.150)], [0.005, 0.005, 0.001], dark, around=4, steps=3)]
    p.sway("Kerchief", "Body", knot + (0, 0.004, -0.015), ends)


def apron(p):
    white, edge, stitch = material("apron", "#fbfbfa", 0.85), material("apron_edge", "#cfd2da", 0.85), material("stitch", "#a9adb9", 0.85)
    top, hem, waist = 0.775, 0.225, 0.560

    def place(a, z, out=0.014):
        """The cloth lies on the chest and hangs straight down from the widest place of the belly."""
        q = skin(p, a, z)
        far = math.hypot(q[0], q[1])
        if z < waist:
            far = max(math.hypot(*skin(p, a, h)[:2]) for h in np.linspace(z, waist, 8))
        return np.array((math.sin(a) * (far + out), -math.cos(a) * (far + out), z - p.body_z))

    def half(z):  # the half of its width as an angle: narrow at the chest, wide from the waist down
        return float(np.interp(z, (hem, waist - 0.02, waist + 0.03, 0.65, 0.71, top), (0.96, 1.04, 0.99, 0.80, 0.735, 0.72)))

    def cloth(u, v, out=0.014):
        x = u * 2 - 1
        z = hem + (top - hem) * v
        return place(half(z) * x, z + 0.030 * x * x * (1 - v), out + 0.012 * (1 - v) ** 2 * math.cos(x * 9))
    p.add("Body", sheet("apron", cloth, 24, 16, white, both=True))
    border = [cloth(0, v) for v in np.linspace(1, 0, 22)] + [cloth(u, 0) for u in np.linspace(0, 1, 26)[1:-1]] + [cloth(1, v) for v in np.linspace(0, 1, 22)]
    border += [cloth(u, 1) for u in np.linspace(1, 0, 14)[1:-1]]
    p.add("Body", tube("edge", border, 0.0065, edge, around=5, steps=1, closed=True))

    def pocket(u, v):  # round at the bottom
        x = u * 2 - 1
        return place(x * 0.500 * (1 - 0.30 * (1 - v) ** 3), 0.318 + 0.225 * v + 0.050 * x ** 4 * (1 - v), 0.036 if 0.01 < v and abs(x) < 0.99 else 0.018)
    p.add("Body", sheet("pocket", pocket, 20, 10, white))
    line = [pocket(0.01, v) for v in np.linspace(1, 0.02, 9)] + [pocket(u, 0.02) for u in np.linspace(0, 1, 16)[1:-1]] + [pocket(0.99, v) for v in np.linspace(0.02, 1, 9)]
    p.add("Body", tube("edge", line + [pocket(u, 1.0) for u in np.linspace(1, 0, 10)[1:-1]], 0.0055, edge, around=5, steps=1, closed=True))
    for i in range(12):
        x = (i + 0.5) / 12
        p.add("Body", tube("stitch", [pocket(x + d, 0.87) + (0, -0.001, 0) for d in (-0.024, 0.024)], 0.0035, stitch, around=4, steps=1))
    tall = lambda z: math.acos(-(z - p.body_z) / p.h) / math.pi  # noqa: E731
    for side in (-1, 1):
        for a in (0.34, 0.64):
            p.add("Body", ribbon(p, [(side * a, tall(top - 0.012)), (side * (a + 0.06), tall(0.81)), (side * (a + 0.09), tall(0.840))], 0.022, 0.007, white, 0.008))
    lines = np.linspace(1.00, TAU - 1.00, 26)
    p.add("Body", ribbon(p, [(a, tall(waist - 0.005 + 0.030 * math.sin((a - 1) / (TAU - 2) * math.pi))) for a in lines], 0.021, 0.008, white, 0.006, steps=1))
    # the bow at the back
    knot = p.at("Body", math.pi, tall(waist + 0.025), 0.016)
    parts = [blob("bow", (0.024, 0.020, 0.024), (0, 0, 0), white)]
    for side in (-1, 1):
        loop = [np.array((side * x, 0.010 + y, z)) for x, y, z in ((0.0, 0, 0), (0.070, 0.030, 0.052), (0.145, 0.045, 0.040), (0.150, 0.040, -0.018), (0.080, 0.022, -0.022))]
        parts.append(tube("bow", loop, 0.0100, white, around=7, steps=4, wide=2.4, closed=True, up=(side * -0.35, 0.2, 1)))
        parts.append(tube("bow", [np.array((0, 0.010, 0)), np.array((side * 0.034, 0.030, -0.085)), np.array((side * 0.072, 0.050, -0.185))], [0.010, 0.012, 0.013], white, around=7, steps=5, wide=1.8, up=(0, 1, 0)))
    p.sway("Bow", "Body", knot, parts)


def chef_dress(p):
    wings(p)
    for tag in "LR":
        gaze(p, tag, pupil=(0.10, 0.02), size=(1.0, 1.14))
    chef_hat(p)
    kerchief(p)
    apron(p)


# --- sleepy ---

def nightcap(p):
    hat = Hat(p, 0.110, 0.30)
    white, blue, wool = material("cap_white", "#f3f5f8", 0.95), material("cap_blue", "#6c9bc6", 0.95), material("cuff", "#eceef2", 0.95)
    folds = 26

    def cuff(u, v):
        a = (math.floor(v * folds + 1e-6) + (0.0, 0.16, 0.5, 0.84)[round(v * folds * 4) % 4]) / folds * TAU + math.pi
        deep = 0.011 if round(v * folds * 4) % 4 == 0 else 0.0
        s = TAU * u
        return hat.at(a, 0.175 + 0.250 * power(math.sin(s), 0.7), 0.040 - deep + (0.036 - deep * 0.6) * power(math.cos(s), 0.7))
    p.add("Head", sheet("cuff", cuff, 10, folds * 4, wool, closed=True))
    # the bag: rings along a line that climbs over the head and falls down on its left side, behind
    away = np.array((math.sin(1.90), -math.cos(1.90), 0.0))
    axis = np.cross(hat.up, away)
    base = np.mean([hat.at(a, 0.12, 0) for a in np.linspace(0, TAU, 24, endpoint=False)], axis=0)
    line = [base + hat.up * h + away * s for h, s in ((0, 0), (0.09, 0), (0.18, 0.010), (0.255, 0.050), (0.300, 0.130), (0.295, 0.235), (0.235, 0.345), (0.130, 0.440), (0.010, 0.495), (-0.110, 0.515))]
    sizes = (0.335, 0.340, 0.318, 0.255, 0.190, 0.150, 0.122, 0.100, 0.080, 0.060)
    count = 120
    path = np.array([[np.interp(t, range(len(line)), [q[k] for q in line]) for k in range(3)] for t in np.linspace(0, len(line) - 1, count)])
    for _ in range(14):
        path[1:-1] = (path[:-2] + 2 * path[1:-1] + path[2:]) / 4
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    path = np.array([[np.interp(t, far, path[:, k]) for k in range(3)] for t in np.linspace(0, far[-1], count)])  # even steps
    wide = np.interp(np.interp(np.linspace(0, far[-1], count), far, np.linspace(0, len(line) - 1, count)), range(len(sizes)), sizes)

    def sweep(first, last, rows, origin, start=1.0):
        def ring(u, v):
            i = first + round((last - first) * v)
            d = path[min(i + 3, count - 1)] - path[max(i - 3, 0)]
            return path[i] + (unit(axis) * math.cos(TAU * u) + unit(np.cross(d, axis)) * math.sin(TAU * u)) * wide[i] * min(1.0, start + 0.3 * v) - origin
        obj = sheet("bag", ring, 28, rows, white, closed=True, caps=True)
        obj.data.materials.append(blue)
        for f in obj.data.polygons:
            if f.index < 28 * rows:
                f.material_index = int((first + (last - first) * (f.index // 28 + 0.5) / rows) / 8 + 1.35) % 2
        return obj
    split = 104
    p.add("Head", sweep(0, split, split // 4, np.zeros(3)),
          sheet("dome", lambda u, v: hat.at(TAU * u, 0.1 + (math.pi / 2 - 0.101) * v, 0.010), 24, 6, white, closed=True))
    pivot = path[split - 4]
    end = sweep(split - 4, count - 1, 5, pivot, 0.90)  # it starts inside the other one
    p.sway("Pompom", "Head", pivot, [end] + fluff(path[-1] - pivot + np.array((0.0, 0.0, -0.065)), np.array((0.095, 0.095, 0.095)), 40, material("pompom", "#fbfbfb", 1.0)))


def slippers(p):
    pink, sole = material("slipper", "#e8d2c2", 1.0), material("sole", "#c6aca4", 0.9)
    for side, tag in ((-1, "L"), (1, "R")):
        foot = p.parts["Foot" + tag]
        ground = -foot.location.z + 0.004
        parts = [turned("sole", (0, -0.030, ground), (0, 0, 1), ((-0.008, 0), (0, 0.008), (0, 0.030), (-0.010, 0.040), (-0.030, 0.042)), sole, (0.118, 0.205), up=(0, 1, 0), corner=0.9, around=22),
                 blob("leg", (0.080, 0.085, 0.13), (side * -0.005, 0.060, 0.092), material("leg", p.s["leg"]))]
        parts += fluff((0, -0.110, ground + 0.105), np.array((0.148, 0.130, 0.098)), 44, pink, side)
        new_mesh(foot, parts)
        foot.location = (side * p.r * 0.54, -0.115, foot.location.z)
        foot.rotation_euler = (0, 0, 0.20 * side)


def sleepy_body(p, a, v, s):
    """With a ruffled bib of light fluff on the chest."""
    c = body_paint(p, a, v, s)
    x = np.abs(p[..., 0])
    low = 0.455 + 0.30 * x ** 1.2 + 0.012 * zigzag(p[..., 0] * 8.5) + 0.008 * zigzag(p[..., 0] * 13 + 0.3)
    here = (np.abs(a) < 1.2) * np.clip((0.56 - x) / 0.10, 0, 1)
    c = lay(c, s["shade"], smooth(low - v, 0.006) * np.clip(1 - (low - v) / 0.030, 0, 1) * here * 0.40)
    return lay(c, "#fff5e2", smooth(v - low, 0.006) * np.clip(1 - (v - low) / 0.30, 0.3, 1) * here)


def sleepy_dress(p):
    wings(p)
    for tag in "LR":
        gaze(p, tag, pupil=(0.12, -0.20), size=(0.72, 0.84), lid=0.04, lid_color="#b8acb9")
    nightcap(p)
    slippers(p)


# --- rich ---

def chain(name, line, count, size, thick, mat, up):
    """Links along a closed line; every second one is turned. up(point, direction) = where the outside is."""
    line = np.array(line)
    closed = np.vstack([line, line[:1]])
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(closed, axis=0), axis=1))])
    at = [np.array([np.interp(far[-1] * (i % count) / count, far, closed[:, k]) for k in range(3)]) for i in range(count + 1)]
    links = []
    for i in range(count):
        q, d = at[i], unit(at[(i + 1) % count] - at[i - 1])
        n = up(q, d)
        n = unit(n - d * np.dot(n, d))
        b = np.cross(d, n)
        w = n * 0.45 + b * 0.89 if i % 2 else n * -0.45 + b * 0.89
        ring = [q + d * size[0] * power(math.cos(t), 0.8) + w * size[1] * power(math.sin(t), 0.8) for t in np.linspace(0, TAU, 12, endpoint=False)]
        links.append(tube(name, ring, thick, mat, around=6, steps=1, closed=True, up=np.cross(d, w)))
    return links


def medallion(p, top, lean):
    gold, rim, light = material("gold", GOLD, 0.25), material("rim", BRONZE, 0.3), material("gold_light", "#ffd35c", 0.25)
    r = 0.142
    at = np.array((0, -0.010, -0.195))
    d = np.array((0, -1.0, 0.0))

    def place(x, z, y):
        return at + (x, -y, z)

    def relief(name, size, x, z, rot=0.0, **more):
        return blob(name, (size[0], 0.011, size[1]), place(x, z, 0.030), light, rot=(0, rot, 0), **more)
    parts = [tube("bail", [(0, 0.012, 0.015), (0, -0.022, 0.012), (0, -0.028, -0.025), (0, -0.018, -0.060), (0, 0.004, -0.045)], 0.0125, gold, around=8, steps=4, wide=1.6, closed=True, up=(1, 0, 0)),
             turned("coin", at + (0, 0.018, 0), d, ((-0.012, 0), (0, 0.008), (0, 0.036), (-0.008, 0.046), (-0.020, 0.046), (-0.026, 0.036), (-0.06, 0.036), (-0.141, 0.036)), gold, (r, r), around=36),
             tube("ring", [place(math.sin(t) * r * 0.80, math.cos(t) * r * 0.80, 0.021) for t in np.linspace(0, TAU, 30, endpoint=False)], 0.006, rim, around=5, steps=1, closed=True, up=(0, 1, 0)),
             relief("fish", (0.062, 0.038), -0.012, 0.0, around=18, rings=10), relief("tail", (0.034, 0.015), 0.062, 0.017, -0.75), relief("tail", (0.034, 0.015), 0.062, -0.017, 0.75),
             relief("fin", (0.030, 0.014), 0.000, 0.040, 0.35), relief("fin", (0.018, 0.011), 0.002, -0.038, 0.6),
             tube("gill", [place(-0.036 + 0.010 * math.cos(t), 0.028 * math.sin(t), 0.040 - 0.004 * abs(math.sin(t))) for t in np.linspace(-1.2, 1.2, 6)], 0.0035, rim, around=5, steps=2, up=(0, 1, 0)),
             blob("eye", (0.006, 0.005, 0.006), place(-0.050, 0.008, 0.0385), rim, around=8, rings=6)]
    for o in parts:
        o.data.transform(Matrix.Rotation(lean, 4, "X"))
    p.sway("Medallion", "Body", top, parts)


def jewels(p):
    gold = material("gold", GOLD, 0.25)

    def neck(a, out=0.034):
        k = (1 - math.cos(a)) / 2
        z = 0.795 + 0.265 * k ** 0.72
        far = max(math.hypot(*skin(p, a, h)[:2]) for h in (z - 0.03, z, z + 0.03)) + out
        return np.array((math.sin(a) * far, -math.cos(a) * far, z - p.body_z))
    line = [neck(a) for a in np.linspace(0, TAU, 80, endpoint=False)]
    p.add("Body", *chain("chain", line, 28, (0.076, 0.044), 0.0170, gold, lambda q, d: np.array((q[0], q[1], 0.0))))
    top = neck(0) + (0, -0.010, 0)
    medallion(p, top, -math.atan2(top[1] - skin(p, 0, 0.60, 0.018)[1], 0.195))  # it lies on the belly
    # the bracelet round the wing on the left of a front view, see flipper() in penguin_base.py
    long, wide = p.s["wing"], p.s["wing_wide"]
    turn = np.array(Matrix.Rotation(-0.50, 3, "Z"))

    def wrist(a):
        t = 0.60 + 0.045 * math.sin(a)
        w = wide * (1 - 0.62 * (t - 0.30) ** 1.3) + 0.010
        thick = 0.052 * (1 - 0.55 * t) + 0.016
        return turn @ np.array((math.cos(a) * thick - 0.07 * math.sin(math.pi * t), math.sin(a) * w + 0.10 * long * t * t, 0.05 - long * t))
    line = [wrist(a) for a in np.linspace(0, TAU, 40, endpoint=False)]
    middle = np.mean(line, axis=0)
    join(p.parts["WingL"], chain("bracelet", line, 11, (0.049, 0.031), 0.0125, gold, lambda q, d: q - middle))


def shades(p):
    gold, glass, glint = material("frame", GOLD, 0.25), material("glass", "#3d3022", 0.08), material("glint", "#93815f", 0.2)
    foot = p.at("Head", 0.0, 0.752, 0.022)
    lean = 0.30
    up, out = np.array((0, math.sin(lean), math.cos(lean))), np.array((0, -math.cos(lean), math.sin(lean)))

    def place(x, h, o=0.0):
        return foot + np.array((x, 0.42 * x * x, 0)) + up * h + out * o
    for side in (-1, 1):
        def edge(t, k=1.0, side=side):
            c, s = math.cos(t), math.sin(t)
            h = power(s, 0.70) * 0.082 * k
            return side * (0.168 + power(c, 0.70) * (0.124 + 0.18 * h) * k), 0.082 + h + 0.08 * power(c, 0.75) * h
        p.add("Head", tube("frame", [place(*edge(t)) for t in np.linspace(0, TAU, 26, endpoint=False)], 0.0185, gold, around=8, steps=1, closed=True, wide=1.2, up=(0, 1, 0)),
              sheet("lens", lambda u, v: place(*edge(TAU * u, v), 0.010 * (1 - v * v)), 22, 3, glass, closed=True, both=True))
        hinge = place(side * 0.303, 0.140)
        p.add("Head", blob("hinge", (0.026, 0.026, 0.026), hinge, gold))
        end = p.at("Head", side * 1.95, 0.590, 0.018)
        path = [hinge]
        for k in (0.30, 0.60, 0.85):
            q = hinge + (end - hinge) * k
            q[0] = side * (0.308 + (abs(end[0]) - 0.308) * k ** 0.8 + 0.022 * math.sin(math.pi * k))
            path.append(q)
        path += [end, p.at("Head", side * 2.05, 0.520, 0.016)]
        p.add("Head", tube("temple", path, [0.018, 0.017, 0.016, 0.016, 0.016, 0.012], gold, around=8, steps=4))
        for x, k in ((0.120, 1.0), (0.165, 0.6)):
            x *= side
            p.add("Head", tube("glint", [place(x - 0.022, 0.082 - 0.045 * k, 0.012), place(x + 0.026, 0.082 + 0.045 * k, 0.012)], 0.008 * k, glint, around=5, steps=3, up=(0, 1, 0)))
    p.add("Head", tube("bridge", [place(x, h) for x, h in ((-0.056, 0.105), (-0.02, 0.122), (0.02, 0.122), (0.056, 0.105))], 0.017, gold, around=8, steps=3))


def brows(p):
    ink = material("brow", "#2a2a38", 0.8)
    a0, v0 = p.s["eye_at"]
    for side in (-1, 1):  # low at the beak, lifted outside: "I know, I know, I am great"
        line = [p.at("Head", side * (a0 + da), v0 + dv, 0.010) for da, dv in ((-0.210, 0.098), (-0.09, 0.122), (0.08, 0.146), (0.22, 0.130))]
        p.add("Head", tube("brow", line, [0.012, 0.0165, 0.013, 0.003], ink, around=7, steps=5, up=(0, 1, 0.3)))


def rich_dress(p):
    wings(p)
    for tag in "LR":
        gaze(p, tag, pupil=(0.08, -0.12), size=(0.76, 0.88), lid=0.12, lid_color="#e6cda9", tilt=0.05)
    brows(p)
    jewels(p)
    shades(p)


# --- goofy ---

def goofy_beak(p):
    """A wide open beak even at rest, the tongue hangs out over its left corner; the game can stretch it (channel "flame")."""
    for o in p.on["Head"]:
        bpy.data.objects.remove(o)
    p.on["Head"].clear()
    orange, lower, mouth, pink = material("beak", p.s["beak_color"], 0.38), material("jaw", p.s["jaw_color"], 0.42), material("mouth", "#7d2430", 0.6), material("tongue", "#ee7480", 0.45)
    root = p.at("Head", 0.0, p.s["beak_at"])

    def bill(name, wide, long, high, low, mat, tip=0.0, smile=0.0, around=22):
        def point(u, v):
            a, t = TAU * u, v
            k = max(0.0, 1 - t ** 1.9) ** 0.72
            x, s = math.cos(a) * wide * k, math.sin(a)
            y = 0.07 - (long + 0.07) * t
            y += 1.05 * x * x  # the corners go back round the face
            return (x, y, (s * (high if s > 0 else low) * (1 - 0.35 * t) * k ** 0.6) - tip * t ** 2.6 + smile * (x / wide) ** 2)
        return sheet(name, point, around, 12, mat, closed=True, caps=True)
    top = bill("beak", 0.232, 0.215, 0.108, 0.012, orange, 0.055, 0.010)
    top.data.transform(Matrix.Translation(root + np.array((0, 0, 0.018))))
    hole = blob("mouth", (0.165, 0.060, 0.066), root + np.array((0, 0.034, -0.026)), mouth, around=18, rings=10)
    p.add("Head", top, hole)
    for side in (-1, 1):
        p.add("Head", blob("nostril", (0.006, 0.008, 0.005), root + np.array((side * 0.034, -0.060, 0.092)), material("jaw", p.s["jaw_color"]), around=8, rings=6))
    drop = Matrix.Rotation(0.76, 4, "X")
    jaw = bill("Jaw", 0.212, 0.165, 0.012, 0.042, lower, 0.0, 0.008)
    inner = bill("inner", 0.184, 0.140, 0.019, 0.006, mouth, 0.0, 0.004)
    lick = blob("tongue", (0.080, 0.080, 0.022), (0.040, -0.040, 0.020), pink, rot=(0, 0, 0.5), around=14)
    for o in (jaw, inner, lick):
        o.data.transform(drop)
    part = p.parts["Jaw"]
    new_mesh(part, [jaw, inner, lick])
    part.location = root + np.array((0, 0.0, -0.030))
    # over the edge and down
    pivot = np.array((0.108, -0.070, -0.042))

    def tongue(u, v):
        s = TAU * u
        t = v * 1.0
        w = 0.050 * (1 + 0.16 * math.sin(math.pi * t)) * max(0.05, 1 - max(0.0, (t - 0.70) / 0.30) ** 2.2) ** 0.5
        bend = min(1.0, t / 0.32)
        y = 0.050 * (1 - bend) ** 1.3 - 0.026 * math.sin(math.pi / 2 * bend)
        z = 0.018 * math.sin(math.pi * min(1.0, t / 0.40)) - 0.132 * max(0.0, t - 0.16) / 0.84
        groove = 0.007 * math.exp(-(math.cos(s) / 0.3) ** 2) if math.sin(s) < 0 else 0.0
        return (math.cos(s) * w - 0.036 * (1 - bend), y + math.sin(s) * 0.0175 + groove, z)
    lolling = p.flame("Tongue", "Jaw", pivot, [sheet("tongue", tongue, 16, 16, pink, closed=True, caps=True)])
    p.parts["Tongue"] = lolling
    water = material("drool", "#8fd8f4", 0.06)
    profile = ((0.000, 0.030), (0.022, 0.026), (0.050, 0.014), (0.085, 0.0115), (0.120, 0.018), (0.155, 0.029), (0.180, 0.030), (0.200, 0.020), (0.209, 0.002))

    def drip(u, v):
        z, r = profile[round(v * 8)]
        return (math.cos(TAU * u) * r, math.sin(TAU * u) * r * 0.8, -z)
    p.sway("Drool", "Tongue", (0.006, -0.026, -0.112), [sheet("drool", drip, 12, 8, water, closed=True, caps=True),
                                                       blob("glint", (0.006, 0.004, 0.015), (-0.010, -0.0225, -0.163), material("shine", "#ffffff", 0.2), around=8, rings=6)])


def goofy_dress(p):
    wings(p)
    for tag, pupil in (("L", (0.60, -0.36)), ("R", (0.60, 0.42))):
        gaze(p, tag, ball=(1.36, 1.42), bulge=0.70, pupil=pupil, size=(0.44, 0.46))
    goofy_beak(p)
    mat = material("tuft", p.s["back"])
    for x, y, lean, long, wide in ((-0.055, 0.0, -0.22, 0.115, 0.030), (-0.010, 0.02, 0.42, 0.205, 0.042), (0.030, 0.01, 0.95, 0.150, 0.036), (0.0, 0.06, -0.1, 0.09, 0.026)):
        up = unit((math.sin(lean), 0.10 + 3.0 * y, math.cos(lean)))
        side = unit(np.cross((0, 1.0, 0), up))
        p.add("Head", feather("tuft", (x, y, p.hr * 0.90), up, side, (long, wide, 0.026), 0.55, mat, across=np.cross(up, side)))


SPECIES = {
    "adelie": dict(
        body=(0.405, 0.46, 0.17), full=0.72, head=0.400, head_z=1.120, top=1.60, neck=0.90, tail_long=0.22,
        light_arcs=True, back="#33353c", belly="#f8f3ea", under="#dcd8dc", leg="#33353c", rim="#1f2126", shade="#9a98a8",
        eye=0.060, eye_at=(0.500, 0.530), iris="#4a4c58", beak=(0.118, 0.155, 0.082), beak_at=0.445,
        wing=0.60, wing_wide=0.130, wing_out=0.72, paint_body=body_paint, paint_head=adelie_head, dress=adelie_dress),
    "chef": dict(
        body=(0.475, 0.48, 0.20), full=0.76, head=0.375, head_z=1.180, top=1.80, tail_long=0.20,
        back="#3a4150", belly="#e9dccf", face="#f8ecd4", under="#d8ccca", leg="#3a4150", rim="#252a35",
        eye=0.060, eye_at=(0.470, 0.540), iris="#454a5a", beak=(0.112, 0.155, 0.078),
        wing=0.62, wing_wide=0.140, wing_out=0.76, paint_body=body_paint, paint_head=head_paint, dress=chef_dress),
    "sleepy": dict(
        body=(0.490, 0.53, 0.24), full=0.76, head=0.385, head_z=1.110, top=1.60, neck=0.99, tail_long=0.20,
        back="#a59cac", belly="#f1dfbf", face="#f6e6ca", under="#e2d0bc", leg="#a59cac", rim="#6f6987", fur=0.024, shade="#c0a88c", blush="#f3a79c",
        eye=0.064, eye_at=(0.480, 0.530), iris="#4f4658", beak=(0.110, 0.152, 0.076),
        wing=0.58, wing_wide=0.135, wing_out=0.78, paint_body=sleepy_body, paint_head=head_paint, dress=sleepy_dress),
    "rich": dict(
        body=(0.545, 0.52, 0.22), full=0.74, head=0.420, head_z=1.240, top=1.72, neck=0.98, tail_long=0.24,
        back="#3a3d54", belly="#f3e0c4", under="#d9c6ba", leg="#3a3d54", rim="#24263a", belly_wide=1.24, shade="#c49a80",
        eye=0.066, eye_at=(0.455, 0.535), iris="#46465a", beak=(0.145, 0.170, 0.092), beak_at=0.440,
        wing=0.66, wing_wide=0.155, wing_out=0.80, foot=1.10, paint_body=body_paint, paint_head=head_paint, dress=rich_dress),
    "goofy": dict(
        body=(0.455, 0.66, 0.36), full=0.90, head=0.365, head_z=1.350, top=1.87, neck=1.00, tail_long=0.22,
        back="#5a728a", belly="#f5e6cb", under="#ddcab8", leg="#5a728a", rim="#38506a", shade="#c9a78e",
        eye=0.071, eye_at=(0.480, 0.610), beak=(0.180, 0.200, 0.085), beak_at=0.420,
        wing=0.74, wing_wide=0.140, wing_out=0.70, foot=1.05, paint_body=body_paint, paint_head=head_paint, dress=goofy_dress),
}
