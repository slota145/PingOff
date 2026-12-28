"""Festive looks of the snow launchers from the snowy trail (picture: docs/references/trail_outfits.jpg). One shared toy body, held like the launchers of
floe_toys.py: the origin is at the wing, the front is -Y; every look then gets its own skin and something big on top, because the player sees it from behind.
Usage: tools/blender/build.sh "floe_outfits.py [name ...]" """
import math
import os
import random
import sys

import numpy as np
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from floe_kit import build  # noqa: E402
from floe_toys import BLACK, TAU, WHITE, ahead, ball, brick, finish, put, ring, skin, spin  # noqa: E402
from shapes import _object, blob, sheet, tube  # noqa: E402
from slide_kit import M, SNOW  # noqa: E402

AROUND = 16
BACK, HIGH = 0.03, 0.08  # where the round body begins and how high its axis lies
BULB = [(0.04, -0.03), (0.115, -0.018), (0.175, 0.035), (0.21, 0.11), (0.222, 0.19), (0.212, 0.28), (0.195, 0.33)]
BARREL = [(0.182, 0.36), (0.182, 0.61)]
KNOB = [(0.0, -0.225), (0.062, -0.218), (0.095, -0.190), (0.100, -0.160), (0.085, -0.125), (0.038, -0.112)]
STUD = ("stud", "#f0b63c")
BRASS, DEEPBRASS = ("brass", "#e2a73c"), ("deepbrass", "#a86f22")
CLOUDY = ("cloudy", "#dcebfa")


def radius(d):
    """Radius of the body d metres in front of its back."""
    line = BULB + [(0.185, 0.35)] + BARREL
    return float(np.interp(d, [p[1] for p in line], [p[0] for p in line]))


def on(u, d, lift=0.0):
    """A place on the body: u all around (0 = the right side of the picture's viewer, 0.25 = top), d forward."""
    r = radius(d) + lift
    return r * math.cos(TAU * u), BACK - d, HIGH + r * math.sin(TAU * u)


def shell(stripes, rows, lift=0.0):
    """The skin of a part of the body: rows = the distances; borders of the stripes are functions of the distance."""
    far = lambda v: rows[min(len(rows) - 1, round(v * (len(rows) - 1)))]  # noqa: E731
    bent = [((lambda v, a=a: a(far(v))) if callable(a) else a, (lambda v, b=b: b(far(v))) if callable(b) else b, n, c) for a, b, n, c in stripes]
    return skin(lambda u, v: on(u, far(v), lift), bent, len(rows) - 1)


BULB_ROWS = [p[1] for p in BULB]
BARREL_ROWS = [0.355, 0.42, 0.48, 0.54, 0.61]


def body(knob, neck, bulb, collar, barrel, mouth, hole, handle, panel, guard, trigger, sight, stud=STUD, foot=None):
    """The launcher itself. bulb, collar, barrel, mouth: a colour, or None when the look brings its own."""
    at = (0, BACK, HIGH)
    parts = []
    if knob:
        parts.append(ahead(spin([(knob, list(KNOB))], 12), at))
    parts.append(ahead(spin([(neck, [(0.040, -0.125), (0.040, -0.01)])], 8), at))
    if bulb:
        parts.append(ahead(spin([(bulb, list(BULB))], AROUND), at))
    if collar:
        parts.append(ahead(spin([(collar, [(0.195, 0.315), (0.216, 0.325), (0.216, 0.355), (0.182, 0.370)])], AROUND), at))
    if barrel:
        parts.append(ahead(spin([(barrel, list(BARREL))], AROUND), at))
    if mouth:
        parts.append(ahead(spin([(mouth, [(0.18, 0.590), (0.212, 0.605), (0.218, 0.63), (0.218, 0.735), (0.205, 0.765), (0.145, 0.770)])], AROUND), at))
    if hole:
        parts.append(ahead(spin([(hole, [(0.146, 0.770), (0.135, 0.66), (0.0, 0.62)])], AROUND), at))
    # the handle: flat at the sides, wider at the foot
    path = [(-0.150, 0.066, -0.06), (-0.150, 0.066, -0.13), (-0.128, 0.068, -0.22), (-0.092, 0.074, -0.33), (-0.070, 0.090, -0.42), (-0.070, 0.092, -0.465), (-0.070, 0.075, -0.485)]

    def point(u, v):
        y, deep, z = path[round(v * 6)]
        c, s = math.cos(TAU * u), math.sin(TAU * u)
        soft = 0.72 if v == 1 else 1.0
        return 0.062 * soft * math.copysign(abs(c) ** 0.6, c), y + deep * math.copysign(abs(s) ** 0.8, s), z - 0.018 * s * (v > 0.6)
    parts.append(sheet("handle", point, 10, 6, M(handle), closed=True, caps=True))
    if foot:
        parts.append(brick((0.142, 0.205, 0.075), (0, -0.070, -0.455), foot, 0.022))
    if panel:
        for s in (-1, 1):
            parts.append(sheet("panel", lambda u, v, s=s: (s * (0.052 + 0.024 * math.sin(math.pi / 2 * min(1, (1 - v) * 2.0))), -0.112 + 0.045 * v * math.cos(TAU * u) + 0.02 * v * math.sin(TAU * u) * -1.6,
                                                                  -0.275 + v * 0.150 * math.copysign(abs(math.sin(TAU * u)) ** 0.8, math.sin(TAU * u))), 10, 2, M(panel), closed=True))
            for y, z in ((-0.137, -0.175), (-0.087, -0.375)):
                parts.append(blob("stud", (0.010, 0.013, 0.013), (0.076 * s, y, z), M(stud), around=5, rings=3))
    if guard:
        parts.append(tube("guard", [(0, -0.115, -0.265), (0, -0.23, -0.275), (0, -0.315, -0.235), (0, -0.345, -0.16), (0, -0.355, -0.08)], [0.024, 0.024, 0.026, 0.028, 0.032], M(guard), around=6, steps=2, up=(1, 0, 0), wide=1.0))
        parts.append(tube("trigger", [(0, -0.225, -0.11), (0, -0.235, -0.17), (0, -0.275, -0.215)], [0.034, 0.028, 0.012], M(trigger), around=5, steps=2, up=(1, 0, 0)))
    if sight:
        parts.append(brick((0.070, 0.090, 0.11), (0, -0.62, HIGH + 0.245), sight, 0.020))
        parts.append(brick((0.056, 0.15, 0.05), (0, -0.55, HIGH + 0.205), sight, 0.018, tilt=0.35))
    return parts


def polish(p, c):
    """Metal: a bright line along the top, a darker side."""
    k = math.sin(math.atan2(p.z - HIGH, p.x)) if p.z > -0.05 else 0.4
    k = 0.82 + 0.20 * k + 0.45 * math.exp(-((k - 0.80) / 0.16) ** 2)
    return c[0] * k, c[1] * k, c[2] * (k ** 1.8)


# --- the eight looks ---

def candy():
    red, white, green, dark = ("candyred", "#ea3336"), ("candywhite", "#fff6f2"), ("bow", "#2fae48"), ("bowdark", "#1d7f36")
    parts = body(None, white, None, white, None, None, None, white, red, white, red, red)
    n = 5

    def swirl(k, twist):
        return [(lambda d, i=i: (i + d * twist) / (2 * k), lambda d, i=i: (i + 1 + d * twist) / (2 * k), 2, red if i % 2 else white) for i in range(2 * k)]
    parts.append(shell(swirl(n, 7.5), BULB_ROWS))
    parts.append(shell(swirl(n, 7.5), BARREL_ROWS))
    # the thick sweet ring of the mouth and the knob
    ends = [(i / 12, (i + 1) / 12, 2, red if i % 2 else white) for i in range(12)]
    parts.append(skin(lambda u, v: ((0.182 - 0.052 * math.cos(TAU * v)) * math.cos(TAU * (u + 0.03 * math.sin(TAU * v))), BACK - 0.690 - 0.085 * math.sin(TAU * v),
                                    HIGH + (0.182 - 0.052 * math.cos(TAU * v)) * math.sin(TAU * (u + 0.03 * math.sin(TAU * v)))), ends, 8))
    parts.append(skin(lambda u, v: (0.10 * math.sin(math.pi * v) ** 0.7 * math.cos(TAU * (u + 0.12 * v)), BACK + 0.170 + 0.058 * math.cos(math.pi * v), HIGH + 0.10 * math.sin(math.pi * v) ** 0.7 * math.sin(TAU * (u + 0.12 * v))),
                      [(i / 8, (i + 1) / 8, 2, red if i % 2 else white) for i in range(8)], 6))
    parts.append(ahead(spin([(("candyhole", "#8f1c26"), [(0.150, 0.690), (0.0, 0.640)])], AROUND), (0, BACK, HIGH)))
    # the ribbon and its bow
    parts.append(ahead(spin([(green, [(0.205, 0.105), (0.232, 0.110), (0.236, 0.150), (0.232, 0.190), (0.205, 0.195)])], AROUND), (0, BACK, HIGH)))
    top = (0, BACK - 0.15, HIGH + 0.27)
    for s in (-1, 1):
        parts.append(put(blob("loop", (0.070, 0.145, 0.108), (0, 0.130, 0), M(green), taper=0.62, around=10, rings=7), top, -s * math.pi / 2, 1, 0.45))
        parts.append(put(blob("fold", (0.069, 0.070, 0.048), (0, 0.118, 0), M(dark), taper=0.35, around=8, rings=5), top, -s * math.pi / 2, 1, 0.45))
        parts.append(tube("tail", [(0.02 * s, top[1], top[2] - 0.02), (0.13 * s, top[1] + 0.05, top[2] - 0.055), (0.225 * s, top[1] + 0.07, top[2] - 0.17), (0.255 * s, top[1] + 0.08, top[2] - 0.29)], [0.018, 0.022, 0.026, 0.030], M(green), around=5, steps=2, up=(0, 1, 0), wide=0.55))
        parts[-1].data.transform(Matrix.Translation((0, top[1], 0)) @ Matrix.Diagonal((1, 1.7, 1, 1)) @ Matrix.Translation((0, -top[1], 0)))
    parts.append(blob("knot", (0.058, 0.060, 0.056), top, M(green), around=8, rings=6))
    return finish("gun_candy", parts)


def croc():
    skin_, light, dark, spike, inside = ("croc", "#55b83c"), ("crocbelly", "#c6de62"), ("crocdark", "#1f8a4c"), ("crocspike", "#187a48"), ("crocmouth", "#1d5a33")
    tooth = ("tooth", "#fffdf0")
    parts = body(skin_, light, None, None, None, None, None, dark, light, dark, light, None)
    # throat and lower jaw: light below, green above
    half = lambda d: 0.25 + min(0.5, max(0.27, 0.42 - max(0.0, d - 0.10) * 0.75))  # noqa: E731
    parts.append(shell([(lambda d: 0.5 - half(d), lambda d: half(d), 10, skin_), (lambda d: half(d), lambda d: 1.5 - half(d), 6, light)], BULB_ROWS + [0.36, 0.42]))
    jaw = [(0.195, 0.30), (0.190, 0.45), (0.200, 0.60), (0.212, 0.72), (0.205, 0.765), (0.170, 0.775)]
    parts.append(ahead(spin([(light, jaw), (inside, [(0.170, 0.775), (0.155, 0.62), (0.0, 0.52)])], AROUND), (0, BACK, HIGH - 0.01)))
    # the big upper jaw
    rows = [(-0.10, 0.205, 0.105, 0.105), (-0.28, 0.222, 0.135, 0.095), (-0.42, 0.222, 0.150, 0.085), (-0.55, 0.205, 0.160, 0.080), (-0.67, 0.200, 0.185, 0.085), (-0.77, 0.205, 0.205, 0.090), (-0.845, 0.165, 0.215, 0.075), (-0.875, 0.08, 0.215, 0.035)]

    def upper(u, v):
        y, w, z, h = rows[round(v * 7)]
        c, s = math.cos(TAU * u), math.sin(TAU * u)
        return w * math.copysign(abs(c) ** 0.8, c), y, HIGH + z + h * (s if s > 0 else 0.62 * s)
    parts.append(sheet("jaw", upper, 14, 7, M(skin_), closed=True, caps=True))
    for s in (-1, 1):
        parts.append(blob("nose", (0.072, 0.075, 0.060), (0.088 * s, -0.795, HIGH + 0.290), M(skin_), around=9, rings=5))
        parts.append(blob("nostril", (0.026, 0.020, 0.024), (0.098 * s, -0.862, HIGH + 0.305), M(dark), around=6, rings=3))
        parts.append(blob("lid", (0.092, 0.098, 0.112), (0.112 * s, -0.375, HIGH + 0.270), M(skin_), around=10, rings=6))
        parts.append(blob("white", (0.066, 0.050, 0.082), (0.126 * s, -0.440, HIGH + 0.282), M(WHITE), rot=(0, 0, 0.45 * s), around=10, rings=6))
        parts.append(blob("pupil", (0.036, 0.026, 0.050), (0.138 * s, -0.477, HIGH + 0.280), M(BLACK), rot=(0, 0, 0.45 * s), around=8, rings=5))
        parts.append(ball(0.014, (0.134 * s, -0.496, HIGH + 0.306), WHITE, 5, 3))
        parts.append(tube("smile", [(0.214 * s, -0.24, HIGH + 0.105), (0.232 * s, -0.27, HIGH + 0.045), (0.224 * s, -0.34, HIGH + 0.035)], [0.012, 0.014, 0.012], M(dark), around=5, steps=2, up=(1, 0, 0)))
        for y, x, z in ((-0.40, 0.207, 0.108), (-0.50, 0.200, 0.115), (-0.60, 0.192, 0.125), (-0.70, 0.193, 0.145)):  # teeth
            parts.append(put(spin([(tooth, [(0.034, 0.0), (0.028, 0.045), (0.0, 0.095)])], 5), (x * s, y, HIGH + z), 0, 1, math.pi))
        for y, x, z in ((-0.735, 0.165, 0.055), (-0.745, 0.115, -0.085)):
            parts.append(put(spin([(tooth, [(0.034, 0.0), (0.027, 0.045), (0.0, 0.090)])], 5), (x * s, y, HIGH + z - 0.03), 0, 1, 0, -0.25 * s))
        parts.append(put(spin([(tooth, [(0.036, 0.0), (0.028, 0.045), (0.0, 0.095)])], 5), (0.075 * s, -0.815, HIGH + 0.165), 0, 1, math.pi))
        for i, (d, u) in enumerate(((0.04, 0.09), (0.14, 0.09), (0.09, 0.19), (0.20, 0.175))):  # scutes in rows
            a = 0.25 - u * s
            x, y, z = on(a, d, -0.012)
            size = 1.0 if i > 1 else 0.8
            parts.append(put(spin([(spike, [(0.060, 0.0), (0.042, 0.045), (0.0, 0.105)])], 6), (x, y, z), 0, (0.7 * size, 1.15 * size, size), 0.25, math.pi / 2 - TAU * a))
        for d, u, r in ((0.09, -0.01, 0.026), (0.15, 0.035, 0.022), (0.19, -0.03, 0.028), (0.24, 0.02, 0.020), (0.13, -0.055, 0.020)):  # spots
            a = u if s > 0 else 0.5 - u
            parts.append(blob("spot", (0.010, r * 1.2, r), on(a, d, 0.0), M(("crocspot", "#a5d84e")), rot=(0, -TAU * u * s, 0), around=6, rings=3))
    parts.append(tube("tooth", [(0, -0.745, HIGH - 0.165), (0, -0.752, HIGH - 0.075)], [0.034, 0.004], M(tooth), around=6, steps=1, up=(1, 0, 0)))
    return finish("gun_croc", parts)


def melon():
    light, dark, pink, pale, seed = ("rind", "#8ed04a"), ("rinddark", "#1f7a37"), ("flesh", "#f4505a"), ("rindpale", "#e4f3b0"), ("seed", "#3a2320")
    parts = body(pink, pink, None, light, None, None, None, ("melonhandle", "#4fae3e"), pink, pink, pink, pink)
    n = 8

    def rind(phase):
        list_ = []
        for i in range(n):
            edge = lambda d, i=i, s=0.0: (i + s + 0.13 * math.sin(d * 46 + i * 2.1 + s * 3 + phase)) / n  # noqa: E731
            list_ += [(edge, lambda d, e=edge: e(d, s=0.5), 1, dark), (lambda d, e=edge: e(d, s=0.5), (lambda d, i=i: (i + 1 + 0.13 * math.sin(d * 46 + ((i + 1) % n) * 2.1 + phase)) / n), 1, light)]
        return list_
    fine = lambda a, b, n: [a + (b - a) * i / n for i in range(n + 1)]  # noqa: E731
    parts.append(shell(rind(0.0), [-0.03, -0.018, 0.010] + fine(0.035, 0.33, 8)))
    parts.append(shell(rind(1.3), fine(0.355, 0.61, 7)))
    at = (0, BACK, HIGH)
    parts.append(ahead(spin([(light, [(0.18, 0.590), (0.212, 0.605), (0.220, 0.63), (0.220, 0.740), (0.210, 0.770)]), (("rindrim", "#4fae3e"), [(0.212, 0.768), (0.200, 0.776)]), (pale, [(0.200, 0.776), (0.172, 0.779)]),
                             (pink, [(0.172, 0.779), (0.100, 0.784), (0.0, 0.786)])], AROUND), at))
    for i in range(11):
        a = TAU * i / 11 + 0.2
        for r in ((0.120,) if i % 2 else (0.120, 0.066)):
            parts.append(blob("seed", (0.009, 0.006, 0.017), (r * math.cos(a), BACK - 0.785, HIGH + r * math.sin(a)), M(seed), rot=(0, math.pi / 2 - a, 0), around=5, rings=3))
    parts.append(tube("curl", [(0, BACK - 0.03, HIGH + 0.15), (0, 0.03, HIGH + 0.25), (0.02, 0.05, HIGH + 0.33), (0.06, 0.02, HIGH + 0.40), (0.02, -0.03, HIGH + 0.44), (-0.05, 0.01, HIGH + 0.40), (-0.03, 0.06, HIGH + 0.36), (0.04, 0.07, HIGH + 0.41), (0.05, 0.06, HIGH + 0.50)],
                      [0.032, 0.026, 0.022, 0.020, 0.019, 0.018, 0.017, 0.016, 0.010], M(("curl", "#4fae3e")), around=5, steps=3, up=(0.9, 0.3, 0.1)))
    for s, y in ((-1, 0.0), (1, -0.03)):
        parts.append(blob("leaf", (0.105, 0.062, 0.016), (0.095 * s, y, HIGH + 0.262), M(("leaf", "#3f9f3c")), rot=(0.25, -0.35 * s, 0.35 * s), around=8, rings=4))
    return finish("gun_melon", parts)


def pirate():
    woods = [("plank%d" % i, code) for i, code in enumerate(("#a8693a", "#9a5c30", "#b37442", "#a06336"))]
    gap, felt, dark = ("gap", "#53301c"), ("felt", "#34333f"), ("feltdark", "#22212b")
    parts = body(BRASS, BRASS, None, None, None, None, ("woodhole", "#4a2b1b"), woods[1], woods[2], BRASS, BRASS, BRASS, foot=BRASS)
    n = 10
    planks = []
    for i in range(n):
        planks += [(i / n, (i + 0.86) / n, 1, woods[(i * 3) % 4]), ((i + 0.86) / n, (i + 1) / n, 1, gap)]
    parts += [shell(planks, [-0.03, 0.035, 0.11, 0.20, 0.33]), shell(planks, [0.355, 0.61])]
    at = (0, BACK, HIGH)
    for d, wide in ((0.055, 0.040), (0.335, 0.050)):  # hoops
        r = radius(d) + 0.006
        r2 = radius(d - wide / 2) + 0.004, radius(d + wide / 2) + 0.004
        parts.append(ahead(spin([(BRASS, [(r2[0] - 0.02, d - wide / 2 - 0.006), (r2[0] + 0.016, d - wide / 2), (max(r, r2[1]) + 0.018, d), (r2[1] + 0.016, d + wide / 2), (r2[1] - 0.02, d + wide / 2 + 0.006)])], AROUND), at))
        for i in range(8):
            a = TAU * (i + 0.5) / 8
            q = r + 0.018
            parts.append(blob("rivet", (0.013, 0.013, 0.013), (q * math.cos(a), BACK - d, HIGH + q * math.sin(a)), M(STUD), around=4, rings=3))
    parts.append(ahead(spin([(BRASS, [(0.18, 0.590), (0.212, 0.600), (0.222, 0.625), (0.222, 0.740), (0.212, 0.768), (0.146, 0.772)])], AROUND), at))
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        parts.append(blob("rivet", (0.015, 0.015, 0.015), (0.222 * math.cos(a), BACK - 0.68, HIGH + 0.222 * math.sin(a)), M(STUD), around=4, rings=3))
    for s in (-1, 1):  # the rings one could tie a rope to
        for d in (0.185, 0.475):
            x = radius(d) * s
            parts.append(put(ring(0.052, 0.015, BRASS, 10, 4), (x + 0.018 * s, BACK - d, HIGH - 0.030), 0, 1, 0, math.pi / 2))
            parts.append(blob("eyelet", (0.024, 0.020, 0.026), (x + 0.012 * s, BACK - d, HIGH + 0.028), M(BRASS), around=5, rings=4))
    # the three-cornered hat
    top = (0, BACK - 0.16, HIGH + 0.225)

    def brim(u, v):
        a = TAU * u + math.pi / 2
        corner = (0.5 + 0.5 * math.cos(3 * TAU * u)) ** 1.3
        r = 0.10 + v * (0.095 + 0.115 * corner)
        return r * math.cos(a) * 1.12, -r * math.sin(a), v ** 1.5 * (0.165 * (1 - corner) + 0.055 * corner)
    hat = [sheet("brim", brim, 24, 2, M(felt), closed=True, both=True), blob("crown", (0.135, 0.125, 0.150), (0, 0, 0.015), M(dark), around=12, rings=6)]
    hat.append(tube("trim", [brim(i / 24, 1.0) for i in range(24)], 0.013, M(STUD), around=4, steps=1, closed=True))
    parts += [put(p, top, 0, 1.0, -0.10) for p in hat]
    return finish("gun_pirate", parts, tint=lambda p, c: polish(p, c) if c[0] > c[1] * 1.6 and c[1] > c[2] * 2.7 and c[0] > 0.6 else c)


def rainbow():
    red, orange, yellow, green, blue, violet = ("rred", "#f0463f"), ("rorange", "#ff9430"), ("ryellow", "#ffd93a"), ("rgreen", "#4cbd4a"), ("rblue", "#3d9eee"), ("rviolet", "#9a62dc")
    sky, deep = ("skyblue", "#58b4ee"), ("rhole", "#3d3a86")
    parts = body(orange, sky, None, orange, None, violet, deep, sky, ("skypanel", "#d6ecfb"), sky, orange, sky, stud=("skystud", "#8fd0f5"))
    # arches along the round part: red on top, violet below
    borders = [0.085, 0.150, 0.215, 0.285, 0.360]
    colors = [red, orange, yellow, green, blue, violet]
    stripes = [(0.25 - borders[0], 0.25 + borders[0], 4, red)]
    for a, b, c in zip(borders, borders[1:], colors[1:]):
        stripes.append((0.25 + a, 0.25 + b, 1, c))
    stripes.append((0.25 + borders[-1], 1.25 - borders[-1], 5, violet))
    for a, b, c in list(zip(borders, borders[1:], colors[1:]))[::-1]:
        stripes.append((1.25 - b, 1.25 - a, 1, c))
    parts.append(shell(stripes, BULB_ROWS))
    step = 0.05
    parts.append(ahead(spin([(c, [(0.184, 0.355 + step * i), (0.184, 0.355 + step * (i + 1))]) for i, c in enumerate((red, orange, yellow, green, blue))], AROUND), (0, BACK, HIGH)))

    def cloud(at, size, spots):
        x, y, z = at
        for dx, dy, dz, r in spots:
            parts.append(blob("cloud", (r * size, r * size * 0.92, r * size * 0.88), (x + dx * size, y + dy * size, z + dz * size), M(SNOW), around=8, rings=6))
    cloud((0, BACK - 0.13, HIGH + 0.245), 1.0, [(0, 0, 0.085, 0.120), (-0.125, 0.01, 0.030, 0.090), (0.125, -0.01, 0.030, 0.092), (-0.20, 0, -0.005, 0.062), (0.20, 0, -0.005, 0.062), (0.0, 0.10, 0.015, 0.088), (0.0, -0.105, 0.015, 0.088)])
    for s in (-1, 1):
        cloud((0.205 * s, BACK - 0.13, HIGH - 0.115), 0.80, [(0, 0, 0.055, 0.105), (0.0, 0.105, 0.0, 0.082), (0.0, -0.105, 0.0, 0.085), (0, 0.175, -0.02, 0.05), (0, -0.18, -0.02, 0.052)])
    return finish("gun_rainbow", parts)


def plate(place, u, d, wide, long_, lift, what, rng, sides=6):
    """A piece of rock on a surface place(u, d): a crooked polygon with sloping edges."""
    verts = []
    corners = [(TAU * (i + 0.5) / sides, rng.uniform(0.88, 1.10)) for i in range(sides)]
    a, b, c = (np.array(place(*q)) for q in ((u, d), (u + 0.01, d), (u, d + 0.01)))
    out = np.cross(b - a, c - a)
    out /= np.linalg.norm(out)
    if np.dot(out, a - np.array((0, a[1], HIGH))) < 0:
        out = -out
    for size, up in ((1.0, -0.008), (0.76, lift)):
        for t, r in corners:
            verts.append(tuple(np.array(place(u + wide * size * r * math.cos(t), d + long_ * size * r * math.sin(t))) + out * up))
    n = sides
    faces = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for i in range(n) for j in (0,)] + [[n + i for i in range(n)]]
    f = faces[-1]
    p, q, r = (np.array(verts[f[k]]) for k in (0, 1, 2))
    if np.dot(np.cross(q - p, r - q), out) < 0:
        faces = [g[::-1] for g in faces]
    obj = _object("plate", verts, faces, M(what))
    for g in obj.data.polygons:
        g.use_smooth = False
    return obj


def volcano():
    rng = random.Random(4)
    hot, hotter = ("glowlava", "#ff7414"), ("glowlavalight", "#ffb52e")
    rocks = [("rock%d" % i, code) for i, code in enumerate(("#4b4348", "#3f383d", "#574d50"))]
    dark, edge = ("rockdark", "#3d3336"), ("rockbrown", "#5b463f")
    parts = body(rocks[0], dark, hot, None, hot, dark, None, dark, None, edge, hot, rocks[2])
    at = (0, BACK, HIGH)
    parts.append(ahead(spin([(hotter, [(0.147, 0.773), (0.135, 0.70)]), (hot, [(0.135, 0.70), (0.0, 0.64)])], AROUND), at))
    parts.append(ahead(spin([(dark, [(0.195, 0.310), (0.232, 0.318), (0.236, 0.350), (0.182, 0.365)])], 14), at))
    for j, (d, n, long_) in enumerate(((0.045, 6, 0.050), (0.135, 8, 0.058), (0.235, 8, 0.058), (0.420, 7, 0.056), (0.525, 7, 0.056))):
        for i in range(n):
            u = (i + 0.5 * (j % 2)) / n
            if j == 2 and abs((u - 0.25 + 0.5) % 1 - 0.5) < 0.07:
                continue
            parts.append(plate(on, u + rng.uniform(-0.008, 0.008), d, 0.525 / n, long_ * 1.07, 0.026, rocks[(i + j) % 3], rng))
    for i in range(6):  # behind, round the knob
        parts.append(plate(lambda u, d: (d * math.cos(TAU * u), BACK + 0.052 - (d - 0.04) * 0.45, HIGH + d * math.sin(TAU * u)), (i + 0.5) / 6, 0.125, 0.088, 0.048, 0.022, rocks[(i + 1) % 3], rng))
    for i in range(8):  # broken rim of the mouth
        a = i / 8
        parts.append(plate(lambda u, d: ((0.214) * math.cos(TAU * u), BACK - d, HIGH + 0.214 * math.sin(TAU * u)), a, 0.685, 0.056, 0.078, 0.020, rocks[i % 3], rng))
    # the little volcano on top
    top = (0, BACK - 0.145, HIGH + 0.12)

    def cone(u, d):
        r = float(np.interp(d, (0.0, 0.10, 0.20, 0.29), (0.225, 0.180, 0.125, 0.092)))
        return top[0] + r * math.cos(TAU * u), top[1] - r * math.sin(TAU * u), top[2] + d

    parts.append(put(spin([(hot, [(0.215, 0.0), (0.172, 0.10), (0.118, 0.20), (0.088, 0.29)]), (hotter, [(0.082, 0.288), (0.060, 0.262), (0.0, 0.255)])], 14), top))
    for j, (d, n, long_) in enumerate(((0.085, 7, 0.062), (0.210, 6, 0.064))):
        for i in range(n):
            u = (i + 0.5 * j) / n
            part = plate(cone, u, d, 0.515 / n, long_ * 1.05, 0.024, rocks[(i * 2 + j) % 3], rng, 6 if j == 0 else 5)
            parts.append(part)
    for i in range(6):
        a = TAU * (i + 0.3) / 6
        parts.append(brick((0.075, 0.055, 0.055), (top[0] + 0.092 * math.cos(a), top[1] + 0.092 * math.sin(a), top[2] + 0.283), rocks[i % 3], 0.018, turn=a + math.pi / 2, roll=0.25 * (-1) ** i))
    for i, (x, y, z, r) in enumerate(((0.02, 0.0, 0.29, 0.045), (-0.025, 0.02, 0.275, 0.035))):
        parts.append(blob("bubble", (r, r, r), (top[0] + x, top[1] + y, top[2] + z), M(hotter), around=7, rings=4))
    for i in range(5):
        a = TAU * i / 5 + 0.5
        parts.append(tube("crack", [(0.100 * math.cos(a) * 0.9, BACK + 0.197, HIGH + 0.1 * math.sin(a) * 0.75), (0.03 * math.cos(a + 0.5), BACK + 0.226, HIGH + 0.03 * math.sin(a + 0.5)), (0, BACK + 0.227, HIGH)], [0.010, 0.010, 0.008], M(hot), around=4, steps=1, up=(0, 1, 0)))
    for s in (-1, 1):  # cracks of the handle
        x = 0.066 * s
        for line in (((-0.135, -0.16), (-0.115, -0.23), (-0.128, -0.28), (-0.085, -0.35), (-0.090, -0.41)), ((-0.115, -0.23), (-0.080, -0.20)), ((-0.128, -0.28), (-0.150, -0.30)), ((-0.085, -0.35), (-0.045, -0.33)), ((-0.085, -0.35), (-0.115, -0.39))):
            parts.append(tube("crack", [(x, y, z) for y, z in line], 0.009, M(hot), around=4, steps=1, up=(1, 0, 0)))
    return finish("gun_volcano", parts)


def star(at, out, size, what, turn=0.0, lift=0.018):
    """A puffy little star lying on a surface that looks to out."""
    out = np.array(out, float) / np.linalg.norm(out)
    side = np.cross((0, 1, 0), out)
    side /= np.linalg.norm(side)
    up = np.cross(out, side)
    at = np.array(at)
    rim = []
    for i in range(10):
        a = TAU * i / 10 + turn
        r = size * (1.0 if i % 2 == 0 else 0.50)
        rim.append(at + (side * math.cos(a) + up * math.sin(a)) * r)
    verts = [tuple(p) for p in rim] + [tuple(p + out * 0.006) for p in rim] + [tuple(at + out * lift)]
    faces = [[10 + i, 10 + (i + 1) % 10, 20] for i in range(10)]
    return _object("star", verts, faces, M(what))


def around_axis(p):
    return p[0], 0, p[2] - HIGH


def night():
    deep, dark, violet, blue = ("night", "#46389f"), ("nightdark", "#2c2468"), ("nightviolet", "#7f55c4"), ("nightblue", "#4a53a8")
    gold, pale = ("glowstar", "#ffd257"), ("glowdot", "#fff0b0")
    parts = body(violet, dark, None, violet, None, violet, ("nighthole", "#1d1746"), ("nighthandle", "#41409a"), ("nightpanel", "#4f74cc"), blue, violet, blue)
    parts += [shell([(i / 18, (i + 1) / 18, 1, deep) for i in range(18)], BULB_ROWS), shell([(i / 18, (i + 1) / 18, 1, deep) for i in range(18)], BARREL_ROWS)]
    for s in (-1, 1):
        for d, u, size, turn in ((0.10, 0.055, 0.050, 0.2), (0.19, -0.045, 0.042, 0.7), (0.265, 0.075, 0.034, 0.1), (0.09, -0.075, 0.038, 0.4), (0.27, -0.10, 0.036, 0.9), (0.435, 0.055, 0.052, 0.3), (0.50, -0.055, 0.046, 0.8), (0.405, -0.085, 0.034, 0.0), (0.685, 0.10, 0.036, 0.3), (0.68, -0.03, 0.030, 0.6), (0.54, 0.13, 0.030, 0.6)):
            a = u if s > 0 else 0.5 - u
            lift = 0.038 if d > 0.6 else 0.002
            p = on(a, min(d, 0.61), lift)
            p = (p[0], BACK - d, p[2])
            parts.append(star(p, around_axis(p), size, gold, turn))
        for d, u in ((0.15, 0.01), (0.22, 0.02), (0.05, 0.0), (0.21, -0.115), (0.30, 0.02), (0.395, 0.02), (0.47, 0.11), (0.55, 0.0), (0.45, -0.03), (0.14, 0.12)):
            p = on(u if s > 0 else 0.5 - u, d)
            parts.append(put(ball(0.010, (0, 0, 0), pale, 4, 2), p))
    for i in range(5):  # one sees the knob first
        a = TAU * i / 5 + math.pi / 2
        parts.append(ball(0.011, (0.066 * math.cos(a), BACK + 0.213, HIGH + 0.066 * math.sin(a)), pale, 4, 2))
    parts.append(star((0, BACK + 0.224, HIGH), (0.001, 1, 0.001), 0.042, gold, 0.3))
    for d, u, size, turn in ((0.045, 0.16, 0.040, 0.3), (0.045, 0.34, 0.036, 0.9), (0.040, 0.47, 0.034, 0.2), (0.040, 0.03, 0.034, 0.5)):
        p = on(u, d)
        parts.append(star(p, (p[0], 0.14, p[2] - HIGH), size, gold, turn))
    # the planet with its ring
    middle = (0, BACK - 0.14, HIGH + 0.315)
    bands = [("planet0", "#f7c65a"), ("planet1", "#ffe09a"), ("planet2", "#eeab42"), ("planet3", "#ffd67a")]
    r = 0.140
    cut = [0, 0.18, 0.33, 0.45, 0.60, 0.72, 0.86, 1]
    planet = spin([(bands[i % 4], [(r * math.sin(math.pi * (a + (b - a) * k)), -r * math.cos(math.pi * (a + (b - a) * k))) for k in range(2)]) for i, (a, b) in enumerate(zip(cut, cut[1:]))], 12)
    hoop = [spin([(("hoop", "#e8a83c"), [(0.180, -0.012), (0.250, -0.010), (0.262, 0.0), (0.250, 0.010), (0.180, 0.012), (0.180, -0.012)])], 20), spin([(("hoop2", "#ffdf94"), [(0.198, 0.013), (0.216, 0.017), (0.232, 0.013)])], 20)]
    parts += [put(p, middle, 0, 1, 0.22, -0.30) for p in [planet] + hoop]
    return finish("gun_night", parts)


def gem(at, out, size, what, long_=1.25):
    """A cut stone: a girdle with a flat top."""
    out = np.array(out, float) / np.linalg.norm(out)
    side = np.cross((0, 1, 0), out)
    side /= np.linalg.norm(side)
    up = np.cross(out, side)
    at = np.array(at)
    verts, faces = [], []
    n = 6
    for r, h in ((1.0, -0.25), (1.0, 0.22), (0.55, 0.60)):
        for i in range(n):
            a = TAU * i / n + TAU / 4
            verts.append(tuple(at + (side * math.sin(a) * long_ + up * math.cos(a)) * r * size + out * h * size))
    for j in range(2):
        faces += [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for i in range(n)]
    faces.append([2 * n + i for i in range(n)])
    f = [np.array(verts[k]) for k in faces[-1][:3]]
    if np.dot(np.cross(f[1] - f[0], f[2] - f[1]), out) < 0:
        faces = [g[::-1] for g in faces]
    obj = _object("gem", verts, faces, M(what))
    for g in obj.data.polygons:
        g.use_smooth = False
    return obj


def gold():
    shine, deep, blue, sky = ("goldbody", "#fcc238"), ("golddeep", "#e59a24"), ("gemblue", "#2f7fe6"), ("gemlight", "#58a8ff")
    parts = body(shine, deep, shine, None, shine, None, ("goldhole", "#7d4a17"), shine, ("goldpanel", "#3566cc"), shine, shine, shine)
    at = (0, BACK, HIGH)
    parts.append(ahead(spin([(shine, [(0.195, 0.290), (0.230, 0.298), (0.234, 0.325), (0.230, 0.352), (0.182, 0.360)])], AROUND), at))
    parts.append(ahead(spin([(shine, [(0.150, 0.004), (0.176, 0.012), (0.196, 0.040), (0.186, 0.050)])], AROUND), at))
    parts.append(ahead(spin([(deep, [(0.18, 0.580), (0.208, 0.584), (0.208, 0.602)]), (shine, [(0.222, 0.602), (0.226, 0.63), (0.226, 0.740), (0.212, 0.768), (0.146, 0.772)])], AROUND), at))
    for d, r, n, size in ((0.325, 0.232, 8, 0.026), (0.685, 0.224, 8, 0.028), (0.030, 0.186, 6, 0.020)):
        for i in range(n):
            a = TAU * (i + 0.5) / n
            p = (r * math.cos(a), BACK - d, HIGH + r * math.sin(a))
            parts.append(gem(p, around_axis(p), size, sky if i % 2 else blue, 1.2))
    for s in (-1, 1):  # the big stone on each side
        p = on(0.0 if s > 0 else 0.5, 0.165)
        parts.append(gem((p[0] - 0.012 * s, p[1], p[2]), around_axis(p), 0.072, deep, 1.15))
        parts.append(gem((p[0] + 0.022 * s, p[1], p[2]), around_axis(p), 0.052, blue, 1.15))
        parts.append(gem((p[0] + 0.040 * s, p[1], p[2]), around_axis(p), 0.030, sky, 1.15))
    # the crown
    top = (0, BACK - 0.145, HIGH + 0.205)
    n = 5
    steps = 20

    def crown(inner):
        def point(u, v):
            peak = abs(((u * n) % 1.0) * 2 - 1)  # 1 = a tip
            high = 0.075 + 0.150 * peak ** 1.25
            r = (0.118 + 0.050 * v * (0.35 + 0.65 * peak)) - (0.022 * (1 - v) if inner else 0.0)
            return r * math.cos(TAU * u), r * math.sin(TAU * u), high * v
        return point
    parts.append(put(sheet("crown", crown(False), steps, 2, M(shine), closed=True), top, math.pi / 2))
    lining = sheet("lining", crown(True), steps, 1, M(deep), closed=True)
    lining.data.flip_normals()
    parts.append(put(lining, top, math.pi / 2))
    parts.append(put(tube("edge", [crown(False)(i / steps, 1.0) for i in range(steps)], 0.013, M(shine), around=3, steps=1, closed=True), top, math.pi / 2))
    parts.append(put(ring(0.122, 0.021, shine, 14, 5), top))
    for i in range(n):
        a = TAU * i / n + math.pi / 2
        parts.append(ball(0.033, (top[0] + 0.168 * math.cos(a), top[1] + 0.168 * math.sin(a), top[2] + 0.245), shine, 7, 5))
        p = (top[0] + 0.144 * math.cos(a), top[1] + 0.144 * math.sin(a), top[2] + 0.090)
        parts.append(gem(p, (math.cos(a), math.sin(a), -0.15), 0.030, blue, 1.5))
    yellow = lambda p, c: polish(p, c) if c[0] > c[2] * 4 and c[0] > 0.5 and p.z < HIGH + 0.24 else c  # noqa: E731
    return finish("gun_gold", parts, tint=yellow)


if __name__ == "__main__":
    build({"gun_candy": candy, "gun_croc": croc, "gun_melon": melon, "gun_pirate": pirate, "gun_rainbow": rainbow, "gun_volcano": volcano, "gun_night": night, "gun_gold": gold})
