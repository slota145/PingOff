"""Clothes for faces and heads from docs/references/things_wear.jpg (assets/models/wear/<id>.glb): glasses, starglasses, goggles, mask,
partyhat, bow, flowercrown, headphones, tophat. Run through tools/blender/build.sh "wear_head.py [ids]".

Everything is modelled on the head of Kaniek, round its middle. scripts/world/wear_head.gd bends the face things to other heads, so
their UV says what every point is fixed to: u = the left eye (0) .. the right eye (1), v = the skin of the head (0) .. the eyes (1).
Colours are in the vertices (sRGB; the end "-vcol" of a name makes Godot use them): one material for a whole thing, one more for glass."""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapes import blob, egg_normal, egg_point, export, join, material, parent, reset, sheet, tube  # noqa: E402

TAU = 2 * math.pi
HEAD = (0.40, 0.38, 0.08, 0.92, 0.92)
EYE = 0.072
EYE_A = 0.50


def unit(v):
    return np.array(v, float) / max(np.linalg.norm(v), 1e-9)


def skin(a, z, out=0.0):
    """The head at the angle a from the front (+ = +X) and the height z, pushed out."""
    v = math.acos(max(-0.999, min(0.999, -z / HEAD[1]))) / math.pi
    return egg_point(a, v, *HEAD) + egg_normal(a, v, *HEAD) * out


def curve(points, steps, closed=False):
    q = np.array(points, float)
    n = len(q)
    out = []
    for i in range(n if closed else n - 1):
        a, b, c, d = [q[(i + k) % n] if closed else q[min(max(i + k, 0), n - 1)] for k in (-1, 0, 1, 2)]
        out += [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in np.arange(steps) / steps]
    return np.array(out if closed else out + [q[-1]])


def grid(name, rows, mat, closed=False, caps=False, both=False):
    """A surface through rows of points: rows[along][across]."""
    rows = np.array(rows, float)
    along, n = rows.shape[0] - 1, rows.shape[1]
    across = n if closed else n - 1
    return sheet(name, lambda u, v: rows[round(v * along)][round(u * across) % n], across, along, mat, closed=closed, caps=caps, both=both)


def paint(name, objects, alpha=None, rough=0.55):
    """Joins the objects; the colours of their materials go into the vertices. alpha: a material name -> see-through."""
    clear = alpha or {}
    bind([o for o in objects if "bound" not in o], 0.0, 0.0)
    for o in objects:
        me = o.data
        layer = me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        for f in me.polygons:
            mat = me.materials[f.material_index]
            c = [k * 12.92 if k <= 0.0031308 else 1.055 * k ** (1 / 2.4) - 0.055 for k in mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value[:3]]
            c.append(clear.get(mat.name, 1.0))
            for k in f.loop_indices:
                layer.data[k].color = c
        me.materials.clear()
        for f in me.polygons:
            f.material_index = 0
        me.materials.append(_glass() if clear else material("wear-vcol", "#ffffff", rough))
    join(objects[0], objects[1:])
    objects[0].name = name
    return objects[0]


def _glass():
    mat = material("glass-vcol", "#ffffff", 0.15)
    mat.blend_method = "BLEND"
    mat.use_backface_culling = True
    return mat


def bind(objects, eye, front):
    """Writes into the UV what the points are fixed to: numbers or functions of a point."""
    for o in objects:
        layer = o.data.uv_layers[0]
        for loop in o.data.loops:
            p = o.data.vertices[loop.vertex_index].co
            layer.data[loop.index].uv = (eye(p) if callable(eye) else eye, front(p) if callable(front) else front)
        o["bound"] = True
    return objects


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)



# --- glasses ---

TILT = 0.36  # how much each lens is turned to its side


def lens_frame(side, lift, out):
    """The middle of a lens, and its axes: across, up, forward."""
    a = EYE_A * side
    eye = egg_point(a, 0.545, *HEAD) + np.array((math.sin(a), -math.cos(a), 0)) * out + np.array((0, 0, lift))
    t = TILT * side
    return eye, np.array((math.cos(t), math.sin(t), 0)), np.array((0, 0, 1.0)), np.array((math.sin(t), -math.cos(t), 0))


def rim(at, outline, thick, deep, mat, around=7):
    """A round wire along a closed outline in the plane of the lens."""
    c, x, y, z = at
    n = len(outline)
    rows = []
    for i in range(n):
        d = unit(outline[(i + 1) % n] - outline[i - 1])
        off = np.array((d[1], -d[0]))
        rows.append([c + x * (outline[i][0] + off[0] * thick * math.cos(t)) + y * (outline[i][1] + off[1] * thick * math.cos(t)) + z * deep * math.sin(t)
                     for t in np.arange(around) * TAU / around])
    return grid("rim", rows + rows[:1], mat, closed=True)


def pane(at, outline, mat, bulge=0.012):
    c, x, y, z = at
    mid = outline.mean(axis=0)
    rows = [[c + x * p[0] + y * p[1] + z * bulge * (1 - k * k) for p in mid + (outline - mid) * k] for k in (0.02, 0.6, 1.0)]
    rows = [r[::-1] for r in rows]
    o = grid("pane", [r + r[:1] for r in rows], mat)
    if o.data.polygons[0].normal.dot(z) < 0:
        o.data.flip_normals()
    return o


def streak(at, points, mat, lift=0.016):
    """A light on the glass."""
    c, x, y, z = at
    rows = [[c + x * p[0] + y * p[1] + z * lift for p in row] for row in points]
    o = grid("streak", rows, mat)
    if o.data.polygons[0].normal.dot(z) < 0:
        o.data.flip_normals()
    return o


def temple(side, start, high, mat, thick=0.013, wide=1.5):
    """From the hinge along the head to behind the ear, bent down at the end. The start is fixed to the lens, the rest to the skin."""
    path = [start] + [skin(a * side, z, out) for a, z, out in ((1.00, high, 0.034), (1.22, high, 0.026), (1.45, high, 0.022), (1.68, high - 0.004, 0.021), (1.86, high - 0.03, 0.020), (1.98, high - 0.085, 0.017))]
    o = tube("temple", path, [thick] * 5 + [thick * 1.15, thick * 1.15], mat, around=6, steps=2, wide=1.0)
    first = np.array(start)
    reach = np.linalg.norm(np.array(path[1]) - first)
    bind([o], (1.0 + side) / 2, lambda p: 1.0 - ease(np.linalg.norm(np.array(p) - first) / reach) if abs(math.atan2(p[0], -p[1])) < 1.0 else 0.0)
    return o


def spectacles(name, outline, streaks, frame, tint, clear, lift, thick, hinge, bridge, high):
    solid, glass = [], []
    ends = []
    for side in (-1, 1):
        at = lens_frame(side, lift, 0.066)
        line = np.array([(x * side, y) for x, y in outline])
        if side < 0:
            line = line[::-1]
        piece = [rim(at, line, thick, thick * 1.05, frame)]
        c, x, y, z = at
        joint = c + x * hinge[0] * side + y * hinge[1]
        piece.append(blob("hinge", (0.022, 0.017, 0.021), joint + x * 0.006 * side - z * 0.004, frame, rot=(0, 0, TILT * side), around=8, rings=5))
        solid += bind(piece, (1 + side) / 2, 1.0)
        solid.append(temple(side, joint - z * 0.006 + x * 0.008 * side, high, frame))
        glass += bind([pane(at, line, tint)] + [streak(at, s, WHITE) for s in streaks], (1 + side) / 2, 1.0)
        ends.append(c - x * bridge[0] * side + y * bridge[1])
    top = (ends[0] + ends[1]) / 2 + np.array((0, -0.012, bridge[2]))
    arch = tube("bridge", [ends[0], ends[0] * 0.5 + top * 0.5 + np.array((0, 0, bridge[2] * 0.35)), top, ends[1] * 0.5 + top * 0.5 + np.array((0, 0, bridge[2] * 0.35)), ends[1]],
                thick * 0.95, frame, around=7, steps=2)
    solid += bind([arch], lambda p: min(1.0, max(0.0, 0.5 + 0.5 * p[0] / abs(ends[1][0]))), 1.0)
    paint(name, solid, rough=0.4)
    paint("Glass", glass, {tint.name: clear, WHITE.name: 0.6})
    parent(bpy.data.objects["Glass"], bpy.data.objects[name])


def band(low, high, w0, w1, count=5):
    """A slanted light: from low to high, half as wide as said."""
    low, high = np.array(low, float), np.array(high, float)
    d = unit(high - low)
    side = np.array((-d[1], d[0]))
    return [[low + (high - low) * t - side * (w0 + (w1 - w0) * t), low + (high - low) * t + side * (w0 + (w1 - w0) * t)] for t in np.linspace(0, 1, count)]


def glasses():
    r = 0.122
    ring = [(r * math.cos(t), r * math.sin(t)) for t in np.arange(26) * TAU / 26]
    shine = [[(q * math.cos(t), q * math.sin(t)) for q in (0.078, 0.078 + 0.020 * math.sin(math.pi * k / 5) + 0.001)] for k, t in enumerate(np.linspace(1.95, 2.95, 6))]
    dot = [[(q * math.cos(t), q * math.sin(t)) for q in (0.080, 0.094)] for t in np.linspace(3.12, 3.30, 2)]
    spectacles("Glasses", ring, [shine, dot], RED, material("tint", "#d8f0ff"), 0.035, 0.026, 0.0185, (r + 0.012, 0.035), (r - 0.004, 0.030, 0.026), 0.105)


def starglasses():
    n = 5
    tips = []
    for i in range(n):
        for r, off in ((0.186, -0.13), (0.186, 0.13), (0.111, TAU / 2 / n)):
            t = math.pi / 2 + TAU * i / n + off
            tips.append((r * math.cos(t) * (1.0 if r > 0.15 else 1.0), r * math.sin(t)))
    line = np.array(tips)
    # round tips: one more point outside between the two of each arm
    full = []
    for i in range(n):
        a, b, c = line[3 * i], line[3 * i + 1], line[3 * i + 2]
        full += [a, (a + b) / 2 * 1.045, b, b * 0.5 + c * 0.5, c, c * 0.5 + line[(3 * i + 3) % (3 * n)] * 0.5]
    line = np.array(full) * np.array((0.94, 0.90)) + np.array((0, -0.006))
    lights = [band((-0.055, -0.045), (0.012, 0.075), 0.011, 0.011, 2), band((-0.022, -0.050), (0.040, 0.060), 0.005, 0.005, 2)]
    spectacles("Starglasses", line, lights, GOLD, material("dark", "#101a3a"), 0.70, 0.034, 0.0165, (0.150, 0.046), (0.100, 0.030, 0.012), 0.105)


# --- goggles ---

def goggles():
    half = [(0.0, 0.052), (0.045, 0.040), (0.085, -0.010), (0.130, -0.062), (0.200, -0.082), (0.290, -0.070), (0.345, -0.015), (0.358, 0.070),
            (0.335, 0.155), (0.270, 0.200), (0.170, 0.212), (0.080, 0.208)]
    line = curve(half + [(0.0, 0.205)] + [(-x, z) for x, z in half[:0:-1]], 2, closed=True)
    count = len(line)

    def front(x, z, out=0.0):
        r = 0.485 + out
        return np.array((x, -0.92 * math.sqrt(r * r - x * x) + 0.012, z))
    thick = 0.024
    rows = []
    for i in range(count):
        p, d = line[i], unit(line[(i + 1) % count] - line[i - 1])
        off = np.array((d[1], -d[0]))
        rows.append([front(p[0] + off[0] * thick * math.cos(t), p[1] + off[1] * thick * math.cos(t), thick * 0.95 * math.sin(t)) for t in np.arange(7) * TAU / 7])
    by_x = lambda p: ease(0.5 + p[0] / 0.20)  # noqa: E731
    solid = bind([grid("rim", rows + rows[:1], AQUA, closed=True)], by_x, 1.0)
    # the soft white skirt between the frame and the face
    inner = []
    for x, z in line:
        a = math.atan2(x, 0.33 if abs(x) < 0.2 else 0.33 - 1.35 * (abs(x) - 0.2)) * 1.02
        inner.append(skin(a, z * 0.96 + 0.004, 0.004))
    outer = [front(x, z, -0.012) for x, z in line]
    middle = [(a * 0.55 + b * 0.45) + np.array((b[0] * 0.05, 0, 0.0)) for a, b in zip(outer, inner)]
    rows = [r + r[:1] for r in ([outer, middle, inner])]
    skirt = grid("skirt", rows, WHITE, both=True)
    place = {tuple(np.round(p, 5)): 1.0 for p in outer} | {tuple(np.round(p, 5)): 0.5 for p in middle}
    solid += bind([skirt], by_x, lambda p: place.get(tuple(np.round(p, 5)), 0.0))
    # the strap and its buckles
    n = 26
    rows = []
    for k in range(n + 1):
        a = 1.16 + (TAU - 2.32) * k / n
        z = 0.070 - 0.012 * math.sin((a - 1.16) / (TAU - 2.32) * math.pi)
        rows.append([skin(a, z + up, out) for up, out in ((-0.036, -0.004), (-0.034, 0.013), (0, 0.017), (0.034, 0.013), (0.036, -0.004))])
    strap = grid("strap", rows, AQUA)
    if strap.data.polygons[2].normal.dot(strap.data.polygons[2].center) < 0:
        strap.data.flip_normals()
    solid += bind([strap], 0.5, 0.0)
    for side in (-1, 1):
        for a, size in ((1.17, (0.020, 0.036, 0.046)), (1.46, (0.013, 0.016, 0.046))):
            solid += bind([blob("buckle", size, skin(a * side, 0.069, 0.013), WHITE, rot=(0, 0, a * side - math.pi / 2 * side), around=8, rings=6)], 0.5, 0.0)
    paint("Goggles", solid, rough=0.4)
    glass = []
    low = [i for i in range(count)]
    # the pane: pairs of points one above another, from the left to the right
    xs = np.linspace(-0.340, 0.340, 19)
    ring = np.array(line)

    def cut(x, top):
        hits = []
        for i in low:
            a, b = ring[i], ring[(i + 1) % count]
            if (a[0] - x) * (b[0] - x) <= 0 and a[0] != b[0]:
                hits.append(a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]))
        return max(hits) if top else min(hits)
    rows = [[front(x, cut(x, False) + (cut(x, True) - cut(x, False)) * k, 0.004) for x in xs] for k in (0, 0.5, 1)]
    glass.append(grid("pane", rows, material("water", "#bfe9ff")))
    for x0, w in ((-0.265, 0.020), (-0.205, 0.008), (0.120, 0.016)):
        glass.append(grid("light", [[front(x0 + (z + 0.02) * 0.35 + s * w, z, 0.009) for s in (-1, 1)] for z in (0.0, 0.08, 0.16)], WHITE))
    for g in glass:
        if g.data.polygons[0].normal.y > 0:
            g.data.flip_normals()
    paint("Glass", bind(glass, by_x, 1.0), {"water": 0.05, WHITE.name: 0.22})
    parent(bpy.data.objects["Glass"], bpy.data.objects["Goggles"])


# --- the mask of a hero ---

def mask():
    edge = curve([(0.0, 0.150), (0.20, 0.192), (0.45, 0.222), (0.75, 0.222), (1.05, 0.180), (1.20, 0.110), (1.12, 0.020), (0.92, -0.075), (0.66, -0.128), (0.44, -0.122),
                  (0.26, -0.070), (0.12, 0.000), (0.0, 0.020)], 4)
    solid = []
    n, zc = 30, 0.057
    for side in (-1, 1):
        hole, border = [], []
        for t in np.arange(n) * TAU / n:
            d = np.array((math.cos(t), math.sin(t)))
            hole.append((EYE_A + 0.318 * d[0], zc + 0.122 * d[1] + 0.012 * d[0] * (1 if d[1] > 0 else 0)))
            # where the ray (in metres: 1 rad is about 0.36 m) leaves the mask
            ray = np.array((d[0] / 0.36, d[1]))
            best = 9.0
            pts = [(-1e-6, 0.018)] + [tuple(q) for q in edge][::-1] + [(-1e-6, 0.152)]
            for (ax, az), (bx, bz) in zip(pts, pts[1:] + pts[:1]):
                m = np.array(((ray[0], -(bx - ax)), (ray[1], -(bz - az))))
                if abs(np.linalg.det(m)) < 1e-12:
                    continue
                s, k = np.linalg.solve(m, (ax - EYE_A, az - zc))
                if s > 0 and -1e-6 <= k <= 1 + 1e-6:
                    best = min(best, s)
            border.append((max(0.0, EYE_A + ray[0] * best), zc + ray[1] * best))
        rows = []
        for k, out in ((0.0, 0.0), (0.0, 0.017), (0.10, 0.022), (0.55, 0.021), (0.94, 0.017), (1.0, 0.000)):
            row = []
            for h, b in zip(hole, border):
                a, z = h[0] + (b[0] - h[0]) * k, h[1] + (b[1] - h[1]) * k
                keep = 0.017 if b[0] < 1e-4 and k == 1.0 else out  # the halves meet in the middle without a groove
                row.append(skin(a * side, z, max(keep, 0.0) - (0.004 if out == 0.0 and keep == 0.0 else 0.0)))
            rows.append(row + row[:1])
        o = grid("half", rows, BLUE)
        f = o.data.polygons[2 * n + 3]
        if f.normal.dot(f.center) < 0:
            o.data.flip_normals()
        solid.append(o)
    m = 20
    rows = []
    for k in range(m + 1):
        a = 1.08 + (TAU - 2.16) * k / m
        w = 0.034 + 0.030 * max(0.0, 1 - min(k, m - k) / 2.5) ** 1.5
        rows.append([skin(a, 0.085 + up * w, out) for up, out in ((-1, -0.004), (-0.94, 0.011), (0, 0.015), (0.94, 0.011), (1, -0.004))])
    strap = grid("strap", rows, BLUE)
    if strap.data.polygons[2].normal.dot(strap.data.polygons[2].center) < 0:
        strap.data.flip_normals()
    knot = skin(math.pi, 0.085, 0.022)
    solid += [strap, blob("knot", (0.044, 0.030, 0.040), knot, BLUE, around=10, rings=7), blob("fold", (0.016, 0.034, 0.042), knot, BLUE_DARK, around=8, rings=6)]
    bind(solid, 0.5, 0.0)
    paint("Mask", solid, rough=0.6)
    for side, tag in ((-1, "L"), (1, "R")):
        line = curve([(0, 0, 0, 0.018), (0.050, 0.022, -0.030, 0.040), (0.105, 0.040, -0.085, 0.052), (0.140, 0.050, -0.160, 0.046)], 3)
        o = ribbon(line, side, BLUE)
        bind([o], 0.5, 0.0)
        paint("SwayMask" + tag, [o], rough=0.6)
        o.location = knot + np.array((0.012 * side, 0.012, 0))
        parent(o, bpy.data.objects["Mask"])


def ribbon(line, side, mat, thick=0.008, notch=0.035, across=(1, 0, 0.55)):
    """A loose end with a cut-out: line = x (away from the middle), y, z, half width."""
    xs = (-1, 0, 1, 1, 0, -1)
    n = len(line) - 1
    rows = []
    for i in range(n + 1):
        p = np.array((line[i][0] * side, line[i][1], line[i][2]))
        a, b = line[max(i - 1, 0)], line[min(i + 1, n)]
        way = unit(((b[0] - a[0]) * side, b[1] - a[1], b[2] - a[2]))
        flat = np.array((across[0] * side, across[1], across[2]), float)
        flat = unit(flat - way * flat.dot(way))
        out = np.cross(flat, way)
        rows.append([p + flat * x * line[i][3] + out * (thick if k < 3 else -thick) + way * notch * (abs(x) - 0.6) * max(0.0, 3 * i / n - 2) for k, x in enumerate(xs)])
    return grid("ribbon", rows, mat, closed=True, caps=True)


# --- hats ---

def turned(name, profile, mats, around=26, warp=None):
    """Turned round Z from (radius, height, colour) points."""
    rows = []
    for r, z, *_ in profile:
        row = [np.array((r * math.sin(t), -r * math.cos(t), z)) for t in np.arange(around) * TAU / around]
        rows.append([warp(p) for p in row] if warp else row)
    o = grid(name, rows, mats[0], closed=True, caps=True)
    for m in mats[1:]:
        o.data.materials.append(m)
    for k, f in enumerate(o.data.polygons):
        if k < (len(profile) - 1) * around:
            f.material_index = profile[k // around][2]
    return o


def sharp(o, degrees=35):
    o.data.use_auto_smooth = True
    o.data.auto_smooth_angle = math.radians(degrees)
    return o


def partyhat():
    base, tall, turn = 0.200, 0.46, 1.9
    n, rings = 24, 12
    rows = []
    for k in range(rings + 1):
        v = k / rings
        r = base * (1 - v) + 0.012 * v
        rows.append([np.array((r * math.sin(t), -r * math.cos(t), v * tall)) for t in np.arange(n) * TAU / n + turn * v])
    cone = grid("cone", rows, YELLOW, closed=True, caps=False)
    for m in (PINK, SKY):
        cone.data.materials.append(m)
    for k, f in enumerate(cone.data.polygons):
        j = k % n
        f.material_index = 1 if j % 12 in (0, 1) else 2 if j % 12 in (6, 7) else 0
    parts = [cone]
    rng = np.random.default_rng(4)
    for i in range(22):
        v = 0.12 + 0.62 * ((i * 0.618) % 1.0)
        j = (2 + 6 * (i % 4) + 2.0 + rng.uniform(-0.7, 0.7)) % 24
        t = TAU * j / n + turn * v
        r = base * (1 - v) + 0.012 * v
        c = np.array((r * math.sin(t), -r * math.cos(t), v * tall))
        up = unit(np.array((-math.sin(t) * base, math.cos(t) * base, tall)))
        out = unit((math.sin(t), -math.cos(t), base / tall))
        side = np.cross(up, out)
        q = rng.uniform(0, math.pi)
        x, y = side * math.cos(q) + up * math.sin(q), up * math.cos(q) - side * math.sin(q)
        o = grid("bit", [[c + out * 0.004 + x * a * 0.016 + y * b * 0.008 for a in (-1, 1)] for b in (-1, 1)], (PINK, SKY, GREEN)[i % 3])
        if o.data.polygons[0].normal.dot(out) < 0:
            o.data.flip_normals()
        parts.append(o)
    for i in range(13):
        t = TAU * i / 13
        parts.append(blob("fluff", (0.056, 0.046, 0.042), (0.204 * math.sin(t), -0.204 * math.cos(t), 0.006), CREAM, rot=(0, 0, t), around=7, rings=5))
    paint("Partyhat", parts, rough=0.7)
    ball = blob("ball", (0.080, 0.080, 0.080), (0, 0, 0.050), RED, around=18, rings=10)
    for v in ball.data.vertices:
        d = v.co - __import__("mathutils").Vector((0, 0, 0.050))
        a, e = math.atan2(d.y, d.x), math.asin(max(-1, min(1, d.z / 0.08)))
        d *= 1.0 + 0.16 * math.cos(9 * a) * math.cos(e) ** 0.7 * (1 if round((e / math.pi + 0.5) * 10) % 2 else -1)
        v.co = d + __import__("mathutils").Vector((0, 0, 0.050))
    paint("SwayPompom", [ball], rough=0.85)
    ball.location = (0, 0, tall)
    parent(ball, bpy.data.objects["Partyhat"])


def tophat():
    r = 0.250
    profile = [(r - 0.02, -0.02, 0), (r + 0.05, -0.012, 0), (r + 0.118, -0.006, 0), (r + 0.132, 0.008, 0), (r + 0.118, 0.022, 0), (r + 0.05, 0.016, 0), (r + 0.004, 0.024, 0),
               (r + 0.012, 0.030, 1), (r + 0.007, 0.105, 1), (r - 0.004, 0.108, 0), (r - 0.012, 0.22, 0), (r + 0.012, 0.35, 0), (r + 0.028, 0.408, 0),
               (r + 0.020, 0.424, 0), (r - 0.004, 0.426, 0), (r - 0.09, 0.418, 0), (0.02, 0.416, 0)]

    def warp(p):
        """The brim turned up at the sides."""
        far = max(0.0, math.hypot(p[0], p[1]) - r) if p[2] < 0.026 else 0.0
        side = (p[0] / max(math.hypot(p[0], p[1]), 1e-6)) ** 2
        return np.array((p[0] * (1 - 0.35 * far * side), p[1], p[2] + 3.6 * far * far * side))
    o = sharp(turned("hat", profile, [BLACK, RED], 28, warp), 50)
    paint("Tophat", [o], rough=0.5)


def flower(at, out, size, petal, mat, turn, around=15):
    """Five round petals in one piece and a yellow middle."""
    out = unit(out)
    side = unit(np.cross((0, 0, 1), out))
    up = np.cross(out, side)
    rows = []
    for k, (r, h) in enumerate(((0.10, 0.04), (0.60, 0.20), (1.0, 0.04))):
        row = []
        for t in np.arange(around) * TAU / around + TAU / 10:  # a point in every dent between the petals
            wave = abs(math.cos(2.5 * t))
            q = size * r * (0.52 + 0.50 * wave ** 0.4 if k > 1 else 1.0)
            rise = size * (h - (0.09 * (1 - wave) if k in (1, 2) else 0.0))
            row.append(at + side * q * math.cos(t + turn) + up * q * math.sin(t + turn) + out * rise)
        rows.append(row)
    o = grid("flower", rows, mat, closed=True)
    f = o.data.polygons[around + 2]
    if f.normal.dot(out) < 0:
        o.data.flip_normals()
    heart = blob("heart", (size * 0.27, size * 0.27, size * 0.20), (0, 0, 0), petal, around=7, rings=4)
    heart.data.transform(Matrix([(*np.array((side[i], up[i], out[i])), 0) for i in range(3)] + [(0, 0, 0, 1)]))
    heart.data.transform(Matrix.Translation(at + out * size * 0.17))
    return [o, heart]


def leaf(at, way, out, size):
    way = unit(way)
    out = unit(out)
    side = np.cross(way, out)
    rows = []
    for t, w, h in ((0.0, 0.10, 0.0), (0.35, 0.40, 0.10), (0.70, 0.30, 0.10), (1.0, 0.02, 0.0)):
        rows.append([at + way * size * t + side * size * w * s + out * size * (h + (0.0 if s else 0.10)) for s in (-1, 0, 1)])
    o = grid("leaf", rows, GREEN, both=True)
    return o


def flowercrown():
    """A wreath that lies on the head, higher over the face; its origin is the middle of the head."""
    def ring(a, out=0.0):
        z = 0.225 + 0.065 * math.cos(a)
        return skin(a, z, out)
    n = 11
    parts = [tube("stem", [ring(TAU * k / 18, 0.012) for k in range(18)], 0.015, GREEN, around=4, steps=1, closed=True)]
    petals = [PINK, SKY, GOLD_SOFT, CREAM, PINK, CREAM, SKY, PINK, GOLD_SOFT, SKY, CREAM]
    for i in range(n):
        a = TAU * i / n
        at = ring(a, 0.030)
        out = ring(a, 1.0) - ring(a, 0.0) + np.array((0, 0, -0.35))
        size = 0.088 if i == 0 else 0.074 if i % 2 else 0.068
        parts += flower(at, out, size, SUN if petals[i] is not GOLD_SOFT else ORANGE, petals[i], math.pi / 2 + (0 if i == 0 else i * 0.7))
        b = a + TAU / n / 2
        base = ring(b, 0.020)
        along = ring(b + 0.05) - ring(b - 0.05)
        for s in (-1, 1):
            parts.append(leaf(base, unit(along) * 0.45 * s + np.array((0, 0, 1.0 if s * (-1) ** i > 0 else -0.8)), ring(b, 1.0) - ring(b), 0.070))
    paint("Flowercrown", parts, rough=0.7)


# --- a bow and headphones ---

def bow():
    """Stands on its knot, which is the origin; the loops bend together, the ends hang and swing."""
    def loop(side):
        """Narrow at the knot, wide and open at the end, with a dent."""
        rows = []
        for k in range(9):
            t = k / 8
            wide = 0.036 + 0.112 * ease(t / 0.72) - 0.022 * max(0.0, t - 0.75) / 0.25
            deep = 0.030 + 0.034 * math.sin(math.pi * min(1.0, 0.1 + 0.8 * t))
            x0 = 0.018 + 0.205 * t
            if k == 8:
                wide, deep, x0 = wide * 0.80, deep * 0.55, 0.228
            row = []
            for q in np.arange(12) * TAU / 12:
                x, z = math.cos(q), math.sin(q)
                up = np.sign(z) * abs(z) ** 0.8 * wide
                row.append(np.array((x0 - 0.020 * (1 - abs(z)) * t + 0.10 * up * t, -x * deep, up + 0.030 * t)))
            rows.append([np.array((p[0] * side, p[1], p[2])) for p in row])
        o = grid("loop", rows, RED, closed=True, caps=True)
        return o, rows

    parts = []
    for side in (-1, 1):
        o, rows = loop(side)
        parts.append(o)
        for u, v, r in ((0, 0.36, 0.021), (1.7, 0.60, 0.024), (-1.7, 0.62, 0.024), (0.1, 0.80, 0.025), (2.2, 0.90, 0.020), (-2.3, 0.88, 0.020),
                        (6, 0.40, 0.021), (7.6, 0.66, 0.024), (4.4, 0.64, 0.024), (6.1, 0.84, 0.024)):
            parts.append(dot(rows, u, v * 8, r))
    knot = blob("knot", (0.046, 0.054, 0.058), (0, 0, 0.004), RED, around=12, rings=8)
    parts.append(knot)
    for x, z, r in ((-0.012, 0.022, 0.013), (0.014, -0.012, 0.012)):
        parts.append(blob("dot", (r, 0.004, r), (x, -0.0535 * math.sqrt(max(0.0, 1 - (x / 0.046) ** 2 - ((z - 0.004) / 0.058) ** 2)) - 0.001, z), WHITE, around=8, rings=4))
    paint("SwayBow", parts, rough=0.6)
    root = bpy.data.objects.new("Bow", None)
    bpy.context.collection.objects.link(root)
    parent(bpy.data.objects["SwayBow"], root)
    for side, tag in ((-1, "L"), (1, "R")):
        line = curve([(0.0, 0, 0, 0.020), (0.030, -0.004, -0.055, 0.036), (0.070, 0.006, -0.100, 0.046), (0.108, 0.026, -0.142, 0.048)], 3)
        o = ribbon(line, side, RED, 0.010, 0.040, (1, 0, 0.45))
        dots = []
        for k, x, r in ((4, 0.1, 0.017), (7, -0.45, 0.018), (8, 0.55, 0.015)):
            p = line[k]
            c = np.array((p[0] * side, p[1], p[2])) + unit((side * 1.0, 0, 0.45)) * x * p[3]
            dots += [blob("dot", (r, 0.004, r), c + np.array((0, s * 0.0105, 0)), WHITE, around=7, rings=3) for s in (-1, 1)]
        paint("SwayEnd" + tag, [o] + dots, rough=0.6)
        o.location = (0.016 * side, 0.0, -0.030)
        parent(o, root)


def dot(rows, u, k, r):
    """A white spot painted on a surface made of rows."""
    rows = np.array(rows)
    n = rows.shape[1]

    def surface(u, k):
        k = min(max(k, 0), len(rows) - 1.001)
        i, j = int(k), int(math.floor(u))
        a, b = k - i, u - j
        j %= n
        return (rows[i][j] * (1 - b) + rows[i][(j + 1) % n] * b) * (1 - a) + (rows[i + 1][j] * (1 - b) + rows[i + 1][(j + 1) % n] * b) * a
    c = surface(u, k)
    du, dk = surface(u + 0.2, k) - surface(u - 0.2, k), surface(u, k + 0.2) - surface(u, k - 0.2)
    lu, lk = np.linalg.norm(du) / 0.4, np.linalg.norm(dk) / 0.4
    out = unit(np.cross(du, dk))
    middle = rows[int(k)].mean(axis=0)
    if out.dot(c - middle) < 0:
        out = -out
    ring = [surface(u + r / lu * math.cos(t), k + r / lk * math.sin(t)) + out * 0.004 for t in np.arange(10) * TAU / 10]
    o = grid("dot", [[c + out * 0.006] * 11, ring + ring[:1]], WHITE)
    f = o.data.polygons[2]
    if f.normal.dot(out) < 0:
        o.data.flip_normals()
    return o


def headphones():
    """Over the head in front of the tuft, cups on the ears; the origin is the middle of the head."""
    cup, back = 0.020, 0.0
    parts = []
    rows = []
    n = 22
    for k in range(n + 1):
        t = math.pi * (0.10 + 0.80 * k / n)
        x, z = math.cos(t), math.sin(t)
        r = 0.436
        c = np.array((r * x, 0.0, r * 0.985 * z + 0.004))
        out = unit((x, 0, z))
        lean = -0.066 * max(0.0, z) ** 1.5
        w = 0.046 + 0.010 * z
        rows.append([c + np.array((0, lean + a * w, 0)) + out * b for a, b in ((-1, -0.010), (-1, 0.016), (-0.8, 0.026), (0.8, 0.026), (1, 0.016), (1, -0.010), (0.75, -0.024), (-0.75, -0.024))])
    o = grid("band", rows, TEAL, closed=True, caps=True)
    o.data.materials.append(TEAL_DARK)
    for i, f in enumerate(o.data.polygons):
        if i < n * 8 and i % 8 in (5, 6, 7):
            f.material_index = 1
    parts.append(sharp(o, 60))
    for side in (-1, 1):
        # turned round X: radius, distance from the middle, colour
        profile = [(0.040, 0.386, 1), (0.062, 0.374, 1), (0.112, 0.362, 0), (0.144, 0.384, 0), (0.146, 0.412, 0), (0.128, 0.430, 2), (0.132, 0.434, 2), (0.132, 0.456, 2), (0.114, 0.462, 0),
                   (0.104, 0.482, 0), (0.086, 0.498, 0), (0.072, 0.491, 0), (0.010, 0.493, 0)]
        rows = [[np.array((x * side, back + r * math.cos(t), cup + r * 1.06 * math.sin(t))) for t in np.arange(20) * TAU / 20] for r, x, _ in profile]
        o = grid("cup", rows, TEAL, closed=True, caps=True)
        o.data.materials.append(TEAL_DARK)
        o.data.materials.append(WHITE)
        for i, f in enumerate(o.data.polygons):
            if i < (len(profile) - 1) * 20:
                f.material_index = profile[i // 20][2]
        parts.append(sharp(o, 40))
        # the white arm between the cup and the band
        a = [(0.462, 0.090, 0.026), (0.468, 0.135, 0.030), (0.456, 0.170, 0.050), (0.430, 0.222, 0.054)]
        rows = [[np.array(((x + d) * side, back + s * w - 0.010 * max(0.0, (z - 0.12) / 0.1), z)) for s, d in ((-1, -0.020), (-1, 0.012), (-0.7, 0.022), (0.7, 0.022), (1, 0.012), (1, -0.020))] for x, z, w in a]
        parts.append(sharp(grid("arm", rows, WHITE, closed=True, caps=True), 50))
    paint("Headphones", parts, rough=0.5)


THINGS = {"glasses": glasses, "starglasses": starglasses, "goggles": goggles, "mask": mask, "partyhat": partyhat, "bow": bow, "flowercrown": flowercrown,
          "headphones": headphones, "tophat": tophat}
names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for thing in names or THINGS:
    reset()
    RED = material("red", "#ea4a44")
    GOLD = material("gold", "#ffcb3d")
    GOLD_SOFT = material("gold_soft", "#ffcf52")
    SUN = material("sun", "#ffc22e")
    ORANGE = material("orange", "#f28a2c")
    WHITE = material("white", "#ffffff")
    CREAM = material("cream", "#fff8ea")
    AQUA = material("aqua", "#45b4e0")
    BLUE = material("blue", "#2f7fe0")
    BLUE_DARK = material("blue_dark", "#2569c4")
    YELLOW = material("yellow", "#ffd83f")
    PINK = material("pink", "#ff7fae")
    SKY = material("sky", "#55b5ee")
    GREEN = material("green", "#5fb748")
    BLACK = material("black", "#3a3c46")
    TEAL = material("teal", "#3cc4b8")
    TEAL_DARK = material("teal_dark", "#25918c")
    THINGS[thing]()
    os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../assets/models/wear"), exist_ok=True)
    export("wear/" + thing)
