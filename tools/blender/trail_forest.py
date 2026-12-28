"""The snowy forest of the trail (docs/references/trail_lands.jpg, upper left): a log cabin, a snowman, a frozen stream with a wooden bridge, lamps, firs and the gate of ice.
Usage: tools/blender/build.sh "trail_forest.py [land_forest] [gate_forest]". Axes and the empty strip: trail_kit.py."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from floe_kit import M, SNOW, put  # noqa: E402
from floe_north import BRICK, LOGS, PLANKS, STONE, STONE2, TAU, boards, done, door, snow_roof, soft, turned, window  # noqa: E402
from shapes import blob, tube  # noqa: E402
from slide_kit import CARROT, COAL, DARK, log  # noqa: E402
from trail_kit import (ICE0, ICE1, ICE2, Land, boulder, bridge, build, crag, far_fir, fir, garland, gate_place, lantern_post, little_flag, note, short_fence, smooth,  # noqa: E402
                       tuft, wave)

GREY = ("cliff", "#a6aab2")
FLAGS = (("tflag0", "#ef6a6a"), ("tflag1", "#ffc64a"), ("tflag2", "#4f9be0"), ("tflag3", "#55ba78"), ("tflag4", "#f0913f"))


def cabin():
    """Round logs that cross at the corners; the gable with the door looks to -Y."""
    half, deep, high, peak, r = 2.0, 1.75, 2.0, 3.9, 0.165
    parts = [soft((2 * half + 0.3, 2 * deep + 0.3, 0.5), (0, 0, -0.1), STONE2, 0.08)]
    n = 7
    for i in range(n):
        z = 0.24 + i * (high - 0.2) / (n - 1) * 0.98
        for s in (-1, 1):
            parts.append(log((-half - 0.24, s * deep, z), (half + 0.24, s * deep, z), r, LOGS[(i + (s > 0)) % 3], 7))
            parts.append(log((s * half, -deep - 0.24, z + 0.13), (s * half, deep + 0.24, z + 0.13), r, LOGS[(i + 1) % 3], 7))
            for y in (-1, 1):  # light round ends
                parts.append(put(turned([(r * 0.95, 0.0), (r * 0.5, 0.012), (0.0, 0.015)], PLANKS[2], 7), (s * (half + 0.245), y * deep, z), 0, 1, 0, s * math.pi / 2))
                parts.append(put(turned([(r * 0.95, 0.0), (r * 0.5, 0.012), (0.0, 0.015)], PLANKS[2], 7), (s * half, y * (deep + 0.245), z + 0.13), 0, 1, -y * math.pi / 2))
    z, k = high + 0.22, 0
    while z < peak - 0.2:
        w = half * (peak - z) / (peak - high) + 0.05
        for s in (-1, 1):
            parts.append(log((-w, s * deep, z), (w, s * deep, z), r, LOGS[k % 3], 7))
        z, k = z + 0.30, k + 1
    parts += boards(2.75, 2.35, high - 0.30, peak + 0.12)
    parts.append(snow_roof(2.80, 2.46, high - 0.16, peak + 0.22, 0.50, 0.26))
    parts += [put(p, (-0.15, -deep - 0.20, 0.14)) for p in door(0.95, 1.55)]
    parts += [soft((1.3, 0.5, 0.22), (-0.15, -deep - 0.45, 0.06), STONE, 0.05), soft((1.5, 0.45, 0.14), (-0.15, -deep - 0.80, 0.0), STONE2, 0.05)]
    parts += window(0.46, 0.50, (0, -deep - 0.16, 2.72)) + window(0.42, 0.52, (1.22, -deep - 0.16, 1.30))
    for s in (-1, 1):
        parts += window(0.85, 0.75, (s * (half + 0.16), 0.0, 1.30), s * math.pi / 2)
    for i in range(5):
        parts.append(soft((0.62, 0.62, 0.29), (1.15, 0.5, 2.9 + i * 0.27), (BRICK, ("brick2", "#9c5745"))[i % 2], 0.05))
    parts += [soft((0.76, 0.76, 0.14), (1.15, 0.5, 4.18), STONE2, 0.05), put(turned([(0.42, 0.0), (0.44, 0.09), (0.32, 0.18), (0.18, 0.10)], SNOW, 10), (1.15, 0.5, 4.24)),
              put(turned([(0.24, 0.0), (0.0, 0.03)], ("soot", "#3a3440"), 8), (1.15, 0.5, 4.33))]
    for x, y, a, b, c in ((-1.6, -2.0, 0.8, 0.4, 0.34), (1.8, -1.95, 0.7, 0.4, 0.40), (-2.2, 0.6, 0.4, 1.0, 0.36), (2.2, 0.3, 0.4, 1.2, 0.34)):
        parts.append(blob("drift", (a, b, c), (x, y, -0.03), M(SNOW), around=9, rings=5))
    return done("cabin", parts)


def snowman():
    blue, blue2 = ("hat", "#4a90d0"), ("hat2", "#7fb8e8")
    parts = [blob("low", (0.72, 0.70, 0.64), (0, 0, 0.52), M(SNOW), around=16, rings=9), blob("mid", (0.52, 0.50, 0.48), (0, 0, 1.36), M(SNOW), around=14, rings=8), blob("head", (0.42, 0.41, 0.40), (0, 0, 2.02), M(SNOW), around=14, rings=8),
             turned([(0.95, -0.06), (0.80, 0.10), (0.4, 0.2)], SNOW, 12)]
    for x in (-1, 1):
        parts.append(blob("eye", (0.055, 0.04, 0.07), (0.15 * x, -0.37, 2.12), M(COAL), around=7, rings=4))
        parts.append(tube("arm", [(0.42 * x, 0, 1.48), (0.80 * x, -0.05, 1.68), (1.08 * x, -0.05, 2.0)], [0.05, 0.045, 0.03], M(DARK), around=5, steps=1))
        parts += [log((0.90 * x, -0.05, 1.79), (1.18 * x, -0.05, 1.80), 0.028, DARK, 4), log((0.93 * x, -0.05, 1.82), (0.90 * x, -0.05, 2.06), 0.028, DARK, 4)]
    parts.append(blob("nose", (0.075, 0.27, 0.075), (0, -0.58, 2.02), M(CARROT), taper=0.9, around=7, rings=5))
    parts.append(tube("mouth", [(0.17 * k, -0.385 + 0.05 * k * k, 1.86 + 0.05 * k * k) for k in (-1, -0.5, 0, 0.5, 1)], 0.02, M(COAL), around=4, steps=1))
    for z, y in ((1.52, -0.49), (1.28, -0.51), (0.72, -0.70)):
        parts.append(blob("button", (0.06, 0.04, 0.06), (0, y, z), M(COAL), around=6, rings=4))
    parts.append(tube("scarf", [(0.36 * math.cos(a), 0.36 * math.sin(a), 1.73) for a in np.linspace(0, TAU, 12, endpoint=False)], 0.11, M(blue), around=6, steps=1, closed=True))
    parts.append(blob("end", (0.12, 0.05, 0.30), (0.26, -0.50, 1.50), M(blue), rot=(0.15, -0.1, 0), around=6, rings=4))
    parts += [turned([(0.41, 2.22), (0.45, 2.28), (0.42, 2.40)], blue2, 14), turned([(0.40, 2.38), (0.36, 2.58), (0.20, 2.76), (0.02, 2.82)], blue, 14), blob("pompon", (0.14, 0.14, 0.13), (0, 0, 2.88), M(SNOW), around=8, rings=5)]
    return done("snowman", parts, 0.05)


def bare_bush():
    return done("bush", [log((0, 0, -0.1), (0.35 * math.cos(a), 0.25 * math.sin(a), 0.75 - 0.12 * (i % 2)), 0.03, DARK, 3) for i, a in enumerate(np.linspace(0, TAU, 6, endpoint=False))], 0.0)


def land_forest():
    def hills(x, z):
        ridge = smooth((-z - 11.0) / 7.0)
        return ridge * (1.3 * math.sin(x * 0.31 + 0.4) + 0.6 * math.sin(x * 0.83)) + smooth((-z - 6.0) / 4.0) * 0.18 * wave(x, z, 2.0)
    land = Land({"path": "#9ccaea", "edge": "#78aedb"}, hills, 0.75, 1.0)
    # the stream comes down between the firs and ends at the path; the other half begins behind the path and runs to the player
    water = ("#8fdcf2", "#62bfe2", "#3f9ccb", "#6d87ab", "#f4f9ff", "#eef4ff")
    land.channel([(11.8, -18.6), (11.2, -16.0), (12.6, -13.0), (14.4, -10.8), (13.4, -8.6), (12.2, -7.0), (12.0, -5.6)], [0.75, 0.8, 0.95, 1.05, 1.15, 1.2, 1.1], water)
    land.channel([(18.0, 12.6), (17.0, 10.4), (15.0, 8.2), (14.2, 6.0), (14.8, 4.1)], [1.5, 1.4, 1.2, 1.1, 0.95], water)
    wooden = bridge(4.3, 1.8, 0.62)
    land.add(wooden, 13.0, -7.9, 0.10, 1.0, 1.4)
    land.add(bridge(4.0, 1.7, 0.18, rail=0.42), 14.5, 6.9, -0.30, 1.0, 1.3)
    land.add(cabin(), 23.6, -8.0, 0.32, 1.12, 3.3)
    note("steam/forest", [[round(23.6 + 1.12 * (1.15 * math.cos(0.32) - 0.5 * math.sin(0.32)), 2), 5.2, round(-8.0 - 1.12 * (1.15 * math.sin(0.32) + 0.5 * math.cos(0.32)), 2)]])
    land.add(snowman(), 29.3, -5.7, -0.12, 1.0, 1.0)
    # grey cliffs under the snow on the right
    for i, (x, z, r, t) in enumerate(((29.4, -14.6, 1.7, 3.2), (31.8, -13.8, 1.8, 3.8), (34.2, -13.0, 1.7, 3.3), (36.2, -13.6, 1.5, 2.6), (30.4, -12.4, 0.9, 1.4), (33.2, -11.4, 0.8, 1.1), (27.4, -15.8, 1.4, 2.8))):
        land.add(crag(r, t, GREY, i + 3), x, z, 0, 1.0, r * 1.5, -0.2)
    for x, z, turn in ((8.8, -5.3, 0.0), (18.4, -6.5, 0.25), (34.6, -7.9, math.pi - 0.3)):
        land.add(lantern_post, x, z, turn, 1.0, 0.9)
    for x, z, turn in ((19.8, -6.2, 0.45), (27.0, -5.9, -0.35), (31.8, -7.4, -0.35), (3.0, -4.6, 0.2), (8.6, 7.0, 0.35), (19.4, 6.0, 0.35), (22.6, 7.6, 0.1), (32.6, 4.6, 0.25), (36.2, 4.4, -0.25)):
        land.add(short_fence, x, z, turn, 1.0, 0.8)
    # firs: big ones near, small ones on the slope
    big = ((1.8, -7.4, 1.05), (5.4, -6.2, 1.12), (8.0, -8.6, 1.0), (3.6, -10.4, 1.15), (9.0, -12.0, 1.1), (16.6, -9.4, 1.12), (19.4, -10.4, 1.2), (28.0, -10.2, 1.1), (32.4, -9.0, 1.0), (36.6, -9.6, 1.15), (6.2, -13.0, 1.1), (38.4, -11.8, 1.1), (1.4, -13.4, 1.1))
    for i, (x, z, s) in enumerate(big):
        land.add(fir, x, z, i * 1.7, s, 1.75 * s)
    slope = [(0.9, -16.6), (3.2, -16.2), (5.4, -17.0), (7.8, -15.4), (9.4, -17.0), (14.6, -14.6), (16.4, -16.4), (18.6, -14.6), (20.8, -16.6), (22.6, -14.4), (24.6, -16.8), (26.0, -13.4), (28.8, -17.4), (32.4, -17.2), (35.4, -16.9), (37.8, -15.6), (39.2, -17.2), (17.2, -12.2), (13.4, -17.2), (21.6, -12.6)]
    for i, (x, z) in enumerate(slope):
        land.add(far_fir, x, z, i * 2.1, 1.25 + 0.3 * math.sin(i * 1.9), 1.5)
    for i, (x, z, r) in enumerate(((10.2, -5.9, 0.5), (16.0, -7.2, 0.42), (30.9, -8.4, 0.7), (35.6, -7.3, 0.45), (6.8, 8.2, 0.7), (24.8, 9.0, 0.8), (29.6, 7.2, 0.5), (34.4, 4.2, 0.6), (2.2, 8.8, 0.6), (17.4, 4.6, 0.5))):
        land.add(boulder(r, (STONE, GREY)[i % 2], i), x, z, i, 1.0, r * 1.5)
    for i, (x, z) in enumerate(((7.0, -4.0), (17.4, -7.6), (21.0, -5.4), (26.0, -5.0), (30.8, -6.6), (4.4, -4.4), (11.4, 5.4), (21.0, 6.2), (27.4, 7.8), (31.2, 6.4), (1.2, -5.2))):
        land.add(tuft, x, z, i)
    for x, z in ((24.6, 7.9), (35.0, 8.4), (8.0, 7.9)):
        land.add(bare_bush, x, z, x)
    return land.finish()


def gate_forest():
    """An arch of blocks of ice with snow on top and little flags."""
    parts, shades = [], (ICE0, ICE1, ICE2)
    half, foot = 2.62, 2.35
    for s in (-1, 1):
        for k, (w, d, z0, z1) in enumerate(((1.55, 1.45, -0.3, 0.75), (1.25, 1.18, 0.72, 1.58), (1.18, 1.12, 1.55, 2.40))):
            parts.append(soft((w, d, z1 - z0 + 0.02), (s * (half + 0.03 * k), 0, (z0 + z1) / 2), shades[(k + (s > 0)) % 3], 0.13, turn=0.05 * s * (k - 1)))
        parts += [soft((0.95, 1.0, 1.5), (s * (half + 0.90), 0.1, 0.35), shades[1], 0.20, turn=0.3 * s, roll=0.12 * s), blob("cap", (0.60, 0.62, 0.22), (s * (half + 0.88), 0.1, 1.10), M(SNOW), around=10, rings=5),
                  blob("foot", (1.2, 0.95, 0.26), (s * (half + 0.2), -0.1, 0.0), M(SNOW), around=11, rings=5), blob("ledge", (0.30, 0.55, 0.12), (s * (half + 0.62), 0, 0.80), M(SNOW), around=7, rings=4)]
    n = 7
    for k in range(n):  # the bow
        a = math.pi * (k + 0.5) / n
        x, z = -half * math.cos(a), foot + 2.0 * math.sin(a)
        lean = math.atan2(2.0 * math.cos(a), half * math.sin(a))
        big = 1.12 if k == n // 2 else 1.0
        parts.append(soft((1.18 * big, 1.05 * big, 1.02 * big), (x, 0, z + (0.08 if big > 1 else 0)), shades[(k * 2) % 3], 0.13, roll=-lean))
    # gleams on the blocks
    for s in (-1, 1):
        for z in (0.30, 1.15, 1.95):
            for q in (0, 1):
                parts.append(put(soft((0.09, 0.04, 0.42 - 0.12 * q), (0, 0, 0), ("gleam", "#e9f8ff"), 0.015), (s * half - 0.18 + 0.17 * q, -0.60 if z > 0.5 else -0.735, z), 0, 1, 0, 0.45))
    # thick snow lies on the bow
    rows = np.linspace(0.17, 0.83, 9)
    parts.append(tube("snow", [(-(half + 0.44) * math.cos(math.pi * t), 0, foot + 0.06 + 2.42 * math.sin(math.pi * t)) for t in rows], [0.10, 0.30, 0.36, 0.40, 0.44, 0.40, 0.36, 0.30, 0.10], M(SNOW), around=9, steps=2, wide=1.75, up=(0, 1, 0)))
    turnable = parts[-1]
    for v in turnable.data.vertices:  # wide across the gate, soft waves at the edge
        v.co.y *= 1.32 + 0.12 * math.sin(v.co.x * 4)
    parts += garland((-half + 0.62, -0.62, 3.75), (half - 0.62, -0.62, 3.75), 0.10, [FLAGS[i % 5] for i in range(9)], little_flag((1, 0, 0), 0.19, 0.36), 0.03, ("rope", "#d2a66c"))
    return gate_place(done("gate_forest", parts, 0.08))


if __name__ == "__main__":
    build({"land_forest": land_forest, "gate_forest": gate_forest})
