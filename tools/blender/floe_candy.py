"""The candy factory, a small arena of "the last one on the floe" (docs/references/floe_candy.jpg): the pot with bubbling candy on its waffle ring,
biscuit bridges, conveyors, jellies and chocolate. Usage: tools/blender/build.sh "floe_candy.py [name ...]".
Sizes: FloeArena.KINDS in scripts/world/floe/floe_arena.gd; front = -Y."""
import math
import os
import sys

import bmesh
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import floe_kit  # noqa: E402
import floe_north  # noqa: E402
from floe_kit import M, SNOW, TINT, build, put  # noqa: E402
from floe_north import TAU, block, mark, soft, turned  # noqa: E402
from shapes import _object, blob, sheet, tube  # noqa: E402
from slide_kit import ROPE, box, bpy, log  # noqa: E402


COPPER = ("copper", "#d07a44")
COPPER2 = ("copper2", "#e0935a")
COPPER3 = ("copper3", "#a85a36")
PINK = ("pink", "#f58cbc")
PINK2 = ("pink2", "#ffb4d6")
SHINE = ("shine", "#fff2fa")
WAFFLE = ("waffle", "#eebd6c")
WAFFLE2 = ("waffle2", "#f3ca80")
CRUST = ("crust", "#cf9446")
GROOVE = ("groove", "#a9702f")
BISCUIT = ("biscuit", "#d99a54")
HOLE = ("hole", "#9a6230")
CREAM = ("cream", "#f8e4c0")
BELT = ("belt", "#ef7fa4")
BELT2 = ("belt2", "#ffc9da")
BELT3 = ("belt3", "#cf5c86")
SIDE = ("side", "#75607a")
ROLL = ("roll", "#a47cc0")
ROLL2 = ("roll2", "#d3b2e6")
GOLD = ("gold", "#eab04c")
POST = ("post", "#a8703f")
POST2 = ("post2", "#c99058")
CHOCO = ("choco", "#80492f")
CHOCO2 = ("choco2", "#935739")
WHITE = ("white", "#fff8ee")
RED = ("red", "#ee5c7c")
TINTED = ("tinted", "#f4f4f4")
SLOPE = 0.3462


# --- tools ---

def waffle(place, nu, nv, what=WAFFLE, deep=0.05, dark=0.30, pit=0.60):
    """Diamonds pressed into a surface: place(u, v, depth) -> point, u and v = 0..1."""
    verts, faces, shade = [], [], []
    for i in range(2 * nu + 1):
        for j in range(2 * nv + 1):
            if (i + j) % 2 == 0:
                continue
            ring = [(a, b) for a, b in ((i + 1, j), (i, j + 1), (i - 1, j), (i, j - 1)) if 0 <= a <= 2 * nu and 0 <= b <= 2 * nv]
            cx, cy = (sum(p[k] for p in ring) / len(ring) for k in (0, 1))
            at, n = len(verts), len(ring)
            verts += [place(a / 2 / nu, b / 2 / nv, 0.0) for a, b in ring]
            verts += [place((cx + (a - cx) * pit) / 2 / nu, (cy + (b - cy) * pit) / 2 / nv, deep) for a, b in ring]
            shade += [0.0] * n + [dark] * n
            faces += [(at + k, at + (k + 1) % n, at + n + (k + 1) % n, at + n + k) for k in range(n)] + [tuple(at + n + k for k in range(n))]
    a, b, c = (np.array(place(*p, 0.0)) for p in ((0.4, 0.4), (0.6, 0.4), (0.4, 0.6)))
    out = np.array(place(0.4, 0.4, 0.0)) - np.array(place(0.4, 0.4, 1.0))
    if np.cross(b - a, c - a).dot(out) < 0:
        faces = [f[::-1] for f in faces]
    part = _object("waffle", verts, faces, M(what))
    layer = part.data.attributes.new("shade", "FLOAT", "POINT")
    layer.data.foreach_set("value", shade)
    return part


def done(name, parts, foot=0.18):
    """floe_north.done(), but the warm colours stay warm in the shade: candy must not look grey or purple."""
    obj = floe_north.done(name, parts, foot)
    for c in obj.data.color_attributes[0].data:
        x, y, z, a = c.color
        if a < 0.1 and x > z * 1.05:
            k = 1.0 + 0.16 * min(1.0, (x / max(z, 0.01) - 1.05) * 3)
            c.color = (min(1.0, x * k), min(1.0, y * (0.55 + 0.45 * k)), z * (1.3 - 0.3 * k), a)
    return obj


def drape(place, those, top, least, thick, what=PINK, closed=False, back=0.0, more=(), low=None, fine=False):
    """Thick cream that hangs over an edge: place(u, z, out) -> point; those = drips (u, length, half width), least = how far it hangs between them.
    back: how far it also lies on the top. more: u of corners that need a column; low(u): where it ends there."""
    columns = {}
    for at, long_, half in those:
        for k, deep in ((-1.0, 0.0), (-0.80, 0.72), (-0.45, 0.94), (0.0, 1.0), (0.45, 0.94), (0.80, 0.72), (1.0, 0.0)) if fine else ((-1.0, 0.0), (-0.62, 0.80), (0.0, 1.0), (0.62, 0.80), (1.0, 0.0)):
            u = round(at + k * half, 4)
            columns[u] = max(columns.get(u, 0.0), long_ * deep)
    us = sorted(columns)
    for u in more:
        if u not in columns:
            columns[u] = float(np.interp(u, us, [columns[k] for k in us]))
    us = sorted(columns)

    def rows(u):
        z = low(u) if low and u in more else top - least - columns[u]
        r = min(thick * 0.9, (top - z) * 0.4)
        over = [(max(top - 0.30, z + r + 0.01), thick * 0.9)] if back else []  # a rim that bulges
        return ([(top, -back)] if back else []) + [(top + thick * 0.4, -thick * 0.2), (top - thick * 0.3, thick * 0.75)] + over + [(z + r, thick * 1.05), (z + r * 0.25, thick * 0.8), (z, 0.0)]
    n, count = len(rows(us[0])) - 1, len(us) if closed else len(us) - 1

    def point(u, v):
        u = us[round(u * count) % len(us)]
        return place(u, *rows(u)[round(v * n)])
    part = sheet("drape", point, count, n, M(what), closed=closed)
    a = np.array(place(us[0], top - 0.1, 1.0)) - np.array(place(us[0], top - 0.1, 0.0))
    if part.data.polygons[count * (n - 3)].normal.dot(a) < 0:
        part.data.flip_normals()
    return part


def facing(part, up):
    """Flat parts look towards "up"."""
    if part.data.polygons[0].normal.dot(up) < 0:
        part.data.flip_normals()
    return part


def disc(at, r, what, around=6, out=(0, 0, 1), turn=0.3):
    out = np.array(out, float) / np.linalg.norm(out)
    a = np.cross(out, (0, 0, 1) if abs(out[2]) < 0.9 else (0, 1, 0))
    a /= np.linalg.norm(a)
    b = np.cross(out, a)
    return facing(_object("disc", [tuple(np.array(at) + r * (a * math.cos(TAU * k / around + turn) + b * math.sin(TAU * k / around + turn))) for k in range(around)], [tuple(range(around))], M(what)), out)


def cane(points, r, colors, around=12, twist=0.55, each=0.22, wide=2):
    """A striped pipe along a line: the stripes wind round it. twist: turns round per metre."""
    pts = [np.array(p, float) for p in points]
    line = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        n = max(1, round(np.linalg.norm(b - a) / each))
        line += [a + (b - a) * k / n for k in range(1, n + 1)]
    d0 = line[1] - line[0]
    side = np.cross(d0, (0, 1, 0) if abs(d0[1]) < 0.9 * np.linalg.norm(d0) else (1, 0, 0))
    side /= np.linalg.norm(side)
    rows, long_ = [], 0.0
    for i, p in enumerate(line):
        d = line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]
        d /= np.linalg.norm(d)
        side = side - d * side.dot(d)
        side /= np.linalg.norm(side)
        up = np.cross(d, side)
        long_ += np.linalg.norm(p - line[i - 1]) if i else 0.0
        rows.append([tuple(p + r * (side * math.cos(TAU * (k / around + long_ * twist)) + up * math.sin(TAU * (k / around + long_ * twist)))) for k in range(around)])
    parts = []
    for c, what in enumerate(colors):
        verts, faces = [], []
        for k in range(around):
            if k // wide % len(colors) != c:
                continue
            at = len(verts)
            for row in rows:
                verts += [row[k], row[(k + 1) % around]]
            faces += [(at + 2 * i, at + 2 * i + 1, at + 2 * i + 3, at + 2 * i + 2) for i in range(len(rows) - 1)]
        parts.append(_object("stripes", verts, faces, M(what)))
    for part in parts:
        form = bmesh.new()
        form.from_mesh(part.data)
        bmesh.ops.remove_doubles(form, verts=form.verts, dist=1e-5)
        form.to_mesh(part.data)
        form.free()
    p = parts[0].data
    f = p.polygons[0]
    near = min(line, key=lambda q: np.linalg.norm(q - np.array(f.center)))
    if f.normal.dot(np.array(f.center) - near) < 0:
        for part in parts:
            part.data.flip_normals()
    return parts


def bubble(at, r, high=0.8, around=9):
    parts = [put(turned([(1.08, -0.05), (0.98, 0.24), (0.78, 0.62), (0.44, 0.90), (0.0, 1.0)], PINK2, around), at, 0, (r, r, r * high))]
    mark(parts[0], "shade", lambda p: 0.22 if p.z < at[2] + r * high * 0.12 else 0.0)
    parts.append(blob("shine", (r * 0.26, r * 0.13, r * 0.10), (at[0] - r * 0.30, at[1] - r * 0.36, at[2] + r * high * 0.86), M(SHINE), rot=(0.4, -0.3, 0.5), around=6, rings=3))
    return parts


def round_wall(profile):
    """r(z) of a profile whose z goes up."""
    zs, rs = [p[1] for p in profile], [p[0] for p in profile]
    return lambda z: float(np.interp(z, zs, rs))


# --- the middle ---

def pot():
    belly = [(1.55, 0.06), (2.25, 0.28), (2.75, 0.70), (3.02, 1.25), (3.06, 1.75), (2.93, 2.30), (2.70, 2.78), (2.52, 3.12), (2.48, 3.42), (2.56, 3.62)]
    body = turned(belly, COPPER, 32)
    mark(body, "shade", lambda p: -0.20 * math.exp(-((p.z - 1.95) / 0.5) ** 2) * (1.0 + 0.7 * max(0.0, math.cos(math.atan2(p.y, p.x) + 2.2))) + 0.22 * math.exp(-((p.z - 3.42) / 0.22) ** 2) + 0.20 * max(0.0, 0.9 - p.z))
    parts = [body]
    parts.append(mark(turned([(2.50, 3.55), (2.80, 3.62), (2.90, 3.80), (2.88, 4.02), (2.74, 4.14), (2.56, 4.10), (2.46, 3.94), (2.45, 3.70)], COPPER2, 32), "shade", lambda p: 0.30 if p.z < 3.6 else 0.35 if p.z < 3.95 and math.hypot(p.x, p.y) < 2.5 else 0.0))
    # the candy inside, with bubbles
    parts.append(mark(turned([(2.50, 3.88), (2.30, 3.93), (1.2, 3.98), (0.0, 4.0)], PINK, 24), "shade", lambda p: 0.18 if math.hypot(p.x, p.y) > 2.4 else 0.0))
    for a, far, r in ((0.3, 1.55, 0.36), (1.35, 1.3, 0.44), (2.4, 1.65, 0.38), (3.5, 1.35, 0.42), (4.5, 1.6, 0.40), (5.5, 1.35, 0.34), (0.9, 0.15, 0.50)):
        parts += bubble((far * math.cos(a), far * math.sin(a), 3.92), r, 0.92)
    for a, far, r in ((0.9, 1.95, 0.14), (2.0, 0.85, 0.15), (3.0, 2.05, 0.16), (4.0, 2.0, 0.12), (5.0, 0.95, 0.15), (5.95, 1.95, 0.16)):
        parts.append(blob("small", (r, r, r * 0.7), (far * math.cos(a), far * math.sin(a), 3.96), M(PINK2), around=7, rings=4))
    # over the rim: three broad spills with drips
    wall = round_wall(belly[4:] + [(2.80, 3.64), (2.91, 3.80), (2.89, 4.02), (2.80, 4.12)])
    for mid, half, those in ((-2.05, 0.46, ((0.24, 0.45, 0.13), (0.52, 1.30, 0.15), (0.79, 0.70, 0.12))), (-0.98, 0.42, ((0.25, 0.55, 0.14), (0.55, 1.50, 0.16), (0.82, 0.35, 0.11))),
                             (1.75, 0.62, ((0.15, 0.5, 0.09), (0.37, 1.40, 0.11), (0.61, 0.65, 0.10), (0.84, 1.1, 0.10)))):
        def place(u, z, out):
            a = mid + (u - 0.5) * 2 * half
            e = 0.3 if u in (0.0, 1.0) else 1.0
            r = (2.80 if out < -0.2 else wall(z)) + out * e
            return (r * math.cos(a), r * math.sin(a), z - (0.16 if out < -0.2 else 0.0))
        parts.append(drape(place, those, 4.13, 0.45, 0.13, PINK, back=0.40, more=(0.0, 0.04, 0.96, 1.0), low=lambda u: 4.0 if u in (0.0, 1.0) else 3.80, fine=True))
    for a, z in ((-2.23, 2.95), (-0.86, 2.72), (1.58, 2.85)):  # light on the drips
        r = wall(z) + 0.13
        parts.append(blob("shine", (0.045, 0.03, 0.17), (r * math.cos(a), r * math.sin(a), z + 0.35), M(SHINE), rot=(0, 0, a + math.pi / 2), around=5, rings=4))
    # handles
    for s in (-1, 1):
        parts.append(tube("handle", [(s * x, 0, z) for x, z in ((2.50, 3.42), (3.05, 3.60), (3.50, 3.40), (3.62, 2.98), (3.40, 2.60), (2.75, 2.44))], [0.21, 0.19, 0.18, 0.18, 0.19, 0.23], M(COPPER2), around=8, steps=3, up=(0, 1, 0)))
        for z, x in ((3.42, 2.56), (2.46, 2.86)):
            parts.append(blob("plate", (0.16, 0.36, 0.30), (s * x, 0, z), M(COPPER3), around=9, rings=5))
    # feet
    for a in (-2.2, -0.94, 0.94, 2.2):
        parts.append(soft((0.62, 0.62, 1.05), (2.58 * math.cos(a), 2.58 * math.sin(a), 0.44), COPPER3, 0.12, a, 0.20))
    # what ran out
    def pool(u, v):
        a = TAU * u
        r = 3.62 + 0.14 * math.sin(5 * a) + 0.09 * math.sin(8 * a + 1)
        k = (1.02, 0.98, 0.94, 0.45)[round(v * 3)]
        return (r * k * math.cos(a), r * k * math.sin(a), (-0.01, 0.035, 0.05, 0.05)[round(v * 3)])
    parts.append(mark(sheet("pool", pool, 40, 3, M(PINK), closed=True), "shade", lambda p: 0.12 if math.hypot(p.x, p.y) < 2.9 else 0.0))
    for a, r in ((-1.55, 0.13), (-0.5, 0.10), (0.4, 0.12), (1.5, 0.13), (2.8, 0.12), (-2.7, 0.10)):
        parts.append(blob("pop", (r, r, 0.04), (3.38 * math.cos(a), 3.38 * math.sin(a), 0.05), M(PINK2), around=8, rings=4))
    return done("pot", parts, foot=0.10)


def ring():
    count = 12
    parts = [turned([(6.10, 0.40), (6.12, 0.70), (6.0, 0.742), (3.5, 0.742)], GROOVE, 48)]
    parts.append(turned([(3.75, 0.77), (2.4, 0.77)], PINK, 40))
    for r0, r1 in ((5.84, 6.20), (3.58, 3.86)):
        parts.append(mark(turned([(r1 - 0.02, 0.42), (r1, 0.50), (r1, 0.74), (r1 - 0.06, 0.80), (r0 + 0.05, 0.80), (r0, 0.745)] if r1 > 5 else [(r1, 0.745), (r1 - 0.05, 0.80), (r0 + 0.05, 0.80), (r0, 0.745)], WAFFLE2, 48),
                          "shade", lambda p: 0.28 if p.z < 0.46 else 0.12 if p.z < 0.78 else 0.0))
    for k in range(count):
        a0, a1 = TAU * k / count + 0.014, TAU * (k + 1) / count - 0.014

        def place(u, v, deep, a0=a0, a1=a1):
            r = 5.81 + (3.89 - 5.81) * v
            a = a0 + (a1 - a0) * u
            return (r * math.cos(a), r * math.sin(a), 0.80 - deep)
        if k % 2:
            parts.append(waffle(place, 4, 3, WAFFLE, 0.055))
        else:
            def plain(u, v):
                e = (0, 0.045, 0.27, 0.5, 0.73, 0.955, 1)
                i, j = round(u * 6), (0, 0.05, 0.95, 1)[round(v * 3)]
                return place(e[i], j, 0.045 if i in (0, 6) or j in (0, 1) else 0.0)
            tile = facing(sheet("tile", plain, 6, 3, M(WAFFLE2)), (0, 0, 1))
            parts.append(mark(tile, "shade", lambda p: 0.30 if p.z < 0.78 else 0.04))
            for u, v, r in ((0.25, 0.3, 0.05), (0.6, 0.62, 0.06), (0.78, 0.28, 0.045), (0.36, 0.78, 0.045)):
                x, y, _ = place(u, v, 0)
                parts.append(disc((x, y, 0.804), r, CRUST, 5))
    # cream that runs out under the waffles, and the biscuit cake below
    those = [((k + 0.5 + 0.25 * math.sin(k * 2.3)) / 17, 0.30 + 0.24 * (0.5 + 0.5 * math.sin(k * 4.1)), 0.021) for k in range(17)]
    parts.append(drape(lambda u, z, out: ((6.02 + out) * math.cos(TAU * u), (6.02 + out) * math.sin(TAU * u), z), those, 0.44, 0.22, 0.14, PINK, closed=True, fine=True))

    def cake(u, v):
        r, z = ((5.3, -3.0), (5.75, -1.4), (5.98, -0.35), (6.04, 0.0), (6.0, 0.42))[round(v * 4)]
        a = TAU * u
        r += (0.10 * math.sin(9 * a) + 0.06 * math.sin(14 * a + 1)) * (1 if v < 0.7 else 0.2)
        return (r * math.cos(a), r * math.sin(a), z)
    parts.append(sheet("cake", cake, 40, 4, M(("cake", "#ffe2ac")), closed=True))
    return done("ring", parts, foot=0.0)


def cookie():
    half, wide, r = 3.0, 1.5, 0.05
    line = []
    for (x0, y0), (x1, y1), n in (((-1, -1), (1, -1), 11), ((1, -1), (1, 1), 5), ((1, 1), (-1, 1), 11), ((-1, 1), (-1, -1), 5)):
        for k in range(n):
            for part, out in ((0.0, -0.13), (0.28, 0.0), (0.72, 0.0)):
                t = (k + part) / n
                x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
                corner = k == 0 and part == 0
                nx, ny = (y1 - y0) / 2, -(x1 - x0) / 2
                line.append((x * half + nx * out - (0.12 * x0 if corner else 0), y * wide + ny * out - (0.12 * y0 if corner and ny == 0 else 0)))
    n = len(line)
    verts = []
    for z, inset in ((-0.40, 0.07), (-0.34, 0.0), (-r, 0.0), (0.0, 0.07), (0.0, 0.22)):
        verts += [(x * (1 - inset / half), y * (1 - inset / wide), z) for x, y in line]
    faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(4) for i in range(n)]
    faces += [tuple(range(n))[::-1], tuple(4 * n + i for i in range(n))]
    slab = _object("slab", verts, faces, M(BISCUIT))
    mark(slab, "shade", lambda p: 0.0 if p.z > -0.001 and (abs(p.x) < 2.79 and abs(p.y) < 1.29) else 0.10 if p.z > -0.001 else 0.26)
    parts = [slab]
    for i in range(8):
        for j in range(4):
            x, y = -2.52 + i * 0.72, -1.08 + j * 0.72
            parts.append(disc((x, y, 0.005), 0.085, HOLE, 6))
    for i in range(5):  # crumbs of sugar
        parts.append(disc((-2.1 + i * 1.03, 0.36 * (-1) ** i, 0.004), 0.05, WAFFLE, 5))
    obj = done("cookie", parts, foot=0.0)
    for v in obj.data.vertices:
        v.co.z += 0.12 - v.co.x * 0.0667
    return obj


# --- conveyors ---

def clipped(points, x0, x1):
    for edge, sign in ((x0, 1), (x1, -1)):
        out = []
        for (ax, ay), (bx, by) in zip(points, points[1:] + points[:1]):
            a, b = (ax - edge) * sign >= 0, (bx - edge) * sign >= 0
            if a:
                out.append((ax, ay))
            if a != b:
                t = (edge - ax) / (bx - ax)
                out.append((edge, ay + (by - ay) * t))
        points = out
        if len(points) < 3:
            return []
    return points


def ribs(half, wide, z, point, bands, step):
    """The top of a belt, |x| < half and |y| < wide; bands = (from, to, colour, shade) of each step; point: how far the middle is ahead of the edges."""
    parts = []
    k = -math.ceil((half + point) / step) - 1
    while k * step < half + step:
        for a, b, what, shade in bands:
            for s in (-1, 1):
                x0, x1 = (k + a) * step, (k + b) * step
                p = clipped([(x0, s * wide), (x1, s * wide), (x1 + point, 0.0), (x0 + point, 0.0)], -half, half)
                if p:
                    parts.append(mark(facing(_object("rib", [(x, y, z) for x, y in p], [tuple(range(len(p)))], M(what)), (0, 0, 1)), "shade", shade))
        k += 1
    return parts


def roller(x, y, z, r=0.17):
    """A purple wheel on the side of a belt."""
    s = 1 if y > 0 else -1
    parts = [mark(put(turned([(1.0, 0.0), (0.92, 0.06), (0.0, 0.06)], ROLL, 9), (0, 0, 0), 0, (r, r, 1), -s * math.pi / 2), "shade", lambda p: 0.35 if abs(p.y) < 0.01 else 0.0)]
    parts.append(disc((0, s * 0.066, 0), r * 0.52, ROLL2, 7, (0, s, 0)))
    return [put(p, (x, y, z)) for p in parts]


def pole(x, y, top, foot=-3.8, r=0.15, wraps=()):
    parts = [mark(turned([(r * 1.08, foot), (r, top - 0.05), (r * 0.78, top)], POST, 8), "shade", lambda p: 0.0), turned([(r * 0.78, top), (0.0, top + 0.01)], POST2, 8)]
    for z in wraps:
        parts.append(turned([(r * 0.95, z - 0.11), (r * 1.36, z - 0.05), (r * 1.36, z + 0.05), (r * 0.95, z + 0.11)], ROPE, 8))
    return [put(p, (x, y, 0)) for p in parts]


def rope(a, b, sag):
    a, b = np.array(a, float), np.array(b, float)
    return tube("rope", [tuple(a + (b - a) * t - np.array((0, 0, sag * 4 * t * (1 - t)))) for t in (0, 0.2, 0.4, 0.6, 0.8, 1)], 0.045, M(ROPE), around=5, steps=1)


def belt():
    parts = ribs(6.0, 1.52, 1.80, 0.75, ((0.0, 0.52, BELT, 0.0), (0.52, 0.60, BELT3, 0.0), (0.60, 0.92, BELT2, 0.0), (0.92, 1.0, BELT3, 0.0)), 1.0)
    parts.append(box((11.98, 3.24, 0.50), (0, 0, 1.49), SIDE))
    for s in (-1, 1):
        parts += [soft((12.0, 0.19, 0.17), (0, s * 1.605, 1.795), GOLD, 0.05), soft((12.0, 0.17, 0.13), (0, s * 1.605, 1.265), GOLD, 0.05)]
        for k in range(13):
            x = -5.52 + k * 0.92
            parts += roller(x, s * 1.62, 1.53)
        for x in (-5.98, 5.98):
            parts.append(soft((0.10, 0.17, 0.60), (x - math.copysign(0.03, x), s * 1.605, 1.53), GOLD, 0.04))
    xs = (-5.2, -1.75, 1.75, 5.2)
    for x in xs:
        parts += pole(x, 1.66, 2.60, wraps=(2.36, 1.02)) + pole(x, -1.66, 1.94, wraps=(1.02,))
        parts.append(log((x, -1.62, 1.12), (x, 1.62, 1.12), 0.11, POST, 6))
    for z in (2.38, 2.10):
        for a, b in zip((-5.95,) + xs, xs + (5.95,)):
            parts.append(rope((a, 1.66, z), (b, 1.66, z), 0.12 if b - a > 1 else 0.02))
    for x in (-5.95, 5.95):  # the ends of the railing
        parts += pole(x - math.copysign(0.08, x), 1.62, 2.50, 1.7, 0.10)
    return done("belt", parts, foot=0.0)


def belt_ramp():
    parts = ribs(2.6, 1.52, 0.0, 0.0, ((0.0, 0.88, BELT, 0.0), (0.88, 1.0, BELT3, 0.0)), 0.52)
    for s in (-1, 1):
        parts.append(soft((5.2, 0.19, 0.19), (0, s * 1.605, -0.015), GOLD, 0.05))
    for p in parts:
        for v in p.data.vertices:
            v.co.z += 0.90 + SLOPE * v.co.x
    points = []
    for s in (-1, 1):  # the dark sides
        points.append([(-2.58, s * 1.62, -0.35), (2.597, s * 1.62, -0.35), (2.597, s * 1.62, 1.798), (-2.58, s * 1.62, -0.03)])
    for s, p in zip((-1, 1), points):
        parts.append(facing(_object("side", p, [(0, 1, 2, 3)], M(SIDE)), (0, s, 0)))
        lower = soft((4.1, 0.15, 0.13), (0, 0, 0), GOLD, 0.04)
        for v in lower.data.vertices:
            v.co.x += 0.52
            v.co.z += 0.90 + SLOPE * v.co.x - 0.54
            v.co.y += s * 1.60
        parts.append(lower)
        for k in range(6):
            x = -1.28 + k * 0.72
            parts += roller(x, s * 1.62, 0.90 + SLOPE * x - 0.27, 0.15)
        parts += pole(2.35, s * 1.60, 1.93, -0.4, 0.14, (0.75,)) + pole(-2.42, s * 1.62, 0.50, -0.4, 0.14, (0.28,))
        parts.append(soft((4.6, 0.14, 0.20), (0.3, s * 1.62, 0.02), POST, 0.05))
    parts.append(facing(_object("back", [points[0][1], points[1][1], points[1][2], points[0][2]], [(0, 1, 2, 3)], M(SIDE)), (1, 0, 0)))
    parts.append(facing(_object("front", [points[0][0], points[1][0], points[1][3], points[0][3]], [(0, 1, 2, 3)], M(GOLD)), (-1, 0, 0)))
    return done("belt_ramp", parts, foot=0.10)


# --- what stands on the court ---

def candy_tower():
    brick, brick2, plaster = ("brick", "#dd8068"), ("brick2", "#cf6d5a"), ("plaster", "#ffeccb")
    body = [(2.12, 0.0), (2.08, 0.6), (1.94, 2.0), (1.80, 3.6), (1.70, 4.9), (1.72, 5.05)]
    wall = round_wall(body)
    parts = [turned(body, plaster, 24)]
    mark(parts[0], "shade", lambda p: 0.18 * max(0.0, (p.z - 4.2) / 0.85) + 0.08 * max(0.0, 1 - p.z))

    def bricks(r0, r1, z0, z1, n, shift, bulge=0.06):
        for k in range(n):
            a, b = TAU * (k + shift) / n, TAU * (k + 1 + shift) / n
            corners = [(r0 * math.cos(a), r0 * math.sin(a), z0), (r0 * math.cos(b), r0 * math.sin(b), z0), (r1 * math.cos(b), r1 * math.sin(b), z1), (r1 * math.cos(a), r1 * math.sin(a), z1)]
            if z0 < 1 and corners[0][1] < -1.6 and abs(corners[0][0] + corners[1][0]) < 1.3:
                continue  # the door
            m = (a + b) / 2
            parts.append(block(corners, (0, 0, 0), brick if k % 2 else brick2, bulge, 0.32, out=(math.cos(m), math.sin(m), 0.05)))
    bricks(2.15, 2.12, -0.4, 0.42, 14, 0.5)
    # the crown: a thick ring of bricks, open above
    parts.append(turned([(1.70, 4.86), (2.02, 5.02), (2.05, 5.06)], brick2, 24))
    bricks(2.06, 2.10, 5.04, 5.72, 14, 0.0)
    parts.append(mark(turned([(2.10, 5.70), (2.10, 5.78), (1.98, 5.84), (1.62, 5.84), (1.55, 5.76), (1.52, 5.30), (0.4, 5.30)], brick, 24), "shade", lambda p: 0.45 if p.z < 5.5 else 0.0))
    # the candy-cane chimney
    parts += cane([(0, 0, 5.25), (0, 0, 7.0)], 0.72, (RED, WHITE), 12, 0.42, 0.35)
    parts.append(mark(turned([(0.74, 6.86), (0.92, 6.94), (0.95, 7.24), (0.86, 7.34), (0.66, 7.34), (0.58, 7.24), (0.56, 6.98), (0.0, 6.98)], brick, 16), "shade", lambda p: 0.55 if p.z < 7.1 and math.hypot(p.x, p.y) < 0.6 else 0.25 if p.z < 6.9 else 0.0))
    parts.append(turned([(0.70, 5.28), (0.88, 5.34), (0.72, 5.50)], PINK, 14))
    # the door
    y = -2.10
    r, high = 0.58, 1.75
    for i in range(4):
        a, b = -r + 2 * r * i / 4, -r + 2 * r * (i + 1) / 4

        def top(x):
            return high - r + math.sqrt(max(0.0, r * r - x * x))
        m = (a + b) / 2
        plank = _object("plank", [(a, y, 0), (a + 0.03, y - 0.05, 0), (b - 0.03, y - 0.05, 0), (b, y, 0), (a, y, top(a)), (a + 0.03, y - 0.05, top(a + 0.03)), (m, y - 0.05, top(m)), (b - 0.03, y - 0.05, top(b - 0.03)), (b, y, top(b))],
                        [(0, 1, 5, 4), (1, 2, 7, 6, 5), (2, 3, 8, 7)], M((("door", "#f27aa6"), ("door2", "#e4658f"))[i % 2]))
        parts.append(mark(plank, "shade", lambda p: 0.4 if p.y > y - 0.02 else 0.0))
    line = [(-0.68, 0.0), (-0.68, 0.40), (-0.68, 0.80), (-0.68, 1.17)] + [(-0.68 * math.cos(math.pi * k / 6), 1.17 + 0.68 * math.sin(math.pi * k / 6)) for k in range(1, 6)] + [(0.68, 1.17), (0.68, 0.80), (0.68, 0.40), (0.68, 0.0)]
    for k, ((x0, z0), (x1, z1)) in enumerate(zip(line, line[1:])):
        long_ = math.hypot(x1 - x0, z1 - z0)
        parts.append(soft((long_ * 1.06, 0.46, 0.25), ((x0 + x1) / 2, y + 0.10, (z0 + z1) / 2), (PINK, ("rose", "#e8749f"))[k % 2], 0.06, 0, -math.atan2(z1 - z0, x1 - x0)))
    parts += [blob("knob", (0.07, 0.07, 0.07), (0.34, y - 0.09, 0.85), M(GOLD), around=7, rings=5), soft((1.3, 0.34, 0.22), (0, y - 0.02, 0.0), brick, 0.05)]
    parts += [soft((0.30, 0.20, 0.72), (s * 0.90, y + 0.16, 0.06), brick2, 0.05) for s in (-1, 1)]
    # round windows in front and behind
    for turn in (0.0, math.pi):
        frame = [turned([(0.46, -0.1), (0.48, 0.14), (0.40, 0.20), (0.32, 0.16), (0.31, 0.09)], COPPER2, 14), turned([(0.33, 0.10), (0.0, 0.13)], ("glass", "#8fd8ee"), 12),
                 put(soft((0.09, 0.30, 0.03), (0, 0, 0), SHINE, 0.02), (-0.08, 0.03, 0.135), 0.6)]
        parts += [put(put(p, (0, 0, 0), 0, 1, math.pi / 2 - 0.08), (0, -wall(3.25), 3.25), 0) if turn == 0 else put(put(p, (0, 0, 0), 0, 1, math.pi / 2 - 0.08), (wall(2.4) * math.sin(turn), wall(2.4), 2.4), turn) for p in frame]
    # single bricks that show
    for a, z in ((-2.35, 1.3), (-2.05, 1.62), (-2.3, 3.3), (-0.85, 2.3), (-0.6, 2.62), (-0.95, 4.2), (-2.0, 4.35), (0.6, 1.4), (0.85, 1.72), (1.05, 3.9), (2.2, 3.0), (2.45, 1.2), (2.7, 4.1), (3.35, 2.2)):
        parts.append(soft((0.10, 0.46, 0.23), (wall(z) * math.cos(a), wall(z) * math.sin(a), z), (brick, brick2)[round(a * 10) % 2], 0.045, a))
    # a pipe with an elbow, above the heads
    pipe = [(1.55, 0, 3.30), (2.45, 0, 3.42)] + [(2.45 + 0.45 * math.sin(t), 0, 3.42 + 0.45 * (1 - math.cos(t))) for t in np.linspace(0.3, math.pi / 2, 5)] + [(2.90, 0, 4.75)]
    parts += cane(pipe, 0.29, (("orange", "#ffa850"), WHITE), 8, 0.6, 0.3)
    parts += [put(turned([(0.30, -0.10), (0.42, -0.07), (0.43, 0.07), (0.30, 0.10)], COPPER2, 12), (1.95, 0, 3.35), 0, 1, 0, math.pi / 2 - 0.13), put(turned([(0.30, -0.08), (0.38, -0.06), (0.38, 0.06), (0.30, 0.08)], COPPER2, 12), (2.90, 0, 3.98))]
    parts.append(put(mark(turned([(0.30, -0.12), (0.43, -0.09), (0.44, 0.10), (0.38, 0.14), (0.30, 0.14), (0.27, 0.0), (0.0, 0.0)], COPPER2, 12), "shade", lambda p: 0.5 if p.z < 0.05 and math.hypot(p.x, p.y) < 0.29 else 0.0), (2.90, 0, 4.75)))
    parts.append(blob("cream", (0.30, 0.30, 0.26), (2.90, 0, 4.86), M(PINK), around=10, rings=5))
    # snow on the crown
    for a, w in ((-2.3, 0.5), (0.2, 0.7), (1.9, 0.45)):
        parts.append(tube("snow", [(1.82 * math.cos(a + w * t), 1.82 * math.sin(a + w * t), 5.84) for t in (-1, -0.5, 0, 0.5, 1)], [0.05, 0.16, 0.19, 0.15, 0.04], M(SNOW), around=7, steps=1, wide=1.35))
    return done("candy_tower", parts, foot=0.08)


def jelly_cube():
    low, high, tall, r = 1.05, 0.90, 1.20, 0.17
    form = bmesh.new()
    bmesh.ops.create_cube(form, size=2.0)
    bmesh.ops.bevel(form, geom=form.edges[:], offset=2 * r / tall, segments=2, profile=0.5, affect="EDGES", offset_type="OFFSET")
    big = [f for f in form.faces if f.calc_area() > 1.5]
    deep = {}
    for k, (size, shade) in enumerate(((0.10, 0.27), (0.22, 0.20), (0.30, 0.06))):
        bmesh.ops.inset_individual(form, faces=big, thickness=size, depth=0.0)
        for f in big:
            for v in f.verts:
                deep[v] = shade
    mesh = _object("cube", [(0, 0, 0)], [], M(TINTED)).data
    form.verts.index_update()
    shades = {v.index: s for v, s in deep.items()}
    form.to_mesh(mesh)
    form.free()
    cube = next(o for o in bpy.data.objects if o.data == mesh)
    layer = mesh.attributes.new("shade", "FLOAT", "POINT")
    for v in mesh.vertices:
        top = v.co.z > 0.9
        s = shades.get(v.index, 0.0)
        s = s * 0.45 - 0.05 if top else s - 0.06 + 0.12 * (0.5 - v.co.z * 0.5)
        # light that shines through to the lower corner
        layer.data[v.index].value = s
        k = 0.5 + 0.5 * v.co.z
        w = low + (high - low) * k
        v.co = (v.co.x * w, v.co.y * w, tall * k)
    mark(cube, "alpha", TINT)
    for p in mesh.polygons:
        p.use_smooth = True
        p.material_index = 0
    parts = [cube]
    pale = ("pale", "#ffffff")

    def side(x, z):
        return (x, -(low + (high - low) * z / tall) - 0.004, z)
    parts.append(facing(_object("shine", [(x, y, tall + 0.004) for x, y in ((-0.62, -0.05), (-0.66, -0.40), (-0.58, -0.62), (-0.30, -0.66), (-0.05, -0.62), (-0.32, -0.56), (-0.50, -0.48), (-0.56, -0.30))],
                                [(0, 1, 6, 7), (1, 2, 5, 6), (2, 3, 4, 5)], M(pale)), (0, 0, 1)))
    parts.append(disc((0.12, -0.60, tall + 0.004), 0.055, pale, 7))
    for turn in range(4):
        streak = [_object("streak", [side(*p) for p in ((-0.70, 0.98), (-0.745, 0.90), (-0.765, 0.62), (-0.74, 0.50), (-0.68, 0.62), (-0.60, 0.88), (-0.42, 0.98))], [(0, 1, 2, 3, 4, 5, 6)], M(pale)), disc(side(-0.70, 0.36), 0.04, pale, 6, (0, -1, 0))]
        parts += [put(facing(p, (0, -1, 0)), (0, 0, 0), turn * math.pi / 2) for p in streak]
    return done("jelly_cube", parts, foot=0.05)


def choc_wall():
    half, deep, high = 1.68, 0.40, 1.36
    parts = [box((2 * half - 0.06, 2 * deep - 0.06, high + 0.3), (0, 0, high / 2 - 0.15), ("choco3", "#5c321f"))]

    def piece(a, b, c, d, out, k):
        """A piece of a bar: a high middle with slanted sides."""
        p = [np.array(q, float) for q in (a, b, c, d)]
        m, o = sum(p) / 4, np.array(out, float)
        inner = [m + (q - m) * 0.93 + o * 0.035 for q in p]
        upper = [m + (q - m) * 0.66 + o * 0.075 for q in p]
        part = _object("piece", [tuple(q) for q in p + inner + upper], [(j + i, j + (i + 1) % 4, j + 4 + (i + 1) % 4, j + 4 + i) for j in (0, 4) for i in range(4)] + [(8, 9, 10, 11)], M((CHOCO, CHOCO2)[k % 2]))
        facing(part, out) if part.data.polygons[-1].normal.dot(out) > 0 else part.data.flip_normals()
        if part.data.polygons[-1].normal.dot(out) < 0:
            part.data.flip_normals()
        layer = part.data.attributes.new("shade", "FLOAT", "POINT")
        for i in range(12):
            layer.data[i].value = (0.40, -0.10, 0.06)[i // 4]
        return part
    y = -deep + 0.03
    for i in range(4):
        for j in range(2):
            x0, x1 = -half + 2 * half * i / 4, -half + 2 * half * (i + 1) / 4
            z0, z1 = (-0.12, 0.62, high - 0.02)[j], (-0.12, 0.62, high - 0.02)[j + 1]
            parts.append(piece((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1), (0, -1, 0), i + j))
    for s in (-1, 1):
        for j in range(2):
            z0, z1 = (-0.12, 0.62, high - 0.02)[j], (-0.12, 0.62, high - 0.02)[j + 1]
            x = s * (half - 0.05)
            parts.append(piece((x, -deep + 0.03, z0), (x, deep, z0), (x, deep, z1), (x, -deep + 0.03, z1), (s * 0.75, 0, 0), j))
    # behind: a big waffle in its frame
    parts.append(waffle(lambda u, v, d: (-1.56 + 3.12 * u, deep + 0.04 - d, 0.10 + 1.22 * v), 6, 2, WAFFLE, 0.055))
    for x0, x1, z0, z1 in ((-1.66, 1.66, -0.10, 0.10), (-1.66, 1.66, 1.20, 1.34)):
        parts.append(soft((x1 - x0, 0.14, z1 - z0), (0, deep, (z0 + z1) / 2), WAFFLE2, 0.04))
    for s in (-1, 1):
        parts.append(soft((0.14, 0.14, 1.42), (s * 1.62, deep, 0.62), WAFFLE2, 0.04))
    # white cream all over the top
    long_ = 4 * half + 4 * deep
    those = [(at, more, 0.022) for at, more in ((0.05, 0.16), (0.13, 0.34), (0.22, 0.20), (0.32, 0.36), (0.45, 0.28), (0.57, 0.20), (0.66, 0.34), (0.75, 0.18), (0.84, 0.32), (0.95, 0.28))]
    corners = [round(c / long_, 4) for c in (0.0, 0.08, 2 * half - 0.08, 2 * half, 2 * half + 2 * deep, 2 * half + 2 * deep + 0.08, long_ - 2 * deep - 0.08, long_ - 2 * deep)]

    def edge(u, z, out):
        # round the rectangle with round corners
        d = u * long_
        for (ax, ay), (bx, by), n in (((-half, -deep), (half, -deep), (0, -1)), ((half, -deep), (half, deep), (1, 0)), ((half, deep), (-half, deep), (0, 1)), ((-half, deep), (-half, -deep), (-1, 0))):
            side = math.hypot(bx - ax, by - ay)
            if d <= side + 1e-6:
                t = d / side
                x, y_ = ax + (bx - ax) * t, ay + (by - ay) * t
                k = min(1.0, 0.72 + min(d, side - d) * 1.6)
                return (x * (1 - (1 - k) * 0.16) + n[0] * out, y_ * (1 - (1 - k) * 0.5) + n[1] * out, z)
            d -= side
    parts.append(drape(edge, those, 1.40, 0.10, 0.095, WHITE, closed=True, more=corners))

    def heap(u, v):
        x, y_, _ = edge(u, 0, 0.03)
        k = (1.0, 0.72, 0.0)[round(v * 2)]
        return (x * (1 - (1 - k) * 0.35) if k else x * 0.55, y_ * k, (1.41, 1.475 + 0.025 * math.sin(x * 5), 1.50)[round(v * 2)])
    parts.append(facing(sheet("heap", heap, 24, 2, M(WHITE), closed=True), (0, 0, 1)))
    return done("choc_wall", parts, foot=0.12)


def candy_ball():
    r = 0.66
    parts = []
    stripe = ("stripe", "#ffffff")
    n = 20
    for c in range(2):
        verts, faces = [], []
        for k in range(n):
            if k // 2 % 2 != c:
                continue
            at = len(verts)
            for j in range(9):
                t = math.pi * j / 8
                for i in (0, 1):
                    a = TAU * (k + i) / n + 1.1 * (j / 8 - 0.5) * 2
                    verts.append((r * math.sin(t) * math.cos(a), r * math.sin(t) * math.sin(a), -r * math.cos(t)))
            faces += [(at + 2 * j, at + 2 * j + 1, at + 2 * j + 3, at + 2 * j + 2) for j in range(8)]
        part = _object("stripes", verts, faces, M(stripe if c else WHITE))
        form = bmesh.new()
        form.from_mesh(part.data)
        bmesh.ops.remove_doubles(form, verts=form.verts, dist=1e-5)
        bmesh.ops.dissolve_degenerate(form, dist=1e-5, edges=form.edges)
        form.to_mesh(part.data)
        form.free()
        parts.append(mark(part, "alpha", TINT) if c else part)
    # the ends of the wrapper: pleated fans
    for s in (-1, 1):
        def fan(u, v):
            a = TAU * u
            k = round(v * 3)
            w, z = ((0.17, 0.60), (0.13, 0.69), (0.29, 0.82), (0.38, 0.92))[k]
            fold = math.cos(8 * a)
            return (w * (1 + 0.10 * fold * (k > 1)) * math.cos(a), w * (1 + 0.10 * fold * (k > 1)) * math.sin(a), s * (z + 0.05 * fold * (k > 1)))
        part = mark(sheet("fan", fan, 16, 3, M(stripe), closed=True, both=s > 0), "alpha", TINT)
        layer = part.data.attributes.new("shade", "FLOAT", "POINT")
        for i in range(len(layer.data)):
            layer.data[i].value = (0.30, 0.34, 0.0, -0.05)[i % 64 // 16] + (0.16 if i % 2 else 0.0) * (i % 64 > 31)
        parts.append(part)
        parts.append(put(turned([(0.13, -0.06), (0.20, 0.0), (0.13, 0.06)], WHITE, 10), (0, 0, s * 0.68)))
    for p in parts:
        put(p, (-0.02, 0, 0.82), 0, 1, 0.25, 0.5)
    for x, z, wide, high in ((-0.42, 0.62, 0.30, 0.17), (-0.72, 0.28, 0.09, 0.08)):  # light on the ball
        def patch(u, v):
            a = TAU * u
            d = np.array((x + v * (wide * math.cos(a) + 0.4 * high * math.sin(a)), -0.8, z + v * (high * math.sin(a) - 0.4 * wide * math.cos(a) * -1)))
            return tuple(np.array((-0.02, 0, 0.82)) + (r + 0.008) * d / np.linalg.norm(d))
        shine = sheet("shine", patch, 10, 1, M(("pale", "#ffffff")), closed=True)
        parts.append(facing(shine, (-0.3, -1, 0.5)))
    # its heap of snow
    for x, y, a, b, c in ((0, 0, 0.88, 0.84, 0.36), (0.42, -0.36, 0.42, 0.36, 0.26), (-0.42, 0.34, 0.44, 0.40, 0.30)):
        parts.append(blob("snow", (a, b, c), (x, y, 0.0), M(SNOW), around=11, rings=5))
    return done("candy_ball", parts, foot=0.10)


def base_wall_candy():
    sugar = (("sugar0", "#f4a5c0"), ("sugar1", "#ee94b4"), ("sugar2", "#f9b6cd"))
    parts = [box((3.76, 0.52, 1.16), (0, 0, 0.24), ("mortar", "#cf7796"))]
    for z, high, cuts in ((-0.10, 0.62, (-1.9, -1.27, 0.0, 1.27, 1.9)), (0.50, 0.42, (-1.9, -0.63, 0.63, 1.9))):
        for k, (a, b) in enumerate(zip(cuts, cuts[1:])):
            parts.append(soft((b - a - 0.02, 0.64 if z < 0.3 else 0.60, high - 0.02), ((a + b) / 2, 0, z + high / 2 - 0.01), sugar[(k + (z > 0.3)) % 3], 0.07))
    for k in range(3):  # a broad stone on top
        parts.append(soft((1.25, 0.72, 0.20), (-1.267 + 1.267 * k, 0, 0.90), sugar[2 - k % 2 * 2], 0.07))
    for x, w, y, seed in ((-1.15, 0.52, 0.02, 0), (0.95, 0.72, -0.04, 1)):  # snow that hangs over the edge a little
        def lump(u, v):
            a = TAU * u
            q = 1 + 0.12 * math.sin(3 * a + seed) + 0.08 * math.sin(5 * a)
            k, z = ((1.02, 0.86), (1.06, 0.99), (0.86, 1.06), (0.0, 1.09))[round(v * 3)]
            return (x + w * k * q * math.cos(a), y + 0.37 * k * min(1.06, q) * math.sin(a), z)
        parts.append(sheet("snow", lump, 16, 3, M(SNOW), closed=True))
    for x, y, a in ((-1.5, -0.32, 0.30), (0.35, -0.34, 0.42), (1.3, 0.32, 0.5), (-0.8, 0.33, 0.35)):
        parts.append(blob("drift", (a, 0.13, 0.15), (x, y, 0.0), M(SNOW), around=8, rings=4))
    return done("base_wall_candy", parts, foot=0.15)


if __name__ == "__main__":
    build({"pot": pot, "ring": ring, "cookie": cookie, "belt": belt, "belt_ramp": belt_ramp, "candy_tower": candy_tower, "jelly_cube": jelly_cube,
           "choc_wall": choc_wall, "candy_ball": candy_ball, "base_wall_candy": base_wall_candy})
