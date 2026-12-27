"""What floats in the space world of the kart racing (docs/references/kart_tracks.jpg, below on the right), as heaps for kart_space.py: planets with rings,
a moon of cheese, a rocket, a comet, stars, stones with crystals, a satellite, a flying saucer. Front -Y, metres or radius 1."""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kart_soft import (A, TAU, Heap, ball, cone, cut, ell, lathe, lin, lump, melt, mix, ringed, rope, skin, smooth, star, turn)  # noqa: E402

LIGHT = A((0.45, -0.55, 0.70))  # where the light comes from (Blender axes), for what is painted with its own shade
LIGHT = LIGHT / np.linalg.norm(LIGHT)
CHEESE, HOLE = "#ffe068", "#f5a63e"


def shaded(n, c, dark=(0.34, 0.28, 0.62)):
    """Light and shade painted on."""
    k = smooth(-0.55, 0.75, n @ LIGHT)[:, None]
    return c * (A(dark) * (1 - k) + A((1.06, 1.04, 1.02)) * k)


def planet(colour, around=26, rings=16, kind="glow"):
    """Radius 1; colour(points on the ball) -> colours; light and shade are painted on by lit()."""
    v = [(0, 0, -1)] + [(math.sin(b) * math.cos(TAU * i / around), math.sin(b) * math.sin(TAU * i / around), -math.cos(b)) for b in (math.pi * k / rings for k in range(1, rings)) for i in range(around)] + [(0, 0, 1)]
    v = A(v)
    f = []
    for i in range(around):
        j = (i + 1) % around
        f.append((0, 1 + j, 1 + i))
        for k in range(rings - 2):
            a, b = 1 + k * around, 1 + (k + 1) * around
            f.append((a + i, a + j, b + j, b + i))
        a = 1 + (rings - 2) * around
        f.append((a + i, a + j, len(v) - 1))
    return Heap().faces(v, f, colour(v), kind, normals=v)


def lit(heap):
    """After a heap was put at its place: paints light and shade."""
    return heap.paint(lambda v, n, c: shaded(n, c))


def bands(colors, wave=0.10, waves=3, soft=0.05):
    """Stripes round a planet."""
    def f(v):
        z = (v[:, 2] + 1) / 2 + wave * 0.5 * np.sin(np.arctan2(v[:, 1], v[:, 0]) * waves + v[:, 2] * 4) * (1 - v[:, 2] ** 2)
        k = np.clip(z, 0, 0.9999) * len(colors)
        i = k.astype(int)
        t = smooth(1 - soft * len(colors), 1, k - i)
        cs = A([lin(c) for c in colors])
        return cs[i] * (1 - t[:, None]) + cs[np.minimum(i + 1, len(colors) - 1)] * t[:, None]
    return f


def islands(sea, land, seed=1, ice="#ffffff"):
    rnd = random.Random(seed)
    w = [(A([rnd.gauss(0, 1) for _ in range(3)]), rnd.uniform(0, 6)) for _ in range(6)]

    def f(v):
        h = sum(np.sin(v @ q * 2.0 + p) for q, p in w) / 2.2
        c = mix(sea, land, smooth(0.05, 0.20, h))
        return c * (1 - smooth(0.78, 0.86, np.abs(v[:, 2]))[:, None]) + lin(ice) * smooth(0.78, 0.86, np.abs(v[:, 2]))[:, None]
    return f


def cheese(target=1900):
    """The big moon of cheese, radius 1."""
    rnd = random.Random(11)
    f = ell((0, 0, 0), (1, 1, 1))
    paints = []
    placed = []
    for k in range(60):
        n = A([rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 0.8)])
        n /= np.linalg.norm(n)
        r = rnd.choice((0.26, 0.21, 0.15, 0.12, 0.10)) if len(placed) > 5 else 0.28
        if any(np.linalg.norm(n - m) < (r + q) * 1.25 for m, q in placed):
            continue
        placed.append((n, r))
        at = n * (1 + r * 0.45)
        big = r * 1.12
        f = cut(0.05, f, lambda p, at=at, big=big: big - np.linalg.norm(p - at, axis=1))
        paints.append((lambda p, at=at, big=big: np.linalg.norm(p - at, axis=1) - big * 1.015, HOLE))
    h = Heap().pieces(skin(f, (-1.05,) * 3, (1.05,) * 3, 0.062, target, CHEESE, paints), field=f)
    return h


def rocket():
    """2.6 long, flies towards -Y; the flame is a glowing part."""
    white, red, blue = "#f4f7ff", "#f0503c", "#4aa8f0"
    prof = [(0.20, -1.0), (0.30, -0.86), (0.42, -0.35), (0.45, 0.10), (0.40, 0.55), (0.385, 0.62), (0.25, 1.02), (0.0, 1.35)]
    body = Heap()
    for a, b, colors in ((0, 2, ["#8d95b0", "#aab2cc", white]), (1, 5, [white] * 5), (5, 7, [red] * 3)):
        body.set(lathe(prof[a:b + 1], colors[:b + 1 - a] if len(colors) >= b + 1 - a else [colors[-1]] * (b + 1 - a), 14))
    body.set(lathe([(0.41, 0.50), (0.425, 0.56), (0.40, 0.62)], ["#ffd257"] * 3, 14))
    for k in range(3):
        a = TAU * k / 3 + 0.52
        x, y = math.cos(a), math.sin(a)
        side = A((-y, x, 0)) * 0.05
        pts = [A((x * 0.38, y * 0.38, -0.15)), A((x * 0.80, y * 0.80, -0.75)), A((x * 0.78, y * 0.78, -1.15)), A((x * 0.30, y * 0.30, -0.80))]
        v = [p + side for p in pts] + [p - side for p in pts]
        body.faces(v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3)], [red, red, "#c93a34", red] * 2, "paint_both", flat=True, shade=0.5)
    for s in (-1, 1):
        body.pieces(ball((0, -0.40 * s, 0.18), (0.205, 0.08, 0.205), "#ffd257", None, 12, 6), ball((0, -0.435 * s, 0.18), (0.155, 0.075, 0.155), blue, None, 12, 6),
                    ball((-0.05, -0.50 * s, 0.24), (0.045, 0.02, 0.045), "#ffffff", None, 6, 4))
    flame = Heap()
    for r, long, c0, c1 in ((0.27, 1.25, "#ff8a2c", "#ff5a4a"), (0.19, 0.85, "#ffd84a", "#ffb03c"), (0.11, 0.5, "#fffbe0", "#fff0a0")):
        flame.set(lathe([(0.0, -1.0 - long), (r * 0.6, -1.0 - long * 0.5), (r, -1.08), (r * 0.7, -0.97)], [c1, c0, c0, c0], 9, kind="glow"))
    body.set(flame)
    return Heap().set(body, tilt=math.pi / 2)  # its tip towards -Y


def comet():
    """Radius 1, flies towards -Y, its tail 14 long; fades into the colour of the sky."""
    h = Heap()
    for r, long, c0, c1 in ((1.0, 15, "#bfe8ff", "#2a1a58"), (0.55, 10, "#ffffff", "#8a9aff")):
        prof = [(0.0, -r)] + [(r * math.cos(b), r * math.sin(b)) for b in (-0.9, -0.3, 0.2)] + [(r * 0.75, long * 0.25), (r * 0.42, long * 0.6), (0.0, long)]
        h.set(lathe(prof, [mix(c0, c1, k) for k in (0, 0, 0, 0.05, 0.35, 0.75, 1.0)], 9, kind="glow"), tilt=-math.pi / 2)
    return h


def saucer():
    """A friendly flying saucer, 2.4 wide, 1.3 tall."""
    h = lathe([(0.25, -0.30), (0.75, -0.20), (1.20, 0.02), (1.12, 0.12), (0.62, 0.26), (0.55, 0.30)], ["#8a7be0", "#a99cf5", "#e6e2ff", "#ffffff", "#c9c0ff", "#ffd257"], 18)
    h.set(lathe([(0.53, 0.28), (0.52, 0.50), (0.38, 0.76), (0.0, 0.88)], ["#8fe9ff", "#a8f0ff", "#d5faff", "#ffffff"], 14))
    for k in range(9):
        a = TAU * k / 9
        h.pieces(ball((1.02 * math.cos(a), 1.02 * math.sin(a), 0.08), (0.10, 0.10, 0.09), ("#ff8fc0", "#ffe05a", "#7af0b0")[k % 3], None, 6, 4), kind="glow")
    return h


def satellite():
    h = Heap()
    h.set(lathe([(0.0, -0.55), (0.36, -0.52), (0.38, -0.45), (0.38, 0.45), (0.36, 0.52), (0.0, 0.55)], ["#ffd257", "#ffd257", "#fff0b8", "#fff0b8", "#ffd257", "#ffd257"], 10))
    for s in (-1, 1):
        h.pieces(rope([(s * 0.36, 0, 0), (s * 0.75, 0, 0)], [0.05, 0.05], "#cfd6ea", 2, 5, (0, 1, 0)))
        for k in range(3):
            x = s * (0.98 + 0.46 * k)
            v = [(x - 0.21, 0.02, -0.38), (x + 0.21, 0.02, -0.38), (x + 0.21, 0.02, 0.38), (x - 0.21, 0.02, 0.38)]
            h.faces(v, [(0, 1, 2, 3)], ["#3f6fe0", "#5a8cf5", "#8fc0ff", "#5a8cf5"], "paint_both")
    h.set(lathe([(0.0, 0.0), (0.22, 0.05), (0.42, 0.22)], ["#ff9fc8", "#ffffff", "#ffffff"], 10, kind="paint_both"), (0, 0.58, 0))
    return h


GEMS = (("#7af0ff", "#d8fdff"), ("#ff9fe0", "#ffe6f8"), ("#b9a0ff", "#efe6ff"), ("#ffe27a", "#fffbe0"))


def crystal(tall, wide, color, light, at=(0, 0, 0), lean=0.0, yaw=0.0):
    v, c, f = [], [], []
    for r, z, k in ((0.75, 0, 0.0), (1.0, tall * 0.62, 0.45)):
        for i in range(5):
            v.append((wide * r * math.cos(TAU * i / 5), wide * r * math.sin(TAU * i / 5), z))
            c.append(mix(color, light, k + 0.25 * (i % 2)))
    v.append((0, 0, tall))
    c.append(lin("#ffffff"))
    for i in range(5):
        j = (i + 1) % 5
        f += [(i, j, 5 + j, 5 + i), (5 + i, 5 + j, 10)]
    return Heap().set(Heap().faces(v, f, A(c), flat=True, shade=0.3), at, yaw, tilt=lean)


def stone(seed=1, gems=3):
    """A floating stone with crystals on it, radius about 1."""
    rnd = random.Random(seed)
    b = ball((0, 0, 0), (1, 0.9, 0.62), "#8f7fd0", None, 9, 6)
    push = 1 + 0.16 * np.sin(b.v[:, 0] * 4 + seed) * np.cos(b.v[:, 1] * 5 + seed * 2) - 0.12 * np.sin(b.v[:, 2] * 7 + b.v[:, 0] * 3)
    b.v = b.v * push[:, None]
    b.v[b.v[:, 2] < 0, 2] *= 1.45
    h = Heap().pieces(b)
    low, high = (("#5b4a9c", "#b9a6f0"), ("#7a4a9c", "#f0a6dc"), ("#3f5aa8", "#9cc4fa"), ("#5b4a9c", "#c9b6ff"), ("#8a4f8c", "#ffbcc8"))[seed % 5]
    h.paint(lambda v, n, c: mix(low, high, smooth(-0.6, 0.6, v[:, 2])) * (0.75 + 0.25 * smooth(-1, 1, n @ LIGHT))[:, None])
    for k in range(gems):
        color, light = GEMS[(seed + k) % 4]
        a = TAU * k / max(gems, 1) + rnd.uniform(-0.4, 0.4)
        r = 0.0 if k == 0 else 0.45
        h.set(crystal(rnd.uniform(0.7, 1.0) * (1.25 if k == 0 else 0.8), 0.20, color, light), (r * math.cos(a), 0.42, -r * math.sin(a)), a, tilt=0.4 if k else 0.1)
    return h


def show():
    big = planet(bands(["#7d5fd0", "#a98af0", "#e6b8ff", "#b48bf5", "#f0c8ff", "#8a6ae0", "#c9a4ff"]))
    big.set(ringed(1.35, 2.1, ["#8f7ff0", "#ffb8e8", "#a8e8ff", "#c9b0ff"], kind="glow"))
    return [("ch", cheese(), 2.4), ("pl", lit(Heap().set(big, tilt=0.35)), 4.4), ("p2", lit(planet(islands("#4aa0f0", "#7ae08a"))), 2.4), ("p3", lit(planet(bands(["#e8703c", "#ffb05a", "#ffd890", "#f08a4a", "#ffc070", "#e8703c"]))), 2.4),
            ("ro", Heap().set(rocket(), turn=1.2), 4), ("co", Heap().set(comet(), (0, 0, 0), -0.9, 0.3), 3), ("sa", saucer(), 3), ("se", satellite(), 4.4), ("st", star(1, "#ffd23f", "#fff2a0"), 2.4), ("sn", stone(1), 2.6), ("s2", stone(2), 2.6)]
