"""What the heroes wear on their heads and shoulders: assets/models/wear/{icecrown,bughelmet,bubble}.glb (made round the middle of the head of Kaniek, as in wear_head_2.py) and
assets/models/city/x_shoulder.glb. The front is -Y. Usage: tools/blender/build.sh "hero_wear.py" """
import math
import os
import sys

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


for make, file in ((helmet, "wear/bughelmet"), (bubble, "wear/bubble")):
    reset()
    for name, clay in make():
        made(name, [clay.part()])
    shapes.export(file)
for make, file in ((crown, "wear/icecrown"), (shoulder, "city/x_shoulder")):
    reset()
    made("Body", [make().part()])
    shapes.export(file)
