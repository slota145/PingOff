"""The lands of the hug game (docs/references/hug_lands.jpg): assets/models/hugs/<land>_<thing>.glb. Metres, y up, the front looks to +z (towards the player), standing on y = 0.
The game draws all of them as MultiMeshes (scripts/world/hugs/hugs_land.gd): one node = one draw, so everything of a model is in Body; nodes Spin* turn round y,
Lamp* shine. How wide and tall each is, is written in KINDS of scripts/world/hugs/hugs_field.gd too.
Usage: tools/blender/build.sh "hugs_lands.py [name ...]" """
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import factory_parts  # noqa: E402
from factory_parts import NONE, SKIN, SNOW, SNOW_DARK, TAU, WOOD, WOOD_DARK, WOOD_LIGHT, A, Heap, aim, ball, beam, lin, mix, pin, place, put, rbox, rope, rot, round_end, slab, spun  # noqa: E402
from flock_lands import gum, lolly  # noqa: E402
from flock_things import striped  # noqa: E402
from hugs_things import UP, heap_of_snow, lamp_top, save, strip  # noqa: E402
from sea_land import crystals, fern, flat_star, palm, shell  # noqa: E402

RED, CREAM, INK = "#e5383f", "#fff6e6", "#232b3a"


def flat(h, wob, rows, around=36, y0=0.0):
    """Rings of colours on the ground: rows = [(part of the radius, y, colour)] from outside; wob(a) = the radius there."""
    return spun([(r, y0 + y, c) for r, y, c in rows], around, h=h, hard=85, wobble=lambda a, y: wob(a))


def rocks(h, at, r, seed, color="#8d97a8", dark="#5d6779", snow=True, light=None):
    """A boulder with flat sides; snow lies on it."""
    rnd = random.Random(seed)
    n = 8
    off = [rnd.uniform(0.86, 1.12) for _ in range(n)]
    one = Heap()
    rows = [(1.0, 0.0), (1.02, 0.30), (0.80, 0.62), (0.40, 0.78)]
    v = [(q * off[i] * math.sin(TAU * (i + 0.3 * k) / n), y * (1 + 0.12 * math.sin(i * 2 + seed)), q * off[i] * math.cos(TAU * (i + 0.3 * k) / n)) for k, (q, y) in enumerate(rows) for i in range(n)] + [(0, 0.80, 0)]
    for k in range(3):
        for i in range(n):
            j = (i + 1) % n
            p = [A(v[t]) for t in (k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i)]
            nn = np.cross(p[1] - p[0], p[3] - p[0])
            c = mix(dark, light or color, min(1, 0.35 + 0.25 * k + 0.35 * rnd.random()))
            put(one, p, [(0, 1, 2, 3)], A([c] * 4), normals=[nn / np.linalg.norm(nn)] * 4, shade=0.25)
    top = [A(v[3 * n + i]) for i in range(n)]
    put(one, top, [tuple(range(n))], [light or color] * n, normals=[(0, 1, 0)] * n, shade=0)
    place(h, one, at, rot(seed), (r, r, r * 0.86))
    if snow:
        heap_of_snow(h, r * 0.86, r * 0.76, r * 0.42, seed, 14, (at[0], at[1] + r * 0.52, at[2]))
        heap_of_snow(h, r * 1.25, r * 1.05, r * 0.14, seed + 2, 14, at)
    return h


# --- the meadow ---

def fir(h, at, tall, seed=1, green="#2f8a4f", dark="#1c5a3c", night=False):
    """A chubby fir with thick snow on every storey, its green looks out below."""
    snow, snow_low = ("#e9f0ff", "#aebfe8") if night else (SNOW, "#c3dcf3")
    one = Heap()
    spun([(0.075, -0.02, "#6b4226"), (0.055, 0.16, "#96603a")], 7, h=one)
    for k, (r, y, t) in enumerate(((0.33, 0.12, 0.34), (0.265, 0.34, 0.32), (0.19, 0.56, 0.44))):
        n = 14

        def low(a, yy, k=k):
            return 1 + 0.06 * math.cos(a * 7 + k)
        spun([(r * 0.25, y + 0.035, dark), (r * 1.0, y - 0.012, dark), (r * 1.02, y + 0.015, green), (r * 0.82, y + 0.065, mix(green, "#ffffff", 0.08))], n, h=one, hard=60, wobble=low)
        spun([(r * 0.84, y + 0.035, snow_low), (r * 0.90, y + 0.060, snow), (r * 0.70, y + 0.13, snow), (r * 0.34, y + t * 0.75, snow), (0.035 if k == 2 else 0.05, y + t * 0.97, snow), (0, y + t, snow)], n, h=one, hard=85,
             wobble=lambda a, yy, k=k, y=y: 1 + (0.08 if yy < y + 0.07 else 0.02) * math.cos(a * 7 + k + math.pi))
    place(h, one, at, rot(seed), tall)
    return h


def meadow_tree():
    h = fir(Heap(), (0, 0, 0), 3.7)
    heap_of_snow(h, 0.95, 0.80, 0.16, 3)
    save("meadow_tree", {"Body": h}, 0.45)


def meadow_tree_small():
    h = fir(Heap(), (0, 0, 0), 2.5, 2, "#35955a", "#20654a")
    heap_of_snow(h, 0.65, 0.55, 0.12, 5)
    save("meadow_tree_small", {"Body": h}, 0.45)


def meadow_fence():
    """3.2 m along x."""
    h = Heap()
    for i in range(4):
        x = -1.5 + i
        t = 0.80 + 0.06 * (i % 2)
        rbox((0.17, t, 0.17), (x, t / 2, 0), WOOD, 0.025, rot(0.1 * (-1) ** i), h=h, low=WOOD_DARK)
        ball((x, t + 0.01, 0), 0.135, SNOW, SNOW_DARK, 9, 5, (1, 0.75, 1), h, cut=-0.3)
        heap_of_snow(h, 0.30, 0.22, 0.10, i, 9, (x, 0, 0.02))
    for i in range(3):
        for y in (0.33, 0.62):
            d = 0.03 * (-1) ** (i + (y > 0.5))
            beam((-1.5 + i, y - d, 0.03), (-0.5 + i, y + d, 0.03), 0.075, 0.11, "#a9713f", 0.02, h=h)
            if y > 0.5:
                beam((-1.42 + i, y - d + 0.05, 0.03), (-0.58 + i, y + d + 0.05, 0.03), 0.05, 0.10, SNOW, 0.02, h=h)
    save("meadow_fence", {"Body": h}, 0.5)


def meadow_rock():
    h = Heap()
    rocks(h, (0, 0, 0), 0.85, 3)
    rocks(h, (0.95, 0, 0.45), 0.42, 5)
    save("meadow_rock", {"Body": h}, 0.5)


def meadow_stone():
    save("meadow_stone", {"Body": rocks(Heap(), (0, 0, 0), 0.30, 4)}, 0.3)


def meadow_hump():
    """A low heap of snow to walk over."""
    h = Heap()
    heap_of_snow(h, 0.9, 0.6, 0.13, 2, 14)
    heap_of_snow(h, 0.42, 0.30, 0.09, 5, 10, (0.75, 0, 0.35))
    save("meadow_hump", {"Body": h}, 0)


def lake_edge(a):
    return 1 + 0.08 * math.sin(a * 2 + 0.6) + 0.035 * math.sin(a * 3 + 2.0) + 0.02 * math.sin(a * 5)


def meadow_pond():
    """Ice, r = 3, flat enough to run over it."""
    h = Heap()
    k = 3.0
    flat(h, lambda a: k * lake_edge(a) * 1.0, [(1.10, 0.0, SNOW_DARK), (1.06, 0.07, SNOW), (1.0, 0.085, SNOW), (0.975, 0.02, "#5aa9d8"), (0.90, 0.02, "#8fd3f0"), (0.60, 0.02, "#b4e6f8"), (0, 0.02, "#a4def5")], 40)
    for x, z, long, w in ((-0.9, -0.5, 2.2, 0.16), (-0.45, -0.2, 1.4, 0.07), (0.9, 0.7, 1.9, 0.14), (1.25, 0.95, 1.0, 0.06)):  # the light on it
        d = A((0.72, 0, -0.69)) * long / 2
        e = A((0.69, 0, 0.72)) * w
        m = A((x, 0.026, z))
        put(h, [m - d - e, m - d * 1.05 + e, m + d + e, m + d * 1.08 - e], [(0, 1, 2, 3)], ["#e9fbff"] * 4, normals=[(0, 1, 0)] * 4, shade=0)
    for pts in (((-1.6, 0.9), (-1.0, 0.6), (-0.7, 0.9), (-0.1, 0.8)), ((0.3, -1.4), (0.7, -1.0), (1.2, -1.2))):
        rope([(x, 0.024, z) for x, z in pts], 0.018, "#ffffff", 4, h)
    save("meadow_pond", {"Body": h}, 0)


# --- the winter fair ---

def fair_tree():
    h = fir(Heap(), (0, 0, 0), 3.5, 1, "#2f7f6a", "#1b4c50", True)
    g = Heap()
    for i in range(16):
        t = i / 16
        a = i * 2.05
        r = 1.13 * (1 - t) + 0.12
        ball((r * math.sin(a), 0.62 + 2.4 * t, r * math.cos(a)), 0.075, ("#ffd24a", "#ff6a5a", "#6fe08a", "#6ac8ff")[i % 4], around=6, rings=3, h=g, kind="glow")
    save("fair_tree", {"Body": h, "LampLights": g}, 0.4)


def stall(name, one, two, snowy, goods):
    """A market stall 2.6 m wide, its counter and roof look to +z."""
    h, g = Heap(), Heap()
    w, d = 2.3, 1.3
    wood, wood_dark = "#a5683a", "#6d4126"
    n = 8
    for i in range(n):  # the counter
        c = mix(one if i % 2 else two, "#30203a", 0.05) if not snowy else (wood if i % 2 else "#b5773f")
        rbox((w / n - 0.015, 0.80, 0.09), (-w / 2 + (i + 0.5) * w / n, 0.40, d / 2 + 0.42), c, 0.012, h=h)
    for s in (-1, 1):
        rbox((0.08, 0.80, d + 0.32), (s * (w / 2 - 0.03), 0.40, 0.21), wood, 0.012, h=h, low=wood_dark)
        for z in (-1, 1):
            rbox((0.13, 1.72, 0.13), (s * (w / 2 - 0.02), 0.86, z * (d / 2 - 0.02)), "#c08048", 0.02, h=h, low=wood_dark)
    rbox((w + 0.16, 0.09, 0.66), (0, 0.84, d / 2 + 0.22), WOOD_LIGHT, 0.02, h=h, bottom=True)
    rbox((w - 0.1, 1.55, 0.06), (0, 0.78, -d / 2), "#e39a4c", 0.01, h=h, low="#8a4a26")  # its warm back wall
    rbox((w - 0.2, 0.08, 0.30), (0, 1.28, -d / 2 + 0.16), WOOD_LIGHT, 0.01, h=h, bottom=True)
    rnd = random.Random(len(name) * 7 + ord(name[0]))
    for i in range(7):  # goods
        x = -w / 2 + 0.24 + i * (w - 0.48) / 6
        c = goods[i % len(goods)]
        z = d / 2 + 0.36 - 0.20 * (i % 2)
        if i % 3 == 0:
            rbox((0.24, 0.20, 0.22), (x, 0.98, z), c, 0.03, rot(rnd.uniform(-0.3, 0.3)), h=h, top=mix(c, "#ffffff", 0.35))
        elif i % 3 == 1:
            spun([(0.10, 0.88, mix(c, "#30101a", 0.3)), (0.135, 1.04, c), (0.10, 1.05, "#fff0d6"), (0, 1.12, "#fff8ea")], 9, (x, 0, z), h=h)
        else:
            ball((x, 1.0, z), 0.12, c, mix(c, "#30101a", 0.35), 9, 5, h=h)
        if i % 2 == 0:
            ball((x, 1.40, -d / 2 + 0.16), 0.10, goods[(i + 1) % len(goods)], around=7, rings=4, h=h)
    # the roof: two slopes, the ridge along x
    m, rise, over = 9, 0.66, 0.16
    y0 = 1.68
    for s in (-1, 1):
        a, b = A((0, y0 + rise, 0)), A((0, y0, s * (d / 2 + over)))
        out = np.cross((1, 0, 0), b - a)
        out = out / np.linalg.norm(out) * (1 if out[1] > 0 else -1)
        for i in range(m):
            x0, x1 = -(w / 2 + 0.22) + (w + 0.44) * i / m, -(w / 2 + 0.22) + (w + 0.44) * (i + 1) / m
            c = one if i % 2 == 0 else two
            put(h, [(x0, a[1], 0), (x1, a[1], 0), (x1, b[1], b[2]), (x0, b[1], b[2])], [(0, 1, 2, 3)], [c, c, mix(c, "#201838", 0.12)] + [mix(c, "#201838", 0.12)], normals=[out] * 4, shade=0)
            pts = [(x0 + (x1 - x0) * (0.5 - 0.5 * math.cos(math.pi * q / 4)), b[1] - 0.17 * math.sin(math.pi * q / 4), b[2] + 0.01 * s) for q in range(5)]
            put(h, [(x0, b[1], b[2] + 0.01 * s), (x1, b[1], b[2] + 0.01 * s)] + pts[1:-1][::-1], [(0, 1, 2, 3, 4)], [mix(c, "#201838", 0.08)] * 5, normals=[(0, 0, s)] * 5, shade=0)
    for s in (-1, 1):  # gables
        x = s * (w / 2 + 0.02)
        put(h, [(x, y0 + rise - 0.03, 0), (x, y0 + 0.08, d / 2), (x, y0 + 0.08, -d / 2)], [(0, 1, 2)], ["#c98a52", wood, wood], normals=[(s, 0, 0)] * 3, shade=0)
    sn, low = "#eef4ff", "#a9bbe6"
    if snowy:  # thick snow over the whole roof
        p = []
        for t in np.linspace(-1, 1, 11):
            p.append((t * (d / 2 + over + 0.03), y0 + rise * (1 - abs(t) ** 1.25) + 0.10))
        one_ = Heap()
        slab(p + [(d / 2 + over + 0.03, y0 + 0.02), (d / 4, y0 + rise * 0.42), (0, y0 + rise - 0.02), (-d / 4, y0 + rise * 0.42), (-(d / 2 + over + 0.03), y0 + 0.02)], w + 0.52, (0, 0, 0), sn, 0.07, h=one_, side=mix(sn, low, 0.12))
        place(h, one_, (0, 0, 0), rot(math.pi / 2))
        for i in range(8):
            for s in (-1, 1):
                ball((-w / 2 - 0.12 + (w + 0.24) * i / 7, y0 + 0.05, s * (d / 2 + over)), 0.13 + 0.04 * (i % 3 == 1), sn, low, 7, 4, (1.2, 1.0, 0.6), h)
    else:
        rope([(x, y0 + rise + 0.03 + 0.02 * math.sin(x * 5), 0) for x in np.linspace(-w / 2 - 0.26, w / 2 + 0.26, 9)], 0.11, sn, 7, h)
        heap_of_snow(h, 0.62, 0.34, 0.12, 2, 11, (-0.5, y0 + rise * 0.55, -0.45), sn)
    for i in range(12):  # little lights along the roof
        x = -w / 2 - 0.15 + (w + 0.3) * i / 11
        ball((x, y0 - 0.14 - 0.06 * math.sin(math.pi * ((i % 4) / 3)), d / 2 + over + 0.05), 0.058, ("#ffd86a", "#ff7a66", "#8df0a0", "#7fd0ff")[i % 4], around=5, rings=3, h=g, kind="glow")
    ball((0, 1.48, 0.1), 0.13, "#ffe9a0", around=8, rings=5, h=g, kind="glow")
    heap_of_snow(h, w * 0.66, d * 0.95, 0.08, 4, 16, (0, 0, 0.2), "#dfe8fb")
    save("fair_" + name, {"Body": h, "LampLights": g}, 0.55)


def fair_lamps():
    """Two street lamps 5 m apart with a string of lights between them."""
    h, g = Heap(), Heap()
    iron, light = "#3c4a68", "#6a7aa0"
    for s in (-1, 1):
        x = s * 2.5
        spun([(0.20, 0.0, iron), (0.21, 0.10, light), (0.12, 0.16, iron), (0.10, 0.42, light), (0.055, 0.48, iron), (0.045, 2.1, light), (0.08, 2.16, iron), (0, 2.2, iron)], 8, (x, 0, 0), h=h)
        a, b = Heap(), Heap()
        lamp_top(a, b, 2.16, 1.15, iron, light)
        place(h, a, (x, 0, 0))
        place(g, b, (x, 0, 0))
        heap_of_snow(h, 0.42, 0.36, 0.13, s + 2, 10, (x, 0, 0), "#e6eeff")
    pts = [A((2.5 * t, 2.05 - 0.75 * (1 - t * t), 0)) for t in np.linspace(-1, 1, 15)]
    rope(pts, 0.018, "#2a3148", 3, h)
    for i, p in enumerate(pts[1:-1]):
        ball(p - A((0, 0.10, 0)), 0.085, ("#ffd86a", "#ff7a66", "#8df0a0", "#7fd0ff")[i % 4], around=6, rings=4, h=g, size=(1, 1.2, 1), kind="glow")
    save("fair_lamps", {"Body": h, "LampLights": g}, 0.4)


def horse(h, at, turn, coat, saddle):
    one = Heap()
    white, dark = coat, mix(coat, "#8a7a90", 0.45)
    ball((0, 0, 0), 0.17, white, dark, 9, 6, (0.85, 0.85, 1.55), one)
    rope([(0, 0.05, 0.18), (0, 0.22, 0.27), (0, 0.32, 0.30)], 0.09, white, 6, one, sizes=[0.12, 0.09, 0.07])
    ball((0, 0.33, 0.37), 0.075, white, dark, 7, 5, (0.8, 0.85, 1.5), one)
    rope([(0, 0.42, 0.27), (0, 0.28, 0.17), (0, 0.13, 0.10)], 0.045, "#c98a3c", 5, one)
    rope([(0, 0.05, -0.24), (0, 0.02, -0.36), (0, -0.16, -0.40)], 0.045, "#c98a3c", 5, one, sizes=[0.04, 0.055, 0.015])
    ball((0, 0.11, -0.02), 0.13, saddle, around=8, rings=4, h=one, size=(1.05, 0.5, 0.9))
    for x in (-0.08, 0.08):
        for z, q in ((0.17, 0.10), (-0.17, -0.08)):
            rope([(x, -0.06, z), (x, -0.20, z + q), (x, -0.32, z + q * 0.4)], 0.035, white, 4, one)
    place(h, one, at, rot(turn))


def fair_carousel():
    h, t, g = Heap(), Heap(), Heap()
    R = 2.0
    spun([(R * 1.08, 0.0, "#8f2434"), (R * 1.10, 0.10, "#c4373f"), (R * 1.10, 0.10, "#ffce5a"), (R * 1.08, 0.15, "#ffce5a"), (R * 1.0, 0.16, "#e8b56a"), (0, 0.16, "#e8b56a")], 28, h=h)
    heap_of_snow(h, R * 1.3, R * 1.25, 0.05, 2, 24, (0, 0, 0), "#dfe8fb")
    n = 12
    spun([(R * 0.98, 0.0, "#c4373f"), (R * 0.98, 0.13, "#e4545a"), (R * 0.94, 0.15, "#e0a35a"), (0, 0.15, "#c98a4a")], 24, h=t)
    spun([(0.42, 0.15, "#ffce5a"), (0.42, 0.30, "#ffce5a"), (0.34, 0.34, "#fff0d0"), (0.34, 1.75, "#ffe2a8"), (0.55, 1.95, "#ffce5a")], 12, h=t)
    for i in range(n):  # canopy
        a0, a1 = TAU * i / n, TAU * (i + 1) / n
        c = "#e5434a" if i % 2 else "#fff4e4"
        spun([(R * 0.80, 2.10, c), (R * 0.42, 2.52, c), (0.12, 3.02, c), (0, 3.04, c)], 2, h=t, arc=(a0, a1), hard=50)
        c = "#37b3b0" if i % 2 else "#ffd06a"
        spun([(R * 0.78, 1.90, c), (R * 0.84, 1.92, c), (R * 0.84, 2.09, c), (R * 0.79, 2.12, mix(c, "#ffffff", 0.3))], 2, h=t, arc=(a0, a1))
        ball((R * 0.86 * math.sin(a0), 2.00, R * 0.86 * math.cos(a0)), 0.075, "#fff0a8", around=6, rings=4, h=g, kind="glow")
        ball((R * 0.60 * math.sin(a0), 2.36, R * 0.60 * math.cos(a0)), 0.05, "#fff0a8", around=5, rings=3, h=g, kind="glow")
    spun([(R * 0.79, 2.06, "#8a4a38"), (0, 2.09, "#a35a40")][::-1], 20, h=t)
    pin((0, 2.98, 0), (0, 3.42, 0), 0.03, "#ffce5a", 6, h=t)
    slab([(0.0, 0.0), (0.34, 0.09), (0.0, 0.20)], 0.03, (0.02, 3.20, 0), "#e5434a", 0.0, h=t)
    for i in range(6):
        a = TAU * i / 6
        x, z = R * 0.74 * math.sin(a), R * 0.74 * math.cos(a)
        y = 0.62 + 0.14 * (i % 2)
        pin((x, 0.15, z), (x, 1.95, z), 0.03, "#ffce5a", 5, h=t)
        horse(t, (x, y, z), a + math.pi / 2, ("#fffaf2", "#f6d9c0")[i % 2], ("#e5434a", "#37b3b0", "#8a5fd0")[i % 3])
    save("fair_carousel", {"Body": h, "Spin": t, "SpinLamp": g}, 0.5)


def fair_board():
    h = Heap()
    for s, z in ((1, 0.14), (-1, -0.14)):
        t = rot(0, -s * 0.22)
        rbox((0.62, 0.95, 0.05), (0, 0.50, z), "#a5683a", 0.015, t, h=h, bottom=True)
        rbox((0.50, 0.72, 0.03), (0, 0.55, z + s * 0.025), "#2d3a44", 0.008, t, h=h, bottom=True)
    for k, w in enumerate((0.30, 0.36, 0.22)):
        rbox((w, 0.035, 0.01), (0, 0.76 - 0.15 * k, 0.142 - 0.034 * k + 0.02), ("#ffd98a", "#dfeaf2", "#ff9c8a")[k], 0.003, rot(0, -0.22), h=h)
    save("fair_board", {"Body": h}, 0.4)


def fair_crate():
    h = Heap()
    for y in (0.12, 0.33):
        rbox((0.64, 0.17, 0.52), (0, y, 0), WOOD, 0.015, h=h, low=WOOD_DARK)
    for s in (-1, 1):
        rbox((0.08, 0.46, 0.56), (s * 0.29, 0.23, 0), WOOD_LIGHT, 0.012, h=h)
    rbox((0.50, 0.02, 0.44), (0, 0.425, 0), "#5a3420", 0.004, h=h)
    for i in range(6):
        ball((-0.16 + 0.16 * (i % 3), 0.46, -0.10 + 0.20 * (i // 3)), 0.095, ("#e5434a", "#ffb03a", "#e5434a", "#7ac65a")[i % 4], around=7, rings=4, h=h)
    save("fair_crate", {"Body": h}, 0.4)


# --- the land of sweets ---

def candy_lolly(name, colors, r, tall):
    h = Heap()
    one = Heap()
    lolly(one, (0, 0, 0), r, tall, colors, 0.0)
    place(h, one, (0, -0.05, 0), rot(0.25, -0.22))  # it leans back: its face looks up to the player
    spun([(0.42, 0.0, "#f59cbf"), (0.36, 0.06, "#ffc4da"), (0, 0.10, "#ffd3e4")], 12, h=h, hard=80)
    save("candy_" + name, {"Body": h}, 0.4)


def candy_gums():
    h = Heap()
    gum(h, (0, 0, 0), 0.62, "#ffb81c")
    gum(h, (1.02, 0, 0.32), 0.54, "#e8344e")
    gum(h, (0.35, 0, -0.85), 0.50, "#2f96dc")
    save("candy_gums", {"Body": h}, 0.5)


def candy_gums_2():
    h = Heap()
    gum(h, (0, 0, 0), 0.58, "#9a55dc")
    gum(h, (-0.92, 0, 0.35), 0.48, "#35b45a")
    save("candy_gums_2", {"Body": h}, 0.5)


def candy_drop(name, color):
    h = spun([(0.15, 0.0, mix(color, "#501030", 0.3)), (0.17, 0.05, color), (0.11, 0.13, mix(color, "#ffffff", 0.2)), (0, 0.155, mix(color, "#ffffff", 0.5))], 10, hard=80)
    save("candy_" + name, {"Body": h}, 0)


def candy_mint():
    h = Heap()
    for i in range(12):
        c = "#e8404c" if i % 2 else "#fffaf4"
        spun([(0.30, 0.02, mix(c, "#80203a", 0.15)), (0.34, 0.10, c), (0.26, 0.19, c), (0, 0.23, c)], 1, h=h, arc=(TAU * i / 12, TAU * (i + 1) / 12), hard=80)
    save("candy_mint", {"Body": h}, 0)


def cane_line(h, points, r):
    """A candy cane bent along points: rings of red and white."""
    p = A(points, float)
    n = 9
    seg = np.linalg.norm(np.diff(p, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    fine = np.arange(0, s[-1], 0.11)
    q = A([np.interp(fine, s, p[:, k]) for k in range(3)]).T
    d = np.gradient(q, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    side = A((0, 0, 1.0))
    rows = []
    for i in range(len(q)):
        u = np.cross(d[i], side)
        u /= np.linalg.norm(u)
        rows.append([(q[i] + (u * math.cos(TAU * k / n) + side * math.sin(TAU * k / n)) * r, u * math.cos(TAU * k / n) + side * math.sin(TAU * k / n)) for k in range(n)])
    for i in range(len(rows) - 1):
        for k in range(n):
            j = (k + 1) % n
            c = "#e8404c" if (i * 2 + k) % 6 < 3 else "#fffaf4"
            t = [rows[i][k], rows[i][j], rows[i + 1][j], rows[i + 1][k]]
            put(h, [x[0] for x in t], [(0, 1, 2, 3)], [c] * 4, normals=[x[1] for x in t], shade=0.25)
    for i, e in ((0, -1), (len(q) - 1, 1)):
        ball(q[i], r * 1.0, "#fffaf4", around=8, rings=4, h=h)


def hook(x, tall, r=0.26, way=1):
    return [(x, -0.05, 0), (x, tall - r, 0)] + [(x + way * (r - r * math.cos(a)), tall - r + r * math.sin(a), 0) for a in np.linspace(0.3, math.pi, 7)] + [(x + way * 2 * r, tall - r - 0.18, 0)]


def candy_fence():
    """3.2 m along x."""
    h = Heap()
    cane_line(h, hook(-1.5, 1.05), 0.085)
    cane_line(h, hook(0.0, 1.05), 0.085)
    cane_line(h, [(1.5, -0.05, 0), (1.5, 0.85, 0)], 0.085)
    for y in (0.34, 0.64):
        cane_line(h, [(-1.45, y, 0.0), (1.45, y, 0.0)], 0.055)
    for x in (-1.5, 0, 1.5):
        spun([(0.26, 0.0, "#f59cbf"), (0.22, 0.05, "#ffc4da"), (0, 0.09, "#ffd3e4")], 10, (x, 0, 0), h=h, hard=80)
    save("candy_fence", {"Body": h}, 0.35)


def candy_cane():
    h = Heap()
    cane_line(h, hook(-0.3, 2.3, 0.42), 0.15)
    spun([(0.45, 0.0, "#f59cbf"), (0.38, 0.07, "#ffc4da"), (0, 0.12, "#ffd3e4")], 12, (-0.3, 0, 0), h=h, hard=80)
    save("candy_cane", {"Body": h}, 0.35)


def candy_pond():
    """A pond of chocolate (r about 3) with a flat biscuit across it."""
    h = Heap()
    k = 2.9
    flat(h, lambda a: k * lake_edge(a + 1.0), [(1.12, 0.0, "#f28fb6"), (1.07, 0.055, "#ffc0d8"), (1.03, 0.065, "#e0a86a"), (0.985, 0.03, "#b0713c"), (0.97, 0.018, "#4e2a16"), (0.86, 0.018, "#6b3c20"), (0.5, 0.018, "#7d4a2a"), (0, 0.018, "#7a4627")], 40)
    for r, a0, a1 in ((2.2, 0.5, 1.5), (1.5, 1.2, 2.6), (2.1, 3.6, 4.7), (1.3, 4.3, 5.4)):
        rope([(r * math.sin(a), 0.02, r * math.cos(a)) for a in np.linspace(a0, a1, 9)], 0.02, "#a87048", 4, h, sizes=[0.004, 0.02, 0.035, 0.04, 0.04, 0.04, 0.035, 0.02, 0.004])
    b = Heap()
    w, d = 1.45, 6.6
    rbox((w, 0.10, d), (0, 0.05, 0), "#dc9f55", 0.04, h=b, top="#eebc74")
    for s in (-1, 1):
        for i in range(15):
            ball((s * w / 2, 0.05, -d / 2 + (i + 0.5) * d / 15), 0.22, "#f7cf92", "#d0914a", 7, 4, (0.6, 0.34, 1.0), b)
    for i in range(3):
        for j in range(12):
            x, z = (i - 1) * 0.40, -d / 2 + (j + 0.5 + 0.25 * (i % 2)) * d / 12.5
            spun([(0.045, 0.102, "#a86a30"), (0, 0.103, "#a86a30")], 5, (x, 0, z), h=b)
    place(h, b, (0.3, 0, 0), rot(1.05))
    save("candy_pond", {"Body": h}, 0.2)


# --- the beach ---

def beach_palm():
    h = Heap()
    place(h, palm(8.0, 1.6, 0.8, 2, 4.0, 8, ("#3a9a3c", "#8edc4e")), (0, 0, 0), NONE, 0.5)
    place(h, fern(1.5, 7, 3), (-0.25, 0, 0.2), NONE, 0.55)
    spun([(0.75, 0.0, "#dcb26a"), (0.62, 0.07, "#f7dc9c"), (0, 0.13, "#fbe5ae")], 14, h=h, hard=80)
    save("beach_palm", {"Body": h}, 0.3)


SAND, SAND_DARK, SAND_LIGHT = "#eebf6c", "#c78f42", "#fbdc96"


def beach_castle():
    h = Heap()

    def tower(x, z, r, tall, roof=None):
        spun([(r * 1.12, 0, SAND_DARK), (r, 0.15, SAND), (r * 0.94, tall, SAND), (r * 1.12, tall + 0.03, SAND_LIGHT), (r * 1.12, tall + 0.14, SAND_LIGHT), (r * 0.82, tall + 0.14, SAND_DARK), (r * 0.80, tall + 0.08, SAND_DARK), (0, tall + 0.08, SAND_DARK)], 12, (x, 0, z), h=h)
        for i in range(6):
            a = TAU * (i + 0.5) / 6
            rbox((r * 0.42, 0.14, r * 0.30), (x + r * 0.97 * math.sin(a), tall + 0.19, z + r * 0.97 * math.cos(a)), SAND_LIGHT, 0.02, rot(a), h=h)
        if roof:
            spun([(r * 0.74, tall + 0.1, SAND), (r * 0.72, tall + 0.42, SAND), (r * 0.98, tall + 0.42, mix(roof, "#50202a", 0.3)), (r * 0.94, tall + 0.48, roof), (0, tall + 0.48 + r * 1.9, mix(roof, "#ffffff", 0.2))], 12, (x, 0, z), h=h)
        slab([(-0.07, 0), (0.07, 0), (0.07, 0.14), (0, 0.22), (-0.07, 0.14)], 0.03, (x, tall * 0.55, z + r * 0.97), "#7a4c22", 0.0, h=h)
    for x, z, t in ((-0.85, 0.6, 0.75), (0.85, 0.6, 0.75), (-0.8, -0.6, 0.85), (0.8, -0.6, 0.85)):
        tower(x, z, 0.36, t)
    tower(0, -0.15, 0.48, 1.15, "#ee7f6e")
    pin((0, 2.45, -0.15), (0, 2.95, -0.15), 0.022, WOOD_DARK, 5, h=h)
    slab([(0.0, 0.0), (0.36, 0.10), (0.0, 0.22)], 0.03, (0.02, 2.72, -0.15), RED, 0.0, h=h)
    rbox((1.4, 0.62, 0.22), (0, 0.31, 0.62), SAND, 0.03, h=h, low=SAND_DARK, top=SAND_LIGHT)
    for s in (-1, 1):
        rbox((0.22, 0.62, 1.0), (s * 0.85, 0.31, 0), SAND, 0.03, h=h, low=SAND_DARK, top=SAND_LIGHT)
        for i in range(2):
            rbox((0.16, 0.13, 0.22), (s * (0.17 + 0.28 * i), 0.67, 0.62), SAND_LIGHT, 0.02, h=h)
    gate = [(-0.19, 0.0), (0.19, 0.0)] + round_end(0.19, 0, 0.26, 0, math.pi, 7)
    slab(gate, 0.03, (0, 0.0, 0.735), "#7a4c22", 0.0, h=h)
    spun([(1.75, 0.0, SAND_DARK), (1.55, 0.06, "#f3cf88"), (0, 0.10, "#f3cf88")], 18, h=h, hard=80, wobble=lambda a, y: 1 + 0.06 * math.sin(a * 4))
    save("beach_castle", {"Body": h}, 0.6)


def chair(h, at, turn, one, two):
    c = Heap()
    w = 0.62
    seat = [(0.34, 0.62), (0.26, 0.44), (0.18, 0.26), (0.22, 0.06), (0.34, -0.12), (0.52, -0.28), (0.76, -0.44)]  # y, z from its front to its head
    for s in (-1, 1):
        x = s * (w / 2 + 0.04)
        beam((x, 0.02, 0.42), (x, 0.84, -0.50), 0.06, 0.07, WOOD, 0.012, h=c)
        beam((x + 0.02 * s, 0.02, -0.46), (x + 0.02 * s, 0.38, 0.66), 0.06, 0.07, WOOD_LIGHT, 0.012, h=c)
    pin((-w / 2 - 0.08, 0.36, 0.64), (w / 2 + 0.08, 0.36, 0.64), 0.035, WOOD_DARK, 6, h=c)
    pin((-w / 2 - 0.08, 0.82, -0.48), (w / 2 + 0.08, 0.82, -0.48), 0.035, WOOD_DARK, 6, h=c)
    n = 6
    for i in range(n):
        x0, x1 = -w / 2 + w * i / n, -w / 2 + w * (i + 1) / n
        v = [(x, y, z) for y, z in seat for x in (x0, x1)]
        nn = []
        for k in range(len(seat)):
            a, b = seat[max(0, k - 1)], seat[min(len(seat) - 1, k + 1)]
            q = A((0, -(b[1] - a[1]), b[0] - a[0]))
            nn += [q / np.linalg.norm(q)] * 2
        put(c, v, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(seat) - 1)], [one if i % 2 else two] * len(v), normals=nn, shade=0.1)
    place(h, c, at, rot(turn))


def beach_chairs():
    h = Heap()
    chair(h, (-0.55, 0, 0.1), 0.35, "#e8505a", "#fff8ee")
    chair(h, (0.55, 0, -0.15), 0.1, "#3f8fe0", "#fff8ee")
    save("beach_chairs", {"Body": h}, 0.4)


def beach_umbrella():
    h = Heap()
    one = Heap()
    pin((0, -0.1, 0), (0, 2.05, 0), 0.04, "#f4f0e8", 7, h=one)
    n = 8
    for i in range(n):
        c = "#ff7a4a" if i % 2 else "#fff8ea"
        if i % 4 == 1:
            c = "#ffc23a"
        a0, a1 = TAU * i / n, TAU * (i + 1) / n
        spun([(1.20, 1.52, c), (1.16, 1.62, c), (0.72, 1.90, c), (0.0, 2.04, c)], 3, h=one, arc=(a0, a1), hard=80, wobble=lambda a, y, i=i: 1 - 0.05 * math.sin(((a / TAU * n) % 1) * math.pi) * (y < 1.7))
        spun([(0.0, 1.99, mix(c, "#604030", 0.35)), (1.18, 1.52, mix(c, "#604030", 0.35))][::-1], 3, h=one, arc=(a0, a1))
    ball((0, 2.08, 0), 0.06, RED, around=7, rings=4, h=one)
    place(h, one, (0, 0, 0), rot(0.4, 0.0, 0.17))
    spun([(0.30, 0.0, SAND_DARK), (0.24, 0.06, "#f3cf88"), (0, 0.12, "#f7dc9c")], 10, h=h, hard=80)
    save("beach_umbrella", {"Body": h}, 0.3)


def beach_rock():
    h = Heap()
    rocks(h, (0, 0, 0), 0.85, 3, "#a89a8c", "#6f655e", False, "#c9bcac")
    rocks(h, (1.0, 0, 0.4), 0.45, 5, "#a89a8c", "#6f655e", False, "#c9bcac")
    save("beach_rock", {"Body": h}, 0.4)


def beach_shell():
    save("beach_shell", {"Body": Heap().set(shell(0.34, "#f59aa8", "#ffeae4"), (0, 0.05, 0))}, 0)


def beach_shell_2():
    save("beach_shell_2", {"Body": Heap().set(shell(0.28, "#f7b24a", "#fff3da"), (0, 0.05, 0))}, 0)


def beach_star():
    save("beach_star", {"Body": flat_star(0.30, "#f0604a", "#ff9a7a")}, 0)


def beach_grass():
    h = Heap()
    place(h, fern(1.5, 8, 2, ("#3a9a3c", "#8edc4e")), (0, 0, 0), NONE, 0.7)
    save("beach_grass", {"Body": h}, 0)


def beach_pool():
    """A pool of the sea, r = 3, only ankle-deep."""
    h = Heap()
    k = 3.0
    flat(h, lambda a: k * lake_edge(a + 2.4), [(1.14, 0.0, "#e9c078"), (1.08, 0.035, "#d9a95e"), (1.02, 0.02, "#d2a45c"), (1.0, 0.024, "#f4ffff"), (0.95, 0.026, "#f4ffff"), (0.94, 0.02, "#a4ecec"), (0.78, 0.02, "#56d0dc"), (0.45, 0.02, "#2fb0cf"), (0, 0.02, "#2aa6ca")], 44)
    for r, a0, a1 in ((2.35, 0.3, 1.2), (1.9, 1.7, 2.6), (2.3, 3.0, 3.9), (1.7, 4.4, 5.4), (0.9, 0.5, 1.9), (1.0, 3.5, 4.8)):
        rope([(r * lake_edge(a + 2.4) * math.sin(a), 0.022, r * lake_edge(a + 2.4) * math.cos(a)) for a in np.linspace(a0, a1, 9)], 0.02, "#e2fbff", 4, h, sizes=[0.004, 0.02, 0.03, 0.036, 0.036, 0.036, 0.03, 0.02, 0.004])
    save("beach_pool", {"Body": h}, 0)


# --- the room ---

T_RED, T_BLUE, T_YELLOW, T_GREEN, T_ORANGE = "#e4463f", "#3f83c9", "#f6c437", "#4faa4c", "#f08a34"


def cube(h, at, size, color, turn=0.0):
    return rbox((size, size, size), (at[0], at[1] + size / 2, at[2]), color, 0.07, rot(turn), h=h, top=mix(color, "#ffffff", 0.22), low=mix(color, "#30203a", 0.12))


def drum(h, at, r, tall, color):
    return spun([(r, 0, mix(color, "#30203a", 0.15)), (r, tall - 0.06, color), (r - 0.06, tall, mix(color, "#ffffff", 0.25)), (0, tall, mix(color, "#ffffff", 0.25))], 18, at, h=h)


def room_house():
    """Blocks: an orange arch with a red roof, a blue block and an orange drum beside it."""
    h = Heap()
    arch = [(-0.75, 0), (-0.75, 1.0), (0.75, 1.0), (0.75, 0), (0.42, 0)] + [(0.42 * math.cos(a), 0.12 + 0.42 * math.sin(a)) for a in np.linspace(0, math.pi, 9)] + [(-0.42, 0)]
    slab(arch, 0.9, (0, 0, 0), T_ORANGE, 0.05, h=h)
    slab([(-0.86, 0), (0.86, 0), (0, 0.82)], 0.92, (0, 1.02, 0), T_RED, 0.06, h=h)
    cube(h, (1.38, 0, 0.35), 0.95, T_BLUE, 0.2)
    drum(h, (1.45, 0.95, 0.35), 0.36, 0.75, T_GREEN)
    save("room_house", {"Body": h}, 0.6)


def room_tower():
    h = Heap()
    cube(h, (0, 0, 0), 1.15, T_YELLOW, 0.3)
    drum(h, (0, 1.15, 0), 0.42, 0.85, T_RED)
    cube(h, (-1.1, 0, 0.45), 0.7, T_GREEN, -0.25)
    save("room_tower", {"Body": h}, 0.6)


def room_curve():
    """A yellow block with a round slope, a blue cube behind it."""
    h = Heap()
    p = [(-0.8, 0), (-0.8, 1.05), (-0.42, 1.05)] + [(-0.42 + 0.85 * (1 - math.cos(a)), 1.05 - 0.72 * math.sin(a)) for a in np.linspace(0.12, math.pi / 2, 7)] + [(0.8, 0.33), (0.8, 0)]
    slab(p, 0.75, (0, 0, 0.1), T_YELLOW, 0.045, h=h)
    cube(h, (-0.45, 0, -0.80), 0.85, T_BLUE, 0.1)
    save("room_curve", {"Body": h}, 0.6)


def room_brick():
    h = Heap()
    s = 1.35
    rbox((s, 1.0, s), (0, 0.5, 0), T_RED, 0.05, h=h, top="#ee5d52", low="#b8302f")
    for x in (-1, 1):
        for z in (-1, 1):
            spun([(0.23, 1.0, "#b8302f"), (0.23, 1.16, T_RED), (0.19, 1.20, "#f77a6c"), (0, 1.20, "#f77a6c")], 14, (x * s / 4, 0, z * s / 4), h=h)
    save("room_brick", {"Body": h}, 0.6)


def room_crayon(name, color):
    """2.4 m along x, its tip at +x."""
    one = Heap()
    dark, light = mix(color, "#20102a", 0.45), mix(color, "#ffffff", 0.30)
    r = 0.24
    spun([(0, 0.0, dark), (r * 0.9, 0.0, dark), (r, 0.04, light), (r, 0.20, light), (r, 0.20, INK), (r, 0.27, INK), (r, 0.27, color), (r, 0.33, color), (r, 0.33, INK), (r, 0.37, INK), (r, 0.37, color), (r, 1.62, color), (r, 1.62, INK), (r, 1.66, INK),
          (r, 1.66, color), (r, 1.72, color), (r, 1.72, INK), (r, 1.79, INK), (r, 1.79, light), (r, 1.92, light), (r * 0.80, 1.94, color), (r * 0.30, 2.36, mix(color, "#ffffff", 0.12)), (0, 2.40, mix(color, "#ffffff", 0.12))], 14, h=one)
    h = place(Heap(), one, (-1.2, r, 0), rot(0, 0, -math.pi / 2))
    oval = [(0.42 * math.cos(a) - 0.2, 0.13 * math.sin(a)) for a in np.linspace(0, TAU, 15)[:-1]]
    slab(oval, 0.012, (0, 2 * r - 0.012, 0.03), dark, 0.0, UP, h=h)
    save("room_" + name, {"Body": h}, 0.5)


def wheel(h, x, y, z, r, s, color=T_RED):
    m = aim((0, 0, 0), (0, 0, s), (0, 1, 0))
    spun([(r, 0, mix(color, "#30101a", 0.3)), (r, 0.10, color), (r * 0.75, 0.13, color), (r * 0.3, 0.13, T_YELLOW), (0, 0.15, T_YELLOW)], 12, (x, y, z), m, h=h)


def track(h, length, width=0.62):
    n = int(length / 0.42)
    for i in range(n):
        x = -length / 2 + (i + 0.5) * length / n
        rbox((0.20, 0.07, width * 2 + 0.34), (x, 0.035, 0), WOOD_LIGHT if i % 2 else "#d29a5c", 0.015, h=h)
    for s in (-1, 1):
        rbox((length, 0.13, 0.13), (0, 0.12, s * width), "#b57a42", 0.02, h=h, top="#d39a5e")


def room_train():
    """A wooden train on its track, 7 m along x, going to +x."""
    h = Heap()
    track(h, 7.2)
    y = 0.19
    # the engine
    rbox((1.9, 0.16, 0.86), (2.2, y + 0.33, 0), T_RED, 0.03, h=h, bottom=True)
    spun([(0.33, 0, T_BLUE), (0.36, 0.06, "#5fa4e6"), (0.36, 0.98, T_BLUE), (0.30, 1.06, "#f6c437"), (0, 1.09, "#f6c437")], 16, (2.0, y + 0.77, 0), rot(0, 0, -math.pi / 2), h)
    rbox((0.74, 1.02, 0.84), (1.62, y + 0.90, 0), T_RED, 0.04, h=h)
    for s in (-1, 1):
        rbox((0.40, 0.36, 0.03), (1.62, y + 1.05, s * 0.425), "#5a2430", 0.02, h=h)
        for x, r in ((1.55, 0.28), (2.2, 0.20), (2.75, 0.20)):
            wheel(h, x, y + r, s * 0.44, r, s)
    rbox((1.0, 0.13, 1.04), (1.62, y + 1.47, 0), T_YELLOW, 0.05, h=h, top="#ffe07a", bottom=True)
    spun([(0.09, 0, "#2f6cb0"), (0.09, 0.30, T_BLUE), (0.20, 0.42, T_BLUE), (0.20, 0.50, "#5fa4e6"), (0.14, 0.50, "#234a78"), (0, 0.46, "#234a78")], 11, (2.72, y + 1.08, 0), h=h)
    rbox((0.30, 0.26, 0.80), (3.22, y + 0.26, 0), T_RED, 0.03, rot(0, 0, -0.35), h=h, bottom=True)
    for i, (c, load) in enumerate(((T_GREEN, T_ORANGE), (T_YELLOW, T_BLUE))):
        x = -0.05 - 1.72 * i
        rbox((1.35, 0.12, 0.90), (x, y + 0.36, 0), mix(c, "#30203a", 0.2), 0.03, h=h, bottom=True)
        for s in (-1, 1):
            rbox((1.38, 0.46, 0.09), (x, y + 0.64, s * 0.42), c, 0.03, h=h, top=mix(c, "#ffffff", 0.3))
            rbox((0.09, 0.46, 0.90), (x + s * 0.65, y + 0.64, 0), c, 0.03, h=h, top=mix(c, "#ffffff", 0.3))
            for q in (-0.38, 0.38):
                wheel(h, x + q, y + 0.20, s * 0.42, 0.20, s)
        for k in range(3):
            ball((x - 0.36 + 0.36 * k, y + 0.72, 0.05 * (-1) ** k), 0.24, (load, T_RED, "#f7d9a0")[k], mix(load, "#30203a", 0.3), 9, 6, h=h)
        beam((x + 0.65, y + 0.36, 0), (x + 1.05, y + 0.36, 0), 0.07, 0.07, WOOD_DARK, 0.01, h=h)
    save("room_train", {"Body": h}, 0.5)


def room_ball():
    h = Heap()
    for i in range(6):
        c = (T_RED, "#fff8ea", T_BLUE, "#fff8ea", T_YELLOW, "#fff8ea")[i]
        spun([(0.42 * math.cos(b) if k < 8 else 0, 0.42 + 0.42 * math.sin(b), mix(mix(c, "#30203a", 0.3), c, min(1, (k + 1) / 5))) for k, b in enumerate(np.linspace(-math.pi / 2 + 0.05, math.pi / 2, 9))], 3, h=h, arc=(TAU * i / 6, TAU * (i + 1) / 6), hard=80)
    save("room_ball", {"Body": place(Heap(), h, A((0, 0.42, 0)) - rot(0.3, 0.5) @ A((0, 0.42, 0)), rot(0.3, 0.5))}, 0)


def room_block(name, color):
    h = cube(Heap(), (0, 0, 0), 0.46, color)
    save("room_" + name, {"Body": h}, 0.3)


# --- the moon ---

M, M_DARK, M_LIGHT = "#a3a9b8", "#747b90", "#c6cbd7"


def moon_crater():
    """r = 1.7, its rim 0.4 m high."""
    h = Heap()
    spun([(2.15, 0.0, "#959cae"), (1.75, 0.13, M), (1.45, 0.36, M_LIGHT), (1.28, 0.42, "#d6dae4"), (1.14, 0.34, M), (1.06, 0.12, M_DARK), (0.95, 0.03, "#5f667c"), (0.5, 0.02, "#6d748a"), (0, 0.02, "#7a8196")], 28, h=h, hard=45,
         wobble=lambda a, y: 1 + 0.03 * math.sin(a * 3 + 1) + 0.015 * math.sin(a * 7 + 2), tone=lambda a, y: 1 + 0.07 * math.sin(a * 6) * (y < 0.3))
    save("moon_crater", {"Body": h}, 0.4)


def moon_dent():
    """A flat little crater to walk over."""
    h = Heap()
    spun([(0.85, 0.0, "#9aa1b2"), (0.72, 0.045, M_LIGHT), (0.62, 0.03, M_DARK), (0.45, 0.012, "#7d849a"), (0, 0.012, "#8a91a5")], 20, h=h, hard=60, wobble=lambda a, y: 1 + 0.05 * math.sin(a * 3))
    save("moon_dent", {"Body": h}, 0)


def moon_rock():
    h = Heap()
    rocks(h, (0, 0, 0), 0.80, 3, "#9aa1b3", "#5f667c", False, "#c9cedb")
    rocks(h, (0.95, 0, 0.42), 0.36, 6, "#9aa1b3", "#5f667c", False, "#c9cedb")
    save("moon_rock", {"Body": h}, 0.4)


def moon_stone():
    save("moon_stone", {"Body": rocks(Heap(), (0, 0, 0), 0.24, 4, "#9aa1b3", "#5f667c", False, "#c9cedb")}, 0)


def moon_crystal(name, color, light, seed, other=None):
    h = Heap()
    h.set(crystals(6, 1.9, color, light, seed), (0, 0, 0))
    if other:
        h.set(crystals(3, 1.2, *other, seed + 2), (-0.65, 0, 0.35), 1.0)
    save("moon_" + name, {"LampBody": h}, 0)


def moon_rocket():
    h, g = Heap(), Heap()
    spun([(1.35, 0.0, "#5f667c"), (1.38, 0.12, "#8b93a8"), (1.25, 0.20, "#aab1c2"), (0.7, 0.20, "#8b93a8"), (0, 0.20, "#6d748a")], 22, h=h)
    rbox((0.55, 0.10, 0.6), (0, 0.06, 1.45), "#8b93a8", 0.02, rot(0, 0.12), h=h)
    w, w2 = "#f7f8fc", "#c9cfe0"
    spun([(0.30, 0.42, "#4b5268"), (0.40, 0.55, "#7d859c"), (0.42, 0.62, "#7d859c"), (0.52, 0.62, w2), (0.66, 1.15, w), (0.70, 1.75, w), (0.60, 2.45, w), (0.50, 2.80, w), (0.50, 2.80, RED), (0.34, 3.20, "#f05a50"), (0.10, 3.58, "#ff8a7a"), (0, 3.64, "#ff8a7a")],
         20, h=h, hard=50, tone=lambda a, y: 0.93 + 0.07 * math.cos(a - 0.6))
    for y, r in ((2.80, 0.515), (0.70, 0.555)):
        rope([(r * math.sin(a), y, r * math.cos(a)) for a in np.linspace(0, TAU, 21)[:-1]], 0.035, "#c4303a", 5, h, True)
    m = rot(0, math.pi / 2 - 0.12)
    spun([(0.30, 0, "#8b93a8"), (0.32, 0.06, "#c6cddd"), (0.24, 0.10, "#8b93a8")], 16, (0, 2.0, 0.62), m, h)
    spun([(0.24, 0.05, "#2f86c4"), (0.15, 0.09, "#6cc4f2"), (0, 0.10, "#a9e4ff")], 16, (0, 2.0, 0.62), m, g, kind="glow")
    for i in range(4):
        a = TAU * (i + 0.5) / 4
        slab([(0.50, 1.45), (0.80, 1.20), (1.05, 0.75), (1.12, 0.22), (0.92, 0.22), (0.80, 0.62), (0.52, 0.72)], 0.13, (0, 0, 0), RED, 0.03, rot(a), "#b52a36", h)
    save("moon_rocket", {"Body": h, "LampWindow": g}, 0.5)


ALL = {
    "meadow_tree": meadow_tree, "meadow_tree_small": meadow_tree_small, "meadow_fence": meadow_fence, "meadow_rock": meadow_rock, "meadow_stone": meadow_stone, "meadow_hump": meadow_hump, "meadow_pond": meadow_pond,
    "fair_tree": fair_tree, "fair_stall_red": lambda: stall("stall_red", RED, "#fff4e4", False, ("#ffb03a", "#e5434a", "#7ac65a", "#8a5fd0")),
    "fair_stall_blue": lambda: stall("stall_blue", "#3f7fd0", "#f4f4f8", False, ("#ff8a5c", "#ffd23c", "#4fc3d8")), "fair_stall_wood": lambda: stall("stall_wood", "#c8553a", "#fff4e4", True, ("#e5434a", "#ffd23c", "#58b85a", "#ff9cc4")),
    "fair_lamps": fair_lamps, "fair_carousel": fair_carousel, "fair_board": fair_board, "fair_crate": fair_crate,
    "candy_lolly_red": lambda: candy_lolly("lolly_red", ("#ee3b50", "#fff6ea", "#f7a9b4", "#fff6ea"), 1.0, 1.5), "candy_lolly_blue": lambda: candy_lolly("lolly_blue", ("#3f9ff0", "#f0f9ff", "#9ad0ff", "#f0f9ff"), 0.82, 1.2),
    "candy_lolly_green": lambda: candy_lolly("lolly_green", ("#3fae4a", "#f4fbe8", "#a4dc8a", "#f4fbe8"), 0.95, 1.35), "candy_lolly_yellow": lambda: candy_lolly("lolly_yellow", ("#ffb020", "#fff8e4", "#ffd874", "#fff8e4"), 0.72, 1.0),
    "candy_gums": candy_gums, "candy_gums_2": candy_gums_2, "candy_drop_red": lambda: candy_drop("drop_red", "#e8344e"), "candy_drop_blue": lambda: candy_drop("drop_blue", "#2f96dc"), "candy_drop_yellow": lambda: candy_drop("drop_yellow", "#ffb81c"),
    "candy_mint": candy_mint, "candy_fence": candy_fence, "candy_cane": candy_cane, "candy_pond": candy_pond,
    "beach_palm": beach_palm, "beach_castle": beach_castle, "beach_chairs": beach_chairs, "beach_umbrella": beach_umbrella, "beach_rock": beach_rock, "beach_shell": beach_shell, "beach_shell_2": beach_shell_2, "beach_star": beach_star,
    "beach_grass": beach_grass, "beach_pool": beach_pool,
    "room_house": room_house, "room_tower": room_tower, "room_curve": room_curve, "room_brick": room_brick, "room_crayon_orange": lambda: room_crayon("crayon_orange", "#f0923a"), "room_crayon_green": lambda: room_crayon("crayon_green", "#4fae4c"),
    "room_crayon_pink": lambda: room_crayon("crayon_pink", "#dc7fc0"), "room_train": room_train, "room_ball": room_ball, "room_block_blue": lambda: room_block("block_blue", T_BLUE), "room_block_yellow": lambda: room_block("block_yellow", T_YELLOW),
    "moon_crater": moon_crater, "moon_dent": moon_dent, "moon_rock": moon_rock, "moon_stone": moon_stone, "moon_rocket": moon_rocket, "moon_crystal_blue": lambda: moon_crystal("crystal_blue", "#3fa8e6", "#d4f6ff", 3),
    "moon_crystal_purple": lambda: moon_crystal("crystal_purple", "#8a5fe6", "#ecdcff", 5, ("#3fa8e6", "#d4f6ff")),
}

if __name__ == "__main__":
    factory_parts.main(ALL)
