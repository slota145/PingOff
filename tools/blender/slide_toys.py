"""The room with the toys on the belly slide (assets/models/slide/toys.glb, docs/references/slide_worlds.jpg on the right and slide_world_things.jpg, the last
column); scripts/world/slide/toys.gd puts the things along the track. The penguin is as small as a toy here: blocks are as big as it is, the bear is as big
as a house. The penguin slides towards +Y and sees the front (-Y). tools/blender/build.sh slide_toys.py"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
import slide_paint  # noqa: E402
from kart_movers import boxy  # noqa: E402
from kart_soft import A, TAU, Heap, ball, lathe, lin, mix, rope  # noqa: E402
from slide_dino import ship  # noqa: E402

RED, YELLOW, GREEN, BLUE, ORANGE, PINK, VIOLET = "#ee4f48", "#ffc93a", "#4fb85c", "#3b8be8", "#ff9440", "#f77fae", "#9a6ae0"
CREAM, WOOD, WOOD_DARK, WHITE = "#fff0d0", "#dba566", "#a86c3c", "#ffffff"
FUR, FUR_DARK, FUR_LIGHT = "#b47a44", "#8a5830", "#e8bf88"


# --- small helpers ---

def cube(size, at, colour, turn=0.0, soft=0.09, roll=0.0):
    """A wooden block; at = the middle of its foot in Godot axes."""
    s = size if isinstance(size, tuple) else (size,) * 3
    return Heap().set(boxy(s, (0, 0, 0), colour, soft), (at[0], at[1] + s[2] / 2, at[2]), turn, roll=roll)


def brick(nx, ny, at, colour, turn=0.0, unit=0.62, tall=0.72, studs=True):
    """A plastic brick with round studs on it."""
    h = Heap().set(boxy((nx * unit * 0.985, ny * unit * 0.985, tall * 0.985), (0, 0, tall / 2), colour, 0.045))
    if studs:
        for i in range(nx):
            for j in range(ny):
                x, y = (i - (nx - 1) / 2) * unit, (j - (ny - 1) / 2) * unit
                h.set(lathe([(0.20 * unit / 0.62, 0), (0.20 * unit / 0.62, 0.12), (0.0, 0.13)], [colour, mix(colour, "#ffffff", 0.22), mix(colour, "#ffffff", 0.12)], 8), (x, tall * 0.985, -y))
    return Heap().set(h, at, turn)


def strip(low, high, deep, colour, light=0.12):
    """A thick band between two lines (x, z), deep along y: arches, roofs."""
    n = len(low)
    v = [(x, s * deep / 2, z) for s in (-1, 1) for line in (low, high) for x, z in line]
    f = []
    for i in range(n - 1):
        a, b, c, d = i, n + i, 2 * n + i, 3 * n + i
        f += [(a, a + 1, b + 1, b), (c, d, d + 1, c + 1), (b, b + 1, d + 1, d), (a, c, c + 1, a + 1)]
    f += [(0, n, 3 * n, 2 * n), (n - 1, 3 * n - 1, 4 * n - 1, 2 * n - 1)]
    c = [mix(colour, "#ffffff", light if i // n % 2 else 0.0) for i in range(4 * n)]
    return Heap().faces(v, f, c, "paint_both", shade=0.35)


def bow_block(wide, tall, deep, at, colour, turn=0.0, hole=0.62):
    """A wooden block with a round hole under it."""
    n, r = 10, wide * hole / 2
    q = [math.pi * i / n for i in range(n + 1)]
    low = [(-wide / 2, 0), (-r, 0)] + [(-r * math.cos(a), r * math.sin(a)) for a in q] + [(r, 0), (wide / 2, 0)]
    high = [(-wide / 2, tall * 0.999), (-r * 1.02, tall)] + [(-r * math.cos(a), tall) for a in q] + [(r * 1.02, tall), (wide / 2, tall * 0.999)]
    return Heap().set(strip(low, high, deep, colour), at, turn)


def roof_block(wide, tall, deep, at, colour, turn=0.0):
    return Heap().set(strip([(-wide / 2, 0), (0, 0), (wide / 2, 0)], [(-wide / 2, 0.03), (0, tall), (wide / 2, 0.03)], deep, colour), at, turn)


def lying(heap, at, turn):
    """What stands upright lies down on its side: its tip to +X."""
    return Heap().set(heap, at, turn, roll=-math.pi / 2)


# --- the robot ---

def robot(cheer=False):
    """Made of tin and full of joy, 1.5 m high; cheer: arms up and a key in its back."""
    h = Heap()
    for s in (-1, 1):
        h.set(boxy((0.26, 0.36, 0.15), (s * 0.18, -0.05, 0.075), RED if s < 0 else YELLOW, 0.04)).set(boxy((0.17, 0.18, 0.24), (s * 0.18, 0, 0.25), "#5aa8f0", 0.03))
        h.pieces(ball((s * 0.43, 0, 0.86), (0.12, 0.14, 0.14), RED, None, 9, 6))
        if cheer:
            arm = [(s * 0.45, 0, 0.88), (s * 0.60, -0.04, 1.06), (s * 0.66, -0.06, 1.30)]
        else:
            arm = [(s * 0.45, 0, 0.84), (s * 0.57, -0.04, 0.66), (s * 0.60, -0.10, 0.48)]
        h.pieces(rope(arm, [0.075, 0.07, 0.065], "#5aa8f0", 5, 7, (0, 1, 0)))
        end, up = A(arm[-1]), 1 if cheer else -1
        claw = [end + A((0.11 * math.cos(a), 0, up * 0.06 + 0.11 * math.sin(a) * up)) for a in np.linspace(math.pi * 0.72, math.pi * 2.28, 8)]
        h.pieces(rope(claw, [0.04] * 8, YELLOW if s < 0 else RED, 7, 5, (0, 1, 0)))
        h.pieces(ball((s * 0.33, 0, 1.23), (0.07, 0.10, 0.10), YELLOW, None, 9, 5))
        h.pieces(ball((s * 0.13, -0.235, 1.26), (0.095, 0.045, 0.095), YELLOW, None, 11, 5), ball((s * 0.13, -0.262, 1.26), (0.070, 0.035, 0.070), WHITE, None, 10, 5), ball((s * 0.125, -0.285, 1.255), (0.040, 0.022, 0.045), "#233050", None, 8, 4),
                 ball((s * 0.125 - 0.015, -0.305, 1.275), (0.013, 0.008, 0.015), WHITE, None, 5, 3))
    h.set(boxy((0.60, 0.44, 0.14), (0, 0, 0.42), GREEN, 0.03)).set(boxy((0.70, 0.48, 0.52), (0, 0, 0.73), YELLOW, 0.06)).set(boxy((0.42, 0.06, 0.30), (0, -0.235, 0.74), RED, 0.03))
    for x in (-0.16, 0.16):
        for z in (0.64, 0.84):
            h.pieces(ball((x, -0.27, z), (0.022, 0.015, 0.022), "#ffd9a0", None, 5, 3))
    h.pieces(ball((0, -0.27, 0.74), (0.055, 0.02, 0.055), "#ffe27a", None, 8, 4), kind="glow")
    h.set(boxy((0.58, 0.46, 0.42), (0, 0, 1.22), "#4a9df0", 0.07))
    h.pieces(rope([(-0.13, -0.235, 1.12), (0, -0.245, 1.07), (0.13, -0.235, 1.12)], [0.022] * 3, YELLOW, 6, 5, (0, 1, 0)))
    h.set(lathe([(0.16, 0), (0.12, 0.09), (0, 0.13)], [YELLOW, "#ffe07a", "#ffe07a"], 9), (0, 1.42, 0)).pieces(rope([(0, 0, 1.5), (0, 0, 1.68)], [0.022, 0.018], "#8a93a8", 2, 5, (0, 1, 0)), ball((0, 0, 1.72), (0.065,) * 3, RED, None, 8, 5))
    if cheer:
        h.pieces(rope([(0, 0.24, 0.78), (0, 0.46, 0.78)], [0.035, 0.035], "#c9a03a", 2, 5, (0, 0, 1)))
        for s in (-1, 1):
            h.pieces(rope([(s * 0.10 + 0.09 * math.cos(a), 0.46, 0.78 + 0.09 * math.sin(a)) for a in np.linspace(0, TAU, 8)], [0.028] * 8, "#e8bf4a", 7, 4, (0, 1, 0)))
    return h


# --- toys beside the way ---

def crayon(long, colour, r=0.22):
    dark = mix(colour, "#2a2050", 0.30)
    return lathe([(0, 0), (r, 0.0), (r, 0.10), (r * 1.04, 0.10), (r * 1.04, 0.22 * long), (r, 0.22 * long), (r * 1.04, 0.24 * long), (r * 1.04, 0.76 * long), (r, 0.78 * long), (r * 0.62, 0.83 * long), (r * 0.30, 0.985 * long), (0, long)],
                 [colour, colour, colour, dark, dark, colour, mix(colour, WHITE, 0.25), mix(colour, WHITE, 0.25), colour, colour, colour, colour], 10)


def toys():
    h = Heap().set(cube(1.0, (-0.56, 0, 0), YELLOW, 0.10)).set(cube(1.0, (0.58, 0, 0.05), GREEN, -0.12)).set(cube(1.0, (0.02, 1.0, 0), RED, 0.25))
    h.set(cube(0.42, (1.5, 0, 0.7), BLUE, 0.6)).set(cube(0.38, (-1.45, 0, 0.75), ORANGE, 0.2))
    ship("BlocksA", h)
    h = Heap().set(cube((0.85, 0.85, 0.85), (-1.05, 0, 0), GREEN)).set(cube((0.85, 0.85, 0.85), (1.05, 0, 0), RED)).set(bow_block(1.5, 0.85, 0.85, (0, 0, 0), BLUE)).set(bow_block(2.6, 0.95, 0.85, (0, 0.85, 0), YELLOW, 0, 0.42))
    h.set(cube(0.90, (0, 1.80, 0), BLUE)).set(roof_block(1.25, 0.72, 0.9, (0, 2.70, 0), RED))
    ship("BlocksB", h)
    h = Heap().set(brick(4, 2, (0, 0, 0), BLUE)).set(brick(2, 2, (0.45, 0.72, 0), ORANGE, 0.0)).set(brick(3, 2, (1.9, 0, 0.6), GREEN, 0.7)).set(brick(2, 2, (-1.75, 0, 0.7), YELLOW, -0.4)).set(brick(1, 2, (-0.5, 0.72, 0), RED))
    ship("Bricks", h)
    h = Heap()
    for k, (colour, x, z, turn) in enumerate(((YELLOW, -1.3, 0.2, 0.35), (VIOLET, -0.9, 1.0, -0.15), (BLUE, -1.1, -0.65, 0.05), (RED, -1.2, 1.7, 0.45))):
        h.set(lying(crayon(2.7, colour), (x, 0.22, z), turn))
    ship("Crayons", h)
    h = Heap()
    v = 16
    gores, stripes = 12, (RED, WHITE, BLUE, WHITE, YELLOW, WHITE)
    pts, cols, faces = [], [], []
    for i in range(gores):
        for j in range(7):
            for k in (0, 1):
                a, b = TAU * (i + k) / gores, math.pi * j / 6
                pts.append((math.sin(b) * math.cos(a), math.sin(b) * math.sin(a), -math.cos(b)))
                cols.append(lin(stripes[i // 2 % 6] if stripes[i // 2 % 6] != WHITE else "#fff6e6"))
        for j in range(6):
            o = i * 14 + j * 2
            faces.append((o, o + 1, o + 3, o + 2))
    h.faces(pts, faces, cols, "paint_both", shade=0.30).pieces(ball((0, 0, 0.97), (0.22, 0.22, 0.08), RED, None, 10, 4), ball((0, 0, -0.97), (0.22, 0.22, 0.08), RED, None, 10, 4))
    ship("Ball", h)
    h = Heap().set(lathe([(0.95, 0), (0.95, 0.16), (0.12, 0.2), (0.11, 2.5)], [WOOD, WOOD, WOOD, CREAM], 14))
    for k, (r, colour) in enumerate(((0.86, RED), (0.74, ORANGE), (0.62, YELLOW), (0.50, GREEN), (0.40, BLUE))):
        q = 0.215
        prof = [(r - 0.26 * r + (r * 0.26) * math.cos(a) * 1.0, q * math.sin(a)) for a in np.linspace(-math.pi * 0.5, math.pi * 0.5, 6)] + [(0.1, q)]
        h.set(lathe(prof, [mix(colour, WHITE, 0.05 * i) for i in range(7)], 16), (0, 0.38 + 0.43 * k, 0))
    h.pieces(ball((0, 0, 2.62), (0.28, 0.28, 0.28), RED, None, 12, 8))
    ship("Rings", h)
    top_()
    teddy()
    rabbit()
    h = Heap()  # a drum with two sticks
    h.set(lathe([(0.80, 0), (0.86, 0.02), (0.86, 0.16), (0.80, 0.18), (0.80, 0.86), (0.86, 0.88), (0.86, 1.02), (0.78, 1.04), (0, 1.03)], [YELLOW, YELLOW, YELLOW, RED, RED, YELLOW, YELLOW, WHITE, "#fff6e0"], 18))
    for k in range(10):
        a, b = TAU * k / 10, TAU * (k + 0.5) / 10
        for p, q in ((a, b), (b, a + TAU / 10)):
            up = p == a
            h.pieces(rope([(0.83 * math.cos(p), 0.83 * math.sin(p), 0.18 if up else 0.86), (0.83 * math.cos(q), 0.83 * math.sin(q), 0.86 if up else 0.18)], [0.022, 0.022], WHITE, 2, 3, (0, 0, 1)))
    for s in (-1, 1):
        h.pieces(rope([(s * 0.75, -0.35, 1.09), (-s * 0.35, 0.15, 1.12)], [0.045, 0.035], WOOD, 2, 5, (0, 0, 1)), ball((-s * 0.38, 0.16, 1.13), (0.085,) * 3, CREAM, None, 7, 5))
    ship("Drum", h)
    h = Heap()
    for k, (x, y, z, r, colour) in enumerate(((0, 0, 3.4, 0.52, RED), (0.62, 0.15, 2.95, 0.48, YELLOW), (-0.60, 0.1, 3.0, 0.50, BLUE), (0.15, -0.25, 2.55, 0.44, GREEN))):
        h.pieces(ball((x, y, z), (r, r, r * 1.16), colour, None, 12, 9), ball((x - 0.38 * r, y - 0.78 * r, z + 0.42 * r), (0.13 * r, 0.06 * r, 0.20 * r), mix(colour, WHITE, 0.75), None, 6, 4))
        h.set(lathe([(0.09, 0), (0, 0.10)], [colour, colour], 5), (x, z - 1.24 * r, -y)).pieces(rope([(x, y, z - 1.2 * r), (x * 0.4, y * 0.4, 1.3), (0, 0, 0.2)], [0.014] * 3, WHITE, 4, 3, (0, 1, 0)))
    h.set(cube(0.5, (0, 0, 0), PINK, 0.3))
    ship("Balloons", h)


def top_():
    h = lathe([(0.02, 0.0), (0.10, 0.18), (0.55, 0.52), (0.92, 0.78), (0.95, 0.90), (0.72, 1.05), (0.24, 1.18), (0.08, 1.26), (0.07, 1.75), (0.0, 1.76)], [WOOD, WOOD, RED, YELLOW, BLUE, GREEN, RED, WOOD, WOOD, WOOD], 16)
    for k in range(8):
        a = TAU * k / 8
        h.pieces(ball((0.66 * math.cos(a), 0.66 * math.sin(a), 1.075), (0.11, 0.11, 0.035), WHITE if k % 2 else YELLOW, None, 7, 3))
    h.pieces(ball((0, 0, 1.80), (0.13,) * 3, RED, None, 8, 5))
    ship("SpinTop", h)


def teddy():
    """Sits on the floor, 3 m high, with a striped scarf."""
    h = Heap()
    h.pieces(ball((0, 0.05, 0.92), (0.82, 0.70, 0.95), FUR, None, 16, 11), ball((0, -0.42, 0.88), (0.52, 0.34, 0.66), FUR_LIGHT, None, 12, 8), ball((0, -0.10, 2.22), (0.78, 0.68, 0.70), FUR, None, 18, 12), ball((0, -0.68, 2.02), (0.36, 0.26, 0.28), FUR_LIGHT, None, 12, 8),
             ball((0, -0.93, 2.12), (0.12, 0.07, 0.09), "#4a3024", None, 9, 5))
    for s in (-1, 1):
        h.pieces(ball((s * 0.62, 0.02, 2.78), (0.29, 0.17, 0.29), FUR, None, 12, 8), ball((s * 0.61, -0.12, 2.76), (0.18, 0.08, 0.18), FUR_LIGHT, None, 9, 5), ball((s * 0.27, -0.74, 2.33), (0.075, 0.05, 0.095), "#2c2024", None, 8, 5), ball((s * 0.25, -0.785, 2.37), (0.024, 0.014, 0.030), WHITE, None, 5, 3),
                 ball((s * 0.47, -0.62, 2.12), (0.12, 0.05, 0.08), "#e8907a", None, 7, 4))
        h.pieces(rope([(s * 0.66, -0.05, 1.45), (s * 1.02, -0.25, 1.05), (s * 1.05, -0.48, 0.66)], [0.29, 0.28, 0.27], FUR, 7, 9, (0, 1, 0)), ball((s * 1.05, -0.52, 0.60), (0.28, 0.27, 0.26), FUR, None, 10, 7))
        h.pieces(rope([(s * 0.42, -0.15, 0.38), (s * 0.72, -0.75, 0.34), (s * 0.80, -1.12, 0.38)], [0.36, 0.34, 0.33], FUR, 6, 10, (0, 0, 1)), ball((s * 0.82, -1.20, 0.42), (0.36, 0.20, 0.42), FUR, None, 12, 8), ball((s * 0.83, -1.36, 0.44), (0.25, 0.07, 0.30), FUR_LIGHT, None, 10, 5))
    h.pieces(rope([(-0.13, -0.93, 1.93), (0, -0.945, 1.88), (0.13, -0.93, 1.93)], [0.022] * 3, "#5a3a2a", 5, 4, (0, 1, 0)), rope([(0, -0.95, 2.05), (0, -0.945, 1.89)], [0.018] * 2, "#5a3a2a", 2, 4, (0, 1, 0)))
    n = 16
    for k in range(n):  # the scarf: red and yellow in turn
        a, b = TAU * k / n, TAU * (k + 1.02) / n
        h.pieces(rope([(0.60 * math.sin(q), 0.02 - 0.55 * math.cos(q), 1.66 + 0.03 * math.cos(q)) for q in (a, b)], [0.17, 0.17], RED if k % 2 else YELLOW, 2, 7, (0, 0, 1)))
    for k in range(5):
        h.set(boxy((0.36, 0.12, 0.185), (0.30 + 0.015 * k, -0.66 - 0.03 * k, 1.50 - 0.175 * k), YELLOW if k % 2 else RED, 0.03))
    for k in range(4):
        h.pieces(rope([(0.21 + 0.09 * k, -0.79, 0.72), (0.21 + 0.09 * k, -0.81, 0.58)], [0.025, 0.02], RED, 2, 4, (0, 1, 0)))
    ship("Teddy", h)


def rabbit():
    """A soft grey rabbit that sits, 2.2 m high."""
    fur, light = "#c9c4de", "#ffffff"
    h = Heap().pieces(ball((0, 0.05, 0.58), (0.52, 0.46, 0.62), fur, None, 13, 9), ball((0, -0.27, 0.55), (0.32, 0.22, 0.42), light, None, 10, 6), ball((0, -0.05, 1.42), (0.46, 0.42, 0.42), fur, None, 14, 10), ball((0, -0.42, 1.30), (0.18, 0.10, 0.13), light, None, 9, 5),
                      ball((0, -0.52, 1.36), (0.05, 0.035, 0.04), PINK, None, 6, 4))
    for s in (-1, 1):
        lean = 0.35 if s > 0 else 0.0
        h.pieces(rope([(s * 0.18, 0, 1.72), (s * 0.24, 0.0, 2.10), (s * (0.26 + lean), -0.10, 2.40 - lean * 0.6)], [0.12, 0.15, 0.09], fur, 6, 7, (0, 1, 0)), rope([(s * 0.19, -0.09, 1.80), (s * 0.25, -0.12, 2.10), (s * (0.26 + 0.7 * lean), -0.17, 2.30 - lean * 0.5)], [0.05, 0.08, 0.04], PINK, 5, 5, (0, 1, 0)))
        h.pieces(ball((s * 0.17, -0.42, 1.50), (0.05, 0.035, 0.07), "#2c2438", None, 8, 5), ball((s * 0.16, -0.45, 1.53), (0.017, 0.01, 0.02), WHITE, None, 5, 3), ball((s * 0.30, -0.36, 1.36), (0.08, 0.035, 0.05), "#ffb0c8", None, 6, 4))
        h.pieces(ball((s * 0.42, -0.25, 0.72), (0.15, 0.20, 0.15), fur, None, 8, 6), ball((s * 0.33, -0.48, 0.18), (0.19, 0.30, 0.17), fur, None, 9, 6), ball((s * 0.33, -0.74, 0.20), (0.11, 0.05, 0.10), PINK, None, 7, 4))
    for s in (-1, 1):  # a bow
        h.pieces(ball((s * 0.15, -0.43, 1.06), (0.15, 0.06, 0.10), BLUE, None, 8, 5))
    h.pieces(ball((0, -0.47, 1.06), (0.06, 0.05, 0.06), "#8ac4ff", None, 6, 4))
    ship("Rabbit", h)


def railway():
    """Rails of wood, a piece of 2 m along Y; the engine and its wagons drive to the front, wheels on the rails, about 1.6 m long each."""
    h = Heap()
    for x in (-0.36, 0.36):
        h.set(boxy((0.11, 2.04, 0.12), (x, 0, 0.17), "#8a93a8", 0.02))
    for k in range(3):
        h.set(boxy((1.25, 0.28, 0.11), (0, -0.667 + 0.667 * k, 0.055), WOOD_DARK, 0.02))
    ship("Rails", h)

    def wheels(h, ys, r=0.24, hub=YELLOW, rim=RED):
        for y in ys:
            for s in (-1, 1):
                w = lathe([(r, 0), (r, 0.12), (0.45 * r, 0.13), (0.45 * r, 0.17), (0, 0.17)], [rim, rim, hub, hub, hub], 12)
                h.set(w, (s * 0.42, 0.23 + r, -y), 0, roll=-s * math.pi / 2)
    h = Heap()
    wheels(h, (-0.45, 0.05), 0.24)
    wheels(h, (0.55,), 0.32)
    h.set(boxy((0.80, 1.65, 0.16), (0, 0.05, 0.62), RED, 0.03))
    h.set(lathe([(0, 0), (0.36, 0.0), (0.38, 0.06), (0.36, 0.10), (0.36, 1.0)], [BLUE, "#7ab8ff", YELLOW, BLUE, BLUE], 14), (0, 1.02, 0.78), 0, tilt=-math.pi / 2)
    h.pieces(ball((0, -0.80, 1.02), (0.20, 0.05, 0.20), "#ffe9a0", None, 10, 5), kind="glow")
    h.set(boxy((0.82, 0.60, 0.86), (0, 0.58, 1.12), RED, 0.05)).set(boxy((0.96, 0.78, 0.12), (0, 0.58, 1.60), YELLOW, 0.04))
    for s in (-1, 1):
        h.set(boxy((0.03, 0.34, 0.34), (s * 0.415, 0.58, 1.28), "#bfe8ff", 0.01))
    h.set(lathe([(0.12, 0), (0.12, 0.36), (0.22, 0.52), (0.20, 0.60), (0, 0.56)], [BLUE, BLUE, YELLOW, YELLOW, "#33405a"], 10), (0, 1.34, 0.50)).pieces(ball((0, -0.02, 1.42), (0.13, 0.13, 0.12), YELLOW, None, 9, 5))
    h.faces([(-0.42, -0.80, 0.60), (0.42, -0.80, 0.60), (0.30, -1.08, 0.28), (-0.30, -1.08, 0.28)], [(0, 1, 2, 3)], [YELLOW, YELLOW, ORANGE, ORANGE], "paint_both")
    ship("Engine", h)
    for name, colour, top in (("WagonA", YELLOW, RED), ("WagonB", GREEN, YELLOW)):
        h = Heap()
        wheels(h, (-0.42, 0.42), 0.22, colour, "#5a6a88")
        h.set(boxy((0.84, 1.36, 0.14), (0, 0, 0.60), top, 0.03)).set(boxy((0.80, 1.28, 0.62), (0, 0, 0.98), colour, 0.05))
        if name == "WagonA":
            h.set(cube(0.42, (-0.15, 1.24, 0.3), BLUE, 0.3, 0.05)).set(cube(0.40, (0.12, 1.24, -0.25), RED, -0.2, 0.05)).pieces(ball((0.20, -0.36, 1.42), (0.22,) * 3, GREEN, None, 9, 6))
        else:
            h.set(boxy((0.94, 1.46, 0.11), (0, 0, 1.36), top, 0.04))
            for s in (-1, 1):
                for y in (-0.32, 0.32):
                    h.set(boxy((0.03, 0.36, 0.30), (s * 0.405, y, 1.05), "#dff6ff", 0.01))
        ship(name, h)
    h = Heap().set(bow_block(3.4, 2.7, 1.8, (0, 0, 0), BLUE, 0, 0.60)).set(cube((0.8, 0.8, 0.8), (-1.1, 2.7, 0), YELLOW)).set(cube((0.8, 0.8, 0.8), (1.1, 2.7, 0), GREEN)).set(roof_block(1.5, 0.8, 1.2, (0, 2.7, 0), RED))
    ship("Tunnel", h)


def rug():
    """Soft, with stripes and fringes, 12 m wide and 8 deep, flat on the floor."""
    h = Heap()
    tones = ("#ef7f7a", "#ffd27a", "#8fd0c0", "#7fb4f0", "#ffd27a", "#ef7f7a")
    n = len(tones)
    for k in range(n):
        y0, y1 = -4 + 8 * k / n, -4 + 8 * (k + 1) / n
        h.faces([(-6, y0, 0.10), (6, y0, 0.10), (6, y1, 0.10), (-6, y1, 0.10)], [(0, 1, 2, 3)], [tones[k]] * 4, "paint_both")
    for x in (-3.5, 0, 3.5):  # a star or a dot on it
        v = [(x + 1.15 * (1.0 if i % 2 == 0 else 0.5) * math.sin(TAU * i / 10), 1.15 * (1.0 if i % 2 == 0 else 0.5) * math.cos(TAU * i / 10), 0.13) for i in range(10)]
        h.faces(v + [(x, 0, 0.13)], [(10, i, (i + 1) % 10) for i in range(10)], ["#fff4dc"] * 11, "paint_both")
    for s in (-1, 1):
        for k in range(16):
            y = -3.8 + 7.6 * k / 15
            h.faces([(s * 6, y - 0.12, 0.09), (s * 6, y + 0.12, 0.09), (s * 6.55, y, 0.04)], [(0, 1, 2)], ["#fff0d0"] * 3, "paint_both")
    ship("Rug", h)


# --- over and beside the way ---

def gate():
    """The gate of bricks: feet 4 m from the middle, 7 m high."""
    h = Heap()
    q = 10
    for s, colours in ((-1, (GREEN, YELLOW, BLUE)), (1, (YELLOW, GREEN, BLUE))):
        for k, colour in enumerate(colours):
            h.set(brick(2, 2, (s * 4.75, 1.02 * k, 0), colour, 0, 0.78, 1.02, False))
        r = 2.55
        low = [(s * 3.97, 3.06)] + [(s * (3.97 - r + r * math.cos(a)), 3.06 + 0.86 * r * math.sin(a)) for a in np.linspace(0, math.pi / 2, q)] + [(0, 3.06 + 0.86 * r)]
        low = [(s * 5.53, 3.06)] + low
        high = [(x, 5.95) for x, _ in low]
        if s < 0:
            low, high = low, high
        h.set(strip(low, high, 1.54, RED if s < 0 else YELLOW))
        for x in (4.45, 5.15):
            for y in (-0.38, 0.38):
                h.set(lathe([(0.25, 0), (0.25, 0.15), (0, 0.16)], [RED if s < 0 else YELLOW, mix(RED if s < 0 else YELLOW, WHITE, 0.25), mix(RED if s < 0 else YELLOW, WHITE, 0.15)], 9), (s * x, 5.95, -y))
        h.set(brick(2, 2, (s * 6.4, 0, 0.1), BLUE if s < 0 else RED, 0, 0.78, 1.02))
        h.set(boxy((2.5, 1.54, 1.05), (s * 1.27, 0, 6.48), BLUE if s < 0 else GREEN, 0.045))
        for x in (0.95, 1.75):
            pass
    h.set(roof_block(4.6, 1.75, 1.54, (0, 7.01, 0), RED))
    ship("Arch", h)


def bows():
    """The arches of the wooden rainbow, each two colours thick."""
    for name, outer, inner in (("BowA", RED, ORANGE), ("BowB", YELLOW, GREEN), ("BowC", BLUE, VIOLET)):
        h = Heap()
        for r, colour in ((6.05, outer), (5.45, inner)):
            a = np.linspace(0, math.pi, 21)
            h.set(strip([(-(r - 0.58) * math.cos(q), -0.5 + 1.08 * (r - 0.58) * math.sin(q)) for q in a], [(-r * math.cos(q), -0.5 + 1.08 * r * math.sin(q)) for q in a], 1.0, colour))
        ship(name, h)


def domino():
    """1.1 wide, 2.1 high, stands on its edge; it falls to the back: its lower back edge is at 0. White: the game gives each one its colour."""
    h = Heap().set(boxy((1.10, 0.34, 2.10), (0, -0.17, 1.05), "#ffffff", 0.06))
    for y in (-0.352, 0.012):
        h.set(boxy((0.86, 0.02, 0.05), (0, y, 1.05), "#8a80a8", 0.005))
        for x, z in ((-0.25, 1.32), (0.25, 1.82), (-0.25, 1.82), (0.25, 1.32), (0, 1.57), (0, 0.55), (-0.25, 0.30), (0.25, 0.80)):
            h.pieces(ball((x, y, z), (0.095, 0.02, 0.095), "#4a4468", None, 8, 3))
    ship("Domino", h)


def posts():
    h = Heap().set(lathe([(0.13, -0.2), (0.13, 0.55), (0.14, 0.56), (0.14, 0.66), (0.10, 0.70)], [BLUE, BLUE, YELLOW, YELLOW, YELLOW], 8)).pieces(ball((0, 0, 0.82), (0.17,) * 3, RED, None, 10, 7))
    ship("Post", h)
    h = Heap().pieces(rope([(0, t, 0.63 - 0.7 * t * (1 - t)) for t in np.linspace(0, 1, 6)], [0.022] * 6, WHITE, 5, 3))
    for k in range(4):
        t = 0.125 + 0.25 * k
        h.pieces(ball((0, t, 0.63 - 0.7 * t * (1 - t)), (0.085,) * 3, (RED, YELLOW, GREEN, BLUE)[k], None, 7, 5))
    ship("Rope", h)


def plane():
    h = Heap()
    v = [(0, -1.1, 0.05), (0.75, 0.7, 0.18), (0.10, 0.7, 0.06), (0, 0.7, -0.28), (-0.10, 0.7, 0.06), (-0.75, 0.7, 0.18)]
    h.faces(v, [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5)], ["#ffffff", "#f4f8ff", "#d3e0f6", "#a9bfe4", "#d3e0f6", "#f4f8ff"], "glow_both")
    ship("Plane", h)


def room():
    """The walls all round, 215 m away, seen from the middle: wallpaper, windows with curtains and clouds, a shelf full of boxes, pictures, a lamp."""
    R = 215.0
    h = Heap()

    def on(a, z, near=0.0):
        a = math.radians(a)
        return (R - near) * math.sin(a), (R - near) * math.cos(a), z

    def flat(a0, a1, z0, z1, colour, near=0.0, top=None, n=None):
        n = n or max(1, round(abs(a1 - a0) / 4))
        v, c = [], []
        for i in range(n + 1):
            for z, tone in ((z0, colour), (z1, colour if top is None else top)):
                v.append(on(a0 + (a1 - a0) * i / n, z, near))
                c.append(tone)
        h.faces(v, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], c, "glow_both")

    def shape(points, colour, near):
        m = A([on(*p, near) for p in points])
        mid = m.mean(0)
        k = len(points)
        h.faces([mid, *m], [(0, 1 + i, 1 + (i + 1) % k) for i in range(k)], [colour] * (k + 1), "glow_both")

    def disc(a, z, r, colour, near, n=14, flat_=1.0):
        shape([(a + math.degrees(r * math.cos(TAU * i / n) / R), z + flat_ * r * math.sin(TAU * i / n)) for i in range(n)], colour, near)
    for k in range(60):  # stripes of the wallpaper
        flat(-120 + 4 * k, -116 + 4 * k, -8, 150, "#fbe3ae" if k % 2 else "#fff0c8", 0, "#f8dca4" if k % 2 else "#fde8b8", 1)
    flat(-120, 120, -8, 5, "#fffaf0", 1.0, "#ffffff", 60)
    flat(-120, 120, 5, 6.2, "#e8cf9c", 1.1, None, 60)
    for mid in (-34, 62, -92):  # windows
        w = 11.5
        flat(mid - w - 1.4, mid + w + 1.4, 26, 96, "#ffffff", 1.5)
        flat(mid - w, mid + w, 29, 93, "#c4ecff", 2.0, "#7cc6f6")
        for a, z, r in ((mid - 5, 58, 6), (mid - 2.5, 61, 8), (mid + 0.5, 58, 6), (mid + 5, 78, 5), (mid + 7, 80, 6)):
            disc(a, z, r, "#ffffff", 2.4, 12, 0.7)
        disc(mid + 7.0, 48, 14, "#9ed88a", 2.4, 16, 0.6)
        disc(mid - 7.0, 42, 13, "#86cc7c", 2.5, 16, 0.6)
        flat(mid - w, mid + w, 29, 36, "#78c070", 2.6, "#86cc7c")
        flat(mid - 0.35, mid + 0.35, 29, 93, "#ffffff", 3.0)
        flat(mid - w, mid + w, 60, 62.6, "#ffffff", 3.0)
        flat(mid - w - 2.4, mid + w + 2.4, 23, 27.5, "#ffffff", 4.0, "#fff4e0")
        for s in (-1, 1):  # curtains
            n = 8
            v, c = [], []
            for i in range(n + 1):
                t = i / n
                for z, wide in ((101, 6.4), (58, 4.2), (21, 5.4)):
                    v.append(on(mid + s * (w + 2.6 - wide * (1 - t)), z, 5.0 + 0.8 * (i % 2)))
                    c.append(mix("#ff9a7c", "#f07a68", 0.8 * (i % 2)))
            h.faces(v, [(3 * i + k, 3 * i + 3 + k, 3 * i + 4 + k, 3 * i + 1 + k) for i in range(n) for k in (0, 1)], c, "glow_both")
        flat(mid - w - 4, mid + w + 4, 100, 103, "#c08a50", 6.5)
    for mid in (24, -66):  # shelves with boxes and toys
        flat(mid - 15, mid + 15, 0, 66, "#c98a4e", 3.0, "#d99a5c")
        rnd = random.Random(mid)
        for i in range(3):
            for j in range(2):
                a, z = mid - 14 + 9.5 * i, 4 + 31 * j
                flat(a, a + 8.8, z, z + 27, "#9a6234", 4.0, "#8a562e")
                if (i + 2 * j) % 3 != 2:
                    colour = (RED, YELLOW, BLUE, GREEN, ORANGE, PINK)[(i * 2 + j + (mid > 0)) % 6]
                    tone = mix(colour, "#fff0d0", 0.25)
                    flat(a + 0.6, a + 8.2, z, z + 21, tone, 5.0, mix(tone, "#ffffff", 0.18))
                    flat(a + 3.0, a + 5.8, z + 13.5, z + 16, "#8a562e", 5.6)
                else:
                    x = a + 0.8
                    while x < a + 7.6:
                        w_ = rnd.uniform(0.9, 1.6)
                        flat(x, x + w_ * 0.92, z, z + rnd.uniform(17, 24), mix((RED, BLUE, YELLOW, GREEN, VIOLET)[rnd.randrange(5)], "#fff0d0", 0.22), 5.0, None, 1)
                        x += w_
        for k, colour in enumerate((RED, YELLOW, GREEN)):
            disc(mid - 8, 69.5 + 6 * k, 7.0 - 1.6 * k, mix(colour, "#fff0d0", 0.15), 5, 16, 0.55)
        disc(mid - 8, 86, 3.6, mix(RED, "#fff0d0", 0.15), 5)
        disc(mid + 7, 75, 9.5, mix(BLUE, "#fff0d0", 0.25), 5, 18)
        shape([(mid + 7 - 2.5, 75 - 1.5), (mid + 7 + 2.5, 75 - 1.5), (mid + 7 + 2.5, 75 + 1.5), (mid + 7 - 2.5, 75 + 1.5)], mix(YELLOW, "#fff0d0", 0.2), 5.5)
    for mid, z, kind in ((3, 62, 0), (-9, 70, 1), (43, 66, 1), (-51, 60, 0), (90, 60, 0)):  # pictures of children
        flat(mid - 4.2, mid + 4.2, z - 13, z + 13, "#d99a5c", 2.0)
        flat(mid - 3.6, mid + 3.6, z - 11, z + 11, "#ffffff", 2.6)
        if kind:
            for k in range(8):
                a = TAU * k / 8
                disc(mid + math.degrees(6.2 * math.cos(a) / R), z + 1 + 6.2 * math.sin(a), 1.4, "#ffb43a", 3.2, 6)
            disc(mid, z + 1, 4.4, "#ffcf4a", 3.4)
        else:  # a penguin
            disc(mid, z - 2.0, 6.0, "#3d4668", 3.2, 14, 1.25)
            disc(mid, z - 3.4, 4.0, "#ffffff", 3.4, 12, 1.3)
            for s in (-1, 1):
                disc(mid + s * 0.55, z + 2.4, 0.8, "#ffffff", 3.6, 8)
            disc(mid, z + 0.6, 1.2, ORANGE, 3.8, 6, 0.7)
    ship("FarRoom", h)


if __name__ == "__main__":
    shapes.reset()
    ship("Snowman", Heap().set(robot(), size=0.98))
    ship("Hatchling", Heap().set(robot(True), size=0.98))
    toys()
    railway()
    rug()
    gate()
    bows()
    domino()
    posts()
    plane()
    room()
    slide_paint.ramp("#ff9a4a", "#ffd23c", "#e86a3c", "#a8482c", bump=lambda p, n, c: slide_paint.mix(c, "#5ab0ff", 0.8 * slide_paint.smooth(1.08, 1.28, abs(p.x))))
    slide_paint.boost("#5a8fd8", "#2f4a8c", "#ffe14d", "#ffe9c0")
    slide_paint.merged(["Ramp"])
    shapes.export("slide/toys")
    slide_paint.count()
