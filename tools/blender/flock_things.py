"""Things on the road of the penguin crowd (docs/references/flock_gates.jpg, flock_obstacles.jpg, flock_run.jpg): assets/models/flock/<name>.glb.
Metres, y up, the front looks to +z (towards the player), standing on y = 0; made of soft shapes with painted points. Nodes that move have names of their own
(scripts/world/flock/flock_view.gd). Usage: tools/blender/build.sh "flock_things.py [name ...]" """
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import factory_parts  # noqa: E402
from factory_parts import (GOLD, GOLD_DARK, GOLD_LIGHT, NONE, SKIN, SNOW, SNOW_DARK, STEEL, STEEL_DARK, STEEL_LIGHT, WOOD, WOOD_DARK, WOOD_LIGHT, A, TAU, Heap, aim, ball, beam,  # noqa: E402
                           lin, lump, mix, pin, place, put, rbox, rope, rot, round_end, slab, spun)
from football_keepers import ball as egg_ball  # noqa: E402
from football_keepers import cone, cut, ell, melt, onto, skin, slope, sticker, turn  # noqa: E402
from kart_soft import rope as soft_rope  # noqa: E402
from sea_crew import eyes, lines  # noqa: E402
from sea_creatures import fin, grin  # noqa: E402

RED, RED_DARK, WHITE = "#e23b40", "#b3262f", "#fbfaf6"
YELLOW, TEAL = "#ffc93f", "#46b6c4"
ICE, ICE_DARK, ICE_LIGHT = "#a9e0f6", "#6fbfe6", "#e2f7fe"


def save(name, nodes, power=0.75):
    factory_parts.save(name, nodes, power, "flock")


def soft(h, *pieces, field=None, blush=()):
    """Pieces of the soft kit (Blender axes) in the one material of everything here."""
    return h.pieces(*pieces, kind=SKIN, field=field, soft=blush)


def one(heap):
    """Everything in one material."""
    out = Heap()
    out.parts[SKIN] = sum(heap.parts.values(), [])
    return out


def cap(h, at, r, tall=0.5, seed=1):
    """A little snow cap on something round."""
    return spun([(r * 0.98, -0.10 * r, SNOW_DARK), (r * 1.12, 0.05 * r, SNOW), (r * 0.98, tall * 0.55 * r, SNOW), (r * 0.55, tall * 0.92 * r, SNOW), (0, tall * r, SNOW)], 12, at, h=h,
                hard=75, wobble=lambda a, y: 1 + (0.09 * math.sin(a * 3 + seed) if y < 0.2 * r else 0))


def patch(h, rx, rz, seed=1, tall=0.07, around=22, at=(0, 0, 0)):
    """A flat heap of snow under a thing."""
    def wob(a, y):
        return 1 + 0.07 * math.sin(a * 3 + seed) + 0.05 * math.sin(a * 5 + seed * 2.3)
    base = spun([(1.0, 0.0, "#c4dcf2"), (0.96, tall * 0.7, "#e6f1fb"), (0.84, tall, SNOW), (0, tall * 1.1, SNOW)], around, hard=80, wobble=wob)
    return place(h, base, at, NONE, (rx, 1, rz))


def striped(h, a, b, r, colors=(RED, WHITE), turns=2.2, around=14, *_):
    """A pole painted like a candy cane: two ribbons wind round it, their edges run along the triangles."""
    a, b = A(a, float), A(b, float)
    m = aim(a, b, (0.02, 0.01, 1))
    long = np.linalg.norm(b - a)
    step = long / turns
    for k in range(-1, int(math.ceil(turns)) + 1):
        for c, a0, a1 in ((colors[0], 0.0, 0.5), (colors[1], 0.5, 1.0)):
            v, n, f = [], [], []
            for i in range(around + 1):
                t = TAU * i / around
                for q in (a0, a1):
                    y = (k + q + i / around) * step
                    v.append((r * math.sin(t), min(max(y, 0), long), r * math.cos(t)))
                    n.append((math.sin(t), 0, math.cos(t)))
            for i in range(around):
                q = (2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1)
                if max(v[j][1] for j in q) - min(v[j][1] for j in q) > 1e-5:
                    f.append(q)
            if f:
                put(h, A(v) @ m.T + a, f, [c] * len(v), normals=A(n) @ m.T, shade=0.30)
    return h


# --- gates ---

def post(top="ball"):
    h = Heap()
    gold = top == "star"
    foot, foot_light = (GOLD_DARK, GOLD) if gold else (RED_DARK, RED)
    spun([(0.36, 0.0, foot), (0.37, 0.08, foot_light), (0.33, 0.15, foot_light), (0.25, 0.17, foot)], 16, h=h)
    patch(h, 0.34, 0.24, 2, 0.09, 12, (0.1, 0.13, 0.12))
    striped(h, (0, 0.15, 0), (0, 2.55, 0), 0.225, turns=5, around=16)
    if gold:
        spun([(0.24, 2.5, GOLD_DARK), (0.36, 2.53, GOLD_DARK), (0.38, 2.60, GOLD), (0.36, 2.68, GOLD_LIGHT), (0.13, 2.72, GOLD_LIGHT), (0.09, 2.80, GOLD), (0.12, 2.92, GOLD)], 16, h=h)
        pts = []
        for i in range(10):
            a = TAU * i / 10
            q = 0.42 if i % 2 == 0 else 0.20
            pts.append((q * math.sin(a), 3.18 + q * math.cos(a)))
        slab(pts, 0.20, (0, 0, 0), GOLD_LIGHT, 0.06, side=GOLD, h=h)
    else:
        spun([(0.24, 2.5, RED_DARK), (0.29, 2.54, RED), (0.24, 2.60, RED_DARK)], 14, h=h)
        ball((0, 2.80, 0), 0.31, RED, RED_DARK, 14, 9, h=h, light="#ff8a86")
        cap(h, (0, 2.95, 0), 0.27, 0.72)
    save("post_star" if gold else "post", {"Body": h})


def bunting(h, a, b, down, count, colors=(RED, YELLOW, "#6ec05a", TEAL), size=0.34):
    a, b = A(a, float), A(b, float)
    at = [a + (b - a) * t - A((0, down * 4 * t * (1 - t), 0)) for t in np.linspace(0, 1, count + 1)]
    rope(at, 0.022, "#8a5a3a", 4, h)
    for k in range(count):
        p, q = at[k] + (at[k + 1] - at[k]) * 0.12, at[k] + (at[k + 1] - at[k]) * 0.88
        m = (p + q) / 2 - A((0, size, 0))
        side = np.cross(q - p, (0, 1, 0))
        side /= np.linalg.norm(side)
        c = lin(colors[k % len(colors)])
        for s in (1, -1):
            put(h, [p + side * 0.006 * s, q + side * 0.006 * s, m + side * 0.006 * s], [(0, 1, 2)], [c, c, c * 0.9], normals=[side * s] * 3, shade=0)
    return h


def balloon(h, at, r, color, string):
    light = mix(color, "#ffffff", 0.45)
    one_ = spun([(0, -1.18 * r, color), (0.12 * r, -1.14 * r, color), (0.06 * r, -1.02 * r, color), (0.45 * r, -0.72 * r, mix(color, "#40203a", 0.15)), (0.88 * r, -0.15 * r, color), (r, 0.25 * r, color), (0.82 * r, 0.72 * r, color),
                 (0.42 * r, 0.98 * r, light), (0, 1.05 * r, light)], 12, hard=80)
    place(h, one_, at)
    ball((at[0] - 0.36 * r, at[1] + 0.48 * r, at[2] + 0.68 * r), 0.15 * r, "#ffffff", around=6, rings=4, h=h, size=(1, 1.4, 0.5))
    rope([(at[0], at[1] - 1.1 * r, at[2]), ((at[0] + string[0]) / 2 + 0.05, (at[1] - r + string[1]) / 2, (at[2] + string[2]) / 2), string], 0.012, "#6b6f80", 3, h)


def arch():
    """The finish: across the whole road (11 m)."""
    h = Heap()
    for s in (-1, 1):
        x = s * 6.0
        spun([(0.95, 0.0, "#2f8f9f"), (0.98, 0.7, TEAL), (0.90, 0.85, TEAL)], 14, (x, 0, 0), h=h)
        cap(h, (x, 0.88, 0), 0.86, 0.35, s)
        striped(h, (x, 0.9, 0), (x, 4.6, 0), 0.62, (RED, YELLOW), 3.5, 16, 14)
        spun([(0.72, 4.5, "#2f8f9f"), (0.86, 4.55, TEAL), (0.86, 5.35, TEAL), (0.75, 5.45, "#2f8f9f")], 14, (x, 0, 0), h=h)
        cap(h, (x, 5.45, 0), 0.80, 0.45, s + 2)
        striped(h, (x, 5.6, 0), (x, 6.3, 0), 0.42, (RED, YELLOW), 1.5, 12, 4)
        cap(h, (x, 6.3, 0), 0.44, 0.9)
        for k, (dx, dy, c) in enumerate(((0.95, 3.7, RED), (1.75, 3.6, "#4a9be8"), (1.35, 4.5, YELLOW))):
            balloon(h, (x + s * dx, dy, 0.5), 0.46, c, (x + s * 1.15, 1.6, 0.5))
    n = 18
    for k in range(n):  # the red beam: a shallow arch with thick snow
        pts = [(-5.5 + 11.0 * q / n, 4.55 + 1.75 * math.sin(math.pi * q / n) ** 0.8) for q in (k, k + 1)]
        (x0, y0), (x1, y1) = pts
        col = RED
        v = [(x, y + dy, z) for x, y in ((x0, y0), (x1, y1)) for dy, z in ((-0.42, 0.42), (0.42, 0.42), (0.42, -0.42), (-0.42, -0.42))]
        put(h, v, [(0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], [col] * 8, normals=[(0, dy, z) for _ in range(2) for dy, z in ((-0.4, 1), (0.4, 1), (0.4, -1), (-0.4, -1))], shade=0.35)
    snow = [(-5.4 + 10.8 * q / 24, 4.98 + 1.75 * math.sin(math.pi * q / 24) ** 0.8 + 0.06, 0) for q in range(25)]
    rope(snow, 0.45, SNOW, 9, h, sizes=[0.34 + 0.10 * math.sin(i * 1.9) ** 2 for i in range(25)])
    for i in range(1, 12):  # drips
        q = i / 12
        x, y = -5.4 + 10.8 * q, 5.02 + 1.75 * math.sin(math.pi * q) ** 0.8
        ball((x, y - 0.05 - 0.12 * (i % 3), 0.36), 0.17, SNOW, SNOW_DARK, 7, 5, (1, 1.5 + 0.4 * (i % 3), 0.6), h)
    for s in (-1, 1):  # crossed flags
        a, b = A((s * 0.75, 6.3, 0)), A((-s * 0.85, 8.4, 0.05 * s))
        pin(a, b, 0.055, WOOD, 6, GOLD, h)
        c0, c1 = (RED, YELLOW) if s < 0 else (YELLOW, RED)
        way = -s
        for k in range(4):
            v = []
            for q in (k, k + 1):
                x = b[0] + way * q * 0.36
                wave = 0.10 * math.sin(q * 1.5)
                v += [(x, b[1] - 0.05 + wave, 0.05 * s), (x, b[1] - 0.95 + wave, 0.05 * s)]
            put(h, v, [(0, 1, 3, 2)], [c0 if k < 2 else c1] * 4, normals=[(0, 0, 1)] * 4, shade=0)
            put(h, [(p[0], p[1], p[2] - 0.01) for p in v], [(0, 1, 3, 2)], [c0 if k < 2 else c1] * 4, normals=[(0, 0, -1)] * 4, shade=0)
    bunting(h, (-5.2, 4.3, 0.35), (0, 5.6, 0.35), 0.75, 7, size=0.55)
    bunting(h, (0, 5.6, 0.35), (5.2, 4.3, 0.35), 0.75, 7, size=0.55)
    save("arch", {"Body": h})


def rainbow():
    """The way into another land: a rainbow between two clouds."""
    h = Heap()
    bands = ("#ff6b6b", "#ffa94d", "#ffe066", "#7ddc7a", "#5cc8f5", "#a78bfa")
    n = 22
    for k, c in enumerate(bands):
        r0, r1 = 7.6 - 0.42 * k, 7.6 - 0.42 * (k + 1)
        for z, nz in ((0.35, 1), (-0.35, -1)):
            v = [(r * math.cos(math.pi * i / n), r * math.sin(math.pi * i / n), z) for i in range(n + 1) for r in (r0, r1)]
            put(h, v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], [c] * len(v), normals=[(0, 0, nz)] * len(v), shade=0)
    for r, s, c in ((7.6, 1, bands[0]), (7.6 - 0.42 * 6, -1, bands[-1])):
        v = [(r * math.cos(math.pi * i / n), r * math.sin(math.pi * i / n), z) for i in range(n + 1) for z in (0.35, -0.35)]
        put(h, v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], [c] * len(v), normals=[(s * math.cos(math.pi * i / n), s * math.sin(math.pi * i / n), 0) for i in range(n + 1) for _ in range(2)], shade=0)
    for s in (-1, 1):
        for x, y, z, r in ((6.4, 0.6, 0.5, 1.15), (7.7, 0.5, 0.3, 1.0), (7.0, 1.5, 0.0, 1.05), (5.9, 0.3, -0.7, 0.8), (8.2, 0.3, -0.6, 0.8), (6.9, 0.3, 1.3, 0.8)):
            ball((s * x, y, z), r, "#ffffff", "#cfe0f7", 12, 8, h=h)
    save("rainbow", {"Body": h})


# --- to pick up ---

def fish_mark(h, at, size, color, dark, r=NONE, thick=0.05):
    """The fish of the coins, lying in the plane x-y of r."""
    body = [(0.30 * math.cos(a), 0.19 * math.sin(a)) for a in np.linspace(0.35, TAU - 0.35, 13)]
    body = [(-x, y) for x, y in body]
    tail = [(0.26, 0.07), (0.46, 0.20), (0.41, 0.0), (0.46, -0.20), (0.26, -0.07)]
    pts = body + tail[::-1] if False else body[::1]
    pts = [(-0.30 * math.cos(a), 0.19 * math.sin(a)) for a in np.linspace(-2.75, 2.75, 14)]
    pts += [(0.45, 0.19), (0.39, 0.0), (0.45, -0.19)]
    one_ = Heap()
    slab([(x * size, y * size) for x, y in pts], thick, (0, 0, 0), color, thick * 0.35, side=dark, h=one_, back=False)
    ball((-0.17 * size, 0.05 * size, thick * 0.5), 0.028 * size, dark, around=5, rings=3, h=one_)
    return place(h, one_, at, r)


def coin(h, at, r=NONE, size=0.36, thick=0.13, marks=2, around=18):
    """A coin whose face looks along +z of r."""
    c = Heap()
    t = thick / 2
    face = rot(0, math.pi / 2)
    prof = [(size * 0.80, t * 0.55, GOLD), (size * 0.84, t, GOLD_LIGHT), (size * 0.96, t, GOLD_LIGHT), (size, t * 0.7, GOLD), (size, -t * 0.7, GOLD_DARK), (size * 0.96, -t, GOLD), (size * 0.84, -t, GOLD), (size * 0.80, -t * 0.55, GOLD), (0, -t * 0.55, GOLD)]
    spun([(0, t * 0.55, GOLD)] + prof, around, turn=face, h=c)
    for v in c.parts.values():
        for i, (p, q, n, col) in enumerate(v):  # turned inside out: the profile runs from above
            v[i] = (p, q, -n, col)
    if marks:
        fish_mark(c, (0, 0, t * 0.55), size * 1.55, GOLD_LIGHT, GOLD_DARK, thick=0.05)
    if marks > 1:
        fish_mark(c, (0, 0, -t * 0.55), size * 1.55, GOLD_LIGHT, GOLD_DARK, rot(math.pi), 0.05)
    return place(h, c, at, r)


def coin_one():
    save("coin", {"Body": coin(Heap(), (0, 0, 0))})


def coins():
    h = Heap()
    patch(h, 1.25, 0.95, 3, 0.12)
    flat = rot(0, -math.pi / 2)
    for k, (x, z, count) in enumerate(((0, -0.1, 7), (-0.55, -0.25, 4), (0.56, -0.2, 4), (-0.32, 0.38, 3), (0.34, 0.42, 3))):
        for i in range(count):
            coin(h, (x + 0.02 * math.sin(i * 2 + k), 0.16 + 0.125 * i, z + 0.02 * math.cos(i * 3)), rot(i * 1.3 + k) @ flat, 0.33, 0.12, int(i == count - 1), 12)
    for x, z, a in ((-0.92, 0.25, -0.5), (0.95, 0.2, 0.5), (0.0, 0.80, 0.0)):
        coin(h, (x, 0.42, z), rot(a, -0.35), 0.33, 0.12, 1, 14)
    save("coins", {"Body": h}, 0.6)


def nest():
    h = Heap()
    patch(h, 1.35, 1.1, 5, 0.16)
    for k in range(26):
        a = TAU * k / 26 + 0.3 * math.sin(k * 7)
        r = 0.80 + 0.10 * math.sin(k * 3.1)
        y = 0.16 + 0.10 * (k % 3)
        d = 0.42
        beam((r * math.sin(a - d), y, r * 0.85 * math.cos(a - d)), (r * 1.03 * math.sin(a + d), y + 0.07 * math.sin(k * 2.0), r * 0.88 * math.cos(a + d)), 0.085, 0.085, (WOOD_DARK, WOOD, "#9a6236")[k % 3], 0.02, (0, 1, 0), h)
    rope([(0.76 * math.sin(a), 0.48 + 0.04 * math.sin(a * 5), 0.66 * math.cos(a)) for a in np.linspace(0, TAU, 21)[:-1]], 0.15, SNOW, 7, h, True)
    e = Heap()

    def wave(z0, thick, amp, count=7):
        def f(p):
            a = np.arctan2(p[:, 0], -p[:, 1]) / TAU * count
            zig = np.abs((a % 1) * 2 - 1) * 2 - 1
            return np.abs(p[:, 2] - z0 - amp * zig) - thick
        return f
    base = egg_ball((0, 0, 0), (0.62, 0.62, 0.80), "#7fd6d8", None, 28, 18, [
        (lambda p: np.abs(p[:, 2] + 0.36) - 0.17, "#ff9cc4"), (lambda p: np.abs(p[:, 2] - 0.36) - 0.15, "#ff9cc4"), (wave(0.0, 0.055, 0.09), "#ffd95a"), (wave(0.52, 0.03, 0.05), "#ffd95a"), (wave(-0.55, 0.03, 0.05), "#ffd95a")])
    v = base.v
    k = 1 - 0.22 * np.clip(v[:, 2] / 0.80, -0.2, 1)
    base.v = v * np.stack([k, k, np.ones(len(v))], 1)
    soft(e, base)
    crack = [(0.10, 0.62), (0.18, 0.42), (0.08, 0.30), (0.20, 0.12), (0.06, -0.02), (0.18, -0.2), (0.08, -0.38)]
    shape = lambda p: np.linalg.norm(p / (A((0.62, 0.62, 0.80)) * np.stack([1 - 0.22 * np.clip(p[:, 2] / 0.80, -0.2, 1)] * 2 + [np.ones(len(p))], 1)), axis=1) * 0.62 - 0.62  # noqa: E731
    line = onto(shape, [x for x, _ in crack], [z for _, z in crack])
    soft(e, soft_rope(line - A((0, 0.004, 0)), [0.012, 0.024, 0.026, 0.022, 0.010], "#38606e", 13, 4))
    save("nest", {"Body": h, "Egg": (e, (0, 0.92, 0))})


def floe():
    h = Heap()

    def wob(a, y):
        return 1 + 0.07 * math.sin(a * 4 + 1) + 0.05 * math.sin(a * 7)
    spun([(1.45, 0.012, "#7fcbe8"), (1.18, 0.018, "#a8e2f4"), (0, 0.018, "#a8e2f4")], 24, h=h, hard=80, wobble=wob)
    spun([(1.02, 0.0, ICE_DARK), (1.05, 0.12, ICE), (1.0, 0.19, SNOW), (0.9, 0.22, SNOW), (0, 0.23, SNOW)], 20, h=h, hard=40, wobble=wob)
    save("floe", {"Body": h})


# --- obstacles ---

def snowball():
    """Origin in the middle of the ball; the face on +z, it rolls round it."""
    h = Heap()

    def bumpy(a, y):
        return 1 + 0.02 * math.sin(a * 5 + y * 4) + 0.02 * math.sin(a * 3 - y * 6)
    ball((0, 0, 0), 1.3, SNOW, "#b9d4ee", 22, 14, h=h, wobble=bumpy)
    f = ell((0, 0, 0), (1.31, 1.31, 1.31))
    for s in (-1, 1):
        at = onto(f, [0.36 * s], [0.28], -1.6)[0]
        n = slope(f, at[None])[0]
        r = turn(rz=math.atan2(n[0], -n[1])) @ turn(rx=-math.asin(n[2]))

        def disc(q, x=0.0, z=0.0):
            return lambda p: np.where(p[:, 1] < 0, np.hypot(p[:, 0] - x, p[:, 2] - z) - q, 1.0)
        soft(h, egg_ball(at, (0.225, 0.10, 0.26), "#ffffff", r, 16, 9, [(disc(0.10), "#3b88c9"), (disc(0.062), "#16202e"), (disc(0.028, -0.035, 0.05), "#ffffff")]))
        soft(h, egg_ball(at - n * 0.01, (0.25, 0.07, 0.285), "#8fb3d6", r, 16, 6))
        p = onto(f, [s * x for x in (0.26, 0.42, 0.56)], [0.72, 0.80, 0.72], -1.6)
        soft(h, soft_rope(p, [0.05, 0.085, 0.05], "#dbeafa", 8, 7, (0, 0, 1)))
    at = onto(f, [0], [-0.30], -1.6)[0]
    soft(h, egg_ball(at + A((0, 0.02, 0)), (0.19, 0.07, 0.25), "#33475f", None, 14, 8))
    soft(h, egg_ball(at + A((0, -0.012, -0.10)), (0.12, 0.06, 0.10), "#5d7fa8", None, 10, 6))
    save("snowball", {"Body": h})


def broom():
    """The post stands; Arms turn round y. The broom hangs from one arm and sweeps the road at 2.6 m."""
    h = Heap()
    patch(h, 1.3, 1.1, 2, 0.10)
    spun([(0.44, 0.0, WOOD_DARK), (0.46, 0.22, WOOD), (0.38, 0.28, WOOD)], 10, h=h)
    striped(h, (0, 0.25, 0), (0, 2.0, 0), 0.27, (RED, YELLOW), 2.6, 14, 12)
    t = Heap()
    spun([(0.36, -0.15, WOOD_DARK), (0.40, -0.10, WOOD), (0.40, 0.62, WOOD), (0.36, 0.70, WOOD_LIGHT), (0.24, 0.70, WOOD_LIGHT), (0.23, 0.69, WOOD), (0.13, 0.69, WOOD), (0.12, 0.70, WOOD_LIGHT), (0, 0.70, WOOD_LIGHT)], 12, h=t)
    for s, long in ((-1, 1.7), (1, 2.6)):
        striped(t, (0.35 * s, 0.32, 0), (long * s, 0.32, 0), 0.115, (RED, YELLOW), 2.5, 10, 10)
        spun([(0.13, 0, WOOD_DARK), (0.13, 0.08, WOOD), (0, 0.08, WOOD_LIGHT)], 10, (long * s, 0.32, 0), aim((0, 0, 0), (s, 0, 0)), t)
    x = 2.35
    spun([(0.20, -0.20, "#5a86ab"), (0.23, -0.16, "#79a9cc"), (0.23, 0.16, "#79a9cc"), (0.20, 0.20, "#5a86ab")], 10, (x, 0.32, 0), aim((0, 0, 0), (0, 0, 1), (0, 1, 0)), t)
    low = -1.98
    pin((x, 0.95, 0.0), (x, low + 0.95, 0), 0.075, WOOD_DARK, 8, h=t)
    b = Heap()
    straw, straw_dark = "#e7bf63", "#c08f3c"

    def ribs(a, y):
        return 1 + 0.07 * math.cos(a * 11)
    spun([(0, 0.02, straw_dark), (0.56, 0.0, straw_dark), (0.60, 0.05, straw), (0.48, 0.45, straw), (0.36, 0.72, straw), (0.20, 0.90, straw_dark), (0.13, 1.0, straw_dark), (0.17, 1.10, straw), (0, 1.12, straw)], 22, h=b, hard=70, wobble=ribs)
    for y, r in ((0.60, 0.44), (0.72, 0.385)):
        rope([(r * math.sin(a), y, r * math.cos(a)) for a in np.linspace(0, TAU, 15)[:-1]], 0.035, RED, 5, b, True)
    rope([(0.17 * math.sin(a), 0.97, 0.17 * math.cos(a)) for a in np.linspace(0, TAU, 11)[:-1]], 0.05, WOOD_LIGHT, 5, b, True)
    place(t, b, (x, low, 0), NONE, (1, 1, 1))
    save("broom", {"Body": h, "Arms": (t, (0, 2.05, 0))})


def glove():
    """A block of ice at the side; the glove strikes along +x. Spring: 1 m long, stretched by the game. Origin of both: the hole."""
    h = Heap()
    patch(h, 1.4, 1.2, 4, 0.12)
    rbox((1.7, 1.75, 1.7), (0, 0.90, 0), ICE, 0.22, h=h, top=ICE_LIGHT, low=ICE_DARK)
    for x, y, z, w, t in ((-0.3, 1.25, 0.86, 0.5, 0.5), (0.3, 0.6, 0.86, 0.3, 0.4)):  # reflections
        put(h, [(x, y, z), (x + w * 0.3, y + 0.1, z), (x + w * 0.3 - 0.2, y - t, z), (x - 0.2, y - t - 0.1, z)], [(0, 1, 2, 3)], [ICE_LIGHT] * 4, normals=[(0, 0, 1)] * 4, shade=0)
    cap(h, (0, 1.80, 0), 0.72, 0.30)
    n = 12  # the hole with a broken edge
    ring = [(0.86, 1.0 + (0.50 + 0.08 * (i % 2)) * math.cos(TAU * i / n), (0.50 + 0.08 * (i % 2)) * math.sin(TAU * i / n)) for i in range(n)]
    put(h, ring + [(0.865, 1.0, 0)], [(i, (i + 1) % n, n) for i in range(n)], ["#5f9fd0"] * n + ["#24507e"], normals=[(1, 0, 0)] * (n + 1), shade=0)
    rope(ring, 0.06, ICE_LIGHT, 5, h, True)
    s = Heap()
    turns, m = 5, 60
    rope([(i / m, 0.24 * math.cos(TAU * turns * i / m), 0.24 * math.sin(TAU * turns * i / m)) for i in range(m + 1)], 0.05, STEEL_DARK, 5, s, sizes=[0.05] * (m + 1))
    s.paint(lambda p, nn, c: mix(STEEL_DARK, STEEL_LIGHT, 0.5 + 0.5 * nn[:, 2]))
    g = Heap()
    f = melt(0.16, ell((0.62, 0, 0.06), (0.52, 0.42, 0.46)), ell((0.88, 0, -0.16), (0.36, 0.40, 0.32)))
    thumb = melt(0.1, cone((0.30, -0.30, 0.18), (0.66, -0.40, 0.36), 0.16, 0.17), ell((0.70, -0.38, 0.36), (0.18, 0.15, 0.15)))
    whole = melt(0.05, f, thumb)
    soft(g, skin(whole, (-0.1, -0.7, -0.6), (1.4, 0.6, 0.7), 0.075, 900, RED), field=whole)
    soft(g, skin(cut(0.05, cone((0.0, 0, 0), (0.3, 0, 0.02), 0.31, 0.29), lambda p: np.abs(p[:, 0] - 0.10) - 0.20), (-0.2, -0.45, -0.45), (0.5, 0.45, 0.45), 0.06, 260, "#c92b34"))
    for x in (-0.06, 0.24):
        rope([(x, 0.325 * math.sin(a), 0.325 * math.cos(a)) for a in np.linspace(0, TAU, 17)[:-1]], 0.035, "#a01d28", 5, g, True)
    at = (0.86, 1.0, 0)
    save("glove", {"Body": h, "Spring": (s, at), "Glove": (g, at)})


def seal_heap(joy=False, bust=False):
    """A grey seal, front -Y (+z in the game). bust: only what looks out of a hole; else sitting, clapping (ArmL, ArmR)."""
    grey, light, dark = "#a9adb6", "#e9e6e0", "#7d828e"
    head = melt(0.14, ell((0, -0.02, 0.98), (0.40, 0.38, 0.37)), ell((0, -0.24, 0.86), (0.25, 0.20, 0.16)))
    body_ = melt(0.22, ell((0, 0.05, 0.42), (0.50, 0.46, 0.50)), head)
    if not bust:
        body_ = melt(0.2, body_, cone((0, 0.35, 0.20), (0, 0.95, 0.14), 0.24, 0.10))
    body_ = cut(0.04, body_, lambda p: -0.0 - p[:, 2])
    belly = lambda p: np.where(p[:, 1] < 0, np.hypot(p[:, 0] / 0.36, (p[:, 2] - 0.36) / 0.40) - 1, 1.0)  # noqa: E731
    face = lambda p: np.where(p[:, 1] < 0, np.hypot(p[:, 0] / 0.27, (p[:, 2] - 0.84) / 0.15) - 1, 1.0)  # noqa: E731
    h = Heap()
    soft(h, skin(body_, (-0.75, -0.75, -0.06), (0.75, 1.2, 1.5), 0.07, 900, grey, [(belly, light), (face, light)]), field=body_, blush=[((0.27, -0.32, 0.90), (0.10, 0.12, 0.07), "#ffb0a8"), ((-0.27, -0.32, 0.90), (0.10, 0.12, 0.07), "#ffb0a8")])
    soft(h, egg_ball(onto(body_, [0], [0.945])[0], (0.075, 0.05, 0.05), "#2b2c36", None, 9, 6))
    if joy:
        for s in (-1, 1):
            k = np.linspace(-1, 1, 5)
            p = onto(body_, s * 0.19 + k * 0.075, 1.055 + (0.5 - k * k) * 0.055)
            soft(h, soft_rope(p - A((0, 0.01, 0)), [0.010, 0.022, 0.024, 0.022, 0.010], "#2b2c36", 8, 5))
        grin(body_, h, 0, 0.85, 0.13, 0.13)
    else:
        e = Heap()
        eyes(body_, 0.185, 1.06, 0.072, e, white=False)
        h.set(e)
        grin(body_, h, 0, 0.845, 0.085, 0.085)
    w = Heap()
    for s in (-1, 1):
        for z, x in ((0.90, 0.13), (0.86, 0.14)):
            p = onto(body_, [s * x], [z])[0]
            soft(w, soft_rope([p, p + A((s * 0.14, -0.05, 0.02)), p + A((s * 0.27, 0.0, 0.015 - 0.4 * (0.90 - z)))], [0.008, 0.007, 0.003], "#4a4c58", 4, 3))
    h.set(w)
    spots = [(-0.30, 0.62), (0.38, 0.55), (0.30, 1.22), (-0.24, 1.26), (0.42, 0.72)]
    for x, z in spots:
        p = onto(body_, [x], [z])[0]
        n = slope(body_, p[None])[0]
        soft(h, egg_ball(p - n * 0.006, (0.05, 0.015, 0.04), dark, turn(rz=math.atan2(n[0], -n[1])), 7, 4))
    out = {"Body": (one(h), (0, 0, 0))}
    arm = melt(0.05, cone((0, 0, 0), (0, -0.05, -0.30), 0.10, 0.08), ell((0.0, -0.07, -0.38), (0.055, 0.12, 0.16)))
    for s, tag in ((-1, "L"), (1, "R")):
        a = Heap()
        if bust:
            fin([(0, 0, 0), (s * 0.16, -0.18, 0.02), (s * 0.40, -0.26, 0.02), (s * 0.46, -0.12, 0.02), (s * 0.30, 0.05, 0.02)], 0.06, grey, a, low=dark)
            h.set(one(a), (s * 0.42, 0.14, 0.32))
        else:
            soft(a, skin(arm, (-0.2, -0.3, -0.62), (0.2, 0.2, 0.2), 0.05, 180, grey), field=arm)
            out["Arm" + tag] = (one(a), (s * 0.46, 0.62, 0.16), "Body")
    if not bust:
        for s in (-1, 1):
            fin([(0, 0.88, 0.14), (s * 0.10, 1.25, 0.20), (s * 0.30, 1.30, 0.22), (s * 0.24, 1.05, 0.16)], 0.05, grey, h, low=dark)
        out["Body"] = (one(h), (0, 0, 0))
    else:
        out = {"Body": (one(h), (0, 0, 0))}
    return out


def seal():
    save("seal", seal_heap(True), 0.4)


def hole():
    """A round hole in the road, 1.35 m in radius: water, a rim of ice, a seal that looks out (Seal moves up and down)."""
    h = Heap()

    def wob(a, y):
        return 1 + 0.05 * math.sin(a * 4) + 0.04 * math.sin(a * 7 + 1)
    spun([(1.85, 0.0, ICE_DARK), (1.86, 0.10, ICE), (1.76, 0.16, SNOW), (1.50, 0.15, ICE_LIGHT), (1.36, 0.10, ICE), (1.34, 0.02, ICE_DARK)], 26, h=h, hard=45, wobble=wob)
    spun([(1.36, 0.022, "#2f7fae"), (0.9, 0.024, "#3f9cc8"), (0.6, 0.025, "#5cb8dc"), (0, 0.026, "#4fb0d8")], 26, h=h, wobble=wob)
    rope([(0.98 * math.sin(a), 0.035, 0.98 * math.cos(a)) for a in np.linspace(0, TAU, 25)[:-1]], 0.022, "#bfeafa", 4, h, True)
    s = seal_heap(False, True)["Body"][0]
    big = Heap().set(s, (0, 0, 0), 0, 1.25)
    save("hole", {"Body": h, "Seal": (big, (0, -0.35, 0))}, 0.4)


def pendulum():
    """A gallows of beams 7.4 m wide with a fish on a rope (Fish swings round its origin, 4.1 m up)."""
    h = Heap()
    for s in (-1, 1):
        x = 3.7 * s
        patch(h, 0.9, 1.3, 2 + s, 0.12, 16, (x, 0, 0))
        rbox((0.42, 4.6, 0.42), (x, 2.3, 0), WOOD, 0.05, h=h, top=WOOD_LIGHT)
        for z in (-1, 1):
            beam((x, 0.1, z * 0.95), (x, 1.9, z * 0.16), 0.26, 0.26, WOOD_DARK, 0.04, (1, 0, 0), h)
        beam((x - s * 0.15, 3.0, 0), (x - s * 1.15, 4.0, 0), 0.24, 0.24, WOOD_DARK, 0.04, (0, 0, 1), h)
        ball((x, 4.1, 0.23), 0.07, "#5a9bd6", around=7, rings=4, h=h)
        rbox((0.75, 0.42, 0.5), (x + s * 0.10, 4.12, 0), WOOD_LIGHT, 0.05, h=h)
    n = 14
    for k in range(n):
        c = (RED, YELLOW, "#7fc46a", TEAL, "#f58f4a")[k % 5]
        x0, x1 = -3.35 + 6.7 * k / n, -3.35 + 6.7 * (k + 1) / n
        k2 = 0.12
        v = [(x + dx, y, z) for x in (x0, x1) for dx, y, z in ((-k2, 3.93, 0.19), (k2, 4.31, 0.19), (k2, 4.31, -0.19), (-k2, 3.93, -0.19))]
        put(h, v, [(0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], [c] * 8, normals=[(0, dy, z) for _ in range(2) for dy, z in ((-0.7, 1), (0.7, 1), (0.7, -1), (-0.7, -1))], shade=0.35)
    for k in range(4):
        rope([(-0.24 + 0.16 * k, 4.12 + 0.27 * math.cos(a), 0.27 * math.sin(a)) for a in np.linspace(0, TAU, 11)[:-1]], 0.075, "#d9b57c", 5, h, True)
    f = Heap()
    rope([(0, 0, 0), (0, -1.2, 0), (0, -2.25, 0)], 0.075, lambda t: ("#d9b57c", "#c79d5e")[int(t * 14) % 2], 6, f, sizes=[0.075, 0.07, 0.075])
    blue, belly_ = "#5b9fd8", "#a9d4f2"
    g = melt(0.12, ell((0, 0, -2.95), (0.98, 0.46, 0.66)), ell((0.72, 0, -2.88), (0.40, 0.34, 0.36)), ell((-0.9, 0, -2.9), (0.40, 0.18, 0.26)))
    low = lambda p: p[:, 2] + 3.12 + 0.10 * p[:, 0]  # noqa: E731
    soft(f, skin(g, (-1.5, -0.7, -3.8), (1.4, 0.7, -2.0), 0.085, 1000, blue, [(low, belly_)]), field=g)
    fin([(-1.15, 0, -2.9), (-1.75, 0, -2.35), (-1.85, 0, -2.55), (-1.62, 0, -2.92), (-1.85, 0, -3.3), (-1.72, 0, -3.5)], 0.10, "#3f7fc0", f)
    fin([(-0.45, 0, -2.38), (-0.35, 0, -1.98), (0.05, 0, -2.0), (0.45, 0, -2.32)], 0.08, "#3f7fc0", f)
    fin([(-0.2, 0, -3.5), (-0.45, 0, -3.88), (0.0, 0, -3.8), (0.2, 0, -3.56)], 0.07, "#3f7fc0", f)
    for s in (-1, 1):
        fin([(0.25, 0.44 * s, -3.0), (-0.28, 0.70 * s, -2.88), (-0.36, 0.72 * s, -3.2), (0.05, 0.52 * s, -3.32)], 0.05, "#3f7fc0", f)
        soft(f, egg_ball((0.66, 0.31 * s, -2.74), (0.20, 0.09, 0.21), "#ffffff", None, 12, 8))
        soft(f, egg_ball((0.70, 0.385 * s, -2.74), (0.11, 0.05, 0.12), "#1c2230", None, 10, 6))
        soft(f, egg_ball((0.665, 0.43 * s, -2.70), (0.035, 0.02, 0.035), "#ffffff", None, 6, 4))
        for i in range(3):  # scales
            for j in range(3):
                x, z = -0.55 + 0.27 * i, -2.72 - 0.17 * j + 0.05 * (i % 2)
                p = [(x + 0.09 * math.sin(a), 0, z - 0.09 * math.cos(a) * 0 + 0.09 * math.cos(a)) for a in (1.0, 1.57, 2.1)]
                y = [s * 0.46 * math.sqrt(max(0.05, 1 - (q[0] / 0.98) ** 2 - ((q[2] + 2.95) / 0.66) ** 2)) + s * 0.012 for q in p]
                soft(f, soft_rope([(-q[0] + 2 * x - 0, yy, q[2]) for q, yy in zip(p, y)], [0.010, 0.016, 0.010], "#3f7fc0", 4, 3, (0, 1, 0)))
    for z in (-0.12, 0.08):  # lips
        soft(f, soft_rope([(1.00, -0.18, -2.98 + z), (1.13, 0, -2.98 + z), (1.00, 0.18, -2.98 + z)], [0.05, 0.075, 0.05], "#4a8fcb", 7, 6, (0, 0, 1)))
    rope([(0.02, -2.95 + 0.70 * math.cos(a), 0.50 * math.sin(a)) for a in np.linspace(0, TAU, 19)[:-1]], 0.065, "#d9b57c", 5, f, True)
    save("pendulum", {"Body": h, "Fish": (one(f), (0, 4.12, 0))}, 0.5)


def block():
    """A big block of snow that slides sideways."""
    h = Heap()
    patch(h, 1.35, 1.35, 1, 0.10)
    f = lambda p: np.linalg.norm(np.maximum(np.abs(p - A((0, 0, 1.12))) - A((0.78, 0.78, 0.76)), 0), axis=1) - 0.30 + 0.03 * np.sin(p[:, 0] * 5 + p[:, 2] * 3) * np.sin(p[:, 1] * 5)  # noqa: E731
    soft(h, skin(f, (-1.3, -1.3, -0.1), (1.3, 1.3, 2.4), 0.16, 700, "#eef7ff"), field=f)
    h.paint(lambda p, n, c: np.where((p[:, 2:] > 0.12), c * mix("#a8d2f2", "#ffffff", 0.15 + 0.85 * np.clip(0.55 * n[:, 2] + 0.5 * p[:, 2] / 2.2, 0, 1)), c))
    for s in (-1, 1):
        for x, z, w in ((-0.55, 1.6, 0.35), (0.35, 0.9, 0.25)):
            y = -s * 1.075
            put(h, [(x, z, -y), (x + w * 0.4, z + 0.05, -y), (x + w * 0.1, z - 0.5, -y), (x - w * 0.3, z - 0.55, -y)], [(0, 1, 2, 3)], ["#ffffff"] * 4, normals=[(0, 0, s)] * 4, shade=0)
    save("block", {"Body": h}, 0.5)


def walrus():
    """Asleep across the road, 4.4 m long (along x), head to -x; Body breathes."""
    coat, light, dark = "#a5745a", "#d3a27c", "#7c4f3c"
    p0 = Heap()
    patch(p0, 2.9, 1.5, 7, 0.10, 26)
    f = melt(0.35, ell((0.15, 0.1, 0.72), (1.55, 0.95, 0.92)), ell((-1.25, -0.05, 0.62), (0.80, 0.78, 0.70)), ell((1.35, 0.15, 0.45), (0.85, 0.55, 0.45)))
    head = melt(0.15, f, ell((-1.68, -0.22, 0.66), (0.60, 0.60, 0.60)), ell((-1.95, -0.60, 0.42), (0.27, 0.26, 0.22)), ell((-1.55, -0.70, 0.42), (0.27, 0.26, 0.22)))
    g = cut(0.05, head, lambda p: -p[:, 2] + 0.02)
    h = Heap()
    soft(h, skin(g, (-2.6, -1.3, -0.05), (2.5, 1.3, 1.9), 0.13, 1800, coat), field=g, blush=[((-1.75, -0.8, 0.42), (0.55, 0.40, 0.24), light)])
    # a face that looks to the front left
    look = turn(rz=-0.30)

    def on(x, z):
        q = look @ A((x, -3.0, 0)) + A((-1.62, -0.1, z))
        d = look @ A((0, 1.0, 0))
        for _ in range(140):
            step = float(g(q[None])[0])
            if step < 0.004:
                break
            q = q + d * min(step * 0.8, 0.12)
        return q
    for s in (-1, 1):  # the muzzle
        soft(h, egg_ball(on(s * 0.17, 0.46) + look @ A((0, 0.06, 0)), (0.27, 0.21, 0.19), "#dcb08c", look, 12, 8))
    nose = on(0, 0.62) + look @ A((0, -0.05, 0))
    soft(h, egg_ball(nose, (0.13, 0.10, 0.08), "#4a2c28", look, 10, 6))
    for s in (-1, 1):
        k = np.linspace(-1, 1, 5)
        e = A([on(s * 0.27 + q * 0.12, 0.86 - (0.5 - q * q) * 0.07) for q in k])
        soft(h, soft_rope(e + look @ A((0, -0.01, 0)), [0.012, 0.028, 0.032, 0.028, 0.012], "#3a2420", 9, 5))
        b = A([on(s * 0.27 + q * 0.11, 1.05 + (0.5 - q * q) * 0.03) for q in k])
        soft(h, soft_rope(b, [0.02, 0.04, 0.045, 0.04, 0.02], dark, 7, 5))
        t = on(s * 0.17, 0.34) + look @ A((0, -0.09, 0))
        soft(h, soft_rope([t + look @ A((0, 0.05, 0.05)), t + look @ A((0.0, -0.10, -0.15)), t + look @ A((0.02 * s, -0.06, -0.34))], [0.07, 0.062, 0.015], "#fff3d6", 6, 7))
        for z, x in ((0.50, 0.30), (0.42, 0.33)):
            p = on(s * x, z) + look @ A((0, -0.08, 0))
            soft(h, soft_rope([p, p + look @ A((s * 0.22, -0.05, 0.03)), p + look @ A((s * 0.42, 0.05, -0.02))], [0.010, 0.009, 0.004], "#5a3a30", 5, 3))
    for x, y, q in ((-0.70, -0.98, 0.55), (0.55, -0.92, 0.30)):  # flippers in front
        soft(h, egg_ball((x, y, 0.16), (0.62, 0.34, 0.20), coat, turn(rz=q, rx=0.25), 12, 7))
    for s in (-1, 1):
        soft(h, egg_ball((2.35, 0.15 + 0.22 * s, 0.24), (0.42, 0.17, 0.09), coat, turn(rz=0.35 * s), 10, 6))
    for i in range(9):  # light spots on the back
        a, b = -0.6 + 0.2 * i, 0.2 + 0.35 * math.sin(i * 2.4)
        q = A((a * 1.6, b, 3.0))
        for _ in range(60):
            q[2] -= max(0.0, float(g(q[None])[0])) * 0.8
        soft(h, egg_ball(q, (0.09, 0.07, 0.012), light, None, 7, 4))
    save("walrus", {"Body": p0, "Walrus": (one(h), (0, 0.03, 0))}, 0.5)


def fan():
    """Blows along -x. Blades turn round x; the head stands 1.9 m high."""
    teal, dark, light = "#58bfb0", "#36948a", "#93e0d2"
    h = Heap()
    rbox((1.5, 0.30, 1.7), (0, 0.15, 0), GOLD, 0.07, h=h, low=GOLD_DARK)
    rbox((1.3, 0.42, 1.5), (0, 0.45, 0), teal, 0.10, h=h, top=light, taper=0.9)
    for x in (-0.45, 0.45):
        for z in (-0.52, 0.52):
            ball((x, 0.67, z), 0.07, GOLD_LIGHT, around=7, rings=4, h=h, cut=0.0)
    spun([(0.48, 0.66, GOLD_DARK), (0.50, 0.74, GOLD), (0.30, 0.80, dark), (0.24, 1.05, teal)], 14, h=h)
    for s in (-1, 1):
        beam((0.05, 0.85, s * 0.55), (0.05, 1.95, s * 1.16), 0.20, 0.14, teal, 0.04, (1, 0, 0), h)
        spun([(0.17, 0, GOLD_DARK), (0.17, 0.10, GOLD), (0, 0.13, GOLD_LIGHT)], 10, (0.05, 1.95, s * 1.16), aim((0, 0, 0), (0, 0, s), (0, 1, 0)), h)
    ax = aim((0, 0, 0), (-1, 0, 0), (0, 0, 1))
    c = (0, 1.95, 0)
    spun([(1.10, -0.42, dark), (1.14, -0.36, teal), (1.14, 0.36, teal), (1.10, 0.44, light), (1.02, 0.44, light), (1.0, 0.36, dark), (0.98, -0.30, "#2c6f6a"), (0, -0.30, "#2c6f6a")], 26, c, ax, h)
    spun([(1.08, -0.42, dark), (0.5, -0.50, teal), (0.34, -0.50, GOLD_DARK), (0.34, -0.72, GOLD), (0.26, -0.80, GOLD_LIGHT), (0, -0.82, GOLD_LIGHT)][::-1], 18, c, ax, h)
    for r in (0.4, 0.7):
        rope([(-0.43, 1.95 + r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, TAU, 19)[:-1]], 0.02, "#e4f7f3", 4, h, True)
    for k in range(8):
        a = TAU * k / 8
        rope([(-0.43, 1.95 + 0.2 * math.cos(a), 0.2 * math.sin(a)), (-0.44, 1.95 + 1.04 * math.cos(a), 1.04 * math.sin(a))], 0.022, "#e4f7f3", 4, h)
    b = Heap()
    for k in range(4):
        m = rot(0, 0) @ A([[1, 0, 0], [0, math.cos(TAU * k / 4), -math.sin(TAU * k / 4)], [0, math.sin(TAU * k / 4), math.cos(TAU * k / 4)]])
        v = [m @ A(p) for p in ((0.10, 0.12, -0.10), (0.14, 0.60, -0.34), (0.10, 0.90, -0.22), (-0.06, 0.88, 0.22), (-0.10, 0.55, 0.30), (-0.04, 0.12, 0.10))]
        for s in (1, -1):
            nn = m @ A((-s, 0, 0.5 * -s))
            put(b, [p + nn * 0.01 for p in v], [(0, 1, 2, 3, 4, 5)], ["#dff3f6", "#f4fcfd", "#f4fcfd", "#c4e6ea", "#c4e6ea", "#a8d6dc"], normals=[nn] * 6, shade=0)
    ball((-0.36, 0, 0), 0.24, GOLD, GOLD_DARK, 12, 8, h=b, light=GOLD_LIGHT)
    save("fan", {"Body": h, "Blades": (b, c)}, 0.5)


def springman():
    """A snowman on a spring: Man sways round the foot of the spring."""
    h = Heap()
    spun([(0.62, 0.0, "#59637a"), (0.64, 0.10, "#7f8aa3"), (0.56, 0.18, "#9aa6bd"), (0, 0.19, "#9aa6bd")], 18, h=h)
    m = Heap()
    turns, n = 4, 44
    rope([(0.27 * math.sin(TAU * turns * i / n), 0.02 + 0.58 * i / n, 0.27 * math.cos(TAU * turns * i / n)) for i in range(n + 1)], 0.055, "#6f7c97", 6, m)
    ball((0, 1.18, 0), 0.72, SNOW, "#bcd6ee", 18, 11, h=m)
    ball((0, 2.12, 0), 0.50, SNOW, "#c4dbf0", 16, 10, h=m)
    for y, z in ((1.42, 0.69), (1.15, 0.72)):
        ball((0, y, z), 0.065, "#2b3040", around=7, rings=5, h=m)
    for s in (-1, 1):
        rope([(s * 0.62, 1.40, 0), (s * 0.95, 1.62, 0.05), (s * 1.22, 1.78, 0.05)], 0.05, WOOD_DARK, 5, m)
        rope([(s * 1.02, 1.67, 0.05), (s * 1.10, 1.90, 0.05)], 0.035, WOOD_DARK, 4, m)
        rope([(s * 1.05, 1.68, 0.05), (s * 1.27, 1.64, 0.05)], 0.035, WOOD_DARK, 4, m)
        ball((s * 0.17, 2.24, 0.45), 0.062, "#20242f", around=8, rings=5, h=m, size=(1, 1.25, 0.6))
        ball((s * 0.17 + 0.02, 2.27, 0.49), 0.018, "#ffffff", around=5, rings=3, h=m)
        ball((s * 0.30, 2.10, 0.40), 0.075, "#ffc3bf", around=7, rings=4, h=m, size=(1, 0.7, 0.3))
    pin((0, 2.13, 0.44), (0, 2.10, 0.86), 0.075, "#f58220", 8, h=m)
    m2 = Heap()
    spun([(0.085, 0, "#d9661c"), (0.06, 0.2, "#f58220"), (0.0, 0.42, "#ffa04a")], 9, (0, 2.13, 0.46), aim((0, 0, 0), (0, -0.05, 1), (0, 1, 0)), m2)
    m.set(m2)
    for k in range(7):
        a = -0.75 + 1.5 * k / 6
        ball((0.24 * math.sin(a), 2.07 - 0.17 * math.cos(a), 0.45 - 0.05 * abs(a)), 0.026, "#20242f", around=5, rings=3, h=m)
    rope([(0.44 * math.sin(a), 1.76 + 0.03 * math.sin(a * 2), 0.44 * math.cos(a)) for a in np.linspace(0, TAU, 17)[:-1]], 0.125, RED, 7, m, True)
    slab([(-0.12, -0.55), (0.13, -0.55), (0.12, 0.05), (-0.12, 0.05)], 0.10, (0.27, 1.65, 0.50), RED, 0.03, rot(0.25, -0.12), h=m)
    dark = "#2a2f42"
    hat = Heap()
    spun([(0.52, -0.02, dark), (0.54, 0.03, "#454c66"), (0.32, 0.06, dark), (0.31, 0.16, dark), (0.31, 0.16, RED), (0.315, 0.27, RED), (0.315, 0.27, dark), (0.35, 0.60, "#3a4058"), (0.33, 0.64, "#4a516c"), (0, 0.65, "#4a516c")], 16, h=hat)
    place(m, hat, (0.02, 2.52, -0.02), rot(0, -0.05, -0.12))
    save("springman", {"Body": h, "Man": (m, (0, 0.16, 0))}, 0.6)


def ring_of(name, colors):
    """A swimming ring lying on the road; it spins and slides."""
    h = Heap()
    R, r = 1.05, 0.42
    n = 32
    for k in range(n):
        c = colors[(k // 4) % 2]
        v, nn = [], []
        for q in (k, k + 1):
            a = TAU * q / n
            for i in range(10):
                b = TAU * i / 10
                e = A((math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)))
                v.append(A((R * math.sin(a), r * 0.86, R * math.cos(a))) + e * (r, r * 0.86, r))
                nn.append(e)
        put(h, v, [(i, 10 + i, 10 + (i + 1) % 10, (i + 1) % 10) for i in range(10)], [c] * 20, normals=nn, shade=0.45)
    rope([((R + r + 0.05) * math.sin(a), 0.36 + 0.10 * abs(math.sin(a * 2)), (R + r + 0.05) * math.cos(a)) for a in np.linspace(0, TAU, 33)[:-1]], 0.03, "#4f86b8", 4, h, True)
    ball((0.0, 0.76, -R), 0.07, "#4f86b8", around=7, rings=4, h=h)
    save(name, {"Body": h}, 0.4)


ALL = {"post": post, "post_star": lambda: post("star"), "arch": arch, "rainbow": rainbow, "coin": coin_one, "coins": coins, "nest": nest, "floe": floe, "snowball": snowball, "broom": broom, "glove": glove,
       "hole": hole, "seal": seal, "pendulum": pendulum, "block": block, "walrus": walrus, "fan": fan, "springman": springman, "ring": lambda: ring_of("ring", (RED, YELLOW)),
       "ring_blue": lambda: ring_of("ring_blue", (TEAL, RED))}

if __name__ == "__main__":
    factory_parts.main(ALL)
