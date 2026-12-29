"""The big yeti of the snowball battle and his things (docs/references/battle_yeti*.jpg): assets/models/battle/yeti*.glb. Metres, front = -Y (+Z in the game).
yeti.glb stands on the ground, 3.6 m high; every part is a node that turns in its joint, scripts/world/battle/battle_yeti_actor.gd hangs them together:
Body (hips), Head (neck), ArmL/ArmR (shoulder), HandL/HandR (elbow), LegL/LegR (hip), Scarf (its loose end), and the faces: Eyes, PupilL/PupilR, Brows, Dizzy, Shut,
Grump, Shout, Tongue, Smile, Cheeks. L = on the left when looking at him (-X).
tools/blender/build.sh "battle_yeti.py [name ...]" """
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
from battle_props import GOLD, GOLD_DARK, SNOW, TAU, ball, blob, box, dye, look, made, mix, place, ring, stick, turned  # noqa: E402
from battle_safe import coin  # noqa: E402
from shapes import tube  # noqa: E402

FUR, FUR_LOW, SKIN, SKIN_DARK, SKIN_LIGHT = "#fbfcff", "#a9c4e6", "#a3d2ec", "#6aa3cf", "#d0ecf9"
HORN, HORN_DARK, NOSE, DARK, TOOTH = "#6fa3d6", "#3f6ea8", "#3f6fa3", "#26314c", "#fffaf0"
RED, YELLOW, TEAL = "#e4524a", "#f7bd45", "#3fa595"
ICE, ICE_LIGHT, ICE_DARK = "#a6e2f7", "#e4f8ff", "#62b4e0"
WOOD, WOOD_DARK, WOOD_LIGHT = "#a8703f", "#7d4e2b", "#cd9a5f"


def furry(o, low=0.0, high=1.0):
    """White above, blue below and towards the ground."""
    return dye(o, lambda p, n, c: mix(c, FUR_LOW, 0.62 * max(0.0, 0.35 - n.z) + 0.16 * (1 - min(max((p.z - low) / (high - low), 0), 1))))


def skin(o):
    return dye(o, lambda p, n, c: mix(mix(c, SKIN_LIGHT, 0.45 * max(0.0, n.z)), SKIN_DARK, 0.5 * max(0.0, -n.z)))


def tuft(at, out, long, wide, bend=0.55):
    """A thick lock of fur: grows from the skin, out and down, ends in a point."""
    at, out = np.array(at, float), np.array(out, float)
    down = np.array((0, 0, -1.0))
    a = at - out * wide * 0.75 - down * wide * 0.4
    b = at - out * wide * 0.30 + down * long * 0.40
    c = at + out * long * (0.62 - bend) * 0.55 + down * long * 1.05
    return tube("tuft", [tuple(a), tuple(b), tuple(c)], [wide * 0.9, wide * 0.95, wide * 0.05], look(FUR), around=7, steps=2)


def coat(middle, radii, rows, seed, long=0.26, wide=0.15, skip=None, low=0.0, high=3.0):
    """Tufts on an ellipsoid: rows = [(height -1..1, how many)]."""
    rnd = random.Random(seed)
    out = []
    for h, n in rows:
        for k in range(n):
            a = TAU * (k + 0.5 * rnd.random() + 0.5 * (len(out) % 2)) / n
            q = math.sqrt(max(0.0, 1 - h * h))
            p = np.array((q * math.sin(a), -q * math.cos(a), h))
            if skip and skip(p):
                continue
            n_ = p / np.array(radii)
            n_ /= np.linalg.norm(n_)
            out.append(furry(tuft(np.array(middle) + p * np.array(radii), n_, long * rnd.uniform(0.85, 1.2), wide * rnd.uniform(0.85, 1.15)), low, high))
    return out


def scarf_ring(middle, rx, ry, thick, tip=0.0, n=48):
    """Knitted, with stripes that run across."""
    pts = [(middle[0] + rx * math.sin(TAU * k / n), middle[1] - ry * math.cos(TAU * k / n), middle[2] - tip * math.cos(TAU * k / n)) for k in range(n)]
    parts = []
    for (r, dz) in ((thick, -thick * 0.55), (thick * 0.9, thick * 0.55)):
        o = tube("scarf", [(x, y, z + dz) for x, y, z in pts], r, look(RED), around=8, steps=1, closed=True)
        parts.append(dye(o, lambda p, m, c: mix(mix(stripe(math.atan2(p.x - middle[0], -(p.y - middle[1])) / TAU * 12 + (0.4 if dz > 0 else 0)), "#ffffff", 0.12 * max(0, m.z)), "#3a2440", 0.35 * max(0.0, -m.z))))
    return parts


def stripe(t):
    return np.array(shapes.linear((RED, YELLOW, TEAL, YELLOW)[int(math.floor(t)) % 4]))


def scarf_end(at, wide, long, thick, n=7):
    """Hangs from `at`; fringes below."""
    x, y, z = at
    parts = []
    for k in range(n):
        h = long / n
        o = box((x + 0.03 * k * 0.4, y - 0.02 * math.sin(k), z - h * (k + 0.5)), (wide * (1 + 0.02 * k), thick, h * 1.12), (RED, YELLOW, TEAL, YELLOW)[k % 4], "soft", thick * 0.22)
        parts.append(o)
    for k in range(5):
        q = x + 0.03 * n * 0.4 + wide * (k / 4 - 0.5) * 0.9
        parts.append(stick((q, y, z - long + 0.02), (q * 1.02, y, z - long - 0.17), 0.032, (RED, YELLOW, TEAL)[k % 3]))
    return parts


HIP, NECK = 0.95, 2.22
SHOULDER, ELBOW, LEG = (0.86, 0.0, 2.02), (1.28, -0.04, 1.42), (0.46, -0.02, 0.92)
BODY = ((0, 0.04, 1.52), (1.02, 0.84, 0.92))
HEAD = ((0, -0.06, 2.72), (0.70, 0.62, 0.66))


def mirror(q, s):
    return (q[0] * s, q[1], q[2])


def body():
    parts = [furry(blob("fur", BODY[1], BODY[0], look(FUR), around=30, rings=18), 0.6, 2.4), furry(blob("chest", (0.80, 0.62, 0.52), (0, 0.02, 2.02), look(FUR), around=22, rings=12), 0.6, 2.4)]
    parts.append(skin(blob("belly", (0.74, 0.50, 0.70), (0, -0.40, 1.44), look(SKIN), around=26, rings=16)))
    parts.append(skin(blob("breast", (0.56, 0.34, 0.30), (0, -0.44, 1.98), look(SKIN), around=20, rings=10)))
    parts.append(tube("navel", [(0.03, -0.905, 1.33), (-0.03, -0.912, 1.30), (-0.02, -0.905, 1.24), (0.04, -0.90, 1.24)], 0.014, look(SKIN_DARK), around=5, steps=2))
    parts += coat(*BODY, [(0.45, 12), (0.12, 15), (-0.22, 15), (-0.55, 13), (-0.82, 9)], 3, 0.42, 0.20, lambda p: p[1] < -0.45 and abs(p[0]) < 0.74 and p[2] > -0.75, 0.6, 2.4)
    for k in range(9):  # the fringe above the belly
        a = (k / 8 - 0.5) * 2.0
        parts.append(furry(tuft((0.80 * math.sin(a), -0.60 * math.cos(a) - 0.12, 2.12 - 0.10 * abs(a)), (0.5 * math.sin(a), -math.cos(a) * 0.6, 0), 0.22, 0.12, 0.8), 0.6, 2.4))
    parts += scarf_ring((0, -0.06, 2.22), 0.72, 0.70, 0.175, 0.10)
    parts.append(dye(box((0.42, -0.80, 2.10), (0.42, 0.24, 0.32), YELLOW, "soft", 0.11)))
    made("Body", parts, (0, 0, HIP))
    made("Scarf", scarf_end((0.44, -0.93, 2.02), 0.40, 0.80, 0.11), (0.44, -0.86, 2.08))


def horn(s, k=1.0, at=(0.50, -0.02, 3.16), base=0.155):
    x, y, z = at
    line = [(x * s, y, z - 0.10 * k), ((x + 0.14 * k) * s, y, z + 0.10 * k), ((x + 0.17 * k) * s, y - 0.01, z + 0.30 * k), ((x + 0.08 * k) * s, y - 0.02, z + 0.50 * k)]
    o = tube("horn", line, [base * k, base * 0.92 * k, base * 0.62 * k, 0.012], look(HORN), around=11, steps=5)
    return dye(o, lambda p, n, c: mix(mix(c, HORN_DARK, 0.75 if math.sin(p.z / k * 46) > 0.72 else 0.0), "#ffffff", 0.18 * max(0.0, n.z - 0.1 * s * n.x)))


def head():
    c, r = HEAD
    parts = [furry(blob("fur", r, c, look(FUR), around=28, rings=18), 1.9, 3.0)]
    parts.append(skin(blob("face", (0.54, 0.30, 0.50), (0, -0.46, 2.66), look(SKIN), around=26, rings=16)))
    parts.append(skin(blob("jaw", (0.49, 0.28, 0.26), (0, -0.53, 2.43), look(SKIN), around=22, rings=12)))
    parts.append(skin(blob("brow", (0.42, 0.14, 0.13), (0, -0.66, 2.92), look(SKIN), around=20, rings=9)))
    parts.append(dye(blob("nose", (0.155, 0.11, 0.095), (0, -0.83, 2.68), look(NOSE, "shine"), around=14, rings=9), lambda p, n, k: mix(k, "#8fb8dc", 0.6 * max(0.0, n.z - 0.3))))
    parts += [ball((0.062 * s, -0.925, 2.655), (0.032, 0.02, 0.026), DARK, "soft", 8, 5) for s in (-1, 1)]
    for s in (-1, 1):
        parts.append(horn(s))
        parts.append(skin(blob("ear", (0.17, 0.09, 0.19), (0.74 * s, -0.04, 2.76), look(SKIN), rot=(0, 0.25 * s, 0.35 * s), around=14, rings=9)))
        parts.append(dye(blob("ear", (0.10, 0.05, 0.12), (0.77 * s, -0.11, 2.76), look(SKIN_DARK), rot=(0, 0.25 * s, 0.35 * s), around=12, rings=7)))
        for k in range(5):  # whiskers beside the face
            parts.append(furry(tuft((0.56 * s, -0.36 - 0.03 * k, 2.90 - 0.14 * k), (0.55 * s, -0.45, 0), 0.24, 0.10, 0.7), 1.9, 3.0))
    parts += coat(c, r, [(0.55, 9), (0.2, 12), (-0.15, 12), (-0.5, 11)], 7, 0.32, 0.16, lambda p: p[1] < -0.35 and abs(p[0]) < 0.86, 1.9, 3.0)
    for x, h, lean in ((-0.24, 0.17, -0.12), (-0.10, 0.27, -0.06), (0.04, 0.30, 0.03), (0.17, 0.24, 0.10), (0.29, 0.14, 0.16)):  # the top of his head
        parts.append(furry(tube("lock", [(x, -0.16, 3.22), (x + lean * 0.4, -0.20, 3.32 + h * 0.4), (x + lean, -0.24, 3.32 + h)], [0.12, 0.085, 0.006], look(FUR), around=6, steps=2), 1.9, 3.0))
    for x in (-0.30, -0.15, 0.0, 0.15, 0.30):  # hair on the forehead
        parts.append(furry(tuft((x, -0.60 + 0.25 * abs(x), 3.10 - 0.25 * abs(x)), (x * 0.4, -0.9, 0), 0.17, 0.10, 0.75), 1.9, 3.0))
    for x, k in ((-0.12, 0.8), (0.0, 1.1), (0.12, 0.8)):  # the beard
        parts.append(furry(tuft((x, -0.68, 2.27), (x, -0.45, 0), 0.24 * k, 0.095, 0.7), 1.9, 3.0))
    made("Head", parts, (0, 0, NECK))


def eyes():
    y = -0.735
    at = [(-0.225, y, 2.80), (0.225, y, 2.80)]
    made("Eyes", [dye(blob("eye", (0.135, 0.055, 0.125), q, look("#fff8e6", "shine"), around=18, rings=10)) for q in at] + [dye(blob("rim", (0.155, 0.04, 0.145), (q[0], q[1] + 0.022, q[2]), look(SKIN_DARK), around=18, rings=8)) for q in at])
    for name, q in zip(("PupilL", "PupilR"), at):
        q = (q[0] * 0.93, q[1] - 0.045, q[2] - 0.005)
        made(name, [ball(q, (0.060, 0.022, 0.066), DARK, "shine", 12, 7), ball((q[0] - 0.02, q[1] - 0.018, q[2] + 0.026), (0.018, 0.01, 0.018), "#ffffff", "glow", 7, 5)], q)
    brows = []
    for s in (-1, 1):
        o = tube("brow", [(0.08 * s, -0.805, 2.885), (0.22 * s, -0.815, 2.955), (0.40 * s, -0.72, 3.00)], [0.050, 0.062, 0.030], look("#4a78ac"), around=8, steps=3)
        brows.append(dye(o))
    made("Brows", brows, (0, -0.78, 2.93))
    spirals = []
    for q in at:
        spirals.append(dye(blob("white", (0.15, 0.05, 0.15), q, look("#f2f7ff", "shine"), around=18, rings=9)))
        line = [(q[0] + 0.0062 * t * math.cos(t * 0.75), q[1] - 0.052 + 0.0012 * t, q[2] + 0.0062 * t * math.sin(t * 0.75)) for t in range(1, 21)]
        spirals.append(tube("curl", line, 0.0125, look("#54678c"), around=5, steps=1))
    made("Dizzy", spirals, (0, y, 2.80))
    shut = []
    for q in at:
        shut.append(tube("lid", [(q[0] + 0.13 * k, q[1] - 0.01 - 0.03 * (1 - k * k), q[2] - 0.055 * (1 - k * k) + 0.01) for k in (-1, -0.5, 0, 0.5, 1)], [0.014, 0.022, 0.024, 0.022, 0.014], look("#2f4d78"), around=6, steps=2))
    made("Shut", shut, (0, y, 2.80))


def tooth(x, y, z, high, wide, up=1):
    return dye(turned([(wide, 0.0), (wide * 0.92, high * 0.4 * up), (wide * 0.5, high * 0.85 * up), (0.004, high * up)], (x, y, z), TOOTH, "shine", 9))


def mouths():
    y, z = -0.80, 2.43
    line = [(-0.27, y + 0.10, z - 0.055), (-0.15, y + 0.02, z + 0.01), (0, y, z + 0.03), (0.15, y + 0.02, z + 0.01), (0.27, y + 0.10, z - 0.055)]
    made("Grump", [tube("line", line, [0.016, 0.027, 0.028, 0.027, 0.016], look("#35577f"), around=6, steps=3), tooth(-0.235, y + 0.03, z - 0.03, 0.20, 0.068), tooth(0.235, y + 0.03, z - 0.03, 0.20, 0.068)], (0, y, z))
    lip = dye(blob("lip", (0.33, 0.06, 0.225), (0, y + 0.035, z), look(SKIN_DARK), around=22, rings=10))
    hole = dye(blob("hole", (0.29, 0.07, 0.185), (0, y + 0.01, z), look("#6b2230"), around=22, rings=10))
    made("Shout", [lip, hole, ball((0, y - 0.035, z - 0.09), (0.16, 0.04, 0.07), "#ef7f86", "soft", 14, 7)] + [tooth(0.17 * s, y - 0.045, z - 0.13, 0.12, 0.045) for s in (-1, 1)] + [tooth(0.20 * s, y - 0.04, z + 0.125, 0.10, 0.036, -1) for s in (-1, 1)]
         + [tooth(0.06 * s, y - 0.055, z + 0.16, 0.06, 0.036, -1) for s in (-1, 1)], (0, y, z))
    wave = dye(blob("hole", (0.25, 0.06, 0.11), (0, y + 0.01, z), look("#6b2230"), around=20, rings=9))
    rim = dye(blob("lip", (0.28, 0.05, 0.14), (0, y + 0.03, z), look(SKIN_DARK), around=20, rings=9))
    tongue = tube("tongue", [(0.03, y - 0.02, z - 0.03), (0.04, y - 0.10, z - 0.09), (0.05, y - 0.115, z - 0.22)], [0.085, 0.095, 0.075], look("#f2828a"), around=9, steps=3)
    made("Tongue", [rim, wave, tongue, ball((0.05, y - 0.115, z - 0.225), (0.075, 0.07, 0.06), "#f2828a", "soft", 10, 6), tooth(-0.15, y - 0.045, z + 0.075, 0.08, 0.035, -1), tooth(0.17, y - 0.045, z + 0.07, 0.08, 0.035, -1)], (0, y, z))
    smile = [(-0.25, y + 0.09, z + 0.055), (-0.13, y + 0.02, z - 0.02), (0, y, z - 0.045), (0.13, y + 0.02, z - 0.02), (0.25, y + 0.09, z + 0.055)]
    made("Smile", [tube("line", smile, [0.014, 0.025, 0.027, 0.025, 0.014], look("#35577f"), around=6, steps=3), tooth(0.13, y + 0.01, z - 0.02, 0.07, 0.036)], (0, y, z))
    made("Cheeks", [dye(blob("cheek", (0.15, 0.045, 0.11), (0.36 * s, -0.685, 2.62), look("#f07a80"), rot=(0, 0, 0.55 * s), around=14, rings=7)) for s in (-1, 1)])


def fingers(at, s, r=1.0, foot=False):
    x, y, z = at
    out = []
    if foot:
        out.append(skin(blob("sole", (0.30 * r, 0.44 * r, 0.15 * r), (x, y - 0.14 * r, z + 0.13 * r), look(SKIN), around=18, rings=10)))
        for k in range(4):
            a = (k - 1.5) * 0.40
            q = (x + 0.31 * r * math.sin(a), y - 0.14 * r - 0.42 * r * math.cos(a), z + 0.105 * r)
            out.append(skin(ball(q, (0.098 * r, 0.115 * r, 0.10 * r), SKIN, "soft", 10, 7)))
            out.append(dye(ball((q[0] + 0.05 * r * math.sin(a), q[1] - 0.075 * r, q[2] + 0.055 * r), (0.046 * r, 0.04 * r, 0.026 * r), SKIN_LIGHT, "shine", 8, 5)))
        return out
    out.append(skin(blob("palm", (0.17 * r, 0.21 * r, 0.21 * r), (x, y, z), look(SKIN), around=14, rings=9)))
    for k in range(4):
        yy = y + (k - 1.5) * 0.105 * r
        out.append(skin(tube("finger", [(x + 0.02 * s, yy, z - 0.10 * r), (x + 0.04 * s, yy * 1.0, z - 0.25 * r), (x - 0.02 * s, yy, z - 0.36 * r)], [0.072 * r, 0.072 * r, 0.052 * r], look(SKIN), around=8, steps=2)))
    out.append(skin(tube("thumb", [(x - 0.05 * s, y - 0.12 * r, z + 0.02), (x - 0.15 * r * s, y - 0.24 * r, z - 0.08 * r), (x - 0.12 * r * s, y - 0.30 * r, z - 0.20 * r)], [0.08 * r, 0.075 * r, 0.055 * r], look(SKIN), around=8, steps=2)))
    return out


def limbs():
    for s, side in ((-1, "L"), (1, "R")):
        a, b = np.array(mirror(SHOULDER, s)), np.array(mirror(ELBOW, s))
        hand = np.array((1.50 * s, -0.12, 0.98))
        parts = [furry(tube("arm", [tuple(a - (b - a) * 0.12), tuple(a * 0.6 + b * 0.4), tuple(b)], [0.36, 0.36, 0.31], look(FUR), around=15, steps=4), 0.8, 2.3), furry(ball(tuple(b), 0.31, FUR, "soft", 14, 9), 0.8, 2.3), furry(ball(tuple(a), 0.37, FUR, "soft", 14, 9), 0.8, 2.3)]
        rnd = random.Random(5)
        for t, n in ((0.05, 7), (0.55, 8), (0.95, 8)):
            m = a + (b - a) * t
            for k in range(n):
                w = TAU * (k + rnd.random() * 0.4) / n
                out = np.array((math.cos(w) * 0.8, math.sin(w), 0.0))
                parts.append(furry(tuft(m + out * 0.30, out, 0.36, 0.16, 0.5), 0.8, 2.3))
        made("Arm" + side, parts, tuple(a))
        parts = [furry(tube("arm", [tuple(b), tuple((b + hand) / 2), tuple(hand + np.array((0, 0, 0.12)))], [0.30, 0.31, 0.25], look(FUR), around=15, steps=3), 0.8, 2.3)]
        for t, n in ((0.35, 9), (0.78, 10)):
            m = b + (hand - b) * t
            for k in range(n):
                w = TAU * (k + rnd.random() * 0.4) / n
                out = np.array((math.cos(w), math.sin(w), 0.0))
                parts.append(furry(tuft(m + out * 0.25, out, 0.36, 0.15, 0.5), 0.8, 2.3))
        parts += fingers(tuple(hand + np.array((0.02 * s, -0.02, -0.12))), s, 1.42)
        made("Hand" + side, parts, tuple(b))
        x, y, z = mirror(LEG, s)
        parts = [furry(tube("leg", [(x * 0.9, y, z + 0.05), (x * 1.04, y, 0.58), (x * 1.10, y, 0.26)], [0.44, 0.42, 0.34], look(FUR), around=16, steps=3), 0.0, 1.4)]
        for h, n, r in ((0.72, 9, 0.38), (0.44, 11, 0.36)):
            for k in range(n):
                w = TAU * (k + rnd.random() * 0.4) / n
                out = np.array((math.cos(w), math.sin(w), 0.0))
                parts.append(furry(tuft(np.array((x * 1.06, y, h)) + out * r, out, 0.36, 0.16, 0.5), 0.0, 1.4))
        parts += fingers((x * 1.12, y - 0.04, 0.0), s, 1.05, True)
        made("Leg" + side, parts, (x, y, z))


def yeti():
    body()
    head()
    eyes()
    mouths()
    limbs()


# --- his things ---

def yeti_kid():
    """0.95 m high. Body, ArmL, ArmR (shoulders), LegL, LegR, Hat, Scarf: the game shows the hat or the scarf."""
    parts = [furry(blob("fur", (0.25, 0.22, 0.27), (0, 0, 0.36), look(FUR), around=16, rings=10), 0.1, 0.7), furry(blob("head", (0.29, 0.26, 0.26), (0, -0.01, 0.72), look(FUR), around=18, rings=11), 0.4, 1.0)]
    parts.append(skin(blob("face", (0.215, 0.12, 0.185), (0, -0.185, 0.71), look(SKIN), around=16, rings=10)))
    parts.append(ball((0, -0.315, 0.72), (0.045, 0.035, 0.03), NOSE, "shine", 9, 6))
    for s in (-1, 1):
        parts += [ball((0.09 * s, -0.288, 0.765), (0.030, 0.02, 0.036), DARK, "shine", 9, 6), ball((0.085 * s, -0.306, 0.778), 0.010, "#ffffff", "glow", 6, 4), ball((0.155 * s, -0.255, 0.685), (0.040, 0.02, 0.026), "#f59aa0", "soft", 9, 5)]
        parts.append(horn(s, 0.42, (0.20, 0.0, 0.90), 0.15))
        parts.append(furry(tuft((0.24 * s, -0.08, 0.62), (0.7 * s, -0.4, 0), 0.12, 0.06, 0.6), 0.4, 1.0))
    parts += [dye(blob("mouth", (0.10, 0.03, 0.058), (0, -0.292, 0.635), look("#7a2636"), around=14, rings=7)), ball((0.01, -0.315, 0.615), (0.055, 0.02, 0.028), "#f2828a", "soft", 9, 5), tooth(-0.055, -0.315, 0.675, 0.035, 0.016, -1), tooth(0.055, -0.315, 0.675, 0.035, 0.016, -1)]
    parts += coat((0, 0, 0.36), (0.25, 0.22, 0.27), [(0.2, 9), (-0.3, 9), (-0.7, 7)], 4, 0.11, 0.065, None, 0.1, 0.7)
    parts += coat((0, -0.01, 0.72), (0.29, 0.26, 0.26), [(0.6, 7), (0.1, 8)], 5, 0.10, 0.06, lambda p: p[1] < -0.3, 0.4, 1.0)
    made("Body", parts)
    for s, side in ((-1, "L"), (1, "R")):
        made("Arm" + side, [furry(tube("arm", [(0.20 * s, 0, 0.50), (0.33 * s, -0.02, 0.38), (0.36 * s, -0.03, 0.27)], [0.085, 0.09, 0.075], look(FUR), around=10, steps=2), 0.1, 0.7), skin(ball((0.365 * s, -0.035, 0.21), (0.06, 0.07, 0.075), SKIN, "soft", 10, 7))], (0.20 * s, 0, 0.50))
        made("Leg" + side, [furry(tube("leg", [(0.115 * s, 0, 0.24), (0.125 * s, 0, 0.10)], [0.12, 0.11], look(FUR), around=10, steps=1), 0.0, 0.5), skin(blob("foot", (0.095, 0.145, 0.055), (0.13 * s, -0.05, 0.05), look(SKIN), around=12, rings=7))], (0.115 * s, 0, 0.22))
    hat = [dye(turned([(0.300, 0.0), (0.305, 0.11), (0.27, 0.19), (0.17, 0.27), (0.01, 0.30)], (0, 0.0, 0.83), RED, "soft", 20)), dye(ring((0, 0, 0.87), 0.295, 0.052, "#c93a3a", "soft", 20, 8)), ball((0, 0, 1.16), 0.085, "#f7e2a8", "soft", 10, 7)]
    hat.append(tube("zig", [(0.292 * math.sin(TAU * k / 20), -0.292 * math.cos(TAU * k / 20), 0.955 + 0.022 * (-1) ** k) for k in range(20)], 0.014, look(YELLOW), around=5, steps=1, closed=True))
    made("Hat", hat)
    made("Scarf", scarf_ring((0, -0.01, 0.52), 0.215, 0.20, 0.045, 0.0, 20) + scarf_end((0.12, -0.215, 0.50), 0.10, 0.20, 0.035, 4))


def snowy(o, low="#a8c6e8"):
    return dye(o, lambda p, n, c: mix(c, low, 0.6 * max(0.0, 0.25 - n.z)))


def yeti_ball():
    """1 m radius, its middle at the origin; the print of his hand in front."""
    o = blob("snow", (1.0, 1.0, 1.0), (0, 0, 0), look(SNOW), around=30, rings=20)
    for v in o.data.vertices:
        p = v.co
        v.co = p * (1 + 0.035 * math.sin(4 * p.x + 1) * math.sin(5 * p.y) + 0.03 * math.sin(6 * p.z + 3 * p.x))
    parts = [snowy(o)]
    dent = "#a9c8e8"
    parts.append(dye(blob("palm", (0.33, 0.05, 0.29), (0.02, -0.97, -0.14), look(dent), rot=(0.12, 0, 0), around=18, rings=7)))
    for x0, z0, x1, z1 in ((-0.20, 0.10, -0.34, 0.42), (-0.05, 0.14, -0.10, 0.56), (0.11, 0.14, 0.14, 0.55), (0.25, 0.08, 0.36, 0.38), (-0.26, -0.18, -0.56, 0.02)):
        def on(x, z):
            return (x, -math.sqrt(max(0.05, 1.015 - x * x - z * z)), z)
        parts.append(dye(tube("finger", [on(x0, z0), on((x0 + x1) / 2, (z0 + z1) / 2), on(x1, z1)], [0.085, 0.085, 0.07], look(dent), around=7, steps=2)))
    made("Ball", parts)


def yeti_wave():
    """One piece of the rolling wave: 0.9 m wide, runs to -Y."""
    parts = [snowy(blob("snow", (0.50, 0.34, 0.42), (0.0, 0, 0.22), look(SNOW), around=16, rings=9)), snowy(blob("snow", (0.30, 0.28, 0.30), (0.42, 0.02, 0.18), look(SNOW), around=12, rings=7)), snowy(blob("snow", (0.28, 0.26, 0.28), (-0.42, -0.04, 0.16), look(SNOW), around=12, rings=7))]
    for q, r, t in (((0.10, -0.20, 0.46), 0.26, 0.5), ((-0.30, -0.12, 0.40), 0.19, 1.1)):
        o = box((0, 0, 0), (r * 1.4, r * 1.4, r * 1.4), ICE, "shine", 0.05, edge=ICE_LIGHT)
        parts.append(place(o, q, (0.5, 0.3, t)))
    parts.append(snowy(blob("crest", (0.34, 0.20, 0.16), (0.02, -0.16, 0.56), look(SNOW), around=12, rings=7)))
    made("Wave", parts)


def yeti_icicle():
    """1.7 m, the tip at the origin."""
    rnd = random.Random(2)
    prof = [(0.004, 0.0), (0.13, 0.32), (0.24, 0.75), (0.33, 1.15), (0.36, 1.40)]
    n, v, f = 8, [], []
    for i, (r, z) in enumerate(prof):
        for k in range(n):
            q = r * rnd.uniform(0.86, 1.14)
            v.append((q * math.cos(TAU * (k + 0.5 * (i % 2)) / n), q * math.sin(TAU * (k + 0.5 * (i % 2)) / n), z))
    for i in range(len(prof) - 1):
        for k in range(n):
            f += [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + k), (i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k)]
    o = shapes._object("ice", v, shapes._outwards(v, [list(q) for q in f]), look(ICE, "shine"))
    for p in o.data.polygons:
        p.use_smooth = False
    parts = [dye(o, lambda p, m, c: mix(mix(c, ICE_LIGHT, 0.9 * max(0.0, 0.5 * m.x - 0.4 * m.y)), ICE_DARK, 0.5 * max(0.0, -m.x)))]
    parts.append(snowy(blob("snow", (0.50, 0.48, 0.24), (0, 0, 1.52), look(SNOW), around=16, rings=9)))
    for k in range(7):
        a = TAU * k / 7
        x, y = 0.40 * math.cos(a), 0.38 * math.sin(a)
        parts.append(snowy(blob("drip", (0.13, 0.13, 0.15), (x, y, 1.40), look(SNOW), around=9, rings=6)))
        if k % 2:
            parts.append(dye(turned([(0.004, -0.38), (0.05, -0.12), (0.075, 0.05)], (x, y, 1.36), ICE_LIGHT, "shine", 7)))
    made("Icicle", parts)


def yeti_slipper():
    """1.35 m long, looks to -Y, its middle at the origin, 0.6 high; toes like his feet."""
    blue, dark, wool = "#6fb1e4", "#3a6fae", "#f7eedd"
    parts = [dye(blob("sole", (0.42, 0.72, 0.09), (0, 0, -0.22), look(dark), around=24, rings=7))]
    parts.append(dye(blob("toe", (0.40, 0.44, 0.30), (0, -0.28, -0.02), look(blue), around=22, rings=12), lambda p, n, c: mix(mix(c, "#b5dcf7", 0.4 * max(0.0, n.z)), dark, 0.4 * max(0.0, -n.z))))
    parts.append(dye(blob("heel", (0.37, 0.34, 0.24), (0, 0.38, -0.05), look(blue), around=20, rings=10), lambda p, n, c: mix(c, dark, 0.4 * max(0.0, -n.z))))
    parts += [dye(blob("side", (0.12, 0.40, 0.20), (0.29 * s, 0.10, -0.04), look(blue), around=14, rings=9)) for s in (-1, 1)]
    parts.append(dye(blob("hole", (0.24, 0.30, 0.05), (0, 0.32, 0.15), look("#c9b393"), around=16, rings=5)))
    rim = [(0.29 * math.sin(a), 0.32 - 0.35 * math.cos(a), 0.17 + 0.05 * math.cos(a)) for a in np.arange(14) * TAU / 14]
    parts += [ball(q, 0.115 + 0.015 * (k % 2), wool, "soft", 9, 6) for k, q in enumerate(rim)]
    parts += [ball((x, -0.10 - 0.05 * math.cos(x * 4), 0.26 - 0.9 * x * x), 0.10, wool, "soft", 9, 6) for x in (-0.32, -0.2, -0.07, 0.07, 0.2, 0.32)]
    parts.append(ball((0, -0.42, 0.29), 0.12, wool, "soft", 12, 8))
    for k in range(5):
        a = (k - 2) * 0.36
        q = (0.38 * math.sin(a), -0.28 - 0.43 * math.cos(a), -0.09)
        parts += [dye(ball(q, (0.095, 0.10, 0.09), blue, "soft", 10, 7)), ball((q[0] * 1.05, q[1] - 0.07, q[2] + 0.045), (0.042, 0.03, 0.025), "#cfeafc", "shine", 7, 5)]
    made("Slipper", parts)


def yeti_cup():
    """A mug of cocoa, 0.75 m high."""
    parts = [dye(turned([(0.20, 0.0), (0.24, 0.02), (0.24, 0.07), (0.27, 0.10), (0.33, 0.30), (0.345, 0.56), (0.30, 0.56)], (0, 0, 0), "#f9bf3a", "shine", 24), lambda p, n, c: mix(c, RED, 1.0 if p.z < 0.075 else 0.0))]
    parts += [ring((0, 0, 0.57), 0.335, 0.045, RED, "shine", 24, 8), dye(turned([(0.31, 0.575), (0.01, 0.585)], (0, 0, 0), "#6b3c26", "soft", 20))]
    parts.append(tube("ear", [(0.30, 0, 0.46), (0.50, 0, 0.47), (0.56, 0, 0.32), (0.46, 0, 0.18), (0.29, 0, 0.17)], 0.048, look("#f5ac2c", "shine"), around=8, steps=3))
    for k in range(5):
        a = TAU * k / 5
        parts.append(place(box((0, 0, 0), (0.15, 0.12, 0.10), "#fffaf2", "soft", 0.03), (0.17 * math.cos(a), 0.17 * math.sin(a), 0.61), (0.2, 0.15 * k, a)))
    for s in (-1, 1):
        parts.append(place(ball((0, 0, 0), (0.075, 0.03, 0.10), RED, "shine", 12, 7), (0.045 * s, -0.338, 0.345), (0, 0.6 * s, 0)))
    parts.append(place(box((0, 0, 0), (0.095, 0.045, 0.095), RED, "shine", 0.02), (0, -0.325, 0.29), (0, math.pi / 4, 0)))
    made("Cup", parts)


def yeti_chest():
    """1.6 m wide, open, full of coins, his scarf hangs over the edge."""
    parts = [box((0, 0, 0.42), (1.60, 1.0, 0.80), WOOD, "soft", 0.05)]
    parts += [box((0, -0.505, 0.18 + 0.24 * k), (1.50, 0.02, 0.02), WOOD_DARK) for k in range(3)]
    for s in (-1, 1):
        for y in (-0.5, 0.5):
            parts.append(box((0.76 * s, y, 0.42), (0.16, 0.10, 0.86), GOLD_DARK, "shine", 0.03))
    parts += [box((0, y, z), (1.64, 0.10, 0.09), GOLD, "shine", 0.025) for y in (-0.49, 0.49) for z in (0.07, 0.80)] + [box((0.79 * s, 0, 0.80), (0.10, 1.0, 0.09), GOLD, "shine", 0.025) for s in (-1, 1)]
    parts.append(box((0, -0.53, 0.70), (0.26, 0.06, 0.26), GOLD, "shine", 0.05))
    parts.append(ball((0, -0.565, 0.70), (0.035, 0.02, 0.05), DARK, "soft", 8, 5))
    parts += [place(ball((0, 0, 0), (0.22, 0.03, 0.12), GOLD, "shine", 14, 8), (-0.05, -0.51, 0.34)), place(box((0, 0, 0), (0.14, 0.04, 0.14), GOLD, "shine", 0.02), (0.20, -0.51, 0.34), (0, math.pi / 4, 0))]
    lid = [place(shapes.sheet("lid", lambda u, v: ((u - 0.5) * 1.6, 0.52 * math.cos(math.pi * v), 0.42 * math.sin(math.pi * v)), 1, 10, look(WOOD)), (0, 0, 0))]
    lid += [shapes.sheet("band", lambda u, v, x=x: (x + (u - 0.5) * 0.15, 0.55 * math.cos(math.pi * v), 0.45 * math.sin(math.pi * v)), 1, 10, look(GOLD_DARK, "shine")) for x in (-0.74, 0.0, 0.74)]
    lid += [box((0, 0, 0.0), (1.58, 1.02, 0.03), WOOD_DARK)] + [dye(ball((0.80 * s, 0, 0.02), (0.02, 0.50, 0.42), WOOD, "soft", 16, 8)) for s in (-1, 1)]
    for o in lid[:4]:
        if sum(p.normal.z for p in o.data.polygons) < 0:
            o.data.flip_normals()
    parts += [place(o, (0, 0.62, 1.12), (-1.15, 0, 0)) for o in lid]
    rnd = random.Random(8)
    for k in range(46):
        x, y = rnd.uniform(-0.68, 0.68), rnd.uniform(-0.38, 0.38)
        parts.append(coin((x, y, 0.80 + 0.30 * (1 - (x / 0.8) ** 2) * (1 - (y / 0.55) ** 2) + rnd.uniform(-0.03, 0.03)), 0.14, (rnd.uniform(-0.7, 0.7), rnd.uniform(-0.7, 0.7), 0)))
    parts.append(dye(ball((0, 0, 0.78), (0.72, 0.44, 0.24), GOLD_DARK, "shine", 14, 7)))
    parts += scarf_end((0.52, -0.60, 0.90), 0.26, 0.62, 0.07) + [box((0.52, -0.42, 0.92), (0.26, 0.40, 0.08), TEAL, "soft", 0.03)]
    made("Chest", parts)


def yeti_pillow():
    parts = []
    o = blob("pillow", (0.62, 0.26, 0.44), (0, 0, 0), look("#cfe6fa"), around=26, rings=14)
    for v in o.data.vertices:  # corners
        p = v.co
        k = 1 + 0.42 * min(1.0, abs(p.x / 0.62) * abs(p.z / 0.44) * 2.0) ** 1.5
        v.co = (p.x * k, p.y * (1.0 - 0.3 * (k - 1)), p.z * k)
    parts.append(dye(o, lambda p, n, c: mix(mix(c, "#ffffff", 0.6 * max(0.0, n.z)), "#8fb4dc", 0.4 * max(0.0, -n.z))))
    made("Pillow", parts)


if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for piece in (yeti, yeti_kid, yeti_ball, yeti_wave, yeti_icicle, yeti_slipper, yeti_cup, yeti_chest, yeti_pillow):
        if not names or piece.__name__ in names:
            shapes.reset()
            piece()
            shapes.export("battle/" + piece.__name__)
