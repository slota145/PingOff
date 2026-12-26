"""The playground (docs/references/island_1.jpg): a double swing, a seesaw and a colourful climbing dome."""
import math

import numpy as np

from place_base import Land, beam, blob, box, material, tube, turned

SWING = (-1.95, -1.70)  # the middle of the swing on the snow
BEAM = 3.05  # height of its beam
SEATS = (-0.80, 0.80)
SAW, SAW_TURN = (-1.65, 1.45), -0.30
DOME, DOME_R, DOME_H = (2.55, -1.0), 1.40, 1.50


def build():
    land = Land("playground")
    wood, pale, dark = material("log", "#a56b3d", 0.85), material("plank", "#c98f58", 0.85), material("dark", "#7b4a2b", 0.85)
    rope, iron = land.rope, material("iron", "#77808c", 0.6)

    # --- the swing: two A-frames of logs ---
    x0, z0 = SWING
    ground = float(land.height(x0, z0))
    top = ground + BEAM

    def p(x, z, h):
        return (x0 + x, -(z0 + z), ground + h)
    for side in (-1, 1):
        for deep in (-1, 1):
            beam(p(side * 1.98, deep * 0.98, -0.1), p(side * 1.66, -deep * 0.16, BEAM + 0.36), 0.125, wood, 10, 0.105)
            blob("snow", (0.12, 0.12, 0.05), p(side * 1.66, -deep * 0.16, BEAM + 0.37), land.snow, around=8, rings=4)
            blob("drift", (0.26, 0.24, 0.10), p(side * 1.98, deep * 0.98, 0.0), land.snow, around=10, rings=5)
        beam(p(side * 1.86, 0.66, 0.92), p(side * 1.86, -0.66, 0.92), 0.075, pale, 8)
        for turn in np.linspace(-0.09, 0.09, 3):  # the rope that ties the logs
            tube("tie", [p(side * 1.70 + turn + 0.02 * math.cos(a), 0.19 * math.cos(a), BEAM + 0.02 + 0.21 * math.sin(a))
                         for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)], 0.035, rope, around=5, steps=1, closed=True)
    beam(p(-2.05, 0, BEAM), p(2.05, 0, BEAM), 0.125, wood, 12)
    for side in (-1, 1):
        beam(p(side * 2.05, 0, BEAM), p(side * 2.07, 0, BEAM), 0.10, pale, 12)
    for x, w in ((-1.0, 0.45), (0.35, 0.75)):
        blob("snow", (w, 0.10, 0.06), p(x, 0, BEAM + 0.12), land.snow, around=10, rings=5)
    for i, x in enumerate(SEATS):
        things = [box(p(x, 0, 0.50), (1.10, 0.52, 0.09), pale), box(p(x, 0.24, 0.50), (1.12, 0.08, 0.11), wood), box(p(x, -0.24, 0.50), (1.12, 0.08, 0.11), wood)]
        for side in (-1, 1):
            q = x + side * 0.52
            things.append(beam(p(q, 0, 0.42), p(q, 0, BEAM - 0.12), 0.034, rope, 6))
            things.append(blob("knot", (0.07, 0.07, 0.07), p(q, 0, 0.40), rope, around=8, rings=5))
            things.append(tube("loop", [p(q, 0.155 * math.cos(a), BEAM + 0.155 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)], 0.036,
                               rope, around=5, steps=1, closed=True))
        land.part("Swing%d" % i, things, p(x, 0, BEAM))

    # --- the seesaw ---
    x1, z1 = SAW
    base = float(land.height(x1, z1))
    c, s = math.cos(SAW_TURN), math.sin(SAW_TURN)

    def q(along, across, h):
        return (x1 + along * c - across * s, -z1 + along * s + across * c, base + h)
    for side in (-1, 1):
        box(q(0, side * 0.33, 0.24), (0.56, 0.11, 0.56), dark, SAW_TURN, bevel=0.05)
        blob("round", (0.28, 0.055, 0.24), q(0, side * 0.33, 0.52), dark, rot=(0, 0, SAW_TURN), around=14)
        blob("bolt", (0.09, 0.05, 0.09), q(0, side * 0.40, 0.56), iron, rot=(0, 0, SAW_TURN), around=8, rings=5)
    beam(q(0, -0.36, 0.56), q(0, 0.36, 0.56), 0.07, iron, 8)
    plank = [box(q(0, 0, 0.66), (3.7, 0.50, 0.11), pale, SAW_TURN, bevel=0.04)]
    for side in (-1, 1):
        plank.append(box(q(side * 1.79, 0, 0.66), (0.14, 0.54, 0.14), wood, SAW_TURN))
        plank.append(box(q(side * 1.35, 0, 0.735), (0.56, 0.44, 0.05), material("red", "#e2473b", 0.7) if side < 0 else material("blue", "#3f8fd2", 0.7), SAW_TURN))
        plank.append(beam(q(side * 0.80, 0, 0.68), q(side * 0.80, 0, 1.12), 0.05, wood, 8))
        plank.append(beam(q(side * 0.80, -0.26, 1.12), q(side * 0.80, 0.26, 1.12), 0.05, pale, 8))
    for k in (-0.35, 0.35):
        plank.append(box(q(k, 0, 0.72), (0.05, 0.50, 0.03), wood, SAW_TURN))
    saw = land.part("Seesaw", plank, (0, 0, 0))
    # its own axes along the plank, so that the game tilts it round z
    from mathutils import Matrix
    saw.data.transform(Matrix.Rotation(-SAW_TURN, 4, "Z") @ Matrix.Translation([-v for v in q(0, 0, 0.58)]))
    saw.location = q(0, 0, 0.58)
    saw.rotation_euler = (0, 0, SAW_TURN)

    # --- the climbing dome ---
    x2, z2 = DOME
    low = float(land.height(x2, z2))
    colors = [material(n, h, 0.55) for n, h in (("dred", "#e8483c"), ("dyellow", "#f7c02e"), ("dblue", "#3a8fd0"))]

    def d(a, t, r=1.0):  # t: 0 = the ground, 1 = the top
        b = t * math.pi / 2
        return (x2 + DOME_R * r * math.cos(b) * math.cos(a), -z2 + DOME_R * r * math.cos(b) * math.sin(a), low + DOME_H * r * math.sin(b))
    bars = []
    for k in range(10):
        a = 2 * math.pi * (k + 0.5) / 10
        bars.append(tube("rib", [d(a, t) for t in (-0.06, 0.2, 0.42, 0.62, 0.80, 0.97)], 0.062, colors[k % 2], around=7, steps=3))
    for t, m in ((0.30, 2), (0.57, 2), (0.80, 0)):
        bars.append(tube("ring", [d(a, t) for a in np.linspace(0, 2 * math.pi, 20, endpoint=False)], 0.055, colors[m], around=6, steps=1, closed=True))
    middle = (x2, -z2, low)
    bars.append(turned("top", [(0.34, DOME_H - 0.06), (0.40, DOME_H + 0.0), (0.40, DOME_H + 0.06), (0.32, DOME_H + 0.10)], middle, colors[1], 16))
    land.part("Dome", bars, middle)

    for x, z, w in ((0.35, 2.55, 0.30), (3.2, 1.6, 0.36), (-3.9, -0.95, 0.26)):  # little drifts
        blob("drift", (w * 1.4, w, 0.09), land.at(x, z), land.snow, around=12, rings=5)
    # a forgotten ball
    ball = land.at(1.0, 0.35, 0.23)
    parts = [blob("ball", (0.24, 0.24, 0.24), ball, material("white", "#fbf6ee", 0.6), around=16, rings=10)]
    for k, m in enumerate(colors):
        a = 2 * math.pi * k / 3
        parts.append(blob("patch", (0.17, 0.17, 0.13), (ball[0] + 0.12 * math.cos(a), ball[1] + 0.12 * math.sin(a), ball[2] + 0.05), m, around=10, rings=6))
    land.part("Ball", parts, ball)

    land.block_box(x0, z0, 3.9, 1.8)
    land.block_box(x1, z1, 3.7, 0.7, SAW_TURN)
    land.block(x2, z2, 1.4)
    land.mark("dome", x2, z2, DOME_H + 0.10)
    land.mark("dome_foot", x2, z2)
    land.mark("saw", x1, z1)
    land.finish(care=(1.7, 2.3), tap=(-0.2, -0.6, 1.3, 3.0))
