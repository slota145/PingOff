"""What the furniture of the ice house is made of (tools/blender/furniture_0.py ... furniture_3.py, house.py): shapes with painted points,
wood, pillows, quilts, places for penguins. A piece stands on the floor (z = 0) in the middle of its place and looks to -Y; metres, Kaniek is 1.6 m tall.

    from furniture_kit import *

    def stool():
        parts = [turned([(0.30, 0.0), (0.33, 0.03), (0.33, 0.07), (0.30, 0.10)], (0, 0, 0.45), WOOD)]
        parts += [leg((0.2 * math.cos(a), 0.2 * math.sin(a)), 0.46, 0.05) for a in (0.8, 2.4, 3.9, 5.5)]
        body = made("Body", parts)                         # everything that does not move is one node
        made("Lid", [...], pivot=(0, 0.2, 0.5), to=body)   # what moves is a node of its own with the pivot in its joint
        sit((0, 0, 0.55))                                  # Sit0: here the bottom of a penguin rests; it looks to -Y

    build((stool, ...))   # last line of the script: writes assets/models/house/<function name>.glb

Colours are "#rrggbb"; kind = "soft" (matte paint), "shine" (enamel, metal), "glow" (its own light, no shading), "glass" (see through)."""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
from shapes import _object as mesh_of, blob, export, linear, material, reset, sheet, tube  # noqa: E402

WOOD, DARK, LIGHT, DEEP = "#a9683a", "#8a4f2a", "#c98a52", "#6d3d20"  # wood: middle, dark, light, joints
CREAM, WHITE, CLOTH = "#fbf0dc", "#fdfcfa", "#f3e3c8"
RED, CORAL, GOLD, YELLOW = "#e4685a", "#ee7f6c", "#f2b84b", "#f7d06a"
TEAL, MINT, BLUE, SKY = "#5cb7a8", "#7fd3bd", "#5b9bd0", "#a5d6f0"
BRASS, STEEL, COAL = "#c99a45", "#b4bec9", "#34343f"


def look(color, kind="soft"):
    mat = material("%s_%s" % (kind, color), color)
    mat["kind"] = kind
    mat["color"] = color
    return mat


def _paint(kind):
    """The materials of the game: paint, paint_shine, paint_glow, glass (scripts/world/house/furniture.gd sets them up)."""
    name = {"soft": "paint", "shine": "paint_shine", "glow": "paint_glow", "glass": "glass"}[kind]
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = material(name, "#ffffff", {"soft": 0.82, "shine": 0.28, "glow": 0.9, "glass": 0.1}[kind])
        mat.use_backface_culling = True
        node = mat.node_tree.nodes.new("ShaderNodeVertexColor")
        node.layer_name = "Color"
        mat.node_tree.links.new(node.outputs["Color"], mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    return mat


def mix(a, b, t):
    """Linear colours; t = 0 -> a, 1 -> b."""
    t = min(max(t, 0.0), 1.0)
    a, b = (np.array(linear(c)) if isinstance(c, str) else c for c in (a, b))
    return a * (1 - t) + b * t


def dye(o, shade=None):
    """The plain colours of an object become painted points; shade(point, normal, colour) -> colour changes them. Do it once for every object."""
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


def soft(o, low="#4a3a5e", much=0.22, high=0.6):
    """Painted light: a little darker below and near the floor."""
    return dye(o, lambda p, n, c: mix(mix(c, low, much * (0.5 - 0.5 * n.z) + much * max(0.0, 1 - p.z / high) * 0.5), "#ffffff", 0.10 * max(0.0, n.z)))


def made(name, parts, pivot=(0, 0, 0), to=None):
    """Joins the parts (modelled where they belong) into one node that turns round the pivot."""
    for o in parts:
        soft(o)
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
        _hang(o, to)
    return o


def _hang(o, to):
    bpy.context.view_layer.update()
    o.parent = to
    o.matrix_parent_inverse = to.matrix_world.inverted()


# --- places for penguins ---

def marker(name, at, turn=0.0, to=None):
    """An empty node looking to -Y, turned round Z."""
    o = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(o)
    o.location = at
    o.rotation_euler = (0, 0, turn)
    if to is not None:
        _hang(o, to)
    return o


def _count(kind):
    return sum(o.type == "EMPTY" and o.name.startswith(kind) for o in bpy.data.objects)


def sit(at, turn=0.0, to=None):
    """The bottom of a sitting penguin rests here; it looks to -Y (turned by turn). Leave 0.5 m free on every side and in front for the feet."""
    return marker("Sit%d" % _count("Sit"), at, turn, to)


def lie(at, turn=0.0, to=None):
    """The middle of a penguin lying on its back at this height (2 m long, 1 m wide); its head is towards +Y (turned by turn)."""
    return marker("Lie%d" % _count("Lie"), at, turn, to)


def stand(at, turn=0.0, to=None):
    """Feet of a penguin that does something with the piece. It looks to -Y: use turn=math.pi for one in front looking at the piece."""
    return marker("Stand%d" % _count("Stand"), at, turn, to)


# --- shapes ---

def place(o, at=(0, 0, 0), turn=(0, 0, 0)):
    """Turns an object (x, y, z) round its origin and moves it."""
    o.data.transform(Matrix.Translation(at) @ (Matrix.Rotation(turn[2], 4, "Z") @ Matrix.Rotation(turn[1], 4, "Y") @ Matrix.Rotation(turn[0], 4, "X")))
    return o


def finish(o, bevel, segments, edge=None, sharp=50):
    """Soft edges for a block."""
    if edge:
        o.data.materials.append(look(edge, o.data.materials[0]["kind"]))
    if bevel:
        m = o.modifiers.new("b", "BEVEL")
        m.width, m.segments, m.limit_method, m.angle_limit = bevel, segments, "ANGLE", math.radians(40)
        if edge:
            m.material = 1
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier="b")
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.use_auto_smooth, o.data.auto_smooth_angle = True, math.radians(sharp)
    return o


def box(at, size, color, kind="soft", bevel=0.03, turn=(0, 0, 0), segments=2, edge=None):
    """A block with soft edges; at = its middle, size = whole width, depth, height; edge = another colour for the edges."""
    x, y, z = (s / 2 for s in size)
    v = [(a * x, b * y, c * z) for c in (-1, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    o = mesh_of("box", v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], look(color, kind))
    return place(finish(o, min(bevel, min(size) * 0.45), segments, edge), at, turn)


def slab(outline, y0, y1, color, kind="soft", bevel=0.0, edge=None, segments=1):
    """A flat shape cut out of a board: outline = (x, z) points against the clock seen from the front, from y0 (front) to y1 (back)."""
    n = len(outline)
    v = [(x, y1, z) for x, z in outline] + [(x, y0, z) for x, z in outline]
    f = [tuple(reversed(range(n))), tuple(range(n, 2 * n))] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    return finish(mesh_of("slab", v, shapes._outwards(v, [list(q) for q in f]), look(color, kind)), bevel, segments, edge, 40)


def turned(profile, at, color, kind="soft", around=18, sharp=42, deep=1.0):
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
    o = mesh_of("turned", v, f, look(color, kind))
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.use_auto_smooth, o.data.auto_smooth_angle = True, math.radians(sharp)
    return o


def stick(a, b, radius, color, kind="soft", around=8, end=None):
    """A round stick from a to b; end = the radius at b."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    s = np.cross(d, (0, 0, 1.0) if abs(d[2]) < 0.95 else (1.0, 0, 0))
    s /= np.linalg.norm(s)
    u = np.cross(s, d)
    v = [tuple(c + r * (math.cos(2 * math.pi * k / around) * s + math.sin(2 * math.pi * k / around) * u))
         for c, r in ((a, radius), (b, radius if end is None else end)) for k in range(around)]
    f = [(k, (k + 1) % around, around + (k + 1) % around, around + k) for k in range(around)] + [tuple(reversed(range(around))), tuple(range(around, 2 * around))]
    o = mesh_of("stick", v, shapes._outwards(v, [list(q) for q in f]), look(color, kind))
    o.data.use_auto_smooth, o.data.auto_smooth_angle = True, math.radians(50)
    return o


def ball(at, size, color, kind="soft", around=12, rings=8, rot=(0, 0, 0)):
    size = (size,) * 3 if isinstance(size, (int, float)) else size
    return blob("ball", size, at, look(color, kind), rot=rot, around=around, rings=rings)


def rope(points, radius, color, kind="soft", around=8, steps=3, closed=False, wide=1.0, up=(0, 0, 1)):
    """A bent pipe, a handle, a cord through the points."""
    return tube("rope", points, radius, look(color, kind), around=around, steps=steps, closed=closed, wide=wide, up=up)


def ring(middle, radius, thick, color, kind="soft", count=20, around=8, flat="z"):
    """A hoop; flat = the axis it is turned round."""
    pts = []
    for k in range(count):
        a, b = radius * math.cos(2 * math.pi * k / count), radius * math.sin(2 * math.pi * k / count)
        pts.append({"z": (a, b, 0), "y": (a, 0, b), "x": (0, a, b)}[flat])
    return rope([tuple(m + q for m, q in zip(middle, p)) for p in pts], thick, color, kind, around, 1, True, up={"z": (0, 0, 1), "y": (0, 1, 0), "x": (1, 0, 0)}[flat])


# --- wood ---

def wooden(o, along="x", light=LIGHT, dark=DARK, seed=0.0):
    """Wood: soft stripes along the board, lighter on top. The object needs some points for them (box(...) has them only on the edges: fine)."""
    i, j = {"x": (1, 2), "y": (0, 2), "z": (0, 1)}[along]
    k = {"x": 0, "y": 1, "z": 2}[along]

    def shade(p, n, c):
        s = math.sin(23 * p[i] + 17 * p[j] + 1.3 * math.sin(3 * p[k] + seed) + seed)
        c = mix(c, light if s > 0 else dark, 0.22 * abs(s))
        c = mix(c, light, 0.45 * max(0.0, n.z))
        return mix(c, DEEP, 0.30 * max(0.0, -n.z) + 0.16 * max(0.0, 0.25 - p.z) / 0.25)
    return dye(o, shade)


def board(at, size, color=WOOD, bevel=0.025, turn=(0, 0, 0), seed=None):
    """A wooden block; the grain goes along its longest side."""
    along = "xyz"[int(np.argmax(size))]
    o = box((0, 0, 0), size, color, bevel=bevel)
    wooden(o, along, seed=sum(at) * 7 if seed is None else seed)
    return place(o, at, turn)


def post(x, y, tall, thick, color=WOOD, knob=0.0, low=0.0):
    """A square post with soft edges; knob = the radius of the ball on top."""
    parts = [board((x, y, low + (tall - low) / 2), (thick, thick, tall - low), color, bevel=thick * 0.18)]
    if knob:
        parts.append(wooden(turned([(knob * 0.55, 0.0), (knob * 0.62, 0.02), (knob * 0.45, 0.045)], (x, y, tall - 0.01), color, around=12), "z"))
        parts.append(wooden(ball((x, y, tall + 0.03 + knob * 0.9), knob, color, around=14, rings=9), "z"))
    return parts


def leg(at, tall, radius, color=WOOD, out=0.0):
    """A round leg under a table or a stool; out = how far its foot stands outwards."""
    x, y = at
    far = math.hypot(x, y) or 1.0
    return wooden(stick((x + x / far * out, y + y / far * out, 0.0), (x, y, tall), radius * 0.85, color, around=10, end=radius), "z")


# --- cloth ---

def pillow(at, size, color, turn=(0, 0, 0), puff=1.0, n=8, button=None):
    """A square pillow with pointed corners; size = width, depth, thickness."""
    def point(side):
        def f(u, v):
            x, y = 2 * u - 1, 2 * v - 1
            h = ((1 - x ** 4) * (1 - y ** 4)) ** 0.5 * puff
            dent = 0.30 * math.exp(-(x * x + y * y) * 9) if button else 0.0
            return x * size[0] / 2 * (1 - 0.09 * (1 - y * y)), y * size[1] / 2 * (1 - 0.09 * (1 - x * x)), side * size[2] / 2 * (h - dent)
        return f
    top = sheet("pillow", point(1), n, n, look(color))
    low = sheet("pillow", lambda u, v: point(-1)(1 - u, v), n, n, look(color))
    parts = []
    for o in (top, low):
        dye(o, lambda p, m, c: mix(mix(c, "#ffffff", 0.16 * max(0.0, m.z)), "#6a4a6a", 0.30 * max(0.0, abs(2 * p.x / size[0]) ** 6 + abs(2 * p.y / size[1]) ** 6 - 0.4) * 0.5 + 0.18 * max(0.0, -m.z)))
        parts.append(place(o, at, turn))
    if button:
        parts.append(place(ball((0, 0, size[2] * 0.36), (0.035, 0.035, 0.02), button, around=8, rings=5), at, turn))
    return parts


def patches(colors, nx, ny):
    """Colours of a patchwork: for quilt()."""
    return lambda u, v: colors[(int(u * nx * 0.9999) * 3 + int(v * ny * 0.9999) * 2 + int(u * nx * 0.9999) * int(v * ny * 0.9999)) % len(colors)]


def quilt(point, nx, ny, colors, cells=3, stitch="#6a4a5a", thick=0.03, both=True):
    """Cloth sewn of squares: point(u, v) -> (x, y, z) is its upper side; nx, ny = squares, cells = points in each square. Seams lie a little deeper."""
    pick = patches(colors, nx, ny)
    v, f, c = [], [], []
    for sx in range(nx):  # every square has points of its own: sharp borders of the colours
        for sy in range(ny):
            base = len(v)
            for j in range(cells + 1):
                for i in range(cells + 1):
                    uu, vv = (sx + i / cells) / nx, (sy + j / cells) / ny
                    p = np.array(point(uu, vv), float)
                    e = 1e-3
                    n = np.cross(np.array(point(min(uu + e, 1), vv)) - np.array(point(max(uu - e, 0), vv)), np.array(point(uu, min(vv + e, 1))) - np.array(point(uu, max(vv - e, 0))))
                    n /= max(np.linalg.norm(n), 1e-9)
                    if n[2] < 0 and abs(n[2]) > 0.2:
                        n = -n
                    seam = i in (0, cells) or j in (0, cells)
                    v.append(tuple(p + n * (0.0 if seam else thick)))
                    c.append((pick((sx + 0.5) / nx, (sy + 0.5) / ny), seam))
            w = cells + 1
            for j in range(cells):
                for i in range(cells):
                    f.append((base + j * w + i, base + j * w + i + 1, base + (j + 1) * w + i + 1, base + (j + 1) * w + i))
    o = mesh_of("quilt", v, f, look(colors[0]))
    if sum(p.normal.z for p in o.data.polygons) < 0:
        o.data.flip_normals()
    me = o.data
    me.calc_normals_split()
    layer = me.color_attributes.new("Color", "BYTE_COLOR", "CORNER")
    for p in me.polygons:
        for k in p.loop_indices:
            i = me.loops[k].vertex_index
            layer.data[k].color = (*np.clip(mix(mix(c[i][0], stitch, 0.30 if c[i][1] else 0.0), "#ffffff", 0.08 * max(0.0, me.loops[k].normal.z)), 0, 1), 1.0)
    me.materials.clear()
    me.materials.append(_paint("soft"))
    if both:
        other = o.copy()
        other.data = o.data.copy()
        bpy.context.collection.objects.link(other)
        other.data.flip_normals()
        return [o, other]
    return [o]


# --- small things ---

def fish(at, size, body=GOLD, fin="#e8923c", kind="soft", turn=(0, 0, 0), eye=True, stripes=None):
    """A chubby fish looking to -X, flat sides to -Y and +Y."""
    o = ball((0, 0, 0), (0.5, 0.17, 0.30), body, kind, around=14, rings=9)
    parts = [dye(o, lambda p, n, c: mix(mix(c, "#fff4d0", 0.45 * max(0.0, -n.z)), fin, 0.7 if stripes and math.sin(p.x * stripes) > 0.45 and p.x > -0.25 else 0.0))]
    parts.append(slab([(0.40, 0.0), (0.58, -0.16), (0.76, -0.22), (0.70, 0.0), (0.76, 0.22), (0.58, 0.16)], -0.035, 0.035, fin, kind, bevel=0.02))
    parts.append(slab([(-0.18, 0.22), (0.22, 0.20), (0.24, 0.36), (0.05, 0.42), (-0.10, 0.36)], -0.03, 0.03, fin, kind, bevel=0.02))
    parts.append(slab([(-0.05, -0.24), (0.02, -0.38), (0.16, -0.34), (0.16, -0.22)], -0.03, 0.03, fin, kind, bevel=0.02))
    for s in (-1, 1):
        parts.append(place(slab([(0.0, -0.10), (0.18, -0.13), (0.20, 0.02), (0.06, 0.05)], -0.02, 0.02, fin, kind, bevel=0.01), (0, s * 0.165, 0), (0, 0, -0.15 * s)))
        if eye:
            parts.append(ball((-0.31, s * 0.125, 0.06), (0.05, 0.03, 0.05), COAL, kind, 8, 6))
    for o in parts:
        if kind == "glow":
            dye(o, lambda p, n, c: mix(mix(c, "#fff3c4", 0.55 * max(0.0, 0.8 - math.hypot(p.x + 0.05, p.z) * 2.4)), fin, 0.55 * max(0.0, -n.z) + 0.25 * max(0.0, abs(p.x) - 0.3)))
        o.data.transform(Matrix.Scale(size, 4))
        soft(o)
        place(o, at, turn)
    return parts


def build(functions):
    """Builds the pieces: all, or those named after "--"."""
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    os.makedirs(os.path.join(shapes.OUT, "house"), exist_ok=True)
    for piece in functions:
        if names and piece.__name__ not in names:
            continue
        reset()
        piece()
        export("house/" + piece.__name__)
