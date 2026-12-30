"""The bottom of the sea on the belly slide (assets/models/slide/reef.glb, docs/references/slide_worlds.jpg, in the middle, and slide_world_things.jpg, the third
column); scripts/world/slide/reef.gd puts the things along the track. Corals, shells and fish come from the sea of the karts (kart_deep.py).
The penguin slides towards +Y and sees the front (-Y). tools/blender/build.sh slide_reef.py"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kart_deep as deep  # noqa: E402
import shapes  # noqa: E402
import slide_paint  # noqa: E402
from kart_deep import BLUE, CORAL, GOLD, ORANGE, PINK, VIOLET, YELLOW  # noqa: E402
from kart_movers import boxy  # noqa: E402
from kart_soft import A, TAU, Heap, ball, lathe, lin, lump, mix, rope, smooth  # noqa: E402
from slide_dino import ship  # noqa: E402

STONE, STONE_DARK = "#9db4c4", "#5d7490"
WOOD, DARK, PALE, CREAM = "#a06c3c", "#6b4426", "#c99a5c", "#f0e6cc"


def puffer(spikes, great=1.0):
    """A round yellow fish with great eyes and a mouth like a kiss; its middle at 0, about 1 across."""
    r = 0.62 * great
    paints = [(lambda p: p[:, 2] + 0.10 * r + 0.10 * r * np.cos(p[:, 0] * 5), "#fff2c4")]
    h = Heap().pieces(ball((0, 0, 0), (r, r * 0.95, r * 0.92), "#ffb82e", None, 18, 12, paints))
    n = 34
    for k in range(n):  # spikes, none in the face
        z = 1 - 2 * (k + 0.5) / n
        a = k * 2.39996
        q = math.sqrt(1 - z * z)
        d = A((q * math.cos(a), q * math.sin(a), z))
        if d[1] < -0.55 and -0.5 < d[2] < 0.62:
            continue
        root, tip = d * A((r, r * 0.95, r * 0.92)) * 0.95, d * r * (1.0 + spikes)
        side = np.cross(d, (0.3, 0.2, 1.0))
        side /= np.linalg.norm(side)
        up = np.cross(d, side)
        ring = [root + (side * math.cos(TAU * i / 4) + up * math.sin(TAU * i / 4)) * 0.085 * r * 1.3 for i in range(4)]
        tone = "#f08a1e" if z > -0.15 else "#ffd98a"
        h.faces(ring + [tip], [(i, (i + 1) % 4, 4) for i in range(4)], [tone] * 4 + ["#ffe27a"], "paint_both")
    for s in (-1, 1):
        h.pieces(ball((s * 0.40 * r, -0.80 * r, 0.26 * r), (0.25 * r, 0.15 * r, 0.28 * r), "#ffffff", None, 12, 8), ball((s * 0.38 * r, -0.925 * r, 0.26 * r), (0.165 * r, 0.075 * r, 0.20 * r), "#5a3418", None, 10, 6),
                 ball((s * 0.38 * r, -0.965 * r, 0.25 * r), (0.095 * r, 0.05 * r, 0.12 * r), "#1f1a24", None, 8, 5), ball((s * 0.38 * r - 0.06 * r, -1.0 * r, 0.33 * r), (0.055 * r, 0.03 * r, 0.06 * r), "#ffffff", None, 6, 4),
                 ball((s * 0.62 * r, -0.74 * r, -0.06 * r), (0.13 * r, 0.06 * r, 0.08 * r), "#ff9a7a", None, 7, 4))
        f = 0.55 * r  # fins like fans
        v = [(s * 0.92 * r, 0.05 * r, 0.0)] + [(s * (0.92 * r + f * math.cos(a)), 0.18 * r, f * math.sin(a)) for a in np.linspace(-0.9, 1.0, 6)]
        h.faces(v, [(0, i, i + 1) for i in range(1, 6)], ["#f59a24"] + ["#ffd24a" if i % 2 else "#f7a92e" for i in range(6)], "paint_both")
    v = [(0, 0.88 * r, 0)] + [(0.05 * math.sin(i * 2), 0.88 * r + 0.62 * r * math.cos(a), 0.62 * r * math.sin(a)) for i, a in enumerate(np.linspace(-1.0, 1.0, 7))]
    h.faces(v, [(0, i, i + 1) for i in range(1, 7)], ["#f59a24"] + ["#ffd24a" if i % 2 else "#f7a92e" for i in range(7)], "paint_both")
    h.pieces(rope([(0.13 * r * math.cos(a), -0.98 * r - 0.02 * abs(math.sin(a)), -0.13 * r + 0.13 * r * math.sin(a)) for a in np.linspace(0, TAU, 9)], [0.065 * r] * 9, "#f2843a", 8, 5, (0, 1, 0)), ball((0, -0.93 * r, -0.13 * r), (0.09 * r, 0.05 * r, 0.09 * r), "#7a3420", None, 7, 4))
    return h


def fishes():
    h = Heap().set(puffer(0.22), (0, 0.80, 0), 0, 1.12)
    for x, z, q in ((0.55, 0.3, 0.08), (0.68, 0.1, 0.05), (-0.62, 0.2, 0.06)):  # it stands in a little sand
        h.pieces(ball((x, -z, 0.05), (q, q, q), "#fff4dc", None, 6, 4))
    h.set(lump((0.55, 0.5, 0.16), "#f2dcaa", "#c9a878", 3, 9, 3, 0.10))
    ship("Snowman", h)
    ship("Hatchling", puffer(0.42, 1.15))
    rnd = random.Random(4)
    for name, colors, n in (("ShoalA", deep.FISH[0], 6), ("ShoalB", deep.FISH[2], 7), ("ShoalC", deep.FISH[3], 6)):
        h = Heap()
        for k in range(n):
            h.set(deep.fish(rnd.uniform(0.34, 0.55), *colors, low=k > 2), (rnd.uniform(-1.3, 1.3), rnd.uniform(-0.8, 0.8), 1.1 * (k - n / 2)), rnd.uniform(-0.12, 0.12))
        ship(name, h)
    ship("Jelly", deep.jellyfish(1.0, "#ff9af0"))
    ship("JellyBlue", deep.jellyfish(1.0, "#7ad8ff"))
    ship("Ray", deep.ray(1.0))
    turtle()


def turtle():
    """Its middle at 0, about 2 long, it swims to the front; the flippers are models of their own with the shoulder at 0."""
    n, m = 14, 6
    v, c, f = [], [], []
    for j in range(m + 1):
        for i in range(n):
            a, q = TAU * i / n, math.sin(math.pi / 2 * j / m)
            z = 0.42 * math.cos(math.pi / 2 * j / m)
            v.append((0.72 * q * math.cos(a), 0.88 * q * math.sin(a), z))
            c.append(mix("#4f9c4a", "#8fcf5a", 0.5 + 0.5 * math.cos(3 * a) * math.sin(j * 1.9)) if j < m else lin("#e8d48a"))
    f = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(m) for i in range(n)]
    h = Heap().faces(v, f, c, "paint_both", shade=0.25)
    h.pieces(ball((0, 0, -0.02), (0.68, 0.84, 0.16), "#f6e6a8", None, 12, 5))
    skin = "#86c86a"
    h.pieces(ball((0, -1.06, 0.10), (0.27, 0.34, 0.25), skin, None, 11, 8), ball((0, 0.92, -0.02), (0.08, 0.20, 0.06), skin, None, 6, 4))
    for s in (-1, 1):
        h.pieces(ball((s * 0.17, -1.26, 0.20), (0.085, 0.07, 0.10), "#ffffff", None, 8, 5), ball((s * 0.18, -1.315, 0.20), (0.05, 0.035, 0.065), "#22283a", None, 7, 4))
        h.set(Heap().faces([(s * 0.45, 0.62, 0), (s * 0.90, 1.05, -0.05), (s * 0.55, 1.12, -0.05), (s * 0.30, 0.80, 0)], [(0, 1, 2, 3)], [skin, "#5fa84e", "#5fa84e", skin], "paint_both"))
    h.pieces(rope([(-0.10, -1.38, 0.02), (0, -1.40, -0.02), (0.10, -1.38, 0.02)], [0.018] * 3, "#3f6a3a", 4, 4, (0, 1, 0)))
    ship("Turtle", h)
    for name, s in (("FlipR", 1), ("FlipL", -1)):
        p = [(0, -0.16, 0), (0.55, -0.30, 0.02), (1.05, 0.02, 0.0), (1.12, 0.22, 0.0), (0.75, 0.16, 0.0), (0.35, 0.12, 0), (0, 0.16, 0)]
        ship(name, Heap().faces([(s * x, y, z) for x, y, z in p], [(0, 1, 6), (1, 5, 6), (1, 2, 5), (2, 4, 5), (2, 3, 4)], [skin, skin, "#5fa84e", "#4f9444", "#5fa84e", skin, skin], "paint_both"))


def kelp(tall, count, seed, wide=0.30, colors=("#2f9a5c", "#8fdc5a")):
    """A few long wavy ribbons from one root."""
    rnd = random.Random(seed)
    h = Heap()
    for q in range(count):
        a = TAU * q / count + rnd.uniform(-0.4, 0.4)
        high, own = tall * (1.0 - 0.17 * q) * rnd.uniform(0.92, 1.05), rnd.uniform(0, TAU)
        d, e = A((math.cos(a), math.sin(a), 0)), A((-math.sin(a + 0.5), math.cos(a + 0.5), 0))
        n = max(6, round(high / 0.42))
        v, c = [], []
        for i in range(n + 1):
            t = i / n
            mid = d * (0.12 + 0.55 * t + 0.16 * math.sin(high * t * 1.1 + own)) + e * 0.14 * math.sin(high * t * 0.8 + own) + A((0, 0, high * t - 0.1))
            w = wide * (0.35 + 0.65 * min(1.0, t * 5)) * (1 - t ** 5) * (1.0 + 0.16 * math.sin(i * 2.4))
            ripple = d * 0.13 * math.sin(i * 1.7 + own)
            for k in (-1, 0, 1):
                v.append(mid + e * w * k + ripple * k)
                tone = mix(colors[0], colors[1], 0.15 + 0.75 * t)
                c.append(mix(tone, "#e8ffa0", 0.30) if k == 0 else mix(tone, "#1f7a58", 0.25) if k < 0 else tone)
        h.faces(v, [(i * 3 + k, i * 3 + k + 1, i * 3 + k + 4, i * 3 + k + 3) for i in range(n) for k in (0, 1)], c, "paint_both")
    return h


def growing():
    h = Heap().set(deep.branches(0.9, CORAL, 1)).set(deep.brain(0.62, VIOLET, 2), (1.15, 0, 0.35)).set(deep.sponges(0.55, YELLOW, 3), (-1.05, 0, 0.3))
    ship("CoralA", h.set(lump((1.5, 1.0, 0.35), STONE, STONE_DARK, 3, 9, 3, 0.14)))
    h = Heap().set(deep.branches(0.85, PINK, 4), (-0.4, 0.1, 0)).set(deep.fan(0.85, "#ffb2dc"), (0.95, 0, -0.1), 0.2).set(deep.anemone(0.5, "#6fd8c8"), (0.4, 0.1, 0.8)).set(deep.starfish(0.42, ORANGE), (-0.9, 0.32, 0.7))
    ship("CoralB", h.set(lump((1.4, 1.0, 0.38), STONE, STONE_DARK, 5, 9, 3, 0.14)))
    h = Heap().set(deep.sponges(0.8, ORANGE, 6), (0.2, 0.1, 0)).set(deep.branches(0.7, VIOLET, 7), (-1.0, 0, 0.1)).set(deep.anemone(0.55, PINK), (1.15, 0, 0.35))
    ship("CoralC", h.set(lump((1.4, 0.9, 0.3), STONE, STONE_DARK, 7, 9, 3, 0.14)))
    for name, talls, seed in (("Kelp", (5.4, 4.2, 3.0), 1), ("KelpLow", (3.0, 2.3, 1.8), 5)):
        ship(name, kelp(talls[0], 5 if name == "Kelp" else 4, seed, 0.30 if name == "Kelp" else 0.24))
    ship("Weeds", Heap().set(deep.weeds(0.8, 2)).set(deep.weeds(0.55, 4, "#5fb84a", "#c4f07a"), (0.7, 0, 0.3)))
    h = Heap()
    for x, z, r, seed in ((0, 0, 1.0, 1), (1.25, 0.3, 0.55, 2), (-0.95, 0.5, 0.45, 5)):
        h.set(lump((r, r * 0.9, r * 0.75), STONE, STONE_DARK, seed, 8, 4, 0.13), (x, 0, z))
    h.set(deep.scallop(0.34, "#ffb0a8"), (0.45, 0.05, 1.05), 0.4, tilt=-0.5).set(deep.starfish(0.30, "#ff8a5a"), (-0.1, 0.66, 0.25), tilt=0.3).set(deep.anemone(0.3, PINK), (1.3, 0.32, 0.3))
    ship("Rocks", h)
    h = Heap().set(deep.conch(0.55), (0, 0, 0), 0.5).set(deep.scallop(0.42, "#f58fb4"), (1.0, 0, 0.2), 0.3, tilt=-0.7).set(deep.starfish(0.5, ORANGE), (-0.95, 0.02, 0.3))
    ship("Shells", h)


def clam():
    """The great shell with its pearl; the lid is a model of its own, its hinge at 0."""
    whole = deep.clam(1.55, "#f59ab8")
    hinge = A((0, 0.45 * 1.55, 0.48 * 1.55))
    low, lid = Heap(), Heap()
    for k, (v, t, n, c) in enumerate(whole.parts["paint_both"]):
        (low if k < 2 else lid).put("paint_both", v if k < 2 else v - hinge, t, n, c)
    low.parts["glow"] = whole.parts["glow"]
    low.set(lump((2.0, 1.5, 0.3), "#f2dcaa", "#c9a878", 3, 10, 3, 0.10)).set(deep.branches(0.5, CORAL, 3), (-2.0, 0, 0.1)).set(deep.weeds(0.7, 5), (2.0, 0, -0.2))
    ship("Clam", low)
    ship("ClamLid", lid)


def treasure():
    ship("Chest", Heap().set(deep.chest(0.95), (0, 0.05, 0)).set(deep.weeds(0.5, 6), (1.35, 0, 0.1)).set(deep.scallop(0.35, "#ffd0a0"), (-1.2, 0, 0.7), 0.5, tilt=-0.7))
    wreck()


def wreck():
    """An old ship that lies in the sand, 11 m long, x along it, its side to the front; masts with torn sails and a string of flags."""
    n, rows, half = 14, 5, 5.5
    h = Heap()

    def wide(t):
        return 0.15 + 1.75 * min(1.0, t / 0.38) ** 0.6 * (1 - 0.18 * max(0.0, (t - 0.72) / 0.28))

    def deck(t):
        return 2.3 + 1.3 * max(0.0, 1 - t / 0.32) ** 1.6 + 0.75 * smooth(0.60, 0.66, t)

    def hull(t, side, q):
        w = wide(t) * (0.30 + 0.70 * math.sin(math.pi / 2 * min(1.0, q * 1.15)) ** 0.8)
        return -half + 2 * half * t - 1.0 * (1 - q) * -max(0.0, 1 - t / 0.25), side * w, -0.4 + (deck(t) + 0.4) * q
    v, f, c = [], [], []
    for side in (-1, 1):
        for i in range(n):
            for k in range(rows):
                if (i, k, side) in ((8, 2, -1), (9, 2, -1), (4, 3, 1)):
                    continue  # a hole
                b = len(v)
                v += [hull(i / n, side, k / rows), hull((i + 1) / n, side, k / rows), hull((i + 1) / n, side, (k + 1) / rows), hull(i / n, side, (k + 1) / rows)]
                f.append((b, b + 1, b + 2, b + 3))
                tone = mix(WOOD, DARK, 0.15 + 0.5 * (k % 2) + 0.12 * math.sin(i * 2.7 + k)) if k < rows - 1 else lin(PALE)
                wet = mix(tone, "#5fae8c", 0.5 * max(0.0, 1 - k / 2.0))
                c += [wet, wet, tone, tone]
    h.faces(v, f, A(c), "paint_both", shade=0.3)
    d = [(-half + 2 * half * i / n, s * (wide(i / n) - 0.05), deck(i / n) - 0.35) for i in range(n + 1) for s in (-1, 1)]
    h.faces(d, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], [mix(PALE, WOOD, 0.4 * (i // 2 % 2)) for i in range(len(d))], "paint_both")
    stern = [hull(1.0, s, k / rows) for k in range(rows + 1) for s in (-1, 1)]
    h.faces(stern, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(rows)], [mix(WOOD, DARK, 0.4 * (k // 2 % 2)) for k in range(len(stern))], "paint_both")
    for s in (-1, 1):
        h.pieces(rope([(-half + 2 * half * t, s * (wide(t) + 0.04), deck(t) + 0.03) for t in np.linspace(0.02, 1, 13)], [0.10], "#e0ac5c", 16, 4, (0, 0, 1)))
        for x in (-2.4, -0.8, 3.0):  # round windows
            t = (x + half) / (2 * half)
            y = s * wide(t) * 0.99
            h.pieces(ball((x, y, 1.35), (0.34, 0.10, 0.34), GOLD, None, 10, 4), ball((x, y + s * 0.05, 1.35), (0.23, 0.10, 0.23), "#7fe0e0" if x < 2 else "#3f8a80", None, 9, 4), kind="glow" if x == 3.0 else "paint")
    for x in range(5):  # the railing of the stern
        for s in (-1, 1):
            h.set(boxy((0.10, 0.10, 0.5), (1.9 + 0.85 * x, s * 1.35, 3.25), PALE, 0))
    for s in (-1, 1):
        h.set(boxy((3.7, 0.12, 0.12), (3.6, s * 1.35, 3.55), "#e0ac5c", 0))
    tops = []
    for x, tall, lean in ((-2.2, 5.0, -0.14), (1.0, 6.8, -0.10)):
        top = A((x + lean * tall, 0, 2.0 + tall))
        h.pieces(rope([(x, 0, 1.8), top], [0.20, 0.11], DARK, 3, 7, (1, 0, 0)))
        tops.append(top)
        for q, w in ((0.62, 1.9),):
            at = A((x + lean * tall * q, 0, 2.0 + tall * q))
            h.pieces(rope([at + A((-w, -0.15, 0.25)), at + A((w, -0.15, -0.25))], [0.09, 0.09], WOOD, 2, 6, (0, 1, 0)))
            m, sail, tones = 8, [], []
            for i in range(m + 1):
                u = -w + 2 * w * i / m
                long = (1.35 + 0.55 * math.sin(i * 1.9 + x) + (0.5 if i % 3 == 0 else 0))
                for j in range(3):
                    sail.append((at[0] + u, -0.22 - 0.5 * math.sin(math.pi * 0.6 * j / 2), at[2] - 0.25 * u / w - long * j / 2))
                    tones.append(mix(CREAM, "#a8b8a0", 0.10 + 0.25 * j / 2 + 0.10 * (i % 2)))
            h.faces(sail, [(i * 3 + j, (i + 1) * 3 + j, (i + 1) * 3 + j + 1, i * 3 + j + 1) for i in range(m) for j in range(2) if (i, j) not in ((2, 1), (6, 1))], A(tones), "paint_both", shade=0.2)
    h.set(lathe([(0.32, 0), (0.52, 0.45), (0.44, 0.45), (0.3, 0.1)], [DARK, PALE, WOOD, DARK], 9), (1.0 - 0.10 * 5.4, 7.2, 0))
    top = tops[1]
    h.faces([top, top + A((1.5, 0.2, -0.15)), top + A((1.35, 0.0, -0.95)), top + A((0, 0, -0.85))], [(0, 1, 2, 3)], ["#2c3148"] * 4, "paint_both")
    for y in (-0.06, 0.22):  # a fish bone would be too small: a white fish
        h.pieces(ball(tuple(top + A((0.62, y, -0.48))), (0.30, 0.03, 0.17), "#ffffff", None, 8, 4), ball(tuple(top + A((0.98, y, -0.48))), (0.10, 0.03, 0.17), "#ffffff", None, 5, 3))
    ends = [A((-half - 1.6, 0, 4.6)), tops[0], tops[1], A((half, 0, 3.6))]
    k = 0
    for p, q in zip(ends, ends[1:]):
        m = 6
        line = [p + (q - p) * i / m - A((0, 0, 0.55 * math.sin(math.pi * i / m))) for i in range(m + 1)]
        h.pieces(rope(line, [0.025], CREAM, m + 1, 3, (0, 1, 0)))
        for i in range(m):
            h.faces([line[i], line[i] * 0.15 + line[i + 1] * 0.85, (line[i] + line[i + 1]) / 2 - A((0, 0, 0.62))], [(0, 1, 2)], [("#f0503c", "#ffcf3a", "#3f8ff0", "#4cc25a", "#a57be0")[k % 5]] * 3, "paint_both")
            k += 1
    h.pieces(rope([(-half + 0.6, 0, 3.0), (-half - 1.7, 0, 4.6)], [0.20, 0.09], DARK, 3, 6, (0, 1, 0)))
    whole = Heap().set(h, (0, -0.25, 0), 0.0, 1.0, None, 0.0, 0.10)
    whole.set(lump((4.6, 2.2, 0.55), "#f2dcaa", "#c9a878", 4, 14, 3, 0.10)).set(kelp(2.8, 4, 3), (-4.4, 0, 1.6)).set(kelp(2.0, 3, 4), (-3.8, 0, 1.9)).set(deep.branches(0.7, CORAL, 5), (3.9, 0, 1.9)).set(deep.brain(0.5, VIOLET, 2), (2.9, 0, 2.1))
    ship("Wreck", whole)


def gate():
    """The arch of coral with shells and starfish on it: feet 4 m from the middle, 6 m high."""
    h = Heap()
    n = 19
    p = [(-4.15 * math.cos(math.pi * i / (n - 1)) * (1 + 0.03 * math.sin(i * 2.3)), 0.10 * math.sin(i * 1.7), -0.3 + 5.6 * math.sin(math.pi * i / (n - 1)) ** 0.85) for i in range(n)]
    h.pieces(rope(p, [0.72 + 0.10 * math.sin(i * 2.1) for i in range(n)], "#f0726e", 40, 9, (0, 1, 0)))
    h.paint(lambda v, nn, c: mix("#e2587a", "#ff9a72", np.clip(0.5 + 0.5 * np.sin(v[:, 0] * 2.1) * np.sin(v[:, 2] * 1.7 + 1), 0, 1)) * (0.72 + 0.28 * np.clip(0.5 + 0.6 * nn[:, 2] - 0.4 * nn[:, 1], 0, 1))[:, None])

    def on(k, out=0.62, y=0.0):
        a = math.pi * k
        q = A((-4.15 * math.cos(a), y, -0.3 + 5.6 * math.sin(a) ** 0.85))
        d = A((-math.cos(a), 0, 1.1 * math.sin(a)))
        d /= np.linalg.norm(d)
        q = q + d * out
        return (q[0], q[2], -q[1]), -math.atan2(d[0], d[2])  # Godot axes; the roll that points away from the arch
    for k, r, color, seed in ((0.30, 0.62, PINK, 1), (0.40, 0.5, ORANGE, 2), (0.66, 0.6, "#5ad0d8", 3), (0.76, 0.55, YELLOW, 4), (0.17, 0.5, YELLOW, 5), (0.87, 0.55, VIOLET, 6)):
        at, roll = on(k, 0.5, 0.15)
        h.set(deep.branches(r, color, seed), at, 0, 1, roll=-roll)
    for k, r, color in ((0.52, 0.78, "#7fdce8"), (0.45, 0.42, "#ffc06a"), (0.24, 0.52, "#ffb8b0")):
        at, roll = on(k, 0.42, -0.42)
        h.set(deep.scallop(r, color), at, 0, 1, roll=-roll * 0.8, tilt=0.15)
    for k, r, color in ((0.61, 0.52, "#ff8a5a"), (0.93, 0.55, "#ffa03c"), (0.34, 0.34, "#ffd84a"), (0.12, 0.34, "#ff9ac0")):
        at, roll = on(k, 0.0, -0.66)
        h.set(deep.starfish(r, color), at, 0, 1, tilt=math.pi / 2)
    for k in range(16):  # little knobs
        at, _ = on(0.06 + 0.88 * k / 15, 0.25 * math.sin(k * 2.2), -0.66)
        h.pieces(ball((at[0], -at[2], at[1]), (0.12, 0.08, 0.12), ("#ffe27a", "#8fe0f0", "#ffc0d8")[k % 3], None, 6, 4))
    for s in (-1, 1):
        h.set(lump((1.25, 1.05, 0.8), STONE, STONE_DARK, 4 + s, 9, 4, 0.13), (s * 4.5, 0, 0)).set(lump((0.6, 0.55, 0.42), "#a9bccb", STONE_DARK, 8, 7, 3, 0.12), (s * 3.75, 0, 0.95))
        h.set(deep.sponges(0.72, ORANGE if s < 0 else YELLOW, 3), (s * 4.7, 0.2, 0.9)).set(kelp(3.0, 4, 5 + s), (s * 5.5, 0, 0.2)).set(deep.anemone(0.42, PINK), (s * 5.4, 0.1, 0.9))
    ship("Arch", h)


def bows():
    """Thin arches of coral over the whole way, radius 5.6: the penguin rides through three of them."""
    for name, color, seed in (("BowA", PINK, 1), ("BowB", YELLOW, 2), ("BowC", "#5ad0d8", 3)):
        rnd, h = random.Random(seed), Heap()
        n = 15
        p = [(-5.7 * math.cos(math.pi * i / (n - 1)), 0.2 * math.sin(i * 1.3 + seed), -0.6 + 6.6 * math.sin(math.pi * i / (n - 1)) ** 0.9) for i in range(n)]
        h.pieces(rope(p, [0.55] + [0.36 + 0.05 * math.sin(i * 2.6) for i in range(n - 2)] + [0.55], color, 26, 7, (0, 1, 0)))
        for k in range(12):
            a = math.pi * (0.08 + 0.84 * k / 11)
            root = A((-5.7 * math.cos(a), 0, -0.6 + 6.6 * math.sin(a) ** 0.9))
            d = A((-math.cos(a), rnd.uniform(-0.5, 0.5), math.sin(a)))
            tip = root + d * rnd.uniform(0.7, 1.2)
            h.pieces(rope([root, tip], [0.20, 0.12], mix(color, "#ffffff", 0.12), 2, 5, (0.2, 1, 0.1)), ball(tip, (0.17,) * 3, mix(color, "#ffffff", 0.5), None, 6, 4))
        for s in (-1, 1):
            h.set(lump((0.9, 0.8, 0.6), STONE, STONE_DARK, 3, 8, 3, 0.13), (s * 5.7, 0, 0))
        ship(name, h)


def posts():
    h = Heap().pieces(rope([(0, 0, -0.2), (0.02, 0, 0.45), (-0.02, 0, 0.8)], [0.14, 0.11, 0.10], "#ff8f80", 4, 6, (0, 1, 0)), ball((0, 0, 0.88), (0.17, 0.17, 0.16), "#ffd0c0", None, 8, 5))
    for s in (-1, 1):
        h.pieces(rope([(0, 0, 0.45), (s * 0.22, 0, 0.66)], [0.07, 0.055], "#ff8f80", 2, 5, (0, 1, 0)), ball((s * 0.24, 0, 0.69), (0.08,) * 3, "#ffd0c0", None, 6, 4))
    ship("Post", h)
    h = Heap().pieces(rope([(0, t, 0.63 - 0.9 * t * (1 - t)) for t in np.linspace(0, 1, 6)], [0.035] * 6, "#5fae5a", 6, 4))
    for k in range(3):
        t = 0.2 + 0.3 * k
        z = 0.63 - 0.9 * t * (1 - t)
        if k == 1:
            h.set(deep.starfish(0.17, "#ffb04a"), (0.03, z - 0.10, -t), math.pi / 2, tilt=math.pi / 2)
        else:
            h.pieces(ball((0, t, z - 0.08), (0.075, 0.075, 0.075), "#fff4ec", None, 7, 5), kind="glow")
    ship("Rope", h)


def submarine():
    """Yellow, its middle at 0, 2.4 long, it swims to the front; the propeller turns on its own (its axle: the way ahead)."""
    prof = [(0.0, -1.2), (0.42, -1.05), (0.66, -0.7), (0.74, -0.2), (0.74, 0.3), (0.62, 0.75), (0.36, 1.08), (0.0, 1.2)]
    n = 16
    v, c, f = [], [], []
    for j, (r, y) in enumerate(prof):
        for i in range(n):
            a = TAU * i / n
            v.append((r * math.cos(a), y, r * math.sin(a) * 0.95))
            c.append(lin("#ffd02e") if math.sin(a) > -0.45 else lin("#ff8f3a"))
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)]
    h = Heap().faces(v, f, c, "paint_both", shade=0.35)
    h.set(boxy((0.62, 0.95, 0.50), (0, -0.05, 0.86), "#ffd02e", 0.16)).set(boxy((0.74, 1.06, 0.14), (0, -0.05, 1.12), "#f0503c", 0.05))
    h.pieces(rope([(0.12, 0.15, 1.1), (0.12, 0.15, 1.72), (0.12, -0.12, 1.80)], [0.075, 0.075, 0.09], "#f0503c", 5, 7, (1, 0, 0)), ball((0.12, -0.20, 1.80), (0.10, 0.05, 0.10), "#8fe8ff", None, 8, 4))
    for s in (-1, 1):
        for y in (-0.55, 0.0, 0.55):
            h.pieces(ball((s * 0.66, y, 0.10), (0.11, 0.21, 0.21), "#f0503c", None, 10, 5), kind="paint")
            h.pieces(ball((s * 0.72, y, 0.10), (0.09, 0.145, 0.145), "#c8f8ff", None, 9, 5), kind="glow")
        h.faces([(s * 0.55, 0.55, 0.0), (s * 1.05, 0.95, 0.0), (s * 1.05, 1.25, 0.0), (s * 0.35, 1.05, 0.0)], [(0, 1, 2, 3)], ["#f0503c", "#ff7a5a", "#ff7a5a", "#f0503c"], "paint_both")
        h.pieces(ball((s * 0.27, -1.02, 0.12), (0.16, 0.10, 0.18), "#ffffff", None, 9, 6), ball((s * 0.27, -1.105, 0.12), (0.085, 0.05, 0.11), "#22283a", None, 8, 5), ball((s * 0.27 - 0.03, -1.15, 0.17), (0.03, 0.02, 0.035), "#ffffff", None, 5, 3))
    h.pieces(rope([(-0.24, -1.05, -0.16), (0, -1.15, -0.24), (0.24, -1.05, -0.16)], [0.03, 0.035, 0.03], "#8a4a1e", 6, 5, (0, 1, 0)))
    h.faces([(0, 0.6, 0.55), (0, 1.15, 1.05), (0, 1.35, 1.05), (0, 1.12, 0.15)], [(0, 1, 2, 3)], ["#f0503c", "#ff7a5a", "#ff7a5a", "#f0503c"], "paint_both")
    ship("SubFly", h)
    h = Heap().pieces(ball((0, 0.06, 0), (0.12, 0.14, 0.12), "#e8b23a", None, 8, 5))
    for k in range(4):
        a = TAU * k / 4
        d, e = A((math.cos(a), 0, math.sin(a))), A((-math.sin(a), 0, math.cos(a)))
        h.faces([d * 0.08 + e * 0.06, d * 0.50 + e * 0.17 + A((0, 0.08, 0)), d * 0.50 - e * 0.10 - A((0, 0.08, 0)), d * 0.08 - e * 0.06], [(0, 1, 2, 3)], ["#e8b23a", "#ffdf7a", "#ffdf7a", "#e8b23a"], "paint_both")
    ship("SubScrew", h)


def horizon():
    """In the blue haze: hills with corals like towers, forests of kelp, and a great ship that sleeps there."""
    far = "#4fb4d0"

    def hazy(h, much):
        return h.paint(lambda v, n, c: c * (1 - much) + A(lin(far)) * much)
    rnd = random.Random(8)
    h = Heap()
    for k in range(7):
        x = -36 + 12 * k + rnd.uniform(-3, 3)
        tall = rnd.uniform(9, 20)
        h.set(lump((rnd.uniform(6, 10), 3, tall), "#5fb8c8", "#2f88b0", k, 9, 4, 0.14), (x, -3, 0))
    for k in range(6):
        h.set(deep.branches(rnd.uniform(5, 8), (PINK, CORAL, VIOLET, YELLOW)[k % 4], k), (-34 + 13 * k, 6, 1.0))
    ship("FarReef", as_glow(hazy(h, 0.70)))
    h = Heap()
    for k in range(7):
        h.set(kelp(7.5, 4, k, 0.42, ("#3f9c74", "#7fd08a")), (-24 + 8 * k + rnd.uniform(-2, 2), -3, rnd.uniform(-2, 2)), 0, rnd.uniform(3.4, 6.0))
    ship("FarKelp", as_glow(hazy(h, 0.60)))


def as_glow(heap):
    out = Heap()
    for parts in heap.parts.values():
        out.parts.setdefault("glow_both", []).extend(parts)
    return out


if __name__ == "__main__":
    shapes.reset()
    fishes()
    growing()
    clam()
    treasure()
    gate()
    bows()
    posts()
    submarine()
    horizon()
    slide_paint.ramp("#ff9a86", "#ffe0c8", "#e06a74", "#a8486a", bump=lambda p, n, c: slide_paint.mix(c, "#fff4ec", 0.8 * slide_paint.smooth(1.08, 1.28, abs(p.x))))
    slide_paint.boost("#3f8fa8", "#1f4a70", "#7affd8", "#ffd0c0")
    slide_paint.merged(["Ramp"])
    shapes.export("slide/reef")
    slide_paint.count()
