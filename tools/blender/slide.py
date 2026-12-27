"""Things on the belly slide (assets/models/slide.glb, docs/references/slide.jpg): every object is one mesh that
scripts/world/slide_track.gd puts along the track many times. Run through tools/blender/build.sh.
Blender axes: Z up, the penguin slides towards +Y (-Z in Godot) and sees the front (-Y) of everything."""
import math
import os
import random
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapes import _object, blob, export, join, linear, material, reset, sheet, tube  # noqa: E402

reset()
random.seed(11)
SNOW = material("snow", "#f6faff", 0.85)
SHADE = material("shade", "#d3e6f7", 0.85)
ICE = material("ice", "#a5dcf0", 0.25)
DEEP = material("deep", "#6fbfe0", 0.25)
GREEN = material("green", "#2f8a68", 0.9)
WOOD = material("wood", "#8b5a3a", 0.9)
ROPE = material("rope", "#cfa36a", 0.9)
GOLD = material("gold", "#ffc21f", 0.30)
AMBER = material("amber", "#e8940f", 0.35)
COAL = material("coal", "#2c2a33", 0.5)
CARROT = material("carrot", "#f5862a", 0.6)
FRAME = material("frame", "#4a5878", 0.5)
GLOW = material("glow", "#5ff4ff", 0.4)
FLAGS = [material("flag%d" % i, c, 0.8) for i, c in enumerate(("#e8504a", "#ffc93c", "#4a90d9"))]


def finish(name, parts):
    join(parts[0], parts[1:])
    parts[0].name = parts[0].data.name = name


def turned(name, profile, mat, around=16, wave=0.0, waves=6):
    """A solid of revolution round Z from (radius, z) points; wave makes the edge droop in lobes."""
    n = len(profile) - 1

    def point(u, v):
        k = min(int(v * n), n - 1)
        t = v * n - k
        r = profile[k][0] * (1 - t) + profile[k + 1][0] * t
        z = profile[k][1] * (1 - t) + profile[k + 1][1] * t
        a = 2 * math.pi * u
        lobe = abs(math.sin(a * waves / 2))
        return ((r * (1 + wave * 0.25 * lobe)) * math.cos(a), (r * (1 + wave * 0.25 * lobe)) * math.sin(a), z - wave * lobe * r)
    return sheet(name, point, around, n, mat, closed=True, caps=True)


def coin():
    """A gold coin with a fish, standing, 0.62 m wide. Dozens are seen at once: few triangles and one painted material."""
    r = 0.31
    parts = []
    for rad, thick, mat in ((r, 0.034, GOLD), (r * 0.80, 0.037, AMBER), (r * 0.76, 0.040, GOLD)):
        rows = ((0.0, -1), (0.94, -1), (1.0, -0.7), (1.0, 0.7), (0.94, 1), (0.0, 1)) if rad == r else ((0.0, -1), (1.0, -1), (1.0, 1), (0.0, 1))

        def rim(u, v, rad=rad, thick=thick, rows=rows):
            a = 2 * math.pi * u
            w, y = rows[round(v * (len(rows) - 1))]
            return (w * rad * math.cos(a), y * thick, w * rad * math.sin(a))
        parts.append(sheet("rim", rim, 20, len(rows) - 1, mat, closed=True))
    for y in (-1, 1):
        parts += [blob("fish", (0.115, 0.022, 0.070), (0.02 * -y, 0.045 * y, 0.0), AMBER, around=9, rings=6),
                  blob("tail", (0.030, 0.020, 0.065), (0.125 * y, 0.045 * y, 0.0), AMBER, around=6, rings=4),
                  blob("fin", (0.050, 0.018, 0.035), (0.0, 0.045 * y, 0.065), AMBER, around=6, rings=4),
                  blob("eye", (0.014, 0.012, 0.014), (-0.065 * y, 0.064 * y, 0.018), COAL, around=5, rings=3)]
    finish("Coin", parts)
    mesh = parts[0].data
    colors = {"gold": linear("#ffc21f"), "amber": linear("#e8940f"), "coal": linear("#2c2a33")}
    layer = mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
    mesh.color_attributes.active_color = layer
    for face in mesh.polygons:
        for k in face.loop_indices:
            layer.data[k].color = (*colors[mesh.materials[face.material_index].name][:3], 1.0)
        face.material_index = 0
    mesh.materials.clear()
    mesh.materials.append(material("coin", "#ffffff", 0.32))


def heart():
    red = material("heart", "#ff4767", 0.3)
    parts = [blob("half", (0.17, 0.11, 0.27), (0.092 * side, 0, 0.02), red, rot=(0, -0.68 * side, 0), around=18, rings=12) for side in (-1, 1)]
    parts.append(blob("shine", (0.035, 0.02, 0.055), (-0.15, -0.105, 0.13), material("white", "#ffffff"), rot=(0, 0.5, 0), around=8, rings=6))
    finish("Heart", parts)


def snowman():
    parts = [blob("low", (0.62, 0.60, 0.56), (0, 0, 0.46), SNOW, around=24, rings=14), blob("head", (0.43, 0.42, 0.41), (0, 0, 1.24), SNOW, around=24, rings=14)]
    for i in range(7):
        a = 2 * math.pi * i / 7
        parts.append(blob("heap", (0.24, 0.20, 0.13), (0.62 * math.cos(a), 0.58 * math.sin(a), 0.05), SNOW if i % 2 else SHADE, around=10, rings=6))
    for x in (-1, 1):
        parts.append(blob("eye", (0.052, 0.035, 0.066), (0.150 * x, -0.385, 1.33), COAL))
        parts.append(blob("shine", (0.016, 0.012, 0.018), (0.150 * x - 0.018, -0.418, 1.355), material("white", "#ffffff"), around=6, rings=5))
        parts.append(tube("arm", [(0.50 * x, 0, 0.72), (0.78 * x, -0.03, 0.92), (1.02 * x, -0.02, 1.16)], [0.038, 0.032, 0.022], WOOD, around=6))
        parts += [tube("finger", [(0.88 * x, -0.02, 1.02), (0.88 * x + dx, -0.03, 1.02 + dz)], 0.020, WOOD, around=5, steps=2) for dx, dz in ((0.20 * x, 0.02), (0.02 * x, 0.20))]
        parts.append(blob("blush", (0.065, 0.02, 0.040), (0.245 * x, -0.335, 1.20), material("blush", "#ffc1b8")))
    parts.append(blob("nose", (0.066, 0.21, 0.066), (0, -0.55, 1.23), CARROT, taper=0.9))
    for i in range(5):
        a = (i - 2) * 0.30
        parts.append(blob("mouth", (0.024, 0.020, 0.024), (0.36 * math.sin(a) * 0.62, -0.375 + abs(i - 2) * 0.012, 1.075 + 0.028 * (i - 2) ** 2 * 0.5), COAL, around=7, rings=5))
    for z in (0.44, 0.68):
        parts.append(blob("button", (0.045, 0.03, 0.045), (0, -0.60 + abs(z - 0.46) * 0.22, z), COAL, around=8, rings=6))
    finish("Snowman", parts)


def ramp():
    """1.3 m to each side, 4.5 m long, 1.1 m high at the lip; the shape is known to slide_track.gd too."""
    def top(u, v):
        x = (u - 0.5) * 2
        edge = max(0.0, abs(x) - 0.86) / 0.14
        z = 1.1 * v ** 1.5
        return (x * (1.30 + 0.14 * edge + 0.06 * math.sin(v * 9 + x * 3) * edge), v * 4.5, z * (1 - edge * edge) - 0.03 + 0.05 * (1 - edge) * min(1, v * 8))
    parts = [sheet("top", top, 24, 18, SNOW)]

    def back(u, v):
        x = (u - 0.5) * 2
        return (x * 1.40, 4.5 - 0.10 * math.sin(math.pi * v), 1.12 * v * max(0.0, 1 - max(0.0, abs(x) - 0.86) / 0.14) ** 0.5)
    wall = sheet("back", back, 16, 5, ICE)
    wall.data.flip_normals()
    parts.append(wall)
    for s in (-1, 1):  # blue ice looks out from under the snow
        parts += [blob("side", (0.13, 0.75, 0.20 + 0.18 * i), (1.33 * s, 2.2 + i * 1.0, 0.05 + 0.10 * i), ICE if i % 2 else DEEP, around=10, rings=7) for i in range(3)]
    finish("Ramp", parts)


def boost():
    """The glowing strip that makes the penguin faster: 2.2 x 1.6 m."""
    def plate(half_x, y0, y1, z, mat):
        return _object("plate", [(-half_x, y0, z), (half_x, y0, z), (half_x, y1, z), (-half_x, y1, z)], [(0, 1, 2, 3)], mat)
    parts = [blob("frame", (1.20, 1.0, 0.045), (0, 0, 0), FRAME, around=4, rings=2)]
    parts[0].data.clear_geometry()
    parts[0].data.from_pydata([(x * 1.18, y * 0.92, z) for z in (0.0, 0.06) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [],
                              [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    parts[0].data.uv_layers.new(name="UVMap")
    parts.append(plate(1.06, -0.80, 0.80, 0.064, material("glass", "#17506f", 0.2)))
    for x in (-0.62, 0.0, 0.62):  # arrows pointing down the track
        for y in (-0.45, 0.20):
            w, d, t = 0.27, 0.27, 0.23
            parts.append(_object("arrow", [(x - w, y - d / 2, 0.07), (x, y + d / 2, 0.07), (x + w, y - d / 2, 0.07), (x + w, y - d / 2 + t, 0.07), (x, y + d / 2 + t, 0.07), (x - w, y - d / 2 + t, 0.07)],
                                 [(0, 1, 4, 5), (1, 2, 3, 4)], GLOW))
    finish("Boost", parts)


def pine():
    parts = [blob("trunk", (0.26, 0.26, 0.7), (0, 0, 0.45), WOOD, around=10, rings=6)]
    for k, (r, z, h) in enumerate(((1.45, 0.95, 1.25), (1.16, 1.75, 1.15), (0.86, 2.50, 1.05), (0.54, 3.18, 1.0))):
        parts.append(turned("green", [(0.05, z - 0.02), (r * 0.98, z), (r * 0.72, z + 0.32), (0.10, z + h)], GREEN, 20, 0.16, 7))
        parts.append(turned("cap", [(0.05, z + 0.16), (r * 0.88, z + 0.17), (r * 0.80, z + 0.34), (r * 0.42, z + 0.72), (0.08, z + h + 0.10)], SNOW, 20, 0.12, 7))
    parts.append(blob("tip", (0.12, 0.12, 0.20), (0, 0, 4.25), SNOW, around=10, rings=6))
    finish("Pine", parts)


def post():
    parts = [turned("post", [(0.13, -0.4), (0.125, 0.86), (0.115, 0.90)], WOOD, 10), blob("cap", (0.17, 0.17, 0.09), (0, 0, 0.92), SNOW, around=12, rings=7)]
    for z in (0.60, 0.66):
        ring = [(0.137 * math.cos(a), 0.137 * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, 10, endpoint=False)]
        parts.append(tube("ring", ring, 0.035, ROPE, around=6, steps=1, closed=True))
    finish("Post", parts)
    # a rope one metre long towards +Y; the game stretches it between two posts
    finish("Rope", [tube("rope", [(0, t, 0.63 - 0.24 * 4 * t * (1 - t)) for t in np.linspace(0, 1, 7)], 0.036, ROPE, around=6, steps=1)])


def arch():
    """The finish: a gate of ice blocks with snow on top and bunting."""
    parts = []
    count = 13
    for i in range(count):
        a = math.pi * i / (count - 1)
        x, z = 4.0 * math.cos(a), 0.6 + 3.9 * math.sin(a)
        s = 0.95 - 0.25 * math.sin(a)
        jitter = [random.uniform(0.85, 1.15) for _ in range(3)]

        def stone(u, v, s=s, j=jitter):
            t = math.pi * v
            b = 2 * math.pi * (u + 0.125)
            k = max(abs(math.cos(b)), abs(math.sin(b))) ** -0.6 * (0.0 if v in (0.0, 1.0) else 1.0) * (0.72 + 0.28 * math.sin(t))
            return (k * math.cos(b) * s * j[0], k * math.sin(b) * s * 0.8 * j[1], -math.cos(t) * s * j[2])
        block = sheet("stone", stone, 8, 4, DEEP if i % 3 == 1 else ICE, closed=True, flat=True)
        turn = -(a - math.pi / 2)
        block.data.transform(__import__("mathutils").Matrix.Translation((x, random.uniform(-0.1, 0.1), z)) @ __import__("mathutils").Matrix.Rotation(turn, 4, "Y"))
        parts.append(block)
        if 0.35 < a < math.pi - 0.35:
            parts.append(blob("snow", (0.78, 0.85, 0.34), (x * 1.10, 0, z + 0.62 * math.sin(a) + 0.12), SNOW, rot=(0, turn, 0), around=14, rings=8))
    for s in (-1, 1):
        parts += [blob("heap", (0.9 + 0.2 * i, 0.8, 0.45), (s * (4.4 + 0.5 * i), -0.5 + 0.9 * i, 0.1), SNOW, around=14, rings=8) for i in range(3)]
    line = [(x, -0.85, 3.55 - 0.75 * (1 - (x / 3.1) ** 2)) for x in np.linspace(-3.1, 3.1, 9)]
    parts.append(tube("line", line, 0.030, ROPE, around=6, steps=2))
    for i in range(9):
        x = -2.72 + i * 0.68
        z = 3.55 - 0.75 * (1 - (x / 3.1) ** 2)
        parts.append(_object("flag", [(x - 0.25, -0.88, z), (x + 0.25, -0.88, z), (x, -0.90, z - 0.56)], [(0, 1, 2)], FLAGS[i % 3]))
    finish("Arch", parts)


def iceberg():
    parts = []
    for x, y, r, h in ((0, 0, 3.4, 2.6), (2.9, 0.8, 2.3, 1.6), (-3.0, -0.4, 2.0, 1.1)):
        rough = [random.uniform(0.82, 1.15) for _ in range(9)]

        def rock(u, v, r=r, h=h, rough=rough):
            a = 2 * math.pi * u
            k = rough[round(u * 9) % 9]
            return (x + r * k * (1 - 0.18 * v) * math.cos(a), y + r * k * 0.8 * (1 - 0.18 * v) * math.sin(a), -0.6 + (h + 0.6) * v)
        parts.append(sheet("rock", rock, 9, 2, ICE, closed=True, flat=True))
        parts.append(blob("top", (r * 0.93, r * 0.76, 0.42), (x, y, h), SNOW, around=16, rings=8))
    finish("Iceberg", parts)


def magnet():
    """A red horseshoe with silver tips, open upwards."""
    red, steel = material("magnet", "#f0383e", 0.35), material("steel", "#e6eef5", 0.3)
    bow = [(0.27 * math.cos(a), 0, -0.06 + 0.27 * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 11)]
    parts = [tube("bow", [(-0.27, 0, 0.12)] + bow + [(0.27, 0, 0.12)], 0.105, red, around=14, steps=2, up=(0, 1, 0))]
    for x in (-0.27, 0.27):
        parts.append(tube("tip", [(x, 0, 0.11), (x, 0, 0.30)], 0.112, steel, around=14, steps=2, up=(0, 1, 0)))
    parts.append(blob("shine", (0.022, 0.02, 0.11), (-0.30, -0.092, -0.01), material("white", "#ffffff"), rot=(0, 0.25, 0), around=8, rings=6))
    finish("Magnet", parts)


def turbo():
    """A little rocket flying forwards and a bit up, with a flame."""
    white, red, blue = material("hull", "#f7fafc", 0.35), material("magnet", "#f0383e", 0.35), material("window", "#58c4f5", 0.2)
    hull = turned("hull", [(0.10, -0.34), (0.17, -0.22), (0.205, 0.0), (0.18, 0.17), (0.135, 0.28)], white, 20)
    nose = turned("nose", [(0.140, 0.27), (0.095, 0.37), (0.045, 0.44), (0.004, 0.48)], red, 20)
    parts = [hull, nose, blob("pane", (0.085, 0.03, 0.085), (0, -0.185, 0.07), blue), tube("ring", [(0.09 * math.cos(a), -0.195, 0.07 + 0.09 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)], 0.022, GOLD, around=6, steps=1, closed=True)]
    for i in range(4):
        a = math.pi / 2 * i
        parts.append(blob("fin", (0.12, 0.028, 0.19), (0.20 * math.cos(a), 0.20 * math.sin(a), -0.27), red, rot=(0, -0.45, a), around=12, rings=8))
    parts.append(blob("fire", (0.115, 0.115, 0.21), (0, 0, -0.45), AMBER, around=12, rings=8))
    parts.append(blob("fire", (0.065, 0.065, 0.15), (0, -0.07, -0.42), GOLD, around=10, rings=8))
    finish("Turbo", parts)
    bpy.data.objects["Turbo"].data.transform(__import__("mathutils").Matrix.Rotation(0.6, 4, "Y"))


def hole():
    """A round hole in the ice, 2.3 m wide, with a rim of snow and dark water."""
    parts = [blob("water", (1.12, 1.12, 0.05), (0, 0, 0.03), material("water", "#1f7fc0", 0.12), around=28, rings=6),
             blob("glow", (0.72, 0.72, 0.05), (0, 0, 0.055), material("water2", "#3fb4e8", 0.12), around=24, rings=6)]
    for i in range(14):
        a = 2 * math.pi * i / 14
        parts.append(blob("rim", (0.30 + 0.05 * (i % 3), 0.20, 0.13 + 0.03 * (i % 2)), (1.17 * math.cos(a), 1.17 * math.sin(a), 0.05), SNOW if i % 4 else ICE, rot=(0, 0, a + math.pi / 2), around=10, rings=7))
    for x, y, r in ((0.3, 0.25, 0.09), (-0.35, 0.4, 0.06), (0.15, -0.45, 0.07)):
        parts.append(blob("bubble", (r, r, r * 0.6), (x, y, 0.10), SHADE, around=8, rings=6))
    finish("Hole", parts)


def weed():
    parts = []
    for i in range(6):
        x, y, tall = random.uniform(-0.4, 0.4), random.uniform(-0.3, 0.3), random.uniform(1.3, 2.7)
        lean = random.uniform(-0.2, 0.2)
        line = [(x + lean * t + 0.13 * math.sin(t * 7 + i), y, tall * t - 0.1) for t in np.linspace(0, 1, 7)]
        parts.append(tube("leaf", line, [0.05, 0.10, 0.12, 0.12, 0.10, 0.07, 0.01], material("weed%d" % (i % 2), ("#2fae7a", "#6fcf5a")[i % 2], 0.6), around=6, steps=2, wide=1.8))
    finish("Weed", parts)


def coral():
    parts = []
    for i in range(7):
        a, far = random.uniform(-1, 1), random.uniform(0.7, 1.3)
        top = (0.75 * math.sin(a) * far, random.uniform(-0.3, 0.3), 1.05 * math.cos(a) * far)
        middle = (top[0] * 0.4, top[1] * 0.4, top[2] * 0.55)
        pink = material("coral", "#ff7f8e", 0.7)
        parts.append(tube("branch", [(0, 0, -0.15), middle, top], [0.15, 0.11, 0.09], pink, around=8, steps=3))
        parts.append(blob("bud", (0.14, 0.14, 0.14), top, material("bud", "#ffc2b8", 0.7), around=8, rings=6))
    finish("Coral", parts)


def rock():
    parts = [blob("rock", (0.9, 0.75, 0.55), (0, 0, 0.1), material("rock", "#6f8fb5", 0.9), around=9, rings=6), blob("rock", (0.5, 0.5, 0.38), (0.75, -0.2, 0), material("rock2", "#88a7c9", 0.9), around=8, rings=6)]
    arms = []
    for i in range(5):
        a = 2 * math.pi * i / 5
        arms.append(tube("arm", [(0.75, -0.55, 0.32), (0.75 + 0.24 * math.cos(a), -0.60, 0.32 + 0.24 * math.sin(a))], [0.09, 0.03], CARROT, around=7, steps=2))
    finish("Rock", parts + arms)


def fish():
    """An orange fish swimming to the left (-X)."""
    body, light = material("fish", "#ff9a3d", 0.5), material("fishlight", "#ffd98a", 0.5)
    parts = [blob("body", (0.30, 0.10, 0.17), (0, 0, 0), body, around=14, rings=10), blob("belly", (0.23, 0.085, 0.10), (-0.02, 0, -0.07), light, around=12, rings=8)]
    parts += [blob("tail", (0.15, 0.025, 0.07), (0.34, 0, 0.07 * s), body, rot=(0, -0.7 * s, 0), around=10, rings=6) for s in (-1, 1)]
    parts.append(blob("fin", (0.12, 0.022, 0.09), (0.02, 0, 0.17), light, rot=(0, 0.4, 0), around=8, rings=6))
    for s in (-1, 1):
        parts.append(blob("eye", (0.045, 0.02, 0.05), (-0.18, 0.082 * s, 0.045), material("white", "#ffffff"), around=8, rings=6))
        parts.append(blob("pupil", (0.026, 0.015, 0.032), (-0.19, 0.098 * s, 0.045), COAL, around=8, rings=6))
    finish("Fish", parts)


def whale():
    """A big friendly whale swimming to the left (-X)."""
    skin, light = material("whale", "#4a86c8", 0.6), material("whalelight", "#dff0fb", 0.6)
    parts = [blob("body", (2.6, 1.35, 1.25), (0, 0, 0), skin, around=28, rings=18), blob("belly", (2.25, 1.20, 0.95), (-0.18, 0, -0.42), light, around=24, rings=14)]
    parts.append(tube("tail", [(1.5, 0, 0), (2.7, 0, 0.35), (3.5, 0, 0.85)], [0.95, 0.5, 0.20], skin, around=16))
    for s in (-1, 1):
        parts.append(blob("fluke", (0.45, 0.80, 0.11), (3.75, 0.62 * s, 0.98), skin, rot=(0, -0.3, 0.5 * s), around=14, rings=8))
        parts.append(blob("fin", (0.42, 0.85, 0.10), (-0.6, 1.65 * s, -0.65), skin, rot=(0.5 * s * -1, 0, 0.5 * s), around=12, rings=8))
        parts.append(blob("eye", (0.14, 0.07, 0.17), (-1.72, 0.98 * s, 0.10), COAL))
        parts.append(blob("glint", (0.05, 0.04, 0.05), (-1.76, 1.045 * s, 0.17), material("white", "#ffffff"), around=8, rings=6))
        parts.append(blob("blush", (0.20, 0.05, 0.11), (-1.62, 1.07 * s, -0.17), material("blush", "#ffc1b8"), rot=(0, 0, 0.35 * s), around=10, rings=6))
        parts.append(tube("smile", [(-2.40, 0.42 * s, -0.12), (-2.1, 0.78 * s, -0.30), (-1.85, 0.97 * s, -0.24)], 0.035, COAL, around=6))
    finish("Whale", parts)


for thing in (coin, heart, snowman, ramp, boost, pine, post, arch, iceberg, magnet, turbo, hole, weed, coral, rock, fish, whale):
    thing()
export("slide")
for o in bpy.data.objects:
    print("model   %s: %d" % (o.name, sum(len(p.vertices) - 2 for p in o.data.polygons)))
