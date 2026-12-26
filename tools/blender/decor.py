"""The decorations of the bay from eggs (docs/references/things_decor.jpg): assets/models/decor/<id>.glb, and what belongs to them
(floe = the ice floe some stand on, fish and letter = what they throw out). Each stands on the ground at its own origin and looks to -Y;
things that move are nodes of their own with the pivot in the joint (scripts/world/decor.gd knows them).
Colours are painted on the points, so everything needs at most three materials: paint (soft), paint_ice (shining), paint_glow (its own light).
Run through tools/blender/build.sh, only some: "decor.py snowman arch"."""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
from shapes import _object, blob, export, linear, material, reset, sheet, tube  # noqa: E402

WOOD, BARK, CUT, PLANK, ROPE = "#a8683a", "#86502c", "#dba56a", "#b97a43", "#cfa76c"
SNOW, SHADE = "#fbfdff", "#d3e4f5"
COAL = "#33343e"
ICE = ("#eafaff", "#bdeaf8", "#96d6f0", "#74bfe4")  # from the light edges to the dark sides


def look(color, kind="soft"):
    """A colour; kind = soft, ice or glow."""
    mat = material("%s_%s" % (kind, color), color)
    mat["kind"] = kind
    mat["color"] = color
    return mat


def _paint(kind):
    name = {"soft": "paint", "ice": "paint_ice", "glow": "paint_glow"}[kind]
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = material(name, "#ffffff", {"soft": 0.8, "ice": 0.14, "glow": 0.9}[kind])
        mat.use_backface_culling = True
        node = mat.node_tree.nodes.new("ShaderNodeVertexColor")
        node.layer_name = "Color"
        mat.node_tree.links.new(node.outputs["Color"], mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    return mat


def dye(o, shade=None):
    """The plain colours of an object become painted points; shade(point, normal, colour) -> colour (linear, numpy) changes them."""
    me = o.data
    if "Color" in me.color_attributes:
        return o
    me.calc_normals_split()
    layer = me.color_attributes.new("Color", "BYTE_COLOR", "CORNER")
    kinds, slots = [], []
    for p in me.polygons:
        mat = me.materials[p.material_index]
        c = np.array(linear(mat["color"]))
        for k in p.loop_indices:
            now = c if shade is None else np.clip(shade(me.vertices[me.loops[k].vertex_index].co, me.loops[k].normal if p.use_smooth else p.normal, c), 0, 1)
            layer.data[k].color = (*now, 1.0)
        if mat["kind"] not in kinds:
            kinds.append(mat["kind"])
        slots.append(kinds.index(mat["kind"]))
    me.materials.clear()
    for k in kinds:
        me.materials.append(_paint(k))
    me.polygons.foreach_set("material_index", slots)
    return o


def mix(a, b, t):
    t = min(max(t, 0.0), 1.0)
    a, b = (np.array(linear(c)) if isinstance(c, str) else c for c in (a, b))
    return a * (1 - t) + b * t


def made(name, parts, pivot=(0, 0, 0), to=None):
    """Joins the parts (modelled where they belong) into one node that turns round the pivot."""
    for o in parts:
        dye(o)
        me = o.data  # every piece keeps its own hard and soft edges
        if not me.has_custom_normals:
            if not me.use_auto_smooth:
                me.use_auto_smooth, me.auto_smooth_angle = True, math.pi
            me.calc_normals_split()
            me.normals_split_custom_set([tuple(loop.normal) for loop in me.loops])
        me.auto_smooth_angle = math.pi
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1:
        bpy.ops.object.join()
    o = parts[0]
    o.name = o.data.name = name
    o.data.transform(Matrix.Translation([-c for c in pivot]))
    o.location = pivot
    if to is not None:
        bpy.context.view_layer.update()
        o.parent = to
        o.matrix_parent_inverse = to.matrix_world.inverted()
    return o


# --- shapes ---

def box(at, size, color, kind="soft", bevel=0.03, turn=(0, 0, 0), segments=1, edge=None):
    """A block with cut edges; size = whole width, depth, height. edge = colour of the cut edges."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    o = bpy.context.object
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(look(color, kind))
    if edge:
        o.data.materials.append(look(edge, kind))
    if bevel:
        m = o.modifiers.new("b", "BEVEL")
        m.width, m.segments = min(bevel, min(size) * 0.45), segments
        if edge:
            m.material = 1
        bpy.ops.object.modifier_apply(modifier="b")
    for p in o.data.polygons:
        p.use_smooth = segments > 1
    if segments > 1:
        o.data.use_auto_smooth, o.data.auto_smooth_angle = True, math.radians(50)
    o.data.transform(Matrix.Translation(at) @ (Matrix.Rotation(turn[2], 4, "Z") @ Matrix.Rotation(turn[1], 4, "Y") @ Matrix.Rotation(turn[0], 4, "X")))
    return o


def slab(outline, y0, y1, color, kind="soft", bevel=0.0, turn=0.0, middle=(0, 0), edge=None):
    """A flat shape cut out of a board: outline = (x, z) points against the clock seen from the front, from y0 (front) to y1 (back)."""
    c, s = math.cos(turn), math.sin(turn)
    points = [(middle[0] + x * c - z * s, middle[1] + x * s + z * c) for x, z in outline]
    n = len(points)
    v = [(x, y1, z) for x, z in points] + [(x, y0, z) for x, z in points]
    f = [tuple(reversed(range(n))), tuple(range(n, 2 * n))] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    o = _object("slab", v, f, look(color, kind))
    if edge:
        o.data.materials.append(look(edge, kind))
    if bevel:
        m = o.modifiers.new("b", "BEVEL")
        m.width, m.segments, m.limit_method, m.angle_limit = bevel, 1, "ANGLE", math.radians(50)
        if edge:
            m.material = 1
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier="b")
    for p in o.data.polygons:
        p.use_smooth = False
    return o


def turned(profile, at, color, kind="soft", around=16, sharp=42, deep=1.0):
    """A shape turned on a lathe: [(radius, height), ...] from the bottom to the top."""
    v, f = [], []
    for r, h in profile:
        for k in range(around):
            a = 2 * math.pi * k / around
            v.append((at[0] + r * math.cos(a), at[1] + r * deep * math.sin(a), at[2] + h))
    for i in range(len(profile) - 1):
        for k in range(around):
            m = (k + 1) % around
            f.append((i * around + k, i * around + m, (i + 1) * around + m, (i + 1) * around + k))
    f += [tuple(reversed(range(around))), tuple((len(profile) - 1) * around + k for k in range(around))]
    o = _object("turned", v, f, look(color, kind))
    o.data.use_auto_smooth, o.data.auto_smooth_angle = True, math.radians(sharp)
    return o


def stick(a, b, radius, color, around=8, end=None, cut=None):
    """A round stick from a to b; cut = the colour of its ends."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    s = np.cross(d, (0, 0, 1.0) if abs(d[2]) < 0.95 else (1.0, 0, 0))
    s /= np.linalg.norm(s)
    u = np.cross(s, d)
    v = [tuple(c + r * (math.cos(2 * math.pi * k / around) * s + math.sin(2 * math.pi * k / around) * u))
         for c, r in ((a, radius), (b, radius if end is None else end)) for k in range(around)]
    f = [(k, (k + 1) % around, around + (k + 1) % around, around + k) for k in range(around)] + [tuple(reversed(range(around))), tuple(range(around, 2 * around))]
    o = _object("stick", v, shapes._outwards(v, [list(q) for q in f]), look(color))
    if cut:
        o.data.materials.append(look(cut))
        for p in o.data.polygons:
            if len(p.vertices) == around and around > 4:
                p.material_index = 1
    o.data.use_auto_smooth, o.data.auto_smooth_angle = True, math.radians(50)
    return o


def heap(x, y, wide, deep, high, seed=0.0, around=22):
    """A soft heap of snow with a wavy edge, blue-ish where it meets the ground."""
    def point(u, v):
        a = 2 * math.pi * u
        r = (1 - v) * (1 + (0.05 * math.sin(3 * a + seed) + 0.055 * math.sin(6 * a + 2.1 * seed)) * (1 - v))
        return (x + wide * r * math.cos(a), y + deep * r * math.sin(a), -0.03 + (high + 0.03) * math.sin(math.pi / 2 * min(1.0, v * 1.25)) ** 0.8)
    o = sheet("heap", point, around, 4, look(SNOW), closed=True)
    if o.data.polygons[0].normal.z < 0:
        o.data.flip_normals()
    return dye(o, lambda p, n, c: mix(c, SHADE, 0.85 - 1.3 * p.z / high))


def snow(size, at, rot=(0, 0, 0), around=10, rings=6):
    """A lump of snow, a little blue from below."""
    o = blob("snow", size, at, look(SNOW), rot=rot, around=around, rings=rings)
    return dye(o, lambda p, n, c: mix(c, SHADE, 0.35 - n.z))


def ice(o, light=1.0):
    """Ice blocks: every face its own shade, the cut edges bright."""
    def shade(p, n, c):
        up = n.z * 0.55 - n.x * 0.35 - n.y * 0.25
        return mix(mix(c, ICE[0], 0.9 * max(0.0, up)), ICE[3], 0.75 * max(0.0, -up)) * light
    return dye(o, shade)


def post(x, tall, seed=0.0):
    """A wooden post with a snow cap, two turns of rope and a heap of snow."""
    lean = 0.03 * (1 if x > 0 else -1)
    r = 0.088
    body = turned([(r * 1.05, -0.05), (r * 1.02, tall * 0.45), (r, tall)], (0, 0, 0), WOOD, around=10, sharp=60)
    dye(body, lambda p, n, c: mix(c, BARK, 0.35 + 0.6 * math.sin(7 * math.atan2(p.y, p.x) + 4 * p.z + seed)))
    parts = [body]
    for k, z in enumerate((tall - 0.24, tall - 0.18)):
        parts.append(tube("coil", [(r * 1.18 * math.cos(a), r * 1.18 * math.sin(a), z + 0.02 * math.sin(a + k)) for a in np.linspace(0, 2 * math.pi, 10, endpoint=False)],
                          0.030, look(ROPE), around=4, steps=1, closed=True))
    parts.append(snow((0.125, 0.125, 0.075), (0, 0, tall + 0.015), around=12))
    for k in range(4):
        a = 1.57 * k + 0.6 + seed
        parts.append(snow((0.048, 0.048, 0.06), (0.082 * math.cos(a), 0.082 * math.sin(a), tall - 0.025), around=7, rings=5))
    for o in parts:
        o.data.transform(Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(lean, 4, "Y"))
    return parts + [heap(x, 0, 0.36, 0.30, 0.13, seed, 18)]


HALF, TALL, SAG = 1.0, 1.42, 0.27


def line(t):
    """The rope between two posts, t = 0..1."""
    return ((2 * t - 1) * (HALF - 0.05), -0.10, TALL - 0.19 - SAG * 4 * t * (1 - t))


# --- the ten ---

def snowman():
    parts = [dye(blob("belly", (0.56, 0.53, 0.50), (0, 0, 0.47), look(SNOW), around=20, rings=12),
                 lambda p, n, c: mix(c, "#bfd6ee", 0.75 * max(0.0, 0.25 - n.z - 0.25 * n.x) ** 1.2)), heap(0, 0, 0.82, 0.72, 0.15, 1.0)]
    for z, y in ((0.79, -0.420), (0.60, -0.512), (0.40, -0.528)):
        parts.append(blob("button", (0.052, 0.035, 0.052), (-0.07, y, z), look(COAL), around=7, rings=4))
    body = made("Snowman", parts)

    red, gold, dark = look("#df4a3f"), look("#f2a83f"), look("#b5322f")

    def plaid(o, rings, around):
        for m in (gold, dark):
            o.data.materials.append(m)
        for i, p in enumerate(o.data.polygons):
            if len(p.vertices) > 4:
                continue
            along, across = i // around, i % around
            p.material_index = 1 if along % rings == 0 else 1 if across == around // 4 else 2 if along % rings == rings // 2 else 0
        return o
    ring = [(0.335 * math.cos(a), 0.32 * math.sin(a), 0.945 + 0.035 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 20, endpoint=False)]
    parts = [plaid(tube("scarf", ring, 0.088, red, around=9, steps=1, wide=0.95, closed=True), 4, 9)]
    parts.append(plaid(tube("fold", [(0.34 * math.cos(a), 0.335 * math.sin(a), 0.875 + 0.02 * math.sin(2 * a)) for a in np.linspace(0, 2 * math.pi, 20, endpoint=False)],
                            0.062, red, around=5, steps=1, closed=True), 4, 5))
    parts.append(blob("knot", (0.105, 0.075, 0.105), (0.15, -0.355, 0.90), red, rot=(0, 0.4, 0), around=12, rings=8))
    made("Scarf", parts, (0, 0, 0.92), body)
    parts = [plaid(tube("tail", [(0.16, -0.385, 0.92), (0.20, -0.475, 0.74), (0.215, -0.555, 0.55), (0.22, -0.575, 0.38)], (0.040, 0.050, 0.052, 0.048), red, around=8, steps=5,
                        wide=2.4, up=(0, 1, 0.2)), 5, 8)]
    for k in range(5):
        parts.append(stick((0.13 + 0.045 * k, -0.575, 0.40), (0.125 + 0.048 * k, -0.58, 0.29), 0.019, "#df4a3f" if k % 2 else "#b5322f", around=5))
    made("ScarfTail", parts, (0.16, -0.36, 0.92), body)

    head = [dye(blob("head", (0.375, 0.365, 0.365), (0, 0, 1.25), look(SNOW), around=18, rings=11),
                lambda p, n, c: mix(c, "#bfd6ee", 0.7 * max(0.0, 0.15 - n.z - 0.25 * n.x) ** 1.2))]
    for x in (-0.135, 0.135):
        head.append(blob("eye", (0.042, 0.03, 0.050), (x * 1.06, -0.330, 1.345), look(COAL), around=10, rings=6))
        head.append(blob("spark", (0.013, 0.010, 0.014), (x * 1.06 - 0.012, -0.357, 1.363), look("#ffffff"), around=6, rings=4))
    for k in range(5):
        a = (k - 2) * 0.22
        head.append(blob("mouth", (0.021,) * 3, (0.36 * math.sin(a), -0.350 * math.cos(a) + 0.006, 1.135 + 0.33 * a * a), look(COAL), around=6, rings=4))
    carrot = tube("nose", [(0, -0.32, 1.262), (-0.07, -0.44, 1.270), (-0.17, -0.575, 1.272)], (0.064, 0.045, 0.008), look("#ff8b2b"), around=9, steps=4)
    dye(carrot, lambda p, n, c: mix(c, "#d9631a", 0.75 if round((-p.y - 0.32) * 31) % 3 == 0 else 0.0))
    made("Head", head + [carrot], (0, 0, 0.98), body)
    for side in (-1, 1):
        def at(x, z, y=0.0, side=side):
            return (side * x, y, z)
        arm = [stick(at(0.40, 0.74), at(0.80, 1.05, -0.02), 0.036, BARK, 7, 0.028), stick(at(0.66, 0.94), at(0.70, 1.17, -0.03), 0.024, BARK, 6, 0.018),
               stick(at(0.80, 1.05, -0.02), at(1.00, 1.07, -0.04), 0.024, BARK, 6, 0.016), stick(at(0.80, 1.05, -0.02), at(0.93, 1.21, -0.03), 0.024, BARK, 6, 0.016)]
        made("ArmR" if side < 0 else "ArmL", arm, at(0.44, 0.77), body)


def smooth(points, steps):
    p = np.array(points, float)
    out = []
    for i in range(len(p) - 1):
        a, b, c, d = (p[min(max(k, 0), len(p) - 1)] for k in (i - 1, i, i + 1, i + 2))
        for s in range(steps):
            t = s / steps
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [p[-1]])


def statue():
    base = 0.36
    form = smooth([(0.004, 0.0), (0.20, 0.015), (0.305, 0.12), (0.345, 0.29), (0.325, 0.46), (0.275, 0.60), (0.252, 0.69), (0.268, 0.79), (0.272, 0.90), (0.232, 1.02), (0.13, 1.11),
                   (0.002, 1.138)], 2)

    def width(z):
        return float(np.interp(z, form[:, 1], form[:, 0]))

    def skin(a, z, out=0.0):
        r = width(z) + out
        return (r * math.sin(a), -r * 0.92 * math.cos(a), base + z)

    def shade(p, n, c):  # light from above, darker deep inside, one soft streak
        t = 0.50 * n.z - 0.40 * n.x - 0.42 * n.y - 0.25
        return mix(mix(c, ICE[0], 0.9 * max(0.0, t)), "#4fa6d6", 0.95 * max(0.0, -t))
    ice2 = look("#8fd3ee", "ice")
    body = dye(sheet("body", lambda u, v: skin(2 * math.pi * u, form[round(v * (len(form) - 1)), 1]), 20, len(form) - 1, ice2, closed=True), shade)
    parts = [body]

    def patch(outline, middle, color, high=0.016, rings=3):
        """A raised piece of the surface: outline(angle) -> (a, z) seen from its middle."""
        def point(u, v):
            a, z = outline(2 * math.pi * u)
            k = 1 - v
            return skin(middle[0] + a * k, middle[1] + z * k, 0.002 + high * min(1.0, 3 * v) - (0.006 if v == 0 else 0))
        o = sheet("patch", point, 22, rings, look(color, "ice"), closed=True)
        if o.data.polygons[0].normal.y > 0:
            o.data.flip_normals()
        parts.append(dye(o, shade))
        line_ = [skin(middle[0] + a, middle[1] + z, 0.004) for a, z in (outline(t) for t in np.linspace(0, 2 * math.pi, 22, endpoint=False))]
        parts.append(tube("line", line_, 0.0085, look("#5fb0db", "ice"), around=3, steps=1, closed=True, up=(0, 1, 0)))
    patch(lambda t: (0.80 * math.cos(t), 0.265 * math.sin(t)), (0.0, 0.31), "#c2ecfa")
    # the face: two round lobes above the beak
    patch(lambda t: (0.80 * math.cos(t) * (1 - 0.10 * math.sin(t)), 0.150 * math.sin(t) - 0.085 * math.exp(-(math.cos(t) / 0.24) ** 2) * (math.sin(t) > 0)), (0.0, 0.855), "#c2ecfa", 0.010)
    parts.append(dye(blob("streak", (0.030, 0.012, 0.085), (-0.115, -0.262, base + 0.40), look("#ffffff", "ice"), rot=(0.0, 0.25, -0.35), around=8, rings=5)))
    parts.append(dye(blob("streak", (0.045, 0.014, 0.022), (-0.085, -0.196, base + 1.035), look("#ffffff", "ice"), rot=(-0.75, 0.25, -0.35), around=10, rings=6)))
    for s in (-1, 1):
        x, y, z = skin(s * 0.40, 0.885, 0.012)
        parts.append(blob("eye", (0.033, 0.018, 0.044), (x, y, z), look("#3f86b8", "ice"), rot=(0, 0, s * 0.40), around=10, rings=6))
        parts.append(blob("shine", (0.010, 0.008, 0.012), (x - 0.010, y - 0.016, z + 0.016), look("#ffffff", "ice"), around=6, rings=4))
        wing = blob("wing", (0.060, 0.125, 0.255), (0, 0, -0.215), ice2, around=10, rings=7, taper=0.35, axis=2)
        wing.data.transform(Matrix.Translation((s * 0.262, 0.01, base + 0.60)) @ Matrix.Rotation(-s * 0.50, 4, "Y") @ Matrix.Rotation(s * 0.25, 4, "Z"))
        parts.append(dye(wing, shade))
        for k in range(3):
            parts.append(dye(blob("toe", (0.046, 0.085, 0.036), (s * 0.155 + (k - 1) * 0.058, -0.275 - (0.018 if k == 1 else 0), base + 0.022), ice2, rot=(0, 0, (k - 1) * 0.30), around=6, rings=4),
                             shade))
    parts.append(dye(blob("beak", (0.092, 0.115, 0.038), (0, -0.285, base + 0.815), look("#6cbfe6", "ice"), taper=0.75, around=10, rings=7), shade))
    parts.append(dye(blob("jaw", (0.066, 0.080, 0.026), (0, -0.270, base + 0.777), look("#4f9fd0", "ice"), taper=0.7, around=10, rings=6), shade))
    parts.append(dye(blob("tail", (0.10, 0.12, 0.05), (0, 0.30, base + 0.08), ice2, rot=(0.5, 0, 0), around=9, rings=6), shade))
    # the block it stands on
    rng = np.random.default_rng(5)
    n = 9
    turn = [2 * math.pi * (k + rng.uniform(-0.18, 0.18)) / n for k in range(n)]
    rings = [[((0.60 + 0.03 * math.sin(3 * a)) * math.cos(a), 0.50 * math.sin(a), 0.0) for a in turn], [(0.545 * math.cos(a), 0.455 * math.sin(a), 0.295 + 0.02 * math.sin(4 * a)) for a in turn],
             [(0.485 * math.cos(a), 0.40 * math.sin(a), base) for a in turn]]
    v = [p for r in rings for p in r]
    f = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(2) for k in range(n)] + [tuple(range(2 * n, 3 * n))]
    block = _object("block", v, f, look(ICE[1], "ice"))
    for p in block.data.polygons:
        p.use_smooth = False
    for k in range(n):  # bright edges
        parts.append(stick(rings[2][k], rings[2][(k + 1) % n], 0.011, ICE[0], 4))
        parts.append(stick(rings[1][k], rings[1][(k + 1) % n], 0.008, ICE[0], 4))
    parts += [ice(block), heap(0, 0, 0.80, 0.68, 0.12, 2.0)]
    made("Statue", parts)


def lights():
    parts = post(-HALF, TALL, 0.3) + post(HALF, TALL, 1.9)
    parts.append(tube("rope", [line(t) for t in np.linspace(0, 1, 9)], 0.021, look(ROPE), around=5, steps=2))
    for k in range(5):
        x, y, z = line((k + 0.75) / 5.5 + 0.012)
        parts.append(turned([(0.040, -0.145), (0.043, -0.06), (0.024, -0.05), (0.020, 0.015)], (x, y, z), "#3d4552", around=9))
    top = made("Lights", parts)
    for k, c in enumerate(("#ff4d50", "#ffc928", "#4fd14b", "#43a9ff", "#ff9430")):
        x, y, z = line((k + 0.75) / 5.5 + 0.012)
        bulb = blob("bulb", (0.090, 0.090, 0.098), (x, y, z - 0.222), look(c, "glow"), around=13, rings=8)
        dye(bulb, lambda p, n, c_: mix(c_, "#ffffff", 0.85 if (n - Vector((-0.45, -0.70, 0.55))).length < 0.42 else 0.18 * max(0.0, n.z + 0.3 - n.x)))
        made("Bulb%d" % k, [bulb], (x, y, z - 0.10), top)


def flags():
    parts = post(-HALF, TALL, 0.9) + post(HALF, TALL, 2.6)
    parts.append(tube("rope", [line(t) for t in np.linspace(0, 1, 9)], 0.021, look(ROPE), around=5, steps=2))
    top = made("Flags", parts)
    cloth = []
    for k, c in enumerate(("#ef5350", "#ffcb36", "#4285dc", "#4db95a", "#fb8a38")):
        t = (k + 0.75) / 5.5 + 0.012

        def point(u, v, t=t):
            x, y, z = line(t + (u - 0.5) * 0.148)
            mx, _y, mz = line(t)
            return (x + (mx - x) * v, y, z + (mz - 0.36 - z) * v)
        o = sheet("flag", point, 4, 6, look(c), both=True)
        shade = "#8c2f3c" if k == 0 else "#c98612" if k == 1 else "#25508f" if k == 2 else "#23733a" if k == 3 else "#c25a12"
        dye(o, lambda p, n, c_, z=line(t)[2], s=shade: mix(c_, s, 0.55 if p.z > z - 0.035 else 0.0))
        uv = o.data.uv_layers.active.data  # how free the cloth is (up in v: glTF turns it), and which flag
        for loop in o.data.loops:
            uv[loop.index].uv = (k / 5.0, 1.0 - min(1.0, max(0.0, (line(t)[2] - o.data.vertices[loop.vertex_index].co.z) / 0.36)))
        cloth.append(o)
    made("Cloth", cloth, (0, 0, 0), top)


def lantern():
    stone, side, trim = "#eef5fd", "#c9dcf0", "#ffd98c"
    parts = [heap(0, 0, 0.66, 0.58, 0.11, 0.5)]

    def shade(p, n, c):
        return mix(c, "#a9c4e2", 0.55 * max(0.0, n.x) + 0.35 * max(0.0, -n.z))
    for w, z0, z1 in ((0.68, 0.0, 0.13), (0.58, 0.12, 0.19), (0.62, 0.725, 0.795)):
        parts.append(dye(box((0, 0, (z0 + z1) / 2), (w, w, z1 - z0), stone, bevel=0.018), shade))
    half, low, high = 0.27, 0.18, 0.74
    r = 0.180
    bow = [(r, 0.232), (r, 0.49)] + [(r * math.cos(a), 0.49 + r * math.sin(a)) for a in np.linspace(0, math.pi, 9)[1:-1]] + [(-r, 0.49), (-r, 0.232)]
    rim = [(half, low), (half, 0.49), (half, high), (0.18, high), (0.09, high), (0, high), (-0.09, high), (-0.18, high), (-half, high), (-half, 0.49), (-half, low)]
    n = len(bow)
    for turn in range(4):
        spin = Matrix.Rotation(turn * math.pi / 2, 4, "Z")
        v = [(x, -half, z) for x, z in rim] + [(x, -half, z) for x, z in bow] + [(x, -half + 0.055, z) for x, z in bow]
        f = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
        wall = _object("wall", v, f, look(stone))
        frame = _object("frame", v[n:], [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)], look(trim))
        for o in (wall, frame):
            if o is wall and o.data.polygons[0].normal.y > 0:
                o.data.flip_normals()
            if o is frame and o.data.polygons[0].normal.x > 0:
                o.data.flip_normals()
            for p in o.data.polygons:
                p.use_smooth = False
            o.data.transform(spin)
            o.data.update()
        # a golden edge round the window
        hoop = tube("hoop", [(x * 1.03, -half - 0.003, z) for x, z in bow], 0.012, look(trim), around=5, steps=1, closed=True, up=(0, 1, 0))
        hoop.data.transform(spin)
        parts += [dye(wall, shade), dye(frame), hoop]
    # roof under snow
    roof = [(0.385, 0.775), (0.40, 0.835), (0.31, 0.915), (0.17, 0.985), (0.125, 1.01), (0.135, 1.055), (0.09, 1.09)]
    v, f = [], []
    for w, z in roof:
        v += [(sx * w, sy * w, z) for sx, sy in ((-1, -1), (0, -1.04), (1, -1), (1.04, 0), (1, 1), (0, 1.04), (-1, 1), (-1.04, 0))]
    f = [(i * 8 + k, i * 8 + (k + 1) % 8, (i + 1) * 8 + (k + 1) % 8, (i + 1) * 8 + k) for i in range(len(roof) - 1) for k in range(8)] + [tuple(reversed(range(8))), tuple(range(48, 56))]
    o = _object("roof", v, f, look(SNOW))
    o.data.use_auto_smooth, o.data.auto_smooth_angle = True, math.radians(35)
    parts.append(dye(o, lambda p, n_, c: mix(c, "#b3cce8", 0.7 * max(0.0, n_.x) + 0.6 * max(0.0, -n_.z) + (0.35 if p.z < 0.80 else 0))))
    for side_ in range(4):  # the snow hangs over the edge
        for x, wide, drop in ((-0.24, 0.135, 0.050), (0.02, 0.145, 0.030), (0.25, 0.120, 0.060)):
            lump = snow((wide, 0.050, 0.050 + drop * 0.5), (x, -0.375, 0.800 - drop * 0.35), around=7, rings=5)
            lump.data.transform(Matrix.Rotation(side_ * math.pi / 2, 4, "Z"))
            parts.append(lump)
    parts.append(tube("ring", [(0.082 * math.cos(a), 0, 1.165 + 0.086 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)], 0.020, look(side), around=7, steps=1,
                      closed=True, up=(0, 1, 0)))
    top = made("Lantern", parts)
    # the warm inside: walls that look inwards, so that they are only seen through the windows
    w = half - 0.055
    v = [(sx * w, sy * w, z) for z in (0.192, high - 0.02) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    o = _object("warm", v, [(0, 1, 2, 3), (7, 6, 5, 4), (4, 5, 1, 0), (5, 6, 2, 1), (6, 7, 3, 2), (7, 4, 0, 3)], look("#f7b65c", "glow"))
    for p in o.data.polygons:
        p.use_smooth = False
    dye(o, lambda p, n_, c: mix(c, "#ffe0a0" if p.z > 0.4 else "#e08a3c", 0.6))
    made("Warm", [o], (0, 0, 0.19), top)
    candle = [turned([(0.098, 0.19), (0.095, 0.22), (0.088, 0.40), (0.070, 0.415), (0.0, 0.405)], (0, 0, 0), "#fff2cf", "glow", 14)]
    for a, z in ((-1.9, 0.33), (-1.2, 0.36), (-0.3, 0.31)):
        candle.append(blob("drip", (0.024, 0.024, 0.06), (0.088 * math.cos(a), 0.088 * math.sin(a), z), look("#fffbe6", "glow"), around=7, rings=5))
    dye(candle[0], lambda p, n_, c: mix(c, "#e9964a", 0.75 * max(0.0, n_.x) + 0.8 * max(0.0, 0.30 - p.z) * 5))
    candle.append(stick((0, 0, 0.40), (0, 0, 0.45), 0.010, "#5a3a26", 5))
    made("Candle", candle, (0, 0, 0.19), top)
    made("Flame", [flame((0, 0.0, 0.42), 0.215, 0.060, (0.0, 0.010), "#f4511e", "#ff8f1f"), flame((0, -0.036, 0.425), 0.135, 0.040, (0.0, 0.004), "#ffd23c", "#ffffff")], (0, 0, 0.43), top)


def flame(at, high, wide, bend, tip, root, squash=1.0, lean=0.0):
    """A drop of fire: round below, a curved point above; yellow at the root, redder to the tip."""
    form = smooth([(0.02, 0.0), (0.74, 0.09), (1.0, 0.25), (0.88, 0.42), (0.52, 0.60), (0.25, 0.80), (0.01, 1.0)], 2)[[0, 1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12]]

    def point(u, v):
        r, z = form[round(v * (len(form) - 1))]
        a = 2 * math.pi * u
        sway = bend[0] * math.sin(z * math.pi * 1.5) * z * 1.6 + bend[1] * z * z + lean * z
        return (at[0] + r * wide * math.cos(a) + sway, at[1] + r * wide * squash * math.sin(a), at[2] + z * high)
    o = sheet("flame", point, 8, len(form) - 1, look(root, "glow"), closed=True)
    return dye(o, lambda p, n, c: mix(c, tip, ((p.z - at[2]) / high - 0.12) * 1.9))


def sign():
    column = box((0, 0.02, 0.62), (0.155, 0.12, 1.36), WOOD, bevel=0.018)
    dye(column, lambda p, n, c: mix(c, BARK, 0.55 * max(0.0, n.x) + (0.35 if n.y < -0.5 and abs(p.x) > 0.05 else 0.0)))
    grain = [box((x, -0.043, z), (0.010, 0.006, h), BARK, bevel=0) for x, z, h in ((-0.03, 0.30, 0.34), (0.035, 0.45, 0.28), (0.0, 1.21, 0.10))]
    stand = [column, heap(0, 0, 0.56, 0.48, 0.14, 1.4), snow((0.115, 0.10, 0.075), (0, 0.02, 1.325)), snow((0.05, 0.05, 0.07), (-0.07, -0.03, 1.285), around=8), snow((0.045, 0.05, 0.055), (0.065, -0.035, 1.295), around=8)]
    top = made("Sign", stand + grain)
    turn, mid = 0.07, (0.02, 0.85)
    rows = [([(-0.50, 0.095), (0.33, 0.10), (0.44, 0.085), (0.355, 0.245), (-0.52, 0.235)], "#c0834a"), ([(-0.525, -0.075), (0.46, -0.07), (0.555, 0.01), (0.445, 0.085), (-0.525, 0.082)], "#b67840"),
            ([(-0.49, -0.235), (0.34, -0.245), (0.455, -0.082), (-0.49, -0.088)], "#bd7f46")]
    board = []
    for k, (outline, c) in enumerate(rows):
        o = slab(outline, -0.115, -0.045, c, bevel=0.013, turn=turn, middle=mid, edge="#8d5730")
        board.append(o)
    # the fish carved out of lighter wood
    def curve(t):  # from the mouth over the back to the tail and back along the belly
        return 0.27 * math.cos(t), 0.128 * math.sin(t) * (1 - 0.18 * math.cos(t))
    body = [curve(t) for t in np.linspace(-0.05, math.pi - 0.25, 12)]
    fish = body + [(-0.33, 0.085), (-0.395, 0.11), (-0.365, 0.0), (-0.395, -0.115), (-0.325, -0.085)] + [curve(t) for t in np.linspace(math.pi + 0.25, 2 * math.pi - 0.05, 12)]
    fish = [(x + 0.02, z) for x, z in fish]
    board.append(slab(fish, -0.148, -0.11, "#dca462", bevel=0.012, turn=turn, middle=mid, edge="#7f4d2a"))

    def on(x, z):
        c, s = math.cos(turn), math.sin(turn)
        return mid[0] + x * c - z * s, mid[1] + x * s + z * c
    gill = [(0.135 + 0.035 * math.cos(a), 0.105 * math.sin(a)) for a in np.linspace(-2.1, -4.2, 7)]
    board.append(tube("gill", [(on(x, z)[0], -0.150, on(x, z)[1]) for x, z in gill], 0.009, look("#7f4d2a"), around=5, steps=1, up=(0, 1, 0)))
    board.append(blob("eye", (0.023, 0.012, 0.023), (on(0.205, 0.035)[0], -0.150, on(0.205, 0.035)[1]), look("#5a3520"), around=10, rings=5))
    board.append(blob("shine", (0.008, 0.006, 0.008), (on(0.200, 0.042)[0], -0.162, on(0.200, 0.042)[1]), look("#ffffff"), around=6, rings=4))
    for x, z in ((0.03, 0.175), (0.05, -0.175)):
        board.append(blob("nail", (0.021, 0.014, 0.021), (on(x, z)[0], -0.118, on(x, z)[1]), look("#8b95a3"), around=9, rings=5))
    for x, z, w in ((-0.36, 0.17, 0.22), (0.20, 0.19, 0.20), (-0.41, -0.16, 0.12), (0.22, -0.17, 0.20), (0.44, 0.02, 0.07)):
        board.append(box((on(x, z)[0], -0.116, on(x, z)[1]), (w, 0.006, 0.009), "#8d5730", bevel=0, turn=(0, -turn, 0)))
    for x, w, h, drop in ((-0.42, 0.13, 0.055, 0.06), (-0.27, 0.15, 0.062, 0.035), (-0.47, 0.075, 0.075, -0.0), (0.17, 0.11, 0.05, 0.05), (0.29, 0.12, 0.050, 0.03), (0.35, 0.06, 0.05, 0.0)):
        px, pz = on(x, 0.215 + drop)
        board.append(snow((w, 0.075, h), (px, -0.082, pz), rot=(0, -turn, 0)))
    made("Board", board, (0, -0.05, 0.85), top)


def campfire():
    parts = []
    sand = turned([(0.52, -0.02), (0.50, 0.035), (0.25, 0.055), (0.0, 0.06)], (0, 0, 0), "#d99a5a", around=20)
    parts.append(dye(sand, lambda p, n, c: mix(mix("#ffb65a", c, math.hypot(p.x, p.y) / 0.32), "#8a6a55", (math.hypot(p.x, p.y) - 0.36) * 5)))
    rng = np.random.default_rng(3)
    for k in range(10):
        a = 2 * math.pi * k / 10 + 0.16
        w = 0.155 + rng.uniform(-0.012, 0.018)
        stone = blob("stone", (w, w * 0.80, w * 0.74), (0.53 * math.cos(a), 0.50 * math.sin(a), 0.075), look(("#a3a9b4", "#b6bbc4", "#949ba7")[k % 3]), rot=(0, 0, a + math.pi / 2), around=9, rings=6)
        inside = Vector((-math.cos(a), -math.sin(a), 0.5)).normalized()
        parts.append(dye(stone, lambda p, n, c, i=inside: mix(mix(c, "#5f6573", 0.7 * max(0.0, 0.1 - n.z)), "#ffab5e", 0.75 * max(0.0, n.dot(i) - 0.35))))
    for k, a in enumerate((-1.57, -0.75, -2.42, 0.12, 3.02, 1.57)):
        c, s = math.cos(a), math.sin(a)
        end = (0.385 * c, 0.385 * s, 0.105)
        log = stick((0.05 * c, 0.05 * s, 0.245), end, 0.066, WOOD if k % 2 else "#96592f", 9, 0.074)
        parts.append(dye(log, lambda p, n, col, a=a: mix(mix(col, "#ffa040", (0.27 - math.hypot(p.x, p.y)) * 5.0), BARK, 0.5 if n.z < 0.2 else 0.0)))
        d = Vector(end) - Vector((0.05 * c, 0.05 * s, 0.245))
        d.normalize()
        for r, col, out in ((0.060, CUT, 0.004), (0.036, "#b9773f", 0.007), (0.018, CUT, 0.010)):
            disc = turned([(r, 0), (0, 0.001)], (0, 0, 0), col, around=9)
            disc.data.transform(Matrix.Translation(Vector(end) + d * out) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4())
            parts.append(disc)
    top = made("Campfire", parts)
    red, orange, yellow = "#f4581e", "#ff9a24", "#ffd63f"
    made("FlameTall", [flame((0.0, 0.06, 0.12), 0.84, 0.245, (-0.085, 0.0), red, orange)], (0, 0.06, 0.14), top)
    made("FlameLeft", [flame((-0.155, 0.03, 0.13), 0.54, 0.140, (0.075, -0.030), red, orange)], (-0.12, 0.03, 0.14), top)
    made("FlameRight", [flame((0.155, 0.03, 0.13), 0.49, 0.135, (-0.075, 0.045), red, orange)], (0.12, 0.03, 0.14), top)
    made("FlameMid", [flame((0.015, -0.115, 0.13), 0.56, 0.175, (0.06, -0.01), "#ff9c28", yellow), flame((-0.115, -0.115, 0.13), 0.34, 0.095, (0.04, -0.02), "#ffa22e", yellow),
                      flame((0.125, -0.115, 0.13), 0.30, 0.092, (-0.04, 0.02), "#ffa22e", yellow)], (0, -0.10, 0.14), top)
    made("FlameCore", [flame((0.005, -0.215, 0.135), 0.36, 0.130, (-0.035, 0.01), "#ffe25a", "#fffce6")], (0, -0.20, 0.14), top)


def snowflake():
    parts = []
    mid = 0.96

    def bar(a, b, wide, deep, point=False):
        """A straight piece of ice between two (x, z) points: a flat front and bright cut edges."""
        a, b = np.array(a, float), np.array(b, float)
        d = b - a
        long = np.linalg.norm(d)
        d /= long
        s = np.array((-d[1], d[0]))
        cut = wide * 0.24
        ends = [(0.0, 1.0), (long - (wide * 0.55 if point else 0.0), 1.0)] + ([(long, 0.18)] if point else [])
        ring = [(-1, 0.45), (-1 + cut / wide * 2, 1.0), (1 - cut / wide * 2, 1.0), (1, 0.45), (1, -0.45), (1 - cut / wide * 2, -1.0), (-1 + cut / wide * 2, -1.0), (-1, -0.45)]
        v, f = [], []
        for t, k in ends:
            for q, h in ring:
                p = a + d * t + s * q * wide / 2 * k
                v.append((p[0], -h * deep / 2 * (0.75 + 0.25 * k), mid + p[1]))
        for i in range(len(ends) - 1):
            for k in range(8):
                f.append([i * 8 + k, i * 8 + (k + 1) % 8, (i + 1) * 8 + (k + 1) % 8, (i + 1) * 8 + k])
        f += [list(reversed(range(8))), [8 * (len(ends) - 1) + k for k in range(8)]]
        o = _object("bar", v, shapes._outwards(v, f), look("#a4dff5", "ice"))
        for p in o.data.polygons:
            p.use_smooth = False
        parts.append(dye(o, lambda p, n, c: mix(mix(c, ICE[0], (0.95 if 0.1 < abs(n.y) < 0.97 else 0.25) * max(0.0, 0.25 + n.z - 0.5 * n.x)), "#6fb9e0", (0.95 if abs(n.y) < 0.97 else 0.0) * max(0.0, -n.z + 0.4 * n.x))))

    def ray(angle, r):
        return r * math.cos(angle), r * math.sin(angle)
    for k in range(6):
        a = math.pi / 2 + k * math.pi / 3
        end = ray(a, 0.655)
        bar((0, 0), end, 0.105, 0.115, True)
        for r, long in ((0.335, 0.250), (0.500, 0.150)):
            for s in (-1, 1):
                p, q = ray(a, r), ray(a + s * math.pi / 3, long)
                bar(p, (p[0] + q[0], p[1] + q[1]), 0.084, 0.105, True)
        for s in (-1, 1):
            bar(ray(a + s * math.pi / 6, 0.165), ray(a, 0.30), 0.058, 0.095)
    base = made("Snowflake", [heap(0, 0, 0.62, 0.52, 0.20, 0.2), ice(turned([(0.075, 0.05), (0.06, 0.36)], (0, 0, 0), ICE[1], "ice", 8, 10))])
    made("Flake", parts, (0, 0, mid), base)


def arch():
    leg, spring, inner, outer, deep = 0.86, 1.17, 0.655, 1.05, 0.42
    parts = []
    rng = np.random.default_rng(8)
    for s in (-1, 1):
        z = 0.0
        for k, h in enumerate((0.33, 0.31, 0.30, 0.13)):
            w = 0.39 + 0.012 * rng.uniform(-1, 1)
            parts.append(ice(box((s * leg + 0.008 * rng.uniform(-1, 1), 0, z + h / 2), (w, w, h - 0.012), (ICE[2], "#a6def3", ICE[1], ICE[2])[k], "ice", bevel=0.032, edge=ICE[0])))
            z += h
        parts.append(ice(box((s * leg, 0, z + 0.055), (0.50, 0.48, 0.12), ICE[1], "ice", bevel=0.03, edge=ICE[0])))
        parts.append(heap(s * leg, 0, 0.42, 0.40, 0.17, 1.0 + s, 20))
        # light streaks like in glass
        for z, x in ((0.42, -0.06), (0.75, 0.05), (0.18, 0.07)):
            parts.append(slab([(-0.055, -0.07), (-0.02, -0.07), (0.055, 0.07), (0.02, 0.07)], -0.2015, -0.195, "#d9f5fd", "ice", middle=(s * leg + x, z)))
    n = 7
    for k in range(n):
        a0, a1 = math.pi * k / n + 0.012, math.pi * (k + 1) / n - 0.012
        out = [(outer * math.cos(a), spring + outer * math.sin(a)) for a in np.linspace(a0, a1, 4)] + [(inner * math.cos(a), spring + inner * math.sin(a)) for a in np.linspace(a1, a0, 4)]
        o = slab(out, -deep / 2, deep / 2, ("#a6def3", ICE[1], ICE[2])[k % 3], "ice", bevel=0.028, edge=ICE[0])
        parts.append(ice(o))
        m = (a0 + a1) / 2
        parts.append(slab([(-0.085, -0.055), (-0.045, -0.055), (0.03, 0.075), (-0.01, 0.075)], -deep / 2 - 0.002, -deep / 2 + 0.004, "#d9f5fd", "ice",
                          middle=(0.85 * math.cos(m), spring + 0.85 * math.sin(m))))

    # the snow on top hangs over the front in soft waves
    def cover(u, v):
        a = math.radians(38 + 118 * u)
        ends = min(1.0, 6 * u, 6 * (1 - u))
        hang = (0.19 + 0.07 * math.sin(u * 23 + 0.6) + 0.035 * math.sin(u * 41 + 1)) * ends + 0.02
        t = 2 * v - 1  # across: from the front over the top to the back
        side = math.copysign(min(1.0, abs(t) / 0.55), t)
        down = max(0.0, (abs(t) - 0.55) / 0.45)
        r = outer + 0.085 * ends * (1 - 0.35 * abs(side) ** 3) - hang * down
        y = side * (deep / 2 + 0.05 * math.sin(math.pi * min(1.0, down + 0.35)) * ends + (0.0 if down < 1 else -0.03))
        return (r * math.cos(a), y, spring + r * math.sin(a))
    o = sheet("cover", cover, 32, 10, look(SNOW))
    if o.data.polygons[len(o.data.polygons) // 2].normal.z < 0:
        o.data.flip_normals()
    parts.append(dye(o, lambda p, n_, c: mix(c, SHADE, 0.15 + 0.9 * max(0.0, 0.25 - n_.z))))
    made("Arch", parts)


def mailbox():
    pole = box((0, 0.02, 0.36), (0.135, 0.135, 0.80), WOOD, bevel=0.016)
    dye(pole, lambda p, n, c: mix(c, BARK, 0.55 * max(0.0, n.x) + (0.25 if abs(p.x) > 0.05 else 0.0)))
    lines = [box((x, -0.049, z), (0.009, 0.006, h), BARK, bevel=0) for x, z, h in ((-0.02, 0.40, 0.30), (0.03, 0.55, 0.22))]
    red, dark = "#ea4a45", "#b52f36"
    w, low, mid, deep = 0.225, 0.66, 0.90, 0.33

    def bow(k=1.0, grow=0.0):
        return [(-w - grow, low - grow), (w + grow, low - grow)] + [((w + grow) * math.cos(a) * k, mid + (w + grow) * math.sin(a)) for a in np.linspace(0, math.pi, 13)]
    shape = bow()
    n = len(shape)
    v = [(x, -deep, z) for x, z in shape] + [(x, deep, z) for x, z in shape]
    shell = _object("shell", v, [(n + k, n + (k + 1) % n, (k + 1) % n, k) for k in range(n)] + [tuple(range(2 * n - 1, n - 1, -1))], look(red))
    shell.data.use_auto_smooth, shell.data.auto_smooth_angle = True, math.radians(40)
    if shell.data.polygons[0].normal.z > 0:
        shell.data.flip_normals()
    dye(shell, lambda p, n_, c: mix(c, dark, 0.55 * max(0.0, n_.x) + 0.6 * max(0.0, -n_.z)))
    # dark inside, seen when the door is open
    hole = [(x * 0.90, -deep + 0.035, low + (z - low) * 0.93 + 0.012) for x, z in shape]
    inside = _object("inside", hole, [tuple(range(n))], look("#6e1f2a"))
    inside.data.polygons[0].use_smooth = False
    if inside.data.polygons[0].normal.y > 0:
        inside.data.flip_normals()
    edge = tube("edge", [(x, -deep, z) for x, z in shape], 0.017, look(dark), around=6, steps=1, closed=True, up=(0, 1, 0))
    parts = [pole, shell, inside, edge, heap(0, 0, 0.52, 0.46, 0.15, 2.4)] + lines

    def cover(u, v_):  # snow over the roof
        a = math.pi * (0.03 + 0.94 * u)
        y = (2 * v_ - 1)
        ends = max(0.0, 1 - abs(y) ** 6)
        fall = 0.050 * math.sin(v_ * 13 + (0 if u < 0.5 else 2)) * (1 if u in (0, 1) else 0)
        thick = (0.035 + 0.075 * math.sin(a)) * (0.45 + 0.55 * ends) * (1 if 0 < u < 1 else 0.35)
        r = w + thick
        return (r * math.cos(a), y * (deep + 0.010), mid + 0.02 + r * math.sin(a) + fall - (0.05 if u in (0, 1) else 0))
    o = sheet("cover", cover, 14, 14, look(SNOW))
    if o.data.polygons[len(o.data.polygons) // 2].normal.z < 0:
        o.data.flip_normals()
    shade = lambda p, n_, c: mix(c, SHADE, 0.1 + 0.8 * max(0.0, 0.3 - n_.z))  # noqa: E731
    parts.append(dye(o, shade))
    for s in (-1, 1):  # the ends of the snow
        rim = [cover(k / 14, 0.0 if s < 0 else 1.0) for k in range(15)]
        o = _object("rim", rim + [(0, s * (deep + 0.010), mid + 0.03)], [(k, k + 1, 15) for k in range(14)], look(SNOW))
        if o.data.polygons[7].normal.y * s < 0:
            o.data.flip_normals()
        parts.append(dye(o, lambda p, n_, c: mix(c, SHADE, 0.35)))
    top = made("Mailbox", parts)
    lid = bow(1.0, -0.008)
    door = [slab(lid, -deep - 0.045, -deep - 0.008, "#f15650", bevel=0.012, edge=dark), box((0.0, -deep - 0.055, 0.935), (0.225, 0.030, 0.042), "#f5716a", bevel=0.012), box((0.0, -deep - 0.047, 0.885), (0.195, 0.008, 0.052), "#5e1a25", bevel=0)]
    made("Door", door, (0, -deep - 0.01, low), top)
    x = w + 0.028
    flag = [box((x, -0.06, 0.985), (0.034, 0.055, 0.44), "#f3bd3c", bevel=0.008), box((x, 0.020, 1.155), (0.034, 0.215, 0.115), "#f7c84c", bevel=0.008)]
    for r, c, out in ((0.058, "#dd9f28", 0.024), (0.028, "#fbe08a", 0.034)):
        flag.append(blob("hub", (out, r, r), (x + 0.004, -0.06, 0.78), look(c), around=12, rings=6))
    made("Flag", flag, (x, -0.06, 0.78), top)


# --- what belongs to them ---

def floe():
    """The surface of the water is at z = 0, the snow on top at 0.24."""
    def ring(a, k=1.0):
        r = 1 + 0.06 * math.sin(3 * a + 0.7) + 0.045 * math.sin(5 * a + 2)
        return 1.12 * r * k * math.cos(a), 0.90 * r * k * math.sin(a)
    form = [(0.94, -0.22, ICE[3]), (1.02, 0.02, ICE[2]), (1.0, 0.13, ICE[1]), (0.985, 0.19, SNOW), (0.90, 0.235, SNOW), (0.55, 0.245, SNOW), (0.02, 0.25, SNOW)]
    o = sheet("floe", lambda u, v: (*ring(2 * math.pi * u, form[round(v * 6)][0]), form[round(v * 6)][1]), 26, 6, look(SNOW), closed=True, caps=True)
    if o.data.polygons[26 * 5].normal.z < 0:
        o.data.flip_normals()
    heights = {round(z, 3): c for _k, z, c in form}
    made("Floe", [dye(o, lambda p, n, c: mix(c, heights[round(p.z, 3)], 1.0))])


def fish():
    body = blob("fish", (0.075, 0.20, 0.11), (0, 0, 0), look("#5fb3ee"), around=14, rings=10)
    dye(body, lambda p, n, c: mix(mix(c, "#eaf7ff", 0.5 - 7 * p.z), "#ffb13d", 0.9 if abs(p.y + 0.02) < 0.028 and p.z > -0.05 else 0))
    parts = [body]
    tail = [(0.17, 0.0), (0.30, 0.10), (0.27, 0.0), (0.30, -0.10)]
    for s in (-1, 1):
        parts.append(_object("tail", [(s * 0.012, y, z) for y, z in tail], [(0, 1, 2), (0, 2, 3)] if s > 0 else [(2, 1, 0), (3, 2, 0)], look("#ff9a2e")))
        parts.append(_object("fin", [(s * 0.010, y, z) for y, z in ((-0.06, 0.10), (0.08, 0.09), (0.07, 0.17))], [(0, 1, 2)] if s > 0 else [(2, 1, 0)], look("#ff9a2e")))
        parts.append(blob("eye", (0.014, 0.024, 0.024), (s * 0.052, -0.125, 0.025), look("#ffffff"), around=9, rings=6))
        parts.append(blob("pupil", (0.012, 0.014, 0.014), (s * 0.061, -0.130, 0.025), look(COAL), around=8, rings=5))
    made("Fish", parts)


def letter():
    paper = "#fffaf0"
    parts = [box((0, 0, 0), (0.34, 0.022, 0.23), paper, bevel=0.006, edge="#e9dcc3")]
    for s in (-1, 1):
        parts.append(slab([(-0.165, 0.108), (0.0, -0.022), (0.165, 0.108)], *((-0.0125, 0.0) if s < 0 else (0.0, 0.0125)), "#f3e6cd"))
    heart = [(0.055 * 1.05 * math.sin(t) ** 3, 0.055 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 15) for t in np.linspace(0, 2 * math.pi, 20, endpoint=False)]
    parts.append(slab([(-x * 1.15, z * 1.15) for x, z in heart], -0.028, 0.028, "#ef3f55", bevel=0.006, middle=(0, -0.01), edge="#ff7d8a"))
    made("Letter", parts)


ALL = (snowman, statue, lights, flags, lantern, sign, campfire, snowflake, arch, mailbox, floe, fish, letter)


def build_all(everything):
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    os.makedirs(os.path.join(shapes.OUT, "decor"), exist_ok=True)
    for build in everything:
        if names and build.__name__ not in names:
            continue
        reset()
        build()
        export("decor/" + build.__name__)


if __name__ == "__main__":  # decor_2.py borrows the shapes
    build_all(ALL)
