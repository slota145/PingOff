"""The two finals of the penguin crowd (docs/references/flock_tower.jpg, flock_walrus.jpg): assets/models/flock/{stairs,walrus_hill,giant,trophy,gift}.glb.
Metres, y up. The road comes from +z and ends at z = 0; the final stands behind it.
stairs: six steps of ice in the colours of the rainbow, each STEP high, the highest behind; gifts and coins lie on them, the trophy stands on the top.
giant: the walrus on his sleigh, 8 m tall, front +z; nodes Body, ArmL, ArmR, Laugh (his head), FootL, FootR. Usage: tools/blender/build.sh "flock_finale.py [name ...]" """
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import factory_parts  # noqa: E402
from factory_parts import (GOLD, GOLD_DARK, GOLD_LIGHT, NONE, SKIN, SNOW, SNOW_DARK, WOOD, WOOD_DARK, WOOD_LIGHT, A, TAU, Heap, ball, beam, lin, lump, mix, pin, place, put, rbox, rope, rot, slab, spun)  # noqa: E402
from flock_things import bunting, cap, coin, one, patch, save, soft, striped  # noqa: E402
from football_keepers import ball as egg_ball  # noqa: E402
from football_keepers import cone, cut, ell, melt, onto, skin, slope, turn  # noqa: E402
from kart_soft import rope as soft_rope  # noqa: E402
from sea_creatures import fin, grin  # noqa: E402
from sea_land import chunk  # noqa: E402

STEP = 1.5
COLORS = ("#a673e0", "#58c2ec", "#6fcf74", "#ffd350", "#ff9d4a", "#f2676c")


def ground(h, front, sides, back, y=0.0):
    """A wide field of snow with a cliff of ice down to the water."""
    pts = []
    n = 44
    for i in range(n):
        a = TAU * i / n
        x, z = math.sin(a), math.cos(a)
        k = 1 + 0.05 * math.sin(a * 5 + 1) + 0.04 * math.sin(a * 9)
        pts.append((x * sides * k, (z * (front if z > 0 else back)) * k))
    v, c, f = [], [], []
    for q, yy, col in ((1.02, -1.6, "#4d9fce"), (1.0, -0.35, "#a8dcf3"), (1.02, -0.3, SNOW_DARK), (1.0, 0.0, SNOW), (0.5, 0.0, "#f4faff"), (0.2, 0.0, SNOW)):
        for x, z in pts:
            v.append((x * q, y + yy, z * q))
            c.append(lin(col))
    v.append((0, y, 0))
    c.append(lin(SNOW))
    for k in range(5):
        for i in range(n):
            f.append((k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i))
    f += [(5 * n + i, 5 * n + (i + 1) % n, 6 * n) for i in range(n)]
    return put(h, v, f, A(c), shade=0.2)


def gift_box(h, at, size, color, ribbon, yaw=0.0):
    b = Heap()
    w, t = size
    rbox((w, t, w), (0, t / 2, 0), color, 0.05, h=b, top=mix(color, "#ffffff", 0.18))
    rbox((w * 1.07, t * 0.2, w * 1.07), (0, t * 0.94, 0), mix(color, "#ffffff", 0.12), 0.04, h=b)
    rbox((w * 0.18, t * 1.02, w * 1.10), (0, t * 0.54, 0), ribbon, 0.015, h=b)
    rbox((w * 1.10, t * 1.02, w * 0.18), (0, t * 0.54, 0), ribbon, 0.015, h=b)
    for s in (-1, 1):
        rope([(0, t * 1.05, 0), (s * w * 0.22, t * 1.05 + w * 0.28, 0), (s * w * 0.42, t * 1.05 + w * 0.18, 0), (s * w * 0.24, t * 1.05 + w * 0.03, 0), (0, t * 1.06, 0)], 0.07 * w, ribbon, 5, b)
    ball((0, t * 1.08, 0), 0.09 * w, ribbon, h=b, around=7, rings=4)
    return place(h, b, at, rot(yaw))


def stack(h, at, count, size=0.42):
    flat = rot(0, -math.pi / 2)
    for i in range(count):
        coin(h, (at[0] + 0.03 * math.sin(i * 2.1), at[1] + 0.08 + 0.155 * i, at[2]), rot(i) @ flat, size, 0.15, int(i == count - 1), 12)


def stairs():
    h = Heap()
    ground(h, 9.0, 24.0, 20.0)
    for k in range(6):
        w, z0, z1 = 21.0 - 2.7 * k, -8.6 - 1.25 * k, -17.0
        c = COLORS[k]
        light, dark = mix(c, "#ffffff", 0.42), mix(c, "#30306a", 0.22)
        y0, y1 = STEP * k, STEP * (k + 1)
        place(h, rbox((w, STEP, z0 - z1), (0, 0, 0), c, 0.16, top=light, low=dark), (0, (y0 + y1) / 2, (z0 + z1) / 2))
        rnd = random.Random(k)
        for i in range(4):  # light runs over the ice
            x = -w * 0.42 + w * 0.84 * (i + rnd.uniform(0.1, 0.6)) / 4
            t = rnd.uniform(0.5, 1.2)
            put(h, [(x, y1 - 0.25, z0 + 0.006), (x + t, y1 - 0.25, z0 + 0.006), (x + t - 0.55, y0 + 0.25, z0 + 0.006), (x - 0.55, y0 + 0.25, z0 + 0.006)], [(0, 1, 2, 3)], [mix(c, "#ffffff", 0.25)] * 4, normals=[(0, 0, 1)] * 4, shade=0)
        for s in (-1, 1):
            x = s * (w / 2 - 1.5)
            z = z0 - 0.62
            if k in (0, 1, 2, 5):
                for i, n in enumerate((5, 3, 2) if k < 3 else (3, 2, 2)):
                    stack(h, (x - s * 0.88 * i, y1, z - 0.05 * i), n)
                coin(h, (x + s * 0.72, y1 + 0.40, z + 0.1), rot(s * 0.3, -0.25), 0.42, 0.15, 1)
            if k in (2, 3, 4):
                for i, (g, t, c0, c1) in enumerate(((1.0, 1.0, "#e2475a", "#ffd350"), (0.75, 0.7, "#8f6be0", "#8fe0f0"), (0.7, 0.62, "#4fb865", "#ff8fb8"))):
                    gift_box(h, (x - s * (1.05 * i + (2.7 if k == 2 else 0)), y1, z), (g, t), c0, c1, 0.2 * i)
    for s in (-1, 1):  # the ice wall beside and behind
        for k, (x, z, r, tall) in enumerate(((12.6, -11, 2.6, 3.4), (12.0, -14.5, 3.4, 6.2), (9.5, -18.0, 4.0, 9.6), (17.0, -15.5, 4.2, 5.0), (21.5, -10.0, 3.0, 2.6), (3.2, -20.5, 4.5, 10.4))):
            h.set(chunk(r, r * 0.9, tall, k + 3 * s + 40, 7, slant=0.06, thick=0.7, deep=0.4, taper=0.82), (s * x, 0, z))
        pin((s * 14.5, 0, 1.0), (s * 14.5, 4.4, 1.0), 0.16, WOOD, 8, GOLD, h)
        cap(h, (s * 14.5, 4.4, 1.0), 0.2, 0.9)
        bunting(h, (s * 14.5, 4.2, 1.0), (s * 13.2, 4.0, -9.5), 0.6, 7, size=0.8)
        bunting(h, (s * 14.5, 4.2, 1.0), (s * 24, 3.4, -5), 0.6, 7, size=0.8)
    save("stairs", {"Body": h}, 0.4)


def trophy():
    """The golden fish on its foot, 3 m tall."""
    h = Heap()
    spun([(1.0, 0.0, "#b8761f"), (1.02, 0.22, GOLD_DARK), (0.88, 0.30, GOLD), (0.82, 0.62, GOLD_LIGHT), (0.62, 0.70, GOLD), (0.32, 0.86, GOLD_DARK), (0.26, 1.05, GOLD), (0.40, 1.16, GOLD_LIGHT), (0.30, 1.26, GOLD), (0.42, 1.42, GOLD_DARK)], 18, h=h)
    f = melt(0.2, ell((0, 0, 2.25), (1.25, 0.55, 0.82)), ell((-0.95, 0, 2.2), (0.5, 0.40, 0.48)))
    soft(h, skin(f, (-1.7, -0.8, 1.2), (1.6, 0.8, 3.3), 0.11, 1100, GOLD), field=f)
    for z in (-0.10, 0.12):
        soft(h, soft_rope([(-1.30, -0.22, 2.12 + z), (-1.50, 0, 2.12 + z), (-1.30, 0.22, 2.12 + z)], [0.07, 0.11, 0.07], GOLD_LIGHT, 7, 6, (0, 0, 1)))
    fin([(1.1, 0, 2.35), (1.9, 0, 3.2), (2.1, 0, 2.95), (1.72, 0, 2.3), (2.05, 0, 1.75), (1.8, 0, 1.55), (1.1, 0, 2.1)], 0.13, GOLD_LIGHT, h, low=GOLD_DARK)
    fin([(-0.45, 0, 2.95), (-0.35, 0, 3.45), (0.15, 0, 3.5), (0.7, 0, 3.2), (0.8, 0, 2.8)], 0.11, GOLD_LIGHT, h, low=GOLD_DARK)
    for s in (-1, 1):
        fin([(-0.15, 0.50 * s, 2.15), (0.50, 0.78 * s, 2.35), (0.62, 0.80 * s, 1.95), (0.1, 0.60 * s, 1.75)], 0.06, GOLD_LIGHT, h, low=GOLD_DARK)
        soft(h, egg_ball((-0.88, 0.40 * s, 2.45), (0.17, 0.08, 0.17), GOLD_LIGHT, None, 12, 7))
        soft(h, egg_ball((-0.90, 0.455 * s, 2.45), (0.09, 0.05, 0.09), "#a8641a", None, 9, 6))
        for i in range(4):
            for j in range(4):
                x, z = -0.35 + 0.30 * i + 0.15 * (j % 2), 2.68 - 0.24 * j
                p = [(x + 0.13 * math.cos(a), z + 0.13 * math.sin(a)) for a in (-1.2, 0.0, 1.2)]
                y = [1 - (q[0] / 1.25) ** 2 - ((q[1] - 2.25) / 0.82) ** 2 for q in p]
                if min(y) < 0.08:
                    continue
                soft(h, soft_rope([(q[0], s * (0.55 * math.sqrt(yy) + 0.012), q[1]) for q, yy in zip(p, y)], [0.012, 0.022, 0.012], GOLD_DARK, 5, 3, (0, 1, 0)))
    save("trophy", {"Body": h}, 0.6)


def gift():
    save("gift", {"Body": gift_box(Heap(), (0, 0, 0), (0.9, 0.85), "#e2475a", "#ffd350")})


def walrus_hill():
    """The way of the sleigh: snow to z = -30, then the water of a round bay; cliffs and flags at the sides."""
    h = Heap()
    v, c, f = [], [], []
    n = 20
    for i in range(n + 1):  # a slope between two banks, its end is a bay
        z = 9.0 - 41.0 * i / n
        drop = -1.0 * max(0.0, (-z - 12) / 20) ** 1.3
        wide = 1.0 + 0.10 * math.sin(z * 0.5)
        for x, y, col in ((-26, 1.5, SNOW), (-13, 1.3, SNOW), (-8.6 * wide, 1.15, SNOW_DARK), (-8.0 * wide, 0.05, "#8fcdee"), (-7.4 * wide, 0.0, "#dcebf8"), (-3.0, 0.0, SNOW), (0, 0.0, "#e9f3fc"), (3.0, 0.0, SNOW), (7.4 * wide, 0.0, "#dcebf8"), (8.0 * wide, 0.05, "#8fcdee"), (8.6 * wide, 1.15, SNOW_DARK), (13, 1.3, SNOW), (26, 1.5, SNOW)):
            v.append((x, y + drop * (abs(x) < 8.5), z))
            c.append(lin(col))
    for i in range(n):
        for j in range(12):
            f.append((i * 13 + j, i * 13 + j + 1, (i + 1) * 13 + j + 1, (i + 1) * 13 + j))
    put(h, v, f, A(c), up=True, shade=0.25)
    for s in (-1, 1):
        put(h, [(s * 26, 1.5, 9), (s * 26, 1.5, -32), (s * 26, -1.6, -32), (s * 26, -1.6, 9)], [(0, 1, 2, 3)], ["#a8dcf3", "#a8dcf3", "#4d9fce", "#4d9fce"], normals=[(s, 0, 0)] * 4, shade=0)
        put(h, [(s * 8.6, 1.2, 9.0), (s * 26, 1.5, 9.0), (s * 26, -1.6, 9.0), (s * 6.0, -1.6, 9.0)], [(0, 1, 2, 3)], ["#a8dcf3", "#a8dcf3", "#4d9fce", "#4d9fce"], normals=[(0, 0, 1)] * 4, shade=0)
        put(h, [(s * 8.6, 1.2, -32.0), (s * 26, 1.5, -32.0), (s * 26, -1.6, -32.0), (s * 7.6, -1.6, -32.0)], [(0, 1, 2, 3)], ["#a8dcf3", "#a8dcf3", "#4d9fce", "#4d9fce"], normals=[(0, 0, -1)] * 4, shade=0)
        for k, (x, z, r, tall) in enumerate(((22, -4, 4.5, 3.5), (24, -14, 5.5, 5.5), (17, -26, 4.0, 2.2), (30, -46, 7.0, 6.0), (17.0, -58, 5.0, 4.0))):
            h.set(chunk(r, r * 0.9, tall, k + 3 * s + 70, 7, slant=0.06, thick=0.7, deep=2.4, taper=0.82), (s * x, 1.2 if z > -30 else -1.1, z))
        for z in (4.0, -8.0, -20.0):
            striped(h, (s * 10.2, 1.0, z), (s * 10.2, 3.8, z), 0.24, turns=4, around=12)
            ball((s * 10.2, 4.05, z), 0.33, "#ffffff", SNOW_DARK, 10, 6, h=h)
            spun([(0.34, 3.72, "#b3262f"), (0.36, 3.84, "#e23b40"), (0.2, 3.9, "#e23b40")], 10, (s * 10.2, 0, z), h=h)
        for z in (4.0, -8.0):
            bunting(h, (s * 10.2, 3.6, z), (s * 10.2, 3.6, z - 12), 0.7, 8, size=0.8)
    save("walrus_hill", {"Body": h}, 0.4)


def giant():
    """Built 2 m tall, blown up four times."""
    big = 4.0
    coat, light, dark, puff = "#a5714f", "#e3bd98", "#7a4d36", "#c99772"
    sled = Heap()
    for s in (-1, 1):
        x = s * 1.02
        rail = [(1.75, 0.95), (1.98, 1.02), (2.12, 0.80), (2.05, 0.50), (1.75, 0.22), (1.2, 0.10), (-1.9, 0.10)]
        for a, b in zip(rail, rail[1:]):
            beam((x, a[1], a[0]), (x, b[1], b[0]), 0.20, 0.13, "#cf9550", 0.03, (1, 0, 0), sled)
        for z in (-1.4, -0.4, 0.6, 1.4):
            rbox((0.14, 0.42, 0.14), (x, 0.36, z), WOOD_DARK, 0.02, h=sled)
        beam((x, 0.62, -1.95), (x, 0.62, 1.72), 0.16, 0.16, WOOD, 0.03, (1, 0, 0), sled)
    for k in range(9):
        z = -1.8 + 0.42 * k
        rbox((2.45, 0.12, 0.38), (0, 0.72, z), mix("#d9a05c", "#b97c40", 0.5 * (k % 2)), 0.03, h=sled, top=mix("#e8b673", "#c98d4e", 0.5 * (k % 2)))
    y0 = 0.76
    b = melt(0.30, ell((0, 0.05, 0.66), (0.98, 0.88, 0.70)), ell((0, 0.08, 1.22), (0.70, 0.62, 0.62)))
    b = cut(0.05, b, lambda p: -p[:, 2] + 0.02)
    belly = lambda p: np.where(p[:, 1] < 0.1, np.hypot(p[:, 0] / 0.74, (p[:, 2] - 0.72) / 0.72) - 1, 1.0)  # noqa: E731
    body = Heap()
    soft(body, skin(b, (-1.2, -1.1, -0.05), (1.2, 1.1, 2.1), 0.075, 1900, coat, [(belly, light)]), field=b)
    for i in range(3):  # folds under the chin
        t = np.linspace(-1, 1, 7)
        p = onto(b, t * (0.40 - 0.05 * i), 1.42 - 0.11 * i - 0.10 * (1 - t * t), -2.0)
        soft(body, soft_rope(p, [0.004, 0.02, 0.024, 0.02, 0.004], "#c99f7a", 12, 5, (0, 0, 1)))
    neck = (0, 0.0, 1.55)
    g = melt(0.16, ell((0, 0, 0.33), (0.52, 0.48, 0.52)), ell((0, 0.05, -0.05), (0.58, 0.52, 0.34)))
    muz = melt(0.06, ell((0.17, -0.42, 0.28), (0.25, 0.20, 0.19)), ell((-0.17, -0.42, 0.28), (0.25, 0.20, 0.19)))
    both = melt(0.05, g, muz)
    head = Heap()
    soft(head, skin(g, (-0.8, -0.7, -0.45), (0.8, 0.7, 1.0), 0.06, 1000, coat), field=both, blush=[((0.36, -0.40, 0.42), (0.13, 0.15, 0.10), "#ff9a8a"), ((-0.36, -0.40, 0.42), (0.13, 0.15, 0.10), "#ff9a8a")])
    # the laughing mouth hangs under the muzzle
    soft(head, egg_ball((0, -0.43, 0.06), (0.24, 0.13, 0.22), "#7a2028", None, 16, 10))
    soft(head, egg_ball((0, -0.50, -0.02), (0.15, 0.09, 0.12), "#ff8f96", None, 12, 7))
    soft(head, skin(muz, (-0.6, -0.75, 0.0), (0.6, -0.1, 0.6), 0.045, 620, puff), field=both)
    soft(head, egg_ball((0, -0.62, 0.42), (0.115, 0.075, 0.075), "#54332b", None, 12, 8))
    for s in (-1, 1):
        soft(head, soft_rope([(s * 0.17, -0.50, 0.16), (s * 0.18, -0.56, -0.06), (s * 0.15, -0.55, -0.26)], [0.065, 0.055, 0.012], "#fff6e2", 7, 8))
        k = np.linspace(-1, 1, 7)
        p = onto(g, s * 0.24 + k * 0.095, 0.585 + (0.5 - k * k) * 0.075, -2.0)
        soft(head, soft_rope(p - A((0, 0.008, 0)), [0.010, 0.026, 0.030, 0.026, 0.010], "#2b1a18", 11, 6))
        p = onto(g, s * 0.24 + k * 0.08, 0.74 + (0.5 - k * k) * 0.04, -2.0)
        soft(head, soft_rope(p, [0.012, 0.028, 0.030, 0.028, 0.012], dark, 8, 5))
        for i in range(3):
            at = A((s * 0.36, -0.52, 0.33 - 0.06 * i))
            soft(head, soft_rope([at, at + A((s * 0.24, -0.05, 0.07 - 0.05 * i)), at + A((s * 0.46, 0.03, 0.05 - 0.10 * i))], [0.010, 0.009, 0.003], "#fff0dc", 6, 3))
            for j in range(2):
                q = onto(muz, [s * (0.18 + 0.07 * j)], [0.36 - 0.06 * i], -1.5)[0]
                soft(head, egg_ball(q, (0.012, 0.012, 0.012), "#7c5340", None, 5, 3))
    arm = melt(0.10, cone((0, 0, 0), (0, -0.10, -0.42), 0.20, 0.17), ell((0, -0.16, -0.60), (0.115, 0.24, 0.25)))
    for q in (-0.12, 0.0, 0.12):
        arm = melt(0.03, arm, ell((0, -0.16 + q, -0.80), (0.075, 0.062, 0.12)))
    foot = melt(0.08, cone((0, 0.10, 0.0), (0, -0.20, 0.10), 0.20, 0.18), ell((0, -0.34, 0.24), (0.20, 0.12, 0.26)))
    for q in (-0.15, 0.0, 0.15):
        foot = melt(0.03, foot, ell((q, -0.40, 0.50), (0.075, 0.075, 0.12)))
    lift = (0, y0, 0)
    nodes = {"Body": (one(sled), lift), "Belly": (one(body), lift), "Laugh": (one(head), (0, y0 + neck[2], 0))}
    for s, tag in ((-1, "L"), (1, "R")):
        a, q = Heap(), Heap()
        soft(a, skin(arm, (-0.4, -0.6, -1.05), (0.4, 0.4, 0.35), 0.055, 620, coat), field=arm)
        nodes["Arm" + tag] = (one(a), (s * 0.70, y0 + 1.28, 0.14))
        soft(q, skin(foot, (-0.4, -0.8, -0.3), (0.4, 0.5, 0.8), 0.055, 560, coat), field=foot)
        nodes["Foot" + tag] = (one(q), (s * 0.62, y0 + 0.22, 0.74))
    # the sleigh lies on the floor, not lifted
    nodes["Body"] = (one(sled), (0, 0, 0))
    out = {}
    for name, (h, at) in nodes.items():
        grown = Heap().set(h, (0, 0, 0), 0, big)
        out[name] = (grown, tuple(q * big for q in at))
    save("giant", out, 0.4)


if __name__ == "__main__":
    factory_parts.main({"stairs": stairs, "trophy": trophy, "gift": gift, "walrus_hill": walrus_hill, "giant": giant})
