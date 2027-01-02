"""The secret base of the heroes (docs/references/hero_base.jpg), in metres, F(x, up, ahead) as in hero_robots.py (ahead = +z of the game, towards the eye):
an ice cave (base_room) with five boxes for the robots in a half circle (base_bay, its middle at 0, open towards the eye), a gallery over them with the glass
cases of the suits (base_case), the round stage of the team (base_stage), the stand with the picture of light of the mech (base_stand), the slide (base_slide;
its way is written again in scripts/world/hero_base.gd), the great screen (base_screen) and an aquarium (base_tank). Parts called Tint get their colour from the game.

    tools/blender/build.sh "hero_base.py [id ...]" """
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hero_robots import F, bar, box  # noqa: E402
from hero_foes import Parts  # noqa: E402
from city_kit import GOLD, GOLD_DARK, SNOW, TAU, WOOD, Mason, build, mix  # noqa: E402

THINGS = {}
ICE = ["#79b5de", "#84bfe5", "#90c9eb", "#9dd2f0", "#b4e0f6"]
STEEL, STEEL_LOW, STEEL_HIGH, DARK, BLACK = "#7e95b3", "#5b7192", "#a9bdd4", "#3d4c66", "#2b364b"
LAMP = "#ffe9a8"
# the same numbers in hero_base.gd
R, IN, OUT, UP, EDGE = 11.0, 7.6, 14.0, 4.4, 8.5
SIDE, NEAR, TALL = 14.6, 15.0, 10.5


def thing(f):
    THINGS[f.__name__] = f
    return f


def P(a, r, up):
    """A point of the half circle: a = 0 in the middle at the back, in degrees."""
    a = math.radians(a)
    return F(r * math.sin(a), up, -r * math.cos(a))


@thing
def base_room():
    c = Mason()
    dice = random.Random(7)
    # the floor: slabs of ice in rings, with a dark joint between them
    def ground(x, z):
        return x if abs(x) < SIDE else math.copysign(SIDE, x), z
    rings = [0.0, 3.4, 5.6, IN, 9.4, 12.0, 15.5, 20.0]
    for i in range(len(rings) - 1):
        n = 16 if i < 3 else 30
        for k in range(n):
            a, b = TAU * k / n, TAU * (k + 1) / n
            col = mix("#8fbfe0", "#b7dcf0", dice.random())
            gap = 0.03
            q = []
            for r, t in ((rings[i] + gap, a + gap / max(rings[i], 1.0)), (rings[i + 1] - gap, a + gap / rings[i + 1]), (rings[i + 1] - gap, b - gap / rings[i + 1]), (rings[i] + gap, b - gap / max(rings[i], 1.0))):
                q.append(F(*(lambda g: (g[0], 0.0, g[1]))(ground(r * math.cos(t), r * math.sin(t)))))
            c.face(q, [mix(col, "#e4f5ff", 0.35), col, col, mix(col, "#e4f5ff", 0.35)], out=(0, 0, 1))
    c.face([F(-20, -0.02, -20), F(20, -0.02, -20), F(20, -0.02, 20), F(-20, -0.02, 20)], "#5f93bd", out=(0, 0, 1))
    # the cave: a skin of ice from the floor to the top
    way = [(-SIDE, z) for z in (NEAR, 11, 7.5, 3.5)] + [(SIDE * math.sin(math.radians(a)), -SIDE * math.cos(math.radians(a))) for a in range(-90, 91, 9)] + [(SIDE, z) for z in (3.5, 7.5, 11, NEAR)]
    rows = []
    levels = [(0.0, 1.0), (1.6, 1.03), (3.4, 1.0), (5.4, 1.02), (7.2, 0.97), (8.8, 0.86), (10.0, 0.62), (10.6, 0.34), (10.8, 0.0)]
    for j, (up, k) in enumerate(levels):
        row = []
        for i, (x, z) in enumerate(way):
            out = dice.uniform(-0.55, 0.45) if 0 < j < len(levels) - 1 else 0.0
            size = k * (1 + out / 14.6)
            row.append((x * size, up + (dice.uniform(-0.45, 0.45) if 0 < j < len(levels) - 1 else 0.0), z * size if z < 0 else z))
        rows.append(row)
    for j in range(len(rows) - 1):
        for i in range(len(way) - 1):
            q = [rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]]
            for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3])) if (i + j) % 2 else ((q[0], q[1], q[3]), (q[1], q[2], q[3])):
                mid = [sum(p[m] for p in t) / 3 for m in range(3)]
                col = ICE[min(4, max(0, int(dice.gauss(2.0 if j < 5 else 1.2, 0.9))))]
                c.face([F(*p) for p in t], col, out=F(-mid[0], 3.0 - mid[1], -mid[2] + 2.0))
    # icicles
    for k in range(34):
        a, r = math.radians(dice.uniform(-112, 112)), dice.uniform(7.2, 13.0)
        x, z = r * math.sin(a), -r * math.cos(a)
        up = 10.9 - 3.4 * (r / 14.6) ** 3.2
        long, wide = dice.uniform(0.9, 2.3), dice.uniform(0.2, 0.42)
        c.at(F(x, up + 0.3, z))
        c.lathe([(0.0, -long), (wide * 0.45, -long * 0.5), (wide, 0.0)], [mix("#e8fbff", "#9fe0f5", dice.random()), "#8fcbe8"], 5, sharp=10, caps=False)
    c.at()
    # crystals and snow along the walls
    for x, z, big in ((-13.2, 2.2, 1.0), (13.3, 1.6, 0.8), (-13.4, 9.6, 1.2), (13.4, 9.8, 1.2)):
        c.snow(F(x, 0, z), (1.7 * big, 1.3 * big, 0.5 * big), x)
        for k in range(4):
            a = TAU * k / 4 + x
            far = 0.5 * big if k else 0.0
            tall = (1.9 if k == 0 else 0.9 + 0.3 * (k % 2)) * big
            c.at(F(x + far * math.cos(a), 0.25, z + far * math.sin(a)), (0.25 * math.sin(a), 0.25 * math.cos(a), a))
            c.lathe([(0.22 * big, 0.0), (0.30 * big, tall * 0.7), (0.0, tall)], ["#4fc4dc", "#b6f4fb"], 6, sharp=10, kind="glow" if k == 0 else "soft", caps=False)
        c.at()
    # the gallery: a thick slab with a bright edge, under it the lintel of the boxes
    n = 30
    for k in range(n):
        a, b = -90 + 180 * k / n, -90 + 180 * (k + 1) / n
        c.face([P(a, EDGE, UP + 0.35), P(b, EDGE, UP + 0.35), P(b, OUT + 1, UP + 0.35), P(a, OUT + 1, UP + 0.35)], ["#a7cbe4", "#a7cbe4", "#7ba7cb", "#7ba7cb"], out=(0, 0, 1))
        c.face([P(a, EDGE, UP), P(b, EDGE, UP), P(b, OUT + 1, UP), P(a, OUT + 1, UP)], STEEL_LOW, out=(0, 0, -1))
        face = P((a + b) / 2, -1.0, 0)
        c.face([P(a, EDGE, UP - 0.25), P(b, EDGE, UP - 0.25), P(b, EDGE, UP + 0.4), P(a, EDGE, UP + 0.4)], STEEL, out=face)
        c.face([P(a, EDGE + 0.25, UP - 0.25), P(b, EDGE + 0.25, UP - 0.25), P(b, EDGE, UP - 0.25), P(a, EDGE, UP - 0.25)], DARK, out=(0, 0, -1))
        c.face([P(a + 0.5, EDGE - 0.03, UP + 0.02), P(b - 0.5, EDGE - 0.03, UP + 0.02), P(b - 0.5, EDGE - 0.03, UP + 0.14), P(a + 0.5, EDGE - 0.03, UP + 0.14)], LAMP, out=face, kind="glow")
    c.tube([P(-90 + 6 * k, EDGE + 0.12, UP + 0.72) for k in range(31)], 0.05, GOLD, 5)
    for k in range(31):
        c.stick(P(-90 + 6 * k, EDGE + 0.12, UP + 0.35), P(-90 + 6 * k, EDGE + 0.12, UP + 0.72), 0.03, STEEL_HIGH, 4, caps=False)
    # lanterns
    for x, up, z in ((-4.4, 7.9, -1.0), (4.4, 7.9, -1.0), (-9.6, 7.4, 3.6), (9.6, 8.6, 3.0), (0.0, 8.7, -4.5)):
        c.stick(F(x, up + 0.6, z), F(x, 11.0, z), 0.035, WOOD, 4, caps=False)
        c.at(F(x, up, z))
        c.lathe([(0.12, 0.62), (0.42, 0.42), (0.46, 0.34)][::-1], GOLD_DARK, 8, sharp=20)
        c.lathe([(0.26, -0.36), (0.36, 0.34)], LAMP, 8, sharp=20, kind="glow")
        c.lathe([(0.10, -0.52), (0.32, -0.44), (0.30, -0.34)], GOLD_DARK, 8, sharp=20)
        c.at()
    return c


@thing
def base_bay():
    """One box: its robot stands at 0 and looks to +z; the walls run along the radii."""
    p = Parts()
    c = p.new("Body")
    t = p.new("Tint")
    half = math.radians(18)

    def at(side, r, up, more=0.0):  # a point of the side wall (side -1, 1), r from the middle of the base
        return F(side * (r * math.sin(half) - more), up, R - r * math.cos(half))
    back = lambda x, up: F(x, up, R - OUT * math.cos(half) + 0.15)  # noqa: E731
    w = OUT * math.sin(half)
    # the floor of plates and the stand
    c.face([at(-1, IN, 0.03), at(1, IN, 0.03), at(1, OUT, 0.03), at(-1, OUT, 0.03)], ["#8296b2", "#8296b2", "#5d7091", "#5d7091"], out=(0, 0, 1))
    c.at(F(0, 0.03, 0))
    c.lathe([(2.45, 0.0), (2.45, 0.10), (2.25, 0.14)], [STEEL_LOW, STEEL_HIGH], 28, caps=False)
    c.face([(2.25 * math.cos(TAU * k / 28), 2.25 * math.sin(TAU * k / 28), 0.14) for k in range(28)], "#6d82a2", out=(0, 0, 1))
    t.at(F(0, 0.03, 0))
    for k in range(28):
        if k % 7 == 6:
            continue
        a, b = TAU * k / 28, TAU * (k + 1) / 28
        t.face([(r * math.cos(x), r * math.sin(x), 0.155) for r, x in ((2.0, a), (2.0, b), (1.86, b), (1.86, a))], "#ffffff", out=(0, 0, 1), kind="glow")
    c.at()
    t.at()
    # stripes of light on the floor: the way out
    for s in (-1, 1):
        t.face([F(s * 1.5, 0.05, 2.5), F(s * 1.68, 0.05, 2.5), F(s * 1.68, 0.05, 3.55), F(s * 1.5, 0.05, 3.55)], "#ffffff", out=(0, 0, 1), kind="glow")
    # the back wall with a great round sign
    c.face([back(-w, 0), back(w, 0), back(w, UP), back(-w, UP)], ["#55698a", "#55698a", "#7288a8", "#7288a8"], out=F(0, 0, 1))
    for s in (-1, 0, 1):
        box(c, (s * 2.7, 2.1, R - OUT * math.cos(half) + 0.22), (2.3, 3.5, 0.12), "#8097b6" if s else "#8ea5c2", 0.05)
    for up in (0.55, 3.72):
        for s in (-1, 1):
            a = back(s * 1.6, up)
            bar(t, (s * 1.55, up, R - OUT * math.cos(half) + 0.33), (s * 3.75, up, R - OUT * math.cos(half) + 0.33), 0.09, "#ffffff", "glow")
    # side walls: thick, with a rounded front where a small desk stands
    for s in (-1, 1):
        out = at(-s, 10, 0)
        inside = (-s * math.cos(half), 0, 0)
        c.face([at(s, IN, 0, 0.14), at(s, OUT, 0, 0.14), at(s, OUT, UP, 0.14), at(s, IN, UP, 0.14)], ["#6d83a4", "#566a8b", "#6d83a4", "#8ca2c0"], out=inside)
        c.face([at(s, IN, 0, 0.14), at(s, IN, 0, 0.0), at(s, IN, UP, 0.0), at(s, IN, UP, 0.14)], STEEL_HIGH, out=F(0, 0, 1))
        for r in (8.7, 10.3, 11.9):
            q = [at(s, r, 1.0, 0.18), at(s, r + 1.1, 1.0, 0.18), at(s, r + 1.1, 2.9, 0.18), at(s, r, 2.9, 0.18)]
            c.face(q, "#93a9c6", out=inside)
        t.face([at(s, IN + 0.3, 3.5, 0.18), at(s, OUT - 0.4, 3.5, 0.18), at(s, OUT - 0.4, 3.62, 0.18), at(s, IN + 0.3, 3.62, 0.18)], "#ffffff", out=inside, kind="glow")
    # lamps in the ceiling
    for s in (-1, 1):
        box(c, (s * 1.3, UP - 0.1, 0.2), (0.7, 0.16, 1.7), DARK, 0.04)
        box(c, (s * 1.3, UP - 0.2, 0.2), (0.5, 0.06, 1.5), "#fff6d8", 0.0, kind="glow")
    # a post at the right corner with a screen: shared by two boxes
    x, _, z = (IN * math.sin(half), 0, R - IN * math.cos(half))
    c.at(F(x, 0, z))
    c.lathe([(0.34, 0.0), (0.30, 0.16), (0.20, 0.24), (0.20, UP - 0.5), (0.34, UP - 0.28), (0.34, UP - 0.2)], [DARK, STEEL_LOW, STEEL_HIGH, STEEL, STEEL_LOW], 10, caps=False)
    t.at(F(x, 0, z))
    t.lathe([(0.215, 0.6), (0.215, 0.75)], "#ffffff", 10, kind="glow", caps=False)
    t.lathe([(0.215, 3.1), (0.215, 3.25)], "#ffffff", 10, kind="glow", caps=False)
    c.at()
    t.at()
    return p.all


@thing
def base_case():
    """A case for a suit: what stands in it stands at 0.5; open to the front, with two streaks of glass."""
    p = Parts()
    c, t = p.new("Body"), p.new("Tint")
    c.lathe([(1.18, 0.0), (1.18, 0.12), (1.05, 0.2), (1.05, 0.42), (1.12, 0.5)], [DARK, STEEL_LOW, STEEL, STEEL_HIGH], 20, caps=False)
    c.face([(1.12 * math.cos(TAU * k / 20), 1.12 * math.sin(TAU * k / 20), 0.5) for k in range(20)], "#dfeefa", out=(0, 0, 1))
    # the shell behind: towards -z of the game = +y here
    for k in range(12):
        a, b = math.radians(-12 + 204 * k / 12), math.radians(-12 + 204 * (k + 1) / 12)
        q = lambda r, x, z: (r * math.cos(x), r * math.sin(x), z)  # noqa: E731
        c.face([q(1.02, a, 0.5), q(1.02, b, 0.5), q(1.02, b, 3.5), q(1.02, a, 3.5)], ["#cfe6f5", "#cfe6f5", "#fff3cc", "#fff3cc"], [(-math.cos(x), -math.sin(x), 0) for x in (a, b, b, a)], kind="glow")
        c.face([q(1.10, a, 0.5), q(1.10, b, 0.5), q(1.10, b, 3.5), q(1.10, a, 3.5)], STEEL_LOW, [(math.cos(x), math.sin(x), 0) for x in (a, b, b, a)])
    for s in (-1, 1):
        a = math.radians(90 + s * 102)
        c.stick((1.06 * math.cos(a), 1.06 * math.sin(a), 0.45), (1.06 * math.cos(a), 1.06 * math.sin(a), 3.55), 0.06, STEEL_HIGH, 6, caps=False)
    c.lathe([(1.12, 3.48), (1.20, 3.58), (1.20, 3.9), (1.05, 4.0), (0.0, 4.06)], [STEEL_HIGH, STEEL, STEEL_LOW, STEEL], 20, caps=False)
    c.face([(1.12 * math.cos(TAU * k / 20), 1.12 * math.sin(TAU * k / 20), 3.48) for k in range(20)], "#fff3cf", out=(0, 0, -1), kind="glow")
    for z0, z1, r in ((0.25, 0.36, 1.07), (3.68, 3.8, 1.215)):
        t.lathe([(r, z0), (r, z1)], "#ffffff", 20, kind="glow", caps=False)
    return p.all


@thing
def base_stage():
    p = Parts()
    c, t = p.new("Body"), p.new("Glow")
    n = 32
    c.lathe([(3.55, 0.0), (3.45, 0.22), (3.2, 0.34), (3.0, 0.36)], [STEEL_LOW, STEEL, STEEL_HIGH], n, caps=False)
    for k in range(n):
        a, b = TAU * k / n, TAU * (k + 1) / n
        q = lambda r, x: (r * math.cos(x), r * math.sin(x), 0.36)  # noqa: E731
        t.face([q(3.0, a), q(3.0, b), q(1.9, b), q(1.9, a)], ["#63d3f0", "#63d3f0", "#aee9f6", "#aee9f6"] if k % 4 else ["#fff2c4"] * 4, out=(0, 0, 1), kind="glow")
    t.face([(1.9 * math.cos(TAU * k / n), 1.9 * math.sin(TAU * k / n), 0.36) for k in range(n)], "#fbf3d2", out=(0, 0, 1), kind="glow")
    for k in range(8):
        a = TAU * (k + 0.5) / 8
        c.at((3.35 * math.cos(a), 3.35 * math.sin(a), 0.2), (0, 0, a))
        c.box((0.0, 0, 0.02), (0.55, 0.62, 0.46), STEEL_LOW, 0.06)
        c.box((-0.03, 0, 0.27), (0.50, 0.50, 0.08), GOLD, 0.03)
        c.box((0.285, 0, 0.02), (0.03, 0.34, 0.26), LAMP, 0.0, kind="glow")
    c.at()
    return p.all


@thing
def base_stand():
    """Under the picture of light of the mech."""
    p = Parts()
    c, t = p.new("Body"), p.new("Tint")
    c.lathe([(1.35, 0.0), (1.35, 0.14), (1.1, 0.3), (0.8, 0.5), (0.8, 0.75), (1.15, 0.95), (1.2, 1.05)], [DARK, STEEL, STEEL_LOW, STEEL, STEEL_LOW, STEEL_HIGH], 20, caps=False)
    c.face([(1.2 * math.cos(TAU * k / 20), 1.2 * math.sin(TAU * k / 20), 1.05) for k in range(20)], BLACK, out=(0, 0, 1))
    for r in (0.95, 0.55):
        for k in range(20):
            a, b = TAU * k / 20, TAU * (k + 1) / 20
            t.face([(q * math.cos(x), q * math.sin(x), 1.065) for q, x in ((r, a), (r, b), (r - 0.13, b), (r - 0.13, a))], "#ffffff", out=(0, 0, 1), kind="glow")
    for k in range(5):  # five stones: the five robots
        a = math.radians(-90 + (k - 2) * 24)
        c.at((1.03 * math.cos(a), 1.03 * math.sin(a), 0.66), (0, 0, a))
        c.ball((0, 0, 0), (0.12, 0.16, 0.16), ["#3a84e6", "#e2483f", "#7fa84e", "#2fa9ad", "#ff8f2e"][k], 8, 5, kind="glow")
    c.at()
    return p.all


def slide_way(t):
    """t 0-1 from the hatch to the stage."""
    if t < 0.16:
        k = t / 0.16
        return (14.4 - 2.9 * k, 7.2 - 0.9 * k, 1.9)
    if t < 0.84:
        k = (t - 0.16) / 0.68
        a = math.radians(-90 - 360 * k)
        return (11.5 + 2.1 * math.cos(a), 6.3 - 5.0 * k, 4.0 + 2.1 * math.sin(a))
    k = (t - 0.84) / 0.16
    return (11.5 - 5.6 * k, 1.3 - 0.75 * math.sin(k * math.pi / 2), 1.9)


@thing
def base_slide():
    c = Mason()
    n = 54
    rows = []
    for i in range(n + 1):
        a, b, m = slide_way(max(0.0, i / n - 0.004)), slide_way(min(1.0, i / n + 0.004)), slide_way(i / n)
        dx, dz = b[0] - a[0], b[2] - a[2]
        far = math.hypot(dx, dz)
        sx, sz = -dz / far, dx / far
        row = []
        for k in range(7):  # a half pipe
            u = math.radians(-100 + 200 * k / 6)
            row.append(((m[0] + sx * 0.72 * math.sin(u), m[1] + 0.66 - 0.66 * math.cos(u), m[2] + sz * 0.72 * math.sin(u)), (-sx * math.sin(u), math.cos(u), -sz * math.sin(u))))
        rows.append(row)
    for i in range(n):
        for k in range(6):
            q = [rows[i][k], rows[i + 1][k], rows[i + 1][k + 1], rows[i][k + 1]]
            col = ["#ffb53c", "#ffb53c", "#f29a28", "#f29a28"] if k in (0, 5) else ["#f7a833"] * 4 if i % 6 else ["#e08a1e"] * 4
            c.face([F(*p[0]) for p in q], col, [F(*p[1]) for p in q])
            c.face([F(p[0][0], p[0][1] - 0.05, p[0][2]) for p in q], "#c9741c", [F(*[-x for x in p[1]]) for p in q])
    for k in (0, 6):
        c.tube([F(*rows[i][k][0]) for i in range(0, n + 1)], 0.07, "#ffd070", 5)
    c.stick(F(11.5, 0, 4.0), F(11.5, 7.0, 4.0), 0.16, STEEL, 10)
    c.ball(F(11.5, 7.05, 4.0), 0.28, GOLD, 10, 6)
    for t in (0.3, 0.46, 0.62, 0.78):
        x, up, z = slide_way(t)
        c.stick(F(11.5, up - 0.1, 4.0), F(x, up, z), 0.06, STEEL_LOW, 5, caps=False)
    c.stick(F(7.0, 0, 1.9), F(7.0, 0.6, 1.9), 0.1, STEEL, 6)
    # the hatch in the wall: a ring of steel, looking to -x
    from mathutils import Matrix, Vector
    c.m = Matrix.Translation(Vector(F(14.0, 7.9, 1.9))) @ Matrix.Rotation(-math.pi / 2, 4, "Y")
    c.lathe([(1.15, -0.6), (1.15, 0.30), (1.25, 0.42), (1.5, 0.42), (1.58, 0.3), (1.58, -0.6)], [BLACK, STEEL_HIGH, STEEL, STEEL_LOW, STEEL_LOW], 22, caps=False)
    c.face([(1.16 * math.cos(TAU * k / 22), 1.16 * math.sin(TAU * k / 22), -0.5) for k in range(22)], BLACK, out=(0, 0, 1))
    for k in range(10):
        a = TAU * k / 10
        c.ball((1.38 * math.cos(a), 1.38 * math.sin(a), 0.44), 0.08, GOLD, 6, 4)
    c.at()
    return c


@thing
def base_screen():
    """The great screen with its desks: bent, in the middle of it 0, 3.4, 0; it looks to +z."""
    p = Parts()
    c, s = p.new("Body"), p.new("Screen")
    wide, n = 7.0, 10
    x = lambda k: -wide / 2 + wide * k / n  # noqa: E731
    z = lambda v: (v / (wide / 2)) ** 2 * 0.7  # noqa: E731
    for k in range(n):
        a, b = x(k), x(k + 1)
        s.glass[len(s.faces)] = ([(k / n, 0), ((k + 1) / n, 0), ((k + 1) / n, 1), (k / n, 1)], 1.0)
        s.faces.append(([__import__("mathutils").Vector(F(*q)) for q in ((a, 1.8, z(a)), (b, 1.8, z(b)), (b, 5.1, z(b)), (a, 5.1, z(a)))], [__import__("mathutils").Vector(F(0, 0, 1))] * 4, [(1, 1, 1)] * 4, "glow"))
        for lo, hi in ((1.5, 1.8), (5.1, 5.4)):
            c.face([F(a, lo, z(a) + 0.06), F(b, lo, z(b) + 0.06), F(b, hi, z(b) + 0.06), F(a, hi, z(a) + 0.06)], STEEL_HIGH, out=F(0, 0, 1))
        c.face([F(a, 1.5, z(a) + 0.06), F(b, 1.5, z(b) + 0.06), F(b, 1.5, z(b) - 0.3), F(a, 1.5, z(a) - 0.3)], STEEL_LOW, out=(0, 0, -1))
        c.face([F(a, 5.4, z(a) + 0.06), F(b, 5.4, z(b) + 0.06), F(b, 5.4, z(b) - 0.3), F(a, 5.4, z(a) - 0.3)], STEEL_LOW, out=(0, 0, 1))
        c.face([F(a, 1.5, z(a) - 0.3), F(b, 1.5, z(b) - 0.3), F(b, 5.4, z(b) - 0.3), F(a, 5.4, z(a) - 0.3)], DARK, out=F(0, 0, -1))
    for q in (-1, 1):
        box(c, (q * (wide / 2 + 0.1), 3.45, 0.66), (0.32, 3.9, 0.36), STEEL, 0.06)
        bar(c, (q * 2.4, 0, -0.5), (q * 2.4, 5.0, 0.0), 0.24, STEEL_LOW)
    for k in (-1, 0, 1):  # desks with buttons
        turn = -k * 0.32
        c.at(F(k * 2.25, 0, 1.7 + 0.35 * abs(k)), (0, 0, turn))
        box(c, (0, 0.5, 0), (2.0, 1.0, 0.9), STEEL_LOW, 0.05)
        top = [(-1.05, 1.0, 0.55), (1.05, 1.0, 0.55), (1.05, 1.32, -0.45), (-1.05, 1.32, -0.45)]
        c.face([F(*q) for q in top], STEEL_HIGH, out=F(0, 1, 0.3))
        c.face([F(*q) for q in (top[3], top[2], (1.05, 0.9, -0.45), (-1.05, 0.9, -0.45))], STEEL, out=F(0, 0, -1))
        on = lambda u, v: F(u, 1.02 + 0.32 * (0.55 - v), v)  # noqa: E731
        c.face([on(-0.9, 0.35), on(-0.1, 0.35), on(-0.1, -0.3), on(-0.9, -0.3)], "#123f3c", out=F(0, 1, 0.3))
        for r in (0.24, 0.13):
            m = (-0.5, 0.02)
            for j in range(14):
                a, b = TAU * j / 14, TAU * (j + 1) / 14
                lift = lambda u, v: F(u, 1.03 + 0.32 * (0.55 - v), v)  # noqa: E731
                c.face([lift(m[0] + q * math.cos(y), m[1] + q * math.sin(y)) for q, y in ((r, a), (r, b), (r - 0.03, b), (r - 0.03, a))], "#6dffb0", out=F(0, 1, 0.3), kind="glow")
        for j in range(6):
            c.ball(on(0.15 + 0.32 * (j % 3), 0.28 - 0.42 * (j // 3)), (0.10, 0.10, 0.07), ["#ff5a4d", "#ffd34d", "#6dffb0", "#5fd0ff", "#ffb02e", "#ff8fb0"][(j + k) % 6], 8, 4, kind="glow")
    c.at()
    return p.all


@thing
def base_tank():
    """An aquarium: its glass and fish come from the game."""
    c = Mason()
    c.lathe([(1.25, 0.0), (1.25, 0.2), (1.1, 0.35), (1.1, 0.8), (1.2, 0.95)], ["#6b4f9e", "#8a6bc4", "#7a5cb5", "#9d80d6"], 18, caps=False)
    c.face([(1.1 * math.cos(TAU * k / 18), 1.1 * math.sin(TAU * k / 18), 1.05) for k in range(18)], "#f0dba6", out=(0, 0, 1))
    for k in range(12):  # the wall behind
        a, b = math.radians(-12 + 204 * k / 12), math.radians(-12 + 204 * (k + 1) / 12)
        c.face([(1.1 * math.cos(x), 1.1 * math.sin(x), z) for x, z in ((a, 0.95), (b, 0.95), (b, 3.6), (a, 3.6))], ["#2f93c4", "#2f93c4", "#8fe2f5", "#8fe2f5"], [(-math.cos(x), -math.sin(x), 0) for x in (a, b, b, a)], kind="glow")
    c.lathe([(1.15, 3.55), (1.25, 3.65), (1.25, 3.95), (0.95, 4.3), (0.5, 4.45), (0.0, 4.48)], ["#9d80d6", "#8a6bc4", "#7a5cb5", "#8a6bc4", "#9d80d6"], 18, caps=False)
    for x, z, tall, col in ((-0.5, 0.1, 0.9, "#ff6f61"), (0.45, -0.3, 1.4, "#3fae6a"), (0.62, 0.15, 1.0, "#55c47c"), (-0.1, -0.5, 0.6, "#ffb347")):
        for k in range(3):
            c.tube([F(x + 0.07 * k, 1.0, z), F(x + 0.16 * (k - 1), 1.0 + tall * 0.5, z + 0.05 * k), F(x + 0.22 * (k - 1), 1.0 + tall * (0.8 + 0.1 * k), z)], [0.07, 0.06, 0.03], col, 5)
    return c


if __name__ == "__main__":
    build(THINGS, "base")
