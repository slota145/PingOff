"""The big wheel (docs/references/island_2.jpg): two rims with striped spokes and bulbs, eight colourful gondolas, a wooden platform."""
import math

import numpy as np
from mathutils import Matrix, Vector

from lands.train import along, extrude
from place_base import Land, beam, blob, box, glow, material, tube, turned

Z = -1.2  # the middle of the wheel
HUB, R = 4.42, 2.42  # height of the hub and the radius on which gondolas hang (ferris.gd reads them from the nodes)
DEEP = 0.66  # the rims stand so far in front of and behind the middle
DECK, DW, DD = 0.36, 4.3, 2.5
COLORS = ("#e8453c", "#2f86d6", "#5cb83c", "#a65fd6", "#f28a22", "#f0607e", "#8f55cf", "#f6bd2b")


def build():
    land = Land("ferris")
    wood, pale, dark = material("wood", "#9a6038", 0.85), material("plank", "#bf875a", 0.85), material("dark", "#7b4a2b", 0.85)
    steel, deep, gold = material("steel", "#8595a8", 0.55), material("deepsteel", "#66758a", 0.6), material("gold", "#e9b43a", 0.45)
    rim, red, white = material("rim", "#e6bd80", 0.7), material("sred", "#ee6a5a", 0.6), material("swhite", "#fff4ea", 0.6)
    pink = material("pink", "#e85a7c", 0.55)
    g = float(land.height(0, Z))

    def p(x, near, h):
        """near = towards the camera from the middle of the wheel."""
        return (x, -(Z + near), g + h)

    # --- the platform ---
    n = 16
    dz = 0.12  # the platform reaches a little farther to the front
    for i in range(n):
        box(p(-DW / 2 + (i + 0.5) * DW / n, dz, DECK - 0.05), (DW / n - 0.02, DD, 0.10), (pale, material("plank2", "#b27a4e", 0.85))[i % 2], bevel=0)
    box(p(0, dz, DECK / 2 - 0.08), (DW - 0.10, DD - 0.10, DECK), wood, bevel=0)
    for k in range(9):
        box(p(-DW / 2 + 0.25 + k * (DW - 0.5) / 8, dz + DD / 2 - 0.03, 0.14), (0.05, 0.06, 0.30), dark, bevel=0)
    front = dz + DD / 2
    for k in range(2):  # steps
        h = DECK * (2 - k) / 3
        box(p(-0.35, front + 0.17 + 0.30 * k, h / 2), (1.5, 0.32, h), (pale, wood)[k], bevel=0.02)
    for s in (-1, 1):
        extrude("cheek", [(0, -0.05), (0.70, -0.05), (0.70, 0.12), (0, DECK + 0.10)], p(-0.35 + s * 0.80 - 0.05, front, 0), (0, -1), (1, 0), 0.10, wood)

    def railing(x0, x1):
        for x in np.arange(x0, x1 + 0.01, (x1 - x0) / 4):
            thick = x in (x0,) or abs(x - x1) < 0.01
            beam(p(x, front - 0.10, DECK), p(x, front - 0.10, DECK + (0.62 if thick else 0.50)), 0.055 if thick else 0.034, wood, 6)
        beam(p(x0, front - 0.10, DECK + 0.52), p(x1, front - 0.10, DECK + 0.52), 0.05, pale, 6)
        for x in (x0, x1):
            blob("snow", (0.08, 0.08, 0.04), p(x, front - 0.10, DECK + 0.63), land.snow, around=7, rings=3)
    railing(-2.05, -1.28)
    railing(0.58, 2.05)

    # --- two A-frames ---
    for side in (-1, 1):
        for s in (-1, 1):
            a, b = np.array(p(s * 1.62, side * 1.12 + (0.05 if side > 0 else 0), DECK)), np.array(p(s * 0.05, side * 0.90, HUB))
            o = box((0, 0, 0), (0.22, 0.17, 1.0), steel, bevel=0.03)
            d = Vector(b - a)
            o.data.transform(Matrix.Translation((a + b) / 2) @ Vector((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, d.length, 1)))
            box((a[0], a[1], a[2] + 0.05), (0.42, 0.34, 0.12), deep)
            for q in (-0.14, 0.14):
                blob("bolt", (0.04, 0.04, 0.03), (a[0] + q, a[1] - 0.12, a[2] + 0.12), gold, around=6, rings=4)
        beam(p(-0.86, side * 1.03, 2.35), p(0.86, side * 1.03, 2.35), 0.06, deep, 6)
    beam(p(0, -1.02, HUB), p(0, 1.02, HUB), 0.13, deep, 12)
    for side in (-1, 1):  # the round cap over the axle
        o3 = (0, -side, 0)
        c = p(0, side * 0.88, HUB)
        along(turned("cap", [(0.30, -0.10), (0.33, 0.0), (0.33, 0.12), (0.27, 0.17)], (0, 0, 0), pink, 18), c, o3)
        along(turned("cap", [(0.22, 0.16), (0.21, 0.21), (0.16, 0.23)], (0, 0, 0), gold, 14), c, o3)
        along(turned("cap", [(0.13, 0.22), (0.10, 0.27), (0.04, 0.29)], (0, 0, 0), material("warm", "#f8952e", 0.5), 14), c, o3)

    # --- the wheel: a gondola hangs at the end of every pair of spokes ---
    wheel = []
    hub = p(0, 0, HUB)

    def w(a, r, near):
        return (hub[0] + r * math.cos(a), hub[1] - near, hub[2] + r * math.sin(a))
    for side in (-1, 1):
        for t, r, mat in ((0.085, R, rim), (0.045, R - 0.42, rim)):
            wheel.append(tube("rim", [w(a, r, side * DEEP) for a in np.linspace(0, 2 * math.pi, 36, endpoint=False)], t, mat, around=6 if r == R else 4, steps=1, closed=True, up=(0, 1, 0)))
        wheel.append(along(turned("drum", [(0.40, -0.09), (0.44, -0.04), (0.44, 0.05), (0.36, 0.10)], (0, 0, 0), gold if side > 0 else rim, 16), w(0, 0, side * (DEEP - 0.02)), (0, -side, 0)))
        for k in range(8):
            a = 2 * math.pi * k / 8 + math.pi / 2
            marks = np.linspace(0.36, R - 0.05, 9)
            for i, (r0, r1) in enumerate(zip(marks, marks[1:])):
                if side > 0:
                    wheel.append(beam(w(a, r0, side * DEEP), w(a, r1, side * DEEP), 0.055, (red, white)[i % 2], 6))
            if side < 0:
                wheel.append(beam(w(a, 0.36, side * DEEP), w(a, R - 0.05, side * DEEP), 0.05, rim, 6))
    for k in range(8):  # the axles of the gondolas join both rims
        a = 2 * math.pi * k / 8 + math.pi / 2
        wheel.append(beam(w(a, R, -DEEP - 0.08), w(a, R, DEEP + 0.08), 0.05, deep, 8))
    wheel_part = land.part("Wheel", wheel, hub)
    for which in range(2):  # bulbs that shine in turn
        bulbs = []
        look = glow("bulb%d" % which, "#ffe9a0", 0.9)
        for k in range(24):
            if k % 2 == which:
                a = 2 * math.pi * k / 24 + math.pi / 2
                bulbs.append(blob("bulb", (0.105, 0.09, 0.105), w(a, R, DEEP + 0.10), look, around=7, rings=4))
        for k in range(8):
            if k % 2 == which:
                a = 2 * math.pi * k / 8 + math.pi / 2
                for r in (0.75, 1.30, 1.85):
                    bulbs.append(blob("bulb", (0.06, 0.05, 0.06), w(a, r, DEEP + 0.07), look, around=6, rings=3))
        land.part("Bulbs%d" % which, bulbs, hub, wheel_part)

    # --- gondolas: they hang under their axle, the game puts them round the wheel and keeps them upright ---
    for k, code in enumerate(COLORS):
        a = -2 * math.pi * k / 8 + math.pi / 2  # clockwise from the top
        c = w(a, R, 0)
        mat, soft = material("g%d" % k, code, 0.5), material("d%d" % k, "#%02x%02x%02x" % tuple(int(int(code[i:i + 2], 16) * 0.72) for i in (1, 3, 5)), 0.6)
        t = [turned("bowl", [(0.10, -1.66), (0.34, -1.62), (0.53, -1.46), (0.61, -1.22), (0.62, -1.02), (0.655, -1.0), (0.655, -0.93), (0.57, -0.93), (0.56, -1.05)], c, mat, 14),
             turned("inside", [(0.565, -0.98), (0.54, -1.24), (0.44, -1.45), (0.02, -1.50)], c, soft, 12),
             turned("roof", [(0.70, -0.16), (0.72, -0.12), (0.66, 0.0), (0.50, 0.13), (0.27, 0.21), (0.02, 0.235)], c, mat, 14),
             turned("under", [(0.02, -0.08), (0.69, -0.155)], c, soft, 12),
             blob("knob", (0.08, 0.08, 0.08), (c[0], c[1], c[2] + 0.25), gold, around=7, rings=4)]
        t[1].data.flip_normals()
        for i in range(4):
            b = math.pi / 4 + math.pi / 2 * i
            t.append(beam((c[0] + 0.58 * math.cos(b), c[1] + 0.58 * math.sin(b), c[2] - 0.98), (c[0] + 0.58 * math.cos(b), c[1] + 0.58 * math.sin(b), c[2] - 0.10), 0.03, gold, 4))
        # a little door and a white stripe
        t.append(tube("band", [(c[0] + 0.625 * math.cos(b), c[1] + 0.625 * math.sin(b), c[2] - 1.16) for b in np.linspace(0, 2 * math.pi, 12, endpoint=False)], 0.035, white, around=4, steps=1, closed=True))
        for i in (-1, 0, 1):
            b = -math.pi / 2 + i * 0.27
            t.append(box((c[0] + 0.60 * math.cos(b), c[1] + 0.60 * math.sin(b), c[2] - 1.17), (0.165, 0.10, 0.40), soft, b + math.pi / 2, bevel=0))
        t.append(blob("handle", (0.04, 0.04, 0.04), (c[0] + 0.12, c[1] - 0.665, c[2] - 1.10), gold, around=6, rings=4))
        for o in t:  # a little smaller, seen from its axle
            o.data.transform(Matrix.Translation(c) @ Matrix.Scale(0.92, 4) @ Matrix.Translation([-v for v in c]))
        land.part("Gondola%d" % k, t, c)

    for x, z, s in ((-3.4, 0.9, 0.3), (3.0, 1.3, 0.34), (1.2, 2.9, 0.25)):
        blob("drift", (s * 1.4, s, 0.09), land.at(x, z), land.snow, around=12, rings=5)
    land.block_box(0, Z + dz, DW, DD)
    land.block_box(-0.35, Z + front + 0.3, 1.7, 0.6)
    land.mark("deck", 0, Z, DECK)
    land.mark("hub", 0, Z, HUB)
    land.finish(care=(1.1, 2.6), tap=(0, Z + 0.4, 3.6, 2.9))
