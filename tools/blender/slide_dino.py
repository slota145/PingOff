"""The valley of the dinosaurs on the belly slide (assets/models/slide/dino.glb, docs/references/slide_worlds.jpg on the left and slide_world_things.jpg,
the first column); scripts/world/slide/dino.gd puts the things along the track. The animals and plants come from the kart world (kart_beasts.py,
kart_dino.py), here with fewer triangles. The penguin slides towards +Y and sees the front (-Y). tools/blender/build.sh slide_dino.py"""
import math
import os
import random
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kart_beasts as beasts  # noqa: E402
import kart_dino  # noqa: E402
import shapes  # noqa: E402
import slide_paint  # noqa: E402
from kart_beasts import BONE, body_, eyes, far, smile  # noqa: E402
from kart_soft import A, TAU, Heap, ball, cone, ell, lin, lump, melt, mix, node, one_kind, rope, smooth  # noqa: E402

ROCK, ROCK_DARK = "#b9aea2", "#7d736e"


def ship(name, heap, glow=()):
    """One object: everything painted is one material, what glows another."""
    whole = Heap()
    for kind, parts in heap.parts.items():
        whole.parts.setdefault("glow_both" if kind.startswith("glow") else "paint_both", []).extend(parts)
    return node(name, whole)


def at(heap, *others):
    for one, place, turn, size, *more in others:
        heap.set(one, place, turn, size, tilt=more[0] if more else 0.0, roll=more[1] if len(more) > 1 else 0.0)
    return heap


def stone(seed, size):
    return beasts.rock(seed, size, True, 7, 3)


# --- the animals ---

def animals():
    body, neck = beasts.long_neck()
    ship("Long", far_half(beasts.long_neck, 0))
    ship("LongNeck", neck)
    ship("LongBlue", far_half(beasts.long_neck, 0, "#4fbcae", "#f6e9b0", "#2f8f8c"))
    ship("LongNeckBlue", beasts.long_neck("#4fbcae", "#f6e9b0", "#2f8f8c")[1])
    ship("Trike", beasts.trike("#f08a3c", "#ffe2b0", "#ffc04a"))
    ship("Stego", beasts.stego("#6fa8e8", "#e2f0ff", "#f7c948"))
    fly, right, left = beasts.flyer()
    ship("Flyer", fly)
    ship("WingR", right)
    ship("WingL", left)


def far_half(make, which, *args):
    return far(make, *args)[which]


def shell(low, high, seed=3):
    """A piece of an egg between two heights, with a jagged edge."""
    whole = beasts.egg("#fff3dc", ["#c9c07a", "#a9b86a"], seed)
    for kind, parts in whole.parts.items():
        for i, (v, t, n, c) in enumerate(parts):
            m = v[t].mean(1)
            jag = 0.05 * np.sign(np.sin(np.arctan2(m[:, 1], m[:, 0]) * 7))
            keep = (m[:, 2] > low + jag) & (m[:, 2] < high + jag)
            parts[i] = (v, t[keep], n[keep], c[keep])
    return whole


def hatchling(feet):
    """The green baby; feet = the whole one that can hop away, else only what looks out of the egg. About 1.2 high."""
    parts = [ell((0, 0.02, 0.46), (0.26, 0.26, 0.30)), ell((0, -0.03, 0.92), (0.25, 0.24, 0.22)), ell((0, -0.22, 0.85), (0.19, 0.18, 0.13))]
    if feet:
        parts += [ell((s * 0.16, -0.04, 0.12), (0.11, 0.17, 0.12)) for s in (-1, 1)] + [cone((0, 0.2, 0.32), (0, 0.62, 0.16), 0.16, 0.04)]
    f = melt(0.09, *parts)
    h = Heap().pieces(body_(f, (-0.5, -0.6, -0.05), (0.5, 0.75, 1.25), 0.045, 420, "#63bd4e", [(lambda p: np.maximum(p[:, 1] + 0.12, p[:, 2] - 0.74) + 0.8 * np.abs(p[:, 0]) - 0.1, "#f2f0a8")]), field=f,
                      soft=[((s * 0.22, -0.24, 0.83), (0.06, 0.07, 0.05), "#ff9d8a") for s in (-1, 1)])
    eyes(f, 0.165, -0.19, 0.99, 0.085, h, "#5a3a28")
    smile(f, [(0.0, -0.41, 0.80), (0.09, -0.38, 0.79), (0.17, -0.30, 0.80), (0.20, -0.18, 0.84)], h, 0.018)
    for s in (-1, 1):  # little hands
        h.pieces(ball((s * 0.24, -0.26, 0.56), (0.08, 0.10, 0.07), "#7fd062", None, 6, 4))
    for k in range(5):  # a comb down the back
        z = 1.12 - 0.17 * k
        h.pieces(ball((0, 0.20 + 0.05 * (k > 0), z), (0.03, 0.09, 0.09), "#2f8f3c", None, 5, 3))
    return h


def babies():
    h = Heap()
    h.set(shell(-1, 0.56), size=(1.55, 1.55, 1.40))
    h.set(hatchling(False), (0, 0.24, 0.0), 0, 1.12)
    h.set(shell(0.68, 2, 4), (0.05, 0.52, -0.10), 0.3, (1.42, 1.42, 1.30), tilt=-0.18, roll=0.12)
    h.set(beasts.fern(2, 0.55, 7, 2), (0, 0.0, 0))
    for k in range(9):  # the nest of twigs
        a = TAU * k / 9
        h.pieces(rope([(0.62 * math.cos(a), 0.62 * math.sin(a), 0.06), (0.72 * math.cos(a + 0.5), 0.72 * math.sin(a + 0.5), 0.17), (0.62 * math.cos(a + 1.0), 0.62 * math.sin(a + 1.0), 0.06)], [0.06, 0.075, 0.05], ("#8a5f38", "#a87a4a")[k % 2], 4, 4))
    ship("Snowman", h)
    ship("Hatchling", hatchling(True))
    h = Heap()
    for k, (x, z, size, colors) in enumerate(((-0.75, 0, 1.5, ["#c9c07a"]), (0.6, 0.35, 1.25, ["#f07a4a"]), (0.1, -0.75, 1.0, ["#9a7be0"]))):
        h.set(far(beasts.egg, ("#fff3dc", "#fff1cf", "#f3f0ff")[k], colors, k + 3), (x, 0.05, z), 0.3 * k, size, roll=0.12 * (k - 1))
    for k in range(14):
        a = TAU * k / 14
        h.pieces(rope([(1.55 * math.cos(a), 1.35 * math.sin(a), 0.05), (1.7 * math.cos(a + 0.35), 1.5 * math.sin(a + 0.35), 0.34), (1.5 * math.cos(a + 0.7), 1.3 * math.sin(a + 0.7), 0.1)], [0.12, 0.16, 0.10], ("#8a5f38", "#b08450")[k % 2], 4, 4))
    ship("Nest", h)


# --- plants, stones, bones ---

def green():
    ship("Palm", beasts.palm(1, 5.6, 8, 3, True))
    ship("PalmLow", beasts.palm(5, 3.6, 7, 3, True))
    ship("Fern", beasts.fern(3, 1.5, 7, 3))
    ship("Broad", beasts.broad(2, 1.7, 6))
    h = beasts.bush(2)
    h.set(beasts.flower(1, "#ff7fb4", 0.7), (1.5, 0, 0.7), 0, 1.3)
    h.set(beasts.flower(2, "#ffd84a", 0.6), (-1.3, 0, 0.9), 1, 1.2)
    ship("Bush", h)
    ship("Mushrooms", at(Heap(), (beasts.mushroom(), (0, 0, 0), 0, 1.7), (beasts.mushroom(1, "#ffb02e"), (0.9, 0, 0.3), 1, 1.1), (beasts.mushroom(), (-0.65, 0, 0.55), 2, 0.8)))
    ship("Rocks", at(Heap(), (stone(1, (1.0, 0.85, 0.8)), (0, 0, 0), 0, 1), (stone(2, (0.55, 0.5, 0.45)), (1.05, 0, 0.35), 1, 1), (beasts.fern(5, 0.8, 5, 2), (-0.95, 0, 0.35), 0, 1)))


def bony():
    h = Heap().set(beasts.bone((-0.95, 0.2, 0.28), (0.95, -0.25, 0.28), 0.15)).set(beasts.bone((-0.7, -0.6, 0.15), (0.75, 0.55, 0.52), 0.14))
    ship("Bones", h)
    h = Heap().set(far(beasts.skull), (0, 0.05, 0), 0, 1.35)
    h.set(beasts.fern(4, 0.9, 5, 2), (1.0, 0, -0.5))
    ship("Skull", h)
    # ribs beside the way, 3 m high
    h = Heap()
    for k in range(4):
        y, size = (k - 1.5) * 1.05, (0.85, 1.0, 1.0, 0.8)[k]
        for s in (-1, 1):
            h.pieces(rope([(s * 1.15 * size, y, -0.2), (s * 1.45 * size, y, 1.2 * size), (s * 0.95 * size, y, 2.4 * size), (s * 0.1, y, 2.75 * size)], [0.11, 0.15, 0.15, 0.12], BONE, 5, 5))
        h.set(far(beasts.vertebra, 0.30, 0.3), (0, 2.75 * size, -y))
    ship("Ribs", h)
    # one pair of ribs over the whole way: the feet 5.2 m from the middle, 8 m high
    h = Heap()
    for s in (-1, 1):
        h.pieces(rope([(s * 5.2, 0, -0.8), (s * 5.9, 0, 2.6), (s * 5.2, 0, 5.6), (s * 3.0, 0, 7.6), (s * 0.4, 0, 8.1)], [0.30, 0.40, 0.42, 0.36, 0.30], BONE, 8, 7))
    h.set(beasts.vertebra(0.72, 0.9, 7), (0, 8.2, 0))
    ship("Rib", h)
    h = Heap().set(far(beasts.skull), (0, 0, 0), 0, 3.0)
    ship("GreatSkull", h)


def gate():
    """Two great bones, tied together with a rope. Feet 4 m from the middle; behind it the head of a giant looks down."""
    h = Heap()
    for s in (-1, 1):
        h.pieces(rope([(s * 4.1, 0, -0.5), (s * 4.0, 0, 1.6), (s * 3.2, 0, 3.6), (s * 1.6, 0, 5.1), (-s * 1.0, 0, 6.1)], [0.62, 0.52, 0.44, 0.40, 0.42], BONE, 9, 8, (0, 1, 0)))
        for k in (-1, 1):
            h.pieces(ball((-s * (1.22 + 0.22 * k), 0.08 * s, 6.25 - 0.30 * k), (0.50, 0.46, 0.50), BONE, None, 8, 6))
        h.set(stone(3 + (s > 0), (1.25, 1.05, 0.85)), (s * 4.3, 0, 0))
        h.set(stone(6, (0.55, 0.5, 0.45)), (s * 3.55, 0, 0.9))
        h.set(beasts.fern(4, 1.5, 6, 3), (s * 5.2, 0.1, 0.3), 0.5)
        h.set(beasts.fern(7, 1.0, 5, 3), (s * 4.7, 0.2, 1.0))
        # the rope: rings round each bone and round the place where they cross
        for x, z in ((2.35, 4.45), (1.95, 4.80)):
            h.pieces(rope([(s * (x - 0.36 * math.cos(q)), 0.50 * math.sin(q), z - 0.42 * math.cos(q)) for q in np.arange(9) * TAU / 8], [0.11] * 9, "#c08a48", 9, 5, (0.3, 0.2, 1)))
    for k in range(4):
        h.pieces(rope([(0.80 * math.cos(q), 0.62 * math.sin(q), 5.28 + 0.20 * k) for q in np.arange(11) * TAU / 10], [0.115] * 11, ("#b8823f", "#d9a45a")[k % 2], 11, 5))
    h.pieces(*[rope([(s * 0.42, -0.42, 5.1), (0, -0.52, 5.62), (-s * 0.42, -0.42, 6.1)], [0.12, 0.13, 0.12], "#c08a48", 4, 5) for s in (-1, 1)])
    ship("Arch", h)


def posts():
    h = Heap().set(beasts.bone((0, 0, -0.2), (0, 0, 0.86), 0.11, 1.5, 3, 6))
    ship("Post", h)
    h = Heap().pieces(rope([(0, t, 0.63 - 0.96 * t * (1 - t)) for t in np.linspace(0, 1, 6)], [0.05] * 6, "#4f9a3c", 6, 4))
    for k in range(3):
        t = 0.25 + 0.25 * k
        h.pieces(ball((0.05, t, 0.60 - 0.96 * t * (1 - t)), (0.09, 0.05, 0.11), "#86d44a", None, 5, 3))
    ship("Rope", h)


# --- the lava, the sea and the horizon ---

def pool():
    """Stones round a pool of lava (its surface is made in the game, radius 1.75)."""
    h = Heap()
    for k in range(9):
        a = TAU * k / 9
        r = 0.55 + 0.16 * math.sin(k * 2.7)
        h.set(lump((r, r * 0.85, r * 0.75), ROCK_DARK, "#4c4346", k + 3, 6, 3, 0.14), (1.85 * math.cos(a), 0, 1.55 * math.sin(a)), a)
    ship("Pool", h)


def volcano(light):
    big = kart_dino.volcano()
    small = Heap().set(big, size=0.36)
    ship("Volcano", small)
    ship("Smoke", Heap().set(kart_dino.smoke(), size=0.30))


def isle():
    h = Heap().set(lump((3.4, 2.8, 1.5), "#8fce58", "#8a7462", 3, 9, 4, 0.12))
    h.paint(lambda v, n, c: np.where(v[:, 2:] < 0.45, lin("#e8cf9a"), c))
    h.set(beasts.palm(3, 5.0, 7, 3, True), (0.6, 1.2, 0.3), 1.0)
    h.set(beasts.palm(4, 3.4, 6, 3, True), (-1.2, 0.9, -0.4), 3.4)
    h.set(far(beasts.fern, 2, 1.3, 5, 2), (1.6, 0.9, 1.2))
    ship("Isle", h)
    h = Heap().set(lump((2.2, 1.9, 2.6), ROCK, ROCK_DARK, 5, 8, 4, 0.16)).set(lump((1.3, 1.2, 1.4), ROCK, ROCK_DARK, 6, 7, 3, 0.16), (2.1, 0, 0.6))
    h.paint(lambda v, n, c: np.where((n[:, 2:] > 0.62) & (v[:, 2:] > 0.6), lin("#84c850"), c))
    ship("Iceberg", h)


def horizon():
    """Flat and pale, the haze is painted on: a volcano between hills of the jungle, and clouds."""
    def hill(h, x, y, r, high, low, top, bumps=0, n=26):
        v, c = [], []
        for i in range(n + 1):
            a = math.pi * i / n
            up = high * max(0.0, math.sin(a)) ** 0.8 * (1 + 0.10 * abs(math.sin(i * 1.3 + x)) * bumps)
            v += [(x - r * math.cos(a), y, -3.0), (x - r * math.cos(a), y, up)]
            c += [low, mix(low, top, min(1.0, up / high))]
        h.faces(v, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], c, "glow", normals=[(0, -1, 0)] * len(v))
    h = Heap()
    prof = [(34, -3), (25, 6), (17, 16), (11, 26), (7.5, 34), (6.4, 37)]
    v, c = [], []
    for r, z in prof:
        for k in range(9):
            q = -1 + k / 4
            v.append((q * r + 0.8 * math.sin(k * 2 + z), 2 + abs(q), z + (0.9 * math.sin(k * 2.5) if z > 30 else 0)))
            c.append(mix(mix("#c9a79c", "#a98290", 0.5 + 0.5 * q), "#d8e6c4", float(smooth(14, -3, z)) * 0.9))
    h.faces(v, [(j * 9 + k, j * 9 + k + 1, (j + 1) * 9 + k + 1, (j + 1) * 9 + k) for j in range(5) for k in range(8)], c, "glow", normals=[(0, -1, 0)] * len(v))
    for x0, low, w in ((-3.4, 17, 1.0), (0.4, 9, 1.35), (3.6, 20, 0.9), (-0.9, 24, 0.8)):  # streams of lava
        v, c = [], []
        for k in range(8):
            t = k / 7
            z = 37.4 + (low - 37.4) * t
            x = x0 * (1 + 1.5 * t) + 0.7 * math.sin(t * 7 + x0)
            half = w * (0.9 + 0.45 * math.sin(t * 8 + x0)) * (1 if k < 7 else 0.4)
            v += [(x - half, 1.4, z), (x + half, 1.4, z)]
            c += [mix("#ffb648", "#f58a5c", t)] * 2
        h.faces(v, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(7)], c, "glow", normals=[(0, -1, 0)] * len(v))
    ship("FarVolcano", h)
    h = Heap()
    for q in ((-17, 0, 22, 9, "#d5ecc6", "#a9d6a0", 1), (14, -1, 26, 7, "#d9efc8", "#b6dea2", 1), (-2, -2, 18, 4.6, "#dcf0cc", "#9fd293", 1)):
        hill(h, *q)
    ship("FarSweets", h)
    h = Heap()
    for x, z, r in ((0, 0, 9), (-9, -1.5, 6.5), (9.5, -1, 7), (-16, -3, 4), (17, -3, 4.5), (3, 4.5, 6)):
        b = ball((x, 0, z), (r, 2, r * 0.70), "#ffffff", None, 12, 8)
        b.shade = np.ones_like(b.v)
        b.soft = [(smooth(2.0, -4.5, b.v[:, 2])[:, None] * 0.8, lin("#ffd9b4"))]
        h.pieces(b, kind="glow")
    ship("Cloud", h)


if __name__ == "__main__":
    shapes.reset()
    animals()
    babies()
    green()
    bony()
    gate()
    posts()
    pool()
    volcano(None)
    isle()
    horizon()
    slide_paint.ramp("#c99a5e", "#b5844a", "#8f6236", "#6b4726", bump=lambda p, n, c: slide_paint.mix(c, "#7fbf4a", 0.75 * slide_paint.smooth(1.08, 1.28, abs(p.x))))
    slide_paint.boost("#6b5650", "#4a2420", "#ffb52e", "#c9bcae")
    slide_paint.merged(["Ramp"])
    shapes.export("slide/dino")
    slide_paint.count()
