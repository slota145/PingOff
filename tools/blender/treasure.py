"""The daily treasure (assets/models/treasure.glb): a chest with a lid that opens round its hinge, and the things found inside
(Find<Name>, about half a metre tall, standing on z = 0). Run through tools/blender/build.sh; pictures: tools/shop_pictures.gd.
Blender axes: Z up, everything looks towards -Y."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapes import _object, blob, crystal, export, join, material, reset, sheet, tube  # noqa: E402

reset()
WOOD = material("wood", "#a9683a", 0.8)
DARK = material("dark", "#7d4a2a", 0.85)
GOLD = material("gold", "#ffc21f", 0.3)
AMBER = material("amber", "#e8940f", 0.35)
WHITE = material("white", "#ffffff", 0.5)
COAL = material("coal", "#2c2a33", 0.5)
RED = material("red", "#ef4550", 0.45)
BLUE = material("blue", "#3f8fe0", 0.4)
STEEL = material("steel", "#8fa3b8", 0.35)


def finish(name, parts, at=(0, 0, 0)):
    join(parts[0], parts[1:])
    parts[0].name = parts[0].data.name = name
    parts[0].location = at


def ring(points, radius, mat, around=8, steps=2, up=(0, 0, 1)):
    return tube("ring", points, radius, mat, around=around, steps=steps, closed=True, up=up)


def circle(r, z=0.0, n=20, y=None, x=0.0):
    """A flat circle, or an upright one facing the player when y is given."""
    out = []
    for a in np.linspace(0, 2 * math.pi, n, endpoint=False):
        out.append((x + r * math.cos(a), r * math.sin(a), z) if y is None else (x + r * math.cos(a), y, z + r * math.sin(a)))
    return out


def turned(name, profile, mat, around=24):
    n = len(profile) - 1

    def point(u, v):
        k = min(int(v * n), n - 1)
        t = v * n - k
        a = 2 * math.pi * u
        r = profile[k][0] * (1 - t) + profile[k + 1][0] * t
        return (r * math.cos(a), r * math.sin(a), profile[k][1] * (1 - t) + profile[k + 1][1] * t)
    return sheet(name, point, around, n, mat, closed=True, caps=True)


def box(name, x0, x1, y0, y1, z0, z1, mat):
    v = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    return _object(name, v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat)


# the chest: 1.1 m wide, 0.7 deep; hinge at the back
W, D, H = 0.55, 0.36, 0.46


def chest():
    parts = [box("bottom", -W, W, -D, D, 0.0, 0.05, DARK)]
    for i in range(3):  # planks all round, empty inside
        z0, z1 = 0.03 + i * 0.143, 0.03 + (i + 1) * 0.143 - 0.012
        parts += [box("plank", -W, W, -D, -D + 0.05, z0, z1, WOOD), box("plank", -W, W, D - 0.05, D, z0, z1, WOOD),
                  box("plank", -W, -W + 0.05, -D + 0.05, D - 0.05, z0, z1, WOOD), box("plank", W - 0.05, W, -D + 0.05, D - 0.05, z0, z1, WOOD)]
    parts.append(box("inside", -W + 0.04, W - 0.04, -D + 0.04, D - 0.04, 0.04, H - 0.05, DARK))
    for x in (-W - 0.012, W - 0.088):
        parts += [box("band", x, x + 0.10, -D - 0.015, -D + 0.05, 0.0, H, GOLD), box("band", x, x + 0.10, D - 0.05, D + 0.015, 0.0, H, GOLD)]
    parts += [box("band", s * W - 0.015, s * W + 0.015, -D, D, H - 0.07, H, GOLD) for s in (-1, 1)]
    parts.append(box("edge", -W, W, -D - 0.012, -D + 0.04, H - 0.05, H, GOLD))
    for i in range(26):  # a heap of coins right under the lid
        a, r = i * 2.4, 0.075 * math.sqrt(i)
        parts.append(blob("coin", (0.095, 0.095, 0.022), (r * 1.15 * math.cos(a), r * 0.62 * math.sin(a), 0.47 - 0.10 * r), GOLD if i % 3 else AMBER,
                          rot=(0.5 * math.sin(i * 1.7), 0.5 * math.cos(i * 2.3), 0), around=12, rings=5))
    finish("Chest", parts)


def lid():
    parts = []

    def dome(half_x, r, mat, x=0.0, name="dome"):
        def point(u, v):
            a = math.pi * u
            return (x + half_x * (2 * v - 1), -D + D * (1 - math.cos(math.pi - a)) - 0.0 - D, r * math.sin(a))
        # an arch over the depth: y from -2D (front) to 0 (hinge)
        def arch(u, v):
            a = math.pi * u
            return (x + half_x * (2 * v - 1), -D + (D + r - 0.26) * math.cos(a), r * math.sin(a))
        return sheet(name, arch, 14, 1, mat, both=True)
    parts.append(dome(W, 0.26, WOOD))
    for s in (-1, 1):
        parts.append(dome(0.05, 0.285, GOLD, x=s * (W - 0.05)))
        side = [(s * W, -D + D * math.cos(math.pi * i / 14), 0.26 * math.sin(math.pi * i / 14)) for i in range(15)]
        parts += [_object("side", side, [tuple(range(15))], WOOD), _object("side", side, [tuple(reversed(range(15)))], WOOD)]
    parts.append(box("edge", -W, W, -2 * D - 0.012, -2 * D + 0.03, -0.005, 0.05, GOLD))
    parts.append(box("lock", -0.09, 0.09, -2 * D - 0.05, -2 * D, -0.13, 0.07, GOLD))
    parts.append(blob("key", (0.028, 0.02, 0.028), (0, -2 * D - 0.055, -0.01), COAL, around=10, rings=6))
    parts.append(box("slot", -0.012, 0.012, -2 * D - 0.06, -2 * D - 0.045, -0.075, -0.01, COAL))
    finish("ChestLid", parts, (0, D, H))


def shell():
    pink, light = material("shell", "#ff9fb0", 0.35), material("shell2", "#ffe0da", 0.35)
    parts = []
    for i in range(7):
        a = (i - 3) * 0.36
        parts.append(tube("rib", [(0, 0, 0.05), (0.16 * math.sin(a), -0.09, 0.05 + 0.22 * math.cos(a)), (0.34 * math.sin(a), -0.03, 0.06 + 0.42 * math.cos(a))], [0.03, 0.062, 0.078], pink if i % 2 else light, around=10, steps=3))
    parts += [blob("foot", (0.10, 0.06, 0.055), (0.07 * s, 0, 0.05), pink, around=10, rings=7) for s in (-1, 1)]
    finish("FindShell", parts)


def pearl():
    shellish, inner = material("oyster", "#7f8fb0", 0.7), material("inner", "#e8dcf5", 0.3)
    parts = [blob("low", (0.32, 0.27, 0.11), (0, 0, 0.09), shellish, around=18, rings=10), blob("in", (0.28, 0.23, 0.07), (0, -0.01, 0.145), inner, around=18, rings=8)]
    parts += [blob("up", (0.32, 0.10, 0.27), (0, 0.20, 0.33), shellish, rot=(-0.35, 0, 0), around=18, rings=10), blob("in", (0.27, 0.07, 0.22), (0, 0.155, 0.325), inner, rot=(-0.35, 0, 0), around=18, rings=10)]
    parts += [blob("pearl", (0.115, 0.115, 0.115), (0, -0.03, 0.27), material("pearl", "#fff6fb", 0.08), around=20, rings=12), blob("shine", (0.03, 0.02, 0.035), (-0.045, -0.13, 0.32), WHITE, around=8, rings=6)]
    finish("FindPearl", parts)


def crown():
    parts = [turned("band", [(0.24, 0.03), (0.255, 0.03), (0.265, 0.17), (0.25, 0.17)], GOLD)]
    parts += [ring(circle(0.258, 0.04), 0.026, AMBER), ring(circle(0.266, 0.165), 0.022, AMBER)]
    for i in range(6):
        a = 2 * math.pi * i / 6 - math.pi / 2
        c, s = math.cos(a), math.sin(a)
        b, d = math.cos(a + 0.42), math.sin(a + 0.42)
        e, f = math.cos(a - 0.42), math.sin(a - 0.42)
        tip = (0.30 * c, 0.30 * s, 0.42)
        for out in (0.264, 0.246):
            parts.append(_object("spike", [(out * e, out * f, 0.15), (out * b, out * d, 0.15), tip, (out * c, out * s, 0.15)], [(0, 3, 2), (3, 1, 2)] if out > 0.25 else [(3, 0, 2), (1, 3, 2)], GOLD))
        parts.append(blob("ball", (0.038, 0.038, 0.038), tip, RED if i % 2 else BLUE, around=10, rings=7))
        parts.append(blob("gem", (0.034, 0.034, 0.042), (0.268 * c, 0.268 * s, 0.10), BLUE if i % 2 else RED, around=8, rings=6))
    finish("FindCrown", parts)


def anchor():
    parts = [tube("shaft", [(0, 0, 0.06), (0, 0.0, 0.30), (0, 0, 0.47)], 0.036, STEEL, around=10, up=(0, 1, 0))]
    parts.append(tube("arms", [(0.25 * math.sin(a), 0, 0.285 - 0.24 * math.cos(a)) for a in np.linspace(-1.35, 1.35, 9)], [0.02, 0.032, 0.036, 0.038, 0.040, 0.038, 0.036, 0.032, 0.02], STEEL, around=10, up=(0, 1, 0)))
    for s in (-1, 1):
        parts.append(blob("fluke", (0.075, 0.03, 0.065), (0.235 * s, 0, 0.25), STEEL, rot=(0, 0.6 * s, 0), around=8, rings=6))
    parts.append(tube("bar", [(-0.15, 0, 0.40), (0.15, 0, 0.40)], 0.028, DARK, around=8))
    parts.append(ring([(0.065 * math.cos(a), 0, 0.535 + 0.065 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)], 0.02, STEEL, up=(0, 1, 0)))
    rope = [(0.075 * math.cos(t), -0.05 * math.sin(t) - 0.0, 0.14 + 0.022 * t) for t in np.linspace(0, 4 * math.pi, 26)]
    parts.append(tube("rope", rope, 0.018, material("rope", "#e0b77c", 0.9), around=6, steps=1))
    finish("FindAnchor", parts)


def teddy():
    fur, light = material("fur", "#b9783f", 0.95), material("furlight", "#f0cf9f", 0.95)
    parts = [blob("body", (0.155, 0.135, 0.165), (0, 0, 0.17), fur, around=18, rings=12), blob("tummy", (0.10, 0.05, 0.11), (0, -0.10, 0.17), light, around=14, rings=8),
             blob("head", (0.150, 0.135, 0.135), (0, -0.01, 0.40), fur, around=18, rings=12), blob("nose", (0.065, 0.05, 0.05), (0, -0.13, 0.375), light, around=12, rings=8), blob("tip", (0.024, 0.018, 0.018), (0, -0.178, 0.392), COAL, around=8, rings=6)]
    for s in (-1, 1):
        parts += [blob("ear", (0.055, 0.03, 0.055), (0.115 * s, 0, 0.505), fur, around=12, rings=8), blob("inner", (0.034, 0.015, 0.034), (0.115 * s, -0.026, 0.505), light, around=10, rings=6),
                  blob("eye", (0.020, 0.012, 0.024), (0.055 * s, -0.132, 0.432), COAL, around=8, rings=6), blob("arm", (0.055, 0.055, 0.105), (0.165 * s, -0.04, 0.22), fur, rot=(0.3, 0.6 * s, 0), around=10, rings=8),
                  blob("leg", (0.065, 0.10, 0.065), (0.095 * s, -0.12, 0.065), fur, around=10, rings=8), blob("sole", (0.042, 0.02, 0.042), (0.095 * s, -0.21, 0.068), light, around=10, rings=6),
                  blob("bow", (0.055, 0.025, 0.036), (0.05 * s, -0.135, 0.285), RED, rot=(0, 0.3 * s, 0), around=10, rings=6)]
    finish("FindTeddy", parts)


def boot():
    brown, sole = material("boot", "#8c5a3c", 0.7), material("sole", "#4b352b", 0.9)
    parts = [turned("leg", [(0.105, 0.13), (0.115, 0.25), (0.125, 0.40), (0.135, 0.44), (0.105, 0.44), (0.09, 0.36)], brown, 18),
             blob("foot", (0.115, 0.21, 0.105), (0, -0.09, 0.115), brown, around=16, rings=10), blob("heel", (0.11, 0.11, 0.12), (0, 0.0, 0.12), brown, around=14, rings=9), blob("sole", (0.125, 0.23, 0.035), (0, -0.085, 0.03), sole, around=16, rings=6)]
    for i in range(3):
        parts.append(tube("lace", [(-0.06, -0.105 - 0.028 * (2 - i), 0.19 + 0.055 * i), (0.06, -0.112 - 0.028 * (2 - i), 0.205 + 0.055 * i)], 0.011, WHITE, around=5))
    for x, y, z in ((0.10, -0.06, 0.32), (-0.115, -0.02, 0.24)):
        parts.append(blob("patch", (0.02, 0.045, 0.045), (x, y, z), material("patch", "#5aa9a0", 0.9), around=8, rings=6))
    # a little fish looks out
    parts += [blob("fish", (0.055, 0.045, 0.075), (0, -0.005, 0.47), material("fish", "#ff9a3d", 0.5), around=12, rings=8)]
    parts += [blob("eye", (0.018, 0.012, 0.020), (0.028 * s, -0.043, 0.49), WHITE, around=8, rings=6) for s in (-1, 1)] + [blob("pupil", (0.010, 0.008, 0.012), (0.028 * s, -0.054, 0.49), COAL, around=6, rings=5) for s in (-1, 1)]
    finish("FindBoot", parts)


def compass():
    parts = [blob("case", (0.25, 0.055, 0.25), (0, 0, 0.27), GOLD, around=28, rings=8), blob("face", (0.205, 0.03, 0.205), (0, -0.038, 0.27), material("face", "#fdf6e0", 0.6), around=26, rings=6),
             ring(circle(0.225, 0.27, 24, y=-0.03), 0.024, AMBER, up=(0, 1, 0)), ring(circle(0.045, 0.565, 12, y=0.0), 0.015, GOLD, up=(0, 1, 0))]
    for s, mat in ((1, RED), (-1, BLUE)):
        c, d = math.sin(0.55) * s, math.cos(0.55) * s
        parts.append(_object("needle", [(-0.042 * math.cos(0.55), -0.082, 0.27 + 0.042 * math.sin(0.55)), (0.042 * math.cos(0.55), -0.082, 0.27 - 0.042 * math.sin(0.55)), (0.165 * c, -0.074, 0.27 + 0.165 * d)], [(0, 1, 2) if s > 0 else (1, 0, 2)], mat))
    parts.append(blob("pin", (0.022, 0.015, 0.022), (0, -0.085, 0.27), GOLD, around=8, rings=6))
    parts += [blob("mark", (0.012, 0.008, 0.024), (0.175 * math.sin(a), -0.062, 0.27 + 0.175 * math.cos(a)), COAL, rot=(0, a, 0), around=6, rings=5) for a in (0, math.pi / 2, math.pi, 3 * math.pi / 2)]
    finish("FindCompass", parts)


def bottle():
    glass = material("glass", "#7fd6b8", 0.1)
    parts = [turned("glass", [(0.10, 0.02), (0.125, 0.05), (0.125, 0.27), (0.10, 0.34), (0.048, 0.39), (0.045, 0.46), (0.056, 0.465), (0.056, 0.49), (0.04, 0.49)], glass, 22), blob("cork", (0.040, 0.040, 0.05), (0, 0, 0.505), material("cork", "#c99763", 0.9), around=10, rings=7)]
    parts.append(tube("map", [(-0.06, -0.128, 0.09), (0.0, -0.137, 0.17), (0.055, -0.128, 0.26)], 0.055, material("paper", "#f7e6bd", 0.9), around=10, wide=1.0))
    parts.append(ring([(0.055 * math.cos(a) * 0.9 - 0.0, -0.137 + 0.06 * math.sin(a), 0.17 + 0.03 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)], 0.013, RED, up=(0, 1, 0)))
    parts.append(blob("shine", (0.014, 0.01, 0.07), (-0.095, -0.085, 0.24), WHITE, around=6, rings=6))
    finish("FindBottle", parts)


def snowglobe():
    parts = [turned("stand", [(0.19, 0.0), (0.20, 0.03), (0.165, 0.10), (0.16, 0.12)], RED), ring(circle(0.168, 0.115), 0.016, GOLD)]
    parts += [blob("globe", (0.205, 0.205, 0.205), (0, 0, 0.29), material("ice", "#bfe9fa", 0.05), around=26, rings=16)]
    # painted on the front of the glass: a snowman, a tree and flakes
    parts += [blob("snow", (0.155, 0.05, 0.05), (0, -0.152, 0.185), WHITE, around=16, rings=8), blob("man", (0.052, 0.03, 0.050), (-0.045, -0.186, 0.235), WHITE, around=12, rings=8), blob("man", (0.036, 0.024, 0.036), (-0.045, -0.196, 0.305), WHITE, around=12, rings=8),
              blob("nose", (0.007, 0.022, 0.007), (-0.045, -0.225, 0.303), material("carrot", "#f5862a"), around=6, rings=5)]
    parts += [blob("tree", (0.050 - 0.012 * i, 0.02, 0.040), (0.065, -0.186 + 0.003 * i, 0.235 + 0.045 * i), material("green", "#2f9a68", 0.9), around=10, rings=7) for i in range(3)]
    parts += [blob("flake", (0.010, 0.007, 0.010), (x, -0.19 + abs(x) * 0.5, z), WHITE, around=6, rings=5) for x, z in ((-0.10, 0.36), (0.0, 0.40), (0.09, 0.38), (0.02, 0.34), (-0.02, 0.44))]
    finish("FindGlobe", parts)


def fossil():
    stone, light = material("stone", "#9aa3ad", 0.95), material("bone", "#f4e3c0", 0.8)
    parts = [blob("stone", (0.29, 0.09, 0.25), (0, 0.02, 0.25), stone, around=11, rings=7)]
    curl = []
    for t in np.linspace(0, 4.4 * math.pi, 46):
        r = 0.022 + 0.0118 * t
        curl.append((r * math.cos(t), -0.075 + 0.035 * (r / 0.19) ** 2, 0.26 + r * math.sin(t)))
    parts.append(tube("curl", curl, list(np.linspace(0.014, 0.040, 46)), light, around=8, steps=1, up=(0, 1, 0)))
    finish("FindFossil", parts)


def gem():
    ice = material("gem", "#58d0ff", 0.05)
    parts = [blob("stone", (0.22, 0.17, 0.07), (0, 0, 0.05), material("stone", "#9aa3ad", 0.95), around=9, rings=6)]
    for x, tall, wide, mat in ((0, 0.50, 0.10, ice), (-0.13, 0.34, 0.075, material("gem2", "#b57bff", 0.05)), (0.13, 0.36, 0.075, material("gem3", "#ff7fc4", 0.05)), (0.05, 0.27, 0.06, ice)):
        parts.append(crystal("gem", (x * 0.7, -0.02 if x != 0.05 else -0.10, 0.05), (x * 0.9, 0.0, 1.0), tall, wide, mat))
    finish("FindGem", parts)


def star():
    gold = material("starfish", "#ff8a4c", 0.7)
    parts = [blob("middle", (0.12, 0.07, 0.12), (0, 0, 0.27), gold, around=14, rings=9)]
    for i in range(5):
        a = 2 * math.pi * i / 5 + math.pi / 2
        parts.append(tube("arm", [(0.05 * math.cos(a), 0, 0.27 + 0.05 * math.sin(a)), (0.15 * math.cos(a), -0.01, 0.27 + 0.15 * math.sin(a)), (0.255 * math.cos(a), 0, 0.27 + 0.255 * math.sin(a))], [0.085, 0.07, 0.035], gold, around=12, steps=3, up=(0, 1, 0)))
        parts += [blob("dot", (0.015, 0.012, 0.015), (r * math.cos(a), -0.068, 0.27 + r * math.sin(a)), material("dots", "#ffd9a8", 0.7), around=6, rings=5) for r in (0.10, 0.155)]
    for s in (-1, 1):
        parts += [blob("eye", (0.024, 0.014, 0.030), (0.045 * s, -0.070, 0.295), WHITE, around=8, rings=6), blob("pupil", (0.014, 0.010, 0.020), (0.045 * s, -0.082, 0.295), COAL, around=8, rings=6)]
    parts.append(tube("smile", [(-0.035, -0.073, 0.245), (0, -0.078, 0.230), (0.035, -0.073, 0.245)], 0.008, COAL, around=5))
    finish("FindStar", parts)


for thing in (chest, lid, shell, pearl, crown, anchor, teddy, boot, compass, bottle, snowglobe, fossil, gem, star):
    thing()
export("treasure")
for o in bpy.data.objects:
    print("model   %s: %d" % (o.name, sum(len(p.vertices) - 2 for p in o.data.polygons)))
