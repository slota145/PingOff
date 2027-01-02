"""What the heroes wear on their heads and shoulders: assets/models/wear/{icecrown,bughelmet,bubble,bolthelmet,puffhood,robohelmet,nighthood,magiccap}.glb (made round the middle of the head of Kaniek, as in wear_head_2.py) and
assets/models/city/x_*.glb (what hangs on the suits or flies out of them). The front is -Y. Usage: tools/blender/build.sh "hero_wear.py" """
import math
import os
import random
import sys

from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
from city_kit import TAU, Mason, reset  # noqa: E402
from furniture_kit import made  # noqa: E402

LIGHT, MID, DARK = "#eafaff", "#a9e2f8", "#63bde6"


def crystal(c, at, lean, tall, r):
    """A six-sided crystal standing on at, leaning by (x, y)."""
    c.at(at, (lean[1], lean[0], 0)).lathe([(r * 0.7, 0), (r, tall * 0.55), (0, tall)], lambda i, k: (LIGHT, MID, DARK)[(k + i) % 3], 6, sharp=5)
    c.at()


def crown():
    c = Mason()
    R = 0.405
    rows = []
    for k in range(33):  # a band over the forehead, higher at the front
        a = TAU * k / 32
        up = 0.155 + 0.075 * max(0.0, math.cos(a)) ** 3
        r = math.sqrt(max(0.0, R * R - up * up))
        rows.append((math.sin(a) * (r + 0.01), -math.cos(a) * (r + 0.01) * 0.93, up))
    for p, q in zip(rows, rows[1:]):
        o = ((p[0] + q[0]), (p[1] + q[1]), 0.1)
        for lo, hi, a, b, x, y in ((-0.035, 0.0, DARK, MID, 1.0, 1.05), (0.0, 0.035, MID, LIGHT, 1.05, 0.98)):
            c.face([(p[0] * x, p[1] * x, p[2] + lo), (q[0] * x, q[1] * x, q[2] + lo), (q[0] * y, q[1] * y, q[2] + hi), (p[0] * y, p[1] * y, p[2] + hi)], [a, a, b, b], out=o)
    for a, tall, r in ((0, 0.30, 0.062), (0.42, 0.20, 0.048), (-0.42, 0.20, 0.048), (0.82, 0.16, 0.042), (-0.82, 0.16, 0.042), (1.25, 0.12, 0.036), (-1.25, 0.12, 0.036), (0.2, 0.13, 0.036), (-0.2, 0.13, 0.036)):
        up = 0.155 + 0.075 * max(0.0, math.cos(a)) ** 3
        rr = math.sqrt(R * R - up * up) * 1.0
        crystal(c, (math.sin(a) * rr, -math.cos(a) * rr * 0.95, up), (math.sin(a) * 0.35, math.cos(a) * 0.12), tall, r)
    return c


def shoulder():
    c = Mason()
    for x, y, lean, tall, r in ((0, 0, (0.55, 0), 0.20, 0.055), (0.0, -0.08, (0.9, 0.35), 0.15, 0.045), (0.0, 0.08, (0.9, -0.35), 0.15, 0.045), (0.03, 0.0, (1.3, 0), 0.13, 0.045), (-0.05, -0.04, (0.1, 0.25), 0.13, 0.04)):
        crystal(c, (x, y, 0), lean, tall, r)
    return c


def helmet():
    """Green, down to the cheeks, with two feelers."""
    c = Mason()
    GREEN, DEEP, LIGHT = "#6fae3c", "#4c8429", "#93cf55"
    around, rows = 40, 9

    def edge(a):  # a = 0 in front; the face stays free
        k = max(0.0, math.cos(a))
        return 0.225 * k ** 0.5 - 0.15 * (1 - k ** 0.5) if k > 0 else -0.15 - 0.06 * -math.cos(a)

    def at(a, t, r):
        z = edge(a) + (r - edge(a)) * math.sin(t * math.pi / 2)
        flat = math.sqrt(max(0.0, r * r - z * z))
        return (math.sin(a) * flat, -math.cos(a) * flat * 0.95, z + 0.012)
    for r, out in ((0.462, 1), (0.436, -1)):
        for i in range(rows):
            for k in range(around):
                a, b = TAU * k / around, TAU * (k + 1) / around
                p = [at(a, i / rows, r), at(b, i / rows, r), at(b, (i + 1) / rows, r), at(a, (i + 1) / rows, r)]
                n = [tuple(out * v for v in q) for q in p]
                low, high = (DEEP if i == 0 else GREEN, GREEN if i < 5 else LIGHT) if out > 0 else (DEEP, DEEP)
                c.face(p, [low, low, high, high], n)
    rim = [at(TAU * k / around, 0, 0.449) for k in range(around)]
    c.tube(rim, 0.022, "#3f7322", 6, closed=True)
    for s in (-1, 1):
        c.tube([(s * 0.15, -0.1, 0.42), (s * 0.19, -0.12, 0.56), (s * 0.28, -0.14, 0.66), (s * 0.37, -0.15, 0.71)], 0.018, "#2f3446", 6, steps=2)
        c.ball((s * 0.15, -0.1, 0.43), (0.045, 0.045, 0.03), "#2f3446", 8, 4)
        c.ball((s * 0.4, -0.15, 0.73), 0.066, "#ffc93a", 10, 7)
    return [("Body", c)]


def bubble():
    """A round helmet of glass full of water, with a ring round the face and caps at the sides."""
    c, g = Mason(), Mason()
    g.ball((0, 0.0, 0.045), 0.57, "#dff8ff", 22, 13)
    RING, DARK = "#a9c3d8", "#6f8ea8"
    ring = [(0.385 * math.cos(a), -0.425 - 0.02 * abs(math.sin(a)), 0.03 + 0.315 * math.sin(a)) for a in [TAU * k / 30 for k in range(30)]]
    c.tube(ring, 0.028, RING, 7, closed=True, up=(0, 1, 0))
    for s in (-1, 1):
        c.at((s * 0.555, 0, 0.03), (0, s * math.pi / 2, 0)).lathe([(0.14, 0), (0.14, 0.05), (0.09, 0.09)], [DARK, RING], 12)
    c.at()
    for x, y, z, r in ((0.3, -0.05, 0.72, 0.045), (0.38, -0.02, 0.86, 0.03), (0.22, 0.0, 0.84, 0.022)):
        g.ball((x, y, z), r, "#dff8ff", 8, 5)
    return [("Body", c), ("Glass", g)]


def shell(c, edge, colors, low, r=0.462, around=40, rows=9, inside="#3a3f52", open_=0.0):
    """A cap with an open face: edge(a) = how high it begins, a = 0 in front; colors(a, t) = the colour there."""
    def at(a, t, r_):
        z = edge(a) + (r_ - edge(a)) * math.sin(t * math.pi / 2)
        flat = math.sqrt(max(0.0, r_ * r_ - z * z))
        return (math.sin(a) * flat, -math.cos(a) * flat * 0.95, z + 0.012)
    for rr, out in ((r, 1), (r - 0.026, -1)):
        for i in range(rows):
            for k in range(around):
                a, b = TAU * k / around, TAU * (k + 1) / around
                p = [at(a, i / rows, rr), at(b, i / rows, rr), at(b, (i + 1) / rows, rr), at(a, (i + 1) / rows, rr)]
                n = [tuple(out * v for v in q) for q in p]
                col = colors((a + b) / 2, (i + 0.5) / rows) if out > 0 else inside
                c.face(p, col, n)
    c.tube([at(TAU * k / around, 0, r - 0.013) for k in range(around)], 0.022, low, 6, closed=True)
    return at


def face_edge(top, side, back):
    """Free in front of the face up to top, down to side at the cheeks and to back behind."""
    def edge(a):
        k = max(0.0, math.cos(a))
        return top * k ** 0.5 + side * (1 - k ** 0.5) if k > 0 else side + (back - side) * -math.cos(a)
    return edge


def near(a, b):
    return abs((a - b + math.pi) % TAU - math.pi)


def bolt():
    """Red and yellow, swept back, with a fin and round caps over the ears."""
    c = Mason()
    RED, DEEP, YELLOW = "#e0352f", "#a8231f", "#ffcf30"

    def colors(a, t):
        for s in (0.62, -0.62, 2.5, -2.5):
            if near(a, s) < 0.2 and t < 0.86:
                return YELLOW
        return RED
    shell(c, face_edge(0.215, -0.2, -0.22), colors, DEEP)
    # the fin: a flame that leans back
    rows = [(-0.20, 0.42, 0.05), (-0.17, 0.60, 0.055), (-0.02, 0.77, 0.05), (0.20, 0.87, 0.03), (0.42, 0.90, 0.004)]
    back = [(0.26, 0.37), (0.24, 0.50), (0.25, 0.64), (0.31, 0.78), (0.42, 0.90)]
    for i in range(4):
        (y0, z0, w0), (y1, z1, w1) = rows[i], rows[i + 1]
        (b0, h0), (b1, h1) = back[i], back[i + 1]
        m0, m1 = ((y0 + b0) / 2, (z0 + h0) / 2), ((y1 + b1) / 2, (z1 + h1) / 2)
        for s in (-1, 1):
            out = (s, 0, 0.1)
            c.face([(0, y0, z0), (s * w0, *m0), (s * w1, *m1), (0, y1, z1)], YELLOW, out=(s, -0.6, 0.3))
            c.face([(s * w0, *m0), (0, b0, h0), (0, b1, h1), (s * w1, *m1)], RED, out=out)
    for s in (-1, 1):
        c.at((s * 0.44, 0.02, -0.02), (0, s * math.pi / 2, 0)).lathe([(0.115, 0), (0.115, 0.045), (0.07, 0.075)], [YELLOW, "#ffe27a"], 14)
        c.at((s * 0.515, 0.02, -0.02), (0, s * math.pi / 2, 0)).lathe([(0.05, 0), (0.0, 0.02)], RED, 10)
    c.at()
    return [("Body", c)]


def fluff(c, ring, r, color, low, tall, out=1.0, seed=1, both=False):
    """Tufts of fur along a ring of (point, outward)."""
    dice = random.Random(seed)
    for p, n in ring:
        d = [n[i] + dice.uniform(-0.28, 0.28) for i in range(3)]
        long = math.sqrt(sum(v * v for v in d))
        d = [v / long for v in d]
        t = tall * dice.uniform(0.75, 1.25)
        c.tube([p, [p[i] + d[i] * t * 0.55 for i in range(3)], [p[i] + d[i] * t for i in range(3)]], [r, r * 0.72, 0.004], [low, color], 5)


def puff():
    """A hood of white fur round the face."""
    c = Mason()
    FUR, LOW = "#fffaf0", "#dccfbd"
    edge = face_edge(0.235, -0.24, -0.26)
    at = shell(c, edge, lambda a, t: FUR if (int(a * 6.3) + int(t * 9)) % 3 else "#f3eadc", LOW, r=0.475, inside=LOW)
    ring = []
    for k in range(34):  # the thick edge round the face and the neck
        a = TAU * k / 34
        p = at(a, 0.0, 0.47)
        n = (p[0] * 1.2, p[1] * 1.3 - 0.12 * math.cos(a), p[2] * 0.9 + 0.05)
        ring.append((p, n))
    fluff(c, ring, 0.062, FUR, LOW, 0.15, seed=3)
    for t, n_ in ((0.25, 20), (0.5, 15), (0.75, 9)):
        ring = []
        for k in range(n_):
            a = TAU * (k + t) / n_
            p = at(a, t, 0.455)
            ring.append((p, (p[0], p[1] + 0.16, p[2] - 0.1)))
        fluff(c, ring, 0.085, FUR, "#efe5d6", 0.15, seed=int(t * 20))
    for s in (-1, 1):  # round ears
        c.ball((s * 0.27, 0.02, 0.40), (0.115, 0.07, 0.115), FUR, 10, 7)
        c.ball((s * 0.27, -0.045, 0.40), (0.07, 0.03, 0.07), "#f3b9ae", 8, 5)
    return [("Body", c)]


def robo():
    """Of silver, with lamps over the ears and two aerials."""
    c = Mason()
    STEEL, LIGHT, DARK, TEAL = "#b9c8d4", "#e6eef4", "#7d8fa0", "#36d6e0"

    def colors(a, t):
        if near(a, 0) < 0.26 and t > 0.25:
            return LIGHT
        if near(a, 1.25) < 0.07 or near(a, -1.25) < 0.07 or 0.42 < t < 0.52:
            return DARK
        return STEEL
    shell(c, face_edge(0.225, -0.27, -0.27), colors, DARK)
    c.tube([(0.36 * math.sin(a), -0.20 - 0.17 * math.cos(a), -0.285) for a in [-1.2 + 2.4 * k / 10 for k in range(11)]], 0.045, STEEL, 7)
    for s in (-1, 1):
        c.at((s * 0.44, 0.0, 0.0), (0, s * math.pi / 2, 0)).lathe([(0.135, 0), (0.135, 0.06), (0.10, 0.09)], [DARK, LIGHT], 14)
        c.at((s * 0.53, 0.0, 0.0), (0, s * math.pi / 2, 0)).lathe([(0.085, 0), (0.06, 0.03), (0.0, 0.04)], TEAL, 12, kind="glow")
        c.at()
        c.stick((s * 0.47, 0.03, 0.10), (s * 0.49, 0.05, 0.50), 0.017, DARK, 6, 0.012)
        c.ball((s * 0.49, 0.05, 0.53), 0.05, TEAL, 9, 6, kind="glow")
    return [("Body", c)]


def night():
    """A dark hood like the head of a bird: a golden beak over the forehead, a crest of feathers behind."""
    c = Mason()
    BLUE, DEEP, LIGHT = "#2c4484", "#1b2a58", "#4764b0"
    shell(c, face_edge(0.235, -0.25, -0.28), lambda a, t: LIGHT if near(a, 0) < 0.3 and t > 0.45 else BLUE, DEEP, r=0.468)
    # three feathers
    for x, lean, long in ((0.0, 0.30, 0.34), (0.11, 0.38, 0.25), (-0.11, 0.38, 0.25)):
        p = [(x, 0.05, 0.42), (x * 1.3, 0.05 + lean * 0.45, 0.42 + long * 0.75), (x * 1.6, 0.05 + lean, 0.42 + long)]
        c.tube(p, [0.075, 0.06, 0.006], [BLUE, LIGHT], 6, steps=2, wide=0.55)
    c.at((0, -0.415, 0.235), (1.95, 0, 0)).lathe([(0.085, 0), (0.06, 0.07), (0.0, 0.16)], ["#ffcb3d", "#f0a01e"], 8, sharp=60)
    c.at()
    for s in (-1, 1):
        c.ball((s * 0.155, -0.375, 0.285), (0.062, 0.03, 0.05), "#fff3c4", 9, 6)
        c.ball((s * 0.148, -0.398, 0.282), (0.03, 0.02, 0.032), "#1b2038", 8, 5)
        c.tube([(s * 0.235, -0.345, 0.335), (s * 0.15, -0.395, 0.345), (s * 0.085, -0.425, 0.315)], 0.02, DEEP, 5)
    return [("Body", c)]


def star(c, at, r, color, n):
    """A flat star on a round thing, looking along n."""
    f = Vector(n).normalized()
    s = f.cross(Vector((0, 0, 1)))
    s = s.normalized() if s.length > 0.01 else Vector((1, 0, 0))
    u = s.cross(f)
    pts = [Vector(at) + s * math.sin(TAU * k / 10) * r * (1 if k % 2 == 0 else 0.45) + u * math.cos(TAU * k / 10) * r * (1 if k % 2 == 0 else 0.45) for k in range(10)]
    for k in range(10):
        c.face([at, pts[k], pts[(k + 1) % 10]], color, out=n)


def magic():
    """A cap of violet velvet with a golden hem and stars."""
    c = Mason()
    VIOLET, DEEP, GOLD_ = "#7b3fc0", "#56288f", "#ffcb45"

    def edge(a):
        return 0.20 + 0.03 * abs(math.sin(a)) - 0.10 * max(0.0, math.cos(a)) ** 14 - 0.10 * max(0.0, -math.cos(a))
    at = shell(c, edge, lambda a, t: VIOLET if (int(a * 2.55) % 2) else "#6c35ad", GOLD_, r=0.458)
    c.tube([at(TAU * k / 40, 0, 0.458) for k in range(40)], 0.032, GOLD_, 7, closed=True)
    c.ball((0, 0, 0.475), (0.05, 0.05, 0.045), GOLD_, 9, 6)
    for a, t, r in ((0.0, 0.5, 0.072), (0.75, 0.42, 0.055), (-0.75, 0.42, 0.055), (1.7, 0.5, 0.06), (-1.7, 0.5, 0.06), (2.7, 0.4, 0.06), (0.4, 0.75, 0.035), (-0.5, 0.78, 0.035)):
        p = at(a, t, 0.467)
        star(c, p, r, "#ffe07a", p)
    return [("Body", c)]


def jetpack():
    """Two rockets for the back, the flames hang below (Flame0, Flame1)."""
    c = Mason()
    STEEL, LIGHT, DARK, TEAL = "#b9c8d4", "#e6eef4", "#6e8092", "#36d6e0"
    c.box((-0.16, 0.0, -0.16), (0.32, 0.12, 0.34), DARK, 0.03)
    out = [("Body", c)]
    for k, s in enumerate((-1, 1)):
        x = s * 0.235
        c.at((x, 0.06, -0.34)).lathe([(0.075, 0), (0.10, 0.03), (0.115, 0.12), (0.115, 0.40), (0.09, 0.54), (0.045, 0.64), (0.0, 0.68)], [DARK, STEEL, LIGHT, STEEL, TEAL, TEAL], 12)
        c.at((x, 0.06, -0.44)).lathe([(0.085, 0), (0.05, 0.10)], DARK, 12, caps=False)
        c.at()
        c.tube([(x + 0.118 * math.cos(a), 0.06 + 0.118 * math.sin(a), -0.02) for a in [TAU * j / 12 for j in range(12)]], 0.018, TEAL, 5, closed=True, kind="glow")
        f = Mason()
        f.at((x, 0.06, -0.43)).lathe([(0.0, -0.52), (0.055, -0.30), (0.075, -0.10), (0.05, 0.0)], ["#3fb6ff", "#8fe8ff", "#e8fdff"], 9, kind="glow")
        out.append(("Flame%d" % k, f, (x, 0.06, -0.43)))
    return out


def tall_collar():
    """Stands up round the back of the head, open in front. Radius 1 at the neck."""
    c = Mason()
    VIOLET, DEEP, GOLD_ = "#7b3fc0", "#4b2380", "#ffcb45"
    n = 26

    def p(k, up):
        a = -2.35 + 4.7 * k / n  # 0 = behind
        lift = math.cos(a / 2.6) ** 1.2
        r = 1.0 + 0.42 * up
        return (math.sin(a) * r, math.cos(a) * r, -0.06 + up * (0.18 + 0.42 * lift))
    for k in range(n):
        for lo, hi in ((0, 0.5), (0.5, 1.0)):
            q = [p(k, lo), p(k + 1, lo), p(k + 1, hi), p(k, hi)]
            o = (q[0][0], q[0][1], -0.4)
            c.face(q, VIOLET, out=o)
            c.face(q, DEEP, out=tuple(-v for v in o))
    c.tube([p(k, 1.0) for k in range(n + 1)], 0.035, GOLD_, 6)
    return [("Body", c)]


def gem():
    c = Mason()
    c.lathe([(0.0, -0.11), (0.055, -0.04), (0.055, 0.04), (0.0, 0.11)], lambda i, k: ("#7ff2ff", "#43c8f0", "#c8fbff")[(k + i) % 3], 6, sharp=5, kind="glow")
    c.ball((0, 0, 0.12), 0.026, "#ffcb45", 7, 5)
    return [("Body", c)]


def halo():
    c = Mason()
    c.tube([(0.26 * math.cos(TAU * k / 22), 0.26 * math.sin(TAU * k / 22), 0) for k in range(22)], 0.022, "#ffffff", 6, closed=True, kind="glow")
    return [("Body", c)]


def mitten():
    """A round paw of fur, hangs from 0."""
    c = Mason()
    FUR, LOW = "#fffaf0", "#e0d3c0"
    c.ball((0, 0, -0.09), (0.115, 0.125, 0.14), FUR, 11, 8)
    ring = [((0.085 * math.cos(a), 0.095 * math.sin(a), 0.01), (math.cos(a), math.sin(a), 0.25)) for a in [TAU * k / 12 for k in range(12)]]
    fluff(c, ring, 0.045, FUR, LOW, 0.085, seed=5)
    return [("Body", c)]


def cape_wing():
    """One half of the spread cape of the night hero, for the right side (+x): feathers like those of a bird. WingA is the near half, WingB turns on its end."""
    BLUE, DEEP, LIGHT, EDGE_ = "#2c4484", "#1b2a58", "#4a69ba", "#7fa0ea"

    def feather(c, a, b, wide, color, thick=0.016):
        a, b = Vector(a), Vector(b)
        d = (b - a).normalized()
        s = Vector((d.y, -d.x, 0)).normalized() * wide / 2
        up = Vector((0, 0, thick))
        tip = [a - s * 0.7, a + s * 0.7, a.lerp(b, 0.8) + s, b + s * 0.25, b - s * 0.25, a.lerp(b, 0.8) - s]
        c.face([p + up for p in tip], color, out=(0, 0, 1))
        c.face([p - up for p in tip], DEEP, out=(0, 0, -1))
        for p, q in zip(tip, tip[1:] + tip[:1]):
            c.face([p - up, q - up, q + up, p + up], EDGE_ if q != tip[0] else color, out=(p + q) / 2 - a.lerp(b, 0.5))
    near_, far_ = Mason(), Mason()
    for k in range(5):  # backwards (+y) from the arm
        x = 0.14 + 0.19 * k
        feather(near_, (x, -0.02, -0.012 * (k % 2)), (x + 0.04 + 0.03 * k, 0.86 - 0.05 * k, -0.02 * (k % 2)), 0.25, [BLUE, LIGHT][k % 2])
    near_.tube([(0.02, -0.02, 0), (0.5, -0.10, 0.02), (1.02, -0.06, 0)], [0.05, 0.06, 0.045], LIGHT, 7)
    for k in range(6):
        t = k / 5
        a = math.pi / 2 - 1.28 * t
        r = 0.66 + 0.24 * math.sin(t * math.pi)
        feather(far_, (1.0 + 0.1 * t, -0.03, -0.012 * (k % 2)), (1.02 + math.cos(a) * r, -0.03 + math.sin(a) * r, -0.02 * (k % 2)), 0.24, [LIGHT, BLUE][k % 2])
    far_.tube([(1.0, -0.06, 0), (1.35, -0.06, 0.01), (1.62, 0.02, 0)], [0.045, 0.04, 0.02], LIGHT, 7)
    return [("WingA", near_, (0, 0, 0)), ("WingB", far_, (1.0, -0.05, 0))]


def boomerang():
    """Of all colours, lies flat."""
    c = Mason()
    COLORS = ["#ff4b4b", "#ff9a2e", "#ffdd3c", "#58cf52", "#3aa8f5", "#8b5cf0"]
    for s in (-1, 1):
        for k in range(6):
            t0, t1 = k / 6, (k + 1) / 6

            def p(t, side):
                x = s * (0.02 + 0.68 * t)
                y = -0.28 + 0.62 * t ** 1.25
                w = 0.15 * (1.0 - 0.25 * t) * (1.0 if t < 0.98 else 0.45)
                return (x + s * -0.6 * side * w, y + 0.8 * side * w)
            a, b, e, d = p(t0, -1), p(t1, -1), p(t1, 1), p(t0, 1)
            for z in (0.045, -0.045):
                c.face([(*a, z), (*b, z), (*e, z), (*d, z)], COLORS[k], out=(0, 0, z))
            for q, r in ((a, b), (e, d), (b, e)):
                m = ((q[0] + r[0]) / 2 - (a[0] + e[0]) / 2, (q[1] + r[1]) / 2 - (a[1] + e[1]) / 2, 0)
                c.face([(*q, -0.045), (*r, -0.045), (*r, 0.045), (*q, 0.045)], "#ffffff", out=m)
    return [("Body", c)]


def cracker():
    """A little firework rocket, flies to -Y."""
    c = Mason()
    c.at((0, 0.34, 0), (math.pi / 2, 0, 0)).lathe([(0.10, 0), (0.11, 0.14), (0.11, 0.28), (0.11, 0.42), (0.17, 0.43), (0.0, 0.70)], ["#3a7fe8", "#ffd23c", "#3a7fe8", "#c92f2f", "#f04a3c"], 12, sharp=30)
    c.at()
    c.stick((0.0, 0.3, -0.10), (0.0, 0.85, -0.10), 0.018, "#b5793f", 5)
    return [("Body", c)]


for make, file in ((bolt, "wear/bolthelmet"), (puff, "wear/puffhood"), (robo, "wear/robohelmet"), (night, "wear/nighthood"), (magic, "wear/magiccap"), (jetpack, "city/x_jetpack"), (tall_collar, "city/x_tallcollar"),
                   (gem, "city/x_gem"), (halo, "city/x_halo"), (mitten, "city/x_mitten"), (cape_wing, "city/x_capewing"), (boomerang, "city/x_boomerang"), (cracker, "city/x_cracker")):
    reset()
    for name, clay, *pivot in make():
        made(name, [clay.part()], *pivot)
    shapes.export(file)
for make, file in ((helmet, "wear/bughelmet"), (bubble, "wear/bubble")):
    reset()
    for name, clay in make():
        made(name, [clay.part()])
    shapes.export(file)
for make, file in ((crown, "wear/icecrown"), (shoulder, "city/x_shoulder")):
    reset()
    made("Body", [make().part()])
    shapes.export(file)
