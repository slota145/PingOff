"""The small things of the football game (docs/references/football_things.jpg): assets/models/football/{gift,cup,bumper,strip,cannon,drum,corner_flag,lamp,fan}.glb.
The *_parts() are used by the stadiums too. Blender axes: Z up, the front is -Y (in the game +Z), metres. Usage: tools/blender/build.sh "football_things.py [name ...]"
fan: a tiny penguin of the audience; assets/shaders/football_fan.gdshader reads the alpha of its colours: 1 as painted, 0.6 the coat, 0.3 the scarf."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
import slide_kit  # noqa: E402
from shapes import _object, linear, reset, sheet  # noqa: E402
from slide_kit import M, box, put  # noqa: E402
from stadium_snow import C, TAU, cap_line, flag_cloth, group, look, lump, mix, paint, raw, save, smooth  # noqa: E402,F401

SNOW, ICE, ICE_LIGHT, ICE_DARK = "#fbfdff", "#8cc9ea", "#d8f1fc", "#5f9fce"
GOLD, GOLD_LIGHT, GOLD_DARK = "#ffc534", "#fff0a0", "#d98a1a"


DETAIL = [1.0]  # how round everything is; the stadiums ask for less


def few(n, least=5):
    return max(least, round(n * DETAIL[0]))


def blob(*args, around=12, rings=8, **more):
    return shapes.blob(*args, around=few(around), rings=few(rings, 3), **more)


def tube(*args, around=10, **more):
    return shapes.tube(*args, around=few(around, 4), **more)


def log(a, b, radius, what, around=7):
    return slide_kit.log(a, b, radius, what, few(around, 4))


def turned(profile, what, around=14):
    return slide_kit.turned(profile, what, few(around, 6))


def gold(p, n, c):
    """Painted shine, as metal without a mirror looks dull on a phone."""
    side = 0.5 + 0.5 * math.sin(math.atan2(n.y, n.x) * 2.0 + 2.2 + n.z * 1.5)
    return mix(mix(GOLD, GOLD_LIGHT, 0.75 * side ** 3 + 0.35 * max(0.0, n.z)), GOLD_DARK, 0.75 * smooth(0.1, -0.9, n.z) + 0.35 * (1 - side) ** 4)


def icy(p, n, c):
    return mix(mix(c, ICE_LIGHT, 0.6 * max(0.0, n.z) + 0.3 * (math.sin(p.x * 9 + p.z * 11 + p.y * 7) > 0.55)), ICE_DARK, 0.35 * max(0.0, -n.z))


def heap(size, at=(0, 0, 0), seed=0.0, around=16):
    """A flat puddle of snow under something."""
    return paint(sheet("heap", lambda u, v: (at[0] + size[0] * (1 - v) * (1 + 0.10 * math.sin(TAU * u * 3 + seed) + 0.05 * math.sin(TAU * u * 5 + 2 * seed)) * math.cos(TAU * u),
                                             at[1] + size[1] * (1 - v) * (1 + 0.10 * math.sin(TAU * u * 3 + seed) + 0.05 * math.sin(TAU * u * 5 + 2 * seed)) * math.sin(TAU * u),
                                             at[2] + size[2] * (1 - (1 - v) ** 3.2)), few(around, 11), 3, M(C(SNOW)), closed=True))


def star(r, thick, color, light, kind="glow", points=5, dim=0.48):
    """A plump star in the plane XZ around the middle."""
    verts, faces, colors = [(0, thick, 0), (0, -thick, 0)], [], [linear(light)] * 2
    n = points * 2
    for i in range(n):
        a = math.pi * i / points
        q = r if i % 2 == 0 else r * dim
        verts.append((q * math.sin(a), 0, q * math.cos(a)))
        colors.append(linear(color))
    for i in range(n):
        a, b = 2 + i, 2 + (i + 1) % n
        faces += [(0, a, b), (1, b, a)]
    # raw() wants Godot axes: x, up, towards the camera
    return raw([(x, z, -y) for x, y, z in verts], faces, colors, kind, soft=False)


# --- the gift ---

def gift():
    """A box of clear ice: one mesh of glass whose faces never cover each other in the wrong order (the body first, then the lid), a star that needs no light."""
    s, white = 0.40, "#f6fcff"

    def pane(size, z, alpha):
        return paint(box(size, (0, 0, z), C("#bfe6fa")), "glass", lambda p, n, c: mix("#6cc4f2", "#e8f9ff", 0.6 * smooth(-0.1, 0.8, p.z - 0.2 * p.x)), 0.4)
    def open_top(part):
        """Without the face hidden under the lid: one veil less over the star."""
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(part.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z > 0.9], context="FACES")
        bm.to_mesh(part.data)
        bm.free()
        return part
    glass = [open_top(pane((2 * s, 2 * s, 0.56), 0.30, 0.4)), pane((2 * s + 0.10, 2 * s + 0.10, 0.18), 0.66, 0.4)]
    parts = []

    def rods(half, z0, z1, r, color):
        for k in range(4):
            one = [paint(tube("edge", [(half, half, z0), (half, half, z1)], r, M(C(color)), around=6, steps=1, up=(1, 0, 0)), "ice", None, 0.6)]
            one += [paint(tube("edge", [(-half, half, z), (half, half, z)], r, M(C(color)), around=6, steps=1), "ice", None, 0.6) for z in (z0, z1)]
            for p in one:
                parts.append(put(p, (0, 0, 0), k * math.pi / 2))
    rods(s, 0.03, 0.56, 0.022, "#a4dbf5")
    rods(s + 0.05, 0.575, 0.745, 0.026, "#d4f1fd")
    for k in range(4):  # the ribbon: beside the star on every side, over the lid in the middle
        for x in (-0.29, 0.29):
            parts.append(put(paint(box((0.075, 0.02, 0.54), (x, s + 0.006, 0.30), C(white)), "ice", None, 0.6), (0, 0, 0), k * math.pi / 2))
    for turn in (0, math.pi / 2):
        parts.append(put(paint(box((2 * s + 0.14, 0.13, 0.03), (0, 0, 0.76), C(white)), "ice", None, 0.6), (0, 0, 0), turn))
        for x in (-1, 1):
            parts.append(put(paint(box((0.025, 0.13, 0.20), ((s + 0.06) * x, 0, 0.66), C(white)), "ice", None, 0.6), (0, 0, 0), turn))
    for x in (-1, 1):
        loop = [(0.03 * x, 0, 0.79), (0.14 * x, 0, 0.92), (0.26 * x, 0, 0.95), (0.30 * x, 0, 0.87), (0.19 * x, 0, 0.80), (0.03 * x, 0, 0.79)]
        parts.append(paint(tube("bow", loop, [0.02, 0.03, 0.034, 0.034, 0.03, 0.02], M(C("#cdeefd")), around=6, steps=3, wide=2.6, up=(0, 1, 0.01)), "ice", icy, 0.7))
        parts.append(paint(tube("end", [(0.02 * x, -0.03, 0.79), (0.11 * x, -0.17, 0.80), (0.17 * x, -0.30, 0.785)], [0.018, 0.024, 0.026], M(C(white)), around=5, steps=2, wide=2.2), "ice", None, 0.7))
    parts.append(paint(blob("knot", (0.07, 0.065, 0.06), (0, 0, 0.81), M(C(white)), around=9, rings=6), "ice", None, 0.6))
    group("Gift", parts)
    group("Glass", glass)
    sparks = [put(star(r, r * 0.3, "#ffd65c", "#ffffff", points=4, dim=0.3), at) for r, at in ((0.06, (0.27, -0.27, 0.12)), (0.05, (-0.27, -0.24, 0.50)), (0.05, (0.26, 0.2, 0.52)))]
    group("Star", [star(0.35, 0.13, "#ff9f0a", "#ffe45a")] + [put(p, (0, 0, -0.36)) for p in sparks]).location = (0, 0, 0.36)


# --- the cup ---

def cup():
    prof = [(0.30, 0.0), (0.315, 0.025), (0.315, 0.09), (0.29, 0.115), (0.22, 0.13), (0.20, 0.15), (0.11, 0.20), (0.072, 0.27), (0.075, 0.30), (0.12, 0.315), (0.12, 0.345), (0.09, 0.365),
            (0.17, 0.40), (0.26, 0.49), (0.30, 0.62), (0.315, 0.80), (0.345, 0.84), (0.36, 0.87), (0.345, 0.905), (0.30, 0.905), (0.285, 0.86), (0.26, 0.66), (0.17, 0.52), (0.0, 0.48)]
    n = 26
    parts = [paint(sheet("cup", lambda u, v: (prof[round(v * (len(prof) - 1))][0] * math.cos(TAU * u), prof[round(v * (len(prof) - 1))][0] * math.sin(TAU * u), prof[round(v * (len(prof) - 1))][1]),
                         n, len(prof) - 1, M(C(GOLD)), closed=True), "gold", lambda p, nn, c: mix(gold(p, nn, c), GOLD_DARK, 0.55 * smooth(0.88, 0.55, p.z) * (math.hypot(p.x, p.y) < 0.29 and p.z > 0.47 and nn.z > -0.2 and nn.x * p.x + nn.y * p.y < 0.01)), 0.5)]
    for s in (-1, 1):  # a leaping fish: the head holds the brim, the tail curls at the foot of the bowl
        way = [(0.335, 0.80), (0.43, 0.85), (0.525, 0.80), (0.54, 0.69), (0.47, 0.57), (0.36, 0.50), (0.29, 0.47)]
        parts.append(paint(tube("fish", [(x * s, 0, z) for x, z in way], [0.035, 0.062, 0.066, 0.060, 0.046, 0.032, 0.022], M(C(GOLD)), around=8, steps=3, up=(0, 1, 0)), "gold", gold, 0.5))
        for fin in ([(0.50, 0.86), (0.60, 0.93), (0.59, 0.77)], [(0.585, 0.73), (0.66, 0.70), (0.565, 0.62)]):
            parts.append(plate([(x * s, z) for x, z in fin], 0.022))
        for fin in ([(0.31, 0.485), (0.36, 0.40), (0.285, 0.36), (0.30, 0.43)], [(0.33, 0.50), (0.43, 0.455), (0.42, 0.40), (0.35, 0.44)]):  # tail
            parts.append(plate([(x * s, z) for x, z in fin], 0.022))
        for y in (-1, 1):
            parts.append(paint(blob("eye", (0.020, 0.012, 0.020), (0.425 * s, 0.056 * y, 0.865), M(C("#5a3208")), around=7, rings=5), "gold", None, 0.2))
    parts.append(put(star(0.12, 0.035, "#ffd34d", "#fff6b8", "gold"), (0, -0.305, 0.66), 0, 1.0, 0.10))
    group("Cup", [put(p, (0, 0, 0), 0, 1.075) for p in parts])


def plate(points, thick, kind="gold", color=GOLD, tint=gold):
    """A thin plate with an outline in the plane XZ, rounded a little."""
    mid = np.mean(points, axis=0)
    n = len(points)
    verts = [(x, 0, z) for x, z in points] + [(mid[0], -thick, mid[1]), (mid[0], thick, mid[1])]
    area = sum(points[i][0] * points[(i + 1) % n][1] - points[(i + 1) % n][0] * points[i][1] for i in range(n))
    faces = []
    for i in range(n):
        a, b = (i, (i + 1) % n) if area > 0 else ((i + 1) % n, i)
        faces += [(a, b, n), (b, a, n + 1)]
    return paint(_object("plate", verts, faces, M(C(color))), kind, tint, 0.5)


# --- the bumper ---

def bumper():
    sky, sun, pink = "#7fd9ea", "#ffe27a", "#ff9fb4"

    def stripes(p, n, c):
        a = math.degrees(math.atan2(p.x, -p.y))  # 0 = the face
        if p.z < 0.12:
            return mix(sky, "#4fb3d4", 0.5)
        if p.z < 0.40 and n.x * p.x + n.y * p.y > 0:
            a = abs(a)
            return np.array(linear(sun if a < 52 or 108 < a < 128 else pink if a < 72 or 142 < a < 162 else sky))
        k = (a + 360) % 90
        return np.array(linear(sun if 18 < k < 38 else pink if 52 < k < 72 else sky))
    prof = [(0.60, 0.0), (0.71, 0.04), (0.728, 0.115), (0.73, 0.125), (0.75, 0.25), (0.728, 0.39), (0.73, 0.405), (0.70, 0.53), (0.61, 0.59), (0.50, 0.595), (0.39, 0.54), (0.335, 0.42), (0.31, 0.22), (0.0, 0.20)]
    cuts = []
    for k in range(4):  # two points at every edge of a stripe, so the edges are sharp
        cuts += [math.radians(90 * k + a) for a in (0, 9, 17.6, 18.4, 28, 37.6, 38.4, 45, 51.6, 52.4, 62, 71.6, 72.4, 81)]
    m = len(cuts)
    ring = sheet("ring", lambda u, v: (prof[round(v * (len(prof) - 1))][0] * math.sin(cuts[round(u * m) % m]), -prof[round(v * (len(prof) - 1))][0] * math.cos(cuts[round(u * m) % m]), prof[round(v * (len(prof) - 1))][1]), m, len(prof) - 1, M(C(sky)), closed=True)
    parts = [paint(ring, "ice", lambda p, n, c: mix(stripes(p, n, c), "#3f8fb4", 0.5 * (math.hypot(p.x, p.y) < 0.34)), 0.55)]

    def on(a, z, size, color, out=0.0):
        r = 0.742 + out
        return paint(blob("spot", size, (r * math.sin(a), -r * math.cos(a), z), M(C(color)), rot=(0, 0, a), around=10, rings=6), "ice", None, 0.15)
    for s in (-1, 1):
        parts += [on(0.27 * s, 0.285, (0.052, 0.022, 0.068), "#3a2b45"), on(0.27 * s - 0.022, 0.312, (0.019, 0.012, 0.022), "#ffffff", 0.018), on(0.27 * s + 0.018, 0.262, (0.010, 0.010, 0.012), "#ffffff", 0.018),
                  on(0.43 * s, 0.205, (0.058, 0.012, 0.034), "#ff9a9a")]
    smile = [(0.757 * math.sin(a), -0.757 * math.cos(a), 0.215 + 1.9 * a * a) for a in np.linspace(-0.13, 0.13, 7)]
    parts.append(paint(tube("smile", smile, 0.012, M(C("#3a2b45")), around=5, steps=1), "ice", None, 0.0))
    group("Bumper", parts)


# --- the strip ---

def strip():
    parts = [heap((1.22, 0.96, 0.035), (0, 0, -0.005), 1.0, 22)]
    frame = "#8f9fbe"
    for y in (-0.62, 0.62):
        parts.append(paint(box((1.8, 0.07, 0.055), (0, y, 0.032), C(frame)), "ice", None, 0.7))
    for x in (-0.875, 0.875):
        parts.append(paint(box((0.05, 1.3, 0.055), (x, 0, 0.032), C("#b7c4dc")), "ice", None, 0.7))

    def flat(points, color, y, kind="glow", rim=None):
        n = len(points)
        return raw([(x, y, -z) for x, z in points], [tuple(range(n))], [linear(color)] * n, kind)
    field = raw([(x, 0.045, z) for x in (-0.85, 0, 0.85) for z in (-0.585, 0.585)], [(0, 1, 3, 2), (2, 3, 5, 4)], [linear("#0b4f93")] * 2 + [linear("#0f74b8")] * 2 + [linear("#25a5dc")] * 2, "glow")
    parts.append(field)
    for k in range(3):
        x = -0.72 + k * 0.47
        for grow, color, y in ((0.045, "#2fd0ff", 0.047), (0.0, "#d6fbff", 0.049)):
            g = grow
            for s in (-1, 1):
                q = [(x - g, (0.44 + g) * s), (x + 0.17 + g * 0.6, (0.44 + g) * s), (x + 0.49 + g * 1.5, 0), (x + 0.32 - g * 1.5, 0)]
                parts.append(flat(q if s < 0 else q[::-1], color, y))
    group("Strip", parts)


# --- the cannon, the drum, the lamp, the flag ---

def cannon_parts():
    """1.25 m long, the barrel points forward (-Y) and up."""
    red, blue, yellow = "#ee4f4a", "#3f8fdd", "#ffcb3d"
    n = 24 if DETAIL[0] == 1.0 else 12
    prof = [(0.02, -0.52), (0.09, -0.50), (0.10, -0.45), (0.20, -0.43), (0.27, -0.36), (0.315, -0.20), (0.318, -0.07), (0.318, -0.055), (0.296, 0.115), (0.294, 0.125), (0.268, 0.34), (0.25, 0.46), (0.305, 0.48), (0.325, 0.53), (0.305, 0.59), (0.235, 0.60), (0.20, 0.55), (0.19, 0.30), (0.0, 0.28)]

    def skin(p, nn, c):
        if math.hypot(p.x, p.y) < 0.24 and p.z > 0.27:
            return np.array(linear("#22365e"))
        if p.z < -0.40 or p.z > 0.47:
            return np.array(linear(blue))
        if p.z > 0.12:
            return np.array(linear(blue))
        return np.array(linear(yellow if p.z > -0.06 else red))
    barrel = paint(sheet("barrel", lambda u, v: (prof[round(v * 18)][0] * math.cos(TAU * u), prof[round(v * 18)][0] * math.sin(TAU * u), prof[round(v * 18)][1]), n, 18, M(C(red)), closed=True), "ice", skin, 0.7)
    fuse = []
    zig = n // 2 if n > 12 else 8
    for low, high, color in ((0.119, -0.01, blue), (-0.075, 0.05, red)):  # teeth of the stripes: blue ones down, red ones up
        verts = []
        for i in range(zig):
            for a, z in ((i, low), (i + 0.5, low), (i + 1, low), (i + 0.5, high)):
                r = float(np.interp(z, [-0.055, 0.34], [0.318, 0.268])) + 0.008
                verts.append((r * math.cos(TAU * a / zig), r * math.sin(TAU * a / zig), z))
        teeth = _object("teeth", verts, [f for i in range(zig) for f in ((i * 4, i * 4 + 1, i * 4 + 3), (i * 4 + 1, i * 4 + 2, i * 4 + 3))], M(C(color)))
        for p in teeth.data.polygons:
            if p.normal.x * p.center.x + p.normal.y * p.center.y < 0:
                p.flip()
        fuse.append(paint(teeth, "ice", None, 0.7))
    fuse.append(paint(tube("fuse", [(0, 0.12, -0.42), (0, 0.24, -0.50), (0, 0.30, -0.60)], 0.022, M(C("#a4703c")), around=5, steps=2), "paint"))
    parts = [put(p, (0, 0.0, 0.52), 0, 1.0, math.radians(52)) for p in [barrel] + fuse]
    for s in (-1, 1):
        side = [(-0.42, 0.10), (0.46, 0.10), (0.46, 0.22), (0.14, 0.30), (0.09, 0.60), (-0.09, 0.60), (-0.16, 0.30), (-0.42, 0.22)]
        x = 0.335 * s
        verts = [(x + d * 0.035, y, z) for d in (-1, 1) for y, z in side]
        faces = [tuple(range(8)), tuple(range(15, 7, -1))] + [(i, 8 + i, 8 + (i + 1) % 8, (i + 1) % 8) for i in range(8)]
        cheek = _object("cheek", verts, faces, M(C("#e2a72e")))
        for p in cheek.data.polygons:
            p.use_smooth = False
        from stadium_snow import outward
        parts.append(paint(outward(cheek), "ice", None, 0.6))
        if DETAIL[0] == 1.0:
            parts.append(paint(blob("bolt", (0.03, 0.06, 0.06), (x + 0.045 * s, 0, 0.50), M(C("#b9c4d8")), around=8, rings=5), "ice"))
        for r, w, c in ((0.215, 0.10, "#3f4766"), (0.135, 0.12, red), (0.055, 0.15, yellow)):
            wheel = turned([(r, -w / 2), (r, w / 2), (0.0, w / 2)] if DETAIL[0] < 1 and s > 0 else [(0.0, -w / 2), (r, -w / 2), (r, w / 2)] if DETAIL[0] < 1 else [(0.0, -w / 2), (r * 0.94, -w / 2), (r, -w / 2 + 0.015), (r, w / 2 - 0.015), (r * 0.94, w / 2), (0.0, w / 2)], C(c), 14)
            parts.append(paint(put(wheel, (x + 0.10 * s, -0.12, 0.215), 0, 1.0, 0, math.pi / 2), "ice", None, 0.6))
    parts.append(paint(box((0.66, 0.10, 0.09), (0, 0.38, 0.16), C("#c98d22")), "ice"))
    return parts


def cannon():
    group("Cannon", cannon_parts() + [put(star(0.11, 0.05, "#ffb52e", "#fffbe0", points=7, dim=0.5), (0, 0.66, 0.42))])


def drum_parts(sticks=True):
    red, cream, steel = "#e5473f", "#fff2d8", "#b4bfd2"
    r, h = 0.44, 0.60
    parts = []
    m = 24
    verts, faces, colors = [], [], []
    for i in range(m):  # slanting stripes with sharp edges
        c = linear(cream if (i // 2) % 2 else red)
        k = len(verts)
        for a, z in ((i, 0.09), (i + 1, 0.09), (i + 3, h - 0.08), (i + 2, h - 0.08)):
            b = TAU * a / m
            verts.append((r * math.cos(b), z, r * math.sin(b)))
            colors.append(c)
        faces.append((k + 3, k + 2, k + 1, k))
    parts.append(raw(verts, faces, colors, "ice"))
    from stadium_snow import outward
    for p in (parts[0].data.polygons):
        if p.normal.x * p.center.x + p.normal.y * p.center.y < 0:
            p.flip()
    for z in (0.0, h - 0.10):
        parts.append(paint(turned([(r * 0.98, z), (r + 0.035, z + 0.015), (r + 0.035, z + 0.105), (r * 0.99, z + 0.12), (r * 0.93, z + 0.115), (r * 0.92, z + 0.09)], C(red), 24), "ice", None, 0.7))
    parts.append(paint(sheet("skin", lambda u, v: (r * 0.95 * (1 - v) * math.cos(TAU * u), r * 0.95 * (1 - v) * math.sin(TAU * u), h - 0.012), 24, 1, M(C(cream)), closed=True), "paint", lambda p, n, c: mix(c, "#f0d9ad", 0.5 * smooth(0.25, 0.42, math.hypot(p.x, p.y)))))
    if sum(p.normal.z for p in parts[-1].data.polygons) < 0:
        parts[-1].data.flip_normals()
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        x, y = (r + 0.05) * math.cos(a), (r + 0.05) * math.sin(a)
        parts.append(paint(log((x, y, 0.08), (x, y, h - 0.05), 0.017, C(steel), 5), "ice"))
        for z in (0.10, h - 0.04):
            parts.append(paint(blob("nut", (0.034, 0.034, 0.055), (x, y, z), M(C(steel)), around=6, rings=4), "ice"))
    if sticks:
        for a, b in (((0.28, -0.80, 0.03), (0.62, -0.42, 0.05)), ((0.42, -0.82, 0.08), (0.74, -0.52, 0.06))):
            parts.append(paint(log(a, b, 0.022, C("#c08a52"), 6)))
            parts.append(paint(blob("tip", (0.07, 0.07, 0.07), b, M(C("#f0dcb4")), around=8, rings=6)))
    return parts


def drum():
    group("Drum", drum_parts())


def lamp_parts(frame="#86c4ea", snow=SNOW, light="#fff6cf"):
    """A floodlight 2.3 m high; it looks forward."""
    parts = [heap((0.52, 0.46, 0.12), (0, 0, -0.01), 2.0, 14)]
    ends = {}
    for sx in (-1, 1):
        for sy in (-1, 1):
            a, b = (0.33 * sx, 0.27 * sy, 0.0), (0.13 * sx, 0.10 * sy, 1.28)
            ends[sx, sy] = a, b
            parts.append(paint(log(a, b, 0.05, C(frame), 7), "ice", icy, 0.7))

    def along(k, t):
        a, b = (np.array(q) for q in ends[k])
        return tuple(a + (b - a) * t)
    for t in (0.33, 0.68):
        for p, q in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            parts.append(paint(log(along(p, t), along(q, t), 0.035, C(frame), 6), "ice", icy, 0.7))
    head = []
    w, h, d = 0.52, 0.36, 0.13
    outline = [(w - 0.09 + 0.09 * math.cos(a), h - 0.09 + 0.09 * math.sin(a)) for a in np.linspace(0, math.pi / 2, 4)]
    outline += [(-x, z) for x, z in outline[::-1]]
    outline += [(x, -z) for x, z in outline[::-1]]
    n = len(outline)
    loops = [(1.0, d), (1.0, -d), (0.90, -d - 0.02), (0.87, -d + 0.03)]
    verts = [(x * (k if k == 1 else k), y, z * (k if k == 1 else k - 0.03)) for k, y in loops for x, z in outline]
    faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)] + [tuple(range(n))]
    from stadium_snow import outward
    head.append(paint(outward(_object("case", verts, faces, M(C(frame)))), "ice", icy, 0.6))
    plate_ = _object("plate", [(x * 0.88, -d + 0.02, z * 0.85) for x, z in outline], [tuple(range(n))], M(C("#7c8ba6")))
    if plate_.data.polygons[0].normal.y > 0:
        plate_.data.flip_normals()
    head.append(paint(plate_, "paint", None, 0.3))
    for ix in (-1, 0, 1):
        for iz in (-1, 1):
            x, z = ix * 0.295, iz * 0.145
            for r, y, c, kind in ((0.135, -d + 0.005, "#c9d3e4", "ice"), (0.112, -d - 0.008, light, "glow")):
                q = [(x, -y + 0.012, z)] + [(x + r * math.cos(a), -y, z + r * math.sin(a)) for a in np.linspace(0, TAU, 12, endpoint=False)]
                lens = raw([(a, zz, y_) for a, y_, zz in q], [(0, i + 1, (i + 1) % 12 + 1) for i in range(12)], [linear("#ffffff" if kind == "glow" else c)] + [linear(c)] * 12, kind)
                if lens.data.polygons[0].normal.y > 0:
                    lens.data.flip_normals()
                head.append(lens)
    if snow:
        head.append(cap_line([(-w * 0.95, 0, h + 0.02), (0, 0, h + 0.06), (w * 0.95, 0, h + 0.02)], 0.13, snow, "paint", 0.9, 3.0, few(12, 7), 0.22))
        head.append(paint(blob("drip", (0.09, 0.10, 0.15), (w * 0.93, -0.03, h - 0.08), M(C(snow)), around=8, rings=6)))
        head.append(paint(blob("drip", (0.08, 0.10, 0.11), (-w * 0.93, -0.03, h - 0.05), M(C(snow)), around=8, rings=6)))
    return parts + [put(p, (0, 0, 1.60), 0, 1.0, 0.16) for p in head]


def lamp():
    group("Lamp", lamp_parts())


def flag_pole(wood="#b87a48", ring="#3cc3d6", snow=SNOW):
    parts = [paint(log((0, 0, 0), (0, 0, 1.70), 0.042, C(wood), 8)), paint(blob("knob", (0.05, 0.05, 0.03), (0, 0, 1.70), M(C("#d99a62")), around=8, rings=4)), heap((0.27, 0.25, 0.11), (0, 0, -0.01), 4.0, 12)]
    for z in (1.09, 1.60):
        parts.append(paint(turned([(0.045, z - 0.045), (0.066, z - 0.04), (0.066, z + 0.04), (0.045, z + 0.045)], C(ring), 8), "ice"))
    return parts


def little_fish(x, y, size, away, color="#ff9d2e", dark="#c25f12"):
    """A flat orange fish looking left, for a flag (Godot axes, both sides)."""
    n = 14
    body = [(x + size * 0.36 * math.cos(a) - size * 0.08, y + size * 0.21 * math.sin(a) * (1 - 0.15 * math.cos(a))) for a in np.linspace(0, TAU, n, endpoint=False)]
    tail = [(x + size * 0.22, y), (x + size * 0.50, y + size * 0.20), (x + size * 0.42, y), (x + size * 0.50, y - size * 0.20)]
    eye = [(x - size * 0.27 + size * 0.035 * math.cos(a), y + size * 0.05 + size * 0.035 * math.sin(a)) for a in np.linspace(0, TAU, 5, endpoint=False)]
    verts, faces, colors = [], [], []
    for grow, shapes_, c, lift in ((1.0, (body, tail), dark, 0.0), (0.84, (body, tail), color, 0.004), (1.0, (eye,), "#3a2418", 0.008)):
        for shape in shapes_:
            mid = np.mean(shape, axis=0)
            k = len(verts)
            verts += [(mid[0] + (px - mid[0]) * grow, mid[1] + (py - mid[1]) * grow, away + math.copysign(lift, away)) for px, py in shape]
            colors += [linear(c)] * len(shape)
            faces.append(tuple(range(k, k + len(shape))))
    return raw(verts, faces, colors, "cloth")


def fish_flag(color="#2fb9cf", tip="#7fe3ec"):
    """The cloth of the corner flag, its origin on the pole in the middle of the hem."""
    return flag_cloth(color, tip, 0.92, 0.54, [little_fish(0.31, -0.01, 0.42, s * 0.010) for s in (-1, 1)])


def corner_flag():
    group("Pole", flag_pole())
    group("Cloth", fish_flag()).location = (0, 0, 1.36)


def snowman_parts():
    parts = [paint(blob("low", (0.52, 0.50, 0.48), (0, 0, 0.40), M(C(SNOW)), around=12, rings=8)), paint(blob("head", (0.37, 0.36, 0.35), (0, 0, 1.06), M(C(SNOW)), around=12, rings=8))]
    for x in (-1, 1):
        parts.append(paint(blob("eye", (0.045, 0.03, 0.058), (0.13 * x, -0.33, 1.13), M(C("#2f2e3a")), around=6, rings=4)))
        parts.append(paint(log((0.42 * x, 0, 0.62), (0.80 * x, -0.02, 1.05), 0.028, C("#8f5a38"), 5)))
    parts.append(paint(blob("nose", (0.055, 0.19, 0.055), (0, -0.47, 1.04), M(C("#f5862a")), taper=0.9, around=7, rings=5)))
    ring = [(0.33 * math.cos(a), 0.32 * math.sin(a), 0.80) for a in np.linspace(0, TAU, 10, endpoint=False)]
    parts.append(paint(tube("scarf", ring, 0.075, M(C("#ec5048")), around=6, steps=1, closed=True)))
    parts.append(paint(blob("end", (0.085, 0.04, 0.20), (-0.20, -0.42, 0.62), M(C("#ec5048")), rot=(0.25, 0.12, 0), around=6, rings=5)))
    parts.append(paint(turned([(0.33, 1.24), (0.35, 1.30), (0.30, 1.42), (0.18, 1.54), (0.03, 1.58)], C("#4a94de"), 12)))
    parts.append(paint(blob("pompon", (0.10, 0.10, 0.10), (0, 0, 1.62), M(C(SNOW)), around=7, rings=5)))
    return parts


# --- one of the audience ---

def fan():
    """0.9 m tall, about 190 triangles, wings spread; they are lifted by the shader."""
    coat, scarf, white, orange = 0.6, 0.3, "#ffffff", "#ff9a2e"
    prof = [(0.17, 0.02), (0.285, 0.16), (0.275, 0.36), (0.235, 0.56), (0.225, 0.76), (0.0, 0.88)]
    parts = []

    def flat(place, what, kind_alpha=1.0, shade=0.6):
        parts.append(paint(place, "paint", None, shade, kind_alpha))
        return parts[-1]
    flat(sheet("body", lambda u, v: (prof[round(v * 5)][0] * math.sin(TAU * (u + 0.0625)), -prof[round(v * 5)][0] * 0.9 * math.cos(TAU * (u + 0.0625)), prof[round(v * 5)][1]), 8, 5, M(C(white)), closed=True), None, coat)

    def patch(x, z, rx, rz, y, bulge, color, n=8, alpha=1.0, curve=0.0):
        verts = [(x, y - bulge, z)] + [(x + rx * math.sin(TAU * (i + 0.5) / n), y + curve * abs(math.sin(TAU * (i + 0.5) / n)), z + rz * math.cos(TAU * (i + 0.5) / n)) for i in range(n)]
        part = _object("patch", verts, [(0, (i + 1) % n + 1, i + 1) for i in range(n)], M(C(color)))
        if sum(p.normal.y for p in part.data.polygons) > 0:
            part.data.flip_normals()
        flat(part, None, alpha, 0.2)
    patch(0, 0.29, 0.205, 0.235, -0.268, 0.045, white, 8, curve=0.075)
    for s in (-1, 1):
        patch(0.075 * s, 0.665, 0.115, 0.115, -0.215, 0.035, white, 7, curve=0.05)
    for s in (-1, 1):
        eye = [(0.095 * s + dx, -0.262 + abs(dx) * 0.1, 0.70 + dz) for dx, dz in ((-0.040, -0.022), (-0.028, -0.035), (0.0, 0.004), (0.028, -0.035), (0.040, -0.022), (0.0, 0.036))]  # laughing arcs
        part = _object("eye", eye, [(0, 1, 2, 5), (5, 2, 3, 4)], M(C("#20222e")))
        if part.data.polygons[0].normal.y > 0:
            part.data.flip_normals()
        flat(part, None, 1.0, 0.0)
        wing = [(0.20 * s, 0.0, 0.50), (0.24 * s, -0.075, 0.44), (0.24 * s, 0.075, 0.44), (0.42 * s, 0.0, 0.40), (0.50 * s, 0.0, 0.26), (0.24 * s, 0.0, 0.34)]
        faces = [(0, 1, 3), (0, 3, 2), (1, 5, 3), (2, 3, 5), (3, 5, 4), (4, 5, 3)]
        part = _object("wing", wing, faces if s > 0 else [f[::-1] for f in faces], M(C(white)))
        flat(part, None, coat)
        foot = [(0.11 * s - 0.05, -0.12, 0.05), (0.11 * s + 0.05, -0.12, 0.05), (0.11 * s + 0.10, -0.34, 0.02), (0.11 * s - 0.10, -0.34, 0.02), (0.11 * s, -0.24, 0.10)]
        part = _object("foot", foot, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], M(C(orange)))
        if sum(p.normal.z for p in part.data.polygons) < 0:
            part.data.flip_normals()
        flat(part, None, 1.0, 0.4)
    beak = [(-0.06, -0.235, 0.64), (0.06, -0.235, 0.64), (0, -0.235, 0.685), (0, -0.235, 0.585), (0, -0.37, 0.635)]
    part = _object("beak", beak, [(0, 4, 2), (4, 1, 2), (3, 4, 0), (3, 1, 4)], M(C(orange)))
    if sum(p.normal.y for p in part.data.polygons) > 0:
        part.data.flip_normals()
    flat(part, None, 1.0, 0.5)
    ring = [(0.255, 0.45), (0.295, 0.51), (0.255, 0.57)]
    flat(sheet("scarf", lambda u, v: (ring[round(v * 2)][0] * math.sin(TAU * u), -ring[round(v * 2)][0] * 0.95 * math.cos(TAU * u), ring[round(v * 2)][1]), 8, 2, M(C(white)), closed=True), None, scarf)
    end = [(0.06, -0.285, 0.49), (0.17, -0.27, 0.49), (0.20, -0.32, 0.27), (0.08, -0.33, 0.27)]
    part = _object("end", end, [(0, 1, 2, 3)], M(C(white)))
    if part.data.polygons[0].normal.y > 0:
        part.data.flip_normals()
    flat(part, None, scarf, 0.3)
    group("Fan", parts)


THINGS = {"gift": gift, "cup": cup, "bumper": bumper, "strip": strip, "cannon": cannon, "drum": drum, "corner_flag": corner_flag, "lamp": lamp, "fan": fan}

if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for one in names or THINGS:
        reset()
        THINGS[one]()
        save(one)
