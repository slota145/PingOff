"""The lighthouse (docs/references/island_1.jpg): penguins climb to the gallery and look out; the lamp turns."""
import math

import numpy as np

from place_base import Land, beam, blob, box, glow, material, tube, turned

X, Z = 0.0, -1.5  # the tower


def build():
    land = Land("lighthouse")
    red, white = material("red", "#d8392f", 0.6), material("white", "#fbf6ee", 0.6)
    stone, dark, door = land.stone, material("glass", "#3a4c66", 0.4), material("door", "#a8652f", 0.8)
    foot = land.at(X, Z)

    def radius(h):
        return 1.32 - 0.105 * h
    turned("base", [(1.55, -0.2), (1.55, 0.28), (1.42, 0.42)], foot, stone)
    bands = np.linspace(0.40, 4.5, 6)
    for i in range(5):
        turned("band", [(radius(h), h) for h in np.linspace(bands[i], bands[i + 1], 3)], foot, red if i % 2 == 0 else white, 24)
    turned("gallery", [(0.85, 4.35), (1.35, 4.60), (1.42, 4.62), (1.42, 4.80), (0.5, 4.80)], foot, stone, 24)
    rail = [(foot[0] + 1.34 * math.cos(a), foot[1] + 1.34 * math.sin(a), foot[2] + 5.32) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)]
    tube("rail", rail, 0.045, stone, around=5, steps=2, closed=True)
    for p in rail:
        beam((p[0], p[1], p[2] - 0.55), p, 0.035, stone, 5)
    turned("room", [(0.66, 4.80), (0.66, 4.98)], foot, red)
    for k in range(8):
        a = 2 * math.pi * k / 8
        x, y = foot[0] + 0.62 * math.cos(a), foot[1] + 0.62 * math.sin(a)
        beam((x, y, foot[2] + 4.95), (x, y, foot[2] + 5.85), 0.045, white, 6)
    turned("roof", [(0.86, 5.80), (0.86, 5.90), (0.74, 6.15), (0.46, 6.42), (0.12, 6.55), (0.10, 6.68), (0.01, 6.72)], foot, red, 20)
    blob("knob", (0.12, 0.12, 0.14), (foot[0], foot[1], foot[2] + 6.80), stone)
    # the lamp and its two beams turn
    lamp = blob("lamp", (0.36, 0.36, 0.38), (foot[0], foot[1], foot[2] + 5.38), glow("lamp", "#ffe08a", 1.4))
    land.part("Lamp", [lamp], (foot[0], foot[1], foot[2] + 5.38))
    # the door looks to the camera, a little to the right
    a = -math.pi / 2 + 0.35
    out = np.array((math.cos(a), math.sin(a)))
    here = np.array(foot[:2]) + out * 1.22
    turn = a + math.pi / 2
    box((*here, foot[2] + 0.72), (0.86, 0.34, 1.05), stone, turn)
    blob("arch", (0.43, 0.17, 0.42), (*here, foot[2] + 1.24), stone, rot=(0, 0, turn), around=16)
    front = here + out * 0.12
    box((*front, foot[2] + 0.72), (0.62, 0.16, 0.95), door, turn)
    blob("door_top", (0.31, 0.08, 0.31), (*front, foot[2] + 1.19), door, rot=(0, 0, turn), around=16)
    blob("handle", (0.04, 0.04, 0.04), (*(front + out * 0.10 + np.array((-out[1], out[0])) * 0.2), foot[2] + 0.75), material("brass", "#e8b23c", 0.4))
    for h, side in ((1.95, -0.75), (2.9, 0.55), (3.75, -0.2)):  # windows
        b = -math.pi / 2 + side
        o = np.array((math.cos(b), math.sin(b)))
        p = np.array(foot[:2]) + o * (radius(h) - 0.02)
        blob("frame", (0.21, 0.09, 0.29), (*p, foot[2] + h), stone, rot=(0, 0, b + math.pi / 2))
        blob("window", (0.14, 0.09, 0.22), (*(p + o * 0.04), foot[2] + h), dark, rot=(0, 0, b + math.pi / 2))
    for x, z, r in ((0.75, 0.55, 0.30), (0.45, 1.15, 0.24), (1.05, 1.35, 0.27)):  # stepping stones
        blob("step", (r * 1.3, r, 0.06), land.at(x, z, 0.0), stone, around=10, rings=4)
    land.block(X, Z, 1.75)
    land.mark("door", 0.78, 0.55)
    land.mark("gallery", X, Z, 4.80)
    land.finish(care=(-1.2, 2.4), tap=(X, Z, 3.0, 2.6))
