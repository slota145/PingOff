"""What the climates of the slide built by slide_mountain.py and slide_aurora.py share. Everything here is painted with vertex colours: a whole model
is one material, so the phone draws it at once. Alpha of the colour says how much a point moves (flags, hopping penguins): 0 to 0.5, and 0.8 to 1 for
what shines by itself (colours whose name begins with "glow"); assets/shaders/slide_paint.gdshader reads it. Blender axes: Z up, the penguin slides towards +Y and sees the front (-Y) of everything."""
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapes import _object, blob, join, linear, material, reset, sheet, tube  # noqa: E402

SNOW = ("snow", "#fbfdff")
WOOD = ("wood", "#b87a48")
DARK = ("dark", "#8f5a38")
ROPE = ("rope", "#d2a66c")
COAL = ("coal", "#2f2e3a")
CARROT = ("carrot", "#f5862a")
WARM = ("glowwarm", "#ffd98a")
FLAGS = (("flag0", "#ec5048"), ("flag1", "#ffc93c"), ("flag2", "#4a94de"), ("flag3", "#4fb867"))
_colors = {}


def M(what):
    _colors[what[0]] = linear(what[1])
    return material(*what)


def put(part, at=(0, 0, 0), turn=0.0, size=1.0, tilt=0.0, roll=0.0):
    """Moves, turns (round Z), tilts (round X) and rolls (round Y) the points of a part."""
    scale = Matrix.Diagonal((*((size,) * 3 if isinstance(size, (int, float)) else size), 1.0))
    part.data.transform(Matrix.Translation(at) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Rotation(tilt, 4, "X") @ Matrix.Rotation(roll, 4, "Y") @ scale)
    return part


def finish(name, parts, moves=None, tint=None, dirt=0.0, alpha=None):
    """Joins the parts and paints them: lighter on top, bluish below. moves(point) -> 0..1 = how much it moves; tint(point, color) -> color;
    alpha: the same alpha everywhere (clouds)."""
    join(parts[0], parts[1:])
    obj = parts[0]
    mesh = obj.data
    obj.name = mesh.name = name
    names = [m.name for m in mesh.materials]
    own = np.zeros(len(mesh.vertices), int)
    for p in mesh.polygons:
        for v in p.vertices:
            own[v] = p.material_index
    layer = mesh.color_attributes.new(name="Color", type="FLOAT_COLOR", domain="POINT")
    mesh.color_attributes.active_color = layer
    low = min(v.co.z for v in mesh.vertices)
    for v in mesh.vertices:
        c = np.array(_colors[names[own[v.index]]])
        shines = names[own[v.index]].startswith("glow")
        move = moves(v.co) if moves else 0.0
        if not shines:
            up = 0.5 + 0.5 * v.normal.z
            c = c * (np.array((0.62, 0.70, 0.90)) * (1 - up) + np.array((1.04, 1.02, 1.0)) * up)
            c *= 1.0 - dirt * math.exp(-(v.co.z - low) * 3.0)
        if tint:
            c = np.array(tint(v.co, c))
        layer.data[v.index].color = (*np.clip(c, 0, 1), alpha or ((0.8 + 0.2 * move) if shines else 0.5 * move))
    for p in mesh.polygons:
        p.material_index = 0
    mesh.materials.clear()
    mesh.materials.append(material("paint", "#ffffff", 0.9))
    print("model   %s: %d" % (name, sum(len(p.vertices) - 2 for p in mesh.polygons)))
    return obj


def turned(profile, what, around=14, wave=0.0, waves=7, both=False, phase=0.0):
    """A solid of revolution round Z from (radius, z) points; wave makes the lower edge droop in lobes."""
    n = len(profile) - 1

    def point(u, v):
        k = round(v * n)
        r, z = profile[k]
        lobe = math.cos(2 * math.pi * u * waves + phase)
        fall = wave * (1 - v)
        a = 2 * math.pi * u
        return (r * (1 + 0.45 * fall * lobe) * math.cos(a), r * (1 + 0.45 * fall * lobe) * math.sin(a), z - fall * r * lobe)
    return sheet("turned", point, around, n, M(what), closed=True, both=both)


def box(size, at, what, turn=0.0, roll=0.0, tilt=0.0):
    x, y, z = (s / 2 for s in size)
    verts = [(sx * x, sy * y, sz * z) for sz in (-1, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    faces = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    loose = [verts[i] for f in faces for i in f]  # hard edges
    return put(_object("box", loose, [tuple(range(i * 4, i * 4 + 4)) for i in range(6)], M(what)), at, turn, 1.0, tilt, roll)


def log(a, b, radius, what=WOOD, around=7):
    return tube("log", [a, b], radius, M(what), around=around, steps=1, up=(0.31, 0.2, 0.9))


def pine(name, green, snow=SNOW, around=12, small=False):
    """A tree with thick lobes of snow over the green. small: for far away."""
    parts = [turned([(0.30, -0.4), (0.21, 1.2)], DARK, 6)]
    tiers = ((1.50, 0.85, 1.35), (1.22, 1.68, 1.25), (0.92, 2.46, 1.15), (0.60, 3.18, 1.15)) if not small else ((1.45, 0.8, 1.8), (1.05, 1.9, 1.7), (0.62, 2.95, 1.35))
    for k, (r, z, h) in enumerate(tiers):
        turn = k * 1.3
        parts.append(turned([(r * 0.25, z + 0.12), (r, z), (r * 0.74, z + 0.36)], green, around, 0.10, around // 2, phase=turn))
        if small:
            parts.append(turned([(r * 0.90, z + 0.24), (r * 0.52, z + h * 0.55), (0.03, z + h)], snow, around, 0.10, around // 2, phase=turn))
        else:
            parts.append(turned([(r * 0.93, z + 0.17), (r * 0.86, z + 0.36), (r * 0.45, z + 0.80), (0.05, z + h + (0.12 if k == 3 else 0.0))], snow, around, 0.13, around // 2, phase=turn))
    return finish(name, parts)


def fan(name, coat, belly, scarf, hat=None, flag=None, at=None):
    """A little penguin in the audience, 0.95 m tall, wings up; the whole of it hops."""
    parts = [turned([(0.22, 0.02), (0.33, 0.18), (0.30, 0.42), (0.245, 0.58), (0.255, 0.70), (0.18, 0.85), (0.02, 0.91)], coat, 10)]
    parts.append(blob("belly", (0.26, 0.15, 0.24), (0, -0.20, 0.30), M(belly), around=8, rings=5))
    parts.append(blob("face", (0.195, 0.10, 0.125), (0, -0.175, 0.69), M(belly), around=8, rings=5))
    parts.append(blob("beak", (0.055, 0.10, 0.04), (0, -0.30, 0.66), M(CARROT), around=6, rings=3))
    for x in (-1, 1):
        parts.append(blob("eye", (0.032, 0.02, 0.044), (0.085 * x, -0.262, 0.735), M(COAL), around=5, rings=3))
        parts.append(blob("wing", (0.055, 0.09, 0.21), (0.40 * x, -0.02, 0.60), M(coat), rot=(0, 0.75 * x, 0), around=5, rings=4))
        parts.append(blob("foot", (0.10, 0.14, 0.04), (0.13 * x, -0.13, 0.03), M(CARROT), around=6, rings=3))
    parts.append(turned([(0.27, 0.49), (0.32, 0.53), (0.27, 0.60)], scarf, 9))
    parts.append(blob("end", (0.06, 0.03, 0.13), (0.12, -0.31, 0.42), M(scarf), rot=(0.15, 0.15, 0), around=5, rings=3))
    if hat:
        parts.append(turned([(0.265, 0.77), (0.27, 0.84), (0.20, 0.96), (0.03, 1.03)], hat, 9))
        parts.append(blob("pompon", (0.08, 0.08, 0.08), (0, 0, 1.06), M(SNOW), around=6, rings=4))
    if flag:
        parts.append(log((0.52, -0.02, 0.60), (0.60, -0.02, 1.55), 0.018, WOOD, 5))
        parts.append(_object("flag", [(0.60, -0.02, 1.53), (0.585, -0.02, 1.19), (1.06, -0.02, 1.36), (0.60, -0.02, 1.53), (0.585, -0.02, 1.19), (1.06, -0.02, 1.36)],
                             [(0, 1, 2), (5, 4, 3)], M(flag)))
    return finish(name, parts, moves=lambda p: 1.0)


def fans():
    black, white = ("coat", "#3b4058"), ("belly", "#ffffff")
    fan("FanA", black, white, ("blue", "#3f8fe0"), hat=FLAGS[1], flag=FLAGS[0])
    fan("FanB", ("grey", "#9aa7ba"), white, FLAGS[3], hat=("pink", "#ff8fae"))


def snowman(hat, scarf, lantern=False):
    """The obstacle: 1.6 m wide and 1.7 m high like the usual one, with a hat and a scarf that can be seen from far away."""
    parts = [blob("low", (0.63, 0.60, 0.56), (0, 0, 0.46), M(SNOW), around=16, rings=10), blob("head", (0.43, 0.42, 0.41), (0, 0, 1.22), M(SNOW), around=16, rings=10)]
    for i in range(6):
        a = 2 * math.pi * (i + 0.5) / 6
        parts.append(blob("heap", (0.27, 0.22, 0.14), (0.62 * math.cos(a), 0.56 * math.sin(a), 0.04), M(SNOW), around=8, rings=5))
    for x in (-1, 1):
        parts.append(blob("eye", (0.056, 0.035, 0.072), (0.155 * x, -0.385, 1.29), M(COAL), around=8, rings=6))
        parts.append(blob("shine", (0.018, 0.012, 0.020), (0.155 * x - 0.018, -0.42, 1.318), M(("white", "#ffffff")), around=5, rings=4))
        parts.append(blob("blush", (0.070, 0.02, 0.042), (0.250 * x, -0.335, 1.16), M(("blush", "#ffb3ab")), around=8, rings=5))
        high = 0.0 if not (lantern and x > 0) else -0.12
        parts.append(tube("arm", [(0.50 * x, 0, 0.72), (0.78 * x, -0.03, 0.92 + high), (1.02 * x, -0.02, 1.16 + high * 2)], [0.042, 0.036, 0.024], M(DARK), around=5, steps=2))
        parts.append(log((0.86 * x, -0.02, 1.00 + high * 1.4), (1.05 * x, -0.03, 1.00 + high), 0.020, DARK, 4))
        parts.append(log((0.88 * x, -0.02, 1.02 + high * 1.4), (0.90 * x, -0.03, 1.22 + high), 0.020, DARK, 4))
    parts.append(blob("nose", (0.070, 0.22, 0.070), (0, -0.55, 1.20), M(CARROT), taper=0.9, around=8, rings=6))
    parts.append(tube("mouth", [(0.17 * k, -0.385 + 0.03 * k * k, 1.045 + 0.045 * k * k) for k in (-1, -0.5, 0, 0.5, 1)], 0.018, M(COAL), around=5, steps=1))
    for z in (0.40, 0.64):
        parts.append(blob("button", (0.05, 0.03, 0.05), (0, -0.60 + abs(z - 0.46) * 0.22, z), M(COAL), around=7, rings=5))
    parts.append(tube("scarf", [(0.40 * math.cos(a), 0.39 * math.sin(a), 0.93) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)], 0.085, M(scarf), around=6, steps=1, closed=True))
    parts.append(blob("end", (0.10, 0.045, 0.24), (-0.24, -0.50, 0.74), M(scarf), rot=(0.25, 0.12, 0), around=7, rings=6))
    parts.append(turned([(0.36, 1.44), (0.40, 1.47), (0.36, 1.53)], SNOW, 14))
    parts.append(turned([(0.35, 1.50), (0.33, 1.62), (0.20, 1.76), (0.03, 1.82)], hat, 14))
    parts.append(blob("pompon", (0.12, 0.12, 0.11), (0, 0, 1.84), M(SNOW), around=8, rings=6))
    if lantern:
        parts += [put(p, (0.98, -0.08, 0.42), 0, 0.62) for p in lamp_light()]
    finish("Snowman", parts)


def lamp_light():
    """A lantern with a glowing body, 0.75 m high, hanging from (0, 0, 0.8)."""
    iron = ("iron", "#5b4038")
    parts = [turned([(0.17, 0.06), (0.25, 0.46)], WARM, 6), turned([(0.05, -0.04), (0.17, 0.0), (0.20, 0.07)], iron, 6),
             turned([(0.33, 0.44), (0.31, 0.49), (0.12, 0.62), (0.02, 0.66)], iron, 6), turned([(0.27, 0.50), (0.16, 0.62), (0.02, 0.69)], SNOW, 6)]
    for i in range(6):
        a = 2 * math.pi * i / 6
        parts.append(log((0.18 * math.cos(a), 0.18 * math.sin(a), 0.05), (0.26 * math.cos(a), 0.26 * math.sin(a), 0.47), 0.018, iron, 4))
    parts.append(tube("ring", [(0.07 * math.cos(a), 0, 0.73 + 0.07 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)], 0.018, M(iron), around=4, steps=1, closed=True, up=(0, 1, 0)))
    return parts


def ramp(edge=False):
    """The usual ramp of slide.py (the same size and slope: slide_track.gd counts with it) standing on a wooden frame."""
    def top(u, v):
        x = (u - 0.5) * 2
        e = max(0.0, abs(x) - 0.86) / 0.14
        z = 1.1 * v ** 1.5
        return (x * (1.30 + 0.10 * e + 0.05 * math.sin(v * 9 + x * 3) * e), v * 4.5, z * (1 - 0.35 * e * e) - 0.03 + 0.05 * (1 - e) * min(1, v * 8))
    parts = [sheet("top", top, 20, 10, M(SNOW))]
    lip = tube("lip", [(x * 1.38, 4.47, 1.06 - 0.10 * abs(x) ** 6) for x in np.linspace(-1, 1, 9)], 0.09, M(SNOW), around=7, steps=1)
    parts += [lip, box((2.5, 0.10, 0.95), (0, 4.38, 0.46), DARK)]
    for s in (-1, 1):
        side = [(1.36 * s, 0.6 + k * 0.64, 1.1 * ((0.6 + k * 0.64) / 4.5) ** 1.5 * 0.72 - 0.02) for k in range(7)]
        parts.append(tube("beam", side, 0.10, M(WOOD), around=6, steps=1, wide=0.8))
        verts = [p for k in range(7) for p in ((1.33 * s, side[k][1], -0.05), (1.33 * s, *side[k][1:]))]
        parts.append(_object("wall", verts + verts, [(k * 2, k * 2 + 2, k * 2 + 3, k * 2 + 1) for k in range(6)] + [(14 + k * 2 + 1, 14 + k * 2 + 3, 14 + k * 2 + 2, 14 + k * 2) for k in range(6)], M(("ice", "#8fcdea"))))
        for y in (2.3, 3.3, 4.3):
            parts.append(log((1.40 * s, y, -0.05), (1.40 * s, y, 1.1 * (y / 4.5) ** 1.5 * 0.75), 0.085, DARK, 6))
        if edge:
            parts.append(tube("edge", [(1.27 * s, 0.4 + k * 0.82, 1.1 * ((0.4 + k * 0.82) / 4.5) ** 1.5 + 0.05) for k in range(6)], 0.045, M(WARM), around=5, steps=1))

    def slope(p, c):  # painted, so that the way up can be seen: blue at the foot, with soft furrows, white at the lip
        if abs(p.x) > 1.25 or p.y > 4.4 or abs(p.z - 1.1 * (max(p.y, 0) / 4.5) ** 1.5) > 0.15:
            return c
        k = 0.50 * (1 - p.y / 4.4) ** 0.7 + 0.16 * (math.sin(p.x * 9.0) > 0.2)
        return c * (1 - k) + np.array(linear("#9ccdf0")) * k
    finish("Ramp", parts, tint=slope)


def fence():
    parts = [turned([(0.14, -0.4), (0.135, 0.88)], WOOD, 8), turned([(0.13, 0.86), (0.185, 0.89), (0.15, 0.98), (0.02, 1.02)], SNOW, 9)]
    for z in (0.60, 0.68):
        parts.append(turned([(0.13, z - 0.045), (0.17, z), (0.13, z + 0.045)], ROPE, 8))
    finish("Post", parts, dirt=0.2)
    finish("Rope", [tube("rope", [(0, t, 0.63 - 0.24 * 4 * t * (1 - t)) for t in np.linspace(0, 1, 6)], 0.038, M(ROPE), around=5, steps=1)])


def string(name, length, sag, hang, count):
    """Something hanging on a line of a given length towards +Y; hang(k, at) gives the parts at one place."""
    line = [(0, length * t, -sag * 4 * t * (1 - t)) for t in np.linspace(0, 1, 11)]
    parts = [tube("line", line, 0.028, M(ROPE), around=4, steps=1)]
    for k in range(count):
        t = (k + 0.5) / count
        parts += hang(k, (0, length * t, -sag * 4 * t * (1 - t)))
    return parts


def bunting(name="Bunting", length=8.0):
    half, long_ = 0.23, 0.55

    def flag(k, at):
        x, y, z = at
        tri = [(x, y - half, z), (x, y + half, z), (x, y, z - long_)]
        return [_object("flag", tri + tri, [(0, 1, 2), (5, 4, 3)], M(FLAGS[k % 4]))]
    parts = string(name, length, 0.62, flag, 14)
    drop = lambda p: min(1.0, max(0.0, (-0.62 * 4 * (p.y / length) * (1 - p.y / length) - p.z) / long_))  # noqa: E731
    finish(name, parts, moves=lambda p: drop(p) if drop(p) > 0.3 else 0.0)


def mountain(at, size, tall, seed, snow, rock, around=22, rings=8, clear=0.9, foot=0.0):
    """A big soft mountain with rocky ribs for the horizon. Returns a part with its own colours: list of (vertex colour, clearness)."""
    rng = random.Random(seed)
    ribs = [rng.uniform(-1, 1) for _ in range(7)]
    waves = [(rng.randint(2, 7), rng.uniform(0, 6.28), rng.uniform(0.4, 1.0)) for _ in range(4)]
    lean = rng.uniform(-0.18, 0.18)

    def rough(a):
        return sum(w * math.sin(n * a + f) for n, f, w in waves) / 2.4

    def point(u, v):
        a = 2 * math.pi * u
        w = (1 - v) ** 0.92 * (1 + 0.16 * rough(a) * (1 - v * 0.5)) + 0.035 * (1 - v)
        z = v ** 1.12 + 0.10 * rough(a + 1.3) * v * (1 - v) * 3.0
        round_ = 0.055 * (1 - (1 - v) ** 2) if v > 0.8 else 0.0
        return (at[0] + size * (w * math.cos(a) + lean * v), at[1] + size * 0.6 * w * math.sin(a), at[2] + tall * (z - round_))
    part = sheet("mountain", point, around, rings, M(snow), closed=True, caps=False)
    colors = []
    n = around
    for j in range(rings + 1):
        for i in range(n):
            v, a = j / rings, 2 * math.pi * i / n
            stone = math.sin(5 * a + ribs[0] * 3 + 6 * v) + 0.8 * math.sin(8 * a + ribs[1] * 5 - 7 * v) + ribs[(i * 3 + j * 5) % 7] * 0.5
            k = max(0.0, min(1.0, (stone - 0.35) * 1.8)) * (0.2 < v < 0.95) * 0.9
            c = np.array(linear(snow[1])) * (1 - k) + np.array(linear(rock[1])) * k
            colors.append((*c, foot + (clear - foot) * min(1.0, v * 1.5) ** 0.8))
    return part, colors


def skyline(name, pieces):
    """Joins far things that carry their own colours: pieces = [(part, [(r, g, b, clear)])]; the game paints haze over them (alpha = how clear)."""
    for part, colors in pieces:
        layer = part.data.color_attributes.new(name="Color", type="FLOAT_COLOR", domain="POINT")
        part.data.color_attributes.active_color = layer
        for v, c in zip(layer.data, colors, strict=True):
            v.color = c
    parts = [p for p, _ in pieces]
    join(parts[0], parts[1:])
    mesh = parts[0].data
    parts[0].name = mesh.name = name
    mesh.materials.clear()
    mesh.materials.append(material("sky", "#ffffff"))
    print("model   %s: %d" % (name, sum(len(p.vertices) - 2 for p in mesh.polygons)))


def around(degrees, far):
    """A place on the horizon: 0 = straight ahead (+Y), positive to the right."""
    a = math.radians(degrees)
    return (far * math.sin(a), far * math.cos(a))


def hill(green, snow=SNOW, name="Hill"):
    """A big hill of snow with a little wood on it; stands behind the shore."""
    waves = [(random.randint(2, 4), random.uniform(0, 6), random.uniform(0.05, 0.12)) for _ in range(3)]

    def top(r):
        return 5.4 * (math.cos(math.pi * min(1.0, r / 11.0)) * 0.5 + 0.5) ** 0.85 - 1.2

    def point(u, v):
        a = 2 * math.pi * u
        k = 1 + sum(w * math.sin(n * a + f) for n, f, w in waves)
        r = 11.0 * (1 - v)
        return (r * k * math.cos(a), r * k * 0.8 * math.sin(a), top(r) - (0.8 if v == 0 else 0.0))
    parts = [sheet("hill", point, 15, 6, M(snow), closed=True)]
    for x, y, size in ((-2.6, 0.5, 1.15), (-4.6, -1.0, 0.85), (-0.6, 1.6, 0.95), (3.9, -0.4, 1.05), (5.4, 0.9, 0.75)):
        z = top(math.hypot(x, y / 0.8)) - 0.2
        parts.append(put(turned([(0.3, -0.2), (0.22, 1.0)], DARK, 4), (x, y, z), 0, size))
        for r, low, h in ((1.45, 0.8, 1.8), (1.05, 1.9, 1.7), (0.62, 2.95, 1.35)):
            parts.append(put(turned([(r, low), (r * 0.72, low + 0.36)], green, 8, 0.12, 4), (x, y, z), low, size))
            parts.append(put(turned([(r * 0.92, low + 0.20), (r * 0.52, low + h * 0.55), (0.03, low + h)], snow, 8, 0.12, 4), (x, y, z), low, size))
    finish(name, parts)


def bump(size, tall, at, what=SNOW, around=14):
    """A soft round heap of snow, wide at its foot."""
    return put(sheet("bump", lambda u, v: ((1 - v) * math.cos(6.2832 * u), (1 - v) * math.sin(6.2832 * u), (0.5 + 0.5 * math.cos(math.pi * (1 - v))) ** 0.8), around, 6, M(what), closed=True), at, 0, (size[0], size[1], tall))


def far_pine(at, tall, color, clear, bottom):
    """A tree on the horizon: two cones of four sides."""
    x, y, z = at
    verts, colors, faces = [], [], []
    for r, low, high in ((0.26, 0.08, 0.66), (0.18, 0.42, 1.0)):
        k = len(verts)
        verts += [(x + r * tall * math.cos(a), y + r * tall * math.sin(a), z + low * tall) for a in (0.4, 2.0, 3.5, 5.1)] + [(x, y, z + high * tall)]
        colors += [(*color, clear * (bottom + (1 - bottom) * low))] * 4 + [(*color, clear)]
        faces += [(k + i, k + (i + 1) % 4, k + 4) for i in range(4)]
    return _object("tree", verts, faces, M(SNOW)), colors
