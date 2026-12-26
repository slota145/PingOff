"""The shipwreck (docs/references/island_1.jpg): a wooden ship stuck in the ice, with a crow's nest, a torn sail and a pirate flag.
The ship is modelled lying straight (x = from the stern to the bow, y = away from the player, z = up from the keel) and then leans."""
import math

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

from place_base import Land, beam, blob, box, ease, glow, material, tube, turned
from shapes import _object, crystal

LONG = 6.0
SX, SZ = -0.35, -1.25  # the middle of the ship on the snow
YAW, PITCH, ROLL = 0.20, -0.15, 0.10
SIZE = 1.12
DECKS = (1.62, 0.98, 1.60)  # stern, waist, foredeck
STEPS = (0.27, 0.66)  # where the decks change


def smooth(a, b, x):
    return float(ease((x - a) / (b - a)))


def half(t):
    """Half of the width at t = 0 (stern) .. 1 (bow)."""
    return (0.86 + 0.26 * math.sin(min(1.0, t / 0.55) * math.pi / 2)) * (1 - smooth(0.52, 1.04, t) ** 1.5 * 0.97)


def keel(t):
    return 0.24 * (1 - smooth(0.0, 0.25, t)) + 1.15 * max(0.0, (t - 0.72) / 0.28) ** 2.3


def rail(t):
    """The upper edge: high at the stern and at the bow, low in the middle."""
    return 1.36 + 0.68 * (1 - smooth(STEPS[0] - 0.03, STEPS[0] + 0.05, t)) + 0.60 * smooth(STEPS[1] - 0.07, STEPS[1] + 0.02, t) + 0.42 * max(0.0, t - 0.66) / 0.34


def hull(t, v, side, off=0.0):
    """A point of the hull: v = 0 at the keel .. 1 at the rail, side = -1 (to the player) or 1; off = so far outside."""
    k, s = keel(t), rail(t)
    y = half(t) * (1 - (1 - v) ** 2.1) ** 0.62 * (1 - 0.10 * smooth(0.6, 1.0, v))
    lean = 0.42 * max(0.0, (t - 0.8) / 0.2) * v  # the stem leans forward
    return ((t - 0.5) * LONG + lean, side * (y + off), k + (s - k) * v)


def build():
    land = Land("wreck", fence_open=[(0.0, -4.6, 2.6)])
    w1, w2, w3 = material("hull1", "#a8683a", 0.8), material("hull2", "#8f5530", 0.8), material("hull3", "#b97845", 0.8)
    trim, deck, deck2 = material("trim", "#c98a50", 0.8), material("deck", "#c08a58", 0.85), material("deck2", "#ae7848", 0.85)
    dark, wood, rope = material("dark", "#2c2430", 0.7), material("mast", "#8a5230", 0.8), land.rope
    before = set(bpy.data.objects)

    # planks: every row of the hull has its own brown
    along, rows = 26, 9
    for side in (-1, 1):
        verts = [hull(i / along, j / rows, side) for j in range(rows + 1) for i in range(along + 1)]
        faces, colors = [], []
        for j in range(rows):
            for i in range(along):
                a = j * (along + 1) + i
                q = (a, a + 1, a + along + 2, a + along + 1)
                faces.append(q if side < 0 else q[::-1])
                colors.append((j + (i // 7 if j % 3 == 1 else 0)) % 3)
        o = _object("hull", verts, faces, w1)
        o.data.materials.append(w2)
        o.data.materials.append(w3)
        for p, c in zip(o.data.polygons, colors):
            p.material_index = c
        # inside of the rail
        def deck_at(t):
            return DECKS[0] if t < STEPS[0] else DECKS[1] if t < STEPS[1] else DECKS[2] + 0.5 * max(0.0, t - 0.8)
        inner = []
        ts = np.linspace(0.01, 0.97, 34)
        for t in ts:
            x, y, z = hull(t, 1.0, side)
            y = side * max(0.02, abs(y) - 0.10)
            inner += [(x, y, z), (x, y, deck_at(t) - 0.05)]
        n = len(ts)
        _object("inside", inner, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)], w2)
        # the thick edge, and two belts of planks outside
        points = []
        for t in np.linspace(0.0, 1.0, 30):
            x, y, z = hull(t, 1.0, side)
            points.append((x, side * max(0.0, abs(y) - 0.05), z + 0.02))
        tube("edge", points, 0.085, trim, around=6, steps=1)
        for v, r in ((0.80, 0.045), (0.55, 0.04)):
            tube("belt", [hull(t, v, side, 0.01) for t in np.linspace(0.0, 0.985, 20)], r, w2 if v > 0.6 else trim, around=5, steps=1)
    # the stern: a flat wall with windows
    ring = [hull(0, j / rows, -1) for j in range(rows + 1)] + [hull(0, j / rows, 1) for j in reversed(range(rows + 1))]
    _object("transom", ring, [tuple(range(len(ring)))[::-1]], w3)
    x0 = -LONG / 2
    beam((x0 - 0.02, -0.78, 2.05), (x0 - 0.02, 0.78, 2.05), 0.09, trim, 6)
    beam((x0 - 0.02, -0.78, 1.45), (x0 - 0.02, 0.78, 1.45), 0.06, trim, 6)
    for y in (-0.45, 0.0, 0.45):
        box((x0 - 0.02, y, 1.74), (0.08, 0.32, 0.36), trim)
        box((x0 - 0.05, y, 1.74), (0.06, 0.21, 0.25), dark, bevel=0)
    box((x0 - 0.16, 0, 0.62), (0.34, 0.12, 1.2), w2, bevel=0.03)  # the rudder
    tube("stem", [hull(1.0, v, -1) for v in np.linspace(0.0, 1.0, 8)], 0.10, trim, around=6, steps=1)

    # decks of planks across the ship
    def level(t0, t1, z, rise=0.0):
        n = max(3, int((t1 - t0) * LONG / 0.24))
        for k in range(n):
            a, b = t0 + (t1 - t0) * k / n, t0 + (t1 - t0) * (k + 1) / n
            pts = []
            for t in (a, b):
                h = z + rise * max(0.0, t - 0.8)
                x = hull(t, 1.0, 1)[0]
                y = max(0.03, abs(hull(t, 1.0, 1)[1]) - 0.08)
                pts += [(x, -y, h), (x, y, h)]
            _object("plank", pts, [(0, 2, 3, 1)], deck if k % 2 else deck2)
    level(0.005, STEPS[0], DECKS[0])
    level(STEPS[0], STEPS[1], DECKS[1])
    level(STEPS[1], 0.985, DECKS[2], 0.5)
    for t, z in ((STEPS[0], DECKS[0]), (STEPS[1], DECKS[2])):  # walls between the decks, with little doors
        x, y = (t - 0.5) * LONG, half(t) * 0.90 - 0.08
        box((x, 0, (z + DECKS[1]) / 2), (0.08, 2 * y, z - DECKS[1]), w3, bevel=0)
        out = 0.06 if t < 0.5 else -0.06
        box((x + out, 0.1, DECKS[1] + 0.29), (0.06, 0.50, 0.54), trim, bevel=0.02)
        box((x + out * 1.5, 0.1, DECKS[1] + 0.28), (0.05, 0.38, 0.44), dark, bevel=0)
        beam((x, -y, z + 0.02), (x, y, z + 0.02), 0.06, trim, 6)

    # portholes and the round hole of the ice
    for t, v, r in ((0.10, 0.74, 0.0), (0.21, 0.74, 0.0), (0.30, 0.66, 0.16), (0.39, 0.70, 0.16), (0.83, 0.72, 0.20)):
        for side in (-1, 1):
            p = np.array(hull(t, v, side))
            d = np.array(hull(t + 0.02, v, side)) - np.array(hull(t - 0.02, v, side))
            e = np.array(hull(t, v + 0.03, side)) - np.array(hull(t, v - 0.03, side))
            m = np.cross(d, e)
            m = m / np.linalg.norm(m) * (1 if np.cross(d, e)[1] * side > 0 else -1)
            turn = Vector(m).to_track_quat("Z", "Y").to_matrix().to_4x4()
            if r:
                parts = [turned("port", [(r * 1.35, -0.06), (r * 1.35, 0.05), (r, 0.06), (r, -0.02), (0.01, -0.02)], (0, 0, 0), trim, 14),
                         turned("glass", [(r, -0.03), (r, 0.012), (0.01, 0.015)], (0, 0, 0), dark, 12)]
            else:
                parts = [box((0, 0, 0), (0.34, 0.40, 0.10), trim), box((0, 0, 0.04), (0.22, 0.28, 0.06), dark, bevel=0)]
            for o in parts:
                o.data.transform(Matrix.Translation(p) @ turn)
    # somebody lives in the big hole: broken planks round it, and two eyes
    p = np.array(hull(0.51, 0.52, -1, 0.0))
    d, e = np.array(hull(0.55, 0.52, -1)) - p, np.array(hull(0.51, 0.62, -1)) - p
    d, e = d / np.linalg.norm(d), e / np.linalg.norm(e)
    m = np.cross(d, e)
    m = m / np.linalg.norm(m) * (-1 if m[1] > 0 else 1)
    rng = np.random.default_rng(3)
    n = 15
    edge = [p + m * 0.035 + (d * math.cos(2 * math.pi * k / n) * 1.15 + e * math.sin(2 * math.pi * k / n)) * (0.34 if k % 2 else 0.25) * rng.uniform(0.9, 1.1) for k in range(n)]
    _object("hole", [tuple(q) for q in edge], [tuple(range(n))], dark)
    for k in range(0, n, 2):
        a = 2 * math.pi * k / n
        o = d * math.cos(a) * 1.15 + e * math.sin(a)
        s = -d * math.sin(a) + e * math.cos(a)
        _object("splinter", [tuple(p + m * 0.05 + o * 0.40 - s * 0.07), tuple(p + m * 0.05 + o * 0.40 + s * 0.07), tuple(p + m * 0.07 + o * 0.20)], [(0, 1, 2)], w3)
    for s in (-1, 1):
        blob("eye", (0.05, 0.05, 0.06), tuple(p + m * 0.05 + d * 0.085 * s), glow("wreck_eye", "#fff3b0", 0.9), around=8, rings=6)

    # the bowsprit, the mast with the crow's nest, the yard
    tip = np.array((LONG / 2 + 1.55, 0.0, 3.25))
    root = np.array((LONG / 2 - 0.45, 0.0, 2.08))
    beam(tuple(root), tuple(tip), 0.10, wood, 8, end=0.065)
    for t in (0.42, 0.88):
        q = root + (tip - root) * t
        tube("wrap", [tuple(q + np.array((0.0, 0.11 * math.cos(a), 0.11 * math.sin(a)))) for a in np.linspace(0, 2 * math.pi, 7, endpoint=False)], 0.035, rope, around=4, steps=1, closed=True)
    mx, high = 0.02 * LONG, 5.05
    beam((mx, 0, 0.6), (mx, 0, high + 0.75), 0.15, wood, 10, end=0.075)
    turned("foot", [(0.26, 0), (0.24, 0.16), (0.17, 0.18)], (mx, 0, DECKS[1]), trim, 12)
    nest = high - 0.95
    turned("nest", [(0.20, nest - 0.22), (0.46, nest - 0.05), (0.50, nest + 0.16), (0.56, nest + 0.42), (0.49, nest + 0.42), (0.44, nest + 0.02), (0.01, nest + 0.02)], (mx, 0, 0), w3, 16)
    for h, r in ((nest + 0.41, 0.545), (nest + 0.06, 0.50)):
        tube("hoop", [(mx + r * math.cos(a), r * math.sin(a), h) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)], 0.04, trim, around=5, steps=1, closed=True)
    for k in range(12):
        a = 2 * math.pi * k / 12
        beam((mx + 0.49 * math.cos(a), 0.49 * math.sin(a), nest + 0.02), (mx + 0.555 * math.cos(a), 0.555 * math.sin(a), nest + 0.41), 0.022, w2, 4)

    # the yard is turned so that the sail looks to the player; the sail hangs in front of the mast
    ya = np.array((mx - 1.30, -0.42, 3.22))
    yb = np.array((mx + 1.30, -0.10, 3.86))
    beam(tuple(ya), tuple(yb), 0.075, wood, 8)
    for t in (0.05, 0.28, 0.72, 0.95):
        q = ya + (yb - ya) * t
        tube("tie", [tuple(q + np.array((0.0, 0.09 * math.cos(a), 0.09 * math.sin(a)))) for a in np.linspace(0, 2 * math.pi, 7, endpoint=False)], 0.03, rope, around=4, steps=1, closed=True)
    # ropes: from the mast to the bow and to the stern, and a ladder of rope
    top = (mx, 0, nest - 0.15)
    for end, sag in (((LONG / 2 - 0.1, 0, 2.2), 0.25), (tuple(root + (tip - root) * 0.88), 0.2), ((-LONG / 2 + 0.1, 0.6, 2.05), 0.1), (tuple(yb), 0.0), (tuple(ya), 0.0)):
        tube("line", [tuple(np.array(top) + (np.array(end) - np.array(top)) * t - np.array((0, 0, 4 * sag * t * (1 - t)))) for t in np.linspace(0, 1, 7)], 0.022, rope, around=4, steps=1)
    for k in range(3):  # loose ends at the bowsprit
        q = root + (tip - root) * (0.45 + 0.17 * k)
        tube("loose", [tuple(q), tuple(q + np.array((0.05, -0.08, -0.30))), tuple(q + np.array((0.16, -0.02, -0.55 - 0.12 * (k % 2))))], 0.02, rope, around=4, steps=2)
    foot_a, foot_b = np.array((mx - 1.25, 0.62, 1.40)), np.array((mx - 0.62, 0.86, 1.40))
    end_a, end_b = np.array((mx - 0.20, 0.10, nest - 0.1)), np.array((mx - 0.02, 0.16, nest - 0.1))
    for a, b in ((foot_a, end_a), (foot_b, end_b), ((foot_a + foot_b) / 2, (end_a + end_b) / 2)):
        beam(tuple(a), tuple(b), 0.022, rope, 4)
    for k in range(1, 9):
        t = k / 9.5
        beam(tuple(foot_a + (end_a - foot_a) * t), tuple(foot_b + (end_b - foot_b) * t), 0.022, rope, 4)

    # a plank for the brave, sticking out over the edge of the foredeck
    plank_x = (0.755 - 0.5) * LONG
    box((plank_x, -1.30, 2.18), (0.42, 1.90, 0.07), deck, bevel=0.02)
    for y in (-0.66, -1.4, -2.05):
        box((plank_x, y, 2.225), (0.44, 0.06, 0.03), w2, bevel=0)
    # the anchor at the bow
    iron = material("iron", "#5b6472", 0.6)
    p = np.array(hull(0.90, 0.80, -1, 0.10))
    beam(tuple(p), tuple(p - np.array((0, 0, 0.62))), 0.04, iron, 6)
    tube("fluke", [tuple(p + np.array((0.26 * math.cos(a), -0.02, -0.42 + 0.24 * math.sin(a)))) for a in np.linspace(math.pi * 1.05, math.pi * 1.95, 7)], 0.045, iron, around=5, steps=1)
    beam(tuple(p + np.array((-0.15, 0, -0.10))), tuple(p + np.array((0.15, 0, -0.10))), 0.032, iron, 5)
    # snow on what lies flat
    blob("snow", (0.62, 0.42, 0.10), (-LONG / 2 + 0.50, 0.38, DECKS[0] + 0.02), land.snow, around=12, rings=5)
    blob("snow", (0.50, 0.30, 0.10), (0.72, 0.45, DECKS[1] + 0.02), land.snow, around=12, rings=5)
    # posts for the steering wheel
    wheel_at = (-LONG / 2 + 1.22, 0.02, DECKS[0] + 0.62)
    box((wheel_at[0] + 0.16, wheel_at[1], DECKS[0] + 0.32), (0.12, 0.22, 0.64), w2)
    ship = [o for o in bpy.data.objects if o not in before]

    # moving parts: the wheel, the sail, the flag
    before2 = set(bpy.data.objects)
    wheel = [tube("rim", [(wheel_at[0], wheel_at[1] + 0.27 * math.cos(a), wheel_at[2] + 0.27 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)], 0.04, trim, around=6, steps=1, closed=True)]
    for k in range(4):
        a = math.pi * k / 4
        o = np.array((0, math.cos(a), math.sin(a))) * 0.40
        wheel.append(beam(tuple(np.array(wheel_at) - o), tuple(np.array(wheel_at) + o), 0.026, w2, 5))
    cream, stripe, patch = material("sail1", "#fff4dd", 0.9), material("sail2", "#d99a72", 0.9), material("patch", "#7fb4c9", 0.9)
    across, down = 18, 9
    tears = np.random.default_rng(8).uniform(-0.05, 0.05, across + 1)
    verts, faces, colors = [], [], []
    for i in range(across + 1):
        u = i / across
        q = ya + (yb - ya) * (0.05 + 0.90 * u)
        long = 1.52 - 0.35 * abs(math.sin(u * math.pi * 3.0 + 0.4)) - 0.18 * u + (0.16 if i % 2 else -0.05) + tears[i]
        for j in range(down + 1):
            v = j / down
            verts.append((q[0] + 0.06 * math.sin(v * 3) * (0.5 - u), q[1] - 0.05 - 0.34 * math.sin(v * math.pi * 0.62), q[2] - 0.05 - long * v))
    for i in range(across):
        for j in range(down):
            a = i * (down + 1) + j
            if (i, j) in ((13, 6), (13, 7), (14, 7), (4, 8), (12, 7)):  # holes
                continue
            faces.append((a, a + 1, a + down + 2, a + down + 1))
            colors.append(2 if i in (6, 7) and j in (3, 4) else (i // 2) % 2)
    sail = _object("sail", verts, faces, cream)
    sail.data.materials.append(stripe)
    sail.data.materials.append(patch)
    for q, c in zip(sail.data.polygons, colors):
        q.material_index = c
    # the flag of the penguin pirates: a white penguin head with a red scarf
    fx, fz = mx + 0.08, high + 0.36
    black, white, red, orange = material("flag_black", "#2f3440", 0.9), material("white", "#fbf6ee", 0.9), material("scarf", "#e0392f", 0.9), material("beak", "#ff9d2e", 0.9)
    n, m_ = 24, 16
    verts = [(fx + 0.98 * i / n, 0.0, fz - 0.31 + 0.62 * j / m_) for i in range(n + 1) for j in range(m_ + 1)]
    faces, colors = [], []
    for i in range(n):
        for j in range(m_):
            if i > n - 4 and abs(j + 0.5 - m_ / 2) < (i - n + 4) * 1.6:
                continue
            a = i * (m_ + 1) + j
            faces.append((a, a + m_ + 1, a + m_ + 2, a + 1))
            x, y = (i + 0.5 - 11) / 5.6, (j + 0.5 - 7.6) / 5.6
            c = 0
            if x * x + y * y < 1:
                c = 1
                if y > 0.42:
                    c = 2
                elif abs(x) < 0.30 + 0.5 * (y + 0.1) and -0.75 < y < -0.12:
                    c = 3
                elif 0.0 < y < 0.36 and 0.22 < abs(x) < 0.62:
                    c = 0
            colors.append(c)
    cloth = _object("flag", verts, faces, black)
    for mat in (white, red, orange):
        cloth.data.materials.append(mat)
    for q, c in zip(cloth.data.polygons, colors):
        q.material_index = c
    moving = [o for o in bpy.data.objects if o not in before2]

    # now it leans in the snow
    foot = land.at(SX, SZ, -0.24)
    lean = Matrix.Translation(foot) @ Euler((ROLL, PITCH, YAW), "XYZ").to_matrix().to_4x4() @ Matrix.Scale(SIZE, 4)
    for o in ship + moving:
        o.data.transform(lean)

    def put(p):
        return tuple(lean @ Vector(p))
    body = land.part("Ship", ship, foot)
    land.part("Wheel", wheel, put(wheel_at), body)
    land.part("Sail", [sail], tuple((np.array(put(ya)) + np.array(put(yb))) / 2), body)
    land.part("Flag", [cloth], put((fx, 0, fz)), body)

    def mark(name, p):
        x, y, z = put(p)
        land.points[name] = [round(x, 3), round(z, 3), round(-y, 3)]
    land.points["ship"] = [foot[0], foot[2], -foot[1]]
    mark("waist", (0.95, -0.25, DECKS[1]))
    mark("fore", (plank_x, 0.05, DECKS[2]))
    mark("plank", (plank_x, -0.75, 2.24))
    mark("end", (plank_x, -2.05, 2.24))
    mark("nest", (mx, -0.18, nest + 0.17))
    mark("nest_foot", (mx - 0.95, 0.40, DECKS[1]))
    mark("nest_top", (mx - 0.35, 0.25, nest + 0.1))
    mark("wheel", (wheel_at[0] - 0.42, 0.0, DECKS[0]))
    mark("hole", tuple(p))

    # the ladder from the snow to the rail of the waist
    lx = 0.13 * LONG
    up = np.array(put((lx, -1.10, 1.56)))
    down_ = np.array(land.at(up[0] + 0.12, -up[1] + 1.0, -0.08))
    sidew = np.array((0.27, 0.05, 0.0))
    for s in (-1, 1):
        beam(tuple(down_ + sidew * s), tuple(up + sidew * s + (up - down_) * 0.10), 0.055, trim, 6)
    for k in range(6):
        q = down_ + (up - down_) * (0.12 + k * 0.165)
        beam(tuple(q - sidew * 1.15), tuple(q + sidew * 1.15), 0.045, w2, 6)
    land.points["ladder"] = [round(float(down_[0]), 3), round(float(down_[2]) + 0.08, 3), round(float(-down_[1]), 3)]
    land.points["ladder_top"] = [round(float(up[0]), 3), round(float(up[2]), 3), round(float(-up[1]), 3)]

    # ice that holds the ship, a crate and a barrel
    ice1, ice2 = material("shard1", "#8fdcf0", 0.45), material("shard2", "#b9ecf8", 0.45)
    for x, z, dx, tall, wide, mat in ((2.75, -2.25, 0.35, 1.9, 0.55, ice1), (3.25, -1.85, 0.6, 1.35, 0.42, ice2), (2.05, -2.6, 0.1, 1.5, 0.45, ice2),
                                      (-2.15, 0.12, -0.25, 0.65, 0.40, ice2), (-1.80, 0.38, 0.35, 0.42, 0.32, ice1), (-2.60, 0.30, -0.6, 0.50, 0.28, ice1),
                                      (-3.55, -1.35, -0.5, 0.95, 0.42, ice1), (-3.85, -0.85, -0.7, 0.60, 0.30, ice2), (2.15, -0.45, 0.3, 0.45, 0.28, ice1)):
        crystal("shard", land.at(x, z, -0.15), (dx, -0.15, 1.0), tall, wide, mat, 6)
        blob("snow", (wide * 1.25, wide * 0.95, 0.16), land.at(x, z + 0.05, 0.0), land.snow, around=10, rings=5)
    for x, z, wx, wz in ((SX - 1.2, SZ + 0.75, 1.0, 0.45), (SX + 1.1, SZ + 0.55, 0.9, 0.40), (SX - 0.3, SZ + 0.85, 0.7, 0.35), (SX - 2.6, SZ + 0.2, 0.7, 0.5)):
        blob("drift", (wx, wz, 0.24), land.at(x, z, -0.02), land.snow, around=14, rings=6)
    cx, cz, turn = 2.75, 0.55, 0.35
    foot = land.at(cx, cz)
    box((foot[0], foot[1], foot[2] + 0.33), (0.62, 0.62, 0.62), w3, turn, bevel=0.02)
    for h in (0.06, 0.60):
        box((foot[0], foot[1], foot[2] + h), (0.70, 0.70, 0.10), w2, turn, bevel=0.02)
    c, s = math.cos(turn), math.sin(turn)
    for a, b in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        box((foot[0] + 0.31 * (a * c - b * s), foot[1] + 0.31 * (a * s + b * c), foot[2] + 0.33), (0.11, 0.11, 0.50), w2, turn, bevel=0.02)
    for a, b in ((0, -1), (-1, 0), (1, 0)):
        o = np.array((a * c - b * s, a * s + b * c)) * 0.32
        r = np.array((-o[1], o[0])) / 0.32 * 0.24
        beam((foot[0] + o[0] - r[0], foot[1] + o[1] - r[1], foot[2] + 0.14), (foot[0] + o[0] + r[0], foot[1] + o[1] + r[1], foot[2] + 0.52), 0.05, w2, 4)
    land.block(cx, cz, 0.42)
    bx, bz = 3.45, -0.75
    foot = land.at(bx, bz, -0.03)
    turned("barrel", [(0.28, 0), (0.35, 0.22), (0.37, 0.40), (0.35, 0.58), (0.28, 0.80), (0.24, 0.80), (0.23, 0.74)], foot, w3, 14)
    for h, r in ((0.12, 0.33), (0.68, 0.33), (0.40, 0.375)):
        turned("hoop", [(r - 0.02, h - 0.04), (r + 0.015, h - 0.035), (r + 0.015, h + 0.035), (r - 0.02, h + 0.04)], foot, iron, 14)
    for k in range(3):  # herrings look out of it
        blob("fish", (0.07, 0.045, 0.20), (foot[0] - 0.10 + 0.10 * k, foot[1] + 0.05 * (k % 2), foot[2] + 0.86), material("fish", "#8fb0c8", 0.5), rot=(0, 0.35 * (k - 1), 0), around=8, rings=6)
    land.block(bx, bz, 0.35)

    cy, sy = math.cos(YAW), math.sin(YAW)
    for k in np.linspace(-2.85, 2.6, 10):
        land.block(SX + k * cy, SZ - k * sy, 0.55 + 0.45 * math.cos(k / 3.2 * math.pi / 2) ** 0.6)
    for x, z, r in ((2.6, -2.1, 0.45), (3.05, -1.75, 0.3), (-2.15, 0.2, 0.45), (-3.6, -1.2, 0.35), (float(down_[0]), float(-down_[1]) - 0.25, 0.28)):
        land.block(x, z, r)
    land.finish(care=(0.9, 2.5), tap=(-0.2, -1.2, 1.9, 2.8))
