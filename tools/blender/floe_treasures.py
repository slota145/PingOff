"""The four gliders nobody sells: they wait at the end of the lands of the snowy trail (picture: docs/references/trail_treasures.jpg).
(0, 0, 0) is between the raised wings of the penguin as in floe_gliders.py, but the game makes these as big as the penguin (FloeGlider, "fit"): here it is
Kaniek, 0.9 above his feet, whose head ends at 0.7 and whose wings reach (+-0.62, 0, 0.1). What moves (alpha 0..0.5) flaps.
Usage: tools/blender/build.sh "floe_treasures.py [name ...]" """
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from floe_kit import build  # noqa: E402
from floe_toys import BLACK, TAU, WHITE, ahead, ball, brick, finish, put, ring, skin, spin  # noqa: E402
from shapes import _object, _outwards, blob, sheet, tube  # noqa: E402
from slide_kit import M  # noqa: E402

GILT, DEEPGILT = ("gilt", "#f0b338"), ("deepgilt", "#c98421")
WING = 0.61  # where the wings of the penguin hold on


def feather(root, tip, wide, what, bow=0.10, thick=0.022, rows=4, face=(0, 1, 0)):
    """A long leaf from root to tip, widest behind its middle, its back bowed."""
    a, b = np.array(root, float), np.array(tip, float)
    way = b - a
    long_ = np.linalg.norm(way)
    way /= long_
    side = np.cross(way, face)
    side /= np.linalg.norm(side)
    out = np.cross(side, way)
    verts, faces = [], []
    around = 4
    for j in range(rows):
        v = j / rows
        w = wide * (0.62 + 0.38 * math.sin(math.pi * min(1.0, v * 1.25))) * (1.0 if v < 0.70 else 0.86)
        at = a + way * long_ * v - side * bow * long_ * math.sin(math.pi * v * 0.5) ** 2 * 0.6
        verts += [tuple(at + side * w), tuple(at + out * thick), tuple(at - side * w), tuple(at - out * thick)]
    verts.append(tuple(b - side * bow * long_ * 0.6))
    for j in range(rows - 1):
        faces += [[j * around + i, j * around + (i + 1) % around, (j + 1) * around + (i + 1) % around, (j + 1) * around + i] for i in range(around)]
    faces += [[(rows - 1) * around + i, (rows - 1) * around + (i + 1) % around, rows * around] for i in range(around)]
    faces.append([3, 2, 1, 0])
    return _object("feather", verts, _outwards(verts, faces), M(what))


def big_wing(s, z, arm, tips, middle, near, bone):
    """A spread wing held high: a thick arm, three rows of feathers fanned from it. The colours: two or more by turns for each row."""
    shoulder, elbow, wrist = np.array((0.26, 0.04, z + 0.10)), np.array((0.70, 0.0, z + 0.42)), np.array((1.02, 0.02, z + 0.80))
    parts = []

    def along(t):
        return shoulder + (elbow - shoulder) * t * 2 if t < 0.5 else elbow + (wrist - elbow) * (t * 2 - 1)

    def row(n, start, end, long_, wide, y, colors, out):
        """Feathers from the hand (t = 1) to the body: they turn from up and outwards to down."""
        for i in range(n):
            k = i / (n - 1)
            base = along(end + (start - end) * k)
            angle = out[0] + (out[1] - out[0]) * k ** 0.9
            size = long_[0] + (long_[1] - long_[0]) * k ** 0.8
            tip = base + np.array((math.cos(angle), 0.0, math.sin(angle))) * size
            a, b = [(p[0] * s, p[1] + y, p[2]) for p in (base, tip)]
            parts.append(feather(a, b, wide * (1 - 0.18 * k), colors[i % len(colors)], bow=0.10 * s, thick=0.026, face=(0, 1, 0)))
    row(9, 0.42, 1.0, (0.98, 0.52), 0.128, 0.020, tips, (0.90, -1.25))
    row(8, 0.16, 0.97, (0.62, 0.36), 0.104, -0.018, middle, (0.95, -1.35))
    row(8, 0.16, 0.97, (0.62, 0.36), 0.104, 0.058, middle, (0.95, -1.35))
    row(6, 0.10, 0.92, (0.36, 0.22), 0.090, -0.052, near, (0.85, -1.4))
    row(6, 0.10, 0.92, (0.36, 0.22), 0.090, 0.092, near, (0.85, -1.4))
    line = [tuple(p * np.array((s, 1, 1)) + np.array((0, 0.02, 0))) for p in (shoulder - np.array((0.10, 0, 0.12)), shoulder, elbow, wrist, wrist + np.array((0.16, 0, 0.26)))]
    parts.append(tube("arm", line, [0.15, 0.135, 0.092, 0.072, 0.030], M(bone), around=8, steps=2, up=(0, 1, 0)))
    return parts


def twinkle(at, r, what=("glowtwinkle", "#ffffff")):
    """A four-pointed sparkle that looks to both sides."""
    x, y, z = at
    verts = [(x, y - 0.012, z), (x, y + 0.012, z)]
    for i in range(8):
        a = TAU * i / 8
        q = r * (1.0 if i % 2 == 0 else 0.24) * (1.25 if i % 4 == 2 else 1.0)
        verts.append((x + q * math.cos(a), y, z + q * math.sin(a)))
    faces = [[0, 2 + i, 2 + (i + 1) % 8] for i in range(8)] + [[1, 2 + (i + 1) % 8, 2 + i] for i in range(8)]
    return _object("twinkle", verts, _outwards(verts, faces), M(what))


def claws(s, hip, knee, trousers, skin_, nail, ankle_r=0.045):
    """A leg down to the wing of the penguin, the toes close around it."""
    foot = (WING * s, -0.02, 0.20)
    parts = [tube("thigh", [hip, knee, ((knee[0] + foot[0]) / 2, -0.01, knee[2] - 0.12)], [0.165, 0.135, 0.075], M(trousers), around=10, steps=3, up=(0, 1, 0)),
             tube("shin", [knee, ((knee[0] + foot[0]) / 2 + 0.02 * s, 0, (knee[2] + foot[2]) / 2), (foot[0], foot[1], foot[2] + 0.03)], [ankle_r, ankle_r * 0.95, ankle_r * 1.15], M(skin_), around=7, steps=2, up=(0, 1, 0))]
    for k in (-1, 0, 1):
        x = foot[0] + 0.078 * k
        parts.append(tube("toe", [(foot[0] + 0.03 * k, -0.01, foot[2] + 0.015), (x, -0.105, foot[2] - 0.005), (x, -0.135, foot[2] - 0.095), (x, -0.085, foot[2] - 0.165)], [0.042, 0.044, 0.036, 0.022], M(skin_), around=6, steps=2, up=(1, 0, 0)))
        parts.append(tube("nail", [(x, -0.090, foot[2] - 0.155), (x, -0.045, foot[2] - 0.195)], [0.022, 0.004], M(nail), around=5, steps=1, up=(1, 0, 0)))
    parts.append(tube("toe", [(foot[0], 0.0, foot[2] + 0.015), (foot[0], 0.09, foot[2] - 0.01), (foot[0], 0.115, foot[2] - 0.10), (foot[0], 0.06, foot[2] - 0.16)], [0.042, 0.044, 0.034, 0.012], M(skin_), around=6, steps=2, up=(1, 0, 0)))
    return parts


def flapping(z):
    return lambda p: min(0.98, max(0.0, abs(p.x) - 0.30) ** 1.25 * 0.85) if p.z > z else 0.0


def tufts(rows, what, surface, size=0.066):
    """Little round feathers on the chest: rows = [(height, count, half width as an angle)]."""
    parts = []
    for j, (h, n, spread) in enumerate(rows):
        for i in range(n):
            a = spread * ((i + 0.5) / n * 2 - 1)
            x, y, z = surface(a, h)
            parts.append(blob("tuft", (size, 0.026, size * 1.06), (x, y, z), M(what[(i + j) % len(what)]), rot=(0.30, 0, a), around=7, rings=4))
    return parts


def bird_eyes(x, y, z, r, turn, ring_, iris):
    parts = []
    for s in (-1, 1):
        dx, dy = math.sin(turn) * s, -math.cos(turn)

        def disc(name, size, out, what, around=14):
            parts.append(blob(name, (r * size, r * 0.22, r * size), (x * s + dx * r * out, y + dy * r * out, z), M(what), rot=(0, 0, turn * s), around=around, rings=6))
        disc("rim", 1.0, 0.0, ring_)
        disc("iris", 0.80, 0.12, iris)
        disc("dark", 0.55, 0.22, BLACK, 12)
        parts.append(ball(r * 0.17, (x * s + dx * r * 0.42 - r * 0.20, y + dy * r * 0.42, z + r * 0.26), ("glowshine", "#ffffff"), 6, 4))
    return parts


def owl():
    snow, pale, ice, sky, blue = ("owl", "#f7fbff"), ("owlpale", "#dcebf8"), ("owlice", "#b9dcf4"), ("owlsky", "#98cdf0"), ("owlblue", "#7bb6e4")
    z = 1.42
    parts = [blob("body", (0.42, 0.40, 0.50), (0, 0.04, z - 0.02), M(snow), rot=(0.28, 0, 0), around=18, rings=11)]
    parts += tufts([(-0.30, 2, 0.36), (-0.19, 3, 0.62), (-0.07, 4, 0.80), (0.05, 3, 0.55)], [pale, ("owlpale2", "#cfe3f5")], lambda a, h: (0.425 * math.sin(a), 0.04 - 0.13 * h - 0.405 * math.cos(a) * math.sqrt(max(0.1, 1 - (h / 0.52) ** 2)), z - 0.02 + h), 0.112)
    # the big round head
    h = z + 0.62
    parts.append(blob("head", (0.43, 0.38, 0.39), (0, -0.10, h), M(snow), around=20, rings=12))
    for s in (-1, 1):
        parts.append(blob("face", (0.205, 0.10, 0.225), (0.155 * s, -0.385, h - 0.02), M(("owlface", "#ffffff")), rot=(0, 0, 0.35 * s), around=14, rings=7))
        for k in range(3):  # the brows end in ears
            parts.append(tube("brow", [(0.035 * s, -0.485 + 0.015 * k, h + 0.105 + 0.02 * k), (0.17 * s, -0.445 + 0.03 * k, h + 0.200 + 0.03 * k), (0.30 * s, -0.340 + 0.05 * k, h + 0.270 + 0.05 * k), ((0.415 - 0.035 * k) * s, -0.22 + 0.05 * k, h + (0.36, 0.45, 0.53)[k])], [0.028, 0.058, 0.062, 0.006], M((pale, ice, snow)[k]), around=6, steps=2, up=(0, 1, 0)))
    parts += bird_eyes(0.165, -0.468, h - 0.005, 0.118, 0.33, ("owlrim", "#5a4a34"), ("glowowl", "#ffc02c"))
    beak = ("beak", "#f5a02c")
    parts.append(tube("beak", [(0, -0.44, h - 0.03), (0, -0.545, h - 0.075), (0, -0.560, h - 0.165)], [0.062, 0.058, 0.006], M(beak), around=8, steps=3, up=(1, 0, 0)))
    parts.append(blob("chin", (0.040, 0.045, 0.030), (0, -0.485, h - 0.170), M(("beaklow", "#d9731f")), around=8, rings=5))
    for x, y, up in ((0.0, -0.30, 0.33), (0.16, -0.20, 0.33), (-0.18, -0.22, 0.31), (0.09, 0.05, 0.36), (-0.10, 0.08, 0.35), (0.26, 0.05, 0.24), (-0.27, 0.06, 0.23), (0.0, 0.24, 0.20), (0.17, 0.22, 0.12), (-0.18, 0.21, 0.10)):  # flecks
        n = math.sqrt((x / 0.43) ** 2 + ((y + 0.10) / 0.38) ** 2 + (up / 0.39) ** 2)
        parts.append(blob("fleck", (0.030, 0.030, 0.030), (x / n * 0.985, (y + 0.10) / n * 0.985 - 0.10, h + up / n * 0.985), M(ice), around=6, rings=4))
    for x, up in ((-0.14, 0.12), (0.13, 0.05), (0.0, -0.05), (-0.17, -0.10), (0.17, 0.20), (0.05, 0.20)):  # and on the back: one mostly sees that
        q = math.sqrt(max(0.05, 1 - (x / 0.42) ** 2 - ((up + 0.02) / 0.50) ** 2))
        parts.append(blob("fleck", (0.045, 0.028, 0.034), (x, 0.04 + 0.40 * q - 0.16 * up, z + up), M(sky), around=7, rings=4))
    for s in (-1, 1):
        parts += big_wing(s, z - 0.06, 0.1, [sky, ice, ("owlsky2", "#a9d7f4")], [ice, pale], [pale, snow], snow)
        parts += claws(s, (0.21 * s, 0.02, z - 0.36), (0.36 * s, 0.0, z - 0.64), snow, ("owlfoot", "#a6cdea"), blue)
        for i in range(3):
            parts.append(blob("tufts", (0.050, 0.050, 0.075), ((0.36 + 0.07 * (i - 1)) * s, -0.055 + 0.02 * abs(i - 1), z - 0.70), M(pale), around=6, rings=4))
    # the tail behind
    for i in range(7):
        a = (i - 3) * 0.24
        parts.append(feather((0.05 * (i - 3), 0.32, z - 0.30 + 0.015 * abs(i - 3)), (0.62 * math.sin(a), 0.92 - 0.10 * abs(i - 3), z - 0.50 + 0.03 * abs(i - 3)), 0.092, (sky, ice)[i % 2], bow=0.0, thick=0.030, face=(0, 0.25, 1)))
    for i in range(5):
        a = (i - 2) * 0.24
        parts.append(feather((0.05 * (i - 2), 0.28, z - 0.20), (0.40 * math.sin(a), 0.66 - 0.05 * abs(i - 2), z - 0.38), 0.085, (pale, snow)[i % 2], bow=0.0, thick=0.030, face=(0, 0.25, 1)))
    for at, r in (((0.75, 0.55, z - 0.35), 0.06), ((-0.70, 0.62, z - 0.55), 0.075), ((-0.46, 0.30, z + 0.95), 0.07), ((0.52, 0.10, z + 1.12), 0.055), ((0.30, 0.98, z - 0.42), 0.06)):
        parts.append(twinkle(at, r))
    return finish("glider_owl", parts, moves=flapping(z - 0.55))


def phoenix():
    red, orange, amber, gold, light = ("fire", "#ef5a1e"), ("fireorange", "#ff8322"), ("fireamber", "#ff9a22"), ("firegold", "#ffb52c"), ("firelight", "#ffcf48")
    burn, blaze, flare = ("glowburn", "#f0501a"), ("glowblaze", "#ff8420"), ("glowflare", "#ffae2c")  # what does not flap may shine
    z = 1.38
    parts = [blob("body", (0.36, 0.40, 0.47), (0, 0.05, z), M(orange), rot=(0.42, 0, 0), around=18, rings=11)]
    parts += tufts([(-0.30, 2, 0.36), (-0.19, 3, 0.65), (-0.07, 4, 0.85), (0.05, 3, 0.62), (0.17, 4, 0.75)], [gold, light, amber], lambda a, h: (0.365 * math.sin(a), 0.03 - 0.20 * h - 0.385 * math.cos(a) * math.sqrt(max(0.1, 1 - (h / 0.52) ** 2)), z + h), 0.105)
    h = z + 0.70
    parts.append(tube("neck", [(0, -0.04, z + 0.22), (0, -0.10, z + 0.45), (0, -0.14, h)], [0.29, 0.235, 0.24], M(orange), around=14, steps=2, up=(0, 1, 0)))
    parts.append(blob("head", (0.285, 0.29, 0.27), (0, -0.17, h + 0.02), M(orange), around=18, rings=11))
    for i in range(9):  # the collar
        a = TAU * i / 9
        parts.append(blob("collar", (0.085, 0.045, 0.115), (0.235 * math.sin(a), -0.10 - 0.235 * math.cos(a), h - 0.24), M((gold, amber, light)[i % 3]), rot=(0.25, 0, a), around=7, rings=4))
    for s in (-1, 1):
        parts.append(blob("face", (0.150, 0.075, 0.165), (0.120 * s, -0.375, h + 0.035), M(gold), rot=(0, 0, 0.45 * s), around=12, rings=6))
        parts.append(blob("cheek", (0.060, 0.035, 0.080), (0.250 * s, -0.24, h - 0.10), M(light), rot=(0, 0, 1.0 * s), around=8, rings=5))
        parts.append(blob("white", (0.092, 0.040, 0.105), (0.128 * s, -0.430, h + 0.055), M(WHITE), rot=(0, 0, 0.42 * s), around=12, rings=6))
        parts.append(blob("iris", (0.070, 0.032, 0.080), (0.130 * s, -0.455, h + 0.050), M(("fireiris", "#a3491a")), rot=(0, 0, 0.42 * s), around=11, rings=6))
        parts.append(blob("pupil", (0.045, 0.026, 0.055), (0.133 * s, -0.478, h + 0.050), M(BLACK), rot=(0, 0, 0.42 * s), around=9, rings=5))
        parts.append(ball(0.018, (0.118 * s, -0.505, h + 0.085), ("glowshine", "#ffffff"), 6, 4))
    beak = ("firebeak", "#ffbe3a")
    parts.append(tube("beak", [(0, -0.40, h - 0.015), (0, -0.53, h - 0.030), (0, -0.605, h - 0.115), (0, -0.590, h - 0.200)], [0.085, 0.080, 0.050, 0.005], M(beak), around=9, steps=3, up=(1, 0, 0)))
    parts.append(blob("mouth", (0.050, 0.080, 0.020), (0, -0.465, h - 0.115), M(("firemouth", "#a8281e")), rot=(0.25, 0, 0), around=8, rings=4))
    parts.append(tube("beaklow", [(0, -0.40, h - 0.12), (0, -0.49, h - 0.165), (0, -0.535, h - 0.185)], [0.060, 0.045, 0.010], M(("firebeak2", "#e48f22")), around=7, steps=2, up=(1, 0, 0)))
    # the crest of flames
    for x, y, up, lean, size, what in ((0.0, -0.30, 0.24, 0.30, 0.30, red), (0.0, -0.18, 0.27, 0.42, 0.44, ("glowfire", "#ff8a22")), (0.0, -0.03, 0.24, 0.55, 0.42, red), (0.11, -0.12, 0.23, 0.45, 0.30, amber), (-0.11, -0.12, 0.23, 0.45, 0.30, amber),
                                      (0.0, 0.08, 0.12, 0.85, 0.36, blaze), (0.13, 0.04, 0.10, 0.85, 0.28, burn), (-0.13, 0.04, 0.10, 0.85, 0.28, burn)):
        top = (x * 1.5, y + math.sin(lean) * size, h + up + math.cos(lean) * size)
        parts.append(tube("flame", [(x * 0.8, y - 0.02, h + up - 0.06), (x * 1.1, y + 0.02 + 0.55 * math.sin(lean) * size, h + up + 0.35 * math.cos(lean) * size), top], [0.070, 0.062, 0.004], M(what), around=6, steps=2, up=(1, 0, 0)))
    for s in (-1, 1):
        parts += big_wing(s, z - 0.02, 0.1, [orange, red, amber], [amber, orange], [gold, light], orange)
        parts += claws(s, (0.18 * s, 0.03, z - 0.33), (0.34 * s, 0.0, z - 0.60), orange, ("firefoot", "#f2b23c"), DEEPGILT)
        for i in range(3):
            parts.append(blob("tufts", (0.046, 0.046, 0.072), ((0.34 + 0.065 * (i - 1)) * s, -0.05 + 0.02 * abs(i - 1), z - 0.66), M(red), around=6, rings=4))
    for i in range(5):  # feathers of the back
        a = (i - 2) * 0.35
        parts.append(feather((0.08 * (i - 2), 0.36, z + 0.12), (0.30 * math.sin(a), 0.54, z - 0.26), 0.085, (flare, burn)[i % 2], bow=0.0, thick=0.03, face=(0, 1, 0.3)))
    # the long tail of fire: every feather curls up at its end, the ends shine
    for i, (side, out, low, curl, what) in enumerate(((0.0, 1.55, -0.62, 0.34, blaze), (0.34, 1.42, -0.52, 0.32, burn), (-0.34, 1.42, -0.52, 0.32, burn), (0.66, 1.15, -0.36, 0.30, blaze), (-0.66, 1.15, -0.36, 0.30, blaze), (0.17, 1.10, -0.74, 0.20, flare), (-0.17, 1.10, -0.74, 0.20, flare))):
        line = [(side * 0.12, 0.34, z - 0.24), (side * 0.45, 0.34 + (out - 0.34) * 0.40, z - 0.20 + low * 0.28), (side * 0.80, 0.34 + (out - 0.34) * 0.78, z - 0.12 + low * 0.34), (side, out, z - 0.08 + low * 0.30 + curl * 0.45), (side * 1.06, out + 0.08, z - 0.05 + low * 0.25 + curl * 1.25)]
        parts.append(tube("tail", line, [0.055, 0.095, 0.088, 0.058, 0.004], M(what), around=6, steps=2, up=(0, 0.3, 1), wide=1.35))
        x, y, up = line[3]
        parts.append(tube("glowtip", [(line[2][0] * 0.5 + x * 0.5, line[2][1] * 0.5 + y * 0.5, (line[2][2] + up) / 2 + 0.035), (x, y + 0.005, up + 0.035), line[4]], [0.030, 0.045, 0.006], M(("glowtip", "#ffd84a")), around=5, steps=2, up=(0, 0.3, 1)))
    for at, r in (((0.62, 0.95, z + 0.12), 0.055), ((-0.58, 1.25, z + 0.10), 0.07), ((0.30, 1.75, z - 0.05), 0.06), ((-0.15, 1.45, z + 0.20), 0.05), ((-0.40, 0.25, z + 1.15), 0.06)):
        parts.append(twinkle(at, r, ("glowspark", "#ffe89a")))
    return finish("glider_phoenix", parts, moves=flapping(z - 0.52))


# --- the merry-go-round ---

ROOF = 1.20  # its lower edge


def carp(body, face, fins, size, around=14, plain=False):
    """A toy fish swimming to -Y: scales, big eyes, a smile. Its back is at z = 0.30 * size."""
    def shape(u, v):
        t = math.pi * v
        y = -0.52 * math.cos(t)
        r = 0.30 * math.sin(t) ** 0.75 * (1.0 - 0.42 * max(0.0, v - 0.45) * 1.8)
        return 0.80 * r * math.cos(TAU * u), y, r * math.sin(TAU * u)
    dark = (body[0] + "d", "#%02x%02x%02x" % tuple(int(int(body[1][k:k + 2], 16) * 0.82) for k in (1, 3, 5)))
    parts = []
    for a, b, what in ((0.0, 0.36, face), (0.36, 0.40, GILT), (0.40, 1.0, body)):
        rows = max(1, round((b - a) * (6 if plain else 10)))
        parts.append(sheet("fish", lambda u, v, a=a, b=b: shape(u, a + (b - a) * v), around, rows, M(what), closed=True))
        middle = sum(p.normal.x * p.center.x + p.normal.z * p.center.z for p in parts[-1].data.polygons)
        if middle < 0:
            parts[-1].data.flip_normals()
    for s in (-1, 1):
        parts.append(blob("white", (0.040, 0.078, 0.084), (0.178 * s, -0.290, 0.085), M(WHITE), rot=(0, 0, -0.30 * s), around=7 if plain else 10, rings=4 if plain else 6))
        parts.append(blob("pupil", (0.028, 0.048, 0.056), (0.202 * s, -0.302, 0.085), M(BLACK), rot=(0, 0, -0.30 * s), around=6 if plain else 8, rings=4 if plain else 5))
        parts.append(ball(0.015, (0.224 * s, -0.318, 0.108), WHITE, 4, 3))
        for y, up in ((0.0, 0.10), (0.0, -0.06), (0.12, 0.02), (0.12, 0.14), (0.24, 0.07), (0.24, -0.04))[:4 if plain else 6]:
            t = math.acos(max(-1, min(1, -y / 0.52))) / math.pi
            r = shape(0, t)[0] / 0.80
            x = 0.80 * math.sqrt(max(0.0, r * r - up * up))
            parts.append(tube("scale", [(x * s, y - 0.005, up + 0.050), ((x + 0.004) * s, y + 0.045, up), (x * s, y - 0.005, up - 0.050)], 0.010, M(dark), around=3, steps=1 if plain else 2, up=(1, 0, 0)))
        parts.append(put(_fin([(0.0, 0.0), (0.16, -0.05), (0.20, 0.03), (0.14, 0.09), (0.02, 0.08)], 0.018, fins), (0.20 * s, -0.04, -0.09), 0, (s, 1, 1), 0.2, 0.35 * s))
        parts.append(put(_fin([(0.0, 0.0), (0.06, -0.10), (0.15, -0.10), (0.12, 0.0)], 0.015, fins), (0.05 * s, 0.05, -0.24), math.pi / 2, 1, 0, math.pi / 2))
    parts.append(ball(0.040, (0, -0.505, 0.022), fins, 6, 4))
    parts.append(ball(0.034, (0, -0.492, -0.040), fins, 6, 4))
    for up in (-1, 1):  # tail
        parts.append(put(_fin([(0.0, -0.05), (0.10, -0.03), (0.34, 0.20), (0.26, 0.24), (0.12, 0.16), (0.0, 0.05)], 0.026, fins), (0, 0.44, 0.0), math.pi / 2, (1, up, 1), math.pi / 2))
    parts.append(put(_fin([(0.0, 0.0), (0.09, 0.13), (0.20, 0.16), (0.30, 0.13), (0.36, 0.0)], 0.024, fins), (0, -0.16, 0.265), math.pi / 2, 1, math.pi / 2))
    return [put(p, (0, 0, 0), 0, size) for p in parts]


def _fin(line, thick, what):
    """A puffy flat shape in the plane z = 0."""
    n = len(line)
    cx, cy = sum(p[0] for p in line) / n, sum(p[1] for p in line) / n
    verts = [(x, y, 0) for x, y in line] + [(cx, cy, thick), (cx, cy, -thick)]
    faces = []
    for i in range(n):
        k = (i + 1) % n
        faces += [[i, k, n], [k, i, n + 1]]
    return _object("fin", verts, _outwards(verts, faces), M(what))


def chain(x, y, low, high, link=0.075, thick=0.014):
    parts = []
    n = max(1, round((high - low) / (link * 1.45)))
    step = (high - low) / n
    for i in range(n):
        z = low + step * (i + 0.5)
        long_ = step * 0.66
        path = [(0, -1), (1, -0.5), (1, 0.5), (0, 1), (-1, 0.5), (-1, -0.5)]
        w = link * 0.42
        spots = [(x + (w * a if i % 2 else 0), y + (0 if i % 2 else w * a), z + long_ * b) for a, b in path[::1]]
        parts.append(tube("link", spots, thick, M(GILT if i % 2 else DEEPGILT), around=3, steps=1, closed=True, up=(0, 1, 0) if i % 2 else (1, 0, 0)))
    return parts


def swing():
    """What turns: the roof with its lamps and five fish on chains around the penguin."""
    red, cream = ("tentred", "#ee4038"), ("tentcream", "#fff4dc")
    r = 1.34
    z = ROOF + 0.26
    parts = []
    stripes = [(i / 14, (i + 1) / 14, 2, red if i % 2 else cream) for i in range(14)]
    profile = [(0.17, 0.72), (0.40, 0.52), (0.80, 0.24), (1.18, 0.06), (1.32, 0.02)]

    def tent(u, v):
        q, h = profile[round(v * 4)]
        dip = 0.035 * math.cos(TAU * u * 14) * math.sin(math.pi * v * 0.9)
        return q * math.cos(TAU * u), q * math.sin(TAU * u), z + h - dip
    roof = skin(tent, stripes, 4)
    if sum(p.normal.z for p in roof.data.polygons) < 0:
        roof.data.flip_normals()
    parts.append(roof)
    # below the roof one sees stripes too: the penguin and the camera look up at it
    under = skin(lambda u, v: ((0.20 + 1.08 * v) * math.cos(TAU * u), (0.20 + 1.08 * v) * math.sin(TAU * u), ROOF + 0.05), [(i / 14, (i + 1) / 14, 1, ("under1", "#e08a80") if i % 2 else ("under2", "#f0dcc4")) for i in range(14)], 1)
    if sum(p.normal.z for p in under.data.polygons) > 0:
        under.data.flip_normals()
    parts.append(under)
    parts.append(put(spin([(red, [(1.24, 0.03), (1.30, 0.0), (r + 0.015, 0.02), (r + 0.015, 0.055)]), (cream, [(r, 0.05), (r + 0.03, 0.16), (r, 0.28), (1.26, 0.29)])], 26), (0, 0, ROOF)))
    n = 10
    wave = [(1.355 * math.cos(TAU * i / 50), 1.355 * math.sin(TAU * i / 50), z + 0.045 + 0.050 * math.cos(TAU * i / 50 * n)) for i in range(50)]
    parts.append(tube("wave", wave, 0.036, M(GILT), around=4, steps=1, closed=True))
    lamps = [("glowred2", "#ff4a45"), ("glowyellow2", "#ffd63c"), ("glowblue2", "#48aaf8"), ("glowgreen2", "#57d455")]
    for i in range(n):
        a = TAU * i / n
        parts.append(ball(0.066, (1.355 * math.cos(a), 1.355 * math.sin(a), z + 0.150), GILT, 6, 4))
    for i in range(16):
        a = TAU * i / 16
        size = 0.078 if i % 2 else 0.062
        parts.append(blob("lamp", (size * 0.55, size, size), ((r + 0.022) * math.cos(a), (r + 0.022) * math.sin(a), ROOF + 0.160), M(lamps[(i * 3) % 4] if i % 2 else lamps[(i // 2) % 4]), rot=(0, 0, a), around=7, rings=4))
    # golden hood
    parts.append(put(spin([(GILT, [(0.17, 0.66), (0.215, 0.68), (0.225, 0.715), (0.19, 0.745)]), (("hood", "#3f9fd8"), [(0.185, 0.74), (0.165, 0.82), (0.105, 0.90), (0.060, 0.93)]), (GILT, [(0.075, 0.925), (0.075, 0.96), (0.035, 0.975), (0.0, 0.98)])], 16), (0, 0, z)))
    fish = [(("carp1", "#ff8b2e"), ("carp1f", "#ffc83d"), ("carp1g", "#f2692a")), (("carp2", "#f2694a"), ("carp2f", "#f58a58"), ("carp2g", "#d9432f")), (("carp3", "#3fbf9a"), ("carp3f", "#8fdc8a"), ("carp3g", "#28a07c")),
            (("carp4", "#ef7fae"), ("carp4f", "#ffc0a0"), ("carp4g", "#d95a92")), (("carp5", "#a57be8"), ("carp5f", "#ffd860"), ("carp5g", "#7f55cc"))]
    for i, colors in enumerate(fish):
        a = TAU * i / 5
        x, y = 1.12 * math.cos(a), 1.12 * math.sin(a)
        low = (-0.46, -0.30, -0.54, -0.36, -0.48)[i]
        parts += chain(x, y, low + 0.26, ROOF + 0.05, 0.155, 0.021)
        parts += [put(p, (x, y, low), a + math.pi) for p in carp(*colors, 0.78, 8, True)]
    return finish("glider_swing", parts)


def swing_seat():
    """What stays with the penguin: its own big blue fish, two chains and the striped middle of the merry-go-round."""
    red, cream = ("tentred", "#ee4038"), ("tentcream", "#fff4dc")
    parts = carp(("carp0", "#3f9fe0"), ("carp0f", "#ffd04a"), ("carp0g", "#ffc02e"), 1.30, 12)
    parts = [put(p, (0, -0.02, -0.98)) for p in parts]
    hub = [(0.62, ROOF + 0.05), (0.60, ROOF - 0.02), (0.40, ROOF - 0.16), (0.36, ROOF - 0.19)]
    cup = skin(lambda u, v: (hub[round(v * 3)][0] * math.cos(TAU * u), hub[round(v * 3)][0] * math.sin(TAU * u), hub[round(v * 3)][1]), [(i / 10, (i + 1) / 10, 2, red if i % 2 else cream) for i in range(10)], 3)
    if sum(p.normal.z for p in cup.data.polygons) > 0:
        cup.data.flip_normals()
    parts.append(cup)
    parts.append(put(spin([(GILT, [(0.0, -0.03), (0.30, -0.025), (0.385, 0.0), (0.37, 0.04)])], 16), (0, 0, ROOF - 0.19)))
    for s in (-1, 1):
        parts += chain(0.56 * s, 0.0, -0.76, ROOF + 0.02, 0.155, 0.022)
        parts.append(tube("bar", [(0.20 * s, 0.0, -0.84), (0.42 * s, 0.0, -0.86), (0.56 * s, 0.0, -0.78)], [0.040, 0.036, 0.034], M(GILT), around=7, steps=2, up=(0, 1, 0)))
        parts.append(ball(0.050, (0.56 * s, 0.0, -0.78), GILT, 8, 5))
    return finish("glider_swing_seat", parts)


def swing_prop():
    """The little propeller on top, round z = 0."""
    parts = [put(spin([(("prop", "#aab6c6"), [(0.05, -0.05), (0.055, 0.04), (0.03, 0.06)])], 10)), ball(0.085, (0, 0, 0.115), ("propred", "#f0403a"), 9, 6)]
    for s in (-1, 1):
        parts.append(put(blob("blade", (0.225, 0.072, 0.017), (0.27, 0, 0), M(("blade", "#c9d3e0")), rot=(0.35, 0, 0), around=8, rings=5), (0, 0, 0), 0 if s > 0 else math.pi))
    return finish("glider_swing_prop", parts)


# --- the flying saucer ---

def saucer():
    """An open cockpit: the penguin stands in it up to its chest. The dome is glass and comes from the game."""
    white, grey, teal, dark, inside = ("hull", "#eef2f8"), ("hullgrey", "#c3cddd"), ("teal2", "#22a59a"), ("hulldark", "#7d8ba3"), ("cockpit", "#4a5a78")
    top = -0.18
    lamps = [("glowsred", "#ff4a45"), ("glowsyellow", "#ffd23a"), ("glowsblue", "#3f9ff6"), ("glowsgreen", "#4fd44c")]
    rim = [(0.90, top), (0.96, top + 0.015), (1.02, top)]
    hull = [(1.0, top - 0.005), (1.18, top - 0.075), (1.36, top - 0.170), (1.52, top - 0.285), (1.60, top - 0.385)]
    del rim
    parts = [spin([(white, list(hull)[::-1])], 32),
             spin([(teal, [(1.52, top - 0.54), (1.61, top - 0.525), (1.65, top - 0.46), (1.64, top - 0.395), (1.585, top - 0.375)])], 32),
             spin([(dark, [(0.0, top - 0.93), (0.50, top - 0.93)]), (teal, [(0.52, top - 0.93), (0.60, top - 0.90), (0.62, top - 0.84)]), (grey, [(0.66, top - 0.84), (1.00, top - 0.765), (1.30, top - 0.665), (1.54, top - 0.53)])], 28)]
    parts.append(put(ring(0.955, 0.062, GILT, 32, 7), (0, 0, top + 0.012)))
    # the cockpit, seen through the dome
    bowl = [(0.94, top + 0.0), (0.84, top - 0.055), (0.62, top - 0.095), (0.0, top - 0.10)]
    cup = sheet("cockpit", lambda u, v: (max(bowl[round(v * 3)][0], 0.001) * math.cos(TAU * u), max(bowl[round(v * 3)][0], 0.001) * math.sin(TAU * u), bowl[round(v * 3)][1]), 24, 3, M(inside), closed=True)
    if sum(p.normal.z for p in cup.data.polygons) < 0:
        cup.data.flip_normals()
    parts.append(cup)
    seat, seat2 = ("seat3", "#a9754a"), ("seat4", "#c99263")
    parts.append(brick((0.56, 0.13, 0.44), (0, 0.67, top + 0.10), seat, 0.05, tilt=-0.18))
    for x in (-0.17, 0.0, 0.17):
        parts.append(brick((0.15, 0.10, 0.34), (x, 0.625, top + 0.11), seat2, 0.035, tilt=-0.18))
    parts.append(blob("panel", (0.42, 0.13, 0.12), (0, -0.70, top - 0.02), M(("board", "#6d7f9e")), rot=(0.35, 0, 0), around=14, rings=7))
    for i, x in enumerate((-0.26, -0.13, 0.0, 0.13, 0.26)):
        parts.append(ball(0.032, (x, -0.66 + 0.5 * x * x, top + 0.095), lamps[(i + 1) % 4], 7, 5))
    for s in (-1, 1):
        for k in range(3):
            a = 0.35 * (k - 1)
            parts.append(brick((0.035, 0.11, 0.03), (0.76 * s * math.cos(a), 0.76 * math.sin(a), top - 0.035), lamps[(k * 2 + (s > 0)) % 4], 0.010, turn=a * s))
    for turn, low, r in ((-0.62, 0.80, 0.105), (-0.36, 0.98, 0.050), (2.6, 0.85, 0.085)):  # light on the glass
        n = np.array((math.sin(turn) * math.cos(low), -math.cos(turn) * math.cos(low), math.sin(low)))
        parts.append(put(blob("shine", (r, 0.004, r * 0.55), (0, 0, 0), M(("glowshine", "#ffffff")), around=12, rings=5), (n[0] * 0.95, n[1] * 0.95, top + 0.01 + n[2] * 1.215), turn, 1, -low, 0.35))
    # seams and lamps on the hull
    where = lambda q: float(np.interp(q, [p[0] for p in hull], [p[1] for p in hull]))  # noqa: E731
    for i in range(10):
        a = TAU * (i + 0.5) / 10 + math.pi / 2
        parts.append(tube("seam", [(q * math.cos(a), q * math.sin(a), where(q) + 0.004) for q in (1.02, 1.18, 1.36, 1.52, 1.595)], 0.010, M(("seam", "#9fabc0")), around=4, steps=1))
        a = TAU * i / 10 + math.pi / 2
        q = 1.34
        at = (q * math.cos(a), q * math.sin(a), where(q) + 0.005)
        lamp = [spin([(("socket", "#a7b2c6"), [(0.125, -0.02), (0.120, 0.022), (0.090, 0.030)])], 12), blob("lamp", (0.092, 0.092, 0.075), (0, 0, 0.022), M(lamps[(i * 3 + 1) % 4]), around=10, rings=6)]
        parts += [put(put(p, (0, 0, 0), 0, 1, 0, 0.50), at, a) for p in lamp]
        parts.append(put(blob("light", (0.030, 0.095, 0.034), (0, 0, 0), M(lamps[(i * 3 + 2) % 4]), around=8, rings=5), (1.650 * math.cos(a), 1.650 * math.sin(a), top - 0.455), a))
    for i in range(4):  # golden lamps below
        a = TAU * (i + 0.5) / 4
        parts.append(blob("feet", (0.17, 0.17, 0.10), (1.12 * math.cos(a), 1.12 * math.sin(a), top - 0.735), M(("glowfoot", "#ffc94a")), around=10, rings=6))
    parts.append(put(spin([(("glowbelow", "#fff3b0"), [(0.0, 0.0), (0.44, 0.004)])], 16), (0, 0, top - 0.945)))
    for s in (-1, 1):  # two little rockets
        x = 1.72 * s
        rocket = ahead(spin([(("rhole2", "#3b4252"), [(0.0, -0.16), (0.075, -0.18)]), (dark, [(0.080, -0.18), (0.105, -0.19), (0.115, -0.16)]), (white, [(0.118, -0.16), (0.135, 0.0), (0.120, 0.14)]), (grey, [(0.124, 0.14), (0.110, 0.20)]), (("rocketred", "#ee4540"), [(0.108, 0.20), (0.070, 0.29), (0.0, 0.35)])], 14), (x, 0.0, top - 0.33))
        parts.append(rocket)
        parts.append(brick((0.20, 0.17, 0.09), (1.60 * s, 0.0, top - 0.36), grey, 0.025))
        parts.append(put(_fin([(-0.09, 0.0), (0.05, 0.0), (0.12, 0.17), (0.03, 0.15)], 0.022, ("rocketred", "#ee4540")), (x, 0.03, top - 0.215), math.pi / 2, 1, math.pi / 2))
    return finish("glider_saucer", parts)


if __name__ == "__main__":
    build({"glider_owl": owl, "glider_swing": swing, "glider_swing_seat": swing_seat, "glider_swing_prop": swing_prop, "glider_phoenix": phoenix, "glider_saucer": saucer})
