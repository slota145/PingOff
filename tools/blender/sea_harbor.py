"""Buildings of the home harbour of the galleon game (sea_islands.py): stalls, houses, lighthouse, crane, boats. Godot axes, the front looks along +z.
Every function returns heaps standing on (0, 0, 0): the full one, the simple one and, where something shines, its lights."""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sea_land import (A, STONE, STONE_DARK, STONE_LIGHT, TAU, WOOD, WOOD_DARK, WOOD_LIGHT, Heap, barrel, box, crate, disc, lathe, lin, lump, mix, post, put, rope, rot, sag, solid)  # noqa: E402

CREAM, CREAM_DARK = "#fff0d2", "#ecd2a4"
RED, WHITE = "#e8483f", "#fffaf0"


def awning(h, wide, deep, y0, y1, colors, count=8, z=0.0, low=False):
    """A striped cloth roof from y1 (behind) down to y0 (in front), with a scalloped edge."""
    if low:
        for s in range(4):
            a, b = -wide / 2 + wide * s / 4, -wide / 2 + wide * (s + 1) / 4
            put(h, [(a, y0 - 0.2, z + deep / 2), (b, y0 - 0.2, z + deep / 2), (b, y1, z - deep / 2), (a, y1, z - deep / 2)], [(0, 1, 2, 3)], [lin(colors[s % 2])] * 4, up=True, shade=0.2)
        return
    prof = [(deep / 2 + 0.10, y0 - 0.42), (deep / 2 + 0.08, y0), (0.16 * deep, y0 + (y1 - y0) * 0.48), (-deep / 2, y1), (-deep / 2 - 0.05, y1 - 0.35)]
    for s in range(count):
        a, b = -wide / 2 + wide * s / count, -wide / 2 + wide * (s + 1) / count
        c = colors[s % 2]
        m = (a + b) / 2
        v, f = [], []
        for k, (d, y) in enumerate(prof):
            v += [(a, y + (0.14 if k == 0 else 0), z + d), (m, y - (0.10 if k == 0 else -0.04), z + d), (b, y + (0.14 if k == 0 else 0), z + d)]
        for k in range(len(prof) - 1):
            for i in range(2):
                f.append((k * 3 + i, k * 3 + i + 1, k * 3 + 4 + i, k * 3 + 3 + i))
        col = [mix(c, "#7a4a4a", 0.22) if k == 0 else lin(c) if k == 1 else mix(c, "#ffffff", 0.25) for k in range(len(prof)) for _ in range(3)]
        n = [(0, 0.2, 1) if k < 2 else (0, 1, 0.5) if k < 4 else (0, 0.3, -1) for k in range(len(prof)) for _ in range(3)]
        put(h, v, f, A(col), normals=[np.array(q) / np.linalg.norm(q) for q in n], shade=0.25)


def stall(colors=(RED, WHITE), goods=("#ff9d3c", "#e8483f", "#7cc84a"), wide=4.4, seed=1):
    """A market stall: a counter with goods under a striped roof, 3.6 m high."""
    h, low = Heap(), Heap()
    rnd = random.Random(seed)
    d = 2.6
    for x in (-wide / 2 + 0.15, wide / 2 - 0.15):
        post((x, -0.3, d / 2 - 0.1), (x, 2.75, d / 2 - 0.1), 0.11, WOOD, 6, h=h)
        post((x, -0.3, -d / 2 + 0.1), (x, 3.55, -d / 2 + 0.1), 0.11, WOOD, 6, h=h)
    n = 6
    for k in range(n):
        x = -wide / 2 + wide * (k + 0.5) / n
        box((wide / n - 0.05, 0.95, 0.12), (x, 0.47, d / 2 - 0.25), mix(WOOD, WOOD_LIGHT, 0.45 + 0.4 * (k % 2)), h=h)
    for x in (-wide / 2 + 0.1, wide / 2 - 0.1):
        box((0.12, 0.95, 1.3), (x, 0.47, d / 2 - 0.85), WOOD, h=h)
    box((wide + 0.15, 0.14, 1.5), (0, 1.0, d / 2 - 0.85), WOOD_LIGHT, h=h, bevel=0.04)
    box((wide, 1.5, 0.1), (0, 1.2, -d / 2 + 0.05), WOOD_DARK, h=h)
    for k in range(3):  # trays with heaps of goods
        x = (k - 1) * wide / 3.1
        box((wide / 3.4, 0.18, 1.0), (x, 1.15, d / 2 - 0.80), WOOD_DARK, h=h, tilt=0.18)
        c = goods[k % len(goods)]
        for i in range(5):
            q = (x + (i % 3 - 1.0) * wide / 3.4 * 0.31 + (0.17 if i > 2 else 0), 1.27 + (0.03 if i < 3 else 0.12), d / 2 - 0.58 - 0.38 * (i // 3) + rnd.uniform(-0.04, 0.04))
            h.set(lump((0.21, 0.21, 0.19), mix(c, "#ffffff", rnd.uniform(0, 0.25)), mix(c, "#7a2f3a", 0.35), 1, 5, 2, 0, low=-0.6), q)
    awning(h, wide + 0.5, d + 0.6, 2.85, 3.75, colors)
    awning(low, wide + 0.5, d + 0.6, 2.85, 3.75, colors, low=True)
    box((wide, 1.0, 1.4), (0, 0.5, d / 2 - 0.85), WOOD, h=low, top=goods[0])
    return h, low


def cottage(wide=5.6, deep=5.0, wall=3.0, tall=6.2, roof=("#e2573f", "#b83a30")):
    """A house with a steep red roof, a little window in it and a chimney."""
    h, low, glow = Heap(), Heap(), Heap()
    w, d = wide / 2, deep / 2
    for g in (h, low):
        box((wide, wall + 0.5, deep), (0, wall / 2 - 0.25, 0), CREAM, h=g)
        for s in (-1, 1):  # the gables look along x
            put(g, [(s * w, wall, -d), (s * w, wall, d), (s * w, tall - 0.25, 0)], [(0, 1, 2)], [lin(CREAM)] * 3, normals=[(s, 0, 0)] * 3, shade=0.2)
    box((wide + 0.24, 0.7, deep + 0.24), (0, 0.10, 0), STONE_LIGHT, h=h)
    for x in (-w, 0.95, w):
        for z in (d, -d):
            box((0.24, wall, 0.12), (x * 0.98, wall / 2, z * 1.01), WOOD, h=h)
    for z in (-d, d):
        box((wide + 0.1, 0.24, 0.14), (0, wall - 0.1, z * 1.01), WOOD, h=h)
        for s in (-1, 1):
            box((0.12, wall, 0.24), (s * w * 1.01, wall / 2, z * 0.97), WOOD, h=h)
    for s in (-1, 1):
        box((0.12, 0.22, deep), (s * w * 1.012, wall - 0.05, 0), WOOD, h=h)
        box((0.12, tall - wall - 0.5, 0.2), (s * w * 1.012, (wall + tall) / 2 - 0.25, 0), WOOD, h=h)
    # the roof: rows of thick tiles
    over = 0.55
    rows = 5
    long = math.hypot(d + over, (tall - wall) * (d + over) / d)
    slope_ = math.atan2(tall - wall, d)
    for s in (-1, 1):
        for k in range(rows):
            t0, t1 = k / rows, (k + 1) / rows
            z0, z1 = s * (d + over) * (1 - t0), s * (d + over) * (1 - t1)
            y0, y1 = tall - (tall - wall) / d * abs(z0), tall - (tall - wall) / d * abs(z1)
            n = 8
            v, f, c = [], [], []
            for i in range(n):
                xa, xb = -w - 0.45 + (wide + 0.9) * i / n, -w - 0.45 + (wide + 0.9) * (i + 1) / n
                b = len(v)
                m = (xa + xb) / 2
                v += [(xa, y0 + 0.10, z0), (m, y0 + 0.02, z0 + s * 0.12), (xb, y0 + 0.10, z0), (xb, y1 + 0.02, z1), (xa, y1 + 0.02, z1), (xa, y0 - 0.12, z0), (m, y0 - 0.20, z0 + s * 0.12), (xb, y0 - 0.12, z0)]
                v = [(p[0], p[1] + (0.12 if j % 8 in (0, 1, 2) else 0), p[2]) if j >= b else p for j, p in enumerate(v)]
                f += [(b, b + 1, b + 2, b + 3, b + 4), (b + 5, b + 6, b + 1, b), (b + 6, b + 7, b + 2, b + 1)]
                tone = mix(roof[0], roof[1], 0.65 * (((i * 3 + k * 5) % 7) / 6))
                c += [mix(tone, "#ffffff", 0.10)] * 3 + [mix(tone, roof[1], 0.35)] * 2 + [lin(roof[1])] * 3
            put(h, v, f, A(c), normals=[(0, math.cos(slope_), s * math.sin(slope_))] * len(v), shade=0.2)
        v = [(-w - 0.45, wall - (tall - wall) / d * over, s * (d + over)), (w + 0.45, wall - (tall - wall) / d * over, s * (d + over)), (w + 0.45, tall + 0.1, 0), (-w - 0.45, tall + 0.1, 0)]
        put(low, v, [(0, 1, 2, 3)], [mix(*roof, 0.3)] * 4, up=True, shade=0.25)
        put(h, A(v) - (0, 0.16, 0), [(0, 1, 2, 3)], [lin(WOOD_DARK)] * 4, normals=[(0, -1, 0)] * 4)
    rope([(-w - 0.5, tall + 0.10, 0), (w + 0.5, tall + 0.10, 0)], 0.20, "#f07a58", 6, h)
    # chimney
    for g in (h, low):
        box((0.8, 2.2, 0.8), (-w + 1.2, tall - 0.3, -0.9), "#c9b8a8", h=g)
    box((1.0, 0.25, 1.0), (-w + 1.2, tall + 0.8, -0.9), "#8f8078", h=h)
    # the window in the roof
    y = wall + (tall - wall) * 0.40
    box((1.3, 1.25, 1.5), (0.4, y, d * 0.62), CREAM, h=h)
    for s in (-1, 1):
        box((1.12, 0.14, 1.9), (0.4 + s * 0.42, y + 0.92, d * 0.64), roof[0], roll=-s * 0.72, h=h)
    window(h, glow, 0.4, y + 0.10, d * 0.62 + 0.76, 0.75, 0.8)
    window(h, glow, -1.5, 1.65, d + 0.02, 1.2, 1.2)
    door(h, 1.9, d + 0.02)
    turned, turned_glow = Heap(), Heap()
    window(turned, turned_glow, 0, 1.7, 0, 1.2, 1.2)
    window(turned, turned_glow, 0, 4.0, 0, 0.7, 0.8)
    for s in (-1, 1):
        h.set(turned, (s * (w + 0.03), 0, 0), s * math.pi / 2)
        glow.set(turned_glow, (s * (w + 0.03), 0, 0), s * math.pi / 2)
    return h, low, glow


def window(h, glow, x, y, z, wide, high):
    box((wide + 0.24, high + 0.24, 0.12), (x, y, z), WOOD, h=h)
    put(glow, [(x - wide / 2, y - high / 2, z + 0.075), (x + wide / 2, y - high / 2, z + 0.075), (x + wide / 2, y + high / 2, z + 0.075), (x - wide / 2, y + high / 2, z + 0.075)], [(0, 1, 2, 3)],
        [lin("#ffcf5e"), lin("#ffcf5e"), lin("#fff3b8"), lin("#fff3b8")], normals=[(0, 0, 1)] * 4, kind="glow")
    box((0.07, high, 0.05), (x, y, z + 0.09), WOOD, h=h)
    box((wide, 0.07, 0.05), (x, y, z + 0.09), WOOD, h=h)
    box((wide + 0.4, 0.12, 0.3), (x, y - high / 2 - 0.14, z + 0.10), WOOD_LIGHT, h=h)


def door(h, x, z, wide=1.3, high=2.1, color="#3f8fb5", y=0.0):
    """A round-topped door."""
    n = 6
    for grow, c, dz in ((0.17, WOOD_DARK, 0.05), (0.0, color, 0.09)):
        w = wide / 2 + grow
        v = [(x - w, y, z + dz), (x + w, y, z + dz)] + [(x + w * math.cos(math.pi * i / n), y + high - wide / 2 + w * math.sin(math.pi * i / n), z + dz) for i in range(n + 1)]
        put(h, v, [tuple(range(len(v)))], [lin(c)] * len(v), normals=[(0, 0, 1)] * len(v), shade=0.1)
    for k in (-1, 1):
        box((0.04, high - 0.45, 0.02), (x + k * wide / 6, y + high / 2 - 0.22, z + 0.10), WOOD_DARK, h=h)
    h.set(lump((0.08, 0.08, 0.08), "#ffd65a", "#c98a1c", 1, 6, 3, 0, low=-1.2), (x + wide * 0.3, y + high * 0.45, z + 0.14))


def round_house(r=2.2, colors=("#ffd04a", "#ee6a48")):
    """A little round shop with a striped pointed roof, 5.6 m high."""
    h, low, glow = Heap(), Heap(), Heap()
    n = 16
    h.set(lathe([(r + 0.12, -0.3), (r + 0.12, 0.35), (r, 0.36), (r, 2.5)], [STONE, STONE_LIGHT, CREAM_DARK, CREAM], n), (0, 0, 0))
    low.set(lathe([(r, -0.3), (r, 2.5)], [CREAM_DARK, CREAM], 6), (0, 0, 0))
    R = r + 0.75
    v, f, c, nn = [], [], [], []
    for i in range(n):
        a, b = TAU * i / n, TAU * (i + 1) / n
        m = (a + b) / 2
        col = colors[i % 2]
        k = len(v)
        for q, y in ((R, 2.55), (R * 0.55, 3.45), (0.05, 4.9)):
            v += [(q * math.sin(a), y, q * math.cos(a)), (q * math.sin(b), y, q * math.cos(b))]
        v += [(R * 1.02 * math.sin(a), 2.32, R * 1.02 * math.cos(a)), (R * 1.03 * math.sin(m), 2.08, R * 1.03 * math.cos(m)), (R * 1.02 * math.sin(b), 2.32, R * 1.02 * math.cos(b))]
        c += [lin(col), lin(col), mix(col, "#ffffff", 0.15), mix(col, "#ffffff", 0.15), mix(col, "#ffffff", 0.3), mix(col, "#ffffff", 0.3)] + [mix(col, "#7a4a4a", 0.2)] * 3
        nn += [(math.sin(m) * 0.7, 0.7, math.cos(m) * 0.7)] * 9
        f += [(k, k + 1, k + 3, k + 2), (k + 2, k + 3, k + 5, k + 4), (k + 6, k + 7, k + 8, k + 1, k)]
    put(h, v, f, A(c), normals=nn, shade=0.25)
    for i in range(6):
        a, b = TAU * i / 6, TAU * (i + 1) / 6
        put(low, [(R * math.sin(a), 2.4, R * math.cos(a)), (R * math.sin(b), 2.4, R * math.cos(b)), (0, 4.9, 0)], [(0, 1, 2)], [lin(colors[i % 2])] * 3, up=True, shade=0.2)
    h.set(lump((0.25, 0.25, 0.3), "#ffe07a", "#d99a1c", 1, 7, 4, 0, low=-1.0), (0, 4.95, 0))
    door(h, 0, r - 0.02, 1.5, 2.1, "#a5623c")
    for s in (-1, 1):
        part, light = Heap(), Heap()
        window(part, light, 0, 1.5, r - 0.02, 0.8, 0.9)
        h.set(part, (0, 0, 0), s * 0.95)
        glow.set(light, (0, 0, 0), s * 0.95)
    return h, low, glow


def lighthouse(tall=20.0):
    """A striped tower; returns heaps and the height of its lamp. The door looks along +z."""
    h, low, glow = Heap(), Heap(), Heap()
    r0, r1 = 3.0, 2.0
    body = tall - 5.2
    n = 20
    bands = 6
    h.set(lathe([(r0 + 0.75, -0.6), (r0 + 0.65, 0.7), (r0 + 0.35, 0.95), (r0 + 0.02, 0.95)], [STONE_DARK, STONE_LIGHT, STONE_LIGHT, STONE], n), (0, 0, 0))
    low.set(lathe([(r0 + 0.7, -0.5), (r0 + 0.5, 0.9), (r0, 0.95)], [STONE_DARK, STONE_LIGHT, STONE], 8), (0, 0, 0))

    def rad(y):
        t = y / body
        return r0 + (r1 - r0) * t + 0.35 * (1 - t) ** 3
    for k in range(bands):
        y0, y1 = 0.9 + (body - 0.9) * k / bands, 0.9 + (body - 0.9) * (k + 1) / bands
        c, d = (RED, "#c0302e") if k % 2 == 0 else ("#fffdf8", "#e3dbe0")
        h.set(lathe([(rad(y0), y0), (rad((y0 + y1) / 2), (y0 + y1) / 2), (rad(y1), y1)], [mix(c, d, 0.25), lin(c), lin(c)], n), (0, 0, 0))
        low.set(lathe([(rad(y0), y0), (rad(y1), y1)], [c, c], 8), (0, 0, 0))
    y = body
    iron = "#4a5470"
    h.set(lathe([(r1, y - 0.5), (r1 + 0.75, y - 0.02), (r1 + 0.85, y), (r1 + 0.85, y + 0.25), (0, y + 0.26)], [iron, iron, "#7c88a6", "#7c88a6", "#8f9bb8"], n), (0, 0, 0))
    low.set(lathe([(r1, y - 0.4), (r1 + 0.8, y), (r1 + 0.8, y + 0.3), (0, y + 0.3)], [iron] * 4, 8), (0, 0, 0))
    m = 12
    for k in range(m):
        a = TAU * k / m
        post(((r1 + 0.75) * math.sin(a), y + 0.2, (r1 + 0.75) * math.cos(a)), ((r1 + 0.75) * math.sin(a), y + 1.25, (r1 + 0.75) * math.cos(a)), 0.06, iron, 4, h=h)
    for q in (0.75, 1.25):
        rope([((r1 + 0.75) * math.sin(TAU * i / 20), y + q, (r1 + 0.75) * math.cos(TAU * i / 20)) for i in range(20)], 0.065, iron, 4, h, True)
    h.set(lathe([(1.55, y + 0.25), (1.5, y + 0.95), (1.42, y + 0.96)], [RED, RED, "#ffb0a0"], 16), (0, 0, 0))
    glow.set(lathe([(1.22, y + 0.9), (1.28, y + 1.8), (1.22, y + 2.75)], ["#ffd76a", "#fffce6", "#ffe48c"], 12, kind="glow"), (0, 0, 0))
    for k in range(8):
        a = TAU * k / 8
        post((1.38 * math.sin(a), y + 0.9, 1.38 * math.cos(a)), (1.38 * math.sin(a), y + 2.8, 1.38 * math.cos(a)), 0.07, "#fff6e4", 4, h=h)
    rope([(1.38 * math.sin(TAU * i / 8), y + 1.85, 1.38 * math.cos(TAU * i / 8)) for i in range(8)], 0.05, "#fff6e4", 4, h, True)
    dome = [(1.95, y + 2.70), (2.0, y + 2.85), (1.75, y + 3.35), (1.15, y + 3.95), (0.45, y + 4.30), (0.0, y + 4.38)]
    h.set(lathe(dome, ["#9f2526", RED, RED, "#f4635a", "#ff8d80", "#ff8d80"], 18), (0, 0, 0))
    low.set(lathe([(1.9, y + 2.7), (1.3, y + 3.8), (0, y + 4.4)], [RED, RED, "#ff8d80"], 8), (0, 0, 0))
    h.set(lump((0.32, 0.32, 0.32), RED, "#9f2526", 1, 8, 5, 0, low=-1.2), (0, y + 4.55, 0))
    post((0, y + 4.7, 0), (0, y + 6.0, 0), 0.06, iron, 5, h=h, r2=0.02)
    door(h, 0, r0 + 0.28, 1.7, 2.7, "#b8703c", 0.9)
    for a, q in ((0.55, 5.6), (-0.4, 9.0), (0.35, 12.4), (2.6, 7.0), (-2.4, 11.0)):
        part, light = Heap(), Heap()
        window(part, light, 0, 0, 0, 0.7, 1.1)
        at = ((rad(q) + 0.0) * math.sin(a), q, (rad(q) + 0.0) * math.cos(a))
        h.set(part, at, a)
        glow.set(light, at, a)
    return h, low, glow, y + 1.8


def beam(long=17.0, wide=2.6):
    """The light of the lighthouse: two flat cones, seen from both sides; paler towards the end."""
    h = Heap()
    for s in (-1, 1):
        for flat in (0, 1):
            v, c = [], []
            for t in (0.07, 0.4, 1.0):
                for q in (-1, 1):
                    w = 0.45 + wide * t
                    v.append((s * long * t, q * w * flat, q * w * (1 - flat)))
                    c.append(mix("#fff6b8", "#ffffff", t))
            put(h, v, [(0, 1, 3, 2), (2, 3, 5, 4)], A(c), kind="glow_both")
    return h


def hull(h, long, wide, deep, sheer=0.35, planks=5, ribs=0, wood=(WOOD, WOOD_LIGHT), rim="#e0ac6c", inside=WOOD_DARK, seats=2, low=None, open_=True, stern=0.55, n=10):
    """A boat, bow towards +z, its keel at y = 0."""
    def at(t, a):
        """t = -1 stern .. 1 bow, a = 0 keel .. 1 rail."""
        full = (1 - max(t, 0) ** 2.4) if t > 0 else 1 - (1 - stern) * (-t) ** 2.2
        w = wide / 2 * full * math.sin(min(1.0, a * 1.05 + 0.02) * math.pi / 2) ** 0.75
        y = deep * (a + sheer * abs(t) ** 2.2 * (0.25 + 0.75 * a))
        return w, y, long / 2 * (t + 0.10 * a * max(t, 0))
    ts = np.linspace(-1, 1, n + 1)
    for s in (-1, 1):
        for k in range(planks):
            a0, a1 = k / planks, (k + 1) / planks
            v = []
            for t in ts:
                for a, o in ((a0, 0.05), (a1, 0.0)):
                    w, y, z = at(t, a)
                    v.append((s * (w + o * (w > 0.02)), y, z))
            put(h, v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], [mix(*wood, 0.15 + 0.7 * (k % 2) + 0.1 * (i % 2)) for i in range(n)], normals=[(s * 0.9, -0.3 + 0.1 * k, 0)] * len(v), shade=0.5)
            if open_:
                v2 = [(x * 0.93, y + 0.01, z * 0.985) for x, y, z in v]
                put(h, v2, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], [mix(inside, wood[0], 0.5 * (k % 2))] * n, normals=[(-s * 0.8, 0.5, 0)] * len(v2), shade=0.4)
        rope([(s * at(t, 1)[0], at(t, 1)[1], at(t, 1)[2]) for t in ts], 0.07 * wide / 1.7, rim, 5, h)
    # the stern
    v = [(s * at(-1, a)[0], at(-1, a)[1], -long / 2) for a in np.linspace(0, 1, 5) for s in (-1, 1)]
    for o, nn in ((0, -1), (0.06, 1)):
        put(h, A(v) + (0, 0, o), [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(4)], [lin(wood[0])] * 10, normals=[(0, 0, nn)] * 10, shade=0.3)
    for k in range(seats):
        t = -0.45 + 0.75 * k
        w, y, z = at(t, 0.72)
        box((2 * w, 0.09, 0.4), (0, y, z), WOOD_LIGHT, h=h)
    if open_:
        v = [(s * at(t, 0.22)[0] * 0.9, at(t, 0.22)[1], at(t, 0.22)[2]) for t in ts[:-1] for s in (-1, 1)]
        put(h, v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)], [lin(WOOD_DARK)] * len(v), up=True)
    if low is not None:
        v = [(s * at(t, a)[0], at(t, a)[1], at(t, a)[2]) for t in (-1, 0.2, 1) for s, a in ((-1, 1), (0, 0), (1, 1))]
        put(low, v, [(0, 1, 4, 3), (1, 2, 5, 4), (3, 4, 7, 6), (4, 5, 8, 7)], [lin(wood[0])] * 9, normals=[(0, 0.4, 0.5)] * 9, shade=0.2)
        put(low, v, [(0, 3, 5, 2), (3, 6, 8, 5)], [mix(inside, wood[0], 0.5)] * 9, normals=[(0, 1, 0)] * 9)
    return at


def rowboat():
    h, low = Heap(), Heap()
    hull(h, 4.6, 1.9, 0.85, low=low, planks=4, n=8)
    for s in (-1, 1):
        post((s * 0.9, 0.95, -0.4), (s * 0.35, 0.75, 1.6), 0.05, WOOD_LIGHT, 4, h=h)
    return h, low


def crane():
    """A wooden crane, 9 m, its arm reaching to +x over the water; the hook hangs at (6.2, 3.6)."""
    h, low = Heap(), Heap()
    for g in (h, low):
        box((2.6, 0.7, 2.6), (0, 0.25, 0), STONE_LIGHT, h=g)
        post((0, 0.4, 0), (0, 6.0, 0), 0.38, WOOD, 8 if g is h else 4, h=g)
    for k in range(4):
        a = TAU * k / 4 + math.pi / 4
        post((1.15 * math.sin(a), 0.5, 1.15 * math.cos(a)), (0.2 * math.sin(a), 2.8, 0.2 * math.cos(a)), 0.16, WOOD_LIGHT, 5, h=h)
    a, b = A((-1.8, 4.6, 0)), A((6.4, 8.6, 0))
    for s in (-1, 1):
        o = A((0, 0, s * 0.34))
        post(a + o, b + o * 0.6, 0.17, WOOD_LIGHT, 6, h=h, foot=True)
    for k in range(7):
        p, q = a + (b - a) * (k + 0.4) / 7.2, a + (b - a) * (k + 1.3) / 7.2
        s = (-1) ** k
        post(p + (0, 0, s * 0.33), q - (0, 0, s * 0.33), 0.09, WOOD, 4, h=h)
    post(a, b, 0.4, WOOD_LIGHT, 4, h=low)
    post((0, 3.2, 0), (2.6, 6.7, 0), 0.18, WOOD, 6, h=h)
    h.set(crate(1.5), (-1.9, 3.5, 0))  # the weight
    for k in range(4):
        h.set(lump((0.42, 0.42, 0.40), STONE_LIGHT, STONE_DARK, k, 6, 2, 0.1, True), (-1.9 + 0.36 * (-1) ** k, 5.0, 0.36 * (-1) ** (k // 2)))
    h.set(Heap().set(lathe([(0.0, -0.45), (0.42, -0.45), (0.42, -0.36), (0.26, -0.34), (0.26, 0.34), (0.42, 0.36), (0.42, 0.45), (0.0, 0.45)], [WOOD_DARK, WOOD_DARK, WOOD_DARK, "#e6c78f", "#e6c78f", WOOD_DARK, WOOD_DARK, WOOD_DARK], 9), (0, 0, 0), 0, 1, None, math.pi / 2), (0.75, 1.9, 0), math.pi / 2)
    rope([(0.6, 2.2, 0), a * 0.3 + b * 0.7 + (0, 0.4, 0), b + (0, 0.2, 0)], 0.05, "#e6c78f", 3, h)
    h.set(Heap().set(lathe([(0.0, -0.12), (0.36, -0.12), (0.28, 0.0), (0.36, 0.12), (0.0, 0.12)], [WOOD_DARK] * 5, 9), (0, 0, 0), 0, 1, None, math.pi / 2), tuple(b), math.pi / 2)
    rope([b + (0, -0.2, 0), (6.4, 5.4, 0)], 0.05, "#e6c78f", 3, h)
    for z in (-1.7, 1.7):
        rope([(6.4, 5.4, 0), (6.4, 3.5, z)], 0.05, "#e6c78f", 3, h)
    return h, low


def skeleton_ship(long=11.0, wide=4.4, deep=3.0):
    """A ship being built: a keel with ribs and the first planks on wooden blocks; the bow towards +z."""
    h, low = Heap(), Heap()
    y0 = 1.0
    for z in (-3.6, -0.6, 2.4):
        box((2.6, 0.5, 0.6), (0, 0.2, z), WOOD_DARK, h=h)
        box((1.6, 0.5, 0.6), (0, 0.65, z), WOOD, h=h)
    rope([(0, y0 + 2.4, -long / 2 - 0.3), (0, y0, -long / 2 + 0.6), (0, y0, 0), (0, y0 + 0.1, long / 2 - 1.6), (0, y0 + 1.2, long / 2 - 0.2), (0, y0 + 3.8, long / 2 + 0.7)], 0.2, WOOD_LIGHT, 5, h)

    def rib(t, a):
        full = (1 - max(t, 0) ** 2.2) if t > 0 else 1 - 0.4 * (-t) ** 2
        return wide / 2 * full * math.sin(min(1, a) * math.pi / 2) ** 0.7, y0 + deep * (a + 0.25 * abs(t) ** 2 * a), long / 2 * t * 0.93
    for k in range(9):
        t = -0.95 + 1.8 * k / 8
        for s in (-1, 1):
            rope([(s * rib(t, a)[0], rib(t, a)[1], rib(t, a)[2]) for a in (0, 0.12, 0.35, 0.65, 1.0)], 0.13, WOOD_LIGHT, 4, h)
    ts = np.linspace(-0.98, 0.95, 9)
    for s in (-1, 1):
        for k in range(4 if s < 0 else 2):
            a0, a1 = 0.10 + 0.17 * k, 0.26 + 0.17 * k
            last = 9 if k < 3 else 6
            v = [(s * (rib(t, a)[0] + 0.14), rib(t, a)[1], rib(t, a)[2]) for t in ts[:last] for a in (a0, a1)]
            f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(last - 1)]
            put(h, v, f, [mix(WOOD, WOOD_LIGHT, 0.2 + 0.5 * (k % 2))] * len(v), normals=[(s, -0.2, 0)] * len(v), shade=0.4)
    v = [(s * rib(t, a)[0], rib(t, a)[1], rib(t, a)[2]) for t in (-0.95, 0.2, 0.95) for s, a in ((-1, 0.75), (0, 0), (1, 0.75))]
    put(low, v, [(0, 1, 4, 3), (1, 2, 5, 4), (3, 4, 7, 6), (4, 5, 8, 7)], [lin(WOOD_LIGHT)] * 9, normals=[(0, 0.5, 0.5)] * 9)
    return h, low


def pennants(a, b, down, count, colors=("#ee5a4a", "#ffc93c", "#4aa3e0", "#5cc46a")):
    """A string with little flags."""
    h = Heap()
    p = [A(q) for q in sag(a, b, down, count)]
    rope(p, 0.035, "#f3e3c0", 3, h)
    for k in range(count):
        m, d = (p[k] + p[k + 1]) / 2, (p[k + 1] - p[k])
        put(h, [m - d * 0.36, m + d * 0.36, m - (0, 0.62, 0)], [(0, 1, 2)], [lin(colors[k % 4])] * 3, normals=[(0.3, 0.5, 0.8)] * 3, shade=0)
    return h
