"""The snow stadium of the football game: assets/models/football/stadium_snow.glb and .json (docs/references/football_stadiums.jpg, the first picture), and
the kit shared with stadium_aurora.py and football_things.py. Everything is painted with vertex colours; a model has at most these materials: "paint" (matt),
"ice" (glossy), "glow" (shines by itself), so a whole stadium is drawn at once. The pitch keeps to scripts/world/football/football_pitch.gd.
In this file places are written as in Godot, (x, z) on the ground, z towards the camera; Blender has y = -z. Usage: tools/blender/build.sh stadium_snow.py"""
import json
import math
import os
import random
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import slide_kit  # noqa: E402
from shapes import OUT, _object, blob, join, linear, material, reset, sheet, tube  # noqa: E402,F401
from slide_kit import M, box, log, put, turned  # noqa: E402,F401

LONG, WIDE, CORNER, MOUTH, TALL, DEEP, WALL = 10.0, 6.0, 2.6, 1.9, 2.1, 1.5, 0.7
POST = 0.11                     # thickness of the frame of a goal
TAU = 2 * math.pi
ROUGH = {"paint": 0.85, "ice": 0.28, "glow": 1.0, "gold": 0.22, "glass": 0.1}


def C(code):
    """A colour for the functions of slide_kit."""
    return ("c" + code[1:], code)


def mix(a, b, k):
    a, b = (np.array(linear(c) if isinstance(c, str) else c, float) for c in (a, b))
    k = min(1.0, max(0.0, k))
    return a * (1 - k) + b * k


def smooth(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def look(kind):
    """The materials. "glow" is exported as unlit, so it shines wherever the model is used."""
    new = kind not in bpy.data.materials
    mat = material(kind, "#ffffff", ROUGH.get(kind, 0.85))
    if new:
        mat.use_backface_culling = kind not in ("cloth", "net")
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        if kind.startswith("glow"):
            back = nodes.new("ShaderNodeBackground")
            back.inputs["Color"].default_value = (1, 1, 1, 1)
            links.new(back.outputs[0], nodes["Material Output"].inputs["Surface"])
        if kind == "glass":
            mat.blend_method = "BLEND"
            nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.20
    return mat


def paint(part, kind="paint", tint=None, shade=1.0, alpha=1.0):
    """Turns the plain colour of a part into vertex colours: a little lighter above, bluish below. tint(point, normal, colour) -> colour."""
    mesh = part.data
    own = np.array(slide_kit._colors[mesh.materials[0].name])
    layer = mesh.color_attributes.new(name="Color", type="FLOAT_COLOR", domain="POINT")
    mesh.color_attributes.active_color = layer
    mesh.update()
    for v in mesh.vertices:
        c = own
        if tint:
            c = np.array(tint(v.co, v.normal, c))
        if kind != "glow" and shade:
            up = 0.5 + 0.5 * v.normal.z
            k = np.array((0.60, 0.68, 0.86)) * (1 - up) + np.array((1.03, 1.02, 1.0)) * up
            c = c * (1 - shade + shade * k)
        layer.data[v.index].color = (*np.clip(c, 0, 1), alpha)
    mesh.materials.clear()
    mesh.materials.append(look(kind))
    return part


def raw(verts, faces, colors, kind="paint", soft=True):
    """A mesh with its own colours (linear) in Godot axes: (x, y, z)."""
    part = _object("raw", [(x, -z, y) for x, y, z in verts], faces, look(kind))
    layer = part.data.color_attributes.new(name="Color", type="FLOAT_COLOR", domain="POINT")
    part.data.color_attributes.active_color = layer
    colors = [linear(c) if isinstance(c, str) else c for c in colors]
    layer.data.foreach_set("color", np.hstack([np.clip(np.array(colors, float), 0, 1), np.ones((len(verts), 1))]).ravel())
    for p in part.data.polygons:
        p.use_smooth = soft
    return part


def upward(part):
    """Every face of something flat looks up."""
    for p in part.data.polygons:
        if p.normal.z < 0:
            p.flip()
    part.data.update()
    return part


def outward(part):
    """Every face of something thick looks out of it."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(part.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(part.data)
    bm.free()
    return part


def count(parts):
    return sum(len(p.vertices) - 2 for o in parts for p in o.data.polygons)


def group(name, parts, at=None):
    """One node of the parts. at: where its origin is (Godot axes)."""
    obj = parts[0]
    join(obj, parts[1:])
    obj.name = obj.data.name = name
    if at is not None:
        x, y, z = at[0], -at[2], at[1]
        for v in obj.data.vertices:
            v.co.x -= x
            v.co.y -= y
            v.co.z -= z
        obj.location = (x, y, z)
    print("model   %s: %d" % (name, sum(len(p.vertices) - 2 for p in obj.data.polygons)))
    return obj


def again(obj, name, at, turn=0.0, size=1.0):
    """The same mesh once more; the game draws all of them at once."""
    twin = bpy.data.objects.new(name, obj.data)
    bpy.context.collection.objects.link(twin)
    twin.location = (at[0], -at[2], at[1])
    twin.rotation_euler = (0, 0, turn)
    twin.scale = (size, size, size)
    return twin


def move(parts, x, z, turn=0.0, size=1.0, y=0.0):
    for p in parts:
        put(p, (x, -z, y), turn, size)
    return parts


# --- the pitch ---

def around(d=0.0, step=1.0, bend=8):
    """The outline of the pitch moved out by d: [(x, z, nx, nz)], beginning in the middle of the right goal, clockwise seen from above."""
    pts = []

    def line(x0, z0, x1, z1, nx, nz):
        n = max(1, round(math.hypot(x1 - x0, z1 - z0) / step))
        pts.extend((x0 + (x1 - x0) * k / n, z0 + (z1 - z0) * k / n, nx, nz) for k in range(n))

    def arc(cx, cz, a):
        for k in range(bend):
            b = a + math.pi / 2 * k / bend
            pts.append((cx + CORNER * math.cos(b), cz + CORNER * math.sin(b), math.cos(b), math.sin(b)))
    a, b = LONG - CORNER, WIDE - CORNER
    line(LONG, 0, LONG, b, 1, 0)
    arc(a, b, 0)
    line(a, WIDE, -a, WIDE, 0, 1)
    arc(-a, b, math.pi / 2)
    line(-LONG, b, -LONG, -b, -1, 0)
    arc(-a, -b, math.pi)
    line(-a, -WIDE, a, -WIDE, 0, -1)
    arc(a, -b, 1.5 * math.pi)
    line(LONG, -b, LONG, 0, 1, 0)
    return [(x + nx * d, z + nz * d, nx, nz) for x, z, nx, nz in pts]


def outside(x, z):
    """How far from the wall: below zero on the pitch."""
    qx, qz = abs(x) - (LONG - CORNER), abs(z) - (WIDE - CORNER)
    return math.hypot(max(qx, 0), max(qz, 0)) + min(max(qx, qz), 0) - CORNER


def half_width(x):
    e = max(0.0, abs(x) - (LONG - CORNER))
    return WIDE - CORNER + math.sqrt(max(0.0, CORNER ** 2 - e ** 2))


def floor(one, two, rim, shine, kind="ice", stripes=10):
    """The ice with stripes across; rim: the colour near the walls; shine(x, z) -> lightness added."""
    verts, colors, faces = [], [], []
    vs = [-1, -0.965, -0.90, -0.75, -0.58, -0.40, -0.2, 0, 0.2, 0.40, 0.58, 0.75, 0.90, 0.965, 1]
    wide = 2 * LONG / stripes
    for s in range(stripes):
        x0 = -LONG + s * wide
        cuts = [0, 0.25, 0.5, 0.75, 1]
        if s == 0:
            cuts = [0, 0.04, 0.1, 0.2, 0.35, 0.5, 0.75, 1]
        if s == stripes - 1:
            cuts = [0, 0.25, 0.5, 0.65, 0.8, 0.9, 0.96, 1]
        base = len(verts)
        for c in cuts:
            x = x0 + c * wide
            for v in vs:
                z = v * half_width(x)
                verts.append((x, 0.0, z))
                col = mix((one, two)[s % 2], rim, 0.75 * smooth(-0.75, 0.0, outside(x, z)))
                colors.append(col * (1 + shine(x, z)))
        n = len(vs)
        faces += [(base + i * n + j, base + i * n + j + 1, base + (i + 1) * n + j + 1, base + (i + 1) * n + j) for i in range(len(cuts) - 1) for j in range(n - 1)]
    for side in (-1, 1):  # the floor of the goal
        base = len(verts)
        for x in (LONG, LONG + 0.5, LONG + DEEP):
            for z in (-MOUTH, 0, MOUTH):
                verts.append((x * side, 0.006, z * side))
                colors.append(mix(two, rim, 0.25 + 0.5 * (x - LONG) / DEEP))
        faces += [(base + i * 3 + j, base + i * 3 + j + 1, base + (i + 1) * 3 + j + 1, base + (i + 1) * 3 + j) for i in range(2) for j in range(2)]
    return upward(raw(verts, faces, colors, kind))


def stroke(points, color, wide=0.14, y=0.012, kind="paint", closed=False):
    """A flat painted line through (x, z) points."""
    n = len(points)
    verts, faces = [], []
    for i, p in enumerate(points):
        a = np.array(points[i - 1] if closed or i else p, float)
        b = np.array(points[(i + 1) % n] if closed or i < n - 1 else p, float)
        d = (b - a) / np.linalg.norm(b - a)
        k = 1.0
        if 0 < i < n - 1 or closed:
            e = np.array(p) - a
            k = 1.0 / max(0.5, np.dot(d, e / np.linalg.norm(e)))
        for s in (-1, 1):
            verts.append((p[0] - d[1] * s * wide / 2 * k, y, p[1] + d[0] * s * wide / 2 * k))
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        faces.append((i * 2, i * 2 + 1, j * 2 + 1, j * 2))
    return upward(raw(verts, faces, [linear(color)] * len(verts), kind))


def dot(x, z, r, color, kind="paint", y=0.013):
    return upward(raw([(x, y, z)] + [(x + r * math.cos(a), y, z - r * math.sin(a)) for a in np.linspace(0, TAU, 14, endpoint=False)],
               [(0, i + 1, (i + 1) % 14 + 1) for i in range(14)], [linear(color)] * 15, kind))


def lines(color, kind="paint", wide=0.14, y=0.012):
    parts = [stroke([(0, -WIDE + 0.03), (0, WIDE - 0.03)], color, wide, y, kind), dot(0, 0, 0.24, color, kind, y),
             stroke([(1.75 * math.cos(a), 1.75 * math.sin(a)) for a in np.linspace(0, TAU, 40, endpoint=False)], color, wide, y, kind, True)]
    for s in (-1, 1):
        def way(points):
            return [(x * s, z) for x, z in points]
        parts.append(stroke(way([(LONG - 0.02, -MOUTH), (LONG - 0.02, MOUTH)]), color, wide, y, kind))
        for deep, z in ((2.9, 3.85), (1.25, 2.55)):
            start = LONG - CORNER + math.sqrt(CORNER ** 2 - max(0.0, z - (WIDE - CORNER)) ** 2) - 0.03
            parts.append(stroke(way([(start, -z), (LONG - deep, -z), (LONG - deep, z), (start, z)]), color, wide, y, kind))
        parts.append(dot((LONG - 2.0) * s, 0, 0.12, color, kind, y))
        most = math.acos(0.9 / 1.75)
        parts.append(stroke(way([(LONG - 2.0 - 1.75 * math.cos(a), 1.75 * math.sin(a)) for a in np.linspace(-most, most, 14)]), color, wide, y, kind))
    return parts


def skates(color, count=16, seed=3, kind="paint"):
    """Thin traces of skates and bellies on the ice."""
    rnd = random.Random(seed)
    parts = []
    while len(parts) < count:
        x, z, a, r = rnd.uniform(-9, 9), rnd.uniform(-5, 5), rnd.uniform(0, TAU), rnd.uniform(3, 7)
        long = rnd.uniform(1.2, 2.8) / r
        way = [(x + r * (math.cos(a + long * t) - math.cos(a)), z + r * (math.sin(a + long * t) - math.sin(a))) for t in np.linspace(0, 1, 6)]
        if all(outside(*p) < -0.4 for p in way):
            parts.append(stroke(way, color, 0.05, 0.008, kind))
    return parts


# --- the walls, the goals ---

def wall_path(front, step=0.46):
    """The way of one wall from goal to goal, cut off at the posts: [(x, z, nx, nz, metres)]."""
    ring = around(0.0, step, 10)
    ring = [p for p in ring if (p[1] > 0) == front and not (abs(p[0]) > LONG - 0.01 and abs(p[1]) < MOUTH + 2 * POST)]
    ring.sort(key=lambda p: -math.atan2(p[1], p[0]) if front else math.atan2(p[1], p[0]))
    z = (MOUTH + 2 * POST) * (1 if front else -1)
    ring = [(-LONG, z, -1, 0)] + ring + [(LONG, z, 1, 0)]
    out, s = [], 0.0
    for i, p in enumerate(ring):
        if i:
            s += math.hypot(p[0] - ring[i - 1][0], p[1] - ring[i - 1][1])
        out.append((*p, s))
    return out


def lump(s, seed=0.0):
    """-1..1, soft and never the same."""
    return (math.sin(s * 1.9 + seed) + 0.7 * math.sin(s * 3.3 + 2 * seed + 1) + 0.5 * math.sin(s * 5.9 + seed * 3)) / 2.2


def snow_wall(front, ice, ice_dark, ice_light, snow, seed):
    """Blue ice with a thick cap of snow whose lower edge is wavy. Its inner side stands exactly on the edge of the pitch."""
    way = wall_path(front)
    total = way[-1][4]
    verts, colors, faces = [], [], []
    rows = 11
    rnd = random.Random(seed)
    for x, z, nx, nz, s in way:
        end = smooth(0.0, 0.45, min(s, total - s))
        a, b = lump(s, seed), lump(s, seed + 4)
        high = (WALL + 0.05 + 0.055 * a) * (0.72 + 0.28 * end)
        drop, back = 0.36 + 0.075 * b, 0.34 + 0.08 * a
        streak = 0.5 + 0.5 * math.sin(s * 2.6 + seed) * math.sin(s * 0.9 + 1)
        pale = mix(ice, ice_light, 0.75 * streak + 0.2 * rnd.random())
        prof = [(0.0, 0.0, mix(ice_dark, ice, 0.2)), (0.0, 0.17, mix(ice, pale, 0.5)), (0.0, drop, pale), (0.0, drop + 0.005, mix(snow, ice, 0.35)), (0.02, drop + 0.12, snow),
                (0.10, high - 0.06, snow), (0.28, high, snow), (0.48, high - 0.015, snow), (0.66, high - 0.14, snow), (0.70, back, mix(snow, ice, 0.3)), (0.66, 0.0, ice)]
        for d, y, c in prof:
            verts.append((x + nx * (d if d < 0.3 else 0.3 + (d - 0.3) * (0.75 + 0.25 * end)), y, z + nz * d))
            colors.append(c)
    n = len(way)
    for i in range(n - 1):
        for j in range(rows - 1):
            q = (i * rows + j, (i + 1) * rows + j, (i + 1) * rows + j + 1, i * rows + j + 1)
            faces.append(q if front else q[::-1])
    a, b = tuple(range(rows)), tuple((n - 1) * rows + j for j in range(rows))
    faces += [a, b[::-1]] if front else [a[::-1], b]
    return outward(raw(verts, faces, colors, "ice"))


def goal_frame(bar, side=1, thick=POST, kind="ice", tint=None, around_=8):
    """Posts, the bar and the frame of the net. The inner edge is exactly MOUTH, TALL and DEEP."""
    r, x0, x1, top = thick, LONG, LONG + DEEP + thick, LONG + 0.85
    z, y = MOUTH + r, TALL + r

    def rod(points, radius=r):
        return paint(tube("rod", [(x * side, -zz, yy) for x, yy, zz in points], radius, M(C(bar)), around=around_, steps=1, up=(0.31, 0.2, 0.9)), kind, tint, 0.8)
    parts = []
    for s in (-1, 1):
        parts.append(rod([(x0, -0.02, z * s), (x0, y, z * s)], r))
        parts.append(rod([(x0, y, z * s), (top, y, z * s)], r * 0.75))
        parts.append(rod([(top, y, z * s), (x1, 0.05, z * s)], r * 0.75))
        parts.append(rod([(x0, 0.05, z * s), (x1, 0.05, z * s)], r * 0.75))
        for p in ((x0, y), (top, y), (x1, 0.05)):
            parts.append(paint(blob("joint", (r * 1.16,) * 3, (p[0] * side, -z * s, p[1]), M(C(bar)), around=7, rings=4), kind, tint, 0.8))
    parts.append(rod([(x0, y, -z), (x0, y, z)]))
    parts.append(rod([(top, y, -z), (top, y, z)], r * 0.75))
    parts.append(rod([(x1, 0.05, -z), (x1, 0.05, z)], r * 0.75))
    return parts


def goal_net(name, side, color, cell=0.29, wide=0.036, kind="net"):
    """Ropes as narrow ribbons with a point at every knot, so the game can make the net bulge. The origin is the middle of the goal line on the ground."""
    top, back, high = 0.85, DEEP + POST * 0.4, TALL + POST
    z = MOUTH + POST * 0.6
    slope = math.hypot(back - top, high)
    verts, faces, colors = [], [], []

    def patch(at, wide_, long_, away):
        """Ropes in both directions over a surface at(u, v), u and v in metres."""
        nu, nv = max(2, round(wide_ / cell)), max(2, round(long_ / cell))
        for flip in (False, True):
            a, b = (nv, nu) if flip else (nu, nv)
            for i in range(a + 1):
                base = len(verts)
                for j in range(b + 1):
                    for s in (-0.5, 0.5):
                        u, v = i / a, j / b
                        if flip:
                            u, v = v, min(1, max(0, u + s * wide / long_))
                        else:
                            u = u + s * wide / wide_
                        p = at(u, v)
                        verts.append(tuple(p[k] + away[k] * (0.008 if flip else 0.0) for k in range(3)))
                        colors.append(mix(color, "#8f8a90", 0.0 if (i + j) % 2 else 0.12))
                for j in range(b):
                    faces.append((base + j * 2, base + j * 2 + 1, base + j * 2 + 3, base + j * 2 + 2))
    patch(lambda u, v: ((back + (top - back) * v), high * v, (u - 0.5) * 2 * z), 2 * z, slope, (0.9, 0.3, 0))
    patch(lambda u, v: (top * v, high, (u - 0.5) * 2 * z), 2 * z, top, (0, 1, 0))
    for s in (-1, 1):
        patch(lambda u, v: (u * (back + (top - back) * v), high * v, z * s), (back + top) / 2, high, (0, 0, s))
    part = raw([(x * side + LONG * side, y, zz) for x, y, zz in verts], faces, colors, kind)
    return group(name, [part], (LONG * side, 0, 0))


# --- the surroundings ---

def ground(high, colour, reach=(0.15, 0.75, 1.5, 2.6, 4.0, 5.8, 8.0, 11, 15, 20, 27, 36, 48)):
    """Snow around the pitch in rings; high(x, z, d) and colour(x, z, d)."""
    loops = [around(d, 1.3, 7) for d in reach]
    n = len(loops[0])
    verts, colors, faces = [], [], []
    for k, loop in enumerate(loops):
        for x, z, nx, nz in loop:
            verts.append((x, high(x, z, reach[k]), z))
            colors.append(colour(x, z, reach[k]))
    for k in range(len(loops) - 1):
        faces += [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for i in range(n)]
    return upward(raw(verts, faces, colors))


class Shade:
    """Soft shadows painted on the ground, for phones without real ones."""

    def __init__(self):
        self.spots = []

    def add(self, x, z, r, much=0.5):
        self.spots.append((x, z, r, much))

    def at(self, x, z):
        k = 0.0
        for sx, sz, r, much in self.spots:
            k = max(k, much * (1 - smooth(0.45, 1.35, math.hypot(x - sx, z - sz) / r)))
        return k


def turn_at(x, z, turn, u, v):
    """The place u to the right and v in front of something that stands at (x, z) and is turned."""
    c, s = math.cos(turn), math.sin(turn)
    return x + u * c + v * s, z - u * s + v * c


def stand(x, z, turn, width, plank, plank_dark, cap, rows=3, seats=None, shade=None, rail=True, first=0.75, rise=0.52, deep=1.05, kind="paint", seed=0, gap=0.88):
    """Rows of benches; (x, z) is the middle of the front, turn as rotation.y. Adds [x, y, z, yaw] of every place to seats."""
    rnd = random.Random(seed)
    parts = []

    def grain(p, n, c):
        return c * (0.90 + 0.16 * (0.5 + 0.5 * math.sin(p.x * 7.3 + round(p.z * 9) * 2.1 + p.y * 3))) * (0.72 + 0.28 * smooth(0.0, 0.8, p.z))

    def add(size, at, what, k=kind, turn_=0.0, roll=0.0, tilt=0.0):
        parts.append(paint(box(size, at, C(what), turn_, roll, tilt), k, grain if what != cap else None))
    h = 0.0
    for r in range(rows):
        h = first + r * rise
        add((width, deep, h), (0, deep * (r + 0.5), h / 2 - 0.02), plank_dark if r % 2 else plank)
        add((width + 0.04, deep * 0.62, 0.09), (0, deep * r + deep * 0.27, h + 0.03), plank)
        count = int((width - 0.35) / gap)
        for i in range(count):
            u = (i - (count - 1) / 2) * gap + rnd.uniform(-0.06, 0.06)
            if seats is not None:
                px, pz = turn_at(x, z, turn, u, -(deep * r + deep * 0.36))
                seats.append([round(px, 3), round(h + 0.07, 3), round(pz, 3), round(turn, 3)])
        for _ in range(1):  # snow on the steps, where nobody sits
            u = rnd.uniform(-0.46, 0.46) * width
            parts.append(paint(blob("snow", (rnd.uniform(0.35, 0.8), 0.18, 0.05), (u, deep * r + deep * 0.80, h + 0.01), M(C(cap)), around=7, rings=3), kind))
    count = max(3, round(width / 0.52))
    for i in range(count):
        add((width / count * 0.86, 0.06, first * 0.98), ((i + 0.5) / count * width - width / 2, -0.02, first / 2 - 0.02), plank if i % 2 else plank_dark)
    parts.append(cap_line([(-width / 2 - 0.05, -0.04, first + 0.05), (0, -0.05, first + 0.07), (width / 2 + 0.05, -0.04, first + 0.05)], 0.085, cap, kind, 0.8, seed, step=1.5))
    back = deep * rows
    top = h + 0.85
    if rail:
        for s in (-1, 1):
            a, b = (s * width / 2, 0.02, first + 0.5), (s * width / 2, back - 0.04, top)
            parts.append(paint(log(a, b, 0.07, C(plank), 6), kind))
            parts.append(cap_line([(p[0], p[1], p[2] + 0.07) for p in (a, tuple((np.array(a) + b) / 2), b)], 0.09, cap, kind, 0.8, seed + s))
            for k in range(4):
                t = k / 3
                y = 0.02 + (back - 0.06) * t
                parts.append(paint(log((a[0], y, 0.0), (a[0], y, a[2] + (b[2] - a[2]) * t + 0.03), 0.055, C(plank_dark), 4), kind))
        parts.append(paint(log((-width / 2, back - 0.04, top), (width / 2, back - 0.04, top), 0.07, C(plank), 6), kind))
        parts.append(cap_line([(-width / 2, back - 0.04, top + 0.07), (0, back - 0.04, top + 0.08), (width / 2, back - 0.04, top + 0.07)], 0.10, cap, kind, 0.8, seed + 5))
        n = round(width / 0.9)
        for i in range(1, n):
            parts.append(paint(log(((i / n - 0.5) * width, back - 0.04, h - 0.05), ((i / n - 0.5) * width, back - 0.04, top), 0.045, C(plank_dark), 4), kind))
    move(parts, x, z, turn)
    if shade:
        for u in np.arange(-width / 2 + 0.6, width / 2, 1.3):
            for v in (-0.4, -1.8, -3.0):
                shade.add(*turn_at(x, z, turn, u, v), 1.5, 0.55)
    return parts


def cap_line(points, radius, color, kind="paint", flat=0.8, seed=0.0, around_=5, step=1.1):
    """A roll of snow lying on something, thicker here and thinner there."""
    pts = [np.array(p, float) for p in points]
    much = max(2, round(sum(np.linalg.norm(b - a) for a, b in zip(pts, pts[1:])) / step))
    long = [0.0]
    for a, b in zip(pts, pts[1:]):
        long.append(long[-1] + np.linalg.norm(b - a))
    way, size = [], []
    for k in range(much + 1):
        s = long[-1] * k / much
        way.append([np.interp(s, long, [p[i] for p in pts]) for i in range(3)])
        size.append(radius * (1 + 0.35 * lump(s * 1.6, seed)) * (0.6 if k in (0, much) else 1.0))
    return paint(tube("cap", way, size, M(C(color)), around=around_, steps=1, wide=1.0 / flat), kind)


def tree(x, z, size, green, snow, shade=None, around_=8, y=0.0, dark="#8f5a38"):
    parts = [turned([(0.30, -0.4), (0.21, 1.1)], C(dark), 5)]
    for k, (r, low, h) in enumerate(((1.50, 0.75, 1.45), (1.20, 1.70, 1.35), (0.85, 2.60, 1.60))):
        parts.append(turned([(r * 0.2, low + 0.12), (r, low), (r * 0.72, low + 0.34)], C(green), around_ + 1, 0.11, (around_ + 1) // 3, phase=k * 1.3))
        parts.append(turned([(r * 0.80, low + 0.20), (r * 0.60, low + 0.58), (0.03, low + h)], C(snow), around_ + 1, 0.12, (around_ + 1) // 3, phase=k * 1.3))
    for p in parts:
        paint(p)
    if shade:
        shade.add(x, z, 1.5 * size, 0.5)
    return move(parts, x, z, x * 7.0 + z, size, y)


def fence(points, wood, wood_dark, snow, high=0.85):
    """Posts with two planks and snow on them."""
    parts = []
    for i, (x, z) in enumerate(points):
        parts.append(paint(log((x, -z, -0.2), (x, -z, high), 0.10, C(wood_dark), 5)))
        parts.append(paint(blob("cap", (0.16, 0.16, 0.10), (x, -z, high + 0.02), M(C(snow)), around=6, rings=3)))
        if i:
            a, b = points[i - 1], (x, z)
            for y in (0.34, 0.64):
                parts.append(paint(tube("plank", [(a[0], -a[1], y), (b[0], -b[1], y + 0.02)], 0.055, M(C(wood)), around=4, steps=1)))
            parts.append(cap_line([(a[0], -a[1], 0.71), (b[0], -b[1], 0.73)], 0.06, snow, seed=i, around_=5))
    return parts


def igloo(x, z, turn, size, light, dark, inside, shade=None, y=0.0):
    """A house of blocks of snow, the door to the front."""
    parts = [paint(sheet("dome", lambda u, v: (1.0 * math.cos(TAU * u) * math.cos(v * 1.55), 1.0 * math.sin(TAU * u) * math.cos(v * 1.55), math.sin(v * 1.55) * 0.92), 16, 5, M(C(dark)), closed=True))]

    def bricks(place, rows, count, clear=lambda u, v: True, seed=1):
        rnd = random.Random(seed)
        verts, faces = [], []
        for r in range(rows):
            n = count(r)
            for i in range(n):
                u0, u1 = (i + 0.04 + 0.5 * (r % 2)) / n, (i + 0.96 + 0.5 * (r % 2)) / n
                v0, v1 = (r + 0.05) / rows, (r + 0.95) / rows
                if not clear((u0 + u1) / 2, (v0 + v1) / 2):
                    continue
                k = len(verts)
                verts.extend(place(u, v) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1)))
                faces.append((k, k + 1, k + 2, k + 3))
        part = _object("bricks", verts, faces, M(C(light)))
        tones = [rnd.uniform(0.0, 0.35) for _ in faces]
        spots = {tuple(round(q, 4) for q in v): tones[i // 4] for i, v in enumerate(verts)}
        return paint(part, "paint", lambda p, n, c: mix(c, dark, spots.get(tuple(round(q, 4) for q in p), 0.0)))

    def dome(u, v, r=1.025):
        e = v * 1.42
        return (r * math.cos(TAU * u) * math.cos(e), r * math.sin(TAU * u) * math.cos(e), r * 0.92 * math.sin(e))

    def arch(u, v, r=0.40):
        a = math.pi * u
        return (-r * math.cos(a), -0.72 - 0.68 * v, 0.06 + 1.45 * r * math.sin(a))
    parts.append(bricks(dome, 5, lambda r: (14, 14, 12, 9, 6)[r]))
    parts.append(paint(sheet("tunnel", lambda u, v: arch(u, v, 0.385), 8, 1, M(C(dark)), both=True)))
    rnd = random.Random(4)
    for r in range(2):
        for i in range(6):
            v = [arch((i + a) / 6, (r + b) / 2, 0.41) for a, b in ((0.04, 0.05), (0.04, 0.95), (0.96, 0.95), (0.96, 0.05))]
            tone = rnd.uniform(0, 0.3)
            parts.append(paint(_object("brick", v, [(0, 1, 2, 3)], M(C(light))), "paint", lambda p, n, c, t=tone: mix(c, dark, t)))
    rim = [arch(t, 1.0, 0.36) for t in np.linspace(0, 1, 9)]
    parts.append(paint(tube("rim", rim, 0.075, M(C(light)), around=6, steps=1, up=(0, 1, 0))))
    hole = [(0, -1.33, 0.05)] + [(p[0] * 0.92, -1.33, p[2]) for p in rim]
    parts.append(paint(_object("hole", hole, [(0, i, i + 1) for i in range(1, 9)], M(C(inside))), shade=0))
    if shade:
        shade.add(x, z, 1.25 * size, 0.55)
    return move(parts, x, z, turn, size, y)


def pennants(a, b, sag, count, colors, half=0.17, long=0.40):
    """Little flags on a line between two places (Godot axes); the first return is the cloth, the second the line."""
    a, b = np.array(a, float), np.array(b, float)

    def at(t):
        return a + (b - a) * t - np.array((0, sag * 4 * t * (1 - t), 0))
    verts, faces, paints = [], [], []
    for k in range(count):
        t = (k + 0.5) / count
        d = half / np.linalg.norm(b - a)
        k0 = len(verts)
        verts += [tuple(at(t - d)), tuple(at(t)), tuple(at(t + d)), tuple(at(t - d * 0.5) - (0, long * 0.5, 0)), tuple(at(t + d * 0.5) - (0, long * 0.5, 0)), tuple(at(t) - (0, long, 0))]
        faces += [(k0, k0 + 3, k0 + 1), (k0 + 1, k0 + 3, k0 + 4), (k0 + 1, k0 + 4, k0 + 2), (k0 + 3, k0 + 5, k0 + 4)]
        paints += [linear(colors[k % len(colors)])] * 6
    line = tube("line", [(p[0], -p[2], p[1]) for p in (at(t) for t in np.linspace(0, 1, 9))], 0.018, M(C("#d2a66c")), around=4, steps=1)
    return raw(verts, faces, paints, "cloth"), paint(line)


def flag_cloth(color, tip, long=1.0, high=0.56, badge=None):
    """A pennant growing from its pole along +x; its origin is on the pole. badge = parts drawn on both sides."""
    verts, faces, colors = [], [], []
    n = 7
    for i in range(n + 1):
        t = i / n
        h = high * (1 - t) ** 0.85 * 0.5
        for j in range(3):
            verts.append((long * t, (j - 1) * h - 0.06 * t, 0.0))
            colors.append(mix(color, tip, t * 0.8 + 0.1 * j))
    for i in range(n):
        faces += [(i * 3 + j, (i + 1) * 3 + j, (i + 1) * 3 + j + 1, i * 3 + j + 1) for j in range(2)]
    return [raw(verts, faces, colors, "cloth")] + (badge or [])


def write(name, data):
    os.makedirs(os.path.join(OUT, "football"), exist_ok=True)
    with open(os.path.join(OUT, "football", name + ".json"), "w") as f:
        f.write("{\n" + ",\n".join('"%s": %s' % (k, json.dumps(v)) for k, v in data.items()) + "\n}\n")


def save(name):
    """Exports everything in the scene to assets/models/football/."""
    os.makedirs(os.path.join(OUT, "football"), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "football", name + ".glb"), export_format="GLB", export_yup=True, export_apply=False, export_animations=False)
    print("model football/%s: %d triangles" % (name, sum(len(p.vertices) - 2 for o in bpy.data.objects if o.type == "MESH" for p in o.data.polygons)))


# --- the snow stadium ---

SNOW, BLUE_SNOW = "#fbfdff", "#b9d3ee"
ICE, ICE_DARK, ICE_LIGHT = "#8cc9ea", "#5b9fd0", "#d8f1fc"
PLANK, PLANK_DARK = "#bd8455", "#9a6640"
FLAGS = ("#ec5048", "#ffc93c", "#4a94de", "#4fb867", "#f58a3c")
STANDS = [(-8.25, -7.75, 0.0, 7.0), (0.0, -7.75, 0.0, 7.0), (8.25, -7.75, 0.0, 7.0), (-14.0, -2.0, 1.32, 8.0), (14.0, -2.0, -1.32, 8.0)]
CANNONS = [(-12.6, -6.7, 0.95), (12.6, -6.7, -0.95), (-12.4, 6.4, 2.2), (12.4, 6.4, -2.2)]
CORNERS = [(s * (LONG - CORNER + 3.62 * 0.707), t * (WIDE - CORNER + 3.62 * 0.707)) for t in (-1, 1) for s in (-1, 1)]


def scratches(x, z):
    """Soft lights lying across the ice."""
    a = math.sin(x * 0.55 + z * 0.9 + 0.6) * math.sin(x * 0.21 - z * 0.37 + 1.0)
    return 0.05 * a


def hills(x, z, d):
    if d < 8:
        return 0.05 * smooth(1.5, 5, d) * lump(x * 0.5 + z * 0.4, 1.0) - 0.025 * (1 - smooth(1.5, 3, d))
    a = math.atan2(z, x)
    return (d - 8) ** 1.05 * 0.17 * (1 + 0.55 * math.sin(a * 5 + 1) * math.sin(a * 3 + 0.4)) + 0.1


def main():
    import football_things as things
    reset()
    things.DETAIL[0] = 0.58
    seats, shade, parts = [], Shade(), []
    parts.append(floor("#bde4f6", "#8fcbec", "#eaf7fd", scratches))
    parts += lines("#ffffff") + skates("#e9f8ff", 14, 5)
    for front, seed in ((True, 1.0), (False, 2.6)):
        parts.append(snow_wall(front, ICE, ICE_DARK, ICE_LIGHT, SNOW, seed))
    for side in (-1, 1):
        parts += goal_frame("#7fc0e8", side, tint=lambda p, n, c: mix(c, "#dff4fd", 0.55 * max(0.0, n.z) + 0.25 * (math.sin(p.z * 5 + p.y * 4) > 0.5)))
        x = LONG * side
        for z in (-MOUTH - POST, MOUTH + POST):
            parts.append(paint(blob("cap", (0.24, 0.42, 0.13), (x, -z * 0.93, TALL + 0.26), M(C(SNOW)), around=10, rings=6), "ice"))
            parts.append(paint(blob("cap", (0.22, 0.22, 0.14), (x + side * 0.85, -z, TALL + 0.24), M(C(SNOW)), around=8, rings=5), "ice"))
            parts.append(paint(blob("foot", (0.30, 0.26, 0.15), (x + side * (DEEP + 0.15), -z * 1.03, 0.0), M(C(SNOW)), around=8, rings=5), "ice"))
    for i, (x, z, turn, width) in enumerate(STANDS):
        parts += stand(x, z, turn, width, PLANK, PLANK_DARK, SNOW, seats=seats, shade=shade, seed=i)
    cloth = []
    for i, (x, z, turn, width) in enumerate(STANDS):
        ends = []
        for s in (-1, 1):
            px, pz = turn_at(x, z, turn, s * width / 2, -3.12 if i > 2 else -2.2)
            high = 3.75 if i > 2 else 3.45
            parts.append(paint(log((px, -pz, 0), (px, -pz, high), 0.07, C(PLANK), 7)))
            parts.append(paint(blob("knob", (0.12, 0.12, 0.11), (px, -pz, high + 0.05), M(C(SNOW)), around=5, rings=3)))
            ends.append((px, high - 0.12, pz))
        hung, line = pennants(*ends, 0.42, 12 if width < 7.5 else 14, FLAGS)
        cloth.append(hung)
        parts.append(line)
    group("ClothPennants", cloth, (0, 3.6, -7.0))
    # flags on two poles and in the corners
    for k, (x, z) in enumerate(CORNERS):
        parts += move(things.flag_pole(), x, z, 0, 1.0)
        shade.add(x, z, 0.5, 0.3)
    first = group("ClothCorner1", things.fish_flag(), (0, 0, 0))
    for k, (x, z) in enumerate(CORNERS):
        if k:
            again(first, "ClothCorner%d" % (k + 1), (x, 1.36, z))
    first.location = (CORNERS[0][0], -CORNERS[0][1], 1.36)
    for x, z, turn in CANNONS:
        parts += move(things.cannon_parts(), x, z, turn, 0.95)
        shade.add(x, z, 0.8, 0.5)
    for x, z, turn in ((-12.35, -9.3, 0.5), (12.35, -9.3, -0.5)):
        parts += move(things.lamp_parts(), x, z, turn, 1.1)
        shade.add(x, z, 0.9, 0.5)
    parts += move(things.drum_parts(), -4.12, -8.2, 0.3, 1.1)
    parts += move(things.snowman_parts(), 4.12, -8.35, 0.0, 0.78)
    shade.add(-4.12, -8.2, 0.7, 0.5)
    shade.add(4.12, -8.3, 0.7, 0.5)
    parts += igloo(-16.6, -10.2, 0.75, 2.3, "#f4faff", "#a9cbe8", "#3f6f9f", shade)
    parts += igloo(17.4, -9.8, -0.75, 2.0, "#f4faff", "#a9cbe8", "#3f6f9f", shade)
    for x, z, size in ((-20.6, -7.6, 1.15), (-20.2, -13.0, 1.3), (-13.0, -13.4, 1.05), (-4.1, -12.6, 0.85), (-7.6, -14.6, 1.25), (4.1, -13.0, 1.0), (8.4, -14.8, 1.25), (12.6, -13.6, 1.05),
                       (20.8, -12.4, 1.35), (21.4, -7.0, 1.1), (-19.6, 5.2, 1.2), (19.8, 5.4, 1.2), (-22.4, 0.6, 1.3), (22.6, 0.0, 1.3), (-16.5, 10.5, 1.0), (16.8, 10.2, 1.0)):
        parts += tree(x, z, size, "#3f8f78" if int(x) % 2 else "#4fa184", SNOW, shade, y=hills(x, z, outside(x, z)) - 0.15)
    for side in (-1, 1):
        parts += fence([(side * x, z) for x, z in ((14.9, 3.6), (14.6, 5.2), (13.6, 8.4), (11.6, 9.4), (9.4, 9.7))], PLANK, PLANK_DARK, SNOW)
    for x, z, r in ((-13.3, -4.9, 0.7), (13.2, -4.8, 0.6), (-12.6, 3.7, 0.55), (12.8, 3.6, 0.6), (-12.3, -11.2, 0.9), (12.4, -11.4, 1.0), (-19.2, 2.8, 0.9), (19.0, 2.6, 0.8)):
        parts.append(paint(blob("heap", (r * 1.3, r, r * 0.55), (x, -z, 0), M(C(SNOW)), around=9, rings=4)))

    def snow(x, z, d):
        c = mix("#f1f7fd", BLUE_SNOW, 0.7 * shade.at(x, z) + 0.40 * (1 - smooth(0.6, 1.8, d)) + 0.10 + 0.32 * max(0.0, lump(x * 0.55 + z * 1.0, 2.0) * lump(x * 0.35 - z * 0.5, 0.7)))
        return mix(c, "#cfe6f8", 0.7 * smooth(14, 44, d))
    parts.append(ground(hills, snow))
    tally = {}
    for o in parts:
        key = o.name.split(".")[0]
        tally[key] = tally.get(key, 0) + count([o])
    print("model   ", sorted(tally.items(), key=lambda q: -q[1]))
    group("Stadium", parts)
    for side, name in ((-1, "NetLeft"), (1, "NetRight")):
        goal_net(name, side, "#c9b496")
    save("stadium_snow")
    write("stadium_snow", {"seats": seats, "cannons": [[x, 0.9, z, turn] for x, z, turn in CANNONS],
                           "sky": {"top": "#5aa9ea", "horizon": "#d6ecfb", "ground": "#cfe6f8"},
                           "sun": {"color": "#fff1dc", "energy": 0.72, "yaw": 0.6, "pitch": -0.95}, "ambient": {"color": "#c4dcfa", "energy": 0.62}})
    print("model   seats: %d" % len(seats))


if __name__ == "__main__":
    main()
