"""What the three worlds of the land of sweets share (kart_milk.py, kart_choco.py, kart_cake.py; docs/references/kart_tracks_candy.jpg): lollipops, cream, cookies, macarons, trees of
cotton candy, walls of sugar canes, the islands with icing in the sea, stands, sprinkles and what pops up on the last lap. Heaps as in kart_soft.py: Z up, front -Y, foot at 0."""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kart_road as kit  # noqa: E402
import kart_valley as valley  # noqa: E402
from kart_movers import boxy  # noqa: E402
from kart_soft import A, TAU, Heap, ball, lathe, lin, lump, mix, node, rope, smooth  # noqa: E402

WHITE, RED, PINK, BLUE, YELLOW, GREEN, VIOLET, ORANGE = "#fffaf4", "#ee4a5c", "#ff8fc0", "#6cc4f2", "#ffd45a", "#7fd67a", "#b79af0", "#ffa45a"
BISCUIT, CRUST, CHOCO, COCOA = "#e2ab66", "#b8763a", "#6f3f28", "#4a2a20"
SPRINKLES = ("#ff5f8f", "#ffd23c", "#4fb8f0", "#6fd06a", "#ffffff", "#ff9238", "#a57be0")
RAINBOW = ("#f0566a", "#ff9a4a", "#ffd84a", "#6fcf6a", "#4fb0f0", "#9a7be8")
SEA = -4.0


# --- small things ---

def cane(r, tall, colours, pitch=0.9, around=8, top=None, kind="paint"):
    """A striped pole; the stripes climb round it."""
    n = max(2, round(tall / pitch))
    v, f, c = [], [], []
    for k in range(-1, n + 1):
        for i in range(around + 1):
            v.append((r * math.cos(TAU * i / around), r * math.sin(TAU * i / around), min(tall, max(-0.4, (k + i / around) * tall / n))))
    for k in range(n + 1):
        for i in range(around):
            a = k * (around + 1) + i
            f.append((a, a + 1, a + around + 2, a + around + 1))
            c.append(lin(colours[k % len(colours)]) * (0.86 + 0.14 * math.cos(TAU * i / around - 2.4)))
    h = Heap().faces(v, f, A(c), kind)
    return h.pieces(ball((0, 0, tall), (r * 1.25, r * 1.25, r * 1.1), top or colours[0], None, around, 4), kind=kind)


def disc(r, thick, colours, arms=6, turns=0.55, around=24, rings=4, kind="paint"):
    """The round plate of a lollipop, upright round (0, 0, 0), with a swirl on both sides."""
    v, f, c = [], [], []
    for side in (-1, 1):
        b = len(v)
        for k in range(rings + 1):
            q = k / rings
            for i in range(around):
                a = TAU * (i / around + turns * q * 0.5)
                v.append((r * q * math.cos(a), side * thick * (1 - 0.55 * q ** 3), r * q * math.sin(a)))
        for k in range(rings):
            for i in range(around):
                j = (i + 1) % around
                q = (b + k * around + i, b + k * around + j, b + (k + 1) * around + j, b + (k + 1) * around + i)
                f.append(q if side < 0 else q[::-1])
                c.append(lin(colours[int(i * arms / around) % len(colours)]) * (0.95 + 0.05 * math.sin(k * 2 + i)))
    last = rings * around
    for i in range(around):
        j = (i + 1) % around
        m = (rings + 1) * around
        f.append((last + i, last + j, m + last + j, m + last + i))
        c.append(lin(colours[int(i * arms / around) % len(colours)]) * 0.86)
    return Heap().faces(v, f, A(c), kind)


def lolly(r, tall, colours, arms=6, low=False, kind="paint"):
    """A lollipop as tall as its middle."""
    h = Heap().pieces(rope([(0, 0, -0.4), (0, 0, tall - r * 0.6)], [0.07 * r + 0.06] * 2, "#fff6ee", 2, 5 if low else 7, (0, 1, 0)), kind=kind)
    return h.set(disc(r, 0.17 * r, colours, arms, 0.55, 12 if low else 24, 2 if low else 5, kind), (0, tall, 0))


LOLLIES = ((RED, WHITE), ("#f07ab8", YELLOW, "#7fd0f0", WHITE), (BLUE, WHITE), (PINK, WHITE), (ORANGE, "#fff0b0", RED), (GREEN, WHITE, YELLOW))


def lolly_tree(which, r, tall):
    colours = LOLLIES[which % len(LOLLIES)]
    arms = len(colours) * (4 if len(colours) == 2 else 3 if len(colours) == 3 else 2)
    return lolly(r, tall, colours, arms), lolly(r, tall, colours, arms if arms <= 12 else 6, True)


def cream(r, colour=WHITE, dark="#eccfd6", around=18, cherry=False):
    """A dollop of whipped cream with ridges that turn upwards."""
    p = [(0.98, -0.1), (1.05, 0.16), (0.96, 0.42), (0.80, 0.50), (0.86, 0.70), (0.72, 0.96), (0.52, 1.02), (0.56, 1.20), (0.36, 1.46), (0.18, 1.62), (0.02, 1.98)]
    if around < 12:
        p = [p[0], p[2], p[5], p[8], p[10]]
    ridge = 0.10 if around >= 12 else 0.0
    h = lathe([(q * r, z * r) for q, z in p], lambda a, k: mix(dark, colour, 0.30 + 0.45 * k / len(p) + 0.45 * (0.5 + 0.5 * math.cos(6 * a + k * 1.1))), around, lambda a, k: 1 + ridge * math.cos(6 * a + k * 1.1))
    if cherry:
        h.pieces(ball((0, 0, 1.95 * r), (0.34 * r,) * 3, "#e8304a", None, 9, 6), ball((-0.12 * r, -0.24 * r, 2.12 * r), (0.09 * r,) * 3, "#ffc8d0", None, 5, 3))
    return h


def gumdrop(r, colour, around=12):
    """Sugared jelly."""
    light = mix(colour, "#ffffff", 0.55)
    return lathe([(1.0 * r, -0.1 * r), (1.04 * r, 0.2 * r), (0.92 * r, 0.75 * r), (0.72 * r, 1.12 * r), (0.38 * r, 1.36 * r), (0.0, 1.42 * r)],
                 lambda a, k: mix(mix(colour, COCOA, 0.25), light, 0.12 + 0.14 * k + 0.10 * math.sin(a * 7 + k * 5)), around)


def marshmallow(r, colour=WHITE, around=12):
    pink = mix(colour, "#f3b8c8", 0.45)
    return lathe([(0.0, 0.0), (0.86 * r, 0.0), (r, 0.16 * r), (r, 1.34 * r), (0.86 * r, 1.5 * r), (0.0, 1.54 * r)], [pink, pink, pink, colour, colour, "#ffffff"], around)


def cookie(r, thick=0.22, chips=7, seed=1, around=16):
    """A biscuit with chocolate chips, lying."""
    rnd = random.Random(seed)
    h = lathe([(0.90 * r, 0.0), (r, 0.45 * thick * r), (0.92 * r, 0.92 * thick * r), (0.5 * r, 1.12 * thick * r), (0.0, 1.15 * thick * r)], [CRUST, "#cf9048", BISCUIT, "#eabb78", "#efc484"], around, lambda a, k: 1 + 0.03 * math.sin(5 * a + seed))
    for k in range(chips):
        a, q = TAU * k / max(chips - 1, 1) + rnd.uniform(-0.3, 0.3), 0.0 if k == chips - 1 else rnd.uniform(0.45, 0.75)
        h.pieces(ball((q * r * math.cos(a), q * r * math.sin(a), 1.08 * thick * r), (0.12 * r, 0.12 * r, 0.08 * r), COCOA, None, 6, 3))
    return h


def sandwich(r, dark="#4b2e27", fill=WHITE, around=16):
    """Two dark biscuits with cream between them, lying."""
    light = mix(dark, "#a77a62", 0.45)
    h = lathe([(0.88 * r, 0.0), (r, 0.06 * r), (r, 0.18 * r), (0.90 * r, 0.20 * r), (0.90 * r, 0.36 * r), (r, 0.38 * r), (r, 0.50 * r), (0.90 * r, 0.56 * r), (0.70 * r, 0.545 * r), (0.62 * r, 0.57 * r), (0.0, 0.575 * r)],
              [dark, dark, dark, fill, fill, dark, dark, light, dark, light, light], around)
    return h


def macaron(r, colour, around=14):
    pale, foot = mix(colour, "#ffffff", 0.35), mix(colour, "#fff2d8", 0.45)
    if around < 12:
        return lathe([(0.7 * r, 0.0), (r, 0.30 * r), (0.90 * r, 0.44 * r), (0.90 * r, 0.56 * r), (r, 0.70 * r), (0.62 * r, 1.02 * r), (0.0, 1.08 * r)], [colour, colour, "#fff4e4", "#fff4e4", colour, pale, pale], around)
    return lathe([(0.55 * r, 0.0), (0.95 * r, 0.10 * r), (r, 0.26 * r), (0.96 * r, 0.33 * r), (1.02 * r, 0.40 * r), (0.90 * r, 0.42 * r), (0.90 * r, 0.56 * r), (1.02 * r, 0.58 * r), (0.96 * r, 0.65 * r), (r, 0.72 * r), (0.90 * r, 0.92 * r), (0.55 * r, 1.04 * r), (0.0, 1.08 * r)],
                 [colour, colour, colour, foot, foot, "#fff4e4", "#fff4e4", foot, foot, colour, mix(colour, pale, 0.5), pale, pale], around)


def cotton(r, colour, seed=1, low=False):
    """A tree of cotton candy on a striped stick."""
    rnd = random.Random(seed)
    h = cane(0.10 * r + 0.04, 1.35 * r, (RED, WHITE), 0.6, 4 if low else 5)
    n, m = (6, 4) if low else (8, 5)
    light, dark = mix(colour, "#ffffff", 0.45), mix(colour, "#8a5aa8", 0.28)
    balls = [(0, 0, 2.45, 0.92), (0.05, 0, 3.35, 0.62)] if low else [(0, 0, 1.95, 0.82), (0.42, 0.22, 2.30, 0.64), (-0.42, 0.16, 2.40, 0.66), (0.05, -0.38, 2.45, 0.64), (0.0, 0.05, 3.15, 0.60), (0.05, 0, 3.68, 0.34)]
    for x, y, z, q in balls:
        h.set(lump((q * r, q * r, q * r * 0.92), light, dark, rnd.randrange(999), n, m, 0.10, low=-1.2), (x * r, z * r, -y * r))
    return h


def chocolate(nx, ny, size=1.0, thick=0.7, dark=CHOCO):
    """A bar of chocolate, lying: nx times ny pieces."""
    h = Heap().set(boxy((nx * size + 0.12 * size, ny * size + 0.12 * size, thick * size * 0.6), (0, 0, thick * size * 0.3), dark, 0.08 * size))
    for i in range(nx):
        for j in range(ny):
            h.set(boxy((0.92 * size, 0.92 * size, thick * size * 0.55), ((i - (nx - 1) / 2) * size, (j - (ny - 1) / 2) * size, thick * size * 0.78), mix(dark, "#a5694a", 0.30 + 0.12 * ((i + j) % 2)), 0.16 * size, 0.86))
    return h


def strawberry(r):
    h = Heap().set(lathe([(0.0, 0.0), (0.42 * r, 0.10 * r), (0.86 * r, 0.62 * r), (0.98 * r, 1.05 * r), (0.72 * r, 1.45 * r), (0.0, 1.55 * r)], ["#c81f3c", "#d92844", "#ee3a50", "#f04a5c", "#f7707c", "#f7707c"], 10))
    for k in range(12):
        a, z = k * 2.4, 0.45 + 0.075 * k
        q = r * float(np.interp(z, (0.1, 0.62, 1.05, 1.45), (0.42, 0.86, 0.98, 0.72))) * 1.0
        h.pieces(ball((q * math.cos(a), q * math.sin(a), z * r), (0.06 * r, 0.06 * r, 0.09 * r), "#ffe08a", None, 3, 2))
    for k in range(6):
        a = TAU * k / 6
        h.faces([(0, 0, 1.6 * r), (0.35 * r * math.cos(a - 0.4), 0.35 * r * math.sin(a - 0.4), 1.62 * r), (0.85 * r * math.cos(a), 0.85 * r * math.sin(a), 1.42 * r), (0.35 * r * math.cos(a + 0.4), 0.35 * r * math.sin(a + 0.4), 1.62 * r)], [(0, 1, 2, 3)], ["#4fae4a", "#7fd060", "#5cbc50", "#7fd060"], "paint_both")
    return h


def candle(r, tall, colour, around=9):
    h = cane(r, tall, (colour, mix(colour, "#ffffff", 0.75)), 1.5 * r, around, "#fff6d8")
    h.pieces(rope([(0, 0, tall), (0, 0, tall + r * 1.3)], [0.12 * r] * 2, COCOA, 2, 4, (0, 1, 0)))
    for q, tone in ((1.0, "#ff9a2e"), (0.62, "#fff08a")):
        h.set(lathe([(0.0, 0.0), (0.62 * r * q, 0.55 * r), (0.50 * r * q, 1.25 * r), (0.0, 2.7 * r * (0.7 + 0.3 * q))], [tone] * 4, 7, kind="glow"), (0, tall + r * 0.9, 0.35 * r * (1 - q)))
    return h


def cupcake(r, paper, top, seed=1):
    h = lathe([(0.66 * r, 0.0), (0.92 * r, 0.95 * r)], lambda a, k: mix(paper, "#ffffff", 0.55 * (round(a / TAU * 16) % 2)), 16)
    return h.set(cream(0.98 * r, top, mix(top, "#a05a80", 0.25), 18, True), (0, 0.92 * r, 0))


def jelly(r, colour, tall=0.95):
    """A pudding of see-through jelly, painted with light: ribs like a little castle."""
    light, dark = mix(colour, "#ffffff", 0.62), mix(colour, "#5a1030", 0.28)
    p = [(0.98, 0.0), (1.02, 0.10), (0.94, 0.42), (0.82, 0.74), (0.62, 0.92), (0.40, 0.95), (0.30, 0.84), (0.0, 0.82)]
    return lathe([(q * r, z * tall * r) for q, z in p], lambda a, k: mix(dark, light, 0.10 + 0.075 * k + 0.45 * max(0.0, math.cos(10 * a)) ** 2), 40, lambda a, k: 1 + 0.055 * math.cos(10 * a) * (k < 6))


def shake(h, count, spot, colours=SPRINKLES, long=0.34, r=0.075, seed=3):
    """Sprinkles on something: spot(random) -> (place, normal) in Blender axes."""
    rnd = random.Random(seed)
    for k in range(count):
        p, n = spot(rnd)
        p, n = A(p, float), A(n, float) / np.linalg.norm(n)
        e = np.cross(n, (rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))
        e /= max(np.linalg.norm(e), 1e-6)
        h.pieces(rope([p - e * long / 2 + n * r * 0.5, p + e * long / 2 + n * r * 0.5], [r, r], colours[k % len(colours)], 2, 4, tuple(n)))
    return h


def doughnut(big, thick, icing=PINK, around=30, sprinkles=46, seed=2):
    """A ring that stands upright round (0, 0, 0): icing in front and behind (Y), dough at its edges."""
    v, c, f, m = [], [], [], 12
    for i in range(around):
        a = TAU * i / around
        for j in range(m):
            b = TAU * (j + 0.5) / m
            r = big + thick * math.cos(b)
            v.append((r * math.cos(a), thick * 0.92 * math.sin(b), r * math.sin(a)))
            edge = 0.42 + 0.13 * math.sin(a * 7 + 1) + 0.06 * math.sin(a * 13)
            c.append(mix(icing, "#ffffff", 0.30 * max(0, math.sin(a + b * 0.3))) if abs(math.sin(b)) > edge else mix("#e9b36c", "#c98440", 0.5 + 0.5 * math.cos(b)))
    for i in range(around):
        for j in range(m):
            p, q = (i + 1) % around, (j + 1) % m
            f.append((i * m + j, p * m + j, p * m + q, i * m + q))
    h = Heap().faces(v, f, A(c), "paint", shade=0.25)

    def spot(rnd):
        a, b = rnd.uniform(0, TAU), rnd.choice((-1, 1)) * rnd.uniform(0.85, 2.2)
        r = big + thick * math.cos(b)
        return (r * math.cos(a), thick * 0.92 * math.sin(b), r * math.sin(a)), (math.cos(b) * math.cos(a), math.sin(b), math.cos(b) * math.sin(a))
    return shake(h, sprinkles, spot, long=0.30 * thick, r=0.07 * thick, seed=seed)


# --- the road and its walls ---

def tar(track, ramp="#ff8fc0", tint="#73727c"):
    """Grey road as in the picture; ramps in pink."""
    def f(s, u, h):
        c = mix(tint, "#5f5e69", 0.5 + 0.5 * math.sin(s * 0.17 + math.sin(u * 0.6)))
        c = mix(c, "#8d8c96", 0.30 * max(0.0, math.sin(s * 0.043 + u * 0.21)))
        up = track.rise(s)
        return mix(c, ramp, 0.9 * float(smooth(0.0, 0.5, up))) if up > 0 else c
    return f


MARKS = [("edge", 0.42, 0.20, "#ffffff", 0, 0), ("mid", 0.0, 0.24, "#ffffff", 3, 4)]
CANES = ((RED, WHITE), (YELLOW, WHITE, BLUE, WHITE, PINK, WHITE))


def stretches(world, long, skip=(), skip_cut=()):
    """Every piece of a wall about long metres: (lane, side, from, to, number, does the wall begin here, does it end here)."""
    for track, side, gone in kit._walls(world, skip, skip_cut):
        spans = []
        if not track.closed:  # not into the other road
            gone = [(f - 1.3, t + 1.3) for f, t in gone]
        for a, b, k in kit._spans(track, long, ()):  # a piece next to an opening is cut where that begins
            for f, t in gone:
                if f <= a < t:
                    a = t
                if f < b <= t or a < f < b:
                    b = f
            if b - a > 0.4:
                spans.append((a, b, k))
        starts, ends = {round(a, 3) for a, _, _ in spans}, {round(b, 3) for _, b, _ in spans}
        for a, b, k in spans:
            yield track, side, a, b, k, *(round(s, 3) not in others and not (track.closed and (s < 0.1 or s > track.n - 0.1)) for s, others in ((a, ends), (b, starts)))


def cane_barrier(world, sets=CANES, long=2.7, skip=(), skip_cut=(), posts=None, change=11):
    """Thick sugar canes that lie along the road, stretch by stretch in other colours. posts: colour of wooden posts between them (a fence)."""
    for track, side, a, b, k, first, last in stretches(world, long, skip, skip_cut):
        colours = sets[(k // change) % len(sets)]
        v, f, c = [], [], []
        shape = ((0.02, -0.10), (0.00, 0.62), (0.30, 0.95), (0.78, 0.50))
        n = 3
        for i in range(-1, n + 2):
            for j, (q, y) in enumerate(shape):
                s = min(b, max(a, a + (b - a) * (i + 0.26 * j) / n))
                v.append(valley.P(track, s, side * (track.half(s) + 0.06 + q), y))
        w = len(shape)
        for i in range(n + 1):
            for j in range(w - 1):
                p = i * w + j
                q = (p, p + w, p + w + 1, p + 1)
                if np.linalg.norm(np.cross(A(v[q[1]]) - A(v[q[0]]), A(v[q[2]]) - A(v[q[0]]))) + np.linalg.norm(np.cross(A(v[q[2]]) - A(v[q[0]]), A(v[q[3]]) - A(v[q[0]]))) < 1e-4:
                    continue
                f.append(q if side > 0 else q[::-1])
                c.append(lin(colours[(k * n + i) % len(colours)]) * (0.86, 1.04, 0.95)[j])
        h = Heap().faces(v, f, A(c), "paint")
        for s, open_ in ((a, first), (b, last)):  # closed where the wall ends
            if open_:
                h.faces([valley.P(track, s, side * (track.half(s) + 0.06 + q), y) for q, y in shape], [tuple(range(w))], [lin(colours[0])] * w, "paint_both")
        if posts:
            x, y, z = track.at(a, side * (track.half(a) + 0.45))
            h.set(lathe([(0.24, -0.3), (0.24, 1.38), (0.0, 1.46)], [mix(posts, COCOA, 0.3), posts, "#d9985a"], 4), (x, y, z), track.yaw(a) + 0.785)
        e = [valley.P(track, s, side * (track.half(s) + 0.06 + q), y) for s in (a, b) for q, y in ((0.0, -0.1), (0.05, 0.8), (0.7, 0.8))]
        tone = sum(lin(q) for q in colours) / len(colours)
        simple = Heap().faces(e, [q if side > 0 else q[::-1] for q in ((0, 3, 4, 1), (1, 4, 5, 2))], [tone * 0.92] * 6)
        world.set(h, (0, 0, 0), s=track.on((a + b) / 2), low=simple)


# --- the island ---

def inside(track):
    """inside(x, z): does the lap run round this place?"""
    p = track.xz

    def f(x, z):
        a = np.arctan2(p[:, 1] - z, p[:, 0] - x)
        d = np.diff(np.append(a, a[0]))
        return abs(((d + math.pi) % TAU - math.pi).sum()) > 3.0
    return f


def shore(x, z):
    """How many metres behind the road the island ends: a wavy line."""
    a = math.atan2(z, x)
    return 27.0 + 4.0 * math.sin(a * 5 + 1.0) + 2.6 * math.sin(a * 11 + 2.0) + 1.4 * math.sin(a * 23)


def island(track, hills=0.8, steps=False):
    """height(x, z, gap, level) for kit.land(). steps: every place takes the height of the nearest road, so that walls of cake stand between the layers."""
    within = inside(track)
    low = np.flatnonzero(track._low())

    def f(x, z, gap, level):
        far = float(smooth(3, 14, gap))
        if steps:
            d = np.hypot(track.xz[low, 0] - x, track.xz[low, 1] - z)
            level = level * (1 - far) + far * float(track.y[low[int(d.argmin())]])
        y = level + hills * far * (0.7 * math.sin(x * 0.11 + 1) * math.cos(z * 0.13) + 0.5 * math.sin(x * 0.05 - z * 0.07))
        if gap < 14 or within(x, z):
            return y
        edge = shore(x, z)
        return y + (SEA - 4.0 - y) * float(smooth(edge, edge + 3.4, gap)) - 0.6 * float(smooth(edge - 5, edge, gap))
    return f


def icing(top, deep, side=(BISCUIT, CRUST), spots=None, bands=None):
    """colour(...) for kit.land(): icing on everything flat, biscuit (or the layers of a cake: bands) where it is steep."""
    def f(x, z, gap, y, n):
        c = mix(top, deep, 0.5 + 0.5 * math.sin(x * 0.09 + 1.6 * math.sin(z * 0.06)) * math.cos(z * 0.08))
        c = mix(c, "#ffffff", 0.35 * max(0.0, math.sin(x * 0.16 + z * 0.13)) ** 2)
        if spots:
            c = spots(x, z, gap, c)
        if n[1] < 0.80 or y < SEA + 1.0:
            wall = lin(bands[int(math.floor(y / 1.25)) % len(bands)]) if bands else mix(side[0], side[1], 0.5 + 0.5 * math.sin(y * 1.4 + x * 0.3))
            c = mix(c, wall, float(smooth(0.86, 0.70, n[1])) if y > SEA + 1 else 1.0)
        return c * (0.84 + 0.16 * n[1])
    return f


def sea(world, wide=430.0, middle=(0, 0)):
    v, c, f, n = [], [], [], 28
    for k, r in enumerate((40.0, 130.0, 240.0, wide)):
        for i in range(n):
            v.append((middle[0] + r * math.cos(TAU * i / n), SEA, middle[1] + r * math.sin(TAU * i / n)))
            c.append(mix("#5cc8ea", "#a8e8f4", k / 3))
    f = [tuple(range(n))] + [((k * n + i), k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(3) for i in range(n)]
    world.moving("Sea", [kit.upward(kit.raw(v, f, c, "ice"))], (middle[0], SEA, middle[1]))


def floats(world, colours=(WHITE, "#ffe0ee")):
    """Marshmallows and floes in the sea, small islands behind them."""
    rnd = random.Random(5)
    far = Heap()
    for k in range(18):
        a = TAU * (k + rnd.uniform(-0.3, 0.3)) / 18
        r = rnd.uniform(205, 290)
        x, z = r * math.cos(a), r * math.sin(a)
        if k % 3:
            far.set(marshmallow(rnd.uniform(3, 6), colours[k % 2], 9), (x, SEA - 2, z), a, tilt=rnd.uniform(-0.3, 0.3))
        else:
            q = rnd.uniform(14, 24)
            far.set(lathe([(q * 0.92, 0.0), (q, 4.0), (q * 0.96, 6.0), (q * 0.5, 7.5), (0.0, 8.5)], [CRUST, BISCUIT, colours[1], WHITE, WHITE], 14, lambda e, j: 1 + 0.08 * math.sin(5 * e + j)), (x, SEA - 2, z))
            for j in range(3):
                e = TAU * j / 3 + k
                far.set(lolly(4.0 + j, 13 + 3 * j, LOLLIES[(k + j) % 6], 6, True), (x + 6 * math.cos(e), SEA + 4, z + 6 * math.sin(e)), rnd.uniform(-0.5, 0.5) + math.atan2(-x, -z) + math.pi)
    far.paint(lambda v, n, c: c * 0.66 + lin("#cfeef8") * 0.34)
    for parts in far.parts.values():
        world.shine.parts.setdefault("glow", []).extend(parts)


def clouds(world, colours=("#ffd9ec", "#ffffff", "#e2dcff", "#d4f0ff")):
    """Clouds of cotton candy, all round."""
    rnd = random.Random(9)
    h = Heap()
    for k in range(15):
        a, up = TAU * (k + rnd.uniform(-0.3, 0.3)) / 15, rnd.uniform(62, 150)
        x, z, col = 370 * math.sin(a), 370 * math.cos(a), colours[k % len(colours)]
        for j in range(5):
            q = rnd.uniform(12, 20) * (1.0 - 0.16 * abs(j - 2))
            t = (j - 2) * 17
            b = ball((x + t * math.cos(a), -(z - t * math.sin(a)), up + rnd.uniform(-3, 4)), (q, q, q * 0.62), col, None, 8, 5)
            b.shade = 0.90 + 0.10 * np.clip(b.n[:, 2:] + 0.3, 0, 1) * np.ones(3)
            h.pieces(b, kind="glow")
    world.distance(h)


def horizon(world, hills=("#ffc6e0", "#f7b6dc"), low="#fff0f6", high="#6cc6f0"):
    def sky(a, up):
        c = mix(low, "#c4ecfa", float(smooth(0.02, 0.22, up)))
        return mix(c, high, float(smooth(0.14, 0.75, up)))
    world.far = [kit.dome(sky, 430.0, 32, rows=(-0.12, 0.0, 0.05, 0.12, 0.22, 0.4, 0.75, 1.57)),
                 kit.ridge(385, lambda a: 30 + 13 * math.sin(a * 5 + 2) + 8 * math.sin(a * 11), lambda a, v: mix(hills[1], "#ffffff", 0.75 * v), 1, count_=72)]
    clouds(world)
    floats(world)


def numbers(seats, dust="#ffe0ee", **more):
    """The json of a world of sweets."""
    out = {"seats": seats, "fans": 0.10, "fan_size": 1.3, "sky": {"top": "#6cc6f0", "horizon": "#fff0f6", "ground": "#ffd0e4"}, "sun": {"color": "#fff4e2", "energy": 0.80, "yaw": -0.6, "pitch": -0.88},
           "ambient": {"color": "#f0e6f6", "energy": 0.66}, "fog": {"color": "#e8f2fb", "density": 0.26, "begin": 90, "end": 430}, "dust": dust,
           "sea": {"deep": "#4fbfe6", "shallow": "#a4e8f2", "foam": "#ffffff"}}
    out.update(more)
    return out


def sprinkles(world, level, count, dry=lambda x, z: True, colours=SPRINKLES, seed=6, far=13.0, long=(1.0, 1.7)):
    """Coloured sprinkles on the icing: flat, they cost next to nothing."""
    rnd, track, done = random.Random(seed), world.track, 0
    for _ in range(count * 6):
        if done >= count:
            break
        s, side = rnd.uniform(0, track.n), rnd.choice((-1, 1))
        x, z = track.beside(s, side, rnd.uniform(1.6, far))
        if track.gap(x, z) < 1.5 or not dry(x, z):
            continue
        a, l, w = rnd.uniform(0, TAU), rnd.uniform(*long) / 2, 0.2
        e, n = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        pts = [(x + e[0] * p + n[0] * q, z + e[1] * p + n[1] * q) for p, q in ((-l, -w), (-l - 0.12, 0), (-l, w), (l, w), (l + 0.12, 0), (l, -w))]
        ys = [level(*p) for p in pts]
        if max(ys) - min(ys) > 0.5:
            continue
        world.floor([(p[0], y + 0.07, p[1]) for p, y in zip(pts, ys)], [tuple(range(6))], [colours[done % len(colours)]] * 6)
        done += 1


# --- people ---

def stand(world, s, side, seats, wide=9.0, out=3.4, rows=3, bench=(BISCUIT, "#d99c58"), top_=(WHITE, PINK), pole=(RED, WHITE)):
    """Benches of biscuit with icing, sugar canes and little flags. Fills seats, returns the clear place."""
    track = world.track
    x, z = track.beside(s, side, out)
    turn, y = track.yaw(s, side), track.at(s)[1] - 0.1
    h, low = Heap(), Heap()
    for r in range(rows):
        top, depth = 0.75 + 0.8 * r, 1.55 * r
        h.set(boxy((wide, 1.5, top + 0.5), (0, depth, (top - 0.62) / 2 - 0.1), bench[r % 2], 0.10))
        h.set(boxy((wide + 0.2, 1.62, 0.24), (0, depth, top - 0.18), top_[r % 2], 0.10))
        low.set(boxy((wide, 1.5, top + 0.5), (0, depth, (top - 0.2) / 2 - 0.1), bench[0], 0.01))
        n = int((wide - 0.6) / 1.25)
        for i in range(n):
            a = (i - (n - 1) / 2) * 1.25 + 0.3 * (r % 2)
            px, pz = x + a * math.cos(turn) - depth * math.sin(turn), z - a * math.sin(turn) - depth * math.cos(turn)
            seats.append([round(px, 2), round(y + top + 0.02, 2), round(pz, 2), round(turn, 3)])
    back = 1.55 * rows + 0.1
    for e in (-1, 1):
        h.set(cane(0.22, 5.4, pole, 0.7, 7), (e * (wide / 2 + 0.5), -0.6, -back))
    v, c, f = [], [], []
    for i in range(9):
        a0, a1 = (-wide / 2 - 0.4 + (wide + 0.8) * q / 9 for q in (i + 0.1, i + 0.9))
        hang = [4.6 - 0.8 * (1 - (q / (wide / 2 + 0.4)) ** 2) for q in (a0, a1)]
        v += [(a0, back, hang[0]), (a1, back, hang[1]), ((a0 + a1) / 2, back, sum(hang) / 2 - 1.0)]
        c += [lin(SPRINKLES[i % 4])] * 3
        f.append((i * 3, i * 3 + 1, i * 3 + 2))
    h.faces(v, f, A(c), "paint_both")
    world.set(h, (x, y, z), turn, s=s, low=low)
    mx, mz = track.beside(s, side, out + 2.5)
    return (mx, mz, wide / 2 + 1.6)


# --- everything beside the road ---

def scatter(world, clear, level, what, count, near, far, size, seed, dry=lambda x, z, r: True, sides=(-1, 1), apart=1.5, sink=0.06, low=None, turned=None):
    """what = heaps of size 1, low = simple ones (None: the same, False: nothing)."""
    rnd = random.Random(seed)
    for x, z, r in kit.places(world, count, near, far, size, seed, sides, clear=clear, apart=apart):
        if not dry(x, z, r):
            continue
        k = rnd.randrange(len(what))
        turn = rnd.uniform(0, TAU)
        if turned is not None:  # looks at those who drive by
            s, side = world.track.near(x, z)
            turn = world.track.yaw(s, side) + side * 0.6 + rnd.uniform(-turned, turned)
        world.set(what[k], (x, level(x, z) - sink * r, z), turn, r, low=low and low[k])
        clear.append((x, z, r * 0.8))


# --- the last lap ---

def lollies_late(world, name, s, side, out, level, size=1.0):
    """Three huge glowing lollipops that grow out of the icing."""
    x, z = world.track.beside(s, side, out)
    h = Heap()
    for k, (dx, dz, q) in enumerate(((0, 0, 1.2), (4.0, 1.4, 0.9), (-3.9, 1.0, 1.0))):
        h.set(lolly(2.3, 6.6 + 0.8 * (k % 2), LOLLIES[(k * 2 + 1) % 6], 8, False, "glow"), (dx, 0, -dz), 0.2 * (1 - k), q)
    node(name, Heap().set(h, size=size), (x, level(x, z) - 0.1, z), None, world.track.yaw(s, side) + side * 0.85)
    return (x, z, 6.0 * size)


def balloons_late(world, name, places, colours=(RED, YELLOW, BLUE, GREEN, PINK, VIOLET)):
    """Big glowing balloons on strings: places = [(x, y, z, size)]."""
    x, y, z = places[0][:3]
    from kart_soft import empty
    home = empty(name, (x, y, z))
    for g in range(2):
        h = Heap()
        for k, (a, b, c, size) in enumerate(places):
            if k % 2 != g:
                continue
            col = colours[k % len(colours)]
            p = (a - x, -(c - z), b - y)
            one = ball(p, (size, size, size * 1.18), col, None, 12, 8)
            one.shade = 0.82 + 0.18 * np.clip(one.n[:, 2:] + 0.4, 0, 1) * np.ones(3)
            h.pieces(one, ball((p[0] - size * 0.35, p[1] - size * 0.62, p[2] + size * 0.62), (size * 0.2,) * 3, "#ffffff", None, 6, 4), rope([(p[0], p[1], p[2] - size * 1.1), (p[0] + 0.3, p[1], p[2] - size * 2.6)], [0.05, 0.05], "#fff6d8", 2, 3), kind="glow")
        if h.parts:
            node("Bob%s%d" % (name, g), h, (0, 0, 0), home)


def airship(world, points, speed=5.0):
    """Cupcakes that float round the island below balloons."""
    for k in range(2):
        h = Heap().set(cupcake(2.0, (BLUE, PINK)[k], (PINK, YELLOW)[k]), (0, -6.2, 0))
        for i in range(3):
            a = TAU * i / 3
            p = (1.6 * math.cos(a), 1.6 * math.sin(a), 3.4 + 0.7 * i)
            h.pieces(ball(p, (1.7, 1.7, 2.0), (RED, YELLOW, GREEN, VIOLET, ORANGE, BLUE)[i + 3 * k], None, 12, 8), rope([(0, 0, -3.4), (p[0], p[1], p[2] - 1.9)], [0.06, 0.06], "#ffffff", 2, 3))
        node("DriveCake%d" % k, h)
    long = sum(math.dist(a, b) for a, b in zip(points, points[1:] + points[:1]))
    return {"Cake": {"points": points, "speed": speed, "gap": long / 2}}
