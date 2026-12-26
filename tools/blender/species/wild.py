"""dino, diver (docs/references/penguins_7.jpg), dragon (penguins_8.jpg), husky (penguins_11.jpg)."""
import math

import bpy
import numpy as np

from penguin_base import belly_and_back, lay, oval, plain, smooth
from shapes import blob, egg_radius, join, material, sheet, tube
from species.special import paint_face

TAU = 2 * math.pi


# --- helpers ---

def unit(x):
    return np.array(x, float) / np.linalg.norm(x)


def ray(shape, way):
    """The place where a ray from the middle of an egg shape (radius, half height, pear, full, depth) leaves it."""
    radius, half, pear, full, depth = shape
    near, far = 0.0, 3.0 * radius
    for _ in range(26):
        middle = (near + far) / 2
        x, y, z = np.array(way) * middle
        inside = abs(z) < half and math.hypot(x, y / depth) < egg_radius(math.acos(-z / half), radius, pear, full)
        near, far = (middle, far) if inside else (near, middle)
    return np.array(way) * near


def level(half, z):
    """The height v = 0..1 of an egg shape at z metres above its middle."""
    return math.acos(min(1.0, max(-1.0, -z / half))) / math.pi


def spike(name, at, toward, along, size, mat):
    """A plate of a dinosaur: a pointed leaf with a crease. size = (half length along, half width, height)."""
    n = unit(toward)
    f = unit(np.array(along) - n * np.dot(along, n))
    s = np.cross(n, f)
    rows = ((0.90, -0.25), (1.0, 0.05), (0.72, 0.45), (0.36, 0.80), (0.02, 1.0))

    def point(u, v):
        wide, high = rows[round(v * 4)]
        a = TAU * u
        return np.array(at) + (f * math.cos(a) * size[0] + s * math.sin(a) * size[1]) * wide + n * high * size[2]
    return sheet(name, point, 6, 4, mat, closed=True, caps=True, flat=True)


def paint_faces(obj, mat, where):
    """Another material for the faces of a tube for which where(ring, side) is true."""
    obj.data.materials.append(mat)
    index = len(obj.data.materials) - 1
    for f in obj.data.polygons:
        if len(f.vertices) == 4 and where(f.index):
            f.material_index = index


def new_shape(p, part, objects):
    """Other clothes for a part: it stays where it is, only its mesh is new."""
    join(objects[0], objects[1:])
    p.parts[part].data = objects[0].data
    bpy.data.objects.remove(objects[0])


def dark_wings(p):
    """From the front only the lower edge of a wing shows its light inner side."""
    for side, tag in ((-1, "L"), (1, "R")):
        for f in p.parts["Wing" + tag].data.polygons:
            x, y, z = f.center
            if y * math.cos(0.5) - side * x * math.sin(0.5) < 0.012 + 0.10 * p.s["wing"] * ((0.05 - z) / p.s["wing"]) ** 2:
                f.material_index = 0


def clear_face(p, a, v, s):
    return paint_face(p, s.get("cap", s["back"]), s.get("face", s["belly"]), 0.03)


# --- dino: a baby in a dinosaur costume ---

GREEN, LIME, SPIKES = "#74ab55", "#c3d886", "#f0823a"
HOOD = (0.368, 0.335, 0.20, 0.88, 0.95)
HOOD_AT = np.array((0, 0.020, 0.014))  # its middle in the space of the head


def dino_body(p, a, v, s):
    c = plain(p, GREEN)
    z, front = p[..., 2], p[..., 1] < 0
    x = p[..., 0] / (1 - 0.16 * z)
    belly = oval(x, z, 0.0, -0.02, 0.60, 0.74, 0.03) * front
    c = lay(c, "#568c41", oval(x, z, 0.0, -0.02, 0.635, 0.775, 0.05) * front * 0.55)
    c = lay(c, LIME, belly)
    return c * (1 - 0.14 * np.clip((0.30 - v) / 0.30, 0, 1))[..., None]


def hood(p):
    green, edge = material("back", GREEN), material("edge", "#679c49", 0.7)
    count = 40

    def way(turn):  # the edge round the face: an arch, pointed under the chin
        c, s = math.cos(turn), math.sin(turn)
        x = 0.322 * math.copysign(abs(c) ** 0.80, c)
        z = 0.180 * s if s > 0 else -0.268 * abs(s) ** 1.15
        rest = 1 - (x / HOOD[0]) ** 2 - (z / HOOD[1]) ** 2
        return unit((x, -HOOD[0] * HOOD[4] * math.sqrt(max(rest, 0.02)), z))

    def shell(u, v):
        start = way(TAU * u)
        back = np.array((0, 1.0, 0))
        angle = math.acos(np.dot(start, back))
        t = v * 0.9995
        return HOOD_AT + ray(HOOD, (start * math.sin(angle * (1 - t)) + back * math.sin(angle * t)) / math.sin(angle))
    p.add("Head", sheet("hood", shell, count, 16, green, closed=True),
          tube("edge", [HOOD_AT + ray(HOOD, way(TAU * i / count)) * 0.982 for i in range(count)], 0.034, edge, 8, 1, closed=True, up=(0, 1, 0)))
    for side in (-1, 1):  # the eyes of the dinosaur
        d = unit((side * 0.155, -0.195, 0.205))
        at = HOOD_AT + ray(HOOD, d)
        turn = math.atan2(d[0], -d[1])
        p.add("Head", blob("dot", (0.030, 0.013, 0.040), at, material("eye", "#15110f", 0.12), rot=(-0.55, 0, turn), around=14),
              blob("shine", (0.009, 0.006, 0.010), at + d * 0.011 + (side * 0.002 - 0.007, 0, 0.012), material("shine", "#ffffff", 0.2), around=8, rings=6))


def dino(p):
    hood(p)
    orange, green, lime = material("spikes", SPIKES, 0.55), material("back", GREEN), material("lime", LIME)
    for t, size in ((1.33, 1.0), (1.83, 1.0), (2.33, 1.0), (2.82, 0.95), (3.28, 0.85)):  # over the hood: t = angle from the front
        d = np.array((0, -math.cos(t), math.sin(t)))
        p.add("Head", spike("spike", HOOD_AT + ray(HOOD, d), d, (0, d[2], -d[1]), (0.074 * size, 0.054 * size, 0.125 * size), orange))
    for v, size in ((0.66, 0.80), (0.50, 0.76), (0.36, 0.70)):
        p.add("Body", spike("spike", p.at("Body", math.pi, v), p.normal("Body", math.pi, v) + (0, 0, 0.3), p.at("Body", math.pi, v + 0.05) - p.at("Body", math.pi, v),
                            (0.074 * size, 0.054 * size, 0.125 * size), orange))
    for side in (-1, 1):
        p.add("Body", blob("thigh", (0.128, 0.140, 0.120), (side * 0.165, -0.035, 0.200 - p.body_z), green, around=18, rings=10))
    pivot = np.array((0, 0.170, 0.265 - p.body_z))
    line = [np.array(q) - (0, 0.170, 0.265) for q in ((0, 0.10, 0.285), (0, 0.24, 0.245), (0, 0.38, 0.185), (0, 0.52, 0.150), (0, 0.64, 0.165), (0, 0.72, 0.205))]
    size = [0.165, 0.165, 0.112, 0.074, 0.043, 0.010]
    tail = tube("tail", line, size, green, 18, 4)
    paint_faces(tail, lime, lambda i: 11 <= i % 18 <= 15)
    more = [spike("spike", line[i] + np.array((0, dy, size[i] * k)), n, (0, 1, -0.3), (0.058 * s, 0.040 * s, 0.098 * s), orange)
            for i, dy, k, n, s in ((1, 0.05, 0.86, (0, 0.75, 1), 0.95), (2, 0.035, 0.90, (0, 0.55, 1), 0.85),
                                   (3, 0.03, 0.85, (0, 0.15, 1), 0.70), (4, 0.01, 0.85, (0, -0.15, 1), 0.55))]
    p.sway("Tail", "Body", pivot, [tail] + more)


# --- diver: a mask, a snorkel and a swim ring ---

RUBBER = "#f08a2c"


def swim_ring(p):
    red, white = material("ring", "#e2443f", 0.35), material("ring_white", "#fbf3ec", 0.35)
    lean, count, around = 0.15, 48, 14
    line = []
    for i in range(count):
        a = TAU * (i - 1.5) / count
        z = 0.425 - math.cos(a) * math.tan(lean) * 0.5 - p.body_z
        skin = p.egg(a, level(p.h, z))
        out = unit((skin[0], skin[1], 0))
        line.append(np.array((skin[0], skin[1], z)) + out * 0.066)
    ring = tube("ring", line, 0.112, red, around, 1, closed=True, up=(0, -math.sin(lean), math.cos(lean)))
    paint_faces(ring, white, lambda i: (i // around) // 4 % 2 == 1)
    p.add("Body", ring)


def mask(p):
    """Diving glasses pushed up to the forehead: x across, h up along the leaning glass, o out of it."""
    rubber, glass = material("rubber", RUBBER, 0.4), material("glass", "#8fa9b8", 0.10)
    lean, middle = 0.56, np.array((0, -0.288, 0.268))
    up, out = np.array((0, math.sin(lean), math.cos(lean))), np.array((0, -math.cos(lean), math.sin(lean)))

    def place(x, h, o):
        return middle + np.array((x, 0.70 * x * x, 0)) + up * h + out * o

    def outline(t, k):  # a wide lens with round corners and room for the nose
        c, s = math.cos(t), math.sin(t)
        x = 0.278 * math.copysign(abs(c) ** 0.55, c)
        h = 0.122 * math.copysign(abs(s) ** 0.62, s)
        if s < 0:
            h += 0.074 * math.exp(-(x / 0.075) ** 2)
        return x * (1 + (k - 1) * 0.55), h * k
    rows = ((1.05, -0.110), (1.10, -0.03), (1.22, 0.015), (1.24, 0.050), (1.14, 0.070), (0.96, 0.062), (0.92, 0.030))

    def frame(u, v):
        k, o = rows[round(v * (len(rows) - 1))]
        return place(*outline(TAU * u, k), o)
    p.add("Head", sheet("frame", frame, 48, len(rows) - 1, rubber, closed=True),
          sheet("glass", lambda u, v: place(*(np.array(outline(TAU * u, 0.98)) * max(v, 0.001)), 0.040 + 0.012 * (1 - v * v)), 36, 4, glass, closed=True))
    glint = material("glint", "#dcecf2", 0.2)
    for x, r in ((-0.145, 0.016), (-0.090, 0.008), (0.110, 0.013)):
        p.add("Head", tube("glint", [place(x + k * 0.075, -0.050 + 0.125 * k, 0.050) for k in (0, 0.5, 1)], [r * 0.6, r, r * 0.6], glint, 6, 3, wide=1.0))
    leather = material("strap", "#5a4238", 0.75)
    turns = np.linspace(0.85, TAU - 0.85, 31)

    def strap(a, more=0.0):
        z = 0.145 + 0.090 * math.cos(a)
        return p.at("Head", a, level(p.head_shape[1], z), 0.004 + more)
    p.add("Head", tube("strap", [strap(a) for a in turns], 0.040, leather, 8, 1, wide=0.42))
    for side in (-1, 1):
        p.add("Head", blob("buckle", (0.026, 0.052, 0.050), strap(1.02 * side, 0.008), rubber, rot=(0, 0, 1.02 * side - math.pi / 2), around=12))


def snorkel(p):
    yellow, rubber = material("snorkel", "#f4bf35", 0.35), material("rubber", RUBBER, 0.4)
    line = [(0.225, -0.245, -0.140), (0.310, -0.285, -0.146), (0.378, -0.235, -0.115), (0.420, -0.135, -0.010),
            (0.428, -0.060, 0.140), (0.430, 0.020, 0.330), (0.430, 0.085, 0.510)]
    p.add("Head", tube("snorkel", line, 0.037, yellow, 14, 5, up=(1, 0, 0)))
    end, d = np.array(line[-1]), unit(np.array(line[-1]) - line[-2])
    p.add("Head", tube("lip", [end - d * 0.012, end + d * 0.004], 0.042, yellow, 14, 2, up=(1, 0, 0)),
          blob("hole", (0.029, 0.029, 0.006), end + d * 0.005, material("hole", "#6b4a1e", 0.9), rot=(-0.35, 0, 0)),
          tube("stripe", [end - d * 0.098, end - d * 0.088], 0.0395, material("stripe", "#d99a1f", 0.4), 12, 2, up=(1, 0, 0)))
    clamp = np.array(line[4])
    p.add("Head", tube("clamp", [clamp - d * 0.030, clamp + d * 0.030], 0.049, rubber, 14, 2, up=(1, 0, 0)),
          blob("clip", (0.055, 0.032, 0.026), clamp + (-0.045, 0.01, 0), rubber))
    mouth = p.at("Head", 0.62, level(p.head_shape[1], -0.145), 0.010)
    p.add("Head", blob("mouthpiece", (0.064, 0.052, 0.064), mouth, rubber, rot=(0.15, 0, 0.62), around=16))


def diver(p):
    dark_wings(p)
    swim_ring(p)
    mask(p)
    snorkel(p)


# --- dragon ---

EMERALD, GOLD, HORN = "#387f52", "#f0cf78", "#e3b04a"


def dragon_body(p, a, v, s):
    c = plain(p, EMERALD)
    aa = np.abs(a)
    edge = 1.02 - 0.50 * np.clip((0.24 - v) / 0.24, 0, 1) ** 2 - 0.40 * np.clip((v - 0.58) / 0.42, 0, 1) ** 1.3
    inside = smooth(v - 0.045, 0.03)
    c = lay(c, "#1f5a3b", smooth(edge + 0.045 - aa, 0.05) * inside * 0.8)
    gold = plain(p, GOLD)
    k = p[..., 2] * 2.75 - 0.42 * p[..., 0] ** 2 + 0.35 + 5  # plates: lines that bend down in the middle... up at the sides
    f = k % 1.0  # 0 = the lower edge of a plate
    gold = lay(gold, "#f9e6a4", np.exp(-((f - 0.70) / 0.22) ** 2) * np.exp(-(p[..., 0] / 0.42) ** 2) * 0.75)
    gold = lay(gold, "#d9a748", np.clip(1 - f / 0.30, 0, 1) ** 1.5 * 0.75)
    gold = lay(gold, "#a87527", smooth(0.030 - np.minimum(f, 1 - f), 0.03))
    c = lay(c, gold, smooth(edge - aa, 0.022) * inside)
    return c * (1 - 0.13 * np.clip((0.28 - v) / 0.28, 0, 1))[..., None]


def horns(p):
    gold, groove = material("horn", HORN, 0.32), material("groove", "#a87527", 0.5)
    for side in (-1, 1):
        line = [np.array(q) * (side, 1, 1) for q in ((0.225, 0.060, 0.235), (0.295, 0.080, 0.320), (0.330, 0.115, 0.395), (0.330, 0.160, 0.465), (0.310, 0.200, 0.520))]
        p.add("Head", tube("horn", line, [0.092, 0.080, 0.058, 0.035, 0.006], gold, 14, 5))
        for i, r in ((1, 0.0815), (2, 0.0595), (3, 0.0365)):
            for k in (0.0, 0.5):
                at = line[i] * (1 - k) + line[i + 1] * k if i < 3 or k == 0 else None
                if at is None:
                    continue
                r2 = r * (1 - k) + (0.0595, 0.0365, 0.0365)[i - 1] * k
                d = unit(line[i + 1] - line[i - 1])
                p.add("Head", tube("groove", [at - d * 0.003, at + d * 0.003], r2, groove, 14, 2))


def bat_wing(p, side, tag):
    """A small leather wing in its own plane: o = out from the back, h = up. The game stretches it up and down (a flame): it flutters."""
    green, dark, gold = material("back", EMERALD), material("bone", "#1f6540", 0.6), material("membrane", "#edc566", 0.6)
    wrist = np.array((0.215, 0.340))
    tips = [np.array(q) for q in ((0.760, 0.020), (0.560, -0.065), (0.345, -0.055), (0.130, 0.000), (0.000, 0.040))]
    start = np.array((0.0, 0.040))

    def place(q, y=0.0):
        o, h = q
        turn = 0.36
        bow = 0.16 * o * o - 0.05 * o
        return np.array((side * (o * math.cos(turn) - (bow + y) * math.sin(turn)), o * math.sin(turn) + (bow + y) * math.cos(turn), h))

    def rim(u):  # the lower edge with hollows between the fingers
        k = min(u * 4, 3.9999)
        i, f = int(k), k % 1.0
        q = tips[i] * (1 - f) + tips[i + 1] * f
        return q + (wrist - q) * 0.24 * math.sin(math.pi * f) ** 0.8

    def skin(y):
        def point(u, v):
            q = wrist + (rim(u) - wrist) * max(v, 0.001)
            if u < 0.25:  # the front finger is an arch
                q = q + np.array((0.055, 0.075)) * math.sin(math.pi * v) * (1 - u * 4)
            return place(q, y + 0.012 * math.sin(math.pi * v) * abs(math.sin(math.pi * u * 4)))
        return point
    parts = [sheet("membrane", skin(-0.005), 24, 7, gold), sheet("leather", skin(0.005), 24, 7, green)]
    for i in range(4):
        bend = np.array((0.055, 0.075)) if i == 0 else np.zeros(2)
        line = [wrist + (tips[i] * (1.03 if i < 3 else 1) - wrist) * t + bend * math.sin(math.pi * t) for t in (0, 0.33, 0.66, 1.0)]
        parts.append(tube("finger", [place(q) for q in line], [0.024, 0.019, 0.014, 0.004], dark if i else green, 8, 3, up=(0.3, 1, 0)))
    parts += [tube("arm", [place(start) + (-side * 0.10, -0.15, -0.03)] + [place(q) for q in (start + (0.05, 0.10), start + (0.13, 0.20), wrist)],
                   [0.055, 0.044, 0.034, 0.028], green, 10, 4, up=(0.3, 1, 0)),
              tube("claw", [place(wrist + q) for q in ((0, -0.012), (-0.012, 0.045), (0.010, 0.105))],
                   [0.031, 0.024, 0.003], material("horn", HORN, 0.32), 9, 4, up=(0.3, 1, 0))]
    p.flame("Wing" + tag, "Body", np.array((side * 0.290, 0.385, 1.055 - p.body_z)), parts)


def dragon_tail(p):
    green, gold, horn = material("back", EMERALD), material("plates", "#e5bd60", 0.6), material("horn", HORN, 0.32)
    pivot = np.array((0.0, 0.40, 0.330))
    line = [np.array(q) - pivot for q in ((0.0, 0.26, 0.38), (0.03, 0.45, 0.31), (0.13, 0.62, 0.215), (0.31, 0.74, 0.165),
                                           (0.51, 0.79, 0.200), (0.665, 0.79, 0.300), (0.735, 0.77, 0.415))]
    size = [0.200, 0.195, 0.145, 0.108, 0.078, 0.050, 0.026]
    tail = tube("tail", line, size, green, 18, 4)
    paint_faces(tail, gold, lambda i: 11 <= i % 18 <= 15)
    parts = [tail]
    for i in range(1, 6):
        for k in (0.0, 0.5):
            at = line[i] * (1 - k) + line[i + 1] * k
            r = size[i] * (1 - k) + size[i + 1] * k
            d = unit(line[i + 1] - line[i - 1])
            top = unit(np.cross(np.cross(d, (0, 0, 1)), d))
            if (i > 1 and k == 0) or i == 1 and k or i == 2:
                s = 1.0 - 0.10 * i
                parts.append(spike("spike", at + top * r * 0.92, top - d * 0.25, d, (0.050 * s, 0.032 * s, 0.092 * s), horn))
    end, d = line[-1], unit(np.array((0.12, -0.10, 1.0)))
    side = unit(np.cross(d, (0.45, 1, 0)))
    flat = np.cross(side, d)
    shape = ((0.0, -0.045), (0.55, -0.060), (1.0, -0.055), (0.62, 0.045), (0.0, 0.150))

    def arrow(u, v):  # the outline of an arrow head, thick in the middle
        k = u * 8
        i = int(k) % 8
        a, b = (shape[j] if j <= 4 else (-shape[8 - j][0], shape[8 - j][1]) for j in (i, i + 1))
        q = np.array(a) * (1 - k % 1) + np.array(b) * (k % 1)
        t = (v - 0.5) * math.pi
        wide = max(math.cos(t), 0.001) ** 0.6
        return end + side * q[0] * 0.092 * wide + d * ((q[1] - 0.01) * wide + 0.015) + flat * 0.034 * math.sin(t)
    parts.append(sheet("arrow", arrow, 24, 6, horn, closed=True))
    p.sway("Tail", "Body", pivot - (0, 0, p.body_z), parts)


def dragon(p):
    dark_wings(p)
    horns(p)
    for side, tag in ((-1, "L"), (1, "R")):
        bat_wing(p, side, tag)
    dragon_tail(p)


# --- husky ---

FUR, SNOW, CLOTH = "#83868c", "#fbf5ec", "#3f80c2"


def strands(c, u, w, power=0.05):
    """Fine hairs along w."""
    hair = np.sin(u * 61 + 2.2 * np.sin(w * 9)) * np.sin(u * 37 + 1.3 + 1.7 * np.sin(w * 6 + 1)) * (0.6 + 0.4 * np.sin(w * 23 + u * 7))
    return c * (1 + power * hair)[..., None]


def locks(t, count, size):
    """Pointed locks of fur for the edge of a colour."""
    k = (t * count) % 1.0
    return size * k * (0.65 + 0.35 * np.sin(np.floor(t * count) * 2.3))


def husky_body(p, a, v, s):
    aa = np.abs(a)
    c = strands(plain(p, FUR), a, v)
    c = lay(c, "#686d76", np.clip((0.30 - v) / 0.3, 0, 1) * 0.35)
    edge = 1.06 - 0.36 * np.clip((0.22 - v) / 0.22, 0, 1) ** 2 - 0.32 * np.clip((v - 0.62) / 0.38, 0, 1) ** 1.5
    mask = smooth(edge + locks(2 - v + 0.14 * aa, 13, 0.15) - 0.05 - aa, 0.04) * smooth(v - 0.045, 0.03)
    white = strands(plain(p, SNOW), a, v, 0.018)
    white = lay(white, "#d9d3d2", np.clip((0.32 - v) / 0.32, 0, 1) * 0.6)
    return lay(c, white, mask)


def husky_head(p, a, v, s):
    x, z, front = np.abs(p[..., 0]), p[..., 2], p[..., 1] < 0.16
    c = strands(plain(p, FUR), a, v)
    ragged = locks(z + 2 + 0.75 * x, 7, 0.10)
    white = np.maximum(oval(x, z, 0.385, 0.20, 0.285, 0.36, 0.03), oval(x, z, 0.0, -0.46, 0.80, 0.55, 0.03))
    white = np.maximum(white, oval(x - ragged, z, 0.52, -0.22, 0.29, 0.36, 0.03))
    white = np.maximum(white, oval(x, z, 0.30, 0.50, 0.165, 0.15, 0.03))
    white = np.maximum(white, smooth(0.050 * np.clip((z - 0.40) / 0.2, 0, 1) * np.clip((0.86 - z) / 0.25, 0, 1) - x, 0.02))
    c = lay(c, strands(plain(p, SNOW), a, v, 0.015), white * front)
    dark = smooth(0.14 - x - 0.06 * np.abs(z - 0.3), 0.05) * smooth(z - 0.05, 0.1) * smooth(0.5 - z, 0.3)
    c = lay(c, "#6b7079", dark * front * (1 - white) * 0.6)
    return lay(c, "#f5b8ae", oval(x, z, 0.66, -0.14, 0.13, 0.08, 0.14) * front * 0.45)


def ice_eyes(p):
    e = p.s["eye"]
    for side, tag in ((-1, "L"), (1, "R")):
        turn = p.s["eye_at"][0] * side
        c, n = math.cos(turn), math.sin(turn)

        def disc(name, w, h, at, mat, thick):
            x, y, z = (k * e for k in at)
            return blob(name, (w * e, thick * e, h * e), (x * c + y * n, x * n - y * c, z), mat, rot=(0, 0, turn), around=16, rings=8)
        dark = material("eye", "#15110f", 0.12)
        new_shape(p, "Eye" + tag, [
            disc("line", 1.42, 1.56, (0, -0.10, 0), material("line", "#3a3840"), 0.35), disc("white", 1.31, 1.44, (0, 0, 0), material("white", "#ffffff", 0.3), 0.35),
            disc("ring", 1.06, 1.20, (-0.06 * side, 0.14, 0), material("ring", "#1f5f9e", 0.2), 0.32),
            disc("ice", 0.94, 1.07, (-0.06 * side, 0.20, 0), material("ice", "#62b3e4", 0.15), 0.32),
            disc("glow", 0.60, 0.36, (-0.06 * side, 0.30, -0.56), material("glow", "#a5e0ff", 0.15), 0.21),
            disc("pupil", 0.55, 0.66, (-0.06 * side, 0.32, 0.04), dark, 0.26),
            disc("shine", 0.32, 0.35, (-0.32, 0.52, 0.46), material("shine", "#ffffff", 0.2), 0.10),
            disc("shine", 0.14, 0.15, (0.30, 0.54, -0.36), material("shine", "#ffffff", 0.2), 0.08)])


def snout(p):
    """The muzzle of a dog instead of the beak; the lower jaw stays the moving part."""
    for o in [o for o in p.on["Head"] if o.name.split(".")[0] in ("beak", "mouth")]:
        p.on["Head"].remove(o)
        bpy.data.objects.remove(o)
    white, ink = material("snout", SNOW), material("ink", "#3b3437", 0.6)
    black = material("nose", "#26222a", 0.18)
    middle, size = np.array((0, -0.375, -0.050)), np.array((0.152, 0.165, 0.096))

    def muzzle(a, h, out=1.0):  # a = angle from the front, h = -1..1; narrower in front
        r = math.sqrt(max(0.0, 1 - h * h))
        y = -math.cos(a) * r
        return middle + np.array((math.sin(a) * r * (1 - 0.20 * max(0.0, -y) + 0.25 * max(0.0, y + 0.3)), y, h)) * size * out
    p.add("Head", sheet("snout", lambda u, v: muzzle(TAU * u, -math.cos(math.pi * min(0.999, max(0.001, v)))), 24, 12, white, closed=True),
          blob("bridge", (0.066, 0.165, 0.060), (0, -0.375, 0.035), white, rot=(0.24, 0, 0), around=14),
          blob("nose", (0.060, 0.046, 0.044), (0, -0.528, 0.012), black, rot=(-0.15, 0, 0), around=16, rings=10),
          blob("glint", (0.020, 0.008, 0.010), (-0.016, -0.562, 0.038), material("shine", "#ffffff", 0.2), rot=(-0.6, 0, 0), around=8, rings=6),
          tube("lip", [(0, -0.548, -0.020), (0, -0.541, -0.050), (0, -0.526, -0.076)], 0.0060, ink, 6, 3, up=(1, 0, 0)))
    for side in (-1, 1):  # a smile under the nose up to the cheeks
        line = [muzzle(side * a, h, 1.012) for a, h in ((0.0, -0.36), (0.22, -0.56), (0.50, -0.60), (0.82, -0.44), (1.12, -0.12), (1.26, 0.12))]
        p.add("Head", tube("smile", line, [0.0065, 0.0075, 0.0075, 0.0070, 0.0065, 0.0040], ink, 6, 4))
    p.add("Head", blob("throat", (0.098, 0.105, 0.030), (0, -0.385, -0.092), material("mouth", "#7d2430"), around=16))
    root = np.array((0, -0.300, -0.095))
    jaw = blob("jaw", (0.104, 0.135, 0.044), np.array((0, -0.375, -0.125)) - root, white, taper=0.12, around=18, rings=10)
    new_shape(p, "Jaw", [jaw, blob("gum", (0.088, 0.112, 0.016), np.array((0, -0.378, -0.092)) - root, material("mouth", "#7d2430"), around=14),
                         blob("tongue", (0.052, 0.092, 0.017), np.array((0, -0.392, -0.082)) - root, material("tongue", "#f0707a"), around=12)])
    p.parts["Jaw"].location = root


def ears(p):
    grey, pink, snow = material("back", FUR), material("ear", "#e9c3b8", 0.9), material("ear_hair", SNOW)  # goes away under hats
    for side in (-1, 1):
        base = np.array((side * 0.235, 0.015, 0.235))
        up = unit((side * 0.16, 0.05, 1.0))
        look = unit((side * 0.72, -1.0, 0.0))
        wide = np.cross(look, up) * side
        wide = wide if wide[0] * side > 0 else -wide

        def ear(u, v, k=1.0, hollow=0.0, high=0.310):
            a = TAU * u
            w = 0.128 * max(0.0, 1 - v ** 1.75) ** 0.80 * k + 0.003
            deep = math.sin(a) * w * 0.52
            if deep > 0:  # the front is hollow
                deep *= 0.30
            return base + wide * (math.cos(a) * w + 0.012 * v) + look * (deep + hollow) + up * (v * high)
        p.add("Head", sheet("ear", ear, 16, 10, grey, closed=True, caps=True),
              sheet("inside", lambda u, v: ear(u, v, 0.68, 0.008, 0.265) + up * 0.0, 14, 8, pink, closed=True, caps=True))
        for i, x in enumerate((-0.045, 0.0, 0.042)):
            p.add("Head", blob("hair", (0.026, 0.016, 0.075 - 0.012 * (i == 1)), base + wide * x + look * 0.034 + up * (0.075 + 0.012 * (i == 0)), snow,
                               rot=(0.06, x * 7 + side * 0.12, 0), taper=0.92, axis=2, around=8, rings=6))
        teeth = 5

        def cheek(u, v, side=side):  # a layer of longer fur from the cheek to the back, with a jagged edge
            a = 1.05 + 1.55 * u
            k = min(1.0, 4 * u, 4 * (1 - u)) ** 0.7
            t = (u * teeth) % 1.0
            tooth = (t / 0.72 if t < 0.72 else (1 - t) / 0.28) * k
            return p.at("Head", side * a, 0.56 - v * (0.13 + 0.16 * tooth), 0.004 + v * v * (0.006 + 0.062 * tooth) - 0.008 * (1 - k))
        p.add("Head", sheet("cheek", cheek, teeth * 7, 5, grey))
    for x, lean, long in ((-0.038, -0.85, 0.070), (0.0, -0.25, 0.076), (0.034, 0.40, 0.064)):
        p.add("Head", blob("tuft", (0.044, 0.036, long), (x, -0.02, p.hr * 0.955), grey, rot=(-0.10, lean, 0), taper=0.78, axis=2, around=10))


def bandana(p):
    cloth, shade = material("cloth", CLOTH, 0.8), material("cloth_dark", "#3067a4", 0.85)
    r_head, h_head, pear, full, _ = p.head_shape

    def high(a):
        return 0.860 + 0.050 * (1 - math.cos(a)) / 2

    def skin(a, z, out):
        """On whatever is further out at this height above the ground: the body or the head."""
        q = p.at("Body", a, level(p.h, z - p.body_z))
        flat = math.hypot(q[0], q[1])
        d = (z - p.s["head_z"]) / h_head
        if abs(d) < 1:
            head = egg_radius(math.acos(-d), r_head, pear, full) * math.hypot(math.sin(a), 0.92 * math.cos(a))
            flat = max(flat, head)
        w = unit((math.sin(a), -math.cos(a) * 0.92, 0))
        return np.array((0, 0, z - p.body_z)) + w * (flat + out)
    around = np.linspace(0, TAU, 28, endpoint=False)
    p.add("Body", tube("roll", [skin(a, high(a), 0.010) for a in around], 0.054, cloth, 10, 2, closed=True, wide=0.72),
          tube("crease", [skin(a, high(a) + 0.004 + 0.010 * math.sin(3 * a), 0.050) for a in around], 0.0055, shade, 5, 2, closed=True),
          tube("crease", [skin(a, high(a) - 0.024 + 0.006 * math.sin(2 * a + 1), 0.045) for a in around], 0.0045, shade, 5, 2, closed=True))
    last = 1.18

    def flap(u, v, out=0.020):
        a = (u * 2 - 1) * last
        k = 1 - abs(u * 2 - 1)
        long = 0.010 + 0.300 * k ** 0.92
        fold = 0.010 * math.sin(v * 7 + abs(a) * 5) * k * (1 - v)
        return skin(a * (1 - 0.25 * v * k), high(a) - 0.01 - long * v, out + 0.012 * math.sin(math.pi * v) + fold)
    p.add("Body", sheet("flap", flap, 32, 9, cloth), tube("hem", [flap(i / 32, 1.0, 0.014) for i in range(33)], 0.0100, cloth, 7, 1, up=(0, 1, 0)))
    for s in (-1, 1):
        p.add("Body", tube("crease", [flap(0.5 + s * u, v, 0.022) for u, v in ((0.36, 0.25), (0.25, 0.30), (0.12, 0.42), (0.03, 0.50))],
                           [0.003, 0.006, 0.005, 0.002], shade, 5, 4))
    knot = skin(math.pi, high(math.pi), 0.040)

    def end(side, long, lean):
        way = np.array((side * math.sin(lean), 0.42, -math.cos(lean)))
        across = np.array((math.cos(lean), 0, side * math.sin(lean)))

        def leaf(u, v):
            a = TAU * u
            w = 0.066 * math.sin(math.pi * min(0.985, 0.10 + 0.90 * v)) ** 0.75 + 0.004
            bow = 0.012 * math.sin(a) + 0.030 * math.sin(math.pi * v) - 0.018 * (math.cos(a) * w / 0.075) ** 2
            return way * v * long + across * math.cos(a) * w + np.array((0, 1, 0)) * bow
        return sheet("end", leaf, 12, 9, cloth, closed=True, caps=True)
    p.add("Body", blob("knot", (0.058, 0.046, 0.052), knot, cloth),
          tube("crease", [knot + (0.012 * k, 0.047, 0.036 * k) for k in (-1, 0, 1)], 0.005, shade, 5, 3, up=(1, 0, 0)))
    p.sway("Knot", "Body", knot + (0, 0.012, -0.010), [end(-1, 0.250, 1.10), end(1, 0.240, 0.98)])


def curled_tail(p):
    grey, white = material("back", FUR), material("snout", SNOW)
    turn = 0.72  # its plane: between the back and the left side, to be seen from both
    ahead, normal = np.array((math.sin(turn), math.cos(turn), 0)), np.array((math.cos(turn), -math.sin(turn), 0))
    flat = ((-0.10, 0.02), (0.08, -0.010), (0.230, 0.040), (0.325, 0.165), (0.315, 0.315), (0.205, 0.410), (0.075, 0.390), (0.015, 0.290), (0.070, 0.215), (0.130, 0.235))
    size = (0.072, 0.082, 0.098, 0.108, 0.108, 0.099, 0.084, 0.063, 0.042, 0.012)
    line = [(ahead * s + np.array((0, 0, z))) * 0.93 for s, z in flat]
    middle = ahead * 0.145 + np.array((0, 0, 0.210))
    around, steps = 16, 6
    tail = tube("tail", line, size, grey, around, steps, up=normal)
    xyz = np.array([v.co for v in tail.data.vertices]).reshape(-1, around, 3)

    def white_fur(index):  # the outer side and the tip, the locks below hide the edge
        ring, side = divmod(index, around)
        t = ring / (steps * (len(line) - 1))
        center = xyz[ring].mean(axis=0)
        k = float(np.dot(unit((xyz[ring, side] + xyz[ring, (side + 1) % around]) / 2 - center), unit(center - middle)))
        return t > 0.80 or (t > 0.13 and k > 0.15)
    paint_faces(tail, white, white_fur)
    parts = [tail]
    for n in range(10):  # soft locks along the outer edge, all combed the same way
        t = 1.35 + n * 0.52
        k = int(t)
        q, d = line[k] * (1 - t % 1) + line[k + 1] * (t % 1), unit(line[k + 1] - line[k])
        r = size[k] * (1 - t % 1) + size[k + 1] * (t % 1)
        o = unit(np.cross(d, normal))
        o = o if np.dot(o, q - middle) > 0 else -o
        parts.append(tube("lock", [q + o * r * 0.45 - d * 0.05, q + o * r * 0.80 + d * 0.02, q + o * r * 1.02 + d * 0.085, q + o * (r * 1.02 + 0.022) + d * 0.140],
                          [r * 0.50, r * 0.46, r * 0.26, 0.003], white, 8, 3, wide=0.8, up=normal))
    p.sway("Tail", "Body", p.at("Body", math.pi, 0.215, -0.02), parts)


def husky(p):
    dark_wings(p)
    ice_eyes(p)
    snout(p)
    ears(p)
    bandana(p)
    curled_tail(p)


SPECIES = {
    "dino": dict(body=(0.335, 0.345, 0.17), full=0.78, head=0.312, head_z=0.850, top=1.30, back=GREEN, belly=LIME, under="#669a4a", leg=GREEN,
                 cap="#3a4358", face="#fbf1e2", eye=0.050, eye_at=(0.46, 0.530), beak=(0.095, 0.125, 0.070), beak_at=0.435, foot=0.82, wing=0.43, wing_wide=0.108, wing_out=0.86, tail_long=0.06,
                 paint_body=dino_body, paint_head=clear_face, dress=dino),
    "diver": dict(body=(0.445, 0.44, 0.20), full=0.74, head=0.385, head_z=1.070, top=1.60, back="#434a5b", belly="#f8eedb", eye=0.064, beak=(0.118, 0.155, 0.084),
                  wing=0.57, wing_wide=0.125, wing_out=0.98, tail_long=0.17, paint_body=belly_and_back, paint_head=clear_face, dress=diver),
    "dragon": dict(body=(0.550, 0.560, 0.15), full=0.74, head=0.430, head_z=1.390, top=1.98, back=EMERALD, belly=GOLD, under="#eadfc6", leg=EMERALD, face="#fbf3df",
                   eye=0.070, iris="#2c6450", beak=(0.128, 0.170, 0.092), foot=1.22, wing=0.68, wing_wide=0.150, wing_out=0.80, tail_long=0.05,
                   paint_body=dragon_body, paint_head=clear_face, dress=dragon),
    "husky": dict(body=(0.435, 0.465, 0.16), full=0.72, head=0.410, head_z=1.115, top=1.64, back=FUR, belly=SNOW, under="#e6dfdc", leg=SNOW,
                  eye=0.061, eye_at=(0.43, 0.575), beak=(0.120, 0.150, 0.070), beak_at=0.46, foot=1.05, wing=0.58, wing_wide=0.130, wing_out=0.82, tail_long=0.05,
                  paint_body=husky_body, paint_head=husky_head, dress=husky),
}
