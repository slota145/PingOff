"""Things of the climate "mountain" of the belly slide (assets/models/slide/mountain.glb, docs/references/race_scene.jpg and the first picture of
race_tracks.jpg): a sunny festival in the mountains. Painted with vertex colours, see slide_kit.py."""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapes import _object, blob, export, linear, reset, sheet, tube  # noqa: E402
from slide_kit import (bump, hill, CARROT, COAL, DARK, FLAGS, ROPE, SNOW, WARM, WOOD, M, around, box, bunting, fans, far_pine, fence, finish, log, mountain, pine, put,  # noqa: E402
                       ramp, skyline, snowman, turned)

reset()
random.seed(4)
GREEN = ("green", "#57ad7c")
STONE = ("stone", "#93a5bd")
RED = ("red", "#e4564c")


def pole():
    """A high post for the bunting."""
    parts = [turned([(0.12, -0.5), (0.095, 3.5)], WOOD, 8), turned([(0.11, 3.44), (0.17, 3.50), (0.13, 3.63), (0.02, 3.70)], SNOW, 9)]
    for z in (3.26, 3.34):
        parts.append(turned([(0.09, z - 0.045), (0.14, z), (0.09, z + 0.045)], ROPE, 8))
    parts.append(blob("heap", (0.34, 0.32, 0.16), (0, 0, 0.0), M(SNOW), around=8, rings=5))
    finish("Pole", parts, dirt=0.2)


def stones():
    parts = []
    for x, y, r, h in ((0, 0, 0.75, 0.62), (0.85, -0.25, 0.48, 0.38), (-0.65, -0.40, 0.36, 0.26)):
        rough = [random.uniform(0.85, 1.15) for _ in range(7)]
        parts.append(sheet("rock", lambda u, v, r=r, h=h, x=x, y=y, k=rough: (x + r * k[round(u * 7) % 7] * (1 - 0.35 * v) * math.cos(6.283 * u), y + r * k[round(u * 7) % 7] * 0.85 * (1 - 0.35 * v) * math.sin(6.283 * u), -0.2 + (h + 0.2) * v),
                           7, 2, M(STONE), closed=True))
        parts.append(blob("cap", (r * 0.80, r * 0.70, h * 0.42), (x, y, h * 0.98), M(SNOW), around=9, rings=6))
    finish("Stones", parts, dirt=0.25)


def hut():
    """A log hut with a thick roof of snow, warm windows and a chimney; the front looks at the coming penguin."""
    parts = []
    for k in range(6):
        z = 0.16 + k * 0.33
        for y in (-1.5, 1.5):
            parts.append(log((-2.15, y, z), (2.15, y, z), 0.18, WOOD, 6))
        for x in (-1.9, 1.9):
            parts.append(log((x, -1.75, z), (x, 1.75, z), 0.18, WOOD, 6))
    for y in (-1.5, 1.5):  # gables
        tri = [(-1.95, y - 0.12, 2.0), (1.95, y - 0.12, 2.0), (0, y - 0.12, 3.75), (-1.95, y + 0.12, 2.0), (1.95, y + 0.12, 2.0), (0, y + 0.12, 3.75)]
        parts.append(_object("gable", tri, [(0, 1, 2), (5, 4, 3)], M(WOOD)))
    for s in (-1, 1):  # the roof: boards and a thick soft blanket of snow
        tilt = 0.73 * s
        parts.append(box((3.0, 4.3, 0.12), (1.12 * s, 0, 2.82), DARK, roll=tilt))
        parts.append(sheet("snow", lambda u, v, s=s: (s * (0.0 + 2.42 * u), -2.3 + 4.6 * v + 0.0, 4.10 - 2.12 * u + 0.16 * math.sin(math.pi * min(1, u * 1.2)) * math.sin(math.pi * v) - 0.10 * math.cos(v * 25) * (u > 0.9)
                                                     - 0.20 * (abs(v - 0.5) > 0.48)), 6, 10, M(SNOW), both=True))
        parts.append(tube("edge", [(2.36 * s, y, 2.0 + 0.05 * math.sin(y * 4)) for y in np.linspace(-2.25, 2.25, 9)], 0.17, M(SNOW), around=6, steps=1))
        for y in (-2.27, 2.27):
            parts.append(tube("edge", [(2.36 * s * t, y, 4.06 - 2.10 * t) for t in np.linspace(0, 1, 5)], 0.16, M(SNOW), around=6, steps=1))
    parts += [box((0.95, 0.12, 1.55), (0, -1.70, 0.80), DARK), box((0.75, 0.10, 1.35), (0, -1.76, 0.75), ("door", "#d9604d")), blob("knob", (0.06, 0.06, 0.06), (0.24, -1.84, 0.75), M(FLAGS[1]), around=6, rings=4)]
    for x in (-1.25, 1.25):
        parts += [box((0.80, 0.10, 0.80), (x, -1.70, 1.20), DARK), box((0.62, 0.10, 0.62), (x, -1.74, 1.20), WARM), box((0.62, 0.06, 0.06), (x, -1.80, 1.20), DARK), box((0.06, 0.06, 0.62), (x, -1.80, 1.20), DARK),
                  blob("sill", (0.46, 0.13, 0.08), (x, -1.80, 0.82), M(SNOW), around=8, rings=5)]
    parts += [blob("ring", (0.40, 0.10, 0.40), (0, -1.62, 2.66), M(DARK), around=12, rings=6), blob("pane", (0.29, 0.10, 0.29), (0, -1.68, 2.66), M(WARM), around=12, rings=6)]
    parts += [box((0.55, 0.55, 1.5), (1.15, 0.5, 3.75), ("brick", "#b9705a")), blob("cap", (0.42, 0.42, 0.18), (1.15, 0.5, 4.52), M(SNOW), around=9, rings=5)]
    parts.append(blob("heap", (3.1, 2.7, 0.34), (0, -0.2, -0.05), M(SNOW), around=14, rings=6))
    for k in range(5):  # skis against the wall, wood for the stove
        parts.append(log((2.35, -1.2 + k * 0.32, 0.38), (3.1, -1.2 + k * 0.32, 0.38), 0.15, DARK if k % 2 else WOOD, 6))
    for k in range(4):
        parts.append(log((2.35, -1.04 + k * 0.32, 0.64), (3.1, -1.04 + k * 0.32, 0.64), 0.15, WOOD, 6))
    parts.append(blob("cap", (0.45, 0.85, 0.12), (2.72, -0.55, 0.82), M(SNOW), around=9, rings=5))
    finish("Hut", parts, dirt=0.15)


def bridge():
    """An arched wooden bridge over the track (stretched sideways for a wider one): its deck is 5.4 m above the ice in the middle."""
    def deck(x):
        return 5.4 - 1.35 * (x / 6.4) ** 2
    xs = np.linspace(-6.4, 6.4, 13)
    parts = []
    for y in (-0.8, 0.8):
        parts.append(tube("beam", [(x, y, deck(x) - 0.12) for x in xs], 0.15, M(DARK), around=6, steps=1))
        parts.append(tube("rail", [(x, y, deck(x) + 0.85) for x in xs], 0.075, M(WOOD), around=6, steps=1))
        parts.append(tube("snow", [(x, y, deck(x) + 0.94) for x in xs], 0.085, M(SNOW), around=6, steps=1))
        for x in xs[::2]:
            parts.append(log((x, y, deck(x) - 0.2), (x, y, deck(x) + 0.98), 0.085, WOOD, 6))
        for s in (-1, 1):  # struts
            parts.append(log((s * 5.7, y, 1.2), (s * 3.2, y, deck(3.2) - 0.1), 0.12, WOOD, 6))
            parts.append(log((s * 5.7, y, -0.6), (s * 5.7, y, deck(5.7)), 0.17, WOOD, 7))
    for x in np.linspace(-6.2, 6.2, 20):
        parts.append(box((0.54, 1.75, 0.09), (x, 0, deck(x)), WOOD if round(x * 10) % 3 else DARK, roll=math.atan(2 * 1.35 * x / 6.4 ** 2)))
    parts.append(sheet("snow", lambda u, v: (-6.3 + 12.6 * u, -0.62 + 1.24 * v, deck(-6.3 + 12.6 * u) + 0.05 + 0.12 * math.sin(math.pi * v)), 12, 4, M(SNOW)))
    for s in (-1, 1):
        parts.append(bump((4.6, 4.4), 4.3, (s * 8.9, 0.2, -0.3)))
        parts.append(bump((1.6, 1.6), 1.0, (s * 6.3, -1.9, -0.1), around=10))
    for k in range(9):
        x = -4.4 + k * 1.1
        tri = [(x - 0.26, -0.98, deck(x) + 0.74), (x + 0.26, -0.98, deck(x) + 0.74), (x, -0.98, deck(x) + 0.14)]
        parts.append(_object("flag", tri + tri, [(0, 1, 2), (5, 4, 3)], M(FLAGS[k % 4])))
    finish("Bridge", parts)


def lift():
    """A cable railway across the track: two towers and the cables, 8 m high; the cabins are moved by the game."""
    parts = []
    for s in (-1, 1):
        x = 12.0 * s
        for dy in (-0.7, 0.7):
            parts.append(log((x, dy * 1.5, -1.0), (x, dy * 0.6, 9.0), 0.17, WOOD, 7))
        for z in (2.0, 4.4, 6.8):
            w = 1.05 - z * 0.065
            parts.append(log((x, -w, z), (x, w, z), 0.10, DARK, 6))
        parts += [box((0.5, 3.2, 0.32), (x, 0, 9.05), RED), blob("cap", (0.36, 1.7, 0.20), (x, 0, 9.24), M(SNOW), around=9, rings=5)]
        for y in (-1.3, 1.3):
            parts.append(tube("wheel", [(x + 0.42 * math.cos(a), y, 9.0 + 0.42 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 10, endpoint=False)], 0.09, M(FLAGS[1]), around=5, steps=1, closed=True, up=(0, 1, 0)))
        parts.append(blob("heap", (1.5, 1.9, 0.8), (x, 0, -0.1), M(SNOW), around=10, rings=6))
    for y in (-1.3, 1.3):
        parts.append(tube("cable", [(x, y, 8.6 + 0.5 * (x / 12.0) ** 2) for x in np.linspace(-26, 26, 14)], 0.04, M(COAL), around=4, steps=1))
    finish("Lift", parts)


def cabin(name, color):
    """A round cabin with a penguin that looks out; it hangs from (0, 0, 0)."""
    glass, coat, white = ("glass", "#c9efff"), ("coat", "#3b4058"), ("belly", "#ffffff")
    parts = [log((0, 0, 0), (0, 0, -0.75), 0.05, COAL, 6), blob("body", (0.95, 0.80, 0.80), (0, 0, -1.55), M(color), around=16, rings=10),
             turned([(0.90, -1.02), (0.70, -0.80), (0.05, -0.68)], SNOW, 14), box((1.35, 0.9, 0.10), (0, 0, -2.36), DARK)]
    for s in (-1, 1):
        parts.append(blob("glass", (0.66, 0.10, 0.36), (0, -0.70 * s, -1.40), M(glass), around=12, rings=6))
        parts.append(blob("band", (0.70, 0.12, 0.07), (0, -0.74 * s, -1.80), M(FLAGS[1]), around=10, rings=5))
        for x, w in ((-0.24, 0.23), (0.27, 0.19)):
            y = -0.73 * s
            parts += [blob("head", (w, 0.10, w * 1.05), (x, y, -1.47), M(coat), around=9, rings=6), blob("face", (w * 0.75, 0.09, w * 0.66), (x, y - 0.045 * s, -1.50), M(white), around=9, rings=5),
                      blob("beak", (0.05, 0.10, 0.035), (x, y - 0.10 * s, -1.53), M(CARROT), around=6, rings=4)]
            for e in (-1, 1):
                parts.append(blob("eye", (0.028, 0.02, 0.036), (x + e * w * 0.36, y - 0.125 * s, -1.45), M(COAL), around=5, rings=4))
    finish(name, parts)


def hare():
    """A white mountain hare with a carrot; hops."""
    fur, pink = ("fur", "#ffffff"), ("pink", "#ffb9c0")
    parts = [blob("body", (0.30, 0.38, 0.30), (0, 0.08, 0.30), M(fur), around=11, rings=8), blob("head", (0.22, 0.23, 0.21), (0, -0.26, 0.60), M(fur), around=11, rings=8),
             blob("tail", (0.11, 0.11, 0.11), (0, 0.46, 0.32), M(fur), around=7, rings=5), blob("nose", (0.035, 0.03, 0.028), (0, -0.485, 0.61), M(pink), around=6, rings=4)]
    for x in (-1, 1):
        parts += [blob("ear", (0.065, 0.05, 0.25), (0.10 * x, -0.20, 0.96), M(fur), rot=(0.12, 0.16 * x, 0), around=8, rings=6), blob("ear", (0.036, 0.03, 0.18), (0.104 * x, -0.242, 0.95), M(pink), rot=(0.12, 0.16 * x, 0), around=6, rings=5),
                  blob("eye", (0.032, 0.022, 0.042), (0.10 * x, -0.450, 0.67), M(COAL), around=6, rings=5), blob("paw", (0.10, 0.17, 0.07), (0.17 * x, -0.20, 0.07), M(fur), around=7, rings=5),
                  blob("hand", (0.06, 0.10, 0.06), (0.10 * x, -0.33, 0.36), M(fur), around=7, rings=5)]
    parts += [blob("carrot", (0.055, 0.055, 0.19), (0.05, -0.43, 0.36), M(CARROT), rot=(0, 0.9, 0), around=7, rings=6), blob("leaf", (0.07, 0.04, 0.09), (0.22, -0.43, 0.48), M(GREEN), rot=(0, 0.9, 0), around=6, rings=4)]
    finish("Hare", parts, moves=lambda p: 1.0)


def arch():
    """The gate into the mountains: heavy posts, a beam with thick snow, three white peaks and a sun on it, bunting below."""
    parts = []
    for s in (-1, 1):
        for x, y, tall in ((4.05, 0.0, 5.2), (4.65, 0.25, 4.3)):
            parts += [turned([(0.34, -0.6), (0.27, tall)], WOOD, 9), blob("cap", (0.40, 0.40, 0.22), (0, 0, tall), M(SNOW), around=10, rings=6)]
            for part in parts[-2:]:
                put(part, (s * x, y, 0))
        for z in (1.1, 1.3, 3.75, 3.95):
            parts.append(put(turned([(0.29, z - 0.10), (0.38, z), (0.29, z + 0.10)], ROPE, 9), (s * 4.05, 0, 0)))
        parts += [blob("heap", (1.35, 1.2, 0.75), (s * 4.7, -0.3, 0.1), M(SNOW), around=12, rings=6), blob("heap", (0.9, 0.8, 0.45), (s * 5.9, -0.8, 0.1), M(SNOW), around=10, rings=5),
                  log((s * 4.0, 0, 3.3), (s * 2.9, 0, 4.35), 0.16, DARK, 7)]
        for r, low, h in ((1.05, 0.5, 1.3), (0.78, 1.25, 1.2), (0.48, 1.95, 1.05)):
            parts += [put(turned([(r * 0.25, low + 0.1), (r, low), (r * 0.72, low + 0.32)], GREEN, 12, 0.12, 6), (s * 5.9, 0.9, 0.3), low), put(turned([(r * 0.93, low + 0.15), (r * 0.80, low + 0.36), (0.03, low + h)], SNOW, 12, 0.12, 6), (s * 5.9, 0.9, 0.3), low)]
    parts += [log((-4.9, 0, 4.5), (4.9, 0, 4.5), 0.27, WOOD, 9), tube("snow", [(x, 0, 4.76 + 0.04 * math.sin(x * 3)) for x in np.linspace(-4.7, 4.7, 13)], 0.24, M(SNOW), around=8, steps=1)]
    parts.append(blob("sun", (0.95, 0.16, 0.95), (1.0, 0.18, 6.0), M(("glowsun", "#ffd34d")), around=16, rings=10))
    for x, w, h in ((-1.35, 1.45, 1.75), (0.35, 1.75, 2.25), (1.9, 1.2, 1.35)):
        y = -0.08 * w
        parts.append(turned([(w, 0), (w * 0.52, h * 0.52), (w * 0.20, h * 0.84), (0.02, h)], ("rock", "#86a6cf"), 12))
        put(parts[-1], (x, y, 4.72), 0.2, (1, 0.35, 1))
        parts.append(turned([(w * 0.62, h * 0.46), (w * 0.42, h * 0.66), (w * 0.22, h * 0.88), (0.02, h * 1.06)], SNOW, 12, 0.35, 4))
        put(parts[-1], (x, y, 4.72), 0.2, (1, 0.45, 1))
    line = lambda x: 4.05 - 0.85 * (1 - (x / 3.7) ** 2)  # noqa: E731
    parts.append(tube("line", [(x, -0.35, line(x)) for x in np.linspace(-3.7, 3.7, 11)], 0.035, M(ROPE), around=5, steps=1))
    for i in range(11):
        x = -3.35 + i * 0.67
        tri = [(x - 0.26, -0.37, line(x)), (x + 0.26, -0.37, line(x)), (x, -0.39, line(x) - 0.60)]
        parts.append(_object("flag", tri + tri, [(0, 1, 2), (5, 4, 3)], M(FLAGS[i % 4])))
    finish("Arch", parts, moves=lambda p: 0.0)


def horizon():
    """Mountains 215 m away, soft hills and a wood at their feet: from 105 degrees on the left to 105 on the right."""
    snow, rock = ("snow", "#ffffff"), ("far", "#7f9dcc")
    pieces = []
    for k, (a, tall, size) in enumerate(((-96, 34, 44), (-72, 46, 50), (-50, 30, 36), (-31, 50, 46), (-13, 26, 32), (4, 20, 30), (17, 36, 38), (34, 54, 50), (57, 32, 40), (76, 48, 50), (98, 36, 44))):
        x, y = around(a, 214 if tall > 40 else 206)
        pieces.append(mountain((x, y, -3), size, tall * 0.84, k + 3, snow, rock, around=24, rings=9, clear=0.94, foot=0.10))
        # the wide side of a mountain looks at the penguin
        part = pieces[-1][0]
        part.data.transform(__import__("mathutils").Matrix.Translation((x, y, 0)) @ __import__("mathutils").Matrix.Rotation(-math.radians(a), 4, "Z") @ __import__("mathutils").Matrix.Translation((-x, -y, 0)))
    n = 60

    def low(u, v):
        a = -108 + 216 * u
        x, y = around(a, 196 - 8 * (1 - v))
        return (x, y, -3 + v * (8.5 + 2.6 * math.sin(a * 0.13) + 1.5 * math.sin(a * 0.31 + 1)))
    hills = sheet("hills", low, n, 2, M(snow))
    white = linear("#f2f8ff")
    pieces.append((hills, [(*white, (0.10, 0.45, 0.72)[j]) for j in range(3) for _ in range(n + 1)]))
    rng = random.Random(8)
    for _ in range(26):
        middle = rng.uniform(-104, 104)
        for _ in range(rng.randint(3, 6)):
            a = middle + rng.gauss(0, 2.2)
            x, y = around(a, rng.uniform(184, 193))
            pieces.append(far_pine((x, y, -1 + 3.2 * rng.random()), rng.uniform(7, 13), linear("#4f9a86"), 0.72, 0.3))
    skyline("Range", pieces)


def cloud():
    parts = []
    for x, y, z, r in ((0, 0, 0.6, 6.4), (-8.4, 0, -1.2, 4.6), (8.8, 0, -1.0, 5.0), (-4.2, -1, 2.6, 4.6), (4.4, -1, 3.0, 4.4), (15.5, 0, -2.4, 3.2), (-15.0, 0, -2.6, 2.9)):
        parts.append(blob("puff", (r * 1.12, r * 0.5, r * 0.82), (x, y, z), M(SNOW), around=11, rings=6))
    for part in parts:  # a flat bottom
        for v in part.data.vertices:
            v.co.z = max(v.co.z, -3.6 + (v.co.z + 3.6) * 0.12)
    finish("Cloud", parts, alpha=0.90, tint=lambda p, c: 0.55 * c + 0.45)


pine("Pine", GREEN)
pine("Smallpine", GREEN, around=8, small=True)
fence()
pole()
bunting()
stones()
hill(GREEN)
hut()
bridge()
lift()
cabin("CabinA", RED)
cabin("CabinB", ("blue", "#4a94de"))
hare()
fans()
snowman(RED, FLAGS[2])
ramp()
arch()
horizon()
cloud()
export("slide/mountain")
