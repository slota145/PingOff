"""The new powers of the belly slide (assets/models/slide_powers.glb, docs/references/slide_powers.jpg). T_<power> = the small thing in the soap bubble on
the ice; the rest are the big parts which scripts/world/slide/slide_powers.gd moves. Blender axes: Z up, everything looks towards +Y, the way of travel.
Usage: tools/blender/build.sh slide_powers.py"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
from site_clay import SNOW, SNOW_LOW, Clay, made, mix, reset  # noqa: E402

RED, YELLOW, BLUE, GREEN, ORANGE, STEEL = "#e8423c", "#ffc93a", "#3f8fe0", "#5cc04a", "#f58a2c", "#aeb8c4"
BLUES, PALE, NAVY = "#4c8fd0", "#dff0fb", "#2f5f96"
GOLD, AMBER = "#ffc62b", "#e8920f"
BALLOONS = ["#ef4540", "#3f86dc", "#ffcb35", "#58c04c", "#f78a2d", "#f583b4", "#38bfb0", "#9a5cd6"]
PLACES = [(0, 0.05, 1.30), (-0.52, 0.0, 1.05), (0.52, 0.0, 1.05), (-0.27, -0.36, 0.88), (0.28, -0.34, 0.86), (-0.60, -0.1, 0.52), (0.60, -0.1, 0.52), (0.0, 0.42, 0.72)]


def heli(c):
    """The bar to hang from is at z = 0."""
    c.ball((0, 0.10, 0.98), (0.46, 0.60, 0.44), YELLOW, 16, 10)
    c.ball((0, 0.10, 0.93), (0.475, 0.615, 0.44), RED, 16, 5, high=0.47)
    c.ball((0, 0.42, 1.08), (0.33, 0.36, 0.27), "#bfeaff", 12, 8)
    c.lathe([(0.24, 1.36), (0.20, 1.46), (0.06, 1.50), (0.05, 1.66)], [RED, RED, STEEL], 12)
    c.tube([(0, -0.35, 1.06), (0, -0.85, 1.16), (0, -1.25, 1.28)], [0.20, 0.12, 0.07], [YELLOW, ORANGE], 10)
    c.box((0, -1.24, 1.46), (0.07, 0.26, 0.42), YELLOW, 0.03)
    for x in (-1, 1):
        c.tube([(x * 0.30, 0.10, 0.66), (x * 0.44, 0.10, 0.40), (x * 0.46, 0.10, 0.05)], 0.05, STEEL, 8, steps=3)
        c.tube([(x * 0.46, -0.34, 0.02), (x * 0.46, 0.46, 0.02)], 0.085, ORANGE, 10)
    c.tube([(-0.46, 0.02, 0.0), (0.46, 0.02, 0.0)], 0.06, ORANGE, 10)


def rotor(c, r=1.15):
    c.ball((0, 0, 0.03), 0.13, YELLOW, 10, 6)
    for k, color in enumerate((RED, BLUE, GREEN, BLUE)):
        a = k * math.pi / 2
        for from_, to, col in ((0.10, 0.74, color), (0.74, 1.0, YELLOW)):
            p = [(math.cos(a) * r * t, math.sin(a) * r * t, 0.0) for t in (from_, to)]
            c.tube(p, 0.115, col, 8, up=(0, 0, 1), wide=1.0) if False else c.box(((p[0][0] + p[1][0]) / 2, (p[0][1] + p[1][1]) / 2, 0), (r * (to - from_), 0.23, 0.05), col, 0.02, turn=(0.12, 0, a))


def small_rotor(c):
    c.ball((0, 0, 0), 0.06, YELLOW, 8, 5)
    for a in (0, math.pi / 2):
        c.box((0, 0, 0), (0.04, 0.07, 0.56), STEEL, 0.015, turn=(a, 0, 0))


def balloon(c, color):
    c.ball((0, 0, 0), (0.33, 0.33, 0.39), color, 14, 10)
    c.lathe([(0.055, -0.44), (0.02, -0.38)], color, 8)
    c.ball((-0.13, -0.24, 0.16), (0.05, 0.02, 0.08), mix(color, "#ffffff", 0.75), 8, 5, rot=(-0.4, 0, -0.4))


def strings(c):
    for x, y, z in PLACES:
        c.tube([(x, y, z - 0.42), (x * 0.3, y * 0.3, -0.25), (0, 0, -0.62)], 0.012, "#c9a877", 5, steps=3)
    c.tube([(0.07 * math.cos(a * math.pi / 5), 0, -0.74 + 0.13 * math.sin(a * math.pi / 5)) for a in range(10)], 0.02, "#c9a877", 6, closed=True, up=(0, 1, 0))


def bunch(c, where=(0, 0, 0), size=1.0):
    for k, (x, y, z) in enumerate(PLACES):
        c.at((where[0] + x * size, where[1] + y * size, where[2] + z * size), size=size)
        balloon(c, BALLOONS[k])
    c.at(where, size=size)
    strings(c)


def whale(c):
    """Lies on z = 0, the mouth is open towards +Y."""
    c.ball((0, 0, 0.98), (1.05, 1.62, 0.92), BLUES, 22, 14)
    c.ball((0, 0.10, 0.74), (0.99, 1.58, 0.74), PALE, 22, 8, high=0.56)
    for k in range(-3, 4):  # furrows
        c.tube([(k * 0.20, y, 0.74 - 0.745 * math.sqrt(max(0.0, 1 - (k * 0.20 / 0.99) ** 2 - ((y - 0.10) / 1.58) ** 2))) for y in (-0.7, -0.3, 0.1, 0.5, 0.85)], 0.012, "#b4d3ea", 4)
    c.ball((0, 1.18, 0.86), (0.80, 0.52, 0.42), "#8c2f42", 18, 10)
    c.ball((0, 1.36, 0.62), (0.52, 0.42, 0.18), "#f58a9a", 14, 8)
    c.tube([(0.82 * math.cos(a), 1.18 + 0.42 * math.sin(max(0, a)) if a > 0 else 1.18, 0.98 + 0.30 * math.sin(a)) for a in [math.pi * k / 10 for k in range(11)]], 0.10, BLUES, 8)
    c.tube([(0.82 * math.cos(a), 1.14 + 0.48 * math.sin(a), 0.86 - 0.40 * math.sin(a)) for a in [math.pi * k / 10 for k in range(11)]], 0.10, PALE, 8)
    for x in (-1, 1):
        c.ball((x * 0.88, 0.78, 1.18), (0.10, 0.15, 0.18), "#1c2433", 10, 7, rot=(0, 0, -x * 0.5))
        c.ball((x * 0.96, 0.86, 1.25), 0.045, "#ffffff", 8, 5)
        c.ball((x * 0.92, 0.92, 0.94), (0.05, 0.12, 0.08), "#f7a5b5", 8, 5, rot=(0, 0, -x * 0.5))
        c.ball((x * 1.18, 0.05, 0.42), (0.52, 0.30, 0.09), BLUES, 12, 7, rot=(0, x * 0.45, -x * 0.5))
        c.ball((x * 0.34, -0.35, 1.80), (0.13, 0.20, 0.03), mix(BLUES, "#ffffff", 0.35), 10, 5, rot=(-0.2, x * 0.35, 0))
    c.lathe([(0.17, 1.86), (0.13, 1.93), (0.08, 1.88)], NAVY, 12)


def tail(c):
    """The joint is in the origin, the tail goes back and up."""
    c.tube([(0, 0.35, -0.05), (0, -0.25, 0.05), (0, -0.70, 0.32), (0, -0.92, 0.62)], [0.56, 0.42, 0.24, 0.14], BLUES, 14, steps=4)
    for x in (-1, 1):
        c.ball((x * 0.36, -1.02, 0.80), (0.46, 0.22, 0.08), BLUES, 14, 7, rot=(-0.7, -x * 0.35, x * 0.5))


def roller(c):
    """A ball of snow with the radius 1 round the origin: dents, twigs and a carrot show how it turns."""
    import random
    r = random.Random(4)
    dents = [[r.gauss(0, 1) for _ in range(3)] for _ in range(26)]
    dents = [[v / math.sqrt(sum(w * w for w in d)) for v in d] for d in dents]
    n, rows = 22, 14

    def point(i, k):
        t, a = math.pi * i / rows, 2 * math.pi * k / n
        d = (math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), -math.cos(t))
        low = max(max(0.0, (sum(p * q for p, q in zip(d, e)) - 0.90) * 10) for e in dents)
        h = 1.02 - 0.07 * low
        return tuple(v * h for v in d), d, mix(SNOW, "#a9c8e8", min(low, 1.0) * 0.9)
    for i in range(rows):
        for k in range(n):
            q = [point(i, k), point(i, k + 1), point(i + 1, k + 1), point(i + 1, k)]
            if i == 0:
                q = q[1:]
            elif i == rows - 1:
                q = [q[0], q[1], q[3]]
            c.face([p[0] for p in q], [p[2] for p in q], [p[1] for p in q])
    c.tube([(0.9, 0.2, 0.3), (1.25, 0.3, 0.42), (1.42, 0.2, 0.62)], 0.035, "#8b5a3a", 6)
    c.tube([(-0.85, -0.35, -0.3), (-1.3, -0.5, -0.4)], 0.035, "#8b5a3a", 6)
    c.tube([(-0.55, 0.75, 0.3), (-0.75, 1.15, 0.42)], [0.10, 0.02], "#f5862a", 8)


def fish(c):
    c.ball((0, 0.05, 0), (0.24, 0.46, 0.34), GOLD, 16, 10)
    c.ball((0, 0.34, -0.02), (0.20, 0.20, 0.25), "#ffd75a", 12, 8)
    for row in range(3):
        for k in range(4 - row % 2):
            for x in (-1, 1):
                y, z = 0.10 - k * 0.11 - (row % 2) * 0.05, 0.12 - row * 0.12
                w = 0.24 * math.sqrt(max(0.05, 1 - ((y - 0.05) / 0.46) ** 2 - (z / 0.34) ** 2))
                c.ball((x * w, y, z), (0.018, 0.055, 0.055), AMBER, 6, 4)
    for x in (-1, 1):
        c.ball((x * 0.185, 0.32, 0.06), (0.05, 0.08, 0.09), "#ffffff", 8, 6)
        c.ball((x * 0.215, 0.345, 0.06), (0.035, 0.05, 0.06), "#20222c", 8, 6)
        c.ball((x * 0.30, 0.02, -0.16), (0.16, 0.12, 0.03), AMBER, 8, 5, rot=(0, x * 0.6, -x * 0.5))
    c.ball((0, -0.08, 0.34), (0.03, 0.26, 0.15), AMBER, 10, 6, rot=(-0.2, 0, 0))
    c.tube([(0.08 * math.cos(a), 0.52 + 0.02 * math.cos(a), -0.06 + 0.05 * math.sin(a)) for a in [math.pi * k / 4 for k in range(8)]], 0.03, AMBER, 6, closed=True, up=(0, 1, 0))
    c.lathe([(0.13, 0.33), (0.13, 0.40), (0.0, 0.40)], "#ffe06a", 12)
    for k in range(5):
        a = 2 * math.pi * k / 5
        c.tube([(0.12 * math.cos(a), 0.12 * math.sin(a), 0.38), (0.16 * math.cos(a), 0.16 * math.sin(a), 0.54)], [0.055, 0.012], "#ffe06a", 6)
        c.ball((0.165 * math.cos(a), 0.165 * math.sin(a), 0.56), 0.032, RED if k % 2 else "#48b6ff", 6, 4)


def fish_tail(c):
    for s in (-1, 1):
        c.ball((0, -0.20, s * 0.14), (0.03, 0.24, 0.12), AMBER, 10, 6, rot=(-s * 0.6, 0, 0))


def ufo(c):
    """The hatch of the beam is at z = 0."""
    c.lathe([(0.42, 0.0), (0.72, 0.10), (0.80, 0.22), (1.62, 0.40), (1.72, 0.50), (1.60, 0.60), (0.98, 0.80), (0.92, 0.92), (0.84, 0.92), (0.80, 0.78)],
            ["#5c6a80", "#8c98a8", "#8c98a8", "#a9b4c1", "#d4dbe3", "#c3ccd6", "#8f9bab", "#dfe5ec", "#5c6a80"], 28)
    c.lathe([(0.40, -0.01), (0.0, 0.02)], "#fff3b0", 20)
    c.lathe([(0.80, 0.80), (0.0, 0.80)], "#4c5a70", 20)
    c.box((0, 0.42, 0.90), (0.72, 0.16, 0.18), "#7d8aa0", 0.04)
    for k, color in enumerate((RED, YELLOW, GREEN)):
        c.ball((-0.2 + k * 0.2, 0.36, 1.0), 0.05, color, 6, 4)
    for k in range(10):
        a = 2 * math.pi * k / 10
        c.ball((1.36 * math.cos(a), 1.36 * math.sin(a), 0.68), (0.11, 0.11, 0.09), ["#ff5a5a", "#ffd23c", "#4fe0e8", "#ff7ad0", "#8cf06a"][k % 5], 8, 5)


def cloud(c):
    for x, y, z, r in ((0, 0, 0, 0.8), (-0.85, 0.05, -0.12, 0.58), (0.85, -0.05, -0.10, 0.62), (-0.38, -0.1, 0.36, 0.55), (0.42, 0.1, 0.34, 0.58), (-1.4, 0, -0.25, 0.34), (1.42, 0, -0.25, 0.36)):
        c.ball((x, y, z), (r, r * 0.8, r * 0.8), "#ffffff", 12, 8)


def little_penguin(c):
    c.ball((0, 0, 0.17), (0.13, 0.12, 0.17), "#3c4252", 10, 7)
    c.ball((0, -0.045, 0.15), (0.095, 0.09, 0.13), "#ffffff", 10, 7)
    c.ball((0, 0, 0.36), 0.105, "#3c4252", 10, 7)
    c.ball((0, -0.04, 0.35), (0.08, 0.075, 0.075), "#ffffff", 10, 7)
    c.ball((0, -0.12, 0.34), (0.028, 0.04, 0.02), ORANGE, 6, 4)
    for x in (-1, 1):
        c.ball((x * 0.038, -0.108, 0.375), 0.015, "#1b1e28", 6, 4)
        c.ball((x * 0.15, 0, 0.19), (0.03, 0.06, 0.11), "#3c4252", 8, 5, rot=(0, -x * 0.4, 0))
        c.ball((x * 0.06, -0.05, 0.012), (0.045, 0.065, 0.02), ORANGE, 6, 4)


def one(name, draw, *more):
    c = Clay()
    draw(c, *more)
    made(name, [c.part()])


reset()
one("HeliBody", heli)
one("HeliRotor", rotor)
one("HeliTail", small_rotor)
for k in range(8):
    one("Balloon%d" % k, balloon, BALLOONS[k])
one("Strings", strings)
one("WhaleBody", whale)
one("WhaleTail", tail)
one("RollerBall", roller)
one("FishBody", fish)
one("FishTail", fish_tail)
one("UfoHull", ufo)
one("Cloud", cloud)

# the small ones: about 0.9 m, round the origin; they stand sideways a bit, so that the player sees what they are
SIDE = (0, 0, 2.2)
c = Clay()
k = 0.36
c.at((0, 0, -0.36), SIDE, k)
heli(c)
c.at((0, 0, -0.36 + 1.68 * k), (0, 0, 0.5), k)
rotor(c, 1.05)
made("T_heli", [c.part()])
c = Clay()
bunch(c, (0, 0, -0.18), 0.40)
made("T_balloons", [c.part()])
c = Clay()
c.at((0, 0, -0.26), (0, 0, 2.3), 0.27)
whale(c)
a = 2.3
c.at((math.sin(a) * 1.45 * 0.27, -math.cos(a) * 1.45 * 0.27, -0.26 + 1.0 * 0.27), (0, 0, a), 0.27)
tail(c)
for x, h in ((-0.10, 0.0), (0.10, 0.0), (0, 0.05)):
    c.at((0, 0, 0.26))
    c.tube([(0, 0, 0), (x * 0.4, 0, 0.10 + h), (x * 1.3, 0, 0.12 + h)], [0.03, 0.03, 0.045], "#bfe9ff", 6, steps=3)
made("T_whale", [c.part()])
c = Clay()
c.at((0, 0, 0), (0.3, 0.2, 0), 0.36)
roller(c)
made("T_roller", [c.part()])
c = Clay()
for x, y in ((-0.27, 0.05), (0.27, 0.05), (0, -0.06)):
    c.at((x, y, -0.24), size=1.05)
    little_penguin(c)
made("T_friends", [c.part()])
c = Clay()
c.at((0, 0, -0.03), (0, 0, 2.1), 0.72)
fish(c)
a = 2.1
c.at((math.sin(a) * 0.40 * 0.72, -math.cos(a) * 0.40 * 0.72, -0.03), (0, 0, a), 0.72)
fish_tail(c)
made("T_goldfish", [c.part()])
c = Clay()
c.at((0, 0, -0.10), (0.25, 0, 0), 0.26)
ufo(c)
c.ball((0, 0, 0.90), (0.80, 0.80, 0.66), "#bfeaff", 16, 5, low=0.5)
made("T_ufo", [c.part()])
shapes.export("slide_powers")
