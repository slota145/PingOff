"""The machines of the penguin building site (docs/references/site_machines_1.jpg and _2.jpg): assets/models/site/<id>.glb and what the game must know in machines.json.
This file: what all machines are made of, and excavator, dozer, truck, crane, jaws (with link, chain and wreckball); the others are in site_machines_2.py.
Blender axes: the front is -Y, Z up, the left side of the machine is +X, metres, the ground is z = 0. Outlines are (y, z): the picture from the side, looking left.
The camera of the game is 14 m behind and 12 m above: a roof ends just behind the head of the penguin and nothing behind the seat stands higher than its belly.
Nodes: Body > Cab > Boom > Arm > the tool, wheels, Seat, Exhaust, Tip (see machines.json: tracks, wheels, boom, arm, tool, rams).
Rams: a pipe "Ram<x>" hangs on one part, its rod "Rod<x>" on the other; both look along their own front (+z in Godot). The game turns them at each other after every move:
    var z := (rod.global_position - ram.global_position).normalized(); ram.global_basis = Basis(x, z.cross(x), z); the rod the other way round (x = the x axis of the machine's Cab or Body).
tools/blender/build.sh "site_machines.py [id ...]"   (writes only these; machines.json keeps the rest)"""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
from furniture_kit import _hang, _paint, ball, box as plain_box, dye, finish, look, made as join_parts, marker, mesh_of, mix, place, ring, rope, stick, turned  # noqa: E402,F401
from kart_cars import both, deeper, lugs, spun  # noqa: E402,F401
from shapes import reset  # noqa: E402

FOLDER = os.path.join(shapes.OUT, "site")
TAU = 2 * math.pi
YELLOW, ORANGE, BLUE, RED, GREEN = "#f9c02c", "#f27a24", "#2a86d6", "#e2352c", "#3fb04a"
DARK, RUBBER, BLACK, LEATHER = "#4b4d55", "#393a41", "#26272d", "#3d3f47"
GREY, STEEL, SILVER, LAMP, TAIL = "#8d9199", "#c3c9d2", "#dfe4ea", "#ffe9b0", "#e23b36"

MACHINES = {}


def made(name, parts, pivot=(0, 0, 0), to=None):
    if os.environ.get("PARTS"):  # which pieces are heavy
        print("model pieces of", name, sorted(((sum(len(p.vertices) - 2 for p in o.data.polygons), o.name) for o in parts), reverse=True)[:12])
    return join_parts(name, parts, pivot, to)


def machine(make):
    MACHINES[make.__name__] = make
    return make


# --- shapes ---

def crisp(o, sharp=62):
    """Flat faces stay flat, only the round edges catch the light."""
    o.data.use_auto_smooth, o.data.auto_smooth_angle = True, math.radians(sharp)
    m = o.modifiers.new("w", "WEIGHTED_NORMAL")
    m.keep_sharp, m.weight = True, 80
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier="w")
    return o


def box(at, size, color, bevel=0.03, turn=(0, 0, 0), segments=1, kind="soft"):
    return crisp(plain_box(at, size, color, kind, bevel, turn, segments))


def rounded(points, r=0.1, n=3):
    """The corners of an outline become round; a point may bring its own radius: (y, z, r)."""
    out = []
    for i, p in enumerate(points):
        a, b, c = (np.array(points[(i + k) % len(points)][:2], float) for k in (-1, 0, 1))
        far = p[2] if len(p) > 2 else r
        u, w = a - b, c - b
        lu, lw = np.linalg.norm(u), np.linalg.norm(w)
        d = min(far, lu * 0.48, lw * 0.48)
        if d < 0.005:
            out.append(tuple(b))
            continue
        s, e = b + u / lu * d, b + w / lw * d
        for k in range(n + 1):
            t = k / n
            out.append(tuple(s * (1 - t) ** 2 + 2 * b * t * (1 - t) + e * t * t))
    return out


def area(outline):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(outline, outline[1:] + outline[:1])) / 2


def shrink(outline, d):
    """The outline pushed inwards by d."""
    if area(outline) < 0:
        outline = outline[::-1]
    out = []
    for i in range(len(outline)):
        a, b, c = (np.array(outline[(i + k) % len(outline)][:2], float) for k in (-1, 0, 1))
        u, w = (b - a) / max(np.linalg.norm(b - a), 1e-9), (c - b) / max(np.linalg.norm(c - b), 1e-9)
        n = np.array((-u[1] - w[1], u[0] + w[0]))
        n /= max(np.linalg.norm(n), 1e-9)
        out.append(tuple(b + n * d / max(0.5, float(np.dot(n, (-u[1], u[0]))))))
    return out


def plate(outline, x0, x1, color, bevel=0.05, segments=1, kind="soft", narrow=None):
    """A shape seen from the side, (y, z), from x0 to x1. narrow(y, z) = how much thinner it is there (0..1)."""
    n = len(outline)
    m, h = (x0 + x1) / 2, (x1 - x0) / 2
    k = [1.0 if narrow is None else narrow(*p[:2]) for p in outline]
    v = [(m - h * q, p[0], p[1]) for p, q in zip(outline, k)] + [(m + h * q, p[0], p[1]) for p, q in zip(outline, k)]
    f = [list(range(n)), list(range(n, 2 * n))[::-1]] + [[i, i + n, (i + 1) % n + n, (i + 1) % n] for i in range(n)]
    if area(outline) > 0:
        f = [q[::-1] for q in f]
    o = mesh_of("plate", v, f, look(color, kind))
    if narrow is not None:  # the sides are no longer flat
        bpy.context.view_layer.objects.active = o
        o.modifiers.new("t", "TRIANGULATE").min_vertices = 5
        bpy.ops.object.modifier_apply(modifier="t")
    return crisp(finish(o, bevel, segments, None, 62))


def board(outline, z0, z1, color, bevel=0.03, segments=2):
    """A shape seen from above, (x, y), from z0 to z1."""
    o = plate([(p[0], p[1]) for p in outline], z0, z1, color, bevel, segments)
    o.data.transform(Matrix(((0, 1, 0, 0), (0, 0, 1, 0), (1, 0, 0, 0), (0, 0, 0, 1))))
    return o


def carve(o, tools, color=None):
    """Cuts the tools out of a body; the cut faces get the colour (or that of the tool)."""
    for tool in tools:
        mine = look(color) if color else tool.data.materials[0]
        if mine.name not in [m.name for m in o.data.materials]:
            o.data.materials.append(mine)
        names = [m.name for m in o.data.materials]
        tool.data.materials.clear()
        for m in o.data.materials:
            tool.data.materials.append(m)
        for p in tool.data.polygons:
            p.material_index = names.index(mine.name)
        m = o.modifiers.new("cut", "BOOLEAN")
        m.object, m.operation, m.solver = tool, "DIFFERENCE", "EXACT"
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier="cut")
        bpy.data.objects.remove(tool, do_unlink=True)
    for p in o.data.polygons:
        p.use_smooth = True
    return crisp(o, 50)


def frame(outline, x, color=DARK, thick=0.037, flat="x"):
    """A rubber edge round a window; flat = the axis it lies across: outline is (y, z) at this x, or (x, z) at this y."""
    pts = [(x, p[0], p[1]) if flat == "x" else (p[0], x, p[1]) for p in outline]
    return rope(pts, thick, color, around=4, steps=1, closed=True, up=(1, 0, 0) if flat == "x" else (0, 1, 0))


def pin(at, r, half, color, cap=None, around=9, plain=False):
    """A joint: a short round bar along x through the middle at."""
    if plain:
        return [place(spun([(-half, r * 0.85, color), (-half + 0.02, r, color), (half - 0.02, r, color), (half, r * 0.85, color)], around), at)]
    c = cap or deeper(color, 0.2)
    o = spun([(-half - 0.018, r * 0.45, c), (-half, r * 0.55, color), (-half, r * 0.90, color), (-half + 0.02, r, color), (half - 0.02, r, color), (half, r * 0.90, color), (half, r * 0.55, c), (half + 0.018, r * 0.45, c)], around)
    return [place(o, at)]


def bolt(at, r=0.03, color=GREY, side=(1, 0, 0)):
    s = [0.5 if abs(q) > 0.7 else 1.0 for q in side]
    return ball(at, (r * s[0], r * s[1], r * s[2]), color, around=5, rings=3)


def lamp(at, r=0.17, rim=DARK, deep=0.16, turn=0.0, back=True):
    """A big round friendly lamp that looks to the front."""
    out = [turned([(r * 0.45, -deep), (r * 0.9, -deep * 0.65), (r * 1.08, -0.02), (r * 1.10, 0.02), (r * 1.02, 0.045), (r * 0.88, 0.03)], (0, 0, 0), rim, around=12)]
    out.append(turned([(r * 0.90, 0.025), (r * 0.78, 0.06), (r * 0.45, 0.085), (r * 0.05, 0.095)], (0, 0, 0), LAMP, "glow", around=12, sharp=80))
    return [place(o, at, (math.pi / 2, 0, turn)) for o in out]


def slits(x, y, z, count, wide, step, side, color=BLACK, high=0.05, slant=0.0):
    """Openings for air on a side wall."""
    return [plate(rounded([(y, z - k * step), (y + wide, z - k * step + slant), (y + wide, z - k * step + slant + high), (y, z - k * step + high)], 0.025, 1), x - 0.012, x + 0.012, color, 0.0) for k in range(count)]


def chimney(at, high=0.5, r=0.085, color=DARK, way=1):
    """An exhaust pipe with a bent end; gives the parts and the place where the smoke comes out."""
    x, y, z = at
    parts = [turned([(r * 1.35, 0.0), (r * 1.45, 0.03), (r * 1.45, high * 0.45), (r * 1.2, high * 0.5), (r, high * 0.52)], at, color, around=12)]
    parts.append(rope([(x, y, z + high * 0.45), (x, y, z + high * 0.75), (x, y + way * 0.05, z + high * 0.92), (x, y + way * 0.16, z + high * 1.06)], [r, r, r, r * 1.05], color, around=10, steps=2, up=(1, 0, 0)))
    end = (x, y + way * 0.17, z + high * 1.07)
    parts.append(ball(end, (r * 0.8, r * 0.4, r * 0.8), BLACK, around=8, rings=4, rot=(-0.6 * way, 0, 0)))
    return parts, end


# --- the seat ---

def chair(x, y, z, wide=0.72, high=0.62):
    """A dark padded back behind the penguin."""
    parts = [box((x, y, z + 0.10 + high / 2), (wide, 0.13, high), LEATHER, 0.055, (-0.10, 0, 0))]
    parts.append(box((x, y - 0.045, z + 0.13 + high / 2), (wide * 0.62, 0.11, high * 0.76), deeper(LEATHER, 0.25), 0.045, (-0.10, 0, 0)))
    parts.append(box((x, y - 0.20, z + 0.05), (wide, 0.42, 0.10), LEATHER, 0.04))
    return parts


def steering(x, y, z, top=0.72, r=0.20):
    """The panel with the steering wheel in front of the penguin."""
    parts = [plate(rounded([(y - 0.13, z), (y + 0.06, z), (y + 0.02, z + top * 0.72), (y - 0.16, z + top * 0.80)], 0.04, 2), x - 0.13, x + 0.13, DARK, 0.03, 1)]
    at = np.array((x, y + 0.10, z + top))
    tilt = 0.85
    n = np.array((0, math.sin(tilt), math.cos(tilt)))
    wheel = [ring((0, 0, 0), r, 0.028, BLACK, count=14, around=5)] + [stick((0, 0, 0), (r * math.cos(a), r * math.sin(a), 0), 0.018, BLACK, around=4) for a in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6)]
    parts += [place(o, tuple(at), (-tilt, 0, 0)) for o in wheel]
    parts.append(stick(tuple(at), tuple(at - n * 0.24), 0.035, BLACK, around=6))
    return parts


# --- what drives ---

def crawler(track, main, spokes=False, rollers=4, upper=2, frame_color=None, road=0):
    """The wheels, the frame and the belt of both tracks. track = the numbers for machines.json; road = big wheels on the ground instead of a frame."""
    x, half, r, z, wide = (track[k] for k in ("x", "half", "r", "z", "wide"))
    trim = frame_color or main
    parts = []
    w = wide / 2
    around = 8

    def loop(q):
        pts = [(half + q * math.cos(a), z + q * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, around + 1)]
        return pts + [(-p[0], 2 * z - p[1]) for p in pts]
    for s in (-1, 1):
        out, inn = loop(r + 0.004), loop(r - 0.055)
        n = len(out)
        v = [(s * x + a, p[0], p[1]) for a, line in ((-w * 0.94, out), (w * 0.94, out), (w * 0.94, inn), (-w * 0.94, inn)) for p in line]
        f = [[k * n + i, k * n + (i + 1) % n, (k + 1) % 4 * n + (i + 1) % n, (k + 1) % 4 * n + i] for k in range(4) for i in range(n)]
        belt = mesh_of("belt", v, shapes._outwards(v, f), look(BLACK))
        belt.data.flip_normals()
        belt.data.use_auto_smooth, belt.data.auto_smooth_angle = True, math.radians(35)
        fix_loop(belt, s * x, z)
        parts.append(belt)
        q = r - 0.055
        for y in (-half, half):  # the big end wheels, their outside looks away from the machine
            prof = [(-w * 0.7, q, main), (w * 0.80, q, main), (w * 0.86, q * 0.93, main), (w * 0.86, q * 0.74, deeper(main, 0.3)), (w * 0.72, q * 0.66, deeper(main, 0.3)), (w * 0.72, q * 0.46, main), (w * 0.95, q * 0.42, main), (w * 0.98, q * 0.34, main)]
            o = spun(prof, 16)
            parts.append(place(o, (s * x, y, z), (0, 0, 0 if s > 0 else math.pi)))
            for k in range(0 if main == DARK else 6):  # nobody sees them on a dark wheel
                a = TAU * k / 6
                parts.append(bolt((s * (x + w * 0.98), y + q * 0.24 * math.cos(a), z + q * 0.24 * math.sin(a)), 0.026, deeper(main, 0.2)))
        if road:
            big = min(r * 0.66, (half - q) / road * 1.02)
            for k in range(road):
                y = (k - (road - 1) / 2) * 2 * (half - q * 0.96) / road
                parts.append(place(spun([(-w * 0.7, big, RUBBER), (w * 0.78, big, RUBBER), (w * 0.84, big * 0.86, RUBBER), (w * 0.84, big * 0.72, main), (w * 0.72, big * 0.60, deeper(main, 0.2)), (w * 0.72, big * 0.36, main), (w * 0.92, big * 0.30, main)], 14), (s * x, y, z - r + 0.055 + big), (0, 0, 0 if s > 0 else math.pi)))
            for k in range(2):
                parts.append(place(spun([(-w * 0.7, 0.12, main), (w * 0.72, 0.12, main), (w * 0.80, 0.09, deeper(main, 0.3)), (w * 0.90, 0.06, main)], 10), (s * x, (k - 0.5) * half * 0.9, z + r - 0.055 - 0.12), (0, 0, 0 if s > 0 else math.pi)))
            continue
        # the long frame between them
        h = r * 0.40
        side = rounded([(-half + q * 0.75, z - h * 1.35), (half - q * 1.12, z - h * 1.35), (half - q * 1.12, z + h * 1.05), (-half + q * 1.0, z + h * 1.05), (-half + q * 0.35, z + h * 0.6), (-half + q * 0.35, z - h * 0.5)], 0.06, 2)
        a, b = s * (x - w * 0.6), s * (x + w * 0.90)
        parts.append(plate(side, min(a, b), max(a, b), trim, 0.035))
        a, b = s * (x + w * 0.86), s * (x + w * 0.96)
        parts.append(plate(rounded([(-0.22, z - 0.07), (0.16, z - 0.07), (0.16, z + 0.07), (-0.22, z + 0.07)], 0.03, 2), min(a, b), max(a, b), deeper(trim, 0.12), 0.015, 1))
        for k in range(rollers):
            y = (-0.5 + (k + 0.5) / rollers) * (2 * half - q * 1.5)
            parts.append(place(spun([(-w * 0.7, 0.115, main), (w * 0.76, 0.115, main), (w * 0.84, 0.085, deeper(main, 0.3)), (w * 0.92, 0.05, main)], 8), (s * x, y, z - r + 0.05 + 0.115), (0, 0, 0 if s > 0 else math.pi)))
        for k in range(upper):
            y = (-0.5 + (k + 0.5) / upper) * half * 1.25
            parts.append(place(spun([(-w * 0.7, 0.095, main), (w * 0.76, 0.095, main), (w * 0.84, 0.07, deeper(main, 0.3)), (w * 0.92, 0.04, main)], 8), (s * x, y, z + r - 0.05 - 0.095), (0, 0, 0 if s > 0 else math.pi)))
    return parts


def fix_loop(o, x, z):
    """A ring of a belt: every face looks away from the middle of the material."""
    me = o.data
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()


def tyre(r, wide, rim=GREY, count=13, slant=0.10, bolts=8, high=0.045):
    """A thick wheel round the origin, its outside to +x."""
    w, q = wide / 2, r - high
    prof = [(-w * 0.97, q * 0.72, RUBBER), (-w * 0.6, q, RUBBER), (w * 0.6, q, RUBBER), (w * 0.86, q * 0.93, RUBBER), (w * 0.97, q * 0.78, RUBBER), (w * 0.97, q * 0.66, RUBBER),
            (w * 0.90, q * 0.62, rim), (w * 0.94, q * 0.57, rim), (w * 0.84, q * 0.50, deeper(rim, 0.35)), (w * 0.52, q * 0.45, rim), (w * 0.60, q * 0.24, rim), (w * 0.86, q * 0.21, rim), (w * 0.94, q * 0.15, rim)]
    parts = [spun(prof, 18), lugs(q, wide, count, "#43444c", high, slant, 0.62)]
    for k in range(bolts):
        a = TAU * k / bolts
        parts.append(bolt((w * 0.60, q * 0.345 * math.cos(a), q * 0.345 * math.sin(a)), 0.035, deeper(rim, 0.15)))
    return parts


def wheels(spots, model):
    """Hangs copies of one wheel: spots = {"FL": (x, y, z, scale), ...}; the right ones are turned round."""
    one = made("Wheel", model)
    for name, (x, y, z, k) in spots.items():
        o = bpy.data.objects.new("Wheel" + name, one.data)
        bpy.context.collection.objects.link(o)
        o.location = (x, y, z)
        o.rotation_euler = (0, 0, 0 if x > 0 else math.pi)
        o.scale = (k, k, k)
    bpy.data.objects.remove(one)


# --- rams ---

def ram(name, foot, end, below, above, color, r=0.085, at=(0.0,), share=(0.58, 0.64), eye=1.3):
    """A pipe on the part below and its rod on the part above, from foot to end = (x, y, z); at = the sideways places of a pair."""
    a, b = np.array(foot, float), np.array(end, float)
    long = float(np.linalg.norm(b - a))
    d = (b - a) / long
    turn = math.atan2(-d[2], -d[1])   # the way of the node: its -Y looks along d
    pipe, rod = [], []
    p, q = long * share[0], long * share[1]
    for x in at:
        pipe += pin((x, 0, 0), r * eye, r * 0.75, color, around=8, plain=True)
        pipe.append(place(turned([(r * 0.75, 0.02), (r, 0.10), (r, p - 0.12), (r * 1.16, p - 0.11), (r * 1.16, p - 0.02), (r * 0.9, p)], (0, 0, 0), color, around=12), (x, 0, 0), (math.pi / 2, 0, 0)))
        rod += pin((x, 0, 0), r * eye, r * 0.75, color, around=8, plain=True)
        rod.append(stick((x, 0, 0), (x, -q, 0), r * 0.55, STEEL, around=8))
    for title, parts, spot, to, way in (("Ram" + name, pipe, foot, below, turn), ("Rod" + name, rod, end, above, turn + math.pi)):
        o = made(title, parts)
        o.location, o.rotation_euler = spot, (way, 0, 0)
        _hang(o, to)


# --- the family of the excavator ---

TRACK = {"x": 1.02, "half": 1.46, "r": 0.41, "z": 0.50, "y": 0.0, "wide": 0.62}
SIDE = -0.33      # the middle of the boom, to the right of the cabin
FOOT = (-1.02, 1.74)
ROOF = 3.22


def chassis(main=DARK):
    """Tracks and what is between them; the upper part turns on it."""
    parts = crawler(TRACK, main)
    parts.append(board(rounded([(-0.42, -0.95), (0.42, -0.95), (0.42, 0.95), (-0.42, 0.95)], 0.2, 3), 0.42, 0.84, main, 0.07))
    for y in (-0.72, 0.72):
        parts.append(plate(rounded([(y - 0.2, 0.42), (y + 0.2, 0.42), (y + 0.16, 0.74), (y - 0.16, 0.74)], 0.06, 2), -0.86, 0.86, main, 0.05))
    parts.append(turned([(0.66, 0.80), (0.72, 0.84), (0.72, 0.94), (0.60, 0.97), (0.60, 1.14)], (0, 0, 0), DARK, around=24))
    made("Body", parts)


def upper(main, lamps=False, boom=True):
    """Everything that turns: the cabin on the left, the engine behind, the foot of the boom."""
    dark, inside = deeper(main, 0.22), deeper(main, 0.42)
    body = bpy.data.objects["Body"]
    x0, x1 = -0.02, 1.27
    # the cabin: a round shell with big openings
    shape = rounded([(-1.08, 1.12, 0.10), (-1.13, 1.55, 0.3), (-0.93, 2.75, 0.5), (-0.72, ROOF, 0.34), (-0.02, ROOF, 0.2), (0.46, 3.00, 0.2), (0.66, 2.75, 0.2), (0.92, 2.10, 0.12), (0.98, 1.12, 0.05)], n=3)
    shell = plate(shape, x0, x1, main, 0.13, 2)
    room = plate(rounded([(-0.98, 1.30, 0.08), (-1.03, 1.55, 0.3), (-0.84, 2.70, 0.4), (-0.64, ROOF - 0.12, 0.25), (-0.05, ROOF - 0.12, 0.1), (0.40, 2.92, 0.1), (0.58, 2.72), (0.84, 2.05), (0.88, 1.30, 0.05)], n=3), x0 + 0.075, x1 - 0.075, inside, 0.06, 1)
    door = rounded([(-0.94, 1.50, 0.14), (-0.92, 1.95, 0.4), (-0.77, 2.72, 0.35), (-0.60, 3.02, 0.22), (-0.06, 3.02, 0.2), (0.38, 2.86, 0.14), (0.50, 2.66, 0.2), (0.70, 2.12, 0.10), (0.36, 2.00, 0.25), (-0.02, 1.50, 0.25)], n=2)
    wind = rounded([(x0 + 0.13, 1.46), (x1 - 0.13, 1.46), (x1 - 0.17, 2.98), (x0 + 0.17, 2.98)], 0.17, 4)
    glass = plate(wind, -1.6, -0.45, main, 0.0)
    glass.data.transform(Matrix(((0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))))
    glass.data.flip_normals()
    # behind and above the penguin: open up to the roof
    rear = plate(rounded([(-0.04, 3.7), (-0.04, 3.0, 0.02), (0.36, 2.8, 0.12), (0.58, 2.12, 0.12), (1.4, 2.12), (1.4, 3.7)], 0.0, 3), x0 + 0.10, x1 - 0.10, main, 0.0)
    parts = [carve(shell, [room, plate(door, -0.6, 2.0, main, 0.0), glass, rear])]
    parts.append(frame(door, x1 + 0.004))
    front = lambda z: float(np.interp(z, (1.12, 1.3, 1.6, 2.0, 2.6, 2.8, 2.95, 3.05), (-1.09, -1.10, -1.105, -1.05, -0.945, -0.90, -0.845, -0.79)))  # noqa: E731
    parts.append(rope([(p[0], front(p[1]) - 0.012, p[1]) for p in wind], 0.034, DARK, around=5, steps=1, closed=True, up=(0, 1, 0)))
    parts.append(box((x1 - 0.045, 0.24, 2.46), (0.05, 0.085, 0.92), DARK, 0.015))
    parts.append(plate([(0.02, 1.30), (0.045, 1.30), (0.045, 1.46), (0.02, 1.46)], x1 - 0.01, x1 + 0.006, dark, 0.0))
    parts.append(box((x1 + 0.01, 0.10, 1.70), (0.035, 0.05, 0.12), dark, 0.012, segments=1))
    parts += slits(x1, 0.38, 1.80, 4, 0.24, 0.10, 1, dark, 0.045)
    parts += chair(0.63, 0.60, 1.30)
    parts += steering(0.63, -0.74, 1.30)
    # the engine behind
    hood = plate(rounded([(0.90, 1.12, 0.04), (0.90, 2.12, 0.06), (1.05, 2.20, 0.1), (2.22, 2.17, 0.30), (2.40, 1.95, 0.2), (2.40, 1.12, 0.05)], n=4), -1.26, 1.27, main, 0.12, 2)
    parts.append(hood)
    parts.append(plate(rounded([(1.86, 1.10), (2.46, 1.10), (2.46, 1.36), (1.86, 1.36)], 0.07, 3), -1.28, 1.29, DARK, 0.06, 1))
    for s in (-1, 1):
        side = 1.27 if s > 0 else -1.26
        parts += slits(side, 1.22, 1.93, 3, 0.58, 0.125, s, BLACK, 0.06)
        parts.append(plate([(1.10, 1.14), (1.12, 1.14), (1.12, 2.10), (1.10, 2.10)], side - 0.01, side + 0.004, dark, 0.0))
        parts.append(box((s * 1.02, 2.40, 1.70), (0.20, 0.06, 0.14), TAIL, 0.025))
    parts.append(plate(rounded([(1.22, 2.12), (1.28, 2.31, 0.06), (1.95, 2.31, 0.06), (2.02, 2.12)], n=2), 0.15, 0.95, DARK, 0.05))
    pipe, end = chimney((0.62, 1.60, 2.28), 0.50)
    parts += pipe
    # on the right: a low round box, between it and the cabin the foot of the boom
    parts.append(plate(rounded([(-0.92, 1.12, 0.05), (-1.02, 1.60, 0.3), (-0.72, 1.92, 0.3), (1.0, 2.02, 0.05), (1.0, 1.12, 0.02)], n=4), -1.26, -0.62, main, 0.11, 2))
    parts.append(plate(rounded([(-1.00, 1.12, 0.05), (-0.98, 1.34, 0.05), (0.2, 1.42), (0.95, 1.9), (0.95, 1.12)], 0.05, 2), -0.66, 0.05, dark, 0.03, 1))
    if boom:
        for s in (-1, 1):
            parts.append(plate(rounded([(-0.70, 1.14), (-1.36, 1.14, 0.10), (-1.44, 1.42, 0.12), (-1.22, 1.66, 0.1), (FOOT[0] - 0.16, FOOT[1] + 0.10, 0.14), (FOOT[0] + 0.15, FOOT[1] + 0.16, 0.14), (-0.66, 1.42)], n=3), SIDE + s * 0.285 - 0.045, SIDE + s * 0.285 + 0.045, main, 0.03))
        parts += pin((SIDE, *FOOT), 0.13, 0.36, main, GREY)
    if lamps:
        parts += lamp((1.02, -1.13, 1.42), 0.15)
        parts += lamp((-0.95, -1.02, 1.58), 0.15)
    cab = made("Cab", parts, (0, 0, 1.0), body)
    marker("Seat", (0.63, 0.02, 1.32), 0.0, cab)
    marker("Exhaust", end, 0.0, cab)
    return cab


ELBOW, WRIST = (-3.34, 3.70), (-3.80, 1.88)


def arm(main, cab):
    """The two long parts with their rams. Gives (boom, arm)."""
    dark = deeper(main, 0.10)
    line = rounded([(FOOT[0] + 0.02, FOOT[1] - 0.18, 0.12), (FOOT[0] + 0.20, FOOT[1], 0.16), (-0.80, 2.55, 0.5), (-1.10, 3.30, 0.5), (-1.62, 3.80, 0.35), (-3.30, 3.91, 0.10), (-3.55, 3.76, 0.15), (-3.46, 3.55, 0.12),
                    (-2.02, 3.22, 0.4), (-1.52, 2.86, 0.4), (-1.36, 2.30, 0.4), (FOOT[0] - 0.18, FOOT[1] - 0.04, 0.12)], n=2)
    w = 0.20
    parts = [plate(line, SIDE - w, SIDE + w, main, 0.045, 2)]
    inner = rounded([(-1.02, 2.10), (-0.98, 2.50, 0.4), (-1.24, 3.22, 0.4), (-1.70, 3.64, 0.3), (-3.02, 3.74), (-3.02, 3.62), (-1.98, 3.38, 0.4), (-1.40, 2.96, 0.4), (-1.20, 2.40, 0.3), (-1.14, 2.10)], 0.08, 1)
    parts.append(plate(inner, SIDE - w - 0.016, SIDE + w + 0.016, dark, 0.014, 1))
    parts += pin((SIDE, *ELBOW), 0.17, w + 0.085, main, GREY)
    hold = (-1.52, 3.12)
    parts += pin((SIDE, *hold), 0.10, w + 0.22, GREY)
    top = (-1.58, 3.93)
    for s in (-1, 1):
        parts.append(plate(rounded([(-1.86, 3.72), (-1.34, 3.55), (-1.42, 3.92, 0.12), (top[0] - 0.02, 4.06, 0.12), (-1.76, 3.94, 0.1)], 0.06, 3), SIDE + s * 0.135 - 0.035, SIDE + s * 0.135 + 0.035, main, 0.02, 1))
    boom = made("Boom", parts, (SIDE, *FOOT), cab)
    head = (-3.47, 4.27)
    line = rounded([(-3.50, 4.44, 0.12), (-3.30, 4.36, 0.12), (-3.02, 3.72, 0.3), (-3.08, 3.30, 0.3), (WRIST[0] + 0.17, WRIST[1], 0.12), (WRIST[0], WRIST[1] - 0.16, 0.12), (WRIST[0] - 0.17, WRIST[1] + 0.02, 0.12), (-3.90, 3.62, 0.3), (-3.66, 4.30, 0.12)], n=2)
    v = 0.155
    parts = [plate(line, SIDE - v, SIDE + v, main, 0.04, 2)]
    parts.append(plate(rounded([(-3.47, 3.98), (-3.22, 3.44), (-3.66, 2.26), (-3.76, 2.26), (-3.78, 3.55)], 0.10, 2), SIDE - v - 0.014, SIDE + v + 0.014, dark, 0.012, 1))
    parts += pin((SIDE, *head), 0.105, v + 0.03, main, GREY) + pin((SIDE, *WRIST), 0.13, v + 0.05, main, GREY)
    hip = (-4.06, 3.62)
    for s in (-1, 1):
        parts.append(plate(rounded([(-3.80, 3.80), (-3.80, 3.40), (hip[0] - 0.02, hip[1] - 0.14, 0.12), (hip[0] - 0.13, hip[1] + 0.04, 0.12), (hip[0], hip[1] + 0.14, 0.1)], 0.06, 3), SIDE + s * 0.115 - 0.03, SIDE + s * 0.115 + 0.03, main, 0.015, 1))
    fore = made("Arm", parts, (SIDE, *ELBOW), boom)
    ram("Boom", (SIDE, -1.27, 1.36), (SIDE, *hold), cab, boom, main, 0.085, (-0.36, 0.36))
    ram("Arm", (SIDE, *top), (SIDE, *head), boom, fore, main, 0.085)
    return boom, fore, (SIDE, *hip)


def lengths(tool, tip):
    d = lambda a, b: round(math.dist(a, b), 3)  # noqa: E731
    return {"boom": d(FOOT, ELBOW), "arm": d(ELBOW, WRIST), "tool": d(WRIST, tip), "rams": ["Boom", "Arm", tool]}


def lug(main, at, half=0.10, thick=0.03, wrist=WRIST):
    """Two ears from the wrist to the pin of the ram."""
    parts = []
    y, z = wrist
    d = np.array(at) - np.array(wrist)
    d /= np.linalg.norm(d)
    n = np.array((-d[1], d[0])) * 0.115
    a, b = np.array(wrist) - d * 0.12, np.array(at) + d * 0.11
    line = rounded([tuple(a + n), tuple(a - n), tuple(b - n), tuple(b + n)], 0.10, 3)
    for s in (-1, 1):
        parts.append(plate(line, SIDE + s * half - thick, SIDE + s * half + thick, main, 0.015, 1))
    return parts


@machine
def excavator():
    main = YELLOW
    chassis()
    cab = upper(main)
    boom, fore, hip = arm(main, cab)
    # the bucket: a round shell open to the cabin, with teeth
    w = 0.60
    skin = rounded([(-3.46, 1.72, 0.05), (-4.02, 1.74, 0.10), (-4.42, 1.52, 0.25), (-4.46, 1.02, 0.35), (-4.05, 0.74, 0.3), (-3.05, 0.78, 0.02), (-3.00, 0.86, 0.02)], n=4)
    hollow = rounded([(-3.30, 1.66, 0.02), (-3.96, 1.64, 0.10), (-4.32, 1.46, 0.25), (-4.36, 1.06, 0.30), (-4.02, 0.83, 0.3), (-2.80, 0.88, 0.02)], n=4)
    parts = [carve(plate(skin, SIDE - w, SIDE + w, main, 0.035), [plate(hollow, SIDE - w + 0.065, SIDE + w - 0.065, deeper(main, 0.30), 0.0)])]
    parts.append(box((SIDE, -3.02, 0.80), (w * 2 + 0.03, 0.24, 0.085), main, 0.02))
    for k in range(5):
        x = SIDE + (k - 2) * w * 0.44
        parts.append(plate([(-3.06, 0.86), (-3.06, 0.74), (-2.74, 0.775), (-2.74, 0.805)], x - 0.075, x + 0.075, STEEL, 0.0, 1, narrow=lambda y, z: 0.7 if y > -2.9 else 1.0))
    for s in (-1, 1):
        parts.append(plate(rounded([(-3.48, 1.66), (-3.60, 1.70), (-3.16, 0.86), (-3.04, 0.88)], 0.03, 2), SIDE + s * w - 0.03, SIDE + s * w + 0.03, main, 0.015, 1))
        parts.append(plate(rounded([(-3.62, 1.66), (-4.06, 1.66), (-4.00, 1.84), (-3.88, 2.00, 0.12), (-3.72, 2.00, 0.12)], 0.05, 3), SIDE + s * 0.235 - 0.035, SIDE + s * 0.235 + 0.035, main, 0.02, 1))
    pull = (-4.24, 1.96)
    parts += lug(main, pull, 0.235) + pin((SIDE, *pull), 0.09, 0.28, main, GREY) + pin((SIDE, *WRIST), 0.10, 0.29, main, GREY)
    parts.append(box((SIDE, -4.12, 1.74), (0.40, 0.22, 0.14), main, 0.04))
    bucket = made("Bucket", parts, (SIDE, *WRIST), fore)
    ram("Bucket", hip, (SIDE, *pull), fore, bucket, main, 0.075)
    tip = (-2.74, 0.79)
    marker("Tip", (SIDE, *tip), 0.0, bucket)
    return {"tracks": TRACK, **lengths("Bucket", tip)}


def slats(x, y, z, count, wide, step, color=GREY, thick=0.05):
    """Bars of a grille that looks to the front; x, z = its middle."""
    return [box((x, y, z + (k - (count - 1) / 2) * step), (wide, 0.05, thick), color, 0.014) for k in range(count)]


def facing(outline, y0, y1, color, bevel=0.03, segments=1):
    """A shape seen from the front, (x, z), from y0 to y1."""
    o = plate(outline, y0, y1, color, bevel, segments)
    o.data.transform(Matrix(((0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))))
    o.data.flip_normals()
    return o


def middle_rect(w, z0, z1, r=0.1, n=3, x=0.0):
    return rounded([(x - w, z0), (x + w, z0), (x + w, z1), (x - w, z1)], r, n)


def post_cabin(main, y=0.0, w=0.74):
    """Four posts and a flat roof with a brim, for dozer and roller; the penguin stands at (0, y + 0.36, 1.38)."""
    inside = deeper(main, 0.42)
    m = lambda *points: [(p[0] + y, *p[1:]) for p in points]  # noqa: E731
    shell = plate(rounded(m((-0.34, 1.24, 0.12), (-0.12, 3.12, 0.12), (0.50, 3.12, 0.12), (1.10, 2.10, 0.15), (1.14, 1.24, 0.12)), n=2), -w, w, main, 0.05, 2)
    room = plate(m((-0.22, 1.36), (-0.04, 3.06), (0.40, 3.06), (1.0, 2.08), (1.03, 1.36)), -w + 0.09, w - 0.09, inside, 0.0)
    side = rounded(m((-0.16, 1.48), (0.00, 2.99), (0.38, 2.99), (0.90, 2.14, 0.14), (0.36, 1.90, 0.15), (0.24, 1.48, 0.1)), 0.10, 3)
    rear = plate(m((0.23, 3.6), (0.34, 2.93), (0.88, 2.12), (2.0, 2.12), (2.0, 3.6)), -w + 0.11, w - 0.11, main, 0.0)
    parts = [carve(shell, [room, plate(side, -2, 2, main, 0.0), facing(middle_rect(w - 0.12, 2.06, 2.98, 0.10), y - 1.0, y + 0.1, main, 0.0), rear])]
    parts.append(plate(rounded(m((-0.36, 3.06), (0.52, 3.06), (0.52, 3.24), (-0.32, 3.26)), 0.06, 3), -w - 0.09, w + 0.09, main, 0.07, 2))
    parts += chair(0, y + 0.90, 1.36, 0.8)
    parts += steering(0, y - 0.04, 1.36, 0.80)
    return parts


@machine
def dozer():
    main = ORANGE
    dark = deeper(main, 0.20)
    track = {"x": 0.98, "half": 1.42, "r": 0.47, "z": 0.56, "y": 0.0, "wide": 0.56}
    parts = crawler(track, main)
    parts.append(plate(rounded([(-1.75, 0.45), (1.75, 0.45), (1.85, 1.24), (-1.9, 1.24)], 0.12, 3), -0.66, 0.66, dark, 0.05))
    # the nose with its grille
    parts.append(plate(rounded([(-1.98, 0.80, 0.08), (-2.02, 1.95, 0.22), (-1.75, 2.10, 0.25), (-0.15, 2.22, 0.02), (-0.15, 0.95, 0.02)], n=4), -0.56, 0.56, main, 0.13, 3))
    parts.append(facing(middle_rect(0.42, 0.95, 1.86, 0.12), -2.075, -1.97, DARK, 0.035))
    parts.append(facing(middle_rect(0.34, 1.03, 1.78, 0.07), -2.082, -2.0, BLACK, 0.0))
    parts += slats(0, -2.075, 1.405, 6, 0.70, 0.12, "#73767f")
    for s in (-1, 1):
        for k in range(5):
            y = -1.28 + k * 0.14
            parts.append(plate(rounded([(y, 1.38), (y + 0.065, 1.38), (y + 0.065, 1.82), (y, 1.82)], 0.03, 2), s * 0.56 - 0.012, s * 0.56 + 0.012, BLACK, 0.0))
        parts.append(stick((s * 0.45, -1.80, 1.98), (s * 0.66, -1.84, 2.20), 0.05, DARK, around=6))
        parts += lamp((s * 0.68, -1.90, 2.26), 0.185, GREY, 0.20)
        parts.append(plate(rounded([(-1.62, 1.66), (-1.24, 1.66), (-1.24, 1.98), (-1.62, 1.98)], 0.12, 3), s * 0.60 - 0.05, s * 0.60 + 0.05, main, 0.02))
        parts += pin((s * 0.72, -1.43, 1.84), 0.08, 0.10, GREY)
        parts += pin((s * 1.36, 0.14, 0.56), 0.13, 0.10, main, GREY)
        parts.append(stick((s * 1.1, 0.14, 0.56), (s * 1.30, 0.14, 0.56), 0.09, dark, around=8))
        # the step along the cabin and the round box beside the seat
        parts.append(plate(rounded([(-0.30, 1.22), (2.0, 1.22), (2.0, 1.34), (-0.30, 1.34)], 0.05, 2), min(s * 0.5, s * 1.20), max(s * 0.5, s * 1.20), main, 0.03))
        parts.append(plate(rounded([(0.36, 1.30, 0.03), (0.36, 1.64, 0.1), (0.58, 1.98, 0.12), (1.25, 2.04, 0.02), (1.25, 1.30, 0.02)], n=3), min(s * 0.70, s * 1.04), max(s * 0.70, s * 1.04), main, 0.08, 2))
    pipe, end = chimney((0, -0.95, 2.12), 0.72, 0.095)
    parts += pipe
    parts += post_cabin(main)
    # behind
    parts.append(plate(rounded([(1.0, 1.30, 0.02), (1.0, 2.06, 0.02), (1.74, 2.06, 0.14), (2.0, 1.76, 0.14), (2.0, 1.30, 0.05)], n=3), -1.04, 1.04, main, 0.10, 2))
    parts.append(facing(middle_rect(0.42, 1.42, 1.72, 0.06, 2), 1.95, 2.012, DARK, 0.015))
    parts += slats(0, 2.0, 1.57, 3, 0.76, 0.10, "#73767f", 0.04)
    for s in (-1, 1):
        parts.append(box((s * 0.78, 2.0, 1.56), (0.20, 0.06, 0.16), TAIL, 0.03))
    parts.append(box((0, 1.86, 0.95), (0.95, 0.30, 0.42), dark, 0.07))
    body = made("Body", parts)
    marker("Seat", (0, 0.36, 1.38), 0.0, body)
    marker("Exhaust", end, 0.0, body)
    # the blade with its arms
    w = 1.50
    curve = [(-3.14, 1.52), (-3.04, 1.30), (-3.01, 1.05), (-3.05, 0.78), (-3.16, 0.52), (-3.34, 0.26), (-3.66, 0.02), (-3.56, 0.0), (-3.16, 0.22), (-2.95, 0.50), (-2.85, 0.80), (-2.82, 1.10), (-2.86, 1.40), (-2.94, 1.55)]
    parts = [plate(curve, -w, w, main, 0.0)]
    parts.append(plate(rounded([(-3.20, 1.50), (-2.84, 1.50), (-2.84, 1.62), (-3.18, 1.64)], 0.05, 2), -w - 0.03, w + 0.03, main, 0.03))
    parts.append(plate([(-3.70, 0.0), (-3.62, 0.0), (-3.33, 0.23), (-3.375, 0.275)], -w, w, dark, 0.012))
    for k in range(6):
        parts.append(ball(((k - 2.5) * 0.48, -3.50, 0.17), 0.045, main, around=6, rings=4))
    cheek = rounded([(-3.24, 1.62, 0.06), (-2.86, 1.62, 0.06), (-2.76, 1.15, 0.3), (-2.80, 0.72, 0.3), (-3.10, 0.18, 0.2), (-3.50, -0.01, 0.05), (-3.74, 0.0, 0.03), (-3.40, 0.52, 0.3), (-3.22, 1.05, 0.3)], n=3)
    for s in (-1, 1):
        parts.append(plate(cheek, s * w - 0.045, s * w + 0.045, main, 0.03))
        bar = rounded([(0.28, 0.44), (0.28, 0.70), (-0.6, 0.66), (-2.90, 0.58), (-2.90, 0.34), (-0.6, 0.42)], 0.10, 3)
        parts.append(plate(bar, s * 1.385 - 0.06, s * 1.385 + 0.06, main, 0.03))
        parts += pin((s * 1.40, 0.14, 0.56), 0.10, 0.09, GREY)
        parts.append(stick((s * 1.38, -2.05, 0.56), (s * 1.30, -2.88, 1.02), 0.065, main, around=8))
        for y, z in ((-2.05, 0.54), (-2.84, 1.02)):
            parts += pin((s * 1.36, y, z), 0.105, 0.11, main, GREY)
        parts.append(plate(rounded([(-3.0, 1.22), (-3.0, 0.88), (-2.70, 0.94, 0.12), (-2.70, 1.16, 0.12)], 0.04, 3), s * 0.72 - 0.09, s * 0.72 + 0.09, main, 0.025))
    parts.append(plate(rounded([(-2.86, 0.62), (-2.86, 0.36), (-2.66, 0.38), (-2.66, 0.60)], 0.05, 2), -1.40, 1.40, dark, 0.03))
    blade = made("Blade", parts, (0, 0.14, 0.56), body)
    ram("Blade", (0, -1.43, 1.84), (0, -2.74, 1.05), body, blade, main, 0.085, (-0.72, 0.72))
    marker("Tip", (0, -3.68, 0.02), 0.0, blade)
    return {"tracks": track, "rams": ["Blade"]}


# --- lorries: truck and mixer ---

LORRY = {"F": (0.98, -1.50), "M": (0.98, 0.50), "B": (0.98, 1.66)}
ROUND = 0.56


def arch(y, z, r0, r1, a0=0.0, a1=180.0, n=8):
    """A bow over a wheel; angles from the back over the top to the front."""
    way = [math.radians(a0 + (a1 - a0) * k / n) for k in range(n + 1)]
    return [(y + r1 * math.cos(a), z + r1 * math.sin(a)) for a in way] + [(y + r0 * math.cos(a), z + r0 * math.sin(a)) for a in way[::-1]]


def lorry(main):
    """The front of a lorry, its frame and its tank: the parts of the body."""
    dark, inside = deeper(main, 0.20), deeper(main, 0.42)
    y, z = LORRY["F"][1], ROUND
    w = 1.10
    # the cabin; the wheels need room in it
    shape = rounded([(-1.76, 1.0, 0.05), (-1.76, 1.90, 0.12), (-1.54, 2.86, 0.4), (-1.36, 3.12, 0.28), (-0.88, 3.12, 0.2), (-0.52, 2.86, 0.2), (-0.30, 2.05, 0.12), (-0.28, 0.80, 0.06), (-1.0, 0.80, 0.02)], n=3)
    shell = plate(shape, -w, w, main, 0.12, 2)
    room = plate(rounded([(-1.64, 1.28), (-1.64, 1.88, 0.1), (-1.44, 2.80, 0.3), (-1.30, 3.01, 0.15), (-0.92, 3.01, 0.1), (-0.60, 2.80, 0.1), (-0.40, 2.02), (-0.40, 1.28)], n=2), -w + 0.08, w - 0.08, inside, 0.0)
    door = rounded([(-1.52, 1.74, 0.12), (-1.50, 2.00, 0.2), (-1.34, 2.78, 0.2), (-1.22, 2.92, 0.12), (-0.94, 2.92, 0.14), (-0.66, 2.74, 0.15), (-0.48, 2.04, 0.12), (-0.62, 1.74, 0.16)], n=2)
    wind = middle_rect(w - 0.15, 2.00, 2.90, 0.15, 3)
    rear = plate(rounded([(-0.88, 3.7), (-0.88, 2.9, 0.02), (-0.66, 2.70, 0.1), (-0.52, 2.06, 0.08), (0.4, 2.06), (0.4, 3.7)], n=2), -w + 0.11, w - 0.11, main, 0.0)
    parts = [carve(shell, [room, plate(door, -2, 2, main, 0.0), facing(wind, -2.4, -1.30, main, 0.0), rear])]
    for s in (-1, 1):
        parts.append(frame(door, s * (w + 0.002), dark, 0.028))
        for a, b in (((-0.40, 0.95), (-0.40, 1.98)), ((-0.86, 0.95), (-0.40, 0.95))):
            parts.append(stick((s * (w + 0.001), *a), (s * (w + 0.001), *b), 0.012, dark, around=4))
        parts.append(box((s * (w + 0.015), -0.62, 1.55), (0.05, 0.20, 0.055), GREY, 0.02))
        # the wing over the front wheel with the lamp
        bow = arch(y, z, 0.655, 0.84, -8, 152, 8)
        parts.append(plate(bow, min(s * 0.74, s * 1.23), max(s * 0.74, s * 1.23), main, 0.075, 2))
        parts.append(plate(rounded([(-2.32, 0.86, 0.05), (-2.33, 1.36, 0.25), (-2.02, 1.62, 0.3), (-1.60, 1.62), (-1.60, 1.22), (-2.12, 0.86)], n=3), min(s * 0.60, s * 1.10), max(s * 0.60, s * 1.10), main, 0.08, 2))
        parts += lamp((s * 0.90, -2.315, 1.18), 0.185, STEEL, 0.12)
        # mirrors on short arms
        parts.append(stick((s * (w - 0.02), -1.50, 2.12), (s * (w + 0.19), -1.62, 2.20), 0.025, DARK, around=5))
        parts.append(box((s * (w + 0.20), -1.63, 2.30), (0.15, 0.09, 0.36), DARK, 0.045))
        # the steel tank and the steps
        tank = turned([(0.20, -0.31), (0.245, -0.28), (0.245, -0.12), (0.265, -0.11), (0.265, -0.07), (0.245, -0.06), (0.245, 0.09), (0.265, 0.10), (0.265, 0.14), (0.245, 0.15), (0.245, 0.28), (0.20, 0.31)], (0, 0, 0), GREY, around=14)
        parts.append(place(tank, (s * 0.90, -0.46, 0.72), (math.pi / 2, 0, 0)))
        parts.append(box((s * 0.56, 0.05, 0.75), (0.16, 4.45, 0.24), DARK, 0.03))
        parts.append(box((s * 0.52, 2.30, 0.76), (0.26, 0.06, 0.13), TAIL, 0.03))
        for q in ("F", "M", "B"):
            parts.append(stick((0, LORRY[q][1], ROUND), (s * 0.95, LORRY[q][1], ROUND), 0.10, DARK, around=8))
    parts.append(box((0, 2.22, 0.76), (1.75, 0.13, 0.22), DARK, 0.04))
    parts.append(box((0, -1.35, 0.92), (1.35, 1.5, 0.44), DARK, 0.05))
    parts.append(plate(rounded([(-2.36, 0.84, 0.05), (-2.38, 1.52, 0.25), (-2.16, 1.80, 0.3), (-1.60, 1.99, 0.02), (-1.60, 0.84, 0.02)], n=4), -0.72, 0.72, main, 0.13, 3))
    parts.append(facing(middle_rect(0.58, 0.93, 1.54, 0.13), -2.435, -2.34, STEEL, 0.035))
    parts.append(facing(middle_rect(0.50, 1.00, 1.47, 0.08), -2.442, -2.36, DARK, 0.0))
    parts += slats(0, -2.435, 1.235, 4, 1.0, 0.125, STEEL, 0.05)
    parts.append(board(rounded([(-1.24, -1.98, 0.05), (-1.24, -2.30, 0.15), (-0.8, -2.56, 0.2), (0.8, -2.56, 0.2), (1.24, -2.30, 0.15), (1.24, -1.98, 0.05), (1.08, -1.98), (1.0, -2.24, 0.1), (-1.0, -2.24, 0.1), (-1.08, -1.98)], n=3), 0.50, 0.84, "#9a9ea8", 0.06, 2))
    parts += chair(0, -0.52, 1.28, 0.8, 0.60)
    parts += steering(0, -1.52, 1.28, 0.70)
    pipe, end = chimney((-0.96, -0.20, 0.95), 1.50, 0.06, GREY)
    parts += pipe
    return parts, end


def lorry_wheels(rim=GREY):
    spots = {}
    for q, (x, y) in LORRY.items():
        for side, s in (("L", 1), ("R", -1)):
            spots[q + side] = (s * x, y, ROUND, 1.0)
    wheels(spots, tyre(ROUND, 0.46, rim))
    return {"F": ROUND, "M": ROUND, "B": ROUND}


@machine
def truck():
    main = BLUE
    dark = deeper(main, 0.20)
    parts, end = lorry(main)
    for s in (-1, 1):
        parts.append(plate(rounded([(1.86, 0.80), (2.20, 0.80), (2.14, 1.16, 0.1), (1.96, 1.16, 0.1)], 0.05, 3), s * 0.56 - 0.07, s * 0.56 + 0.07, DARK, 0.02))
    body = made("Body", parts)
    marker("Seat", (0, -0.98, 1.30), 0.0, body)
    marker("Exhaust", end, 0.0, body)
    # the bed: low walls, so that the penguin is seen over them
    w, top = 1.22, 2.24
    skin = rounded([(-0.02, 1.18, 0.06), (-0.08, top, 0.03), (2.18, top, 0.03), (2.66, 1.86, 0.06), (2.04, 1.18, 0.10)], n=2)
    hollow = [(0.09, 1.30), (0.05, 3.2), (3.4, 3.2), (2.78, 2.08), (2.57, 1.88), (2.00, 1.30)]
    bed = carve(plate(skin, -w, w, main, 0.045, 2), [plate(hollow, -w + 0.09, w - 0.09, deeper(main, 0.16), 0.0)])
    parts = [bed]
    for s in (-1, 1):
        rail = rounded([(-0.16, top - 0.13), (-0.16, top + 0.04), (2.20, top + 0.04), (2.72, 1.90, 0.06), (2.64, 1.80, 0.04), (2.14, top - 0.13)], 0.05, 2)
        parts.append(plate(rail, s * w - 0.075, s * w + 0.075, main, 0.035))
        for y in (0.04, 0.50, 0.96, 1.42, 1.88):
            parts.append(plate([(y, 1.20), (y + 0.14, 1.20), (y + 0.10, top - 0.08), (y - 0.04, top - 0.08)], min(s * (w - 0.02), s * (w + 0.05)), max(s * (w - 0.02), s * (w + 0.05)), main, 0.02))
        parts.append(plate(rounded([(-0.03, 1.17), (2.04, 1.17), (2.12, 1.29), (-0.03, 1.29)], 0.04, 2), min(s * (w - 0.04), s * (w + 0.055)), max(s * (w - 0.04), s * (w + 0.055)), main, 0.025))
        parts.append(box((s * 0.56, 0.95, 1.10), (0.16, 1.9, 0.18), dark, 0.03))
        parts.append(place(box((0, 0, 0), (0.10, 0.10, 1.02), main, 0.03), (s * 0.45, 2.31, 1.50), (-0.735, 0, 0)))
    parts.append(plate(rounded([(-0.10, top - 0.14), (0.06, top - 0.14), (0.06, top + 0.06), (-0.10, top + 0.08)], 0.05, 2), -w - 0.07, w + 0.07, main, 0.04))
    parts += pin((0, 2.05, 1.06), 0.10, 0.66, GREY)
    bed = made("Bed", parts, (0, 2.05, 1.06), body)
    marker("Load", (0, 0.95, 1.31), 0.0, bed)
    return {"wheels": lorry_wheels()}


# --- the crane ---

@machine
def crane():
    main = RED
    chassis()
    cab = upper(main, lamps=True)
    a, b = np.array(FOOT), np.array((-3.42, 4.46))
    long = float(np.linalg.norm(b - a))
    d = (b - a) / long
    n = np.array((-d[1], d[0])) * -1   # up and back
    at = lambda t, h: tuple(a + d * t + n * h)  # noqa: E731
    parts = []
    grow = lambda t: float(np.interp(t, (0.30, 1.25, 2.1, long - 0.25), (0.15, 0.26, 0.25, 0.13)))  # noqa: E731
    stops = [0.42, 0.88, 1.34, 1.80, 2.26, 2.70, 3.12]
    half = 0.185
    for s in (-1, 1):
        x = SIDE + s * half
        for h in (-1, 1):
            keys = [0.10, 1.25, 2.1, long - 0.05]
            for t0, t1 in zip(keys, keys[1:]):
                parts.append(stick((x, *at(t0, h * grow(t0))), (x, *at(t1, h * grow(t1))), 0.05, main, around=6))
        for k, (t0, t1) in enumerate(zip(stops, stops[1:])):
            for h in (-1, 1):
                parts.append(stick((x, *at(t0, h * grow(t0))), (x, *at(t1, -h * grow(t1))), 0.026, main, around=4))
        parts.append(plate([at(-0.16, -0.11), at(-0.16, 0.11), at(0.42, 0.20), at(0.42, -0.20)], x - 0.05, x + 0.05, main, 0.03))
        parts.append(plate(rounded([at(long - 0.55, -0.17), at(long - 0.55, 0.17), at(long - 0.05, 0.22), at(long + 0.24, 0.14), at(long + 0.24, -0.14), at(long - 0.05, -0.22)], 0.12, 3), SIDE + s * 0.205 - 0.04, SIDE + s * 0.205 + 0.04, main, 0.03))
    for h in (-1, 1):   # across, above and below
        for k, (t0, t1) in enumerate(zip(stops, stops[1:])):
            q = 1 if k % 2 else -1
            parts.append(stick((SIDE + q * half, *at(t0, h * grow(t0))), (SIDE - q * half, *at(t1, h * grow(t1))), 0.026, main, around=4))
    for t in (stops[0], stops[-1]):
        parts.append(place(box((0, 0, 0), (half * 2, 0.08, grow(t) * 2), main, 0.02), (SIDE, *at(t, 0)), (math.atan2(-d[1], -d[0]) * -1 + math.pi, 0, 0)))
    wheel = spun([(-0.12, 0.27, main), (-0.06, 0.27, main), (-0.05, 0.20, DARK), (0.05, 0.20, DARK), (0.06, 0.27, main), (0.12, 0.27, main)], 16)
    parts.append(place(wheel, (SIDE, *at(long, 0))))
    parts += pin((SIDE, *at(long, 0)), 0.10, 0.27, GREY)
    boom = made("Boom", parts, (SIDE, *FOOT), cab)
    end = at(long, 0)
    tip = (end[0] - 0.235, end[1] - 0.02)
    marker("Tip", (SIDE, *tip), 0.0, boom)
    # the rope of the boom: two halves that slide into each other like a ram
    foot, hold = np.array((1.25, 2.27)), np.array(at(long - 0.02, 0.26))
    far = float(np.linalg.norm(hold - foot))
    way = (hold - foot) / far
    turn = math.atan2(-way[1], -way[0])
    for title, spot, to, t in (("RamRope", foot, cab, turn), ("RodRope", hold, boom, turn + math.pi)):
        o = made(title, [stick((0, 0, 0), (0, -far * 0.62, 0), 0.032, BLACK, around=6)] + pin((0, 0, 0), 0.07, 0.10, DARK, around=8, plain=True))
        o.location, o.rotation_euler = (SIDE, *spot), (t, 0, 0)
        _hang(o, to)
    return {"tracks": TRACK, "boom": round(math.dist(FOOT, tip), 3), "rams": ["Rope"]}


@machine
def chain():
    """One link: hangs down from its origin, 0.34 m long; the next one hangs 0.25 m lower, turned by 90 degrees."""
    t, w = 0.042, 0.085
    pts = [(w * math.cos(a), 0, (0.085 if math.sin(a) > 0 else -0.085) + w * math.sin(a) - 0.128) for a in np.linspace(0.2618, TAU + 0.2618, 13)[:-1]]
    made("chain", [rope(pts, t, "#54565f", around=6, steps=1, closed=True, up=(0, 1, 0))])


@machine
def wreckball():
    """The middle of the ball is the origin; its eye is 1.12 m above it."""
    parts = [ball((0, 0, 0), 0.95, "#45474f", around=26, rings=16)]
    parts.append(turned([(0.30, 0.86), (0.30, 0.93), (0.25, 0.97), (0.12, 0.98), (0.10, 1.03)], (0, 0, 0), "#5b5e67", around=14))
    parts.append(ring((0, 0, 1.09), 0.105, 0.042, "#5b5e67", count=12, around=6, flat="y"))
    made("wreckball", parts)


# --- the jaws ---

def tooth(at, r, high, down=True, lean=0.0):
    o = turned([(r, 0.0), (r * 0.85, high * 0.45), (r * 0.12, high)], (0, 0, 0), "#f4f1e8", around=5, sharp=80)
    return place(o, at, ((math.pi if down else 0.0) + lean, 0, 0))


@machine
def jaws():
    main = GREEN
    dark, inside = deeper(main, 0.16), deeper(main, 0.42)
    chassis()
    cab = upper(main, lamps=True)
    boom, fore, hip = arm(main, cab)
    wy, wz = WRIST
    p = lambda y, z, r=0.1: (wy + y, wz + z, r)  # noqa: E731
    w = 0.50
    skin = rounded([p(-1.16, -0.26, 0.04), p(-1.18, -0.02, 0.15), p(-0.98, 0.14, 0.15), p(-0.36, 0.08, 0.2), p(-0.06, 0.20, 0.2), p(0.24, 0.14, 0.15), p(0.56, -0.26, 0.2), p(0.60, -0.62, 0.15), p(0.22, -0.70, 0.1), p(0.0, -0.46, 0.15), p(-0.20, -0.36, 0.1)], n=2)
    mouth = plate(rounded([p(-1.08, -0.40), p(-1.08, -0.20), p(-0.30, -0.24), p(0.1, -0.42), p(0.1, -0.8)], 0.04, 2), SIDE - w + 0.08, SIDE + w - 0.08, inside, 0.0)
    parts = [carve(plate(skin, SIDE - w, SIDE + w, main, 0.07, 1), [mouth])]
    for s in (-1, 1):
        x = SIDE + s * (w - 0.04)
        for k, y in enumerate((-1.08, -0.76, -0.42)):
            parts.append(tooth((x, wy + y, wz - 0.265 - 0.036 * k), 0.095, 0.24))
        parts.append(place(ball((0, 0, 0), (0.02, 0.085, 0.045), BLACK, around=10, rings=4), (SIDE + s * (w + 0.004), wy - 0.86, wz - 0.02), (0.35, 0, 0)))
        parts.append(place(ball((0, 0, 0), (0.05, 0.13, 0.09), main, around=8, rings=4), (SIDE + s * (w - 0.10), wy - 0.92, wz + 0.10)))
        parts += pin((SIDE + s * w, wy + 0.36, wz - 0.45), 0.17, 0.07, main, GREY)
        parts.append(plate(rounded([p(-0.18, 0.02), p(0.18, 0.02), p(0.15, 0.10), p(-0.15, 0.10)], 0.1, 3), SIDE + s * 0.225 - 0.035, SIDE + s * 0.225 + 0.035, main, 0.0))
    for k in range(3):
        parts.append(tooth((SIDE + (k - 1) * 0.25, wy - 1.11, wz - 0.265), 0.085, 0.21))
    pull = (wy - 0.42, wz + 0.17)
    parts += lug(main, pull, 0.225) + pin((SIDE, *pull), 0.09, 0.27, main, GREY) + pin((SIDE, *WRIST), 0.11, 0.29, main, GREY)
    jaw = made("Jaw", parts, (SIDE, *WRIST), fore)
    hinge = (wy + 0.36, wz - 0.45)
    v = w - 0.075
    skin = rounded([p(0.20, -0.36, 0.1), p(0.36, -0.26, 0.12), p(0.62, -0.40, 0.2), p(0.66, -0.95, 0.3), p(0.34, -1.40, 0.3), p(-0.40, -1.52, 0.2), p(-0.98, -1.30, 0.08), p(-0.96, -1.16, 0.06), p(-0.20, -1.04, 0.25), p(0.14, -0.72, 0.15)], n=2)
    scoop = plate(rounded([p(-0.88, -1.0), p(-0.88, -1.22, 0.05), p(-0.36, -1.41, 0.2), p(0.28, -1.29, 0.25), p(0.54, -0.94, 0.25), p(0.50, -0.62), p(0.1, -0.5)], n=3), SIDE - v + 0.08, SIDE + v - 0.08, inside, 0.0)
    parts = [carve(plate(skin, SIDE - v, SIDE + v, main, 0.06, 1), [scoop])]
    for s in (-1, 1):
        x = SIDE + s * (v - 0.04)
        for y, z in ((-0.88, -1.18), (-0.56, -1.12), (-0.24, -1.04)):
            parts.append(tooth((x, wy + y, wz + z - 0.01), 0.09, 0.23, False))
    for k in range(3):
        parts.append(tooth((SIDE + (k - 1) * 0.21, wy - 0.91, wz - 1.19), 0.08, 0.20, False))
    parts += pin((SIDE, *hinge), 0.15, v + 0.02, main, GREY)
    low = made("JawLow", parts, (SIDE, *hinge), jaw)
    ram("Bucket", hip, (SIDE, *pull), fore, jaw, main, 0.075)
    tip = (wy - 0.95, wz - 0.72)
    marker("Tip", (SIDE, *tip), 0.0, jaw)
    return {"tracks": TRACK, **lengths("Bucket", tip)}


# --- files ---

ORDER = ["excavator", "dozer", "truck", "crane", "jaws", "roller", "mixer", "drill", "tank", "robot", "vacuum", "snowball", "firetruck", "monster", "magnet"]
SMALL = ("link", "chain", "wreckball")


def settle():
    """At most two surfaces for a node: enamel and lamps; what is rubber is matt."""
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        me = o.data
        names = [m.name for m in me.materials]
        matt = o.name.startswith("Wheel") and "Drum" not in o.name or o.name in ("link", "SwayFlag")
        slots = [int(names[p.material_index] == "paint_glow") for p in me.polygons]
        me.materials.clear()
        me.materials.append(_paint("soft" if matt else "shine"))
        if any(slots):
            me.materials.append(_paint("glow"))
        me.polygons.foreach_set("material_index", slots)
        me.update()


def measure():
    """Without the arms: only what stands on the ground."""
    bpy.context.view_layer.update()
    far = ("Boom", "Blade", "Barrel", "SwayFlag")

    def out(o):
        while o:
            if o.name in far or o.name.startswith(("Ram", "Rod")):
                return True
            o = o.parent
        return False
    v = np.array([o.matrix_world @ p.co for o in bpy.data.objects if o.type == "MESH" and not out(o) for p in o.data.vertices])
    lo, hi = v.min(axis=0), v.max(axis=0)
    return {"long": round(float(hi[1] - lo[1]), 2), "wide": round(float(hi[0] - lo[0]), 2), "high": round(float(hi[2]), 2)}


def run(machines, argv):
    os.makedirs(FOLDER, exist_ok=True)
    path = os.path.join(FOLDER, "machines.json")
    names = argv[argv.index("--") + 1:] if "--" in argv else list(machines)
    for one in names:
        reset()
        info = machines[one]()
        settle()
        if os.environ.get("PARTS"):
            for o in bpy.data.objects:
                if o.type == "MESH":
                    print("model part", o.name, sum(len(p.vertices) - 2 for p in o.data.polygons))
        count = sum(len(p.vertices) - 2 for o in bpy.data.objects if o.type == "MESH" for p in o.data.polygons)
        shapes.export("site/" + one)
        if one in SMALL:
            continue
        everything = json.load(open(path)) if os.path.exists(path) else {}
        everything[one] = {**measure(), **info, "triangles": count}
        with open(path, "w") as out:
            out.write("{\n" + ",\n".join("\t%s: %s" % (json.dumps(k), json.dumps(everything[k])) for k in ORDER if k in everything) + "\n}\n")


@machine
def link():
    """One plate of a track, lying: along it y, 1 m wide (the game scales it), from z = 0 up to 0.09."""
    parts = [plate([(-0.125, 0.0), (0.125, 0.0), (0.115, 0.05), (0.055, 0.055), (0.035, 0.09), (-0.035, 0.09), (-0.055, 0.055), (-0.115, 0.05)], -0.5, 0.5, RUBBER, 0.0)]
    made("link", parts)


if __name__ == "__main__":
    run(MACHINES, sys.argv)
