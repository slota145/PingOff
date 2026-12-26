"""The fish restaurant (docs/references/island_2.jpg): a wooden hut with a carved fish on the snowy roof, a counter, tables with stools."""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

from lands.harbor import crate
from place_base import Land, beam, blob, box, material, tube, turned
from shapes import _object, _outwards, sheet

X, Z, TURN = -1.35, -1.35, 0.5  # the hut: its counter looks to the front and a little to the right, the door to the left
LONG, DEEP, WALL, RIDGE = 1.5, 1.15, 2.35, 3.25  # half length (along the ridge), half depth, heights
COUNTER = 0.98
TABLES = ((2.6, -1.65), (2.2, 1.75))
TOP, SEAT = 0.66, 0.40  # heights of the table and the stools


def build():
    land = Land("restaurant")
    wall, dark, trim = material("wall", "#c98f57", 0.85), material("line", "#a06a3c", 0.9), material("trim", "#8a5530", 0.85)
    roof, inner = material("roof", "#7d4c2c", 0.9), material("inner", "#4b2f20", 0.95)
    glass, brass, carved = material("glass", "#58a8dc", 0.4), material("brass", "#e8b23c", 0.4), material("carved", "#dd9a55", 0.6)
    red, white = material("red", "#e04a3c", 0.75), material("white", "#fff6ea", 0.75)
    foot = land.at(X, Z)
    move = Matrix.Translation(foot) @ Matrix.Rotation(TURN, 4, "Z")

    def place(x, y, z=0.0):
        """From the hut (x along the ridge, -y = the side of the counter) to the land."""
        return tuple(move @ Vector((x, y, z)))

    slope = (RIDGE - WALL) / DEEP
    angle = math.atan(slope)
    # --- the hut round its own middle, moved to its place afterwards ---
    box((0, 0, 0.0), (LONG * 2 + 0.16, DEEP * 2 + 0.16, 0.36), land.stone, bevel=0.05)
    box((0, DEEP - 0.06, WALL / 2), (LONG * 2, 0.12, WALL), wall, bevel=0)
    for side in (-1, 1):  # gables
        x0, x1 = side * LONG, side * (LONG - 0.12)
        outline = [(-DEEP, 0.0), (DEEP, 0.0), (DEEP, WALL), (0, RIDGE), (-DEEP, WALL)]
        v = [(x, y, z) for x in (x0, x1) for y, z in outline]
        f = [[0, 1, 2, 3, 4], [9, 8, 7, 6, 5]] + [[i, i + 5, (i + 1) % 5 + 5, (i + 1) % 5] for i in range(5)]
        _object("gable", v, _outwards(v, f), wall).data.use_auto_smooth = True
        for k in range(1, 8):
            y = -DEEP + k * DEEP / 4
            high = RIDGE - abs(y) * slope
            box((x0, y, high / 2), (0.03, 0.022, high - 0.1), dark, bevel=0)
        box((x0 + side * 0.02, 0, WALL + 0.02), (0.08, DEEP * 2, 0.13), trim)
        for y in (-1, 1):
            box((side * (LONG - 0.03), y * (DEEP - 0.03), WALL / 2), (0.20, 0.20, WALL), trim)
    # the front with the opening
    left, right = -0.95, LONG - 0.14
    box(((left + right) / 2, -DEEP + 0.06, COUNTER / 2), (right - left, 0.12, COUNTER), wall, bevel=0)
    box(((left + right) / 2, -DEEP + 0.06, WALL - 0.17), (right - left, 0.12, 0.34), wall, bevel=0)
    box(((-LONG + left) / 2, -DEEP + 0.06, WALL / 2), (left + LONG, 0.12, WALL), wall, bevel=0)
    box((left, -DEEP + 0.03, 1.5), (0.13, 0.17, 1.2), trim)
    box((0.2, 0.1, COUNTER - 0.05), (LONG * 1.6, 1.7, 0.06), inner, bevel=0)
    box((0.2, 0.55, 1.6), (LONG * 1.7, 0.05, 1.4), inner, bevel=0)
    for z in (1.32, 1.72):  # shelves with jars at the back
        box((0.3, 0.42, z), (2.0, 0.22, 0.05), trim, bevel=0)
        for k in range(6):
            c = ("#e9784f", "#69b06a", "#f2c84b", "#6fb4dd")[(k + int(z * 10)) % 4]
            turned("jar", [(0.075, 0), (0.08, 0.14), (0.04, 0.19), (0.045, 0.23)], (-0.55 + k * 0.34, 0.38, z + 0.02), material("jar" + c, c, 0.5), 8)
    # planks and the counter
    for k in range(9):
        box((left + 0.14 + k * 0.29, -DEEP - 0.005, COUNTER / 2), (0.022, 0.03, COUNTER - 0.1), dark, bevel=0)
    cx, cw = (left + LONG) / 2 + 0.05, LONG - left + 0.2
    box((cx, -DEEP - 0.22, COUNTER + 0.02), (cw, 0.62, 0.09), material("board", "#dba268", 0.8), bevel=0.03)
    for x in (left + 0.05, cx, LONG - 0.02):
        beam((x, -DEEP - 0.04, COUNTER - 0.45), (x, -DEEP - 0.42, COUNTER - 0.03), 0.045, trim, 6)
    # the awning: red and white stripes with round ends
    ax0, ax1, stripes = left - 0.12, LONG + 0.12, 9
    for k in range(stripes):
        a, b = ax0 + (ax1 - ax0) * k / stripes, ax0 + (ax1 - ax0) * (k + 1) / stripes

        def cloth(u, v, a=a, b=b):
            t = min(1.0, v / 0.75)
            y, z = -DEEP - 0.04 - 0.92 * t, WALL - 0.10 - 0.36 * t - 0.10 * math.sin(t * math.pi) * 0.5
            if v > 0.76:
                z -= 0.03 + 0.17 * math.sqrt(max(0.0, 1 - (2 * u - 1) ** 2)) + 0.02
                y -= 0.02
            return a + (b - a) * u, y, z
        sheet("awning", cloth, 6, 4, red if k % 2 == 0 else white, both=True)
    for x in (ax0 + 0.05, ax1 - 0.05):
        beam((x, -DEEP, WALL - 0.75), (x, -DEEP - 0.88, WALL - 0.47), 0.03, trim, 6)
    # things on the counter
    for x, c, tall in ((1.02, "#4f9a5b", 0.30), (1.22, "#c9622f", 0.26), (1.36, "#e6c14a", 0.20)):
        turned("bottle", [(0.065, 0), (0.07, 0.6 * tall), (0.03, 0.8 * tall), (0.03, tall), (0.035, tall + 0.02)], (x, -DEEP - 0.12, COUNTER + 0.065), material("b" + c, c, 0.4), 10)
    box((-0.62, -DEEP - 0.18, COUNTER + 0.14), (0.36, 0.26, 0.15), material("tin", "#a9c4d8", 0.5), 0.2)
    for k in range(4):
        blob("sprat", (0.13, 0.03, 0.045), (-0.64 + 0.02 * k, -DEEP - 0.27 + 0.06 * k, COUNTER + 0.23), material("sprat", "#7fa3c4", 0.5), rot=(0, 0.2, 0.2 + 0.1 * k), around=8, rings=5)
    bell_at = (0.62, -DEEP - 0.36, COUNTER + 0.065)
    bell = [turned("bell", [(0.13, 0.03), (0.13, 0.05), (0.10, 0.13), (0.04, 0.17), (0.01, 0.175)], bell_at, material("gold", "#f4bf35", 0.28), 14),
            turned("under", [(0.15, 0), (0.15, 0.035)], bell_at, trim, 12), blob("knob", (0.028, 0.028, 0.03), (bell_at[0], bell_at[1], bell_at[2] + 0.19), trim, around=8, rings=5)]
    # the gable with the door (right), a window (left) and a round one above
    gx = -LONG - 0.03
    box((gx, -0.42, 0.98), (0.10, 0.92, 1.72), trim)
    box((gx - 0.04, -0.42, 0.94), (0.08, 0.74, 1.56), material("door", "#a8652f", 0.8))
    for y in (-0.60, -0.42, -0.24):
        box((gx - 0.085, y, 0.72), (0.02, 0.02, 1.0), trim, bevel=0)

    def disc(at, radius, mat, thick):
        beam((at[0] + thick / 2, at[1], at[2]), (at[0] - thick / 2, at[1], at[2]), radius, mat, 18)
    disc((gx - 0.07, -0.42, 1.36), 0.22, brass, 0.08)
    disc((gx - 0.09, -0.42, 1.36), 0.17, glass, 0.08)
    blob("handle", (0.045, 0.045, 0.045), (gx - 0.12, -0.16, 0.92), brass, around=8, rings=6)
    disc((gx, 0, 2.70), 0.27, trim, 0.10)
    disc((gx - 0.02, 0, 2.70), 0.19, glass, 0.10)
    box((gx, 0.58, 1.38), (0.09, 0.74, 0.80), trim)
    box((gx - 0.02, 0.58, 1.38), (0.09, 0.58, 0.64), glass, bevel=0)
    box((gx - 0.04, 0.58, 1.38), (0.09, 0.05, 0.66), trim, bevel=0)
    box((gx - 0.04, 0.58, 1.38), (0.09, 0.60, 0.05), trim, bevel=0)
    box((gx - 0.08, 0.58, 0.95), (0.26, 0.84, 0.07), trim)
    box((gx - 0.40, -0.42, 0.06), (0.60, 1.0, 0.16), land.stone, bevel=0.05)
    # the roof, and a thick blanket of snow
    over, out = 0.30, 0.18
    run = (DEEP + out) / math.cos(angle)
    for side in (-1, 1):
        middle = (DEEP + out) / 2
        box((0, side * middle, RIDGE + 0.06 - middle * slope), (run, (LONG + over) * 2, 0.10), roof, side * math.pi / 2, angle, 0.02)
        for x in (-1, 1):  # boards along the gable
            box((x * (LONG + over), side * middle, RIDGE + 0.03 - middle * slope), (run, 0.09, 0.22), trim, side * math.pi / 2, angle, 0.02)

    def snow(u, v):
        x = (u * 2 - 1)
        reach = DEEP + 0.10 + 0.13 * math.sin(u * 17.0 + (0 if v < 0.5 else 2.0)) + 0.05 * math.sin(u * 37.0)
        y = (v * 2 - 1) * reach
        long = LONG + 0.22 + 0.07 * math.sin(v * 15.0)
        thick = 0.30 * (1 - abs(x) ** 7) ** 0.5 * (1 - abs(v * 2 - 1) ** 7) ** 0.5
        return x * long, y * (1 + 0.10 * thick / 0.30), RIDGE + 0.09 - math.sqrt((y * slope) ** 2 + 0.02) + 0.10 + thick
    sheet("snow", snow, 26, 16, land.snow)
    box((0.85, 0.62, RIDGE - 0.05), (0.44, 0.44, 1.3), land.stone, bevel=0.05)
    box((0.85, 0.62, RIDGE + 0.62), (0.56, 0.56, 0.14), material("stone2", "#767e88", 0.85), bevel=0.04)
    blob("cap", (0.27, 0.27, 0.07), (0.85, 0.62, RIDGE + 0.70), land.snow, around=12, rings=5)

    # the carved fish: nose to the left, its tail is a part
    ridge = RIDGE + 0.74
    fin = material("fin", "#b87440", 0.7)
    belly = material("belly", "#efc088", 0.6)

    def fish(u, v):
        t = v
        high = 0.46 * math.sin(math.pi * min(1.0, t ** 0.72 * 0.93 + 0.012)) ** 0.75
        a = 2 * math.pi * u
        bend = 0.05 * math.sin(t * math.pi)
        return -0.98 + 1.62 * t, 0.52 * high * math.sin(a), ridge + bend + high * math.cos(a) * (1.0 if math.cos(a) > 0 else 0.92)
    body = sheet("fish", fish, 18, 14, carved, closed=True, caps=True)
    body.data.materials.append(belly)
    for p in body.data.polygons:
        if p.center[2] < ridge - 0.20 and p.center[0] < 0.4:
            p.material_index = 1
    whole = [body]
    for side in (-1, 1):
        whole += [blob("eye", (0.085, 0.035, 0.085), (-0.66, side * 0.155, ridge + 0.13), white, around=12, rings=6),
                  blob("pupil", (0.045, 0.03, 0.045), (-0.675, side * 0.178, ridge + 0.13), inner, around=10, rings=6),
                  blob("fin", (0.21, 0.035, 0.13), (-0.10, side * 0.25, ridge - 0.10), fin, rot=(side * -0.5, 0.35, 0), around=10, rings=6)]
        whole.append(tube("gill", [(-0.42 + 0.05 * math.cos(a), side * (0.205 + 0.02 * math.cos(a)), ridge + 0.02 + 0.24 * math.sin(a)) for a in np.linspace(-1.2, 1.2, 5)], 0.02, trim, around=5, steps=2))
        for i in range(4):  # scales
            for j in range(3 - i // 3):
                x, z = -0.20 + i * 0.17 + 0.08 * (j % 2), 0.20 - j * 0.15 + 0.02 * i
                t = (x + 0.98) / 1.62
                high = 0.46 * math.sin(math.pi * min(1.0, t ** 0.72 * 0.93 + 0.012)) ** 0.75
                if abs(z) < high * 0.8:
                    y = side * 0.52 * high * math.sqrt(1 - (z / high) ** 2)
                    whole.append(tube("scale", [(x + 0.06 * math.cos(a), y + side * 0.006, ridge + z + 0.055 * math.sin(a)) for a in (-1.4, -0.5, 0.5, 1.4)], 0.013, trim, around=4, steps=1))
    whole.append(tube("mouth", [(-0.80, -0.17, ridge - 0.12), (-0.95, -0.075, ridge - 0.045), (-0.985, 0, ridge - 0.03), (-0.95, 0.075, ridge - 0.045), (-0.80, 0.17, ridge - 0.12)], 0.022, trim, around=5, steps=2))

    def dorsal(u, v):
        x = -0.38 + 0.80 * u
        return x + 0.14 * v, 0.0, ridge + 0.30 + 0.14 * math.sin(u * math.pi) + v * (0.10 + 0.17 * math.sin(math.pi * u ** 0.6))
    whole.append(sheet("dorsal", dorsal, 8, 2, fin, both=True))
    whole.append(blob("anal", (0.13, 0.03, 0.10), (0.18, 0, ridge - 0.33), fin, rot=(0, -0.5, 0), around=8, rings=5))
    tail = [blob("lobe", (0.29, 0.045, 0.13), (0.80, 0, ridge + 0.22), carved, rot=(0, -0.95, 0), around=10, rings=7),
            blob("lobe", (0.24, 0.045, 0.12), (0.76, 0, ridge - 0.15), carved, rot=(0, 0.90, 0), around=10, rings=7),
            blob("root", (0.17, 0.065, 0.12), (0.62, 0, ridge + 0.02), carved, around=10, rings=7)]
    # now everything goes to its place
    for o in [o for o in bpy.data.objects if o.type == "MESH"]:
        o.data.transform(move)
    big = land.part("Fish", whole, place(0, 0, ridge))
    land.part("Tail", tail, place(0.56, 0, ridge), big)
    land.part("Bell", bell, place(*bell_at))

    # tables with stools; penguins sit behind them and look at the player
    board = material("board", "#dba268", 0.8)
    for i, (x, z) in enumerate(TABLES):
        t = land.at(x, z)
        turned("table", [(0.66, TOP - 0.09), (0.70, TOP - 0.06), (0.70, TOP - 0.02), (0.66, TOP)], t, board, 26)
        for k in range(-2, 3):
            half = math.sqrt(0.64 ** 2 - (k * 0.24) ** 2)
            box((t[0] + k * 0.24, t[1], t[2] + TOP), (0.018, half * 2, 0.012), trim, bevel=0)
        turned("leg", [(0.34, -0.05), (0.34, 0.05), (0.12, 0.12), (0.09, 0.3), (0.16, TOP - 0.08)], t, trim, 14)
        land.block(x, z, 0.62)
        for j, (dx, dz) in enumerate(((-0.98, -0.42), (0.98, -0.42))):
            s = land.at(x + dx, z + dz)
            turned("stool", [(0.27, SEAT - 0.09), (0.30, SEAT - 0.06), (0.30, SEAT - 0.02), (0.27, SEAT)], s, board, 16)
            for k in range(3):
                a = 2 * math.pi * k / 3 + 0.4
                beam((s[0] + 0.15 * math.cos(a), s[1] + 0.15 * math.sin(a), s[2] + SEAT - 0.06), (s[0] + 0.25 * math.cos(a), s[1] + 0.25 * math.sin(a), s[2] - 0.05), 0.045, trim, 6)
            land.block(x + dx, z + dz, 0.22)
            n = i * 2 + j + 1
            land.points["seat%d" % n] = [round(s[0], 3), round(s[2] + SEAT, 3), round(-s[1], 3)]
            land.points["dish%d" % n] = [round(t[0] + dx * 0.36, 3), round(t[2] + TOP + 0.01, 3), round(-(t[1] - dz * 0.36), 3)]
    # a dish: the game makes copies of it
    d = land.at(X, Z, 0.4)
    plate = turned("plate", [(0.13, 0), (0.27, 0.05), (0.27, 0.065), (0.15, 0.03), (0.01, 0.028)], d, white, 18)
    plate = land.part("Dish", [plate], d)
    silver, lemon = material("silver", "#6fa8d6", 0.5), material("lemon", "#ffd84a", 0.6)
    meal = [blob("fish", (0.20, 0.085, 0.07), (d[0] - 0.02, d[1], d[2] + 0.10), silver, around=12, rings=8),
            blob("fin", (0.07, 0.10, 0.025), (d[0] + 0.21, d[1], d[2] + 0.11), silver, around=8, rings=5),
            blob("eye", (0.022, 0.022, 0.022), (d[0] - 0.13, d[1] - 0.055, d[2] + 0.145), inner, around=6, rings=5),
            blob("lemon", (0.06, 0.06, 0.03), (d[0] + 0.05, d[1] - 0.15, d[2] + 0.07), lemon, around=10, rings=5)]
    land.part("Meal", meal, d, plate)

    crate(land.at(-3.35, 0.75), 0.62, 0.35)
    blob("cap", (0.28, 0.28, 0.07), land.at(-3.35, 0.75, 0.63), land.snow, around=12, rings=5)
    land.block(-3.35, 0.75, 0.42)
    land.block_box(X, Z, LONG * 2 + 0.2, DEEP * 2 + 0.1, TURN)
    mid = place(0.25, -DEEP - 0.22, 0)
    land.block_box(mid[0], -mid[1], 2.7, 0.62, TURN)

    def mark(name, at):
        land.points[name] = [round(at[0], 3), round(at[2], 3), round(-at[1], 3)]
    for k, x in enumerate((-0.75, 0.25, 1.25)):
        mark("order%d" % (k + 1), place(x, -DEEP - 1.02))
        mark("serve%d" % (k + 1), place(x, -DEEP - 0.33, COUNTER + 0.07))
    mark("smoke", place(0.85, 0.62, RIDGE + 0.75))
    mark("mouth", place(-1.0, 0, ridge))
    land.finish(care=(-0.9, 2.7), tap=(X + 0.3, Z + 0.5, 2.0, 2.3))
