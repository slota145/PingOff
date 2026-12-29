"""What the three worlds under the sea share (kart_reef.py, kart_wreck.py, kart_atlantis.py; docs/references/kart_tracks_sea.jpg): corals, sponges, kelp, shells, clams with pearls, fish,
jellyfish, chests, walls with shells on them, the islands at the bottom of the sea, light that falls from above, stands and what pops up on the last lap.
Heaps as in kart_soft.py: Z up, front -Y, foot at 0."""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kart_road as kit  # noqa: E402
import kart_sweets as sweet  # noqa: E402
import kart_valley as valley  # noqa: E402
from kart_movers import boxy  # noqa: E402
from kart_soft import A, TAU, Heap, ball, curve, empty, lathe, lin, lump, mix, node, rope, smooth  # noqa: E402

TEAL, DEEP, STONE, DARK, SAND = "#6fd0b0", "#48b09c", "#5e9aa2", "#356a78", "#f0d8a4"
CORAL, PINK, VIOLET, YELLOW, ORANGE, BLUE = "#f4746c", "#f07ab0", "#a678dc", "#f4c84a", "#f59a4a", "#58c4d4"
PEARL, SHELL, GOLD, WOOD, PLANK = "#fff4f0", "#f6cfc4", "#ffcb3c", "#8a5a34", "#a8733f"
SEA = sweet.SEA


# --- what grows ---

def branches(r, colour, seed=1, low=False):
    """A coral like a little tree with fingers."""
    rnd, h = random.Random(seed), Heap()
    light, dark = mix(colour, "#ffffff", 0.40), mix(colour, "#5a2a68", 0.28)
    n = 3 if low else 5
    for k in range(n):
        a = TAU * k / n + rnd.uniform(-0.3, 0.3)
        lean = 0.0 if k == 0 else rnd.uniform(0.45, 0.75)
        d = A((math.cos(a) * lean, 0.75 * math.sin(a) * lean, 0))
        tall = r * (2.0 if k == 0 else rnd.uniform(1.35, 1.8))
        p = [A((0, 0, -0.1 * r)), d * r * 0.55 + A((0, 0, 0.45 * tall)), d * r * 1.15 + A((0, 0, tall))]
        h.pieces(rope(p, [0.20 * r, 0.15 * r, 0.09 * r], mix(dark, colour, 0.7), 3, 4 if low else 5, (0.2, 1, 0)))
        if low:
            continue
        h.pieces(ball(p[2], (0.13 * r,) * 3, light, None, 5, 4))
        for j in range(2):
            t = 0.45 + 0.28 * j
            at = p[1] * (1 - (t - 0.3)) + p[2] * (t - 0.3)
            e = a + (1.2 if j else -1.2) + rnd.uniform(-0.3, 0.3)
            tip = at + A((math.cos(e) * 0.45, 0.35 * math.sin(e), 0.52)) * r * (1 - 0.2 * j)
            h.pieces(rope([at, tip], [0.11 * r, 0.075 * r], colour, 2, 4, (0.2, 1, 0)), ball(tip, (0.11 * r,) * 3, light, None, 5, 3))
    return h


def sponges(r, colour, seed=1, low=False):
    """Yellow pipes, dark inside."""
    rnd, h = random.Random(seed), Heap()
    n = 3 if low else 5
    for k in range(n):
        a = TAU * k / n + 0.4
        q, tall = (0.0, 1.6) if k == 0 else (rnd.uniform(0.42, 0.62), rnd.uniform(0.8, 1.35))
        w = rnd.uniform(0.26, 0.34)
        h.set(lathe([(0.75 * w * r, -0.1 * r), (0.8 * w * r, tall * 0.5 * r), (1.15 * w * r, tall * r), (0.85 * w * r, tall * 1.02 * r), (0.55 * w * r, tall * 0.75 * r)],
                    [mix(colour, "#a05020", 0.45), colour, mix(colour, "#ffffff", 0.35), mix(colour, "#ffffff", 0.35), mix(colour, "#5a2a10", 0.7)], 5 if low else 8),
              (q * r * math.cos(a), 0, -q * r * math.sin(a)), tilt=0.25 * math.sin(a) * (q > 0), roll=-0.25 * math.cos(a) * (q > 0))
    return h


def brain(r, colour, seed=1, low=False):
    """A round coral full of knobs."""
    light, dark = mix(colour, "#ffffff", 0.42), mix(colour, "#5a2a68", 0.30)
    h = lathe([(0.82 * r, -0.15 * r), (1.0 * r, 0.3 * r), (0.82 * r, 0.82 * r), (0.42 * r, 1.12 * r), (0, 1.18 * r)], [dark, mix(dark, colour, 0.6), colour, light, light], 6 if low else 9)
    if not low:
        for k in range(16):
            a, z = k * 2.4, 0.10 + 1.0 * (k / 16)
            q = float(np.interp(z, (0.0, 0.3, 0.82, 1.12), (0.92, 0.98, 0.80, 0.40)))
            h.pieces(ball((q * r * math.cos(a), q * r * math.sin(a), z * r), (0.22 * r,) * 3, mix(colour, light, 0.35 + 0.5 * z), None, 5, 3))
    return h


def fan(r, colour, low=False):
    """A flat fan of coral, upright."""
    n = 5 if low else 11
    v, c = [(0, 0, 0)], [mix(colour, "#5a2a68", 0.4)]
    for i in range(n):
        a = math.pi * (0.08 + 0.84 * i / (n - 1))
        q = r * (1.55 + 0.22 * (i % 2) + 0.25 * math.sin(a * 2))
        v.append((q * math.cos(a), 0.12 * r * math.sin(i * 2.0), q * math.sin(a)))
        c.append(mix(colour, "#ffffff", 0.45 if i % 2 else 0.1))
    h = Heap().faces(v, [(0, i, i + 1) for i in range(1, n)], c, "paint_both")
    return h.pieces(rope([(0, 0, -0.2 * r), (0, 0, 0.35 * r)], [0.14 * r, 0.1 * r], mix(colour, "#5a2a68", 0.4), 2, 4, (0, 1, 0)))


def anemone(r, colour, low=False):
    light = mix(colour, "#ffffff", 0.55)
    h = lathe([(0.75 * r, -0.1 * r), (0.62 * r, 0.45 * r), (0.8 * r, 0.72 * r), (0.0, 0.8 * r)], [mix(colour, "#6a2a58", 0.4), colour, colour, mix(colour, "#6a2a58", 0.3)], 6 if low else 9)
    n = 7 if low else 15
    v, f, c = [], [], []
    for k in range(n):
        a, q = k * 2.4, 0.25 + 0.6 * math.sqrt(k / n)
        d, e = A((math.cos(a), math.sin(a), 0)), A((-math.sin(a), math.cos(a), 0))
        root = d * q * 0.8 * r + A((0, 0, 0.70 * r))
        b = len(v)
        v += [root + e * 0.13 * r, root - e * 0.13 * r, root + d * 0.12 * r, root + d * (0.2 + 0.75 * q) * r + A((0, 0, (0.95 - 0.45 * q) * r))]
        c += [mix(colour, "#ffffff", 0.1)] * 3 + [light]
        f += [(b, b + 1, b + 3), (b + 1, b + 2, b + 3), (b + 2, b, b + 3)]
    return h.faces(v, f, c, "paint_both")


def kelp(tall, seed=1, low=False, colour="#4fb04a", light="#a6e05a", wide=0.95):
    """One long plant with leaves, it waves to the side."""
    rnd = random.Random(seed)
    own, sway = rnd.uniform(0, TAU), 0.055 * tall
    way = lambda z: A((sway * math.sin(z * 0.55 + own) * z / tall, sway * 0.6 * math.cos(z * 0.45 + own) * z / tall, z))  # noqa: E731
    dark = mix(colour, "#1f6a58", 0.5)
    h = Heap()
    n = 3 if low else 5
    h.pieces(rope([way(tall * k / n) - A((0, 0, 0.2 * (k == 0))) for k in range(n + 1)], [0.17, 0.07], dark, n + 1, 3, (0, 1, 0)))
    m = max(3, round(tall / (1.5 if low else 0.62)))
    v, f, c = [], [], []
    for k in range(m):
        z = tall * (k + 0.6) / m
        a = own + k * 2.5
        q = wide * (1.15 - 0.55 * z / tall) * (1.5 if low else 1.0)
        p, d, e = way(z), A((math.cos(a), math.sin(a), 0)), A((-math.sin(a), math.cos(a), 0))
        b = len(v)
        v += [p, p + d * 0.5 * q + e * 0.30 * q + A((0, 0, 0.45 * q)), p + d * 0.90 * q + A((0, 0, 1.55 * q)), p + d * 0.5 * q - e * 0.30 * q + A((0, 0, 0.45 * q))]
        tone = mix(colour, light, 0.25 + 0.6 * z / tall)
        c += [dark, tone, light, mix(tone, dark, 0.25)]
        f.append((b, b + 1, b + 2, b + 3))
    return h.faces(v, f, c, "paint_both")


def weeds(r, seed=1, colour="#3fae7c", light="#a4ec8a", blades=6):
    """A tuft of soft grass."""
    rnd = random.Random(seed)
    v, f, c = [], [], []
    for k in range(blades):
        a = TAU * k / blades + rnd.uniform(-0.4, 0.4)
        d, e, t = A((math.cos(a), math.sin(a), 0)), A((-math.sin(a), math.cos(a), 0)), rnd.uniform(0.9, 1.7) * r
        b = len(v)
        v += [d * 0.12 * r + e * 0.12 * r, d * 0.12 * r - e * 0.12 * r, d * 0.45 * r + e * 0.10 * r + A((0, 0, 0.55 * t)), d * 0.45 * r - e * 0.10 * r + A((0, 0, 0.55 * t)), d * 0.35 * r + A((0, 0, t))]
        c += [mix(colour, "#1f6a58", 0.4)] * 2 + [colour] * 2 + [lin(light)]
        f += [(b, b + 1, b + 3, b + 2), (b + 2, b + 3, b + 4)]
    return Heap().faces(v, f, c, "paint_both")


def rock(r, seed=1, low=False, light="#8fc0c4", dark="#46707e"):
    return lump((r, r * 0.9, r * 0.75), light, dark, seed, 6 if low else 9, 3 if low else 5, 0.16, low=-0.3)


# --- shells ---

def scallop(r, colour, ribs=7, thick=0.22, inside=None):
    """Half a shell that stands on its hinge, hollow to the front (-Y): 14 triangles for a small one."""
    v, c = [(0, 0.0, 0)], [mix(colour, "#8a4a68", 0.35)]
    n = ribs * 2 + 1
    for ring_, q in enumerate((0.62, 1.0)):
        for i in range(n):
            a = math.pi * (0.02 + 0.96 * i / (n - 1))
            up = q * r * (1.0 + (0.07 if i % 2 else -0.03) * q)
            v.append((up * math.cos(a) * 1.05, (thick * (1.6 if ring_ == 0 else 0.6) + 0.04 * (i % 2)) * r, up * math.sin(a) + 0.12 * r))
            c.append(mix(colour, "#ffffff", (0.55 if i % 2 else 0.12) + 0.15 * ring_))
    f = [(0, i, i + 1) for i in range(1, n)] + [(i, n + i, n + i + 1, i + 1) for i in range(1, n)]
    h = Heap().faces(v, f, c, "paint_both", shade=0.25)
    if inside:
        w = [(x, y - 0.05 * r, z) for x, y, z in v]
        h.faces(w, [q[::-1] for q in f], [mix(colour, inside, 0.15 if k == 0 else (0.95 if k % n % 2 else 0.30) - 0.12 * (k > n)) for k in range(len(v))], "paint", shade=0.2)
    return h


def button(r, colour, dark):
    """The small shell on the walls: a fan of 6 triangles, one side."""
    v = [(0, 0, 0)] + [(r * math.cos(a) * (1.06 if i % 2 else 0.96), -0.16 * r * math.sin(a), r * math.sin(a) * (1.06 if i % 2 else 0.96)) for i, a in enumerate(np.linspace(0.05, math.pi - 0.05, 8))]
    return Heap().faces(v, [(0, i, i + 1) for i in range(1, 8)], [lin(dark)] + [mix(colour, "#ffffff", 0.6 if i % 2 else 0.05) for i in range(8)], "paint_both")


def clam(r, colour="#b48ae0", low=False):
    """A great clam, open, with a glowing pearl; it looks to the front."""
    h = Heap()
    n = 7 if low else 15
    for up in (0, 1):
        v, c = [], []
        for q, deep in ((0.05, 0.10), (0.6, 0.42), (1.0, 0.10)):
            for i in range(n):
                a = math.pi * (0.03 + 0.94 * i / (n - 1))
                w = q * r * (1 + (0.06 if i % 2 else -0.05) * q)
                x, y, z = w * math.cos(a) * 1.15, -w * math.sin(a), (0.10 + 0.10 * (i % 2)) * r * q if q == 1.0 else 0.0
                z = z - deep * r
                if up:  # the lid: turned open round the hinge
                    z = -z
                    y, z = y * math.cos(1.0) + z * math.sin(1.0), -y * math.sin(1.0) + z * math.cos(1.0)
                v.append((x, y + 0.45 * r, z + 0.48 * r))
                c.append(mix(colour, "#ffffff", 0.55 * (i % 2) + 0.15 * q))
        f = [(k * n + i, k * n + i + 1, (k + 1) * n + i + 1, (k + 1) * n + i) for k in range(2) for i in range(n - 1)]
        h.faces(v, f, c, "paint_both", shade=0.25)
        m = A(v).reshape(3, n, 3).copy()
        m[:, :, 2] += (-0.07 if up else 0.07) * r
        m[:, :, 1] -= (0.05 if up else 0.0) * r
        m[2] = m[2] * 0.9 + m[1] * 0.1
        h.faces(m.reshape(-1, 3), f, [mix("#f4887a", "#ffd0c4", k / 2) for k in range(3) for _ in range(n)], "paint_both")
    k = (7, 5) if low else (12, 8)
    h.pieces(ball((0, -0.02 * r, 0.52 * r), (0.27 * r,) * 3, "#fff6e8", None, *k), ball((-0.09 * r, -0.2 * r, 0.64 * r), (0.07 * r,) * 3, "#ffffff", None, 5, 3), kind="glow")
    return h


def spire(r, tall, colour=SHELL, turns=6, around=12, light=PEARL):
    """The top of a sea snail: rings that get smaller."""
    p, c = [], []
    for k in range(turns):
        q0, q1 = (1 - k / turns) ** 0.85, (1 - (k + 1) / turns) ** 0.85 if k < turns - 1 else 0.10
        z0, z1 = tall * (k / turns) ** 0.9, tall * ((k + 1) / turns) ** 0.9
        p += [(r * q0 * 0.92, z0), (r * q0 * 1.04, z0 + 0.3 * (z1 - z0)), (r * (q0 + q1) / 2 * 1.02, z0 + 0.78 * (z1 - z0))]
        c += [mix(colour, "#b07a90", 0.35), mix(colour, light, 0.45), lin(light)]
    p.append((0.0, tall * 1.04))
    c.append(lin(light))
    return lathe(p, c, around, lambda a, k: 1 + 0.03 * math.sin(a + k * 1.1))


def conch(r, colour="#f0c39a", low=False):
    """A snail shell that lies on its side."""
    h = Heap().set(spire(0.8 * r, 1.9 * r, colour, 4 if low else 5, 6 if low else 10), (0, 0.7 * r, 0), 0.0, 1.0, None, 0.0, -1.35)
    return h.pieces(ball((-0.25 * r, -0.12 * r, 0.62 * r), (0.55 * r, 0.62 * r, 0.62 * r), mix(colour, PEARL, 0.4), None, 7 if low else 10, 6), ball((-0.42 * r, -0.42 * r, 0.52 * r), (0.34 * r, 0.36 * r, 0.40 * r), "#f49a8c", None, 7, 5))


def nautilus(r, colour="#f3d2a8", low=False):
    """A round snail shell, upright: a spiral."""
    n, m = (20, 5) if low else (26, 7)
    v, f, c = [], [], []
    for i in range(n + 1):
        t = i / n
        a = 2.3 * TAU * t
        big, thick = 0.62 * r * (1 - t) ** 0.8, 0.40 * r * (1 - 0.86 * t)
        for j in range(m):
            b = TAU * j / m
            q = big + thick * math.cos(b)
            v.append((q * math.cos(a), thick * 0.95 * math.sin(b), r + q * math.sin(a)))
            c.append(mix(colour, "#b9785a", 0.65 if i % 4 == 0 else 0.0) if math.cos(b) > -0.5 else mix(colour, "#ffffff", 0.3))
    for i in range(n):
        for j in range(m):
            k = (j + 1) % m
            f.append((i * m + j, (i + 1) * m + j, (i + 1) * m + k, i * m + k))
    return Heap().faces(v, f, c, "paint_both", shade=0.3).faces(v[:m], [tuple(range(m))], ["#a8564e"] * m, "paint_both")


def starfish(r, colour=ORANGE):
    """Lying on the ground."""
    v, f, c = [(0, 0, 0.24 * r)], [], [mix(colour, "#ffffff", 0.35)]
    for i in range(10):
        a, q = TAU * i / 10, r if i % 2 == 0 else 0.42 * r
        v.append((q * math.cos(a), q * math.sin(a), 0.05 * r if i % 2 else 0.10 * r))
        c.append(mix(colour, "#ffffff", 0.25) if i % 2 == 0 else mix(colour, "#8a2a38", 0.2))
        f.append((0, i + 1, (i + 1) % 10 + 1))
    return Heap().faces(v, f, c, "paint_both", shade=0.2)


# --- who lives here ---

def fish(r, colour, stripe="#ffffff", bands=2, low=False, fin=None):
    """r = half as long as its body; it swims to the front (-Y)."""
    n, m = (6, 4) if low else (9, 7)
    paints = [(lambda p, k=k: np.abs(p[:, 1] - (0.38 - 0.62 * k) * -r * 1.0) - 0.13 * r, stripe) for k in range(bands)]
    b = ball((0, 0, 0), (0.34 * r, r, 0.62 * r), colour, None, m, n, paints if not low else ())
    h = Heap().pieces(b)
    fin = fin or mix(colour, "#ffffff", 0.35)
    v = [(0, 0.8 * r, 0), (0, 1.65 * r, 0.62 * r), (0, 1.38 * r, 0), (0, 1.65 * r, -0.62 * r), (0, -0.25 * r, 0.52 * r), (0, 0.45 * r, 0.95 * r), (0, 0.72 * r, 0.38 * r), (0, 0.05 * r, -0.5 * r), (0, 0.55 * r, -0.86 * r), (0, 0.65 * r, -0.36 * r)]
    h.faces(v, [(0, 1, 2), (0, 2, 3), (4, 5, 6), (7, 8, 9)], [fin] * 10, "paint_both")
    if not low:
        for s in (-1, 1):
            h.pieces(ball((s * 0.235 * r, -0.62 * r, 0.14 * r), (0.11 * r, 0.15 * r, 0.16 * r), "#ffffff", None, 7, 5), ball((s * 0.305 * r, -0.68 * r, 0.14 * r), (0.06 * r, 0.09 * r, 0.10 * r), "#1f2a44", None, 6, 4))
            h.faces([(s * 0.30 * r, -0.1 * r, -0.08 * r), (s * 0.72 * r, 0.28 * r, 0.10 * r), (s * 0.62 * r, 0.36 * r, -0.28 * r)], [(0, 1, 2)], [fin] * 3, "paint_both")
    return h


FISH = (("#ff9a3c", "#ffffff"), ("#ffd84a", "#3a4a7a"), ("#4f9cf0", "#ffe27a"), ("#f0689a", "#ffffff"), ("#6fd6c0", "#ffffff"))


def jellyfish(r, colour="#f08af0", low=False):
    """Glowing; hangs with its middle at 0."""
    light = mix(colour, "#ffffff", 0.6)
    h = lathe([(0.80 * r, 0.02 * r), (1.0 * r, 0.10 * r), (0.96 * r, 0.42 * r), (0.70 * r, 0.80 * r), (0.32 * r, 0.98 * r), (0, 1.0 * r)],
              lambda a, k: mix(mix(colour, "#7a3fd0", 0.18), light, 0.15 + 0.13 * k + 0.25 * max(0.0, math.cos(4 * a))), 8 if low else 16, lambda a, k: 1 + (0.06 * math.cos(8 * a) if k < 2 else 0), "glow_both", 1.0)
    v, f, c = [], [], []
    n = 4 if low else 8
    for k in range(n):
        a = TAU * k / n
        x, y = 0.62 * r * math.cos(a), 0.62 * r * math.sin(a)
        long = r * (1.6 + 0.6 * math.sin(k * 2.4))
        b = len(v)
        m = 2 if low else 5
        for i in range(m + 1):
            t = i / m
            w, q = 0.11 * r * (1 - 0.8 * t), 0.16 * r * math.sin(t * 6 + k)
            v += [(x + q - w * math.sin(a), y + q * 0.5 + w * math.cos(a), 0.1 * r - long * t), (x + q + w * math.sin(a), y + q * 0.5 - w * math.cos(a), 0.1 * r - long * t)]
            c += [mix(colour, "#ffffff", 0.2 + 0.5 * t)] * 2
        f += [(b + 2 * i, b + 2 * i + 1, b + 2 * i + 3, b + 2 * i + 2) for i in range(m)]
    return h.faces(v, f, c, "glow_both")


# --- treasure ---

def coins(r, tall=0.55, seed=1, low=False, gems=True):
    """A hill of gold with coins and gems on it."""
    rnd = random.Random(seed)
    h = lathe([(1.0 * r, -0.1 * r), (0.86 * r, 0.22 * tall * r), (0.55 * r, 0.62 * tall * r), (0.25 * r, 0.92 * tall * r), (0, tall * r)], ["#d99a24", "#f0b52e", GOLD, "#ffdf6a", "#ffe98a"], 7 if low else 14, lambda a, k: 1 + 0.10 * math.sin(3 * a + k))
    if low:
        return h
    for k in range(20):
        a, q = k * 2.4, math.sqrt((k + 0.5) / 20)
        z = tall * r * float(np.interp(q, (0, 0.25, 0.55, 0.86, 1.0), (1.0, 0.92, 0.62, 0.22, 0.0)))
        w = 0.13 * r
        one = Heap().faces([(w * math.cos(TAU * i / 7), w * math.sin(TAU * i / 7), 0.05 * r) for i in range(7)], [tuple(range(7))], [("#fff0a0", "#ffd84a", "#f5b52a")[k % 3]] * 7, "paint_both")
        h.set(one, (q * r * math.cos(a), z, q * r * math.sin(a)), rnd.uniform(0, TAU), tilt=rnd.uniform(-0.7, 0.7), roll=rnd.uniform(-0.7, 0.7))
        if gems and k % 4 == 1:
            h.set(gem(0.13 * r, ("#ff5a8a", "#5ad0ff", "#8af08a", "#c08aff")[k // 4 % 4]), (q * r * math.cos(a), z + 0.05 * r, -q * r * math.sin(a)), k)
    return h


def gem(r, colour):
    light = mix(colour, "#ffffff", 0.6)
    v = [(0, 0, -0.9 * r)] + [(r * math.cos(TAU * i / 6), r * math.sin(TAU * i / 6), 0.1 * r) for i in range(6)] + [(0, 0, 0.75 * r)]
    c = [mix(colour, "#20205a", 0.2)] + [lin(colour) if i % 2 else light for i in range(6)] + [light]
    return Heap().faces(v, [(0, (i + 1) % 6 + 1, i + 1) for i in range(6)] + [(7, i + 1, (i + 1) % 6 + 1) for i in range(6)], c, "glow")


def chest(r, low=False):
    """Open and full to the brim; r = half as wide."""
    w, d, t = r, 0.66 * r, 0.95 * r
    h = Heap().set(boxy((2 * w, 2 * d, t), (0, 0, t / 2), PLANK, 0.03 * r))
    lid = Heap()
    n = 3 if low else 6
    v, f, c = [], [], []
    for i in range(n + 1):
        a = math.pi * i / n
        for x in (-w, w):
            v.append((x, -d * math.cos(a), 0.62 * r * math.sin(a)))
            c.append(mix(PLANK, "#6a4022", 0.35 * (i % 2)))
    f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)] + [tuple(range(0, 2 * n + 2, 2)), tuple(range(1, 2 * n + 3, 2))]
    lid.faces(v, f, c, "paint_both", shade=0.25)
    if low:
        for x in (-0.9 * w, 0, 0.9 * w):
            h.set(boxy((0.2 * r, 2.1 * d, 1.03 * t), (x, 0, t / 2), "#e8b23a", 0.01))
    else:
        for x in (-0.9 * w, 0, 0.9 * w):
            p = [(x, -1.03 * d * math.cos(math.pi * i / 6), 0.65 * r * math.sin(math.pi * i / 6)) for i in range(7)]
            lid.pieces(rope(p, [0.07 * r], "#e8b23a", 7, 4, (1, 0, 0)))
            h.set(boxy((0.16 * r, 2.08 * d, 1.03 * t), (x, 0, t / 2), "#e8b23a", 0.02 * r))
        for z in (0.06 * t, 0.94 * t):
            h.set(boxy((2.06 * w, 2.08 * d, 0.12 * r), (0, 0, z), "#d99c2e", 0.02 * r))
        h.set(boxy((0.38 * r, 0.1 * r, 0.42 * r), (0, -1.05 * d, 0.76 * t), GOLD, 0.03 * r))
    back = Heap().set(lid, (0, 0, d))  # hinge at 0
    h.set(back, (0, t, -d), tilt=-1.2)
    return h.set(coins(0.92 * r, 0.62, 3, low), (0, 0.88 * t, 0), 0.0, (1, 0.68, 1))


# --- the road and its walls ---

def sand(track, ramp="#ffb24a"):
    """The bright path of sand, darker towards its edges, with soft lines."""
    def f(s, u, h):
        c = mix("#fbe4b8", "#f2cf98", 0.5 + 0.5 * math.sin(s * 0.13 + math.sin(u * 0.5)))
        c = mix(c, "#fff4da", 0.55 * float(smooth(0.86, 1.0, math.sin(u * 1.9 + 0.8 * math.sin(s * 0.06)))))
        c = mix(c, "#d8ae70", 0.45 * float(smooth(0.72, 1.0, abs(u) / h)))
        up = track.rise(s)
        return mix(c, ramp, 0.85 * float(smooth(0.0, 0.5, up))) if up > 0 else c
    return f


MARKS = [("edge", 0.50, 0.22, "#fff8e4", 0, 0)]
SHELLS = ((PINK, "#a8406a"), (YELLOW, "#a8702a"), (VIOLET, "#5a3a98"), ("#7fdce0", "#2f7a94"), (CORAL, "#982f3a"))


def shell_barrier(world, stone=("#9fd0cc", "#e6dcc4"), long=2.7, skip=(), skip_cut=(), lit=True):
    """Low walls of smooth stone; a coloured shell sits on every piece and looks at the road, a pearl of light on every sixth."""
    for track, side, a, b, k, first, last in sweet.stretches(world, long, skip, skip_cut):
        shape = ((0.02, -0.10), (0.02, 0.62), (0.22, 0.82), (0.74, 0.62))
        w, tone = len(shape), mix(stone[0], stone[1], 0.35 + 0.35 * (k % 2))
        v = [valley.P(track, s, side * (track.half(s) + 0.06 + q), y) for s in (a, b) for q, y in shape]
        f = [(j, w + j, w + j + 1, j + 1) for j in range(w - 1)]
        light = (0.80, 1.0, 1.08, 0.86)
        h = Heap().faces(v, f if side > 0 else [q[::-1] for q in f], A([tone * light[j % w] for j in range(2 * w)]), "paint")
        simple = Heap().set(h)
        for s, open_ in ((a, first), (b, last)):
            if open_:
                h.faces([valley.P(track, s, side * (track.half(s) + 0.06 + q), y) for q, y in shape], [tuple(range(w))], [tone] * w, "paint_both")
        if b - a > 1.6:
            m = (a + b) / 2
            x, y, z = track.at(m, side * (track.half(m) + 0.20), 0.52)
            colour, dark = SHELLS[(k // 7 + k % 2) % 5]
            way = track.way(m)
            turn = math.atan2(-way[1] * side, way[0] * side) + math.pi  # its front (-Y in Blender) looks at the road
            h.set(button(0.62, colour, dark), (x, y, z), turn, tilt=0.0)
            simple.set(Heap().faces([(-0.6, 0, 0), (0.6, 0, 0), (0, 0, 0.72)], [(0, 1, 2)], [mix(colour, "#ffffff", 0.25)] * 3, "paint_both"), (x, y, z), turn)
        if lit and k % 6 == 0:
            x, y, z = track.at(a, side * (track.half(a) + 0.48), 0.92)
            h.pieces(ball((x, -z, y), (0.27,) * 3, "#fffbe6", None, 5, 3), kind="glow")
        world.set(h, (0, 0, 0), s=track.on((a + b) / 2), low=simple)


# --- the sea ---

def ground(top=TEAL, deep=DEEP, side=(STONE, DARK), spots=None, bands=None):
    """colour(...) for kit.land(): soft weeds on everything flat, stone where it is steep."""
    plain = sweet.icing(top, deep, side, spots, bands)

    def f(x, z, gap, y, n):
        c = plain(x, z, gap, y, n)
        k = max(0.0, math.sin(x * 0.42 + 2.2 * math.sin(z * 0.23)) * math.sin(z * 0.47 + 1.8 * math.sin(x * 0.19)))
        return mix(c, "#f2fff0", 0.16 * float(smooth(0.35, 0.8, k))) if n[1] > 0.8 else c  # light that dances on the ground
    return f


def shafts(world, places, seed=2):
    """Light that falls down through the water: see-through (Glass*, kart_world.gd)."""
    rnd = random.Random(seed)
    v, f, c = [], [], []
    for x, z in places:
        a = rnd.uniform(0, math.pi)
        wide, down, up = rnd.uniform(8, 14), -4.0, 62.0
        lean = (rnd.uniform(-14, -6), rnd.uniform(4, 12))
        for q in (0, math.pi / 2):
            e = (math.cos(a + q), math.sin(a + q))
            b = len(v)
            for y, w, tone in ((up, wide * 0.45, "#e8ffff"), (up * 0.45, wide * 0.8, "#7fd4e4"), (down + 3, wide * 1.2, "#48b8cc")):
                t = (y - down) / (up - down)
                for s in (-1, 1):
                    v.append((x + lean[0] * t + s * w * e[0], y, z + lean[1] * t + s * w * e[1]))
                    c.append(lin(tone))
            f += [(b, b + 1, b + 3, b + 2), (b + 2, b + 3, b + 5, b + 4)]
    from stadium_snow import raw
    part = raw(v, f + [q[::-1] for q in f], c, "glow")
    part.name = part.data.name = "GlassLight"


def horizon(world):
    """Blue all round, bright above, where the sun shines through the waves; hills of rock and forests of kelp far away."""
    def sky(a, up):
        c = mix("#2f9cc4", "#48c0da", float(smooth(-0.05, 0.16, up)))
        c = mix(c, "#8ce8ee", float(smooth(0.12, 0.50, up)))
        wave = math.sin(a * 9 + up * 14) * math.sin(a * 5 - up * 23)
        c = mix(c, "#d8fbff", float(smooth(0.32, 0.95, up)) * (0.72 + 0.28 * wave))
        ray = max(0.0, math.sin(a * 7 + 1.0)) ** 6 + 0.6 * max(0.0, math.sin(a * 11 + 2.2)) ** 8
        return mix(c, "#c8f8fb", 0.55 * ray * float(smooth(0.03, 0.34, up)))
    world.far = [kit.dome(sky, 430.0, 72, rows=(-0.12, 0.0, 0.06, 0.13, 0.22, 0.33, 0.46, 0.62, 0.8, 1.0, 1.2, 1.4, 1.57)),
                 kit.ridge(385, lambda a: 34 + 17 * math.sin(a * 5 + 2) + 11 * math.sin(a * 11), lambda a, v: mix("#1f78a4", "#3fa8c8", v), 1, count_=72),
                 kit.ridge(330, lambda a: 14 + 12 * math.sin(a * 7 + 1) + 8 * math.sin(a * 13), lambda a, v: mix("#23859f", "#4fb8bc", v), 2, count_=72)]
    rnd, far = random.Random(5), Heap()
    for k in range(26):
        a = TAU * (k + rnd.uniform(-0.3, 0.3)) / 26
        r = rnd.uniform(262, 320)
        x, z = r * math.cos(a), r * math.sin(a)
        if k % 2:
            for j in range(4):
                far.set(kelp(rnd.uniform(16, 32), k * 4 + j, True, wide=5.0), (x + rnd.uniform(-9, 9), SEA - 3, z + rnd.uniform(-9, 9)))
        else:
            q = rnd.uniform(9, 20)
            far.set(rock(q, k, True), (x, SEA - 3, z), a)
            far.set(branches(q * 0.55, (CORAL, VIOLET, YELLOW, PINK)[k // 2 % 4], k, True), (x, SEA - 3 + q * 0.62, z), math.atan2(-x, -z))
    far.paint(lambda v, n, c: c * 0.42 + lin("#3fb0cc") * 0.58)
    for parts in far.parts.values():
        world.shine.parts.setdefault("glow", []).extend(parts)


def numbers(seats, dust="#f0dcae", **more):
    """The json of a world under the sea; bubbles: the game lets them rise round the player."""
    out = {"seats": seats, "fans": 0.10, "fan_size": 1.3, "sky": {"top": "#c8f6fa", "horizon": "#3fb4d2", "ground": "#2f8cb0"}, "sun": {"color": "#fff1dc", "energy": 0.74, "yaw": -0.5, "pitch": -1.05},
           "ambient": {"color": "#d6e4f4", "energy": 0.64}, "fog": {"color": "#46b4d0", "density": 0.55, "begin": 60, "end": 360}, "dust": dust, "bubbles": 1,
           "sea": {"deep": "#2f94b4", "shallow": "#58bccc", "foam": "#a8ecf0"}}
    out.update(more)
    return out


def shoal(name, colour, stripe, count=4, r=0.75, seed=1):
    """A few fish that swim together: one node DriveX."""
    rnd = random.Random(seed)
    h = Heap()
    for k in range(count):
        h.set(fish(r * rnd.uniform(0.75, 1.15), colour, stripe), (rnd.uniform(-2.2, 2.2), rnd.uniform(-1.3, 1.3), 2.0 * (k - count / 2)), rnd.uniform(-0.15, 0.15))
    # a convoy looks along +Z of the game, a heap looks to its front
    node(name, h)


def shoals(world, loops, speed=5.5):
    """loops = [points of a closed path]: three shoals on each. Returns the paths for the json."""
    out = {}
    for k, points in enumerate(loops):
        name = "Fish%s" % "ABCDEF"[k]
        for i in range(3):
            colour, stripe = FISH[(k * 2 + i) % 5]
            shoal("Drive%s%d" % (name, i), colour, stripe, 5, 0.8, k * 3 + i)
        long = sum(math.dist(a, b) for a, b in zip(points, points[1:] + points[:1]))
        out[name] = {"points": [[round(q, 2) for q in p] for p in points], "speed": speed + k, "gap": long / 3}
    return out


def ray(size=1.0):
    """The great manta: wings that curve up, a long tail. Its middle at 0, it swims to the front."""
    n, m = 12, 6
    v, c, f = [], [], []
    for up in (1, -1):
        for i in range(n + 1):
            x = -1 + 2 * i / n
            k = abs(x)
            a, b = -1.0 + 0.95 * k ** 1.5, 0.95 - 0.55 * k ** 0.7  # its front and its back edge
            if k > 0.99:
                a, b = 0.15, 0.55
            for j in range(m + 1):
                t = j / m
                thick = 0.34 * (1 - k ** 1.4) * math.sin(math.pi * (0.06 + 0.88 * t)) ** 0.8
                v.append((x * 2.3, a + (b - a) * t, up * thick + 0.42 * k ** 2))
                spot = math.sin(x * 19) * math.sin(t * 17) > 0.72
                c.append(mix("#41608a", "#8fb4d8", 0.6 if spot else 0.12 + 0.2 * k) if up > 0 else mix("#eef6fa", "#b9d0e2", 0.6 * k))
    w = m + 1
    for q in (0, 1):
        o = q * (n + 1) * w
        for i in range(n):
            for j in range(m):
                e = (o + i * w + j, o + (i + 1) * w + j, o + (i + 1) * w + j + 1, o + i * w + j + 1)
                f.append(e if q == 0 else e[::-1])
    h = Heap().faces(v, f, c, "paint", shade=0.25)
    h.pieces(rope([(0, 0.85, 0.05), (0.1, 1.8, 0.12), (0.0, 2.9, 0.30)], [0.10, 0.05, 0.02], "#41608a", 5, 5, (0, 0, 1)))
    for s in (-1, 1):
        h.pieces(rope([(s * 0.36, -0.86, -0.02), (s * 0.40, -1.14, -0.08), (s * 0.30, -1.34, -0.12)], [0.12, 0.10, 0.05], "#4f709c", 4, 6, (0, 0, 1)))
        h.pieces(ball((s * 0.50, -0.80, 0.10), (0.10, 0.12, 0.13), "#ffffff", None, 8, 6), ball((s * 0.55, -0.88, 0.10), (0.06, 0.07, 0.085), "#1b2440", None, 7, 5))
    return Heap().set(h, size=size)


def whale(size=1.0):
    """The friendly whale of the sea game with all its parts in one piece; it swims to the front."""
    import sea_creatures
    parts, own, _ = sea_creatures.whale()
    h = Heap()
    for heap, _ in parts.values():
        h.set(heap)
    return Heap().set(h, size=size * own)


# --- beside the road ---

def stand(world, s, side, seats):
    return sweet.stand(world, s, side, seats, bench=("#d8c49a", "#c4ab7c"), top_=("#fff0e4", "#f4a8b8"), pole=("#c98a4a", "#f2dcae"))


def garden(world, clear, level, dry=lambda x, z, r=0.0: True, much=1.0, seed=20, kelps=True, tones=(CORAL, PINK, VIOLET, YELLOW, ORANGE, BLUE)):
    """Everything that grows, all over the island."""
    def pairs(make, count, *args):
        return [(make(1, tones[k % len(tones)], *args), make(1, tones[k % len(tones)], *args, low=True)) for k in range(count)]
    if kelps:
        tall = [(kelp(q, k), kelp(q, k, True)) for k, q in enumerate((3.4, 4.2, 5.0, 3.8))]
        sweet.scatter(world, clear, level, [q[0] for q in tall], int(80 * much), 7, 21, (1.0, 1.9), seed, dry, apart=0.8, low=[q[1] for q in tall])
    b = [(branches(1, tones[k % len(tones)], k), branches(1, tones[k % len(tones)], k, True)) for k in range(6)]
    sweet.scatter(world, clear, level, [q[0] for q in b], int(60 * much), 3.0, 17, (1.2, 2.5), seed + 1, dry, low=[q[1] for q in b])
    t = [(sponges(1, c, k), sponges(1, c, k, True)) for k, c in enumerate((YELLOW, ORANGE, VIOLET))]
    sweet.scatter(world, clear, level, [q[0] for q in t], int(26 * much), 3.0, 15, (1.2, 2.2), seed + 2, dry, low=[q[1] for q in t])
    d = [(brain(1, tones[k], k), brain(1, tones[k], k, True)) for k in range(len(tones))]
    sweet.scatter(world, clear, level, [q[0] for q in d], int(44 * much), 2.4, 15, (0.8, 1.7), seed + 3, dry, low=[q[1] for q in d])
    a = [(anemone(1, c), anemone(1, c, True)) for c in ("#f07ab0", "#c08af0", "#ff9a8a")]
    sweet.scatter(world, clear, level, [q[0] for q in a], int(34 * much), 2.2, 13, (0.7, 1.4), seed + 4, dry, low=[q[1] for q in a])
    e = [(fan(1, c), fan(1, c, True)) for c in (VIOLET, CORAL, YELLOW)]
    sweet.scatter(world, clear, level, [q[0] for q in e], int(30 * much), 3.0, 16, (1.0, 1.9), seed + 5, dry, low=[q[1] for q in e], turned=0.4)
    r = [(rock(1, k), rock(1, k, True)) for k in range(3)]
    sweet.scatter(world, clear, level, [q[0] for q in r], int(50 * much), 2.4, 18, (0.6, 1.8), seed + 6, dry, low=[q[1] for q in r], sink=0.2)
    w = [weeds(1, k) for k in range(4)]
    sweet.scatter(world, clear, level, w, int(130 * much), 1.8, 15, (0.6, 1.2), seed + 7, dry, low=False)
    s = [starfish(1, c) for c in (ORANGE, CORAL, PINK)]
    sweet.scatter(world, clear, level, s, int(34 * much), 1.9, 9, (0.6, 1.0), seed + 8, dry, low=False, sink=0.0)
    f = [scallop(1, c, 4) for c in ("#ffc2b4", "#fff0dc")]
    sweet.scatter(world, clear, level, f, int(30 * much), 2.0, 11, (0.5, 0.8), seed + 9, dry, low=False)


def pillar(tall, seed=1, low=False, top=TEAL):
    """A tower of rock with flat steps, weeds on them and corals on its head."""
    rnd, h = random.Random(seed), Heap()
    z, r, x, y = 0.0, 0.30 * tall, 0.0, 0.0
    for k in range(4):
        up = tall * (0.36, 0.28, 0.21, 0.15)[k]
        h.set(lathe([(1.02 * r, -0.12 * up), (0.94 * r, 0.45 * up), (1.05 * r, 0.86 * up), (0.92 * r, up), (0, 1.03 * up)], [mix(DARK, STONE, 0.4), mix(STONE, "#8fc4c4", 0.3), mix(STONE, top, 0.5), lin(top), mix(top, "#ffffff", 0.15)], 7 if low else 10,
                    lambda a, j, k=k: 1 + 0.10 * math.sin(3 * a + k * 2 + seed) + 0.05 * math.sin(7 * a)), (x, z, -y))
        z += up * 0.97
        if not low:
            for j in range(3):
                a = rnd.uniform(0, TAU)
                make = (branches, brain, fan)[(j + k + seed) % 3]
                q = 0.075 * tall * rnd.uniform(0.7, 1.2)
                h.set(make(1, (CORAL, PINK, VIOLET, YELLOW, ORANGE)[(j * 2 + k + seed) % 5], low=k > 0 or j > 0), (x + 0.82 * r * math.cos(a), z - 0.02 * up, -(y + 0.82 * r * math.sin(a))), a, q)
        x, y, r = x + rnd.uniform(-0.18, 0.18) * r, y + rnd.uniform(-0.18, 0.18) * r, r * rnd.uniform(0.66, 0.78)
    return h.set(branches(1, (PINK, ORANGE, VIOLET)[seed % 3], seed, True), (x, z - 0.1, -y), 0.4, 0.13 * tall)


def pillars(world, clear, level, count, dry, seed=3):
    """Towers of rock near the edge of the island: something tall to look at. Fills clear."""
    ready = [(pillar(1.0 * q, k), pillar(1.0 * q, k, True)) for k, q in enumerate((11, 15, 9, 18))]
    for k, (x, z, r) in enumerate(kit.places(world, count, 13, 24, (4.0, 5.0), seed, clear=clear, apart=2.2)):
        if dry(x, z, 5) and sweet.shore(x, z) - 5 > world.track.gap(x, z):
            world.set(ready[k % 4][0], (x, level(x, z) - 0.4, z), k * 1.3, low=ready[k % 4][1])
            clear.append((x, z, 5.5))


def grains(world, level, count, dry=lambda x, z: True):
    """Pebbles, bits of shell and spots of light."""
    sweet.sprinkles(world, level, count, dry, ("#a8ecd0", "#3f9c8c", "#f4e4b4", "#8fe0c4", "#e8b0b4", "#58b8a4"), long=(0.6, 1.5))


# --- the last lap ---

def corals_late(world, name, s, side, out, level, size=1.0):
    """Huge glowing corals that shoot out of the ground."""
    x, z = world.track.beside(s, side, out)
    h = Heap()
    for k, (dx, dz, q) in enumerate(((0, 0, 3.6), (4.2, 1.2, 2.6), (-4.0, 1.4, 2.9))):
        one = branches(1, ("#ff7ac0", "#7af0f0", "#ffd85a")[k], k + 3)
        h.set(glowing(one), (dx, 0, -dz), 0.3 * k, q)
    node(name, Heap().set(h, size=size), (x, level(x, z) - 0.1, z), None, world.track.yaw(s, side) + side * 0.6)
    return (x, z, 6.0 * size)


def glowing(heap):
    """The same, but it shines by itself."""
    out = Heap()
    out.parts = {"glow": [p for parts in heap.parts.values() for p in parts]}
    return out


def jellies_late(name, places, colours=("#ff8af0", "#7ae8ff", "#ffe07a", "#b49aff")):
    """Glowing jellyfish that come from everywhere: places = [(x, y, z, size)]."""
    x, y, z = places[0][:3]
    home = empty(name, (x, y, z))
    for g in range(2):
        h = Heap()
        for k, (a, b, c, size) in enumerate(places):
            if k % 2 == g:
                h.set(jellyfish(size, colours[k % 4]), (a - x, b - y, c - z), k)
        if h.parts:
            node("Bob%s%d" % (name, g), h, (0, 0, 0), home)


# --- how a world is put together ---

class Main:
    """Builds along the main road with the pieces of kart_ways.py: they only ask for p()."""
    def __init__(self, track):
        self.track = track

    def p(self, s, u, up=0.0):
        x, y, z = self.track.at(s, u, up)
        return x, -z, y


def hoop(world, s, r=8.4, colour="#5fe0ff", base=3.4, thick=0.42):
    """A big ring of water that shines, over the main road."""
    import kart_ways as ways
    on, h = Main(world.track), Heap()
    ways.ring(on, h, s, r, thick, colour, base, 30, 6)
    ways.ring(on, h, s + 0.6, r + 0.7, 0.16, "#e0ffff", base, 24, 3)
    for i in range(12):
        a = TAU * i / 12 + s
        if math.sin(a) > -0.25:
            q = 0.18 + 0.2 * (i * 0.37 % 1)
            h.pieces(ball(on.p(s + 1.6 * math.sin(i * 2.7), -math.cos(a) * (r + 1.5), base + math.sin(a) * (r + 1.5)), (q,) * 3, "#c8f8ff", None, 5, 3), kind="glow")
    world.set(h, (0, 0, 0), s=s, hush=True, low=ways.ring(on, Heap(), s, r, thick, colour, base, 14, 3))


def coral_arch(world, s, colour, seed=1, r=11.0, tall=0.92):
    """A thick coral that grew over the road from both sides."""
    on, h, low, rnd = Main(world.track), Heap(), Heap(), random.Random(seed)
    light = mix(colour, "#ffffff", 0.4)
    for side in (-1, 1):
        p = [on.p(s + 0.8 * math.sin(a * 3 + seed), -side * math.cos(a) * r, -1.0 + math.sin(a) * r * tall) for a in np.linspace(0, 0.53 * math.pi, 8)]
        w = [1.25, 1.1, 0.95, 0.85, 0.75, 0.62, 0.5, 0.3]
        h.pieces(rope(p, w, mix(colour, "#5a2a68", 0.12), 14, 8, (1, 0.2, 0)))
        low.pieces(rope(p, w, colour, 6, 4, (1, 0.2, 0)))
        for i in range(1, 8):  # its twigs point away from the road
            a = 0.53 * math.pi * i / 7.5
            root = A(p[i - 1]) * 0.4 + A(p[i]) * 0.6
            out = A(on.p(s, -side * math.cos(a) * (r + 4), -1.0 + math.sin(a) * (r + 4) * tall)) - A(on.p(s, -side * math.cos(a) * r, -1.0 + math.sin(a) * r * tall))
            out /= np.linalg.norm(out)
            along = A(on.p(s + 1, 0, 0)) - A(on.p(s, 0, 0))
            for j in range(2):
                d = out + along * rnd.uniform(-0.8, 0.8) + A((0, 0, 0.25))
                tip = root + d * rnd.uniform(1.5, 2.8)
                h.pieces(rope([root, (root + tip) / 2 + A((0, 0, 0.1)), tip], [0.42, 0.34, 0.26], colour, 3, 5, (0.3, 1, 0.2)), ball(tip, (0.36,) * 3, light, None, 6, 4))
    world.set(h, (0, 0, 0), s=s, hush=True, low=low)
    out = []
    for side in (-1, 1):
        x, _, z = world.track.at(s, side * r)
        out.append((x, z, 2.2))
    return out


def basin(lines):
    """pool(x, z): metres to the shore of the deep places, negative in them. lines = [[(x, z, half its width), ...]]."""
    def pool(x, z):
        best = 1e9
        for line in lines:
            for (ax, az, aw), (bx, bz, bw) in zip(line, line[1:] or line):
                dx, dz = bx - ax, bz - az
                t = min(1.0, max(0.0, ((x - ax) * dx + (z - az) * dz) / max(dx * dx + dz * dz, 1e-6)))
                best = min(best, math.hypot(x - ax - dx * t, z - az - dz * t) - aw - (bw - aw) * t)
        return best + 1.6 * math.sin(x * 0.17) * math.cos(z * 0.19) + 0.8 * math.sin(x * 0.4 + z * 0.3)
    return pool


def sunk(track, pool, hills=0.8, steps=False):
    """The height of an island with those deep places in it."""
    plain = sweet.island(track, hills, steps)

    def f(x, z, gap, level):
        bank = max(float(smooth(-2.4, 1.0, pool(x, z))), 1 - float(smooth(3.0, 7.0, gap)))
        return (SEA - 3.0) * (1 - bank) + plain(x, z, gap, level) * bank
    return f


def bubbles(world, places, seed=4):
    """Strings of bubbles that hang in the water (they shine a little)."""
    rnd, h = random.Random(seed), Heap()
    for x, y, z in places:
        for k in range(6):
            r = rnd.uniform(0.16, 0.55)
            at = (x + rnd.uniform(-1.2, 1.2), -(z + rnd.uniform(-1.2, 1.2)), y + 1.2 + k * 1.7 + rnd.uniform(-0.4, 0.4))
            h.pieces(ball(at, (r,) * 3, "#8fe4f0", None, 6, 4), kind="glow")
    world.distance(h)


def finish(world, ground_, level, colours, seats, clear, dry, bounds, spacing, paths, own, cut, stone=("#9fd0cc", "#e6dcc4"), much=1.0, tones=(CORAL, PINK, VIOLET, YELLOW, ORANGE, BLUE), arrows="#f0568a", seed=20, kelps=True, wedge="#c9a468", light=(), step=3.5, pebbles=700, **more):
    """The road, its walls, the land, everything that grows; then it is saved."""
    track = world.track
    tar = sand(track)
    kit.road(world, tar, MARKS, columns=12, step=3.0, shoulder="#b08a5a", sides=("#ff7f9a", "#fff2c0", "#5fc8e8"), lip="#ffffff", arrows="#ffffff",
             cut_colour=valley.cut_paint(track, cut, lambda s, u, h, edge=1.0: tar(s, u, h)), cut_marks=[], wedge=wedge)
    shell_barrier(world, stone)
    valley.chevrons(world, "#fff8ea", arrows)
    valley.fork(world, level)
    kit.land(world, ground_, colours, bounds, spacing=spacing, step=step)
    sweet.sea(world)
    pillars(world, clear, level, 16, dry, seed)
    garden(world, clear, level, dry, much, seed, kelps, tones)
    grains(world, level, pebbles, lambda x, z: dry(x, z, 0.0))
    rnd = random.Random(seed)
    bubbles(world, [(x, level(x, z), z) for x, z in (track.beside(rnd.uniform(0, track.n), rnd.choice((-1, 1)), rnd.uniform(5, 14)) for _ in range(16)) if track.gap(x, z) > 3])
    shafts(world, [(x, z) for x, z in light if track.gap(x, z) > 22])
    horizon(world)
    world.save(numbers(seats, paths=paths, **more))
