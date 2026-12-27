"""Things of the climate "aurora" of the belly slide (assets/models/slide/aurora.glb, docs/references/race_tracks.jpg, the last picture): a village of
igloos at night with warm lanterns. Painted with vertex colours, see slide_kit.py; colours called "glow..." shine by themselves."""
import math
import os
import random
import sys

import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapes import _object, blob, export, linear, reset, sheet, tube  # noqa: E402
from slide_kit import (CARROT, COAL, DARK, FLAGS, SNOW, WARM, WOOD, M, around, box, bump, fans, far_pine, fence, finish, hill, lamp_light, log,  # noqa: E402
                       mountain, pine, put, ramp, skyline, snowman, string, turned)

reset()
random.seed(9)
GREEN = ("green", "#4a9c94")
BRICK = ("brick", "#f4f8ff")
GAP = ("gap", "#9db4e6")
HOT = ("glowhot", "#fff0b8")


def brick(points, out, lift=0.07):
    """A soft block: four corners (going round) and the way outwards; its edges are bent down."""
    c = [Vector(p) for p in points]
    o = Vector(out)
    middle = sum(c, Vector()) / 4
    top = [middle + (p - middle) * 0.80 + o * lift for p in c]
    base = [middle + (p - middle) * 0.95 for p in c]
    verts = [tuple(p) for p in base + top]
    part = _object("brick", verts, [(4, 5, 6, 7)] + [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)], M(BRICK))
    n = part.data.polygons[0].normal
    if n.dot(o) < 0:
        part.data.flip_normals()
    return part


def dome(radius, high, rows, door):
    """The round wall of an igloo made of blocks; door = half of the angle left free in front."""
    parts = [blob("wall", (radius, radius, high), (0, 0, 0), M(GAP), around=16, rings=8)]

    def at(a, e):
        return (radius * math.cos(e) * math.sin(a), -radius * math.cos(e) * math.cos(a), high * math.sin(e))
    top = 1.18
    for r in range(rows):
        low, up = top * r / rows, top * (r + 1) / rows
        count = max(6, round(15 * math.cos(low)))
        for i in range(count):
            a, b = 2 * math.pi * (i + 0.5 * (r % 2)) / count, 2 * math.pi * (i + 1 + 0.5 * (r % 2)) / count
            middle = math.atan2(math.sin((a + b) / 2), math.cos((a + b) / 2))
            if abs(middle) > 2.35 or (abs(middle) < door and low < 0.55):  # nobody sees the back
                continue
            parts.append(brick([at(a, low), at(b, low), at(b, up), at(a, up)], Vector(at((a + b) / 2, (low + up) / 2)).normalized()))
    return parts


def window(radius, high, a, e, size):
    n = Vector((math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), math.sin(e)))
    at = Vector((radius * math.cos(e) * math.sin(a), -radius * math.cos(e) * math.cos(a), high * math.sin(e)))
    parts = [blob("frame", (size * 1.32, 0.16, size * 1.32), (0, 0, 0), M(BRICK), around=12, rings=6), blob("pane", (size, 0.12, size), (0, -0.08, 0), M(WARM), around=12, rings=6),
             box((size * 1.9, 0.05, 0.07), (0, -0.20, 0), WOOD), box((0.07, 0.05, size * 1.9), (0, -0.20, 0), WOOD)]
    turn = Matrix.Translation(at + n * 0.05) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(-e * 0.8, 4, "X")
    for part in parts:
        part.data.transform(turn)
    return parts


def doorway(y, back, wide, tall):
    """A short tunnel with a warm light inside; y = the front, back = where it goes into the wall."""
    def ring(t, grow):  # from the right foot over the top to the left foot
        a = math.pi * t
        return (-(wide + grow) * math.cos(a), (tall - wide) * min(1.0, math.sin(a) * 2.2) + (wide + grow) * math.sin(a) if 0 < t < 1 else 0.0)
    parts = []
    count = 8
    shell = sheet("tunnel", lambda u, v: (ring(u, 0.30)[0], y + (back - y) * v, ring(u, 0.30)[1]), 12, 2, M(GAP), both=True)
    parts.append(shell)
    for i in range(count):  # the blocks round the entrance and on the roof of the tunnel
        a, b = i / count, (i + 1) / count
        (x0, z0), (x1, z1), (x2, z2), (x3, z3) = ring(a, 0.0), ring(b, 0.0), ring(b, 0.36), ring(a, 0.36)
        parts.append(brick([(x0, y, z0), (x1, y, z1), (x2, y, z2), (x3, y, z3)], (0, -1, 0), 0.10))
        out = Vector(((x2 + x3) / 2, 0, (z2 + z3) / 2 - 0.4)).normalized()
        for k in range(2):
            y0, y1 = y + (back - y) * k / 2, y + (back - y) * (k + 1) / 2
            parts.append(brick([(x3, y0, z3), (x2, y0, z2), (x2, y1, z2), (x3, y1, z3)], out, 0.06))
    rim = [ring(t, 0.02) for t in np.linspace(0, 1, 13)]
    face = _object("light", [(x, y + 0.12, z) for x, z in rim] + [(0, y + 0.12, 0.35)], [(13, i, i + 1) for i in range(12)], M(HOT))
    if face.data.polygons[5].normal.y > 0:
        face.data.flip_normals()
    parts.append(face)
    return parts


def igloo():
    """3 m high, the door looks at the coming penguin."""
    parts = dome(2.5, 2.35, 5, 0.40)
    parts += doorway(-3.15, -1.9, 0.62, 1.42)
    for a in (-0.95, 0.95):
        parts += window(2.5, 2.35, a, 0.50, 0.33)
    waves = [random.uniform(-0.10, 0.10) for _ in range(12)]
    parts.append(sheet("cap", lambda u, v: ((1.72 * (1 - v) ** 0.9 + 0.02) * math.cos(6.2832 * u), (1.72 * (1 - v) ** 0.9 + 0.02) * math.sin(6.2832 * u),
                                            1.86 + waves[round(u * 12) % 12] * (1 - v) + 0.78 * math.sin(v * math.pi / 2)), 12, 5, M(SNOW), closed=True))
    parts += [box((0.40, 0.40, 0.75), (0.75, 0.75, 2.55), ("chimney", "#b9705a")), blob("cap", (0.32, 0.32, 0.14), (0.75, 0.75, 2.95), M(SNOW), around=8, rings=5)]
    for i in range(14):
        a = 2 * math.pi * (i + 0.5) / 14
        if abs(math.atan2(math.sin(a), math.cos(a))) > 0.5:
            parts.append(blob("heap", (0.55, 0.40, 0.26), (2.62 * math.sin(a), -2.62 * math.cos(a), 0.0), M(SNOW), rot=(0, 0, a), around=8, rings=5))
    warm = np.array(linear("#ffb257"))

    def light(p, c):
        # the door is the brightest in the middle, and warm light lies on the blocks round it
        if abs(p.y + 3.03) < 0.005 and abs(p.x) < 0.7:
            k = min(1.0, math.hypot(p.x, p.z - 0.35) / 1.0)
            return np.array(linear("#fff3c4")) * (1 - k) + warm * k
        k = math.exp(-((p.x / 0.9) ** 2 + ((p.y + 3.2) / 0.9) ** 2 + ((p.z - 0.6) / 1.3) ** 2))
        return c * (1 - 0.5 * k) + warm * 0.5 * k
    finish("Igloo", parts, tint=light)


def lamp():
    """A wooden post with a lantern on its arm (towards +X); the strings of bulbs hang on its top at 3.3 m."""
    parts = [turned([(0.13, -0.5), (0.105, 3.45)], WOOD, 8), turned([(0.12, 3.40), (0.19, 3.46), (0.14, 3.60), (0.02, 3.66)], SNOW, 9),
             log((-0.25, 0, 3.12), (1.05, 0, 3.12), 0.085, WOOD, 7), log((0.05, 0, 2.55), (0.60, 0, 3.08), 0.06, DARK, 6), blob("snow", (0.50, 0.11, 0.075), (0.62, 0, 3.23), M(SNOW), around=9, rings=5),
             blob("heap", (0.42, 0.38, 0.18), (0, 0, 0), M(SNOW), around=9, rings=5)]
    for z in (3.0, 3.24):
        parts.append(turned([(0.10, z - 0.05), (0.15, z), (0.10, z + 0.05)], ("rope", "#d2a66c"), 8))
    parts += [put(p, (0.85, 0, 2.12), 0, 1.15) for p in lamp_light()]
    warm = np.array(linear("#ffc27a"))

    def light(p, c):
        k = 0.45 * math.exp(-((Vector(p) - Vector((0.85, 0, 2.4))).length / 0.8) ** 2)
        return c * (1 - k) + warm * k
    finish("Lamp", parts, tint=light, dirt=0.2)


def bulbs():
    colors = (("glowb0", "#ffe08a"), ("glowb1", "#ffd070"))

    def bulb(k, at):
        x, y, z = at
        return [blob("bulb", (0.115, 0.115, 0.14), (x, y, z - 0.19), M(colors[k % 2]), around=6, rings=4), log((x, y, z), (x, y, z - 0.09), 0.045, COAL, 4)]
    finish("Bulbs", string("Bulbs", 8.0, 0.75, bulb, 9))


def fire():
    """A camp fire with a ring of stones, and logs to sit on. The flames are the model Flames."""
    parts = []
    for i in range(9):
        a = 2 * math.pi * i / 9
        parts.append(blob("stone", (0.20, 0.17, 0.15), (0.72 * math.cos(a), 0.72 * math.sin(a), 0.05), M(("stone", "#8a97b8")), around=7, rings=5))
    for i in range(5):
        a = 2 * math.pi * i / 5
        parts.append(log((0.50 * math.cos(a), 0.50 * math.sin(a), 0.05), (0.05 * math.cos(a), 0.05 * math.sin(a), 0.55), 0.09, DARK, 6))
    for x, y, turn in ((-1.9, 0.5, 1.2), (1.9, 0.5, -1.2)):
        parts += [put(log((-0.75, 0, 0.18), (0.75, 0, 0.18), 0.22, WOOD, 8), (x, y, 0), turn), put(blob("snow", (0.62, 0.15, 0.08), (0, 0, 0.40), M(SNOW), around=8, rings=5), (x, y, 0), turn)]
    for k in range(6):  # a pile of wood
        parts.append(log((-0.75, 1.9 + (k % 3) * 0.36 + (0.18 if k > 2 else 0), 0.2 + 0.31 * (k // 3)), (0.75, 1.9 + (k % 3) * 0.36 + (0.18 if k > 2 else 0), 0.2 + 0.31 * (k // 3)), 0.17, WOOD if k % 2 else DARK, 7))
    parts.append(blob("snow", (0.75, 0.50, 0.12), (0, 2.35, 0.70), M(SNOW), around=9, rings=5))
    finish("Fire", parts)
    flames = []
    for x, y, w, h, what in ((0, 0, 0.36, 1.25, ("glowf0", "#ff8a2a")), (0.2, -0.05, 0.22, 0.80, ("glowf0", "#ff8a2a")), (-0.2, -0.05, 0.22, 0.85, ("glowf0", "#ff8a2a")), (0, -0.20, 0.23, 0.85, ("glowf1", "#ffc23a")), (0, -0.32, 0.13, 0.48, ("glowf2", "#fff2b0"))):
        flames.append(put(turned([(w * 0.5, 0), (w, h * 0.22), (w * 0.8, h * 0.45), (w * 0.3, h * 0.78), (0.01, h)], what, 8), (x, y, 0.12)))
    finish("Flames", flames)


def star(x, y, z, r, what, thick=0.10):
    pts = [(r * (1 if k % 2 == 0 else 0.45) * math.sin(math.pi * k / 5), r * (1 if k % 2 == 0 else 0.45) * math.cos(math.pi * k / 5)) for k in range(10)]
    verts = [(x + a, y, z + b) for a, b in pts] + [(x, y - thick, z), (x, y + thick, z)]
    return _object("star", verts, [(10, (k + 1) % 10, k) for k in range(10)] + [(11, k, (k + 1) % 10) for k in range(10)], M(what))


def tree():
    """A great pine with a garland of lights and a star."""
    parts = [turned([(0.55, -0.6), (0.40, 1.6)], DARK, 8)]
    for k, (r, z, h) in enumerate(((2.55, 1.2, 2.0), (2.10, 2.5, 1.9), (1.62, 3.75, 1.75), (1.12, 4.9, 1.6), (0.65, 5.95, 1.35))):
        parts += [turned([(r * 0.25, z + 0.12), (r, z), (r * 0.74, z + 0.42)], GREEN, 16, 0.10, 8, phase=k), turned([(r * 0.92, z + 0.20), (r * 0.84, z + 0.45), (r * 0.45, z + 1.05), (0.05, z + h)], SNOW, 16, 0.12, 8, phase=k)]
        count = 9 - k
        for i in range(count):
            a = 2 * math.pi * (i + 0.37 * k) / count
            parts.append(blob("light", (0.14, 0.14, 0.16), (r * 1.0 * math.cos(a), r * 1.0 * math.sin(a), z + 0.04), M((("glowb0", "#ffd970"), ("glowr", "#ff7a7a"), ("glowc", "#7ae6ff"))[(i + k) % 3]), around=6, rings=4))
    parts.append(star(0, 0, 7.75, 0.62, ("glowstar", "#ffe27a"), 0.18))
    finish("Tree", parts)


def statue():
    """A great penguin of ice with a light inside."""
    ice = ("glowice", "#8fe4ff")
    parts = [turned([(0.85, 0.35), (1.18, 0.95), (1.10, 1.75), (0.86, 2.35), (0.84, 2.65), (0.88, 3.0), (0.62, 3.5), (0.05, 3.75)], ice, 14),
             blob("belly", (0.90, 0.45, 0.88), (0, -0.78, 1.35), M(("glowbelly", "#d9f8ff")), around=12, rings=8), blob("face", (0.66, 0.30, 0.42), (0, -0.62, 2.92), M(("glowbelly", "#d9f8ff")), around=12, rings=7),
             blob("beak", (0.20, 0.34, 0.13), (0, -1.05, 2.82), M(("glowbeak", "#ffd27a")), around=8, rings=5)]
    for x in (-1, 1):
        parts += [blob("eye", (0.10, 0.06, 0.14), (0.28 * x, -0.93, 3.07), M(("glowdeep", "#2f6fc0")), around=8, rings=5), blob("wing", (0.20, 0.34, 0.80), (1.38 * x, 0, 2.15), M(ice), rot=(0, 0.75 * x, 0), around=8, rings=6),
                  blob("foot", (0.36, 0.50, 0.14), (0.46 * x, -0.62, 0.40), M(("glowbeak", "#ffd27a")), around=8, rings=5)]
    count = len(parts)
    parts += [put(turned([(1.75, -0.4), (1.55, 0.28), (1.35, 0.36), (0.02, 0.38)], BRICK, 12), (0, 0, 0))]
    for i in range(7):
        a = 2 * math.pi * i / 7
        parts.append(blob("heap", (0.50, 0.42, 0.22), (1.75 * math.cos(a), 1.75 * math.sin(a), 0.0), M(SNOW), around=8, rings=5))
    assert count

    def facets(p, c):  # brighter below, where the light is, and darker towards the sides
        k = 0.86 + 0.14 * math.sin(p.z * 3.1 + p.x * 4.0) * math.cos(p.x * 3.0 - p.z * 2.0)
        return c * (k if p.z > 0.4 else 1.0)
    finish("Statue", parts, tint=facets)


def sky_lantern():
    """A paper lantern that floats in the sky."""
    paper = ("glowpaper", "#ffb04a")
    parts = [turned([(0.26, 0.0), (0.40, 0.25), (0.45, 0.60), (0.36, 0.86), (0.10, 0.98), (0.01, 1.0)], paper, 10), turned([(0.27, -0.05), (0.30, 0.0), (0.27, 0.05)], WOOD, 10),
             blob("flame", (0.10, 0.10, 0.12), (0, 0, 0.0), M(HOT), around=6, rings=4)]
    hot, red = np.array(linear("#fff0a8")), np.array(linear("#ff8f3c"))
    finish("Skylantern", parts, moves=lambda p: 1.0, tint=lambda p, c: hot * (1 - min(1, max(0, p.z))) + red * min(1, max(0, p.z)))


def arch():
    """The gate into the night: a big arch of snow blocks, bulbs along it, two lanterns, a moon and stars on top."""
    parts = []
    count = 15
    inner, outer, low = 4.05, 5.25, 0.3

    def at(t, r):
        a = math.pi * t
        return (-r * math.cos(a), low + r * 0.98 * math.sin(a))
    parts.append(sheet("core", lambda u, v: (at(u, (inner, inner, outer, outer, inner)[round(v * 4)])[0], (-0.8, 0.8, 0.8, -0.8, -0.8)[round(v * 4)], at(u, (inner, inner, outer, outer, inner)[round(v * 4)])[1]), 24, 4, M(GAP), flat=True))
    for i in range(count):
        a, b = i / count, (i + 1) / count
        middle = at((a + b) / 2, 1.0)
        out = Vector((middle[0], 0, middle[1] - low)).normalized()
        (x0, z0), (x1, z1), (x2, z2), (x3, z3) = at(a, inner), at(b, inner), at(b, outer), at(a, outer)
        parts.append(brick([(x0, -0.8, z0), (x1, -0.8, z1), (x2, -0.8, z2), (x3, -0.8, z3)], (0, -1, 0), 0.16))
        parts.append(brick([(x3, -0.8, z3), (x2, -0.8, z2), (x2, 0.8, z2), (x3, 0.8, z3)], out, 0.14))
        parts.append(brick([(x0, -0.8, z0), (x1, -0.8, z1), (x1, 0.8, z1), (x0, 0.8, z0)], -out, 0.08))
    for k in range(17):
        x, z = at((k + 0.5) / 17, 4.62)
        parts.append(blob("bulb", (0.15, 0.13, 0.15), (x, -1.06, z), M(("glowb0", "#ffdf80")), around=8, rings=5))
    for t in np.linspace(0.18, 0.82, 9):
        x, z = at(t, outer + 0.05)
        parts.append(blob("snow", (0.80, 0.92, 0.30), (x, 0, z), M(SNOW), rot=(0, math.pi * t - math.pi / 2, 0), around=10, rings=6))
    for s in (-1, 1):
        parts += [bump((1.7, 1.5), 1.1, (s * 5.2, -0.3, -0.3), around=12), log((s * 2.75, -0.4, 3.05), (s * 2.75, -0.4, 3.6), 0.03, COAL, 5)]
        parts += [put(p, (s * 2.75, -0.4, 2.22), 0, 1.2) for p in lamp_light()]
    moon = [(math.sin(t) * 0.95, math.cos(t) * 0.95) for t in np.linspace(0.5, 2 * math.pi - 0.9, 14)]
    inside = [(0.32 + math.sin(t) * 0.72, 0.20 + math.cos(t) * 0.72) for t in np.linspace(0.75, 2 * math.pi - 1.15, 14)]
    verts, faces = [], []
    for y in (-0.16, 0.16):
        verts += [(x, y, 6.55 + z) for x, z in moon] + [(x, y, 6.55 + z) for x, z in inside]
    for i in range(13):
        faces += [(i, i + 1, 14 + i + 1, 14 + i), (28 + i + 1, 28 + i, 42 + i, 42 + i + 1), (i + 1, i, 28 + i, 28 + i + 1)]
    parts.append(_object("moon", verts, faces, M(("glowmoon", "#ffe9a0"))))
    if parts[-1].data.polygons[0].normal.y > 0:
        parts[-1].data.flip_normals()
    parts += [star(1.75, 0, 6.15, 0.42, ("glowstar", "#ffe27a")), star(-1.75, 0, 6.05, 0.34, ("glowstar", "#ffe27a")), star(0.35, -0.05, 6.75, 0.30, ("glowstar", "#ffe27a"))]
    warm = np.array(linear("#ffc27a"))

    def light(p, c):
        k = max(0.55 * math.exp(-((Vector(p) - Vector((s * 2.75, -0.4, 2.7))).length / 1.5) ** 2) for s in (-1, 1))
        return c * (1 - k) + warm * k
    finish("Arch", parts, tint=light)


def horizon():
    """Dark mountains and woods under the aurora."""
    snow, rock = ("snow", "#8f97dc"), ("far", "#565fae")
    pieces = []
    for k, (a, tall, size) in enumerate(((-90, 26, 44), (-62, 20, 48), (-38, 27, 44), (-14, 15, 40), (12, 18, 42), (37, 28, 46), (63, 19, 44), (92, 27, 46))):
        x, y = around(a, 214)
        part, colors = mountain((x, y, -3), size, tall, k + 30, snow, rock, around=20, rings=7, clear=0.80, foot=0.05)
        part.data.transform(Matrix.Translation((x, y, 0)) @ Matrix.Rotation(-math.radians(a), 4, "Z") @ Matrix.Translation((-x, -y, 0)))
        pieces.append((part, colors))
    rng = random.Random(3)
    for a in np.linspace(-106, 106, 118):
        x, y = around(a + rng.gauss(0, 0.8), rng.uniform(184, 196))
        pieces.append(far_pine((x, y, -1), rng.uniform(5, 12) * (0.75 + 0.4 * math.sin(a * 0.11)), linear("#3a4a98"), 0.75, 0.2))
    skyline("Range", pieces)


pine("Pine", GREEN, ("snow", "#eef4ff"))
pine("Smallpine", GREEN, ("snow", "#eef4ff"), around=8, small=True)
hill(GREEN, ("snow", "#e6edff"))
fence()
igloo()
lamp()
bulbs()
fire()
tree()
statue()
sky_lantern()
fans()
snowman(FLAGS[0], ("scarf", "#ffb33a"), lantern=True)
ramp(edge=True)
arch()
horizon()
export("slide/aurora")
