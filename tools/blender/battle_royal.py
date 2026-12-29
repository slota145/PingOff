"""The last penguin on the snow: assets/models/battle/royal_crate.glb, a warm wooden crate with a big gold star on its lid and on its front and a
bit of snow; 1.05 m wide, stands on the ground at the origin, looks to -Y (= +Z in the game). tools/blender/build.sh battle_royal.py"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
from battle_props import GOLD, GOLD_DARK, SNOW, WOOD, WOOD_DARK, WOOD_LIGHT, ball, blob, box, dye, look, made, mix, place, slab, star_points  # noqa: E402

BLUE = "#3f86e0"


def crate():
    parts = [box((0, 0, 0.44), (0.90, 0.90, 0.78), WOOD_DARK, bevel=0.02)]
    for k in range(4):   # boards on all sides
        z = 0.16 + k * 0.19
        tone = WOOD_LIGHT if k % 2 else WOOD
        parts += [box((0, 0, z), (0.98, 0.80, 0.17), tone, bevel=0.025), box((0, 0, z), (0.80, 0.98, 0.17), tone, bevel=0.025)]
    for x in (-1, 1):
        for y in (-1, 1):
            parts.append(box((x * 0.46, y * 0.46, 0.44), (0.15, 0.15, 0.88), BLUE, "shine", 0.03))
    parts.append(box((0, 0, 0.90), (1.10, 1.10, 0.12), BLUE, "shine", 0.04))
    parts.append(box((0, 0, 0.965), (0.88, 0.88, 0.06), WOOD_LIGHT, bevel=0.02))
    for color, big, small, low, high in ((GOLD_DARK, 0.42, 0.22, 0.98, 1.05), ("#ffd23f", 0.36, 0.185, 1.0, 1.10)):
        parts.append(place(slab(star_points(big, small), low, high, color, "shine", 0.02), turn=(math.pi / 2, 0, 0)))   # a slab stands: lay it down
        parts.append(place(slab(star_points(big * 0.8, small * 0.8), 0.47 - high, -0.40, color, "shine", 0.015), (0, 0, 0.46)))
    for x, y, r in ((-0.44, 0.40, 0.20), (0.46, 0.34, 0.15), (-0.40, -0.44, 0.12), (0.10, 0.50, 0.15), (0.45, -0.45, 0.10)):
        parts.append(dye(blob("snow", (r * 1.25, r, r * 0.55), (x, y, 0.98), look(SNOW), around=12, rings=6), lambda p, n, c: mix(c, "#b9cdf0", 0.6 * max(0.0, -n.z))))
    made("Crate", parts)


shapes.reset()
crate()
shapes.export("battle/royal_crate")
