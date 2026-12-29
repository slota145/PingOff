"""The arena on the carpet of a child's room (docs/references/kart_arenas.jpg, top right; all blocks are plain and smooth): a castle of wooden blocks in the middle, a flat
wooden railway round it that runs through a tunnel, open books as ramps, coloured blocks as the barrier and the giant room round it. The kit and the rules: kart_arena.py.
Usage: tools/blender/build.sh "kart_arena.py room" """
import math
import random

import numpy as np

from kart_arena import A, TAU, Arena, Heap, archway, ball, block, bow, lathe, lin, mix, polar, pyramid, ring, rise, rope, smooth, sweep, there, waves
from kart_soft import node

RED, YELLOW, GREEN, BLUE, ORANGE = "#ea5a50", "#fbc63e", "#5cb85a", "#4690df", "#ff9f48"
WOOD, WOOD_DARK, WOOD_LIGHT = "#dfab70", "#a9713f", "#f0cd98"
COLORS = (BLUE, YELLOW, RED, GREEN)
RAMPS = ((-36, RED, GREEN), (36, BLUE, ORANGE), (108, GREEN, YELLOW), (200, BLUE, RED))
TRACK = 26.0                    # the railway
TUNNEL = -118
FLOOR = -0.45                   # the wooden floor below the carpet
WEST, EAST, NORTH, SOUTH, TALL = -125.0, 125.0, -112.0, 130.0, 105.0
CELL = 1.5                      # one stitch of the pattern


# --- the carpet ---

PALE = [lin(c) for c in ("#8cc6e4", "#f0a59c", "#a5d69c", "#f4dc98")]
DIGITS = {"1": ".x.xx..x..x.xxx", "2": "xx...x.x.x..xxx", "3": "xx...x.x...xxx.", "5": "xxxx..xx...xxx.", "7": "xxx..x.x..x..x.", "4": "x.xx.xxxx..x..x"}
MARKS = (("2", -14, 40), ("5", 62, 37.5), ("7", 88, 18), ("3", 182, 38.5), ("1", 130, 21), ("4", -60, 39), ("7", -92, 37), ("5", 22, 20), ("3", -28, 20.5), ("2", 155, 41))


def pattern():
    """Cells of the carpet: a colour for each, big soft jigsaw spots and numbers."""
    cells = {}
    for i in range(-36, 36):
        for j in range(-36, 36):
            x, z = (i + 0.5) * CELL, (j + 0.5) * CELL
            q = [float(waves(x, z, 3.1 * k + 1, 6.5)) + (0.42 if k == 0 else 0) for k in range(4)]
            c = PALE[int(np.argmax(q))]
            cells[i, j] = c * (0.97 + 0.05 * ((i * 7 + j * 13) % 3))
    for digit, a, r in MARKS:
        x, z = polar(a, r)
        i0, j0 = round(x / CELL) - 1, round(z / CELL) - 2
        for i in range(-1, 4):
            for j in range(-1, 6):
                if (i, j) not in ((-1, -1), (3, -1), (-1, 5), (3, 5)):
                    cells[i0 + i, j0 + j] = PALE[0] * (0.97 + 0.03 * ((i + j) % 2))
        for k, q in enumerate(DIGITS[digit]):
            if q == "x":
                cells[i0 + k % 3, j0 + k // 3] = lin("#fff0b4")
    return cells


def carpet(arena):
    cells = pattern()
    bands = ((13.6, 14.4, "#f7e3a4"), (38.2, 39.0, "#f7e3a4"))

    def colour(x, z, y, n):
        return np.ones((len(x), 3))

    def sharp(x, z, corners):
        i, j = np.floor(x / CELL).astype(int), np.floor(z / CELL).astype(int)
        c = A([cells.get((a, b), PALE[0]) for a, b in zip(i, j)])
        r = np.hypot(x, z)
        blue = lin("#5fa6d4")
        c = np.where((r < 14)[:, None], c * 0.45 + blue * 0.55, c)
        for a, b, tone in bands:
            c = np.where(((r > a) & (r < b))[:, None], lin(tone), c)
        c = np.where((r > 45.0)[:, None], lin("#4a8fc4"), c)
        c = np.where((r > 49.6)[:, None], lin("#3a78ae"), c)
        return corners * c[:, None]
    lines = [ring(r, 96) for a, b, _ in bands for r in (a, b)] + [ring(45.0, 110), ring(49.6, 110)]
    arena.ground(lambda x, z: 0.0 * x, colour, lambda a: 50.6, lines, CELL, CELL, sharp, bent=9, square=True)
    edge = [(0.0, 0.0), (0.45, -0.12), (0.6, FLOOR)]
    arena.round(sweep(bow(50.6, 0, 360, 3.0), edge, lambda k, j: ("#4a8fc4", "#3a78ae", "#2c5f90")[j], ends=False))


def railway(arena):
    """Boards of wood that lie flat in the carpet, with two grooves; no obstacle at all."""
    n = 14
    cuts = [(-1.75, WOOD_DARK), (-1.60, WOOD), (-1.02, "#9c6b3e"), (-0.72, WOOD_LIGHT), (0.72, "#9c6b3e"), (1.02, WOOD), (1.60, WOOD_DARK), (1.75, None)]
    for k in range(n):
        a, b = TUNNEL + 360 / n * (k - 0.5), TUNNEL + 360 / n * (k + 0.5)
        tone = 0.96 + 0.06 * (k % 2)
        way = bow(TRACK, a + 0.03, b - 0.03, 1.9)
        arena.round(sweep(way, [(q, 0.045) for q, _ in cuts], lambda i, j: lin(cuts[j][1]) * tone, flat=True, ends=False))
        # the joint: a round tongue as on every wooden railway
        x, z = polar(a, TRACK)
        turn = math.radians(a) + math.pi / 2
        pts = [there(x, z, turn, 0.42 * math.sin(q), 0.75 + 0.42 * math.cos(q)) for q in np.linspace(-2.5, 2.5, 9)] + [there(x, z, turn, -0.2, 0.0), there(x, z, turn, 0.2, 0.0)]
        arena.set(Heap().faces([(p, -q, 0.055) for p, q in pts], [tuple(range(len(pts)))], ["#9c6b3e"] * len(pts), "paint_both", normals=[(0, 0, 1)] * len(pts)), (x * 1e-6, 0, z * 1e-6), part=int(x > 0) + 2 * int(z > 0))


def tunnel(arena):
    """A wooden bridge of the railway, wide enough for a kart with room on both sides."""
    x, z = polar(TUNNEL, TRACK)
    yaw = math.radians(TUNNEL + 90)
    half, inner, outer, foot = 5.4, 4.3, 5.4, 2.7
    h = Heap()
    for s in (-1, 1):
        h.set(archway((2 * half, outer - inner, foot), [(-2.5, 3.0, 2.0), (2.5, 3.0, 2.0)], WOOD, 8), (s * (inner + outer) / 2, 0, 0), math.pi / 2)
    n = 14
    v, f, c = [], [], []

    def quad(pts, tone):
        f.append(tuple(range(len(v), len(v) + 4)))
        v.extend(pts)
        c.extend([tone] * 4)
    for k in range(n):
        a, b = math.pi * k / n, math.pi * (k + 1) / n
        tone = mix(WOOD, WOOD_LIGHT, 0.25 + 0.6 * (k % 2)) * (0.86 + 0.14 * math.sin((a + b) / 2))
        for y0, y1 in ((-half, half),):
            p = lambda q, r, y: (r * math.cos(q), y, foot + r * 0.94 * math.sin(q))  # noqa: E731
            quad([p(a, outer, y0), p(a, outer, y1), p(b, outer, y1), p(b, outer, y0)], tone)
            quad([p(b, inner, y0), p(b, inner, y1), p(a, inner, y1), p(a, inner, y0)], lin(WOOD) * 0.62)
        for s in (-1, 1):
            q = [p(a, inner, s * half), p(a, outer, s * half), p(b, outer, s * half), p(b, inner, s * half)]
            quad(q if s < 0 else q[::-1], lin(WOOD_LIGHT) * 0.98)
    h.faces(v, f, A(c), "paint_both", flat=True, shade=0.2)
    # two hoops round it
    for y in (-half + 0.7, half - 0.7):
        for k in range(n):
            a, b = math.pi * k / n, math.pi * (k + 1) / n
            r = outer + 0.10
            pts = [(r * math.cos(q), y + e, foot + r * 0.94 * math.sin(q)) for q, e in ((a, -0.35), (a, 0.35), (b, 0.35), (b, -0.35))]
            h.faces(pts, [(0, 1, 2, 3)], [WOOD_DARK] * 4, "paint_both", flat=True, shade=0.2)
    arena.set(h, (x, 0, z), yaw)
    for s in (-1, 1):
        arena.box(*there(x, z, yaw, s * (inner + outer) / 2, 0), (outer - inner) / 2, half, yaw, 8.0, 0.4, "tunnel", 0.5)
    for v_ in (-3.5, 0, 3.5):
        arena.dark(*there(x, z, yaw, 0, v_), 4.0, 0.42)
    arena.passages.append([x, z, yaw, inner - 0.1, half])


# --- the castle ---

def tower(cube, roof, tall=5.2, side=3.7):
    h = block((side, side, side), cube, 0.22)
    h.set(lathe([(1.42, side), (1.46, side + 0.1), (1.46, side + tall - 0.1), (1.42, side + tall)], [WOOD, WOOD_LIGHT, WOOD_LIGHT, WOOD], 14))
    top = side + tall
    h.set(lathe([(0.2, top), (2.05, top), (2.05, top + 0.12), (0.06, top + 3.9)], [lin(roof) * 0.7, lin(roof) * 0.8, lin(roof), mix(roof, "#ffffff", 0.18)], 16))
    return h


def castle(arena):
    h = Heap()
    d = 6.9
    # corners: front, right, back, left (the whole castle stands on its corner, as in the picture)
    for (u, v), cube, roof in (((d, d), GREEN, YELLOW), ((d, -d), RED, YELLOW), ((-d, -d), GREEN, BLUE), ((-d, d), BLUE, RED)):
        h.set(tower(cube, roof), (u, 0, v))
    # the walls with their gates and battlements
    for turn, (u, v) in ((0, (0, d)), (math.pi / 2, (d, 0)), (math.pi, (0, -d)), (-math.pi / 2, (-d, 0))):
        h.set(archway((10.0, 2.1, 4.5), (4.0, 3.5), WOOD, 8), (u, 0, v), turn)
        for k in range(5):
            if k % 2 == 0 or k in (1, 3):
                w = Heap().set(block((1.15, 2.1, 1.15), WOOD_LIGHT, 0.1), ((k - 2) * 2.1, 4.5, 0))
                h.set(w, (u, 0, v), turn)
        for k in (-3.6, 3.6):  # the lines between the blocks
            h.set(Heap().faces([(k - 0.05, -1.07, 0), (k + 0.05, -1.07, 0), (k + 0.05, -1.07, 4.5), (k - 0.05, -1.07, 4.5)], [(0, 1, 2, 3)], [WOOD_DARK] * 4, "paint_both"), (u, 0, v), turn)
    # the great tower
    t = 0.0
    h.set(archway((6.6, 6.0, 5.2), (3.6, 3.7), RED, 10), (0, 0, 0), t)
    h.set(archway((6.2, 5.4, 4.6), (3.2, 3.2), BLUE, 10), (0, 5.2, 0), t)
    h.set(block((7.0, 6.2, 1.0), WOOD_LIGHT, 0.12), (0, 9.8, 0))
    for turn in (0, math.pi / 2):
        h.set(archway((4.9, 4.9, 5.4) if turn == 0 else (4.92, 4.92, 5.38), (2.0, 3.7), WOOD, 8), (0, 10.8, 0), turn)
    h.set(block((6.0, 6.0, 0.7), WOOD_LIGHT, 0.12), (0, 16.2, 0))
    h.set(pyramid((5.9, 5.9, 5.4), RED), (0, 16.9, 0))
    for (u, v), c, roof in (((-3.9, 2.0), GREEN, RED), ((3.9, -2.0), GREEN, RED)):  # two slimmer ones beside it
        h.set(tower(c, roof, 7.4, 2.7), (u, 0, v))
    turn = -math.pi / 4
    arena.set(h, (0, 0, 0), turn, part=4)
    arena.box(0, 0, 8.7, 8.7, turn, 21.0, 1.9, "castle", 0.5)
    arena.dark(0, 0, 11.5, 0.5)


# --- the books ---

def books(arena):
    for k, (angle, one, two) in enumerate(RAMPS):
        x, z = polar(angle, 32.1)
        yaw = math.radians(angle + 90)

        def surface(u, t, y):
            c = np.where((t < 0)[:, None], lin(one), lin(two))
            edge = np.maximum(smooth(3.4, 4.1, np.abs(u)), smooth(0.86, 1.0, np.abs(t)))
            c = c * (1 - 0.30 * edge)[:, None]
            return np.where((np.abs(t) < 0.10)[:, None], c * 0.80, c)

        def side(t, v):
            if v > 0.85:
                return lin(one if t < 0 else two) * 0.75
            return lin("#fff6e2") * (0.80 + 0.2 * (round(v * 10) % 2)) * (0.75 + 0.25 * v)
        arena.ramp(x, z, yaw, surface, side, wide=8.6, half=6.4, high=2.0, levels=(0, 0.2, 0.4, 0.6, 0.849, 0.851, 1))
        for s in (-1, 1):       # the pages between the covers
            for low in (0.16, 0.34, 0.52, 0.70):
                arena.ramp_line(k, low, low + 0.045, lambda t: "#cbb592", -0.80, 0.80, "paint_both", s)
            arena.ramp_line(k, 0.86, 1.0, lambda t: mix(one if t < 0 else two, "#000000", 0.35), -0.97, 0.97, "paint_both", s)
        for s, tone, other in ((-1, one, two), (1, two, one)):
            title = [(u, s * t) for u, t in ((-2.6, 0.22), (2.6, 0.22), (2.6, 0.30), (2.6, 0.36), (-2.6, 0.36), (-2.6, 0.30))]
            arena.on_ramp(k, title, "#fff0b8")
            # a round friendly dinosaur: body, head, tail, legs, eye
            m = 0.62
            for du, dt, ru, rt, c in ((0.0, 0.02, 1.35, 0.125, other), (1.35, -0.10, 0.75, 0.080, other), (-1.55, 0.08, 0.75, 0.045, other), (-0.6, 0.155, 0.33, 0.055, other), (0.6, 0.155, 0.33, 0.055, other),
                                      (0.0, 0.05, 0.75, 0.065, "#fff0b8"), (1.55, -0.115, 0.13, 0.020, "#38405c")):
                arena.on_ramp(k, [(s * (du + ru * math.cos(q)), s * (m + dt + rt * math.sin(q))) for q in np.linspace(0, TAU, 10, endpoint=False)], mix(c, "#ffffff", 0.18) if c == other else c, 0.05 if ru > 0.8 else 0.06 if ru > 0.2 else 0.08)


# --- things to hide behind ---

def house(arena, a):
    x, z = polar(a, 34.4)
    yaw = math.radians(a)
    h = Heap()
    for u, c in ((-2.15, WOOD), (2.15, WOOD_LIGHT)):
        h.set(block((2.1, 2.6, 1.35), c, 0.1), (u, 0, 0))
    h.set(archway((2.2, 2.6, 1.35), (1.2, 0.95), YELLOW, 6))
    h.set(pyramid((6.7, 3.1, 1.15), BLUE, (0, 0, 0)), (0, 1.35, 0))
    arena.set(h, (x, 0, z), yaw)
    arena.box(x, z, 3.4, 1.55, yaw, 2.3, 0.4, "house")


def pile(arena, a):
    """An arch, cubes and a wedge."""
    x, z = polar(a, 34.4)
    yaw = math.radians(a)
    h = archway((3.4, 2.0, 1.7), (1.8, 1.1), WOOD, 8)
    h.set(block((1.7, 1.7, 1.7), WOOD_LIGHT, 0.12), (-2.7, 0, 0.1), 0.12)
    h.set(block((1.7, 1.7, 1.7), WOOD, 0.12), (2.75, 0, -0.1), -0.1)
    h.set(block((1.35, 1.35, 1.35), WOOD_LIGHT, 0.1), (0.1, 1.7, 0), 0.4)
    h.set(block((1.15, 1.15, 1.15), RED, 0.1), (1.9, 0, 1.0), 0.25)
    arena.set(h, (x, 0, z), yaw)
    arena.box(x, z, 3.75, 1.6, yaw, 1.9, 0.5, "pile")


def toybox(arena, a):
    """An open wooden box full of balls."""
    x, z = polar(a, 34.4)
    yaw = math.radians(a)
    w, d, t = 6.4, 3.1, 1.75
    h = Heap()
    for s in (-1, 1):
        h.set(block((w, 0.3, t), WOOD, 0.07), (0, 0, s * (d / 2 - 0.15)))
        h.set(block((0.3, d - 0.6, t), WOOD_LIGHT, 0.07), (s * (w / 2 - 0.15), 0, 0))
        for q in (0,):  # the dark handles
            pts = [(q + 0.75 * math.cos(e), -s * (d / 2 + 0.012), 1.2 + 0.2 * math.sin(e)) for e in np.linspace(0, TAU, 10, endpoint=False)]
            h.faces(pts, [tuple(range(10)) if s > 0 else tuple(range(9, -1, -1))], ["#7a4c2a"] * 10, "paint_both", flat=True)
    h.set(Heap().faces([(-w / 2 + 0.2, -d / 2 + 0.2, 1.0), (w / 2 - 0.2, -d / 2 + 0.2, 1.0), (w / 2 - 0.2, d / 2 - 0.2, 1.0), (-w / 2 + 0.2, d / 2 - 0.2, 1.0)], [(0, 1, 2, 3)], ["#8a5a34"] * 4, "paint_both"))
    for k, (u, v, r, c) in enumerate(((-2.2, 0.3, 0.75, RED), (-0.9, -0.4, 0.8, YELLOW), (0.5, 0.35, 0.8, BLUE), (1.8, -0.35, 0.78, GREEN), (2.4, 0.6, 0.6, ORANGE), (-1.5, -0.6, 0.5, BLUE))):
        h.pieces(ball((u, -v, 1.38), (r, r, r), c, None, 10, 7))
    arena.set(h, (x, 0, z), yaw)
    arena.box(x, z, w / 2, d / 2, yaw, 1.9, 0.2, "toybox")


def wall(arena, a):
    """A low wall of coloured blocks with battlements."""
    x, z = polar(a, 34.4)
    yaw = math.radians(a)
    h = Heap()
    for k, (u, c) in enumerate(((-2.5, GREEN), (0, YELLOW), (2.5, BLUE))):
        h.set(block((2.45, 2.0, 1.25), c, 0.14), (u, 0, 0))
        h.set(block((1.2, 2.0, 0.65), WOOD_LIGHT, 0.1), (u, 1.25, 0))
    arena.set(h, (x, 0, z), yaw)
    arena.box(x, z, 3.75, 1.0, yaw, 1.8, 0.3, "wall")


# --- round it ---

def barrier(arena):
    n = 56
    high, thick = 1.75, 2.1
    for k in range(n):
        a = 360 * (k + 0.5) / n
        long = 2 * math.pi * 46 / n - 0.10
        x, z = polar(a, 46.06 + thick / 2)
        arena.set(block((long, thick, high), COLORS[(k + k // 9) % 4], 0.20, 0.34, 0.74), (x, 0, z), math.radians(a))
        arena.dark(*polar(a, 46.2), 2.3, 0.38)
        arena.dark(*polar(a, 48.4), 2.3, 0.34)


def cart():
    """A wooden cart full of blocks."""
    h = Heap()
    w, d, t = 34, 18, 9
    for s in (-1, 1):
        for k in range(2):
            h.set(block((w, 1.6, 4.4), (WOOD, WOOD_LIGHT)[k], 0.4), (0, 5 + 4.6 * k, s * d / 2))
            h.set(block((1.6, d, 4.4), (WOOD_LIGHT, WOOD)[k], 0.4), (s * w / 2, 5 + 4.6 * k, 0))
    h.set(block((w, d, 1.6), WOOD_DARK, 0.4), (0, 4.2, 0))
    for s in (-1, 1):
        for u in (-11, 11):
            wheel = lathe([(0.0, -1.3), (4.6, -1.3), (5.0, -0.8), (5.0, 0.8), (4.6, 1.3), (1.7, 1.3), (1.6, 1.7), (0.0, 1.7)], [lin(BLUE) * 0.7, lin(BLUE) * 0.8, BLUE, BLUE, mix(BLUE, "#ffffff", 0.2), BLUE, YELLOW, YELLOW], 18)
            h.set(wheel, (u, 5.0, s * (d / 2 + 2.4)), 0 if s > 0 else math.pi, tilt=math.pi / 2)
    rnd = random.Random(5)
    for k in range(12):
        s = rnd.uniform(6.5, 8.5)
        h.set(block((s, s, s), (GREEN, BLUE, RED, YELLOW, WOOD_LIGHT)[k % 5], 0.5), ((k % 4 - 1.5) * 8.2, 7.5 + 5.5 * (k // 4), ((k // 4) % 2 - 0.5) * 7 + rnd.uniform(-1, 1)), rnd.uniform(-0.5, 0.5))
    h.set(rope_bar((w / 2, 0, 6), (w / 2 + 20, 0, 1.4), 0.9))
    return h


def rope_bar(a, b, r, color=WOOD_DARK):
    return Heap().pieces(rope([a, (A(a, float) + A(b)) / 2, b], r, color, 3, 6, (0, 1, 0)))


def shelf():
    """The tall shelf with books, a box and the pyramid of rings."""
    h = Heap()
    w, d, t = 62, 20, 84
    for u in (-w / 2, 0, w / 2):
        h.set(block((2.4, d, t), WOOD, 0.4), (u, 0, 0))
    for y in (0, 27, 54, 81.6):
        h.set(block((w, d, 2.4), WOOD_LIGHT, 0.4), (0, y, 0))
    h.set(Heap().faces([(-w / 2, d / 2 - 1, 0), (w / 2, d / 2 - 1, 0), (w / 2, d / 2 - 1, t), (-w / 2, d / 2 - 1, t)], [(0, 1, 2, 3)], [WOOD_DARK] * 4, "paint_both"))
    for u, y, c in ((-15.5, 2.4, WOOD_LIGHT), (15.5, 2.4, BLUE), (15.5, 29.4, YELLOW)):
        h.set(block((26, 16, 19), c, 0.8), (u, y, 1.5))
        pts = [(u + 5 * math.cos(e), -9.6, y + 13 + 1.8 * math.sin(e)) for e in np.linspace(0, TAU, 12, endpoint=False)]
        h.faces(pts, [tuple(range(12))], [lin(c) * 0.45] * 12, "paint_both", flat=True)
    for k, (wide, tall, c) in enumerate(((4, 18, RED), (3.4, 20, GREEN), (4.4, 17, ORANGE), (3.6, 21, BLUE), (4, 18.5, YELLOW), (3.6, 20, RED))):
        h.set(block((wide - 0.3, 14, tall), c, 0.4), (-27 + 4.1 * k, 29.4 + (0 if k < 9 else 0), 0))
    y = 56.4
    for r, c in ((9.5, BLUE), (8.2, GREEN), (6.9, YELLOW), (5.6, ORANGE), (4.3, RED)):
        h.set(lathe([(r * 0.7, 0), (r, 1.0), (r, 2.8), (r * 0.7, 3.8)], [lin(c) * 0.8, c, c, mix(c, "#ffffff", 0.2)], 16), (-15, y, 0))
        y += 3.8
    h.pieces(ball((-15, 0, y + 1.8), (2.6, 2.6, 2.6), RED, None, 12, 8))
    for k, (wide, tall, c) in enumerate(((4, 17, GREEN), (3.4, 19, YELLOW), (4.4, 16, BLUE), (3.6, 20, RED))):
        h.set(block((wide - 0.3, 14, tall), c, 0.4), (8 + 4.1 * k, 56.4, 0))
    return h


def room(arena):
    """Floor, walls, the window with the curtains; what is on the walls has its own light."""
    v, f, c = [], [], []
    rnd = random.Random(4)
    wide = 9.0
    n = int((SOUTH - NORTH) / wide) + 1
    for k in range(n):
        z0, z1 = NORTH + wide * k, min(SOUTH, NORTH + wide * (k + 1))
        cuts = [WEST] + sorted(rnd.uniform(WEST + 20, EAST - 20) for _ in range(3)) + [EAST]
        for a, b in zip(cuts, cuts[1:]):
            tone = mix("#ecbd86", "#d39c62", rnd.random())
            if math.hypot(min(max(0, a), b), min(max(0, z0), z1)) < 44 and max(math.hypot(p, q) for p in (a, b) for q in (z0, z1)) < 49:
                continue
            m = max(1, round((b - a) / 30))
            for i in range(m):
                p, q = a + (b - a) * i / m, a + (b - a) * (i + 1) / m
                base = len(v)
                g = 0.10
                v += [(p + g * (i == 0), -z0 - g, FLOOR), (q - g * (i == m - 1), -z0 - g, FLOOR), (q - g * (i == m - 1), -z1 + g, FLOOR), (p + g * (i == 0), -z1 + g, FLOOR)]
                c += [tone * float(1 - 0.35 * arena.shadow(x, y)) for x, y in ((p, z0), (q, z0), (q, z1), (p, z1))]
                f.append((base + 3, base + 2, base + 1, base))
    arena.round(Heap().faces(v, f, A(c), "paint_both", normals=[(0, 0, 1)] * len(v)))
    arena.round(Heap().faces([(WEST, -NORTH, FLOOR - 0.12), (EAST, -NORTH, FLOOR - 0.12), (EAST, -SOUTH, FLOOR - 0.12), (WEST, -SOUTH, FLOOR - 0.12)], [(0, 1, 2, 3)], ["#a8713f"] * 4, "paint_both", normals=[(0, 0, 1)] * 4))
    h = Heap()

    def face(p, colors):
        h.faces([(x, -z, y) for x, y, z in p], [tuple(range(len(p)))], colors if isinstance(colors, list) else [colors] * len(p), "glowfar")
    corners = [(WEST, NORTH), (EAST, NORTH), (EAST, SOUTH), (WEST, SOUTH)]
    for k in range(4):
        (ax, az), (bx, bz) = corners[k], corners[(k + 1) % 4]
        m = 6
        for i in range(m):
            for y0, y1 in ((0, 40), (40, TALL)):
                pts, tones = [], []
                for t, y in ((i / m, y0), ((i + 1) / m, y0), ((i + 1) / m, y1), (i / m, y1)):
                    pts.append((ax + (bx - ax) * t, y + FLOOR, az + (bz - az) * t))
                    tones.append(mix(mix("#bfe6dc", "#96cfc8", y / TALL), "#7ab8b4", 0.5 * float(1 - smooth(0, 0.2, min(t, 1 - t)))))
                face(pts, tones)
        nx, nz = -(bz - az), bx - ax
        q = math.hypot(nx, nz)
        nx, nz = nx / q, nz / q
        for y0, y1, off, tone in ((0, 11, 1.2, "#fffaf0"), (11, 12.4, 1.0, "#d8dcd4")):
            face([(ax + nx * off, y0 + FLOOR, az + nz * off), (bx + nx * off, y0 + FLOOR, bz + nz * off), (bx + nx * off, y1, bz + nz * off), (ax + nx * off, y1, az + nz * off)], tone)
    face([(WEST, TALL, NORTH), (EAST, TALL, NORTH), (EAST, TALL, SOUTH), (WEST, TALL, SOUTH)], "#f3f6ee")
    # the window on the left in the back wall, the light falls in
    x0, x1, y0, y1 = -112, -52, 34, 92
    z = NORTH + 1.5
    face([(x0 - 4, y0 - 4, z), (x1 + 4, y0 - 4, z), (x1 + 4, y1 + 4, z), (x0 - 4, y1 + 4, z)], "#fffdf4")
    face([(x0, y0, z + 0.4), (x1, y0, z + 0.4), (x1, y1, z + 0.4), (x0, y1, z + 0.4)], ["#fff3c8", "#fff3c8", "#bfe6fa", "#bfe6fa"])
    for a, b, p, q in (((x0 + x1) / 2 - 1.3, (x0 + x1) / 2 + 1.3, y0, y1), (x0, x1, 62, 64.6)):
        face([(a, p, z + 0.8), (b, p, z + 0.8), (b, q, z + 0.8), (a, q, z + 0.8)], "#fffdf4")
    for u0, u1 in ((x0 - 14, x0 + 6), (x1 - 6, x1 + 15)):  # curtains with yellow spots
        m = 10
        for i in range(m):
            a, b = u0 + (u1 - u0) * i / m, u0 + (u1 - u0) * (i + 1) / m
            tone = [mix("#f7a066", "#e8804c", 0.5 + 0.5 * math.sin(q * 2.1)) for q in (i, i + 1)]
            face([(a, 14, z + 3 + math.sin(i * 2.1)), (b, 14, z + 3 + math.sin(i * 2.1 + 2.1)), (b, 100, z + 3 + math.sin(i * 2.1 + 2.1)), (a, 100, z + 3 + math.sin(i * 2.1))], [tone[0], tone[1], tone[1], tone[0]])
        for k in range(12):
            cx, cy = u0 + 3 + (k % 3) * (u1 - u0 - 6) / 2, 20 + 6.3 * k
            face([(cx + 1.6 * math.cos(e), cy + 1.6 * math.sin(e), z + 4.4) for e in np.linspace(0, TAU, 7, endpoint=False)], "#ffd97a")
    face([(x0 - 20, 99, z + 5), (x1 + 20, 99, z + 5), (x1 + 20, 102, z + 5), (x0 - 20, 102, z + 5)], WOOD_DARK)
    # pictures on the other walls
    for wx, wz, turn, cx, cy, w, t, tone, mark in ((EAST, 0, -1, 40, 66, 44, 34, "#fff7e2", BLUE), (EAST, 0, -1, -40, 60, 34, 42, "#fff7e2", GREEN), (0, SOUTH, 0, -50, 64, 46, 36, "#eafaf2", ORANGE), (0, SOUTH, 0, 40, 60, 36, 46, "#fff2ea", RED), (WEST, 0, 1, 30, 64, 46, 36, "#fff7e2", RED)):
        def at(u, y, off):
            return (cx + u, cy + y, SOUTH - off) if turn == 0 else (wx + turn * off, cy + y, cx + u)
        for grow, off, col in ((2.6, 0.8, WOOD_DARK), (0, 1.2, tone)):
            face([at(su * (w / 2 + grow), sy * (t / 2 + grow), off) for su, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], col)
        r = min(w, t) * 0.27
        face([at(-r * 0.4 + r * 1.3 * math.cos(e), r * 0.8 * math.sin(e), 1.6) for e in np.linspace(0, TAU, 14, endpoint=False)], mark)  # a fish
        face([at(r * 0.7, 0, 1.7), at(r * 1.7, -r * 0.7, 1.7), at(r * 1.7, r * 0.7, 1.7)], mark)
        face([at(-r * 1.1 + r * 0.14 * math.cos(e), r * 0.25 + r * 0.14 * math.sin(e), 1.8) for e in np.linspace(0, TAU, 8, endpoint=False)], "#38405c")
    arena.shine.set(h)


def surroundings(arena):
    arena.set(cart(), (-84, FLOOR, -66), 0.42)
    arena.set(shelf(), (88, FLOOR, -96), -0.32)
    for x, z, turn, s, c, kind in ((62, -62, 0.3, 10, BLUE, 0), (74, -50, 0.9, 9, YELLOW, 0), (74.3, -50, 0.4, 9, GREEN, 9), (-58, 44, 0.4, 10, GREEN, 0), (-42, 62, 0.8, 11, RED, 1), (64, 40, -0.3, 11, YELLOW, 0), (46, 64, 0.5, 11, GREEN, 1), (-80, 10, 0.2, 11, RED, 0), (-92, 22, 0.7, 10, YELLOW, 0),
                                   (88, 6, 0.5, 12, BLUE, 1), (0, 88, 0.3, 12, BLUE, 0), (-14, 92, 0.9, 11, YELLOW, 0)):
        one = pyramid((s * 1.3, s, s * 0.7), c, ridge=True) if kind == 1 else block((s, s, s), c, 0.6)
        arena.set(one, (x, FLOOR + (kind if kind == 9 else 0), z), turn)
        if kind != 9:
            arena.dark(x, z, s * 0.95, 0.6)
    # two balloons on strings and a spinning top
    for k, (x, z, c, y) in enumerate(((-66, -30, RED, 26), (-72, -24, YELLOW, 31), (76, 60, BLUE, 28), (82, 66, GREEN, 33))):
        h = Heap().pieces(ball((0, 0, y), (6, 6, 7.2), c, None, 14, 10), ball((-2.2, -4.6, y + 3), (1.0, 0.5, 1.6), "#ffffff", None, 7, 5))
        h.set(lathe([(1.0, y - 8.0), (0.3, y - 7.0)], [c, c], 8))
        h.pieces(rope([(0, 0, y - 7.6), (0.7, 0, y / 2), (0, 0, 0.4)], 0.18, "#8a6a5a", 5, 4, (0, 1, 0)))
        node("SwayBalloon%d" % k, h, (x, FLOOR, z))
        arena.dark(x, z, 4, 0.3)
    top = lathe([(0.1, 0.0), (0.5, 0.8), (3.0, 3.4), (6.2, 6.0), (6.6, 7.0), (6.0, 8.2), (2.4, 10.4), (0.8, 11.2), (0.7, 15.0), (1.5, 15.4), (1.4, 17.0), (0.0, 17.4)],
                lambda a, k: ([WOOD_DARK, WOOD_DARK, lin(RED) * 0.8, RED, YELLOW, YELLOW, BLUE, WOOD_LIGHT, WOOD_LIGHT, RED, RED, RED][k] if (k not in (3, 4, 5) or int(a / TAU * 16) % 4 < 2) else GREEN), 16)
    node("SpinTop", top, (66, FLOOR, 18))
    arena.dark(66, 18, 5, 0.5)


def build():
    arena = Arena("room")
    castle(arena)
    tunnel(arena)
    books(arena)
    house(arena, -78)
    pile(arena, 72)
    toybox(arena, 146)
    wall(arena, 0)
    barrier(arena)
    railway(arena)
    surroundings(arena)
    carpet(arena)
    room(arena)
    arena.places(18, prizes=(0, 2))
    arena.save({"sky": {"top": "#96cfc8", "horizon": "#bfe6dc", "ground": "#d9b080"}, "sun": {"color": "#fff0d2", "energy": 0.62, "yaw": -0.7, "pitch": -0.95},
                "ambient": {"color": "#f2e8e6", "energy": 0.78}, "dust": "#f3dfb4", "road": "carpet", "spin": {"SpinTop": 6.0}})
