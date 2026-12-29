"""Smash the safe (snowball battle): assets/models/battle/safe_blue.glb and safe_red.glb. A chubby safe 1.8 m wide and 1.75 m high on four round feet, looks to -Y
(= +Z in the game), stands on the ground at the origin. Nodes: Body, Door (pivot = its hinge, on the left when looking at it), Wheel (a node of its own, pivot in its
middle; the game hangs it on the door), Coins (the heap one sees when the door is open). tools/blender/build.sh battle_safe.py"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
from battle_props import GOLD, GOLD_DARK, SNOW, TAU, ball, blob, box, dye, look, made, mix, place, ring, stick, turned  # noqa: E402

STEEL, STEEL_LIGHT, STEEL_DARK, DARK = "#b9c6d6", "#e6eef7", "#7c8ba0", "#2c3550"
COLORS = {"blue": ("#2f8fff", "#1b62c9", "#8cc4ff"), "red": ("#f03c3c", "#b32230", "#ff9a90")}
HINGE = (-0.60, -0.70, 0.95)


def shaded(o, light, dark):
    return dye(o, lambda p, n, c: mix(mix(c, light, 0.45 * max(0.0, n.z)), dark, 0.55 * max(0.0, -n.z)))


def coin(at, r, turn):
    return place(turned([(0.01, 0.035), (r * 0.72, 0.035), (r * 0.76, 0.05), (r, 0.045), (r, -0.045), (0.01, -0.045)], (0, 0, 0), GOLD, "shine", 14), at, turn)


def round_plate(r, thick, color, y, kind="shine"):
    """A disc standing up, its face to -Y, in front at y."""
    return place(turned([(0.01, thick), (r * 0.94, thick), (r, thick * 0.6), (r, 0.0), (0.01, 0.0)], (0, 0, 0), color, kind, 32), (0, y, 0.95), (math.pi / 2, 0, 0))


def safe(name):
    main, dark, light = COLORS[name]
    parts = [shaded(box((0, 0.02, 0.95), (1.76, 1.36, 1.46), main, "shine", 0.20), light, dark)]
    parts += [shaded(box((0, y, 0.95), (1.82, 0.16, 1.52), dark, "shine", 0.07), main, dark) for y in (-0.50, 0.52)]
    parts += [ball((x, y, 0.14), (0.20, 0.20, 0.16), STEEL_DARK, "shine", 12, 7) for x in (-0.62, 0.62) for y in (-0.42, 0.46)]
    parts += [ball((x * 0.76, -0.59, 0.95 + z * 0.62), (0.075, 0.05, 0.075), GOLD, "shine", 9, 6) for x in (-1, 1) for z in (-1, 1)]
    parts.append(round_plate(0.66, 0.05, STEEL_DARK, -0.655))      # the frame of the door
    parts.append(round_plate(0.55, 0.02, DARK, -0.70))      # the dark inside
    for x, y, r in ((-0.50, 0.30, 0.34), (0.42, 0.38, 0.30), (0.05, 0.10, 0.26), (0.62, -0.22, 0.18), (-0.70, -0.26, 0.16)):
        parts.append(dye(blob("snow", (r * 1.3, r, r * 0.42), (x, y, 1.70), look(SNOW), around=14, rings=7), lambda p, n, c: mix(c, "#b9cdf0", 0.6 * max(0.0, -n.z))))
    made("Body", parts)

    door = [round_plate(0.58, 0.13, STEEL, -0.71), round_plate(0.47, 0.16, STEEL_LIGHT, -0.71), round_plate(0.40, 0.175, STEEL, -0.71)]
    door += [ball((0.525 * math.cos(a), -0.845, 0.95 + 0.525 * math.sin(a)), (0.042, 0.03, 0.042), GOLD_DARK, "shine", 8, 5) for a in [TAU * k / 10 + 0.3 for k in range(10)]]
    door += [stick((HINGE[0], -0.74, 0.95 + s * 0.24 - 0.10), (HINGE[0], -0.74, 0.95 + s * 0.24 + 0.10), 0.075, STEEL_DARK, "shine") for s in (-1, 1)]
    made("Door", door, HINGE)

    middle = (0, -0.98, 0.95)
    wheel = [ring(middle, 0.27, 0.045, GOLD, "shine", 26, 9, "y"), ball(middle, (0.12, 0.09, 0.12), GOLD, "shine", 14, 8), stick((0, -0.86, 0.95), middle, 0.06, STEEL_DARK, "shine")]
    for k in range(3):
        a = TAU * k / 3 + math.pi / 2
        tip = (0.38 * math.cos(a), -0.98, 0.95 + 0.38 * math.sin(a))
        wheel += [stick(middle, tip, 0.036, GOLD, "shine"), ball(tip, 0.062, GOLD_DARK, "shine", 9, 6)]
    made("Wheel", wheel, middle)

    rnd = random.Random(4)
    heap = []
    for k in range(26):
        a, r = rnd.uniform(0, TAU), 0.42 * math.sqrt(rnd.random())
        heap.append(coin((r * math.cos(a), -0.80 - 0.12 * rnd.random(), 0.52 + 0.5 * (0.42 - abs(r * math.cos(a))) * rnd.random() * 1.6), 0.13, (rnd.uniform(-0.6, 1.4), rnd.uniform(-0.5, 0.5), 0)))
    made("Coins", heap)


if __name__ == "__main__":
    for team in COLORS:
        shapes.reset()
        safe(team)
        shapes.export("battle/safe_" + team)
