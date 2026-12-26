"""The kitchen and the bathroom of the ice house (docs/references/house_furniture_2.jpg): assets/models/house/<id>.glb. How to: furniture_kit.py.
Run through tools/blender/build.sh, only some: "furniture_2.py stove sink". Nodes that wait for their moment (tiny()) are too small to be seen."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from furniture_kit import *  # noqa: E402,F403

PI, TAU = math.pi, 2 * math.pi
OAK, OAK_DARK, OAK_LIGHT = "#b57c48", "#8f5a31", "#cf9a62"
GREY, IRON = "#aab4c0", "#55585f"
ENAMEL, SHADE = "#fbfcfe", "#cfe0ee"
BERRY, BLUEBERRY, LEAF = "#d63a55", "#4a55a8", "#5aa550"
PINK = "#f3a3b8"


# --- more shapes ---

_box, _rope, _stick = box, rope, stick


def box(at, size, color, kind="soft", bevel=0.03, turn=(0, 0, 0), segments=0, edge=None):
    """Small things need less round edges."""
    return _box(at, size, color, kind, bevel, turn, segments or (1 if min(size) < 0.2 else 2), edge)


def rope(points, radius, color, kind="soft", around=8, *more, **others):
    thick = radius if isinstance(radius, (int, float)) else max(radius)
    return _rope(points, radius, color, kind, 18 if thick > 0.15 else min(around, 5 if thick < 0.015 else 6 if thick < 0.03 else 8), *more, **others)


def stick(a, b, radius, color, kind="soft", around=8, end=None):
    return _stick(a, b, radius, color, kind, min(around, 5 if radius < 0.015 else 8 if radius < 0.05 else 14), end)

def rounded(w, h, r, at=(0, 0), n=4):
    """The outline of a board with round corners against the clock; r = one radius or four: low left, low right, high right, high left."""
    r = (r,) * 4 if isinstance(r, (int, float)) else r
    out = []
    for k, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        cx, cy = at[0] + sx * (w / 2 - r[k]), at[1] + sy * (h / 2 - r[k])
        if r[k] <= 0:
            out.append((cx, cy))
        else:
            out += [(cx + r[k] * math.cos(a), cy + r[k] * math.sin(a)) for a in np.linspace(PI + k * PI / 2, PI * 1.5 + k * PI / 2, n + 1)]
    return out


def tray(outline, z0, z1, color, kind="soft", bevel=0.0, segments=1, edge=None):
    """A lying board: outline = (x, y) points."""
    return place(slab([(x, -y) for x, y in outline], z0, z1, color, kind, bevel, edge, segments), turn=(PI / 2, 0, 0))


def hollow(at, size, hole, deep, color, inside, kind="soft", bevel=0.03, segments=2, turn=(0, 0, 0)):
    """A block with a hole in its front: hole = (x0, x1, z0, z1) seen from the middle of the block."""
    x, y, z = (s / 2 for s in size)
    a, b, c, d = hole
    ring = lambda x0, x1, z0, z1, q: [(x0, q, z0), (x1, q, z0), (x1, q, z1), (x0, q, z1)]  # noqa: E731
    v = ring(-x, x, -z, z, -y) + ring(-x, x, -z, z, y) + ring(a, b, c, d, -y) + ring(a, b, c, d, -y + deep)
    f = [(4, 7, 6, 5), (12, 13, 14, 15)]
    for k in range(4):
        m = (k + 1) % 4
        f += [(k, 4 + k, 4 + m, m), (k, m, 8 + m, 8 + k), (8 + k, 8 + m, 12 + m, 12 + k)]
    o = mesh_of("hollow", v, shapes._outwards(v, [list(q) for q in f]), look(color, kind))
    o.data.materials.append(look(inside))
    for p in o.data.polygons:
        p.material_index = 1 if all(i > 7 for i in p.vertices) else 0
    finish(o, bevel, segments)
    o.modifiers.new("w", "WEIGHTED_NORMAL").keep_sharp = True  # flat walls stay flat round the hole
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier="w")
    return place(dye(o, lambda p, n, c: mix(c, "#4a3a5e", 0.16 * (0.5 - 0.5 * n.z))), at, turn)


def dome(w, d, z0, z1, corner, soft_, color, kind="shine", at=(0, 0)):
    """A cover with a round upper edge (soft_ = how round) and round corners."""
    rows = [(0.0, z0)] + [(soft_ * (1 - math.cos(t)), z1 - soft_ + soft_ * math.sin(t)) for t in np.linspace(0, PI / 2, 5)]
    lines = [rounded(w - 2 * k, d - 2 * k, max(0.01, corner - k * 0.6), at, 3) for k, _z in rows]
    n = len(lines[0])
    return sheet("dome", lambda u, v: (*lines[round(v * (len(rows) - 1))][round(u * n) % n], rows[round(v * (len(rows) - 1))][1]), n, len(rows) - 1, look(color, kind), closed=True, caps=True)


def grain(lines, color=OAK_DARK, thick=0.006):
    """Thin lines on wood: lists of (x, y, z) on an upright board, seen from the side they are turned to (out = the normal)."""
    parts = []
    for out, pts in lines:
        for k in range(len(pts) - 1):
            a, b = np.array(pts[k], float), np.array(pts[k + 1], float)
            w = np.cross(out, b - a)
            w = w / np.linalg.norm(w)
            ta, tb = (0.2 if k == 0 else 1.0) * thick, (0.2 if k == len(pts) - 2 else 1.0) * thick
            quad = [a - w * ta, a + w * ta, b + w * tb, b - w * tb]
            if np.dot(np.cross(quad[1] - quad[0], quad[2] - quad[0]), out) < 0:
                quad.reverse()
            parts.append(flat([tuple(q) for q in quad], color))
    return parts


def loft(rows, color, kind="soft", around=24, power=2.0, caps=True, back=None):
    """Ovals one above another: (half width, half depth, y of the middle, z); power > 2 = more like a square; back = where it is cut off flat."""
    def point(u, v):
        w, d, y, z = rows[min(len(rows) - 1, round(v * (len(rows) - 1)))]
        a = TAU * u
        c, s = math.cos(a), math.sin(a)
        py = y + d * math.copysign(abs(s) ** (2 / power), s)
        return w * math.copysign(abs(c) ** (2 / power), c), min(py, back) if back is not None else py, z
    return sheet("loft", point, around, len(rows) - 1, look(color, kind), closed=True, caps=caps)


def hinged(o, turn):
    """Turns the own axes of a finished node (its shape stays where it is): so it can swing round a slanting axis."""
    rot = Matrix.Rotation(turn[2], 4, "Z") @ Matrix.Rotation(turn[1], 4, "Y") @ Matrix.Rotation(turn[0], 4, "X")
    o.data.transform(rot.inverted())
    o.rotation_euler = rot.to_euler()
    return o


def beside(right, front):
    """The turn of a Stand that looks this way. Penguins stand beside the piece, so that the player sees what happens (and their faces)."""
    return math.atan2(right, front)


def tiny(o):
    """Waits unseen for its moment: the script makes it grow."""
    o.scale = (0.001,) * 3
    return o


def see(o, much):
    """How well glass is seen: 1 = like all glass, less = clearer."""
    dye(o)
    for c in o.data.color_attributes["Color"].data:
        c.color = (*c.color[:3], much)
    return o


def pane(points, color="#dff3fb", much=0.35):
    """A flat piece of glass, seen from both sides."""
    o = mesh_of("pane", list(points) * 2, [tuple(range(len(points))), tuple(range(2 * len(points) - 1, len(points) - 1, -1))], look(color, "glass"))
    for p in o.data.polygons:
        p.use_smooth = False
    return see(o, much)


def flat(points, color, kind="soft"):
    """A painted spot: a flat shape with one side, against the clock seen from where it is seen."""
    o = mesh_of("flat", list(points), [tuple(range(len(points)))], look(color, kind))
    o.data.polygons[0].use_smooth = False
    return o


def lather(at, lumps, seed=1, wide=(0.3, 0.2), big=0.07, high=0.05):
    """Foam: a heap of white balls."""
    rnd = random.Random(seed)
    out = []
    for k in range(lumps):
        a, r = k * 2.4 + rnd.uniform(-0.2, 0.2), math.sqrt((k + 0.5) / lumps)
        s = big * rnd.uniform(0.7, 1.25)
        o = ball((at[0] + wide[0] * r * math.cos(a), at[1] + wide[1] * r * math.sin(a), at[2] + high * (1 - r) + s * 0.3), (s, s, s * 0.85), "#ffffff", around=7, rings=5)
        out.append(suds(o))
    return out


def suds(o):
    return dye(o, lambda p, n, c: mix("#ffffff", "#a9d3ee", 0.55 * max(0.0, 0.25 - n.z)))


def planks(radius, count, z, at=(0, 0), color=OAK, turn=0.0, thick=0.09):
    """A round wooden top made of boards; its upper side is at z."""
    parts = [wooden(turned([(radius * 0.93, -thick), (radius, -thick * 0.7), (radius, -thick * 0.25), (radius * 0.975, -0.004)], (*at, z), color, around=28 if radius > 0.5 else 18), "x", OAK_LIGHT, OAK_DARK)]
    r = radius * 0.968
    for k in range(count):
        y0, y1 = (-r + 2 * r * k / count) + 0.004, (-r + 2 * r * (k + 1) / count) - 0.004
        ends = [(math.sqrt(max(0.0, r * r - y * y)), y) for y in np.linspace(y0, y1, 5)]
        line = [(x, y, 0) for x, y in ends] + [(-x, y, 0) for x, y in reversed(ends)]
        o = flat(line, color)
        tone = (0.10, 0.42, 0.22, 0.50, 0.30, 0.16)[k % 6]
        dye(o, lambda p, n, c, t=tone: mix(mix(c, OAK_LIGHT, 0.35 + t), OAK_DARK, 0.16 * (0.5 + 0.5 * math.sin(3 * p.x + 9 * t))))
        parts.append(place(o, (*at, z), (0, 0, turn)))
    return parts


def pump(at, color, label, size=1.0):
    """A soap bottle: (bottle, its head)."""
    x, y, z = at
    s = size
    bottle = [turned([(0.070 * s, 0), (0.078 * s, 0.02 * s), (0.078 * s, 0.17 * s), (0.055 * s, 0.215 * s), (0.030 * s, 0.23 * s), (0.030 * s, 0.255 * s)], at, color, "shine", 14),
              place(slab(rounded(0.075 * s, 0.10 * s, 0.02 * s, n=2), -0.083 * s, -0.070 * s, label), (x, y, z + 0.10 * s))]
    head = [stick((x, y, z + 0.25 * s), (x, y, z + 0.32 * s), 0.013 * s, GREY, "shine", 6), stick((x, y, z + 0.32 * s), (x, y, z + 0.345 * s), 0.032 * s, "#d5dde6", "shine", 10),
            rope([(x, y, z + 0.335 * s), (x + 0.05 * s, y - 0.03 * s, z + 0.335 * s), (x + 0.075 * s, y - 0.045 * s, z + 0.315 * s)], 0.013 * s, "#d5dde6", "shine", 6, 2)]
    return bottle, head


def goldfish(size, body, fin):
    """A small simple fish looking to -X round its own middle."""
    o = ball((0, 0, 0), (0.5 * size, 0.18 * size, 0.31 * size), body, around=8, rings=6)
    parts = [dye(o, lambda p, n, c: mix(c, "#ffffff", 0.35 * max(0.0, -n.z)))]
    for line in ([(0.40, 0.0), (0.76, -0.26), (0.68, 0.0), (0.76, 0.26)], [(-0.16, 0.24), (0.22, 0.20), (0.20, 0.42)], [(-0.02, -0.26), (0.16, -0.22), (0.16, -0.40)]):
        parts.append(slab([(a * size, b * size) for a, b in line], -0.03 * size, 0.03 * size, fin))
    for s in (-1, 1):
        parts.append(ball((-0.29 * size, s * 0.135 * size, 0.07 * size), (0.055 * size, 0.03 * size, 0.055 * size), COAL, around=5, rings=3))
    return parts


def popped(at, size, rnd, around=5, rings=3, lumps=4):
    """A flake of popcorn."""
    out = []
    first = rnd.uniform(0, TAU)
    for k in range(lumps):
        a = first + TAU * k / (lumps - 1)
        p = (0, 0, 0.32 * size) if k == lumps - 1 else (0.36 * size * math.cos(a), 0.36 * size * math.sin(a), 0)
        s = size * rnd.uniform(0.40, 0.52)
        o = ball(tuple(q + c for q, c in zip(p, at)), s, "#fbe6ae", around=around, rings=rings)
        out.append(dye(o, lambda q, n, c, m=at: mix(mix("#fdeec0", "#eab95c", 0.8 * max(0.0, 0.35 - n.z)), "#d9983c", 0.6 * max(0.0, 1 - (Vector(q) - Vector(m)).length / (size * 0.42)))))
    return out


# --- the kitchen ---

def stove():
    red, cream = "#e6705f", "#f9ecd0"
    parts = [hollow((0, 0.02, 0.47), (1.16, 0.92, 0.70), (-0.36, 0.36, -0.20, 0.17), 0.55, red, "#6d4438", "shine", 0.045),
             box((0, 0.0, 0.89), (1.18, 0.98, 0.17), cream, "shine", 0.04),
             slab(rounded(1.18, 0.46, (0.02, 0.02, 0.14, 0.14), (0, 1.13), 5), 0.39, 0.49, cream, "shine", 0.03, segments=2),
             slab(rounded(0.26, 0.11, 0.02, (0, 1.20), 2), 0.375, 0.40, GREY, "shine", 0.008),
             box((0, -0.06, 0.975), (1.0, 0.76, 0.03), "#6c6a6e", bevel=0.012, segments=1)]
    for x in (-0.46, 0.46):
        for y in (-0.32, 0.36):
            parts.append(turned([(0.05, 0), (0.07, 0.03), (0.07, 0.13)], (x, y, 0), "#b04d42", around=10))
    for x in (-0.25, 0.25):
        for y in (-0.25, 0.14):
            parts.append(turned([(0.075, 0), (0.075, 0.02), (0.05, 0.03), (0.05, 0.04)], (x, y, 0.985), "#c3c8ce", "shine", 12))
            for k in range(6):
                a = k * PI / 3 + 0.3
                c, s = math.cos(a), math.sin(a)
                parts.append(rope([(x + 0.155 * c, y + 0.155 * s, 0.99), (x + 0.135 * c, y + 0.135 * s, 1.035), (x + 0.04 * c, y + 0.04 * s, 1.035)], 0.013, "#3c3d44", around=4, steps=1))
    for z in (0.40,):  # the rack of the oven
        for y in np.linspace(-0.34, 0.02, 5):
            parts.append(stick((-0.36, y, z), (0.36, y, z), 0.009, GREY, around=4))
    body = made("Body", parts)
    for k, x in enumerate((-0.42, -0.24, 0.0, 0.24, 0.42)):
        knob = [place(turned([(0.058, 0), (0.058, 0.02), (0.046, 0.045), (0.044, 0.05)], (0, 0, 0), GREY, "shine", 12), (x, -0.488, 0.89), (PI / 2, 0, 0)),
                box((x, -0.545, 0.89), (0.022, 0.03, 0.088), "#8d97a4", "shine", 0.006, segments=1)]
        made("Knob%d" % k, knob, (x, -0.49, 0.89), body)
    # the oven door falls open round its lower edge
    bars = [slab(rounded(0.96, 0.115, 0.02, (0, 0.2125), 2), -0.495, -0.435, cream, "shine", 0.012), slab(rounded(0.96, 0.175, 0.02, (0, 0.6675), 2), -0.495, -0.435, cream, "shine", 0.012)]
    bars += [slab(rounded(0.15, 0.36, 0.0, (x, 0.42)), -0.495, -0.435, cream, "shine", 0.012) for x in (-0.405, 0.405)]
    bars.append(slab(rounded(0.68, 0.34, 0.03, (0, 0.425), 2), -0.470, -0.455, "#5b3a33", "glass"))
    bars += [pane([(x, -0.474, 0.27), (x + 0.10, -0.474, 0.27), (x + 0.30, -0.474, 0.58), (x + 0.20, -0.474, 0.58)], "#ffffff", 0.28) for x in (-0.28, -0.12)]
    bars.append(rope([(-0.40, -0.49, 0.67), (-0.38, -0.565, 0.675), (0, -0.575, 0.675), (0.38, -0.565, 0.675), (0.40, -0.49, 0.67)], 0.028, GREY, "shine", 8, 3))
    made("Door", bars, (0, -0.44, 0.17), body)
    # what is baked: fish biscuits on a tray that slides out
    sweets = [box((0, -0.17, 0.425), (0.62, 0.46, 0.025), "#8a8d95", "shine", 0.01, segments=1)]
    for x, y in ((-0.19, -0.27), (0.02, -0.27), (0.21, -0.27), (-0.12, -0.07), (0.12, -0.07)):
        biscuit = goldfish(0.15, "#eeb765", "#d8934a")
        sweets += [place(o, (x, y, 0.455), (-PI / 2, 0, 0)) for o in biscuit]
    made("Tray", sweets, (0, -0.17, 0.425), body)
    tiny(made("Biscuit", goldfish(0.24, "#eeb765", "#d8934a"), (0, 0, 0), body)).location = (0, -0.17, 0.5)  # this one is eaten
    # the soup
    x, y, z = 0.25, 0.10, 1.045
    pot = [turned([(0.20, 0), (0.235, 0.025), (0.24, 0.24), (0.262, 0.25), (0.262, 0.27), (0.232, 0.27), (0.225, 0.215)], (x, y, z), "#c2cad3", "shine", 22),
           turned([(0.228, 0.20), (0.228, 0.218)], (x, y, z), "#dc8f3e", around=20)]
    for s in (-1, 1):
        pot.append(rope([(x + s * 0.235, y - 0.07, z + 0.20), (x + s * 0.32, y - 0.06, z + 0.21), (x + s * 0.32, y + 0.06, z + 0.21), (x + s * 0.235, y + 0.07, z + 0.20)], 0.021, IRON, around=6, steps=2))
    for a, r, c in ((0.3, 0.13, "#fbe3b0"), (1.7, 0.15, "#fbe3b0"), (2.6, 0.08, "#f4a64c"), (3.7, 0.15, "#fbe3b0"), (4.6, 0.12, "#7fae5c"), (5.6, 0.16, "#f4a64c")):
        pot.append(ball((x + r * math.cos(a), y + r * math.sin(a), z + 0.222), (0.034, 0.030, 0.014), c, around=7, rings=4))
    pot = made("Pot", pot, (x, y, z), body)
    spoon = [wooden(rope([(x + 0.03, y, z + 0.12), (x + 0.12, y - 0.02, z + 0.30), (x + 0.24, y - 0.05, z + 0.52)], [0.022, 0.020, 0.028], OAK, around=8, steps=3), "z"), ball((x + 0.02, y, z + 0.11), (0.05, 0.05, 0.03), OAK, around=8, rings=5)]
    made("Spoon", spoon, (x, y, z + 0.21), pot)
    lx, ly, lz = -0.25, 0.14, 1.05
    lid = [turned([(0.25, 0), (0.262, 0.012), (0.255, 0.03), (0.17, 0.065), (0.05, 0.08)], (lx, ly, lz), "#d3dae1", "shine", 20), turned([(0.02, 0.07), (0.022, 0.10), (0.04, 0.115), (0.035, 0.14)], (lx, ly, lz), IRON, around=10)]
    made("Lid", lid, (lx, ly, lz), body)
    marker("LidOn", (x, y, z + 0.27), to=pot)  # the lid lies here on the pot
    fire = [stick((x + 0.12 * math.cos(a), y + 0.12 * math.sin(a), 0.995), (x + 0.15 * math.cos(a), y + 0.15 * math.sin(a), 1.055), 0.026, "#ff9d3c", "glow", 5, 0.004) for a in np.linspace(0, TAU, 12, endpoint=False)]
    made("Fire", fire, (x, y, 0.995), body)
    marker("Steam", (x, y, z + 0.30), to=body)
    stand((1.06, -0.4, 0), beside(-1, -0.25))


def sink():
    c, light, top = "#66bfb0", "#79cdbd", "#eef2f7"
    x0, x1, h = -0.46, 0.32, 0.90
    xm, w = (x0 + x1) / 2, x1 - x0
    parts = [hollow((0, 0.02, 0.43), (1.86, 0.86, 0.74), (xm - 0.31, xm + 0.31, -0.28, 0.08), 0.5, c, "#2f6f69", bevel=0.05),
             box((0, 0.04, 0.05), (1.72, 0.74, 0.10), "#4d9c91", bevel=0.02, segments=1)]
    parts.append(tray([(-0.98, -0.47), (x0, -0.47), (x0, 0.22), (x1, 0.22), (x1, -0.47), (0.98, -0.47), (0.98, 0.49), (-0.98, 0.49)], h - 0.11, h, top, "shine", 0.028, 2))
    parts.append(hollow((xm, -0.15, h - 0.15), (w + 0.01, 0.35, 0.76), (-w / 2 + 0.06, w / 2 - 0.06, -0.31, 0.32), 0.27, "#fdfeff", "#c5dcec", "shine", 0.035, 2, (-PI / 2, 0, 0)))
    parts.append(flat([(xm + a, b, h - 0.085) for a, b in ((-0.34, -0.47), (0.34, -0.47), (0.34, 0.18), (-0.34, 0.18))], "#9ad0ec", "shine"))
    # the tap
    tx, ty = xm, 0.34
    parts += [turned([(0.065, 0), (0.065, 0.025), (0.042, 0.04), (0.042, 0.14)], (tx, ty, h), BRASS, "shine", 12),
              rope([(tx, ty, h + 0.13), (tx, ty, h + 0.38), (tx, ty - 0.05, h + 0.49), (tx, ty - 0.16, h + 0.52), (tx, ty - 0.26, h + 0.46), (tx, ty - 0.28, h + 0.37)], 0.033, BRASS, "shine", 10, 3, up=(1, 0, 0)),
              stick((tx, ty - 0.28, h + 0.33), (tx, ty - 0.28, h + 0.385), 0.043, BRASS, "shine", 10)]
    # the rack for the dishes
    rx, ry, rw, rd = 0.64, 0.10, 0.50, 0.50
    for z, k in ((h + 0.02, 0.92), (h + 0.23, 1.0)):
        parts.append(rope([(rx + a * k, ry + b * k, z) for a, b in rounded(rw, rd, 0.05, n=1)], 0.014, "#8f9aa7", "shine", 5, 1, True))
    bars = [(a, s * rd / 2) for a in np.linspace(-rw / 2 + 0.05, rw / 2 - 0.05, 7) for s in (-1, 1)] + [(s * rw / 2, b) for b in np.linspace(-rd / 2 + 0.07, rd / 2 - 0.07, 6) for s in (-1, 1)]
    parts += [stick((rx + a * 0.92, ry + b * 0.92, h + 0.02), (rx + a, ry + b, h + 0.23), 0.0085, "#a3adb9", "shine", 4) for a, b in bars]
    # what lies about and never moves
    parts += [o for q in pump((-0.80, 0.26, h), "#7ed0bd", "#f3f7da", 1.15) for o in q]
    parts += [box((-0.70, -0.24, h + 0.022), (0.25, 0.16, 0.035), "#5fa85a", bevel=0.012, segments=1), box((-0.70, -0.24, h + 0.068), (0.25, 0.16, 0.065), "#f6d052", bevel=0.02)]
    parts += [suds(ball(p, q, WHITE, around=8, rings=5)) for p, q in (((0.10, -0.48, h + 0.02), 0.07), ((0.17, -0.52, h - 0.03), 0.06), ((0.10, -0.53, h - 0.05), 0.05), ((0.15, -0.54, h - 0.11), 0.04), ((0.145, -0.54, h - 0.16), 0.022))]

    def front(x, z, w_, h_, grip):
        return [box((x, -0.435, z), (w_, 0.05, h_), light, bevel=0.018), rope(grip, 0.017, BRASS, "shine", 6, 2)]
    for z, h_ in ((0.645, 0.20), (0.335, 0.36)):
        g = z + h_ * 0.1
        parts += front(0.625, z, 0.50, h_, [(0.53, -0.455, g + 0.015), (0.545, -0.51, g), (0.705, -0.51, g), (0.72, -0.455, g + 0.015)])
    body = made("Body", parts)
    for name, s in (("HandleL", -1), ("HandleR", 1)):
        x = tx + s * 0.18
        made(name, [turned([(0.045, 0), (0.045, 0.02), (0.028, 0.04), (0.034, 0.085), (0.02, 0.10)], (x, ty, h), BRASS, "shine", 10),
                    stick((x, ty, h + 0.09), (x + s * 0.10, ty - 0.03, h + 0.125), 0.013, BRASS, "shine", 6, 0.020)], (x, ty, h), body)
    for name, s in (("DoorL", -1), ("DoorR", 1)):
        g = xm + s * 0.055
        made(name, front(xm + s * 0.182, 0.335, 0.361, 0.44, [(g, -0.455, 0.42), (g, -0.51, 0.405), (g, -0.51, 0.295), (g, -0.455, 0.28)]), (xm + s * 0.358, -0.415, 0.335), body)
    # somebody lives under the sink
    crab = [ball((xm, -0.16, 0.20), (0.15, 0.10, 0.10), "#ee6a4e", around=12, rings=7)]
    for s in (-1, 1):
        crab += [stick((xm + s * 0.05, -0.20, 0.27), (xm + s * 0.055, -0.21, 0.35), 0.012, "#ee6a4e", around=5), ball((xm + s * 0.055, -0.21, 0.36), 0.035, WHITE, around=8, rings=5), ball((xm + s * 0.055, -0.24, 0.362), (0.018, 0.012, 0.02), COAL, around=6, rings=4),
                 ball((xm + s * 0.20, -0.22, 0.26), (0.055, 0.045, 0.075), "#e4533c", around=8, rings=5, rot=(0, s * 0.5, 0)), stick((xm + s * 0.11, -0.18, 0.20), (xm + s * 0.19, -0.21, 0.22), 0.02, "#e4533c", around=5)]
    made("Crab", crab, (xm, -0.16, 0.10), body)
    dishes = []
    for y, col, r in ((0.24, "#8fc8cf", 0.20), (0.15, ENAMEL, 0.19)):
        dishes.append(place(turned([(r * 0.5, 0), (r * 0.62, 0.008), (r, 0.030), (r, 0.042), (r * 0.62, 0.022), (r * 0.58, 0.02)], (0, 0, 0), col, "shine", 20), (rx - 0.05, y, h + 0.035 + r), (PI / 2 - 0.22, 0, 0)))
    made("Plates", dishes, (rx - 0.05, 0.2, h + 0.04), body)
    made("Cup", [turned([(0.075, 0), (0.078, 0.01), (0.058, 0.15), (0.050, 0.16)], (rx + 0.08, -0.04, h + 0.035), "#f3bf63", "shine", 14)], (rx + 0.08, -0.04, h + 0.035), body)
    foam = lather((xm, -0.13, h - 0.065), 19, 4, (0.29, 0.28), 0.080, 0.045)
    made("Foam", foam, (xm, -0.14, h - 0.07), body)
    made("Water", [see(turned([(0.050, -0.42), (0.034, -0.34), (0.024, -0.15), (0.026, 0)], (tx, ty - 0.28, h + 0.335), "#a9e0f8", "glass", 10), 1.6)], (tx, ty - 0.28, h + 0.335), body)
    stand((-1.34, -0.55, 0), beside(1, -0.35))
    stand((1.35, -0.55, 0), beside(-1, -0.35))


def table():
    top = 0.80
    parts = planks(0.80, 6, top, thick=0.10)
    for k in range(4):
        a = k * PI / 2
        x, y = 0.52 * math.cos(a), 0.52 * math.sin(a)
        parts.append(place(wooden(box((0, 0, 0), (0.13, 0.13, 0.71), OAK, bevel=0.025, segments=1), "z", OAK_LIGHT, OAK_DARK), (x, y, 0.355), (0, 0, a)))
    for a in (0, PI / 2):
        parts.append(place(wooden(box((0, 0, 0), (1.0, 0.07, 0.09), OAK, bevel=0.015, segments=1), "x", OAK_LIGHT, OAK_DARK), (0, 0, 0.66), (0, 0, a)))
    body = made("Body", parts)
    for k in range(4):
        a = (PI + 0.25, -0.25, PI / 2 + 0.60, PI / 2 - 0.60)[k]  # nobody sits with the back to the player
        c, s = math.cos(a), math.sin(a)
        x, y, h = 1.22 * c, 1.22 * s, 0.46
        seat = planks(0.29, 4, h, (x, y), turn=0.0, thick=0.075)
        for q in range(4):
            b = a + PI / 4 + q * PI / 2
            seat.append(wooden(stick((x + 0.25 * math.cos(b), y + 0.25 * math.sin(b), 0), (x + 0.17 * math.cos(b), y + 0.17 * math.sin(b), h - 0.05), 0.042, OAK, around=8, end=0.040), "z", OAK_LIGHT, OAK_DARK))
            e = b + PI / 2
            seat.append(wooden(stick((x + 0.215 * math.cos(b), y + 0.215 * math.sin(b), 0.19), (x + 0.215 * math.cos(e), y + 0.215 * math.sin(e), 0.19), 0.022, OAK_DARK, around=6), "x", OAK_LIGHT, OAK_DARK))
        stool = made("Stool%d" % k, seat, (x, y, 0), body)
        sit((x, y, h + 0.005), a - PI / 2, stool)  # looks at the table
        # dinner for everybody
        px, py = 0.52 * c, 0.52 * s
        dish = [turned([(0.10, 0), (0.12, 0.006), (0.19, 0.025), (0.19, 0.034), (0.12, 0.016)], (px, py, top + 0.004), ("#f7e3df", "#dff0ea", "#e2ecf8", "#fbeecb")[k], "shine", 18)]
        dish += [place(o, (px, py, top + 0.05), (PI / 2, 0, a)) for o in goldfish(0.21, ("#f2a04c", "#6fb4dc", "#ee7f6c", "#f4c955")[k], ("#e07a35", "#4b8fc0", "#cf5a4c", "#e0a236")[k])]
        tiny(made("Dish%d" % k, dish, (px, py, top + 0.004), body))


def pancakes():
    yellow, pale, orange = "#f3bf62", "#f9d484", "#e88356"
    left, right, r1, r2 = (-0.42, -0.08), (0.48, -0.10), 0.54, 0.43
    # the base: two round plates grown together
    line = []
    for a in np.linspace(0, TAU, 34, endpoint=False):
        d = np.array((math.cos(a), math.sin(a)))
        best = 0.0
        for t in np.linspace(0, 1, 25):  # a waist between them
            m = np.array(left) * (1 - t) + np.array(right) * t
            r = (r1 * (1 - t) + r2 * t) - 0.17 * math.sin(PI * t) ** 1.5
            b = float(m @ d)
            q = b * b - float(m @ m) + r * r
            if q > 0:
                best = max(best, b + math.sqrt(q))
        line.append((best * d[0], best * d[1]))
    parts = [tray([(x * 1.0, y * 1.0) for x, y in line], 0.14, 0.33, pale, "shine", 0.045, 2), tray([(x * 1.012, y * 1.015) for x, y in line], 0.06, 0.15, orange, "shine", 0.02)]
    for x, y in ((-0.72, -0.30), (-0.15, -0.42), (0.75, -0.26), (0.60, 0.16), (-0.70, 0.20)):
        parts.append(turned([(0.05, 0), (0.06, 0.02), (0.06, 0.07)], (x, y, 0), "#b9563a", around=8))
    # the arm: a bent column that carries the head over the pan
    turn = 0.42
    ax, ay = 0.24, 0.24
    arm = [(-0.14, 0.30), (0.24, 0.30), (0.24, 1.40), (0.21, 1.51), (0.13, 1.55), (-0.62, 1.50), (-0.62, 1.00), (-0.26, 1.00), (-0.18, 0.97), (-0.14, 0.88)]
    parts.append(place(slab(arm, -0.17, 0.17, yellow, "shine", 0.045, segments=2), (ax, ay, 0), (0, 0, turn)))
    along = np.array((math.cos(turn), math.sin(turn)))
    hx, hy = left
    parts += [turned([(0.25, 0.98), (0.275, 1.0), (0.275, 1.07)], (hx, hy, 0), orange, "shine", 22), turned([(0.275, 1.07), (0.275, 1.40), (0.25, 1.44), (0.11, 1.45)], (hx, hy, 0), pale, "shine", 22),
              turned([(0.055, 0.80), (0.075, 0.82), (0.075, 0.87), (0.115, 0.89), (0.125, 0.96), (0.17, 0.965), (0.17, 1.0)], (hx, hy, 0), GREY, "shine", 14)]
    side = np.array((math.sin(turn), -math.cos(turn)))  # the front of the column

    def on(u, z, out):
        p = np.array((ax, ay)) + along * u + side * (0.17 + out)
        return (p[0], p[1], z)
    parts += [stick(on(0.05, 1.27, 0), on(0.05, 1.27, 0.035), 0.11, "#8f98a6", "shine", 16), stick(on(0.05, 0.93, 0), on(0.05, 0.93, 0.04), 0.115, GREY, "shine", 16)]
    for a, col, r in ((-2.12, "#58a9d0", 0.026), (-1.42, "#74bf4e", 0.026)):
        p = np.array(left) + (r1 - 0.01) * np.array((math.cos(a), math.sin(a)))
        parts.append(ball((p[0], p[1], 0.235), r, col, "glow", 8, 5))
    for a in (-2.35, -0.80, 0.75, 2.3):  # the hot plate under the pan
        parts.append(box((left[0] + 0.33 * math.cos(a), left[1] + 0.33 * math.sin(a), 0.355), (0.15, 0.09, 0.06), "#e06a3f", bevel=0.015, segments=1, turn=(0, 0, a)))
    parts.append(turned([(0.36, 0), (0.38, 0.015), (0.38, 0.025)], (*right, 0.33), ENAMEL, "shine", 24))
    body = made("Body", parts)
    a = -1.76
    p = np.array(left) + (r1 - 0.02) * np.array((math.cos(a), math.sin(a)))
    dial = [place(turned([(0.065, 0), (0.065, 0.045), (0.05, 0.06)], (0, 0, 0), orange, "shine", 12), (0, 0, 0), (PI / 2, 0, 0)), box((0, -0.065, 0), (0.018, 0.02, 0.09), "#c4603c", bevel=0.004, segments=1)]
    hinged(made("Dial", [place(o, (p[0], p[1], 0.235), (0, 0, a + PI / 2)) for o in dial], (p[0], p[1], 0.235), body), (0, 0, a + PI / 2))
    knob = [stick(on(0.05, 1.27, 0.03), on(0.05, 1.27, 0.075), 0.075, orange, "shine", 14), place(box((0, 0, 0), (0.028, 0.03, 0.14), "#d06a44", "shine", 0.008, segments=1), on(0.05, 1.27, 0.085), (0, 0.5, turn))]
    hinged(made("Knob", knob, on(0.05, 1.27, 0.03), body), (0, 0, turn))
    lever = [stick(on(0.05, 0.93, 0.03), on(0.05, 0.93, 0.10), 0.055, "#8f98a6", "shine", 12), stick(on(0.05, 0.93, 0.08), on(0.30, 1.22, 0.13), 0.022, GREY, "shine", 8), ball(on(0.32, 1.24, 0.135), 0.068, "#ee6f45", "shine", 14, 9)]
    hinged(made("Lever", lever, on(0.05, 0.93, 0.04), body), (0, 0, turn))
    made("Button", [stick((hx, hy, 1.43), (hx, hy, 1.54), 0.065, "#8f98a6", "shine", 12), turned([(0.13, 1.53), (0.15, 1.55), (0.15, 1.60), (0.125, 1.63)], (hx, hy, 0), orange, "shine", 18)], (hx, hy, 1.43), body)
    # the pan, the dough and the pancakes
    pz = 0.375
    pan = [turned([(0.36, 0), (0.40, 0.02), (0.435, 0.12), (0.445, 0.13), (0.42, 0.135), (0.39, 0.045), (0.10, 0.04)], (*left, pz), "#4d4f57", around=26)]
    c, s = math.cos(2.75), math.sin(2.75)
    pan.append(rope([(left[0] + c * f - s * g, left[1] + s * f + c * g, pz + 0.10) for f, g in ((0.41, -0.08), (0.53, -0.07), (0.53, 0.07), (0.41, 0.08))], 0.022, "#3e4048", around=6, steps=2))
    pan = made("Pan", pan, (*left, pz), body)
    blot = [(left[0] + (0.235 + 0.035 * math.sin(3 * a + 1) + 0.022 * math.sin(5 * a)) * math.cos(a), left[1] + (0.215 + 0.03 * math.sin(3 * a + 1) + 0.02 * math.sin(4 * a)) * math.sin(a)) for a in np.linspace(0, TAU, 26, endpoint=False)]
    dough = tray(blot, pz + 0.035, pz + 0.065, "#f6d08c", bevel=0.012, edge="#e3a65a")
    made("Batter", [dough, turned([(0.10, 0), (0.055, 0.02), (0.03, 0.045)], (*left, pz + 0.063), "#fbdfa6", around=12)], (*left, pz + 0.04), pan)
    made("Stream", [turned([(0.036, -0.35), (0.022, -0.28), (0.018, -0.12), (0.024, 0)], (hx, hy, 0.805), "#fbdfa6", around=10)], (hx, hy, 0.805), body)

    def cake(at, seed):
        o = turned([(0.23, 0), (0.262, 0.018), (0.262, 0.052), (0.235, 0.072)], at, "#d98d3e", around=20, sharp=80)
        return dye(o, lambda p, n, c: mix(mix("#f8d592", "#dd9446", min(1.0, abs(p.z - at[2] - 0.036) / 0.028) ** 2), "#c97a30", 0.25 * max(0.0, n.z) * (0.5 + 0.5 * math.sin(9 * p.x + 7 * p.y + seed))))
    for k in range(5):
        z = 0.362 + 0.071 * k
        x, y = right[0] + 0.014 * math.sin(k * 2.4), right[1] + 0.012 * math.cos(k * 1.9)
        now = [cake((x, y, z), k)]
        if k == 4:  # syrup runs down
            syrup = sheet("syrup", lambda u, v, x=x, y=y, z=z: (lambda r, h: (x + r * math.cos(TAU * u), y + r * math.sin(TAU * u), h))(*(
                (0.225 * v / 0.5, z + 0.079) if v <= 0.5 else (0.225 + 0.049 * min(1.0, (v - 0.5) / 0.25), z + 0.078 - max(0.0, v - 0.6) / 0.4 * (0.035 + 0.13 * max(0.0, math.sin(5 * TAU * u + 1.0) + 0.45 * math.sin(3 * TAU * u)) ** 1.4)))), 40, 6, look("#c9701f", "shine"), closed=True)
            now += [syrup, box((x, y, z + 0.10), (0.12, 0.11, 0.05), "#fbe88c", "shine", 0.012, (0, 0, 0.5))]
        made("Stack%d" % k, now, (x, y, z), body)
    tiny(made("Pancake", [cake((*left, pz + 0.05), 9)], (*left, pz + 0.085), body))  # this one flies
    stand((-1.34, -0.25, 0), beside(1, -0.05))
    stand((1.32, -0.42, 0), beside(-1, -0.15))


def popcorn():
    red, dark, yellow = "#dc4a45", "#b93836", "#fbdc80"
    parts = [box((0, 0, 0.26), (1.0, 1.0, 0.36), red, "shine", 0.04), box((0, 0, 0.45), (0.90, 0.90, 0.04), "#e6b862", bevel=0.01, segments=1)]
    for x in (-0.43, 0.43):
        for y in (-0.43, 0.43):
            parts += [turned([(0.05, 0), (0.06, 0.02), (0.06, 0.10)], (x, y, 0), COAL, around=8), box((x, y, 0.95), (0.075, 0.075, 1.04), "#b9c1cb", "shine", 0.014, segments=1)]
    parts += [box((-0.14, -0.505, 0.27), (0.44, 0.03, 0.16), "#f0be55", "shine", 0.012, segments=1), box((-0.14, -0.522, 0.27), (0.36, 0.012, 0.09), "#f9d987", bevel=0.004, segments=1)]
    # the hill of popcorn
    rnd = random.Random(5)
    hill = lambda x, y: 0.62 + 0.13 * math.exp(-((x + 0.08) ** 2 + (y - 0.05) ** 2) * 7) + 0.03 * math.sin(9 * x) * math.cos(8 * y)  # noqa: E731
    for k in range(4):  # its sides behind the glass
        a = k * PI / 2
        parts.append(place(dye(sheet("side", lambda u, v: ((u - 0.5) * 0.84, -0.415, 0.46 + v * 0.17), 1, 1, look("#f3d48a")), lambda p, n, c: mix("#e9bd6a", "#fbe6ae", (p.z - 0.46) / 0.17)), turn=(0, 0, a)))
    bumps = {}

    def lumpy(u, v):
        i, j = round(u * 12), round(v * 12)
        up = bumps.setdefault((i, j), (0.022 if (i + j) % 2 else -0.022) + rnd.uniform(-0.012, 0.012)) if 0 < i < 12 and 0 < j < 12 else 0.0
        x, y = (u - 0.5) * 0.84, (v - 0.5) * 0.84
        return x, y, hill(x, y) + up
    parts.append(dye(sheet("hill", lumpy, 12, 12, look("#f6dc98")), lambda p, n, c: mix("#e2ac52", "#fdf0c6", 0.5 + (p.z - hill(p.x, p.y)) * 16)))
    for k in range(4):
        a = k * PI / 2
        c, s = math.cos(a), math.sin(a)
        for i in range(3 if k == 2 else 7):
            u, z = -0.35 + 0.70 * ((i * 0.38 + 0.1 * k) % 1.0), 0.49 + 0.14 * rnd.random()
            parts += popped((u * c + 0.385 * s, u * s - 0.385 * c, z), rnd.uniform(0.10, 0.13), rnd, lumps=3)
    for q in range(18):
        x, y = -0.33 + 0.66 * ((q * 0.618) % 1.0), -0.35 + 0.70 * (q + 0.5) / 18
        parts += popped((x, y, hill(x, y) + 0.01), rnd.uniform(0.11, 0.145), rnd, lumps=3)
    # the roof of a tent
    parts += [tray(rounded(0.86, 0.86, 0.08, n=2), 1.80, 1.90, "#e4544e", "shine", 0.045, 2)]
    for k in range(4):
        n = 7
        for i in range(n):
            col = red if i % 2 == 0 else yellow
            a0, a1 = -0.5 + i / n, -0.5 + (i + 1) / n
            low, high, step = 1.16, 0.84, 1.16 / n
            m = (a0 + a1) / 2 * low
            hem = [(m + step / 2 * math.cos(t), 1.50 - 0.085 * math.sin(t)) for t in np.linspace(0, PI, 7)]
            stripe = [(a0 * high, -high / 2, 1.83), (a0 * low, -low / 2, 1.585), (a1 * low, -low / 2, 1.585), (a1 * high, -high / 2, 1.83)]
            skirt = [(x, -low / 2, z) for x, z in reversed(hem)]
            skirt = [(a0 * low, -low / 2, 1.585)] + skirt + [(a1 * low, -low / 2, 1.585)]
            for pts in (stripe, skirt):
                parts += [place(flat(pts, col), turn=(0, 0, k * PI / 2)), place(flat(pts[::-1], dark if col == red else "#d9b25a"), turn=(0, 0, k * PI / 2))]
    body = made("Body", parts)
    glass = []
    for k in range(4):
        glass.append(place(pane([(-0.39, -0.435, 0.45), (0.39, -0.435, 0.45), (0.39, -0.435, 1.47), (-0.39, -0.435, 1.47)], "#e4f5fc", 0.22), turn=(0, 0, k * PI / 2)))
        glass += [place(pane([(x, -0.438, 0.80), (x + w_, -0.438, 0.80), (x + w_ + 0.22, -0.438, 1.40), (x + 0.22, -0.438, 1.40)], "#ffffff", 0.45), turn=(0, 0, k * PI / 2)) for x, w_ in ((-0.02, 0.10), (0.13, 0.035))]
    made("Glass", glass, (0, 0, 0.95), body)
    kettle = [turned([(0.15, 0), (0.175, 0.02), (0.18, 0.19), (0.20, 0.20), (0.20, 0.22), (0.165, 0.22), (0.16, 0.16)], (0.0, 0.02, 1.08), "#b2bbc6", "shine", 18),
              rope([(0.17, 0.02, 1.16), (0.27, 0.02, 1.14), (0.31, 0.02, 1.24), (0.31, 0.02, 1.50)], 0.018, GREY, "shine", 6, 2, up=(0, 1, 0)), stick((-0.10, 0.20, 1.26), (-0.10, 0.20, 1.52), 0.014, GREY, "shine", 6)]
    for k in range(5):
        kettle += popped((0.09 * math.cos(k * 1.26), 0.02 + 0.09 * math.sin(k * 1.26), 1.26 + 0.015 * (k % 2)), 0.10, rnd, lumps=3)
    made("Kettle", kettle, (0.0, 0.02, 1.27), body)
    scoop = [place(o, (0.25, -0.20, 0.75), (0.62, 0.5, 0)) for o in (
        sheet("scoop", lambda u, v: (0.085 * math.sin((u - 0.5) * 3.4), 0.075 * (1 - math.cos((u - 0.5) * 3.4)), -0.10 + 0.21 * v), 8, 1, look("#b9c2cc", "shine"), both=True),
        slab([(-0.085, 0.10), (0.085, 0.10), (0.085, 0.12), (-0.085, 0.12)], 0.0, 0.085, "#b9c2cc", "shine"),
        stick((0, 0.03, 0.11), (0, 0.03, 0.29), 0.018, "#aab4c0", "shine", 8, 0.026))]
    made("Scoop", scoop, (0.25, -0.20, 0.70), body)
    made("Knob", [place(turned([(0.07, 0), (0.07, 0.025), (0.055, 0.055)], (0, 0, 0), GREY, "shine", 14), (0.28, -0.495, 0.27), (PI / 2, 0, 0)), box((0.28, -0.553, 0.27), (0.024, 0.02, 0.10), "#8d97a4", "shine", 0.006, segments=1)], (0.28, -0.5, 0.27), body)
    for k, p in enumerate(((-0.27, -0.27, 1.22), (-0.23, -0.30, 0.98), (0.24, -0.25, 1.02), (0.05, -0.30, 0.92), (-0.30, 0.10, 1.08), (0.30, 0.15, 1.20))):
        o = made("Corn%d" % k, popped((0, 0, 0), 0.115, rnd, 6, 4), (0, 0, 0), body)
        o.location = p
        if k > 1:
            tiny(o)
    marker("Pop", (0, 0.02, 1.32), to=body)
    stand((-1.06, -0.22, 0), beside(1, -0.1))
    stand((1.06, -0.22, 0), beside(-1, -0.1))


def icecreamer():
    blue, deep, cream = "#a4d3ee", "#86bfe2", "#fbf0de"
    w = 0.84
    parts = [box((0, 0.0, 0.18), (w + 0.04, 1.16, 0.20), blue, "shine", 0.05, segments=3),
             box((0, 0.34, 0.42), (w, 0.46, 0.50), blue, "shine", 0.03),
             place(slab([(0.10, 0.62), (0.57, 0.62), (0.57, 1.28), (-0.37, 1.28), (-0.37, 0.99), (-0.34, 0.96), (0.02, 0.96), (0.08, 0.93), (0.10, 0.87)], -w / 2, w / 2, cream, "shine", 0.025, segments=2), turn=(0, 0, PI / 2)),
             box((0, 0.105, 0.60), (w - 0.10, 0.03, 0.74), deep, "shine", 0.01, segments=1),
             dome(w + 0.02, 0.96, 1.27, 1.52, 0.09, 0.14, blue, at=(0, 0.10))]
    for x in (-0.33, 0.33):
        for y in (-0.44, 0.44):
            parts.append(turned([(0.05, 0), (0.06, 0.02), (0.06, 0.10)], (x, y, 0), COAL, around=8))
    for s in (-1, 1):
        for k in range(4):
            parts.append(box((s * w / 2, 0.36, 0.34 + 0.06 * k), (0.016, 0.26, 0.022), "#5f93b8", bevel=0.007, segments=1))
        # a drawn ice cream on the side
        x = s * (w / 2 + 0.004)
        parts.append(rope([(x, 0.26 + 0.075 * math.cos(t) * (1 - t / 14), 0.90 + 0.075 * math.sin(t) * (1 - t / 14)) for t in np.linspace(0, 7.6, 14)], 0.018, PINK, around=6, steps=1))
        parts.append(ball((x, 0.26, 1.05), (0.014, 0.085, 0.075), "#b9bfe6", around=10, rings=5))
        parts.append(stick((x - s * 0.01, 0.10, 1.04), (x + s * 0.05, 0.10, 1.04), 0.045, GREY, "shine", 12))
    parts += [box((-0.24, -0.375, 1.11), (0.06, 0.02, 0.17), "#a9c4d8", "shine", 0.008, segments=1),
              place(turned([(0.09, 0), (0.09, 0.04), (0.10, 0.05)], (0, 0, 0), "#8f98a6", "shine", 14), (0.04, -0.365, 1.10), (PI / 2, 0, 0)),
              turned([(0.05, 0.86), (0.075, 0.88), (0.085, 0.93), (0.085, 0.98)], (0.04, -0.24, 0), "#9aa5b3", "shine", 14),
              rope([(-0.24, -0.30, 0.98), (-0.24, -0.31, 0.86), (-0.22, -0.35, 0.79)], 0.018, GREY, "shine", 6, 2, up=(1, 0, 0))]
    for z, col in ((1.17, "#ee6b62"), (1.07, "#62c86a")):
        parts.append(ball((0.31, -0.372, z), (0.034, 0.016, 0.034), col, "glow", 10, 6))
    # the grill the cone stands on
    parts.append(tray(rounded(0.70, 0.44, 0.05, (0.0, -0.31), 2), 0.272, 0.292, "#c3ccd6", "shine", 0.008))
    parts += [box((-0.27 + 0.06 * k, -0.31, 0.294), (0.026, 0.33, 0.01), "#6d7885", bevel=0.0, segments=1) for k in range(10)]
    body = made("Body", parts)
    lever = [stick((-0.045, -0.44, 1.10), (0.125, -0.44, 1.10), 0.062, GREY, "shine", 14), stick((0.04, -0.44, 1.12), (0.04, -0.52, 1.30), 0.026, "#8f98a6", "shine", 8), wooden(stick((0.04, -0.51, 1.28), (0.04, -0.60, 1.53), 0.036, OAK, around=10, end=0.050), "z"), ball((0.04, -0.603, 1.535), 0.049, OAK, around=10, rings=6)]
    made("Lever", lever, (0.04, -0.44, 1.10), body)
    x, y, z = 0.04, -0.27, 0.298
    cone = [turned([(0.060, 0), (0.085, 0.18), (0.095, 0.19), (0.112, 0.205), (0.118, 0.265), (0.10, 0.27)], (x, y, z), "#e3a55a", around=18)]
    cone[0] = dye(cone[0], lambda p, n, c: mix(c, "#f3c987", 0.6 if p.z > z + 0.2 else 0.0))
    for k in range(7):  # waffle lines
        for s in (-1, 1):
            a = TAU * k / 7
            cone.append(rope([(x + r * math.cos(a + s * d), y + r * math.sin(a + s * d), z + h) for r, d, h in ((0.063, 0, 0.01), (0.075, 0.45, 0.09), (0.087, 0.9, 0.18))], 0.005, "#b97a35", around=3, steps=1))
    cone = made("Cone", cone, (x, y, z), body)

    def swirl(u, v):
        t = v * 3.6 * TAU
        k = 1 - v
        r = 0.082 * k ** 0.75
        thick = 0.058 * k ** 0.55 + 0.006
        a = TAU * u
        out = r + thick * math.cos(a)
        lean = 0.03 * max(0.0, v - 0.8) * 5
        return x + out * math.cos(t) + lean * 0.5, y + out * math.sin(t), z + 0.285 + 0.255 * v ** 0.85 + thick * 0.85 * math.sin(a)
    ice = sheet("ice", swirl, 7, 40, look("#fff3e2"), closed=True, caps=True)
    dye(ice, lambda p, n, c: mix("#ffeed6", "#f193b0", 1.0 * max(0.0, math.sin(2 * math.atan2(p.y - y, p.x - x) + 9 * (p.z - z))) ** 0.8))
    made("Swirl", [ice], (x, y, z + 0.25), cone)
    marker("Nozzle", (0.04, -0.24, 0.86), to=body)
    stand((1.0, -0.22, 0), beside(-1, 0.3))


def jars():
    w, d, h = 1.36, 0.46, 1.52
    parts = []
    for s in (-1, 1):
        line = [(-d / 2, 0), (-d / 2 + 0.12, 0), (-d / 2 + 0.14, 0.08), (d / 2 - 0.14, 0.08), (d / 2 - 0.12, 0), (d / 2, 0), (d / 2, h), (-d / 2, h)]
        side = dye(slab(line, -0.045, 0.045, OAK, bevel=0.022, segments=1), lambda p, n, c: mix(mix(c, OAK_LIGHT, 0.5 * max(0.0, n.z)), OAK_DARK, 0.25 * abs(n.x)))
        parts.append(place(side, (s * (w / 2 - 0.045), 0, 0), (0, 0, PI / 2)))
        x = s * (w / 2 + 0.0015)
        parts += grain([((s, 0, 0), [(x, a + 0.02 * math.sin(5 * z + 9 * a), z) for z in np.linspace(z0, z1, 6)]) for a, z0, z1 in ((-0.14, 0.15, 0.95), (-0.05, 0.55, 1.42), (0.06, 0.14, 0.75), (0.13, 0.7, 1.44), (-0.15, 1.05, 1.44))])
    for z in (0.17, 0.80, 1.43):
        parts.append(place(wooden(box((0, 0, 0), (w - 0.10, d - 0.04, 0.07), OAK_LIGHT, bevel=0.012, segments=1), "x", "#dcae78", OAK), (0, 0, z)))
    parts.append(wooden(sheet("back", lambda u, v: ((u - 0.5) * (w - 0.1), d / 2 - 0.04, 0.12 + 1.35 * v), 14, 1, look("#8f5c36")), "z", OAK, DEEP))
    parts.append(box((0, d / 2 - 0.02, 0.80), (w - 0.10, 0.02, 1.33), OAK, bevel=0.0))
    parts.append(wooden(box((0, -d / 2 + 0.05, 0.105), (w - 0.12, 0.035, 0.08), OAK, bevel=0.01, segments=1), "x"))
    glass, tops = [], []
    fishes = (("#53b4dc", "#2f86b8", "#f08a8e"), ("#f2d64c", "#d3a92e", "#9fc04e"), ("#f58b4a", "#dc6430", "#4fb596"), ("#4aa8d8", "#2c7fb0", "#7cc26a"), ("#f5b83f", "#e08f2a", "#e99a4c"), ("#ef7f86", "#cf5a6e", "#a88ad0"))
    for k, (skin, fin, water) in enumerate(fishes):
        x, y, z = (-0.40, 0.0, 0.40)[k % 3], -0.02, 0.835 if k < 3 else 0.205
        r = 0.165
        glass.append(see(turned([(r * 0.90, 0.0), (r, 0.03), (r, 0.29), (r * 0.78, 0.345), (r * 0.78, 0.37)], (x, y, z), water, "glass", 14), 0.38))
        stones = turned([(r * 0.86, 0.006), (r * 0.94, 0.03), (r * 0.90, 0.062), (r * 0.4, 0.075)], (x, y, z), water, around=12)
        parts.append(dye(stones, lambda p, n, c, m=water: mix(m, "#ffffff", 0.35 * (0.5 + 0.5 * math.sin(60 * p.x + 41 * p.y)))))
        for q in range(3):  # grass on the bottom
            gx = x + 0.075 * (q - 1) + 0.02
            parts.append(stick((gx, y + 0.06, z + 0.06), (gx + 0.02 * (q - 1), y + 0.07, z + 0.17 + 0.03 * (q % 2)), 0.016, "#5fa65a", around=4, end=0.003))
        tops.append(("Lid%d" % k, [wooden(turned([(r * 0.80, 0.36), (r * 0.84, 0.37), (r * 0.84, 0.415), (r * 0.76, 0.43)], (x, y, z), "#c08a52", around=16), "x")], (x, y, z + 0.36)))
        tops.append(("Fish%d" % k, goldfish(0.195, skin, fin), (0, 0, 0)))
    body = made("Body", parts)
    made("Glass", glass, (0, 0, 0), body)
    for name, o, pivot in tops:
        o = made(name, o, pivot, body)
        if name.startswith("Fish"):
            k = int(name[-1])
            o.location = ((-0.40, 0.0, 0.40)[k % 3] - 0.02, -0.05, 1.035 if k < 3 else 0.405)
    stand((-1.0, -0.52, 0), beside(1, -0.45))
    stand((1.0, -0.52, 0), beside(-1, -0.45))


def bread(at):
    """A slice of toast with a fish baked on it."""
    line = [(-0.24, 0.0), (0.24, 0.0), (0.245, 0.30), (0.285, 0.36), (0.29, 0.43), (0.25, 0.49), (0.17, 0.505), (0.08, 0.49), (0.0, 0.475), (-0.08, 0.49), (-0.17, 0.505), (-0.25, 0.49), (-0.29, 0.43), (-0.285, 0.36), (-0.245, 0.30)]
    parts = [slab(line, -0.048, 0.048, "#c98443", bevel=0.015, edge="#b9732f", segments=1)]
    small = [(x * 0.88, 0.028 + z * 0.90) for x, z in line]
    for s in (-1, 1):
        o = slab(small, *sorted((s * 0.030, s * 0.054)), "#f6d596")
        parts.append(dye(o, lambda p, n, c: mix(c, "#eab765", 0.25 + 0.25 * math.sin(17 * p.x + 11 * p.z))))
        for f in goldfish(0.23, "#dd9140", "#cf7d2f"):
            f.data.transform(Matrix.Diagonal((1, 0.30, 1, 1)))
            parts.append(place(f, (-0.01, s * 0.054, 0.29), (0, -0.12, 0)))
    return [place(o, at) for o in parts]


def toaster():
    red, grey = "#e25a50", "#bcc5cf"
    z0, z1 = 0.17, 0.82
    m, tall = (z0 + z1) / 2, z1 - z0
    parts = [slab(rounded(1.12, tall, (0.02, 0.02, 0.20, 0.20), (0, m), 6), -0.24, 0.24, grey, "shine", 0.012),
             tray(rounded(1.22, 0.74, 0.10, n=3), 0.09, 0.19, grey, "shine", 0.02, 2)]
    for s in (-1, 1):
        parts.append(slab(rounded(1.17, tall + 0.02, (0.02, 0.02, 0.24, 0.24), (0, m), 7), *sorted((s * 0.22, s * 0.335)), red, "shine", 0.05, segments=2))
        for x in (-0.47, 0.47):
            parts.append(turned([(0.055, 0), (0.065, 0.02), (0.065, 0.10)], (x, s * 0.26, 0), COAL, around=10))
    for y in (-0.11, 0.11):
        parts.append(tray(rounded(0.70, 0.135, 0.03, (0.0, y), 2), z1 - 0.02, z1 + 0.006, "#4a3c3c"))
    parts += [box((-0.562, 0, 0.50), (0.02, 0.035, 0.40), "#3a3b43", bevel=0.008, segments=1), box((0.62, 0, 0.60), (0.12, 0.22, 0.05), "#79838f", "shine", 0.02)]
    parts += [ball((-0.56, 0.15, 0.27), (0.02, 0.035, 0.035), "#dfe5ec", "shine", 10, 6), ball((0.34, -0.335, 0.60), (0.032, 0.02, 0.032), "#8fb3cb", "shine", 10, 6)]
    parts += [box((0.17, -0.336, z), (0.085, 0.014, 0.018), "#f7c9b8", bevel=0.005, segments=1) for z in (0.30, 0.37)]
    body = made("Body", parts)
    made("Light", [ball((-0.56, -0.15, 0.27), (0.024, 0.038, 0.038), "#ff7a4a", "glow", 10, 6)], (-0.56, -0.15, 0.27), body)
    made("Heat", [box((0, y, z1 + 0.004), (0.66, 0.02, 0.012), "#ff9a4a", "glow", 0.0) for y in (-0.165, -0.055, 0.055, 0.165)], (0, 0, z1), body)
    made("Lever", [box((-0.625, 0, 0.62), (0.12, 0.20, 0.06), "#8b95a1", "shine", 0.022), box((-0.57, 0, 0.62), (0.05, 0.045, 0.10), "#79838f", bevel=0.01, segments=1)], (-0.57, 0, 0.62), body)
    made("Dial", [place(turned([(0.105, 0), (0.105, 0.02), (0.085, 0.03), (0.08, 0.075), (0.062, 0.085)], (0, 0, 0), "#aeb8c3", "shine", 18), (0.36, -0.330, 0.36), (PI / 2, 0, 0)), box((0.36, -0.418, 0.39), (0.018, 0.012, 0.07), "#6d7885", bevel=0.003, segments=1)], (0.36, -0.33, 0.36), body)
    for name, x, y, z in (("ToastA", 0.03, -0.11, 0.66), ("ToastB", -0.03, 0.11, 0.72)):
        made(name, bread((x, y, z)), (x, y, z), body)
    stand((1.14, -0.12, 0), beside(-1, 0))
    stand((-1.18, -0.12, 0), beside(1, 0))


def berries(r, z, count, first=0.0, big=0.064):
    """A wreath: a raspberry and two blueberries by turns."""
    parts = []
    for k in range(count):
        a = first + TAU * k / count
        c, s = math.cos(a), math.sin(a)
        if k % 3 == 0:
            o = blob("berry", (big, big, big * 1.25), (r * c, r * s, z + big * 0.9), look(BERRY), taper=0.35, axis=2, around=7, rings=5)
            parts.append(dye(o, lambda p, n, col: mix(col, "#ff8c9a", 0.45 * (0.5 + 0.5 * math.sin(95 * p.z) * math.cos(9 * math.atan2(n.y, n.x))))))
        else:
            parts.append(ball((r * c, r * s, z + big * 0.62), big * 0.72, BLUEBERRY, around=7, rings=4))
    return parts


def cake():
    parts = [turned([(0.30, 0), (0.33, 0.02), (0.31, 0.06), (0.17, 0.12), (0.105, 0.20), (0.10, 0.27), (0.17, 0.33), (0.30, 0.355)], (0, 0, 0), "#e9dccb", "shine", 24)]
    n = 16
    edge = [(0.60 * (1 + 0.035 * abs(math.sin(n / 2 * a))) * math.cos(a), 0.60 * (1 + 0.035 * abs(math.sin(n / 2 * a))) * math.sin(a)) for a in np.linspace(0, TAU, n * 3, endpoint=False)]
    parts.append(tray(edge, 0.385, 0.415, "#f0e2cf", "shine", 0.012))
    hem = sheet("hem", lambda u, v: (lambda r: (r * math.cos(TAU * u), r * math.sin(TAU * u), 0.40 - v * (0.035 + 0.045 * abs(math.sin(n / 2 * TAU * u)))))(0.60 * (1 + 0.035 * abs(math.sin(n / 2 * TAU * u))) + 0.004), n * 3, 1, look("#e9dccb", "shine"), closed=True)
    parts.append(hem)
    body = made("Body", parts)
    sweet = ("#f29db2", "#f7b9c6", "#7f94d6", "#f29db2", "#fdf6f2", "#f7b9c6", "#7f94d6")

    def tier(r, z, tall, waves, first):
        def drip(u, v):
            a = TAU * u
            low = 0.090 + (0.050 + 0.014 * math.sin(3 * a + first)) * math.sin(waves * a + first)
            rad, down = ((r * v / 0.4, 0.0) if v <= 0.4 else (r + 0.024 * math.sin(PI / 2 * min(1.0, (v - 0.4) / 0.2)), max(0.0, v - 0.45) / 0.55 * low))
            return rad * math.cos(a), rad * math.sin(a), z + tall + 0.022 - down - (0.014 if v > 0.4 else 0)
        o = [turned([(r, 0), (r, tall)], (0, 0, z), "#fbe09a", around=28), turned([(r + 0.008, tall * 0.27), (r + 0.011, tall * 0.30), (r + 0.011, tall * 0.45), (r + 0.008, tall * 0.48)], (0, 0, z), PINK, around=28)]
        o.append(sheet("cream", drip, waves * 7, 6, look("#fdebd3"), closed=True))
        return o
    low = tier(0.43, 0.415, 0.30, 9, 0.4)
    for k in range(24):
        a = TAU * k / 24
        low.append(ball((0.475 * math.cos(a), 0.475 * math.sin(a), 0.452), 0.050, sweet[k % 7], around=6, rings=4))
    low = made("TierLow", low + berries(0.365, 0.735, 15, -PI / 2), (0, 0, 0.415), body)
    leaves = lambda r, z, angles: [place(blob("leaf", (0.035, 0.065, 0.012), (0, 0.05, 0), look(LEAF), taper=-0.8, around=6, rings=4), (r * math.cos(a), r * math.sin(a), z), (0.7, 0, a - PI / 2)) for a in angles]  # noqa: E731
    top = made("TierTop", tier(0.285, 0.735, 0.25, 7, 1.0) + berries(0.235, 1.005, 12, -PI / 2, 0.056) + leaves(0.24, 1.03, (0.15, 0.55, PI - 0.15, PI - 0.55, 1.4)) + leaves(0.39, 0.80, (0.1, PI - 0.1, 2.2)), (0, 0, 0.735), low)
    made("Fish", fish((0, 0, 1.135), 0.34, "#f3a04a", "#e07f33"), (0, 0, 1.01), top)
    # a birthday
    sticks, fire = [], []
    for k in range(5):
        a = -PI / 2 + TAU * k / 5 + PI / 5
        x, y = 0.15 * math.cos(a), 0.15 * math.sin(a)
        c = ("#7fc4e8", "#f7b9c6", "#a5d88a", "#f7d06a", "#c7a5e0")[k]
        sticks.append(dye(stick((x, y, 1.0), (x, y, 1.20), 0.016, c, around=8), lambda p, n, col: mix(col, "#ffffff", 0.0)))
        fire.append(blob("flame", (0.020, 0.020, 0.042), (x, y, 1.235), look("#ffc23e", "glow"), taper=0.8, axis=2, around=6, rings=5))
    candles = made("Candles", sticks, (0, 0, 1.0), top)
    made("Flames", fire, (0, 0, 1.20), candles)
    tiny(candles)
    # a piece for a guest
    wedge = [(0, 0)] + [(0.24 * math.sin(a), -0.24 * math.cos(a)) for a in np.linspace(-0.4, 0.4, 6)]
    piece = [tray(wedge, 0.0, 0.17, "#fbe09a"), tray([(x * 1.03, y * 1.03) for x, y in wedge], 0.055, 0.085, PINK), tray([(x * 1.05, y * 1.05) for x, y in wedge], 0.165, 0.20, "#fff6ea", bevel=0.01), ball((0, -0.16, 0.235), 0.045, BERRY, around=9, rings=6)]
    o = made("Slice", piece, (0, -0.12, 0), body)
    o.location = (0, -0.70, 0.75)
    tiny(o)
    stand((-1.02, -0.35, 0), beside(1, -0.25))
    stand((1.02, -0.35, 0), beside(-1, -0.25))


# --- the bathroom ---

RAIL = (0.67, 0.50)  # the rail runs so far from the middle, with so round a corner


def rail(s):
    """The point (x, y) and the direction of the shower rail after s metres from the left wall."""
    a, r = RAIL
    first, bend = 2 * a - r, r * PI / 2
    if s < first:
        return (-a + s, -a), 0.0
    if s < first + bend:
        t = (s - first) / r
        return (a - r + r * math.sin(t), -a + r - r * math.cos(t)), t
    return (a, -a + r + s - first - bend), PI / 2


def shower():
    n, wall, h = 0.75, 0.06, 2.34
    white, grout = "#d9f0f8", "#a9d6e8"
    line = [(-n, -n)] + [(n - 0.56 + 0.56 * math.sin(t), -n + 0.56 - 0.56 * math.cos(t)) for t in np.linspace(0, PI / 2, 9)] + [(n, n), (-n, n)]
    parts = [tray(line, 0.0, 0.10, "#a6d6ea", "shine", 0.02, 1)]
    rim = [(x * 0.965, y * 0.965) for x, y in line]
    parts.append(rope([(x, y, 0.12) for x, y in rim], 0.045, "#b9e1f0", "shine", 8, 1, True))
    parts += [turned([(0.085, 0), (0.085, 0.008)], (0.12, -0.12, 0.099), "#8fa3b1", "shine", 14), turned([(0.05, 0), (0.05, 0.004)], (0.12, -0.12, 0.106), "#5f7482", around=10)]
    for k in range(2):  # tiles on both walls
        o = [box((0, n - wall / 2, 0.08 + (h - 0.08) / 2), (2 * n, wall, h - 0.08), grout, "shine", 0.02, segments=1)]
        rows, cols = 9, 6
        for j in range(rows):
            for i in range(cols):
                tw, th = (2 * n - 0.04) / cols, (h - 0.14) / rows
                x, z, g = -n + 0.02 + i * tw, 0.12 + j * th, 0.011
                y = n - wall - 0.004
                tone = 0.5 + 0.5 * math.sin(i * 2.3 + j * 3.7 + k)
                t = flat([(x + g, y, z + g), (x + tw - g, y, z + g), (x + tw - g, y, z + th - g), (x + g, y, z + th - g)], white, "shine")
                o.append(dye(t, lambda p, m, c, q=tone: mix(c, "#bfe3f1", 0.45 * q)))
        parts += [place(q, turn=(0, 0, k * PI / 2)) for q in o]
    # the rail
    a, r = RAIL
    top = 2.12
    whole = 2 * (2 * a - r) + r * PI / 2
    stops = [0.0, (2 * a - r) * 0.5] + [2 * a - r + r * PI / 2 * t for t in np.linspace(0, 1, 7)] + [whole - (2 * a - r) * 0.5, whole + 0.01]
    parts.append(rope([(*rail(s)[0], top) for s in stops], 0.026, GREY, "shine", 8, 1))
    parts += [stick((-n + wall, -a, top), (-n + wall + 0.03, -a, top), 0.055, GREY, "shine", 12), stick((a, n - wall, top), (a, n - wall - 0.03, top), 0.055, GREY, "shine", 12)]
    # pipes on the back wall
    y = n - wall
    parts += [rope([(0.0, y - 0.08, 1.02), (0.0, y - 0.08, 1.8), (0.0, y - 0.08, 2.18), (0.0, y - 0.16, 2.30), (0.0, y - 0.32, 2.32), (0.0, y - 0.46, 2.26)], 0.024, GREY, "shine", 8, 3, up=(1, 0, 0)),
              stick((0.0, y, 1.95), (0.0, y - 0.08, 1.95), 0.034, GREY, "shine", 8), box((0, y - 0.08, 1.95), (0.08, 0.08, 0.09), "#97a2b0", "shine", 0.015, segments=1),
              stick((-0.10, y - 0.08, 1.02), (0.10, y - 0.08, 1.02), 0.042, GREY, "shine", 12), stick((-0.10, y, 1.02), (-0.10, y - 0.09, 1.02), 0.036, GREY, "shine", 10), stick((0.10, y, 1.02), (0.10, y - 0.09, 1.02), 0.036, GREY, "shine", 10),
              rope([(0.0, y - 0.09, 1.0), (-0.01, y - 0.12, 0.80), (0.07, y - 0.12, 0.72), (0.15, y - 0.12, 0.80), (0.14, y - 0.11, 1.05), (0.05, y - 0.11, 1.62), (0.0, y - 0.09, 1.86)], 0.013, "#97a2b0", "shine", 6, 3, up=(0, 1, 0))]
    body = made("Body", parts)
    made("Head", [place(turned([(0.030, 0.11), (0.05, 0.07), (0.14, 0.02), (0.15, 0.0), (0.13, -0.012)][::-1], (0, 0, 0), "#b6bfca", "shine", 18), (0, y - 0.50, 2.17), (-0.35, 0, 0)),
                  place(turned([(0.115, -0.018), (0.12, -0.010)], (0, 0, 0), "#66717f", around=16), (0, y - 0.50, 2.17), (-0.35, 0, 0))], (0, y - 0.46, 2.26), body)
    cross = [stick((0.10 + 0.075 * math.cos(q), y - 0.15, 1.02 + 0.075 * math.sin(q)), (0.10 - 0.075 * math.cos(q), y - 0.15, 1.02 - 0.075 * math.sin(q)), 0.016, "#97a2b0", "shine", 6) for q in (0.4, 0.4 + PI / 2)]
    made("Tap", cross + [stick((0.10, y - 0.08, 1.02), (0.10, y - 0.175, 1.02), 0.024, GREY, "shine", 8)], (0.10, y - 0.15, 1.02), body)
    # the curtain: folds that slide along the rail (the script moves them; every fold is 1 wide)
    rnd = random.Random(3)
    colors = ("#f2938d", "#f6c768", "#8fcfd0", "#f4a79c", "#f6c768", "#8fcfd0")
    tall = 1.88
    count, start, step = 8, whole - 1.20, 0.135
    for k in range(count):
        wave = lambda u, v: 0.030 * math.sin(TAU * u) * (0.75 + 0.45 * v)  # noqa: E731
        cloth = sheet("cloth", lambda u, v: (u - 0.5, wave(u, v), -0.05 - tall * v), 8, 2, look("#fdf3dc"), both=True)
        cloth = dye(cloth, lambda p, m, c: mix(c, "#cfa98c", 0.5 * max(0.0, p.y / 0.035) if p.y > 0 else 0.0))
        fold = [cloth]
        for q in range(5):
            du, dv = 0.28 if (q + k) % 2 else 0.74, (q + 0.35 + 0.35 * (k % 3) / 2 + rnd.uniform(-0.05, 0.05)) / 5
            col = colors[(q * 2 + k) % 6]
            for side in (-1, 1):
                us = sorted({round(du + 0.30 * q_, 4) for q_ in (-1, -0.93, -0.7, 0, 0.7, 0.93, 1)} | {i / 8 for i in range(9) if abs(i / 8 - du) < 0.29})
                v = []  # bends where the cloth bends
                for uu in (min(max(u_, 0.0), 1.0) for u_ in us):
                    half = 0.032 * math.sqrt(max(0.0, 1 - ((uu - du) / 0.30) ** 2))
                    g = min(int(uu * 8), 7)
                    for vv in (dv + half, dv - half):
                        y_ = wave(g / 8, vv) * (g + 1 - uu * 8) + wave((g + 1) / 8, vv) * (uu * 8 - g)
                        v.append((uu - 0.5, y_ + side * 0.004, -0.05 - tall * vv))
                f = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(us) - 1)]
                dot = mesh_of("dot", v, [t[::-1] for t in f] if side > 0 else f, look(col))
                fold.append(dot)
        hook = _rope([(0, 0.040 * math.cos(t), -0.012 + 0.040 * math.sin(t)) for t in np.linspace(0, TAU, 9, endpoint=False)], 0.009, "#8f9aa7", "shine", 4, 1, True, up=(1, 0, 0))
        hook.data.transform(Matrix.Diagonal((1 / step, 1, 1, 1)))  # the fold makes it narrow again
        (px, py), way = rail(start + step * (k + 0.5))
        o = made("Fold%d" % k, fold + [hook], (0, 0, 0), body)
        o.location, o.rotation_euler, o.scale = (px, py, top), (0, 0, way), (step, 1, 1)
    foam = [suds(ball(p, s, WHITE, around=8, rings=5)) for p, s in (((-0.55, -0.58, 0.17), 0.10), ((-0.42, -0.62, 0.16), 0.085), ((-0.58, -0.45, 0.16), 0.085), ((-0.47, -0.50, 0.21), 0.085), ((-0.32, -0.63, 0.14), 0.055), ((-0.60, -0.34, 0.14), 0.05), ((-0.38, -0.50, 0.15), 0.06), ((-0.25, -0.60, 0.13), 0.035))]
    made("Foam", foam, (-0.5, -0.55, 0.10), body)
    marker("Rain", (0, y - 0.51, 2.14), to=body)
    marker("Drain", (0.12, -0.12, 0.11), to=body)
    stand((0.0, 0.02, 0.105))


def toilet():
    x = -0.08  # the paper hangs on the right
    parts = [loft([(0.21, 0.36, 0.06, 0.0), (0.215, 0.365, 0.06, 0.03), (0.20, 0.34, 0.06, 0.07), (0.165, 0.29, 0.07, 0.20), (0.19, 0.31, 0.03, 0.30), (0.30, 0.41, -0.10, 0.42), (0.365, 0.475, -0.15, 0.52), (0.375, 0.485, -0.15, 0.56), (0.36, 0.47, -0.15, 0.585),
                   (0.265, 0.345, -0.17, 0.585), (0.245, 0.32, -0.17, 0.54), (0.18, 0.23, -0.17, 0.44), (0.09, 0.11, -0.16, 0.37)], ENAMEL, "shine", 26, 2.2),
             box((0, 0.40, 0.52), (0.60, 0.52, 0.14), ENAMEL, "shine", 0.05), box((0, 0.30, 0.20), (0.30, 0.44, 0.38), ENAMEL, "shine", 0.06),
             box((0, 0.53, 0.90), (0.82, 0.29, 0.66), ENAMEL, "shine", 0.07, segments=3), box((0, 0.535, 1.25), (0.90, 0.35, 0.09), ENAMEL, "shine", 0.035, segments=3)]
    parts.append(ball((0.172, 0.05, 0.10), (0.012, 0.03, 0.022), "#b7c9d8", around=8, rings=5))
    # the holder of the paper
    parts += [box((0.43, 0.46, 0.86), (0.05, 0.10, 0.16), "#8f9aa7", "shine", 0.02), rope([(0.44, 0.46, 0.88), (0.47, 0.34, 0.88), (0.48, 0.24, 0.86), (0.66, 0.24, 0.86)], 0.016, GREY, "shine", 7, 2)]
    for o in parts:
        dye(o, lambda p, n, c: mix(mix(c, SHADE, 0.75 * max(0.0, 0.15 - n.z) + 0.3 * max(0.0, 1 - p.z / 0.3)), "#ffffff", 0.0))
        place(o, (x, 0, 0))
    body = made("Body", parts)
    made("Water", [place(turned([(0.19, 0), (0.19, 0.004)], (0, 0, 0), "#8ed0ee", "shine", 18, deep=1.25), (x, -0.17, 0.455))], (x, -0.17, 0.457), body)
    seat = rope([(x + 0.300 * math.cos(a), -0.155 + 0.395 * math.sin(a), 0.622) for a in np.linspace(0, TAU, 26, endpoint=False)], 0.034, "#86b9e2", "shine", 10, 1, True, wide=2.35)
    hy, hz = 0.275, 0.665
    made("Seat", [seat, box((x, 0.25, 0.625), (0.34, 0.07, 0.05), "#86b9e2", "shine", 0.015, segments=1)], (x, hy, 0.63), body)
    # the lid is a penguin
    navy, white = "#4a5670", "#fdfcfa"

    def shape(u, v, w, d, tall, low=0.0, wide=0.0):
        a, t = TAU * u, PI * v
        r = math.sin(t) ** 0.72 * (1 + wide * math.cos(t))
        return x + w * r * math.cos(a), hy + d * r * math.sin(a), hz + low + tall * (1 - math.cos(t)) / 2
    lid = [sheet("lid", lambda u, v: shape(u, v, 0.315, 0.085, 0.80, 0.0, 0.10), 22, 14, look(navy), closed=True)]

    def spot(px, pz, w, tall, color, out=0.004, egg=0.0, around=20):
        """A painted spot on the front of the lid."""
        def point(u, v):
            a = TAU * u
            zz = pz + tall * v * math.sin(a)
            xx = px + w * v * math.cos(a) * (1 - egg * math.sin(a))
            c = 1 - 2 * zz / 0.80
            rr = math.sqrt(1 - c * c) ** 0.72 * (1 + 0.10 * c)
            return x + xx, hy - 0.085 * rr * math.sqrt(max(0.0, 1 - (xx / (0.315 * rr)) ** 2)) - out, hz + zz
        o = sheet("spot", point, around, 4, look(color), closed=True)
        if sum(p.normal.y for p in o.data.polygons) > 0:
            o.data.flip_normals()
        return o
    lid.append(spot(0, 0.285, 0.215, 0.235, white, 0.006, 0.12, 24))
    for s in (-1, 1):
        lid += [spot(s * 0.098, 0.555, 0.118, 0.135, white, 0.007), spot(s * 0.165, 0.480, 0.036, 0.026, "#f7b6ae", 0.010, 0, 10),
                ball((x + s * 0.100, hy - 0.082, hz + 0.570), (0.030, 0.014, 0.036), COAL, "shine", 10, 6), ball((x + s * 0.092, hy - 0.095, hz + 0.584), 0.009, WHITE, around=6, rings=4),
                ball((x + s * 0.318, hy - 0.010, hz + 0.32), (0.050, 0.055, 0.17), navy, around=10, rings=7, rot=(0, -s * 0.32, 0)),
                stick((x + s * 0.13, hy - 0.02, hz - 0.03), (x + s * 0.13, hy - 0.03, hz + 0.06), 0.028, "#c9d6e2", "shine", 8)]
    lid.append(ball((x, hy - 0.095, hz + 0.505), (0.052, 0.045, 0.028), "#f29b38", around=10, rings=6))
    lid = made("Lid", lid, (x, hy, hz), body)
    made("Handle", [stick((x - 0.40, 0.52, 1.08), (x - 0.455, 0.52, 1.08), 0.036, GREY, "shine", 10), rope([(x - 0.445, 0.52, 1.08), (x - 0.455, 0.45, 1.08), (x - 0.45, 0.37, 1.065)], [0.02, 0.022, 0.028], GREY, "shine", 8, 2)], (x - 0.41, 0.52, 1.08), body)
    roll = place(turned([(0.028, -0.085), (0.105, -0.085), (0.105, 0.085), (0.028, 0.085)], (0, 0, 0), "#fdf6e6", around=18), (x + 0.565, 0.24, 0.86), (0, PI / 2, 0))
    dye(roll, lambda p, n, c: mix(c, "#d9c3a0", 0.8 if abs(n.x) > 0.8 and math.hypot(p.y - 0.24, p.z - 0.86) < 0.05 else 0.0))
    made("Roll", [roll], (x + 0.565, 0.24, 0.86), body)
    teeth = [(-0.082 + 0.164 * k / 8, -0.20 - 0.012 * (k % 2)) for k in range(9)]
    line = [(0.082, 0.0), (-0.082, 0.0)] + teeth
    made("Paper", [slab([(x + 0.565 + a, 0.86 + b) for a, b in line], 0.130, 0.136, "#fdf6e6")], (x + 0.565, 0.133, 0.86), body)
    sit((x, -0.24, 0.655))
    marker("Flush", (x, -0.17, 0.48), to=body)


def basin():
    h = 0.96
    rows = [(0.17, 0.12, 0.08, 0.60), (0.30, 0.20, 0.03, 0.66), (0.46, 0.32, -0.03, 0.78), (0.535, 0.385, -0.05, 0.89), (0.55, 0.40, -0.05, h - 0.02), (0.535, 0.385, -0.05, h),
            (0.445, 0.265, -0.095, h), (0.42, 0.245, -0.095, h - 0.03), (0.33, 0.19, -0.09, 0.84), (0.10, 0.06, -0.06, 0.80)]
    parts = [loft(rows, ENAMEL, "shine", 30, 2.7, back=0.27),
             loft([(0.215, 0.20, 0.10, 0.0), (0.22, 0.205, 0.10, 0.03), (0.21, 0.195, 0.10, 0.07), (0.155, 0.14, 0.10, 0.12), (0.135, 0.12, 0.10, 0.35), (0.15, 0.135, 0.10, 0.62), (0.18, 0.15, 0.09, 0.70)], ENAMEL, "shine", 20)]
    for o in parts:
        dye(o, lambda p, n, c: mix(c, SHADE, 0.7 * max(0.0, 0.2 - n.z) + (0.35 if math.hypot(p.x / 0.44, (p.y + 0.095) / 0.26) < 0.98 and p.z > 0.8 and p.z < h - 0.005 else 0.0)))
    parts += [turned([(0.05, 0), (0.05, 0.012), (0.03, 0.014)], (0, -0.07, 0.803), "#8f9aa7", "shine", 12), ball((-0.05, 0.135, h - 0.065), (0.035, 0.01, 0.014), "#93a5b5", around=8, rings=4)]
    # the tap
    ty = 0.20
    parts += [turned([(0.05, 0), (0.05, 0.015), (0.036, 0.03)], (0, ty, h), BRASS, "shine", 12), rope([(0, ty, h), (0, ty, h + 0.10), (0, ty - 0.05, h + 0.155), (0, ty - 0.13, h + 0.14), (0, ty - 0.165, h + 0.075)], [0.036, 0.036, 0.034, 0.032, 0.036], BRASS, "shine", 10, 3, up=(1, 0, 0))]
    # a stand carries the mirror and the ring for the towel
    parts += [stick((0, 0.31, 0.0), (0, 0.31, 1.40), 0.030, BRASS, "shine", 10), turned([(0.15, 0), (0.15, 0.02), (0.05, 0.045)], (0, 0.31, 0), BRASS, "shine", 16),
              stick((0.02, 0.31, 1.18), (-0.66, 0.31, 1.18), 0.020, BRASS, "shine", 8), ball((-0.67, 0.31, 1.18), 0.045, BRASS, "shine", 12, 8), stick((-0.67, 0.31, 1.18), (-0.67, 0.22, 1.16), 0.022, BRASS, "shine", 8)]
    body = made("Body", parts)
    for name, s in (("HandleL", -1), ("HandleR", 1)):
        made(name, [turned([(0.045, 0), (0.045, 0.015), (0.026, 0.035), (0.034, 0.075), (0.018, 0.09)], (s * 0.17, ty, h), BRASS, "shine", 10), stick((s * 0.17, ty, h + 0.08), (s * 0.28, ty - 0.03, h + 0.105), 0.013, BRASS, "shine", 6, 0.021)], (s * 0.17, ty, h), body)
    mz, r, my = 1.80, 0.40, 0.29
    glass = place(turned([(r, 0), (r, 0.03)], (0, 0, 0), OAK_DARK, around=30), (0, my + 0.04, mz), (PI / 2, 0, 0))
    frame = [glass, wooden(ring((0, my, mz), r + 0.01, 0.058, "#c08050", count=30, around=8, flat="y"), "x")]
    frame = made("Frame", frame, (0, 0.31, 1.40), body)
    face = flat([(r * math.cos(a), my, mz + r * math.sin(a)) for a in np.linspace(0, TAU, 30, endpoint=False)], "#cdeaf8", "glow")
    made("Mirror", [dye(face, lambda p, n, c: mix("#b9def1", "#e6f6fd", 0.5 + (p.z - mz) * 0.9 + p.x * 0.5))], (0, my, mz), frame)
    shine = []
    for a, b in ((-0.10, -0.01), (0.03, 0.06)):
        d = np.array((0.5, 0.866))
        q = np.array((0.866, -0.5))
        pts = []
        for e, way in ((a, -1), (b, -1), (b, 1), (a, 1)):
            long = way * math.sqrt((r - 0.05) ** 2 - e * e)
            v = q * e + d * long
            pts.append((v[0], my - 0.004, mz + v[1]))
        shine.append(flat(pts, "#f8fdff", "glow"))
    made("Shine", shine, (0, my - 0.004, mz), frame)
    hoop = made("Ring", [ring((-0.67, 0.21, 1.03), 0.115, 0.014, GREY, "shine", 18, 6, "y")], (-0.67, 0.21, 1.15), body)
    towel = []
    for y, low in ((0.185, 0.42), (0.235, 0.35)):
        def hang(u, v, y=y, low=low):
            wide = 0.075 + 0.045 * min(1.0, v * 3)
            return -0.67 + wide * (2 * u - 1), y + 0.012 * math.sin(3 * TAU * u) * min(1.0, 0.3 + v), 0.935 - low * v
        o = sheet("towel", hang, 10, 10, look("#fbeed8"), both=True)
        towel.append(dye(o, lambda p, n, c, m=0.935 - low: mix(c, "#ee9c8c", 0.85 if 0.045 < p.z - m < 0.075 or 0.105 < p.z - m < 0.135 else 0.0)))
    towel.append(rope([(-0.745, 0.21, 0.93), (-0.67, 0.21, 0.925), (-0.595, 0.21, 0.93)], 0.032, "#fbeed8", around=8, steps=3))
    made("Towel", towel, (-0.67, 0.21, 0.93), hoop)
    bottle, head = pump((0.40, 0.17, h), "#f2a3a0", "#fff3e4", 0.95)
    bottle = made("Soap", bottle, (0.40, 0.17, h), body)
    made("SoapHead", head, (0.40, 0.17, h + 0.24), bottle)
    tiny(made("Water", [see(turned([(0.036, -0.22), (0.024, -0.14), (0.020, 0)], (0, ty - 0.165, h + 0.06), "#a9e0f8", "glass", 10), 1.6)], (0, ty - 0.165, h + 0.06), body))
    tiny(made("Foam", lather((0, -0.10, 0.88), 9, 8, (0.24, 0.11), 0.075, 0.04), (0, -0.10, 0.84), body))
    stand((0.98, -0.30, 0), beside(-1, 0.1))


def washer():
    c, light, dark = "#8ad8c5", "#a2e4d4", "#5fae9f"
    w, d, z0, z1 = 1.02, 0.94, 0.08, 1.20
    cz = 0.58
    parts = [hollow((0, 0.02, (z0 + z1) / 2), (w, d - 0.06, z1 - z0), (-0.26, 0.26, cz - 0.26 - (z0 + z1) / 2, cz + 0.26 - (z0 + z1) / 2), 0.46, c, "#50617a", "shine", 0.03, 2),
             box((0, 0.0, z1 - 0.02), (w + 0.02, d, 0.05), light, "shine", 0.02),
             box((0, -0.425, 1.06), (w - 0.02, 0.05, 0.20), light, "shine", 0.018), box((0, -0.425, 0.16), (w - 0.06, 0.03, 0.012), dark, bevel=0.0), box((0.36, -0.425, 0.125), (0.15, 0.025, 0.07), light, "shine", 0.008, segments=1),
             box((0.30, -0.452, 1.075), (0.25, 0.02, 0.11), "#4b5a68", "shine", 0.01, segments=1)]
    for s in (-1, 1):
        for y in (-0.22, 0.0, 0.22):
            parts.append(place(slab(rounded(0.09, 0.72, 0.045, n=3), -0.004, 0.008, "#6fc3b1"), (s * (w / 2 + 0.002), y, 0.60), (0, 0, s * PI / 2)))
        for y in (-0.34, 0.36):
            parts.append(turned([(0.06, 0), (0.07, 0.02), (0.07, 0.10)], (s * 0.40, y, 0), "#4b7f7a", around=10))
    ring_ = sheet("seal", lambda u, v: ((0.250 + 0.155 * v) * math.cos(TAU * u), -0.424 - 0.018 * math.sin(PI * v), cz + (0.250 + 0.155 * v) * math.sin(TAU * u)), 28, 3, look(dark, "shine"), closed=True)
    if sum(p.normal.y for p in ring_.data.polygons) > 0:
        ring_.data.flip_normals()
    parts += [ring_] + [ball((0.05, -0.452, 1.115 - 0.035 * k), (0.009, 0.006, 0.009), dark, around=6, rings=4) for k in range(4)]
    body = made("Body", parts)
    made("Lamp", [box((0.30, -0.4635, 1.075), (0.18, 0.004, 0.055), "#bfe9f2", "glow", 0.0)], (0.30, -0.463, 1.075), body)
    made("Drawer", [box((-0.32, -0.450, 1.07), (0.30, 0.03, 0.10), c, "shine", 0.012, segments=1), box((-0.32, -0.467, 1.05), (0.20, 0.014, 0.03), dark, bevel=0.004, segments=1)], (-0.32, -0.44, 1.07), body)
    made("Knob", [place(turned([(0.075, 0), (0.075, 0.02), (0.058, 0.03), (0.052, 0.07), (0.04, 0.075)], (0, 0, 0), "#d9e0e8", "shine", 16), (-0.04, -0.448, 1.075), (PI / 2, 0, 0)), box((-0.04, -0.525, 1.10), (0.014, 0.008, 0.04), "#7d8b9a", bevel=0.0)], (-0.04, -0.45, 1.075), body)
    # the drum turns with the socks
    inside = sheet("drum", lambda u, v: ((lambda r, y: (r * math.cos(TAU * u), y, cz + r * math.sin(TAU * u)))(*((0.262, -0.40 + 0.36 * v / 0.7) if v <= 0.7 else (0.262 * (1 - v) / 0.3, -0.04)))), 24, 5, look("#6d7f97"), closed=True)
    inward = sum((p.center.x * p.normal.x + (p.center.z - cz) * p.normal.z) for p in inside.data.polygons if abs(p.normal.y) < 0.5)
    if inward > 0:
        inside.data.flip_normals()
    dye(inside, lambda p, n, c: mix(c, "#8fa4bd", 0.5 * (0.5 + 0.5 * math.sin(8 * math.atan2(p.z - cz, p.x)))))
    drum = [inside]
    for k in range(3):
        a = TAU * k / 3 + 0.5
        drum.append(box((0.235 * math.cos(a), -0.21, cz + 0.235 * math.sin(a)), (0.05, 0.30, 0.05), "#8494aa", bevel=0.015, segments=1, turn=(0, -a, 0)))
    drum = made("Drum", drum, (0, -0.21, cz), body)

    def sock(color, cuff):
        o = [rope([(0.0, 0, 0.12), (0.0, 0, 0.03), (0.012, 0, -0.045), (0.06, 0, -0.085), (0.125, 0, -0.085)], [0.043, 0.041, 0.045, 0.046, 0.034], color, around=8, steps=2, up=(0, 1, 0)), ball((0.125, 0, -0.085), (0.036, 0.034, 0.034), color, around=8, rings=5), stick((0, 0, 0.095), (0, 0, 0.14), 0.048, cuff, around=10)]
        return o
    for k, (color, cuff, p, turn) in enumerate((("#f4d04e", "#fbe89a", (-0.10, -0.30, cz - 0.115), 0.1), ("#ee7f86", "#fbdcdc", (0.10, -0.30, cz - 0.03), 0.35), ("#c8434d", "#f4a7a7", (-0.03, -0.28, cz + 0.12), 1.9))):
        o = made("Sock%d" % k, sock(color, cuff), (0, 0, 0), drum)
        o.location, o.rotation_euler = Vector(p) - Vector((0, 0, 0)), (0, turn, 0)
    ringed = [ring((0, -0.468, cz), 0.325, 0.048, "#c3ccd5", "shine", 30, 8, "y")]
    dome = sheet("dome", lambda u, v: ((lambda r: (r * math.cos(TAU * u), -0.475 - 0.055 * (1 - (r / 0.29) ** 2), cz + r * math.sin(TAU * u)))(0.29 * (1 - v))), 22, 3, look("#bfe4f2", "glass"), closed=True)
    if sum(p.normal.y for p in dome.data.polygons) > 0:
        dome.data.flip_normals()
    ringed.append(see(dome, 0.42))
    ringed.append(pane([(-0.17, -0.533, cz + 0.02), (-0.13, -0.533, cz - 0.02), (0.02, -0.533, cz + 0.20), (-0.04, -0.533, cz + 0.20)], "#ffffff", 0.7))
    ringed.append(rope([(0.345 * math.cos(a), -0.522, cz + 0.345 * math.sin(a)) for a in np.linspace(-0.32, 0.38, 6)], 0.034, "#dbe2e9", "shine", 8, 1, wide=1.0, up=(0, 1, 0)))
    made("Door", ringed, (-0.37, -0.44, cz), body)
    # the basket on top
    bx, by, bz = -0.12, 0.05, z1 + 0.008
    tan, rim = "#dfa56f", "#e8b683"
    bw, bd, bh = 0.62, 0.46, 0.27
    weave = []
    for k in range(4):
        a = k * PI / 2
        long, far = (bw, bd) if k % 2 == 0 else (bd, bw)
        o = [flat([(-long / 2 * 0.86, -far / 2 * 0.86, 0), (long / 2 * 0.86, -far / 2 * 0.86, 0), (long / 2, -far / 2, bh), (-long / 2, -far / 2, bh)], tan), flat([(-long / 2, -far / 2 + 0.03, bh), (long / 2, -far / 2 + 0.03, bh), (long / 2 * 0.86, -far / 2 * 0.86 + 0.03, 0.1), (-long / 2 * 0.86, -far / 2 * 0.86 + 0.03, 0.1)], "#b57a48")]
        n = 5 if k % 2 == 0 else 4
        for i in range(n):
            for j in range(2):
                u, z = (i - (n - 1) / 2) / n * long * 0.86, 0.065 + 0.085 * j
                y = lambda q: -far / 2 * (0.86 + 0.14 * q / bh) - 0.003  # noqa: E731
                o.append(flat([(u - 0.026, y(z), z), (u + 0.026, y(z), z), (u + 0.027, y(z + 0.055), z + 0.055), (u - 0.027, y(z + 0.055), z + 0.055)], ("#5d9db8", "#6fb8a4", "#c96a5c", "#5d9db8", "#e0b24c", "#5a88b4")[(i + 2 * j + k) % 6]))
        weave += [place(q, (bx, by, bz), (0, 0, a)) for q in o]
    weave.append(rope([(bx + a, by + b, bz + bh) for a, b in rounded(bw, bd, 0.05, n=2)], 0.024, rim, around=7, steps=1, closed=True))
    for s in (-1, 1):
        weave.append(rope([(bx + s * bw / 2, by - 0.10, bz + bh), (bx + s * (bw / 2 + 0.01), by - 0.085, bz + bh + 0.09), (bx + s * (bw / 2 + 0.01), by + 0.085, bz + bh + 0.09), (bx + s * bw / 2, by + 0.10, bz + bh)], 0.021, rim, around=7, steps=3))
    basket = made("Basket", weave, (bx, by, bz), body)
    for k, (color, p, size) in enumerate((("#ef7a70", (-0.05, -0.09, 0.25), (0.15, 0.11, 0.09)), ("#5f9fd6", (0.15, 0.0, 0.26), (0.14, 0.15, 0.10)), ("#f6d267", (-0.18, 0.05, 0.27), (0.12, 0.13, 0.10)), ("#8cc97f", (0.02, 0.11, 0.28), (0.14, 0.10, 0.10)))):
        o = ball((bx + p[0], by + p[1], bz + p[2]), size, color, around=12, rings=7)
        for v in o.data.vertices:  # crumpled
            q = v.co - Vector((bx + p[0], by + p[1], bz + p[2]))
            v.co += q * (0.16 * math.sin(38 * q.x + k) * math.cos(33 * q.y))
        made("Cloth%d" % k, [o], (bx + p[0], by + p[1], bz + p[2] - 0.05), basket)
    marker("Bubbles", (0, -0.48, cz), to=body)
    stand((1.06, -0.34, 0), beside(-1, -0.1))


def towels():
    w, d, h = 1.30, 0.62, 1.30
    color, light = "#a5683c", "#c58a55"
    parts = []
    for s in (-1, 1):
        x = s * (w / 2 - 0.05)
        foot = [(-d / 2, 0.0), (-d / 2 + 0.14, 0.0), (-d / 2 + 0.17, 0.045), (d / 2 - 0.17, 0.045), (d / 2 - 0.14, 0.0), (d / 2, 0.0), (d / 2, 0.055), (d / 2 - 0.05, 0.10), (0.14, 0.13), (-0.14, 0.13), (-d / 2 + 0.05, 0.10), (-d / 2, 0.055)]
        cap = [(-d / 2 - 0.02, h - 0.16), (-d / 2 + 0.05, h - 0.19), (-d / 2 + 0.12, h - 0.15), (-0.12, h - 0.075), (0.12, h - 0.075), (d / 2 - 0.12, h - 0.15), (d / 2 - 0.05, h - 0.19), (d / 2 + 0.02, h - 0.16), (d / 2 + 0.035, h - 0.10), (d / 2, h - 0.045), (d / 2 - 0.07, h - 0.03), (0.15, h + 0.02), (-0.15, h + 0.02), (-d / 2 + 0.07, h - 0.03), (-d / 2, h - 0.045), (-d / 2 - 0.035, h - 0.10)]
        for line, t in ((foot, 0.065), (cap, 0.055)):
            parts.append(place(wooden(slab(line, -t, t, color, bevel=0.018, segments=1), "x", light), (x, 0, 0), (0, 0, PI / 2)))
        for y in (-0.17, 0.17):
            parts.append(board((x, y, 0.66), (0.085, 0.085, 1.10), color, 0.018))
        for y in (-0.25, 0.25):
            parts.append(ball((s * w / 2 + s * 0.005, y, h - 0.10), (0.022, 0.032, 0.032), light, around=10, rings=6))
    for y in (-0.25, 0.25):
        parts.append(wooden(stick((-w / 2 + 0.05, y, h - 0.10), (w / 2 - 0.05, y, h - 0.10), 0.034, light, around=10), "x"))
    parts.append(board((0, 0, 0.25), (w - 0.14, 0.05, 0.10), color, 0.018))
    body = made("Body", parts)
    warm = ("#ee7d73", "#f7cf6c", "#74bfae", "#f7cf6c", "#ee7d73", "#74bfae", "#f7cf6c", "#ee7d73")
    cool = ("#5fbfa6", "#f2dc88", "#5b8fcf", "#6fc6b4", "#5b8fcf", "#6fc6b4", "#5b8fcf", "#5fbfa6")
    for name, x, y, colors, front, back, wide in (("TowelA", -0.20, 0.25, warm, 0.80, 0.62, 0.68), ("TowelB", 0.21, -0.25, cool, 0.70, 0.70, 0.66)):
        cloth = []
        n = len(colors)
        ends = lambda long: [q / long * 0.42 for q in (0.0, 0.054, 0.056, 0.099, 0.101, 0.129, 0.131, 0.199, 0.201, 0.40)]  # noqa: E731
        rows = ends(front) + [0.42, 0.46, 0.50, 0.54, 0.58] + [1 - q for q in reversed(ends(back))]
        for k in range(n):
            def hang(u, v, k=k):
                uu = (k + u) / n
                v = rows[round(v * (len(rows) - 1))]
                a = wide * (uu - 0.5)
                r = 0.050
                if v < 0.42:
                    t = v / 0.42
                    off, z = -r, -front * (1 - t)
                elif v > 0.58:
                    t = (v - 0.58) / 0.42
                    off, z = r, -back * t
                else:
                    t = (v - 0.42) / 0.16 * PI
                    off, z = -r * math.cos(t), r * math.sin(t)
                deep = min(1.0, max(0.0, -z) * 1.6)
                off += 0.020 * math.sin(uu * TAU * 2.0 + (0.6 if z < 0 and v > 0.5 else 0)) * deep - math.copysign(0.02, 0.5 - v) * deep
                return x + a * (1 + 0.04 * deep), y + off, h - 0.10 + z
            o = sheet("cloth", hang, 1, len(rows) - 1, look(colors[k]), both=True)

            def shade(p, m, c, k=k):
                low = h - 0.10 - (front if p.y < y else back)
                up = p.z - low
                band = "#fbe6a8" if 0.055 < up < 0.10 else ("#f4a24f" if name == "TowelA" else "#4f9fb8") if 0.13 < up < 0.20 else None
                return mix(mix(c, band, 0.8) if band else c, "#5a4a6a", 0.12 * max(0.0, math.sin(((p.x - x) / wide + 0.5) * TAU * 2.0)))
            cloth.append(dye(o, shade))
        made(name, cloth, (x, y, h - 0.10), body)
    # the second towel over a head of radius 1: a dome, and two flaps beside the cheeks
    hood = []
    for k, col in enumerate(cool):
        def drape(u, v, k=k):
            y = -0.42 + 1.12 * (k + u) / len(cool)
            r = 1.09 * math.sqrt(1 - 0.72 * y * y)
            t = (v - 0.5) * 3.6
            wave = 0.05 * math.sin(y * 13 + (2 if t > 0 else 0))
            if abs(t) <= PI / 2:
                return r * math.sin(t), y, r * math.cos(t) * 0.98
            down = (abs(t) - PI / 2) / (1.8 - PI / 2)
            return math.copysign(r + (0.10 + wave) * down, t), y, -1.05 * down
        hood.append(sheet("hood", drape, 1, 22, look(col), both=True))
    tiny(made("Hood", hood, (0, 0, 0), body))
    stand((1.08, -0.20, 0), beside(-0.6, 1))


def bigduck():
    yellow, deep, orange = "#fbd545", "#eeb02c", "#f0872f"

    def paint(o, low=0.0, high=1.0):
        return dye(o, lambda p, n, c: mix(mix(c, deep, 0.55 * max(0.0, 0.1 - n.z) + 0.25 * max(0.0, 1 - (p.z - low) / 0.35) * (1 - max(0.0, n.z))), "#fff0a0", 0.45 * max(0.0, n.z) ** 3))

    def hull(u, v):
        """A round boat with a tail that points up."""
        a, t = TAU * u, PI * v
        r = math.sin(t) ** 0.80
        x, y, z = 0.60 * r * math.cos(a), 0.78 * r * math.sin(a), -math.cos(t)
        z = 0.36 * z if z < 0 else 0.40 * z
        if z < 0:
            z = max(z, -0.345)
        back = max(0.0, y / 0.78)
        x *= 1 - 0.60 * back ** 2.0 * 0.6
        up = back ** 4.6 * (0.5 + 0.5 * math.cos(min(1.0, t / PI) * PI + PI)) * 1.0
        z += 0.16 * up
        z += 0.05 * max(0.0, -y / 0.78) * r
        return x, y, z + 0.36
    body = made("Body", [paint(sheet("hull", hull, 28, 18, look(yellow, "shine"), closed=True))])
    tail = [paint(rope([(0, 0.30, 0.42), (0, 0.52, 0.52), (0, 0.72, 0.68), (0, 0.84, 0.88), (0, 0.86, 0.98)], [0.30, 0.30, 0.215, 0.105, 0.03], yellow, "shine", 8, 3, up=(1, 0, 0)))]
    made("Tail", tail, (0, 0.45, 0.50), body)
    hx, hy, hz, hr = 0, -0.34, 1.02, 0.40
    head = [paint(ball((hx, hy, hz), (hr, hr * 0.97, hr * 0.95), yellow, "shine", 24, 15), 0.3)]
    for k, (a, tall) in enumerate(((-0.5, 0.13), (0.05, 0.19), (0.6, 0.12))):
        head.append(paint(rope([(0.0 + 0.03 * a, hy, hz + 0.34), (0.05 * a, hy - 0.01, hz + 0.40), (0.16 * a, hy + 0.02, hz + 0.36 + tall)], [0.075, 0.060, 0.012], yellow, "shine", 8, 3)))
    for s in (-1, 1):
        p = Vector((s * 0.185, -0.325, 0.085)).normalized()
        q = Vector((hx, hy, hz)) + Vector((p.x * hr, p.y * hr * 0.97, p.z * hr * 0.95)) * 0.975
        turn = math.atan2(p.x, -p.y)
        head += [ball(tuple(q), (0.060, 0.024, 0.080), "#2b2a33", "shine", 12, 8, (0, 0, turn)), ball((q.x - 0.014, q.y - 0.024, q.z + 0.026), 0.017, WHITE, "glow", 8, 5), ball((q.x + 0.014, q.y - 0.022, q.z - 0.028), 0.008, WHITE, "glow", 6, 4)]
    # a wide smiling beak
    def bill(u, v, up):
        a = PI * (u - 0.5) * 1.0
        r = v ** 0.8
        x = 0.225 * r * math.sin(a) * 1.05
        y = -0.250 * r * math.cos(a)
        arch = (1 - v ** 2.2)
        z = (0.085 * arch + 0.012 + 0.045 * (abs(math.sin(a)) ** 2) * r) if up else (-0.060 * arch + 0.045 * (abs(math.sin(a)) ** 2) * r)
        return x, y, z
    by, bz = hy - 0.345, hz - 0.065
    top = [paint(sheet("bill", lambda u, v: tuple(c + q for c, q in zip(bill(u, v, True), (0, by, bz))), 16, 7, look(orange, "shine"), both=True), 0.5)]
    top.append(rope([tuple(c + q for c, q in zip(bill(u, 1.0, True), (0, by, bz - 0.004))) for u in np.linspace(0, 1, 13)], 0.016, "#f7a04c", "shine", 6, 1))
    head += top + [ball((0, hy - 0.375, bz - 0.022), (0.165, 0.075, 0.058), "#8f3327", around=12, rings=6)]
    head += [ball((s * 0.045, by - 0.110, bz + 0.098), (0.010, 0.016, 0.006), "#c4641f", around=6, rings=4) for s in (-1, 1)]
    head = made("Head", head, (0, hy + 0.06, 0.76), body)
    jaw = [paint(sheet("jaw", lambda u, v: tuple(c * k + q for c, k, q in zip(bill(u, v, False), (0.84, 0.82, 1.0), (0, by, bz - 0.085))), 14, 5, look("#e87a2a", "shine"), both=True), 0.5), ball((0, by - 0.07, bz - 0.080), (0.095, 0.105, 0.022), "#f28a86", around=10, rings=5)]
    made("Jaw", jaw, (0, hy - 0.33, bz - 0.03), head)
    for name, s in (("WingL", -1), ("WingR", 1)):
        def wing(u, v, s=s):
            a, t = TAU * u, PI * v
            r = math.sin(t) ** 0.75
            y, z, out = 0.33 * -math.cos(t), 0.195 * r * math.cos(a), 0.065 * r * math.sin(a)
            if y > 0.02:  # three feathers at the end
                z += 0.10 * (y - 0.02) / 0.27
                y += 0.030 * math.cos(3 * PI * z / 0.16) * (y - 0.02) / 0.27
            return s * (0.575 + out - 0.10 * max(0.0, y) / 0.29 - 0.03 * max(0.0, -y) / 0.29), 0.03 + y, 0.48 + z
        o = [paint(sheet("wing", wing, 14, 12, look("#fcdc5a", "shine"), closed=True), 0.2)]
        for k in range(2):
            z = 0.445 + 0.075 * k
            o.append(rope([(s * 0.628, 0.12, z + 0.02), (s * 0.606, 0.23, z + 0.055), (s * 0.562, 0.32, z + 0.10)], [0.007, 0.010, 0.006], "#e2a526", around=5, steps=2))
        made(name, o, (s * 0.52, -0.12, 0.46), body)
    sit((0, 0.30, 0.755), 0.0, body)
    stand((1.10, -0.62, 0), beside(-1, -0.1))


build((stove, sink, table, pancakes, popcorn, icecreamer, jars, toaster, cake, shower, toilet, basin, washer, towels, bigduck))
