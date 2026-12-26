"""The harbour (docs/references/island_2.jpg): a bay cut into the land, an L-shaped pier, a red fishing boat, crates and barrels."""
import math

import numpy as np

from place_base import WATER_Y, Land, beam, blob, box, glow, material, tube, turned
from shapes import _object, sheet

PIER = 0.17  # height of the planks
Z0, X1 = -0.05, 3.05  # the pier goes along this z to the right, then along this x towards the player
START, HEAD = -1.05, 2.15
MOOR = (1.38, 2.05, 0.18)  # the boat at rest: x, z, turned by
BOAT = 1.36  # half length


def crate(at, size, turn=0.0):
    """A wooden box with a frame and a diagonal board; at = the middle of its bottom."""
    pale, frame = material("crate", "#d9a566", 0.85), material("frame", "#a8703d", 0.85)
    c, s = math.cos(turn), math.sin(turn)
    box((at[0], at[1], at[2] + size / 2), (size * 0.94, size * 0.94, size * 0.94), pale, turn, bevel=0)
    h, w = size / 2, size * 0.13

    def put(x, y, z, sx, sy, sz):
        box((at[0] + x * c - y * s, at[1] + x * s + y * c, at[2] + h + z), (sx, sy, sz), frame, turn, bevel=0)
    e = h - w / 2
    for a in (-1, 1):
        for b in (-1, 1):
            put(a * e, b * e, 0, w, w, size)
            put(0, a * e, b * e, size - w * 2, w, w)
            put(a * e, 0, b * e, w, size - w * 2, w)
    for x, y in ((0, -1), (-1, 0), (1, 0)):  # diagonals at the sides the player sees
        a, b = (-e if x == 0 else x * (h - 0.03), y * (h - 0.03) if y else -e), (e if x == 0 else x * (h - 0.03), y * (h - 0.03) if y else e)
        beam((at[0] + a[0] * c - a[1] * s, at[1] + a[0] * s + a[1] * c, at[2] + w), (at[0] + b[0] * c - b[1] * s, at[1] + b[0] * s + b[1] * c, at[2] + size - w), w * 0.42, frame, 4)


def barrel(land, x, z, size=1.0, up=0.0):
    p = land.at(x, z, up)
    wood, hoop = material("barrel", "#a5673a", 0.85), material("hoop", "#5d6570", 0.5)

    def radius(h):
        return (0.27 + 0.07 * math.sin(math.pi * h / 0.78)) * size
    turned("barrel", [(radius(h), h * size) for h in np.linspace(0, 0.78, 6)] + [(0.24 * size, 0.78 * size), (0.24 * size, 0.75 * size)], p, wood, 14)
    for h in (0.10, 0.26, 0.52, 0.68):
        turned("hoop", [(radius(h) + 0.012, (h - 0.025) * size), (radius(h) + 0.012, (h + 0.025) * size)], p, hoop, 14)
    if up == 0.0:
        land.block(x, z, 0.34 * size)


def boat(land):
    """Its bow looks to the player (Blender -Y); the origin is on the water in the middle."""
    x0, y0, w = MOOR[0], -MOOR[1], WATER_Y
    red, rim, cream = material("red", "#d8392f", 0.5), material("rim", "#a92a26", 0.5), material("cream", "#fff8ec", 0.6)
    deck, roof, glass = material("deck", "#c08a54", 0.85), material("roof", "#e2473a", 0.55), material("glass", "#58a8dc", 0.4)
    dark, brass = material("dark", "#5a3a26", 0.85), material("brass", "#e8b23c", 0.4)

    def wide(t):  # t: 0 = stern .. 1 = bow
        return 0.70 * (1 - max(0.0, (t - 0.50) / 0.50) ** 2.2) ** 0.75 * (0.84 + 0.16 * math.sin(min(1.0, t / 0.5) * math.pi / 2))

    def edge(t):
        return 0.40 + 0.26 * max(0.0, (t - 0.35) / 0.65) ** 2 + 0.05 * (1 - t) ** 3

    def hull(u, v):
        t, a = min(v, 0.999), (u * 2 - 1)
        side = math.copysign(abs(a) ** 0.55, a)
        deep = -0.34 + 0.20 * max(0.0, (t - 0.6) / 0.4) ** 2
        z = deep + (edge(t) - deep) * abs(a) ** 1.9
        flare = 0.80 + 0.20 * abs(a) ** 1.5
        y = -(-BOAT + 2 * BOAT * t) - 0.16 * max(0.0, (t - 0.5) / 0.5) * (z + 0.3) + 0.0
        return x0 + side * wide(t) * flare, y0 + y, w + z
    parts = [sheet("hull", hull, 16, 16, red, both=False)]
    back = [hull(u, 0.0) for u in np.linspace(0, 1, 17)]
    parts.append(_object("stern", back, [list(range(17))[::-1]], red))
    # look: a cream line under the edge, the edge itself, and planks inside
    for mat, down, r in ((rim, 0.0, 0.055), (cream, 0.13, 0.024)):
        for a in (-1, 1):
            pts = []
            for t in np.linspace(0, 1, 12):
                p = hull(0.5 + 0.5 * a * (1.0 if down == 0 else 0.93), t)
                pts.append((p[0] + a * (0.0 if down == 0 else 0.02), p[1], p[2]))
            parts.append(tube("edge", pts, r, mat, around=6, steps=1))
    # the stem closes the bow
    parts.append(tube("stem", [tuple(np.array(hull(0.5 + 0.5 * a, 1.0)) * np.array((0, 1, 1)) + np.array((x0, 0, 0))) for a in (0.0, 0.35, 0.65, 0.85, 1.0)], [0.045, 0.05, 0.055, 0.06, 0.07], rim, around=7, steps=2, up=(1, 0, 0)))
    p, q = hull(0, 0.0), hull(1, 0.0)
    parts.append(beam(p, q, 0.055, rim, 6))

    def floor(u, v):
        t = 0.01 + v * 0.93
        return x0 + (u * 2 - 1) * wide(t) * 0.95, y0 + BOAT - 2 * BOAT * t, w + 0.24 + 0.16 * max(0.0, (t - 0.5) / 0.5) ** 2
    parts.append(sheet("deck", lambda u, v: floor(1 - u, v), 4, 10, deck))
    for k in (-2, -1, 0, 1, 2):
        parts.append(box((x0 + k * 0.22, y0 + 0.30, w + 0.245), (0.018, 1.9, 0.012), dark, bevel=0))
    # inside of the hull
    inner = sheet("inner", lambda u, v: tuple(np.array(hull(u, 0.02 + v * 0.95)) * np.array((1, 1, 1)) + np.array(((0.5 - u) * 0.10, 0, 0))), 16, 12, dark)
    inner.data.flip_normals()
    parts.append(inner)
    # the cabin
    cy, top = y0 + 0.08, w + 1.28
    parts += [box((x0, cy, w + 0.74), (0.80, 0.72, 1.04), cream, bevel=0.05), box((x0, cy, top + 0.04), (1.04, 0.98, 0.12), roof, bevel=0.05),
              box((x0, cy, top + 0.11), (0.82, 0.76, 0.05), roof, bevel=0.02), box((x0, cy, w + 0.40), (0.83, 0.75, 0.10), red, bevel=0.02)]
    for x in (-0.19, 0.19):
        parts += [box((x0 + x, cy - 0.36, w + 0.90), (0.32, 0.05, 0.36), dark, bevel=0.02), box((x0 + x, cy - 0.375, w + 0.90), (0.25, 0.05, 0.29), glass, bevel=0)]
    for a in (-1, 1):
        parts += [beam((x0 + a * 0.38, cy, w + 0.90), (x0 + a * 0.43, cy, w + 0.90), 0.20, dark, 16), beam((x0 + a * 0.38, cy, w + 0.90), (x0 + a * 0.44, cy, w + 0.90), 0.155, glass, 16)]
    parts += [beam((x0 + 0.40, cy + 0.36, top), (x0 + 0.40, cy + 0.36, top + 0.95), 0.025, dark, 6), blob("light", (0.05, 0.05, 0.05), (x0 + 0.40, cy + 0.36, top + 0.97), brass, around=8, rings=6)]
    # a lifebelt on the side, a rod at the stern
    for k in range(8):
        a, b = 2 * math.pi * k / 8, 2 * math.pi * (k + 1) / 8
        parts.append(beam((x0 + 0.74, y0 + 0.75 + 0.17 * math.cos(a), w + 0.20 + 0.17 * math.sin(a)), (x0 + 0.74, y0 + 0.75 + 0.17 * math.cos(b), w + 0.20 + 0.17 * math.sin(b)), 0.055, red if k % 2 else cream, 7))
    parts.append(beam((x0 - 0.58, y0 + 0.62, w + 0.40), (x0 - 1.18, y0 + 0.62, w + 1.45), 0.028, dark, 6, 0.012))
    parts.append(beam((x0 - 1.18, y0 + 0.62, w + 1.45), (x0 - 1.18, y0 + 0.62, w - 0.05), 0.008, cream, 4))
    parts.append(blob("float", (0.06, 0.06, 0.08), (x0 - 1.18, y0 + 0.62, w + 0.03), red, around=8, rings=6))
    land.part("Boat", parts, (x0, y0, w))


def build():
    land = Land("harbor", pools=((1.72, 1.05, 2.0), (2.55, 3.15, 1.72), (4.15, 3.15, 1.55)), fence_open=((2.6, 4.6, 1.75), (4.4, 3.4, 1.75)))
    plank = [material("plank_%d" % k, c, 0.85) for k, c in enumerate(("#c48a58", "#b67b4c", "#cf9864"))]
    wood, snow = land.wood, land.snow

    # the pier: planks on beams, posts down into the water
    n = 0
    x = START
    while x < X1 + 0.62:
        if x < X1 - 0.60:
            box((x, -Z0, PIER - 0.04), (0.235, 1.12 + 0.05 * math.sin(n * 2.3), 0.08), plank[(n * 2 + n // 4) % 3], 0.012 * math.sin(n * 5.0), bevel=0.015)
        x += 0.25
        n += 1
    z = Z0 - 0.50
    while z < HEAD + 0.05:
        box((X1, -z, PIER - 0.04), (1.16 + 0.05 * math.sin(n * 2.3), 0.235, 0.08), plank[(n * 2 + n // 5) % 3], 0.012 * math.sin(n * 5.0), bevel=0.015)
        z += 0.25
        n += 1
    for side in (-0.42, 0.42):
        beam((START, -Z0 + side, PIER - 0.13), (X1 + 0.4, -Z0 + side, PIER - 0.13), 0.07, wood, 6)
        beam((X1 + side, -Z0, PIER - 0.13), (X1 + side, -HEAD, PIER - 0.13), 0.07, wood, 6)
    posts = [(0.25, Z0 - 0.62), (0.25, Z0 + 0.62), (1.50, Z0 + 0.62), (1.85, Z0 - 0.62), (X1 - 0.62, 1.25), (X1 + 0.62, 1.25), (X1 - 0.62, HEAD - 0.05), (X1 + 0.62, HEAD - 0.05), (X1 + 0.62, Z0 - 0.62)]
    for i, (px, pz) in enumerate(posts):
        high = PIER + (0.50 if i not in (2,) else 0.38)
        beam((px, -pz, -1.35), (px, -pz, high), 0.125, wood, 10)
        blob("cap", (0.135, 0.135, 0.055), (px, -pz, high), snow, around=10, rings=4)
        if pz > -0.5 and i != 1:
            turned("foam", [(0.24, 0), (0.17, 0.012)], (px, -pz, WATER_Y + 0.015), material("foam", "#d8f6fb", 0.6), 12)
    rope = [(X1 - 0.62, -1.25, PIER + 0.30), (2.32, -1.38, -0.15), (2.20, -1.55, WATER_Y - 0.1)]
    tube("rope", rope, 0.03, land.rope, around=5, steps=4)
    for h in (0.24, 0.30, 0.36):
        tube("coil", [(X1 - 0.62 + 0.14 * math.cos(a), -1.25 + 0.14 * math.sin(a), PIER + h - 0.04) for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)], 0.032, land.rope, around=4, steps=1, closed=True)

    boat(land)

    # the pyramid of crates and barrels behind the pier
    for x, z, up, turn in ((1.15, -2.85, 0.0, 0.05), (1.98, -2.90, 0.0, -0.06), (1.55, -2.86, 0.80, 0.12)):
        crate(land.at(x, z, up - (0.02 if up else 0.03)), 0.80, turn)
    blob("cap", (0.36, 0.34, 0.08), land.at(1.55, -2.86, 1.58), snow, around=14, rings=5)
    land.block_box(1.56, -2.87, 1.64, 0.84)
    barrel(land, 2.95, -2.75)
    barrel(land, -1.62, -0.98)
    barrel(land, -2.18, -1.22, 0.92)

    # the lantern on its post
    lx, lz = -1.55, 1.05
    p = land.at(lx, lz)
    iron = material("iron", "#4a525e", 0.5)
    turned("foot", [(0.27, -0.1), (0.25, 0.22), (0.17, 0.30)], p, land.stone, 8, flat=True)
    box((p[0], p[1], p[2] + 1.35), (0.17, 0.17, 2.3), wood)
    box((p[0] + 0.30, p[1], p[2] + 2.36), (0.95, 0.13, 0.13), wood)
    beam((p[0] + 0.05, p[1], p[2] + 1.92), (p[0] + 0.44, p[1], p[2] + 2.32), 0.045, wood, 6)
    blob("cap", (0.46, 0.09, 0.05), (p[0] + 0.30, p[1], p[2] + 2.43), snow, around=10, rings=4)
    hook = (p[0] + 0.66, p[1], p[2] + 2.30)
    lamp = [beam(hook, (hook[0], hook[1], hook[2] - 0.12), 0.015, iron, 5), turned("lid", [(0.17, -0.24), (0.06, -0.13), (0.02, -0.11)], hook, iron, 8),
            turned("light", [(0.09, -0.48), (0.12, -0.25)], hook, glow("lamp", "#ffd977", 1.3), 8), turned("bottom", [(0.10, -0.53), (0.12, -0.48)], hook, iron, 8)]
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        lamp.append(beam((hook[0] + 0.095 * math.cos(a), hook[1] + 0.095 * math.sin(a), hook[2] - 0.49), (hook[0] + 0.13 * math.cos(a), hook[1] + 0.13 * math.sin(a), hook[2] - 0.24), 0.014, iron, 4))
    land.part("Lantern", lamp, hook)
    land.block(lx, lz, 0.25)

    # what can be caught: hidden under the water until then
    blue, light, black = material("blue", "#4a9be0", 0.5), material("light", "#cfeaff", 0.5), material("pupil", "#23262e", 0.5)
    at = (MOOR[0], -MOOR[1], WATER_Y - 0.4)
    fish = [blob("body", (0.32, 0.12, 0.17), at, blue, around=14, rings=9), blob("belly", (0.26, 0.105, 0.12), (at[0] - 0.03, at[1], at[2] - 0.055), light, around=12, rings=7),
            blob("tail", (0.07, 0.03, 0.14), (at[0] + 0.36, at[1], at[2] + 0.07), blue, rot=(0, 0.6, 0), around=8, rings=6),
            blob("tail", (0.07, 0.03, 0.14), (at[0] + 0.36, at[1], at[2] - 0.07), blue, rot=(0, -0.6, 0), around=8, rings=6),
            blob("fin", (0.12, 0.02, 0.08), (at[0], at[1], at[2] + 0.17), blue, around=8, rings=5)]
    for side in (-1, 1):
        fish.append(blob("eye", (0.045, 0.02, 0.045), (at[0] - 0.19, at[1] + side * 0.095, at[2] + 0.04), black, around=8, rings=6))
    land.part("Catch", fish, at)
    boot = material("boot", "#6b4a35", 0.8)
    sole = material("sole", "#3a2c24", 0.8)
    old = [turned("leg", [(0.10, -0.02), (0.11, 0.20), (0.125, 0.34), (0.135, 0.34), (0.135, 0.38), (0.10, 0.38), (0.08, 0.2)], at, boot, 12),
           blob("toe", (0.19, 0.105, 0.11), (at[0] - 0.12, at[1], at[2] + 0.02), boot, around=12, rings=8),
           box((at[0] - 0.08, at[1], at[2] - 0.07), (0.44, 0.21, 0.05), sole, bevel=0.02), box((at[0] + 0.07, at[1], at[2] - 0.11), (0.13, 0.19, 0.08), sole, bevel=0.01)]
    land.part("Boot", old, at)

    # the pier for the feet of the penguins
    land.points["pier0"] = [START + 0.3, PIER, Z0]
    land.points["pier1"] = [X1, PIER, Z0]
    land.points["pier2"] = [X1, PIER, HEAD - 0.25]
    land.points["moor"] = [MOOR[0], WATER_Y, MOOR[1]]
    land.block_box(1.2, Z0, 3.9, 1.0)
    land.finish(care=(-1.7, 2.5), tap=(1.7, 1.4, 0.4, 2.5))
