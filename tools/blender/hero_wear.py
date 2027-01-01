"""What the heroes wear on their heads and shoulders: assets/models/wear/icecrown.glb (made round the middle of the head of Kaniek, as in wear_head_2.py) and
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


for make, file in ((crown, "wear/icecrown"), (shoulder, "city/x_shoulder")):
    reset()
    made("Body", [make().part()])
    shapes.export(file)
