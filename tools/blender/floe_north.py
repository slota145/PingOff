"""The town and the forest of "the last one on the floe" (docs/references/floe_map.jpg, floe_scene.jpg), and the tools floe_north_2.py shares.
Usage: tools/blender/build.sh "floe_north.py [name ...]". Sizes: FloeLayout.KINDS; front = -Y."""
import math
import os
import sys

import bmesh
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import floe_kit  # noqa: E402
from floe_kit import M, SNOW, build, finish, put  # noqa: E402
from shapes import _object, blob, sheet, tube  # noqa: E402
from slide_kit import FLAGS, ROPE, bpy, box, log  # noqa: E402

LOGS = (("log0", "#c98245"), ("log1", "#bb763e"), ("log2", "#d48f50"))
BEAM = ("beam", "#a0623a")
DARK = ("darkwood", "#6b3f28")
PLANKS = (("plank0", "#c18a55"), ("plank1", "#b37b49"), ("plank2", "#cb9661"))
WINDOW = ("glowwindow", "#ffd57a")
STONE = ("stone", "#a3a9b8")
STONE2 = ("stone2", "#8b92a4")
IRON = ("iron", "#4a4a5c")
ICE = ("ice", "#a9dcf5")
BRICK = ("brick", "#b0674e")
TAU = 2 * math.pi


# --- tools ---

def mark(part, name, how):
    """Gives every point of a part a number: "shade" (0..1 darker) or "alpha" (instead of the alpha of the kit, see floe_kit.py)."""
    layer = part.data.attributes.get(name) or part.data.attributes.new(name, "FLOAT", "POINT")
    for v in part.data.vertices:
        layer.data[v.index].value = how(v.co) if callable(how) else how
    return part


def turned(profile, what, around=12, *more, **named):
    """slide_kit.turned(), but an open shape (a rim, a snow ring) also shows its outside: a profile that goes up has its outside away from the middle."""
    part = floe_kit.turned(profile, what, around, *more, **named)
    k = max(range(len(profile) - 1), key=lambda i: math.dist(profile[i], profile[i + 1]) * (0.1 + min(profile[i][0], profile[i + 1][0])))
    (r0, z0), (r1, z1) = profile[k], profile[k + 1]
    face = part.data.polygons[k * around]
    a = math.pi / around
    if face.normal.dot(((z1 - z0) * math.cos(a), (z1 - z0) * math.sin(a), r0 - r1)) < 0:
        part.data.flip_normals()
    form = bmesh.new()  # a top of radius 0 is one point
    form.from_mesh(part.data)
    bmesh.ops.dissolve_degenerate(form, dist=1e-5, edges=form.edges)
    form.to_mesh(part.data)
    form.free()
    return part


def done(name, parts, foot=0.18, **more):
    """finish() with the numbers of mark() and a darker foot where the thing touches the snow."""
    obj = finish(name, parts, **more)
    mesh = obj.data
    count = len(mesh.vertices)
    marks = {k: np.zeros(count, np.float32) for k in ("shade", "alpha")}
    for k, values in marks.items():
        layer = mesh.attributes.get(k)
        if layer:
            layer.data.foreach_get("value", values)
            mesh.attributes.remove(layer)
    layer = mesh.color_attributes[0]
    mesh.color_attributes.active_color = layer
    for v in mesh.vertices:
        c = layer.data[v.index].color
        k = 1.0 - marks["shade"][v.index]
        if c[3] < 0.78:
            k *= 1.0 - foot * math.exp(-max(v.co.z, 0.0) * 2.6)
        a = marks["alpha"][v.index]
        if a > 0.5:  # colours of the game keep their strength
            k *= 1.18
        layer.data[v.index].color = (min(1.0, c[0] * k), min(1.0, c[1] * k), min(1.0, c[2] * (k + 0.05 * max(0.0, 1 - k))), a if a > 0 else c[3])
    return obj


def soft(size, at, what, r=0.06, turn=0.0, roll=0.0, tilt=0.0):
    """A box with rounded edges (44 triangles)."""
    form = bmesh.new()
    x, y, z = (s / 2 for s in size)
    r = min(r, x * 0.9, y * 0.9, z * 0.9)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                for a, b, c in ((0, r, r), (r, 0, r), (r, r, 0)):
                    form.verts.new((sx * (x - a), sy * (y - b), sz * (z - c)))
    bmesh.ops.convex_hull(form, input=form.verts)
    bmesh.ops.recalc_face_normals(form, faces=form.faces)
    mesh = bpy.data.meshes.new("soft")
    form.to_mesh(mesh)
    form.free()
    for p in mesh.polygons:
        p.use_smooth = True
    mesh.materials.append(M(what))
    obj = bpy.data.objects.new("soft", mesh)
    bpy.context.collection.objects.link(obj)
    return put(obj, at, turn, 1.0, tilt, roll)


def strip(rows, what, deep=0.05, dark=0.35):
    """A bulging board seen from -Y: rows = ((x0, z0), (x1, z1)) of its lower and of its upper edge."""
    (a, b), (c, d) = (np.array(r, float) for r in rows)
    points = []
    for k, y in ((0.0, 0.0), (0.22, -deep), (0.78, -deep), (1.0, 0.0)):
        for p, q in ((a, c), (b, d)):
            at = p + (q - p) * k
            points.append((at[0], y, at[1]))
    part = _object("strip", points, [(i, i + 1, i + 3, i + 2) for i in (0, 2, 4)], M(what))
    return mark(part, "shade", lambda p: dark if p.y > -deep * 0.5 else 0.0)


def logs(half, low, high, count, peak=0.0, what=LOGS):
    """A wall of logs, 2 * half wide, seen from -Y; above "high" a gable up to "peak"."""
    step = (high - low) / count
    out = []
    z, i = low, 0
    while z < max(high, peak) - 0.05:
        def wide(h):
            return half if h <= high + 0.001 else half * max(0.0, (peak - h) / (peak - high))
        top = min(z + step, max(high, peak))
        out.append(strip((((-wide(z), z), (wide(z), z)), ((-wide(top), top), (wide(top), top))), what[(i * 2) % 3]))
        z, i = top, i + 1
    return out


def snow_roof(half, deep, eave, ridge, thick=0.34, droop=0.16, sag=0.06, what=SNOW, parts=8):
    """Thick soft snow on a gable roof with the ridge along Y: the lower edge hangs down in waves, all ends are round."""
    side = [(0.93, 0.0), (1.03, -0.02), (1.05, 0.55), (0.97, 1.0), (0.72, 1.06), (0.42, 1.06), (0.16, 1.0)]
    round_ = 0.10 * (ridge - eave)

    def slope(t):
        return eave + (ridge - eave) * (1 - abs(t)) - round_ * max(0.0, 1 - abs(t) * 5)
    loop = [(t, k) for t, k in side] + [(0.0, 0.9)] + [(-t, k) for t, k in reversed(side)] + [(0.0, 0.2)]
    ys = [(-1.0, 0.35), (-0.975, 0.85), (-0.90, 1.0)] + [(-0.9 + 1.8 * k / parts, 1.0) for k in range(1, parts)] + [(0.90, 1.0), (0.975, 0.85), (1.0, 0.35)]
    verts = []
    for y, full in ys:
        for i, (t, k) in enumerate(loop):
            wave = 0.5 + 0.5 * math.sin(y * deep * 3.1 + (1.0 if t > 0 else 2.7)) + 0.25 * math.sin(y * deep * 5.3 + t)
            edge = max(0.0, (abs(t) - 0.9) / 0.13)
            k = 0.5 + (k - 0.5) * full
            lift = thick * k * (1.0 + 0.10 * math.sin(y * 4 + t * 5))
            verts.append((half * t * (1 - 0.03 * (1 - full)), deep * y, slope(t) + lift - droop * edge * wave - sag * (1 - y * y) * (1 - abs(t))))
    n = len(loop)
    faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(ys) - 1) for i in range(n)]
    faces += [tuple(range(n))[::-1], tuple((len(ys) - 1) * n + i for i in range(n))]
    roof = _object("roof", verts, faces, M(what))
    form = bmesh.new()
    form.from_mesh(roof.data)
    bmesh.ops.recalc_face_normals(form, faces=form.faces)
    form.to_mesh(roof.data)
    form.free()
    return roof


def boards(half, deep, eave, ridge, what=BEAM, thick=0.12):
    """The wooden roof under the snow: two slabs and the boards of both gables."""
    long_, a = math.hypot(half, ridge - eave), math.atan2(ridge - eave, half)
    out = []
    for s in (-1, 1):
        out.append(box((long_, deep * 2 - 0.10, thick), (s * half / 2, 0, (eave + ridge) / 2 - 0.02), DARK, roll=s * a))
        for y in (-1, 1):
            out.append(soft((long_ + 0.12, 0.13, 0.26), (s * half * 0.505, y * (deep - 0.03), (eave + ridge) / 2 - 0.05), what, 0.05, roll=s * a))
    return out


def window(wide, high, at, turn=0.0, sill=True):
    """A warm window in a frame, facing -Y before it is turned; at = its middle on the wall."""
    parts = [soft((wide + 0.24, 0.14, high + 0.24), (0, 0, 0), BEAM, 0.05)]
    for x in (-1, 1):
        for z in (-1, 1):
            w, h = wide / 4 - 0.025, high / 4 - 0.025
            cx, cz = x * wide / 4, z * high / 4
            parts.append(_object("pane", [(cx - w, -0.078, cz - h), (cx + w, -0.078, cz - h), (cx + w, -0.078, cz + h), (cx - w, -0.078, cz + h)], [(0, 1, 2, 3)], M(WINDOW)))
    if sill:
        parts.append(blob("sill", (wide * 0.66, 0.13, 0.09), (0, -0.10, -high / 2 - 0.08), M(SNOW), around=8, rings=4))
    return [put(p, at, turn) for p in parts]


def arch(wide, high, y0, y1, thick, what, count=8, at=0.0):
    """The frame of a door with a round top, standing on z = at."""
    r = wide / 2
    line = [(-r, at), (-r, at + high - r)] + [(-r * math.cos(math.pi * k / count), at + high - r + r * math.sin(math.pi * k / count)) for k in range(1, count)] + [(r, at + high - r), (r, at)]
    return tube("arch", [(x, (y0 + y1) / 2, z) for x, z in line], thick, M(what), around=6, steps=1, up=(0, 1, 0))


def door(wide, high, what=LOGS, at=0.0, count=4):
    """An arched door of planks in the plane y = 0 with a frame, a knob and hinges."""
    r = wide / 2
    out = []

    def top(x):
        return at + high - r + math.sqrt(max(0.0, r * r - x * x))
    for i in range(count):
        a, b = -r + wide * i / count, -r + wide * (i + 1) / count
        mid = (a + b) / 2
        points = [(a, 0, at), (a + 0.04, -0.05, at), (b - 0.04, -0.05, at), (b, 0, at), (a, 0, top(a)), (a + 0.04, -0.05, top(a + 0.04)), (mid, -0.05, top(mid)), (b - 0.04, -0.05, top(b - 0.04)), (b, 0, top(b))]
        out.append(mark(_object("plank", points, [(0, 1, 5, 4), (1, 2, 7, 6, 5), (2, 3, 8, 7)], M(what[i % 2])), "shade", lambda p: 0.4 if p.y > -0.02 else 0.12))
    out.append(arch(wide + 0.10, high + 0.05, -0.04, -0.04, 0.10, BEAM, at=at))
    out.append(blob("knob", (0.06, 0.06, 0.06), (r * 0.62, -0.10, at + high * 0.45), M(("brass", "#f2c14e")), around=6, rings=4))
    return out


def icicle(at, long_, r=0.05):
    return turned_at([(0.0, -long_), (r, 0.0)], ICE, 4, at)


def turned_at(profile, what, around, at, turn=0.0):
    return put(turned(profile, what, around), at, turn)


def lantern(at, size=1.0):
    """A little lamp with a glowing body, 0.62 high, standing on the point."""
    parts = [turned([(0.02, 0.0), (0.15, 0.02), (0.17, 0.08)], IRON, 6), turned([(0.13, 0.07), (0.20, 0.38)], WINDOW, 6),
             turned([(0.26, 0.36), (0.24, 0.41), (0.08, 0.54), (0.0, 0.56)], IRON, 6), turned([(0.23, 0.41), (0.21, 0.48), (0.10, 0.58), (0.0, 0.61)], SNOW, 6)]
    for i in range(6):
        a = TAU * i / 6
        parts.append(log((0.145 * math.cos(a), 0.145 * math.sin(a), 0.07), (0.215 * math.cos(a), 0.215 * math.sin(a), 0.38), 0.018, IRON, 3))
    return [put(p, at, 0.0, size) for p in parts]


# --- town ---

def house():
    half, deep, high, peak = 2.42, 2.02, 2.15, 3.95
    parts = [box((2 * half - 0.04, 2 * deep - 0.04, 0.6), (0, 0, -0.12), STONE)]
    for turn in (0.0, math.pi):
        parts += [put(p, (0, -deep if turn == 0 else deep, 0), turn) for p in logs(half, 0.12, high, 6, peak)]
    for s in (-1, 1):
        parts += [put(p, (s * half, 0, 0), s * math.pi / 2) for p in logs(deep, 0.12, high, 6)]
        for y in (-1, 1):
            parts.append(soft((0.26, 0.26, high + 0.25), (s * (half - 0.03), y * (deep - 0.03), high / 2), BEAM, 0.06))
    parts += boards(3.0, 2.55, high - 0.28, peak + 0.12)
    parts.append(snow_roof(3.02, 2.66, high - 0.15, peak + 0.23, 0.46, 0.26))
    # the front: a door, a window on each side of it, a round one above with a lamp
    parts += [put(p, (0, -deep - 0.05, 0.10)) for p in door(1.05, 1.62)]
    for s in (-1, 1):
        parts += window(0.62, 0.66, (s * 1.45, -deep - 0.04, 1.20))
    parts.append(put(turned([(0.40, 0.0), (0.40, 0.10), (0.30, 0.13)], BEAM, 10), (0, -deep + 0.0, 2.78), 0, 1, math.pi / 2))
    for k in range(4):
        a = math.pi / 2 * k
        fan = [(0.03, 0.03)] + [(0.03 + 0.25 * math.cos(math.pi / 6 * i), 0.03 + 0.25 * math.sin(math.pi / 6 * i)) for i in range(4)]
        turn = [(x * math.cos(a) - z * math.sin(a), -deep - 0.14, 2.78 + x * math.sin(a) + z * math.cos(a)) for x, z in fan]
        parts.append(_object("pane", turn, [(0, 1, 2, 3, 4)], M(WINDOW)))
    parts += lantern((0.78, -deep - 0.20, 1.72), 0.62)
    parts.append(log((0.78, -deep, 2.12), (0.78, -deep - 0.24, 2.10), 0.03, IRON, 4))
    # steps
    parts += [soft((1.5, 0.42, 0.34), (0, -deep - 0.20, -0.02), PLANKS[1], 0.05), soft((1.7, 0.40, 0.28), (0, -deep - 0.46, -0.08), PLANKS[0], 0.05)]
    for s in (-1, 1):
        for y in (-0.85, 0.85):
            parts += window(0.62, 0.70, (s * (half + 0.04), y, 1.25), s * math.pi / 2)
    parts += window(0.80, 0.70, (0, deep + 0.04, 1.25), math.pi)
    # the chimney with a ring of snow
    for i in range(5):
        parts.append(soft((0.66 - 0.03 * (i % 2), 0.66 - 0.03 * (i % 2), 0.29), (-1.45, 0.55, 3.0 + i * 0.27), (BRICK, ("brick2", "#9c5745"))[i % 2], 0.05))
    parts += [soft((0.80, 0.80, 0.16), (-1.45, 0.55, 4.28), STONE2, 0.05), turned_at([(0.44, 0.0), (0.46, 0.09), (0.34, 0.18), (0.20, 0.10)], SNOW, 10, (-1.45, 0.55, 4.34)),
              turned_at([(0.30, 0.0), (0.0, 0.05)], ("soot", "#3a3440"), 8, (-1.45, 0.55, 4.40)), blob("lee", (0.60, 0.50, 0.26), (-1.40, 0.30, 3.32), M(SNOW), rot=(0, -0.5, 0), around=9, rings=5)]
    for x, y, long_ in ((3.05, -1.9, 0.30), (3.05, -1.2, 0.18), (3.05, 0.6, 0.26), (3.05, 1.7, 0.2), (-3.05, -2.0, 0.2), (-3.05, -0.5, 0.3), (-3.05, 1.1, 0.24)):
        parts.append(icicle((x, y, high - 0.24), long_))
    # snow blown against the walls
    for x, y, a, b, c in ((-1.75, -2.2, 0.95, 0.36, 0.34), (1.95, -2.15, 0.75, 0.38, 0.42), (-2.5, 0.9, 0.36, 1.1, 0.36), (2.55, -0.6, 0.36, 1.2, 0.32), (0.4, 2.15, 1.8, 0.36, 0.36)):
        parts.append(blob("drift", (a, b, c), (x, y, -0.03), M(SNOW), around=10, rings=5))
    obj = done("house", parts)
    return under_roof(obj, high)


def under_roof(obj, high):
    """Soft shadow of the roof on the walls."""
    layer = obj.data.color_attributes[0]
    for v in obj.data.vertices:
        c = layer.data[v.index].color
        if c[3] < 0.1 and high - 0.5 < v.co.z < high + 0.1 and abs(v.co.x) < 2.6 and c[0] < 0.7:
            k = 0.80
            layer.data[v.index].color = (c[0] * k, c[1] * k, c[2] * k, c[3])
    return obj


def block(corners, middle, what, deep=0.05, dark=0.30, out=None):
    """A block of ice with a groove around it: four corners; middle = where the wall comes from, or out = where it looks."""
    p = [np.array(c, float) for c in corners]
    m = sum(p) / 4
    up = np.array(out, float) if out else m - np.array(middle, float)
    up /= np.linalg.norm(up)
    long_ = min(np.linalg.norm(p[1] - p[0]) + np.linalg.norm(p[2] - p[3]), np.linalg.norm(p[3] - p[0]) + np.linalg.norm(p[2] - p[1])) / 2
    k = 1 - min(0.45, 0.11 / max(long_, 0.05))
    inner = [m + (c - m) * k + up * deep for c in p]
    verts = [tuple(c) for c in p + inner]
    part = _object("block", verts, [(4, 5, 6, 7)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)], M(what))
    if part.data.polygons[0].normal.dot(up) < 0:
        part.data.flip_normals()
    layer = part.data.attributes.new("shade", "FLOAT", "POINT")
    for i in range(4):
        layer.data[i].value = dark
    return part


def igloo():
    whites = (("ice0", "#eaf6fe"), ("ice1", "#dceffb"), ("ice2", "#f6fbff"))
    r, tall = 2.24, 2.32
    parts = []
    rows = 6
    levels = [math.pi / 2 * (k / rows) ** 0.95 for k in range(rows + 1)]

    def at(a, t):
        w = r * math.cos(t) ** 0.85 if t < 1.55 else 0.0
        return (w * math.sin(a), -w * math.cos(a), tall * math.sin(t))
    for j in range(rows - 1):
        n = (14, 14, 12, 10, 7)[j]
        for i in range(n):
            a, b = TAU * (i + 0.5 * (j % 2)) / n, TAU * (i + 1 + 0.5 * (j % 2)) / n
            mid = (a + b) / 2 % TAU
            if j < 2 and min(mid, TAU - mid) < 0.34:
                continue
            low = levels[j]
            corner = [at(a, low), at(b, low), at(b, levels[j + 1]), at(a, levels[j + 1])]
            if j == 0:
                corner[0], corner[1] = (*corner[0][:2], -0.35), (*corner[1][:2], -0.35)
            parts.append(block(corner, (0, 0, corner[3][2] * 0.5), whites[(i * 2 + j) % 3], 0.05))
    lining = [(2.10, -0.3)] + [(-at(0, t)[1] - 0.10, at(0, t)[2] - 0.05) for t in levels[1:6]]
    parts.append(turned(lining, ("groove", "#b9d3ea"), 14))
    # the last ring and a cap of snow
    parts.append(turned([(at(0, levels[5])[1] * -1 + 0.05, at(0, levels[5])[2] - 0.05), (0.72, tall - 0.06), (0.45, tall + 0.07), (0.0, tall + 0.12)], SNOW, 14, 0.25, 5))
    # the way in: two rings of blocks and warm light behind
    w, h, thick = 0.62, 1.35, 0.26
    n = 7

    def ring(k, out):
        """Points of the arch, from the left foot to the right one."""
        q = k / n
        foot = 0.24
        x = w + out * thick
        if q < foot:
            return (-x, (h - w) * q / foot)
        if q > 1 - foot:
            return (x, (h - w) * (1 - q) / foot)
        a = math.pi * (q - foot) / (1 - 2 * foot)
        return (-x * math.cos(a), h - w + x * math.sin(a))
    ys = (-2.62, -2.15, -1.55)
    for d in range(2):
        for k in range(n):
            a, b = ring(k, 1), ring(k + 1, 1)
            corner = [(a[0], ys[d], a[1]), (b[0], ys[d], b[1]), (b[0], ys[d + 1], b[1]), (a[0], ys[d + 1], a[1])]
            if k == 0:
                corner[0], corner[3] = (corner[0][0], ys[d], -0.35), (corner[3][0], ys[d + 1], -0.35)
            if k == n - 1:
                corner[1], corner[2] = (corner[1][0], ys[d], -0.35), (corner[2][0], ys[d + 1], -0.35)
            parts.append(block(corner, None, whites[(k + d) % 3], 0.05, out=(a[0] + b[0], 0, max(0.0, a[1] + b[1] - 2 * (h - w)))))
    for k in range(n):
        a, b, c, d = ring(k, 0), ring(k + 1, 0), ring(k + 1, 1), ring(k, 1)
        parts.append(block([(p[0], ys[0], p[1]) for p in (a, b, c, d)], None, whites[k % 3], 0.045, out=(0, -1, 0)))
        inside = _object("inside", [(a[0], ys[0], a[1]), (b[0], ys[0], b[1]), (b[0], -2.24, b[1]), (a[0], -2.24, a[1])], [(0, 1, 2, 3)], M(("inside", "#ffdba0")))
        if inside.data.polygons[0].normal.dot((-(a[0] + b[0]), 0, 2 * (h - w) - a[1] - b[1])) < 0:
            inside.data.flip_normals()
        parts.append(inside)
    pane = [(ring(k, 0)[0], -2.24, ring(k, 0)[1]) for k in range(n + 1)]
    parts.append(_object("light", pane, [tuple(range(n + 1))[::-1]], M(WINDOW)))
    parts.append(tube("lip", [(ring(k, 0.55)[0], -2.42, ring(k, 1.0)[1] + 0.05) for k in (2, 3, 4, 5)], 0.13, M(SNOW), around=6, steps=2))
    for a in np.linspace(0.55, TAU - 0.55, 9):
        parts.append(blob("drift", (0.75, 0.30, 0.20 + 0.10 * math.sin(a * 5)), (2.22 * math.sin(a), -2.22 * math.cos(a), -0.02), M(SNOW), rot=(0, 0, a), around=8, rings=4))
    obj = done("igloo", parts, 0.10)
    # the light of the door falls on the arch: warm inside
    return obj


def fountain():
    stones = (STONE, ("stone3", "#b4bac8"), STONE2)
    parts = []
    n = 14
    for i in range(n):
        a, b = TAU * i / n, TAU * (i + 1) / n

        def at(q, r, z):
            return (r * math.sin(q), -r * math.cos(q), z)
        parts.append(block([at(a, 2.16, -0.35), at(b, 2.16, -0.35), at(b, 2.10, 0.56), at(a, 2.10, 0.56)], (0, 0, 0.1), stones[i % 3], 0.05))
    parts += [turned([(2.10, 0.50), (2.24, 0.54), (2.24, 0.68), (2.12, 0.75)], STONE, 20), turned([(2.18, 0.70), (2.12, 0.80), (1.92, 0.83), (1.78, 0.75), (1.76, 0.40)], SNOW, 20, 0.05, 6)]
    pool = turned([(1.80, 0.56), (1.2, 0.58), (0.5, 0.60)], ("pool", "#7fcdf0"), 16)
    parts.append(mark(pool, "shade", lambda p: 0.10 if math.hypot(p.x, p.y) > 1.5 else 0.0))
    for r in (0.95, 1.40):  # rings on the frozen water
        parts.append(tube("wave", [(r * math.cos(a), r * math.sin(a), 0.585) for a in np.linspace(0, TAU, 14, endpoint=False)], 0.022, M(("wave", "#dff4ff")), around=3, steps=1, closed=True))
    parts += [turned([(0.52, 0.5), (0.46, 0.72), (0.26, 0.84), (0.22, 1.30), (0.34, 1.42)], STONE, 12),
              turned([(0.30, 1.38), (0.78, 1.50), (0.95, 1.66), (0.93, 1.74), (0.80, 1.74), (0.70, 1.66)], STONE, 14), turned([(0.80, 1.69), (0.0, 1.72)], ICE, 14),
              turned([(0.97, 1.70), (0.93, 1.80), (0.80, 1.80), (0.76, 1.72)], SNOW, 14, 0.12, 5)]
    for i in range(10):  # icicles round the bowl
        a = TAU * i / 10
        parts.append(icicle((0.92 * math.cos(a), 0.92 * math.sin(a), 1.68), 0.34 + 0.22 * math.sin(i * 2.4), 0.07))
    water = ("frozen", "#c9ebfb")
    parts.append(tube("jet", [(0, 0, 1.68), (0, 0, 2.05), (0, 0, 2.42)], [0.20, 0.12, 0.10], M(water), around=7, steps=2))
    for i in range(5):  # the water froze in the air
        a = TAU * i / 5 + 0.3
        c, s = math.cos(a), math.sin(a)
        parts.append(tube("arc", [(0.02 * c, 0.02 * s, 2.25), (0.22 * c, 0.22 * s, 2.60), (0.46 * c, 0.46 * s, 2.52), (0.56 * c, 0.56 * s, 2.24)], [0.08, 0.09, 0.085, 0.03], M(water), around=5, steps=2))
        parts.append(blob("curl", (0.12, 0.12, 0.11), (0.42 * c, 0.42 * s, 2.58), M(SNOW), around=6, rings=4))
    parts.append(blob("top", (0.17, 0.17, 0.17), (0, 0, 2.60), M(SNOW), around=7, rings=5))
    return done("fountain", parts)


def lamp():
    parts = [turned([(0.22, -0.4), (0.21, 0.10), (0.15, 0.22), (0.085, 0.34), (0.06, 0.5)], IRON, 8), turned([(0.055, 0.5), (0.045, 2.12)], IRON, 7),
             turned([(0.05, 1.98), (0.10, 2.03), (0.05, 2.08)], IRON, 7), log((-0.30, 0, 1.93), (0.30, 0, 1.93), 0.028, IRON, 5)]
    for s in (-1, 1):
        parts.append(blob("end", (0.05, 0.05, 0.05), (0.31 * s, 0, 1.93), M(IRON), around=6, rings=4))
    parts += lantern((0, 0, 2.10), 1.25)
    parts.append(turned([(0.36, -0.05), (0.30, 0.07), (0.10, 0.15)], SNOW, 8))
    # a bow for the holidays
    red = ("bow", "#ee5a4f")
    for s in (-1, 1):
        parts += [blob("bow", (0.12, 0.05, 0.075), (0.10 * s, -0.09, 1.66), M(red), rot=(0, -0.35 * s, 0), around=6, rings=4), blob("end", (0.035, 0.03, 0.13), (0.05 * s, -0.09, 1.50), M(red), rot=(0, -0.25 * s, 0), around=5, rings=3)]
    return done("lamp", parts)


def flags():
    parts = []
    for s in (-1, 1):
        parts += [turned_at([(0.12, -0.4), (0.105, 1.2), (0.09, 2.60)], BEAM, 7, (2.5 * s, 0, 0)), blob("cap", (0.15, 0.15, 0.12), (2.5 * s, 0, 2.64), M(SNOW), around=7, rings=4),
                  turned_at([(0.36, -0.06), (0.26, 0.07), (0.10, 0.14)], SNOW, 7, (2.5 * s, 0, 0)), turned_at([(0.10, 2.34), (0.14, 2.40), (0.10, 2.46)], ROPE, 7, (2.5 * s, 0, 0))]

    def line(t):
        return (-2.45 + 4.9 * t, 0, 2.40 - 0.50 * 4 * t * (1 - t))
    parts.append(tube("line", [line(t) for t in np.linspace(0, 1, 9)], 0.022, M(ROPE), around=4, steps=1))
    n = 11
    for i in range(n):
        x, _, z = line((i + 0.5) / n)
        slope = (line((i + 0.6) / n)[2] - line((i + 0.4) / n)[2]) / (4.9 * 0.2 / n)
        tri = [(x - 0.17, 0, z - 0.17 * slope), (x + 0.17, 0, z + 0.17 * slope), (x + 0.03, 0, z - 0.46)]
        flag = _object("flag", tri + tri, [(0, 2, 1), (3, 4, 5)], M(FLAGS[i % 4]))
        layer = flag.data.attributes.new("alpha", "FLOAT", "POINT")
        for k in (2, 5):
            layer.data[k].value = 0.45
        parts.append(flag)
    return done("flags", parts)


def fence():
    parts = []
    for i, x in enumerate((-1.36, -0.45, 0.45, 1.36)):
        high = (0.78, 0.70, 0.74, 0.80)[i]
        parts += [soft((0.17, 0.17, high + 0.4), (x, 0, (high - 0.4) / 2), LOGS[i % 3], 0.05, roll=0.03 * (-1) ** i), blob("cap", (0.135, 0.135, 0.09), (x, 0, high + 0.01), M(SNOW), around=6, rings=4),
                  turned_at([(0.30, -0.05), (0.20, 0.06), (0.05, 0.10)], SNOW, 6, (x, 0, 0))]
    for z, tilt in ((0.54, 0.02), (0.27, -0.015)):
        parts.append(soft((2.95, 0.08, 0.13), (0, -0.07, z), PLANKS[0 if z > 0.4 else 1], 0.035, roll=tilt))
    parts.append(tube("snow", [(x, -0.07, 0.615 - x * 0.02 + 0.02 * math.sin(x * 7)) for x in np.linspace(-1.2, 1.2, 7)], [0.03, 0.055, 0.05, 0.06, 0.045, 0.055, 0.03], M(SNOW), around=5, steps=1))
    return done("fence", parts)


def sign():
    """An arrow with a fish: this way."""
    parts = [soft((0.16, 0.15, 1.9), (0, 0.06, 0.55), LOGS[1], 0.05), blob("cap", (0.13, 0.12, 0.08), (0, 0.06, 1.52), M(SNOW), around=6, rings=4), turned([(0.38, -0.06), (0.28, 0.08), (0.08, 0.15)], SNOW, 8)]
    shape = [(-0.62, 0.92), (-0.55, 1.13), (-0.63, 1.36), (0.42, 1.38), (0.76, 1.14), (0.42, 0.90)]
    n = len(shape)
    for what, grow, y0, y1 in ((BEAM, 1.0, -0.02, -0.09), (PLANKS[2], 0.88, -0.09, -0.115)):
        mid = np.mean(shape, axis=0)
        p = [mid + (np.array(q) - mid) * (np.array((grow if grow == 1 else 0.92, grow if grow == 1 else 0.80))) for q in shape]
        # hard edges: the front, the sides and the back each have their own points
        front, back = [(x, y1, z) for x, z in p], [(x, y0, z) for x, z in p]
        parts.append(_object("board", front, [tuple(range(n))[::-1]], M(what)))
        if grow == 1.0:
            parts.append(_object("board", back, [tuple(range(n))], M(what)))
        for i in range(n):
            j = (i + 1) % n
            parts.append(_object("edge", [front[i], front[j], back[j], back[i]], [(0, 1, 2, 3)], M(what)))
    for p in parts[3:]:
        put(p, (0, 0, 0), 0, 1, 0, 0)
    fish = ("fish", "#4a9fe0")
    parts += [blob("fish", (0.25, 0.03, 0.125), (0.10, -0.12, 1.135), M(fish), around=8, rings=6), _object("tail", [(-0.10, -0.135, 1.135), (-0.30, -0.135, 1.02), (-0.25, -0.135, 1.135), (-0.30, -0.135, 1.25)], [(0, 3, 2), (0, 2, 1)], M(fish)),
              blob("eye", (0.030, 0.015, 0.030), (0.23, -0.148, 1.165), M(("eye", "#26304a")), around=6, rings=4),
              tube("snow", [(-0.60, -0.05, 1.37), (-0.30, -0.055, 1.41), (0.05, -0.055, 1.40), (0.42, -0.055, 1.39), (0.60, -0.05, 1.27)], [0.05, 0.075, 0.065, 0.07, 0.03], M(SNOW), around=5, steps=1)]
    return done("sign", parts)


# --- forest ---

GREENS = (("fir0", "#358c5f"), ("fir1", "#3d996a"), ("fir2", "#47a674"), ("fir3", "#52b27f"))


def tier(r, low, high, n, phase, green):
    """One floor of a fir: ragged green with a thick soft cap of snow on it. The snow hangs down in lobes (one for three points) and leaves the tips free."""
    edge, inner, upper, snow = [], [], [], [[], [], []]
    for i in range(n):
        a = TAU * i / n + phase
        c, s = math.cos(a), math.sin(a)
        lobe = (0.0, 0.85, 1.0)[i % 3]
        k = i % 2 if n == 12 else (0.0, 0.8, 1.0)[i % 3]
        tuft = 0.88 + 0.15 * k
        edge.append((r * tuft * c, r * tuft * s, low - 0.17 * k * r))
        inner.append((r * 0.40 * c, r * 0.40 * s, low + 0.12 * r))
        upper.append((r * 0.60 * c, r * 0.60 * s, low + 0.36 * r))
        for k, (w, z) in enumerate(((0.76 + 0.13 * lobe, 0.32 - 0.23 * lobe), (0.72 + 0.09 * lobe, 0.44 - 0.09 * lobe))):
            snow[k].append((r * w * c, r * w * s, low + z * r))
        snow[2].append((r * 0.40 * c, r * 0.40 * s, low + (high - low) * 0.57))

    def ring(j, up):
        return [(j * n + i, j * n + (i + 1) % n, up * n + (i + 1) % n, up * n + i) for i in range(n)]
    branches = _object("green", inner + edge + upper, ring(0, 1) + ring(1, 2), M(green))
    mark(branches, "shade", lambda p: 0.45 if math.hypot(p.x, p.y) < r * 0.6 else 0.0)
    cap = _object("cap", snow[0] + snow[1] + snow[2] + [(0, 0, high)], ring(0, 1) + ring(1, 2) + [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)], M(SNOW))
    mark(cap, "shade", lambda p: 0.13 if p.z < low + 0.34 * r and math.hypot(p.x, p.y) > r * 0.7 else 0.0)
    return [branches, cap]


def fir(tall, floors, trunk):
    def make():
        parts = [turned([(trunk * 1.35, -0.4), (trunk, 0.35), (trunk * 0.8, floors[0][1] + 0.3)], BEAM, 6)]
        for i, (r, low, high, n) in enumerate(floors):
            parts += tier(r, low, high, n, i * 1.9, GREENS[min(3, i + (4 - len(floors)))])
        parts.append(turned([(trunk * 2.6, -0.08), (trunk * 1.8, 0.10), (trunk, 0.16)], SNOW, 6))
        return done("fir", parts, 0.10, moves=lambda p: max(0.0, p.z / tall - 0.3) * 0.8)
    return make


def rock():
    """A grey stone with flat sides under a soft cap of snow."""
    form = bmesh.new()
    rng = np.random.default_rng(4)
    for i in range(9):
        a = TAU * i / 9 + rng.uniform(-0.12, 0.12)
        for r, z in ((1.24, -0.4), (1.22, 0.25), (1.05 + rng.uniform(-0.08, 0.05), 0.80 + rng.uniform(-0.15, 0.15)), (0.62, 1.32 + rng.uniform(-0.08, 0.08))):
            form.verts.new((r * math.cos(a), r * math.sin(a), z))
    bmesh.ops.convex_hull(form, input=form.verts)
    bmesh.ops.split_edges(form, edges=form.edges)
    mesh = bpy.data.meshes.new("rock")
    form.to_mesh(mesh)
    form.free()
    mesh.materials.append(M(("boulder", "#a9adba")))
    stone = bpy.data.objects.new("rock", mesh)
    bpy.context.collection.objects.link(stone)
    mark(stone, "shade", lambda p: 0.0)
    for f in mesh.polygons:
        k = 0.18 * (0.5 + 0.5 * math.sin(f.index * 2.7))
        for v in f.vertices:
            mesh.attributes["shade"].data[v].value = k
    cap = turned([(1.14, 0.86), (1.15, 1.00), (0.95, 1.26), (0.55, 1.50), (0.0, 1.60)], SNOW, 14, 0.13, 4)
    parts = [stone, cap, put(soft((0.9, 0.7, 0.75), (1.0, -0.72, 0.08), STONE, 0.2), (0, 0, 0)), blob("cap", (0.42, 0.33, 0.16), (1.0, -0.72, 0.45), M(SNOW), around=8, rings=4)]
    for a in np.linspace(0, TAU, 5, endpoint=False):
        parts.append(blob("drift", (0.62, 0.30, 0.22), (1.18 * math.cos(a + 0.4), 1.18 * math.sin(a + 0.4), -0.02), M(SNOW), rot=(0, 0, a + 0.4 + math.pi / 2), around=8, rings=4))
    return done("rock", parts)


if __name__ == "__main__":
    build({"house": house, "igloo": igloo, "fountain": fountain, "lamp": lamp, "flags": flags, "fence": fence, "sign": sign, "rock": rock,
           "fir": fir(4.8, ((1.62, 0.82, 2.40, 12), (1.32, 1.75, 3.25, 12), (0.99, 2.62, 4.05, 9), (0.68, 3.40, 4.95, 6)), 0.24),
           "fir_small": fir(2.8, ((1.08, 0.50, 1.55, 9), (0.82, 1.17, 2.22, 9), (0.55, 1.78, 2.98, 6)), 0.15)})
