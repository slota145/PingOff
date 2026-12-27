"""Everything that lives, grows and lies about in the dinosaur world of the kart racing (docs/references/kart_tracks.jpg, below on the left), as heaps for
kart_dino.py. Animals are modelled small (about 2 units) and made bigger when they are put down; front -Y."""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kart_soft import (A, TAU, Heap, ball, cone, curve, cut, dots, ell, frond, lathe, lin, lump, melt, mix, paint_soft, rope, skin, slope, tuft, turn)  # noqa: E402

BONE = "#f3e6cc"
_far = [False]                  # models for the distance: fewer triangles, see far()


def far(make, *args):
    """The simple version of a model for the distance."""
    _far[0] = True
    model = make(*args)
    _far[0] = False
    return model


def body_(f, low, high, step, target, color, paints=(), **more):
    return skin(f, low, high, step * (1.5 if _far[0] else 1), int(target * (0.32 if _far[0] else 1)), color, paints, **more)


def spots(f, places, color, up=0.012, sides=9):
    return dots(f, places[::2], color, up, 5) if _far[0] else dots(f, places, color, up, sides)


def way(points, radii):
    """A melted snake through points."""
    n = 3 * len(points)
    p, r = curve(points, n), np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(radii)), radii)
    parts = [cone(p[i], p[i + 1], r[i], r[i + 1]) for i in range(n - 1)]
    return lambda q: np.min([part(q) for part in parts], axis=0)


def eyes(f, x, y, z, r, heap, iris="#3a6fd0", look_=(0, -1, 0.0), wide=1.0):
    """Two big shiny eyes on the sides of a head at (+-x, y, z)."""
    if _far[0]:
        for s in (-1, 1):
            heap.pieces(ball((s * x, y, z), (r, r * 0.7, r * 1.1), "#ffffff", None, 5, 3), ball((s * (x + r * 0.45), y - r * 0.35, z), (r * 0.6, r * 0.6, r * 0.7), "#141018", None, 5, 3))
        return
    for s in (-1, 1):
        n = A((s * 1.0, -0.62 * wide, 0.22))
        n /= np.linalg.norm(n)
        yaw = math.atan2(n[0], -n[1])
        rot = turn(rz=yaw)

        def disc(cx, cz, q):
            return lambda p: np.where(p[:, 1] < 0, np.hypot(p[:, 0] - cx * r, p[:, 2] - cz * r) - q * r, 1.0)
        c = -0.16 * s
        heap.pieces(ball((s * x, y, z), (r, r * 0.55, r * 1.1), "#ffffff", rot, 10, 5, [(disc(c, 0, 0.70), iris), (disc(c, 0, 0.50), "#141018"), (disc(c - 0.2, 0.32, 0.2), "#ffffff")]))


def smile(f, points, heap, thick=0.022, color="#3a2a30"):
    if _far[0]:
        return
    for s in (-1, 1):
        p = A([(s * x, y, z) for x, y, z in points])
        for _ in range(12):
            p = p - slope(f, p) * np.clip(f(p), -0.05, 0.05)[:, None]
        heap.pieces(rope(p, [thick * 0.6, thick, thick, thick * 0.6], color, 6, 3, (0, 0, 1)))


def long_neck(body="#6cc24a", belly="#e9e79a", dark="#3f9638"):
    """(body with legs and tail, neck with head round its own root). About 2.9 units tall; the root of the neck: NECK."""
    legs = [cone((s * 0.25, y, 0.85), (s * 0.27, y - 0.02, 0.10), 0.20, 0.155) for s in (-1, 1) for y in (-0.36, 0.44)]
    feet = [ell((s * 0.27, y - 0.05, 0.07), (0.17, 0.20, 0.10)) for s in (-1, 1) for y in (-0.38, 0.42)]
    tail = way([(0, 0.62, 0.95), (0.06, 1.15, 0.62), (0.22, 1.65, 0.36), (0.50, 2.10, 0.25), (0.82, 2.38, 0.34)], [0.34, 0.23, 0.14, 0.08, 0.03])
    f = melt(0.16, ell((0, 0.02, 1.02), (0.44, 0.74, 0.43)), ell((0, -0.42, 1.10), (0.34, 0.36, 0.36)), *legs, *feet, tail)
    f = cut(0.03, f, lambda p: -p[:, 2])
    under = lambda p: p[:, 2] - 0.80 - 0.25 * smooth_(p[:, 1], -0.3, -0.8) + 1.4 * np.maximum(np.abs(p[:, 0]) - 0.17, 0) + 0.6 * np.maximum(p[:, 1] - 0.5, 0)  # noqa: E731
    back = [(0.30, -0.05, 1.36, 0.13), (-0.32, 0.10, 1.34, 0.15), (0.16, 0.30, 1.44, 0.14), (-0.12, -0.25, 1.46, 0.12), (0.38, 0.36, 1.20, 0.12), (-0.40, -0.25, 1.18, 0.10), (-0.36, 0.46, 1.16, 0.12),
            (0.41, -0.28, 1.15, 0.10), (0.02, 0.62, 1.30, 0.13), (0.10, 0.95, 0.98, 0.09), (-0.16, 0.85, 1.0, 0.09), (0.17, 1.35, 0.60, 0.07)]
    one = Heap().pieces(body_(f, (-0.75, -0.95, -0.05), (1.0, 2.5, 1.6), 0.055, 1000, body, [(under, belly)]), field=f).set(spots(f, back, dark))
    for s in (-1, 1):
        for y in (-0.38, 0.42):
            for k in (-1, 0, 1) if not _far[0] else ():
                one.pieces(ball((s * 0.27 + k * 0.085, y - 0.215 + abs(k) * 0.03, 0.05), (0.036, 0.03, 0.045), "#f4edd0", None, 5, 4))
    x, y, z = NECK
    q = lambda *pts: [(a - x, b - y, c - z) for a, b, c in pts]  # noqa: E731
    neck = way(q((0, -0.42, 1.08), (0, -0.72, 1.32), (0, -0.92, 1.68), (0, -0.98, 2.10), (0, -1.02, 2.50)), [0.33, 0.26, 0.195, 0.165, 0.155])
    h = A(q((0, -1.10, 2.62))[0])
    head = melt(0.10, neck, ell(h, (0.20, 0.25, 0.19)), ell(h + (0, -0.23, -0.05), (0.165, 0.20, 0.115)))
    jaw = ell(h + (0, -0.17, -0.175), (0.13, 0.20, 0.055), turn(rx=0.16))
    g = melt(0.03, head, jaw)
    front = lambda p: np.maximum(p[:, 1] - (h[1] + 0.02) + 0.55 * (h[2] - p[:, 2]) - 0.0, 1.6 * np.abs(p[:, 0]) - 0.21) + np.where(p[:, 2] > h[2] - 0.16, 1.0, 0.0)  # noqa: E731
    marks = [(0.15, -0.60, 1.40, 0.08), (-0.16, -0.70, 1.62, 0.07), (0.13, -0.80, 1.78, 0.07), (0.0, -0.72, 1.86, 0.07), (-0.12, -0.84, 2.02, 0.06), (0.11, -0.88, 2.20, 0.055), (-0.02, -0.80, 2.36, 0.06), (0.05, -1.0, 2.80, 0.07)]
    two = Heap().pieces(body_(g, (-0.4, h[1] - 0.5, -0.4), (0.4, 0.45, h[2] + 0.3), 0.036, 760, body, [(front, belly)]), field=g,
                        soft=[(h + (s * 0.17, -0.17, -0.04), (0.06, 0.07, 0.05), "#ff9d8a") for s in (-1, 1)])
    two.set(spots(g, [(*q((a, b, c))[0], r) for a, b, c, r in marks], dark))
    two.pieces(ball(h + (0, -0.215, -0.125), (0.132, 0.175, 0.052), "#b3363f", None, *((6, 4) if _far[0] else (12, 6)), [(lambda p: p[:, 2] + 0.02 - 0.4 * np.abs(p[:, 0]), "#ff8d8d")]))
    eyes(g, 0.152, h[1] - 0.10, h[2] + 0.075, 0.082, two, "#4a7be0")
    for s in (-1, 1):
        two.pieces(ball(h + (s * 0.055, -0.405, -0.01), (0.018, 0.014, 0.022), dark, None, 5, 4))
    return one, two


NECK = (0, -0.42, 1.08)


def smooth_(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def stego(body="#e8a53c", belly="#ffe2a0", plate="#e8602f"):
    """A small round one with plates on its back, 1.2 units tall."""
    legs = [cone((s * 0.24, y, 0.5), (s * 0.26, y, 0.09), 0.17, 0.13) for s in (-1, 1) for y in (-0.30, 0.36)]
    tail = way([(0, 0.5, 0.60), (0, 0.95, 0.42), (0.1, 1.35, 0.42), (0.18, 1.6, 0.55)], [0.26, 0.16, 0.09, 0.05])
    head = melt(0.10, ell((0, -0.88, 0.72), (0.20, 0.23, 0.19)), ell((0, -1.05, 0.66), (0.15, 0.16, 0.11)))
    f = melt(0.14, ell((0, 0.05, 0.62), (0.40, 0.62, 0.40)), *legs, tail, cone((0, -0.45, 0.62), (0, -0.85, 0.72), 0.24, 0.15), head)
    f = cut(0.03, f, lambda p: -p[:, 2])
    under = lambda p: p[:, 2] - 0.42 - 0.18 * smooth_(p[:, 1], -0.4, -0.9) + 1.2 * np.maximum(np.abs(p[:, 0]) - 0.17, 0) + 0.5 * np.maximum(p[:, 1] - 0.5, 0)  # noqa: E731
    back = [(0.33, 0.0, 0.86, 0.09), (-0.34, 0.12, 0.84, 0.10), (0.30, 0.34, 0.84, 0.09), (-0.30, -0.18, 0.88, 0.08), (0.37, 0.18, 0.66, 0.07), (-0.38, 0.34, 0.66, 0.07)]
    one = Heap().pieces(body_(f, (-0.6, -1.3, -0.05), (0.6, 1.75, 1.15), 0.05, 560, body, [(under, belly)]), field=f,
                        soft=[((s * 0.18, -0.98, 0.66), (0.06, 0.07, 0.05), "#ff8d7a") for s in (-1, 1)]).set(spots(f, back, "#c97b22"))
    for k, (y, z, r) in enumerate(((-0.52, 0.84, 0.13), (-0.25, 1.02, 0.20), (0.06, 1.09, 0.25), (0.38, 1.02, 0.21), (0.66, 0.80, 0.15), (0.92, 0.60, 0.11))):
        v = [(sx * 0.05, y + dy * r, z + dz * r) for sx in (-1, 1) for dy, dz in ((-0.62, -0.5), (-0.72, 0.35), (0, 1.25), (0.72, 0.35), (0.62, -0.5))]
        v += [(sx * 0.075, y, z + 0.15 * r) for sx in (-1, 1)]
        fs = []
        for i in range(5):
            j = (i + 1) % 5
            fs += [(10, i, j), (11, 5 + j, 5 + i), (i, 5 + i, 5 + j, j)]
        one.faces(v, fs, [plate] * 10 + ["#ff8a4a"] * 2, shade=0.5)
    eyes(f, 0.155, -0.98, 0.80, 0.085, one, "#7a4a20")
    smile(f, [(0.0, -1.22, 0.62), (0.08, -1.18, 0.61), (0.15, -1.06, 0.62), (0.18, -0.96, 0.66)], one)
    return one


def trike(body="#6fa8e8", belly="#e2f0ff", frill="#f08bb4"):
    """A little one with three horns and a frill like a flower, 1.2 units tall."""
    legs = [cone((s * 0.24, y, 0.5), (s * 0.27, y, 0.09), 0.18, 0.14) for s in (-1, 1) for y in (-0.26, 0.42)]
    tail = way([(0, 0.6, 0.58), (0, 1.0, 0.36), (-0.12, 1.35, 0.26)], [0.26, 0.14, 0.05])
    head = melt(0.10, ell((0, -0.80, 0.70), (0.26, 0.28, 0.25)), ell((0, -1.05, 0.58), (0.17, 0.18, 0.15)))
    f = melt(0.14, ell((0, 0.10, 0.62), (0.41, 0.62, 0.41)), *legs, tail, head)
    f = cut(0.03, f, lambda p: -p[:, 2])
    under = lambda p: p[:, 2] - 0.42 - 0.08 * smooth_(p[:, 1], -0.4, -0.9) + 1.2 * np.maximum(np.abs(p[:, 0]) - 0.17, 0) + 0.5 * np.maximum(p[:, 1] - 0.5, 0)  # noqa: E731
    back = [(0.30, 0.0, 0.90, 0.09), (-0.30, 0.16, 0.90, 0.10), (0.24, 0.36, 0.92, 0.09), (0.0, 0.1, 1.04, 0.08), (-0.2, 0.46, 0.92, 0.07), (0.38, 0.24, 0.68, 0.07), (-0.39, 0.30, 0.68, 0.07)]
    one = Heap().pieces(body_(f, (-0.6, -1.3, -0.05), (0.6, 1.45, 1.15), 0.05, 540, body, [(under, belly)]), field=f,
                        soft=[((s * 0.22, -0.96, 0.62), (0.06, 0.08, 0.05), "#ff9fb0") for s in (-1, 1)]).set(spots(f, back, "#4a7cc8"))
    v, c, fs = [], [], []
    for s, y in ((1, -0.70), (-1, -0.60)):
        k = len(v)
        v.append((0, y + 0.02 * s, 0.86))
        c.append(lin(body))
        n = 6 if _far[0] else 14
        for i in range(n + 1):
            a = -0.55 + (math.pi + 1.10) * i / n
            r = 0.47 * (1 + 0.10 * (1 if i % 2 else -0.4))
            v += [(0.40 * math.cos(a), y, 0.86 + 0.40 * math.sin(a)), (r * math.cos(a), y + 0.02 + 0.05, 0.86 + r * math.sin(a))]
            c += [lin(body), lin(frill)]
        for i in range(n):
            a, b, p, q = k + 1 + i * 2, k + 2 + i * 2, k + 3 + i * 2, k + 4 + i * 2
            fs += [(k, a, p), (a, b, q, p)] if s > 0 else [(k, p, a), (a, p, q, b)]
    one.faces(v, fs, A(c), shade=0.4)
    for at, tip, r in (((0.13, -0.90, 0.88), (0.19, -1.18, 1.18), 0.06), ((-0.13, -0.90, 0.88), (-0.19, -1.18, 1.18), 0.06), ((0, -1.16, 0.68), (0, -1.31, 0.86), 0.055)):
        one.pieces(rope([at, tip], [r, r * 0.6, 0.012], "#fff3d6", 4, 6, (1, 0, 0)))
    eyes(f, 0.215, -0.94, 0.76, 0.088, one, "#5a3fb0")
    smile(f, [(0.0, -1.22, 0.50), (0.09, -1.18, 0.49), (0.17, -1.05, 0.50), (0.21, -0.94, 0.56)], one)
    return one


def flyer(body="#c98be0", belly="#f6dcff", wing="#f7a25c"):
    """(body with head, right wing, left wing): a flying reptile, 3 units across, flying towards -Y; the wings round their shoulders at (+-0.12, 0, 0)."""
    f = melt(0.08, ell((0, 0.05, 0), (0.17, 0.36, 0.15)), cone((0, -0.2, 0.03), (0, -0.48, 0.16), 0.11, 0.08), ell((0, -0.55, 0.20), (0.13, 0.17, 0.125)), cone((0, 0.3, 0), (0, 0.55, 0.0), 0.08, 0.03),
             cone((0, -0.46, 0.27), (0, -0.18, 0.44), 0.06, 0.02))
    one = Heap().pieces(body_(f, (-0.3, -0.8, -0.25), (0.3, 0.7, 0.5), 0.032, 300, body, [(lambda p: p[:, 2] + 0.02 - 0.3 * np.maximum(-p[:, 1] - 0.3, 0), belly)]), field=f)
    one.pieces(rope([(0, -0.62, 0.19), (0, -0.82, 0.15), (0, -1.02, 0.13)], [0.085, 0.055, 0.012], "#ffb23e", 5, 7))
    eyes(f, 0.10, -0.60, 0.26, 0.062, one, "#3a2a60")
    wings = []
    for s in (1, -1):
        edge = [(0, -0.12, 0.02), (0.45, -0.30, 0.10), (0.85, -0.22, 0.08), (1.40, 0.10, 0.0)]
        rear = [(0, 0.28, 0.0), (0.40, 0.16, 0.05), (0.80, 0.18, 0.04), (1.40, 0.10, 0.0)]
        v = [(s * a, b, c) for a, b, c in edge + rear]
        w = Heap().faces(v, [(i, i + 1, 5 + i, 4 + i) if s < 0 else (i, 4 + i, 5 + i, i + 1) for i in range(3)], [body, body, body, wing, wing, "#ffcf8a", "#ffcf8a", wing], "paint_both")
        w.pieces(rope(A(edge) * (s, 1, 1), [0.055, 0.045, 0.03, 0.01], body, 6, 5, (0, 0, 1)))
        wings.append(w)
    return one, wings[0], wings[1]


def egg(shell, colors, seed=1, cracked=False):
    """1 unit tall, with round spots."""
    rnd = random.Random(seed)

    def f(p):
        z = (p[:, 2] - 0.5) * 2
        return (np.linalg.norm(np.stack([p[:, 0] / (0.80 * (1 - 0.20 * z)), p[:, 1] / (0.80 * (1 - 0.20 * z)), z * 0.5], 1), axis=1) - 0.5) * 0.8
    b = ball((0, 0, 0), (1, 1, 1), shell, None, *((7, 5) if _far[0] else (12, 8)))
    b.v = np.hstack([b.v[:, :2] * 0.40 * (1 - 0.20 * b.v[:, 2:]), 0.5 + 0.5 * b.v[:, 2:]])
    b.n = slope(f, b.v)
    h = Heap().pieces(paint_soft(b, None))
    for k in range(13):
        z = 0.12 + 0.82 * k / 12
        if not cracked or z < 0.44:
            h.set(spots(f, [(0.42 * math.cos(k * 2.4), 0.42 * math.sin(k * 2.4), z, rnd.uniform(0.055, 0.10))], colors[k % len(colors)], 0.012, 9))
    if cracked:
        for kind, parts in h.parts.items():
            for i, (v, t, nn, c) in enumerate(parts):
                m = v[t].mean(1)
                keep = m[:, 2] < 0.55 + 0.07 * np.sign(np.sin(np.arctan2(m[:, 1], m[:, 0]) * 7))
                parts[i] = (v, t[keep], nn[keep], c[keep])
        h.parts["paint_both"] = h.parts.pop("paint")
    return h


def baby():
    """A little head looking out of a broken egg, 1.25 units tall."""
    h = egg("#fff2d8", ["#f58fb0", "#8fd0f0"], 5, True)
    f = melt(0.10, ell((0, 0, 0.45), (0.27, 0.27, 0.30)), ell((0, -0.03, 0.88), (0.24, 0.24, 0.21)), ell((0, -0.20, 0.82), (0.17, 0.16, 0.12)))
    h.pieces(body_(f, (-0.4, -0.5, 0.1), (0.4, 0.4, 1.2), 0.045, 260, "#8fd65c", [(lambda p: np.maximum(p[:, 1] + 0.10, p[:, 2] - 0.74) + 0.8 * np.abs(p[:, 0]) - 0.1, "#f2f0a8")]), field=f,
             soft=[((s * 0.2, -0.22, 0.80), (0.06, 0.07, 0.05), "#ff9d8a") for s in (-1, 1)])
    eyes(f, 0.165, -0.17, 0.95, 0.085, h, "#4a7be0")
    smile(f, [(0.0, -0.36, 0.77), (0.08, -0.33, 0.76), (0.15, -0.26, 0.77), (0.19, -0.16, 0.81)], h, 0.018)
    return h


# --- plants and stones ---

LEAF, LEAF_LIGHT = "#2f9a43", "#8fdc50"


def palm(seed=1, tall=9.0, fronds=9, teeth=5, small=False):
    rnd = random.Random(seed)
    h = Heap()
    lean = rnd.uniform(0.10, 0.22) * tall
    pts = [(0, 0, -0.6), (lean * 0.15, 0, tall * 0.33), (lean * 0.5, 0, tall * 0.68), (lean, 0, tall)]
    n = 4 if small else 6
    trunk = rope(pts, [0.50, 0.40, 0.33, 0.30], "#b98a55", n, 4 if small else 6, (0, 1, 0))
    row = 2 * (n - 1)
    around = 4 if small else 6
    for j in range(around):
        for i in range(n - 1):
            if i % 2:
                k = j * (row + 2) + i * 2
                trunk.c[k:k + 2] = lin("#96683c")
    h.pieces(trunk)
    top = A((lean, 0, tall))
    if not small:
        for k in range(3 if not _far[0] else 0):
            a = k * 2.1 + 0.4
            h.pieces(ball(top + (0.42 * math.cos(a), 0.42 * math.sin(a), -0.35), (0.30, 0.30, 0.32), "#8a5a34", None, 5, 3))
    for k in range(fronds):
        a = TAU * k / fronds + rnd.uniform(-0.15, 0.15)
        up = 0.75 if k % 2 else 0.35
        leaf = frond(tall * rnd.uniform(0.46, 0.54), up, 0.95 if k % 2 else 0.85, tall * 0.12, teeth, "#2a8a3c", "#86d44a" if k % 2 else "#6cc646")
        h.set(leaf, (top[0], top[2] - 0.05, -top[1]), a)
    return h


def fern(seed=1, tall=1.6, fronds=6, teeth=4, low="#23803c", high="#7fd348"):
    rnd = random.Random(seed)
    h = Heap()
    for k in range(fronds):
        a = TAU * k / fronds + rnd.uniform(-0.2, 0.2)
        h.set(frond(tall * rnd.uniform(1.0, 1.3), rnd.uniform(0.95, 1.25), 0.45, tall * 0.19, teeth, low, high, 0.7, 0.2, 0.0), (0, 0.02, 0), a)
    return h


def broad(seed=1, tall=1.8, leaves=6):
    """Big simple leaves."""
    rnd = random.Random(seed)
    h = Heap()
    for k in range(leaves):
        a = TAU * k / leaves + rnd.uniform(-0.2, 0.2)
        leaf = frond(tall * rnd.uniform(0.9, 1.2), 1.15, 0.42, tall * 0.27, 3, "#1f8a4c", "#5fd070", 0.15, 0.3, 0.1)
        h.set(leaf, (0, 0.02, 0), a)
    return h


def bush(seed=1, color="#5cb83f", dark="#1f6f38"):
    rnd = random.Random(seed)
    h = Heap()
    for k, (x, y, r) in enumerate(((0, 0, 1.0), (0.95, 0.25, 0.72), (-0.85, -0.2, 0.78))):
        h.set(lump((r, r * 0.9, r * rnd.uniform(0.95, 1.15)), color, dark, seed * 7 + k, 7, 3, 0.10), (x, 0, y))
    return h


def mushroom(seed=1, cap="#f0503c"):
    h = lathe([(0.13, -0.1), (0.10, 0.25), (0.12, 0.5)], ["#e8d6b8", "#fff4e0", "#fff4e0"], 7)
    marks = [(ell((0.62 * math.cos(a), 0.62 * math.sin(a), 0.62), (0.24, 0.24, 0.24)), "#fff8ee") for a in (0.3, 1.8, 3.3, 4.6)] + [(ell((0, 0, 1), (0.28, 0.28, 0.28)), "#fff8ee")]
    b = ball((0, 0, 0), (1, 1, 1), cap, None, 8, 5, marks)
    low = b.v[:, 2] < 0
    b.v = b.v * (0.46, 0.46, 0.40) + (0, 0, 0.48)
    b.v[low, 2] = 0.48 - 0.05 * (1 - np.hypot(b.v[low, 0], b.v[low, 1]) / 0.46)
    return h.pieces(paint_soft(b, None))


def rock(seed=1, size=(1.2, 1.0, 0.9), moss=True, around=8, rings=4):
    h = lump(size, "#b7ada2", "#7d746f", seed, around, rings, 0.14)
    if moss:
        h.paint(lambda v, n, c: np.where((n[:, 2:] > 0.72), lin("#84c850"), c))
    return h


def flower(seed=1, petals="#ff8fc0", tall=0.55):
    """A few big blossoms between blades of grass."""
    rnd = random.Random(seed)
    h = tuft(5, tall * 0.9, "#3f9a3c", "#8ed64c", seed, 0.07)
    for k in range(3):
        a = k * 2.2 + rnd.uniform(-0.3, 0.3)
        x, y, z, r = 0.34 * math.cos(a), 0.34 * math.sin(a), tall * rnd.uniform(0.7, 1.15), rnd.uniform(0.15, 0.21)
        side, back = A((-math.sin(a), math.cos(a), 0)), A((-0.6 * math.cos(a), -0.6 * math.sin(a), 0.8))  # it looks outwards
        r *= 1.25
        v = [A((x, y, z)) + 0.3 * r * A((math.cos(a), math.sin(a), 0.6))] + [A((x, y, z)) + r * (math.cos(TAU * i / 5) * side + math.sin(TAU * i / 5) * back) for i in range(5)]
        h.faces(v, [(0, 1 + i, 1 + (i + 1) % 5) for i in range(5)], ["#fff0a0"] + [petals] * 5, "paint_both", normals=[(0, 0, 1)] * 6)
    return h


# --- the bones ---

def bone(a, b, r, knob=1.5, count=5, around=7):
    if _far[0]:
        return Heap().pieces(rope([a, (A(a) + A(b)) / 2, b], [r * 1.5, r * 0.8, r * 1.5], BONE, 3, 4, (0.3, 0.2, 1)))
    h = Heap().pieces(rope([a, (A(a) + A(b)) / 2, b], [r * 1.15, r * 0.8, r * 1.15], BONE, count, around, (0.3, 0.2, 1)))
    d = A(b, float) - A(a)
    side = np.cross(d, (0, 1.0, 0.1))
    side = side / np.linalg.norm(side) * r * 0.6
    for p in (a, b):
        for s in (-1, 1):
            h.pieces(ball(A(p) + side * s, (r * knob * 0.8,) * 3, BONE, None, 6, 4))
    return h


def vertebra(r, spine, around=8):
    """A joint of the back round (0, 0, 0) with a thorn upwards."""
    if _far[0]:
        return Heap().pieces(ball((0, 0, spine * 0.25), (r * 1.05, r * 0.85, r * 0.95 + spine * 0.4), BONE, None, 4, 3))
    h = Heap().pieces(ball((0, 0, 0), (r * 1.05, r * 0.80, r * 0.95), BONE, None, around, 4))
    if spine:
        h.pieces(rope([(0, 0, r * 0.4), (0, r * 0.25, r * 0.6 + spine * 0.6), (0, r * 0.5, r * 0.6 + spine)], [r * 0.42, r * 0.34, r * 0.22], BONE, 3, 4))
    return h


def skull():
    """The big friendly head of the skeleton, 2.3 units long, jaw a bit open, front -Y; the neck begins at (0, 0.55, 0.55)."""
    f = melt(0.12, ell((0, 0.12, 0.72), (0.42, 0.46, 0.44)), ell((0, -0.45, 0.62), (0.32, 0.60, 0.32)), ell((0, -0.88, 0.58), (0.28, 0.28, 0.27)), *[ell((s * 0.30, 0.02, 0.86), (0.15, 0.24, 0.14)) for s in (-1, 1)])
    dark = []
    for s in (-1, 1):
        for at, r in (((s * 0.46, -0.04, 0.68), (0.24, 0.20, 0.20)), ((s * 0.36, -0.52, 0.66), (0.17, 0.20, 0.13)), ((s * 0.16, -1.12, 0.66), (0.07, 0.09, 0.06)), ((s * 0.44, 0.34, 0.60), (0.14, 0.10, 0.14))):
            hole = ell(at, r)
            f = cut(0.05, f, lambda p, hole=hole: -hole(p))
            dark.append((ell(at, A(r) + 0.004), "#8a6c52"))
    h = Heap().pieces(body_(f, (-0.6, -1.3, 0.2), (0.6, 0.75, 1.15), 0.04, 1000, BONE, dark), field=f)
    jaw = melt(0.08, *[cone((s * 0.30, 0.22, 0.34), (s * 0.18, -0.92, 0.02), 0.10, 0.09) for s in (-1, 1)], ell((0, -0.94, 0.02), (0.22, 0.16, 0.10)), *[ell((s * 0.31, 0.22, 0.40), (0.09, 0.14, 0.16)) for s in (-1, 1)])
    h.pieces(body_(jaw, (-0.5, -1.2, -0.2), (0.5, 0.5, 0.65), 0.04, 300, BONE), field=jaw)
    for s in (-1, 1):
        for k in range(6 if not _far[0] else 0):
            y = -1.05 + k * 0.19
            x = 0.235 * min(1, 0.75 + k * 0.12) * s
            h.pieces(rope([(x, y, 0.42), (x, y, 0.42 - 0.17 + 0.012 * k)], [0.052, 0.01], "#fffaf0", 2, 4, (1, 0, 0)))
            if k < 5:
                h.pieces(rope([(x * 0.86, y + 0.09, 0.08 + 0.05 * k), (x * 0.86, y + 0.09, 0.21 + 0.05 * k)], [0.042, 0.01], "#fffaf0", 2, 4, (1, 0, 0)))
    for x in (-0.09, 0.09):
        h.pieces(rope([(x, -1.12, 0.42), (x, -1.13, 0.25)], [0.052, 0.01], "#fffaf0", 2, 4, (1, 0, 0)))
    return h
