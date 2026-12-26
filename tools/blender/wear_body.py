"""Clothes from eggs for necks and backs (assets/models/wear/<id>.glb), see docs/references/things_wear.jpg. Run through
tools/blender/build.sh "wear_body.py [names]". How they get onto a penguin: scripts/world/wear_body.gd, which knows these parts by name:
Fold... = modelled round a pole of the radius POLE, z = 0 is the fold under the head; the cross-section stays as it is here
Lean... = the same, but leans along the chest; Skin... = lies on the skin below the fold
Strap... = lies on the skin, z = 0 (the lower end of the thing on the back) .. HIGH (the fold under the head)
SwayEnd... = a dangling end, bent like Lean. Everything else hangs together stiffly: (0, 0, 0) touches the back, +Y is away from it."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place_base import _bake, glow  # noqa: E402
from shapes import OUT, _object, blob, export, join, material, parent, reset, rgb, linear, sheet, tube  # noqa: E402

POLE, HIGH = 0.35, 0.42
TAU = 2 * math.pi
RED, YELLOW = "#dc433f", "#f8c548"


def on_pole(a, out, z):
    return np.array(((POLE + out) * math.sin(a), -(POLE + out) * math.cos(a), z))


def power(x, k):
    return math.copysign(abs(x) ** k, x)


def striped(o, others, stripe):
    """Faces get one of the materials: stripe(middle of the face) -> 0, 1..."""
    for m in others:
        o.data.materials.append(m)
    for f in o.data.polygons:
        f.material_index = stripe(f)
    return o


def one(name, objects):
    """All objects become one part with this name, painted with one material where that is possible."""
    join(objects[0], objects[1:])
    objects[0].name = name
    _bake(objects[0])
    return objects[0]


def pivoted(o, at):
    """The point at becomes the place where the part turns."""
    o.data.transform(__import__("mathutils").Matrix.Translation([-x for x in at]))
    o.location = at
    return o


# --- necks ---

def scarf(colors=(RED, YELLOW), around=32, stripe=2, knot_bands=(1, 1, 0, 0, 1, 1), fringe=("#b5322f", RED), long=1.0):
    """Colours go round in stripes of `stripe` pieces; the ends begin with the first colour (the back one with the second)."""
    dyes = [material("dye%d" % i, c, 0.9) for i, c in enumerate(colors)]
    seams = [material("seam%d" % i, c, 0.9) for i, c in enumerate(fringe)]
    count = len(dyes)

    def ring(u, v):  # v goes round the neck
        a, c = TAU * v, TAU * u
        soft = 1 + 0.05 * math.sin(3 * a + 1) + 0.04 * math.sin(5 * a)
        return on_pole(a, 0.030 + power(math.cos(c), 0.75) * 0.052 * soft, power(math.sin(c), 0.8) * 0.082 * soft + 0.004 * math.sin(4 * a))
    o = sheet("ring", ring, 10, around, dyes[0], closed=True)
    striped(o, dyes[1:], lambda f: (f.index // 10) // stripe % count)
    at = 0.34  # the angle of the knot

    def knot(u, v):  # a loop of cloth laid over the ring
        c, s = math.cos(TAU * u), math.sin(TAU * u)
        t = math.pi * (0.10 + 0.85 * v)
        return on_pole(at + power(c, 0.6) * (0.225 + 0.03 * v), 0.030 + math.sin(t) * 0.066 + s * 0.022, 0.100 * math.cos(t) + s * 0.01)
    k = striped(sheet("knot", knot, 10, 6, dyes[0], closed=True, caps=True), dyes[1:], lambda f: knot_bands[min(f.index // 10, 5)])
    one("Fold", [o, k])
    # two ends: the front one longer, with fringes
    pivot = on_pole(at, 0.050, -0.045)
    for name, turn, reach, out, first in (("A", at + 0.03, 0.325 * long, 0.058, 0), ("B", at - 0.18, 0.260 * long, 0.022, 1)):
        rows = 8 if count == 2 else 2 * count - 2

        def end(u, v):
            c, s = math.cos(TAU * u), math.sin(TAU * u)
            a = turn + power(c, 0.6) * (0.225 + 0.035 * v) + (0.05 if first == 0 else -0.10) * v
            return on_pole(a, out + 0.018 * math.sin(math.pi * v) + power(s, 0.8) * 0.016, -0.030 - reach * v)
        cloth = sheet("end", end, 10, rows, dyes[0], closed=True, caps=True)
        parts = [striped(cloth, dyes[1:], lambda f: 0 if len(f.vertices) > 4 else (f.index // 10 // 2 + first) % count)]
        for i in range(5):
            x = (i - 2) / 2
            a = turn + x * 0.205 + (0.05 if first == 0 else -0.10)
            top = on_pole(a, out, -0.030 - reach + 0.006)
            parts.append(tube("fringe", [top, top + (0.004 * x, 0, -0.026), top + (0.010 * x, 0.002 * (i % 2), -0.052)], [0.0125, 0.014, 0.009], seams[(i + 1) % len(seams)], around=5, steps=1))
        pivoted(one("SwayEnd" + name, parts), pivot)


def bowtie():
    red, dark = material("red", RED, 0.75), material("fold", "#b4302f", 0.8)
    parts = []
    for side in (-1, 1):
        def loop(u, v):  # from the knot to the wide end
            c, s = math.cos(TAU * u), math.sin(TAU * u)
            grow = v ** 0.85
            high = 0.034 + 0.056 * grow + 0.010 * math.sin(math.pi * v)
            thick = (0.024 + 0.022 * math.sin(math.pi * min(1, v * 0.95 + 0.05))) * max(0.0, 1 - max(0, (v - 0.86) / 0.14) ** 2 * 0.65)
            end = 1 - 0.035 * (1 - abs(s)) * v  # the end curves in a little
            wave = 1 + 0.10 * math.cos(3 * TAU * u) * (1 - v)
            return on_pole(side * (0.045 + 0.435 * v * end), 0.052 + power(c, 0.85) * thick * wave, power(s, 0.75) * high)
        parts.append(sheet("loop", loop, 14, 8, red, closed=True, caps=True))
        for z, long in ((0.020, 0.55), (-0.018, 0.48)):  # folds that run out of the knot
            parts.append(tube("fold", [on_pole(side * (0.09 + 0.44 * long * t), 0.052 + 0.0245 + 0.021 * math.sin(math.pi * min(1, 0.1 + long * t)), z * (1 + 1.1 * t)) for t in (0, 0.5, 1)],
                              [0.008, 0.007, 0.002], dark, around=5, steps=2))

    def knot(u, v):
        c, s = math.cos(TAU * u), math.sin(TAU * u)
        t = math.pi * v
        return on_pole(power(c, 0.5) * 0.095 * math.sin(t) ** 0.35, 0.055 + power(s, 0.5) * 0.040 * math.sin(t) ** 0.4, -0.050 * math.cos(t))
    parts.append(sheet("knot", knot, 14, 7, red, closed=True, caps=False))
    one("Lean", parts)


def flower(a, z, size, color, throat, kind, lift=0.0):
    """A blossom on the pole: five round petals, a dark throat and a pistil (hibiscus) or a star (plumeria)."""
    middle, side, up = on_pole(a, 0.030 + lift, z), np.array((math.cos(a), math.sin(a), 0)), np.array((0, 0, 1.0))
    away = on_pole(a, 1, 0) - on_pole(a, 0, 0)
    turn0 = a * 2.3 + z * 9
    petal, inner, tip = material(color, color, 0.75), material(throat, throat, 0.75), material("pistil", "#ffd23f", 0.6)
    parts = []
    for i in range(5):
        turn = turn0 + TAU * i / 5
        along, across = side * math.sin(turn) + up * math.cos(turn), side * math.cos(turn) - up * math.sin(turn)
        level = 0.004 * (i % 2)

        def at(r, w, h):
            return tuple(middle + (along * r + across * w) * size + away * (h * size + level))
        rim = [(0.16, -0.10, 0.10), (0.50, -0.36, 0.20), (0.83, -0.34, 0.26), (1.0, -0.08, 0.24), (0.98, 0.14, 0.24), (0.80, 0.37, 0.24), (0.46, 0.34, 0.18), (0.16, 0.10, 0.10)]
        verts = [at(*p) for p in rim] + [at(0.40, 0, 0.26), at(0.72, 0, 0.36)] + [at(p[0] * 0.8, p[1] * 0.75, -0.18) for p in rim]
        faces = [(0, 8, 1), (1, 8, 9, 2), (2, 9, 3), (3, 9, 4), (4, 9, 5), (5, 9, 8, 6), (6, 8, 7), (0, 7, 8)] + [(k, k + 1, 11 + k, 10 + k) for k in range(7)]
        faces = [f if np.dot(np.cross(np.subtract(verts[f[1]], verts[f[0]]), np.subtract(verts[f[2]], verts[f[0]])),
                             np.mean([verts[k] for k in f], axis=0) - np.array(at(0.5, 0, -0.3))) > 0 else f[::-1] for f in faces]
        o = _object("petal", verts, faces, petal)
        parts.append(striped(o, [inner], lambda f: 1 if f.index in (0, 6, 7) else 0))
    if kind == "hibiscus":
        way = side * 0.25 + up * 0.35
        parts.append(tube("pistil", [middle + away * size * 0.1, middle + (away * 0.55 + way * 0.7) * size, middle + (away * 0.72 + way * 1.5) * size], [0.10 * size, 0.09 * size, 0.13 * size], tip, around=5, steps=1))
    else:
        parts.append(blob("eye", (0.13 * size,) * 3, middle + away * size * 0.22, tip, around=6, rings=3))
    return parts


def leaf(a, z, turn, size):
    middle, side, up = on_pole(a, 0.018, z), np.array((math.cos(a), math.sin(a), 0)), np.array((0, 0, 1.0))
    away = on_pole(a, 1, 0) - on_pole(a, 0, 0)
    along, across = side * math.sin(turn) + up * math.cos(turn), side * math.cos(turn) - up * math.sin(turn)
    verts = [tuple(middle + (along * r + across * w) * size + away * h * size) for r, w, h in
             ((0, 0, 0), (0.45, 0.30, 0.02), (1.0, 0, 0.12), (0.45, -0.30, 0.02), (0.45, 0, 0.16), (0.45, 0, -0.15))]
    faces = [(0, 4, 1), (1, 4, 2), (2, 4, 3), (3, 4, 0), (0, 1, 5), (1, 2, 5), (2, 3, 5), (3, 0, 5)]
    if np.dot(np.cross(np.subtract(verts[4], verts[0]), np.subtract(verts[1], verts[0])), away) < 0:
        faces = [f[::-1] for f in faces]
    return _object("leaf", verts, faces, material("leaf", "#5aa845", 0.8))


def lei_line(a):
    """How deep the garland hangs: on the shoulders just under the fold, in front down on the chest."""
    return -0.018 - 0.165 * max(0.0, math.cos(a)) ** 1.6


def lei():
    pink, orange, white, yellow = ("#f2739d", "#c93a6d", "hibiscus"), ("#f99a3c", "#d9601f", "hibiscus"), ("#fff6e6", "#f7c93e", "plumeria"), ("#ffd84e", "#f29a2c", "plumeria")
    order = [pink, white, orange, pink, yellow, orange, white]
    parts = [tube("string", [on_pole(a, 0.012, lei_line(a)) for a in np.linspace(0, TAU, 24, endpoint=False)], 0.010, material("string", "#b98a50", 0.9), around=4, steps=1, closed=True)]
    count = 14
    # the same distance from flower to flower along the hanging line
    fine = np.linspace(0, TAU, 721)
    line = np.array([on_pole(a, 0.02, lei_line(a)) for a in fine])
    way = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))))
    for i in range(count):
        a = float(np.interp(way[-1] * i / count, way, fine))
        k = min(i, count - i)
        look = order[k % 7] if k < 7 else yellow
        parts += flower(a, lei_line(a), 0.112 if k == 0 else 0.095, *look, lift=0.004 * (i % 2))
        between = float(np.interp(way[-1] * (i + 0.5) / count, way, fine))
        side = 1 if between < math.pi else -1
        parts.append(leaf(between, lei_line(between) - 0.02, side * (2.35 if i % 2 else 2.75), 0.115))
    one("Skin", parts)


# --- backs ---

def pad(name, wide, high, deep, mat, at=(0, 0, 0), arch=0.62, inward=0.0, around=24, slim=0.0):
    """A soft bag: a flat back at y = at[1], a round top (arch = how much of the height), swollen outwards."""
    def point(u, v):
        c, s = math.cos(TAU * u), math.sin(TAU * u)
        k = 0.42 + 0.58 * arch if s > 0 else 0.42
        x, z = power(c, k if s < 0 else 0.55 + 0.35 * arch) * wide / 2, power(s, 0.42 if s < 0 else 0.55 + 0.35 * arch) * high / 2
        # v: along the side, then over the edge to the middle of the outside
        path = ((0.0, 1.0 - slim), (0.30, 1.03), (0.66, 1.0), (0.90, 0.88), (0.985, 0.70), (1.0, 0.35), (1.01, 0.0))
        i = min(int(v * 6 + 1e-6), 5)
        t = v * 6 - i
        y, r = (path[i][q] * (1 - t) + path[i + 1][q] * t for q in (0, 1))
        return (at[0] + x * r, at[1] - inward + y * (deep + inward), at[2] + z * r)
    return sheet(name, point, around, 6, mat, closed=True)


def straps(color, low_color, wide=0.030, lift=0.007):
    """Two straps from the back over the shoulders, down the chest and back under the wings."""
    soft, web = material("strap", color, 0.85), material("webbing", low_color, 0.85)
    parts = []
    for side in (-1, 1):
        upper = [(2.95, 0.280), (2.55, 0.340), (2.10, 0.375), (1.60, 0.385), (1.20, 0.370), (0.95, 0.330), (0.84, 0.27), (0.82, 0.195)]
        lower = [(0.82, 0.205), (0.90, 0.13), (1.12, 0.075), (1.50, 0.045), (2.00, 0.035), (2.45, 0.035), (2.72, 0.045)]
        for line, mat, w, out, around in ((upper, soft, wide, 0.014, 5), (lower, web, wide * 0.55, lift, 4)):
            pts = [on_pole(side * a, out, z) for a, z in line]
            fine = []
            for i in range(len(pts) - 1):
                fine += [pts[i], (pts[i] + pts[i + 1]) / 2] if mat is soft else [pts[i]]
            fine.append(pts[-1])
            fine = [on_pole(math.atan2(p[0], -p[1]), out, p[2]) for p in fine]
            parts.append(ribbon(fine, w, 0.016 if mat is soft else 0.008, mat, around))
        parts.append(blob("buckle", (0.026, 0.026, 0.020), on_pole(side * 0.82, 0.010, 0.198), material("buckle", "#8b929c", 0.5), rot=(0, 0, side * 0.82), around=8, rings=4))
    return one("Strap", parts)


def ribbon(line, wide, thick, mat, around):
    """A flat band on the pole: across = along the pole's skin."""
    n = len(line)

    def point(u, v):
        i = min(int(round(v * (n - 1))), n - 1)
        d = line[min(i + 1, n - 1)] - line[max(i - 1, 0)]
        out = np.array((line[i][0], line[i][1], 0)) / math.hypot(line[i][0], line[i][1])
        across = np.cross(out, d)
        across /= np.linalg.norm(across)
        c, s = math.cos(TAU * (u + 0.5 / around)), math.sin(TAU * (u + 0.5 / around))
        return tuple(line[i] + across * power(c, 0.8) * wide * 1.1 + out * power(s, 0.8) * thick)
    return sheet("band", point, around, n - 1, mat, closed=True, caps=True)


def backpack():
    red, side, yellow = material("red", "#e0483f", 0.8), material("side", "#c93b36", 0.8), material("yellow", "#f6bf45", 0.8)
    zipper, metal = material("zip", "#9a6a34", 0.7), material("metal", "#9aa2ac", 0.5)
    deep = 0.165
    parts = [pad("bag", 0.37, 0.43, deep, red, inward=0.10, around=28),
             pad("pocket", 0.255, 0.185, 0.055, yellow, at=(0, deep - 0.012, -0.095), arch=0.12, around=20),
             pad("tag", 0.090, 0.052, 0.014, yellow, at=(0, deep - 0.004, 0.088), arch=0.0, around=8)]
    parts.append(tube("zip", [(0.158 * power(math.cos(t), 0.80), deep * 0.60, 0.185 * power(math.sin(t), 0.80) + 0.022) for t in np.linspace(-0.12, math.pi + 0.12, 12)], 0.0085, zipper, around=4, steps=1, up=(0, 1, 0)))
    parts.append(tube("line", [(x, deep + 0.046 - 0.30 * x * x, -0.062) for x in np.linspace(-0.122, 0.122, 7)], 0.0075, side, around=4, steps=1))
    parts.append(blob("pull", (0.011, 0.007, 0.028), (-0.100, deep + 0.050, -0.090), metal, around=6, rings=4))
    parts.append(blob("pull", (0.008, 0.010, 0.028), (0.178, deep * 0.60, 0.030), metal, around=6, rings=4))
    for s in (-1, 1):
        parts.append(blob("pouch", (0.030, 0.062, 0.080), (s * 0.188, deep * 0.42, -0.105), side, around=10, rings=6))
    parts.append(tube("handle", [(0.045 * math.cos(t) , 0.030, 0.205 + 0.058 * math.sin(t)) for t in np.linspace(0, math.pi, 7)], 0.013, side, around=5, steps=1, wide=1.0, up=(0, 1, 0)))
    one("Bag", parts)
    straps("#d4423b", "#7a4a34")


def turned(name, profile, mats, around=14, at=(0, 0, 0)):
    """A round thing standing at a point: profile = [(radius, height, material of the ring below it)]."""
    o = sheet(name, lambda u, v: (at[0] + profile[round(v * (len(profile) - 1))][0] * math.cos(TAU * u), at[1] + profile[round(v * (len(profile) - 1))][0] * math.sin(TAU * u),
                                  at[2] + profile[round(v * (len(profile) - 1))][1]), around, len(profile) - 1, mats[0], closed=True)
    return striped(o, mats[1:], lambda f: profile[f.index // around + 1][2])


def fire(name, at, size):
    def tongue(k, colour, strength, push):
        def point(u, v):
            r = 0.050 * k * math.sin(math.pi * (0.22 + 0.78 * v)) ** 0.8 * (1 - 0.35 * v) * (1 + 0.16 * math.cos(3 * TAU * u) * v)
            return (r * math.cos(TAU * u), r * math.sin(TAU * u) + push * math.sin(TAU * u) * 0, -0.150 * k * v)
        return sheet("fire", point, 8, 4, glow(colour, colour, strength), closed=True)
    o = tongue(1.0, "#ff8a1e", 0.75, 0)
    o.data.materials.append(glow("hot", "#ffe36b", 0.9))
    core = o.data
    for f in core.polygons:  # yellow at the nozzle, orange at the tips
        f.material_index = 1 if f.index // 8 < 2 else 0
    o.name = name
    o.location = at
    return o


def jetpack():
    white, orange, grey, dark = material("white", "#f4f2ee", 0.45), material("orange", "#f58429", 0.5), material("grey", "#8d949e", 0.45), material("dark", "#5d646e", 0.5)
    blue, rim = material("blue", "#7fbfe6", 0.35), material("rim", "#d2d6db", 0.5)
    y = 0.105
    parts = []
    for s in (-1, 1):
        x = s * 0.128
        parts.append(turned("rocket", [(0.062, -0.205, 0), (0.078, -0.200, 3), (0.062, -0.162, 2), (0.092, -0.150, 2), (0.0985, -0.112, 2), (0.101, 0.0, 0), (0.097, 0.107, 0),
                                       (0.086, 0.165, 1), (0.058, 0.213, 1), (0.004, 0.243, 1)], [white, orange, grey, dark], 12, (x, y, 0)))
        parts.append(blob("window", (0.032, 0.022, 0.078), (x, y + 0.088, -0.010), orange, around=8, rings=5))
        parts.append(blob("light", (0.018, 0.012, 0.018), (x, y + 0.107, 0.028), blue, around=6, rings=4))
        # a fin with an orange edge
        def fin(u, v, s=s, x=x):
            t = TAU * u
            top, low = 0.055 - 0.115 * v, -0.105 - 0.045 * v
            return (x + s * (0.085 + 0.105 * v), y + math.sin(t) * 0.014 * (1 - 0.3 * v), (top + low) / 2 + power(math.cos(t), 0.6) * (top - low) / 2)
        parts.append(sheet("fin", fin, 8, 2, white, closed=True))
        parts.append(blob("edge", (0.020, 0.024, 0.066), (x + s * 0.192, y, -0.103), orange, rot=(0, -s * 0.12, 0), around=7, rings=5))
    parts += [pad("box", 0.120, 0.215, 0.115, white, at=(0, 0.02, -0.005), arch=0.0, around=12, inward=0.09),
              pad("lamp", 0.050, 0.036, 0.014, orange, at=(0, 0.130, 0.045), arch=0, around=8), pad("lamp", 0.044, 0.034, 0.014, grey, at=(0, 0.130, -0.045), arch=0, around=8),
              turned("cap", [(0.034, 0.095, 0), (0.034, 0.115, 0), (0.026, 0.122, 0), (0.002, 0.122, 0)], [grey], 10, (0, 0.075, 0))]
    one("Pack", parts)
    burner = bpy.data.objects.new("Burner", None)
    bpy.context.collection.objects.link(burner)
    burner.location = (0, y, -0.195)
    for s, tag in ((-1, "L"), (1, "R")):
        parent(fire("Flame" + tag, (s * 0.128, 0, 0), 1), burner)
    straps("#f58429", "#5d646e", 0.024)


def fairy():
    """See-through pastel wings: FlutterL and FlutterR turn round the clip on the back."""
    skin = material("gauze", "#ffffff", 0.45)
    node = skin.node_tree.nodes.new("ShaderNodeVertexColor")
    node.layer_name = "Color"
    bsdf = skin.node_tree.nodes["Principled BSDF"]
    skin.node_tree.links.new(node.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Alpha"].default_value = 0.80
    skin.blend_method = "BLEND"
    edge, clip = material("edge", "#e79cc8", 0.6), material("clip", "#eba4cb", 0.55)
    vein, star = material("vein", "#fff3fb", 0.6), glow("star", "#fff6c0", 0.55)
    colors = [np.array(linear(c)) for c in ("#e6a8ec", "#ffe2a8", "#f7b4dc")]  # at the clip, in the middle, at the rim
    # half a wing seen from the back, from the clip outwards: (x, z)
    upper = [(0.02, 0.055), (0.10, 0.19), (0.22, 0.36), (0.36, 0.47), (0.485, 0.50), (0.535, 0.43), (0.510, 0.31), (0.465, 0.20), (0.380, 0.085), (0.230, 0.015), (0.09, -0.005), (0.02, 0.0)]
    lower = [(0.02, -0.01), (0.12, -0.012), (0.25, -0.030), (0.345, -0.090), (0.365, -0.180), (0.310, -0.262), (0.220, -0.275), (0.135, -0.215), (0.075, -0.120), (0.02, -0.045)]

    def smooth_line(points, steps):
        out = []
        p = [np.array(q, float) for q in points]
        for i in range(len(p) - 1):
            q = [p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]]
            for k in range(steps):
                t = k / steps
                out.append(0.5 * (2 * q[1] + (q[2] - q[0]) * t + (2 * q[0] - 5 * q[1] + 4 * q[2] - q[3]) * t * t + (3 * q[1] - q[0] - 3 * q[2] + q[3]) * t ** 3))
        return out + [p[-1]]

    def bulge(x, z):  # the wings are not flat
        return 0.055 * math.sin(min(1.0, x / 0.55) * math.pi * 0.9) + 0.02 * math.cos(z * 9)

    for side, tag in ((-1, "L"), (1, "R")):
        def place(q, out=0.0):
            return (side * q[0], bulge(*q) + out, q[1])
        films, things = [], []
        for points, root in ((upper, (0.0, 0.03)), (lower, (0.0, -0.03))):
            line = smooth_line(points, 2)
            root = np.array(root)
            rows = (0.0, 0.33, 0.66, 1.0)
            verts = [place(root + (q - root) * r) for r in rows[1:] for q in line] + [place(root)]
            n = len(line)
            faces = [(3 * n, i, i + 1) for i in range(n - 1)] + [(r * n + i, (r + 1) * n + i, (r + 1) * n + i + 1, r * n + i + 1) for r in range(2) for i in range(n - 1)]
            film = _object("film", verts, faces, skin)
            layer = film.data.color_attributes.new("Color", "BYTE_COLOR", "CORNER")
            for loop in film.data.loops:
                r = 0.0 if loop.vertex_index == 3 * n else rows[loop.vertex_index // n + 1]
                c = colors[0] * (1 - r / 0.6) + colors[1] * (r / 0.6) if r < 0.6 else colors[1] * (1 - (r - 0.6) / 0.4) + colors[2] * ((r - 0.6) / 0.4)
                layer.data[loop.index].color = (*c, 1)
            films.append(film)
            things.append(tube("rim", [place(q) for q in line], 0.0105, edge, around=4, steps=1, up=(0, 1, 0)))
        for path in (((0.03, 0.03), (0.20, 0.20), (0.33, 0.29), (0.44, 0.31)), ((0.03, 0.03), (0.16, 0.24), (0.27, 0.34), (0.38, 0.40)), ((0.03, 0.025), (0.20, 0.10), (0.33, 0.135), (0.42, 0.175)),
                     ((0.03, -0.03), (0.14, -0.08), (0.24, -0.105), (0.325, -0.135)), ((0.03, -0.035), (0.10, -0.12), (0.17, -0.18), (0.24, -0.225))):
            things.append(tube("vein", [place(q) for q in path], [0.006, 0.0055, 0.005, 0.002], vein, around=3, steps=1, up=(0, 1, 0)))
        for x, z, r in ((0.425, 0.425, 0.048), (0.30, 0.235, 0.026), (0.445, 0.255, 0.022), (0.165, 0.150, 0.017), (0.245, 0.055, 0.015), (0.285, -0.190, 0.036), (0.215, -0.060, 0.016), (0.170, -0.215, 0.015)):
            verts, faces = [], []
            for i in range(8):
                t = TAU * i / 8
                k = r if i % 2 == 0 else r * 0.24
                verts.append(place((x + k * math.sin(t), z + k * math.cos(t))))
            verts += [place((x, z), 0.012), place((x, z), -0.012)]
            for i in range(8):
                j = (i + 1) % 8
                faces += [(8, i, j), (9, j, i)] if side < 0 else [(8, j, i), (9, i, j)]
            things.append(_object("star", verts, faces, star))
        wing = one("Flutter" + tag, things)
        join(wing, films)
        wing.name = "Flutter" + tag
        wing.location = (side * 0.030, 0.045, 0.0)
    bars = []
    for s in (-1, 1):
        bars.append(tube("bar", [(s * 0.034, 0.030, z) for z in (-0.105, -0.085, 0.0, 0.085, 0.105)], [0.010, 0.021, 0.023, 0.021, 0.010], clip, around=8, steps=1, up=(0, 1, 0)))
    for z in (-0.045, 0.045):
        bars.append(tube("rung", [(-0.034, 0.030, z), (0.034, 0.030, z)], 0.012, clip, around=6, steps=1))
    bars.append(blob("plate", (0.060, 0.050, 0.090), (0, -0.018, 0), clip, around=10, rings=6))
    one("Clip", bars)


THINGS = {"scarf": scarf, "bowtie": bowtie, "lei": lei, "backpack": backpack, "jetpack": jetpack, "wings": fairy}


def build(things):
    os.makedirs(os.path.join(OUT, "wear"), exist_ok=True)
    for thing in sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else things:
        reset()
        things[thing]()
        export("wear/" + thing)


if __name__ == "__main__":
    build(THINGS)
