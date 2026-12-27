"""The four lands of the penguin crowd (docs/references/flock_lands.jpg): assets/models/flock/land_{ice,candy,beach,night}.glb, each a piece of road 40 m long that is
laid again and again, and far_<land>.glb, what stands on the horizon and goes along with the camera.
Metres, y up; the road runs from z = 0 to z = -40, 11 m wide, its top at y = 0; the water lies at y = -1.1. Turned round by half a turn the piece fits as well.
Usage: tools/blender/build.sh "flock_lands.py [ice candy beach night]" """
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import factory_parts  # noqa: E402
from factory_parts import A, NONE, SKIN, SNOW, SNOW_DARK, TAU, WOOD, WOOD_DARK, WOOD_LIGHT, Heap, aim, ball, beam, lin, lump, mix, pin, place, put, rbox, rope, rot, spun  # noqa: E402
from flock_things import cap, save, striped  # noqa: E402
from sea_land import chunk, crystals, flat_star, palm, pine, shell, fern  # noqa: E402

LONG, HALF, SEA = 40.0, 5.5, -1.1
UP = (0, 1, 0)


def quad(h, x0, x1, z0, z1, y, color, far=None, kind=SKIN):
    far = color if far is None else far
    return put(h, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(0, 1, 2, 3)], [color, color, far, far], normals=[UP] * 4, shade=0, kind=kind)


def sheet(h, xs, zs, height, color, kind=SKIN):
    """A soft ground: height(x, z), color(x, z)."""
    v = [(x, height(x, z), z) for z in zs for x in xs]
    m = len(xs)
    f = [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(len(zs) - 1) for i in range(m - 1)]
    return put(h, v, f, A([lin(color(x, z)) for z in zs for x in xs]), up=True, shade=0.25, kind=kind)


def deck(h, color, dark, low=SEA - 0.5):
    """The sides of the road down into the water."""
    for s in (-1, 1):
        x = s * (HALF + 0.55)
        put(h, [(x, 0.02, 0), (x, 0.02, -LONG), (x + s * 0.25, low, -LONG), (x + s * 0.25, low, 0)], [(0, 1, 2, 3)], [color, color, dark, dark], normals=[(s, 0.1, 0)] * 4, shade=0)


def finish(name, road, side, glow=None, far=None, far_glow=None):
    nodes = {"Body": road, "Side": side}
    if glow and glow.parts:
        nodes["LampGlow"] = glow
    save("land_" + name, nodes, 0.45)
    factory_parts.reset()
    nodes = {"LampFar": far}
    if far_glow and far_glow.parts:
        nodes["LampFarGlow"] = far_glow
    save("far_" + name, nodes)


def ring_hills(h, count, radius, seed, wide, high, colors, y=SEA - 1, back=0.45, snow=None, kind="glow"):
    """Mountains on the horizon in front of the camera, unlit: they lie in the haze."""
    rnd = random.Random(seed)
    for k in range(count):
        side = -1 if k % 2 else 1
        a = side * (0.16 + (k // 2 + rnd.uniform(0.2, 0.8)) / (count // 2) * 1.15)
        r = radius * rnd.uniform(0.92, 1.1)
        x, z = r * math.sin(a), -r * math.cos(a)
        w, t = wide * rnd.uniform(0.7, 1.35), high * rnd.uniform(0.6, 1.3) * (0.55 + 0.6 * abs(a))
        n = 9
        v, c, f = [], [], []
        pts = [-1 + 2 * i / (n - 1) for i in range(n)]
        for q in pts:
            top = t * max(0.0, 1 - abs(q) ** 1.6) * (1 + 0.16 * math.sin(q * 7 + k)) + 0.4
            for yy, col in ((0, colors[0]), (top * 0.55, colors[1]), (top, snow or colors[2])):
                v.append((x + math.cos(a) * q * w, y + yy, z + math.sin(a) * q * w))
                c.append(lin(col))
        for i in range(n - 1):
            for j in range(2):
                f.append((i * 3 + j, i * 3 + 3 + j, i * 3 + 4 + j, i * 3 + 1 + j))
        put(h, v, f, A(c), normals=[(-math.sin(a), 0, math.cos(a))] * len(v), shade=0, kind=kind)


def cloud(h, at, size, color="#ffffff", dark="#dcecfb", kind="glow", seed=1):
    rnd = random.Random(seed)
    for k, (x, y, r) in enumerate(((0, 0, 1.0), (1.1, -0.12, 0.72), (-1.1, -0.1, 0.78), (2.0, -0.3, 0.45), (-2.0, -0.3, 0.5), (0.5, 0.45, 0.66))):
        ball((at[0] + x * size, at[1] + y * size, at[2] + rnd.uniform(-0.2, 0.2) * size), r * size, color, dark, 10, 6, (1, 0.72, 0.5), h, kind=kind)


# --- the ice sea ---

def ice():
    road, side, far = Heap(), Heap(), Heap()
    xs = [-HALF - 0.6, -4.4, -3.2, -2.6, -1.4, 0, 1.4, 2.6, 3.2, 4.4, HALF + 0.6]
    shade = [0.10, 0.0, 0.55, 0.10, 0.45, 0.0, 0.45, 0.10, 0.55, 0.0, 0.10]
    zs = np.linspace(0, -LONG, 17)
    sheet(road, xs, zs, lambda x, z: 0.0, lambda x, z: mix("#f8fcff", "#cfe6f8", shade[min(range(11), key=lambda i: abs(xs[i] - x))] * (0.72 + 0.28 * math.cos(TAU * z / 20 + x))))
    deck(road, "#a8dcf3", "#4d9fce")
    rnd = random.Random(4)
    n = 12
    for s in (-1, 1):
        for k in range(n):
            z = -(k + 0.5) * LONG / n
            w, t = rnd.uniform(1.15, 1.45), rnd.uniform(0.75, 1.0)
            x = s * (HALF + 0.75)
            rbox((1.25, 1.5, LONG / n - 0.42), (x, 0.02, z), "#a3dbf4", 0.14, rot(rnd.uniform(-0.05, 0.05)), top=SNOW, h=road, low="#5fb0dc")
            place(road, spun([(1.0, -0.42, SNOW_DARK), (1.10, 0.0, SNOW), (0.98, 0.62, SNOW), (0.55, 0.96, SNOW), (0, 1.0, SNOW)], 12, hard=80, wobble=lambda a, y, q=rnd.uniform(0, 6): 1 + (0.10 * math.sin(a * 5 + q) if y < 0 else 0.02)),
                  (x, 0.68, z), NONE, (w * 0.62, 0.42, (LONG / n - 0.30) / 2))
    for s in (-1, 1):
        for x, z, r, tall, trees in ((13.5, -7, 4.6, 1.0, 2), (16.0, -27, 5.4, 1.3, 3), (10.0, -17.5, 1.7, 0.4, 0), (9.3, -35, 1.4, 0.35, 0), (12.0, -38.0, 1.8, 0.4, 0), (8.9, -2.0, 1.1, 0.3, 0)):
            x, z = s * x, z if s > 0 else -LONG - z + 3
            low = tall < 0.6
            side.set(chunk(r, r * 0.85, tall - SEA * 0.45, int(abs(x) * 10 + z), 7 if not low else 6, slant=0.02, thick=0.42, deep=1.5, low=low, taper=0.9), (x, SEA - 0.1, z))
            top = SEA - 0.1 + tall - SEA * 0.45 + 0.35
            for i in range(trees):
                a = 2.1 * i + r
                side.set(pine(3.6 + 1.5 * ((i * 7) % 3) / 2, i + 1), (x + 0.5 * r * math.sin(a), top - 0.1, z + 0.5 * r * math.cos(a)), a)
            if trees:
                side.set(lump((0.7, 0.6, 0.45), SNOW, "#b9d9f2", 3, 8, 3, 0.1, kind=SKIN), (x + 0.45 * r * math.sin(4.9), top - 0.1, z + 0.45 * r * math.cos(4.9)))
        side.set(chunk(6.0, 5.0, 8.5 if s > 0 else 6.5, 11 + s, 7, slant=0.1, thick=0.9, deep=1.5, taper=0.55), (s * 28, SEA, -16 - 10 * (s < 0)))
        side.set(chunk(3.6, 3.4, 4.5, 21 + s, 6, slant=0.15, thick=0.6, deep=1.5, taper=0.6), (s * 33.5, SEA, -22 - 10 * (s < 0)))
    ring_hills(far, 12, 210, 3, 46, 26, ("#b5dcf3", "#c4e4f7", "#e2f2fc"), snow="#f0f8ff")
    for k, (x, y, q) in enumerate(((-95, 62, 9), (70, 74, 10), (-30, 84, 7), (135, 56, 9), (-165, 58, 10))):
        cloud(far, (x, y, -205), q, seed=k)
    finish("ice", road, side, None, far)


# --- the land of sweets ---

def cream(h, at, r, color, dark, turns=3, tall=1.7, cone=True):
    """Soft ice cream: rings that get smaller, a little askew."""
    x, y, z = at
    p = []
    for k in range(turns):
        t0, t1 = k / turns, (k + 1) / turns
        r0, r1 = r * (1 - t0) ** 0.8, r * max(0.0, 1 - t1) ** 0.8
        p += [(r0 * 0.82, y + tall * r * t0, dark), (r0 * 1.04, y + tall * r * (t0 + 0.10), color), (r0 * 0.98, y + tall * r * (t0 + 0.22), color), (max(r1, 0.05 * r), y + tall * r * t1 * 0.99, mix(color, dark, 0.4))]
    p.append((0, y + tall * r * 1.12, color))
    return spun(p, 14, (x, 0, z), h=h, hard=70, wobble=lambda a, yy: 1 + 0.05 * math.sin(a + yy * 3.0 / r))


def waffle(h, at, r, tall, low=0.45):
    """A cone standing on its tip that is cut off."""
    x, y, z = at
    n, m = 14, 6
    v, c, f = [], [], []
    for k in range(m + 1):
        t = k / m
        for i in range(n):
            a = TAU * (i + 0.5 * (k % 2)) / n
            q = r * (low + (1 - low) * t) * (1.0 + 0.035 * ((i + k) % 2))
            v.append((x + q * math.sin(a), y + tall * t, z + q * math.cos(a)))
            c.append(mix("#e9a85a", "#b9722f", 0.75 * ((i + k) % 2)))
    for k in range(m):
        for i in range(n):
            f.append((k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i))
    put(h, v, f, A(c), shade=0.35)
    return spun([(r * 1.10, y + tall * 0.97, "#c98440"), (r * 1.14, y + tall * 1.02, "#eeb469"), (r * 1.04, y + tall * 1.08, "#eeb469")], 14, (x, 0, z), h=h)


def lolly(h, at, r, tall, colors, turn=0.0):
    x, y, z = at
    pin((x, y, z), (x, y + tall, z), 0.12 * r + 0.03, "#fffaf2", 7, h=h)
    n, rings = 24, 5
    m = rot(turn)
    for s in (1, -1):
        v, c, f = [], [], []
        for k in range(rings + 1):
            q = r * k / rings
            for i in range(n):
                a = TAU * i / n + s * 0.42 * k
                v.append(m @ A((q * math.sin(a) * s, q * math.cos(a), s * 0.30 * r * math.sqrt(max(0, 1 - (k / rings) ** 2 * 0.86)))) + A((x, y + tall + r * 0.92, z)))
        for k in range(rings):
            for i in range(n):
                j = (i + 1) % n
                sector = int(i / n * 8) % (len(colors) if len(colors) != 3 else 4) % len(colors)
                w = len(c)
                f.append((w, w + 1, w + 2, w + 3))
                c += [(k * n + i, sector), (k * n + j, sector), ((k + 1) * n + j, sector), ((k + 1) * n + i, sector)]
        vv = [v[i] for i, _ in c]
        nn = [m @ A(((v_ - A((x, y + tall + r * 0.92, z))) @ m) * (0.55 / r, 0.55 / r, 0) + A((0, 0, s))) for v_ in vv]
        put(h, vv, f, A([lin(colors[q]) for _, q in c]), normals=nn, shade=0.3)
    rope([A((x, y + tall + r * 0.92, z)) + m @ A((r * math.sin(a), r * math.cos(a), 0)) for a in np.linspace(0, TAU, 21)[:-1]], 0.17 * r, mix(colors[0], "#ffffff", 0.25), 6, h, True)


def gum(h, at, r, color):
    """A jelly sweet covered with sugar."""
    x, y, z = at
    spun([(r, y - 0.05, mix(color, "#40102a", 0.25)), (r * 1.02, y + 0.15 * r, color), (r * 0.86, y + 0.95 * r, color), (r * 0.62, y + 1.35 * r, mix(color, "#ffffff", 0.25)), (0, y + 1.5 * r, mix(color, "#ffffff", 0.4))], 12, (x, 0, z), h=h, hard=70,
         tone=lambda a, q: 1.0 + 0.16 * (math.sin(a * 23 + q * 31) > 0.55))


def candy():
    road, side, far = Heap(), Heap(), Heap()
    quad(road, -HALF - 0.4, HALF + 0.4, 0, -LONG, 0.0, "#f3c077")
    # the pattern of the waffle: dark grooves and light edges on the slant
    g = 2.0
    for way in (-1, 1):
        for k in range(int(-HALF * 2 / g) - 1, int((LONG + HALF * 2) / g) + 1):
            z0 = -k * g
            for off, w, c in ((0.0, 0.10, "#c98a45"), (0.11, 0.05, "#fbd79a")):
                pts = []
                a, b = (-HALF, z0 + off), (HALF, z0 + off - 2 * HALF)  # falls to the right
                (x0, zz0), (x1, zz1) = a, b
                t0 = max(0.0, zz0 / (zz0 - zz1)) if zz0 > 0 else 0.0
                t1 = min(1.0, (zz0 + LONG) / (zz0 - zz1))
                if t1 <= t0:
                    continue
                for t in (t0, t1):
                    x, z = x0 + (x1 - x0) * t, zz0 + (zz1 - zz0) * t
                    pts += [(way * (x - w * 0.7), 0.006, z), (way * (x + w * 0.7), 0.006, z)]
                put(road, pts, [(0, 1, 3, 2)], [c] * 4, normals=[UP] * 4, shade=0)
    for k in range(1, 8):  # joints of the wafers
        quad(road, -HALF, HALF, -k * 5 + 0.05, -k * 5 - 0.05, 0.010, "#b57739")
    for s in (-1, 1):  # two ribbons of icing
        n = 40
        v = []
        for i in range(n + 1):
            z = -LONG * i / n
            x = s * (1.75 + 0.22 * math.sin(TAU * z / 10))
            w = 0.17 + 0.04 * math.cos(TAU * z / 5)
            v += [(x - w, 0.012, z), (x, 0.07, z), (x + w, 0.012, z)]
        put(road, v, [(3 * i + j, 3 * i + 1 + j, 3 * i + 4 + j, 3 * i + 3 + j) for i in range(n) for j in range(2)], ["#f58fb8", "#ffb4d2", "#f58fb8"] * (n + 1), normals=[(-0.6, 0.8, 0), UP, (0.6, 0.8, 0)] * (n + 1), shade=0)
        # icing that runs from under the edge
        v = []
        for i in range(n * 2 + 1):
            z = -LONG * i / n / 2
            v += [(s * (HALF + 0.3), 0.05, z), (s * (HALF - 0.38 - 0.20 * math.sin(TAU * z / 2.5) - 0.12 * math.sin(TAU * z / 4)), 0.014, z)]
        put(road, v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n * 2)], ["#fff6e8", "#fffaf2"] * (2 * n + 1), normals=[UP] * len(v), shade=0)
        x = s * (HALF + 0.55)
        for k in range(4):  # the edge: candy canes and biscuits in turn
            z = -k * 10.0
            striped(road, (x, 0.30, z - 0.1), (x, 0.30, z - 7.4), 0.42, ("#e8404c", "#fffaf4"), 5, 10)
            rbox((1.0, 0.62, 2.4), (x, 0.28, z - 8.7), "#d99a55", 0.10, h=road, top="#e8b272")
            for q in range(6):
                ball((x + 0.25 * (-1) ** q, 0.60, z - 7.9 - 0.32 * q), 0.05, "#a86a30", around=5, rings=3, h=road, cut=0.0)

    def height(x, z):
        far_ = max(0.0, abs(x) - HALF - 1.0)
        return -0.25 + 0.35 * math.sin(TAU * z / 20 + x * 0.15) * min(1, far_ / 6) + min(3.2, far_ * 0.075) - 0.3 * (far_ < 0.01)
    for s in (-1, 1):
        xs = [s * q for q in (HALF + 0.4, 7.2, 9.5, 13, 18, 25, 36, 52)]
        zs = np.linspace(0, -LONG, 9)
        sheet(side, xs, zs, height, lambda x, z: mix("#ffc3dc", "#ffe39a", 0.5 + 0.5 * math.sin(TAU * z / 40 * 2 + abs(x) * 0.30)) if abs(x) > 7 else lin("#ffb7d5"))

    def on(x, z, sink=0.05):
        return (x, height(x, z) - sink, z)
    items = [("cone", 10.6, -6, 1.35, "#fff3dc", "#e8cfa2"), ("lolly", 8.9, -13.5, 1.25, ("#f0415c", "#fff6ea", "#ffc93f"), 0), ("gum", 8.3, -3.0, 0.62, "#e23b52", 0), ("gum", 8.0, -17.2, 0.55, "#3f8fe0", 0),
             ("cone", 11.5, -21.5, 1.15, "#ff9cc4", "#e06a9b"), ("lolly", 8.7, -26.5, 1.1, ("#58c46a", "#fff6ea", "#ff8a5c"), 0), ("mallow", 9.5, -31.5, 0.8, 0, 0), ("gum", 8.4, -35.5, 0.7, "#ffc227", 0),
             ("lolly", 14.0, -36.0, 1.6, ("#4aa8f0", "#e2f3ff", "#a8d8ff"), 0), ("tree", 14.0, -14.0, 1.9, 0, 0), ("mallow", 13.2, -3, 0.9, 0, 0), ("cone", 18, -29, 1.9, "#8fe0cf", "#58b8a6"), ("tree", 20, -5, 2.6, 0, 0), ("gum", 11.3, -28.0, 0.5, "#9b5fe0", 0)]
    for s in (-1, 1):
        for q, (kind, x, z, r, c, d) in enumerate(items):
            x, z = s * (x + 0.4 * (s < 0) * (q % 3)), z if s > 0 else -LONG - z
            at = on(x, z)
            if kind == "cone":
                waffle(side, at, r, r * 2.6)
                colors = (c, d) if s > 0 or q else ("#ff9cc4", "#e06a9b")
                cream(side, (x, at[1] + r * 2.62, z), r * 1.18, *colors)
                if q % 2 == 0:
                    ball((x, at[1] + r * 2.62 + 1.18 * r * 1.95, z), r * 0.24, "#e2283e", "#8f1326", 8, 5, h=side)
            elif kind == "lolly":
                lolly(side, at, r, r * 2.2, c, s * -0.25)
            elif kind == "gum":
                gum(side, at, r, c)
            elif kind == "mallow":
                spun([(r * 0.9, 0, "#f3d3df"), (r, 0.12 * r, "#fff4f6"), (r, 1.05 * r, "#fff4f6"), (r * 0.88, 1.2 * r, "#ffffff"), (0, 1.22 * r, "#ffffff")], 14, at, h=side, hard=60)
            else:
                for i, (dx, dy, dz, k) in enumerate(((0, 1.4, 0, 1.0), (0.75, 1.1, 0.3, 0.7), (-0.75, 1.15, 0.2, 0.72))):
                    ball((x + dx * r, at[1] + dy * r, z + dz * r), r * k, "#7fc95a" if s > 0 else "#8fdccb", "#3f8f45" if s > 0 else "#4fa896", 10, 7, h=side)
                pin((x, at[1], z), (x, at[1] + r, z), 0.2 * r, "#a9703c", 7, h=side)
                for i in range(9):
                    a = i * 2.4
                    ball((x + 0.93 * r * math.sin(a), at[1] + r * (1.0 + 0.12 * i), z + 0.93 * r * math.cos(a)), 0.13 * r, ("#ff5d7a", "#ffd23c", "#5aa8ff", "#ff9a3c")[i % 4], around=6, rings=4, h=side)
    ring_hills(far, 14, 170, 5, 30, 22, ("#ffc2da", "#ffb0cf", "#fff3f7"), y=-2, snow="#fffafc")
    ring_hills(far, 10, 140, 9, 20, 11, ("#d9b6f2", "#c9a6ec", "#f3e6ff"), y=-2, snow="#fbf4ff")
    for k, (x, y, q) in enumerate(((-75, 48, 8), (65, 56, 9), (120, 44, 8), (-135, 50, 9))):
        cloud(far, (x, y, -165), q, "#fff6ea", "#ffd9e4", seed=k)
    finish("candy", road, side, None, far)


# --- the beach ---

def bamboo(h, a, b, r, knots, color="#d9b250", dark="#a67a2c"):
    a, b = A(a, float), A(b, float)
    pin(a, b, r, color, 8, "#f0d68a", h)
    m = aim(a, b, (0.02, 0.03, 1))
    long = np.linalg.norm(b - a)
    for k in range(1, knots):
        spun([(r * 0.98, -0.05, dark), (r * 1.22, 0.0, color), (r * 0.98, 0.05, dark)], 8, a + (b - a) * k / knots, m, h)
    return long


def beach():
    road, side, far = Heap(), Heap(), Heap()
    rnd = random.Random(8)
    n = 40
    quad(road, -HALF - 0.55, HALF + 0.55, 0, -LONG, -0.12, "#5a3820")
    for k in range(n):
        z0 = -k * LONG / n
        c = mix("#c88f55", "#a86d3b", rnd.uniform(0, 0.8))
        x0, x1 = -HALF - 0.55 - rnd.uniform(0, 0.15), HALF + 0.55 + rnd.uniform(0, 0.15)
        y = rnd.uniform(-0.015, 0.0)
        z1 = z0 - LONG / n + 0.06
        put(road, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(0, 1, 2, 3)], [mix(c, "#ffffff", 0.10), c, mix(c, "#5a3018", 0.12), c], normals=[UP] * 4, shade=0)
        put(road, [(x0, y, z1), (x1, y, z1), (x1, y - 0.10, z1 - 0.06), (x0, y - 0.10, z1 - 0.06)], [(0, 1, 2, 3)], ["#6b4224"] * 4, normals=[UP] * 4, shade=0)
        for i in range(2):  # grain and nails
            gx, gz = rnd.uniform(-4.5, 3.0), z0 - rnd.uniform(0.25, 0.7)
            quad(road, gx, gx + rnd.uniform(0.9, 2.2), gz, gz - 0.035, 0.004, mix(c, "#5a3018", 0.35))
        for s in (-1, 1):
            quad(road, s * 5.2 - 0.05, s * 5.2 + 0.05, z0 - 0.42, z0 - 0.54, 0.005, "#5a3a22")
    deck(road, "#8a5a32", "#5a3820")
    for s in (-1, 1):
        x = s * (HALF + 0.62)
        for k in range(8):
            z = -2.5 - 5.0 * k
            bamboo(road, (x, -0.6, z), (x, 1.55, z), 0.26, 3)
            for y in (0.62, 1.18):
                rope([(x + 0.31 * math.sin(a), y + 0.03 * math.sin(a * 2), z + 0.31 * math.cos(a)) for a in np.linspace(0, TAU, 9)[:-1]], 0.075, "#e6cd96", 5, road, True)
        for y, r in ((0.62, 0.13), (1.18, 0.15)):
            for k in range(8):
                bamboo(road, (x + s * 0.02, y, -5.0 * k), (x + s * 0.02, y, -5.0 * (k + 1)), r, 3, "#e0bc5e")

    def shore(z):
        return 15.0 + 2.2 * math.sin(TAU * z / 40) + 0.9 * math.sin(TAU * z / 20)

    def height(x, z):
        d = abs(x) - shore(z)
        return -0.45 + 0.30 * math.sin(abs(x) * 0.9 + TAU * z / 20) * 0.6 - max(0.0, d + 3.0) * 0.32
    for s in (-1, 1):
        xs = [s * q for q in (HALF + 0.5, 7.5, 9.5, 11.5, 13.5, 15.5, 18, 21)]
        zs = np.linspace(0, -LONG, 17)

        def tone(x, z):
            d = abs(x) - shore(z)
            return mix(mix("#fbe3a6", "#eccb84", 0.5 + 0.5 * math.sin(x * 1.3 + TAU * z / 10)), "#cfa566", min(1, max(0, (d + 2.4) / 1.8)))
        sheet(side, xs, zs, height, tone)
        # foam where the water meets the sand
        v = []
        m = 32
        for i in range(m + 1):
            z = -LONG * i / m
            e = shore(z) - 3.0 + (0.65) / 0.32
            for d, y in ((-0.35, 0.06), (0.55, 0.05)):
                v.append((s * (e + d + 0.25 * math.sin(TAU * z / 5)), SEA + y, z))
        put(side, v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(m)], ["#ffffff", "#d8f6fb"] * (m + 1), normals=[UP] * len(v), shade=0)

    def at(x, z):
        return (x, height(x, z) - 0.05, z)
    for s in (-1, 1):
        for k, (x, z, tall) in enumerate(((9.6, -5.0, 7.6), (11.2, -24.5, 9.0), (9.2, -34.0, 6.6))):
            z = z if s > 0 else -LONG - z
            side.set(palm(tall, 1.5, -s * 1.2, k + 2, 3.6, 7), at(s * x, z))
            side.set(fern(1.5, 7, k + 1), at(s * (x - 0.9), z + 1.1))
        for k, (x, z, r) in enumerate(((8.0, -11.0, 0.95), (9.0, -13.0, 0.6), (8.2, -29.0, 0.85), (10.6, -16.5, 0.8), (7.7, -20.0, 0.5))):
            z = z if s > 0 else -LONG - z
            side.set(shell(r, ("#f7a08f", "#c9a8e8", "#ffc27a")[k % 3], "#fff1e2"), at(s * x, z), k * 1.7)
        for k, (x, z) in enumerate(((8.6, -8.5), (9.8, -20.5), (7.8, -37.5))):
            z = z if s > 0 else -LONG - z
            side.set(flat_star(0.75, "#ff8a4a", "#ffc08a"), at(s * x, z), k)
        side.set(fern(2.0, 9, 5), at(s * 7.7, -1.5 if s > 0 else -38.5))
    for k, (x, z, w) in enumerate(((-62, -150, 26), (70, -165, 30), (128, -130, 22), (-125, -135, 24))):  # small islands
        ball((x, SEA - 0.5, z), w, "#fbe3a6", "#eccb84", 14, 4, (1, 0.08, 0.5), far, cut=0.0, kind="glow")
        for i in range(5):
            ball((x + (i - 2) * w * 0.26, 1.0, z), w * 0.24, "#7cc05a", "#4e9a4c", 9, 4, (1, 0.8, 0.6), far, cut=0.0, kind="glow")
        for i in range(3):
            dx = (i - 1) * w * 0.32
            rope([(x + dx, 2, z + 1), (x + dx + 1.0, 9, z + 1), (x + dx + 3.0, 15 + i, z + 1)], 0.7, "#b98a58", 5, far, kind="glow")
            for q in range(7):
                a = TAU * q / 7
                rope([(x + dx + 3, 15 + i, z + 1), (x + dx + 3 + 3.6 * math.sin(a), 16.5 + i + 1.2 * math.cos(a), z + 1), (x + dx + 3 + 6.4 * math.sin(a), 13.0 + i + 2.6 * math.cos(a), z + 1)], 1, "#63b04e", 3, far, sizes=[0.4, 1.2, 0.1], kind="glow")
    ring_hills(far, 8, 215, 6, 40, 9, ("#a8dbe6", "#8fcdb8", "#9ed9ae"))
    for k, (x, y, q) in enumerate(((-90, 58, 11), (75, 66, 10), (150, 48, 12), (-20, 80, 7), (-165, 46, 11))):
        cloud(far, (x, y, -205), q, seed=k + 5)
    finish("beach", road, side, None, far)


# --- the starry night ---

def mushroom(h, glow, at, r, tall, color, spot="#fff0d8"):
    x, y, z = at
    spun([(r * 0.36, y - 0.1, "#b9a7cf"), (r * 0.26, y + tall * 0.5, "#efe4f2"), (r * 0.30, y + tall, "#fff6ea")], 9, (x, 0, z), h=h)
    dark = mix(color, "#20104a", 0.45)
    spun([(r * 0.28, y + tall * 0.96, "#ffe7a8"), (r * 0.94, y + tall * 0.90, "#f7b96a")][::-1], 14, (x, 0, z), h=glow, kind="glow")
    spun([(r * 0.95, y + tall * 0.90, dark), (r * 1.02, y + tall * 1.0, color), (r * 0.86, y + tall + 0.42 * r, color), (r * 0.45, y + tall + 0.70 * r, mix(color, "#ffffff", 0.15)), (0, y + tall + 0.78 * r, mix(color, "#ffffff", 0.2))], 14, (x, 0, z), h=h, hard=70)
    for i in range(7):
        a, b = i * 2.4, 0.35 + 0.13 * (i % 4)
        p = A((x + 0.98 * r * math.cos(b) * math.sin(a), y + tall + 0.76 * r * math.sin(b) + 0.03, z + 0.98 * r * math.cos(b) * math.cos(a)))
        ball(p, 0.13 * r, spot, around=6, rings=4, h=h, size=(1, 0.6, 1))


def lamp(h, glow, x, z, s):
    iron = "#4a4570"
    spun([(0.34, 0.0, iron), (0.30, 0.16, "#6a6494"), (0.14, 0.30, iron), (0.10, 0.5, iron), (0.085, 3.1, "#6a6494"), (0.14, 3.2, "#6a6494"), (0, 3.4, iron)], 9, (x, 0.3, z), h=h)
    rope([(x, 3.3, z), (x - s * 0.15, 3.95, z), (x - s * 0.7, 4.15, z), (x - s * 1.05, 3.85, z), (x - s * 1.05, 3.6, z)], 0.07, iron, 6, h)
    p = (x - s * 1.05, 3.05, z)
    spun([(0.40, 0.42, iron), (0.42, 0.48, "#6a6494"), (0.12, 0.70, iron), (0, 0.76, iron)], 8, p, h=h)
    spun([(0.0, -0.40, iron), (0.25, -0.36, iron), (0.27, -0.28, "#6a6494")], 8, p, h=h)
    spun([(0.23, -0.29, "#ffcf6a"), (0.32, 0.05, "#fff0b8"), (0.36, 0.42, "#ffd98a")], 8, p, h=glow, kind="glow")


def night():
    road, side, glow, far, far_glow = Heap(), Heap(), Heap(), Heap(), Heap()
    xs = np.linspace(-HALF - 0.1, HALF + 0.1, 9)
    zs = np.linspace(0, -LONG, 33)

    def shine(x, z):
        a = math.sin(TAU * z / 20 + x * 0.55) * 0.6 + math.sin(TAU * z / 13.333 - x * 0.9) * 0.4
        c = mix("#4fc3d8", "#8f6be0", 0.5 + 0.5 * a)
        return mix(c, "#39e0c0", max(0, math.sin(TAU * z / 40 * 3 + x * 0.3)) * 0.45)
    sheet(road, xs, zs, lambda x, z: 0.0, shine, kind="glow")
    rnd = random.Random(12)
    for k in range(70):  # stars in the road
        x, z, r = rnd.uniform(-5, 5), -rnd.uniform(0.6, 39.4), rnd.choice((0.05, 0.07, 0.07, 0.16))
        v = []
        for i in range(8):
            a = TAU * i / 8
            q = r * (1.0 if i % 2 == 0 else 0.30)
            v.append((x + q * math.sin(a), 0.012, z + q * math.cos(a) * 1.5))
        put(glow, v, [tuple(range(8))], ["#ffffff" if k % 3 else "#d9f7ff"] * 8, normals=[UP] * 8, shade=0, kind="glow")
    deck(road, "#6b5fc0", "#2b2a68")
    n = 16
    for s in (-1, 1):
        for k in range(n):
            z = -(k + 0.5) * LONG / n
            c = ("#a79af0", "#8fb8f2", "#b79cf4", "#86d3ee")[k % 4]
            rbox((0.85, 0.62, LONG / n - 0.08), (s * (HALF + 0.5), 0.14, z), c, 0.09, h=road, top=mix(c, "#ffffff", 0.35), low=mix(c, "#30206a", 0.4))
        quad(glow, s * (HALF + 0.04) - 0.05, s * (HALF + 0.04) + 0.05, 0, -LONG, 0.02, "#c9fbff", kind="glow")
        for k in range(4):
            z = -5.0 - 10.0 * k
            lamp(side, glow, s * (HALF + 0.55), z, s)
            q = crystals(3, 1.15, "#8f7bf0", "#d9ccff", k + 1)
            glow.set(q, (s * (HALF + 0.5), 0.42, z - 5.0), k)
        for k, (x, z, r) in enumerate(((12.0, -9.0, 4.2), (14.5, -28.0, 5.2))):
            z = z if s > 0 else -LONG - z
            side.set(chunk(r, r * 0.8, 0.7, 5 + k, 8, colors=("#3c4a7a", "#222a56", "#55689a"), cap="#3f7a72", cap_low="#2a5560", thick=0.4, taper=0.95, slant=0.0, deep=1.0, drip=0.8), (s * x, SEA, z))
            y = SEA + 0.95
            col = (("#8fe6ff", "#e6fbff"), ("#b98cff", "#f0e2ff"))[(k + (s > 0)) % 2]
            glow.set(crystals(6, 4.6 if k == 0 else 5.6, *col, seed=3 + k), (s * (x + 1.0), y, z - 0.6), k + s)
            mushroom(side, glow, (s * (x - 1.6), y, z + 1.5), 1.25, 1.7, "#e2553f" if s < 0 else "#8a5fe0")
            mushroom(side, glow, (s * (x - 2.9), y - 0.1, z + 0.2), 0.62, 0.8, "#e2553f" if s < 0 else "#6f8bf0")
            mushroom(side, glow, (s * (x - 0.4), y - 0.1, z + 2.6), 0.72, 0.9, "#f08a4a" if s < 0 else "#a45fe0")
            for i in range(5):
                side.set(fern(0.8, 5, i, ("#1f6a5c", "#4fc79a")), (s * (x + 0.75 * r * math.sin(i * 1.4)), y - 0.1, z + 0.6 * r * math.cos(i * 1.4)))
    ring_hills(far, 10, 200, 8, 44, 14, ("#2c2f6e", "#3a3c86", "#5a5aa8"))
    for k in range(9):
        a = (-1 if k % 2 else 1) * (0.22 + 0.13 * k)
        cloud(far, (190 * math.sin(a), 10 + 5 * (k % 3), -190 * math.cos(a)), 13 + 3 * (k % 3), "#a9a4e6", "#5a58ac", seed=k)
    rnd = random.Random(3)
    for k in range(150):  # stars
        a, b = rnd.uniform(-1.25, 1.25), rnd.uniform(0.10, 1.0)
        r = rnd.choice((0.35, 0.45, 0.6, 1.1))
        c = A((230 * math.cos(b) * math.sin(a), 230 * math.sin(b), -230 * math.cos(b) * math.cos(a)))
        x_, y_ = A((math.cos(a), 0, math.sin(a))), A((0, 1, 0))
        v = [c + (x_ * math.sin(TAU * i / 8) + y_ * math.cos(TAU * i / 8)) * r * (1 if i % 2 == 0 else 0.35) for i in range(8)]
        put(far_glow, v, [tuple(range(8))], ["#ffffff" if k % 4 else "#ffe9b0"] * 8, normals=[(0, 0, 1)] * 8, shade=0, kind="glow")
    for j, (h0, tall, c0, c1) in enumerate(((58, 34, "#3fe0a0", "#4a4fb0"), (74, 26, "#54d8c8", "#5a3fa8"))):  # the aurora: a curtain that fades
        n = 26
        v, c = [], []
        for i in range(n + 1):
            t = i / n
            a = -0.75 + 1.5 * t + 0.4 * j
            r = 222
            y = h0 + 14 * math.sin(t * 7 + j * 2) + 24 * t
            for q, k in ((0, 0.15), (0.25, 0.85), (1.0, 0.0)):
                v.append((r * math.sin(a), y + tall * q, -r * math.cos(a)))
                c.append(mix("#000000", c0 if q < 0.5 else c1, k * 0.75 * math.sin(math.pi * t) ** 0.6))
        put(far_glow, v, [(3 * i + q, 3 * i + 3 + q, 3 * i + 4 + q, 3 * i + 1 + q) for i in range(n) for q in range(2)], A(c), normals=[(0, 0, 1)] * len(v), shade=0, kind="glowair")
    finish("night", road, side, glow, far, far_glow)


if __name__ == "__main__":
    factory_parts.main({"ice": ice, "candy": candy, "beach": beach, "night": night})
