"""Who lives in the city of the heroes besides the penguins that walk about (docs/references/hero_folk.jpg): the rascals r_*, those who need help f_*, the insects, and
what the heroes wear round the body x_*: assets/models/city/<id>.glb. Everything looks to -Y; named parts turn round their own pivots (scripts/world/hero/hero_folk.gd).
Usage: tools/blender/build.sh "hero_folk.py [id ...]" """
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from city_kit import GOLD, GOLD_DARK, RED, RED_DARK, SNOW, SNOW_LOW, TAU, WOOD, WOOD_DARK, Mason, arch, build, mix, shrink  # noqa: E402

THINGS = {}
COAL, CARROT, PINK, BEAK = "#2b3040", "#f5893a", "#f7a8ae", "#f59a2c"
O = (0, 0, 0)


def thing(f):
    THINGS[f.__name__] = f
    return f


def snowball(i, k):
    return SNOW_LOW if i < 1 else SNOW


def eye(c, at, r, side=0.0, look="#2b2f3f", white=True):
    """A big friendly eye looking to -Y."""
    x, y, z = at
    if white:
        c.ball(at, (r, r * 0.55, r * 1.12), "#ffffff", 9, 6)
        c.ball((x - side * r * 0.12, y - r * 0.34, z), (r * 0.66, r * 0.4, r * 0.76), look, 8, 5)
        c.ball((x - side * r * 0.12 + r * 0.2, y - r * 0.68, z + r * 0.3), r * 0.2, "#ffffff", 5, 3)
    else:
        c.ball(at, (r, r * 0.6, r * 1.15), look, 8, 5)
        c.ball((x + r * 0.3, y - r * 0.5, z + r * 0.4), r * 0.3, "#ffffff", 5, 3)


def smile(c, y, z, wide, deep, color=COAL, r=0.03, bulge=0.0):
    c.tube([(wide * math.sin(a), y + bulge * (1 - math.cos(a)), z - deep * math.cos(a)) for a in (-1.2, -0.7, -0.25, 0.25, 0.7, 1.2)], r, color, 5)


def carrot(c, y, z, long=0.42, r=0.085):
    c.at((0, y, z), (math.pi / 2 - 0.12, 0, 0)).lathe([(r, 0), (r * 0.75, long * 0.45), (0, long)], CARROT, 7)
    c.at()


# --- rascals ---

@thing
def r_sack():
    """A snowman in a striped jumper running away with a sack of fish."""
    c = Mason()
    for s in (-1, 1):
        c.ball((s * 0.36, -0.12, 0.17), (0.3, 0.38, 0.2), snowball, 9, 5)
    c.ball((0, 0, 0.72), (0.82, 0.76, 0.66), snowball, 14, 8)
    stripes = ("#d8463e", "#f7ead2")
    c.at((0, 0, 1.38), size=(0.66, 0.6, 0.56)).lathe([(math.sin(math.pi * t), -math.cos(math.pi * t)) for t in (0.24, 0.34, 0.44, 0.54, 0.64, 0.74, 0.86)], [stripes[k % 2] for k in range(6)], 14, sharp=100, caps=False)
    c.at()
    c.lathe([(0.63, 0.95), (0.69, 1.0), (0.67, 1.1), (0.6, 1.12)], "#b83a33", 14, caps=False)
    c.lathe([(0.3, 1.78), (0.4, 1.82), (0.42, 1.92), (0.34, 1.98)], "#d8463e", 12, caps=False)
    c.ball((0, -0.02, 2.28), (0.47, 0.46, 0.43), SNOW, 13, 8)
    for s in (-1, 1):
        eye(c, (s * 0.17, -0.42, 2.36), 0.072, white=False)
        c.ball((s * 0.3, -0.36, 2.2), (0.075, 0.03, 0.05), PINK, 7, 4)
        c.tube([(s * 0.08, -0.42, 2.5), (s * 0.17, -0.41, 2.54), (s * 0.27, -0.36, 2.52)], 0.022, COAL, 4)
    for k in range(5):
        a = -0.9 + 0.45 * k
        c.ball((0.24 * math.sin(a), -0.44 + 0.03 * abs(a), 2.2 - 0.14 * math.cos(a)), 0.03, COAL, 5, 3)
    carrot(c, -0.42, 2.27)
    c.at((0, 0, 2.5), (0.06, 0, 0)).lathe([(0.47, 0), (0.5, 0.06), (0.47, 0.15), (0.44, 0.16)], "#f7ead2", 12, caps=False)
    c.lathe([(0.44, 0.12), (0.41, 0.24), (0.34, 0.36), (0.2, 0.46), (0, 0.5)], ["#d8463e", "#f7ead2", "#d8463e", "#d8463e"], 12)
    c.ball((0, 0, 0.55), 0.13, "#f7ead2", 8, 5)
    c.at()
    for z in (1.2, 1.5):
        c.ball((0, -0.6 if z > 1.3 else -0.58, z), 0.05, COAL, 6, 4)
    left, right = Mason(), Mason()
    left.tube([(-0.58, 0, 1.55), (-0.85, -0.16, 1.3), (-0.8, -0.35, 1.05)], [0.15, 0.14, 0.12], ["#d8463e", "#f7ead2"], 7)
    left.ball((-0.78, -0.42, 0.98), 0.15, "#8a5630", 8, 5)
    right.tube([(0.56, 0, 1.58), (0.82, 0.02, 1.66), (0.72, 0.1, 1.88)], [0.15, 0.14, 0.12], ["#d8463e", "#f7ead2"], 7)
    right.ball((0.68, 0.12, 1.96), 0.15, "#8a5630", 8, 5)
    bag = Mason()
    tan, dark = "#c7a473", "#a3814f"
    bag.at((0.32, 0.72, 0.9), (0.15, 0.12, 0)).lathe([(0.35, 0), (0.58, 0.14), (0.62, 0.45), (0.5, 0.78), (0.38, 0.92), (0.44, 1.02), (0.36, 1.0)], [dark, tan, tan, tan, dark, tan], 11, sharp=70)
    for k in range(6):  # tails and heads of fish look out
        a = TAU * k / 6
        x, y, lean = 0.2 * math.cos(a), 0.2 * math.sin(a), 0.5 * math.cos(a)
        bag.ball((x + lean * 0.3, y, 1.16), (0.11, 0.08, 0.26), "#7fa6c4" if k % 2 else "#9cc0d8", 7, 5, rot=(0, lean, 0))
        bag.face([(x + lean * 0.62 - 0.14, y, 1.48), (x + lean * 0.5, y, 1.32), (x + lean * 0.62 + 0.14, y, 1.46)], "#5c86a8", out=(0, -1, 0))
        bag.face([(x + lean * 0.62 - 0.14, y + 0.01, 1.48), (x + lean * 0.5, y + 0.01, 1.32), (x + lean * 0.62 + 0.14, y + 0.01, 1.46)], "#5c86a8", out=(0, 1, 0))
    bag.at()
    return [("Body", c, O), ("ArmL", left, (-0.58, 0, 1.55)), ("ArmR", right, (0.56, 0, 1.58)), ("Loot", bag, (0.55, 0.3, 1.9))]


@thing
def r_coon():
    """A raccoon with a mask and a cannon for snowballs."""
    c = Mason()
    FUR, LOW, DARK, LIGHT = "#8d8078", "#cdbfae", "#4d4341", "#f2ebe2"
    for s in (-1, 1):
        c.tube([(s * 0.24, 0.02, 0.6), (s * 0.3, 0, 0.3), (s * 0.3, -0.02, 0.1)], [0.2, 0.15, 0.13], FUR, 8)
        c.ball((s * 0.31, -0.14, 0.09), (0.17, 0.28, 0.11), DARK, 8, 4)
    c.ball((0, 0, 0.9), (0.47, 0.42, 0.56), FUR, 13, 8)
    c.ball((0, -0.14, 0.85), (0.34, 0.33, 0.44), LOW, 11, 7)
    c.ball((0, -0.02, 1.72), (0.56, 0.45, 0.46), FUR, 14, 8)
    c.ball((0, -0.3, 1.56), (0.3, 0.26, 0.2), LIGHT, 10, 6)
    for s in (-1, 1):
        c.ball((s * 0.43, -0.12, 1.62), (0.2, 0.26, 0.16), LIGHT, 8, 5)
        c.at((s * 0.36, 0.0, 2.02), (0, s * 0.42, 0)).lathe([(0.2, 0), (0.17, 0.16), (0.08, 0.32), (0, 0.38)], DARK, 9, deep=0.55)
        c.at((s * 0.35, -0.07, 2.04), (0, s * 0.42, 0)).lathe([(0.12, 0), (0.1, 0.13), (0, 0.27)], "#c9b6ab", 7, deep=0.5)
        c.at()
    # the mask
    MASK = "#27366b"
    c.at((0, -0.02, 1.74), size=(0.59, 0.49, 0.47)).lathe([(0.985, -0.17), (1.0, 0.0), (0.985, 0.17), (0.94, 0.33)], MASK, 16, sharp=100, caps=False)
    c.at()
    for s in (-1, 1):
        eye(c, (s * 0.2, -0.475, 1.77), 0.115, s, "#4a2f23")
        c.tube([(s * 0.07, 0.44, 1.7), (s * 0.2, 0.6, 1.62), (s * 0.3, 0.66, 1.45)], [0.05, 0.06, 0.02], MASK, 5)
    c.ball((0, -0.57, 1.63), (0.085, 0.06, 0.065), COAL, 7, 5)
    smile(c, -0.52, 1.56, 0.14, 0.07, "#7a3a35", 0.026, 0.03)
    # a little striped scarf
    c.lathe([(0.3, 1.28), (0.37, 1.33), (0.33, 1.42)], lambda i, k: "#d8463e" if k % 4 < 2 else "#f7ead2", 14, caps=False)
    tail = Mason()
    pts, rad = [(0, 0.3, 0.55), (0.05, 0.62, 0.5), (0.15, 0.9, 0.72), (0.2, 0.98, 1.05), (0.18, 0.9, 1.34), (0.14, 0.78, 1.52)], [0.1, 0.2, 0.25, 0.25, 0.2, 0.05]
    tail.tube(pts, rad, [DARK, "#a89a8f", DARK, "#a89a8f", DARK], 9, steps=3)
    gun = Mason()  # held across the body, the mouth to -Y
    TEAL, ORANGE = "#35a7a0", "#f08a2e"
    gun.at((0.16, -0.5, 1.02), (math.pi / 2, 0, 0))
    gun.lathe([(0.13, -0.35), (0.17, -0.3), (0.17, 0.12), (0.21, 0.16), (0.21, 0.5), (0.27, 0.56), (0.27, 0.74), (0.2, 0.76), (0.18, 0.5)], [TEAL, TEAL, GOLD, "#3f78d0", GOLD, GOLD, GOLD_DARK, COAL], 12)
    gun.at()
    for y in (-0.55, -0.35):
        gun.ball((0.16, y, 1.2), (0.06, 0.07, 0.05), "#a8e05a", 6, 4)
    gun.box((0.16, -0.32, 0.8), (0.1, 0.14, 0.26), ORANGE, 0.03)
    for s in (-1, 1):
        gun.tube([(s * 0.42, -0.05, 1.18), (s * 0.5, -0.35, 1.0), (0.16 + s * 0.16, -0.52 - s * 0.1, 0.92)], [0.14, 0.12, 0.1], [FUR, DARK], 7)
        gun.ball((0.16 + s * 0.14, -0.54 - s * 0.1, 0.92), 0.12, DARK, 7, 5)
    return [("Body", c, O), ("Tail", tail, (0, 0.3, 0.55)), ("Gun", gun, (0, 0, 1.15))]


@thing
def r_robot():
    """A little robot racing on one wheel."""
    c = Mason()
    WHITE, TEAL, DARK, CYAN = "#e9eeee", "#3fb0a6", "#22344a", "#5ff0ff"
    c.ball((0, 0, 1.36), (0.48, 0.42, 0.42), lambda i, k: TEAL if i < 4 else WHITE, 14, 8)
    c.lathe([(0.47, 1.25), (0.5, 1.28), (0.47, 1.32)], "#8fa0a8", 14, caps=False, deep=0.88)
    c.ball((0, -0.36, 1.42), (0.14, 0.1, 0.14), "#8fa0a8", 10, 5)
    c.ball((0, -0.43, 1.42), (0.09, 0.06, 0.09), CYAN, 9, 4, kind="glow")
    c.stick((0, 0, 1.7), (0, 0, 1.95), 0.12, "#5b6b78", 8)
    head = Mason()
    head.ball((0, 0, 2.3), (0.62, 0.5, 0.46), lambda i, k: TEAL if i > 6 else WHITE, 16, 9)
    head.ball((0, -0.17, 2.28), (0.5, 0.4, 0.33), DARK, 14, 8)
    for s in (-1, 1):
        head.ball((s * 0.18, -0.535, 2.31), (0.09, 0.035, 0.11), CYAN, 9, 5, kind="glow")
        head.at((s * 0.56, 0, 2.3), (0, s * math.pi / 2, 0)).lathe([(0.17, 0), (0.17, 0.1), (0.1, 0.14)], TEAL, 10)
        head.at()
        head.stick((s * 0.64, 0, 2.42), (s * 0.66, 0, 2.82), 0.025, "#8fa0a8", 5)
        head.ball((s * 0.66, 0, 2.85), 0.065, TEAL, 7, 5)
    head.tube([(0.1 * math.sin(a), -0.555, 2.2 - 0.05 * math.cos(a)) for a in (-1.1, -0.4, 0.4, 1.1)], 0.018, CYAN, 4, kind="glow")
    for s in (-1, 1):
        c.ball((s * 0.3, 0, 1.0), 0.1, "#8fa0a8", 7, 5)
        c.tube([(s * 0.3, 0, 1.0), (s * 0.25, 0, 0.7), (s * 0.2, 0, 0.42)], 0.06, WHITE, 7)
        c.ball((s * 0.2, 0, 0.42), 0.1, TEAL, 7, 5)
    wheel = Mason()
    wheel.at((0, 0, 0.42), (0, math.pi / 2, 0)).lathe([(0.2, -0.13), (0.36, -0.14), (0.42, -0.08), (0.42, 0.08), (0.36, 0.14), (0.2, 0.13)], lambda i, k: "#5b6672" if i in (0, 4) else COAL if k % 2 else "#3d4456", 18, sharp=30)
    for k in range(5):
        a = TAU * k / 5
        for s in (-1, 1):
            wheel.at((s * 0.13, 0, 0.42), (a, 0, 0)).box((0, 0, 0.12), (0.03, 0.05, 0.2), "#dfe6ee", 0.0)
    wheel.at()
    left, right = Mason(), Mason()
    for s, a, pts in ((-1, left, [(-0.5, 0, 1.5), (-0.78, -0.02, 1.3), (-0.8, -0.2, 1.02)]), (1, right, [(0.5, 0, 1.5), (0.8, -0.02, 1.4), (0.92, -0.05, 1.72)])):
        a.ball(pts[0], 0.14, TEAL, 8, 5)
        a.tube(pts, [0.06, 0.06, 0.06], "#8fa0a8", 6)
        a.ball(pts[1], 0.1, WHITE, 7, 5)
        a.ball(pts[2], 0.13, WHITE, 8, 5)
        for k in (-1, 0, 1):
            d = 1 if s > 0 else -1
            a.stick(pts[2], (pts[2][0] + k * 0.09, pts[2][1], pts[2][2] + d * 0.22), 0.035, TEAL, 5)
    return [("Body", c, O), ("Head", head, (0, 0, 1.95)), ("Wheel", wheel, (0, 0, 0.42)), ("ArmL", left, (-0.5, 0, 1.5)), ("ArmR", right, (0.5, 0, 1.5))]


@thing
def r_gull():
    """A gull pilot that has taken a sandwich. It flies: its middle is at 0."""
    c = Mason()
    WHITE, GREY, TIP, LEATHER = "#fbfbf7", "#aab4c0", "#4b5566", "#8a5a34"
    c.ball((0, 0.1, 0), (0.42, 0.72, 0.4), lambda i, k: "#e4e9ef" if i < 2 else WHITE, 13, 8, rot=(-0.15, 0, 0))
    c.tube([(0, -0.42, 0.1), (0, -0.62, 0.34), (0, -0.66, 0.62)], [0.3, 0.24, 0.24], WHITE, 11)
    c.ball((0, -0.7, 0.78), (0.33, 0.35, 0.33), WHITE, 12, 8)
    c.ball((0, -0.65, 0.83), (0.365, 0.375, 0.345), LEATHER, 13, 7, rot=(0.35, 0, 0), low=0.5)
    for s in (-1, 1):
        eye(c, (s * 0.16, -0.97, 0.82), 0.105, s)
        c.ball((s * 0.34, -0.62, 0.7), (0.08, 0.14, 0.17), LEATHER, 7, 5)
        c.at((s * 0.15, -0.93, 1.04), (math.pi / 2 - 0.5, 0, 0)).lathe([(0.15, -0.05), (0.16, 0.03), (0.12, 0.06), (0, 0.07)], ["#c9cfd6", "#c9cfd6", "#8fd0ea"], 11)
        c.at()
        c.stick((s * 0.12, 0.1, -0.33), (s * 0.13, 0.42, -0.45), 0.04, BEAK, 5)
        c.ball((s * 0.13, 0.5, -0.47), (0.1, 0.14, 0.03), BEAK, 6, 3)
    c.at((0, -0.98, 0.72), (math.pi / 2 + 0.06, 0, 0)).lathe([(0.13, 0), (0.1, 0.2), (0.07, 0.36), (0.02, 0.44)], "#f6b733", 8, deep=0.8)
    c.at((0, -0.98, 0.62), (math.pi / 2 + 0.35, 0, 0)).lathe([(0.1, 0), (0.07, 0.2), (0, 0.3)], "#e2952a", 7, deep=0.5)
    c.at()
    for k in (-1, 0, 1):
        c.face([(k * 0.12 - 0.08, 0.7, 0.02), (k * 0.12 + 0.08, 0.7, 0.02), (k * 0.2 + 0.08, 1.2, 0.02), (k * 0.2 - 0.08, 1.2, 0.02)], [GREY, GREY, TIP, TIP], out=(0, 0, 1))
        c.face([(k * 0.12 - 0.08, 0.7, 0.0), (k * 0.12 + 0.08, 0.7, 0.0), (k * 0.2 + 0.08, 1.2, 0.0), (k * 0.2 - 0.08, 1.2, 0.0)], [GREY, GREY, TIP, TIP], out=(0, 0, -1))
    wings = []
    for s in (-1, 1):
        w = Mason()
        rows = [(0.3, -0.35, 0.35), (0.8, -0.46, 0.3), (1.35, -0.4, 0.28), (1.85, -0.12, 0.3), (2.15, 0.2, 0.34)]
        for a, b in zip(rows, rows[1:]):
            for up in (1, -1):
                z = 0.12 + up * 0.03
                w.face([(s * a[0], a[1], z), (s * b[0], b[1], z), (s * b[0], b[2], z - up * 0.02), (s * a[0], a[2], z - up * 0.02)],
                       [GREY if b[0] < 1.6 else TIP if b[0] > 2 else GREY, TIP if b[0] > 1.6 else GREY, TIP if b[0] > 1.6 else WHITE, WHITE] if up > 0 else "#f1f4f7", out=(0, 0, up))
        wings.append(w)
    bread = Mason()
    outline = [(-0.3, -0.2), (0.3, -0.2), (0.3, 0.12), (0.26, 0.24), (0.1, 0.26), (0, 0.2), (-0.1, 0.26), (-0.26, 0.24), (-0.3, 0.12)]
    for y, color in ((-0.15, "#f2dcae"), (0.09, "#f2dcae")):
        bread.at((0, -0.72, -0.28), (0.25, 0, 0)).block(outline, y, y + 0.07, color, "#c98b45", bevel=0.02)
    bread.block([(x * 1.1, z * 1.1) for x, z in outline], -0.06, -0.02, "#6fbf45", bevel=0.0)
    bread.block([(x * 1.04, z * 1.04) for x, z in outline], -0.02, 0.05, "#ffcc4a", bevel=0.0)
    for s in (-1, 1):
        bread.at((0, 0, 0)).ball((s * 0.3, -0.72, -0.3), (0.07, 0.18, 0.08), BEAK, 6, 4)
    bread.at()
    return [("Body", c, O), ("FlapL", wings[0], (-0.3, 0, 0.1)), ("FlapR", wings[1], (0.3, 0, 0.1)), ("Loot", bread, (0, -0.72, -0.1))]


@thing
def r_bucket():
    """A big snowman with a bucket for a helmet and a door for a shield."""
    c = Mason()
    for s in (-1, 1):
        c.ball((s * 0.42, -0.14, 0.18), (0.36, 0.44, 0.22), snowball, 9, 5)
    c.ball((0, 0, 0.86), (0.98, 0.9, 0.78), snowball, 15, 9)
    c.ball((0, 0, 1.78), (0.72, 0.66, 0.6), SNOW, 14, 8)
    c.ball((0, -0.03, 2.58), (0.5, 0.48, 0.46), SNOW, 13, 8)
    for s in (-1, 1):
        eye(c, (s * 0.19, -0.45, 2.66), 0.08, white=False)
        c.ball((s * 0.33, -0.38, 2.5), (0.08, 0.03, 0.055), PINK, 7, 4)
        c.tube([(s * 0.1, -0.47, 2.81), (s * 0.2, -0.44, 2.85), (s * 0.3, -0.38, 2.82)], 0.026, COAL, 4)
    c.ball((0, -0.43, 2.37), (0.17, 0.08, 0.09), "#8c2f35", 9, 5)
    c.ball((0, -0.46, 2.33), (0.1, 0.06, 0.05), "#f0808a", 7, 4)
    carrot(c, -0.46, 2.58, 0.4, 0.09)
    for y, z in ((-0.64, 2.0), (-0.66, 1.72), (-0.88, 1.1)):
        c.ball((0, y, z), 0.065, COAL, 6, 4)
    hat = Mason()
    hat.at((0, 0, 2.82), (-0.08, 0.1, 0)).lathe([(0.5, 0), (0.53, 0.04), (0.5, 0.09), (0.47, 0.22), (0.44, 0.36), (0.41, 0.5), (0.38, 0.64), (0.35, 0.72), (0, 0.72)], ["#aeb9c4", "#aeb9c4", "#d8463e", "#f7ead2", "#d8463e", "#f7ead2", "#d8463e", "#b83a33"], 14)
    hat.tube([(0.5 * math.cos(a), -0.1, 0.06 - 0.32 * math.sin(a)) for a in [math.pi * k / 8 for k in range(5)]], 0.025, "#8290a3", 5)
    hat.at()
    left = Mason()
    left.tube([(-0.62, 0, 1.98), (-0.98, -0.04, 1.66), (-1.02, -0.2, 1.28)], [0.25, 0.24, 0.2], SNOW, 9)
    left.ball((-1.02, -0.26, 1.18), 0.23, SNOW, 9, 6)
    door = Mason()
    shape = [(-0.52, -0.95)] + [(0.52, -0.95)] + [(0.52 * math.cos(a), 0.55 + 0.5 * math.sin(a)) for a in [math.pi * k / 8 for k in range(9)]]
    door.at((0.72, -0.78, 1.28), (0.0, 0.06, 0.25))
    door.block(shape, -0.05, 0.09, "#a8703a", WOOD_DARK, bevel=0.03)
    door.block(shrink(shape, 0.1), -0.09, -0.04, "#c48b4e", WOOD_DARK, back=False, bevel=0.02)
    for x in (-0.24, 0.0, 0.24):
        door.box((x, -0.095, -0.05), (0.03, 0.02, 1.5), "#8a5630", 0.0)
    door.ball((0.33, -0.14, 0.0), 0.075, GOLD, 8, 5)
    for z in (0.45, -0.55):
        door.box((-0.38, -0.1, z), (0.24, 0.03, 0.12), "#8290a3", 0.01)
    door.at()
    door.tube([(0.62, 0, 1.95), (0.98, -0.3, 1.66), (0.84, -0.62, 1.35)], [0.25, 0.24, 0.2], SNOW, 9)
    return [("Body", c, O), ("Hat", hat, (0, 0, 2.8)), ("ArmL", left, (-0.62, 0, 1.98)), ("Loot", door, (0.62, 0, 1.95))]


# --- who needs help ---

@thing
def f_kitten():
    """An orange kitten, sitting; 1.1 m."""
    c = Mason()
    FUR, DARK, LIGHT = "#f4a04a", "#d97a2b", "#fff2de"
    c.ball((0, 0.05, 0.36), (0.32, 0.36, 0.36), FUR, 12, 7)
    c.ball((0, -0.1, 0.34), (0.2, 0.26, 0.26), LIGHT, 9, 6)
    for s in (-1, 1):
        c.ball((s * 0.2, -0.22, 0.09), (0.11, 0.18, 0.09), LIGHT, 7, 4)
        c.tube([(s * 0.14, -0.2, 0.45), (s * 0.13, -0.32, 0.2), (s * 0.13, -0.36, 0.08)], [0.1, 0.085, 0.09], [FUR, LIGHT], 7)
    c.ball((0, -0.06, 0.88), (0.42, 0.36, 0.34), FUR, 13, 8)
    c.ball((0, -0.33, 0.78), (0.18, 0.12, 0.12), LIGHT, 9, 5)
    for s in (-1, 1):
        c.at((s * 0.27, -0.02, 1.1), (0, s * 0.3, 0)).lathe([(0.15, 0), (0.1, 0.15), (0, 0.3)], FUR, 7, deep=0.5)
        c.at((s * 0.27, -0.07, 1.11), (0, s * 0.3, 0)).lathe([(0.09, 0), (0, 0.2)], PINK, 5, deep=0.4)
        c.at()
        eye(c, (s * 0.17, -0.36, 0.92), 0.1, s, "#4a2f23")
        for k in (-1, 0):
            c.stick((s * 0.2, -0.38, 0.78 + k * 0.04), (s * 0.48, -0.36, 0.8 + k * 0.1), 0.008, "#ffffff", 3)
        for z in (0.3, 0.45):
            c.tube([(s * 0.3, 0.0, z), (s * 0.26, -0.12, z + 0.01), (s * 0.31, 0.14, z)], 0.03, DARK, 4)
    c.ball((0, -0.46, 0.82), (0.045, 0.03, 0.035), "#e8736f", 6, 4)
    smile(c, -0.43, 0.77, 0.07, 0.05, "#7a3a35", 0.014)
    for x in (-0.1, 0, 0.1):
        c.tube([(x, -0.3, 1.13 - abs(x) * 0.3), (x * 0.9, -0.16, 1.21 - abs(x) * 0.3), (x * 0.8, 0.0, 1.225 - abs(x) * 0.3)], 0.022, DARK, 4)
    tail = Mason()
    tail.tube([(0, 0.34, 0.16), (0.12, 0.58, 0.18), (0.2, 0.68, 0.42), (0.14, 0.66, 0.68), (0.18, 0.64, 0.82)], [0.08, 0.085, 0.08, 0.075, 0.03], [FUR, DARK, FUR, LIGHT], 7, steps=2)
    return [("Body", c, O), ("Tail", tail, (0, 0.34, 0.16))]


def chick_body(c, FUR="#7c8798", LOW="#e9edf1", DARK="#3b4354"):
    for s in (-1, 1):
        c.ball((s * 0.18, -0.12, 0.05), (0.14, 0.2, 0.06), BEAK, 7, 4)
    c.ball((0, 0, 0.48), (0.44, 0.4, 0.45), FUR, 13, 8)
    c.ball((0, -0.1, 0.45), (0.34, 0.33, 0.37), LOW, 11, 7)
    c.ball((0, -0.01, 1.08), (0.4, 0.37, 0.36), DARK, 13, 8)
    for s in (-1, 1):
        c.ball((s * 0.14, -0.15, 1.08), (0.19, 0.24, 0.24), "#ffffff", 10, 6)
        eye(c, (s * 0.15, -0.365, 1.12), 0.065, white=False)
        c.ball((s * 0.25, -0.31, 1.0), (0.05, 0.03, 0.035), PINK, 6, 4)
    c.at((0, -0.34, 1.03), (math.pi / 2 - 0.1, 0, 0)).lathe([(0.085, 0), (0.05, 0.1), (0, 0.16)], BEAK, 7, deep=0.7)
    c.at()
    for x in (-0.05, 0.02, 0.08):
        c.tube([(x, 0, 1.4), (x * 1.5, 0.04, 1.5), (x * 2, 0.1, 1.55)], [0.04, 0.03, 0.01], DARK, 4)


@thing
def f_chick():
    """A chick with a yellow scarf that waits for its balloon or its kitten; 1.5 m."""
    c = Mason()
    chick_body(c)
    c.lathe([(0.33, 0.74), (0.41, 0.8), (0.4, 0.88), (0.31, 0.92)], ["#e0a92c", "#ffd04a", "#ffd04a"], 12, caps=False)
    c.at((0.14, -0.4, 0.6), (-0.1, 0, 0)).box((0, 0, 0), (0.17, 0.06, 0.34), "#ffd04a", 0.02)
    c.at()
    arms = []
    for s in (-1, 1):
        a = Mason()
        a.ball((s * 0.47, 0, 0.5), (0.09, 0.17, 0.3), "#6c778a", 8, 6, rot=(0, -s * 0.3, 0))
        arms.append(a)
    return [("Body", c, O), ("ArmL", arms[0], (-0.38, 0, 0.72)), ("ArmR", arms[1], (0.38, 0, 0.72))]


@thing
def f_balloon():
    """A red balloon on a string; the knot is at 0."""
    c = Mason()
    c.at().lathe([(0.02, 0.02), (0.2, 0.16), (0.48, 0.5), (0.58, 0.86), (0.5, 1.2), (0.28, 1.42), (0, 1.5)], "#ee4a42", 14, sharp=100)
    c.lathe([(0.1, -0.06), (0.03, 0.03)], "#c9342f", 7)
    c.ball((-0.26, -0.4, 1.14), (0.09, 0.05, 0.16), "#ffe3df", 7, 5, rot=(0.3, 0.3, 0))
    c.tube([(0, 0, -0.04), (0.06, 0, -0.5), (-0.05, 0, -0.95), (0.03, 0, -1.4)], 0.014, "#f4f4f4", 4, steps=2)
    return c


@thing
def f_granny():
    """Granny penguin with a basket; 1.9 m."""
    c = Mason()
    BLACK, WHITE, LILAC, LILAC_D = "#333b4d", "#fdfaf4", "#b07fd6", "#8f5fba"
    for s in (-1, 1):
        c.ball((s * 0.24, -0.16, 0.06), (0.19, 0.27, 0.07), BEAK, 8, 4)
    c.ball((0, 0, 0.66), (0.6, 0.54, 0.64), BLACK, 14, 9)
    c.ball((0, -0.11, 0.62), (0.47, 0.46, 0.55), WHITE, 12, 8)
    c.ball((0, -0.02, 1.48), (0.46, 0.43, 0.42), BLACK, 13, 8)
    for s in (-1, 1):
        c.ball((s * 0.13, -0.16, 1.44), (0.25, 0.29, 0.31), WHITE, 12, 7)
        eye(c, (s * 0.16, -0.425, 1.52), 0.065, white=False)
        ring = [(s * 0.17 + 0.13 * math.cos(a), -0.47, 1.52 + 0.13 * math.sin(a)) for a in [TAU * k / 12 for k in range(12)]]
        c.tube(ring, 0.014, GOLD, 4, closed=True)
        c.ball((s * 0.29, -0.35, 1.38), (0.06, 0.03, 0.04), PINK, 6, 4)
    c.stick((-0.04, -0.47, 1.53), (0.04, -0.47, 1.53), 0.014, GOLD, 4)
    c.at((0, -0.42, 1.43), (math.pi / 2 - 0.1, 0, 0)).lathe([(0.1, 0), (0.06, 0.12), (0, 0.19)], BEAK, 7, deep=0.7)
    c.at()
    # headscarf with flowers, shawl
    c.ball((0, 0.05, 1.52), (0.53, 0.5, 0.49), lambda i, k: "#f2b6c0" if (i * 3 + k * 5) % 7 == 0 else "#b9d8a6" if (i + k * 2) % 9 == 0 else "#fbeedd", 18, 10, rot=(-1.02, 0, 0), low=0.30)
    c.ball((0, -0.3, 1.13), (0.09, 0.07, 0.07), "#fbeedd", 7, 5)
    for s in (-1, 1):
        c.ball((s * 0.13, -0.34, 1.03), (0.07, 0.03, 0.13), "#fbeedd", 6, 4, rot=(0, s * 0.5, 0))
    rows = [(0.34, 1.16, 0), (0.56, 0.98, 1), (0.66, 0.72, 0)]
    for (r0, z0, _), (r1, z1, _) in zip(rows, rows[1:]):
        for k in range(18):
            a, b = [-math.pi / 2 + 0.45 + (TAU - 0.9) * j / 18 for j in (k, k + 1)]
            dip = lambda t, r: 0.09 * math.sin(t * 9) ** 2 if r > 0.6 else 0.0
            c.face([(r0 * math.cos(a), r0 * math.sin(a) * 0.92, z0), (r0 * math.cos(b), r0 * math.sin(b) * 0.92, z0), (r1 * math.cos(b), r1 * math.sin(b) * 0.92, z1 - dip(b, r1)), (r1 * math.cos(a), r1 * math.sin(a) * 0.92, z1 - dip(a, r1))],
                   LILAC if k % 2 else LILAC_D, out=(math.cos((a + b) / 2), math.sin((a + b) / 2), 0.5))
    left, right = Mason(), Mason()
    left.ball((-0.62, -0.02, 0.62), (0.1, 0.2, 0.36), BLACK, 8, 6, rot=(0, 0.25, 0))
    right.ball((0.6, -0.14, 0.7), (0.11, 0.24, 0.3), BLACK, 8, 6, rot=(-0.5, -0.35, 0))
    right.at((0.68, -0.4, 0.2)).lathe([(0.2, 0), (0.28, 0.16), (0.3, 0.3), (0.26, 0.3)], lambda i, k: "#d9a65c" if (i + k) % 2 else "#b9833f", 12)
    right.at()
    right.tube([(0.68 + 0.28 * math.cos(a), -0.4, 0.48 + 0.3 * math.sin(a)) for a in [math.pi * k / 6 for k in range(7)]], 0.03, "#a06f35", 5)
    for x, y, color in ((0.58, -0.45, "#5fae4a"), (0.76, -0.47, "#e5483f"), (0.68, -0.32, "#7cc75c")):
        right.ball((x, y, 0.52), 0.1, color, 7, 5)
    right.tube([(0.78, -0.36, 0.45), (0.9, -0.3, 0.82)], [0.06, 0.05], "#e0a050", 6)
    return [("Body", c, O), ("ArmL", left, (-0.5, 0, 0.95)), ("ArmR", right, (0.5, 0, 0.95))]


@thing
def f_flame():
    """A cheerful flame; 2 m."""
    c = Mason()
    for r, high, color, low, y in ((0.62, 2.0, "#ff6a1f", "#ff3d1a", 0.0), (0.45, 1.35, "#ffb02e", "#ff8a1f", -0.22), (0.26, 0.8, "#fff2a0", "#ffd84a", -0.44)):
        prof = [(r * 0.62, 0), (r * 0.95, high * 0.14), (r, high * 0.28), (r * 0.72, high * 0.5), (r * 0.36, high * 0.72), (0, high)]
        c.at((0, y, 0.02)).lathe(prof, [low, low, color, color, color], 16, sharp=100, deep=0.75, kind="glow")
    for s, h in ((-1, 1.05), (1, 0.85)):
        c.at((s * 0.45, 0.05, 0.1), (0, s * 0.3, 0)).lathe([(0.16, 0), (0.24, h * 0.3), (0.1, h * 0.7), (0, h)], "#ff6a1f", 11, sharp=100, deep=0.7, kind="glow")
    c.at()
    return c


# --- insects ---

@thing
def f_bee():
    """A bee of the swarm, 0.9 m long; its middle is at 0."""
    c = Mason()
    c.at((0, 0.1, 0), (-math.pi / 2, 0, 0)).lathe([(0.1, -0.3), (0.26, -0.16), (0.29, 0.02), (0.26, 0.18), (0.16, 0.32), (0, 0.44)], ["#ffcf33", "#ffcf33", "#3a3340", "#ffcf33", "#3a3340"], 10, sharp=100)
    c.at().ball((0, -0.3, 0.05), (0.22, 0.2, 0.21), "#ffcf33", 10, 6)
    for s in (-1, 1):
        eye(c, (s * 0.1, -0.46, 0.1), 0.065, white=False)
        c.tube([(s * 0.07, -0.4, 0.2), (s * 0.11, -0.48, 0.36), (s * 0.15, -0.56, 0.4)], 0.018, COAL, 4)
        c.ball((s * 0.15, -0.57, 0.41), 0.04, COAL, 5, 3)
    smile(c, -0.49, 0.01, 0.06, 0.04, COAL, 0.014)
    wings = []
    for s in (-1, 1):
        w = Mason()
        w.ball((s * 0.3, 0.1, 0.34), (0.26, 0.15, 0.02), "#dff4ff", 9, 4, rot=(0, -s * 0.5, 0))
        wings.append(w)
    return [("Body", c, O), ("FanL", wings[0], (-0.08, 0.05, 0.2)), ("FanR", wings[1], (0.08, 0.05, 0.2))]


@thing
def f_beetle():
    """The giant rhinoceros beetle one rides; 3.4 m long, the saddle at 1.62 m. The shell opens, wings come out, six legs run."""
    TEAL, DEEP, LIGHT, BRONZE, BELLY = "#2c7377", "#1c474f", "#4fa79b", "#6d6b3c", "#b98a4a"
    c = Mason()
    c.ball((0, 0.55, 0.86), (0.84, 1.08, 0.5), lambda i, k: BELLY if i % 2 else "#a3763a", 16, 8)
    c.ball((0, -0.55, 0.98), (0.86, 0.66, 0.68), lambda i, k: DEEP if i < 3 else TEAL if i < 6 else LIGHT, 16, 9)
    c.tube([(0.84 * math.cos(a), -0.12 + 0.2 * abs(math.cos(a)), 1.0 + 0.66 * math.sin(a)) for a in [math.pi * k / 12 for k in range(13)]], 0.07, DEEP, 6)
    c.ball((0, -1.28, 0.86), (0.6, 0.54, 0.5), lambda i, k: DEEP if i < 2 else BRONZE if i < 5 else TEAL, 14, 8)
    for s in (-1, 1):
        eye(c, (s * 0.34, -1.68, 1.0), 0.17, s, "#3a2a20")
        c.ball((s * 0.47, -1.58, 0.76), (0.09, 0.05, 0.06), "#e59a7a", 6, 4)
        c.tube([(s * 0.42, -1.5, 1.2), (s * 0.66, -1.7, 1.36), (s * 0.82, -1.9, 1.34)], [0.05, 0.04, 0.03], DEEP, 5)
        c.ball((s * 0.85, -1.93, 1.34), 0.08, DEEP, 6, 4)
    smile(c, -1.8, 0.78, 0.26, 0.13, "#5a1f22", 0.035, 0.12)
    c.tube([(0, -1.62, 1.12), (0, -2.02, 1.28), (0, -2.3, 1.62), (0, -2.36, 2.02), (0, -2.24, 2.34)], [0.24, 0.19, 0.14, 0.09, 0.02], [DEEP, TEAL, TEAL, LIGHT], 9, steps=2)
    c.tube([(0, -0.95, 1.5), (0, -1.1, 1.82), (0, -1.28, 2.0), (0, -1.5, 2.04)], [0.2, 0.14, 0.09, 0.02], [DEEP, TEAL, LIGHT], 8, steps=2)
    # the saddle: a seat with a pommel and a strap
    LEATHER, EDGE = "#a8683a", "#7a4526"
    c.ball((0, -0.28, 1.6), (0.36, 0.46, 0.12), LEATHER, 12, 6)
    c.tube([(0.34 * math.sin(a), 0.16 + 0.0 * a, 1.64 + 0.16 * math.cos(a)) for a in (-1.2, -0.6, 0, 0.6, 1.2)], 0.07, EDGE, 6)
    c.tube([(0, -0.66, 1.62), (0, -0.72, 1.8)], [0.06, 0.05], EDGE, 6)
    c.ball((0, -0.73, 1.84), 0.09, LEATHER, 7, 5)
    for s in (-1, 1):
        c.ball((s * 0.5, -0.28, 1.44), (0.22, 0.26, 0.04), LEATHER, 9, 4, rot=(0, s * 0.7, 0))
        c.tube([(s * 0.7, -0.28, 1.3), (s * 0.86, -0.28, 0.98)], 0.035, EDGE, 5)
        c.tube([(s * 0.88 + 0.0 * k, -0.28 + 0.1 * math.sin(TAU * k / 6), 0.86 + 0.11 * math.cos(TAU * k / 6)) for k in range(6)], 0.022, "#c5ccd4", 4, closed=True)
    parts = [("Body", c, O)]
    for s, name in ((-1, "ShellL"), (1, "ShellR")):
        h = Mason()
        half = (-math.pi / 2, math.pi / 2) if s > 0 else (math.pi / 2, 1.5 * math.pi)
        ts = [0.36, 0.46, 0.56, 0.67, 0.78, 0.89, 1.0]
        colors = [DEEP, TEAL, TEAL, mix(TEAL, LIGHT, 0.5), LIGHT, LIGHT]
        h.at((s * 0.01, 0.62, 0.9), size=(0.96, 1.2, 0.84)).lathe([(max(0.0, math.sin(math.pi * t)) if t < 1 else 0.0, -math.cos(math.pi * t)) for t in ts], colors, 9, half[0], half[1], sharp=100, caps=False)
        h.at((s * 0.01, 0.62, 0.9), size=(0.92, 1.15, 0.79)).lathe([(max(0.0, math.sin(math.pi * t)) if t < 1 else 0.0, -math.cos(math.pi * t)) for t in ts[::-1]], "#16363d", 9, half[0], half[1], sharp=100, caps=False)
        h.at()
        for k in range(3):  # two ribs along
            a = [(0.3, 0.62, 0.9)]
        for x in (0.3, 0.6):
            h.tube([(s * (0.01 + 0.97 * x * math.sin(t)), 0.62 - 1.2 * math.cos(t) * math.sqrt(1 - 0.0), 0.9 + 0.85 * math.sqrt(max(0.02, 1 - (x * math.sin(t)) ** 2 - math.cos(t) ** 2))) for t in [0.55 + 2.0 * k / 7 for k in range(8)]], 0.022, DEEP, 4)
        parts.append((name, h, (s * 0.25, -0.35, 1.45)))
    for s, name in ((-1, "FanL"), (1, "FanR")):
        w = Mason()
        rows = [(0.0, -0.05, 0.12), (0.5, -0.32, 0.4), (1.1, -0.42, 0.62), (1.8, -0.36, 0.6), (2.4, -0.12, 0.42), (2.62, 0.14, 0.2)]
        for a, b in zip(rows, rows[1:]):
            for up in (1, -1):
                w.face([(s * (0.2 + a[0]), 0.15 + a[1], 1.34 + up * 0.006), (s * (0.2 + b[0]), 0.15 + b[1], 1.34 + up * 0.006), (s * (0.2 + b[0]), 0.15 + b[2], 1.34 + up * 0.006), (s * (0.2 + a[0]), 0.15 + a[2], 1.34 + up * 0.006)],
                       ["#ffffff", "#d9f6ff", "#f6dcff", "#d6ffe9"], out=(0, 0, up))
        parts.append((name, w, (s * 0.2, 0.15, 1.34)))
    n = 0
    for y, out, back in ((-0.75, 1.5, -0.55), (0.05, 1.68, 0.0), (0.85, 1.55, 0.6)):
        for s in (-1, 1):
            g = Mason()
            hip, knee, foot = (s * 0.66, y, 0.66), (s * 1.2, y + back * 0.5, 0.98), (s * out, y + back, 0.06)
            g.tube([hip, knee], [0.14, 0.12], TEAL, 7)
            g.ball(knee, 0.15, DEEP, 7, 5)
            g.tube([knee, foot], [0.11, 0.06], DEEP, 7)
            for k in (-1, 0, 1):
                g.stick(foot, (foot[0] + s * 0.16, foot[1] + k * 0.13, 0.02), 0.045, DEEP, 4, 0.02)
            parts.append(("Leg%d" % n, g, hip))
            n += 1
    return parts


# --- worn round the body ---

@thing
def x_wings():
    """Four shining wings on the back of the lord of insects; the middle between them is at 0."""
    parts = []
    for s, name in ((-1, "FanL"), (1, "FanR")):
        w = Mason()
        for long, wide, turn, low in ((0.62, 0.19, 0.5, 0.0), (0.44, 0.14, -0.35, -0.08)):
            rim = [(0.02 + long * (0.5 - 0.5 * math.cos(a)), wide * math.sin(a) * (0.55 + 0.45 * (0.5 - 0.5 * math.cos(a)))) for a in [TAU * k / 14 for k in range(14)]]
            pts = [(s * (x * math.cos(turn) - z * math.sin(turn)), 0.03 + 0.16 * x, low + x * math.sin(turn) + z * math.cos(turn)) for x, z in rim]
            mid = tuple(sum(p[i] for p in pts) / 14 for i in range(3))
            for k in range(14):
                for up in (1, -1):
                    w.face([pts[k], pts[(k + 1) % 14], (mid[0], mid[1] + up * 0.008, mid[2])], [("#ffd9f2", "#d5f5ff", "#dcffe6", "#fff3c9")[k % 4], ("#ffd9f2", "#d5f5ff", "#dcffe6", "#fff3c9")[(k + 1) % 4], "#f4fbff"], out=(0, up, 0))
        parts.append((name, w, (s * 0.02, 0.0, 0.0)))
    return parts


@thing
def x_ladybird():
    """Sits on the shoulder; 0.2 m."""
    c = Mason()
    c.ball((0, 0.02, 0.07), (0.085, 0.1, 0.08), lambda i, k: COAL if i < 2 else "#e2352f", 11, 7)
    for x, y, z in ((0.045, 0.0, 0.135), (-0.045, 0.0, 0.135), (0.055, 0.06, 0.11), (-0.055, 0.06, 0.11), (0.06, -0.04, 0.11), (-0.06, -0.04, 0.11)):
        c.ball((x, y, z), 0.016, COAL, 5, 3)
    c.tube([(0, -0.08, 0.1), (0, 0.02, 0.152), (0, 0.11, 0.1)], 0.006, COAL, 4)
    c.ball((0, -0.09, 0.08), (0.055, 0.045, 0.05), COAL, 8, 5)
    for s in (-1, 1):
        eye(c, (s * 0.028, -0.125, 0.095), 0.02, white=True)
        c.tube([(s * 0.02, -0.1, 0.12), (s * 0.04, -0.13, 0.17)], 0.006, COAL, 4)
    return c


@thing
def x_collar():
    """Foam round the neck of the captain of the waves: radius 1 at the neck (made wide by the game)."""
    c = Mason()
    n = 30

    def at(a, r, z):
        drop = 0.5 + 0.5 * math.sin(a * 6)
        return ((r + (0.14 * drop if r > 1.2 else 0)) * math.cos(a), (r + (0.14 * drop if r > 1.2 else 0)) * math.sin(a), z - (0.16 * drop if r > 1.2 else 0))
    rows = [(0.94, 0.06, "#ffffff"), (1.12, 0.12, "#ffffff"), (1.38, -0.06, "#dff9fb"), (1.48, -0.24, "#8fe0e4")]
    for p, q in zip(rows, rows[1:]):
        for k in range(n):
            a, b = TAU * k / n, TAU * (k + 1) / n
            m = (a + b) / 2
            c.face([at(a, p[0], p[1]), at(b, p[0], p[1]), at(b, q[0], q[1]), at(a, q[0], q[1])], [p[2], p[2], q[2], q[2]], out=(math.cos(m), math.sin(m), 0.7))
    for k in range(6):  # drops of foam
        a = TAU * (k + 0.25) / 6
        c.ball((1.5 * math.cos(a), 1.5 * math.sin(a), -0.28), 0.1, "#f6feff", 7, 5)
    return c


if __name__ == "__main__":
    build(THINGS, "folk")
