"""Small things for the player's own town (docs/references/site_decor.jpg): assets/models/site/d_{tree,lamp,fence,bench,flowers,snowman,flag,gate,fountain,letters,bridge}.glb
(the snowy pine is pine.glb of site_around.py). Everything stands on the ground, its middle in the origin, its front to -Y. Sizes in the game: SiteToys.KINDS.
Usage: tools/blender/build.sh "site_decor.py [id ...]" """
import math
import os
import sys

from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_clay import TAU, Clay, build, disc, made, mix, smooth  # noqa: E402
from site_fun import BLUE, BLUE_DARK, BLUE_LIGHT, GOLD, GOLD_DARK, GOLD_LIGHT, RED, RED_DARK, RED_LIGHT, WOOD, WOOD_DARK, WOOD_LIGHT, day  # noqa: E402

IRON, IRON_LIGHT, IRON_DARK = "#4a6474", "#7391a1", "#334854"
STONE, STONE_LIGHT, STONE_DARK = "#b9b3a8", "#d9d4ca", "#8d877d"
PAINT, PAINT_DARK = "#fbf7ec", "#d9d0bd"
SNOW, SNOW_SHADE = "#fbfdff", "#c9dcf0"
TEAL, TEAL_LIGHT, TEAL_DARK = "#3fb1a0", "#74d3c4", "#2b8477"
PINK = "#f080a8"


def d_tree():
    """4.6 m high, a cloud of leaves 3.6 m wide."""
    c = Clay(day)
    c.lathe([(0.62, 0.0), (0.40, 0.22), (0.30, 0.8), (0.32, 1.7), (0.2, 2.2)], ["#7b4a2c", "#94603a", "#94603a", "#94603a"], 9, caps=False)
    for a in (0.4, 2.3, 4.4):
        c.stick((0, 0, 1.25), (0.85 * math.cos(a), 0.85 * math.sin(a), 2.15), 0.14, "#94603a", 6)
        c.ball((0.42 * math.cos(a + 0.5), 0.42 * math.sin(a + 0.5), 0.04), (0.28, 0.28, 0.12), "#7b4a2c", 6, 3)
    leaf = Clay(lambda p, n, col: mix(mix("#4f9c34", "#2f7a35", smooth(2.9, 1.6, p.z)), "#a5dd55", 0.85 * smooth(0.1, 1.0, n.z * 0.75 - n.y * 0.45) * smooth(1.7, 4.0, p.z)))
    leaf.ball((0, 0, 3.0), (1.35, 1.30, 1.15), "#5aa83a", 14, 9)
    for k in range(7):
        a = TAU * k / 7
        leaf.ball((1.05 * math.cos(a), 1.0 * math.sin(a), 2.55 + 0.12 * (k % 2)), (0.82, 0.80, 0.72), "#5aa83a", 10, 6)
    for k in range(5):
        a = TAU * k / 5 + 0.4
        leaf.ball((0.72 * math.cos(a), 0.70 * math.sin(a), 3.60), (0.78, 0.76, 0.68), "#5aa83a", 10, 6)
    leaf.ball((0.05, 0, 4.0), (0.72, 0.70, 0.60), "#5aa83a", 10, 6)
    made("Tree", [c.part(), leaf.part()])


def d_lamp():
    """4 m high, the lamp hangs to -Y; its glass is a node of its own (Glow)."""
    c = Clay(day)
    c.lathe([(0.34, 0.0), (0.34, 0.12), (0.25, 0.18), (0.21, 0.75), (0.17, 0.82), (0.17, 0.90), (0.10, 0.94), (0.085, 2.6), (0.14, 2.64), (0.14, 2.74), (0.08, 2.78)],
            [IRON_DARK, IRON_LIGHT, IRON, IRON_LIGHT, IRON, IRON_LIGHT, IRON, IRON, IRON_LIGHT, IRON], 10, caps=False, sharp=40, kind="shine")
    c.tube([(0, 0, 2.7), (0, 0, 3.5), (0, -0.16, 3.86), (0, -0.52, 4.0), (0, -0.88, 3.86), (0, -1.0, 3.55), (0, -1.0, 3.42)], 0.085, IRON, 8, steps=2)
    c.at((0, -1.0, 0))
    c.lathe([(0.40, 3.16), (0.36, 3.24), (0.18, 3.34), (0.13, 3.48), (0.0, 3.50)], [IRON_LIGHT, IRON, IRON, IRON_LIGHT], 12, caps=False, kind="shine")
    c.lathe([(0.0, 3.17), (0.40, 3.16)], IRON_DARK, 12, caps=False)
    body = made("Lamp", [c.part()])
    g = Clay()
    g.ball((0, -1.0, 2.86), 0.37, lambda i, k: ["#ffd873", "#ffe58e", "#fff3bd", "#fff8d8", "#fff3bd", "#ffe58e", "#ffd873"][min(k, 6)], 14, 7, "glow")
    made("Glow", [g.part()], (0, -1.0, 2.86), body)


def d_fence():
    """2.4 m long, 1.35 m high, so that pieces stand in a row."""
    c = Clay(day)
    for z in (0.42, 0.92):
        c.box((0, 0.02, z), (2.4, 0.07, 0.14), PAINT_DARK, 0.015, PAINT)
    for x in (-1.12, 1.12):
        c.box((x, 0, 0.66), (0.19, 0.19, 1.32), PAINT, 0.03, "#ffffff", under=PAINT_DARK)
    for k in range(5):
        x = -0.74 + k * 0.37
        w = 0.115
        pts = [(x - w, 0.10), (x + w, 0.10), (x + w, 1.02), (x, 1.22), (x - w, 1.02)]
        for s in (-1, 1):
            c.face([(px, -0.05 + 0.03 * s, pz) for px, pz in pts], PAINT, out=(0, s, 0))
        for i in range(5):
            p, q = pts[i], pts[(i + 1) % 5]
            c.face([(p[0], -0.08, p[1]), (q[0], -0.08, q[1]), (q[0], -0.02, q[1]), (p[0], -0.02, p[1])], PAINT_DARK, out=(q[1] - p[1], 0, p[0] - q[0]))
    made("Fence", [c.part()])


def d_bench():
    """2.2 m wide."""
    c = Clay(day)
    for s in (-1, 1):
        x = s * 0.92
        c.tube([(x, -0.48, 0.03), (x, -0.40, 0.28), (x, -0.05, 0.50), (x, 0.30, 0.28), (x, 0.42, 0.03)], 0.055, IRON, 7, steps=2)
        c.tube([(x, -0.42, 0.52), (x, -0.50, 0.82), (x, -0.20, 0.92), (x, 0.32, 0.92)], 0.05, IRON, 7, steps=2)
        c.tube([(x, 0.22, 0.48), (x, 0.38, 0.95), (x, 0.50, 1.38), (x, 0.60, 1.42)], 0.055, IRON, 7, steps=2)
    for k in range(4):
        c.box((0, -0.40 + k * 0.19, 0.55), (2.2, 0.165, 0.07), WOOD if k % 2 else WOOD_LIGHT, 0.02, WOOD_LIGHT, under=WOOD_DARK)
    for k in range(3):
        c.box((0, 0.30 + k * 0.075, 0.80 + k * 0.235), (2.2, 0.07, 0.19), WOOD_LIGHT if k % 2 else WOOD, 0.02, WOOD_LIGHT, turn=(-0.28, 0, 0))
    made("Bench", [c.part()])


def flower(c, x, y, high, color, r=0.25, tilt=0.35):
    c.tube([(x * 0.85, y * 0.85, 0.3), (x * 0.95, y * 0.95, high * 0.6), (x, y, high)], 0.03, "#4f9c3a", 5)
    for s in (-1, 1):
        c.ball((x * 0.9 + 0.13 * s, y * 0.9 - 0.02, 0.50 + 0.08 * s), (0.17, 0.05, 0.10), "#62b346", 7, 3)
    c.at((x, y, high), (tilt, 0, 0))
    for k in range(6):
        a = TAU * k / 6
        c.ball((r * 0.62 * math.cos(a), r * 0.62 * math.sin(a), 0.0), (r * 0.42, r * 0.42, 0.05), color, 7, 3)
    c.ball((0, 0, 0.03), (r * 0.34, r * 0.34, 0.07), GOLD, 8, 4)
    c.at()


def d_flowers():
    """A round bed, radius 1.1 m."""
    c = Clay(day)
    n = 12
    for k in range(n):
        a0, a1 = TAU * (k + 0.04) / n, TAU * (k + 0.96) / n
        col = [STONE, STONE_LIGHT, mix(STONE, STONE_DARK, 0.35)][k % 3]
        ring = [[Vector((r * math.cos(a), r * math.sin(a), z)) for r, z in ((1.12, 0.0), (1.14, 0.26), (1.06, 0.34), (0.90, 0.34), (0.86, 0.22))] for a in (a0, (a0 + a1) / 2, a1)]
        for q in range(2):
            for j in range(4):
                way = 1 if j < 2 else -1 if j == 3 else 0
                mid = (a0 + a1) / 2
                c.face([ring[q][j], ring[q + 1][j], ring[q + 1][j + 1], ring[q][j + 1]], mix(col, STONE_LIGHT, 0.5 * (j in (1, 2))), out=(math.cos(mid) * way, math.sin(mid) * way, 0.3 if j else 0))
    c.lathe([(1.1, 0.02), (1.04, 0.24), (0.0, 0.32)], [STONE_DARK, "#7b4f33"], 18, caps=False)
    for x, y, h, col, r in ((0, -0.18, 0.98, "#ffcf3d", 0.31), (-0.40, -0.55, 0.78, "#56a8ee", 0.25), (0.42, -0.52, 0.80, PINK, 0.25), (-0.68, -0.05, 0.92, RED_LIGHT, 0.25),
                            (0.72, 0.02, 0.92, PINK, 0.23), (-0.32, 0.38, 1.16, RED_LIGHT, 0.27), (0.34, 0.42, 1.14, "#56a8ee", 0.25)):
        flower(c, x, y, h, col, r)
    made("Flowers", [c.part()])


def d_snowman():
    """2.5 m high."""
    c = Clay(lambda p, n, col: mix(col, "#9fc0e4", 0.42 * smooth(0.25, -1.0, n.z)))
    c.ball((0, 0, 0.80), (0.92, 0.88, 0.84), SNOW, 18, 11)
    c.ball((0, -0.02, 1.86), (0.62, 0.60, 0.56), SNOW, 16, 10)
    for k in range(7):
        a = TAU * k / 7
        c.ball((0.62 * math.cos(a), 0.60 * math.sin(a), 0.02), (0.46, 0.44, 0.20), SNOW, 9, 5)
    for s in (-1, 1):
        c.ball((0.20 * s, -0.55, 1.98), (0.065, 0.045, 0.085), "#23293a", 8, 5, "shine")
        c.stick((s * 0.80, -0.05, 1.05), (s * 1.38, -0.12, 1.42), 0.045, WOOD_DARK, 6)
        c.stick((s * 1.20, -0.10, 1.30), (s * 1.28, -0.12, 1.60), 0.032, WOOD_DARK, 5)
        c.stick((s * 1.22, -0.10, 1.32), (s * 1.50, -0.10, 1.34), 0.030, WOOD_DARK, 5)
    for k in range(5):
        a = (k - 2) * 0.22
        c.ball((0.60 * math.sin(a) * 0.93, -0.60 * math.cos(a) + 0.03, 1.68 + 0.05 * abs(k - 2)), 0.04, "#23293a", 6, 4)
    for z in (0.62, 0.90, 1.18):
        r = 0.88 * math.sqrt(max(0.0, 1 - ((z - 0.80) / 0.84) ** 2))
        c.ball((0, -r - 0.01, z), (0.07, 0.04, 0.07), "#23293a", 8, 5)
    c.stick((0, -0.52, 1.84), (-0.04, -0.98, 1.80), 0.095, "#f58a2e", 8, 0.015)
    ring = [RED, GOLD, RED, "#e8742f"]
    c.lathe([(0.44, 1.32), (0.62, 1.36), (0.64, 1.46), (0.52, 1.52)], lambda i, k: ring[(k // 2) % 4] if i != 1 else ring[(k // 2 + 1) % 4], 24, caps=False)
    c.box((0.34, -0.86, 1.10), (0.26, 0.10, 0.66), RED, 0.03, RED_LIGHT, turn=(-0.42, 0, 0))
    for z in (0.90, 1.10, 1.30):
        c.box((0.34, -0.86 - (1.10 - z) * 0.42, z), (0.275, 0.115, 0.08), GOLD, 0.0, turn=(-0.42, 0, 0))
    hat, hat_light = "#5b2f4d", "#7c4567"
    c.at((0.0, 0.0, 2.10), (0.0, 0.10, 0))
    c.lathe([(0.55, 0.0), (0.64, 0.06), (0.64, 0.18), (0.54, 0.24)], [SNOW_SHADE, SNOW, SNOW], 16, caps=False)
    c.tube([(0, 0, 0.12), (0.03, 0, 0.44), (0.30, 0.02, 0.60), (0.62, 0.02, 0.44), (0.72, 0.02, 0.20)], [0.60, 0.54, 0.34, 0.15, 0.06], [hat, hat_light, hat_light, hat], 12, steps=2)
    c.ball((0.74, 0.02, 0.10), 0.15, SNOW, 8, 5)
    c.at()
    made("Snowman", [c.part()])


def d_flag():
    """4 m high; the flag is a node of its own (SwayFlag)."""
    c = Clay(day)
    c.lathe([(0.42, 0.0), (0.42, 0.16), (0.30, 0.24), (0.09, 0.26), (0.075, 3.85)], [WOOD_DARK, WOOD, WOOD_LIGHT, WOOD], 10, caps=False)
    c.ball((0, 0, 3.96), 0.16, WOOD_LIGHT, 10, 6, "shine")
    for z in (2.55, 3.65):
        c.lathe([(0.09, z), (0.12, z + 0.02), (0.12, z + 0.08), (0.09, z + 0.1)], RED_DARK, 8, caps=False)
    body = made("Pole", [c.part()])
    f = Clay(day)
    n = 8
    y = lambda x: 0.09 * math.sin(x * 4.2) * min(1.0, x * 2)  # noqa: E731
    for i in range(n):
        x0, x1 = 0.08 + 1.75 * i / n, 0.08 + 1.75 * (i + 1) / n
        for s in (-1, 1):
            f.face([(x0, y(x0) + 0.008 * s, 2.58 - 0.05 * math.sin(x0 * 3)), (x1, y(x1) + 0.008 * s, 2.58 - 0.05 * math.sin(x1 * 3)), (x1, y(x1) + 0.008 * s, 3.72 - 0.05 * math.sin(x1 * 3)), (x0, y(x0) + 0.008 * s, 3.72 - 0.05 * math.sin(x0 * 3))],
                   mix(RED, RED_LIGHT if i % 3 == 0 else RED_DARK, 0.3), out=(0, s, 0))
    fish = [(0.42, 3.14), (0.62, 2.93), (0.95, 2.90), (1.22, 3.06), (1.50, 2.88), (1.46, 3.14), (1.50, 3.40), (1.22, 3.22), (0.98, 3.42), (0.65, 3.37)]
    for s in (-1, 1):
        lift = 0.075
        mid = (0.92, y(0.92) + lift * s, 3.14)
        for i in range(len(fish)):
            p, q = fish[i], fish[(i + 1) % len(fish)]
            f.face([mid, (p[0], y(p[0]) + lift * s, p[1]), (q[0], y(q[0]) + lift * s, q[1])], "#ffffff", out=(0, s, 0))
        f.ball((0.64, y(0.64) + (lift + 0.005) * s, 3.22), (0.045, 0.012, 0.045), RED_DARK, 6, 3)
    made("SwayFlag", [f.part()], (0.08, 0, 3.15), body)


def balloon(c, x, y, z, r, color, foot):
    c.ball((x, y, z), (r, r, r * 1.14), color, 11, 7, "shine")
    c.stick((x, y, z - r * 1.12), (x, y, z - r * 1.28), r * 0.10, color, 5, r * 0.2)
    c.tube([(x, y, z - r * 1.2), foot], 0.012, "#8a8f98", 4)


def d_gate():
    """4.6 m wide with its little fences, 4 m high; a machine does not fit through, penguins do."""
    c = Clay(day)
    for s in (-1, 1):
        x = s * 1.45
        c.box((x, 0, 1.45), (0.34, 0.34, 2.9), TEAL, 0.05, TEAL_LIGHT, under=TEAL_DARK)
        for z in (0.14, 1.40, 2.78):
            c.box((x, 0, z), (0.46, 0.46, 0.22), GOLD, 0.04, GOLD_LIGHT, under=GOLD_DARK)
        for k, col in enumerate((GOLD, TEAL, RED_LIGHT)):
            c.box((s * (1.86 + k * 0.29), 0, 0.62 - k * 0.06), (0.20, 0.09, 1.24 - k * 0.12), col, 0.02)
        c.box((s * 2.0, 0.05, 0.45), (0.95, 0.05, 0.10), WOOD, 0.0)
        for dx, dy, dz, r, col in ((-0.26, -0.10, 3.25, 0.30, BLUE_LIGHT), (0.24, -0.16, 3.30, 0.29, GOLD), (-0.04, 0.02, 3.78, 0.32, RED_LIGHT if s < 0 else GOLD_LIGHT), (0.34, 0.12, 3.70, 0.22, PINK)):
            balloon(c, x + s * 0.22 + dx * s, dy, dz, r, col, (x + s * 0.22, 0, 1.52))
    n = 12
    inner, outer = [], []
    for i in range(n + 1):
        a = math.pi * i / n
        inner.append((-1.35 * math.cos(a), 2.55 + 0.42 * math.sin(a)))
        outer.append((-1.45 * math.cos(a), 2.85 + 0.78 * math.sin(a)))
    for i in range(n):
        for s in (-1, 1):
            c.face([(inner[i][0], 0.10 * s, inner[i][1]), (inner[i + 1][0], 0.10 * s, inner[i + 1][1]), (outer[i + 1][0], 0.10 * s, outer[i + 1][1]), (outer[i][0], 0.10 * s, outer[i][1])], [GOLD, PINK, GOLD_LIGHT, RED_LIGHT][i % 4], out=(0, s, 0))
    c.tube([(x, 0, z) for x, z in outer], 0.13, TEAL, 7)
    c.tube([(x, 0, z) for x, z in inner], 0.10, TEAL_LIGHT, 7)
    for k in range(7):
        x = -1.05 + k * 0.35
        z = 2.42 - 0.22 * (1 - (x / 1.3) ** 2)
        for s in (-1, 1):
            c.face([(x - 0.15, 0.01 * s, z), (x + 0.15, 0.01 * s, z), (x, 0.01 * s, z - 0.30)], [GOLD, RED_LIGHT, BLUE_LIGHT, PINK][k % 4], out=(0, s, 0))
    made("Gate", [c.part()])


def d_fountain():
    """Radius 1.5 m, 2.5 m high."""
    c = Clay(day)
    stone = lambda i, k: [STONE, STONE, STONE_LIGHT, STONE_LIGHT, STONE_LIGHT, STONE][min(i, 5)] if k % 3 else mix(STONE, STONE_DARK, 0.3)  # noqa: E731
    c.lathe([(1.55, 0.0), (1.55, 0.16), (1.38, 0.18), (1.38, 0.52), (1.50, 0.56), (1.50, 0.70), (1.24, 0.72), (1.22, 0.52)], stone, 24, caps=False, sharp=40)
    water = lambda i, k: ["#8fe3fa", "#4fc4ec", "#6fd6f5"][i % 3]  # noqa: E731
    c.lathe([(1.23, 0.60), (0.95, 0.61), (0.62, 0.60), (0.3, 0.62)], water, 24, caps=False, kind="shine")
    c.lathe([(0.42, 0.58), (0.42, 0.74), (0.26, 0.82), (0.20, 1.10), (0.28, 1.34), (0.70, 1.52), (0.82, 1.66), (0.80, 1.72), (0.70, 1.70)], [STONE, STONE_LIGHT, STONE, STONE, STONE_LIGHT, STONE, STONE_LIGHT, STONE_LIGHT], 16, caps=False, sharp=40)
    c.lathe([(0.72, 1.66), (0.40, 1.68), (0.14, 1.69)], ["#8fe3fa", "#4fc4ec"], 16, caps=False, kind="shine")
    c.lathe([(0.15, 1.66), (0.15, 1.86), (0.20, 1.90), (0.18, 1.95), (0.0, 1.95)], STONE_LIGHT, 10, caps=False)
    for k in range(6):
        a = TAU * k / 6 + 0.25
        x, y = math.cos(a), math.sin(a)
        c.tube([(0.74 * x, 0.74 * y, 1.70), (0.90 * x, 0.90 * y, 1.62), (0.97 * x, 0.97 * y, 1.25), (0.99 * x, 0.99 * y, 0.60)], [0.05, 0.06, 0.05, 0.06], "#c4f1fd", 6, steps=2)
        c.ball((0.99 * x, 0.99 * y, 0.62), (0.15, 0.15, 0.035), "#e2f9ff", 8, 3)
        c.tube([(0.02 * x, 0.02 * y, 1.95), (0.10 * x, 0.10 * y, 2.42), (0.26 * x, 0.26 * y, 2.44), (0.36 * x, 0.36 * y, 2.16)], [0.05, 0.05, 0.045, 0.02], "#c4f1fd", 5, steps=2)
    made("Fountain", [c.part()])


def d_letters():
    """The fish that swallows letters, 2.3 m high, its mouth to -Y (the game shows its side)."""
    c = Clay(day)
    c.box((0, 0.2, 0.52), (0.26, 0.26, 1.04), WOOD, 0.05, WOOD_LIGHT, under=WOOD_DARK)
    c.at((0, 0.1, 1.62), (math.pi / 2, 0, 0))  # its nose along z
    skin = lambda i, k: [BLUE, BLUE_LIGHT, BLUE, BLUE_LIGHT, BLUE, BLUE, BLUE_DARK][min(i, 6)]  # noqa: E731
    z = [1.02, 0.94, 0.78, 0.45, 0.05, -0.40, -0.80, -1.0]
    r = [0.27, 0.40, 0.48, 0.60, 0.64, 0.50, 0.24, 0.12]
    c.lathe([(0.16, 0.80)] + list(zip(r, z))[0:1] + list(zip(r, z))[1:] + [(0.0, -1.02)], lambda i, k: "#173f66" if i == 0 else skin(i - 1, k), 16, caps=False, kind="shine")
    c.lathe([(0.0, 0.78), (0.18, 0.80)], "#0f2c4a", 12, caps=False)
    c.at((0, 0.1, 1.62))
    for s in (-1, 1):
        c.ball((s * 0.47, -0.42, 0.24), (0.07, 0.15, 0.17), "#ffffff", 9, 6, "shine")
        c.ball((s * 0.52, -0.44, 0.23), (0.045, 0.09, 0.11), "#1b2436", 8, 5, "shine")
        c.ball((s * 0.66, 0.06, -0.14), (0.07, 0.28, 0.17), BLUE_LIGHT, 8, 5)

    def fin(pts, thick, col):
        for s in (-1, 1):
            c.face([(s * thick, y, z) for y, z in pts], col, out=(s, 0, 0), kind="shine")
        for i in range(len(pts)):
            p, q = pts[i], pts[(i + 1) % len(pts)]
            c.face([(-thick, p[0], p[1]), (thick, p[0], p[1]), (thick, q[0], q[1]), (-thick, q[0], q[1])], BLUE_DARK, out=(0, q[1] - p[1], p[0] - q[0]), kind="shine")
    fin([(0.42, 0.40), (0.10, 0.62), (-0.16, 0.58), (0.08, 0.90), (0.42, 0.92), (0.52, 0.72)], 0.05, BLUE)
    fin([(0.88, 0.0), (1.02, 0.24), (1.36, 0.58), (1.50, 0.42), (1.32, 0.04)], 0.05, BLUE)
    fin([(0.88, 0.0), (1.32, 0.04), (1.46, -0.32), (1.32, -0.46), (1.02, -0.22)], 0.05, BLUE)
    c.at()
    made("Letters", [c.part()])


def d_bridge():
    """4.6 m long (along Y), 2.2 m wide, 0.75 m high in the middle."""
    c = Clay(day)
    long, wide = 2.3, 1.1
    top = lambda y: 0.12 + 0.62 * math.cos(y / long * math.pi / 2) ** 0.9 if abs(y) < long else 0.12  # noqa: E731
    n = 14
    for i in range(n):
        y0, y1 = -long + 2 * long * i / n, -long + 2 * long * (i + 1) / n
        mid, lean = (y0 + y1) / 2, math.atan2(top(y1) - top(y0), y1 - y0)
        c.box((0, mid, (top(y0) + top(y1)) / 2), (2 * wide, math.hypot(y1 - y0, top(y1) - top(y0)) - 0.025, 0.12), WOOD_LIGHT if i % 2 else WOOD, 0.02, WOOD_LIGHT, turn=(lean, 0, 0))
    for s in (-1, 1):
        x = s * (wide - 0.05)
        c.tube([(x, y, top(y) - 0.16) for y in (-long, -1.5, -0.75, 0, 0.75, 1.5, long)], 0.10, WOOD_DARK, 6)
        c.tube([(x, y, top(y) + 0.72) for y in (-long, -1.5, -0.75, 0, 0.75, 1.5, long)], 0.09, WOOD, 7)
        for y in (-1.5, -0.75, 0, 0.75, 1.5):
            c.box((x, y, top(y) + 0.36), (0.12, 0.12, 0.72), WOOD_LIGHT, 0.02)
        for y in (-long, long):
            c.box((x, y, 0.55), (0.28, 0.28, 1.10), WOOD, 0.04, WOOD_LIGHT, under=WOOD_DARK)
            c.box((x, y, 1.13), (0.34, 0.34, 0.09), WOOD_LIGHT, 0.03)
    made("Bridge", [c.part()])


THINGS = {f.__name__: f for f in (d_tree, d_lamp, d_fence, d_bench, d_flowers, d_snowman, d_flag, d_gate, d_fountain, d_letters, d_bridge)}

if __name__ == "__main__":
    build(THINGS)
