"""The great foes of the heroes (docs/references/hero_villains.jpg): who they are (foe_mors, foe_baron, foe_queen, 3 m tall) and what they sit in, in metres:
the walking robot of Doctor Mors, the snow blower of Baron Mróz, the balloon of Queen Mew. F(x, up, ahead) as in hero_robots.py; every part has its joint as the
pivot, scripts/world/hero/villains/<id>.gd moves them.

    tools/blender/build.sh "hero_foes.py [id ...]" """
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hero_robots import F, bar, box, joint, panel  # noqa: E402
from hero_mech import piston  # noqa: E402
from hero_folk import eye  # noqa: E402
from city_kit import SNOW, SNOW_LOW, TAU, Mason, build, mix  # noqa: E402

THINGS = {}
TEAL, TEAL_LOW, TEAL_HIGH = "#3fb9ae", "#2b8f8c", "#6fd6c8"
ORANGE, ORANGE_LOW, ORANGE_HIGH = "#f39a3a", "#cf7423", "#ffbd62"
GREY, GREY_LOW, DARK, BLACK, LIGHT = "#9aa7b6", "#76839a", "#4d586a", "#343c4a", "#cfd8e2"
RED, RED_LOW, RED_HIGH = "#e5453c", "#b32f30", "#ff7462"
GOLD, GOLD_LOW = "#f7c445", "#cf8f22"
STEEL, STEEL_LOW, STEEL_HIGH = "#8fa9c2", "#66809c", "#b7cbdd"
ICE, ICE_LOW, ICE_HIGH = "#8fd6f2", "#57a9d8", "#d4f3ff"
LAMP = "#ffe58a"


def thing(f):
    THINGS[f.__name__] = f
    return f


class Parts:
    """Named parts with their pivots, in the axes of the game."""

    def __init__(self):
        self.all = []

    def new(self, name, x=0.0, up=0.0, ahead=0.0):
        c = Mason()
        self.all.append((name, c, F(x, up, ahead)))
        return c


def ring_of_bolts(c, n, r, up, size, color, start=0.0, end=TAU, deep=1.0, at=(0, 0)):
    for k in range(n):
        a = start + (end - start) * k / (n if end - start > TAU - 0.01 else max(1, n - 1))
        c.ball((at[0] + r * math.cos(a), -at[1] + r * deep * math.sin(a), up), size, color, 6, 4)


# --- who they are ---

@thing
def foe_mors():
    """A walrus in a white coat."""
    p = Parts()
    SKIN, SKIN_LOW, SKIN_HIGH = "#9a6248", "#7b4936", "#b57f62"
    COAT, COAT_LOW = "#fbf8ef", "#ddd8cc"
    c = p.new("Body")
    for s in (-1, 1):
        c.ball(F(s * 0.5, 0.10, 0.25), (0.42, 0.5, 0.13), SKIN_LOW, 10, 5, rot=(0, 0, s * 0.35))
    c.lathe([(0.72, 0.08), (0.92, 0.3), (1.0, 0.6)], SKIN_LOW, 16)
    c.lathe([(1.03, 0.36), (1.12, 0.45), (1.10, 0.95), (0.98, 1.35), (0.74, 1.68), (0.5, 1.82)], [COAT_LOW, COAT, COAT, COAT, COAT], 18, sharp=80)
    c.stick(F(0, 0.46, 1.10), F(0, 1.3, 1.06), 0.022, COAT_LOW, 5)
    for s in (-1, 1):  # lapels, pockets with pens
        panel(c, [(s * 0.05, 1.18, 1.07), (s * 0.42, 1.62, 0.66), (s * 0.66, 1.52, 0.66), (s * 0.34, 1.32, 1.0)], 0.07, "#ffffff", COAT_LOW)
        c.ball(F(s * 0.16, 0.9 if s > 0 else 0.68, 1.12), 0.05, "#c9c2b2", 6, 4)
        panel(c, [(s * 0.42, 0.86, 1.03), (s * 0.76, 0.86, 0.84), (s * 0.78, 0.56, 0.86), (s * 0.44, 0.56, 1.05)], 0.05, "#ffffff", COAT_LOW)
        for k, col in enumerate(("#3f7fe0", "#e8553c")):
            x = s * (0.52 + 0.12 * k)
            c.stick(F(x, 0.8, 1.02 - 0.05 * k), F(x, 1.03, 1.02 - 0.05 * k), 0.032, col, 6)
    for s in (-1, 1):
        c.face([F(0, 1.55, 0.86), F(s * 0.26, 1.67, 0.84), F(s * 0.28, 1.42, 0.86)], "#7a4a2a", out=F(0, 0.1, 1))
    c.ball(F(0, 1.55, 0.87), 0.065, "#5d3720", 7, 5)

    h = p.new("Head", 0, 1.7, 0.1)
    h.ball(F(0, 2.18, 0.08), (0.66, 0.62, 0.68), lambda i, k: SKIN_HIGH if i > 7 else SKIN, 18, 12)
    h.ball(F(0, 1.98, 0.5), (0.42, 0.34, 0.27), SKIN_HIGH, 12, 7)
    h.ball(F(0, 2.23, 0.79), (0.13, 0.1, 0.09), "#4c3028", 8, 5)
    for s in (-1, 1):
        eye(h, F(s * 0.25, 2.38, 0.58), 0.15, s, "#3a2a26")
        h.ball(F(s * 0.25, 2.47, 0.62), (0.17, 0.11, 0.075), SKIN, 9, 5, rot=(0, s * 0.35, 0))  # cross lids
        ring = [F(s * 0.26 + 0.225 * math.cos(a), 2.37 + 0.225 * math.sin(a), 0.74) for a in [TAU * k / 14 for k in range(14)]]
        h.tube(ring, 0.035, GOLD, 6, closed=True, up=(0, 1, 0))
        h.stick(F(s * 0.48, 2.4, 0.7), F(s * 0.66, 2.42, 0.1), 0.028, GOLD, 5)
        # tusks and a moustache of thick tufts
        h.tube([F(s * 0.17, 1.92, 0.72), F(s * 0.22, 1.62, 0.92), F(s * 0.2, 1.2, 1.0)], [0.105, 0.095, 0.015], ["#fff8e2", "#fff1cf"], 8, steps=3)
        for k in range(6):
            a = k / 5
            x = s * (0.06 + 0.42 * a)
            h.tube([F(x, 2.13 - 0.05 * a, 0.80 - 0.10 * a), F(x + s * 0.05, 2.0 - 0.08 * a, 0.90 - 0.14 * a), F(x + s * (0.03 + 0.16 * a), 1.82 - 0.05 * a, 0.86 - 0.18 * a)], [0.10, 0.10, 0.012], ["#d98d43", "#c0702c"], 7, steps=2)
        h.tube([F(s * 0.12, 2.60, 0.66), F(s * 0.26, 2.66, 0.63), F(s * 0.42, 2.72, 0.50)], [0.035, 0.05, 0.02], "#c0702c", 6)
    h.stick(F(-0.04, 2.4, 0.76), F(0.04, 2.4, 0.76), 0.03, GOLD, 5)

    for s, name in ((-1, "ArmL"), (1, "ArmR")):
        a = p.new(name, s * 0.72, 1.48, 0.1)
        a.tube([F(s * 0.68, 1.48, 0.1), F(s * 1.08, 1.22, 0.16), F(s * 1.24, 0.86, 0.3)], [0.3, 0.29, 0.25], COAT, 10, steps=3)
        a.ball(F(s * 1.25, 0.82, 0.31), (0.29, 0.29, 0.1), COAT_LOW, 10, 4, rot=(0.25, s * -0.4, 0))
        a.ball(F(s * 1.29, 0.62, 0.38), (0.22, 0.26, 0.24), SKIN, 9, 6)
        a.ball(F(s * 1.16, 0.58, 0.55), (0.1, 0.16, 0.09), SKIN, 7, 4)
    return p.all


@thing
def foe_baron():
    """A tall snowman in a top hat and a cloak of icicles."""
    p = Parts()
    snow = lambda i, k: SNOW_LOW if i < 2 else SNOW  # noqa: E731
    c = p.new("Body")
    for s in (-1, 1):
        c.ball(F(s * 0.38, 0.12, 0.42), (0.3, 0.34, 0.16), snow, 9, 5)
    c.ball(F(0, 0.78, 0), (0.92, 0.88, 0.76), snow, 18, 10)
    c.ball(F(0, 1.66, 0), (0.62, 0.58, 0.52), snow, 16, 9)
    for u, z in ((0.62, 0.88), (1.0, 0.84), (1.5, 0.56), (1.78, 0.55)):
        c.ball(F(0, u, z), (0.075, 0.05, 0.075), "#2b3040", 8, 5)
    # the cloak: two layers of ice with a jagged hem, open in front
    n = 22
    for r0, r1, u0, u1, drop, tone in ((0.62, 1.16, 1.98, 0.18, 0.28, (ICE_HIGH, ICE)), (0.52, 1.0, 2.05, 1.34, 0.26, ("#eefbff", ICE))):
        for k in range(n):
            a0, a1 = (TAU * (0.11 + 0.78 * j / n) for j in (k, k + 1))
            m = (a0 + a1) / 2
            at = lambda r, a, u: F(r * math.sin(a), u, r * math.cos(a) * 0.96)  # noqa: E731
            lower = drop * (1 if k % 2 == 0 else 0.45)
            for way in (1, -1):
                out = F(way * math.sin(m), 0.2 * way, way * math.cos(m))
                top, low = (tone[0], tone[1]) if way > 0 else (ICE_LOW, ICE_LOW)
                c.face([at(r0, a0, u0), at(r0, a1, u0), at(r1, a1, u1), at(r1 * 1.03, m, u1 - lower), at(r1, a0, u1)], [top, top, low, ICE_HIGH if way > 0 else low, low], out=out)
    for k in range(9):  # the collar stands up like a crown of ice
        a = TAU * (0.12 + 0.76 * k / 8)
        c.face([F(0.44 * math.sin(a - 0.28), 2.0, 0.44 * math.cos(a - 0.28)), F(0.44 * math.sin(a + 0.28), 2.0, 0.44 * math.cos(a + 0.28)), F(0.86 * math.sin(a), 2.42, 0.86 * math.cos(a))], [ICE, ICE, "#f2fcff"], out=F(math.sin(a), -0.6, math.cos(a)))
        c.face([F(0.44 * math.sin(a - 0.28), 2.01, 0.44 * math.cos(a - 0.28)), F(0.44 * math.sin(a + 0.28), 2.01, 0.44 * math.cos(a + 0.28)), F(0.86 * math.sin(a), 2.43, 0.86 * math.cos(a))], [ICE_LOW, ICE_LOW, ICE_HIGH], out=F(-math.sin(a), 0.8, -math.cos(a)))
    c.ball(F(0, 2.02, 0.5), (0.1, 0.06, 0.1), GOLD, 9, 5)

    h = p.new("Head", 0, 2.1, 0)
    h.ball(F(0, 2.42, 0), (0.48, 0.46, 0.44), snow, 16, 10)
    h.at(F(0, 2.42, 0.40), (math.pi / 2 - 0.08, 0, 0)).lathe([(0.11, 0), (0.09, 0.28), (0.05, 0.56), (0, 0.66)], "#f5893a", 9)
    h.at()
    h.ball(F(-0.18, 2.54, 0.40), (0.07, 0.05, 0.085), "#2b3040", 8, 5)
    h.ball(F(0.18, 2.54, 0.40), (0.06, 0.05, 0.075), "#2b3040", 8, 5)
    h.tube([F(-0.34, 2.72, 0.37), F(-0.2, 2.68, 0.43), F(-0.07, 2.62, 0.45)], [0.02, 0.035, 0.025], "#2b3040", 5)
    h.tube([F(0.07, 2.68, 0.45), F(0.2, 2.76, 0.43), F(0.34, 2.74, 0.37)], [0.02, 0.03, 0.02], "#2b3040", 5)
    ring = [F(0.19 + 0.15 * math.cos(a), 2.54 + 0.15 * math.sin(a), 0.47) for a in [TAU * k / 14 for k in range(14)]]
    h.tube(ring, 0.03, GOLD, 6, closed=True, up=(0, 1, 0))
    h.tube([F(0.33, 2.48, 0.46), F(0.38, 2.28, 0.44), F(0.34, 2.08, 0.50), F(0.22, 2.02, 0.56)], 0.018, GOLD_LOW, 5, steps=3)
    h.tube([F(0.17 * math.sin(a), 2.17 + 0.07 * math.cos(a), 0.43 - 0.02 * abs(a)) for a in (-1.3, -0.7, 0, 0.7, 1.3)], 0.024, "#2b3040", 5)
    # the hat
    h.at(F(0, 2.76, -0.03), (-0.05, 0.07, 0)).lathe([(0.3, -0.03), (0.72, 0.03), (0.75, 0.08), (0.7, 0.11), (0.4, 0.05)], "#272d3b", 20, sharp=60)
    h.lathe([(0.42, 0.05), (0.40, 0.3), (0.40, 0.55), (0.48, 0.92), (0.46, 0.96), (0, 0.97)], ["#272d3b", "#272d3b", "#323a4b", "#3d475a", "#323a4b"], 20, sharp=60)
    h.lathe([(0.435, 0.07), (0.425, 0.27)], ICE, 20, caps=False)
    for k in range(4):
        x = -0.1 + 0.11 * k
        h.face([(x - 0.07, -0.44, 0.24), (x + 0.07, -0.44, 0.24), (x + 0.02, -0.46, 0.42 + 0.1 * (k % 2))], [ICE, ICE, "#ffffff"], out=(0, -1, 0))
    h.at()

    for s, name in ((-1, "ArmL"), (1, "ArmR")):
        a = p.new(name, s * 0.5, 1.82, 0.1)
        a.tube([F(s * 0.45, 1.82, 0.1), F(s * 0.86, 1.56, 0.26), F(s * 1.02, 1.42, 0.56)], [0.06, 0.06, 0.05], "#6b4a33", 7, steps=2)
        a.ball(F(s * 1.04, 1.40, 0.66), (0.17, 0.18, 0.16), ICE, 9, 6)
        a.ball(F(s * 0.92, 1.50, 0.70), (0.07, 0.1, 0.07), ICE_HIGH, 6, 4)
        if s < 0:  # his stick of ice
            a.ball(F(-1.05, 1.58, 0.70), 0.17, GOLD, 10, 7)
            a.tube([F(-1.05, 1.42, 0.70), F(-1.04, 0.8, 0.74), F(-1.05, 0.02, 0.78)], [0.085, 0.07, 0.035], [ICE_HIGH, ICE], 6)
    return p.all


@thing
def foe_queen():
    """A proud gull with a crown of fish bones; she sits."""
    p = Parts()
    WHITE, LOW, TIP, PURPLE, PURPLE_LOW = "#fdfcf8", "#dfe5ec", "#58626f", "#8a3fa6", "#642a80"
    c = p.new("Body")
    for s in (-1, 1):
        c.tube([F(s * 0.3, 0.5, 0.45), F(s * 0.34, 0.42, 0.95), F(s * 0.34, 0.12, 1.02)], 0.075, "#f59a2c", 7)
        for k in (-1, 0, 1):
            c.face([F(s * 0.34 - 0.05, 0.11, 1.0), F(s * 0.34 + 0.05, 0.11, 1.0), F(s * 0.34 + k * 0.2 + 0.09, 0.05, 1.36), F(s * 0.34 + k * 0.2 - 0.09, 0.05, 1.36)], "#f59a2c", out=F(0, 1, 0))
    c.ball(F(0, 0.98, 0.0), (0.82, 0.78, 0.8), lambda i, k: LOW if i < 3 else WHITE, 17, 10)
    for k in range(16):  # the cloak behind
        a0, a1 = (TAU * (0.2 + 0.6 * j / 16) for j in (k, k + 1))
        m = (a0 + a1) / 2
        at = lambda r, a, u: F(r * math.sin(a), u, r * math.cos(a))  # noqa: E731
        for way in (1, -1):
            col = PURPLE if way > 0 else PURPLE_LOW
            c.face([at(0.56, a0, 1.78), at(0.56, a1, 1.78), at(1.08, a1, 0.34), at(1.08, a0, 0.34)], [col, col, PURPLE_LOW, PURPLE_LOW], out=F(way * math.sin(m), 0.3 * way, way * math.cos(m)))
        c.ball(at(1.08, m, 0.32), (0.13, 0.13, 0.11), "#fff3e6", 6, 4)
    for ring, (r, u, size, col) in enumerate(((0.62, 1.60, 0.19, "#a9d8f2"), (0.55, 1.74, 0.19, "#d9c2ee"), (0.44, 1.86, 0.18, "#fff6e4"))):  # the collar of feathers
        for k in range(15):
            a = TAU * (k + 0.5 * (ring % 2)) / 15
            c.ball(F(r * math.sin(a), u - 0.06 * math.cos(a), r * math.cos(a)), (size, size * 0.8, size * 0.75), col, 7, 4, rot=(0, 0, -a))
    c.ball(F(0, 1.55, 0.78), (0.11, 0.06, 0.13), "#7fc4ea", 9, 5)

    h = p.new("Head", 0, 1.85, 0.05)
    h.tube([F(0, 1.7, 0.0), F(0, 2.0, 0.06), F(0, 2.3, 0.08)], [0.36, 0.3, 0.33], WHITE, 14, steps=2)
    h.ball(F(0, 2.42, 0.1), (0.39, 0.42, 0.37), WHITE, 15, 9)
    for s in (-1, 1):
        eye(h, F(s * 0.19, 2.47, 0.44), 0.12, s, "#5a3a10")
        h.ball(F(s * 0.19, 2.55, 0.455), (0.15, 0.1, 0.07), "#c9a6dd", 8, 5, rot=(0, s * 0.4, 0))
        h.tube([F(s * 0.05, 2.56, 0.54), F(s * 0.2, 2.64, 0.5), F(s * 0.35, 2.72, 0.38)], [0.03, 0.035, 0.015], "#4a5260", 5)
    h.tube([F(0, 2.34, 0.45), F(0, 2.34, 0.78), F(0, 2.26, 1.02), F(0, 2.08, 1.07)], [0.16, 0.13, 0.09, 0.015], ["#ffb733", "#ffb733", "#f59a2c"], 9, steps=3)
    for k in range(9):  # the crown of bones
        a = TAU * k / 9
        x, z = 0.30 * math.sin(a), 0.08 + 0.30 * math.cos(a)
        high = 0.5 if k == 0 else 0.34
        h.stick(F(x, 2.68, z), F(x * 1.3, 2.68 + high, 0.08 + (z - 0.08) * 1.3), 0.026, "#f1ead9", 5)
        h.at(F(x * 1.3, 2.68 + high, 0.08 + (z - 0.08) * 1.3)).lathe([(0.075, -0.03), (0.05, 0.05), (0, 0.16)], "#fffaf0", 5)
        h.at()
    h.tube([F(0.31 * math.sin(TAU * k / 14), 2.72, 0.08 + 0.31 * math.cos(TAU * k / 14)) for k in range(14)], 0.04, "#e6dcc4", 6, closed=True)
    h.ball(F(0, 3.28, 0.49), (0.1, 0.05, 0.13), "#fffaf0", 8, 5)
    h.ball(F(0.02, 3.31, 0.54), 0.025, "#4a5260", 5, 3)

    for s, name in ((-1, "ArmL"), (1, "ArmR")):
        a = p.new(name, s * 0.66, 1.35, 0.05)
        a.ball(F(s * 0.84, 1.16, 0.08), (0.2, 0.34, 0.44), WHITE, 10, 7, rot=(0, s * -0.45, 0))
        for k in range(4):
            a.ball(F(s * (1.02 + 0.05 * k), 0.78 - 0.02 * k, -0.18 + 0.17 * k), (0.07, 0.11, 0.3), TIP if k % 2 == 0 else "#76808e", 7, 5, rot=(0, s * -0.35, 0))
    return p.all


# --- the robot of Doctor Mors ---

@thing
def machine_mors():
    p = Parts()
    # the hips
    c = p.new("Hips", 0, 7.6, 0)
    c.at(F(0, 0, 0)).lathe([(0.9, 6.3), (1.9, 6.7), (2.55, 7.5), (2.7, 8.1), (2.3, 8.35)], [TEAL_LOW, TEAL, TEAL, TEAL_HIGH], 18, sharp=35)
    c.lathe([(2.74, 7.75), (2.80, 7.8), (2.80, 8.02), (2.74, 8.06)], ORANGE, 18, caps=False)
    ring_of_bolts(c, 12, 2.8, 7.9, 0.1, GOLD_LOW)
    c.at()
    for s in (-1, 1):
        c.ball(F(s * 2.15, 7.0, 0), (1.15, 1.15, 1.15), ORANGE, 14, 9)
        joint(c, (s * 2.75, 7.0, 0), 0.62, 0.9, GREY, LIGHT)
    for s, k in ((-1, "L"), (1, "R")):
        c = p.new("Leg" + k, s * 2.3, 7.0, 0)
        c.stick(F(s * 2.35, 6.6, 0), F(s * 2.45, 4.1, 0), 0.62, GREY, 12)
        for n in range(4):
            c.at(F(s * 2.36 + s * 0.03 * n, 0, 0)).lathe([(0.66, 4.55 + 0.5 * n), (0.76, 4.65 + 0.5 * n), (0.66, 4.75 + 0.5 * n)], DARK if n % 2 else LIGHT, 12, caps=False)
            c.at()
        piston(c, (s * 1.75, 6.3, -0.55), (s * 1.9, 4.2, -0.6), 0.2)
        c = p.new("Boot" + k, s * 2.45, 4.0, 0)
        joint(c, (s * 2.45, 4.0, 0), 1.0, 2.3, ORANGE, GOLD)
        c.at(F(s * 2.45, 0, 0)).lathe([(1.75, 1.0), (1.7, 1.25), (1.42, 2.6), (1.3, 3.55), (1.05, 3.8)], [TEAL_LOW, TEAL, TEAL, TEAL_HIGH], 14, sharp=35)
        c.lathe([(1.5, 2.45), (1.58, 2.52), (1.56, 2.78), (1.44, 2.86)], ORANGE, 14, caps=False)
        ring_of_bolts(c, 9, 1.56, 2.65, 0.09, GOLD_LOW)
        c.at()
        # the shoe
        c.ball(F(s * 2.45, 0.35, 0.75), (1.75, 2.55, 1.55), lambda i, j: ORANGE_LOW if i < 1 else ORANGE, 18, 8, low=0.42)
        c.at(F(s * 2.45, 0, 0.75)).lathe([(1.70, 0.0), (1.84, 0.1), (1.84, 0.42), (1.74, 0.5)], [BLACK, BLACK, DARK], 18, deep=1.46, sharp=40)
        c.at()
        c.ball(F(s * 2.45, 0.9, 2.15), (1.05, 0.7, 0.7), ORANGE_HIGH, 12, 6)

    # the bowl: waist, belly, rim, seat
    c = p.new("Body", 0, 8.4, 0)
    for n in range(4):
        c.at().lathe([(1.5 + 0.08 * n, 8.2 + 0.36 * n), (1.95 + 0.1 * n, 8.38 + 0.36 * n), (1.55 + 0.08 * n, 8.56 + 0.36 * n)], [BLACK, DARK], 16, caps=False)
    c.at().lathe([(1.7, 9.5), (2.9, 9.75), (4.2, 10.6), (5.05, 12.0), (5.25, 13.3)], [ORANGE_LOW, ORANGE, TEAL, TEAL], 28, sharp=60, deep=0.92)
    c.lathe([(4.28, 10.62), (4.42, 10.66), (4.56, 10.9), (4.44, 10.98)], ORANGE_LOW, 28, caps=False, deep=0.92)
    c.lathe([(5.2, 13.15), (5.5, 13.25), (5.55, 13.85), (5.3, 14.0), (4.85, 14.0), (4.8, 13.4)], [GREY, GREY, LIGHT, LIGHT, GREY_LOW], 28, sharp=40, caps=False, deep=0.92)
    ring_of_bolts(c, 20, 5.56, 13.55, 0.15, DARK, deep=0.92)
    c.lathe([(4.9, 13.3), (4.88, 13.32), (0, 13.33)], "#5b4a52", 24, caps=False, deep=0.92)
    c.at()
    box(c, (0, 13.7, 0.3), (3.0, 0.7, 2.4), "#8c3b3f", 0.25)  # the seat
    box(c, (0, 15.2, -1.3), (3.2, 3.4, 0.7), "#a5464a", 0.3)
    for k in range(5):  # a desk with lamps before him
        box(c, (-1.7 + 0.85 * k, 14.02, 3.15 - 0.12 * abs(k - 2)), (0.5, 0.35, 0.4), ["#ff6b5a", LAMP, "#7cf09a", "#67d8ff", "#ff9ad0"][k], 0.08, kind="glow")
    box(c, (0, 13.75, 3.1), (4.6, 0.5, 0.9), DARK, 0.12)
    for s in (-1, 1):
        old = c.m  # the headlights
        c.at(F(s * 2.75, 12.1, 3.72), (math.pi / 2 + 0.28, 0, s * 0.55))
        c.lathe([(0.78, -0.3), (0.86, 0.0), (0.82, 0.22), (0.66, 0.24)], GOLD_LOW, 14, caps=False)
        c.lathe([(0.66, 0.16), (0.5, 0.32), (0, 0.4)], LAMP, 14, caps=False, kind="glow")
        c.m = old
        c.at()
        joint(c, (s * 5.2, 12.7, 0), 1.5, 1.0, GREY, LIGHT)
        for k in range(3):  # patches and rust
            box(c, (s * (1.2 + 1.35 * k), 11.45 + 0.55 * k, 4.42 - 0.36 * k * k - 0.05), (0.12, 0.12, 0.12), DARK, 0.04)
    # exhausts on the back
    for s in (-1, 1):
        c.tube([F(s * 1.6, 11.2, -4.3), F(s * 1.7, 11.6, -5.5), F(s * 1.7, 14.2, -5.7)], [0.5, 0.5, 0.56], [GREY_LOW, GREY], 10, steps=3)
        c.at(F(s * 1.7, 14.2, -5.7)).lathe([(0.60, 0), (0.66, 0.1), (0.66, 0.5), (0.44, 0.5), (0.44, 0.1)], DARK, 10, caps=False)
        c.at()

    c = p.new("Grill", 0, 10.9, 3.9)  # the mouth of the machine, the first thing to fall off
    panel(c, [(-2.1, 12.0, 4.72), (2.1, 12.0, 4.72), (1.55, 9.95, 4.2), (-1.55, 9.95, 4.2)], 0.5, ORANGE, ORANGE_LOW)
    panel(c, [(-1.6, 11.75, 4.97), (1.6, 11.75, 4.97), (1.2, 10.2, 4.58), (-1.2, 10.2, 4.58)], 0.12, "#7a3b1c", BLACK)
    for k in range(4):
        u = 10.42 + 0.38 * k
        bar(c, (-1.28 - 0.1 * k, u, 4.72 + 0.1 * k), (1.28 + 0.1 * k, u, 4.72 + 0.1 * k), 0.26, ORANGE_HIGH, tall=0.2)
    for s in (-1, 1):
        for u, x in ((11.8, 1.85), (10.15, 1.42)):
            c.ball(F(s * x, u, 4.98 if u > 11 else 4.52), 0.15, GOLD_LOW, 7, 4)

    c = p.new("Dome", 0, 13.9, 0)  # glass
    c.at(F(0, 13.9, 0)).lathe([(4.9 * math.cos(a), 5.0 * math.sin(a)) for a in [math.pi / 2 * k / 8 for k in range(8)]] + [(0, 5.0)], "#d6f4ff", 24, sharp=100, caps=False, deep=0.92, kind="glass")
    c.at()
    for a0, w in ((-1.08, 0.24), (-0.84, 0.09)):  # its shine
        pts = []
        for t, side in ((0.35, -1), (0.35, 1), (0.85, 1), (0.85, -1)):
            b = a0 + side * w * 0.5
            pts.append(F(4.95 * math.cos(t) * math.sin(b), 13.9 + 5.05 * math.sin(t), 4.6 * math.cos(t) * math.cos(b)))
        c.face(pts, "#ffffff", out=F(math.sin(a0), 0.6, math.cos(a0)), kind="glow")

    c = p.new("Aerial", -4.0, 14.0, -1.8)
    c.at(F(-4.0, 13.9, -1.8)).lathe([(0.75, 0), (0.7, 0.35), (0.3, 0.55)], RED, 12)
    c.at()
    c.tube([F(-4.0, 14.3, -1.8), F(-4.6, 16.4, -2.1), F(-4.9, 18.6, -2.2)], [0.13, 0.11, 0.08], GREY_LOW, 7, steps=2)
    c.ball(F(-4.9, 18.9, -2.2), 0.55, RED_HIGH, 12, 8, kind="glow")

    for s, k in ((-1, "L"), (1, "R")):
        c = p.new("Arm" + k, s * 5.9, 12.7, 0)
        c.ball(F(s * 6.7, 12.7, 0), (1.65, 1.65, 1.65), ORANGE, 18, 12)
        joint(c, (s * 8.15, 12.9, 0), 0.75, 0.5, GREY, LIGHT)
        c.stick(F(s * 7.0, 11.6, 0), F(s * 7.5, 9.1, 0.3), 0.62, GREY, 12)
        for n in range(4):
            c.at(F(s * (7.08 + 0.1 * n), 10.9 - 0.5 * n, 0.07 * n), (0.1, s * -0.18, 0)).lathe([(0.66, -0.1), (0.77, 0), (0.66, 0.1)], LIGHT if n % 2 else DARK, 12, caps=False)
            c.at()
        c = p.new("Fore" + k, s * 7.55, 8.8, 0.35)
        joint(c, (s * 7.55, 8.8, 0.35), 0.95, 2.0, ORANGE, GOLD)
        c.at(F(s * 7.6, 8.2, 0.4)).lathe([(1.35, -2.5), (1.55, -2.3), (1.6, -0.9), (1.35, 0.1), (0.95, 0.4)], [TEAL_LOW, TEAL, TEAL, TEAL_HIGH], 16, sharp=35)
        c.lathe([(1.58, -2.0), (1.72, -1.92), (1.72, -1.5), (1.6, -1.42)], ORANGE, 16, caps=False)
        ring_of_bolts(c, 10, 1.72, -1.7, 0.12, GOLD_LOW)
        c.at()
        c = p.new("Glove" + k, s * 7.6, 5.7, 0.4)  # a boxing glove on a spring
        c.at(F(s * 7.6, 5.6, 0.4)).lathe([(1.35, -0.55), (1.5, -0.4), (1.5, 0.05), (1.3, 0.15)], RED_LOW, 16, sharp=35)
        c.at()
        c.ball(F(s * 7.6, 3.75, 0.55), (1.95, 2.15, 1.95), lambda i, j: RED_LOW if i < 1 else RED_HIGH if i > 8 else RED, 20, 12)
        c.ball(F(s * 7.6, 3.2, 1.15), (1.75, 1.75, 1.45), RED, 16, 10)
        c.ball(F(s * 7.6 - s * 1.5, 4.1, 1.5), (0.75, 1.2, 0.8), RED_HIGH, 12, 8, rot=(0.5, 0, s * 0.3))
        c.tube([F(s * 7.6 - s * 0.9, 4.95, 2.1), F(s * 7.6, 4.5, 2.75), F(s * 7.6 + s * 1.2, 4.3, 2.3)], 0.09, RED_LOW, 5, steps=3)
        for x, u, z in ((0.9, 3.0, 2.55), (-0.3, 2.35, 2.35)):
            c.ball(F(s * (7.6 + x), u, z), 0.24, GOLD, 8, 5)
    return p.all


@thing
def foe_spring():
    """A steel spring 1 m long along +z, for the gloves."""
    c = Mason()
    n = 54
    c.tube([(0.8 * math.cos(TAU * k / 9), -k / n, 0.8 * math.sin(TAU * k / 9)) for k in range(n + 1)], [0.13] * (n + 1), [LIGHT, GREY], 5)
    return c


# --- the snow blower of Baron Mróz ---

@thing
def machine_frost():
    p = Parts()
    c = p.new("Body", 0, 3.0, -1)
    box(c, (0, 5.4, -4.2), (7.4, 5.4, 8.4), STEEL, 0.5, edge=STEEL_HIGH)
    box(c, (0, 4.3, 2.0), (6.6, 4.2, 5.2), STEEL, 0.5, edge=STEEL_HIGH)
    box(c, (0, 8.25, -4.2), (7.8, 0.4, 8.8), STEEL_LOW, 0.12)
    box(c, (0, 2.5, -2.0), (5.4, 1.6, 11.5), DARK, 0.2)
    for s in (-1, 1):
        box(c, (s * 3.75, 6.3, -2.3), (0.2, 1.7, 1.6), STEEL_LOW, 0.08)
        for k in range(4):
            bar(c, (s * 3.9, 5.75 + 0.36 * k, -2.95), (s * 3.9, 5.75 + 0.36 * k, -1.65), 0.16, STEEL_HIGH, tall=0.2)
        box(c, (s * 3.72, 4.2, -2.3), (0.2, 1.1, 1.3), STEEL_HIGH, 0.08)
        for dz in (-0.45, 0.45):
            for du in (-0.35, 0.35):
                c.ball(F(s * 3.85, 4.2 + du, -2.3 + dz), 0.09, DARK, 6, 4)
        for k in range(3):
            box(c, (s * 1.0, 6.42, 0.6 + 0.8 * k), (1.1, 0.1, 0.3), DARK, 0.0)
        # lamps
        c.at(F(s * 2.5, 6.9, 4.1), (math.pi / 2, 0, 0)).lathe([(0.5, -0.5), (0.62, 0), (0.56, 0.14), (0.44, 0.1)], STEEL_LOW, 12, caps=False)
        c.lathe([(0.45, 0.06), (0.3, 0.2), (0, 0.24)], "#d9f6ff", 12, caps=False, kind="glow")
        c.at()
        # the arm that carries the auger
        joint(c, (s * 3.9, 3.4, 2.2), 0.95, 0.8, GREY, LIGHT)
        bar(c, (s * 4.3, 3.4, 2.2), (s * 4.3, 2.75, 7.2), 0.55, GREY_LOW, tall=1.0)
        joint(c, (s * 4.3, 2.75, 7.2), 1.05, 0.7, GREY, LIGHT)
    # snow on the hull
    c.snow(F(0, 8.42, -5.0), (3.5, 3.6, 0.4), 0.4)
    c.snow(F(-1.0, 6.38, 2.6), (1.9, 1.7, 0.28), 2.0)
    for k in range(11):  # icicles along the edge
        for s in (-1, 1):
            z = -8.2 + 0.8 * k
            tall = 0.5 + 0.45 * abs(math.sin(k * 2.3 + s))
            c.at(F(s * 3.95, 8.1, z)).lathe([(0, -tall), (0.16, 0)], ICE_HIGH, 5, caps=False)
    c.at()
    # a balcony with a railing
    for (x0, z0), (x1, z1) in (((-2.9, -1.0), (2.9, -1.0)), ((-2.9, -1.0), (-2.9, -6.4)), ((2.9, -1.0), (2.9, -6.4))):
        for u in (9.9, 11.0):
            c.stick(F(x0, u, z0), F(x1, u, z1), 0.13 if u > 10 else 0.09, LIGHT, 7)
        for k in range(7):
            t = k / 6
            c.stick(F(x0 + (x1 - x0) * t, 8.4, z0 + (z1 - z0) * t), F(x0 + (x1 - x0) * t, 11.0, z0 + (z1 - z0) * t), 0.09, GREY, 6)

    for s, k in ((-1, "L"), (1, "R")):
        c = p.new("Track" + k, s * 4.5, 2.2, -3.0)
        path = track_path()
        n = len(path)
        for i in range(n):  # the belt
            (z0, u0), (z1, u1) = path[i], path[(i + 1) % n]
            mid = ((z0 + z1) / 2 + 3.0, (u0 + u1) / 2 - 2.0)
            out = F(0, mid[1], mid[0] * 0.3)
            c.face([F(s * 4.5 - 1.15, u0, z0), F(s * 4.5 + 1.15, u0, z0), F(s * 4.5 + 1.15, u1, z1), F(s * 4.5 - 1.15, u1, z1)], BLACK, out=out)
        for x in (-1.0, 1.0):
            c.face([F(s * 4.5 + x, u, z) for z, u in path], DARK, out=F(x, 0, 0))
        for z, u, r in ((-6.6, 1.45, 1.2), (0.6, 1.45, 1.2), (-4.6, 3.3, 0.95), (-1.5, 3.3, 0.95)):
            joint(c, (s * 4.5 + s * 0.2, u, z), r, 2.0, GREY_LOW, LIGHT)
        for j in range(4):
            joint(c, (s * 4.5 + s * 0.2, 0.85, -4.8 + 1.25 * j), 0.5, 2.0, GREY, DARK)
        box(c, (s * 5.55, 2.15, -3.0), (0.3, 0.9, 4.4), STEEL, 0.1)
        c.snow(F(s * 5.1, 4.45, -3.0), (0.7, 1.9, 0.22), 1.0)
    for name, far in (("CleatsTop", 1), ("CleatsLow", 0)):  # they slide along, so the tracks run
        c = p.new(name, 0, 0, 0)
        for s in (-1, 1):
            for j in range(13 if not far else 8):
                z = -6.9 + 0.62 * j if not far else -5.1 + 0.62 * j
                box(c, (s * 4.5, 0.16 if not far else 4.36, z), (2.5, 0.26, 0.3), GREY_LOW, 0.05)

    c = p.new("Engine", 0, 6.5, -8.6)  # boiler and chimneys at the back
    box(c, (0, 5.6, -9.3), (5.6, 4.0, 2.2), STEEL_LOW, 0.4, edge=STEEL)
    for k in range(5):
        bar(c, (-1.9, 4.4 + 0.55 * k, -10.46), (1.9, 4.4 + 0.55 * k, -10.46), 0.26, "#ff9a4a" if k < 3 else "#ffcf6a", "glow", tall=0.2)
    for s in (-1, 1):
        c.tube([F(s * 1.9, 7.2, -9.3), F(s * 1.9, 9.6, -9.4), F(s * 2.1, 11.4, -9.6), F(s * 2.5, 12.6, -10.4)], [0.6, 0.6, 0.58, 0.66], [GREY_LOW, GREY, GREY], 11, steps=3)
        c.at(F(s * 1.9, 9.0, -9.35)).lathe([(0.85, -1.2), (0.92, -1.1), (0.92, 1.1), (0.85, 1.2)], STEEL_LOW, 12, sharp=35)
        for j in range(3):
            ring_of_bolts(c, 8, 0.92, -0.7 + 0.7 * j, 0.12, BLACK)
        c.at()
    c.tube([F(2.6, 5.2, -9.9), F(3.9, 5.6, -9.3), F(4.1, 6.8, -7.6), F(3.6, 7.3, -6.6)], 0.26, "#d8564a", 7, steps=4)

    c = p.new("Turret", 0, 6.4, 1.8)  # the bent pipe that blows the snow
    c.at(F(0, 6.3, 1.8)).lathe([(1.75, 0), (1.85, 0.15), (1.85, 0.6), (1.5, 0.75)], GREY_LOW, 16, sharp=35)
    c.at()
    pts = [F(0, 6.9, 1.8), F(0, 9.2, 1.8), F(0, 10.9, 2.5), F(0, 12.2, 4.1), F(0, 12.9, 5.8)]
    c.tube(pts, [1.35, 1.35, 1.4, 1.5, 1.75], [STEEL_HIGH, STEEL, STEEL_HIGH, STEEL], 16, steps=3, caps=False, up=(1, 0, 0))
    c.at(F(0, 12.9, 5.8), (math.pi / 2 - 0.38, 0, 0)).lathe([(1.75, -0.3), (2.15, -0.1), (2.2, 0.55), (1.9, 0.62), (1.65, 0.4), (1.5, -0.6), (0, -0.7)], [STEEL_LOW, STEEL_LOW, STEEL_HIGH, LIGHT, BLACK, BLACK], 18, sharp=35, caps=False)
    for k in range(7):  # ice hangs from its mouth
        a = -math.pi / 2 - 0.9 + 0.3 * k
        c.at(F(1.9 * math.cos(a), 13.0 + 1.9 * math.sin(a), 6.35)).lathe([(0, -0.7 - 0.5 * (k % 2)), (0.2, 0.1)], ICE_HIGH, 5, caps=False)
    for u in (7.7, 9.0):
        c.at(F(0, u, 1.8)).lathe([(1.38, -0.12), (1.52, 0), (1.38, 0.12)], LIGHT, 16, caps=False)
    c.at()
    c.snow(F(0, 12.1, 3.0), (1.2, 1.0, 0.3), 3.0)

    c = p.new("Hood", 0, 5.0, 6.0)  # what covers the auger
    rows = [(5.1, 6.3), (6.3, 6.6), (8.0, 6.0), (9.0, 4.9), (9.2, 4.3)]
    for (z0, u0), (z1, u1) in zip(rows, rows[1:]):
        for way in (1, -1):
            off = 0.0 if way > 0 else -0.25
            col = STEEL if way > 0 else STEEL_LOW
            c.face([F(-4.6, u0 + off, z0), F(4.6, u0 + off, z0), F(4.6, u1 + off, z1), F(-4.6, u1 + off, z1)], [STEEL_HIGH if way > 0 else col] * 2 + [col] * 2, out=F(0, way, 0.4 * way))
    c.face([F(-4.6, 4.3, 9.2), F(4.6, 4.3, 9.2), F(4.6, 4.05, 9.2), F(-4.6, 4.05, 9.2)], LIGHT, out=F(0, 0, 1))
    for s in (-1, 1):
        side = [(5.1, 6.3), (6.3, 6.6), (8.0, 6.0), (9.0, 4.9), (9.2, 4.3), (8.6, 2.0), (5.3, 2.0)]
        for x in (4.6, 4.3):
            c.face([F(s * x, u, z) for z, u in side], STEEL if x > 4.4 else STEEL_LOW, out=F(s if x > 4.4 else -s, 0, 0))
    c.snow(F(0.4, 6.5, 6.7), (3.9, 0.9, 0.34), 1.3, turn=0.0)
    for k in range(13):
        tall = 0.45 + 0.5 * abs(math.sin(k * 1.9))
        c.at(F(-4.3 + 0.72 * k, 4.15, 9.2)).lathe([(0, -tall), (0.17, 0)], ICE_HIGH, 5, caps=False)
    c.at()

    c = p.new("Auger", 0, 2.55, 7.2)  # the great screw of ice: turns round x
    c.stick(F(-4.2, 2.55, 7.2), F(4.2, 2.55, 7.2), 0.42, GREY, 10)
    n = 84
    for strand in (0,):
        ring = []
        for k in range(n + 1):
            a = TAU * 5 * k / n
            x = -4.0 + 8.0 * k / n
            ring.append((x, a))
        for (x0, a0), (x1, a1) in zip(ring, ring[1:]):
            at = lambda x, a, r: F(x, 2.55 + r * math.sin(a), 7.2 + r * math.cos(a))  # noqa: E731
            m = (a0 + a1) / 2
            for way in (-1, 1):
                d = way * 0.13
                c.face([at(x0 + d, a0, 0.5), at(x1 + d, a1, 0.5), at(x1 + d, a1, 2.35), at(x0 + d, a0, 2.35)], [ICE_LOW, ICE_LOW, ICE, ICE], out=F(way, 0, 0))
            c.face([at(x0 - 0.13, a0, 2.35), at(x1 - 0.13, a1, 2.35), at(x1 + 0.13, a1, 2.35), at(x0 + 0.13, a0, 2.35)], "#f2fcff", out=F(0, math.sin(m), math.cos(m)))
    return p.all


def track_path():
    """(ahead, up) round the belt: low and long below, short above."""
    out = []
    for cz, cu, r, a0, a1 in ((0.6, 1.5, 1.45, -90, 60), (-1.5, 3.25, 1.1, 60, 90), (-4.6, 3.25, 1.1, 90, 120), (-6.6, 1.5, 1.45, 120, 270)):
        steps = max(1, round(abs(a1 - a0) / 30))
        for k in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * k / steps)
            out.append((cz + r * math.cos(a), cu + r * math.sin(a)))
    return out


# --- the balloon of Queen Mew ---

@thing
def machine_gull():
    """The floor of the basket is at 0."""
    p = Parts()
    c = p.new("Balloon", 0, 15.5, 0)
    YELLOW, BLUE, CORAL = "#ffcc45", "#4fa3dc", "#ef5b50"
    cols = (CORAL, BLUE, CORAL, YELLOW)
    prof = [(0.0, 8.0), (2.2, 7.75), (4.4, 6.7), (6.2, 4.9), (7.2, 2.6), (7.5, 0.2), (7.15, -2.2), (6.1, -4.6), (4.5, -6.8), (2.7, -8.6)]
    c.at(F(0, 20.0, 0))
    c.lathe(prof[::-1], lambda i, k: cols[(k // 2 + (2 if i < 5 else 0)) % 4], 24, sharp=100, caps=False)
    c.lathe([(2.55, -8.9), (2.95, -8.9), (2.95, -8.2), (2.6, -8.15)], "#c98b45", 20, caps=False)
    c.lathe([(7.45, -0.1), (7.72, 0.0), (7.72, 0.3), (7.45, 0.4)], "#a9713a", 24, caps=False)
    for k in range(12):  # garlands
        a0, a1 = TAU * k / 12, TAU * (k + 1) / 12
        c.ball((7.72 * math.cos(a0), 7.72 * math.sin(a0), 0.15), 0.34, GOLD, 8, 5)
        pts = [((7.66 - 0.1 * math.sin(math.pi * t)) * math.cos(a0 + (a1 - a0) * t), (7.66 - 0.1 * math.sin(math.pi * t)) * math.sin(a0 + (a1 - a0) * t), -0.1 - 1.15 * math.sin(math.pi * t)) for t in (0, 0.25, 0.5, 0.75, 1)]
        c.tube(pts, [0.16, 0.3, 0.36, 0.3, 0.16], "#fff3dc", 6)
    c.at()

    c = p.new("Ropes", 0, 0, 0)
    for k in range(6):
        a = TAU * (k + 0.5) / 6
        c.stick(F(2.9 * math.sin(a), 2.6, 2.9 * math.cos(a)), F(7.2 * math.sin(a), 19.8, 7.2 * math.cos(a)), 0.10, "#b9824a", 5)

    c = p.new("Basket", 0, 0, 0)
    weave = lambda i, k: "#d39a55" if (i + k) % 2 == 0 else "#b97f3f"  # noqa: E731
    c.at().lathe([(2.5, 0.0), (2.75, 0.25), (2.9, 0.75), (3.0, 1.25), (3.05, 1.75), (3.1, 2.25)], weave, 24, sharp=60)
    c.lathe([(3.1, 2.2), (3.35, 2.25), (3.35, 2.6), (3.05, 2.65), (2.8, 2.6), (2.75, 1.5)], ["#a8702f", "#c98b45", "#c98b45", "#a8702f", "#8f5d28"], 24, caps=False, sharp=40)
    c.lathe([(2.55, -0.05), (2.72, 0), (2.72, 0.3), (2.6, 0.35)], "#8f5d28", 24)
    c.lathe([(2.78, 1.45), (0, 1.46)], "#9c6a35", 20, caps=False)
    c.at()
    for k in range(8):
        a = TAU * (k + 0.25) / 8
        c.at(F(3.45 * math.sin(a), 1.4, 3.45 * math.cos(a))).lathe([(0.0, -0.75), (0.34, -0.55), (0.42, -0.1), (0.2, 0.35), (0.26, 0.5)], "#f3e3c2", 9, sharp=70)
        c.at()
    # the throne: a shell behind red velvet
    VEL, VEL_LOW = "#b02f4c", "#84203a"
    box(c, (0, 2.3, -0.2), (3.6, 1.1, 2.6), VEL, 0.35, edge="#cf4a66")
    box(c, (0, 4.6, -1.5), (3.3, 4.2, 0.7), VEL, 0.35, edge="#cf4a66")
    for s in (-1, 1):
        box(c, (s * 1.9, 3.1, -0.2), (0.7, 1.0, 2.7), VEL_LOW, 0.3, edge=VEL)
        c.ball(F(s * 1.9, 3.3, 1.15), (0.42, 0.3, 0.42), GOLD, 10, 6)
    for k in range(7):
        a = -1.2 + 0.4 * k
        c.ball(F(1.9 * math.sin(a), 6.0 + 1.8 * math.cos(a), -1.75), (0.55, 0.26, 1.15), "#fbe7c6" if k % 2 == 0 else "#f3c9a4", 9, 6, rot=(0, a, 0))
    c.ball(F(0, 6.1, -1.55), (0.6, 0.3, 0.6), GOLD, 10, 6)
    return p.all


@thing
def foe_bird():
    """A small gull in the cap of a sailor; flies, its middle is at 0."""
    p = Parts()
    WHITE, GREY_, TIP = "#ffffff", "#b3bfcc", "#4b5566"
    c = p.new("Body")
    c.ball(F(0, 0, 0), (0.3, 0.62, 0.3), lambda i, k: "#e3e9f0" if i < 2 else WHITE, 11, 7)
    c.ball(F(0, 0.22, 0.56), (0.25, 0.27, 0.25), WHITE, 10, 7)
    c.at(F(0, 0.18, 0.76), (math.pi / 2, 0, 0)).lathe([(0.1, 0), (0.07, 0.18), (0, 0.34)], "#f7a62e", 7)
    c.at(F(0, 0.42, 0.52), (0.1, 0, 0)).lathe([(0.22, 0), (0.22, 0.09)], "#2f5fb3", 11, caps=False)
    c.lathe([(0.22, 0.09), (0.31, 0.15), (0.28, 0.23), (0, 0.25)], "#ffffff", 11, caps=False)
    c.at()
    for s in (-1, 1):
        c.ball(F(s * 0.13, 0.28, 0.76), (0.055, 0.04, 0.07), "#2b2f3f", 6, 4)
        c.ball(F(s * 0.12, -0.24, -0.35), (0.07, 0.16, 0.05), "#f7a62e", 6, 3)
    for k in (-1, 0, 1):
        for up in (1, -1):
            c.face([F(k * 0.1 - 0.07, 0.03, -0.5), F(k * 0.1 + 0.07, 0.03, -0.5), F(k * 0.18 + 0.07, 0.03, -0.95), F(k * 0.18 - 0.07, 0.03, -0.95)], [WHITE, WHITE, GREY_, GREY_], out=F(0, up, 0))
    for s, name in ((-1, "WingL"), (1, "WingR")):
        w = p.new(name, s * 0.2, 0.08, 0.05)
        rows = [(0.15, 0.34, -0.3), (0.7, 0.42, -0.28), (1.2, 0.26, -0.3), (1.6, -0.02, -0.36)]
        for a, b in zip(rows, rows[1:]):
            for up in (1, -1):
                tip = b[0] > 1.5
                w.face([F(s * a[0], 0.1 + up * 0.02, a[1]), F(s * b[0], 0.1 + up * 0.02, b[1]), F(s * b[0], 0.1, b[2]), F(s * a[0], 0.1, a[2])],
                       [GREY_, TIP if tip else GREY_, TIP if tip else WHITE, WHITE] if up > 0 else "#f0f3f7", out=F(0, up, 0))
    return p.all


@thing
def foe_fish():
    """A fish that falls from the sky, 1.6 m, its head down."""
    c = Mason()
    c.ball(F(0, 0, 0), (0.3, 0.2, 0.62), lambda i, k: "#e7f1f8" if k % 12 in (2, 3, 4) else "#6fa7cf" if i < 6 else "#5589b5", 12, 8)
    for s in (-1, 1):
        c.ball(F(0.02, -0.34, s * 0.16), (0.09, 0.05, 0.09), "#ffffff", 7, 4)
        c.ball(F(0.02, -0.35, s * 0.20), (0.05, 0.03, 0.05), "#22303f", 6, 4)
        c.face([F(0, 0.5, 0.05 * s), F(-0.34, 1.0, 0.05 * s), F(0, 0.86, 0.05 * s), F(0.34, 1.0, 0.05 * s)], "#4a7ba6", out=F(0, 0, s))
    return c


@thing
def foe_chute():
    """A parachute 6 m wide; whoever hangs on it is at 0."""
    c = Mason()
    cols = ("#ff7a6b", "#fff6e6")
    for way in (1, -1):
        for k in range(12):
            a0, a1 = TAU * k / 12, TAU * (k + 1) / 12
            m = (a0 + a1) / 2
            rings = [(0.0, 8.6), (1.3, 8.35), (2.4, 7.6), (3.1, 6.5)]
            for (r0, u0), (r1, u1) in zip(rings, rings[1:]):
                q = [F(r0 * math.sin(a0), u0, r0 * math.cos(a0)), F(r0 * math.sin(a1), u0, r0 * math.cos(a1)), F(r1 * math.sin(a1), u1, r1 * math.cos(a1)), F(r1 * math.sin(a0), u1, r1 * math.cos(a0))]
                c.face(q if r0 > 0 else q[1:], cols[k % 2] if way > 0 else mix(cols[k % 2], "#5a4a6a", 0.25), out=F(way * math.sin(m), way * 0.8, way * math.cos(m)))
    for k in range(6):
        a = TAU * k / 6
        c.stick(F(3.1 * math.sin(a), 6.5, 3.1 * math.cos(a)), F(0.3 * math.sin(a), 2.3, 0.3 * math.cos(a)), 0.035, "#7a5a40", 4)
    return c


if __name__ == "__main__":
    build(THINGS, "foes")
