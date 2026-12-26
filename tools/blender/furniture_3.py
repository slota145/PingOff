"""Furniture of the ice house, sheet 3, the playroom (docs/references/house_furniture_3.jpg): assets/models/house/<id>.glb. How to: furniture_kit.py.
Run through tools/blender/build.sh, only some: "furniture_3.py train drums"."""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
from furniture_1 import beam, box, curve, disc, knob, pane_of, pillow, plank, slab, wooden  # noqa: E402
from furniture_kit import (COAL, DARK, LIGHT, WOOD, ball, build, dye, lie, look, made, marker, mesh_of, mix, place, quilt, ring, rope, sheet, sit,  # noqa: E402
                           soft, stand, stick)

PI = math.pi
RED, ORANGE, YELLOW, GREEN, BLUE = "#e2665f", "#ee9150", "#f3c658", "#62b56c", "#5599cf"  # colours of toys
METAL, RUBBER, GOLDEN = "#aab3bf", "#50525e", "#e3ae48"


# --- shapes ---

def tint(o, pick):
    """Every face gets its own colour: pick(middle, normal) -> "#rrggbb"."""
    me = o.data
    kind = me.materials[0]["kind"]
    colors = [pick(p.center, p.normal) for p in me.polygons]
    names = list(dict.fromkeys(colors))
    me.materials.clear()
    for c in names:
        me.materials.append(look(c, kind))
    for p, c in zip(me.polygons, colors):
        p.material_index = names.index(c)
    return o


def spun(profile, at=(0, 0, 0), kind="soft", around=16, sharp=42, turn=(0, 0, 0)):
    """Turned on a lathe with coloured bands: [(radius, height, colour of the band above), ...] from the bottom to the top."""
    v, f, colors = [], [], []
    for r, z, _c in profile:
        v += [(max(r, 1e-4) * math.cos(2 * PI * k / around), max(r, 1e-4) * math.sin(2 * PI * k / around), z) for k in range(around)]
    for i in range(len(profile) - 1):
        for k in range(around):
            m = (k + 1) % around
            f.append((i * around + k, i * around + m, (i + 1) * around + m, (i + 1) * around + k))
            colors.append(profile[i][2])
    if profile[0][0] > 0.001:
        f.append(tuple(reversed(range(around))))
        colors.append(profile[0][2])
    if profile[-1][0] > 0.001:
        f.append(tuple((len(profile) - 1) * around + k for k in range(around)))
        colors.append(profile[-1][2])
    o = mesh_of("spun", v, f, look(profile[0][2], kind))
    names = list(dict.fromkeys(colors))
    for c in names[1:] if names[0] == profile[0][2] else names:
        o.data.materials.append(look(c, kind))
    listed = [m["color"] for m in o.data.materials]
    for p, c in zip(o.data.polygons, colors):
        p.material_index = listed.index(c)
    return place(tidy(o, sharp), at, turn)


def tidy(o, sharp=42):
    """Points at one place become one, flat faces without a size go, edges sharper than this stay sharp."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0004)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=0.0002)
    for q in bm.faces:
        q.smooth = True
    bm.to_mesh(o.data)
    bm.free()
    o.data.use_auto_smooth, o.data.auto_smooth_angle = True, math.radians(sharp)
    return o


def rounded(points, radius, n=4):
    """A line round the points with round corners; radius: one number or one for each point."""
    out = []
    m = len(points)
    radius = [radius] * m if isinstance(radius, (int, float)) else radius
    for i in range(m):
        a, b, c = (np.array(points[(i + k) % m], float) for k in (-1, 0, 1))
        if radius[i] <= 0:
            out.append(tuple(b))
            continue
        p, q = (b + (e - b) / np.linalg.norm(e - b) * min(radius[i], np.linalg.norm(e - b) * 0.49) for e in (a, c))
        out += [tuple((1 - t) ** 2 * p + 2 * t * (1 - t) * b + t * t * q) for t in np.linspace(0, 1, n)]
    return out


def plate(lines, thick, color, at=(0, 0, 0), bevel=0.02, grow=0.0, face="y", kind="soft", edge=None):
    """A board of any outline, also with holes: lines = [outline, hole, ...] of (across, height). face = the axis it looks along (y: across = x, x: across = y)."""
    cu = bpy.data.curves.new("plate", "CURVE")
    cu.dimensions, cu.fill_mode = "2D", "BOTH"
    cu.extrude, cu.bevel_depth, cu.bevel_resolution, cu.offset = max(thick / 2 - bevel, 0.0001), bevel, 0, grow - bevel
    for line in lines:
        s = cu.splines.new("POLY")
        s.points.add(len(line) - 1)
        for p, q in zip(s.points, line):
            p.co = (q[0], q[1], 0, 1)
        s.use_cyclic_u = True
    c = bpy.data.objects.new("plate", cu)
    bpy.context.collection.objects.link(c)
    me = bpy.data.meshes.new_from_object(c.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(c)
    me.materials.clear()
    me.materials.append(look(color, kind))
    o = bpy.data.objects.new("plate", me)
    bpy.context.collection.objects.link(o)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for q in bm.faces:
        q.smooth = True
    bm.to_mesh(me)
    bm.free()
    if edge:
        tint(o, lambda p, n: color if abs(n.z) > 0.95 else edge)
    me.use_auto_smooth, me.auto_smooth_angle = True, math.radians(50)
    m = o.modifiers.new("w", "WEIGHTED_NORMAL")
    m.keep_sharp = True
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier="w")
    return place(o, at, (PI / 2, 0, PI / 2 if face == "x" else 0))


def melt(parts, triangles, voxel=0.035, rounds=8, factor=0.6):
    """Round shapes flow together into one soft skin."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    o = bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1:
        bpy.ops.object.join()
    m = o.modifiers.new("r", "REMESH")
    m.mode, m.voxel_size, m.use_smooth_shade = "VOXEL", voxel, True
    bpy.ops.object.modifier_apply(modifier="r")
    m = o.modifiers.new("s", "SMOOTH")
    m.factor, m.iterations = factor, rounds
    bpy.ops.object.modifier_apply(modifier="s")
    m = o.modifiers.new("d", "DECIMATE")
    m.ratio = min(1.0, triangles / sum(len(p.vertices) - 2 for p in o.data.polygons))
    m.use_symmetry, m.symmetry_axis = True, "X"
    bpy.ops.object.modifier_apply(modifier="d")
    for p in o.data.polygons:
        p.use_smooth = True
    return o


class Skin:
    """Finds places on the surface of an object, to put eyes and patches there."""
    def __init__(self, o):
        self.tree = BVHTree.FromPolygons([v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])

    def at(self, start, way=(0, 1, 0)):
        """The point met on the way from start, and the normal there."""
        hit, normal, _i, _d = self.tree.ray_cast(Vector(start), Vector(way).normalized())
        return hit, normal

    def patch(self, outline, color, middle, lift=0.012, rings=4, far=3.0):
        """A piece of cloth sewn on the front: outline = (x, z) round the middle (x, z)."""
        n = len(outline)
        v = []
        for j in range(rings + 1, -1, -1):  # the last ring goes down into the surface: a clean edge
            for a, b in outline if j else [(0, 0)]:
                x, z = middle[0] + a * min(1.0, j / rings), middle[1] + b * min(1.0, j / rings)
                hit, normal = self.at((x, -far, z))
                if hit is None:
                    hit, normal = self.tree.find_nearest(Vector((x, 0, z)))[:2]
                v.append(tuple(hit + normal * (lift if j <= rings else -0.015)))
        f = [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in range(rings) for k in range(n)]
        f += [(rings * n + k, rings * n + (k + 1) % n, (rings + 1) * n) for k in range(n)]
        o = mesh_of("patch", v, f, look(color))
        if sum(p.normal.y * p.area for p in o.data.polygons) > 0:
            o.data.flip_normals()
        return o


def oval(a, b, n=14, tilt=0.0):
    return [(a * math.cos(t) * math.cos(tilt) - b * math.sin(t) * math.sin(tilt), a * math.cos(t) * math.sin(tilt) + b * math.sin(t) * math.cos(tilt)) for t in np.linspace(0, 2 * PI, n, endpoint=False)]


def flat(points, color, kind="soft", up=None):
    """One flat face; up = where it looks."""
    o = mesh_of("flat", [tuple(p) for p in points], [tuple(range(len(points)))], look(color, kind))
    if up is not None and o.data.polygons[0].normal.dot(Vector(up)) < 0:
        o.data.flip_normals()
    return o


def star(radius, inner=0.5, points=5, turn=0.0):
    return [((radius if k % 2 == 0 else radius * inner) * math.sin(turn + PI * k / points), (radius if k % 2 == 0 else radius * inner) * math.cos(turn + PI * k / points)) for k in range(points * 2)][::-1]


def cushioned(profile, colors, columns, sink=0.016, first=0.0):
    """A soft ring sewn of pieces: profile = closed line (radius, height), colours of the pieces counted from first. Seams lie deeper and are darker."""
    count, m = len(colors), len(profile)
    ts = [0.0, 0.05] + list(np.linspace(0, 1, columns + 1)[1:-1]) + [0.95, 1.0]
    mid = np.mean(profile, axis=0)
    parts = []
    for s, color in enumerate(colors):
        v = []
        for t in ts:
            a = first + 2 * PI * (s + t) / count
            for p in profile:
                q = np.array(p, float)
                if t in (0.0, 1.0):
                    d = q - mid
                    q = q - d / np.linalg.norm(d) * sink
                v.append((q[0] * math.cos(a), q[0] * math.sin(a), max(q[1], 0.0)))
        f = [(i * m + k, (i + 1) * m + k, (i + 1) * m + (k + 1) % m, i * m + (k + 1) % m) for i in range(len(ts) - 1) for k in range(m)]
        o = mesh_of("piece", v, shapes._outwards(v, [list(q) for q in f]), look(color))
        ends = set(range(m)) | set(range((len(ts) - 1) * m, len(ts) * m))
        me = o.data
        me.use_auto_smooth, me.auto_smooth_angle = True, math.radians(75)
        me.calc_normals_split()
        dye(o)
        for loop, d in zip(me.loops, me.color_attributes["Color"].data):
            c = np.array(d.color[:3])
            n = me.vertices[loop.vertex_index].normal
            c = mix(mix(c, "#ffffff", 0.16 * max(0.0, n.z) ** 2), "#4a3a6e", 0.20 * max(0.0, 0.35 - n.z))
            if loop.vertex_index in ends:
                c = mix(c, "#5a3b58", 0.42)
            d.color = (*c, 1.0)
        parts.append(o)
    return parts


def hub(name="Body"):
    """Everything moves: only an empty node that holds the pieces together."""
    return marker(name, (0, 0, 0))


# --- jumping, sliding, rocking ---

def minitramp():
    parts = []
    line = [(1.02, 0.44), (1.045, 0.48), (1.03, 0.535), (0.97, 0.565), (0.80, 0.560), (0.755, 0.535), (0.75, 0.46), (0.80, 0.44)]
    parts += cushioned(line, (ORANGE, RED, ORANGE, BLUE, ORANGE, BLUE, ORANGE, BLUE), 5, first=-PI * 3 / 8)
    for k in range(6):
        a = PI / 3 * k
        x, y = 0.93 * math.cos(a), 0.93 * math.sin(a)
        parts.append(spun([(0.062, 0.0, RUBBER), (0.066, 0.02, RUBBER), (0.052, 0.13, RUBBER), (0.036, 0.131, METAL), (0.036, 0.47, METAL)], (x, y, 0), around=9))
    parts.append(ring((0, 0, 0.45), 0.93, 0.03, METAL, count=24, around=6))
    body = made("Body", parts)
    rings, n = (1.0, 0.9, 0.66, 0.36), 28  # hangs down a little: scale.y makes it deeper, 0 is flat, below 0 it swells up

    def deep(r):
        return -0.05 * (1 - r * r) ** 1.3
    v = [(0.765 * r * math.cos(2 * PI * k / n), 0.765 * r * math.sin(2 * PI * k / n), 0.52 + deep(r)) for r in rings for k in range(n)] + [(0, 0, 0.52 + deep(0))]
    f = [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in range(3) for k in range(n)] + [(3 * n + k, 3 * n + (k + 1) % n, 4 * n) for k in range(n)]
    mat = mesh_of("mat", v, f, look("#4b4d55"))
    dye(mat, lambda p, m, c: mix(mix(c, "#7a7568", 0.65 * math.exp(-((p.x - 0.1) ** 2 + (p.y - 0.15) ** 2) * 5)), "#2f3038", 0.8 * max(0.0, math.hypot(p.x, p.y) - 0.62) / 0.15))
    made("Mat", [mat], (0, 0, 0.52), body)
    stand((0, 0, 0.475), 0, body)  # in the middle of the mat: here it jumps


def ballpit():
    line = [(1.12, 0.0), (1.27, 0.03), (1.315, 0.22), (1.315, 0.52), (1.27, 0.66), (1.17, 0.715), (1.06, 0.67), (1.01, 0.56), (1.0, 0.10)]
    parts = cushioned(line, (YELLOW, BLUE, YELLOW, RED, YELLOW, BLUE, YELLOW, RED), 5, first=-PI * 3 / 8)
    n = 24
    parts.append(dye(mesh_of("floor", [(1.03 * math.cos(2 * PI * k / n), 1.03 * math.sin(2 * PI * k / n), 0.34) for k in range(n)], [tuple(range(n))], look("#8b5f78"))))
    body = made("Body", parts)
    rnd = np.random.default_rng(4)
    r = 0.128
    spots = [(0.0, 0.0)]
    for far, count in ((0.245, 6), (0.485, 12), (0.71, 18), (0.885, 21)):
        spots += [(far * math.cos(2 * PI * k / count + far * 5), far * math.sin(2 * PI * k / count + far * 5)) for k in range(count)]
    paints = (RED, YELLOW, GREEN, BLUE, "#ee8f6a", YELLOW, GREEN, BLUE, RED)
    waves, loose, last = [[], [], []], [], -1
    for i, (x, y) in enumerate(spots):
        k = int(rnd.integers(0, len(paints)))
        k = (k + 1) % len(paints) if k == last else k
        last = k
        z = 0.445 + rnd.uniform(-0.03, 0.045)
        free = i % 5 == 2 and len(loose) < 12
        if free:
            o = ball((x, y, z + 0.05), r, paints[k], around=9, rings=6)
        else:  # only the upper half is seen
            o = sheet("ball", lambda u, v: tuple(np.array((x, y, z)) + r * np.array((math.cos(2 * PI * u) * math.cos(v * PI / 2 * 1.15 - 0.23), math.sin(2 * PI * u) * math.cos(v * PI / 2 * 1.15 - 0.23), math.sin(v * PI / 2 * 1.15 - 0.23)))), 9, 3, look(paints[k]), closed=True)
            if o.data.polygons[0].normal.dot(o.data.polygons[0].center - Vector((x, y, z))) < 0:
                o.data.flip_normals()
        dye(o, lambda p, m, c: mix(mix(c, "#ffffff", 0.55 * max(0.0, m.x * -0.35 + m.y * -0.35 + m.z * 0.87) ** 7), "#4a2f5e", 0.40 * max(0.0, 0.45 - m.z)))
        if free:
            loose.append((o, (x, y, z + 0.05)))
        else:
            waves[i % 3].append(o)
    for i, some in enumerate(waves):
        made("Wave%d" % i, some, (0, 0, 0.4), body)
    for i, (o, at) in enumerate(loose):
        made("Ball%d" % i, [o], at, body)
    sit((-0.47, 0.06, 0.27), 0.12, body)
    sit((0.47, 0.06, 0.27), -0.12, body)


def houseslide():
    mint, yellow = "#6cc5ae", "#f5c964"
    parts = []
    # both sides: legs with an arch, a handle on top
    line = [(1.44, 0.0), (1.42, 0.10), (1.24, 0.70), (1.13, 1.15), (1.10, 1.50), (1.06, 1.80), (0.78, 1.93), (0.50, 1.80), (0.46, 1.50), (0.38, 1.25), (0.33, 1.05), (0.30, 0.6), (0.30, 0.0), (0.54, 0.0),
            (0.545, 0.45), (0.62, 0.68), (0.76, 0.77), (0.92, 0.70), (1.03, 0.45), (1.17, 0.0)]
    line = rounded(line, [0.05, 0.06, 0.2, 0.2, 0.12, 0.2, 0.2, 0.2, 0.12, 0.15, 0.1, 0.15, 0.05, 0.05, 0.15, 0.10, 0.08, 0.10, 0.15, 0.05], 5)
    hole = rounded([(0.59, 1.42), (0.99, 1.42), (0.965, 1.71), (0.78, 1.81), (0.605, 1.71)], [0.07, 0.07, 0.14, 0.14, 0.14], 5)
    for s in (-1, 1):
        o = plate([line, hole], 0.10, mint, (s * 0.545, 0, 0), bevel=0.022, face="x")
        dye(o, lambda p, n, c: mix(mix(c, "#b4ecd9", 0.5 * max(0.0, n.z) + (0.35 if 0.2 < abs(n.x) < 0.97 else 0.0)), "#2f7f86", 0.30 * max(0.0, 0.5 - p.z) + 0.25 * max(0.0, -n.z)))
        parts.append(o)
        for y, z in ((0.56, 1.22), (0.94, 1.17)):
            parts.append(disc((0, 0, 0), 0.050, 0.03, GOLDEN, around=10, bevel=0.012))
            place(parts[-1], (s * 0.59, y, z), (0, 0, s * PI / 2))
            parts.append(place(box((0, 0, 0), (0.016, 0.07, 0.016), "#a8752c", bevel=0.0), (s * 0.622, y, z), (0.7 * s, 0, 0)))
    parts.append(box((0, 0.70, 1.05), (1.02, 0.80, 0.08), mint, bevel=0.02))
    for z, y in ((0.27, 1.27), (0.55, 1.19), (0.83, 1.12)):
        parts.append(box((0, y, z), (1.02, 0.17, 0.06), yellow, bevel=0.018, turn=(0.05, 0, 0)))
    # the slide: a bent channel
    way = curve([(0.36, 1.13), (0.22, 1.10), (-0.05, 0.93), (-0.42, 0.55), (-0.75, 0.27), (-1.06, 0.13), (-1.42, 0.085)], 17)
    half = [(-0.575, -0.055), (-0.60, -0.02), (-0.60, 0.17), (-0.585, 0.205), (-0.545, 0.215), (-0.505, 0.20), (-0.49, 0.16), (-0.485, 0.05), (-0.44, 0.0)]
    section = half + [(-x, h) for x, h in reversed(half)]
    m = len(section)
    v, rows = [], []
    for i, p in enumerate(way):
        t = way[min(i + 1, len(way) - 1)] - way[max(i - 1, 0)]
        t = t / np.linalg.norm(t)
        up = np.array((t[1], -t[0]))  # t points down and to the front
        rows.append((p, up, math.atan2(-t[1], -t[0])))
        end = (0.60, 0.92, 1.0)[min(i, 2)] * (0.80 if i == len(way) - 1 else 1.0)
        for x, h in section:
            q = p + up * (h * end if h > 0.05 else h)
            v.append((x, q[0], 0.0 if h < 0 and i > 12 else max(q[1], 0.0)))  # stands on the floor below
    f = [[i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k] for i in range(len(way) - 1) for k in range(m)] + [list(range(m))[::-1], list(range((len(way) - 1) * m, len(way) * m))]
    slide = mesh_of("slide", v, shapes._outwards(v, f), look(yellow))
    slide.data.use_auto_smooth, slide.data.auto_smooth_angle = True, math.radians(60)

    def shade(p, n, c):
        if abs(p.x) < 0.47 and n.z > 0.3:
            return mix(mix(c, "#fff0b8", 0.75 * math.exp(-((p.z - 0.62) / 0.20) ** 2)), "#e9b250", 0.35 * max(0.0, abs(p.x) - 0.3) / 0.17)
        return mix(mix(c, "#fbe09a", 0.6 * max(0.0, n.z)), "#c98a35", 0.42 * abs(n.x) + 0.3 * max(0.0, -n.z))
    parts.append(dye(slide, shade))
    body = made("Body", parts)
    marker("Top", (0, 0.72, 1.09), 0, body)
    for i, k in enumerate((1, 3, 5, 7, 9, 11, 13, 15)):  # the way down: the origin lies on the slide, up is away from it
        p, up, a = rows[k]
        o = marker("Slide%d" % i, (0, p[0], p[1]))
        o.rotation_euler = (a, 0, 0)
        bpy.context.view_layer.update()
        o.parent = body
    marker("Bottom", (0, -1.75, 0), 0, body)
    stand((0, 1.75, 0), 0, body)


def rockseal():
    gray, pale, dark = "#9badbd", "#e6eaee", "#5d7088"
    far = 1.65
    head = np.array((0, -0.50, 1.13))
    skin = [ball(head, (0.385, 0.37, 0.36), gray, around=24, rings=16), ball((0, -0.60, 0.99), (0.33, 0.29, 0.23), gray, around=20, rings=12),
            ball((0, -0.44, 0.68), (0.37, 0.34, 0.44), gray, around=20, rings=14), ball((0, -0.14, 0.50), (0.40, 0.54, 0.34), gray, around=20, rings=14),
            ball((0, 0.32, 0.49), (0.35, 0.46, 0.29), gray, around=20, rings=12, rot=(0.12, 0, 0)), ball((0, 0.66, 0.58), (0.23, 0.26, 0.20), gray, around=16, rings=10, rot=(0.6, 0, 0))]
    for s in (-1, 1):
        skin.append(ball((s * 0.43, -0.37, 0.36), (0.09, 0.17, 0.30), gray, around=14, rings=10, rot=(0.25, -s * 0.50, 0)))
        skin.append(ball((s * 0.50, -0.47, 0.18), (0.13, 0.23, 0.065), gray, around=14, rings=8, rot=(0, 0, s * 0.30)))
    seal = melt(skin, 1150, 0.030, 14)
    find = Skin(seal)
    rnd = np.random.default_rng(3)
    freckles = [(rnd.uniform(-0.25, 0.25), rnd.uniform(-0.1, 0.5)) for _ in range(16)]

    def shade(p, n, c):
        c = mix(mix(c, "#b3c2d3", 0.55 * max(0.0, n.z)), dark, 0.36 * max(0.0, -n.z) + 0.10 * max(0.0, n.y))
        return c
    dye(seal, shade)
    parts = [seal, find.patch([(0.235 * math.cos(t) * (1.0 - 0.12 * math.sin(t)), 0.30 * math.sin(t)) for t in np.linspace(0, 2 * PI, 18, endpoint=False)], pale, (0, 0.53), 0.014, 4)]
    for x, y in freckles:
        hit, n = find.at((x, y, 2.0), (0, 0, -1))
        if hit is not None and hit.z < 0.95:
            parts.append(place(ball((0, 0, 0), (0.020, 0.014, 0.004), "#7c8fa6", around=6, rings=4), hit))
    for s in (-1, 1):
        hit, n = find.at((s * 0.165, -3, 1.13))
        a = math.atan2(n.x, -n.y)
        parts.append(place(ball((0, 0, 0), (0.056, 0.026, 0.070), "#2b2a35", "shine", 12, 8), hit - n * 0.006, (0, 0, a)))
        parts.append(ball(tuple(hit + n * 0.017 + Vector((-0.016, 0, 0.024))), 0.017, "#ffffff", "glow", 7, 5))
        parts.append(ball(tuple(hit + n * 0.017 + Vector((0.018, 0, -0.024))), 0.009, "#ffffff", "glow", 6, 4))
        hit, n = find.at((s * 0.145, -3, 1.275))
        parts.append(place(ball((0, 0, 0), (0.026, 0.010, 0.009), "#4a5b70", around=7, rings=4), hit, (0, s * 0.35, a)))
        muzzle, n = find.at((s * 0.070, -3, 0.965))
        parts.append(soft(ball(tuple(muzzle + n * 0.004), (0.108, 0.050, 0.085), "#e2e7ec", around=12, rings=8), much=0.12))
        mouth = [(0.0, 1.0), (0.0, 0.955), (s * 0.03, 0.922), (s * 0.075, 0.925), (s * 0.108, 0.965)]
        line = []
        for x, z in mouth:
            line.append((x, float(muzzle.y) - 0.045 + 0.32 * x * x * 7, z))
        parts.append(rope(line, 0.0065, "#4a4553", around=5, steps=2))
        for k, (dx, dz) in enumerate(((0.24, 0.05), (0.26, -0.01), (0.22, -0.075))):
            foot = Vector((s * 0.115, float(muzzle.y) - 0.022, 0.975 - 0.02 * k))
            parts.append(rope([foot, foot + Vector((s * dx * 0.5, 0.02, dz * 0.4 + 0.012)), foot + Vector((s * dx, 0.09, dz))], [0.005, 0.004, 0.0025], "#5a6474", around=4, steps=2))
    parts.append(ball((0, float(muzzle.y) - 0.026, 1.030), (0.056, 0.030, 0.036), "#34343f", "shine", 10, 7))
    parts.append(stick((-0.585, -0.38, 1.08), (0.585, -0.38, 1.08), 0.044, "#eed9b2", around=11))
    parts += [knob((s * 0.585, -0.38, 1.08), 0.049, "#f3e2c0") for s in (-1, 1)]
    dye(parts[-1]), dye(parts[-2])
    for s in (-1, 1):
        line = [(s * 0.42, far * math.sin(a), 0.062 + far * (1 - math.cos(a))) for a in np.linspace(-0.60, 0.60, 13)]
        parts.append(wooden(beam(line, 0.11, [0.09] + [0.125] * 11 + [0.09], WOOD), "y", seed=s))
        parts += [place(disc((0, 0, 0), 0.022, 0.012, DARK, around=8), (s * 0.474, y, 0.075 + far * (1 - math.cos(y / far))), (0, 0, s * PI / 2)) for y in (-0.52, 0.55)]
    for y in (-0.52, 0.10, 0.62):
        parts.append(plank((0, y, 0.135 + far * (1 - math.cos(math.asin(y / far)))), (0.86, 0.13, 0.045), LIGHT))
    rock = made("Rock", parts, (0, 0, far))
    tail = [ball((0, 0.80, 0.70), (0.155, 0.22, 0.125), gray, around=16, rings=10, rot=(0.9, 0, 0))]
    for s in (-1, 1):
        tail.append(ball((s * 0.12, 0.92, 0.88), (0.15, 0.065, 0.19), gray, around=14, rings=10, rot=(-0.25, s * 0.70, 0)))
        tail.append(ball((s * 0.25, 0.96, 0.98), (0.15, 0.050, 0.17), gray, around=14, rings=9, rot=(-0.25, s * 0.90, 0)))
    tail = melt(tail, 560, 0.022, 8)
    dye(tail, shade)
    made("Tail", [tail], (0, 0.68, 0.60), rock)
    sit((0, 0.33, 0.745), 0, rock)


def on_track(o, angle, far):
    """Something built round the origin and driving to -X comes to its place on the round track."""
    return place(o, (far * math.cos(angle), far * math.sin(angle), 0), (0, 0, angle - PI / 2))


def wheel(at, radius, rim, middle, thick=0.05, side=1):
    o = spun([(radius, 0, rim), (radius, thick * 0.7, rim), (radius * 0.86, thick, rim), (radius * 0.52, thick * 0.92, middle), (radius * 0.42, thick * 1.25, middle)], (0, 0, 0), around=12)
    return place(o, at, (-side * PI / 2, 0, 0))


def train():
    far, inner, outer = 1.09, 0.955, 1.225
    parts = []
    for k in range(26):
        a = 2 * PI * (k + 0.5) / 26
        o = plank((0, 0, 0.022), (0.46, 0.095, 0.044), WOOD if k % 3 else LIGHT, bevel=0.0, seed=k)
        parts.append(place(o, (far * math.cos(a), far * math.sin(a), 0), (0, 0, a)))
    n = 44
    for r in (inner, outer):
        cut = ((r - 0.028, 0.044), (r - 0.016, 0.09), (r + 0.016, 0.09), (r + 0.028, 0.044))
        v = [(q * math.cos(2 * PI * k / n), q * math.sin(2 * PI * k / n), z) for k in range(n) for q, z in cut]
        f = [[k * 4 + i, k * 4 + i + 1, (k + 1) % n * 4 + i + 1, (k + 1) % n * 4 + i] for k in range(n) for i in range(3)]
        o = mesh_of("rail", v, f, look("#8b94a3"))
        if o.data.polygons[1].normal.z < 0:
            o.data.flip_normals()
        o.data.use_auto_smooth, o.data.auto_smooth_angle = True, math.radians(40)
        parts.append(dye(o, lambda p, m, c: mix(mix(c, "#c8ced8", 0.7 * max(0.0, m.z) ** 3), "#5b6475", 0.5 * max(0.0, 0.8 - m.z))))
    body = made("Body", parts)
    z0 = 0.09
    red, deep = "#dc5f55", "#a93f42"

    def join_at(name, things, angle, to):
        for o in things:
            soft(o, much=0.16, high=0.25)
            on_track(o, angle, far)
        return made(name, things, (0, 0, 0), to)

    here = 2.42
    e = [box((0.03, 0, z0 + 0.145), (0.62, 0.24, 0.07), "#4d6f94", bevel=0.015, segments=1)]
    e.append(spun([(0.125, -0.004, red), (0.135, 0.0, red), (0.142, 0.015, red), (0.142, 0.055, BLUE), (0.142, 0.20, YELLOW), (0.142, 0.42, YELLOW)], (-0.285, 0, z0 + 0.31), around=16, turn=(0, PI / 2, 0)))
    e += [ring((-0.285 + q, 0, z0 + 0.31), 0.143, 0.010, c, count=16, around=5, flat="x") for q, c in ((0.055, deep), (0.20, GOLDEN))]
    e.append(ball((-0.30, 0, z0 + 0.31), (0.030, 0.072, 0.072), "#f8dfa8", around=10, rings=6))
    e.append(spun([(0.04, 0.0, GOLDEN), (0.045, 0.06, GOLDEN), (0.030, 0.08, GOLDEN), (0.032, 0.10, GOLDEN), (0.0, 0.115, GOLDEN)], (0.02, 0, z0 + 0.43), "shine", 10))
    cab = box((0.225, 0, z0 + 0.36), (0.25, 0.30, 0.42), YELLOW, bevel=0.018, segments=1)
    e.append(cab)
    for s in (-1, 1):
        e += [box((0.225, s * 0.150, z0 + 0.42), (0.15, 0.014, 0.16), "#c98f3b", bevel=0.0), box((0.225, s * 0.153, z0 + 0.42), (0.115, 0.018, 0.125), "#8fd0de", bevel=0.0),
              place(flat([(-0.04, 0, -0.02), (-0.01, 0, -0.05), (0.045, 0, 0.03), (0.02, 0, 0.055)], "#d9f2f5", up=(0, s, 0)), (0.215, s * 0.1635, z0 + 0.42))]
    e.append(box((0.225, 0, z0 + 0.245), (0.26, 0.31, 0.03), "#d99a43", bevel=0.0))
    roof = [(0.205 * math.sin(a), 0.105 * math.cos(a) - 0.02) for a in np.linspace(1.35, -1.35, 9)] + [(-0.20, -0.025), (0.20, -0.025)]
    e.append(place(slab(roof, -0.18, 0.18, red, bevel=0.014, edge="#ec8a78"), (0.225, 0, z0 + 0.585), (0, 0, PI / 2)))
    top, low = [(-0.34, -0.105, z0 + 0.14), (-0.34, 0.105, z0 + 0.14)], [(-0.44, -0.145, z0 + 0.0), (-0.44, 0.145, z0 + 0.0)]
    for k in range(6):  # sweeps the way clear
        t = k / 5
        a, b = (np.array(q[0]) * (1 - t) + np.array(q[1]) * t for q in (top, low))
        nose = 0.05 * (1 - (2 * t - 1) ** 2)
        e.append(beam([a - (nose * 0.4, 0, 0), b - (nose, 0, 0)], 0.056, 0.035, red if k % 2 else "#c94f4b", side=(0, 1, 0)))
    e += [box((-0.32, 0, z0 + 0.135), (0.07, 0.27, 0.05), red, bevel=0.01, segments=1), box((-0.41, 0, z0 + 0.0), (0.09, 0.31, 0.03), deep, bevel=0.008, segments=1)]
    for s in (-1, 1):
        e += [wheel((x, s * 0.112, z0 + 0.075), 0.078, red, "#f0a08c", 0.045, s) for x in (-0.21, -0.025)]
        e.append(stick((-0.21, s * 0.172, z0 + 0.075), (0.20, s * 0.172, z0 + 0.10), 0.012, METAL, around=5))
    engine = join_at("Engine", e, here, body)
    chimney = spun([(0.046, 0.0, "#3f7db4"), (0.044, 0.15, "#3f7db4"), (0.050, 0.155, BLUE), (0.075, 0.175, BLUE), (0.078, 0.23, BLUE), (0.060, 0.232, "#2f4a66"), (0.055, 0.20, "#2f4a66")], (-0.18, 0, z0 + 0.435), around=12)
    foot = Matrix.Rotation(here - PI / 2, 4, "Z") @ Vector((-0.18, 0, z0 + 0.435)) + Vector((far * math.cos(here), far * math.sin(here), 0))
    soft(chimney, much=0.16)
    made("Chimney", [on_track(chimney, here, far)], tuple(foot), engine)
    marker("Smoke", tuple(foot + Vector((0, 0, 0.24))), 0, engine)
    drive = []
    for s in (-1, 1):
        w = [wheel((0, s * 0.125, 0), 0.118, red, "#f0a08c", 0.05, s)]
        w += [disc((0, 0, 0), 0.016, 0.01, "#f7d9a0", around=6)]
        place(w[1], (0.066, s * 0.175, 0), (0, 0, 0 if s < 0 else PI))
        drive += w
    drive.append(stick((0, -0.12, 0), (0, 0.12, 0), 0.02, METAL, around=6))
    for o in drive:
        soft(o, much=0.1)
    axle = made("Drive", drive, (0, 0, 0))  # driving forward turns it round its own Y (in Godot: +Z)
    axle.location = Matrix.Rotation(here - PI / 2, 4, "Z") @ Vector((0.215, 0, z0 + 0.115)) + Vector((far * math.cos(here), far * math.sin(here), 0))
    axle.rotation_euler = (0, 0, here - PI / 2)
    bpy.context.view_layer.update()
    axle.parent = engine
    axle.matrix_parent_inverse = engine.matrix_world.inverted()
    for i, (color, shadow, angle) in enumerate((("#ee9d52", "#c97a3c", here - 0.62), ("#e0665b", "#b4494a", here - 1.17))):
        w = [box((0, 0, z0 + 0.135), (0.42, 0.20, 0.05), "#4a4f5c", bevel=0.0), box((0, 0, z0 + 0.275), (0.42, 0.29, 0.23), color, bevel=0.018, segments=1)]
        rim = plate([rounded(pane_of(0.245, 0.18, 0.02, 2), 0.0), [(a, b) for a, b in pane_of(0.185, 0.12, 0.01, 2)]], 0.055, YELLOW, bevel=0.010)
        place(rim, (0, 0, 0), (-PI / 2, 0, 0))
        w.append(place(rim, (0, 0, z0 + 0.41)))
        inside = [flat([(-0.186, -0.121, z0 + 0.392), (0.186, -0.121, z0 + 0.392), (0.186, 0.121, z0 + 0.392), (-0.186, 0.121, z0 + 0.392)], shadow, up=(0, 0, 1))]
        w += [dye(o, lambda p, m, c: mix(c, "#7a4326", 0.45)) for o in inside]
        for s in (-1, 1):
            w += [wheel((x, s * 0.112, z0 + 0.075), 0.078, "#4a4f5c", "#9aa3b0", 0.05, s) for x in (-0.125, 0.125)]
        w += [stick((-0.31, 0.0, z0 + 0.135), (-0.20, 0, z0 + 0.135), 0.022, "#5b6475", around=6), ball((-0.31, 0, z0 + 0.135), 0.035, "#4a4f5c", around=7, rings=5)]
        join_at("Wagon%d" % i, w, angle, body)
    sit((0, 0.06, 0.0), 0, body)  # in the middle: the train goes round it
    stand((0, -1.85, 0), PI, body)



# --- drums, dolls, blocks, toys ---

def drum(radius, high, lugs, paint="#e0614f", around=18, both=True):
    """Standing on its lower edge round the origin: red shell, bright hoops, pale skin."""
    r, h = radius, high
    skin, hoop = "#f8ecd2", "#b9c1cb"
    line = [(r * 0.90, 0.012, skin), (r, 0.0, hoop), (r * 1.045, 0.01, hoop), (r * 1.045, 0.05, hoop), (r, 0.055, paint), (r, h - 0.055, hoop), (r * 1.045, h - 0.05, hoop), (r * 1.045, h - 0.005, hoop), (r * 0.985, h, hoop),
            (r * 0.95, h - 0.016, skin), (0, h - 0.012, skin)]
    o = spun(line, around=around)

    def shade(p, n, c):
        side = math.hypot(n.x, n.y)
        shine = max(0.0, n.x * -0.55 + n.y * -0.83) ** 5
        c = mix(c, "#ffffff", 0.30 * shine * side)
        if n.z > 0.8 and math.hypot(p.x, p.y) < r * 0.97:
            return mix(c, "#d9b98a", 0.5 * (math.hypot(p.x, p.y) / r) ** 4)
        return mix(c, "#4a2f4a", 0.22 * max(0.0, -n.z) + 0.10 * side * (1 - p.z / h))
    parts = [dye(o, shade)]
    for k in range(lugs):
        a = 2 * PI * (k + 0.5) / lugs - PI / 2
        for z in ((0.0, h) if both else (h,)):
            q = 0.065 if h > 0.2 else 0.04
            z = z - q * 1.5 - 0.02 if z else 0.035
            parts.append(place(box((0, 0, 0), (0.026, 0.026, q + 0.03), "#c9d0d8", bevel=0.0), ((r + 0.022) * math.cos(a), (r + 0.022) * math.sin(a), z + q * 0.5), (0, 0, a)))
    return parts


def tripod(at, tall, radius, low=0.20, turn=0.3, thick=0.020):
    """A stand on three legs with rubber feet."""
    x, y = at
    parts = [stick((x, y, low * 0.4), (x, y, tall), thick, METAL, around=7), spun([(thick * 1.7, 0, "#8d96a4"), (thick * 1.7, 0.05, "#8d96a4")], (x, y, low), around=8)]
    for k in range(3):
        a = turn + 2 * PI * k / 3
        end = (x + radius * math.cos(a), y + radius * math.sin(a), 0.03)
        parts.append(stick((x, y, low + 0.03), end, thick * 0.8, METAL, around=6))
        parts.append(ball(end, (0.036, 0.036, 0.03), RUBBER, around=6, rings=4))
    return parts


def drums():
    def moved(parts, at, turn=(0, 0, 0)):
        for o in parts:
            soft(o, much=0.10)
            place(o, at, turn)
        return parts

    parts = []
    # stands, legs of the bass drum, the pedal
    parts += tripod((-0.76, -0.30), 1.46, 0.30, turn=-0.5)
    parts.append(stick((-0.76, -0.30, 1.44), (-0.93, -0.42, 1.26), 0.016, METAL, around=6))
    parts.append(knob((-0.76, -0.30, 1.46), 0.038, "#8d96a4", "soft"))
    parts += tripod((0.62, 0.36), 0.80, 0.27, turn=0.5)
    for k in range(3):
        a = 0.9 + 2 * PI * k / 3
        x, y = -0.62 + 0.27 * math.cos(a), 0.26 + 0.27 * math.sin(a)
        parts += [stick((x, y, 0.03), (x, y, 0.40), 0.016, METAL, around=6), ball((x, y, 0.03), (0.032, 0.032, 0.03), RUBBER, around=6, rings=4)]
    for s in (-1, 1):
        parts += [stick((0.02 + s * 0.36, -0.02, 0.30), (0.02 + s * 0.50, -0.14, 0.03), 0.018, METAL, around=6), ball((0.02 + s * 0.50, -0.14, 0.03), (0.034, 0.034, 0.03), RUBBER, around=6, rings=4)]
    parts += [stick((0.02, 0.24, 0.80), (0.02, 0.24, 1.10), 0.030, METAL, around=8), stick((-0.22, 0.26, 1.06), (0.26, 0.26, 1.06), 0.022, METAL, around=7), box((0.02, 0.24, 1.06), (0.10, 0.08, 0.09), "#8d96a4", bevel=0.015, segments=1),
              spun([(0.06, 0.0, "#8d96a4"), (0.05, 0.03, "#8d96a4")], (0.02, 0.24, 0.855), around=10)]
    parts += [box((0.02, -0.42, 0.015), (0.15, 0.42, 0.03), "#8d96a4", bevel=0.008, segments=1), stick((-0.06, -0.245, 0.02), (-0.06, -0.245, 0.17), 0.012, METAL, around=5), stick((0.10, -0.245, 0.02), (0.10, -0.245, 0.17), 0.012, METAL, around=5),
              stick((-0.07, -0.245, 0.16), (0.11, -0.245, 0.16), 0.012, METAL, around=5)]
    body = made("Body", parts)
    # every drum shakes on its own, the pivot is where it is held
    big = drum(0.43, 0.46, 8, around=22)
    made("Bass", moved(big, (0.02, 0.36, 0.445), (PI / 2, 0, 0)), (0.02, 0.24, 0.02), body)
    made("Floor", moved(drum(0.27, 0.42, 7), (-0.62, 0.26, 0.34)), (-0.62, 0.26, 0.36), body)
    made("TomL", moved(drum(0.205, 0.25, 6, around=16), (-0.24, 0.25, 1.03), (0.20, 0.12, 0)), (-0.12, 0.26, 1.06), body)
    made("TomR", moved(drum(0.205, 0.25, 6, around=16), (0.28, 0.27, 1.07), (0.20, -0.12, 0)), (0.16, 0.26, 1.06), body)
    snare = made("Snare", moved(drum(0.255, 0.17, 8), (0.62, 0.36, 0.80), (0.12, 0, 0)), (0.62, 0.36, 0.80), body)
    plates = spun([(0.0, -0.002, GOLDEN), (0.10, 0.006, GOLDEN), (0.31, -0.034, GOLDEN), (0.313, -0.028, GOLDEN), (0.20, 0.004, GOLDEN), (0.085, 0.020, GOLDEN), (0.065, 0.045, GOLDEN), (0.0, 0.055, GOLDEN)], around=24, sharp=60)

    def gold(p, n, c):
        a = math.atan2(p.y, p.x)
        return mix(mix(mix(c, "#fff0a8", 0.75 * max(0.0, math.cos(2 * a + 1.2)) ** 5), "#a87428", 0.35 * max(0.0, -math.cos(2 * a + 1.2)) ** 2), "#8a5a24", 0.35 * max(0.0, -n.z))
    dye(plates, gold)
    metal = [plates, spun([(0.034, 0.05, "#6c7583"), (0.034, 0.065, "#6c7583"), (0.015, 0.066, METAL), (0.015, 0.12, METAL)], around=9)]
    made("Cymbal", moved(metal, (-0.76, -0.30, 1.51), (0.10, 0.20, 0)), (-0.76, -0.30, 1.50), body)
    kick = [stick((0.02, -0.245, 0.16), (0.02, -0.17, 0.40), 0.012, METAL, around=6), ball((0.02, -0.165, 0.42), (0.052, 0.052, 0.052), "#50525e", around=10, rings=7)]
    made("Kick", kick, (0.02, -0.245, 0.16), body)
    foot = box((0, 0, 0), (0.13, 0.36, 0.022), "#a5aebb", bevel=0.007, turn=(0.24, 0, 0), segments=1)
    made("Pedal", [place(foot, (0.02, -0.43, 0.085))] + [place(box((0, 0, 0), (0.085, 0.022, 0.008), "#dde2e8", bevel=0.0, turn=(0.24, 0, 0)), (0.02, -0.55 + 0.075 * k, 0.071 + 0.0184 * k)) for k in range(4)], (0.02, -0.61, 0.045), body)
    for name, x, a in (("StickL", 0.50, -0.62), ("StickR", 0.62, -0.72)):
        o = [wooden(stick((0, 0, 0), (0, 0.42, 0.0), 0.017, LIGHT, around=7, end=0.011), "y"), ball((0, 0.43, 0.0), (0.016, 0.026, 0.016), "#d99a58", around=7, rings=5)]
        for q in o:
            soft(q)
            place(q, (x + 0.42, 0.33 - 0.12 * (x < 0.55), 0.990), (0.0, 0, a + PI / 2 + 0.2))
        made(name, o, (x + 0.42, 0.33 - 0.12 * (x < 0.55), 0.990), snare)
    seat = spun([(0.20, 0.0, "#8f5a30"), (0.225, 0.02, "#a96d3a"), (0.225, 0.07, "#b97c45"), (0.195, 0.095, "#c98f56"), (0.0, 0.10, "#c98f56")], (0.68, -0.78, 0.42), around=18)
    stool = made("Stool", tripod((0.68, -0.78), 0.43, 0.21, 0.16, 0.9) + [seat], (0.68, -0.78, 0), body)
    sit((0.68, -0.78, 0.515), PI - 0.75, stool)


def dollhouse():
    cx, cy, big, high = -0.06, 0.12, 0.72, 1.12
    ice, seam = "#e6f3fb", "#8fbcd9"

    def dome(a, z, k=1.0):
        """a = the angle from the front, k = 1 outside."""
        r = big * k * max(0.0, 1 - (z / (high * k)) ** 2.3) ** 0.5
        return np.array((cx + r * math.sin(a), cy - r * math.cos(a), z))

    def gap(z):
        """Half of the opening in front: a pointed arch."""
        return 0.90 * max(0.0, 1 - (z / 1.00) ** 5.0) ** 0.62 if z < 1.00 else 0.0

    parts = []
    levels = [0.0, 0.17, 0.34, 0.51, 0.67, 0.82, 0.945, 1.05, 1.10]
    counts = [18, 18, 18, 18, 15, 12, 9, 6]
    v, f, c = [], [], []
    for row, n in enumerate(counts):
        z0, z1 = levels[row], levels[row + 1]
        for k in range(n):
            a0, a1 = (2 * PI * (k + 0.5 * (row % 2) + q) / n for q in (0, 1))
            pts = []
            for a, z in ((a0, z0), (a1, z0), (a1, z1), (a0, z1)):
                w = gap(z)
                a = (a + PI) % (2 * PI) - PI if a <= 2 * PI else a - 2 * PI
                pts.append([a, z, w])
            mid = ((a0 + a1) / 2 + PI) % (2 * PI) - PI
            corner = []
            for a, z, w in pts:
                while a - mid > PI:
                    a -= 2 * PI
                while mid - a > PI:
                    a += 2 * PI
                corner.append(max(a, w) if mid > 0 else min(a, -w))
            if max(corner[1] - corner[0], corner[2] - corner[3]) < 0.03:
                continue
            p = [dome(a, z) for a, (_a, z, _w) in zip(corner, pts)]
            m = sum(p) / 4
            out = np.array((m[0] - cx, m[1] - cy, 0.5 * m[2] + 0.05))
            out /= np.linalg.norm(out)
            base = len(v)
            size = min(np.linalg.norm(p[1] - p[0]), 0.2)
            rim = 0.10 if size > 0.1 else 0.2
            v += [tuple(q) for q in p] + [tuple(q + (m - q) * rim + out * 0.016) for q in p]
            c += [0.62] * 4 + [0.0] * 4
            f += [(base + 4, base + 5, base + 6, base + 7)] + [(base + i, base + (i + 1) % 4, base + 4 + (i + 1) % 4, base + 4 + i) for i in range(4)]
    shell = mesh_of("shell", v, f, look(ice))
    rnd = np.random.default_rng(5)
    tone = rnd.uniform(0, 0.35, len(v) // 8 + 1)
    spots = {tuple(round(q, 4) for q in p): (i, t) for i, (p, t) in enumerate(zip(v, c))}

    def frost(p, n, col):
        i, t = spots.get((round(p.x, 4), round(p.y, 4), round(p.z, 4)), (0, 0.0))
        return mix(mix(mix(col, "#b9dcf0", tone[i // 8] + 0.35 * max(0.0, 0.35 - p.z)), "#ffffff", 0.5 * max(0.0, n.z)), seam, t)
    parts.append(dye(shell, frost))
    zz = [0.0, 0.2, 0.4, 0.6, 0.75, 0.88, 0.96, 1.0, 1.09]
    o = sheet("under", lambda u, w: tuple(dome(gap(zz[round(w * 8)]) + (2 * PI - 2 * gap(zz[round(w * 8)])) * u, zz[round(w * 8)], 0.985)), 20, 8, look("#a3cbe3"))
    if o.data.polygons[60].normal.dot(o.data.polygons[60].center - Vector((cx, cy, 0.4))) < 0:
        o.data.flip_normals()
    parts.append(o)
    top = spun([(0.225, 1.03, ice), (0.13, 1.105, ice), (0.0, 1.135, ice)], (cx, cy, 0), around=12)
    parts.append(top)
    # the edge of the opening and the pale inside
    zs = [0.0, 0.17, 0.34, 0.51, 0.67, 0.80, 0.90, 0.96, 1.00]
    inner = 0.885
    for s in (-1, 1):
        v = []
        for z in zs:
            a = s * gap(z)
            v += [tuple(dome(a, z) + (0, -0.012, 0)), tuple(dome(a * 1.02 + s * 0.02, z * 0.955, inner))]
        o = mesh_of("edge", v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) if s < 0 else (2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(zs) - 1)], look("#a9d0ea"))
        for p in o.data.polygons:
            p.use_smooth = False
        parts.append(o)
        o = sheet("inside", lambda u, w: tuple(dome(s * (gap(w * 1.0) * 1.0 + (1.75 - gap(w * 1.0)) * u), w * 0.97, inner)), 4, 7, look("#c3dcec"))
        if o.data.polygons[0].normal.dot(Vector((cx, cy, 0.4)) - o.data.polygons[0].center) < 0:
            o.data.flip_normals()
        parts.append(o)
    # two walls meeting at the back, two floors
    back = np.array((cx, cy + 0.36))
    long = 0.80
    z0, zm = 0.07, 0.53
    for s, low, up in ((-1, "#8cc7ac", "#efa9b4"), (1, "#f0c7a4", "#e892a4")):
        way = np.array((s, -0.86)) / math.hypot(1, 0.86)
        cols = 7
        for a, b, color in ((z0, zm, low), (zm, 1.0, up)):
            v = []
            for k in range(cols + 1):
                p = back + way * long * k / cols
                q = min(1.0, math.hypot(p[0] - cx, p[1] - cy) / (big * 0.93))
                roof = high * 0.93 * max(0.0, 1 - q * q) ** (1 / 2.3)
                v += [(p[0], p[1], min(a, roof)), (p[0], p[1], min(b, max(roof, min(a, roof))) if b < 1 else max(roof, min(a, roof)))]
            o = mesh_of("wall", v, [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) if s > 0 else (2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(cols)], look(color))
            if sum(p.normal.y for p in o.data.polygons) > 0:
                o.data.flip_normals()
            o.data.calc_normals_split()
            parts.append(dye(o, lambda p, n, c: mix(c, "#7a5a78", 0.30 * max(0.0, 1 - math.hypot(p.x - back[0], p.y - back[1]) / 0.35))))
        # windows and a door
        turn = math.atan2(way[1], way[0]) if s > 0 else math.atan2(-way[1], -way[0])

        def hang(o, t, z, out=0.006):
            q = back + way * t + np.array((-s * way[1], s * way[0])) * -out
            return place(o, (q[0], q[1], z), (0, 0, turn))
        for t, z, w, h, color in ((0.24, 0.74, 0.105, 0.13, "#8fd0d8"),) + (((0.46, 0.33, 0.10, 0.11, "#e9b4a0"),) if s < 0 else ((0.44, 0.34, 0.09, 0.10, "#7fb6dc"),)):
            parts.append(hang(box((0, 0, 0), (w + 0.035, 0.014, h + 0.035), "#c98f52", bevel=0.0), t, z))
            parts.append(hang(box((0, -0.004, 0), (w, 0.016, h), color, bevel=0.0), t, z))
            if color != "#e9b4a0":
                parts += [hang(box((0, -0.008, 0), q, "#c98f52", bevel=0.0), t, z) for q in ((0.010, 0.016, h), (w, 0.016, 0.010))]
        if s < 0:
            door = [(-0.075, 0), (0.075, 0)] + [(0.075 * math.cos(a), 0.17 + 0.075 * math.sin(a)) for a in np.linspace(0, PI, 7)]
            parts.append(hang(slab([(x * 1.22, z * 1.07) for x, z in door], -0.008, 0.004, "#5f8fb4"), 0.20, z0))
            parts.append(hang(slab(door, -0.016, 0.004, "#82b4d6"), 0.20, z0))
            parts.append(hang(ball((0.045, -0.02, 0.12), 0.010, GOLDEN, around=6, rings=4), 0.20, z0))
    floor = [tuple(back) + (z0,)]
    n = 14
    arc = [dome(a, 0.0, inner * 1.04) for a in np.linspace(1.55, -1.55, n)]
    o = mesh_of("floor", [floor[0]] + [(p[0], p[1], z0) for p in arc], [(0, k + 2, k + 1) for k in range(n - 1)], look("#eccb98"))
    if o.data.polygons[0].normal.z < 0:
        o.data.flip_normals()
    parts.append(dye(o, lambda p, m, c: mix(c, "#c99a62", 0.35 * max(0.0, p.y))))
    deep = 0.27  # the gallery follows both walls
    for s in (-1, 1):
        way = np.array((s, -0.86)) / math.hypot(1, 0.86)
        side = np.array((-s * 0.86, -1)) / math.hypot(1, 0.86) * deep
        front = back + np.array((0, -deep * math.hypot(1, 0.86)))
        a, b = back + way * 0.70, back + way * 0.64 + side
        ring_ = [back, a, b, front]
        v = [(p[0], p[1], zm) for p in ring_] + [(p[0], p[1], zm - 0.055) for p in ring_]
        o = mesh_of("gallery", v, shapes._outwards(v, [[0, 1, 2, 3], [7, 6, 5, 4], [2, 6, 7, 3], [1, 5, 6, 2], [0, 4, 5, 1], [3, 7, 4, 0]]), look("#d6a263"))
        for p in o.data.polygons:
            p.use_smooth = False
        parts.append(dye(o, lambda p, m, c: mix(c, "#edca96", 0.8 * max(0.0, m.z))))

    def room(s, t, out, z, things):
        """Small furniture along a wall: t = the way along it, out = from the wall."""
        way = np.array((s, -0.86)) / math.hypot(1, 0.86)
        side = np.array((-s * 0.86, -1)) / math.hypot(1, 0.86)
        q = back + way * t + side * out
        turn = math.atan2(way[1], way[0]) if s > 0 else math.atan2(-way[1], -way[0])
        for at, size, color in things:
            parts.append(place(box(at, size, color, bevel=0.0), (q[0], q[1], z), (0, 0, turn)))
    oak, pine = "#b97a42", "#d29a5c"
    for s, blanket, light in ((-1, "#f3a3b8", "#fbd3dc"), (1, "#8fd0a0", "#c9ecc9")):
        room(s, 0.42, 0.115, zm, [((-0.125 * s, 0, 0.075), (0.022, 0.16, 0.15), pine), ((0.125 * s, 0, 0.05), (0.022, 0.16, 0.10), pine), ((0, 0, 0.04), (0.24, 0.15, 0.035), oak),
                                  ((0.02 * s, 0, 0.07), (0.20, 0.145, 0.04), blanket), ((-0.085 * s, 0, 0.088), (0.05, 0.11, 0.03), "#fdf6ea")])
    parts.append(spun([(0.045, 0, oak), (0.05, 0.07, pine), (0.05, 0.08, pine)], (back[0], back[1] - 0.115, zm), around=8))
    room(-1, 0.50, 0.10, z0, [((0, 0, 0.05), (0.25, 0.13, 0.06), pine), ((0, 0.055, 0.10), (0.25, 0.03, 0.14), oak), ((-0.12, 0, 0.075), (0.025, 0.13, 0.09), oak), ((0.12, 0, 0.075), (0.025, 0.13, 0.09), oak), ((0.02, -0.01, 0.095), (0.09, 0.07, 0.035), "#7fb6dc")])
    room(1, 0.15, 0.07, z0, [((0, 0, 0.10), (0.11, 0.10, 0.20), pine), ((0, -0.05, 0.10), (0.07, 0.01, 0.15), "#8fc7a8")])
    room(1, 0.46, 0.08, z0, [((0, 0, 0.08), (0.26, 0.12, 0.15), pine), ((0, 0, 0.16), (0.28, 0.135, 0.02), oak)] + [((-0.09 + 0.045 * k, -0.062, 0.08), (0.012, 0.01, 0.12), oak) for k in range(5)])
    parts.append(spun([(0.165, 0.0, "#6fc0b0"), (0.16, 0.008, "#9fdccb"), (0.12, 0.010, "#6fc0b0"), (0.0, 0.011, "#6fc0b0")], (cx - 0.02, cy - 0.30, z0), around=14))
    parts += [ball((cx - 0.075, cy - 0.29, z0 + 0.055), 0.036, "#e8705f", around=9, rings=6), box((cx + 0.05, cy - 0.32, z0 + 0.04), (0.06, 0.06, 0.06), "#ee92a8", bevel=0.006, segments=1, turn=(0, 0, 0.4))]
    # a low step in front
    for k in range(5):
        a0, a1 = (-0.84 + 1.68 * (k + q) / 5 for q in (0.02, 0.98))
        v = [tuple(dome(a, 0, r) + (0, 0, z)) for z in (0, 0.08) for a, r in ((a0, 1.02), (a1, 1.02), (a1, 0.90), (a0, 0.90))]
        o = mesh_of("step", v, shapes._outwards(v, [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]]), look("#d3e8f5"))
        for p in o.data.polygons:
            p.use_smooth = False
        parts.append(o)
    # the tunnel: an arch of blocks
    way = np.array((math.sin(0.98), -math.cos(0.98)))
    side = np.array((-way[1], way[0]))
    foot = np.array((cx, cy)) + way * 0.54
    v, f, c = [], [], []
    wide, r_in = 0.215, 0.14
    line = [(-1, 0.0)] + [(-math.cos(a), math.sin(a)) for a in np.linspace(0, PI, 7)] + [(1, 0.0)]
    line = [(x, z + (0.17 if 0 < i < 8 else 0.0) / (wide if True else 1)) for i, (x, z) in enumerate(line)]
    for d in range(2):
        for i in range(len(line) - 1):
            p = []
            for (x, z), e in ((line[i], d), (line[i], d + 1), (line[i + 1], d + 1), (line[i + 1], d)):
                xy = foot + way * (0.04 + 0.155 * e) + side * x * wide
                p.append(np.array((xy[0], xy[1], z * wide)))
            m = sum(p) / 4
            n_ = np.cross(p[1] - p[0], p[3] - p[0])
            n_ /= np.linalg.norm(n_)
            if np.dot(n_, m - np.array((*foot, 0.12))) < 0:
                n_ = -n_
            base = len(v)
            v += [tuple(q) for q in p] + [tuple(q + (m - q) * 0.10 + n_ * 0.013) for q in p]
            c += [0.62] * 4 + [0.0] * 4
            f += [(base + 4, base + 5, base + 6, base + 7)] + [(base + i2, base + (i2 + 1) % 4, base + 4 + (i2 + 1) % 4, base + 4 + i2) for i2 in range(4)]
    tunnel = mesh_of("tunnel", v, f, look(ice))
    for p in tunnel.data.polygons:
        if p.normal.dot(p.center - Vector((*(foot + way * 0.2), 0.10))) < 0:
            p.flip()
    tunnel.data.update()
    spots.update({tuple(round(q, 4) for q in p): (i, t) for i, (p, t) in enumerate(zip(v, c))})
    parts.append(dye(tunnel, frost))
    v = []
    for x, z in line:
        for k, e in ((1.0, 0.35), (r_in / wide, 0.35), (r_in / wide, 0.0)):
            xy = foot + way * e + side * x * wide * k
            v.append((xy[0], xy[1], z * wide * (k if z > 0 else 1) + (0.17 * (1 - k) * 0.6 if z > 0 else 0)))
    f = [q for i in range(len(line) - 1) for q in ((3 * i, 3 * i + 1, 3 * i + 4, 3 * i + 3), (3 * i + 1, 3 * i + 2, 3 * i + 5, 3 * i + 4))]
    o = mesh_of("mouth", v, f, look("#b7d9ee"))
    if o.data.polygons[4 * 2].normal.dot(Vector((*way, 0))) < 0:
        o.data.flip_normals()
    for p in o.data.polygons:
        p.use_smooth = False
    parts.append(dye(o, lambda p, n, c: mix(c, "#5f93bd", 0.0 if abs(n.x * way[0] + n.y * way[1]) > 0.7 else min(1.0, 0.25 + 2.4 * (0.35 - ((p.x - foot[0]) * way[0] + (p.y - foot[1]) * way[1]))))))
    parts.append(wooden(stick((cx, cy, 1.10), (cx, cy, 1.50), 0.021, WOOD, around=8), "z"))
    parts.append(knob((cx, cy, 1.52), 0.036, LIGHT))
    body = made("Body", parts)
    cloth = sheet("flag", lambda u, w: (cx + 0.02 + 0.27 * u - (0.05 * (1 - abs(2 * w - 1)) if u > 0.95 else 0), cy + 0.018 * math.sin(u * 6), 1.475 - 0.145 * w - 0.02 * math.sin(u * 4)), 8, 2, look("#f5cf6b"), both=True)
    tint(cloth, lambda p, n: ("#7fb0dc", "#f5cf6b", "#ef8b62")[min(2, max(0, int((p.x - cx - 0.02) / 0.085)))])
    made("Flag", [cloth], (cx, cy, 1.40), body)
    lamps = [(back[0], back[1] - 0.115, zm + 0.115, "#d9f7b0")]
    q = back + np.array((1, -0.86)) / math.hypot(1, 0.86) * 0.15 + np.array((-0.86, -1)) / math.hypot(1, 0.86) * 0.07
    lamps.append((q[0], q[1], z0 + 0.235, "#ffe9a0"))
    for i, (x, y, z, color) in enumerate(lamps):
        made("Lamp%d" % i, [ball((x, y, z), (0.042, 0.042, 0.038), color, "glow", 9, 6)], (x, y, z), body)
    # somebody lives there: a tiny penguin looks out of the tunnel (its own forward is the way out)
    doll = [ball((0, 0, 0.095), (0.068, 0.060, 0.095), "#4a5468", around=10, rings=8), ball((0, -0.020, 0.085), (0.050, 0.048, 0.075), "#fbf3e2", around=9, rings=6), ball((0, -0.030, 0.150), (0.036, 0.030, 0.028), "#fbf3e2", around=8, rings=5),
            ball((0, -0.062, 0.143), (0.013, 0.022, 0.009), "#f0a03c", around=6, rings=4)]
    for s in (-1, 1):
        doll += [ball((s * 0.020, -0.056, 0.160), 0.0065, "#26242e", around=6, rings=4), ball((s * 0.030, -0.035, 0.008), (0.024, 0.036, 0.010), "#f0a03c", around=7, rings=4), ball((s * 0.070, 0.0, 0.095), (0.013, 0.028, 0.050), "#4a5468", around=6, rings=5, rot=(0, -s * 0.3, 0))]
    turn = math.atan2(way[0], -way[1])
    peek = foot + way * 0.30
    for o in doll:
        soft(o, much=0.1)
    d = made("Doll", doll, (0, 0, 0))
    d.location, d.rotation_euler = (peek[0], peek[1], 0.0), (0, 0, turn)
    bpy.context.view_layer.update()
    d.parent, d.matrix_parent_inverse = body, body.matrix_world.inverted()
    stand((0, -1.25, 0), PI, body)


def blocks():
    red, yellow, blue, green, orange = "#e4665e", "#f2c352", "#5596cf", "#64b264", "#ee9150"
    body = hub()
    count = [0]

    def shade(p, n, c):
        return mix(mix(c, "#ffffff", 0.13 * max(0.0, n.z) + (0.16 if max(abs(n.x), abs(n.y), abs(n.z)) < 0.9 else 0.0)), "#4a3a6e", 0.14 * max(0.0, -n.z) + 0.10 * max(0.0, n.x))

    def add(o, at, turn=0.0):
        """Modelled round its middle, which is also the pivot."""
        dye(o, shade)
        made("Block%d" % count[0], [o], (0, 0, 0))
        o.location, o.rotation_euler = at, (0, 0, turn)
        bpy.context.view_layer.update()
        o.parent = body
        count[0] += 1

    def cube(color, s=0.25):
        return box((0, 0, 0), (s, s, s), color, bevel=0.018, segments=1)

    def bridge(w, h, hole, tall, color, deep=0.25):
        line = [(-w / 2, -h / 2), (-hole, -h / 2)] + [(-hole * math.cos(a), -h / 2 + tall - hole + hole * math.sin(a)) for a in np.linspace(0, PI, 9)] + [(hole, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
        return plate([line], deep, color, bevel=0.014)

    def column(color, h, r=0.105):
        return spun([(r - 0.014, -h / 2, color), (r, -h / 2 + 0.014, color), (r, h / 2 - 0.014, color), (r - 0.014, h / 2, color)], around=16)

    def roof(w, h, color, deep=0.27):
        return slab([(-w / 2, -h / 2), (w / 2, -h / 2), (0, h / 2)], -deep / 2, deep / 2, color, bevel=0.016)
    y = 0.16
    add(cube(blue), (-0.165, y, 0.125))                         # 0, 1: the feet of the tower
    add(cube(red), (0.165, y, 0.125))
    add(column(red, 0.27), (-0.165, y, 0.385))                  # 2, 3
    add(column(blue, 0.27), (0.165, y, 0.385))
    add(bridge(0.60, 0.24, 0.125, 0.15, yellow), (0, y, 0.64))  # 4, 5, 6: bridges
    add(bridge(0.46, 0.24, 0.105, 0.14, blue), (0, y, 0.88))
    add(bridge(0.34, 0.26, 0.085, 0.17, yellow), (0, y, 1.13))
    add(roof(0.42, 0.25, red), (0, y, 1.385))                   # 7: the top
    add(column(yellow, 0.38), (-0.47, y + 0.02, 0.19))          # 8, 9
    add(spun([(0.145, -0.115, blue), (0.150, -0.100, blue), (0.0, 0.115, blue)], around=16), (-0.47, y + 0.02, 0.495))
    add(column(green, 0.38), (0.47, y + 0.02, 0.19))            # 10, 11
    add(roof(0.28, 0.20, orange, 0.24), (0.47, y + 0.02, 0.48))
    add(cube(red), (-0.52, -0.24, 0.125), 0.5)                  # 12 - 15: lying about
    add(cube(green), (-0.14, -0.40, 0.125), 0.8)
    add(cube(yellow), (0.26, -0.36, 0.125), 0.65)
    add(cube(blue), (0.58, -0.16, 0.125), 0.9)
    stand((-0.15, -1.15, 0), PI, body)
    stand((1.15, 0.0, 0), -PI / 2, body)


def toychest():
    w, d, h = 1.18, 0.80, 0.64
    oak, edge, iron = "#b87a45", "#94592f", GOLDEN
    parts = []
    for k in range(3):
        z = 0.06 + 0.18 * k + 0.09
        for s in (-1, 1):
            parts.append(plank((0, s * (d / 2 - 0.03), z), (w - 0.06, 0.05, 0.176), oak, 0.010, seed=k * 1.7 + s))
            parts.append(plank((s * (w / 2 - 0.03), 0, z), (0.05, d - 0.06, 0.176), oak, 0.010, seed=k * 2.3 + s))
    for s in (-1, 1):
        for q in (-1, 1):
            parts.append(plank((s * (w / 2 - 0.045), q * (d / 2 - 0.045), h / 2), (0.105, 0.105, h), edge, 0.012, seed=s + q))
            parts.append(box((s * (w / 2 - 0.05), q * (d / 2 - 0.05), 0.07), (0.135, 0.135, 0.14), iron, bevel=0.022, segments=1))
            for z in (0.075, h - 0.08):
                parts.append(place(disc((0, 0, 0), 0.017, 0.010, "#a8752c" if z < 0.3 else iron, around=7), (s * (w / 2 - 0.045), q * (d / 2 + (0.017 if z < 0.3 else 0.008)), z), (0, 0, 0 if q < 0 else PI)))
                parts.append(place(disc((0, 0, 0), 0.017, 0.010, "#a8752c" if z < 0.3 else iron, around=7), (s * (w / 2 + (0.017 if z < 0.3 else 0.008)), q * (d / 2 - 0.045), z), (0, 0, s * PI / 2)))
        for z, t in ((0.035, 0.07), (h - 0.035, 0.07)):
            parts.append(plank((0, s * (d / 2 - 0.022), z), (w - 0.18, 0.062, t), edge, 0.010, seed=z))
            parts.append(plank((s * (w / 2 - 0.022), 0, z), (0.062, d - 0.18, t), edge, 0.010, seed=z + 1))
        # a handle of rope
        x = s * (w / 2 + 0.035)
        parts.append(rope([(x - s * 0.03, -0.15, 0.43), (x, -0.145, 0.40), (x + s * 0.02, -0.09, 0.31), (x + s * 0.025, 0, 0.28), (x + s * 0.02, 0.09, 0.31), (x, 0.145, 0.40), (x - s * 0.03, 0.15, 0.43)], 0.021, "#dcbd88", around=6, steps=2))
        parts += [ring((x - s * 0.028, y, 0.425), 0.032, 0.010, "#8a5a30", count=9, around=4, flat="x") for y in (-0.15, 0.15)]
    parts.append(dye(flat([(-w / 2 + 0.05, -d / 2 + 0.05, 0.36), (w / 2 - 0.05, -d / 2 + 0.05, 0.36), (w / 2 - 0.05, d / 2 - 0.05, 0.36), (-w / 2 + 0.05, d / 2 - 0.05, 0.36)], "#5d3823", up=(0, 0, 1))))
    # the walls seen from inside
    for a, b in (((-1, 1), (1, 1)), ((-1, -1), (-1, 1)), ((1, 1), (1, -1)), ((1, -1), (-1, -1))):
        p, q = ((x * (w / 2 - 0.06), y * (d / 2 - 0.058)) for x, y in (a, b))
        parts.append(dye(flat([(*p, 0.36), (*q, 0.36), (*q, h - 0.01), (*p, h - 0.01)], "#7c4c2b", up=(-(p[0] + q[0]), -(p[1] + q[1]), 0))))
    lock = [(-0.075, 0.09), (-0.075, -0.03), (-0.045, -0.08), (0.045, -0.08), (0.075, -0.03), (0.075, 0.09)]
    parts.append(plate([rounded(lock, 0.02, 3)], 0.035, iron, (0, -d / 2 - 0.018, h - 0.12), 0.010, edge="#f6d583"))
    parts += [disc((0, -d / 2 - 0.036, h - 0.10), 0.020, 0.004, "#5a3a1e", around=9), box((0, -d / 2 - 0.038, h - 0.135), (0.016, 0.004, 0.05), "#5a3a1e", bevel=0.0)]
    body = made("Body", parts)
    # the lid: a vault, modelled shut and then opened
    n = 9
    high, deep = 0.32, d / 2 + 0.012
    vault = [(-deep * math.cos(a), 0.05 + (high - 0.05) * math.sin(a)) for a in np.linspace(0, PI, n)]
    vault = [(-deep, 0.0)] + vault + [(deep, 0.0)]
    hollow = [(y * 0.90, max(0.0, z * 0.87)) for y, z in vault]
    lid = []
    for k in range(len(vault) - 1):  # planks along the vault
        a, b = np.array(vault[k]), np.array(vault[k + 1])
        t = (b - a) / np.linalg.norm(b - a)
        m = np.array((-t[1], t[0]))
        m = m if np.dot(m, (a + b) / 2 - (0, 0.05)) > 0 else -m
        a2, b2 = a + t * 0.006, b - t * 0.006
        cut = [a, a2 + m * 0.012, b2 + m * 0.012, b]
        v = [(x, q[0], q[1]) for x in (-w / 2, w / 2) for q in cut]
        o = mesh_of("plank", v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6)], look(oak))
        if o.data.polygons[1].normal.dot(Vector((0, *m))) < 0:
            o.data.flip_normals()
        for p in o.data.polygons:
            p.use_smooth = False
        i = k

        def wood(p, q, c, i=i):
            return mix(mix(c, LIGHT, 0.35 * max(0.0, q.z) + (0.25 if i % 3 == 1 else 0.0)), DARK, 0.55 if abs(q.dot(Vector((0, *m)))) < 0.9 else (0.15 if i % 2 else 0.0))
        lid.append(dye(o, wood))
    v = [(x, y, z) for x in (-w / 2 + 0.04, w / 2 - 0.04) for y, z in hollow]
    q = len(hollow)
    o = mesh_of("hollow", v, [(k, k + 1, q + k + 1, q + k) for k in range(q - 1)], look("#83502d"))
    if o.data.polygons[q // 2].normal.z > 0:
        o.data.flip_normals()
    lid.append(o)
    for s in (-1, 1):
        lid.append(dye(plate([vault], 0.04, "#a86b3a", (s * (w / 2 - 0.02), 0, 0), 0.004, face="x"), lambda p, m, c: mix(c, DARK, 0.25 + 0.25 * math.sin(p.y * 30))))
        band = [(y * 1.045, z * 1.06) for y, z in vault] + [(y * 0.84, z * 0.80) for y, z in reversed(vault)]
        lid.append(plate([band], 0.13, iron, (s * (w / 2 - 0.045), 0, 0), 0.012, face="x"))
        for a in (0.35, 0.95, PI / 2, PI - 0.95, PI - 0.35):
            lid.append(ball((s * (w / 2 + 0.021), -deep * 0.94 * math.cos(a), 0.05 + (high - 0.05) * 0.93 * math.sin(a)), (0.008, 0.016, 0.016), "#a8752c", around=5, rings=3))
    lid += [plank((0, -deep + 0.015, 0.022), (w - 0.10, 0.05, 0.05), edge, 0.008), plank((0, deep - 0.035, -0.012), (w - 0.10, 0.05, 0.09), edge, 0.0)]
    hasp = plate([rounded([(-0.06, 0.16), (-0.06, -0.04), (-0.03, -0.075), (0.03, -0.075), (0.06, -0.04), (0.06, 0.16)], 0.018, 3)], 0.028, iron, (0, 0, 0), 0.008, edge="#f6d583")
    lid += [place(o, (0, -deep - 0.022, 0.01), (-0.10, 0, 0)) for o in (soft(hasp), soft(ball((0, -0.016, 0.0), (0.022, 0.006, 0.034), "#7a4f20", around=8, rings=4)))]
    for o in lid:
        soft(o, much=0.12)
        place(o, (0, 0, h))
    made("Lid", lid, (0, deep - 0.012, h), body).rotation_euler = (-0.92, 0, 0)
    # toys, each with the pivot in its middle or at its feet
    fur, pale = "#a8713f", "#dcb282"
    bear = [ball((0, 0, 0.13), (0.125, 0.11, 0.14), fur, around=12, rings=8), ball((0, -0.045, 0.12), (0.085, 0.075, 0.10), pale, around=10, rings=6), ball((0, 0, 0.345), (0.145, 0.125, 0.125), fur, around=14, rings=9),
            ball((0, -0.095, 0.315), (0.068, 0.052, 0.050), "#ecd0a6", around=10, rings=6), ball((0, -0.145, 0.335), (0.022, 0.014, 0.016), "#40291d", around=7, rings=5), rope([(-0.028, -0.140, 0.300), (0, -0.148, 0.292), (0.028, -0.140, 0.300)], 0.004, "#40291d", around=4, steps=2)]
    for s in (-1, 1):
        bear += [ball((s * 0.115, 0, 0.445), (0.052, 0.032, 0.052), fur, around=9, rings=6), ball((s * 0.115, -0.018, 0.445), (0.032, 0.020, 0.032), pale, around=8, rings=5), ball((s * 0.056, -0.112, 0.372), 0.014, "#2b2028", "shine", 7, 5),
                 ball((s * 0.135, -0.03, 0.17), (0.045, 0.05, 0.10), fur, around=8, rings=6, rot=(0.3, -s * 0.6, 0))]
    for o in bear:
        soft(o, much=0.12)
        place(o, (-0.36, 0.0, 0.46), (0, -0.05, 0.10))
    made("Bear", bear, (-0.36, 0.0, 0.46), body)
    top = [spun([(0.03, 0.0, BLUE), (0.13, 0.06, BLUE), (0.165, 0.14, "#6fb0de"), (0.12, 0.22, BLUE), (0.05, 0.25, GOLDEN), (0.055, 0.29, GOLDEN), (0.030, 0.30, GOLDEN), (0.030, 0.335, GOLDEN), (0.055, 0.345, GOLDEN), (0.050, 0.385, GOLDEN), (0.0, 0.40, GOLDEN)], around=14)]
    made("Spinner", [place(soft(o, much=0.1), (-0.06, 0.18, 0.44)) for o in top], (-0.06, 0.18, 0.44), body)

    def gores(at, r, colors, poles="#fdf6e6", turn=(0, 0, 0), around=12):
        o = tint(ball((0, 0, 0), r, colors[0], around=around, rings=8), lambda p, n: poles if abs(p.z) > r * 0.965 else colors[int(((math.atan2(p.y, p.x) / 2 / PI) % 1.0) * 6 * 0.9999) % len(colors)])
        return place(soft(o, much=0.12), at, turn)
    made("Ball0", [gores((0.15, -0.17, 0.55), 0.175, ("#f3c253", "#e8796a", "#6fb6dd", "#8ccb7e", "#c98ac6", "#ee9560"), turn=(0.7, 0.35, 0))], (0.15, -0.17, 0.55), body)
    made("Ball1", [gores((-0.055, -0.07, 0.56), 0.145, ("#84c98a", "#9fd9a4"), "#84c98a", (0.5, -0.5, 0))], (-0.055, -0.07, 0.56), body)
    made("Ball2", [ball((-0.19, -0.25, 0.53), 0.105, "#ee7f93", around=12, rings=8)], (-0.19, -0.25, 0.53), body)
    cone = flatten(spun([(0.17, 0.0, "#dc5a50"), (0.0, 0.29, "#dc5a50")], (0, 0, 0), around=4, turn=(0, 0, 0.5)))
    made("Pyramid", [place(soft(cone), (0.20, 0.14, 0.52))], (0.20, 0.14, 0.52), body)
    dice = [box((0, 0, 0), (0.21, 0.21, 0.21), "#f0c76a", bevel=0.016, segments=1)]
    for color, at, turn in ((RED, (0, -0.106, 0), (0, 0, 0)), (GREEN, (0, 0, 0.106), (-PI / 2, 0, 0)), (BLUE, (-0.106, 0, 0), (0, 0, -PI / 2)), (ORANGE, (0.106, 0, 0), (0, 0, PI / 2))):
        dice.append(place(disc((0, 0, 0), 0.058, 0.004, color, around=10), at, turn))
    made("Dice", [place(soft(o, much=0.1), (0.41, -0.03, 0.60), (0.12, 0.10, 0.45)) for o in dice], (0.41, -0.03, 0.60), body)
    stand((0.0, -1.10, 0), PI, body)


def flatten(o):
    for p in o.data.polygons:
        p.use_smooth = False
    return o


def arcade():
    mint, coral, night = "#5fc1b4", "#e8705a", "#3a4356"
    line = [(0.50, 0.0), (0.50, 1.80), (0.44, 1.87), (-0.30, 1.87), (-0.40, 1.80), (-0.43, 1.52), (-0.24, 1.42), (-0.17, 1.33), (-0.30, 0.98), (-0.55, 0.90), (-0.62, 0.84), (-0.62, 0.70), (-0.42, 0.56), (-0.42, 0.0)]
    line = rounded(line, [0.03, 0.05, 0.05, 0.06, 0.06, 0.05, 0.06, 0.08, 0.08, 0.05, 0.05, 0.06, 0.08, 0.03], 3)
    parts = []
    half = 0.44
    for s in (-1, 1):
        parts.append(plate([line], 0.095, coral, (s * half, 0, 0), 0.022, face="x", edge="#f3907a"))
        inside = plate([line], 0.020, mint, (s * (half + 0.044), 0, 0), 0.006, grow=-0.050, face="x")
        parts.append(dye(inside, lambda p, n, c: mix(mix(c, "#8fe0d2", 0.35), "#3f8f93", 0.25 * max(0.0, 0.9 - p.z))))
        # pictures on both sides: a rainbow, stars, a comet, fish, a stone, a cone of ice cream
        out = s * (half + 0.055)

        def low(y):
            return 0.055 + 0.92 / (1 + math.exp(-(y - 0.13) * 8.5))
        for k, color in enumerate(("#f5d98c", "#ee9d5c", "#e4705f", "#5f9fcf")):
            ys = np.linspace(-0.35 + 0.0, 0.445, 11)
            v = []
            for y in ys:
                v += [(out, y, max(0.055, low(y - 0.115 * k) - 0.025 * k)), (out, y, max(0.055, low(y - 0.115 * (k + 1)) - 0.025 * (k + 1)) if k < 3 else 0.055)]
            f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(10) if max(v[2 * i][2] - v[2 * i + 1][2], v[2 * i + 2][2] - v[2 * i + 3][2]) > 0.002]
            o = mesh_of("rainbow", v, f, look(color))
            if o.data.polygons[0].normal.x * s < 0:
                o.data.flip_normals()
            parts.append(o)

        def paint(outline, y, z, color, lift=0.0):
            """A flat picture on the side; the same way round on both."""
            return parts.append(flat([(out + s * (0.001 + lift), y + a, z + b) for a, b in outline], color, up=(s, 0, 0)))
        for y, z, r, color in ((0.02, 1.60, 0.052, "#f7d57e"), (0.33, 1.63, 0.032, "#f7e3a0"), (0.36, 1.18, 0.042, "#f7d57e"), (0.06, 1.12, 0.028, "#f7e3a0"), (0.10, 1.74, 0.020, "#ffffff")):
            paint(star(r, 0.36, 4), y, z, color)
        paint(star(0.065, 0.5, 5, 0.2), -0.16, 0.60, "#f0a35a")
        paint([(-0.10, -0.15), (-0.045, -0.16), (0.075, 0.02), (0.085, 0.09), (0.04, 0.12), (-0.02, 0.09)], 0.23, 1.42, "#f0964e")
        paint(oval(0.040, 0.046, 9), 0.265, 1.475, "#fbdc86", 0.001)
        paint([(-0.075, 0.0), (-0.05, -0.055), (0.0, -0.070), (0.05, -0.05), (0.075, -0.01), (0.12, -0.05), (0.12, 0.055), (0.075, 0.03), (0.04, 0.06), (-0.02, 0.068), (-0.055, 0.045)], 0.24, 1.03, "#ee8a5c")
        paint(oval(0.011, 0.014, 6), 0.20, 1.045, "#4a2f35", 0.001)
        paint(oval(0.026, 0.014, 6, 0.6), 0.265, 1.02, "#d96f4a", 0.001)
        paint([(-0.075, -0.035), (0.075, -0.035), (0.06, 0.02), (0.02, 0.05), (-0.045, 0.045)], 0.16, 0.81, "#a9b4dc")
        paint([(-0.045, 0.045), (0.02, 0.05), (0.0, 0.005), (-0.05, 0.0)], 0.16, 0.81, "#d3d9f2", 0.001)
        paint([(-0.030, 0.0), (0.0, -0.10), (0.030, 0.0)], -0.06, 0.42, "#e0a75e", 0.001)
        paint(oval(0.040, 0.040, 9), -0.06, 0.445, "#f6e6d6", 0.001)
    wide = 2 * half - 0.08
    teal = "#69cbbd"
    # everything between the sides
    parts += [box((0, 0.04, 0.29), (wide, 0.86, 0.56), "#57b5aa", bevel=0.0), box((0, 0.06, 1.835), (wide, 0.72, 0.05), teal, bevel=0.0), box((0, 0.40, 1.1), (wide, 0.12, 1.45), "#57b5aa", bevel=0.0)]
    deck = [(-0.30, 0.955), (-0.565, 0.865), (-0.60, 0.835), (-0.60, 0.715), (-0.40, 0.575), (0.30, 0.575), (0.30, 0.955)]
    parts.append(dye(plate([deck], wide, teal, (0, 0, 0), 0.012, face="x"), lambda p, n, c: mix(mix(c, "#a5ebdc", 0.65 * max(0.0, n.z)), "#2f7f86", 0.42 * max(0.0, -n.z))))
    a, b = np.array((-0.265, 0.965)), np.array((-0.135, 1.42))  # the leaning wall with the screen, (y, z) of its lower and upper edge
    tilt = -math.atan2(b[0] - a[0], b[1] - a[1])
    middle, tall = (a + b) / 2, np.linalg.norm(b - a)

    def lean(o, x, z, out=0.0):
        """On the leaning wall: x, z from its middle, out = towards the player."""
        return place(o, (x, middle[0] - z * math.sin(tilt) - out * math.cos(tilt), middle[1] + z * math.cos(tilt) - out * math.sin(tilt) * 1.0), (tilt, 0, 0))
    parts.append(lean(box((0, 0, 0), (wide, 0.03, tall + 0.10), "#55637a", bevel=0.0), 0, 0, -0.02))
    parts.append(lean(plate([pane_of(0.345, 0.225, 0.05, 4), pane_of(0.300, 0.183, 0.04, 4)], 0.036, "#2f3644", (0, 0, 0), 0.010, edge="#47526a"), 0, 0, 0.006))
    # the sign: a glowing box with a sweet and two stars
    m0, m1 = np.array((-0.405, 1.545)), np.array((-0.385, 1.79))
    sign = flat([(-wide / 2, m0[0], m0[1]), (wide / 2, m0[0], m0[1]), (wide / 2, m1[0], m1[1]), (-wide / 2, m1[0], m1[1])], "#fdeeb4", "glow", (0, -1, 0))
    dye(sign, lambda p, n, c: mix(c, "#ffe08a", 0.35 if p.z < 1.6 else 0.0))
    parts += [box((0, 0.0, 1.665), (wide, 0.76, 0.28), teal, bevel=0.0), box((0, -0.395, 1.805), (wide, 0.05, 0.030), "#3f9f98", bevel=0.0), box((0, -0.41, 1.535), (wide, 0.05, 0.030), "#3f7f98", bevel=0.0)]
    door = [plate([pane_of(0.135, 0.165, 0.03, 3)], 0.03, "#6f7888", (0, -0.405, 0.33), 0.008, edge="#97a1b0")]
    door += [box((x, -0.422, 0.395), (0.062, 0.012, 0.085), "#d9c9ee" if x < 0 else "#f5d49a", bevel=0.0) for x in (-0.048, 0.048)] + [box((x, -0.429, 0.395), (0.010, 0.006, 0.055), "#3a4050", bevel=0.0) for x in (-0.048, 0.048)]
    door += [box((0, -0.422, 0.245), (0.12, 0.010, 0.055), "#454c5a", bevel=0.0), disc((0.085, -0.42, 0.31), 0.012, 0.006, "#d6dbe2", around=7)]
    parts += door
    body = made("Body", parts)
    art = [sign]
    for outline, x, z, color in ((star(0.062, 0.5, 5, 0.1), -0.27, 1.675, "#5fa7d6"), (star(0.062, 0.5, 5, -0.15), 0.27, 1.655, "#ea6f58"), (oval(0.075, 0.055, 10), 0.0, 1.665, "#f0955c"),
                                 ([(-0.065, 0.0), (-0.125, 0.045), (-0.125, -0.045)], 0, 1.665, "#f0955c"), ([(0.065, 0.0), (0.125, -0.045), (0.125, 0.045)], 0, 1.665, "#f0955c"), (oval(0.034, 0.025, 8), 0.0, 1.665, "#fbd9a4"),
                                 (oval(0.012, 0.012, 6), -0.17, 1.735, "#f3c658"), (oval(0.012, 0.012, 6), 0.175, 1.735, "#62b56c")):
        art.append(flat([(x + p, -0.409 + (z + q - 1.545) * 0.08 - (0.002 if color == "#fbd9a4" else 0), z + q) for p, q in outline], color, "glow", (0, -1, 0)))
    made("Sign", art, (0, -0.39, 1.67), body)
    # the screen has a mesh of its own, uv 0..1 (left to right, top to bottom)
    grid = 8
    v, uv, f = [], [], []
    ring_ = pane_of(0.315, 0.198, 0.045, 4)
    n = len(ring_)
    for j in range(grid // 2 + 1):
        r = j / (grid / 2)
        for x, z in ring_:
            v.append((x * r, -0.020 * (1 - r * r), z * r))
            uv.append((0.5 + x * r / 0.63, 0.5 + z * r / 0.396))
    for j in range(grid // 2):
        for k in range(n):
            q = [j * n + k, (j + 1) * n + k, (j + 1) * n + (k + 1) % n, j * n + (k + 1) % n]
            f.append(q if j else q[:3])
    screen = mesh_of("Screen", v, f, look(night, "glow"), uv)
    if screen.data.polygons[-1].normal.y > 0:
        screen.data.flip_normals()
    dye(screen, lambda p, m, c: mix(mix(c, "#59688a", 0.8 * math.exp(-((p.x + 0.2) ** 2 + (p.z - 0.13) ** 2) * 14)), "#262c3c", 0.6 * max(abs(p.x) / 0.315, abs(p.z) / 0.198) ** 5))
    at = (0, middle[0] - 0.004 * math.cos(tilt), middle[1] - 0.004 * math.sin(tilt))
    glass = made("Screen", [screen], (0, 0, 0))
    glass.location, glass.rotation_euler = at, (tilt, 0, 0)
    bpy.context.view_layer.update()
    glass.parent = body

    def shown(name, faces, x, z):
        """Small pictures on the screen; they slide in its plane (x, y of the node Screen)."""
        o = made(name, [flat([(p, -0.0235 + (k % 2) * -0.0006, q) for p, q in outline], color, "glow", (0, -1, 0)) for k, (outline, color) in enumerate(faces)], (0, 0, 0))
        o.parent = glass
        o.location = (x, 0, z)

    def pixels(rows, size, colors):
        """A picture of small squares: letters stand for colours."""
        out = []
        for j, row in enumerate(rows):
            k = 0
            while k < len(row):
                e = k
                while e < len(row) and row[e] == row[k]:
                    e += 1
                if row[k] != ".":
                    x0, x1 = ((q - len(row) / 2) * size for q in (k, e))
                    z1, z0 = ((len(rows) / 2 - q) * size for q in (j, j + 1))
                    out.append(([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], colors[row[k]]))
                k = e
        return out
    shown("Hero", pixels((".bbb.", "bwbwb", "bwowb", "bwwwb", ".wwb.", ".o.o."), 0.017, {"b": "#6fa8e6", "w": "#fdfdf6", "o": "#ffb14a"}), -0.17, -0.073)
    shown("Fish0", pixels((".oo..o", "ookooo", ".oo..o"), 0.015, {"o": "#ffb45e", "k": "#3a2f3a"}), 0.02, 0.03)
    shown("Fish1", pixels((".gg..g", "ggkggg", ".gg..g"), 0.013, {"g": "#8fe08a", "k": "#2f3a3a"}), 0.19, 0.10)
    ground = pixels(("rrrrrr", "dddddd"), 0.018, {"r": "#f08a6a", "d": "#c45f55"})
    shown("Ground", [([(p - 0.17, q - 0.142) for p, q in o], c) for o, c in ground] + [([(p + 0.02, q - 0.075) for p, q in o], c) for o, c in ground] + [([(p + 0.20, q - 0.142) for p, q in o], c) for o, c in ground]
          + [([(p - 0.20, q + 0.135) for p, q in o], c) for o, c in pixels(("hh.hh.hh", "hh.hh.hh"), 0.014, {"h": "#ff7f8a"})] + [([(p + 0.02, q + 0.135) for p, q in o], c) for o, c in pixels(("ww.w.ww",), 0.012, {"w": "#dfe6ff"})], 0, 0)
    # the stick and the buttons on the leaning deck
    slope = math.atan2(0.09, 0.265)

    def on_deck(x, y):
        return x, y, 0.955 + 0.012 + (y + 0.30) * 0.09 / 0.265
    p = on_deck(-0.22, -0.42)
    base = spun([(0.078, 0, "#3a3f4c"), (0.072, 0.014, "#4a505e"), (0.035, 0.024, "#4a505e")], around=14)
    made("Stick", [place(soft(base), p, (slope, 0, 0)), stick(p, np.array(p) + (0, -0.02, 0.135), 0.017, "#565d6b", around=7), ball(np.array(p) + (0, -0.024, 0.165), 0.052, "#e65a50", "shine", 12, 8)], p, body)
    for k, x in enumerate((0.07, 0.22)):
        p = on_deck(x, -0.43 + 0.0 * k)
        o = spun([(0.055, 0, "#a83f3f"), (0.055, 0.008, "#e4574e"), (0.050, 0.030, "#ee7466"), (0.0, 0.036, "#ee7466")], around=14)
        made("Button%d" % k, [place(soft(o, much=0.1), p, (slope, 0, 0))], p, body)
    stand((0.0, -1.18, 0), PI, body)



# --- tent, plush penguin, swing, easel, table football ---

def tent():
    wide, top, front, end = 1.04, 1.62, -0.98, 0.98
    pink, cream = "#e5807c", "#f0c96f"

    def ridge(y):
        return top - 0.09 * math.sin(PI * (y - front) / (end - front))

    def side(s, out=0.0):
        """The cloth over one side: u along the tent, v from the floor to the top."""
        def point(u, v):
            y = front + (end - front) * u
            fold = 0.05 * math.sin(PI * v) - 0.010 * math.sin(u * 17 + v * 3) - out
            return s * (wide * (1 - v) + 0.02 * v - fold * 0.85), y, max(0.012, ridge(y) * v - fold * 0.53 + 0.022 * math.sin(u * 14) * (1 - v) ** 4)
        return point
    parts = []
    colors = ("#f0c768", "#5fb0bd", "#e5817b", "#eda062", "#f0c768", "#e5817b", "#5fb0bd")
    for s in (-1, 1):
        parts += quilt(side(s), 4, 4, colors if s < 0 else colors[2:] + colors[:2], 2, "#1c1018", 0.014)
    back = sheet("back", lambda u, v: ((2 * u - 1) * wide * 0.985 * (1 - v), end - 0.02 + 0.015 * math.sin(u * 20) * (1 - v), ridge(end) * v * 0.99 + 0.012), 8, 4, look("#c9686c"), both=True)
    parts.append(dye(back, lambda p, n, c: mix(c, "#8a4256", 0.30 * p.z / top + 0.15 * abs(math.sin(p.x * 14)))))
    # poles: two pairs that cross at the top, and one along each side on the floor
    for y in (front - 0.045, end + 0.045):
        for s in (-1, 1):
            foot, tip = np.array((s * (wide + 0.075), y + s * 0.028, 0.0)), np.array((-s * 0.135, y + s * 0.028, 1.85))
            parts.append(wooden(stick(foot, tip, 0.043, WOOD, around=8, end=0.036), "z", seed=s))
        parts += [ring((0, y, 1.62 + 0.03 * k), 0.066 - 0.004 * k, 0.018, "#dcbd88", count=9, around=5) for k in (0, 1)]
    for s in (-1, 1):
        parts.append(wooden(stick((s * (wide + 0.035), front - 0.17, 0.055), (s * (wide + 0.035), end + 0.17, 0.055), 0.038, WOOD, around=7), "y"))
    # curtains tied to the poles
    zs = [1.52, 1.30, 1.08, 0.86, 0.66, 0.56, 0.42, 0.22, 0.02]
    ws = [0.03, 0.10, 0.14, 0.12, 0.07, 0.07, 0.13, 0.18, 0.21]
    for s in (-1, 1):
        def drape(u, v, s=s):
            j = v * 8
            i = min(int(j), 7)
            z, w = (q[i] + (q[i + 1] - q[i]) * (j - i) for q in (zs, ws))
            x = wide * (1 - z / top) + 0.03
            return s * (x - w * u), front - 0.030 - 0.035 * math.sin(u * PI) - 0.022 * math.sin(u * 3.5 * PI) * min(1.0, w / 0.2), z
        o = sheet("curtain", drape, 7, 12, look(pink), both=True)
        parts.append(dye(o, lambda p, n, c: mix(mix(c, cream, 0.85 if p.z < 0.60 and (int((abs(p.x) - (wide * (1 - p.z / top) + 0.03)) * -16) % 3) == 1 else 0.0), "#9c4a5c", 0.35 * (0.5 + 0.5 * math.sin((abs(p.x) + p.z * 0.35) * 48)) * (1 if p.z < 1.45 else 0.4))))
        x = wide * (1 - 0.60 / top) + 0.03 - 0.03
        parts += [place(ring((0, 0, 0), 0.085, 0.017, "#dcbd88", count=10, around=5), (s * x, front - 0.045, 0.595 + 0.028 * k), (0, s * 0.35, 0)) for k in (0, 1)]
    # a soft floor
    rug = plate([[(a, b) for a, b in rounded(pane_of(0.90, 0.98, 0.22, 4), 0.0)]], 0.075, "#f3e4cb", bevel=0.028)
    place(rug, (0, -0.09, 0.0375), (-PI / 2, 0, 0))
    parts.append(dye(rug, lambda p, n, c: mix(mix(c, "#fffaf0", 0.5 * max(0.0, n.z)), "#cfa67c", 0.5 * max(0.0, 0.7 - n.z))))
    rnd = np.random.default_rng(8)
    for _ in range(9):
        x, y = rnd.uniform(-0.62, 0.62), rnd.uniform(-1.0, 0.1)
        parts.append(dye(ball((x, y, 0.074), (0.05, 0.028, 0.008), "#fff6e6", around=6, rings=4), lambda p, m, c: mix(c, "#dcbd98", 0.7 * max(0.0, -m.y))))
    parts += pillow((-0.30, 0.68, 0.27), (0.52, 0.46, 0.24), "#5f9fb8", (0.9, 0, 0.12))
    parts += pillow((0.28, 0.58, 0.25), (0.50, 0.46, 0.26), "#eebd5e", (0.85, 0.08, -0.15))
    # strings of lights
    bulbs, cords = [], []
    for s in (-1, 1):
        for swag in ([(0.02, 0.96), (0.14, 0.80), (0.36, 0.66), (0.62, 0.68), (0.85, 0.82), (0.98, 0.95)], [(0.0, 0.64), (0.12, 0.38), (0.34, 0.20), (0.58, 0.18), (0.82, 0.34), (0.99, 0.62)]):
            line = curve([side(s, 0.035)(u, v) for u, v in swag], 14)
            cords.append(rope([tuple(q) for q in line], 0.0075, "#5a4a42", around=3, steps=1))
            bulbs += [q + np.array((s * 0.012, 0, -0.028)) for q in line[1:-1:2]]
        line = []
        for k in range(9):  # round a pole in front
            t = 0.10 + 0.78 * k / 8
            foot, tip = np.array((s * (wide + 0.075), front - 0.045, 0.0)), np.array((-s * 0.135, front - 0.045, 1.85))
            line.append(foot + (tip - foot) * t + np.array((s * 0.055 * math.cos(k * 1.6), -0.058, 0.03 * math.sin(k * 1.6))))
        cords.append(rope([tuple(q) for q in line], 0.0075, "#5a4a42", around=3, steps=1))
        bulbs += [q + np.array((0, -0.020, -0.022)) for q in line[::2]]
    body = made("Body", parts + cords)
    for i in range(3):  # three groups that twinkle in turns
        made("Lights%d" % i, [dye(ball(tuple(q), (0.031, 0.031, 0.034), "#ffe48c", "glow", 6, 4), lambda p, n, c: mix(c, "#fffbe0", 0.6 + 0.4 * n.z)) for q in bulbs[i::3]], (0, 0, 0), body)
    lie((0, -0.10, 0.08), 0, body)


def teddy():
    navy, cream, orange = "#607294", "#fbf3e4", "#f0a043"

    def felt(p, n, c):
        return mix(mix(c, "#8698c0", 0.45 * max(0.0, n.z) ** 2), "#39456b", 0.40 * max(0.0, -n.z) + 0.12 * max(0.0, abs(n.x) - 0.5))

    def pale(p, n, c):
        return mix(c, "#d9c3b4", 0.55 * max(0.0, -n.z - 0.05) + 0.25 * max(0.0, abs(n.x) - 0.45))

    def stitches(find, points, color="#8a7a78"):
        """Short seams on the surface between points (x, z) seen from the front."""
        out = []
        for (x0, z0), (x1, z1) in points:
            a, n = find.at((x0, -3, z0))
            b, m = find.at((x1, -3, z1))
            if a is not None and b is not None:
                out.append(stick(a + n * 0.012, b + m * 0.012, 0.0055, color, around=4))
        return out
    torso = ball((0, 0.06, 0.49), (0.51, 0.46, 0.50), navy, around=22, rings=15)
    for v in torso.data.vertices:  # sits: flat and wide below
        v.co.z = max(0.0, v.co.z)
        k = 1 + 0.10 * max(0.0, 0.5 - v.co.z)
        v.co.x, v.co.y = v.co.x * k, v.co.y * k
    find = Skin(torso)
    belly = [(0.375 * math.copysign(abs(math.cos(t)) ** 0.9, math.cos(t)) * (1 - 0.10 * math.sin(t)), 0.385 * math.sin(t)) for t in np.linspace(0, 2 * PI, 22, endpoint=False)]
    parts = [dye(torso, felt), dye(find.patch(belly, cream, (0, 0.45), 0.012, 4), pale)]
    parts += stitches(Skin(parts[1]), [((0.012 * math.sin(z * 9), z), (0.012 * math.sin(z * 9 + 0.3), z + 0.038)) for z in np.arange(0.10, 0.76, 0.068)], "#a8968e")
    parts.append(dye(ball((-0.30, 0.47, 0.12), (0.10, 0.15, 0.075), navy, around=10, rings=7, rot=(0.3, 0, 0.5)), felt))
    body = made("Body", parts)
    head = ball((0, 0.0, 1.12), (0.475, 0.425, 0.405), navy, around=26, rings=18)
    find = Skin(head)
    angles = np.radians([90, 78, 64, 48, 28, 6, -16, -40, -64, -90])
    radii = [0.10, 0.235, 0.330, 0.365, 0.385, 0.400, 0.395, 0.345, 0.290, 0.270]
    turn = [t for t in np.linspace(PI / 2, -PI / 2, 15)]
    mask = [(float(np.interp(-t, -angles, radii)) * math.cos(t), float(np.interp(-t, -angles, radii)) * math.sin(t)) for t in turn]
    mask = mask + [(-x, z) for x, z in reversed(mask[1:-1])]
    face = dye(find.patch(mask, cream, (0, 1.060), 0.012, 5), pale)
    parts = [dye(head, felt), face]
    for s in (-1, 1):
        hit, n = find.at((s * 0.180, -3, 1.125))
        a = math.atan2(n.x, -n.y)
        parts.append(place(ball((0, 0, 0), (0.060, 0.028, 0.076), "#262633", "shine", 14, 9), hit + n * 0.008, (0, 0, a)))
        parts.append(ball(tuple(hit + n * 0.030 + Vector((0.016, 0, 0.026))), 0.019, "#ffffff", "glow", 8, 5))
        parts.append(ball(tuple(hit + n * 0.030 + Vector((-0.016, 0, -0.030))), 0.010, "#ffffff", "glow", 6, 4))
        parts.append(dye(Skin(face).patch(oval(0.074, 0.050, 12), "#f9b3a8", (s * 0.268, 1.000), 0.011, 2)))
    hit, n = find.at((0, -3, 1.05))
    parts.append(dye(ball((0, float(hit.y) - 0.030, 1.055), (0.105, 0.090, 0.042), orange, around=14, rings=9), lambda p, n, c: mix(c, "#ffd07a", 0.55 * max(0.0, n.z))))
    parts.append(dye(ball((0, float(hit.y) - 0.022, 1.026), (0.082, 0.072, 0.034), "#e08a34", around=12, rings=8), lambda p, n, c: mix(c, "#b9602a", 0.5 * max(0.0, n.z))))
    parts += stitches(find, [((0.0, z), (0.0, z + 0.032)) for z in (1.20, 1.26, 1.32, 1.38, 1.43)], "#3f4c74")
    for x, tilt, h in ((-0.045, -0.45, 0.075), (0.012, 0.05, 0.095), (0.062, 0.60, 0.065)):
        parts.append(dye(ball((x, 0.0, 1.535), (0.032, 0.035, h), navy, around=9, rings=7, rot=(0, tilt, 0)), felt))
    made("Head", parts, (0, 0.05, 0.80), body).rotation_euler = (-0.20, 0, 0)  # looks up a little
    bow = []
    for s in (-1, 1):
        o = ball((s * 0.095, 0, 0), (0.100, 0.045, 0.085), "#ee9a5b", around=12, rings=8)
        for v in o.data.vertices:  # narrow in the middle
            k = 0.35 + abs(v.co.x) / 0.14
            v.co.z *= k
        bow.append(dye(o, lambda p, n, c: mix(mix(c, "#ffc491", 0.4 * max(0.0, n.z)), "#b5623a", 0.6 * max(0.0, 1 - abs(p.x) / 0.065))))
    bow.append(ball((0, -0.018, 0), (0.034, 0.038, 0.040), "#f3ab6e", around=10, rings=7))
    for o in bow:
        soft(o)
        place(o, (0, -0.455, 0.725), (-0.10, 0, 0))
    made("Bow", bow, (0, -0.42, 0.735), body)
    for name, s in (("WingL", -1), ("WingR", 1)):
        o = ball((0, 0, -0.20), (0.085, 0.165, 0.275), navy, around=14, rings=10)
        dye(o, lambda p, n, c: felt(p, n, c))
        made(name, [place(o, (s * 0.445, -0.03, 0.73), (0.12, -s * 0.62, 0))], (s * 0.44, -0.03, 0.72), body)
        toes = rounded([(-0.105, -0.165), (0.105, -0.165), (0.135, 0.02), (0.150, 0.115), (0.115, 0.170), (0.070, 0.135), (0.050, 0.185), (0.0, 0.205), (-0.050, 0.185), (-0.070, 0.135), (-0.115, 0.170), (-0.150, 0.115), (-0.135, 0.02)],
                       [0.10, 0.10, 0.08, 0.04, 0.04, 0.01, 0.03, 0.04, 0.03, 0.01, 0.04, 0.04, 0.08], 3)
        foot = plate([[(a * 1.12, b * 1.05) for a, b in toes]], 0.15, orange, bevel=0.034)
        dye(foot, lambda p, n, c: mix(mix(c, "#ffcf80", 0.5 * max(0.0, n.z)), "#c06a2a", 0.4 * max(0.0, -n.z) + 0.12 * max(0.0, n.y)))
        at = (s * 0.345, -0.50, 0.200)
        made("FootL" if s < 0 else "FootR", [place(foot, at, (-0.42, s * 0.18, s * 0.22))], (s * 0.32, -0.40, 0.12), body)
    stand((0, -1.02, 0), PI, body)
    stand((1.10, -0.35, 0), -PI / 2 - 0.35, body)


def swing():
    x, top = 1.06, 2.50
    parts = [wooden(stick((-x - 0.14, 0, top), (x + 0.14, 0, top), 0.075, WOOD, around=12), "x")]
    for s in (-1, 1):
        parts += [place(disc((0, 0, 0), 0.075, 0.02, LIGHT, around=12, bevel=0.012), (s * (x + 0.14), 0, top), (0, 0, s * PI / 2))]
        for q in (-1, 1):
            leg_ = wooden(stick((s * (x + 0.06), q * 0.70, 0.0), (s * x, q * 0.045, top + 0.02), 0.066, WOOD, around=10, end=0.062), "z", seed=q)
            parts += [leg_, knob((s * x, q * 0.040, top + 0.03), 0.070, LIGHT)]
        parts.append(wooden(stick((s * (x + 0.045), -0.49, 0.70), (s * (x + 0.045), 0.49, 0.70), 0.048, WOOD, around=9), "y"))
        parts += [place(disc((0, 0, 0), 0.022, 0.010, DARK, around=7), (s * (x + 0.108), q * 0.505, 0.70), (0, 0, s * PI / 2)) for q in (-1, 1)]
    body = made("Body", parts)
    cord, seat, half = "#e3c896", 0.38, 0.56
    parts = []
    for s in (-1, 1):
        a = s * half
        parts += [ring((a + 0.022 * k, 0, top), 0.088, 0.021, cord, count=14, around=6, flat="x") for k in (-1, 1)]
        parts += [ball((a, 0, top - 0.115), (0.040, 0.040, 0.038), "#d3b27c", around=9, rings=6), ball((a, 0, top - 0.175), (0.033, 0.033, 0.03), cord, around=9, rings=6)]

        def twisted(u, v, a=a):
            t = 2 * PI * u
            r = 0.024 + 0.005 * math.cos(2 * t - v * 60)
            return a + r * math.cos(t), r * math.sin(t), top - 0.17 - (top - 0.17 - seat - 0.34) * v
        o = sheet("rope", twisted, 6, 30, look(cord), closed=True)
        parts.append(dye(o, lambda p, n, c, a=a: mix(c, "#a9814f", 0.55 * max(0.0, math.sin(2 * math.atan2(p.y, p.x - a) - (top - 0.17 - p.z) / (top - 0.51 - seat) * 60)))))
        parts += [ball((a, 0, seat + 0.33), (0.040, 0.040, 0.042), "#d3b27c", around=9, rings=6)]
        parts += [stick((a, 0, seat + 0.32), (s * (half + 0.005), q * 0.16, seat + 0.015), 0.018, cord, around=6) for q in (-1, 1)]
        parts += [ball((s * (half + 0.005), q * 0.16, seat - 0.055), (0.032, 0.032, 0.026), "#d3b27c", around=8, rings=5) for q in (-1, 1)]
    line = [(-0.66 + 0.165 * k, 0, seat - 0.05 + 0.055 * abs(-1 + 0.25 * k) ** 2) for k in range(9)]
    parts.append(wooden(beam(line, 0.42, 0.055, LIGHT, side=(0, 1, 0)), "x"))
    seat_ = made("Swing", parts, (0, 0, top), body)
    sit((0, -0.02, seat - 0.02), 0, seat_)


def easel():
    lean = 0.235
    parts = []

    def on(x, z, out=0.0):
        """The leaning plane of the front legs."""
        return x, -0.42 + z * math.tan(lean) - out, z
    for s in (-1, 1):
        a, b = on(s * 0.46, 0.0), on(s * 0.17, 1.74)
        parts.append(wooden(beam([a, b], 0.095, 0.062, WOOD, side=(1, 0, 0)), "z", seed=s))
        parts.append(wooden(beam([(s * 0.44, 0.50, 0.0), (s * 0.15, 0.06, 1.70)], 0.085, 0.06, WOOD, side=(1, 0, 0)), "z", seed=s + 2))
        parts.append(wooden(beam([(s * 0.365, -0.24, 0.62), (s * 0.355, 0.32, 0.62)], 0.045, 0.075, LIGHT, side=(1, 0, 0)), "y"))
        parts.append(place(disc((0, 0, 0), 0.026, 0.014, DARK, around=8), (s * 0.385, 0.30, 0.62), (0, 0, s * PI / 2)))
    parts.append(plank((0, 0.33, 0.62), (0.80, 0.045, 0.085), WOOD))
    parts.append(plank((0, -0.04, 1.55), (0.46, 0.05, 0.09), WOOD))
    parts.append(wooden(beam([on(0, 0.60, -0.01), on(0, 1.93, -0.01)], 0.115, 0.075, WOOD, side=(1, 0, 0)), "z"))
    parts.append(place(plank((0, 0, 0), (0.98, 0.20, 0.075), LIGHT, 0.016), on(0, 0.655, 0.07), (lean * 0.3, 0, 0)))
    parts.append(place(plank((0, 0, 0), (0.98, 0.030, 0.05), WOOD, 0.008), on(0, 0.700, 0.155), (lean * 0.3, 0, 0)))
    parts.append(place(plank((0, 0, 0), (0.30, 0.15, 0.10), LIGHT, 0.018), on(0, 1.70, 0.045), (-lean, 0, 0)))
    parts.append(place(disc((0, 0, 0), 0.028, 0.02, DARK, around=8), on(0, 1.70, 0.12), (-lean, 0, 0)))
    body = made("Body", parts)
    # the canvas has its pivot below in the middle; pictures lie on it (x, y of the node)
    w, h = 0.86, 0.96
    sheet_ = box((0, 0, h / 2), (w, 0.05, h), "#fdf9f0", bevel=0.010, segments=1)
    canvas = made("Canvas", [dye(sheet_, lambda p, n, c: mix(c, "#c9b9a4", 0.55 if n.y > -0.7 else 0.0))], (0, 0, 0))
    canvas.location, canvas.rotation_euler = on(0, 0.700, 0.060), (-lean, 0, 0)
    bpy.context.view_layer.update()
    canvas.parent = body
    def art(name, faces):
        out, layer, last = [], 0, None
        for outline, color in faces:  # every new colour lies a little higher
            layer, last = layer + (color != last), color
            out.append(flat([(x, -0.0270 - 0.0007 * layer, h / 2 + z) for x, z in outline], color, up=(0, -1, 0)))
        for o in out:
            dye(o)
        o = made(name, out, (0, 0, h / 2))
        o.parent = canvas

    def strokes(seed, count_, color, colors, x0, x1, z0, z1, tilt, wide):
        """Quick lines of a brush, side by side."""
        rnd = np.random.default_rng(seed)
        out = []
        d = np.array((math.cos(tilt), math.sin(tilt)))
        m = np.array((-d[1], d[0]))
        for k in range(count_):
            t = (k + 0.5) / count_
            c = np.array((x0 + (x1 - x0) * t, z0 + (z1 - z0) * t)) + rnd.uniform(-0.03, 0.03, 2)
            q = wide * (0.55 + 0.45 * math.sin(PI * t) ** 0.6) * rnd.uniform(0.85, 1.1)
            b = rnd.uniform(0.026, 0.036)
            line = [c - d * q - m * b * 0.5, c - d * (q - 0.02) - m * b, c + d * (q - 0.03) - m * b * 0.9, c + d * q, c + d * (q - 0.015) + m * b, c - d * (q - 0.03) + m * b * 0.9]
            out.append(([tuple(p) for p in line], colors[k % len(colors)]))
        return out
    sea = strokes(2, 11, None, ("#8fd3e6", "#a9dfec", "#7cc8e0"), -0.17, 0.19, 0.29, -0.09, 0.62, 0.30) + strokes(3, 8, None, ("#5fa8dc", "#74b6e2", "#4f97d0"), -0.16, 0.20, -0.13, -0.31, 0.62, 0.21)
    fish = [([(0.12, 0.03), (0.21, 0.13), (0.27, 0.15), (0.245, 0.05), (0.29, -0.04), (0.21, -0.03), (0.13, -0.015)], "#ee8c45"), ([(-0.07, 0.12), (-0.02, 0.185), (0.06, 0.175), (0.09, 0.10)], "#f0954c"), ([(-0.03, -0.11), (0.0, -0.17), (0.055, -0.155), (0.045, -0.10)], "#ee8c45"),
            ([(-0.24, 0.005), (-0.20, 0.07), (-0.12, 0.125), (-0.01, 0.14), (0.08, 0.10), (0.15, 0.03), (0.15, -0.01), (0.08, -0.08), (-0.01, -0.12), (-0.11, -0.11), (-0.20, -0.06)], "#f7a552"),
            ([(-0.24, 0.005), (-0.20, 0.07), (-0.12, 0.125), (-0.085, 0.06), (-0.085, -0.05), (-0.11, -0.11), (-0.20, -0.06)], "#fcc56c"), ([(-0.02, 0.02), (0.045, 0.045), (0.05, -0.01), (0.02, -0.05), (-0.02, -0.03)], "#ec7f3e"),
            (oval(0.021, 0.024, 8), "#4a2f2a")]
    fish[-1] = ([(x - 0.155, z + 0.035) for x, z in fish[-1][0]], "#4a2f2a")
    fish += [([(x - 0.149, z + 0.043) for x, z in oval(0.007, 0.007, 6)], "#ffffff"), ([(-0.225, -0.030), (-0.19, -0.040), (-0.175, -0.028), (-0.19, -0.032)], "#b5553f")]
    stars = [([(x + dx, z + dz) for x, z in star(r, 0.5, 5, t)], c) for dx, dz, r, t, c in ((0.33, 0.37, 0.046, 0.2, "#f7d275"), (0.33, 0.27, 0.050, 0.0, "#f9dc8c"), (-0.33, 0.34, 0.038, 0.3, "#ef8f86"), (0.34, -0.30, 0.046, 0.5, "#f5b85f"))]
    art("Art0", sea + fish + stars)  # like in the reference: a fish; the others are the next pictures (a script shows one at a time)
    snow = strokes(5, 10, None, ("#a9d8ef", "#bfe3f3", "#97cdea"), -0.18, 0.18, 0.33, -0.02, 0.5, 0.33) + strokes(6, 6, None, ("#eef6fb", "#dceefa", "#cfe6f5"), -0.05, 0.05, -0.20, -0.36, 0.05, 0.36)
    bird = [([(-0.17, -0.02), (-0.25, -0.13), (-0.21, -0.16), (-0.13, -0.09)], "#46506a"), ([(0.17, -0.02), (0.27, 0.07), (0.30, 0.03), (0.15, -0.10)], "#46506a"), (oval(0.075, 0.030, 9, 0.1), "#f0a03c"), (oval(0.075, 0.030, 9, -0.1), "#f0a03c"),
            ([(x, z - 0.04) for x, z in oval(0.175, 0.235, 18)], "#4f5a76"), ([(x, z - 0.09) for x, z in oval(0.125, 0.165, 14)], "#fdf6e6"), ([(x - 0.055, z + 0.075) for x, z in oval(0.065, 0.065, 11)], "#fdf6e6"), ([(x + 0.055, z + 0.075) for x, z in oval(0.065, 0.065, 11)], "#fdf6e6"),
            ([(x - 0.055, z + 0.085) for x, z in oval(0.016, 0.022, 8)], "#26242e"), ([(x + 0.055, z + 0.085) for x, z in oval(0.016, 0.022, 8)], "#26242e"), ([(-0.035, 0.055), (0.0, 0.015), (0.035, 0.055), (0.0, 0.068)], "#f0a03c"),
            ([(x - 0.095, z + 0.045) for x, z in oval(0.022, 0.014, 7)], "#f5a9a0"), ([(x + 0.095, z + 0.045) for x, z in oval(0.022, 0.014, 7)], "#f5a9a0")]
    for i, dx in ((2, -0.08), (3, 0.08)):
        bird[i] = ([(x + dx, z - 0.275) for x, z in bird[i][0]], bird[i][1])
    flakes = [([(x + dx, z + dz) for x, z in star(0.030, 0.35, 6, t)], "#ffffff") for dx, dz, t in ((-0.29, 0.25, 0.0), (0.30, 0.28, 0.2), (-0.31, 0.03, 0.4), (0.33, -0.08, 0.1), (0.02, 0.33, 0.3))]
    art("Art1", snow + bird + flakes)  # a penguin
    land = strokes(7, 9, None, ("#8ccb7e", "#9fd68c", "#7cbd72"), -0.05, 0.05, -0.24, -0.38, 0.10, 0.37)
    bow = []
    for k, color in enumerate(("#ea6f62", "#f29a52", "#f7d164", "#7cc47a", "#62a9dc", "#a98ad0")):
        a, b = 0.335 - 0.037 * k, 0.335 - 0.037 * (k + 1)
        ts = np.linspace(0.04 * PI, 0.96 * PI, 13)
        for i in range(12):
            bow.append(([(a * math.cos(ts[i]), -0.22 + a * math.sin(ts[i]) * 1.15), (a * math.cos(ts[i + 1]), -0.22 + a * math.sin(ts[i + 1]) * 1.15), (b * math.cos(ts[i + 1]), -0.22 + b * math.sin(ts[i + 1]) * 1.15), (b * math.cos(ts[i]), -0.22 + b * math.sin(ts[i]) * 1.15)], color))
    sun = [([(x - 0.27, z + 0.31) for x, z in star(0.115, 0.68, 10)], "#f7b84f"), ([(x - 0.27, z + 0.31) for x, z in oval(0.068, 0.068, 12)], "#fbd873")]
    house = [([(-0.10, -0.30), (0.10, -0.30), (0.10, -0.14), (-0.10, -0.14)], "#f3dcb4"), ([(-0.135, -0.14), (0.135, -0.14), (0.0, -0.02)], "#e2665f"), ([(-0.030, -0.30), (0.030, -0.30), (0.030, -0.20), (-0.030, -0.20)], "#8a5a38"), ([(0.05, -0.21), (0.085, -0.21), (0.085, -0.175), (0.05, -0.175)], "#7fc0e6")]
    art("Art2", bow + land + sun + house)  # a rainbow over a house
    # the brush lies on the tray
    o = [spun([(0.0, 0.0, "#6d4a2e"), (0.022, 0.035, "#7d5634"), (0.036, 0.085, "#7d5634"), (0.024, 0.125, "#c4ccd6"), (0.021, 0.205, "#c4ccd6"), (0.026, 0.215, "#4f97cf"), (0.028, 0.40, "#d9e2ea"), (0.028, 0.415, "#dd6152"), (0.021, 0.60, "#dd6152"), (0.012, 0.63, "#dd6152")], around=9, turn=(0, PI / 2, 0))]
    at = on(-0.27, 0.722, 0.120)
    made("Brush", [place(soft(q), at, (0, 0, 0.03)) for q in o], at, body)
    stand((0.05, -1.22, 0), PI, body)


def football():
    long, deep, low, rim = 1.74, 1.00, 0.60, 0.97
    oak, dark = "#b87a45", "#94592f"
    parts = []
    frame = plate([pane_of(long / 2, deep / 2, 0.07, 4), pane_of(long / 2 - 0.115, deep / 2 - 0.095, 0.02, 2)], rim - low, oak, bevel=0.014)
    place(frame, (0, 0, (rim + low) / 2), (-PI / 2, 0, 0))
    parts.append(dye(frame, lambda p, n, c: mix(mix(c, LIGHT if math.sin(p.z * 60 + 1.5 * math.sin(p.x * 3 + p.y * 3)) > 0 else dark, 0.16), LIGHT, 0.65 * max(0.0, n.z)) if n.z > -0.5 else mix(c, dark, 0.6)))
    fx, fy, fz = long / 2 - 0.11, deep / 2 - 0.09, 0.735
    pitch = [(-fx, -fy, fz), (fx, -fy, fz), (fx, fy, fz), (-fx, fy, fz)]
    parts.append(dye(flat(pitch, "#5fae5f", up=(0, 0, 1))))
    for k in range(7):  # mown stripes
        if k % 2:
            a, b = -fx + 2 * fx * k / 7, -fx + 2 * fx * (k + 1) / 7
            parts.append(dye(flat([(a, -fy, fz + 0.0015), (b, -fy, fz + 0.0015), (b, fy, fz + 0.0015), (a, fy, fz + 0.0015)], "#6fbd6b", up=(0, 0, 1))))

    def chalk(x0, y0, x1, y1):
        parts.append(dye(flat([(x0, y0, fz + 0.003), (x1, y0, fz + 0.003), (x1, y1, fz + 0.003), (x0, y1, fz + 0.003)], "#eef7e6", up=(0, 0, 1))))
    chalk(-0.006, -fy, 0.006, fy)
    v = [(r * math.cos(a), r * math.sin(a), fz + 0.003) for r in (0.135, 0.123) for a in np.linspace(0, 2 * PI, 20, endpoint=False)]
    o = mesh_of("circle", v, [(k, (k + 1) % 20, 20 + (k + 1) % 20, 20 + k) for k in range(20)], look("#eef7e6"))
    if o.data.polygons[0].normal.z < 0:
        o.data.flip_normals()
    parts.append(dye(o))
    for s in (-1, 1):
        x0, x1 = sorted((s * fx, s * (fx - 0.17)))
        chalk(x0, -0.19, x1, -0.178), chalk(x0, 0.178, x1, 0.19), chalk(s * (fx - 0.17) - 0.006, -0.19, s * (fx - 0.17) + 0.006, 0.19)
        parts.append(place(plate([pane_of(0.105, 0.052, 0.04, 4)], 0.012, "#4a3022", bevel=0.003), (s * (fx - 0.002), 0, fz + 0.075), (0, 0, PI / 2)))  # goals, inside and outside
        parts.append(place(plate([pane_of(0.120, 0.045, 0.042, 4)], 0.012, "#3f2a20", bevel=0.003, edge="#7a4d2c"), (s * long / 2, 0, 0.75), (0, 0, PI / 2)))
        for q in (-1, 1):
            o = box((0, 0, 0), (0.17, 0.17, low + 0.02), WOOD, bevel=0.012, segments=1)
            for p in o.data.vertices:  # thinner at the foot
                k = 0.68 + 0.32 * (p.co.z / low + 0.5)
                p.co.x, p.co.y = p.co.x * k, p.co.y * k
            parts.append(place(wooden(o, "z", seed=s + q), (s * (long / 2 - 0.115), q * (deep / 2 - 0.105), (low + 0.02) / 2)))
            for z in (low + 0.08, rim - 0.08):
                parts.append(place(disc((0, 0, 0), 0.020, 0.010, "#6d6f78", around=8), (s * (long / 2 - 0.075), q * deep / 2, z), (0, 0, 0 if q < 0 else PI)))
        # beads that count the goals
        x = s * (long / 2 - 0.058)
        parts += [stick((x, -0.17, rim + 0.030), (x, 0.17, rim + 0.030), 0.008, METAL, around=5)] + [ball((x, q * 0.175, rim + 0.030), 0.034, "#d9534b", around=9, rings=6) for q in (-1, 1)]
        parts += [ring((x, -0.105 + 0.030 * k, rim + 0.030), 0.018, 0.0085, "#8d96a4", count=7, around=3, flat="y") for k in range(8)]
    rods = [(-0.60, "blue", (0.0,)), (-0.36, "red", (-0.16, 0.16)), (-0.12, "blue", (-0.22, 0.0, 0.22)), (0.12, "red", (-0.22, 0.0, 0.22)), (0.36, "blue", (-0.16, 0.16)), (0.60, "red", (0.0,))]
    height = 0.905
    for x, _team, _men in rods:
        for q in (-1, 1):
            parts.append(place(disc((0, 0, 0), 0.027, 0.012, "#5f6470", around=9), (x, q * deep / 2, height), (0, 0, 0 if q < 0 else PI)))
    body = made("Body", parts)
    paint = {"blue": ("#4f94cf", "#8cc0e8"), "red": ("#ee6f3f", "#f7a06f")}
    for i, (x, team, men) in enumerate(rods):
        color, light = paint[team]
        q = -1 if team == "red" else 1  # each team plays from its own side
        rod = [stick((x, -deep / 2 - (0.15 if q < 0 else 0.085), height), (x, deep / 2 + (0.15 if q > 0 else 0.085), height), 0.0125, "#c3cad3", around=7)]
        grip = spun([(0.024, 0.0, color), (0.034, 0.012, color), (0.030, 0.05, color), (0.036, 0.15, color), (0.030, 0.17, light), (0.0, 0.174, light)], around=10, turn=(PI / 2, 0, 0) if q < 0 else (-PI / 2, 0, 0))
        rod.append(place(grip, (x, q * (deep / 2 + 0.10), height)))
        for y in men:
            rod += [box((x, y, height - 0.012), (0.058, 0.082, 0.095), color, bevel=0.016, segments=1), ball((x, y, height + 0.062), (0.030, 0.030, 0.032), light, around=8, rings=6),
                    box((x, y, height - 0.095), (0.036, 0.055, 0.085), light, bevel=0.0), box((x, y, height - 0.137), (0.062, 0.062, 0.028), color, bevel=0.0)]
        made("Rod%d" % i, rod, (x, 0, height), body)
    made("Ball", [tint(ball((0.0, -0.09, fz + 0.026), 0.026, "#ffffff", around=8, rings=6), lambda p, n: "#ffffff" if (int(math.degrees(math.atan2(n.y, n.x)) // 45) + int(n.z * 2 + 2)) % 3 else "#4a4f5c")], (0.0, -0.09, fz + 0.026), body)
    stand((-0.40, -1.20, 0), PI, body)
    stand((0.40, 1.20, 0), 0, body)


if __name__ == "__main__":
    build((minitramp, ballpit, houseslide, rockseal, train, drums, dollhouse, blocks, toychest, arcade, tent, teddy, swing, easel, football))
