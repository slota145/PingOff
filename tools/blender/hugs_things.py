"""Things of the hug game (docs/references/hug_things.jpg, hug_powers.jpg): assets/models/hugs/<name>.glb.
Metres, y up, the front looks to +z (towards the player), standing on y = 0. Those drawn in crowds (FLAKES, snowball, spike, rocket, fish, boomerang, note, cookie) are one
mesh with one material and at most 250 triangles; what flies has its middle at (0, 0, 0) and its nose at +z.
Usage: tools/blender/build.sh "hugs_things.py [name ...]" """
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import factory_parts  # noqa: E402
from factory_parts import (GOLD, GOLD_DARK, GOLD_LIGHT, NONE, SKIN, SNOW, SNOW_DARK, STEEL, STEEL_DARK, STEEL_LIGHT, TAU, WOOD, WOOD_DARK, WOOD_LIGHT, A, Heap, aim, ball,  # noqa: E402
                           beam, lin, mix, pin, place, put, rbox, rope, rot, round_end, slab, spun)

RED, RED_DARK, RED_LIGHT = "#e5383f", "#ad2231", "#ff7c76"
CREAM, WHITE, INK = "#fff4de", "#fffdf8", "#232b3a"
BLUE, BLUE_DARK = "#4aa3df", "#2f74b5"
ICE, ICE_DARK, ICE_LIGHT = "#8fd4f5", "#4c9fd6", "#dcf5ff"
UP = rot(0, -math.pi / 2)  # what looked to +z looks up
LEAN = rot(0, -0.75)  # it leans back and shows its face to the player's eye above


def save(name, nodes, power=0.7):
    factory_parts.save(name, nodes, power, "hugs")


def facets(h, v, faces, colors, kind=SKIN):
    """Flat faces, each with its own colour."""
    v = A(v, float)
    for f, c in zip(faces, colors):
        p = v[list(f)]
        n = np.cross(p[1] - p[0], p[2] - p[0])
        n /= max(np.linalg.norm(n), 1e-9)
        put(h, p, [tuple(range(len(f)))], A([lin(c) if isinstance(c, str) else c] * len(f)), normals=[n] * len(f), shade=0, kind=kind)
    return h


def strip(h, path, half, deep, color, side=None, r=0.25, close=True):
    """A bar bent along a path in the plane x-y; deep along z. half: how wide to each side, a number or one for every point. color(t) may change along it: then
    the edges between colours are sharp. r: how round its edges are."""
    p = A(path, float)
    m = len(p)
    d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    e = np.stack([d[:, 1], -d[:, 0]], 1)
    half = np.full(m, half, float) if np.isscalar(half) else A(half, float)
    z = deep / 2
    q = r * min(half.max(), z) * 1.4
    ring = [(1, z - q, 0.0), (1, -z + q, 0.0), (1, -z, q), (-1, -z, q), (-1, -z + q, 0.0), (-1, z - q, 0.0), (-1, z, q), (1, z, q)]
    flat = A([(1, 0.25), (1, -0.25), (0.25, -1), (-0.25, -1), (-1, -0.25), (-1, 0.25), (-0.25, 1), (0.25, 1)], float)
    flat /= np.linalg.norm(flat, axis=1, keepdims=True)
    k = len(ring)
    for i in range(m - 1):
        c = color((i + 0.5) / (m - 1)) if callable(color) else color
        v, n, cc = [], [], []
        for j in (i, i + 1):
            for (s, zz, cut), f in zip(ring, flat):
                xy = p[j] + e[j] * s * max(half[j] - cut, 0.0)
                v.append((xy[0], xy[1], zz))
                n.append((e[j][0] * f[0], e[j][1] * f[0], f[1]))
                cc.append(lin(c))
        put(h, v, [(a, (a + 1) % k, k + (a + 1) % k, k + a) for a in range(k)], A(cc), normals=n, shade=0.3)
    if close:
        for j, s in ((0, -1), (m - 1, 1)):
            c = color(0.0 if j == 0 else 1.0) if callable(color) else color
            v = [(*(p[j] + e[j] * a * max(half[j] - cut, 0.0)), zz) for a, zz, cut in ring]
            put(h, v, [tuple(range(k))], [c] * k, normals=[(d[j][0] * s, d[j][1] * s, 0)] * k, shade=0)
    return h


def heap_of_snow(h, rx, rz, tall, seed=1, around=16, at=(0, 0, 0), top=SNOW):
    def wob(a, y):
        return 1 + 0.05 * math.sin(a * 3 + seed) + 0.025 * math.sin(a * 5 + seed * 2.3)
    one = spun([(1.0, 0.0, SNOW_DARK), (0.97, 0.30, "#e6f1fb"), (0.80, 0.66, top), (0.48, 0.92, top), (0, 1.0, top)], around, hard=85, wobble=wob)
    return place(h, one, at, NONE, (rx, tall, rz))


def eye(h, at, r, tall=1.25, look=(0.25, 0.3)):
    x, y, z = at
    ball(at, r, INK, around=8, rings=5, size=(1, tall, 0.55), h=h)
    ball((x + look[0] * r, y + look[1] * r * tall, z + r * 0.45), r * 0.30, "#ffffff", around=5, rings=3, h=h)


def smile(h, at, wide, down, r, color=INK, count=7):
    x, y, z = at
    rope([(x + wide * t, y - down * (1 - t * t), z - 0.10 * wide * t * t) for t in np.linspace(-1, 1, count)], r, color, 5, h)


def fish_mark(h, at, size, color, r=NONE, thick=0.03):
    pts = [(-0.30 * math.cos(a), 0.19 * math.sin(a)) for a in np.linspace(-2.75, 2.75, 12)] + [(0.45, 0.19), (0.39, 0.0), (0.45, -0.19)]
    one = Heap()
    slab([(x * size, y * size) for x, y in pts], thick, (0, 0, 0), color, thick * 0.3, h=one, back=False)
    ball((-0.17 * size, 0.05 * size, thick * 0.5), 0.03 * size, INK, around=5, rings=3, h=one)
    return place(h, one, at, r)


def bow(h, at, size, color=RED, dark=RED_DARK, light=RED_LIGHT):
    """A ribbon tied on top of something."""
    one = Heap()
    for s in (-1, 1):
        ball((s * 0.52, 0.30, 0), 0.44, color, dark, 8, 5, (1.1, 0.66, 0.62), one, light, turn=rot(0, 0, s * 0.45))
        ball((s * 0.55, 0.30, 0.20), 0.24, dark, around=7, rings=4, size=(1.1, 0.6, 0.5), h=one, turn=rot(0, 0, s * 0.45))
        slab([(s * 0.05, 0.05), (s * 0.50, -0.42), (s * 0.60, -0.20), (s * 0.80, -0.26), (s * 0.24, 0.12)], 0.08, (0, 0, 0.30), color, 0.02, rot(0, -0.35), dark, one)
    ball((0, 0.16, 0.08), 0.20, light, color, 8, 5, h=one)
    return place(h, one, at, NONE, size)


# --- in crowds ---

FLAKES = {"flake_blue": (0.66, "#0f7df2", "#7fd6ff"), "flake_green": (0.78, "#0fa845", "#a6f59a"), "flake_purple": (0.90, "#8a35ea", "#e0b0ff"), "flake_gold": (1.10, "#f28a00", "#ffe04a")}


def flake(name):
    """A crystal star that leans back towards the eye of the player. Its middle is at (0, size / 2, 0)."""
    size, color, light = FLAKES[name]
    one = Heap()
    dark = mix(color, "#10204a", 0.18)

    def bar(a, b, w, t=0.055):
        a, b = A(a, float), A(b, float)
        d = (b - a) / np.linalg.norm(b - a)
        e = A((d[1], -d[0])) * w
        s = b - d * w * 1.3
        v = [(*(a - e), 0), (*(a + e), 0), (*(s - e), 0), (*(s + e), 0), (*b, 0), (*a, t), (*s, t)]
        bright = 0.5 + 0.5 * (-d[1] * 0.6 + d[0] * 0.5)
        one_, two = mix(color, light, 0.25 + 0.6 * bright), mix(color, light, 0.65 - 0.6 * bright)
        facets(one, v, [(0, 2, 6, 5), (1, 5, 6, 3), (2, 4, 6), (3, 6, 4)], [one_, two, mix(one_, light, 0.5), mix(two, dark, 0.35)])
    for i in range(6):
        a = TAU * i / 6
        way, side = A((math.sin(a), math.cos(a))), A((math.cos(a), -math.sin(a)))
        bar(way * 0.06, way * 0.5, 0.066, 0.075)
        for far, long in ((0.20, 0.13), (0.335, 0.11)):
            for s in (-1, 1):
                p = way * far
                bar(p, p + (way * 0.72 + side * s * 0.75) * long * 1.25, 0.036, 0.045)
    v = [(0, 0, 0.115)] + [(0.115 * math.sin(TAU * (i + 0.5) / 6), 0.115 * math.cos(TAU * (i + 0.5) / 6), 0.05) for i in range(6)]
    facets(one, v, [(0, 1 + i, 1 + (i + 1) % 6) for i in range(6)], [mix(color, light, q) for q in (0.9, 0.5, 0.15, 0.1, 0.45, 1.0)])
    save(name, {"Body": place(Heap(), one, (0, size * 0.5, 0), rot(0, -0.9), size)}, 0.0)


def snowball():
    h = ball((0, 0, 0), 0.5, "#eef6fe", "#9cc0e6", 12, 8, light=SNOW, wobble=lambda a, y: 1 + 0.035 * math.sin(a * 4 + y * 9) + 0.03 * math.sin(a * 3 - y * 13))
    save("snowball", {"Body": h}, 0)


def spike():
    h = Heap()
    n = 6
    rows = [(-0.35, 0.0), (-0.20, 0.085), (0.02, 0.105), (0.35, 0.0)]
    v = [(0, 0, rows[0][0])] + [(r * math.sin(TAU * i / n), r * math.cos(TAU * i / n), z) for z, r in rows[1:3] for i in range(n)] + [(0, 0, rows[3][0])]
    f, c = [], []
    for i in range(n):
        j = (i + 1) % n
        k = 0.5 + 0.5 * math.sin(i * 2.4 + 1)
        f += [(0, 1 + j, 1 + i), (1 + i, 1 + j, 1 + n + j, 1 + n + i), (1 + n + i, 1 + n + j, 1 + 2 * n)]
        c += [mix(ICE_DARK, ICE, k), mix(ICE, ICE_LIGHT, k), mix("#6fc2f0", "#f2fcff", 1 - k)]
    save("spike", {"Body": facets(h, v, f, c)}, 0)


def rocket():
    one = Heap()
    stripes = [(-0.24, "#3d8fdc"), (-0.10, "#3d8fdc"), (-0.10, "#ffd23c"), (0.02, "#ffd23c"), (0.02, "#3d8fdc"), (0.14, "#3d8fdc")]
    spun([(0, -0.24, INK), (0.13, -0.24, INK)] + [(0.13, y, c) for y, c in stripes] + [(0.19, 0.13, RED_DARK), (0.17, 0.18, RED), (0, 0.42, RED_LIGHT)], 10, h=one)
    pin((0.0, -0.40, -0.12), (0.0, 0.05, -0.12), 0.022, WOOD_LIGHT, 5, h=one)
    for i in range(3):
        a = TAU * i / 3 + math.pi
        slab([(0.10, -0.05), (0.27, -0.26), (0.24, -0.34), (0.10, -0.22)], 0.035, (0, 0, 0), RED, 0.0, rot(a), h=one)
    save("rocket", {"Body": place(Heap(), one, (0, 0, 0), rot(0, math.pi / 2))}, 0.3)


def fish():
    """The golden fish: its nose at +z, its back up."""
    h = Heap()
    light, gold, dark = "#ffe36e", "#fbbd26", "#d98a12"
    prof = [(0.0, -0.20, gold), (0.055, -0.19, gold), (0.10, -0.08, gold), (0.175, 0.10, gold), (0.185, 0.22, light), (0.14, 0.34, light), (0.07, 0.41, "#ff9a5a"), (0, 0.42, "#e8703a")]
    body = spun(prof, 10, hard=80, tone=lambda a, y: 0.86 + 0.16 * math.cos(a + math.pi))
    place(h, body, (0, 0, 0), rot(0, math.pi / 2), (0.72, 1.25, 1))
    side = rot(math.pi / 2)  # the plane x-y becomes z-y (x -> -z)
    slab([(0.16, 0.05), (0.42, 0.24), (0.36, 0.0), (0.42, -0.24), (0.16, -0.05)], 0.05, (0, 0, 0), dark, 0.0, side, h=h)
    slab([(-0.16, 0.18), (-0.02, 0.36), (0.16, 0.24), (0.12, 0.10)], 0.04, (0, 0, 0), dark, 0.0, side, h=h)
    slab([(0.0, -0.16), (0.10, -0.30), (0.14, -0.10)], 0.04, (0, 0, 0), dark, 0.0, side, h=h)
    for s in (-1, 1):
        slab([(-0.05, 0.03), (0.12, -0.10), (0.02, -0.11)], 0.03, (s * 0.155, 0, 0.02), light, 0.0, rot(math.pi / 2 - s * 0.45), h=h)
        ball((s * 0.108, 0.06, 0.29), 0.045, INK, around=6, rings=3, h=h, size=(0.5, 1, 1))
        ball((s * 0.133, 0.08, 0.30), 0.016, "#ffffff", around=4, rings=2, h=h)
    save("fish", {"Body": h}, 0.3)


def boomerang():
    h = Heap()
    colors = ("#ff6fb1", "#4cb1f2", "#58cc62", "#ffd83a", "#ff8a3a", "#ff8a3a", "#ffd83a", "#58cc62", "#4cb1f2", "#ff6fb1")
    p, w = [], []
    for t in np.linspace(-1, 1, 11):
        x = 0.42 * math.copysign(abs(t) ** 1.05, t)
        y = 0.20 - 0.40 * (math.sqrt(t * t + 0.06) - 0.245)
        p.append((x, y))
        w.append(0.095 - 0.030 * abs(t) ** 2 if abs(t) < 0.99 else 0.035)
    one = strip(Heap(), p, w, 0.075, lambda t: colors[min(9, int(t * 10))])
    save("boomerang", {"Body": place(h, one, (0, 0, 0), UP)}, 0)


def note():
    h = Heap()
    c, d, e = "#ff5fa2", "#c93a7c", "#ffa9cd"
    for x in (-0.13, 0.15):
        ball((x, -0.17, 0), 0.10, c, d, 9, 5, (1.15, 0.8, 0.8), h, e, turn=rot(0, 0, 0.35))
        rbox((0.045, 0.36, 0.05), (x + 0.085, 0.03 + 0.02 * (x > 0), 0), c, 0.01, h=h)
    slab([(-0.068, 0.12), (0.257, 0.16), (0.257, 0.26), (-0.068, 0.22)], 0.07, (0, 0, 0), e, 0.012, side=c, h=h)
    save("note", {"Body": place(Heap(), h, (0, 0, 0), rot(0, -0.5))}, 0)


def cookie():
    one = spun([(0, -0.035, "#b8722e"), (0.22, -0.035, "#b8722e"), (0.25, 0.0, "#d18a3e"), (0.21, 0.045, "#eab066"), (0, 0.06, "#f0bb74")], 14, hard=70, wobble=lambda a, y: 1 + 0.03 * math.sin(a * 5))
    for x, z in ((0.09, 0.08), (-0.10, 0.05), (0.01, -0.12), (0.13, -0.08), (-0.05, 0.15), (-0.14, -0.09)):
        ball((x, 0.048, z), 0.035, "#5b3219", around=5, rings=3, h=one, cut=0.0, size=(1, 0.8, 1))
    save("cookie", {"Body": one}, 0)


# --- to pick up ---

def magnet():
    one = Heap()
    n = 16
    p = [(-0.27, 0.10), (-0.27, 0.22)] + [(-0.27 * math.cos(math.pi * i / n), 0.36 + 0.27 * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(0.27, 0.22), (0.27, 0.10)]
    strip(one, p, 0.115, 0.22, RED, r=0.3)
    for s in (-1, 1):
        rbox((0.25, 0.19, 0.24), (s * 0.27, 0.05, 0), "#cfd6e0", 0.03, h=one, bottom=True, low="#9aa4b4")
    rope([(-0.31 * math.cos(a), 0.37 + 0.31 * math.sin(a), 0.105) for a in np.linspace(0.5, 1.5, 6)], 0.018, "#ffc7c2", 5, one)
    save("magnet", {"Body": place(Heap(), one, (0, 0.10, 0), LEAN)})


def heart():
    one = Heap()
    n, m = 26, 5
    v, c, f = [], [], []
    for side in (1, -1):
        base = len(v)
        for k in range(m + 1):
            q = math.sin(math.pi / 2 * k / m)
            z = 0.17 * math.cos(math.pi / 2 * k / m) * side
            for i in range(n):
                t = TAU * i / n
                x, y = 16 * math.sin(t) ** 3, 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
                v.append((x / 34 * q * 0.82, (y + 2) / 34 * q * 0.82 + 0.02, z))
                k_ = min(1, max(0, 0.5 + y / 26 + 0.3 * (z > 0)))
                c.append(mix(RED_DARK, "#ff4a50", k_))
        for k in range(m):
            f += [(base + k * n + i, base + k * n + (i + 1) % n, base + (k + 1) * n + (i + 1) % n, base + (k + 1) * n + i) for i in range(n)]
    v = A(v)
    nn = v / (0.40 ** 2, 0.36 ** 2, 0.17 ** 2)
    put(one, v, f, A(c), normals=nn / np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9), shade=0.2)
    ball((-0.19, 0.17, 0.125), 0.055, "#ffd9d6", around=7, rings=4, h=one, size=(1.2, 0.8, 0.45), turn=rot(0, 0, 0.6))
    save("heart", {"Body": place(Heap(), one, (0, 0.42, 0), rot(0, -0.5))}, 0)


def dinner():
    one = Heap()
    spun([(0.26, 0.0, "#8fb8d6"), (0.36, 0.05, "#c9e2f3"), (0.55, 0.10, "#a9d3ec"), (0.56, 0.125, WHITE), (0.38, 0.08, WHITE), (0.34, 0.065, "#dcecf7"), (0, 0.065, "#eef7fd")], 26, h=one, hard=50)
    f = Heap()
    brown, dark, light = "#c9762e", "#7c3d14", "#e9a457"
    prof = [(0.0, -0.33, brown), (0.05, -0.31, brown), (0.12, -0.16, brown), (0.165, 0.02, light), (0.15, 0.18, light), (0.08, 0.31, brown), (0, 0.34, dark)]
    place(f, spun(prof, 12, hard=80), (0, 0, 0), rot(0, 0, -math.pi / 2), (0.62, 1.15, 1))
    fl = UP
    slab([(-0.30, 0.03), (-0.50, 0.16), (-0.45, 0.0), (-0.50, -0.16), (-0.30, -0.03)], 0.05, (0, 0, 0), brown, 0.01, fl, dark, f)
    slab([(-0.14, 0.13), (-0.02, 0.24), (0.14, 0.16)], 0.04, (0, 0, 0), brown, 0.0, fl, dark, f)
    for x in (-0.13, -0.03, 0.07):
        rope([(x - 0.02, 0.055, -0.12), (x, 0.108, -0.03), (x + 0.03, 0.095, 0.07), (x + 0.05, 0.05, 0.13)], 0.014, dark, 4, f)
    ball((0.23, 0.075, 0.03), 0.032, WHITE, around=6, rings=4, h=f)
    ball((0.235, 0.10, 0.035), 0.017, INK, around=5, rings=3, h=f)
    place(one, f, (0.0, 0.16, -0.05), rot(0.35))
    spun([(0.115, 0.0, "#f6c21c"), (0.12, 0.02, "#ffd83a"), (0.09, 0.03, "#fff3b0"), (0, 0.03, "#ffe25a")], 12, (0.24, 0.12, 0.24), rot(0.3, 0.35), one)
    for x, z in ((-0.25, 0.27), (-0.15, 0.32), (-0.33, 0.20)):
        ball((x, 0.10, z), 0.055, "#4fae3f", "#2f7f33", 6, 4, (1.3, 0.6, 0.8), one)
    save("dinner", {"Body": place(Heap(), one, (0, 0.10, 0), rot(0, 0.30))})


def hourglass():
    h = Heap()
    for y, s in ((0.0, 1), (0.78, 1)):
        spun([(0.30, y, ICE_DARK), (0.33, y + 0.03, ICE), (0.33, y + 0.09, ICE), (0.29, y + 0.12, ICE_LIGHT), (0, y + 0.12, ICE_LIGHT)], 18, h=h)
        if y:
            spun([(0, y, ICE_DARK), (0.30, y, ICE_DARK)], 18, h=h)
    sand = "#3f9fe6"
    spun([(0.15, 0.12, sand), (0.215, 0.19, sand), (0.21, 0.27, "#6bbcf2"), (0.21, 0.27, "#e4f7ff"), (0.13, 0.38, "#cdeefc"), (0.035, 0.445, "#ffffff"), (0.035, 0.455, "#ffffff"), (0.12, 0.52, sand), (0.18, 0.59, "#6bbcf2"),
          (0.18, 0.59, "#e4f7ff"), (0.215, 0.69, "#d4f1fd"), (0.15, 0.78, "#e4f7ff")], 16, h=h, hard=70)
    for i in range(4):
        a = TAU * (i + 0.5) / 4
        x, z = 0.265 * math.sin(a), 0.265 * math.cos(a)
        spun([(0.03, 0.12, ICE_DARK), (0.045, 0.24, ICE), (0.028, 0.44, ICE_LIGHT), (0.045, 0.64, ICE), (0.03, 0.78, ICE_DARK)], 7, (x, 0, z), h=h, hard=60)
        ball((x, 0.45, z), 0.042, "#ffffff", ICE, 7, 4, h=h)
    save("hourglass", {"Body": place(Heap(), h, (0, 0.03, 0), rot(0.4, -0.12))}, 0.5)


def half_lid(h, wide, deep, tall, color, light, y=0.0, rim=None, n=8, edge=0.0):
    """The round top of a chest: from its back (z = 0) to its front (z = deep)."""
    for i in range(n):
        v, nn, c = [], [], []
        for a in (math.pi * i / n, math.pi * (i + 1) / n):
            z, yy = deep / 2 - deep / 2 * math.cos(a), y + tall * math.sin(a)
            for x in (-wide / 2, wide / 2):
                v.append((x, yy, z))
                nn.append((0, math.sin(a), -math.cos(a) * 0.9))
                c.append(mix(color, light, 0.25 + 0.75 * math.sin(a) if i % 2 else 0.6 * math.sin(a)))
        put(h, v, [(0, 1, 3, 2)], A(c), normals=nn, shade=0.2)
    for s in (-1, 1):
        v = [(s * wide / 2, y + tall * math.sin(math.pi * i / n), deep / 2 - deep / 2 * math.cos(math.pi * i / n)) for i in range(n + 1)]
        put(h, v, [tuple(range(n + 1))], [color] * (n + 1), normals=[(s, 0, 0)] * (n + 1), shade=0.2)
    put(h, [(-wide / 2, y, 0), (wide / 2, y, 0), (wide / 2, y, deep), (-wide / 2, y, deep)], [(0, 1, 2, 3)], [mix(color, "#201008", 0.5)] * 4, normals=[(0, -1, 0)] * 4, shade=0)


def chest(gold=False):
    b, lid = Heap(), Heap()
    wide, deep, tall = 0.96, 0.64, 0.42
    if gold:
        wood, wood_light, metal, metal_light = "#2f4fae", "#4f78dc", GOLD, GOLD_LIGHT
    else:
        wood, wood_light, metal, metal_light = "#a8662f", "#cf9150", "#7f889b", "#b9c2d0"
    for k in range(3):
        rbox((wide, tall / 3 - 0.012, deep), (0, 0.06 + tall / 6 + k * tall / 3, 0), wood_light if k % 2 else wood, 0.015, h=b)
    # coins inside, seen when it opens
    place(b, spun([(1.0, 0, GOLD_DARK), (0.8, 0.6, GOLD), (0, 1.0, GOLD_LIGHT)], 12, hard=80, wobble=lambda a, y: 1 + 0.06 * math.sin(a * 7)), (0, 0.06 + tall, 0), NONE, (wide * 0.44, 0.13, deep * 0.42))
    for i in range(7):
        a = i * 2.4
        q = 0.30 * math.sqrt((i + 0.5) / 9)
        spun([(0.075, 0, GOLD_DARK), (0.085, 0.015, GOLD), (0.06, 0.035, GOLD_LIGHT), (0, 0.035, "#fff2b0")], 9, (q * 1.25 * math.sin(a), 0.06 + tall + 0.10 - 0.2 * q, q * 0.75 * math.cos(a)), rot(a, 0.45 * math.sin(i * 3), 0.3), b)
    r = 0.022
    for s in (-1, 1):
        for z in (-1, 1):
            rbox((0.10, tall + 0.05, 0.10), (s * (wide / 2 - 0.03), 0.055 + tall / 2, z * (deep / 2 - 0.03)), metal, r, h=b)
            rbox((0.15, 0.10, 0.15), (s * (wide / 2 - 0.03), 0.05, z * (deep / 2 - 0.03)), metal_light if gold else metal, r, h=b)
    rbox((wide + 0.05, 0.055, deep + 0.05), (0, 0.06 + tall - 0.03, 0), metal, r, h=b)
    z0 = -deep / 2
    half_lid(lid, wide, deep, 0.31, wood, wood_light)
    for x in (-wide / 2 + 0.045, wide / 2 - 0.045) + ((0.0, ) if gold else ()):
        strip_ = Heap()
        path = [(deep / 2 - (deep / 2 + 0.0) * math.cos(a), 0.325 * math.sin(a)) for a in np.linspace(0.02, math.pi - 0.02, 9)]
        strip(strip_, path, 0.03, 0.12, metal, r=0.4)
        place(lid, strip_, (x, 0.0, 0), A([[0, 0, 1], [0, 1, 0], [1, 0, 0]], float))
    rbox((wide + 0.05, 0.05, deep + 0.05), (0, 0.02, deep / 2), metal, r, h=lid, bottom=True)
    rbox((0.19, 0.20, 0.07), (0, -0.04, deep + 0.03), metal_light, 0.03, h=lid, bottom=True)
    pin((0, -0.03, deep + 0.055), (0, -0.03, deep + 0.075), 0.032, INK, 8, h=lid)
    rbox((0.028, 0.07, 0.02), (0, -0.075, deep + 0.065), INK, 0.004, h=lid)
    if gold:
        gems = (("#f0415c", 0.0), ("#35c46a", -0.24), ("#35c46a", 0.24), ("#58b8ff", -0.40), ("#58b8ff", 0.40))
        for c, x in gems:
            for (y, z, t) in ((0.22, deep * 0.87, 0.75), ):
                gem_ = spun([(0.055, 0, mix(c, "#101030", 0.3)), (0.05, 0.02, c), (0.028, 0.045, mix(c, "#ffffff", 0.45)), (0, 0.045, mix(c, "#ffffff", 0.65))], 6, hard=10)
                place(lid, gem_, (x, y + 0.02, z), rot(0, t))
            gem_ = spun([(0.05, 0, mix(c, "#101030", 0.3)), (0.045, 0.02, c), (0.025, 0.04, mix(c, "#ffffff", 0.45)), (0, 0.04, mix(c, "#ffffff", 0.65))], 6, hard=10)
            if x:
                place(b, gem_, (x * 0.95, 0.24, deep / 2), rot(0, math.pi / 2))
    else:
        bow(lid, (0, 0.30, deep * 0.52), 0.42)
        strip_ = Heap()
        strip(strip_, [(deep / 2 - deep / 2 * math.cos(a), 0.32 * math.sin(a)) for a in np.linspace(0.02, math.pi - 0.02, 9)], 0.022, 0.13, RED, r=0.3)
        place(lid, strip_, (0, 0, 0), A([[0, 0, 1], [0, 1, 0], [1, 0, 0]], float))
    save("chest_gold" if gold else "chest", {"Body": b, "Lid": (lid, (0, 0.06 + tall, z0))}, 0.55)


def gift():
    b, lid = Heap(), Heap()
    rbox((0.78, 0.60, 0.72), (0, 0.30, 0), "#f7b733", 0.04, h=b, low="#dd8f22")
    rbox((0.12, 0.605, 0.745), (0, 0.30, 0), RED, 0.012, h=b)
    rbox((0.805, 0.605, 0.12), (0, 0.30, 0), RED, 0.012, h=b)
    eyes = {}
    for s, name in ((-1, "EyeL"), (1, "EyeR")):
        v = []
        for i in range(12):
            a = TAU * i / 12
            q = 0.150 if i % 2 else 0.115
            v.append((q * math.sin(a), q * math.cos(a)))
        slab(v, 0.02, (s * 0.21, 0.36, 0.365), "#c97a1c", 0.0, h=b, back=False)
        slab([(x * 0.84, y * 0.84) for x, y in v], 0.02, (s * 0.21, 0.36, 0.369), "#2a1510", 0.0, h=b, back=False)
        e = ball((0, 0, 0), 0.072, "#ffffff", "#dfe8f2", 10, 6, (1, 1, 0.5))
        ball((0.012, 0.0, 0.028), 0.034, INK, around=7, rings=4, h=e, size=(1, 1, 0.5))
        eyes[name] = (e, (s * 0.21, 0.36, 0.385))
    rbox((0.86, 0.17, 0.80), (0, 0.085, 0.40), "#4f9fe0", 0.035, h=lid, top="#6fb8f0", bottom=True, low="#2f74b5")
    rbox((0.13, 0.178, 0.825), (0, 0.088, 0.40), RED, 0.012, h=lid)
    rbox((0.885, 0.178, 0.13), (0, 0.088, 0.40), RED, 0.012, h=lid)
    bow(lid, (0, 0.16, 0.42), 0.46)
    save("gift", {"Body": b, "Lid": (lid, (0, 0.60, -0.40)), **eyes}, 0.55)


def pot():
    h = Heap()
    clay, dark, light = "#d5723f", "#9d4526", "#f09a62"
    spun([(0.20, 0.0, dark), (0.26, 0.03, clay), (0.385, 0.20, clay), (0.42, 0.36, light), (0.36, 0.53, clay), (0.24, 0.63, clay), (0.23, 0.68, dark), (0.31, 0.74, light), (0.31, 0.79, light), (0.24, 0.80, clay), (0.20, 0.72, "#5a2514"),
          (0, 0.66, "#43190e")], 20, h=h, hard=55)
    for s in (-1, 1):
        rope([(s * 0.28, 0.72, 0), (s * 0.44, 0.72, 0), (s * 0.50, 0.60, 0), (s * 0.45, 0.48, 0), (s * 0.37, 0.45, 0)], 0.042, clay, 7, h)
    fish_mark(h, (0, 0.455, 0.40), 0.50, "#56c4b6", rot(0, -0.36), 0.05)
    save("pot", {"Body": h})


def barrel():
    h = Heap()
    n = 14
    prof = [(0.29, 0.0), (0.335, 0.14), (0.365, 0.40), (0.335, 0.66), (0.29, 0.80)]
    spun([(r, y, "#b56f38") for r, y in prof] + [(0.265, 0.81, WOOD_LIGHT), (0.255, 0.77, WOOD_DARK), (0, 0.77, WOOD)], n, h=h, hard=40, tone=lambda a, y: 1.0 + 0.22 * ((int(round(a / TAU * n)) % 2) - 0.4))
    for y, r in ((0.13, 0.338), (0.67, 0.338)):
        spun([(r - 0.012, y - 0.05, STEEL_DARK), (r + 0.016, y - 0.045, STEEL), (r + 0.016, y + 0.045, STEEL_LIGHT), (r - 0.012, y + 0.05, STEEL)], n, h=h)
    rbox((0.50, 0.012, 0.012), (0, 0.774, 0.07), WOOD_DARK, 0.002, h=h)
    rbox((0.50, 0.012, 0.012), (0, 0.774, -0.09), WOOD_DARK, 0.002, h=h)
    save("barrel", {"Body": h})


def carrot():
    h = Heap()
    heap_of_snow(h, 0.58, 0.46, 0.27, 2)
    heap_of_snow(h, 0.22, 0.18, 0.13, 4, 9, (-0.42, 0, 0.34))
    one = Heap()
    o, d, l_ = "#ff8a2b", "#d95f14", "#ffb057"
    spun([(0.0, -0.36, d), (0.05, -0.30, d), (0.105, -0.05, o), (0.15, 0.18, o), (0.12, 0.26, l_), (0, 0.27, l_)], 11, h=one, hard=80, tone=lambda a, y: 1.0)
    for i, y in enumerate((-0.12, 0.0, 0.10)):
        a = 0.3 - 0.5 * (i % 2)
        rope([(0.99 * (0.115 + 0.14 * y + 0.0) * math.sin(a + t), y + 0.0, 1.05 * (0.118 + 0.14 * y) * math.cos(a + t)) for t in np.linspace(-0.45, 0.45, 5)], 0.010, d, 4, one)
    for k in range(5):
        a = TAU * k / 5
        ball((0.09 * math.sin(a), 0.38 + 0.05 * (k % 2), 0.09 * math.cos(a)), 0.065, "#5cbf45", "#2f8a35", 6, 4, (0.8, 2.0, 0.8), one, turn=rot(a, 0.5))
    place(h, one, (0.07, 0.36, 0.05), rot(0.6, 0.45, -0.2))
    save("carrot", {"Body": h})


def lamp_top(h, glow, y, k=1.0, iron="#3f5563", iron_light="#68828f"):
    """The glass of a street lamp and its roof, its foot at the height y."""
    n = 4
    q = math.sqrt(2)
    turn = rot(math.pi / 4)
    one, two = Heap(), Heap()
    spun([(0.06, 0, iron), (0.10 * q, 0.04, iron), (0.115 * q, 0.07, iron_light), (0, 0.07, iron_light)], n, turn=turn, h=one)
    spun([(0.095 * q, 0.07, "#ffb648"), (0.12 * q, 0.22, "#fff0b0"), (0.145 * q, 0.38, "#ffd070")], n, turn=turn, h=two, kind="glow")
    for sx in (-1, 1):
        for sz in (-1, 1):
            beam((sx * 0.10, 0.06, sz * 0.10), (sx * 0.152, 0.39, sz * 0.152), 0.03, 0.03, iron, 0.004, h=one)
    spun([(0.17 * q, 0.375, iron), (0.19 * q, 0.41, iron_light), (0.10 * q, 0.53, iron), (0.05 * q, 0.56, iron), (0.03, 0.58, iron), (0, 0.58, iron)], n, turn=turn, h=one)
    ball((0, 0.61, 0), 0.045, iron_light, iron, 7, 4, h=one)
    place(h, one, (0, y, 0), NONE, k)
    place(glow, two, (0, y, 0), NONE, k)


def lamp():
    h, g = Heap(), Heap()
    iron, light = "#3f5563", "#68828f"
    spun([(0.21, 0.0, iron), (0.22, 0.06, light), (0.15, 0.10, iron), (0.12, 0.30, light), (0.075, 0.34, iron), (0.06, 0.40, iron), (0.055, 0.72, light), (0.08, 0.76, iron), (0, 0.78, iron)], 10, h=h)
    lamp_top(h, g, 0.76, 1.25)
    save("lamp", {"Body": h, "LampGlow": g}, 0.4)


# --- powers ---

def cloud():
    h = Heap()
    for x, y, z, r in ((0, 0.10, 0, 0.44), (0.42, -0.04, 0, 0.32), (-0.42, -0.04, 0, 0.32), (0.70, -0.12, 0, 0.20), (-0.70, -0.12, 0, 0.20), (0.2, -0.14, 0.16, 0.26), (-0.2, -0.14, 0.16, 0.26), (0, 0.05, -0.2, 0.36)):
        ball((x, y, z), r, "#ffffff", "#b4d2f0", 11, 7, (1, 0.92, 1), h)
    for s in (-1, 1):
        rope([(s * 0.17 + 0.075 * t, 0.10 - 0.045 * (1 - t * t), 0.435 - 0.02 * abs(t)) for t in np.linspace(-1, 1, 6)], 0.017, INK, 5, h)
        ball((s * 0.30, -0.02, 0.36), 0.06, "#ffb3bd", around=8, rings=4, h=h, size=(1.2, 0.8, 0.35))
    smile(h, (0, 0.0, 0.445), 0.07, 0.035, 0.015)
    save("cloud", {"Body": place(Heap(), h, (0, 0, 0), rot(0, -0.35))}, 0.35)


def bolt():
    """Its top at (0, 0, 0): it hangs down and is 1 m long."""
    h = Heap()
    slab([(-0.16, 0.0), (0.14, 0.0), (0.03, -0.32), (0.23, -0.32), (-0.13, -1.0), (-0.03, -0.52), (-0.25, -0.52)], 0.10, (0, 0, 0), "#ffe23a", 0.03, side="#ffab1a", h=h, kind="glow")
    save("bolt", {"Body": h}, 0)


def hedgehog():
    h = Heap()
    skin = "#a9def7"
    place(h, ball((0, 0, 0), 0.40, "#79c3ee", "#4c9fd6", 14, 9), (0, 0.42, -0.08), NONE, (0.95, 0.9, 1.12))
    ball((0, 0.36, 0.30), 0.25, "#cdeefd", skin, 12, 8, (1.05, 0.95, 1.0), h)
    ball((0, 0.31, 0.50), 0.10, "#dff6ff", skin, 8, 5, (1, 0.85, 1.3), h)
    ball((0, 0.345, 0.63), 0.045, INK, around=7, rings=5, h=h)
    for s in (-1, 1):
        eye(h, (s * 0.125, 0.43, 0.505), 0.045)
        ball((s * 0.185, 0.33, 0.47), 0.045, "#ffb3bd", around=6, rings=4, h=h, size=(1, 0.7, 0.4))
        ball((s * 0.20, 0.57, 0.26), 0.085, "#8fd0f2", around=7, rings=5, h=h, size=(1, 1.1, 0.5))
        for z in (-0.28, 0.20):
            ball((s * 0.20, 0.07, z), 0.085, "#cdeefd", "#7fc4ec", 7, 5, (1, 0.9, 1.25), h)
    smile(h, (0, 0.275, 0.60), 0.05, 0.02, 0.010)
    gold = (1 + math.sqrt(5)) / 2
    m = 58
    for i in range(m):
        y = 1 - 1.42 * (i + 0.5) / m
        a = TAU * i / gold
        q = math.sqrt(1 - y * y)
        d = A((q * math.sin(a), y, q * math.cos(a)))
        if d[2] > 0.55 - 0.25 * max(d[1], 0) or (d[1] < -0.2 and d[2] > 0.1):
            continue
        at = A((0, 0.42, -0.08)) + d * (0.36, 0.34, 0.42)
        way = d + A((0, 0.05, -0.38))
        way /= np.linalg.norm(way)
        k = 0.5 + 0.5 * math.sin(i * 2.7)
        spun([(0.075, 0, mix(ICE_DARK, ICE, k)), (0, 0.30 - 0.05 * k, "#f4fdff")], 5, at, aim((0, 0, 0), way, (0.3, 0.2, 1)), h, hard=5)
    save("hedgehog", {"Body": h}, 0.6)


def rotor(h, r, count=2, color="#5a9fe8", light="#a9d4ff"):
    for k in range(count):
        one = Heap()
        slab([(0.02, -0.03), (r * 0.6, -0.07), (r, -0.045), (r, 0.03), (r * 0.5, 0.045), (0.02, 0.03)], 0.02, (0, 0, 0), color, 0.0, UP, light, one)
        place(h, one, (0, 0, 0), rot(TAU * k / count, 0.0))
    ball((0, 0.01, 0), 0.045, RED, RED_DARK, 7, 4, h=h)


def drone():
    """A helper that hovers: the feet at y = 0."""
    h = Heap()
    coat, coat_light = "#29313f", "#4a5568"
    ball((0, 0.38, 0), 0.30, coat, "#171c26", 11, 7, (1, 1.15, 0.95), h, coat_light)
    ball((0, 0.35, 0.075), 0.255, "#ffffff", "#dbe6f2", 11, 7, (0.95, 1.1, 0.95), h)
    body, h = h, Heap()  # the head is made apart: it looks up to the player
    ball((0, 0.74, 0.0), 0.235, coat, "#171c26", 11, 7, (1.05, 0.98, 1), h, coat_light)
    for s in (-1, 1):
        ball((s * 0.085, 0.735, 0.075), 0.145, "#ffffff", around=9, rings=6, h=h, size=(0.85, 1.1, 1.05))
        eye(h, (s * 0.09, 0.755, 0.222), 0.034)
        ball((s * 0.15, 0.685, 0.19), 0.03, "#ffb3bd", around=6, rings=3, h=h, size=(1, 0.7, 0.4))
        ball((s * 0.12, 0.05, 0.08), 0.10, "#ffa22e", "#d97612", 8, 5, (0.9, 0.5, 1.35), body)
        ball((s * 0.31, 0.40, 0), 0.13, coat, "#171c26", 7, 5, (0.45, 1.5, 0.9), body, turn=rot(0, 0, s * 0.45))
        beam((s * 0.27, 0.52, -0.02), (s * 0.55, 0.62, -0.02), 0.05, 0.05, STEEL, 0.01, h=body)
        spun([(0.055, -0.07, STEEL_DARK), (0.06, 0.05, STEEL_LIGHT), (0.02, 0.07, STEEL_DARK), (0.015, 0.11, STEEL_DARK), (0, 0.11, STEEL_DARK)], 8, (s * 0.57, 0.63, -0.02), h=body)
    ball((0, 0.695, 0.235), 0.055, "#ffa22e", "#d97612", 8, 5, (1.2, 0.7, 1.2), h)
    # the cap: four colours
    for k, c in enumerate((RED, "#ffd23c", "#43b649", BLUE)):
        a = math.pi / 4 + k * math.pi / 2
        spun([(0.252, 0.0, c), (0.235, 0.08, c), (0.16, 0.17, c), (0, 0.205, mix(c, "#ffffff", 0.25))], 4, (0, 0.80, -0.01), h=h, hard=80, arc=(a, a + math.pi / 2))
    slab([(-0.18, 0.0), (0.18, 0.0), (0.14, -0.08), (0.05, -0.11), (-0.05, -0.11), (-0.14, -0.08)], 0.03, (0, 0.85, 0.17), "#43b649", 0.0, UP, "#2f8f3a", h)
    pin((0, 0.98, -0.01), (0, 1.07, -0.01), 0.018, STEEL_DARK, 6, h=h)
    q = 0.62
    place(body, h, A((0, 0.62, 0)) - rot(0, -q) @ A((0, 0.62, 0)), rot(0, -q))
    tip = A((0, 0.62, 0)) + rot(0, -q) @ A((0, 0.45, -0.01))
    h = body
    top, left, right = Heap(), Heap(), Heap()
    rotor(top, 0.26)
    rotor(left, 0.20)
    rotor(right, 0.20)
    save("drone", {"Body": h, "Spin": (top, tuple(tip)), "SpinL": (left, (-0.57, 0.75, -0.02)), "SpinR": (right, (0.57, 0.75, -0.02))}, 0.4)


def accordion():
    """The two boxes stand at x = -0.34 and 0.34 (Left, Right); Bellows between them has its middle in the middle: scale it along x."""
    left, right, mid = Heap(), Heap(), Heap()
    rbox((0.16, 0.66, 0.42), (0, 0, 0), RED, 0.035, h=left, bottom=True)
    rbox((0.05, 0.56, 0.30), (-0.095, 0, 0.0), "#ffd23c", 0.015, h=left, bottom=True)
    rbox((0.13, 0.60, 0.06), (-0.02, 0, 0.235), BLUE_DARK, 0.012, h=left, bottom=True)
    for i in range(7):
        y = -0.246 + 0.082 * i
        rbox((0.12, 0.072, 0.04), (-0.02, y, 0.265), "#ffffff", 0.006, h=left)
        if i % 3 != 2:
            rbox((0.07, 0.036, 0.04), (0.005, y + 0.041, 0.282), INK, 0.006, h=left)
    rbox((0.16, 0.66, 0.42), (0, 0, 0), BLUE, 0.035, h=right, bottom=True)
    rbox((0.02, 0.54, 0.30), (0.08, 0, 0), BLUE_DARK, 0.008, h=right, bottom=True)
    for i in range(12):
        ball((-0.035 + 0.07 * (i % 2), -0.24 + 0.095 * (i // 2), 0.215), 0.025, "#ffffff", "#c9d6e6", 6, 3, h=right)
    n = 6
    x0 = 0.27
    for k in range(n * 2):
        a, b = -x0 + 2 * x0 * k / (n * 2), -x0 + 2 * x0 * (k + 1) / (n * 2)
        ra, rb = (0.86, 1.0) if k % 2 == 0 else (1.0, 0.86)
        c0, c1 = ("#b3262f", "#ff5a50") if k % 2 == 0 else ("#ffd65a", "#c98a1c")
        w, v, cc = (0.31, 0.195), [], []
        for x, q, c in ((a, ra, c0), (b, rb, c1)):
            for sy, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                v.append((x, sy * w[0] * q, sz * w[1] * q))
                cc.append(lin(c))
        for i in range(4):
            j = (i + 1) % 4
            p = [v[i], v[j], v[4 + j], v[4 + i]]
            nn = np.cross(A(p[1]) - p[0], A(p[3]) - p[0])
            nn *= 1 if nn @ (A(p).mean(0) * (0, 1, 1)) > 0 else -1
            put(mid, p, [(0, 1, 2, 3)], A([cc[i], cc[j], cc[4 + j], cc[4 + i]]), normals=[nn / np.linalg.norm(nn)] * 4, shade=0)
    save("accordion", {"Bellows": (mid, (0, 0, 0)), "Left": (left, (-0.34, 0, 0)), "Right": (right, (0.34, 0, 0))}, 0.4)


def mallow(h, at, r=0.09, turn=NONE):
    return spun([(r * 0.9, 0, "#e3cfd0"), (r, 0.03, "#fff3ee"), (r, 0.11, "#ffffff"), (r * 0.86, 0.14, "#ffffff"), (0, 0.145, "#ffffff")], 9, at, turn, h, hard=60)


COCOA, COCOA_LIGHT, COCOA_DARK = "#7a4527", "#a3673f", "#542c17"


def cup():
    """It hovers upright; tilt it round z to pour towards -x. Its middle is at (0, 0, 0)."""
    h = Heap()
    spun([(0.24, -0.34, RED_DARK), (0.32, -0.31, RED), (0.385, -0.05, RED), (0.39, 0.30, RED), (0.395, 0.34, RED_LIGHT), (0.35, 0.345, RED_LIGHT), (0.335, 0.27, "#b98a6a"), (0.335, 0.24, COCOA_LIGHT), (0.2, 0.25, COCOA), (0, 0.25, COCOA)],
         20, h=h, hard=50)
    for k in range(18):
        a, y = TAU * (k % 6) / 6 + (0.52 if (k // 6) % 2 else 0), -0.18 + 0.19 * (k // 6)
        r = 0.36 if k < 6 else 0.393
        ball((r * math.sin(a), y, r * math.cos(a)), 0.055, "#fff6ee", around=7, rings=3, h=h, size=(1, 1, 0.35), turn=rot(a))
    rope([(0.37, 0.20, 0), (0.56, 0.20, 0), (0.62, 0.04, 0), (0.55, -0.12, 0), (0.37, -0.12, 0)], 0.055, RED, 8, h)
    mallow(h, (0.10, 0.21, 0.08), 0.11, rot(0.4, 0.2))
    mallow(h, (-0.14, 0.21, 0.05), 0.11, rot(1.4, -0.2))
    mallow(h, (0.0, 0.21, -0.16), 0.10, rot(0.0, 0.15))
    save("cup", {"Body": h}, 0.4)


def cocoa():
    """A puddle, r = 1."""
    h = Heap()

    def wob(a, y):
        return 1 + 0.06 * math.sin(a * 3 + 1) + 0.035 * math.sin(a * 5 + 2)
    spun([(0.93, 0.0, COCOA_DARK), (0.94, 0.03, COCOA_LIGHT), (0.86, 0.055, COCOA), (0.55, 0.06, COCOA), (0, 0.06, COCOA_LIGHT)], 30, h=h, hard=85, wobble=wob)
    for r, a0, a1 in ((0.62, 0.4, 1.9), (0.42, 2.6, 4.4), (0.70, 3.6, 4.6), (0.25, 5.0, 6.6)):
        rope([(r * math.sin(a), 0.062, r * math.cos(a)) for a in np.linspace(a0, a1, 8)], 0.016, "#c08a5e", 4, h, sizes=[0.004, 0.018, 0.024, 0.026, 0.026, 0.024, 0.018, 0.004])
    for x, z, t in ((0.35, 0.30, 0.3), (-0.42, 0.15, 1.2), (0.05, -0.45, 2.0), (-0.1, 0.55, 0.8)):
        mallow(h, (x, 0.05, z), 0.12, rot(t, 0.12))
    for x, z, r in ((1.12, 0.35, 0.09), (-1.05, -0.45, 0.11)):
        spun([(r, 0.0, COCOA_DARK), (r * 0.9, 0.03, COCOA_LIGHT), (0, 0.04, COCOA)], 9, (x, 0, z), h=h, hard=80)
    save("cocoa", {"Body": h}, 0.2)


def flames(count, r, tall, start, colors):
    h = Heap()
    for k in range(count):
        a = TAU * (k + start) / count
        t = tall * (1.0 + 0.30 * math.sin(k * 2.3 + start * 9))
        x, z = r * math.sin(a), r * math.cos(a)
        w = 1.05 * r * math.pi / count
        lean = 0.14 * (-1 if k % 2 else 1)
        rows = [(0.0, 0.92, colors[0]), (0.18, 1.0, colors[0]), (0.42, 0.78, colors[1]), (0.72, 0.38, colors[1]), (1.0, 0.0, colors[2])]
        n = 7
        v, c = [], []
        for y, q, col in rows:
            for i in range(n):
                b = TAU * i / n
                s, o = w * q * math.sin(b), 0.10 * q * math.cos(b)
                shift = lean * y * y + 0.05 * math.sin(y * 7 + k)
                v.append((x + (s + shift) * math.cos(a) + o * math.sin(a), y * t, z - (s + shift) * math.sin(a) + o * math.cos(a)))
                c.append(lin(col))
        f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(rows) - 1) for i in range(n)]
        put(h, v, f, A(c), shade=0, kind="glow")
    return h


def fire():
    """A ring of fire, r = 1: two rings of flames to spin against each other and to stretch along y."""
    save("fire", {"FlameA": flames(12, 1.0, 0.85, 0.0, ("#ffd24a", "#ff9a2a", "#f5521f")), "FlameB": flames(10, 0.90, 0.52, 0.4, ("#fff3a8", "#ffd84a", "#ffa62e"))}, 0)


def heap():
    """What is left of a snowman."""
    h = Heap()
    heap_of_snow(h, 0.42, 0.36, 0.20, 1, 12)
    ball((0.16, 0.14, 0.12), 0.13, SNOW, SNOW_DARK, 7, 4, (1, 0.8, 1), h, cut=-0.4)
    ball((-0.18, 0.10, 0.10), 0.12, SNOW, SNOW_DARK, 7, 4, (1, 0.8, 1), h, cut=-0.4)
    save("heap", {"Body": h}, 0.3)


ALL = {**{k: (lambda k=k: flake(k)) for k in FLAKES}, "snowball": snowball, "spike": spike, "rocket": rocket, "fish": fish, "boomerang": boomerang, "note": note, "cookie": cookie, "magnet": magnet, "heart": heart,
       "dinner": dinner, "hourglass": hourglass, "chest": chest, "chest_gold": lambda: chest(True), "gift": gift, "pot": pot, "barrel": barrel, "carrot": carrot, "lamp": lamp, "cloud": cloud, "bolt": bolt,
       "hedgehog": hedgehog, "drone": drone, "accordion": accordion, "cup": cup, "cocoa": cocoa, "fire": fire, "heap": heap}

if __name__ == "__main__":
    factory_parts.main(ALL)
