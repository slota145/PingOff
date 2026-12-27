"""The football stadium in the land of sweets (docs/references/football_stadiums.jpg, top right): assets/models/football/stadium_candy.glb and .json.
The first half of the file is what the stadiums of this kind share (stadium_pirate.py uses it too): the pitch with its lines, the low wall round it, nets,
places for fans, the json. Numbers: scripts/world/football/football_pitch.gd. Places are written like in the game: (x, z), x right, z towards the camera.
Nodes: Ground, Walls (with the goals), Stands, Things, Far (the horizon), NetLeft and NetRight (origin on the goal line), Cloth* (flags).
Materials: paint, paint_shine (painted points), glow (shines by itself), far (the horizon, no light), net, cloth (both sides).
tools/blender/build.sh stadium_candy.py"""
import json
import math
import os
import random
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
from arena import TAU, candy, smooth, up  # noqa: E402
from arena_3 import SPRINKLES, peppermint  # noqa: E402
from furniture_kit import ball, blob, box, dye, look, made, mesh_of, mix, place, rope, sheet, slab, stick, turned  # noqa: E402,F401

LONG, WIDE, CORNER, MOUTH, TALL, DEEP, WALL = 10.0, 6.0, 2.6, 1.9, 2.1, 1.5, 0.7
POST = 0.13                     # radius of a goal post
GATE = MOUTH + 0.2              # the wall begins here, inside the post
TOP = 1.0                       # the roof of the goal is this deep
FOLDER = os.path.join(shapes.OUT, "football")
seats, cannons = [], []


# --- shared: the shape of the pitch ---

def facing(o, way):
    if sum(np.dot(p.normal, way) * p.area for p in o.data.polygons) < 0:
        o.data.flip_normals()
    return o


def rim(side):
    """The line of the wall behind (side = -1) or in front (1): how long it is and at(s) -> x, z and the way outwards."""
    a, r = CORNER, CORNER * TAU / 4
    cut = (WIDE - a - GATE, r, 2 * (LONG - a), r, WIDE - a - GATE)
    ends = np.cumsum(cut)

    def at(s):
        if s <= ends[0]:
            return -LONG, side * (GATE + s), -1.0, 0.0
        if s <= ends[1]:
            t = (s - ends[0]) / a
            return a - LONG - a * math.cos(t), side * (WIDE - a + a * math.sin(t)), -math.cos(t), side * math.sin(t)
        if s <= ends[2]:
            return a - LONG + s - ends[1], side * WIDE, 0.0, float(side)
        if s <= ends[3]:
            t = (s - ends[2]) / a
            return LONG - a + a * math.sin(t), side * (WIDE - a + a * math.cos(t)), math.sin(t), side * math.cos(t)
        return LONG, side * (GATE + ends[4] - s), 1.0, 0.0
    return float(ends[4]), at


def by_rim(side, s, out, h):
    """The point s metres along the wall, pushed outside, h high (Blender axes)."""
    x, z, nx, nz = rim(side)[1](s)
    return up(x + nx * out, z + nz * out, h)


def along(side, s0, s1, profile, what, step=0.3, caps=True, shade=None):
    """Something pulled along the wall: profile(s) -> [(out, height), ...], a closed line."""
    n = max(2, round((s1 - s0) / step))
    count = len(profile(0.0))

    def point(u, v):
        s = s0 + (s1 - s0) * v
        return by_rim(side, s, *profile(s)[round(u * count) % count])
    return dye(sheet("along", point, count, n, what, closed=True, caps=caps), shade)


def half(x):
    """Half the width of the pitch at this x."""
    q = abs(x) - (LONG - CORNER)
    return WIDE if q <= 0 else WIDE - CORNER + math.sqrt(max(0.0, CORNER ** 2 - q * q))


def pitch(bands, shade=None):
    """The floor: bands = [(x0, x1, colour)]; a little darker by the walls. With the floors of the goals."""
    parts = []
    for x0, x1, c in bands:
        xs = [x0] + [x for x in np.arange(-LONG, LONG + 0.01, 0.4) if x0 + 0.05 < x < x1 - 0.05 and abs(x) > LONG - CORNER - 0.1] + [x1]
        v, f = [], []
        for x in xs:
            w = half(x)
            v += [up(x, z, 0.0) for z in (-w - 0.05, -w + 0.5, -w * 0.45, w * 0.45, w - 0.5, w + 0.05)]
        for i in range(len(xs) - 1):
            f += [(6 * i + k, 6 * i + k + 1, 6 * i + k + 7, 6 * i + k + 6) for k in range(5)]
        parts.append(dye(facing(mesh_of("band", v, f, look(c)), (0, 0, 1)), shade or (lambda p, n, q: mix(q, "#7a5a9a", 0.13 * smooth(half(p.x) - 0.45, half(p.x), abs(p.y))))))
    return parts


def line(points, wide, color, h=0.012, closed=False, wave=0.0, shade=None):
    """A line on the pitch through (x, z) points: a low ridge, so icing looks poured and paint lies flat."""
    pts = [np.array(p, float) for p in points]
    n = len(pts)
    v, f = [], []
    for i, p in enumerate(pts):
        a = pts[i - 1] if i or closed else p
        b = pts[(i + 1) % n] if i < n - 1 or closed else p
        d1, d2 = (q / max(np.linalg.norm(q), 1e-9) for q in (p - a, b - p))
        d = d1 + d2
        d /= np.linalg.norm(d)
        s = np.array((-d[1], d[0]))
        k = 1.0 / max(0.5, abs(float(np.dot(d, d2 if np.linalg.norm(d2) > 0.5 else d1))))  # corners keep the width
        w = wide / 2 * k * (1 + wave * math.sin(9.7 * (p[0] + 1.7 * p[1])))
        v += [up(*(p - s * w), 0.006), up(*(p - s * w * 0.55), h), up(*(p + s * w * 0.55), h), up(*(p + s * w), 0.006)]
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        f += [(4 * i + k, 4 * i + k + 1, 4 * j + k + 1, 4 * j + k) for k in range(3)]
    return dye(facing(mesh_of("line", v, f, look(color)), (0, 0, 1)), shade)


def fine(points, step=0.35):
    """More points on a bent line, its corners stay."""
    out = []
    for a, b in zip(points, points[1:]):
        n = max(1, round(math.dist(a, b) / step))
        out += [tuple(np.array(a) + (np.array(b) - a) * k / n) for k in range(n)]
    return out + [points[-1]]


def lines(wide, color, h, wave=0.0, step=0.35, shade=None):
    """All lines of the pitch."""
    make = lambda p, closed=False: line(fine(p, step) if not closed else p, wide, color, h, closed, wave, shade)  # noqa: E731
    circle = lambda x, r, a0, a1, n: [(x + r * math.cos(a), r * math.sin(a)) for a in np.linspace(a0, a1, n)]  # noqa: E731
    parts = [make([(0, -WIDE + 0.1), (0, WIDE - 0.1)]), line(circle(0, 1.85, 0, TAU, 45)[:-1], wide, color, h, True, wave, shade)]
    dot = [(0.24 * math.cos(a), 0.24 * math.sin(a)) for a in np.arange(14) * TAU / 14]
    parts.append(dye(facing(mesh_of("dot", [up(0, 0, h + 0.012)] + [up(*p, h) for p in dot] + [up(*(1.15 * np.array(p)), 0.006) for p in dot],
                                    [(0, 1 + k, 1 + (k + 1) % 14) for k in range(14)] + [(1 + k, 15 + k, 15 + (k + 1) % 14, 1 + (k + 1) % 14) for k in range(14)], look(color)), (0, 0, 1)), shade))
    for s in (-1, 1):
        parts.append(make([(s * LONG, -GATE), (s * LONG, GATE)]))
        for deep, w in ((2.9, 3.75), (1.25, 2.55)):
            e = LONG - 0.02 if w < WIDE - CORNER else LONG - CORNER + math.sqrt(CORNER ** 2 - (w - WIDE + CORNER) ** 2)
            parts.append(make([(s * e, -w), (s * (LONG - deep), -w), (s * (LONG - deep), w), (s * e, w)]))
        parts.append(line([(s * x, z) for x, z in circle(8.1, 1.75, math.pi - 0.96, math.pi + 0.96, 14)], wide, color, h, False, wave, shade))
    return parts


# --- shared: goals ---

def deep_at(h):
    """How far behind the line the net hangs at this height."""
    return DEEP - (DEEP - TOP) * (h / (TALL + 0.05)) ** 1.6


def bars(side):
    """The poles of a goal as pairs of points (Blender axes): the front ones first (posts, cross-bar), then the frame behind."""
    x, top, w = LONG + 0.06, TALL + POST, MOUTH + POST
    p = lambda deep, z, h: up(side * (x + deep), z, h)  # noqa: E731
    front = [(p(0, -w, -0.05), p(0, -w, top)), (p(0, w, -0.05), p(0, w, top)), (p(0, -w, top), p(0, w, top))]
    back = [(p(0, s * w, top), p(TOP, s * w, top)) for s in (-1, 1)] + [(p(TOP, s * w, top), p(DEEP, s * w, 0.05)) for s in (-1, 1)]
    back += [(p(0, s * w, 0.04), p(DEEP, s * w, 0.04)) for s in (-1, 1)] + [(p(TOP, -w, top), p(TOP, w, top)), (p(DEEP, -w, 0.05), p(DEEP, w, 0.05))]
    return front, back


def ribbon(points, wide, way):
    """A flat cord; way = where its flat side looks. Seen from both sides (the material of the net)."""
    pts = [np.array(p, float) for p in points]
    v = []
    for i, p in enumerate(pts):
        d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        s = np.cross(d, way)
        s *= wide / 2 / np.linalg.norm(s)
        v += [tuple(p - s), tuple(p + s)]
    return facing(mesh_of("cord", v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(pts) - 1)], look(NET[0])), way)


NET = ["#ffffff", 0.045, "#d9c4dd"]  # colour, how wide a cord is, colour of its shadow side


def net(name, side, cell=0.28):
    """The net of a goal: cords with a point at every knot, so that it can bulge. The origin is the middle of the goal line on the ground."""
    w, top = MOUTH + 0.05, TALL + 0.06
    nz, nh = round(2 * w / cell), round(top / cell)
    zs, hs = np.linspace(-w, w, nz + 1), np.linspace(0.03, top, nh + 1)
    p = lambda deep, z, h: (side * deep, -z, h)  # noqa: E731
    parts = []
    look_back = (-side * 0.75, -0.65, 0.35)  # turned a bit to the camera: a flat cord may not be seen from its edge
    for z in zs:
        parts.append(ribbon([p(deep_at(h), z, h) for h in hs], NET[1], look_back))
    for h in hs:
        parts.append(ribbon([p(deep_at(h), z, h) for z in zs], NET[1], (-side * 0.7, 0, 0.7)))
    for s in (-1, 1):  # beside
        for h in hs[:-1]:
            n = max(1, round(deep_at(h) / cell))
            parts.append(ribbon([p(deep_at(h) * k / n, s * w, h) for k in range(n + 1)], NET[1], (0, -1, 0.35)))
        for d in np.arange(cell, DEEP - 0.05, cell):
            high = top if d <= TOP else (TALL + 0.05) * ((DEEP - d) / (DEEP - TOP)) ** (1 / 1.6)
            n = max(1, round(high / cell))
            parts.append(ribbon([p(d, s * w, 0.03 + (high - 0.03) * k / n) for k in range(n + 1)], NET[1], (-side * 0.4, -0.9, 0)))
    n = round(TOP / cell)
    for z in zs:  # above
        parts.append(ribbon([p(TOP * k / n, z, top - 0.10 * math.sin(math.pi * k / n)) for k in range(n + 1)], NET[1], (0, 0, 1)))
    for k in range(1, n):
        parts.append(ribbon([p(TOP * k / n, z, top - 0.10 * math.sin(math.pi * k / n)) for z in zs], NET[1], (0, 0, 1)))
    for o in parts:
        dye(o, lambda q, n_, c: mix(c, NET[2], 0.55 * (1 - q.z / top) + 0.25 * abs(q.x) / DEEP))
    o = made(name, parts)
    o.location = (side * LONG, 0, 0)
    return o


# --- shared: a stand, the file ---

def turn_to(x, z, tx=0.0, tz=0.0):
    """rotation.y (radians) of somebody at (x, z) who looks at (tx, tz)."""
    return math.atan2(tx - x, tz - z)


def seat(x, h, z, yaw):
    seats.append([round(float(q), 3) for q in (x, h, z, yaw)])


def row(at, turn, long, count, h, back, skip=(), rnd=None):
    """Fans side by side: at = the middle of the front edge of the stand, turn = its rotation.y, back = metres behind that edge."""
    fx, fz = math.sin(turn), math.cos(turn)
    for k in range(count):
        if k in skip:
            continue
        a = (k - (count - 1) / 2) * long / count
        x, z = at[0] - fx * back + fz * a, at[1] - fz * back - fx * a
        look_at = turn_to(x, z, x * 0.35, 0.0)
        seat(x + (rnd.uniform(-0.05, 0.05) if rnd else 0), h, z, turn * 0.5 + look_at * 0.5)


def stand_at(parts, at, turn):
    """Parts of a stand modelled with the middle of the front edge at (0, 0), looking to -Y (the camera), go to their place."""
    return [place(dye(o), up(*at), (0, 0, turn)) for o in parts]


def two_sided(o, name, rough=0.85):
    mat = bpy.data.materials.get(name) or o.data.materials[0].copy()
    mat.name = name
    mat.use_backface_culling = False
    mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = rough
    o.data.materials.clear()
    o.data.materials.append(mat)


def twin(name, first, at):
    """The same mesh in another place."""
    o = bpy.data.objects.new(name, first.data)
    bpy.context.collection.objects.link(o)
    o.location = at


def unlit(name):
    """Colours as they are painted, without light (KHR_materials_unlit: Godot understands it)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.use_backface_culling = True
    tree = mat.node_tree
    tree.nodes.clear()
    out, shine, color = (tree.nodes.new(k) for k in ("ShaderNodeOutputMaterial", "ShaderNodeBackground", "ShaderNodeVertexColor"))
    color.layer_name = "Color"
    tree.links.new(color.outputs["Color"], shine.inputs["Color"])
    tree.links.new(shine.outputs["Background"], out.inputs["Surface"])
    return mat


def save(name, light):
    """Last: materials get their names, the model and the json are written."""
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        while o.data.uv_layers:  # nothing has a picture: a fifth of the file less
            o.data.uv_layers.remove(o.data.uv_layers[0])
        for slot in o.material_slots:
            if slot.material.name == "paint_glow":
                kind = "far" if o.name == "Far" else "glow"
                slot.material = bpy.data.materials.get(kind) or unlit(kind)
        if o.name.startswith("Net"):
            two_sided(o, "net")
        elif o.name.startswith("Cloth") and "cloth" not in o.data.materials:
            two_sided(o, "cloth")
        print("model   %s: %d, %s" % (o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), [m.name for m in o.data.materials]))
    os.makedirs(FOLDER, exist_ok=True)
    shapes.export("football/" + name)
    with open(os.path.join(FOLDER, name + ".json"), "w") as file:
        file.write(json.dumps({"seats": seats, "cannons": cannons, **light}).replace("]], ", "]],\n").replace("}, ", "},\n") + "\n")
    print("model %s: %d seats" % (name, len(seats)))


def ground(colors, size, spots=(), step=(4.0, 3.0), h=-0.03):
    """The land round the pitch: a coarse net of points in soft colours. spots = (x, z, radius, colour): painted places."""
    (x0, x1), (z0, z1) = size
    n, m = round((x1 - x0) / step[0]), round((z1 - z0) / step[1])
    o = facing(sheet("land", lambda u, v: up(x0 + (x1 - x0) * u, z0 + (z1 - z0) * v, h), n, m, look(colors[0])), (0, 0, 1))

    def shade(p, n_, c):
        c = mix(c, colors[1], 0.5 + 0.5 * math.sin(0.55 * p.x + 1.3 * math.sin(0.4 * p.y)) * math.cos(0.5 * p.y + 0.3 * p.x))
        for x, z, r, q in spots:
            c = mix(c, q, 1 - smooth(r * 0.5, r, math.dist((p.x, -p.y), (x, z))))
        return c
    return dye(o, shade)


# --- sweets ---

ICING, PINK, ROSE, MINT, LILAC, LEMON, CHERRY, COCOA = "#fff1f6", "#ffa8cb", "#f0508c", "#a5ebd3", "#cdb2f5", "#ffe58a", "#e8354f", "#6b3a26"
SPONGE, SPONGE_DARK, WAFER, WAFER_DARK, DUSK = "#d99a58", "#a8663a", "#f0bd70", "#c98640", "#8f5fa8"
CANE = ("#fffaf8", "#ee3f55")


def sweet(o, low=0.0, high=1.0, much=0.30):
    """Painted light of the sweets: lilac in the shade, nearly white above."""
    return dye(o, lambda p, n, c: mix(mix(c, DUSK, much * max(0.0, 0.25 - n.z) + 0.5 * much * (1 - smooth(low, high, p.z))), "#ffffff", 0.20 * max(0.0, n.z)))


def gumdrop(x, z, r, color, high=1.2, h=0.0, around=8):
    o = turned([(r * 0.95, 0.0), (r, r * 0.25), (r * 0.80, r * high * 0.75), (r * 0.40, r * high * 1.03), (0.01, r * high * 1.10)], up(x, z, h), color, "shine", around, 180)
    return dye(o, lambda p, n, c: mix(mix(c, "#ffffff", 0.22 * max(0.0, n.z)), "#5a2850", 0.28 * max(0.0, 0.2 - n.z)))


def marshmallow(x, z, h, r, high, color):
    b = r * 0.28
    o = turned([(r * 0.88, 0.0), (r, b), (r, high - b), (r * 0.86, high - b * 0.2), (0.01, high + 0.01)], up(x, z, h), color, around=10, sharp=180)
    return dye(o, lambda p, n, c: mix(mix(c, "#ffffff", 0.45 * max(0.0, n.z)), "#a58cc0", 0.35 * max(0.0, 0.15 - n.z) + 0.15 * (1 - (p.z - h) / high)))


def frost(p, n, c):
    return mix(mix(c, "#e79fc8", 0.62 * max(0.0, 0.62 - n.z)), "#ffffff", 0.2 * max(0.0, n.z))


def wall(side):
    """Waffles with cream between them and thick icing that runs down, sprinkles on top."""
    long = rim(side)[0]
    core = [(0.05, -0.05), (0.05, 0.60), (0.49, 0.60), (0.49, -0.05)]
    parts = [along(side, 0, long, lambda s: core, look(WAFER_DARK), 0.45, True, lambda p, n, c: mix(c, "#8a5030", 0.35 * (1 - smooth(0, 0.4, p.z))))]
    # the diamonds of the waffle iron
    for out, seen in ((0.043, 1), (0.497, side > 0)):
        if not seen:
            continue
        w, a = 0.36, 0.155
        v, f = [], []
        for k in range(int(long / w)):
            for j in range(4):
                s, h = (k + (0.75 if j % 2 else 0.25)) * long / int(long / w), 0.03 + a * j
                q = [(s - w * 0.42, h), (s, h - a * 0.84), (s + w * 0.42, h), (s, h + a * 0.84)]
                if j == 0:
                    q.pop(1)
                if q[0][0] < 0.02 or q[-1][0] > long - 0.02:
                    continue
                f.append(tuple(range(len(v), len(v) + len(q))))
                v += [by_rim(side, s_, out, h_) for s_, h_ in q]
        o = mesh_of("waffle", v, f, look(WAFER))
        way = 1 if out > 0.2 else -1
        for poly in o.data.polygons:  # each looks away from the waffle
            c = np.array(poly.center)
            x, z = c[0], -c[1]
            n = np.array((x - np.clip(x, CORNER - LONG, LONG - CORNER), -(z - np.clip(z, CORNER - WIDE, WIDE - CORNER)), 0)) * way
            if np.dot(poly.normal, n) < 0:
                poly.flip()
        parts.append(dye(o, lambda p, n, c: mix(c, "#fbd89a", 0.6 * smooth(0.1, 0.55, p.z))))
        if way > 0:  # cream between two waffles, seen from outside
            parts.append(along(side, 0.02, long - 0.02, lambda s: [(0.48, 0.24), (0.53, 0.27), (0.53, 0.33), (0.48, 0.36)], look("#ff9ec4"), 0.45, False))

    def top(s):
        a = 0.09 + 0.085 * math.sin(4.1 * s + side) * math.sin(1.7 * s + 0.6)
        b = 0.10 + 0.085 * math.sin(3.7 * s + 2 * side) * math.sin(1.9 * s)
        return [(0.03, 0.55 - a), (0.0, 0.58 - a), (-0.005, 0.66), (0.13, 0.755), (0.42, 0.755), (0.55, 0.66), (0.56, 0.57 - b), (0.51, 0.54 - b)]
    parts.append(along(side, 0, long, top, look(ICING), 0.33, True, frost))
    rnd = random.Random(4 + side)
    v, f, tint = [], [], []
    for k in range(135):
        s, out, a = rnd.uniform(0.1, long - 0.1), rnd.uniform(0.13, 0.42), rnd.uniform(0, TAU)
        ds, do = 0.075 * math.cos(a), 0.075 * math.sin(a)
        h = 0.77
        q = [(s - ds - do * 0.35, out - do + ds * 0.35), (s - ds + do * 0.35, out - do - ds * 0.35), (s + ds + do * 0.35, out + do - ds * 0.35), (s + ds - do * 0.35, out + do + ds * 0.35)]
        parts.append(dye(facing(mesh_of("sprinkle", [by_rim(side, a_, b_, h) for a_, b_ in q], [(0, 1, 2, 3)], look(SPRINKLES[k % 6])), (0, 0, 1))))
    return parts


def goals():
    parts = []
    for s in (-1, 1):
        front, back = bars(s)
        for a, b in front:
            parts.append(candy([a, b], POST, around=8, rows=round(math.dist(a, b) / 0.18), colors=CANE, wide=2))
        for a, b in back:
            parts.append(candy([a, b], POST * 0.66, around=6, rows=round(math.dist(a, b) / 0.24), colors=CANE, wide=3))
        for z in (-1, 1):
            parts.append(ball(front[(z + 1) // 2][1], POST * 1.25, ICING, "shine", 8, 5))
    return parts


def drip(long, y0, y1, h, seed, color=ICING, step=0.42):
    """Icing on a step of a stand: y0 = the front edge, y1 = behind; it runs over the front edge."""
    n = round(long / step)

    def point(u, v):
        x = (u - 0.5) * long
        d = 0.13 + 0.09 * math.sin(3.3 * x + seed) * math.sin(1.9 * x + 2.2 * seed)
        y, z = ((y1, h + 0.02), (y0 + 0.12, h + 0.035), (y0 - 0.02, h + 0.015), (y0 - 0.05, h - d * 0.6), (y0 - 0.03, h - d))[round(v * 4)]
        return x, y, z
    return dye(facing(sheet("drip", point, n, 4, look(color)), (0, -0.5, 1)), lambda p, n_, c: mix(frost(p, n_, c), "#f3cfe0", 0.5 * smooth(y0 + 0.2, y1, p.y)))


def cupcake(at, h, size, paper, cream, light, top=True):
    """2.9 m high at size 1."""
    n = 12
    parts = [dye(sheet("paper", lambda u, v: ((0.92 + 0.42 * v) * (1 + 0.05 * (-1) ** round(u * n)) * math.cos(TAU * u), (0.92 + 0.42 * v) * (1 + 0.05 * (-1) ** round(u * n)) * math.sin(TAU * u), 1.2 * v), n, 1, look(paper), closed=True, flat=True),
                 lambda p, n_, c: mix(c, DUSK, 0.35 * (1 - smooth(-0.2, 1.0, p.z))))]
    facing(parts[0], (0, 0, -1))
    r = [(1.30, 1.10), (1.46, 1.40), (1.05, 1.76), (1.10, 1.98), (0.66, 2.28), (0.70, 2.46), (0.10, 2.86)]

    def swirl(u, v):
        q, z = r[round(v * 6)]
        return q * math.cos(TAU * u), q * math.sin(TAU * u), z + 0.10 * math.sin(TAU * u) * (v < 0.95)
    parts.append(dye(facing(sheet("cream", swirl, 12, 6, look(cream), closed=True), (0, 0, 1)), lambda p, n_, c: mix(mix(c, light, 0.9 * max(0.0, n_.z)), DUSK, 0.45 * max(0.0, 0.05 - n_.z))))
    if top:
        parts.append(dye(ball((0, 0, 2.95), 0.30, CHERRY, "shine", 7, 4), lambda p, n_, c: mix(c, "#ffffff", 0.7 * smooth(0.8, 0.98, float(np.dot(n_, (-0.45, -0.5, 0.74)))))))
    rnd = random.Random(int(size * 90 + at[0]))
    for k in range(8):
        a, (q, z) = rnd.uniform(0, TAU), rnd.choice(((1.40, 1.55), (1.0, 2.08), (0.62, 2.55)))
        parts.append(place(dye(facing(mesh_of("dot", [(-0.13, -0.04, 0), (0.13, -0.04, 0), (0.13, 0.04, 0), (-0.13, 0.04, 0)], [(0, 1, 2, 3)], look(SPRINKLES[k % 6])), (0, 0, 1))), (q * math.cos(a), q * math.sin(a), z), (0, 0.85, a)))
    for o in parts:
        o.data.transform(shapes.bpy.data.objects[o.name].matrix_world.__class__.Diagonal((size, size, size, 1)))
        place(o, up(*at, h))
    return parts


def lolly(x, z, r, high, colors, turn=0.0, arms=8, bow=None, lean=0.0):
    """A great lollipop: high = the middle of its disc."""
    n, rows = 24, 4
    parts = [dye(stick((0, 0, -0.1), (0, 0, high - r + 0.1), 0.075 * r ** 0.5, "#fffaf2", around=6), lambda p, n_, c: mix(c, "#d9a9c9", 0.5 * max(0.0, n_.x)))]
    for s in (-1, 1):
        if s > 0 and z < -6:
            continue  # nobody sees its back
        v = [(r * j / rows * math.cos(TAU * k / n + 2.6 * (j / rows) ** 0.8), s * r * 0.22 * (1 - (j / rows) ** 3), high + r * j / rows * math.sin(TAU * k / n + 2.6 * (j / rows) ** 0.8)) for j in range(rows + 1) for k in range(n)]
        f, m = [], []
        for j in range(rows):
            for k in range(n):
                q = (j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k)
                f.append(q[1:] if j == 0 else q)
                m.append((k * arms // n) % len(colors))
        o = mesh_of("swirl", v, f, look(colors[0], "shine"))
        for c in colors[1:]:
            o.data.materials.append(look(c, "shine"))
        for p, k in zip(o.data.polygons, m):
            p.material_index = k
        facing(o, (0, s, 0))
        parts.append(dye(o, lambda p, n_, c: mix(mix(c, "#ffffff", 0.4 * smooth(0.5, 1.0, float(-0.6 * p.x / r + 0.75 * (p.z - high) / r))), DUSK, 0.22 * smooth(0.0, -1.0, (p.z - high) / r))))
    parts.append(dye(shapes.tube("rim", [(r * math.cos(a), 0, high + r * math.sin(a)) for a in np.arange(20) * TAU / 20], 0.07 * r, look(colors[0], "shine"), around=3, steps=1, closed=True, up=(0, 1, 0)), lambda p, n_, c: mix(c, "#ffffff", 0.35 * max(0.0, n_.z))))
    if bow:
        for s in (-1, 1):
            parts.append(sweet(blob("bow", (0.30 * r, 0.12 * r, 0.19 * r), (s * 0.26 * r, -0.10, high - r - 0.12), look(bow), rot=(0, s * 0.35, 0), around=6, rings=3), high - 2, high))
    return [place(place(dye(o), turn=(0, lean, 0)), up(x, z), (0, 0, turn)) for o in parts] + [foot(x, z, 0.35 + 0.2 * r)]


def foot(x, z, r, color="#fff3f8", h=0.12):
    return dye(facing(sheet("foot", lambda u, v: up(x + r * math.cos(TAU * u) * (1, 0.75, 0.01)[round(2 * v)], z + 0.8 * r * math.sin(TAU * u) * (1, 0.75, 0.01)[round(2 * v)], h * (0, 0.65, 1)[round(2 * v)]), 9, 2, look(color), closed=True), (0, 0, 1)), lambda p, n, c: mix(c, "#f0b3cf", 0.7 * (1 - smooth(0, h * 0.6, p.z))))


def tree(x, z, size, green, seed):
    """A fir of icing: pastel lobes with white icing over them."""
    phase = random.Random(seed).uniform(0, 6)
    parts = [stick((0, 0, -0.1), (0, 0, 0.8), 0.20, COCOA, around=7)]
    for k, (r, h, t) in enumerate(((1.30, 0.55, 1.15), (1.02, 1.30, 1.05), (0.72, 2.0, 0.95), (0.42, 2.62, 0.90))):
        def tier(u, v, wide=1.0, low=0.0, r=r, h=h, t=t, k=k):
            q, y = ((0.55, 0.12), (1.0, 0.0), (0.78, 0.35), (0.10, 1.0))[round(v * 3)]
            a = TAU * u
            lobe = math.cos(4 * a + phase + k)
            return r * q * wide * (1 + 0.07 * lobe) * math.cos(a), r * q * wide * (1 + 0.07 * lobe) * math.sin(a), h + low + t * y - 0.10 * lobe * (q > 0.9)
        parts.append(dye(facing(sheet("tier", tier, 12, 3, look(green), closed=True), (0, 0, 1)), lambda p, n, c: mix(mix(c, "#ffffff", 0.35 * max(0.0, n.z)), DUSK, 0.30 * max(0.0, -0.05 - n.z))))

        def cream(u, v, r=r, h=h, t=t, k=k):
            a = TAU * u
            lobe = math.cos(5 * a + phase + 2 * k)
            q, y = ((0.80 + 0.10 * lobe, 0.30 - 0.10 * lobe), (0.62, 0.52), (0.08, 1.06))[round(v * 2)]
            return r * q * 1.03 * math.cos(a), r * q * 1.03 * math.sin(a), h + t * y + 0.03
        parts.append(dye(facing(sheet("cream", cream, 12, 2, look(ICING), closed=True), (0, 0, 1)), frost))
        for i in range(3 if z > -9 and k < 2 else 0):  # little sweets on it, where one sees them
            a = (i - 1 + 0.4 * k) * 0.95 - math.pi / 2
            parts.append(ball((r * 0.95 * math.cos(a), r * 0.95 * math.sin(a), h + 0.10), 0.085, SPRINKLES[(i + k) % 6], "shine", 6, 3))
    parts.append(ball((0, 0, 3.58), 0.17, CHERRY, "shine", 8, 5))
    m = parts[0].matrix_world.__class__.Diagonal((size, size, size, 1))
    for o in parts:
        o.data.transform(m)
        place(dye(o), up(x, z))
    return parts + [foot(x, z, 0.9 * size)]


def steps(long, count, rise=0.45, first=0.5, deep=0.85, seed=0.0):
    """A cake cut into steps, looking to -Y, the front edge at y = 0. Returns parts and the heights."""
    parts = []
    for k in range(count):
        h = first + rise * k
        y0, y1 = deep * k, deep * (k + 1)
        low = 0.0 if k == 0 else h - rise - 0.05
        parts.append(dye(box((0, (y0 + y1) / 2, (h + low) / 2), (long, deep, h - low), (SPONGE, "#c9854a")[k % 2], bevel=0), lambda p, n, c: mix(c, SPONGE_DARK, 0.45 * (1 - smooth(low, h, p.z)) * (n.z < 0.5))))
        mid = low + (h - low) * 0.42
        parts.append(dye(box((0, y0 - 0.005, mid), (long + 0.02, 0.05, 0.075), "#fff1f4" if k % 2 else "#ff9ec4", bevel=0)))
        parts.append(drip(long + 0.06, y0, y1, h, seed + k))
    last = first + rise * (count - 1)
    back = count * deep
    parts.append(dye(box((0, back + 0.12, (last + 0.55) / 2), (long + 0.1, 0.24, last + 0.55), WAFER_DARK, bevel=0), lambda p, n, c: mix(c, SPONGE_DARK, 0.3 * (1 - smooth(0, last, p.z)))))
    parts.append(drip(long + 0.16, back - 0.02, back + 0.27, last + 0.55, seed + 9, PINK))
    for s in (-1, 1):  # sides: a board of waffle and a cane as a rail
        x = s * (long / 2 + 0.10)
        o = slab([(0, 0), (back + 0.2, 0), (back + 0.2, last + 0.62), (back - 0.1, last + 0.62), (0, first + 0.2)], -0.09, 0.09, WAFER)
        dye(o, lambda p, n, c: mix(mix(c, WAFER_DARK, 0.75 * (abs(math.sin(4.2 * (p.x + p.z))) < 0.3)), SPONGE_DARK, 0.25 * (1 - smooth(0, 1, p.z))))
        parts.append(place(o, (x, 0, 0), (0, 0, math.pi / 2)))
        parts.append(candy([(x, -0.06, 0.0), (x, -0.06, first + 0.22), (x, back - 0.1, last + 0.72), (x, back + 0.2, last + 0.72)], 0.12, around=6, rows=22, colors=CANE, wide=3))
        parts.append(ball((x, -0.06, first + 0.32), 0.19, (ROSE, "#5cc8e8")[s > 0], "shine", 8, 4))
    return parts, [first + rise * k for k in range(count)]


def stands():
    parts = []
    rnd = random.Random(7)
    at = (0.0, -7.35)
    p, highs = steps(11.0, 4, seed=1.0)
    for x, paper, cream, light in ((-4.6, "#ff8fb4", "#8a4e34", "#c98a5e"), (-2.3, "#7fd8e8", "#fff3ea", "#ffffff"), (2.3, "#ff8fb4", "#fff3ea", "#ffffff"), (4.6, "#ffd37a", "#8a4e34", "#c98a5e"), (0.0, "#b79af0", "#ff9cc4", "#ffd9e8")):
        p += [place(dye(o), (0, 0, 0)) for o in cupcake((x, -3.62), 2.38, 0.34, paper, cream, light)]
    for x, c in ((-3.45, "#ff6f61"), (-1.15, "#ffc23f"), (1.15, "#59cf7c"), (3.45, "#a77df0")):
        p.append(gumdrop(x, -3.62, 0.26, c, 1.25, h=2.40, around=8))
    parts += stand_at(p, at, 0.0)
    for k, h in enumerate(highs):
        row(at, 0.0, 10.7, 14, h + 0.03, 0.85 * k + 0.48, (6, 7) if k == 0 else (), rnd)
    for x, h in ((-0.42, 0.53), (0.42, 0.53)):  # sweets where nobody sits
        parts.append(gumdrop(x, -7.85, 0.24, "#59cf7c" if x < 0 else "#ff6f91", 1.2, h=h, around=8))
    for s in (-1, 1):
        at, turn = (s * 10.6, -6.75), -s * 0.62
        p, highs = steps(6.2, 3, seed=3.0 + s)
        p += cupcake((0, -2.75), 1.93, 0.36, "#7fd8e8", "#ff9cc4", "#ffd9e8")
        for x, c in ((-2.4, "#ffc23f"), (-1.2, "#ff6f91"), (1.2, "#a77df0"), (2.4, "#59cf7c")):
            p.append(gumdrop(x, -2.75, 0.26, c, 1.25, h=1.95, around=8))
        parts += stand_at(p, at, turn)
        for k, h in enumerate(highs):
            row(at, turn, 6.0, 8, h + 0.03, 0.85 * k + 0.48, (), rnd)
    return parts


def stall(x, z, turn):
    """A little shop: striped roof, cakes on the counter."""
    parts = [dye(box((0, 0, 0.5), (2.6, 1.1, 1.0), "#ff9ec4", bevel=0), lambda p, n, c: mix(c, "#c96a9a", 0.4 * (1 - smooth(0, 0.9, p.z)))), box((0, -0.05, 1.04), (2.9, 1.35, 0.12), ICING, bevel=0.03, segments=1)]
    for i in range(5):
        parts.append(box((-1.04 + 0.52 * i, -0.565, 0.5), (0.26, 0.03, 0.94), "#fff3f6", bevel=0))
    parts.append(dye(slab([(0.34 * math.cos(a), 0.34 * math.sin(a)) for a in np.arange(12) * TAU / 12], -0.04, 0.04, LEMON)))
    place(parts[-1], (0, -0.61, 0.52))
    parts.append(place(dye(slab([(0.13 * math.cos(a), 0.13 * math.sin(a)) for a in np.arange(8) * TAU / 8], -0.05, 0.05, "#ff9ec4")), (0, -0.62, 0.52)))
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(candy([(sx * 1.25, sy * 0.55, 0 if sy > 0 else 1.0), (sx * 1.25, sy * 0.55, 2.3 + 0.35 * (sy > 0))], 0.06, around=6, rows=12, colors=CANE, wide=3))
    n = 10
    for k in range(n):  # the roof: stripes with round ends
        def cloth(u, v, k=k):
            a = -1.5 + 3.0 * (k + u) / n
            y, h = ((0.75, 2.95), (0.0, 2.75), (-0.85, 2.40), (-0.95, 2.12 - 0.07 * math.sin(math.pi * u)))[round(v * 3)]
            return a, y, h
        parts.append(dye(facing(sheet("roof", cloth, 2, 3, look((ROSE, "#fffafc")[k % 2])), (0, -0.4, 1)), lambda p, n_, c: mix(c, DUSK, 0.15 * (p.z < 2.2))))
        parts.append(dye(facing(sheet("under", cloth, 1, 3, look("#d98ab0")), (0, 0.4, -1))))
    p = cupcake((-0.8, 0.2), 1.10, 0.20, "#7fd8e8", "#ff9cc4", "#ffd9e8") + cupcake((-0.2, 0.3), 1.10, 0.20, "#ffd37a", "#8a4e34", "#c98a5e")
    p += [marshmallow(0.35, 0.3, 1.10, 0.16, 0.24, "#ffd0e0"), marshmallow(0.75, 0.2, 1.10, 0.16, 0.24, "#d6f3ff"), gumdrop(0.55, 0.52, 0.13, "#59cf7c", 1.2, h=1.10, around=7)]
    return [place(dye(o), up(x, z), (0, 0, turn)) for o in parts + p] + [foot(x, z, 1.9, h=0.10)]


def things():
    parts = []
    ros = (("#ff5f8f", "#fff8f4", "#ffd152", "#fff8f4"), ("#43b7e8", "#fff8f4"), ("#8a6df0", "#fff2b8", "#5fd39a", "#fff2b8"), ("#ff9a3c", "#fff3c4"), ("#ff7fb6", "#fff8f4"))
    for x, z, r, h, c, turn in ((-6.75, -8.6, 0.95, 2.35, 0, 0.1), (6.75, -8.6, 0.95, 2.35, 2, -0.1), 
                                (-14.8, -5.6, 1.25, 2.9, 1, 0.3), (15.0, -5.8, 1.25, 2.9, 0, -0.3), (-17.3, -8.2, 1.3, 3.0, 3, 0.3), (17.6, -8.0, 1.3, 3.0, 4, -0.3),
                                (-15.6, 3.4, 0.9, 2.1, 4, 0.4), (14.6, 5.0, 0.8, 1.9, 1, -0.4), (-20.5, -5.5, 1.2, 2.8, 2, 0.3), (20.8, -4.6, 1.2, 2.8, 3, -0.3)):
        parts += lolly(x, z, r, h, ros[c], turn, 8, ("#ffd152", "#ff7fb6", "#43b7e8")[c % 3], 0.04 * (-1) ** round(x))
    for x, z, s, c, seed in ((-15.4, -2.2, 1.15, "#86dcae", 1), (17.6, -2.4, 1.1, "#ffa9cf", 2), (-19.4, 0.4, 1.25, "#ffb4d6", 3), (20.8, 0.8, 1.2, "#86dcae", 4), (-12.6, -12.6, 1.1, "#86dcae", 5), (12.8, -12.8, 1.1, "#ffa9cf", 6), (-15.5, 12.0, 1.1, "#ffb4d6", 7), (14.5, 12.5, 1.1, "#86dcae", 8)):
        parts += tree(x, z, s, c, seed)
    parts += stall(15.6, 1.4, -0.75)
    parts += cupcake((-14.6, 0.9), 0.0, 0.62, "#ff8fb4", "#fff3ea", "#ffffff") + [foot(-14.6, 0.9, 1.0)]
    parts += cupcake((-17.4, 6.2), 0.0, 0.8, "#f0bd70", "#ff86b8", "#ffd0e6") + cupcake((18.2, 6.2), 0.0, 0.8, "#7fd8e8", "#ff86b8", "#ffd0e6")
    parts += cupcake((19.6, -11.0), 0.0, 0.9, "#b79af0", "#fff3ea", "#ffffff") + cupcake((-20.0, -11.5), 0.0, 0.9, "#7fd8e8", "#8a4e34", "#c98a5e")
    drops = ("#ff5f6d", "#59cf7c", "#ff9a3c", "#a77df0", "#ffc93f", "#4fb7ea")
    for i, (x, z, r) in enumerate(((-12.9, -3.6, 0.38), (-13.6, -2.9, 0.28), (13.2, -3.4, 0.38), (13.9, -2.6, 0.26), (-13.2, 2.9, 0.42), (-13.9, 3.7, 0.55), (-12.7, 3.8, 0.30), (13.0, 3.4, 0.40), (12.5, 4.4, 0.28), (-16.4, -3.8, 0.5),
                                   (16.7, -4.3, 0.5), (-11.4, 6.5, 0.32), (11.7, 6.2, 0.35), (-6.1, -7.3, 0.30), (6.15, -7.2, 0.32), (-15.0, 7.2, 0.7), (15.4, 7.4, 0.7))):
        parts.append(gumdrop(x, z, r, drops[i % 6], 1.2, h=-0.03, around=10 if z > 0 else 8))
    for i, (x, z, r, h) in enumerate(((-13.0, 0.9, 0.36, 0.0), (-13.3, 1.7, 0.30, 0.0), (13.1, 0.2, 0.34, 0.0), (13.3, 1.0, 0.30, 0.0), (-7.3, -10.6, 0.62, 0.0), (-7.9, -11.6, 0.62, 0.0), (7.3, -10.6, 0.62, 0.0), (7.9, -11.6, 0.62, 0.0), (-17.2, 2.4, 0.5, 0.0), (17.9, 3.8, 0.45, 0.0))):
        parts.append(marshmallow(x, z, h, r, r * 1.55, ("#fffdfb", "#ffc7dc", "#d6f3ff", "#fff0b8")[i % 4]))
    parts += peppermint(-12.5, 2.0, 0.34, "#e8354f", 0.5) + peppermint(12.7, 2.2, 0.34, "#43b7e8", -0.5) + peppermint(6.3, -7.9, 0.26, "#e8354f", -0.2)
    # small horns of waffle at the corners: from here the confetti flies
    for x, z in ((-13.5, -4.3), (13.5, -4.3), (-13.4, 6.3), (13.4, 6.3)):
        yaw = turn_to(x, z)
        cannons.append([x, 0.95, z, round(yaw, 3)])
        cone = turned([(0.05, 0.0), (0.34, 0.85), (0.40, 0.88), (0.40, 0.96), (0.30, 0.96), (0.26, 0.70)], (0, 0, 0), WAFER, around=10)
        dye(cone, lambda p, n, c: mix(ROSE if 0.86 < p.z else c, WAFER_DARK, 0.5 * (math.sin(9 * p.z + 5 * math.atan2(p.y, p.x)) > 0.3) * (p.z < 0.86)))
        parts += [place(place(cone, (0, 0, 0.12), (0.55, 0, 0)), up(x, z), (0, 0, yaw)), dye(ball(up(x, z, 0.16), (0.30, 0.30, 0.20), "#ffc7dc", "shine", 9, 5))]
    # hills of ice cream
    for i, (x, z, r, h, c) in enumerate(((-26, -13, 6.0, 5.2, "#ffc1d9"), (-13.5, -20, 6.5, 4.8, "#fff1cf"), (1, -21, 8.0, 4.4, "#ffc9de"), (15.5, -20, 6.5, 5.0, "#c9f0df"), (28, -13, 6.5, 5.4, "#ffc1d9"), (31, 4, 6.0, 4.6, "#ffe0b8"))):
        parts.append(dye(blob("scoop", (r, r * 0.8, h), up(x, z, -0.4), look(c), around=14, rings=7), lambda p, n, q: mix(mix(q, "#ffffff", 0.4 * max(0.0, n.z)), DUSK, 0.20 * max(0.0, 0.2 - n.z))))
        phase = i * 1.7

        def cap(u, v, r=r, h=h, x=x, z=z, phase=phase):
            a = TAU * u
            t = v * (0.92 + 0.16 * math.sin(5 * a + phase)) * 0.95
            return x + r * 1.03 * math.sin(t) * math.cos(a), -z + r * 0.83 * math.sin(t) * math.sin(a), -0.4 + h * 1.03 * math.cos(t)
        parts.append(dye(facing(sheet("cap", cap, 20, 3, look((ICING, "#ff9ec4", ICING, "#fffafc", "#fff3c4", "#ff9ec4", ICING)[i]), closed=True), (0, 0, 1)), frost))
        parts.append(ball(up(x, z, h - 0.1), 0.7, CHERRY, "shine", 10, 6))
    return parts


def land():
    """Biscuit crumbs with puddles of icing and sprinkles."""
    parts = [ground(("#fbe3b6", "#f6d3a0"), ((-48, 48), (-30, 34)), [(-14, 0, 5, "#ffd9e6"), (15, 2, 5, "#ffd9e6"), (0, -12, 6, "#ffdcc8")])]
    for i, (x, z, r, c) in enumerate(((-14.2, 1.6, 2.6, "#ffc3da"), (14.6, -3.2, 2.4, "#ffc3da"), (-13.4, -3.4, 1.9, "#fff5ec"), (14.2, 3.6, 2.6, "#fff5ec"), (-18.5, -7, 3.6, "#ffc3da"), (18.5, -8.5, 3.6, "#fff5ec"), (-6.8, -9.2, 2.2, "#ffc3da"), (6.8, -9.2, 2.2, "#ffc3da"), (-13.5, 7.5, 2.4, "#ffc3da"), (13.8, 8, 2.4, "#ffc3da"), (-19, 4, 3.0, "#fff5ec"), (19.6, 3, 3.0, "#ffc3da"))):
        n = 18
        line_ = [(x + r * (1 + 0.13 * math.sin(3 * a + i) + 0.07 * math.sin(5 * a + 2 * i)) * math.cos(a), z + 0.72 * r * (1 + 0.13 * math.sin(3 * a + i)) * math.sin(a)) for a in np.arange(n) * TAU / n]
        v = [up(x, z, 0.03)] + [up(x + (p[0] - x) * 0.93, z + (p[1] - z) * 0.93, 0.025) for p in line_] + [up(*p, -0.035) for p in line_]
        o = mesh_of("puddle", v, [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)] + [(1 + k, 1 + n + k, 1 + n + (k + 1) % n, 1 + (k + 1) % n) for k in range(n)], look(c))
        parts.append(dye(facing(o, (0, 0, 1)), lambda p, n_, q: mix(q, "#e79cc0", 0.35 * (p.z < 0))))
    rnd = random.Random(12)
    k = 0
    while k < 190:
        x, z = rnd.uniform(-22, 22), rnd.uniform(-13, 9)
        if (abs(x) < LONG + 0.8 and abs(z) < WIDE + 0.8) or (abs(x) < LONG + 2 and abs(z) < 2.5):
            continue
        a, q = rnd.uniform(0, TAU), rnd.uniform(0.10, 0.15)
        d, s = np.array((math.cos(a), math.sin(a))) * q, np.array((-math.sin(a), math.cos(a))) * q * 0.32
        parts.append(dye(facing(mesh_of("sprinkle", [up(*(np.array((x, z)) + e), 0.04) for e in (-d - s, d - s, d + s, s - d)], [(0, 1, 2, 3)], look(SPRINKLES[k % 6])), (0, 0, 1))))
        k += 1
    n = 16
    bands = [(-LONG + 2 * LONG * k / n, -LONG + 2 * LONG * (k + 1) / n, ("#ffc0d7", "#bceedb")[k % 2]) for k in range(n)]
    parts += pitch(bands)
    for s in (-1, 1):  # floors of the goals
        parts.append(dye(facing(mesh_of("floor", [up(s * (LONG - 0.02), -2.1, 0), up(s * (LONG + 1.62), -2.1, 0), up(s * (LONG + 1.62), 2.1, 0), up(s * (LONG - 0.02), 2.1, 0)], [(0, 1, 2, 3)], look("#ffd3e2")), (0, 0, 1))))
    parts += lines(0.17, "#ffffff", 0.05, 0.16, 0.3, lambda p, n_, c: mix(c, "#e9b4d0", 0.55 * smooth(0.03, 0.0, p.z)))
    return parts


def far_hill(a, far, wide, high, color, top, tip, low=-1.5):
    """A hill of the horizon, flat colours: a = where (0 = behind, along the rotation), far = metres."""
    x, z = far * math.sin(a), -far * math.cos(a)
    t = np.array((math.cos(a), math.sin(a)))

    def point(u, v):
        q = 1 - 2 * u
        h = low + (high * math.sin(math.pi * u) ** 1.25 - low) * v
        return up(x + t[0] * wide * q, z + t[1] * wide * q, h)
    o = facing(sheet("hill", point, 12, 3, look(color, "glow")), (-math.sin(a), -math.cos(a), 0))
    return dye(o, lambda p, n, c: mix(c, tip, smooth(top - 0.7, top + 0.7, p.z)))


def puff(a, far, h, size, color, shade):
    """A cloud."""
    x, z = far * math.sin(a), -far * math.cos(a)
    parts = []
    for q, e, r in ((0, 0, 1.0), (-1.05, -0.15, 0.7), (1.1, -0.12, 0.75), (-1.8, -0.3, 0.42), (1.85, -0.3, 0.45)):
        o = blob("puff", (r * size, 0.3 * size, r * size * 0.72), (q * size, 0, e * size), look(color, "glow"), around=8, rings=4)
        dye(o, lambda p, n, c: mix(c, shade, 0.85 * smooth(0.25 * size, -0.45 * size, p.z)))
        parts.append(place(o, up(x, z, h), (0, 0, -a)))
    return parts


def far():
    parts = []
    rnd = random.Random(3)
    colors = (("#ffcfe0", "#fffafc"), ("#ffe9c9", "#ffb9d3"), ("#d3f1e4", "#fffafc"), ("#ffd7e6", "#fff6d9"))
    for ring_, (r, n, h, pale) in enumerate(((58, 11, 13.0, 0.45), (52, 13, 8.0, 0.0))):
        for k in range(n):
            c, t = colors[(k + ring_) % 4]
            high = h * rnd.uniform(0.75, 1.15)
            o = far_hill(TAU * k / n + 0.2 * ring_, r + (0, 1.6, -1.6)[k % 3], r * 5.4 / n, high, c, high * 0.55, t)
            parts.append(o)
            if pale:
                layer = o.data.color_attributes["Color"]
                for q in layer.data:
                    q.color = (*mix(np.array(q.color[:3]), "#ffe6ee", pale), 1.0)
    for a, h, s in ((-0.5, 21, 4.0), (0.5, 24, 4.6), (1.4, 19, 4.0), (-1.4, 20, 4.4)):
        parts += puff(a, 62, h, s, "#fffafc", "#ffc9de")
    return parts


def flags():
    for x, z, c in ((-5.62, -10.85, ROSE),):
        cloth = lambda u, v: (1.15 * u, 0.06 * math.sin(5 * u) * u, 0.62 * (0.5 - v) * (1 - 0.15 * u))  # noqa: E731
        o = facing(sheet("cloth", cloth, 6, 3, look(c)), (0, -1, 0))
        dye(o, lambda p, n, q: mix(q, "#ffffff", 0.9 * (0.18 < p.x < 0.24) + 0.18 * max(0.0, math.sin(p.x * 6))))
        fish = [(0.80, 0.0), (0.92, 0.13), (0.90, 0.0), (0.92, -0.13)]
        body = [(0.62 + 0.20 * math.cos(a), 0.12 * math.sin(a)) for a in np.arange(10) * TAU / 10]
        parts = [o] + [dye(facing(mesh_of("fish", [(a, 0.06 * math.sin(5 * a / 1.15) * a / 1.15 - 0.015, b) for a, b in q], [tuple(range(len(q)))], look(ICING)), (0, -1, 0))) for q in (body, fish)]
        parts += [dye(facing(mesh_of("fish", [(a, 0.06 * math.sin(5 * a / 1.15) * a / 1.15 + 0.015, b) for a, b in q], [tuple(range(len(q)))], look(ICING)), (0, 1, 0))) for q in (body, fish)]
        first = made("Cloth1", parts)
        first.location = up(x + 0.05, z, 3.05)
    twin("Cloth2", first, up(5.67, -10.85, 3.05))


def poles():
    parts = []
    for x in (-5.62, 5.62):
        parts += [stick(up(x, -10.85, 1.9), up(x, -10.85, 3.40), 0.045, "#fffaf2", around=6), ball(up(x, -10.85, 3.44), 0.09, LEMON, "shine", 7, 5)]
    return parts


def main():
    shapes.reset()
    os.makedirs(FOLDER, exist_ok=True)
    made("Ground", land())
    made("Walls", wall(-1) + wall(1) + goals())
    made("Stands", stands() + poles())
    made("Things", things())
    made("Far", far())
    for side, name in ((-1, "NetLeft"), (1, "NetRight")):
        net(name, side)
    flags()
    save("stadium_candy", {"sky": {"top": "#8fdce6", "horizon": "#ffe9dc", "ground": "#ffdfe6"}, "sun": {"color": "#fff1dc", "energy": 0.8, "yaw": 32, "pitch": -56},
                           "ambient": {"color": "#e3d6f7", "energy": 0.62}})


if __name__ == "__main__":
    main()
