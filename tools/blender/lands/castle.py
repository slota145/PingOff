"""The snow castle (docs/references/island_1.jpg): four round towers, walls, a wooden gate and two flags; a fort for snowball fights."""
import math

import numpy as np

from place_base import Land, beam, blob, box, material, turned
from shapes import _object

# x, z, height of the floor on the top; the front left one is the smallest
TOWERS = ((-1.95, 0.15, 2.05), (1.95, 0.15, 2.2), (-1.95, -2.1, 2.75), (1.95, -2.1, 3.25))
WALL = 1.5  # height of the walls between them
FRONT = 0.25  # where the front wall is


def flag(land, name, x, z, up):
    """A pole with an orange flag that the game waves: a part whose pivot is at the pole."""
    foot = land.at(x, z, up)
    beam(foot, (foot[0], foot[1], foot[2] + 1.55), 0.045, land.wood, 6)
    blob("knob", (0.08, 0.08, 0.08), (foot[0], foot[1], foot[2] + 1.6), material("brass", "#e8b23c", 0.4), around=8, rings=5)
    verts, faces, n = [], [], 9
    for i in range(n + 1):
        t = i / n
        half = 0.27 - 0.07 * t
        for v in (-1, 1):
            verts.append((foot[0] + 0.03 + 0.95 * t, foot[1], foot[2] + 1.22 - 0.04 * t + v * half))
        # the tail is cut in: a swallow
        verts.insert(-1, (foot[0] + 0.03 + 0.95 * t - (0.26 if i == n else 0), foot[1], foot[2] + 1.22 - 0.04 * t))
    for i in range(n):
        for k in (0, 1):
            a = i * 3 + k
            faces.append((a, a + 3, a + 4, a + 1))
    land.part(name, [_object("cloth", verts, faces, material("flag", "#f5822a", 0.7))], (foot[0], foot[1], foot[2] + 1.22))


def build():
    land = Land("castle", fence_open=[(-2.9, -3.2, 1.9), (2.9, -3.2, 1.9)], shape=lambda x, z, h: np.where(np.hypot((x) / 3.3, (z + 1.2) / 2.3) < 1.1, np.maximum(h, h * 0.5), h))
    wall, light, shade = material("wall", "#dfeaf9", 0.85), material("light", "#f4f9ff", 0.85), material("shade", "#a9c3e6", 0.85)
    frame, dark, door = material("frame", "#b4cbea", 0.85), material("dark", "#41587c", 0.6), material("door", "#a8652f", 0.8)
    door2 = material("door2", "#8d5226", 0.8)

    def block(at, size, mat, turn=0.0):
        return box(at, size, mat, turn, bevel=0.05)

    for i, (x, z, tall) in enumerate(TOWERS):
        foot = land.at(x, z)
        rim = tall + 0.38
        turned("tower", [(1.16, -0.2), (1.08, 0.10), (0.94, 0.34), (0.88, tall - 0.42), (0.90, tall - 0.34), (1.05, tall - 0.12), (1.09, tall),
                         (1.09, rim), (0.80, rim), (0.78, tall), (0.01, tall)], foot, wall, 22)
        for k in range(8):  # battlements
            a = 2 * math.pi * (k + 0.5) / 8
            block((foot[0] + 0.945 * math.cos(a), foot[1] + 0.945 * math.sin(a), foot[2] + rim + 0.13), (0.30, 0.42, 0.34), light, a)
        turned("ring", [(0.90, tall - 0.52), (0.95, tall - 0.50), (0.95, tall - 0.42), (0.90, tall - 0.40)], foot, light, 22)
        rng = np.random.default_rng(i + 3)
        for k in range(11):  # a few bricks show
            a = -math.pi / 2 + (k * 0.618 % 1.0 - 0.5) * 3.2 + rng.uniform(-0.1, 0.1)
            h = 0.5 + (tall - 1.2) * ((k * 0.382) % 1.0)
            r = 0.90 - 0.02 * h
            if abs(a + math.pi / 2) < 0.45 and abs(h - tall * 0.55) < 0.55:
                continue
            block((foot[0] + r * math.cos(a), foot[1] + r * math.sin(a), foot[2] + h), (0.09, 0.34, 0.18), (light, shade, shade)[k % 3], a)
        # a window to the front
        a = -math.pi / 2 + (0.12 if x < 0 else -0.12)
        w = tall * 0.55 if z > -1 else tall * 0.72
        o = np.array((math.cos(a), math.sin(a)))
        p = np.array(foot[:2]) + o * 0.90
        blob("frame", (0.24, 0.10, 0.36), (*p, foot[2] + w), frame, rot=(0, 0, a + math.pi / 2), around=12, rings=8)
        blob("window", (0.16, 0.10, 0.27), (*(p + o * 0.045), foot[2] + w), dark, rot=(0, 0, a + math.pi / 2), around=12, rings=8)
        # snow blown against the foot
        blob("drift", (0.75, 0.42, 0.26), land.at(x + (0.45 if x > 0 else -0.5), z + 0.72, -0.02), light, around=12, rings=6)
        land.block(x, z, 1.05 if z > -1 else 0.90)
        land.mark("tower%d" % i, x, z, tall)

    ground = land.at(0, FRONT)[2]
    # walls: front, back, sides, with battlements
    for (x0, z0), (x1, z1), h in (((-1.3, FRONT), (1.3, FRONT), WALL + 0.3), ((-1.3, -2.1), (1.3, -2.1), WALL + 0.5),
                                  ((-1.95, -0.6), (-1.95, -1.5), WALL + 0.25), ((1.95, -0.6), (1.95, -1.5), WALL + 0.35)):
        long, turn = math.hypot(x1 - x0, z1 - z0), math.atan2(-(z1 - z0), x1 - x0)
        mid = ((x0 + x1) / 2, -(z0 + z1) / 2)
        block((*mid, ground + h / 2 - 0.1), (long, 0.55, h + 0.2), wall, turn)
        n = 4 if long > 2 else 2
        for k in range(n):
            t = (k + 0.5) / n
            block((x0 + (x1 - x0) * t, -(z0 + (z1 - z0) * t), ground + h + 0.15), (0.36, 0.58, 0.34), light, turn)
    # the courtyard is full of snow: nobody looks into a hole
    block((0, 1.05, ground + 0.45), (3.4, 2.2, 0.95), light)
    # the gate: an arch of ice stones, darkness, and a door that opens
    front = -(FRONT + 0.275)
    blob("hole", (0.50, 0.04, 0.50), (0, front, ground + 0.95), dark, around=18, rings=10)
    block((0, front, ground + 0.45), (1.0, 0.08, 1.1), dark)
    for side in (-1, 1):
        for k in range(3):
            block((side * 0.63, front - 0.05, ground + 0.16 + k * 0.33), (0.27, 0.26, 0.31), (shade, light)[k % 2])
    for k in range(7):
        a = math.pi * (k + 0.5) / 7
        o = box((0.64 * math.cos(a), front - 0.05, ground + 0.98 + 0.64 * math.sin(a)), (0.27, 0.26, 0.27), (light, shade)[k % 2], tilt=-a, bevel=0.05)
    planks = []
    for k in range(5):
        x = -0.40 + k * 0.2
        tall = 0.93 + math.sqrt(max(0.0, 0.5 ** 2 - x * x))
        planks.append(box((x, front - 0.09, ground + 0.02 + tall / 2), (0.19, 0.08, tall), (door, door2)[k % 2], bevel=0.02))
    for h in (0.35, 0.95):
        planks.append(box((0, front - 0.14, ground + h), (0.96, 0.04, 0.10), material("iron", "#5b6472", 0.6), bevel=0.015))
    planks.append(blob("handle", (0.05, 0.05, 0.05), (0.32, front - 0.17, ground + 0.68), material("brass", "#e8b23c", 0.4), around=8, rings=5))
    land.part("Door", planks, (-0.5, front - 0.09, ground))
    for x, h, m in ((-0.95, 1.15, 0), (0.92, 1.45, 1), (-0.90, 0.50, 1), (0.98, 0.72, 0), (-0.35, 1.72, 1), (0.42, 1.66, 0)):
        block((x, front, ground + h), (0.32, 0.06, 0.17), (light, shade)[m])
    flag(land, "FlagA", TOWERS[2][0], TOWERS[2][1] - 0.55, TOWERS[2][2])
    flag(land, "FlagB", TOWERS[3][0], TOWERS[3][1] - 0.55, TOWERS[3][2])
    # snowballs ready for the fight, in two heaps
    for cx, cz in ((-1.35, 1.75), (2.35, 2.0)):
        for dx, dz, up in ((-0.2, 0, 0.12), (0.2, 0.02, 0.12), (0.0, 0.28, 0.12), (0.0, 0.1, 0.36)):
            blob("ball", (0.18, 0.18, 0.18), land.at(cx + dx, cz + dz, up), light, around=10, rings=6)
    land.block(-1.35, 1.85, 0.25)
    land.block(2.35, 2.1, 0.25)
    land.block_box(0, -0.95, 4.0, 2.9)
    land.mark("gate", 0.0, 1.2)
    land.mark("inside", 0.0, 0.25)
    land.finish(care=(0.6, 2.7), tap=(0.0, -1.2, 1.6, 2.7))
