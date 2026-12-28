"""The "Kociorybka" of the last one on the floe: half a ginger cat, half a fat fish, and the little one it throws (built like the fish in floe_toys.py).
Usage: tools/blender/build.sh "floe_catfish.py [name ...]" """
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from floe_kit import build  # noqa: E402
from floe_toys import BLACK, BLUE, GOLD, NAVY, ORANGE, RED, WHITE, YELLOW, ahead, eye, fin, finish, grip, snowball, spin  # noqa: E402
from shapes import blob, tube  # noqa: E402
from slide_kit import M  # noqa: E402

FUR, STRIPE, CREAM, PINK = ("fur", "#ff9a30"), ("stripe", "#d2601a"), ("cream", "#fff0d8"), ("pink", "#ff8fb0")


def stripes(parts, rows, at, z=1.0):
    """Tabby stripes over the back: arcs just above the skin. rows = [(y, radius)]."""
    for y, r in rows:
        line = [(math.sin(a) * r, y + 0.03 * abs(math.sin(a)), at + math.cos(a) * r * z) for a in (-1.35, -0.8, -0.3, 0.3, 0.8, 1.35)]
        parts.append(tube("stripe", line, [0.006, 0.022, 0.030, 0.030, 0.022, 0.006], M(STRIPE), around=5, steps=2, up=(0, 1, 0)))


def ears(parts, y, z, wide, tall):
    for s in (-1, 1):
        for color, k, ahead_ in ((FUR, 1.0, 0.0), (PINK, 0.62, -0.05 * tall / 0.2)):
            foot = [(s * (wide - 0.5 * tall * k), y + ahead_, z), (s * wide, y + ahead_, z + 0.01), (s * (wide + 0.45 * tall * k), y + ahead_, z - 0.05 * tall / 0.2)]
            top = [(s * (wide - 0.06 * tall), y + ahead_, z + tall * k * 0.8), (s * (wide + 0.1 * tall), y + ahead_, z + tall * k), (s * (wide + 0.22 * tall), y + ahead_, z + tall * k * 0.78)]
            parts.append(fin(top, foot, color, 0.10 * tall / 0.2 * k))


def catfish():
    parts = []
    rows = [(0.0, -0.02), (0.075, 0.0), (0.135, 0.08), (0.205, 0.20), (0.25, 0.34), (0.262, 0.46), (0.25, 0.58), (0.19, 0.68)]
    at = (0, 0.12, 0.14)
    parts.append(ahead(spin([(FUR, rows), (CREAM, [(0.19, 0.67), (0.215, 0.71), (0.22, 0.75), (0.20, 0.785), (0.155, 0.79)]), (RED, [(0.155, 0.79), (0.13, 0.70), (0.0, 0.62)])], 18, 1.08), at))
    parts.append(snowball(0.15, (0, -0.60, 0.14), 14))
    parts.append(blob("belly", (0.17, 0.27, 0.10), (0, -0.26, -0.055), M(CREAM), around=12, rings=8))
    stripes(parts, [(-0.02, 0.185), (-0.13, 0.235), (-0.24, 0.265)], 0.14, 1.04)
    ears(parts, -0.40, 0.335, 0.155, 0.24)
    for s in (-1, 1):
        eye(parts, 0.175 * s, -0.515, 0.30, 0.092, -0.35)
        for k in range(3):  # whiskers
            z = 0.17 - 0.045 * k
            parts.append(tube("whisker", [(0.19 * s, -0.57, z), (0.33 * s, -0.585, z + 0.035 - 0.03 * k), (0.45 * s, -0.55, z + 0.03 - 0.055 * k)], [0.011, 0.010, 0.006], M(WHITE), around=5, steps=2, up=(0, 1, 0)))
        parts.append(fin([(0.36 * s, 0.0, 0.17), (0.43 * s, 0.02, 0.08), (0.40 * s, -0.01, 0.0), (0.34 * s, -0.07, -0.05)],
                         [(0.21 * s, -0.17, 0.14), (0.22 * s, -0.18, 0.11), (0.225 * s, -0.20, 0.07), (0.22 * s, -0.22, 0.05)], YELLOW, 0.032))
    parts.append(blob("nose", (0.042, 0.032, 0.030), (0, -0.635, 0.355), M(PINK), around=10, rings=6))
    # a fluffy cat's tail, up where one sees it from behind
    line = [(0, 0.08, 0.14), (0, 0.20, 0.20), (0.02, 0.27, 0.34), (0.03, 0.24, 0.49), (0.10, 0.18, 0.60), (0.20, 0.17, 0.60)]
    parts.append(tube("tail", line, [0.055, 0.075, 0.090, 0.095, 0.085, 0.05], M(FUR), around=10, steps=4, up=(1, 0, 0)))
    parts.append(blob("tip", (0.080, 0.075, 0.072), (0.215, 0.17, 0.60), M(CREAM), around=10, rings=7))
    for (x, y, z), r in (((0.012, 0.250, 0.29), 0.088), ((0.026, 0.262, 0.40), 0.098), ((0.045, 0.225, 0.51), 0.098)):
        parts.append(blob("band", (r, r * 0.98, 0.022), (x, y, z), M(STRIPE), around=12, rings=6))
    # back fin of a fish
    parts.append(fin([(0, 0.02, 0.42), (0, -0.05, 0.54), (0, -0.14, 0.53), (0, -0.23, 0.50), (0, -0.30, 0.44)],
                     [(0, -0.03, 0.30), (0, -0.09, 0.34), (0, -0.16, 0.37), (0, -0.22, 0.38), (0, -0.28, 0.38)], YELLOW, 0.045))
    # collar with a bell
    parts.append(tube("collar", [(math.sin(a) * 0.268, -0.335, 0.14 + math.cos(a) * 0.285) for a in [i * math.tau / 14 for i in range(15)]], 0.022, M(RED), around=6, steps=1, up=(0, 1, 0)))
    parts.append(blob("bell", (0.055, 0.055, 0.055), (0, -0.38, -0.165), M(GOLD), around=12, rings=8))
    parts.append(blob("slit", (0.036, 0.012, 0.010), (0, -0.43, -0.175), M(BLACK), around=8, rings=5))
    parts += grip((0, -0.10, -0.08), (0, -0.02, -0.40), BLUE, 0.08, NAVY)
    parts.append(tube("guard", [(0, -0.09, -0.24), (0, -0.20, -0.26), (0, -0.27, -0.20), (0, -0.28, -0.12)], 0.024, M(BLUE), around=6, steps=2, up=(1, 0, 0)))
    parts.append(tube("trigger", [(0, -0.16, -0.12), (0, -0.19, -0.21)], [0.034, 0.024], M(YELLOW), around=6, steps=1, up=(1, 0, 0)))
    return finish("catfish", parts)


def shot_catfish():
    parts = [ahead(spin([(FUR, [(0.0, -0.13), (0.045, -0.12), (0.10, -0.03), (0.128, 0.06), (0.125, 0.13), (0.085, 0.20), (0.0, 0.225)])], 14, 1.05), (0, 0, 0))]
    parts.append(blob("muzzle", (0.070, 0.05, 0.05), (0, -0.19, -0.03), M(CREAM), around=10, rings=6))
    parts.append(blob("nose", (0.022, 0.018, 0.016), (0, -0.238, -0.005), M(PINK), around=8, rings=5))
    stripes(parts, [(0.01, 0.112), (-0.06, 0.133)], 0.0, 1.05)
    ears(parts, -0.10, 0.10, 0.075, 0.13)
    parts.append(fin([(0, 0.25, 0.14), (0, 0.19, 0.0), (0, 0.25, -0.13)], [(0, 0.10, 0.035), (0, 0.12, 0.0), (0, 0.10, -0.035)], YELLOW, 0.026))
    for s in (-1, 1):
        eye(parts, 0.070 * s, -0.178, 0.056, 0.042, -0.3)
        parts.append(fin([(0.20 * s, 0.05, 0.03), (0.21 * s, 0.05, -0.05), (0.15 * s, 0.0, -0.08)], [(0.10 * s, -0.04, 0.01), (0.105 * s, -0.04, -0.02), (0.10 * s, -0.05, -0.04)], YELLOW, 0.016))
        for k in range(2):
            parts.append(tube("whisker", [(0.06 * s, -0.21, -0.02 - 0.02 * k), (0.17 * s, -0.20, 0.0 - 0.04 * k)], [0.007, 0.004], M(WHITE), around=4, steps=1, up=(0, 1, 0)))
    return finish("shot_catfish", parts)


if __name__ == "__main__":
    build({"catfish": catfish, "shot_catfish": shot_catfish})
