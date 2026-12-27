"""Toys of "the last one on the floe", part one: the snow launchers and what the big ones shoot (pictures: docs/references/floe_launchers.jpg).
The front (-Y) is where the snow flies, the origin is where the wings hold the launcher: nearly everything lies in front of it or above it, because the
belly of the penguin begins right behind it. The player looks from behind: big, wide and high shapes with strong colours. The other toys: floe_toys_2.py.
Usage: tools/blender/build.sh "floe_toys.py [name ...]" """
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from floe_kit import build  # noqa: E402
from shapes import _object, _outwards, blob, join, linear, tube  # noqa: E402
from slide_kit import M, SNOW, put  # noqa: E402
from slide_kit import finish as _finish  # noqa: E402

TAU = 2 * math.pi
RED, DEEPRED = ("red", "#f0453f"), ("deepred", "#a3262c")
YELLOW, GOLD, AMBER = ("yellow", "#ffc928"), ("gold", "#f2a51f"), ("amber", "#c9741a")
ORANGE, DEEPORANGE = ("orange", "#ff8a24"), ("deeporange", "#c94f12")
BLUE, LIGHTBLUE, NAVY = ("blue", "#3d9bee"), ("lightblue", "#7cc4fa"), ("navy", "#24508f")
TEAL, DEEPTEAL = ("teal", "#1fae9f"), ("deepteal", "#127568")
GREEN, LIGHTGREEN, DARKGREEN = ("green", "#3f9f45"), ("lightgreen", "#8fd04f"), ("darkgreen", "#23703a")
OAK, LIGHTOAK, BROWN = ("oak", "#b9793f"), ("lightoak", "#e0b073"), ("brown", "#7d4a2b")
WHITE, BLACK, STEEL = ("white", "#fffdf6"), ("black", "#2b2935"), ("steel", "#93a5b8")
LENS = ("glowlens", "#a9e4ff")


def finish(name, parts, *more, **how):
    """finish() of slide_kit.py, but warm colours stay warm in the shade: under the blue light of the snow yellow would turn olive."""
    obj = _finish(name, parts, *more, **how)
    layer = obj.data.color_attributes.active_color
    for v in obj.data.vertices:
        r, g, b, a = layer.data[v.index].color
        if a > 0.76 or r < 0.02:
            continue
        warm = min(1.0, max(0.0, (r - b) / r * 1.3 - 0.2)) * (0.5 - 0.5 * v.normal.z)
        layer.data[v.index].color = (min(1.0, r * (1 + 0.80 * warm)), min(1.0, g * (1 - 0.04 * warm)), b * (1 - 0.25 * warm), a)
    return obj


# --- shapes ---

def spin(bands, around=14, squash=1.0):
    """A solid of revolution round Z from bands [(colour, [(radius, z), ...]), ...]: every band has a crisp edge to the next one. Go up along the
    outside; at the front the profile may turn back into the hole."""
    verts, faces, looks, mats = [], [], [], []
    for (_, line), (_, after) in zip(bands, bands[1:]):  # no gap where one colour is thinner than its neighbour
        if abs(line[-1][0] - after[0][0]) > 0.002:
            line.append((after[0][0], line[-1][1]))
    for what, line in bands:
        mat = M(what)
        if mat not in mats:
            mats.append(mat)
        rows = []
        for r, z in line:
            count = 1 if r < 1e-6 else around
            rows.append((len(verts), count))
            verts += [(r * math.cos(TAU * i / around), r * squash * math.sin(TAU * i / around), z) for i in range(count)]
        for (a, na), (b, nb) in zip(rows, rows[1:]):
            for i in range(around):
                k = (i + 1) % around
                if na == nb == 1:
                    break
                f = [a + i, a + k, b] if nb == 1 else [a, b + k, b + i] if na == 1 else [a + i, a + k, b + k, b + i]
                faces.append(f)
                looks.append(mats.index(mat))
    obj = _object("spin", verts, faces, mats[0])
    for mat in mats[1:]:
        obj.data.materials.append(mat)
    for p, i in zip(obj.data.polygons, looks):
        p.material_index = i
    return obj


def ahead(part, at=(0, 0, 0), size=1.0):
    """Turns what was built upwards to the front."""
    return put(part, at, 0.0, size, math.pi / 2)


def aside(part, at, right=False):
    """Turns what was built upwards to the side: -X, the right hand of the one who holds it, or +X."""
    return put(part, at, 0.0, 1.0, 0.0, math.pi / 2 if right else -math.pi / 2)


def skin(point, stripes, along, closed=True):
    """A smooth surface point(u, v) painted in stripes with sharp borders: stripes = [(from u, to u, columns, colour)], from and to may be functions of v."""
    at = lambda x, v: x(v) if callable(x) else x  # noqa: E731
    e = 0.0015
    columns, mats = [], []
    for a, b, n, what in stripes:
        mat = M(what)
        if mat not in mats:
            mats.append(mat)
        columns += [(a, b, e + (1 - 2 * e) * i / n, mats.index(mat), i < n) for i in range(n + 1)]
    count = len(columns)
    verts, faces, looks = [], [], []
    for j in range(along + 1):
        v = j / along
        verts += [tuple(point(at(a, v) + (at(b, v) - at(a, v)) * t, v)) for a, b, t, _, _ in columns]
    slivers = []
    for j in range(along):
        for i in range(count if closed else count - 1):
            k = (i + 1) % count
            f = [j * count + i, j * count + k, (j + 1) * count + k, (j + 1) * count + i]
            near = lambda p, q: sum((x - y) ** 2 for x, y in zip(verts[p], verts[q])) < 1e-10  # noqa: E731
            if near(f[0], f[1]) and near(f[2], f[3]):
                continue
            if near(f[0], f[1]):
                f.pop(1)
            elif near(f[2], f[3]):
                f.pop(2)
            (faces if columns[i][4] else slivers).append(f)
            if columns[i][4]:
                looks.append(columns[i][3])
    # the last face decides about the colour of a point, so the thin faces between two stripes come first
    whole = slivers + faces
    if closed:
        whole = _outwards(verts, whole)
    obj = _object("skin", verts, whole, mats[0])
    for mat in mats[1:]:
        obj.data.materials.append(mat)
    for p, i in zip(obj.data.polygons, [columns[f[0] % count][3] for f in slivers] + looks):
        p.material_index = i
    return obj


def even(colors, columns=2, turn=0.0):
    """Stripes of the same width all around for skin()."""
    n = len(colors)
    return [(turn + i / n, turn + (i + 1) / n, columns, c) for i, c in enumerate(colors)]


def brick(size, at, what, soft=0.03, **how):
    """A box with rounded edges, 44 triangles."""
    x, y, z = (s / 2 for s in size)
    verts, faces = [], []
    index = {}
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                for axis in range(3):
                    p = [sx * (x - soft), sy * (y - soft), sz * (z - soft)]
                    p[axis] += (sx, sy, sz)[axis] * soft
                    index[(sx, sy, sz, axis)] = len(verts)
                    verts.append(tuple(p))
    for axis in range(3):
        b, c = (axis + 1) % 3, (axis + 2) % 3
        for s in (-1, 1):
            f = []
            for tb, tc in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                k = [0, 0, 0]
                k[axis], k[b], k[c] = s, tb, tc
                f.append(index[(*k, axis)])
            faces.append(f if s > 0 else f[::-1])
            for t in (-1, 1):  # the edges between the sides axis and b
                ends = []
                for tc in (-1, 1):
                    k = [0, 0, 0]
                    k[axis], k[b], k[c] = s, t, tc
                    ends.append(tuple(k))
                f = [index[(*ends[0], axis)], index[(*ends[0], b)], index[(*ends[1], b)], index[(*ends[1], axis)]]
                faces.append(f if s * t > 0 else f[::-1])
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                f = [index[(sx, sy, sz, a)] for a in range(3)]
                faces.append(f if sx * sy * sz > 0 else f[::-1])
    return put(_object("brick", verts, faces, M(what)), at, **how)


def ring(radius, thick, what, points=12, around=5, part=1.0):
    """A ring lying flat, or a part of it as an open hook."""
    spots = [(radius * math.cos(TAU * part * i / points), radius * math.sin(TAU * part * i / points), 0) for i in range(points + (part < 1))]
    return tube("ring", spots, thick, M(what), around=around, steps=1, closed=part >= 1)


def ball(r, at, what, around=12, rings=8):
    return blob("ball", (r, r, r), at, M(what), around=around, rings=rings)


def snowball(r, at, around=12):
    """A ball of snow, pressed by hand: not quite round."""
    part = ball(r, (0, 0, 0), SNOW, around, around * 2 // 3)
    for v in part.data.vertices:
        p = v.co / r
        v.co *= 1.0 + 0.05 * math.sin(p.x * 5 + 1) * math.sin(p.y * 6) * math.sin(p.z * 5 + 2)
    return put(part, at)


def grip(top, foot, what, r=0.075, cap=None):
    """A handle one holds, a little wider at the foot."""
    x, y, z = top
    middle = ((x + foot[0]) / 2, (y + foot[1]) / 2 - 0.02, (z + foot[2]) / 2)
    parts = [tube("grip", [top, middle, foot], [r, r * 0.92, r * 1.12], M(what), around=9, steps=2, wide=0.78)]
    if cap:
        parts.append(blob("cap", (r * 1.0, r * 1.28, r * 0.5), foot, M(cap), around=9, rings=4))
    return parts


def crank_arm(at, arm, knob, hub=YELLOW, reach=(0.13, 0.20)):
    """A crank on the right side: the hub at the place, the arm back and down, a thick knob."""
    x, y, z = at
    back, down = reach
    return [aside(spin([(hub, [(0.10, -0.03), (0.10, 0.04), (0.075, 0.06)]), (arm, [(0.05, 0.05), (0.05, 0.09), (0.0, 0.10)])], 12), at),
            brick((0.045, 0.075, math.hypot(back, down) + 0.08), (x - 0.085, y + back / 2, z - down / 2), arm, 0.018, tilt=math.atan2(back, down)),
            aside(spin([(knob, [(0.0, -0.02), (0.035, -0.02), (0.048, 0.03), (0.055, 0.13), (0.045, 0.17), (0.0, 0.175)])], 9), (x - 0.10, y + back, z - down))]


def glass(obj, parts, name, color, clear):
    """Adds see-through glass as a second material (FloeScenery leaves those called Glass* alone)."""
    mat = bpy.data.materials.new("Glass" + name)
    mat.use_nodes = True
    node = mat.node_tree.nodes["Principled BSDF"]
    node.inputs["Base Color"].default_value = (*linear(color), 1.0)
    node.inputs["Alpha"].default_value = clear
    node.inputs["Roughness"].default_value = 0.08
    mat.blend_method = "BLEND"
    for part in parts:
        part.data.materials.clear()
        part.data.materials.append(mat)
        layer = part.data.color_attributes.new(name="Color", type="FLOAT_COLOR", domain="POINT")
        part.data.color_attributes.active_color = layer
        for d in layer.data:
            d.color = (1, 1, 1, 1)
    join(obj, parts)
    return obj


# --- launchers ---

def sling():
    """The forked stick, spread to both sides so that it reads from behind, with a ball of snow in the pouch."""
    y = -0.30
    parts = [spin([(LIGHTOAK, [(0.0, -0.40), (0.06, -0.395), (0.085, -0.37)]), (OAK, [(0.085, -0.37), (0.085, -0.25)]), (BLUE, [(0.097, -0.26), (0.102, -0.13), (0.097, 0.0)]),
                   (OAK, [(0.085, -0.01), (0.088, 0.10)])], 10)]
    for s in (-1, 1):
        parts.append(tube("prong", [(0, 0.0, 0.04), (0.10 * s, 0, 0.15), (0.23 * s, -0.01, 0.28), (0.29 * s, -0.02, 0.45), (0.31 * s, -0.03, 0.63)], [0.088, 0.088, 0.082, 0.076, 0.076], M(OAK), around=9, steps=2, up=(0, 1, 0)))
        parts.append(put(spin([(LIGHTOAK, [(0.078, -0.01), (0.066, 0.015), (0.0, 0.02)])], 9), (0.311 * s, -0.032, 0.63)))
        parts.append(put(spin([(RED, [(0.078, -0.07), (0.10, -0.055), (0.10, -0.025), (0.088, 0.0), (0.10, 0.025), (0.10, 0.055), (0.078, 0.07)])], 10), (0.302 * s, -0.025, 0.51)))
        parts.append(tube("band", [(0.30 * s, 0.05, 0.51), (0.235 * s, 0.22, 0.42), (0.15 * s, 0.40, 0.33)], 0.026, M(RED), around=6, steps=1, wide=1.5))
        parts.append(blob("knot", (0.045, 0.05, 0.045), (0.155 * s, 0.40, 0.33), M(DEEPRED), around=7, rings=5))
    parts.append(blob("pouch", (0.185, 0.13, 0.13), (0, 0.44, 0.295), M(BROWN), around=12, rings=7))
    parts.append(snowball(0.165, (0, 0.385, 0.335), 14))
    for p in parts:
        put(p, (0, y, 0))
    return finish("sling", parts)


def crank():
    """The snow blaster: a glass ball full of snow on a round blue body, a pipe behind, a crank on the right."""
    parts = [ahead(spin([(BLUE, [(0.0, -0.03), (0.13, -0.02), (0.20, 0.02), (0.215, 0.07), (0.215, 0.36), (0.20, 0.41), (0.13, 0.44)]),
                         (ORANGE, [(0.13, 0.42), (0.165, 0.43), (0.165, 0.50), (0.13, 0.51)]),
                         (LIGHTBLUE, [(0.105, 0.50), (0.105, 0.60), (0.15, 0.72)]),
                         (BLUE, [(0.15, 0.71), (0.185, 0.72), (0.19, 0.76), (0.19, 0.84), (0.175, 0.865), (0.14, 0.865)]),
                         (NAVY, [(0.14, 0.865), (0.11, 0.72), (0.0, 0.70)])], 16), (0, 0.10, 0.03))]
    parts.append(put(spin([(ORANGE, [(0.15, -0.04), (0.17, 0.0), (0.155, 0.075), (0.0, 0.075)])], 14), (0, -0.12, 0.225)))
    middle = (0, -0.12, 0.50)
    for i, (r, a, z) in enumerate([(0.10, 0.2, -0.12), (0.10, 1.45, -0.12), (0.10, 2.7, -0.12), (0.10, 3.95, -0.12), (0.10, 5.2, -0.12), (0.115, 0.8, 0.02), (0.115, 2.4, 0.02), (0.115, 4.0, 0.02), (0.115, 5.5, 0.03), (0.0, 0, 0.12)]):
        parts.append(ball(0.078, (middle[0] + r * math.cos(a), middle[1] + r * math.sin(a), middle[2] + z), SNOW, 7, 5))
    pipe = [(0.0, 0.10, 0.02), (0, 0.17, 0.07), (0, 0.19, 0.22), (0, 0.19, 0.40), (0, 0.13, 0.50), (0, 0.06, 0.51)]
    parts.append(tube("pipe", pipe, 0.055, M(LIGHTBLUE), around=9, steps=2, up=(1, 0, 0)))
    parts.append(put(spin([(ORANGE, [(0.055, -0.035), (0.075, -0.03), (0.075, 0.03), (0.055, 0.035)])], 10), (0, 0.193, 0.29)))
    parts.append(ahead(spin([(ORANGE, [(0.05, -0.05), (0.08, -0.045), (0.08, 0.02), (0.05, 0.03)])], 10), (0, 0.085, 0.51)))
    parts += crank_arm((-0.21, -0.12, 0.04), LIGHTBLUE, YELLOW)
    parts.append(aside(spin([(YELLOW, [(0.10, -0.03), (0.10, 0.03), (0.07, 0.045)]), (BLUE, [(0.05, 0.04), (0.0, 0.06)])], 12), (0.21, -0.12, 0.04), True))
    parts += grip((0, -0.10, -0.12), (0, -0.03, -0.42), BLUE, 0.085, NAVY)
    obj = finish("crank", parts)
    return glass(obj, [ball(0.225, middle, WHITE, 14, 8)], "Ball", "#bfe6ff", 0.30)


def trumpet():
    """A golden horn with a red rubber ball behind; the bell is wide, one sees its rim from behind."""
    parts = [ahead(spin([(RED, [(0.0, -0.19), (0.09, -0.165), (0.155, -0.10), (0.17, -0.02), (0.145, 0.07), (0.07, 0.13)]),
                         (TEAL, [(0.08, 0.10), (0.095, 0.115), (0.095, 0.175), (0.08, 0.19)]),
                         (YELLOW, [(0.115, 0.18), (0.125, 0.20), (0.125, 0.44)]), (TEAL, [(0.125, 0.43), (0.15, 0.44), (0.15, 0.50), (0.125, 0.51)]),
                         (YELLOW, [(0.125, 0.50), (0.14, 0.60), (0.18, 0.70), (0.25, 0.79), (0.335, 0.86)]), (GOLD, [(0.335, 0.85), (0.365, 0.865), (0.365, 0.895), (0.335, 0.91)]),
                         (AMBER, [(0.335, 0.905), (0.22, 0.83), (0.13, 0.70)]), (BROWN, [(0.13, 0.70), (0.0, 0.60)])], 20), (0, 0.02, 0.10))]
    for i in range(3):
        y = -0.21 - 0.095 * i
        parts.append(put(spin([(TEAL, [(0.045, 0.0), (0.045, 0.05), (0.03, 0.06)]), (GOLD, [(0.018, 0.05), (0.018, 0.13)]), (ORANGE if i != 1 else RED, [(0.0, 0.12), (0.05, 0.125), (0.055, 0.15), (0.045, 0.17), (0.0, 0.175)])], 9), (0, y, 0.21)))
    parts += grip((0, -0.22, 0.0), (0, -0.14, -0.36), YELLOW, 0.075)
    parts.append(put(spin([(TEAL, [(0.0, -0.03), (0.09, -0.025), (0.10, 0.0), (0.085, 0.045)])], 10), (0, -0.14, -0.38), size=(0.85, 1.1, 1)))
    for s in (-1, 1):
        parts.append(blob("pad", (0.02, 0.05, 0.12), (0.058 * s, -0.175, -0.17), M(ORANGE), rot=(0.2, 0, 0), around=8, rings=5))
    parts.append(tube("guard", [(0, -0.23, -0.17), (0, -0.40, -0.16), (0, -0.50, -0.08), (0, -0.50, 0.02)], 0.028, M(GOLD), around=7, steps=2, up=(1, 0, 0)))
    parts.append(tube("trigger", [(0, -0.30, 0.0), (0, -0.32, -0.06), (0, -0.36, -0.10)], [0.03, 0.026, 0.018], M(RED), around=6, steps=1, up=(1, 0, 0)))
    return finish("trumpet", parts)


def candy(path, r, stripes=3, twist=4.0, around=4):
    """A cane with red and white stripes winding around a smooth path (a function of 0..1 -> place, in the plane x = 0)."""
    def point(u, v):
        y, z = path(v)
        y2, z2 = path(min(1.0, v + 0.01))
        y1, z1 = path(max(0.0, v - 0.01))
        l_ = math.hypot(y2 - y1, z2 - z1)
        ny, nz = (z2 - z1) / l_, -(y2 - y1) / l_
        a = TAU * (u + twist * v / stripes)
        return (r * math.cos(a), y + ny * r * math.sin(a), z + nz * r * math.sin(a))
    return point, even([RED, WHITE] * stripes, around // 2)


def straw():
    """A thick striped cane with a golden scope on top."""
    def path(v):
        turn, far = 0.14, 0.72
        bend = math.pi * 0.72 * turn
        s = v * (bend + 0.06 + far)
        if s < 0.06:
            a = math.pi * 0.72
            return (0.0 + turn * math.sin(a) + math.cos(a) * -(0.06 - s) * -1 - 0.0, 0.10 - turn + turn * math.cos(a) - math.sin(a) * (0.06 - s))
        s -= 0.06
        if s < bend:
            a = (bend - s) / turn
            return (turn * math.sin(a), 0.10 - turn + turn * math.cos(a))
        return (-(s - bend), 0.10)
    r = 0.115
    point, stripes = candy(path, r, 3, 5.2, 4)
    parts = [skin(point, stripes, 19)]
    y, z = path(0)
    parts.append(blob("end", (r, r * 0.8, r * 0.8), (0, y - 0.005, z), M(WHITE), around=12, rings=6))
    parts.append(ahead(spin([(RED, [(r, -0.04), (r + 0.022, -0.03), (r + 0.022, 0.03), (r - 0.015, 0.035)]), (DEEPRED, [(r - 0.015, 0.035), (r - 0.02, -0.05), (0.0, -0.06)])], 14), (0, -0.73, 0.10)))
    parts.append(snowball(0.088, (0, -0.72, 0.10), 10))
    for y in (-0.14, -0.55):  # the clamps
        parts.append(ahead(spin([(TEAL, [(r, -0.06), (r + 0.022, -0.05), (r + 0.022, 0.05), (r, 0.06)])], 14), (0, y, 0.10)))
    parts.append(brick((0.09, 0.09, 0.14), (0, -0.20, 0.27), TEAL, 0.02))
    parts.append(ahead(spin([(GOLD, [(0.0, -0.03), (0.075, -0.025), (0.095, 0.0), (0.095, 0.05), (0.07, 0.075)]), (YELLOW, [(0.07, 0.07), (0.075, 0.15)]), (TEAL, [(0.09, 0.14), (0.09, 0.22)]),
                             (YELLOW, [(0.078, 0.21), (0.085, 0.31), (0.105, 0.35)]), (GOLD, [(0.105, 0.345), (0.122, 0.36), (0.122, 0.45), (0.10, 0.46)]), (LENS, [(0.10, 0.455), (0.0, 0.45)])], 14), (0, -0.03, 0.385)))
    parts.append(ahead(spin([(LENS, [(0.0, 0.0), (0.06, 0.006), (0.066, 0.012)])], 10), (0, 0.004, 0.385)))
    for s in (-1, 1):
        parts.append(blob("rivet", (0.012, 0.022, 0.022), (0.138 * s, -0.14, 0.10), M(YELLOW), around=6, rings=4))
    top, foot = (-0.15, 0.0), (-0.08, -0.36)
    p2, s2 = candy(lambda v: (foot[0] + (top[0] - foot[0]) * v, foot[1] + (top[1] - foot[1]) * v), 0.078, 3, 2.4, 2)
    parts.append(skin(p2, s2, 8))
    parts.append(blob("foot", (0.078, 0.078, 0.04), (0, foot[0], foot[1]), M(RED), around=10, rings=4))
    parts.append(tube("trigger", [(0, -0.25, -0.03), (0, -0.27, -0.08), (0, -0.32, -0.12)], [0.03, 0.026, 0.016], M(GOLD), around=6, steps=1, up=(1, 0, 0)))
    parts.append(put(spin([(LIGHTOAK, [(0.0, -0.24), (0.035, -0.235), (0.05, -0.19), (0.038, -0.09), (0.045, -0.06), (0.0, -0.055)]), (STEEL, [(0.016, -0.06), (0.016, 0.04)])], 9), (0, -0.55, 0.0)))
    return finish("straw", parts)


def fin(points, root, what, thick=0.03, tip=0.35):
    """A fin: a soft plate from the root line to the points of its edge (pairs), thinner outside. In the plane of the given places."""
    n = len(points)
    verts, faces = [], []
    a = [tuple(p) for p in root]
    b = [tuple(p) for p in points]
    normal = _normal(a[0], a[-1], b[n // 2])
    for side in (1, -1):
        for row, t in ((a, thick), (b, thick * tip)):
            verts += [tuple(p[k] + normal[k] * t * side for k in range(3)) for p in row]
    for i in range(n - 1):
        faces.append([i, i + 1, n + i + 1, n + i])
        faces.append([2 * n + i, 3 * n + i, 3 * n + i + 1, 2 * n + i + 1])
        faces.append([n + i, n + i + 1, 3 * n + i + 1, 3 * n + i])
    faces.append([0, n, 3 * n, 2 * n])
    faces.append([n - 1, 3 * n - 1, 4 * n - 1, 2 * n - 1])
    return _object("fin", verts, _outwards(verts, faces), M(what))


def _normal(a, b, c):
    u, w = [b[k] - a[k] for k in range(3)], [c[k] - a[k] for k in range(3)]
    n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]
    size = math.sqrt(sum(x * x for x in n)) or 1.0
    return [x / size for x in n]


def eye(parts, x, y, z, r, turn=0.0, white=WHITE):
    """A round cartoon eye on the side of something."""
    s = 1 if x > 0 else -1
    parts.append(blob("eye", (r * 0.45, r, r), (x, y, z), M(white), rot=(0, 0, turn * s), around=12, rings=7))
    parts.append(blob("pupil", (r * 0.3, r * 0.58, r * 0.62), (x + r * 0.27 * s, y - r * 0.15, z), M(BLACK), rot=(0, 0, turn * s), around=10, rings=6))
    parts.append(ball(r * 0.2, (x + r * 0.5 * s, y - r * 0.32, z + r * 0.28), WHITE, 6, 4))


def fish():
    """The fish bazooka: a fat orange fish with a big mouth full of snow, its tail and back fin up."""
    parts = []
    rows = [(0.0, -0.02), (0.075, 0.0), (0.135, 0.08), (0.205, 0.20), (0.245, 0.34), (0.245, 0.46), (0.215, 0.58), (0.165, 0.68)]
    at = (0, 0.12, 0.14)
    parts.append(ahead(spin([(ORANGE, rows), (ORANGE, [(0.165, 0.67), (0.195, 0.71), (0.205, 0.75), (0.19, 0.785), (0.15, 0.79)]), (DEEPRED, [(0.15, 0.79), (0.13, 0.70), (0.0, 0.62)])], 16, 1.12), at))
    parts.append(snowball(0.145, (0, -0.60, 0.14), 14))
    # tail, fins
    parts.append(fin([(0, 0.14, 0.44), (0, 0.23, 0.50), (0, 0.30, 0.43), (0, 0.27, 0.29), (0, 0.21, 0.17), (0, 0.27, 0.04), (0, 0.29, -0.10), (0, 0.21, -0.15), (0, 0.13, -0.08)], [(0, 0.04, 0.21), (0, 0.06, 0.20), (0, 0.08, 0.19), (0, 0.09, 0.17), (0, 0.10, 0.15), (0, 0.09, 0.13), (0, 0.08, 0.11), (0, 0.06, 0.10), (0, 0.04, 0.09)], YELLOW, 0.055))
    parts.append(fin([(0, -0.02, 0.46), (0, -0.03, 0.62), (0, -0.14, 0.60), (0, -0.22, 0.61), (0, -0.33, 0.52), (0, -0.44, 0.41)],
                     [(0, -0.05, 0.30), (0, -0.12, 0.34), (0, -0.20, 0.37), (0, -0.27, 0.38), (0, -0.35, 0.38), (0, -0.43, 0.37)], YELLOW, 0.045))
    for s in (-1, 1):
        parts.append(fin([(0.33 * s, -0.02, 0.17), (0.40 * s, 0.0, 0.08), (0.37 * s, -0.03, 0.0), (0.33 * s, -0.09, -0.05)],
                         [(0.21 * s, -0.17, 0.14), (0.22 * s, -0.18, 0.11), (0.225 * s, -0.20, 0.07), (0.22 * s, -0.22, 0.05)], YELLOW, 0.028))
        eye(parts, 0.19 * s, -0.43, 0.245, 0.085, -0.5)
        parts.append(tube("gill", [(0.215 * s, -0.29, 0.27), (0.25 * s, -0.33, 0.15), (0.21 * s, -0.30, 0.02)], 0.014, M(DEEPORANGE), around=5, steps=2, up=(1, 0, 0)))
        for k, (y, z) in enumerate([(-0.10, 0.22), (-0.10, 0.10), (-0.20, 0.27)]):  # scales
            w = 0.222 if k < 2 else 0.20
            parts.append(tube("scale", [(w * 0.97 * s, y, z + 0.045), (w * 1.03 * s, y + 0.035, z), (w * 0.97 * s, y, z - 0.045)], 0.009, M(DEEPORANGE), around=4, steps=1, up=(1, 0, 0)))
    parts += grip((0, -0.13, -0.08), (0, -0.05, -0.40), NAVY, 0.08, BLACK)
    parts.append(tube("guard", [(0, -0.12, -0.24), (0, -0.26, -0.24), (0, -0.32, -0.16), (0, -0.32, -0.08)], 0.024, M(NAVY), around=6, steps=2, up=(1, 0, 0)))
    parts.append(tube("trigger", [(0, -0.20, -0.10), (0, -0.22, -0.18)], [0.028, 0.018], M(YELLOW), around=6, steps=1, up=(1, 0, 0)))
    return finish("fish", parts)


def rind(long_, wide, stripes=8, columns=2, wave=0.012):
    """The skin of a melon round Z, 0..long_, with wavy dark stripes."""
    def point(u, v):
        t = math.pi * v
        r = wide * math.sin(t) ** 0.8
        return (r * math.cos(TAU * u), r * math.sin(TAU * u), long_ * (0.5 - 0.5 * math.cos(t)))
    list_ = []
    for i in range(stripes):
        a, b = i / stripes, (i + 0.52) / stripes
        s = 1 if i % 2 else -1
        w1 = lambda v, a=a, s=s: a + wave * math.sin(v * 17 + s)  # noqa: E731
        w2 = lambda v, b=b, s=s: b - wave * math.sin(v * 15 - s)  # noqa: E731
        w3 = lambda v, a=a + 1 / stripes, s=-s: a + wave * math.sin(v * 17 + s)  # noqa: E731
        list_ += [(w1, w2, columns, DARKGREEN), (w2, w3, columns, LIGHTGREEN)]
    return point, list_


def melon():
    """The watermelon mortar: fat striped body, wide green mouth, yellow crank, a curly stalk."""
    point, stripes = rind(0.62, 0.275, 8, 1)
    parts = [ahead(skin(point, stripes, 11), (0, 0.12, 0.13))]
    parts.append(ahead(spin([(RED, [(0.17, 0.0), (0.195, 0.02), (0.195, 0.12)]), (LIGHTGREEN, [(0.19, 0.11), (0.25, 0.12), (0.265, 0.14), (0.265, 0.20), (0.25, 0.225), (0.205, 0.23)]), (DARKGREEN, [(0.205, 0.23), (0.16, 0.10), (0.0, 0.08)])], 18), (0, -0.40, 0.13)))
    parts += crank_arm((-0.265, -0.16, 0.13), YELLOW, RED, RED)
    parts.append(aside(spin([(RED, [(0.10, -0.03), (0.10, 0.04), (0.07, 0.055), (0.0, 0.06)])], 12), (0.262, -0.16, 0.13), True))
    parts.append(tube("stalk", [(0, 0.11, 0.14), (0, 0.16, 0.18), (0.02, 0.17, 0.27), (0.03, 0.10, 0.32), (0.0, 0.05, 0.40), (-0.05, 0.10, 0.47), (0.0, 0.16, 0.45), (0.03, 0.12, 0.40)], [0.034, 0.03, 0.026, 0.024, 0.022, 0.02, 0.018, 0.012], M(GREEN), around=6, steps=2, up=(0.9, 0.3, 0.1)))
    for s in (-1, 1):
        parts.append(blob("leaf", (0.085, 0.05, 0.018), (0.09 * s, 0.05, 0.40), M(LIGHTGREEN), rot=(0.4, -0.5 * s, 0.3 * s), around=8, rings=4))
    parts += grip((0, -0.17, -0.10), (0, -0.09, -0.42), RED, 0.085, DEEPRED)
    for s in (-1, 1):
        parts.append(blob("pad", (0.018, 0.048, 0.11), (0.066 * s, -0.135, -0.26), M(YELLOW), rot=(0.22, 0, 0), around=8, rings=5))
    parts.append(tube("trigger", [(0, -0.28, -0.12), (0, -0.30, -0.19), (0, -0.35, -0.22)], [0.032, 0.028, 0.018], M(YELLOW), around=6, steps=1, up=(1, 0, 0)))
    return finish("melon", parts)


def dryer():
    """The icy hair dryer: a round yellow body, orange mouth and back, a teal pad, curls of cold air at the mouth."""
    at = (0, 0.13, 0.16)
    parts = [ahead(spin([(ORANGE, [(0.0, -0.02), (0.11, -0.01), (0.155, 0.02), (0.18, 0.07)]), (AMBER, [(0.18, 0.07), (0.195, 0.08)]),
                         (YELLOW, [(0.195, 0.08), (0.245, 0.14), (0.265, 0.22), (0.26, 0.30), (0.225, 0.40), (0.175, 0.50), (0.15, 0.58)]),
                         (ORANGE, [(0.155, 0.57), (0.165, 0.60), (0.175, 0.70), (0.215, 0.78)]), (ORANGE, [(0.215, 0.78), (0.235, 0.80), (0.23, 0.825), (0.20, 0.83)]),
                         (DEEPORANGE, [(0.20, 0.83), (0.15, 0.68), (0.0, 0.64)])], 18), at)]
    for i in range(3):  # slots at the back
        parts.append(brick((0.20 - 0.05 * abs(i - 1), 0.03, 0.026), (0, 0.137, 0.16 + 0.062 * (i - 1)), BROWN, 0.010))
    for s in (-1, 1):
        parts.append(aside(spin([(ORANGE, [(0.12, -0.03), (0.12, 0.02), (0.105, 0.035), (0.0, 0.04)])], 14), (0.245 * s, -0.10, 0.17), s > 0))
        for i in range(3):
            parts.append(brick((0.02, 0.15 - 0.045 * abs(i - 1), 0.024), (0.285 * s, -0.10, 0.17 + 0.05 * (i - 1)), BROWN, 0.008))
    parts += grip((0, -0.12, -0.02), (0, -0.07, -0.40), YELLOW, 0.09, GOLD)
    parts.append(blob("pad", (0.05, 0.035, 0.12), (0, -0.005, -0.22), M(TEAL), rot=(0.12, 0, 0), around=8, rings=6))
    parts.append(brick((0.075, 0.06, 0.12), (0, -0.21, -0.12), TEAL, 0.025, tilt=-0.15))
    ice = ("glowice", "#bdeeff")
    for k, (x, z, s) in enumerate([(-0.13, 0.24, 1), (0.13, 0.20, -1), (0.0, 0.06, 1)]):  # cold air
        curl = [(x * 0.6, -0.56, z), (x * 0.9, -0.70, z + 0.02 * s), (x * 1.1, -0.80, z)]
        curl += [(x * 1.2, -0.85 - (0.070 - 0.008 * i) * math.sin(i * 0.95), z + (0.075 - (0.075 - 0.009 * i) * math.cos(i * 0.95)) * s) for i in range(7)]
        parts.append(tube("curl", curl, [0.010, 0.020, 0.026, 0.026, 0.025, 0.023, 0.021, 0.018, 0.014, 0.006], M(ice), around=5, steps=1, up=(1, 0, 0)))
    return finish("dryer", parts)


def cup(r, out_=RED, inside=DEEPRED):
    """The suction cup round Z: the neck at 0, the rim in front."""
    return spin([(out_, [(0.0, -0.01 * r), (0.26 * r, 0.0), (0.28 * r, 0.26 * r), (0.62 * r, 0.42 * r), (0.86 * r, 0.72 * r), (0.93 * r, 1.05 * r)]),
                 (out_, [(0.93 * r, 1.03 * r), (1.02 * r, 1.08 * r), (1.02 * r, 1.18 * r), (0.90 * r, 1.22 * r)]), (inside, [(0.90 * r, 1.22 * r), (0.62 * r, 0.80 * r), (0.0, 0.62 * r)])], 16)


def rod():
    """The fishing rod: a teal pole bent over the front, a big reel, the red suction cup hanging from its tip."""
    pole = [(0, 0.10, -0.34), (0, -0.02, -0.02), (0, -0.14, 0.28), (0, -0.30, 0.58), (0, -0.54, 0.84), (0, -0.88, 0.98)]
    parts = [tube("pole", pole[1:], [0.05, 0.045, 0.038, 0.03, 0.022], M(TEAL), around=8, steps=3, up=(1, 0, 0))]
    parts.append(tube("grip", [(0, 0.11, -0.36), (0, 0.06, -0.21), (0, 0.0, -0.06)], [0.072, 0.066, 0.066], M(TEAL), around=9, steps=1, up=(1, 0, 0)))
    parts.append(ball(0.082, (0, 0.115, -0.38), GOLD, 9, 6))
    parts.append(tube("sleeve", [(0, 0.005, -0.075), (0, -0.045, 0.045)], 0.085, M(YELLOW), around=9, steps=1, up=(1, 0, 0)))
    parts.append(tube("sleeve", [(0, -0.09, 0.14), (0, -0.115, 0.20)], 0.066, M(YELLOW), around=9, steps=1, up=(1, 0, 0)))
    for p, d in ((pole[3], 0.05), (pole[4], 0.045), (pole[5], 0.045)):
        parts.append(blob("wrap", (0.046, 0.046, 0.040), p, M(GOLD), around=7, rings=4))
        parts.append(put(ring(0.036, 0.011, GOLD, 8, 4), (0, p[1] - 0.02, p[2] - d - 0.02), 0, 1, 0.8))
    # the reel in front of the pole, its axle across
    y, z = -0.20, 0.06
    parts.append(brick((0.07, 0.14, 0.06), (0, y + 0.10, z), GOLD, 0.02))
    parts.append(aside(spin([(TEAL, [(0.0, -0.15), (0.12, -0.145), (0.145, -0.12), (0.145, -0.085), (0.12, -0.07)]), (WHITE, [(0.10, -0.07), (0.112, 0.0), (0.10, 0.07)]),
                             (TEAL, [(0.12, 0.07), (0.145, 0.085), (0.145, 0.12), (0.12, 0.145), (0.0, 0.15)])], 14), (0, y, z)))
    parts += crank_arm((-0.15, y, z), YELLOW, ORANGE, GOLD, (0.05, 0.15))
    line = ("line", "#dfe7ee")
    parts.append(tube("line", [(0, y - 0.05, z + 0.10), (0, -0.33, 0.51), (0, -0.56, 0.77), (0, -0.90, 0.91)], 0.008, M(line), around=4, steps=1, up=(1, 0, 0)))
    parts.append(tube("line", [(0, -0.90, 0.92), (0.0, -0.92, 0.66), (0, -0.88, 0.47)], 0.009, M(line), around=4, steps=2, up=(1, 0, 0)))
    parts.append(ahead(cup(0.20), (0, -0.84, 0.34)))
    parts.append(put(ring(0.04, 0.014, STEEL, 8, 5), (0, -0.88, 0.43), 0, 1, 0, math.pi / 2))
    return finish("rod", parts)


# --- what the big ones shoot ---

def shot_fish():
    """A small plump fish flying with its mouth ahead."""
    parts = [ahead(spin([(LIGHTBLUE, [(0.0, -0.13), (0.045, -0.12), (0.095, -0.03), (0.115, 0.06), (0.095, 0.15), (0.06, 0.195)]), (("lip", "#ff9f8c"), [(0.055, 0.19), (0.065, 0.205), (0.05, 0.225), (0.0, 0.20)])], 12, 1.15), (0, 0, 0))]
    parts.append(blob("belly", (0.075, 0.14, 0.07), (0, -0.05, -0.072), M(WHITE), around=8, rings=6))
    parts.append(fin([(0, 0.23, 0.13), (0, 0.18, 0.0), (0, 0.23, -0.13)], [(0, 0.10, 0.03), (0, 0.12, 0.0), (0, 0.10, -0.03)], YELLOW, 0.022))
    parts.append(fin([(0, 0.07, 0.20), (0, -0.01, 0.215), (0, -0.09, 0.15)], [(0, 0.03, 0.10), (0, -0.03, 0.12), (0, -0.09, 0.12)], YELLOW, 0.02))
    for s in (-1, 1):
        parts.append(fin([(0.18 * s, 0.05, 0.03), (0.19 * s, 0.05, -0.05), (0.14 * s, 0.0, -0.08)], [(0.095 * s, -0.04, 0.01), (0.10 * s, -0.04, -0.02), (0.095 * s, -0.05, -0.04)], YELLOW, 0.014))
        eye(parts, 0.082 * s, -0.125, 0.045, 0.036, -0.4)
    return finish("shot_fish", parts)


def shot_melon():
    """A whole little melon that rolls over in the air."""
    point, stripes = rind(0.42, 0.185, 7, 1)
    parts = [ahead(skin(point, stripes, 9), (0, 0.21, 0)), tube("stalk", [(0, 0.20, 0), (0, 0.24, 0.03), (0.02, 0.24, 0.08)], [0.022, 0.018, 0.012], M(GREEN), around=5, steps=2, up=(1, 0, 0))]
    return finish("shot_melon", parts)


def shot_rod():
    """The suction cup on its way, a bit of line behind."""
    parts = [ahead(cup(0.19), (0, 0.10, 0)), put(ring(0.04, 0.014, STEEL, 8, 5), (0, 0.13, 0), 0, 1, 0, math.pi / 2)]
    parts.append(tube("line", [(0, 0.16, 0), (0.02, 0.23, 0.02), (-0.02, 0.31, -0.01)], 0.012, M(WHITE), around=4, steps=2, up=(1, 0, 0)))
    return finish("shot_rod", parts)


if __name__ == "__main__":
    build({"sling": sling, "crank": crank, "trumpet": trumpet, "straw": straw, "fish": fish, "melon": melon, "dryer": dryer, "rod": rod,
           "shot_fish": shot_fish, "shot_melon": shot_melon, "shot_rod": shot_rod})
