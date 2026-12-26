"""The warm beach (docs/references/island_3.jpg): sand melted into the snow, two palms with a hammock, an umbrella with a towel,
a log, a sandcastle, a coconut and a small crab."""
import math

import numpy as np

from place_base import Land, beam, blob, box, ease, material, tube, turned
from shapes import _object, sheet

HAMMOCK = ((-2.95, -0.95, 1.72), (0.42, -2.42, 1.86))  # where it is tied: x, z, height
TOWEL = (1.95, 0.48, -0.16)
CASTLE = (0.25, 0.55)


def sand(x, z):
    """How much sand, 0..1: a wavy patch."""
    a = np.arctan2((z + 0.55) / 2.55, (x + 0.1) / 3.55)
    r = np.hypot((x + 0.1) / 3.55, (z + 0.55) / 2.55)
    return ease((1.0 + 0.07 * np.sin(3 * a + 0.5) + 0.05 * np.sin(5 * a + 2.0) - r) / 0.15)


def trunk(points, mat, dark):
    """A palm grows in rings, each wider at its top."""
    out = []
    p = [np.array(q, float) for q in points]
    line = [p[0] * (1 - t) ** 2 + 2 * p[1] * t * (1 - t) + p[2] * t * t for t in np.linspace(0, 1, 9)]
    for i, (a, b) in enumerate(zip(line, line[1:])):
        r = 0.25 - 0.013 * i
        out.append(beam(a - (b - a) * 0.08, b, r * 0.90, mat if i % 2 else dark, 9, r))
    return out, line


def leaf(top, angle, long, droop, mats, rise=0.5):
    """A big palm leaf with a notched edge, folded along the middle."""
    n = 6
    c, s = math.cos(angle), math.sin(angle)
    verts, faces, colors = [], [], []

    def spine(t):
        return long * t * (1 - 0.12 * t), rise * math.sin(t * math.pi * 0.6) - droop * t ** 2.2
    for i in range(n):
        base = len(verts)
        for t, k in ((i / n, 0.72), ((i + 0.84) / n, 1.12), ((i + 0.98) / n, 0.72)):
            d, h = spine(t)
            w = 0.40 * long / 1.6 * math.sin(math.pi * (0.13 + 0.87 * min(t, 1)) ** 0.85) * k + 0.015
            for side in (-1, 0, 1):
                back = -0.02 if side else 0.0
                verts.append((top[0] + c * (d + back) - s * w * side, top[1] + s * (d + back) + c * w * side, top[2] + h - (0.42 * w if side else 0.0)))
        for j in (0, 1):
            q = base + j * 3
            faces += [(q, q + 3, q + 4, q + 1), (q + 1, q + 4, q + 5, q + 2)]
            colors += [0, 1]
    count = len(verts)
    verts += verts
    faces += [tuple(count + k for k in reversed(f)) for f in faces]
    colors += [2] * len(colors)
    o = _object("leaf", verts, faces, mats[0])
    for m in mats[1:]:
        o.data.materials.append(m)
    for p, k in zip(o.data.polygons, colors):
        p.material_index = k
        p.use_smooth = False
    # the upper side has to look up
    if o.data.polygons[0].normal.z < 0:
        o.data.flip_normals()
    return o


def palm(land, name, foot, bend, top, long, seed):
    bark, dark = material("bark", "#b98350", 0.85), material("bark2", "#a5703f", 0.85)
    greens = [[material("leaf%d" % i, c, 0.6) for i, c in enumerate(cs, k)] for k, cs in ((0, ("#8bdc5e", "#6bcb4e", "#3f9c42")), (3, ("#58b548", "#43a03c", "#2f8437")))]
    rng = np.random.default_rng(seed)
    a, b, c = land.at(*foot, -0.15), land.at(*bend[:2], bend[2]), land.at(*top[:2], top[2])
    _, line = trunk((a, b, c), bark, dark)
    head = line[-1] + np.array((0, 0, 0.02))
    crown = [blob("heart", (0.22, 0.22, 0.20), head, greens[1][1], around=8, rings=6)]
    for i in range(8):
        w = math.tau * i / 8 + rng.uniform(-0.15, 0.15) + 0.2
        low = i % 2
        crown.append(leaf(head + np.array((0, 0, 0.10)), w, long * rng.uniform(0.92, 1.08), 1.25 if low else 0.80, greens[low], 0.36 if low else 0.62))
    nut = material("nut", "#7a4a26", 0.7)
    for w in (-2.4, -0.75):
        crown.append(blob("nut", (0.17, 0.17, 0.18), head + np.array((0.24 * math.cos(w), 0.24 * math.sin(w), -0.17)), nut, around=10, rings=7))
    land.part(name, crown, tuple(head))
    for i in range(7):  # grass at the foot
        w = math.tau * i / 7 + rng.uniform(-0.2, 0.2)
        p = np.array(land.at(foot[0] + 0.22 * math.cos(w), foot[1] - 0.22 * math.sin(w), -0.03))
        beam(p, p + np.array((0.22 * math.cos(w), 0.22 * math.sin(w), rng.uniform(0.24, 0.42))), 0.07, greens[0][1], 4, 0.006)
    land.block(foot[0], foot[1], 0.3)
    return head


def hammock(land):
    cloth, stripe = material("cloth", "#f8ecd2", 0.85), material("stripe", "#f2a65a", 0.85)
    a, b = (np.array(land.at(x, z, h)) for x, z, h in HAMMOCK)
    along = b - a
    side = np.cross(along, (0, 0, 1.0))
    side /= np.linalg.norm(side)
    low = 1.02

    def middle(t):
        return a + along * t - np.array((0, 0, low * 4 * t * (1 - t)))
    t0, t1 = 0.215, 0.785

    def canvas(u, v):
        t = t0 + (t1 - t0) * v
        w = (2 * u - 1)
        return middle(t) + side * w * 0.50 + np.array((0, 0, 0.26 * w * w * (1 - 0.6 * abs(2 * v - 1) ** 3)))
    o = sheet("canvas", canvas, 8, 14, cloth, both=True)
    o.data.materials.append(stripe)
    for p in o.data.polygons:
        p.material_index = 1 if (p.index % (8 * 14)) // 8 % 4 == 1 else 0
    things = [o]
    for t, end, knot in ((t0, a, 0.02), (t1, b, 0.98)):
        bar = [middle(t) + side * w + np.array((0, 0, 0.12)) for w in (-0.56, 0.56)]
        things.append(beam(bar[0], bar[1], 0.045, land.wood, 6))
        for w in (-0.48, -0.16, 0.16, 0.48):
            things.append(beam(middle(t) + side * w + np.array((0, 0, 0.12)), end, 0.020, land.rope, 4))
        for h in (-0.05, 0.04):  # tied round the trunk
            ring = [end + np.array((0.25 * math.cos(w), 0.25 * math.sin(w), h)) for w in np.linspace(0, math.tau, 8, endpoint=False)]
            tube("knot", ring, 0.042, land.rope, around=5, steps=1, closed=True)
    pivot = (a + b) / 2
    land.part("Hammock", things, tuple(pivot))
    bottom = middle(0.5) - pivot
    land.points["tie0"] = [round(float(a[0]), 3), round(float(a[2]), 3), round(float(-a[1]), 3)]
    land.points["tie1"] = [round(float(b[0]), 3), round(float(b[2]), 3), round(float(-b[1]), 3)]
    land.points["lying"] = [0, round(float(bottom[2]), 3), 0]


def umbrella(land):
    red, white, pole = material("red", "#e8463c", 0.6), material("white", "#fdf6ea", 0.6), material("pole", "#c9ced6", 0.5)
    foot = np.array(land.at(2.75, -1.05, -0.1))
    lean = np.array((-0.20, -0.16, 1.0))
    lean /= np.linalg.norm(lean)
    x = np.cross((0, 1.0, 0), lean)
    x /= np.linalg.norm(x)
    y = np.cross(lean, x)
    top = foot + lean * 2.75

    def roof(u, v):
        w = math.tau * u
        k = 3 * 8 * u % 3
        dent = min(k, 3 - k) / 1.5  # 0 at the ribs
        r = 1.42 * math.sin(v * 1.45) * (1 - 0.03 * dent)
        h = -0.62 * (1 - math.cos(v * 1.45)) * 1.12 - 0.09 * dent * v ** 4
        if v > 0.99:
            h -= 0.09 * dent + 0.05
        return top + (x * math.cos(w) + y * math.sin(w)) * r + lean * h
    o = sheet("roof", roof, 24, 6, red, closed=True)
    # closed sheets are turned to the outside; the inner side is added by hand
    verts = [tuple(v.co) for v in o.data.vertices]
    faces = [tuple(reversed(p.vertices)) for p in o.data.polygons]
    lower = _object("lining", verts, faces, red)
    for part in (o, lower):
        part.data.materials.append(white)
        for p in part.data.polygons:
            p.material_index = (p.index % 24) // 3 % 2
    things = [o, lower, beam(foot, top, 0.05, pole, 8), blob("tip", (0.07, 0.07, 0.09), top + lean * 0.05, red, around=8, rings=6)]
    land.part("Umbrella", things, tuple(foot))
    land.block(2.75, -1.05, 0.15)


def towel(land):
    x, z, turn = TOWEL
    at = land.at(x, z, 0.02)
    blue, white = material("towel", "#48a9e0", 0.9), material("white", "#fdf6ea", 0.6)
    c, s = math.cos(turn), math.sin(turn)
    for i in range(7):
        d = (i - 3) * 0.27
        box((at[0] - s * d, at[1] + c * d, at[2]), (1.12, 0.272, 0.05), white if i % 2 else blue, turn, bevel=0.0)
    land.mark("towel", x, z, 0.05)
    land.block_box(x, z, 0.9, 1.6, turn)


def castle(land):
    dry, wet = material("dry", "#eec274", 0.9), material("wet", "#dda958", 0.9)
    at = land.at(*CASTLE, -0.02)
    things = [turned("base", [(0.60, 0.0), (0.56, 0.30), (0.50, 0.32)], at, wet, 14),
              turned("tower", [(0.33, 0.3), (0.29, 0.78), (0.35, 0.80), (0.35, 0.90), (0.25, 0.90)], at, dry, 12)]
    for i in range(6):
        w = math.tau * i / 6
        things.append(box((at[0] + 0.29 * math.cos(w), at[1] + 0.29 * math.sin(w), at[2] + 0.94), (0.12, 0.10, 0.11), dry, w, bevel=0))
    for w in (0.6, 2.2, 3.9, 5.4):
        p = (at[0] + 0.45 * math.cos(w), at[1] + 0.45 * math.sin(w), at[2])
        things.append(turned("small", [(0.17, 0.0), (0.14, 0.50), (0.17, 0.50), (0.01, 0.74)], p, dry if w > 3 else wet, 9))
    things.append(blob("gate", (0.12, 0.05, 0.17), (at[0], at[1] - 0.56, at[2] + 0.13), material("hole", "#8a5c2c", 0.9), around=8, rings=6))
    things.append(beam((at[0], at[1], at[2] + 0.85), (at[0], at[1], at[2] + 1.42), 0.022, material("bark", "#a9713f", 0.85), 5))
    flag = [(at[0] + 0.02, at[1], at[2] + 1.42), (at[0] + 0.02, at[1], at[2] + 1.16), (at[0] + 0.34, at[1], at[2] + 1.29)]
    things.append(_object("flag", flag + flag, [(0, 1, 2), (5, 4, 3)], material("red", "#e8463c", 0.6)))
    land.part("Castle", things, at)
    land.mark("castle", *CASTLE)
    land.block(*CASTLE, 0.45)


def log(land):
    bark, dark, cut = material("log", "#9c6b41", 0.9), material("log2", "#80522e", 0.9), material("cut", "#e0b57c", 0.9)
    a, b = np.array(land.at(-2.0, 1.02, 0.24)), np.array(land.at(-0.72, 1.30, 0.24))
    beam(a, b, 0.29, bark, 12, 0.26)
    d = (b - a) / np.linalg.norm(b - a)
    for end, way, r in ((a, -d, 0.23), (b, d, 0.21)):
        beam(end, end + way * 0.012, r, cut, 12)
        beam(end, end + way * 0.018, r * 0.62, bark, 12)
        beam(end, end + way * 0.024, r * 0.45, cut, 12)
    for k, h in ((0.25, 0.9), (0.6, 0.35), (0.75, 1.15)):  # stripes of the bark
        up = np.array((0.0, -math.cos(h), math.sin(h)))
        p = a + (b - a) * k + up * 0.268
        beam(p - d * 0.24, p + d * 0.24, 0.024, dark, 4)
    beam(a + (b - a) * 0.38 + (0, 0, 0.15), a + (b - a) * 0.30 + (0, -0.05, 0.55), 0.085, bark, 7, 0.055)
    beam(a + (b - a) * 0.66 + (0, -0.1, 0.1), a + (b - a) * 0.74 + (0, -0.42, 0.24), 0.065, dark, 6, 0.04)
    land.block_box(-1.36, 1.16, 1.45, 0.5, -0.2)


def crab(land):
    red, light = material("crab", "#f0603c", 0.6), material("crab2", "#ff8a5c", 0.6)
    white, black = material("eye", "#ffffff", 0.6), material("pupil", "#22252e", 0.5)
    x, y, h = land.at(-0.6, -0.4)
    things = [blob("shell", (0.19, 0.15, 0.11), (x, y, h + 0.15), red, around=12, rings=7), blob("belly", (0.14, 0.10, 0.06), (x, y - 0.06, h + 0.11), light, around=8, rings=5)]
    for s in (-1, 1):
        things += [beam((x + s * 0.06, y - 0.08, h + 0.22), (x + s * 0.07, y - 0.10, h + 0.32), 0.016, red, 5), blob("eye", (0.05, 0.05, 0.055), (x + s * 0.07, y - 0.10, h + 0.34), white, around=8, rings=6),
                   blob("pupil", (0.026, 0.02, 0.03), (x + s * 0.068, y - 0.143, h + 0.345), black, around=6, rings=4),
                   beam((x + s * 0.15, y - 0.05, h + 0.15), (x + s * 0.28, y - 0.10, h + 0.24), 0.028, red, 5), blob("claw", (0.075, 0.055, 0.085), (x + s * 0.30, y - 0.11, h + 0.30), light, rot=(0, 0.4 * s, 0), around=8, rings=6)]
        for k in range(3):
            things.append(beam((x + s * 0.15, y - 0.05 + 0.06 * k, h + 0.12), (x + s * 0.29, y - 0.08 + 0.09 * k, h + 0.0), 0.02, red, 4, 0.01))
    land.part("Crab", things, (x, y, h))


def build():
    def shape(x, z, h):
        k = sand(x, z)
        return h * (1 - k) + (0.25 + 0.012 * np.sin(x * 5 + np.sin(z * 3))) * k

    def paint(x, z):
        k = sand(x, z)
        wide = ease(sand(x * 0.965, z * 0.955 - 0.02) * 1.6)
        dark = ease((np.sin(x * 2.1 + 1.3) * np.sin(z * 2.7 + 0.4) - 0.2) / 0.7)
        return [(wide * 0.55, "#efdcae"), (k, "#f2cd85"), (k * dark * 0.45, "#e6b96a")]
    land = Land("beach", shape=shape, paint=paint)
    palm(land, "Crown0", (-2.72, -0.85), (-2.95, -0.95, 1.7), (-3.15, -1.05, 3.05), 1.80, 1)
    palm(land, "Crown1", (0.22, -2.36), (0.42, -2.42, 1.9), (0.72, -2.50, 3.75), 1.88, 2)
    nut = land.at(-3.00, -0.60, 2.66)
    dark = material("nut2", "#5d3517", 0.7)
    face = [blob("dot", (0.026, 0.02, 0.03), (nut[0] + dx, nut[1] - 0.185, nut[2] + dz), dark, around=6, rings=4) for dx, dz in ((-0.05, 0.05), (0.05, 0.05), (0.0, -0.03))]
    land.part("Coconut", [blob("nut", (0.19, 0.19, 0.20), nut, material("nut", "#7a4a26", 0.7), around=14, rings=10)] + face, nut)
    hammock(land)
    land.block_box(-1.26, -1.68, 2.4, 0.5, 0.411)
    umbrella(land)
    towel(land)
    castle(land)
    log(land)
    crab(land)
    # a bucket with a spade, a star and shells
    p = land.at(1.02, 0.98)
    turned("bucket", [(0.13, 0.0), (0.18, 0.27), (0.195, 0.27), (0.195, 0.31), (0.16, 0.31), (0.14, 0.2)], p, material("bucket", "#3f9be0", 0.5), 12)
    blob("sand", (0.16, 0.16, 0.06), (p[0], p[1], p[2] + 0.26), material("dry", "#eec274", 0.9), around=10, rings=5)
    beam((p[0] + 0.04, p[1], p[2] + 0.2), (p[0] + 0.15, p[1], p[2] + 0.62), 0.025, material("red", "#e8463c", 0.6), 5)
    blob("grip", (0.07, 0.03, 0.035), (p[0] + 0.155, p[1], p[2] + 0.63), material("red", "#e8463c", 0.6), around=8, rings=4)
    star = land.at(-0.35, -1.0, 0.025)
    v = [(star[0], star[1], star[2] + 0.05)] + [(star[0] + (0.17 if i % 2 == 0 else 0.07) * math.cos(math.tau * i / 10), star[1] + (0.17 if i % 2 == 0 else 0.07) * math.sin(math.tau * i / 10), star[2]) for i in range(10)]
    _object("star", v, [(0, 1 + i, 1 + (i + 1) % 10) for i in range(10)], material("star", "#ff8f6b", 0.7))
    for x, z, c in ((2.75, 0.95, "#fbdcd8"), (-2.55, 0.35, "#fff2dc"), (0.95, -1.35, "#fbdcd8"), (-0.1, 1.35, "#fff2dc")):
        blob("shell", (0.09, 0.07, 0.045), land.at(x, z, 0.02), material("shell" + c, c, 0.7), rot=(0, 0, x * 3), taper=0.5, around=8, rings=5)
    land.mark("nutter", -2.35, 0.30)
    land.finish(care=(0.4, 2.6), tap=(-0.2, -0.8, 1.6, 2.9))
