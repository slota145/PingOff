"""The karts of the penguin race (docs/references/kart_cars.jpg): assets/models/kart/car_<id>.glb and what the game must know about them in cars.json.
This file: what all karts are made of, and red, sledge, fish, bath, egg, rocket; the others are in kart_cars_2.py and kart_cars_3.py.
Blender axes: the front is -Y, Z up, the left side of the kart is +X, metres, wheels on z = 0. A penguin 1.5 m tall stands in the hole and sticks out from the belly up;
the camera is behind the kart, so what lies behind the hole stays below about 1.2 m.
Nodes: Body, WheelFL/FR/BL/BR (one mesh; the axle is x, the right ones are turned round), Steer, Sway* (dangles), Spin* (turns). Every node is one surface.
tools/blender/build.sh "kart_cars.py [id ...]"   (writes only these; cars.json keeps the rest)"""
import json
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
from furniture_kit import _paint, ball, box, dye, look, made, mesh_of, mix, place, ring, rope, slab, stick, turned  # noqa: E402,F401
from shapes import reset, sheet  # noqa: E402

FOLDER = os.path.join(shapes.OUT, "kart")
TAU = 2 * math.pi
RUBBER, TREAD, DARK, LEATHER, METAL, CHROME = "#33363f", "#41454f", "#23252d", "#3a3d47", "#8f99a8", "#d5dce6"
WHITE, CREAM, GOLD = "#fffaf0", "#f6e9cf", "#f7b928"
HOLE = (0.0, 0.15, 0.57, 0.62)   # the hole for the penguin: middle x, y and half its width and length


def smooth(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


# --- shapes ---

def spline(keys, t):
    """Catmull-Rom through a list of tuples; t = 0 .. len - 1."""
    keys = np.array(keys, float)
    i = min(int(t), len(keys) - 2)
    q = [keys[min(max(i + k, 0), len(keys) - 1)] for k in (-1, 0, 1, 2)]
    t -= i
    return 0.5 * (2 * q[1] + (q[2] - q[0]) * t + (2 * q[0] - 5 * q[1] + 4 * q[2] - q[3]) * t * t + (3 * q[1] - q[0] - 3 * q[2] + q[3]) * t ** 3)


def hull(keys, color, around=24, steps=2, full=2.5, sharp=60):
    """A body along the kart: keys = [(y, half width, bottom, top), ...] from the front to the back; full = 2 round, more = boxy."""
    n = (len(keys) - 1) * steps
    v, f = [], []
    for j in range(n + 1):
        y, w, z0, z1 = spline(keys, j / steps)
        for i in range(around):
            a = TAU * i / around
            c, s = math.cos(a), math.sin(a)
            v.append((max(w, 0.01) * math.copysign(abs(c) ** (2 / full), c), y, (z0 + z1) / 2 + (z1 - z0) / 2 * math.copysign(abs(s) ** (2 / full), s)))
    for j in range(n):
        f += [[j * around + i, j * around + (i + 1) % around, (j + 1) * around + (i + 1) % around, (j + 1) * around + i] for i in range(around)]
    f += [list(range(around))[::-1], [n * around + i for i in range(around)]]
    o = mesh_of("hull", v, shapes._outwards(v, f), look(color))
    o.data.use_auto_smooth, o.data.auto_smooth_angle = True, math.radians(sharp)
    return o


def cut(o, floor, color, hole=HOLE, top=3.0, narrow=0.88, around=28, sharp=50, full=2.0):
    """The hole for the penguin, its inside painted in another colour, darker down there."""
    x, y, rx, ry = hole
    v = []
    for z, k in ((floor, narrow), (floor + 0.45, 1.0), (top, 1.0)):
        for i in range(around):
            c, s = math.cos(TAU * i / around), math.sin(TAU * i / around)
            v.append((x + rx * k * math.copysign(abs(c) ** (2 / full), c), y + ry * k * math.copysign(abs(s) ** (2 / full), s), z))
    f = [[j * around + i, j * around + (i + 1) % around, (j + 1) * around + (i + 1) % around, (j + 1) * around + i] for j in range(2) for i in range(around)]
    f += [list(range(around))[::-1], [2 * around + i for i in range(around)]]
    tool = mesh_of("hole", v, f, look(color))
    slot = len(o.data.materials)
    mats = list(o.data.materials) + [look(color)]
    o.data.materials.append(look(color))
    tool.data.materials.clear()
    for m in mats:
        tool.data.materials.append(m)
    for p in tool.data.polygons:
        p.material_index = slot
    m = o.modifiers.new("cut", "BOOLEAN")
    m.object, m.operation, m.solver = tool, "DIFFERENCE", "EXACT"
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier="cut")
    bpy.data.objects.remove(tool, do_unlink=True)
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.use_auto_smooth, o.data.auto_smooth_angle = True, math.radians(sharp)
    return o


def tree(o):
    return BVHTree.FromPolygons([v.co for v in o.data.vertices], [list(p.vertices) for p in o.data.polygons])


def lip(on, thick, color, hole=HOLE, count=24, around=6, up=0.0, full=2.0):
    """A soft edge round the hole; on = the tree of the body before it was cut."""
    x, y, rx, ry = hole
    pts = []
    for i in range(count):
        c, s = math.cos(TAU * i / count), math.sin(TAU * i / count)
        px, py = x + rx * math.copysign(abs(c) ** (2 / full), c), y + ry * math.copysign(abs(s) ** (2 / full), s)
        hit = on.ray_cast(Vector((px, py, 4)), Vector((0, 0, -1)))[0]
        pts.append((px, py, (hit.z if hit else 0.8) + up))
    return rope(pts, thick, color, around=around, steps=1, closed=True)


def decal(on, outline, at, way, color, up=(0, 0, 1), out=0.010, rings=2, wide=1.0):
    """A flat picture stuck on a body: outline = [(right, up), ...] seen by somebody who looks along way from the point at."""
    way = np.array(way, float) / np.linalg.norm(way)
    right = np.cross(way, up)
    right /= np.linalg.norm(right)
    top = np.cross(right, way)
    n = len(outline)
    mid = np.mean(np.array(outline, float), axis=0)
    v = []
    for q in [mid] + [mid + (np.array(p, float) - mid) * k / rings for k in range(1, rings + 1) for p in outline]:
        start = np.array(at, float) + right * q[0] * wide + top * q[1]
        hit = on.ray_cast(Vector(start), Vector(way))
        if not hit[0]:  # beside the body: to its nearest point
            hit = on.find_nearest(Vector(start + way * float(np.dot(np.array(on.find_nearest(Vector(start))[0]) - start, way))))
        p = np.array(hit[0])
        v.append(tuple(p - way * out * 0.6 + np.array(hit[1]) * out * 0.6))
    f = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    for k in range(rings - 1):
        f += [(1 + k * n + i, 1 + (k + 1) * n + i, 1 + (k + 1) * n + (i + 1) % n, 1 + k * n + (i + 1) % n) for i in range(n)]
    o = mesh_of("decal", v, f, look(color))
    if sum(np.dot(p.normal, way) * p.area for p in o.data.polygons) > 0:
        o.data.flip_normals()
    return o


def stripe(on, line, wide, way, color, across, out=0.010):
    """A band stuck on a body along the points of line; way = where it is pressed, across = its width."""
    way, across = Vector(way).normalized(), np.array(across, float)
    v, f, rows = [], [], []
    for p in line:
        hits = [on.ray_cast(Vector(tuple(np.array(p, float) + across * k * wide / 2)), way) for k in (-1, -0.33, 0.33, 1)]
        if all(hit[0] for hit in hits):
            rows.append(p)
            v += [tuple(hit[0] + hit[1] * out) for hit in hits]
    for i in range(len(rows) - 1):
        f += [(4 * i + k, 4 * i + k + 1, 4 * i + k + 5, 4 * i + k + 4) for k in range(3)]
    o = mesh_of("stripe", v, f, look(color))
    if sum(np.dot(p.normal, way) * p.area for p in o.data.polygons) > 0:
        o.data.flip_normals()
    return o


def round_line(r, n=14, wide=1.0):
    return [(r * wide * math.cos(TAU * i / n), r * math.sin(TAU * i / n)) for i in range(n)]


def fish_on(on, at, way, size, color, up=(0, 0, 1), eye=True, face=1, lift=0.0):
    """The fish of the coins as a sticker; face = 1 looks to the right."""
    f = face
    parts = [decal(on, [(f * size * x, size * z) for x, z in ((0.62, 0.0), (0.42, 0.24), (0.08, 0.33), (-0.26, 0.17), (-0.42, 0.0), (-0.26, -0.17), (0.08, -0.33), (0.42, -0.24))], at, way, color, up, 0.022 + lift, 1),
             decal(on, [(f * size * x, size * z) for x, z in ((-0.28, 0.0), (-0.72, 0.33), (-0.62, 0.0), (-0.72, -0.33))], at, way, color, up, 0.022 + lift, 1)]
    if eye:
        way = np.array(way, float) / np.linalg.norm(way)
        right = np.cross(way, up)
        parts.append(decal(on, round_line(size * 0.075, 6), np.array(at) + right * f * size * 0.36 + np.array(up, float) * size * 0.07, way, DARK, up, 0.032 + lift, 1))
    return parts


def melt(parts, voxel=0.045, soft=6, triangles=1500):
    """Balls become one soft toy: joined, melted together and thinned out. Paint it with its shade afterwards."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    o = parts[0]
    m = o.modifiers.new("r", "REMESH")
    m.mode, m.voxel_size = "VOXEL", voxel
    s = o.modifiers.new("s", "SMOOTH")
    s.factor, s.iterations = 0.5, soft
    for name in ("r", "s"):
        bpy.ops.object.modifier_apply(modifier=name)
    d = o.modifiers.new("d", "DECIMATE")
    d.ratio = triangles / sum(len(p.vertices) - 2 for p in o.data.polygons)
    bpy.ops.object.modifier_apply(modifier="d")
    for p in o.data.polygons:
        p.use_smooth = True
        p.material_index = 0
    return o


def spun(profile, around=16, sharp=40, wave=None):
    """Turned round the x axis: profile = [(x, radius, colour of the band after this point), ...] from the inside of a wheel to its outside."""
    v, f, slots, colors = [], [], [], []
    for i, (x, r, *_rest) in enumerate(profile):
        for k in range(around):
            a = TAU * k / around
            q = r * (wave(k) if wave and r > 0.6 * max(p[1] for p in profile) else 1.0)
            v.append((x, q * math.cos(a), q * math.sin(a)))
    for i in range(len(profile) - 1):
        for k in range(around):
            m = (k + 1) % around
            f.append([i * around + k, i * around + m, (i + 1) * around + m, (i + 1) * around + k])
            slots.append(profile[i][2])
    n = len(profile) - 1
    f += [list(range(around))[::-1], [n * around + k for k in range(around)]]
    slots += [profile[0][2], profile[n - 1][2]]
    o = mesh_of("spun", v, shapes._outwards(v, f), look(slots[0]))
    o.data.materials.clear()
    for p, c in zip(o.data.polygons, slots):
        if c not in colors:
            colors.append(c)
            o.data.materials.append(look(c))
        p.material_index = colors.index(c)
    o.data.use_auto_smooth, o.data.auto_smooth_angle = True, math.radians(sharp)
    return o


# --- what every kart has ---

def tyre_shade(p, n, c):
    return mix(c, "#ffffff", 0.05 + 0.10 * max(0.0, n.x))


def lugs(r, wide, count, color, high=0.045, slant=0.20, thick=0.55):
    """The thick tread of a tractor: slanted blocks on both sides of the tyre."""
    v, f = [], []
    step = TAU / count
    for k in range(count):
        for s in (-1, 1):
            b = k * step + (0.25 if s > 0 else -0.25) * step
            low, top = [], []
            for x, a0 in ((0.0, 0.0), (wide * 0.505, slant)):
                for d in (-0.5, 0.5):
                    a = b + a0 + d * thick * step
                    e = b + a0 + d * thick * 0.72 * step
                    q = r * (0.87 if x > 0 else 1.0)
                    low.append((s * x, (q - 0.01) * math.cos(a), (q - 0.01) * math.sin(a)))
                    top.append((s * x * 0.97 + s * 0.004, (q + high) * math.cos(e), (q + high) * math.sin(e)))
            n = len(v)
            v += low + top
            quads = [(4, 5, 7, 6), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]  # without the bottom and the side in the middle
            heart = np.mean(v[n:], axis=0)
            for q in quads:
                a, b, c = (np.array(v[n + i]) for i in q[:3])
                f.append([n + i for i in (q if np.dot(np.cross(b - a, c - a), a - heart) > 0 else q[::-1])])
    o = mesh_of("lugs", v, f, look(color))
    o.data.use_auto_smooth, o.data.auto_smooth_angle = True, math.radians(25)
    return o


def spokes(count, r0, r1, x, wide, color, deep=0.05):
    parts = []
    for k in range(count):
        a = TAU * (k + 0.5) / count
        parts.append(place(box((0, 0, (r0 + r1) / 2), (deep, wide, r1 - r0), color, bevel=0.0), (x, 0, 0), (-a, 0, 0)))
    return parts


def deeper(color, much=0.45):
    """A darker "#rrggbb"."""
    return "#%02x%02x%02x" % tuple(round(255 * c * (1 - much * (1.0 - 0.25 * c))) for c in shapes.rgb(color))


def wheel(*args, **more):
    """One wheel round the origin, its outside to +x: style, radius, width, the colours of tyre, rim, hub, tread."""
    return [dye(o, tyre_shade) for o in wheel_plain(*args, **more)]


def wheel_plain(style, r, wide, tyre=RUBBER, rim="#e8edf2", hub=METAL, tread=TREAD):
    w = wide / 2
    if style == "road":
        prof = [(-w * 0.85, r * 0.55, DARK), (-w, r * 0.80, tyre), (-w * 0.72, r, tyre), (-w * 0.40, r, tyre), (-w * 0.33, r * 0.955, tread), (-w * 0.26, r, tyre), (w * 0.26, r, tyre), (w * 0.33, r * 0.955, tread), (w * 0.40, r, tyre), (w * 0.72, r, tyre),
                (w, r * 0.80, tyre), (w * 0.94, r * 0.60, rim), (w * 0.86, r * 0.52, deeper(rim)), (w * 0.35, r * 0.46, deeper(rim)), (w * 0.5, r * 0.2, hub), (w * 0.84, r * 0.14, hub)]
        parts = [spun(prof, 16)] + spokes(5, r * 0.17, r * 0.52, w * 0.66, r * 0.16, rim, 0.04)
    elif style == "tractor":
        q = r - 0.045
        prof = [(-w * 0.85, q * 0.55, DARK), (-w, q * 0.80, tyre), (-w * 0.6, q, tyre), (w * 0.6, q, tyre), (w, q * 0.80, tyre), (w * 0.94, q * 0.64, rim), (w * 0.86, q * 0.55, deeper(rim)), (w * 0.35, q * 0.48, deeper(rim)), (w * 0.45, q * 0.2, hub), (w * 0.84, q * 0.14, hub)]
        parts = [spun(prof, 14), lugs(q, wide, 12, tread)] + spokes(5, q * 0.17, q * 0.55, w * 0.62, q * 0.17, rim, 0.04)
    elif style == "wood":
        prof = [(-w * 0.7, r * 0.7, DARK), (-w, r * 0.72, tyre), (-w, r * 0.98, tread), (-w * 0.55, r, tyre), (-w * 0.5, r * 0.965, tyre), (w * 0.5, r * 0.965, tread), (w * 0.55, r, tread), (w, r * 0.98, tread),
                (w, r * 0.86, tyre), (w * 0.96, r * 0.68, tyre), (w * 0.35, r * 0.66, DARK), (w * 0.35, r * 0.2, hub), (w * 1.12, r * 0.13, hub)]
        parts = [spun(prof, 16)] + spokes(7, r * 0.17, r * 0.7, w * 0.62, r * 0.13, rim, 0.06)
    return parts


def steer(at, r=0.20, color=LEATHER, metal=METAL, tilt=0.95, body=None):
    """The steering wheel; its column belongs to the body (put into the list body)."""
    parts = [ring((0, 0, 0), r, 0.026, color, count=14, around=5)]
    parts += [stick((0, 0, -0.015), (r * math.cos(a), r * math.sin(a), 0), 0.017, color, around=4) for a in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6)]
    parts.append(turned([(0.05, -0.03), (0.055, 0.01), (0.03, 0.03)], (0, 0, 0), color, around=8))
    o = made("Steer", parts)
    o.location = at
    o.rotation_euler = (tilt, 0, 0)
    if body is not None:
        n = np.array((0, -math.sin(tilt), math.cos(tilt)))
        body.append(stick(np.array(at) - n * 0.03, np.array(at) - n * 0.42, 0.03, metal, around=6))
    return o


def backrest(y, z, color=LEATHER, wide=0.62, high=0.26, lean=0.18):
    """A low cushion behind the penguin."""
    wide, z = wide * 1.18, z - 0.055
    o = box((0, 0, 0), (wide, 0.13, high), color, bevel=0.05, segments=1)
    parts = [place(o, (0, y, z), (-lean, 0, 0))]
    for k in (-1, 0, 1):
        parts.append(place(box((k * wide * 0.27, 0.0, 0.01), (wide * 0.23, 0.165, high * 0.8), color, bevel=0.035, segments=1), (0, y, z), (-lean, 0, 0)))
    return parts


def eye(at, r, way, color=DARK, look_in=0.0, white=WHITE, flat=0.45):
    """A cartoon eye; way = where it looks."""
    d = np.array(way, float) / np.linalg.norm(way)
    a = math.atan2(d[0], -d[1])
    e = math.asin(max(-1, min(1, d[2])))

    def one(size, out, c, dx=0.0, dz=0.0, around=10, rings=5):
        return place(ball((dx, -out, dz), (size, size * flat, size), c, around=around, rings=rings), at, (-e, 0, a))
    return [one(r, 0, white), one(r * 0.62, r * flat * 0.66, color, look_in * r, 0.0, 9, 4), one(r * 0.2, r * flat * 1.22, WHITE, look_in * r - r * 0.18, r * 0.22, 6, 3)]


def spring(a, b, r, color=GOLD, turns=4.5, thick=0.018):
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    s = np.cross(d, (0, 1.0, 0.2))
    s /= np.linalg.norm(s)
    u = np.cross(s, d)
    n = round(turns * 6)
    return [rope([tuple(a + (b - a) * k / n + r * (math.cos(TAU * k * turns / n) * s + math.sin(TAU * k * turns / n) * u)) for k in range(n + 1)], thick, color, around=3, steps=1), stick(a, b, r * 0.4, METAL, around=5)]


def tint(o, shade):
    """Paints a part with its own shade and the light of all others."""
    low = "#4a3a5e"

    def both(p, n, c):
        c = shade(p, n, c)
        return mix(mix(c, low, 0.22 * (0.5 - 0.5 * n.z) + 0.11 * max(0.0, 1 - p.z / 0.6)), "#ffffff", 0.10 * max(0.0, n.z))
    return dye(o, both)


def body_shade(floor, color_in, hole=HOLE, more=None):
    """The light on a body with a hole: dark inside."""
    dark_in = np.array(shapes.linear(color_in))

    def shade(p, n, c):
        if np.abs(np.array(c) - dark_in).max() < 1e-4:
            return mix(c, "#15131c", 0.65 * (1 - smooth(floor, floor + 0.62, p.z)))
        return more(p, n, c) if more else c
    return shade


KARTS, INFO = {}, {}


def kart(make):
    KARTS[make.__name__.rstrip("_")] = make
    return make


def finish(parts, kind="shine", wheels=None, front=(0.76, -0.86, 0.36), back=(0.78, 0.92, 0.38), seat=(0, 0.15, 0.28), exhaust=((0.2, 1.35, 0.4),), wide=0.32, springy=1.0, axles=METAL, sparks=None):
    """Joins the body and hangs the wheels; front and back = (x, y, radius) of the left ones; wheels were made with the radius of the back ones.
    Without wheels it floats: say where its sparks come from."""
    if axles:
        for x, y, r in (front, back):
            parts.append(stick((-x, y, r), (x, y, r), 0.045, axles, around=6))
    if os.environ.get("PARTS"):
        count = {}
        for o in parts:
            k = o.name.split(".")[0]
            n = sum(len(p.vertices) - 2 for p in o.data.polygons)
            count[k] = (count.get(k, (0, 0))[0] + 1, count.get(k, (0, 0))[1] + n)
        print("model pieces", {k: "%dx %d" % v for k, v in sorted(count.items(), key=lambda e: -e[1][1])})
    body = made("Body", parts)
    if wheels:
        one = made("Wheel", wheels)
        for name, x, (_, y, r) in (("FL", 1, front), ("FR", -1, front), ("BL", 1, back), ("BR", -1, back)):
            o = bpy.data.objects.new("Wheel" + name, one.data)
            bpy.context.collection.objects.link(o)
            o.location = (x * (front if name[0] == "F" else back)[0], y, r)
            o.rotation_euler = (0, 0, 0 if x > 0 else math.pi)
            o.scale = [r / back[2]] * 3
        bpy.data.objects.remove(one)
    everything = [o for o in bpy.data.objects if o.type == "MESH"]
    for o in everything:
        one_surface(o, kind if o.name == "Body" or o.name.startswith(("Sway", "Spin")) else "soft")
    bpy.context.view_layer.update()
    corners = np.array([o.matrix_world @ v.co for o in everything for v in o.data.vertices])
    lo, hi = corners.min(axis=0), corners.max(axis=0)
    g = lambda p: [round(float(c), 3) for c in (p[0], p[2], -p[1])]  # noqa: E731
    return {"seat": g(seat), "wheels": [front[2], back[2]] if wheels else [], "exhaust": [g(p) for p in exhaust],
            "sparks": [g(p) for p in sparks or [(s * back[0], back[1] + back[2] * 0.75, 0.05) for s in (1, -1)]],
            "long": round(float(hi[1] - lo[1]), 2), "wide": round(float(hi[0] - lo[0]), 2), "high": round(float(hi[2]), 2), "springy": springy}


def one_surface(o, kind):
    me = o.data
    me.materials.clear()
    me.materials.append(_paint(kind))
    me.polygons.foreach_set("material_index", [0] * len(me.polygons))
    me.update()


def both(make):
    """The same thing on both sides: make(s) for s = -1 and 1."""
    out = []
    for s in (-1, 1):
        got = make(s)
        out += got if isinstance(got, list) else [got]
    return out


# --- the first six ---

@kart
def red():
    main, trim = "#ee2a2c", "#8c1f2a"
    o = hull([(-1.36, 0.16, 0.40, 0.52), (-1.31, 0.30, 0.29, 0.62), (-1.05, 0.42, 0.20, 0.75), (-0.62, 0.55, 0.16, 0.86), (-0.1, 0.66, 0.15, 0.89), (0.45, 0.66, 0.16, 0.93), (0.85, 0.57, 0.20, 0.92), (1.15, 0.42, 0.27, 0.80), (1.33, 0.26, 0.36, 0.66), (1.38, 0.10, 0.44, 0.57)], main)
    on = tree(o)
    parts = [tint(cut(o, 0.26, LEATHER), body_shade(0.26, LEATHER)), lip(on, 0.042, trim)]
    parts.append(stripe(on, [(0, y, 2) for y in np.linspace(-1.28, -0.52, 8)], 0.26, (0, 0, -1), WHITE, (1, 0, 0)))
    for y, z in ((-0.92, 2), (1.02, 2)):
        way, up = ((0, 0, -1), (0, 1, 0)) if y < 0 else ((0, -0.45, -1), (0, -1, 0.45))
        at = (0, y, z) if y < 0 else (0, y + 0.55, z)
        parts += [decal(on, round_line(0.235, 16), at, way, main, up, 0.018), decal(on, round_line(0.195, 16), at, way, WHITE, up, 0.028), *fish_on(on, at, way, 0.205, "#f77f1e", up, lift=0.014)]
    for k in range(4):  # the grille
        parts.append(box((0, -1.35 + 0.012 * abs(k - 1.5), 0.385 + 0.05 * k), (0.40 - 0.05 * abs(k - 1.5), 0.05, 0.022), DARK if k % 2 == 0 else METAL, bevel=0.0))
    parts += both(lambda s: [ball((s * 0.33, 1.20, 0.60), (0.085, 0.05, 0.075), CHROME, rot=(0, 0, -s * 0.5), around=10, rings=6), ball((s * 0.342, 1.225, 0.60), (0.062, 0.05, 0.055), "#ffb52e", rot=(0, 0, -s * 0.5), around=10, rings=6),
                             stick((s * 0.20, 1.10, 0.30), (s * 0.20, 1.45, 0.33), 0.055, CHROME, around=9), stick((s * 0.20, 1.44, 0.33), (s * 0.20, 1.455, 0.33), 0.04, DARK, around=9)])
    parts.append(rope([(-0.50, 1.18, 0.42), (-0.32, 1.38, 0.42), (0, 1.45, 0.42), (0.32, 1.38, 0.42), (0.50, 1.18, 0.42)], 0.05, CHROME, around=7, steps=3))
    parts += backrest(0.76, 0.92)
    steer((0, -0.46, 0.98), body=parts)
    return finish(parts, wheels=wheel("road", 0.40, 0.36), front=(0.70, -0.88, 0.36), back=(0.74, 0.92, 0.40), exhaust=((0.20, 1.46, 0.33), (-0.20, 1.46, 0.33)))


WOOD, WOOD_DARK, WOOD_LIGHT = "#b5713c", "#7f4a25", "#dba066"


def grain(along=1, seed=0.0):
    i, j = [k for k in range(3) if k != along]

    def shade(p, n, c):
        s = math.sin(19 * p[i] + 23 * p[j] + 1.7 * math.sin(4 * p[along] + seed) + seed)
        return mix(mix(c, WOOD_LIGHT if s > 0 else WOOD_DARK, 0.25 * abs(s)), WOOD_LIGHT, 0.3 * max(0.0, n.z))
    return shade


def board(at, size, color=WOOD, turn=(0, 0, 0), bevel=0.02, seed=None):
    along = int(np.argmax(size))
    return tint(box(at, size, color, bevel=bevel, turn=turn, segments=1), grain(along, seed if seed is not None else at[0] * 7 + at[2] * 5))


@kart
def sledge():
    parts = [board((0, 0.1, 0.24), (1.16, 2.0, 0.07))]
    # walls of three planks each, the posts outside, a thick rail on top
    for k, z in enumerate((0.36, 0.52, 0.68)):
        c = (WOOD, "#a86634", "#bd7b45")[k]
        parts += both(lambda s: board((s * 0.655, 0.34, z), (0.055, 1.30, 0.15), c, seed=k * 2.0 + s))
        parts.append(board((0, 0.98, z), (1.30, 0.055, 0.15), c, seed=k * 1.7))
        if z < 0.6:
            parts.append(board((0, -1.02, z), (1.0, 0.055, 0.15), c, seed=k * 1.3))
            parts += both(lambda s: board((s * 0.53, -0.66, z), (0.055, 0.72, 0.15), c, seed=k * 2.3 + s))
    parts += both(lambda s: [board((s * 0.67, 0.34, 0.785), (0.13, 1.42, 0.065), WOOD_LIGHT), board((s * 0.70, 0.93, 0.50), (0.09, 0.09, 0.56), WOOD_DARK), board((s * 0.70, -0.27, 0.48), (0.09, 0.09, 0.52), WOOD_DARK),
                             board((s * 0.55, -0.68, 0.615), (0.11, 0.80, 0.055), WOOD_LIGHT), board((s * 0.47, -1.05, 0.44), (0.08, 0.06, 0.38), WOOD_DARK), board((s * 0.36, 1.015, 0.52), (0.09, 0.05, 0.52), WOOD_DARK)])
    parts += [board((0, 1.0, 0.785), (1.46, 0.12, 0.065), WOOD_LIGHT), board((0, -0.82, 0.60), (1.04, 0.50, 0.055), WOOD), board((0, -0.56, 0.62), (1.14, 0.09, 0.07), WOOD_LIGHT), board((0, -1.06, 0.62), (1.14, 0.08, 0.07), WOOD_LIGHT)]
    for x, z in ((0.70, 0.62), (0.70, 0.38)):
        parts += both(lambda s: [ball((s * (x + 0.045), y, z), 0.024, METAL, around=5, rings=3) for y in (0.93, -0.27)])
    # runners with curled fronts
    parts += both(lambda s: tint(rope([(s * 0.40, 1.22, 0.10), (s * 0.40, 0.3, 0.07), (s * 0.40, -0.7, 0.07), (s * 0.40, -1.12, 0.10), (s * 0.40, -1.34, 0.22), (s * 0.40, -1.36, 0.38), (s * 0.40, -1.25, 0.45), (s * 0.40, -1.17, 0.39)], 0.05, WOOD_LIGHT, around=5, steps=2, wide=1.3), grain(1)))
    parts += both(lambda s: [board((s * 0.40, y, 0.16), (0.09, 0.12, 0.16), WOOD_DARK) for y in (0.55, -0.45)])
    # the rolled blanket behind the penguin
    plaid = ("#d9b98e", "#b5423a", "#5a7a52", "#f3e2c4")

    def tartan(p, n, c):
        a = math.atan2(p.z - 0.93, p.y - 0.98)
        i, j = math.floor((p.x + 5) / 0.105), math.floor((a + 9) / 0.7)
        c = np.array(shapes.linear(plaid[0]))
        if i % 3 == 0:
            c = mix(c, plaid[1], 0.95)
        elif i % 3 == 1:
            c = mix(c, plaid[2], 0.70)
        if j % 3 == 0:
            c = mix(c, plaid[1], 0.55)
        elif j % 3 == 1:
            c = mix(c, plaid[3], 0.55)
        return c
    roll = sheet("roll", lambda u, v: ((v - 0.5) * 1.06, 0.98 + 0.145 * math.cos(TAU * u), 0.93 + 0.145 * math.sin(TAU * u)), 10, 20, look(plaid[0]), closed=True, caps=True)
    roll.data.use_auto_smooth, roll.data.auto_smooth_angle = True, math.radians(50)
    for p in roll.data.polygons:
        p.use_smooth = True
    parts.append(tint(roll, tartan))
    for s in (-1, 1):
        pts = []
        for k in range(16):
            q = 0.125 * (1 - k / 18)
            pts.append((s * 0.535, 0.98 + q * math.cos(k * 0.95), 0.93 + q * math.sin(k * 0.95)))
        parts.append(rope(pts, 0.012, "#8a3a34", around=3, steps=1, up=(1, 0, 0)))
        parts.append(rope([(s * 0.30, 0.98 + 0.158 * math.cos(TAU * k / 11), 0.93 + 0.158 * math.sin(TAU * k / 11)) for k in range(11)], 0.014, "#5b3420", around=4, steps=1, closed=True, wide=2.4))
        parts.append(box((s * 0.30, 1.135, 0.97), (0.10, 0.03, 0.075), GOLD, bevel=0.01, segments=1))
    parts += backrest(0.74, 0.70, "#6f3f2a", 0.8, 0.26, 0.05)
    # the lantern stands in front of the right wing, so it shows from behind as well
    x, y, z = -0.40, -0.86, 0.63
    brass = "#d9a238"
    lamp = [turned([(0.105, 0.0), (0.11, 0.03), (0.085, 0.07), (0.07, 0.09)], (x, y, z), brass, around=8), turned([(0.055, 0.09), (0.085, 0.16), (0.08, 0.24), (0.055, 0.30)], (x, y, z), "#ffe9a0", around=8),
            turned([(0.085, 0.29), (0.095, 0.32), (0.05, 0.36), (0.045, 0.40), (0.02, 0.43)], (x, y, z), brass, around=8)]
    lamp += [stick((x + 0.095 * math.cos(a), y + 0.095 * math.sin(a), z + 0.05), (x + 0.095 * math.cos(a), y + 0.095 * math.sin(a), z + 0.31), 0.010, brass, around=4) for a in (0.8, 2.4, 3.9, 5.5)]
    lamp.append(rope([(x - 0.085, y, z + 0.33), (x - 0.10, y, z + 0.46), (x, y, z + 0.55), (x + 0.10, y, z + 0.46), (x + 0.085, y, z + 0.33)], 0.012, brass, around=5, steps=3))
    dye(lamp[1], lambda p, n, c: mix("#ffb82e", "#fffbe0", smooth(0.30, 0.0, abs(p.z - z - 0.19) * 2)))
    made("SwayLantern", lamp, pivot=(x, y, z))
    steer((0, -0.40, 0.86), color=WOOD_DARK, body=parts)
    return finish(parts, "soft", wheels=wheel("tractor", 0.38, 0.30, "#3b3430", "#a9683a", "#c99a45", "#4a423c"), front=(0.78, -0.80, 0.35), back=(0.88, 0.80, 0.38), exhaust=((0.40, 1.24, 0.14), (-0.40, 1.24, 0.14)))






def fan_fin(root, tips, thick, color, light, ribs=9, bow=0.10):
    """A soft fan with ribs: from the line root = (a, b) to the curve through tips; thin at its edge. Both sides."""
    a, b = (np.array(p, float) for p in root)
    n = ribs * 2
    rows = 4
    normal = np.cross(b - a, np.array(tips[len(tips) // 2], float) - a)
    normal /= np.linalg.norm(normal)
    v, f, tone = [], [], []
    for side in (-1, 1):
        for j in range(rows + 1):
            t = j / rows
            for i in range(n + 1):
                u = i / n
                end = spline(tips, u * (len(tips) - 1))
                p = (a + (b - a) * u) * (1 - t) + end * t
                rib = 1.0 if i % 2 == 0 else 0.45
                p = p + normal * side * thick * (0.5 - 0.42 * t) * rib * (1.0 if 0 < i < n else 0.1) * (1 if j < rows else 0.1)
                if j == rows and i % 2 == 0:
                    p = p + (end - (a + b) / 2) * bow * 0.35
                v.append(tuple(p))
                tone.append((t, i % 2))
    k = (rows + 1) * (n + 1)
    for s in (0, 1):
        for j in range(rows):
            for i in range(n):
                q = [s * k + j * (n + 1) + i, s * k + j * (n + 1) + i + 1, s * k + (j + 1) * (n + 1) + i + 1, s * k + (j + 1) * (n + 1) + i]
                f.append(q if s else q[::-1])
    o = mesh_of("fin", v, f, look(color))
    if sum((np.array(p.center) - np.mean(v, axis=0)).dot(p.normal) * p.area for p in o.data.polygons) < 0:
        o.data.flip_normals()
    where = {tuple(round(c, 4) for c in p): t for p, t in zip(v, tone)}

    def shade(p, n, c):
        t, dent = where.get(tuple(round(x, 4) for x in p), (0.5, 0))
        return mix(mix(c, light, 0.85 * t), "#d8500c", 0.30 * dent * (1 - 0.6 * t))
    return dye(o, shade)


@kart
def fish():
    main, light, dark = "#ff8c1a", "#ffc24a", "#e8650f"
    o = hull([(-1.36, 0.20, 0.44, 0.62), (-1.28, 0.42, 0.27, 0.84), (-1.0, 0.60, 0.16, 1.02), (-0.6, 0.70, 0.12, 1.08), (-0.1, 0.74, 0.12, 1.04), (0.4, 0.69, 0.16, 0.99), (0.85, 0.50, 0.25, 0.91), (1.2, 0.28, 0.38, 0.82), (1.42, 0.13, 0.50, 0.77), (1.52, 0.07, 0.56, 0.73)], main, full=2.15)
    on = tree(o)
    inside = "#6b2f16"

    def skin(p, n, c):
        c = mix(c, light, smooth(0.62, 0.30, p.z) * 0.9)
        c = mix(c, "#fff0c4", smooth(0.34, 0.16, p.z) * 0.85)
        return mix(c, dark, 0.6 * smooth(0.80, 1.05, p.z))
    parts = [tint(cut(o, 0.27, inside), body_shade(0.27, inside, more=skin)), lip(on, 0.042, "#ffa63a")]
    # scales on the sides and the back
    for s in (-1, 1):
        for row, z in enumerate((0.74, 0.60, 0.46)):
            for k in range(5):
                y = 0.26 + 0.20 * k + 0.10 * (row % 2)
                if y > 1.22 or (y < 0.5 and row == 0 and k == 0):
                    continue
                r = 0.115 - 0.028 * max(0.0, y - 0.5)
                arc = [(r * math.sin(a), -r * math.cos(a)) for a in np.linspace(-1.5, 1.5, 5)]
                arc = [(q[0], q[1]) for q in arc] + [(q[0] * 0.74, q[1] * 0.74) for q in arc[::-1]]
                # an arc is not round its middle: a band of quads instead
                out, way = [], Vector((-s, 0, 0))
                for q in arc:
                    hit = on.ray_cast(Vector((s * 2, y + q[1] * -1.0, z + q[0])), way)
                    if hit[0]:
                        out.append(tuple(hit[0] + hit[1] * 0.009))
                if len(out) == 10:
                    m = mesh_of("scale", out, [(i, i + 1, 8 - i, 9 - i) for i in range(4)], look(dark))
                    if sum(p.normal.x for p in m.data.polygons) * s < 0:
                        m.data.flip_normals()
                    parts.append(m)
    # the face
    parts += both(lambda s: eye((s * 0.46, -1.10, 0.80), 0.19, (s * 0.66, -0.80, 0.16), look_in=-s * 0.12))
    lips = "#ff7a22"
    parts.append(ball((0, -1.36, 0.53), (0.22, 0.10, 0.10), "#8e2417", around=12, rings=6))
    parts.append(rope([(-0.30, -1.25, 0.53), (-0.17, -1.40, 0.61), (0, -1.44, 0.63), (0.17, -1.40, 0.61), (0.30, -1.25, 0.53)], [0.045, 0.055, 0.06, 0.055, 0.045], lips, around=6, steps=2))
    parts.append(rope([(-0.29, -1.25, 0.53), (-0.17, -1.38, 0.44), (0, -1.42, 0.41), (0.17, -1.38, 0.44), (0.29, -1.25, 0.53)], [0.045, 0.052, 0.056, 0.052, 0.045], lips, around=6, steps=2))
    parts += both(lambda s: decal(on, round_line(0.075, 10), (s * 0.41, -2, 0.52), (0, 1, 0), "#ff6a4a", out=0.012, rings=1))
    # fins: one before the penguin, a small one behind, the sides
    parts.append(fan_fin(((0, -0.98, 1.0), (0, -0.48, 1.05)), [(0, -0.86, 1.30), (0, -0.66, 1.42), (0, -0.46, 1.36), (0, -0.40, 1.20)], 0.12, "#ff7a16", "#ffe06a", 6))
    parts.append(fan_fin(((0, 0.86, 0.88), (0, 1.16, 0.80)), [(0, 0.98, 1.06), (0, 1.12, 1.06), (0, 1.25, 0.95)], 0.10, "#ff7a16", "#ffe06a", 4))
    parts += both(lambda s: fan_fin(((s * 0.70, -0.34, 0.62), (s * 0.70, -0.30, 0.42)), [(s * 0.90, 0.02, 0.80), (s * 1.0, 0.12, 0.62), (s * 0.94, 0.06, 0.42)], 0.10, "#ff7a16", "#ffe06a", 4))
    parts += both(lambda s: [stick((s * 0.26, 0.98, 0.30), (s * 0.26, 1.36, 0.33), 0.05, METAL, around=8), stick((s * 0.26, 1.35, 0.33), (s * 0.26, 1.365, 0.33), 0.036, DARK, around=8)])
    tail = []  # the double tail of a goldfish: from behind it is a wide fan
    for s in (-1, 1):
        tail.append(fan_fin(((0.0, 1.40, 0.62), (0.0, 1.40, 0.78)), [(s * 0.20, 1.74, 0.36), (s * 0.40, 1.80, 0.52), (s * 0.40, 1.74, 0.78), (s * 0.42, 1.78, 1.02), (s * 0.26, 1.76, 1.24)], 0.12, "#ff7a16", "#ffe06a", 6, 0.14))
    tail.append(ball((0, 1.44, 0.68), (0.075, 0.12, 0.12), main, around=7, rings=4))
    made("SwayTail", tail, pivot=(0, 1.42, 0.68))
    parts += backrest(0.74, 0.96, "#7c3a1c", 0.56, 0.22)
    steer((0, -0.44, 1.10), color="#4a2a1e", body=parts)
    return finish(parts, wheels=wheel("tractor", 0.38, 0.30, rim=main, hub="#ffc24a"), front=(0.82, -0.84, 0.35), back=(0.70, 1.0, 0.38), exhaust=((0.26, 1.38, 0.33), (-0.26, 1.38, 0.33)))


@kart
def bath():
    white, shade_blue = "#fdfeff", "#a9c4e0"
    o = hull([(-1.24, 0.30, 0.36, 0.62), (-1.17, 0.50, 0.26, 0.80), (-0.9, 0.60, 0.20, 0.86), (-0.4, 0.66, 0.18, 0.88), (0.2, 0.68, 0.18, 0.90), (0.7, 0.62, 0.20, 0.95), (1.02, 0.50, 0.25, 1.0), (1.16, 0.36, 0.34, 0.92), (1.20, 0.16, 0.46, 0.80)], white, full=2.6)
    # a tub: cut flat on top, the big rolled edge follows
    big = (0.0, -0.02, 0.60, 1.10)
    foam_z = 0.72

    def rim_at(a):
        y = big[1] + big[3] * math.copysign(abs(math.sin(a)) ** 0.8, math.sin(a))
        return (big[2] * 1.06 * math.copysign(abs(math.cos(a)) ** 0.8, math.cos(a)), y, 0.80 + 0.20 * smooth(0.1, 1.05, y))
    bpy.data.objects.remove(o)

    def side(u, v):
        x, y, z = rim_at(TAU * u)
        k = 0.54 + 0.46 * math.sin(v * math.pi / 2) ** 0.75
        return (x * k, y * (0.70 + 0.30 * math.sin(v * math.pi / 2) ** 0.75), 0.17 + (z - 0.17) * (1 - math.cos(v * math.pi / 2)) ** 0.85)
    o = sheet("tub", side, 26, 6, look(white), closed=True, caps=True)
    parts = [tint(o, lambda p, n, c: mix(c, shade_blue, 0.65 * smooth(0.70, 0.15, p.z)))]
    parts.append(rope([rim_at(TAU * k / 26) for k in range(24)], 0.066, white, around=6, steps=1, closed=True))
    on = tree(o)
    foam = "#e9f6ff"
    rnd = random.Random(4)
    for k in range(21):  # foam: a wreath round the penguin, more of it in front and behind
        a = TAU * k / 21 + rnd.uniform(-0.05, 0.05)
        x, y, z = rim_at(a)
        r = rnd.uniform(0.11, 0.155)
        q = 0.86
        far = abs(math.sin(a))
        c = rnd.choice((foam, foam, "#ffffff", "#cfeaff", "#e6e2ff"))
        parts.append(ball((x * q, y * q, z - 0.02 + rnd.uniform(-0.01, 0.03)), r, c, around=7, rings=4))
        if far > 0.75 and k % 3 != 1:
            parts.append(ball((x * 0.75, y * rnd.uniform(0.70, 0.76), z + rnd.uniform(0.02, 0.07)), r * rnd.uniform(0.95, 1.25), rnd.choice((foam, "#ffffff", "#d6ecff")), around=7, rings=4))
    parts.append(sheet("water", lambda u, v: (big[2] * 0.98 * v * math.cos(TAU * u), big[1] + big[3] * 0.98 * v * math.sin(TAU * u), foam_z), 16, 1, look("#bfe4fb"), closed=True))
    if parts[-1].data.polygons[-1].normal.z < 0:
        parts[-1].data.flip_normals()
    # bubbles on the back edge
    for x, y, z, r in ((0.50, 0.86, 1.12, 0.075), (-0.44, 0.96, 1.14, 0.06), (0.40, 0.98, 1.24, 0.045), (-0.55, 0.72, 1.06, 0.055)):
        parts.append(ball((x, y, z), r, "#d9f1ff", around=7, rings=5))
    # the tap and its two handles at the back
    parts += [stick((0, 1.10, 0.98), (0, 1.10, 1.08), 0.06, CHROME, around=10, end=0.045), rope([(0, 1.10, 1.02), (0, 1.10, 1.22), (0, 1.06, 1.33), (0, 0.96, 1.36), (0, 0.88, 1.30), (0, 0.87, 1.24)], 0.034, "#c2ccd9", around=6, steps=2)]
    for s, c in ((-1, "#3f8df0"), (1, "#f04a4a")):
        parts += [stick((s * 0.22, 1.08, 0.98), (s * 0.22, 1.08, 1.12), 0.032, CHROME, around=8), ball((s * 0.22, 1.08, 1.155), 0.035, c, around=6, rings=4)]
        parts += [stick((s * 0.22 - 0.09 * dx, 1.08 - 0.09 * dy, 1.12), (s * 0.22 + 0.09 * dx, 1.08 + 0.09 * dy, 1.12), 0.020, CHROME, around=4) for dx, dy in ((0.7, 0.7), (0.7, -0.7))]
    parts += both(lambda s: [rope([(s * 0.30, y, 0.30), (s * 0.40, y * 1.04, 0.22), (s * 0.39, y * 1.05, 0.12), (s * 0.44, y * 1.12, 0.07)], [0.07, 0.06, 0.04, 0.062], "#eef4fb", around=6, steps=1) for y in (-0.42, 0.50)])
    # a drain pipe instead of an exhaust
    parts += [rope([(0, 0.80, 0.24), (0, 1.12, 0.26), (0, 1.30, 0.34)], 0.055, CHROME, around=7, steps=2), stick((0, 1.27, 0.327), (0, 1.36, 0.37), 0.07, CHROME, around=10), stick((0, 1.355, 0.367), (0, 1.365, 0.372), 0.052, DARK, around=10)]
    parts += fish_on(on, (0, 2, 0.64), (0, -1, 0), 0.26, "#39a5ea", eye=True)
    # the duck
    dx, dy, dz = 0.0, -0.86, 0.86
    yellow = "#ffd21c"
    duck = [melt([ball((dx, dy, dz + 0.10), (0.185, 0.23, 0.145), yellow), ball((dx, dy - 0.09, dz + 0.33), 0.142, yellow), ball((dx, dy + 0.19, dz + 0.20), (0.09, 0.12, 0.07), yellow, rot=(0.7, 0, 0)), ball((dx, dy - 0.05, dz + 0.2), 0.11, yellow)], 0.03, 3, 220)]
    duck += [ball((dx + s * 0.17, dy + 0.05, dz + 0.13), (0.04, 0.12, 0.075), "#ffc208", rot=(0.35, 0, 0), around=7, rings=4) for s in (-1, 1)]
    duck += [ball((dx, dy - 0.245, dz + 0.315), (0.075, 0.075, 0.022), "#ff8a1e", around=8, rings=4), ball((dx, dy - 0.235, dz + 0.295), (0.06, 0.055, 0.018), "#f07212", around=8, rings=4)]
    for s in (-1, 1):
        duck += [ball((dx + s * 0.075, dy - 0.203, dz + 0.375), (0.026, 0.017, 0.032), DARK, around=7, rings=4), ball((dx + s * 0.07, dy - 0.219, dz + 0.386), 0.009, WHITE, around=5, rings=3)]
    made("SwayDuck", duck, pivot=(dx, dy, dz))
    parts += backrest(0.78, 0.97, wide=0.56, high=0.22)
    steer((0, -0.43, 1.02), body=parts)
    return finish(parts, wheels=wheel("road", 0.38, 0.32, "#2f66b8", "#49b4f2", "#c8ecff", "#254f94"), front=(0.74, -0.84, 0.35), back=(0.76, 0.90, 0.38), exhaust=((0, 1.38, 0.38),), springy=1.2)


@kart
def egg():
    shell = "#fff3dc"
    cx, cy, cz, rx, ry, rz = 0.0, 0.12, 0.80, 0.735, 0.80, 0.60
    teeth = 11

    def top(a):
        """The broken edge: high teeth at the sides and in front, low behind so that the penguin's back shows."""
        k = (a / TAU * teeth) % 1.0
        zig = 1 - abs(2 * k - 1)
        behind = 0.5 + 0.5 * math.sin(a)  # 1 at the back (+y)
        return 0.88 - 0.02 * behind + zig * (0.20 - 0.05 * behind) + 0.03 * math.sin(3 * a)

    def point(a, z, inner=0.0):
        t = max(-1.0, min(1.0, (z - cz) / rz))
        k = math.sqrt(max(0.0, 1 - t * t)) if t < 0 else math.sqrt(max(0.0, 1 - (t * 0.80) ** 2))
        return (cx + (rx - inner) * k * math.cos(a), cy + (ry - inner) * k * math.sin(a), z)
    n, rows = teeth * 4, 8

    def outer(u, v):
        a = TAU * u
        low = 0.215
        t = math.sin(v * math.pi / 2)
        return point(a, low + (top(a) - low) * t)
    o = sheet("shell", outer, n, rows, look(shell), closed=True, caps=False)
    on = tree(o)
    if sum((p.center.x * p.normal.x + (p.center.y - cy) * p.normal.y) for p in o.data.polygons) < 0:
        o.data.flip_normals()
    parts = [tint(o, lambda p, n, c: mix(c, "#d8a978", 0.35 * smooth(0.45, 0.20, p.z)))]
    inside = sheet("in", lambda u, v: point(TAU * u, top(TAU * u) * (1 - v) + 0.42 * v, 0.05 + 0.03 * v), n, 2, look("#f3d9a8"), closed=True)
    if sum((p.center.x * p.normal.x + (p.center.y - cy) * p.normal.y) for p in inside.data.polygons) > 0:
        inside.data.flip_normals()
    parts.append(tint(inside, lambda p, n, c: mix(c, "#6b4426", 0.7 * smooth(0.95, 0.45, p.z))))
    edge = sheet("edge", lambda u, v: tuple(np.array(point(TAU * u, top(TAU * u), 0.05 * v)) + np.array((0, 0, 0.0))), n, 1, look("#fffaf0"), closed=True)
    if sum(p.normal.z for p in edge.data.polygons) < 0:
        edge.data.flip_normals()
    parts.append(dye(edge))
    parts.append(sheet("floor", lambda u, v: point(TAU * u, 0.46) if v else (cx, cy, 0.44), 14, 1, look("#e8a92e"), closed=True))
    if parts[-1].data.polygons[-1].normal.z < 0:
        parts[-1].data.flip_normals()
    # the painted pattern: a zigzag round it, dots above and below
    lilac = "#d874d2"
    count = 13
    band, faces = [], []
    for k in range(count * 4):
        a = TAU * k / (count * 4)
        zig = 1 - abs(2 * ((k / 4) % 1.0) - 1)
        for d in (-0.035, 0.035):
            p = point(a, 0.545 + 0.10 * zig + d)
            q = np.array((p[0] - cx, p[1] - cy, (p[2] - cz) * 1.2))
            band.append(tuple(np.array(p) + q / np.linalg.norm(q) * 0.012))
    m = count * 4
    faces = [(2 * k, 2 * ((k + 1) % m), 2 * ((k + 1) % m) + 1, 2 * k + 1) for k in range(m)]
    zigzag = mesh_of("zigzag", band, faces, look(lilac))
    if sum((p.center.x * p.normal.x + (p.center.y - cy) * p.normal.y) for p in zigzag.data.polygons) < 0:
        zigzag.data.flip_normals()
    parts.append(zigzag)
    colors = ("#ffc52b", "#4fb4ee", "#ff7fb0", "#6fce6a")
    for k in range(count):
        for z, shift, r in ((0.785, 0.5, 0.062), (0.41, 0.0, 0.058)):
            a = TAU * (k + shift) / count
            p = np.array(point(a, z))
            way = np.array((cx, cy, cz + 0.05)) - p
            parts.append(decal(on, round_line(r, 9), p - way * 0.35, way, colors[(k + (z > 0.6)) % 4], out=0.013, rings=1))
    # axles on springs
    for y in (-0.72, 0.94):
        parts += [stick((-0.8, y, 0.35), (0.8, y, 0.35), 0.055, "#6a7280", around=8), stick((-0.18, y, 0.35), (0.18, y, 0.35), 0.075, "#7d8796", around=8)]
        parts += both(lambda s: spring((s * 0.50, y, 0.37), (s * 0.47, cy + (y - cy) * 0.68, 0.56), 0.062, "#ffb81f", 4))
    parts += both(lambda s: stick((s * 0.22, -0.72, 0.35), (s * 0.22, 0.94, 0.35), 0.04, "#6a7280", around=6))
    parts += both(lambda s: [stick((s * 0.22, 0.94, 0.35), (s * 0.22, 1.24, 0.38), 0.05, METAL, around=8), stick((s * 0.22, 1.23, 0.38), (s * 0.22, 1.245, 0.38), 0.036, DARK, around=8)])
    steer((0, -0.47, 1.06), body=parts)
    return finish(parts, wheels=wheel("tractor", 0.39, 0.32, "#35a452", "#ffc933", "#fff0a8", "#46bd62"), front=(0.76, -0.72, 0.37), back=(0.78, 0.94, 0.39), seat=(0, 0.14, 0.44), exhaust=((0.22, 1.26, 0.38), (-0.22, 1.26, 0.38)), springy=2.4, axles=None)


@kart
def rocket():
    white, main = "#fbf7ee", "#ee2f34"
    keys = [(-1.50, 0.06, 0.50, 0.62), (-1.45, 0.17, 0.39, 0.73), (-1.30, 0.32, 0.26, 0.86), (-1.02, 0.47, 0.17, 0.96), (-0.6, 0.60, 0.13, 1.0), (-0.1, 0.67, 0.12, 1.0), (0.4, 0.66, 0.13, 0.99), (0.85, 0.54, 0.19, 0.95), (1.18, 0.38, 0.27, 0.87), (1.26, 0.34, 0.29, 0.85)]
    o = hull(keys, white, around=24, full=2.15, steps=2)
    on = tree(o)
    inside = LEATHER

    def skin(p, n, c):
        if p.y < -0.98:
            return np.array(shapes.linear(main))
        return c
    # hard borders of colours: faces get them, not points
    o.data.materials.append(look(main))
    for p in o.data.polygons:
        low = p.center.z < 0.50 + 0.10 * (p.center.y > 0.3) and p.center.y > -0.45
        if p.center.y < -1.02 or low:
            p.material_index = 1
    parts = [tint(cut(o, 0.26, inside), body_shade(0.26, inside)), lip(on, 0.055, main)]
    # seams with rivets
    for y in (-0.60, 0.93):
        y_, w, z0, z1 = [spline(keys, t) for t in np.linspace(0, len(keys) - 1, 200) if spline(keys, t)[0] >= y][0]
        pts = [(1.004 * w * math.copysign(abs(math.cos(a)) ** (2 / 2.15), math.cos(a)), y, (z0 + z1) / 2 + 1.004 * (z1 - z0) / 2 * math.copysign(abs(math.sin(a)) ** (2 / 2.15), math.sin(a))) for a in np.linspace(0, TAU, 21)[:-1]]
        parts.append(rope(pts, 0.012, "#cfc8ba", around=3, steps=1, closed=True, up=(0, 1, 0)))
        for k in range(1, 10, 2):
            p = pts[k]
            parts.append(ball((p[0] * 1.0, y + (0.06 if y < 0 else -0.06), p[2]), 0.022, "#c3c9d2", around=5, rings=3))
    for k in range(9):
        a = math.pi * (k - 0.5) / 7
        parts.append(ball((0.475 * math.cos(a), -0.99, 0.565 + 0.405 * math.sin(a)), 0.022, "#ff8a80", around=5, rings=3))
    # the nozzle
    parts.append(place(turned([(0.30, 0.0), (0.34, 0.04), (0.34, 0.09), (0.27, 0.12), (0.29, 0.20), (0.36, 0.34), (0.375, 0.37), (0.335, 0.37), (0.25, 0.22), (0.16, 0.18)], (0, 0, 0), "#aab4c2", around=16), (0, 1.22, 0.57), (-math.pi / 2, 0, 0)))
    dye(parts[-1], lambda p, n, c: mix(mix("#8d97a6", "#eef3f9", 0.5 + 0.5 * n.z), "#ff9a2e" if p.y < 1.45 else "#3a3f4a", 0.9 * smooth(0.345, 0.26, math.hypot(p.x, p.z - 0.57)) * (p.y > 1.36)))
    # fins: up (thin), left and right
    outline = [(0.0, 0.0), (0.36, 0.0), (0.56, 0.30), (0.50, 0.34), (0.32, 0.27), (0.12, 0.14)]

    def one(turn, at):
        f = slab(outline, -0.04, 0.04, main, bevel=0.026, segments=1)
        place(f, (0, 0, 0), (0, 0, math.pi / 2))
        return place(f, at, (0, turn, 0))
    parts += [one(0, (0, 0.88, 0.90)), one(1.75, (0.44, 0.86, 0.52)), one(-1.75, (-0.44, 0.86, 0.52))]
    parts += both(lambda s: [decal(on, round_line(0.125, 14), (s * 2, -0.36, 0.63), (-s, 0, 0), "#aab4c2", out=0.016, rings=1), decal(on, round_line(0.095, 12), (s * 2, -0.36, 0.63), (-s, 0, 0), "#4fc3f7", out=0.026, rings=1), decal(on, [(-0.055, 0.01), (-0.02, 0.05), (0.03, 0.06), (-0.03, 0.02)], (s * 2, -0.36, 0.64), (-s, 0, 0), "#e8faff", out=0.036, rings=1)])
    parts += backrest(0.76, 0.98, wide=0.6, high=0.22)
    steer((0, -0.45, 1.08), body=parts)
    return finish(parts, wheels=wheel("tractor", 0.38, 0.30, rim=main, hub="#e6ebf2"), front=(0.74, -0.88, 0.35), back=(0.76, 0.94, 0.38), exhaust=((0, 1.54, 0.57),))


def run(karts, argv):
    os.makedirs(FOLDER, exist_ok=True)
    path = os.path.join(FOLDER, "cars.json")
    names = argv[argv.index("--") + 1:] if "--" in argv else list(karts)
    for one in names:
        reset()
        info = karts[one]()
        if os.environ.get("PARTS"):
            for o in bpy.data.objects:
                if o.type == "MESH":
                    print("model part", o.name, sum(len(p.vertices) - 2 for p in o.data.polygons))
        info["triangles"] = sum(len(p.vertices) - 2 for o in bpy.data.objects if o.type == "MESH" for p in o.data.polygons)
        shapes.export("kart/car_" + one)
        everything = json.load(open(path)) if os.path.exists(path) else {}
        everything[one] = info
        order = ["red", "sledge", "fish", "bath", "egg", "rocket", "pirate", "donut", "dino", "fire", "monster", "royal", "plow", "blocks", "log", "hover", "cake", "shell", "pumpkin"]
        with open(path, "w") as out:
            out.write("{\n" + ",\n".join("\t%s: %s" % (json.dumps(k), json.dumps(everything[k])) for k in order if k in everything) + "\n}\n")


if __name__ == "__main__":
    run(KARTS, sys.argv)
