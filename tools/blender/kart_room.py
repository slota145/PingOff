"""The room of a giant child for the kart race (docs/references/kart_tracks.jpg, top right): assets/models/kart/world_room.glb and .json.
The painted road runs over the carpet and the wooden floor, climbs on piles of books to the bed, runs along the blanket and comes down again. A building block is
as big as a kart, the bear as big as a house. The shared kit and the names of the nodes: kart_road.py. Usage: tools/blender/build.sh kart_room.py"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kart_road import (C, EDGE, Cut, M, TAU, Track, World, blob, block_barrier, box, land, log, lump, mix, move, paint, raw, reset, rgb, ring, road, smooth, tube,  # noqa: E402
                       turn_at, turned)
from stadium_snow import Shade, look  # noqa: E402

RED, YELLOW, GREEN, BLUE, ORANGE, PINK = "#ee6158", "#ffcf4f", "#63bf62", "#4b9be6", "#ff9f48", "#f47f9c"
TOYS = (BLUE, PINK, YELLOW, GREEN, RED, ORANGE)
WOOD, WOOD_DARK = "#d9a068", "#a86c40"
CREAM = "#f6e4bd"
WALL, WALL_LOW, WHITE = "#a9d8ee", "#c6e6f3", "#ffffff"
WEST, EAST, NORTH, SOUTH, TALL = -152.0, 172.0, -152.0, 138.0, 165.0     # the walls and the ceiling
BED = (-96.0, 128.0, -148.0, -57.0)                                      # x from, to, z from, to
RUG = (34.0, 28.0, 104.0, 74.0)                                          # the carpet: middle, half sizes
TRAIN = (29.0, 22.0, 37.0, 21.0)

# the other worlds of the climate (kart_carpet.py, kart_desk.py) put their own track, walls and ground here before they use the toys
track = Track("room")
shade = Shade()


def ground(x, z):
    """How high the floor is there."""
    return 0.0


# --- small helpers: everything is built round (0, 0) with its front to Blender's -Y and then moved ---

def block(size, at, color, turn=0.0, bevel=0.16):
    """A wooden block with rounded edges: near and far version. size and at in Blender axes; at = the middle of its foot."""
    x, y, z = (s / 2 for s in size)
    b = min(bevel, x * 0.4, y * 0.4, z * 0.4)
    pts, faces = [], []
    c = rgb(color)
    ids = {}

    def v(sx, sy, sz, axis):
        key = (sx, sy, sz, axis)
        if key not in ids:
            ids[key] = len(pts)
            pts.append(tuple(s * (h - (0 if a == axis else b)) for a, (s, h) in enumerate(((sx, x), (sy, y), (sz, z)))))
        return ids[key]
    plain = 0
    for axis in range(3):
        for s in (-1, 1):
            q = []
            for p, r in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                k = [p, r]
                k.insert(axis, s)
                q.append(v(*k, axis))
            faces.append(q)
    plain = len(faces)
    for a in range(3):
        o = [k for k in range(3) if k != a]
        for s0 in (-1, 1):
            for s1 in (-1, 1):
                q = []
                for e, ax in ((-1, o[0]), (1, o[0]), (1, o[1]), (-1, o[1])):
                    k = [0, 0, 0]
                    k[a], k[o[0]], k[o[1]] = e, s0, s1
                    q.append(v(*k, ax))
                faces.append(q)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                faces.append([v(sx, sy, sz, k) for k in range(3)])
    verts, colors, out = [], [], []
    for i, f in enumerate(faces):
        n = np.cross(np.subtract(pts[f[1]], pts[f[0]]), np.subtract(pts[f[2]], pts[f[0]]))
        if np.dot(n, np.mean([pts[k] for k in f], 0)) < 0:
            f = f[::-1]
        base = len(verts)
        for k in f:
            p = pts[k]
            verts.append((p[0], p[2] + z, -p[1]))
            t = 0.78 + 0.22 * (p[2] + z) / (2 * z)
            colors.append(c * t if i < plain else mix(c * t, "#ffffff", 0.32))
        out.append(tuple(range(base, base + len(f))))
    near = raw(verts, out, colors, soft=False)
    near.name = "block"
    far = paint(box(size, (0, 0, z), C(color)))
    return [move([p], at[0], -at[1], turn, 1, at[2])[0] for p in (near, far)]


def solid(*args, **more):
    """Only the near version."""
    import bpy
    near, far = block(*args, **more)
    bpy.data.objects.remove(far)
    return near


class Toy:
    """Parts for near and for far away."""

    def __init__(self):
        self.near, self.far = [], []

    def block(self, *args, **more):
        a, b = block(*args, **more)
        self.near.append(a)
        self.far.append(b)
        return self

    def add(self, parts, far=None):
        parts = parts if isinstance(parts, list) else [parts]
        self.near += parts
        self.far += far if far is not None else [twin(p) for p in parts]
        return self

    def put(self, world, x, z, turn=0.0, size=1.0, y=None, s=None, name="toy", r=0.0):
        """Stands it on the floor. r: the size of the soft shadow below it."""
        move(self.near + self.far, x, z, turn, size, ground(x, z) if y is None else y)
        world.add(self.near, s if s is not None else track.near(x, z)[0], name, coarse=self.far)
        if r:
            shade.add(x, z, r * size, 0.6)


def twin(p):
    import bpy
    o = bpy.data.objects.new(p.name, p.data.copy())
    bpy.context.collection.objects.link(o)
    return o


def prism(points, deep, at, color, turn=0.0, light=0.0):
    """A shape of (x, z) points against the clock, deep metres thick: roofs, arches. at = its foot in Blender axes."""
    c = rgb(color)
    verts, faces, colors = [], [], []
    n = len(points)
    high = max(p[1] for p in points)
    for i, (a, b) in enumerate(zip(points, points[1:] + points[:1])):
        k = len(verts)
        for (x, z), y in ((a, -deep / 2), (b, -deep / 2), (b, deep / 2), (a, deep / 2)):
            verts.append((x, z, -y))
            colors.append(mix(c * (0.78 + 0.22 * z / high), "#ffffff", light))
        faces.append((k + 3, k + 2, k + 1, k))
    from mathutils.geometry import tessellate_polygon
    tris = tessellate_polygon([[(x, z, 0) for x, z in points]])
    for y, flip in ((-deep / 2, 1), (deep / 2, 0)):
        k = len(verts)
        verts += [(x, z, -y) for x, z in points]
        colors += [c * (0.80 + 0.22 * z / high) for x, z in points]
        for t in tris:
            a, b, d = (points[i] for i in t)
            turn_ = (b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0]) > 0
            faces.append(tuple(k + i for i in (t if turn_ == bool(flip) else t[::-1])))
    from kart_road import outward
    return move([outward(raw(verts, faces, colors, soft=False))], at[0], -at[1], turn, 1, at[2])


def arch(wide, high, deep, at, color, turn=0.0, hole=0.58, n=7):
    r = wide * hole / 2
    pts = [(-wide / 2, 0), (-r, 0)] + [(-r * math.cos(math.pi * t), min(high * 0.72, r) * math.sin(math.pi * t) + 0.001) for t in np.linspace(0, 1, n)[1:-1]] + [(r, 0), (wide / 2, 0), (wide / 2, high), (-wide / 2, high)]
    return prism(pts, deep, at, color, turn)


def roof(wide, high, deep, at, color, turn=0.0):
    return prism([(-wide / 2, 0), (wide / 2, 0), (0, high)], deep, at, color, turn)


def fish(size, color, at, eye="#3a3f58"):
    """A little flat fish on a surface that looks to -Y."""
    x0, y0, z0 = at
    pts = [(math.cos(a) * 0.62, math.sin(a) * 0.36) for a in np.linspace(0.35, TAU - 0.35, 11)] + [(0.95, -0.36), (0.95, 0.36)]
    body = raw([(x0, z0, -y0)] + [(x0 + x * size, z0 + z * size, -y0) for x, z in pts], [(0, i + 1, (i + 1) % 13 + 1) for i in range(13)], [color] * 14)
    e = raw([(x0 - 0.33 * size + 0.08 * size * math.cos(a), z0 + 0.08 * size + 0.08 * size * math.sin(a), -y0 + 0.02) for a in np.linspace(0, TAU, 6, endpoint=False)], [tuple(range(6))], [eye] * 6)
    return [body, e]


# --- the toys ---

def castle(world, x, z, turn, size=1.0, kind=0):
    """Gates and towers of building blocks."""
    t = Toy()
    a = 3.0
    if kind == 0:  # the double tower of the picture
        for k, c in ((-1, YELLOW), (1, BLUE)):
            t.block((a, a, a), (k * a * 0.95, 0, 0), c)
            t.block((a * 0.8, a, a * 1.3), (k * a * 0.95 + 8.6, 0, 0), (ORANGE, YELLOW)[k > 0])
        t.add(arch(a * 3.1, a * 1.15, a, (0, 0, a), RED)).add(arch(a * 2.4, a * 1.1, a, (0, 0, a * 2.15), GREEN)).add(roof(a * 2.5, a * 1.15, a, (0, 0, a * 3.25), RED))
        t.block((a * 3.2, a, a * 0.6), (8.6, 0, a * 1.3), YELLOW)
        t.add(arch(a * 1.5, a * 1.7, a, (7.4, 0, a * 1.9), GREEN)).block((a * 1.3, a, a * 1.7), (11.4, 0, a * 1.9), BLUE)
        t.add(roof(a * 1.6, a * 1.6, a, (7.4, 0, a * 3.6), RED)).add(arch(a * 1.5, a * 1.4, a, (11.4, 0, a * 3.6), YELLOW)).add(roof(a * 1.6, a * 1.4, a, (11.4, 0, a * 5.0), PINK))
    elif kind == 1:  # a gate with two round towers
        for k in (-1, 1):
            t.add([paint(turned([(1.7, 0), (1.7, 7.5), (1.62, 7.6)], C(BLUE if k < 0 else GREEN), 12), tint=lambda p, n, c: c * (0.8 + 0.2 * p.z / 7.5)),
                   paint(turned([(2.1, 7.5), (2.1, 8.4), (1.9, 8.5)], C(YELLOW), 12)), paint(turned([(2.2, 8.4), (0.03, 12.4)], C(RED), 12))])
            move(t.near[-3:] + t.far[-3:], k * 5.4, 0)
        t.block((8.0, 2.6, 2.2), (0, 0, 5.2), ORANGE).add(arch(7.4, 5.2, 2.6, (0, 0, 0), YELLOW, hole=0.66))
        for k in (-1, 0, 1):
            t.block((1.7, 2.6, 1.7), (k * 2.9, 0, 7.4), PINK if k else BLUE)
    else:  # a flight of steps with a tower
        for k in range(4):
            for j in range(k + 1):
                t.block((a, a, a), (k * (a + 0.1) - 4.5, 0.1 * (j % 2), j * a), TOYS[(k * 2 + j * 3) % 6], turn=0.06 * math.sin(k * 3 + j * 5))
        t.add(roof(a * 1.1, a * 1.1, a, (3 * (a + 0.1) - 4.5, 0, 4 * a), RED))
    t.put(world, x, z, turn, size, name="castle")
    for u in (-4, 0, 4, 9):
        shade.add(*turn_at(x, z, turn, u * size * (1 if kind == 0 else 0.7), 0), 3.4 * size, 0.6)


def cube(world, x, z, turn, size, color, panel, mark):
    """A picture block with a fish on its sides."""
    t = Toy()
    t.block((3, 3, 3), (0, 0, 0), color, bevel=0.22)
    for k in range(4):
        own = [raw([(-1.05, 0.45, 1.53), (1.05, 0.45, 1.53), (1.05, 2.55, 1.53), (-1.05, 2.55, 1.53)], [(0, 1, 2, 3)], [panel] * 4)] + fish(0.95, mark, (-0.1, -1.56, 1.5))
        t.add(move(own, 0, 0, k * math.pi / 2), [])
    t.put(world, x, z, turn, size, r=2.6)


def bear_parts(rough=False):
    """The teddy bear, sitting, 10 m tall. rough: for far away."""
    fur, pale, dark = "#c98a50", "#f0cf9c", "#4a3128"
    a, r = (7, 5) if rough else (13, 8)

    def soft(size, at, c=fur, rot=(0, 0, 0), around=a, rings=r):
        return paint(blob("bear", size, at, M(C(c)), rot=rot, around=around, rings=rings), tint=lambda p, n, q: q * (0.84 + 0.16 * smooth(-0.9, 0.6, n.z)))
    parts = [soft((2.75, 2.35, 3.0), (0, 0.3, 2.9)), soft((2.45, 2.2, 2.15), (0, -0.2, 7.2))]
    parts.append(soft((1.95, 0.7, 2.1), (0, -1.72, 2.9), pale))
    parts.append(soft((1.05, 0.8, 0.82), (0, -2.15, 6.65), pale))
    for s in (-1, 1):
        parts.append(soft((0.85, 0.5, 0.85), (s * 1.95, 0.1, 9.0), around=max(6, a - 4), rings=max(4, r - 3)))
        parts.append(soft((0.95, 1.05, 2.0), (s * 2.75, -0.75, 3.9), rot=(-0.55, s * -0.42, 0), around=max(6, a - 4)))
        parts.append(soft((1.15, 2.1, 1.15), (s * 2.0, -2.2, 1.12), rot=(0, 0, s * 0.35), around=max(6, a - 4)))
        parts.append(soft((1.18, 0.75, 1.25), (s * 2.65, -4.0, 1.25), around=max(6, a - 4)))
        if rough:
            continue
        parts.append(soft((0.52, 0.2, 0.52), (s * 1.95, -0.33, 9.0), pale, around=10, rings=6))
        parts.append(soft((0.82, 0.16, 0.86), (s * 2.7, -4.66, 1.28), pale, around=12, rings=5))
        parts.append(paint(blob("eye", (0.27, 0.16, 0.32), (s * 0.88, -2.17, 7.55), M(C(dark)), around=9, rings=6)))
        parts.append(paint(blob("shine", (0.09, 0.05, 0.10), (s * 0.88 - 0.08, -2.32, 7.67), M(C("#ffffff")), around=6, rings=4), shade=0))
        parts.append(soft((0.4, 0.12, 0.26), (s * 1.42, -1.97, 6.85), "#f2a58c", around=9, rings=5))
    parts.append(paint(blob("nose", (0.42, 0.26, 0.30), (0, -2.9, 6.98), M(C(dark)), around=9, rings=5)))
    if not rough:
        parts.append(paint(tube("mouth", [(0.42 * k, -2.93 + 0.12 * abs(k), 6.38 - 0.18 * (1 - (abs(k) * 2 - 1) ** 2)) for k in (-1, -0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75, 1)], 0.055, M(C(dark)), around=4, steps=1)))
        parts.append(paint(tube("scarf", [(1.75 * math.cos(q), -0.05 + 1.65 * math.sin(q), 5.35) for q in np.linspace(0, TAU, 14, endpoint=False)], 0.42, M(C(BLUE)), around=6, steps=1, closed=True)))
        for s in (-1, 1):
            parts.append(paint(blob("bow", (0.75, 0.3, 0.5), (s * 0.7, -1.95, 5.25), M(C("#3d86d6")), rot=(0, s * 0.35, 0), around=8, rings=6)))
        parts.append(paint(blob("knot", (0.3, 0.3, 0.32), (0, -2.05, 5.25), M(C(YELLOW)), around=7, rings=5)))
    return parts


def rings(world, x, z, size):
    """The pyramid of coloured rings."""
    t = Toy()
    y = 0.0
    for r, c in ((3.0, RED), (2.6, ORANGE), (2.2, YELLOW), (1.8, GREEN), (1.4, BLUE)):
        t.add(paint(turned([(r * 0.7, y), (r, y + 0.35), (r, y + 0.85), (r * 0.7, y + 1.2)], C(c), 14)), [paint(turned([(r * 0.8, y), (r, y + 0.6), (r * 0.7, y + 1.2)], C(c), 7))])
        y += 1.2
    t.add(paint(blob("knob", (0.95, 0.95, 0.95), (0, 0, y + 0.6), M(C(PINK)), around=10, rings=7)))
    t.put(world, x, z, 0, size, r=3.6)


def ball(world, x, z, r):
    """A big ball with stripes and a star."""
    colors = (RED, "#ffffff", BLUE, "#ffffff", YELLOW, "#ffffff")
    verts, faces, paints = [], [], []
    n, m = 18, 9
    for i in range(n):
        for j in range(m):
            k = len(verts)
            c = rgb(colors[i // 3]) if 0 < j < m - 1 else rgb(ORANGE)
            for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                u, v = TAU * a / n, math.pi * (b / m - 0.5)
                verts.append((r * math.cos(u) * math.cos(v), r * math.sin(v), r * math.sin(u) * math.cos(v)))
                paints.append(c * (0.75 + 0.25 * smooth(-1, 0.6, math.sin(v))))
            faces.append((k + 3, k + 2, k + 1, k))
    from mathutils import Matrix
    part = raw(verts, faces, paints)
    part.data.transform(Matrix.Rotation(0.5, 4, "X") @ Matrix.Rotation(0.4, 4, "Y"))
    t = Toy()
    t.add(part)
    t.put(world, x, z, 0, 1, r + ground(x, z), r=r * 0.95)


def pencil(a, b, r, color):
    """From its flat end a to its tip b (Blender axes)."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    long = np.linalg.norm(b - a)
    pt = lambda t: tuple(a + d * t)  # noqa: E731
    out = [paint(tube("pencil", [pt(0), pt(long * 0.06)], r, M(C(PINK)), around=6, steps=1)), paint(tube("pencil", [pt(long * 0.06), pt(long * 0.11)], r * 1.04, M(C("#d9dde6")), around=6, steps=1)),
           paint(tube("pencil", [pt(long * 0.11), pt(long * 0.86)], r, M(C(color)), around=6, steps=1)), paint(tube("pencil", [pt(long * 0.86), pt(long * 0.965)], [r, r * 0.28], M(C("#f3d3a2")), around=6, steps=1)),
           paint(tube("pencil", [pt(long * 0.96), pt(long)], [r * 0.30, 0.02], M(C(color)), around=6, steps=1))]
    return out


def plush_penguin(world, x, z, turn, size):
    t = Toy()
    navy, white = "#3f4a78", "#ffffff"
    for rough in (False, True):
        a, r = (6, 4) if rough else (12, 8)
        own = [paint(blob("body", (2.3, 2.0, 2.7), (0, 0, 2.6), M(C(navy)), around=a, rings=r)), paint(blob("head", (1.9, 1.75, 1.7), (0, -0.1, 5.8), M(C(navy)), around=a, rings=r)),
               paint(blob("belly", (1.75, 0.8, 2.1), (0, -1.45, 2.4), M(C(white)), around=a, rings=r)), paint(blob("face", (1.4, 0.7, 1.1), (0, -1.3, 5.65), M(C(white)), around=a, rings=r)),
               paint(blob("beak", (0.5, 0.7, 0.34), (0, -2.1, 5.35), M(C(ORANGE)), around=max(6, a - 5), rings=5))]
        for s in (-1, 1):
            own.append(paint(blob("wing", (0.5, 0.9, 1.7), (s * 2.35, -0.1, 3.0), M(C(navy)), rot=(0, -s * 0.45, 0), around=max(6, a - 5), rings=6)))
            own.append(paint(blob("foot", (0.9, 1.2, 0.4), (s * 1.0, -1.6, 0.3), M(C(ORANGE)), around=max(6, a - 5), rings=4)))
            if not rough:
                own.append(paint(blob("eye", (0.2, 0.12, 0.26), (s * 0.62, -1.92, 6.0), M(C("#2b2b3c")), around=7, rings=5)))
                own.append(paint(blob("blush", (0.28, 0.08, 0.18), (s * 0.95, -1.82, 5.4), M(C("#ffb0b8")), around=7, rings=4)))
        if not rough:
            own.append(paint(tube("scarf", [(1.6 * math.cos(q), 1.5 * math.sin(q) - 0.1, 4.5) for q in np.linspace(0, TAU, 12, endpoint=False)], 0.38, M(C(RED)), around=6, steps=1, closed=True)))
        (t.far if rough else t.near).extend(own)
    t.put(world, x, z, turn, size, r=3.4)


def drawers(world, x, z, turn, size=1.0):
    """The white shelf with coloured boxes, a globe on it."""
    t = Toy()
    t.block((27, 9, 27), (0, 0, 0), WOOD, bevel=0.5)
    for i, c in enumerate((GREEN, YELLOW, RED, BLUE)):
        u, h = (-6.4, 6.4)[i % 2], (14.3, 2.0)[i // 2]
        t.block((11.6, 1.6, 10.6), (u, -4.4, h), c, bevel=0.4)
        t.add(paint(box((3.4, 0.5, 0.7), (u, -5.5, h + 8.2), C("#7a5238"))), [])
    globe = [paint(turned([(3.0, 27), (2.6, 27.7), (0.5, 28.3), (0.45, 29.5)], C(WOOD_DARK), 10)), paint(tube("bow", [(0.0 + 6.4 * math.cos(q), 0, 35.4 + 6.4 * math.sin(q)) for q in np.linspace(-1.6, 1.4, 9)], 0.35, M(C(WOOD_DARK)), around=5, steps=1, up=(0, 1, 0)))]
    globe.append(paint(blob("globe", (5.7, 5.7, 5.7), (0, 0, 35.4), M(C("#58b4e4")), around=18, rings=11), tint=lambda p, n, c: mix(c, "#7cc96b", smooth(0.05, 0.25, math.sin(p.x * 0.75 + 1) * math.sin(p.z * 0.8 + 0.5) + 0.35 * math.sin(p.y * 1.3 + p.x)))))
    t.add(globe)
    for k, (u, c) in enumerate(((-10, RED), (-7.6, BLUE), (-5.6, YELLOW))):
        t.block((1.9, 6, 8 + k), (u, 0, 27), c)
    t.put(world, x, z, turn, size)
    for u in (-10, 0, 10):
        shade.add(*turn_at(x, z, turn, u * size, 0), 9 * size, 0.6)


def bookcase(world, x, z, turn):
    t = Toy()
    w, h, d = 46, 62, 13
    for s in (-1, 1):
        t.block((2, d, h), (s * (w / 2 - 1), 0, 0), WOOD)
    t.add(paint(box((w - 2, 0.8, h - 2), (0, d / 2 - 1, h / 2), C(WOOD_DARK))))
    rnd = random.Random(4)
    for k in range(4):
        y = 2 + k * 19.2
        t.block((w - 2, d, 1.8), (0, 0, y), WOOD)
        if k == 3:
            break
        u = -w / 2 + 3
        while u < w / 2 - 5:
            wide = rnd.uniform(1.7, 3.2)
            if rnd.random() < 0.16:
                u += 5
                continue
            tall = rnd.uniform(11, 15.5)
            t.add(paint(box((wide * 0.94, 8.5, tall), (u + wide / 2, -0.5, y + 1.8 + tall / 2), C(rnd.choice((RED, BLUE, GREEN, YELLOW, "#8f77d6", "#e8a06a", "#5fb8b8"))))))
            u += wide
    t.put(world, x, z, turn, 1.0)


def nightstand(world, x, z, turn):
    t = Toy()
    t.block((24, 20, 26), (0, 0, 0), WOOD, bevel=0.5)
    for k in range(2):
        t.block((20, 1.2, 10), (0, -10.2, 2.5 + 11.6 * k), "#e6b57e", bevel=0.4)
        t.add(paint(blob("knob", (1.1, 1.0, 1.1), (0, -11.4, 7.5 + 11.6 * k), M(C(WOOD_DARK)), around=8, rings=5)))
    t.add([paint(turned([(3.4, 26), (3.0, 27), (1.4, 28), (4.2, 32), (4.3, 34), (1.3, 38), (0.7, 39), (0.7, 41)], C("#ef8f8c"), 14))])
    t.near.append(paint(turned([(8.2, 39.5), (5.2, 51)], C("#fff0c2"), 16, both=True), "glow", lambda p, n, c: mix("#ffe0a0", "#fff8e0", smooth(39, 50, p.z))))
    t.put(world, x, z, turn, 1.0)
    shade.add(x, z, 17, 0.6)


# --- the train ---

def oval(t):
    cx, cz, a, b = TRAIN
    q = TAU * t
    r = (abs(math.cos(q)) ** 2.6 + abs(math.sin(q)) ** 2.6) ** (-1 / 2.6)
    return cx + a * r * math.cos(q), cz + b * r * math.sin(q)


def rails(world):
    n = 150
    pts = [oval(k / n) for k in range(n)]
    long = [0.0]
    for a, b in zip(pts, pts[1:] + pts[:1]):
        long.append(long[-1] + math.dist(a, b))
    even = [oval(np.interp(long[-1] * k / 84, long, np.arange(n + 1) / n)) for k in range(84)]
    parts = []
    for k, p in enumerate(even):
        q = even[(k + 1) % 84]
        yaw = math.atan2(q[0] - p[0], q[1] - p[1])
        parts += move([paint(box((4.6, 0.75, 0.3), (0, 0, 0.17), C("#b07a4a")))], *p, yaw)
    for off in (-1.35, 1.35):
        way = []
        for k, p in enumerate(even):
            q, o = even[(k + 1) % 84], even[k - 1]
            d = np.array((q[0] - o[0], q[1] - o[1])) / math.dist(q, o)
            way.append((p[0] - d[1] * off, -(p[1] + d[0] * off), 0.44))
        parts.append(paint(tube("rail", way, 0.16, M(C("#8d6a52")), around=4, steps=1, closed=True)))
    for p in parts:
        p.name = "rail"
    world.add(parts, None, "rails", ("nothing",))
    return [[round(x, 2), 0.0, round(z, 2)] for x, z in even]


def wheels(at, r, c, hub="#ffcf4f"):
    out = []
    for x in (-1.5, 1.5):
        for y in at:
            out.append(paint(tube("wheel", [(x - 0.22, y, r + 0.55), (x + 0.22, y, r + 0.55)], r, M(C(c)), around=12, steps=1)))
            s = 1 if x > 0 else -1
            for q, rr, cc in ((0.23, r, c), (0.26, r * 0.45, hub)):
                disc = [(x + s * q, y + rr * math.cos(b), r + 0.55 + rr * math.sin(b)) for b in np.linspace(0, TAU, 12, endpoint=False)]
                out.append(raw([(p[0], p[2], -p[1]) for p in disc], [tuple(range(12)) if s < 0 else tuple(range(11, -1, -1))], [rgb(cc) * 0.95] * 12, soft=False))
    return out


def engine():
    parts = wheels((-1.9, 0.2), 0.8, RED) + wheels((2.4,), 1.05, RED)
    parts += [solid((3.0, 7.0, 0.6), (0, 0.2, 1.3), GREEN), solid((3.0, 2.6, 3.0), (0, 2.3, 1.9), GREEN), solid((3.7, 3.4, 0.6), (0, 2.3, 4.9), RED)]
    parts.append(paint(tube("boiler", [(0, 1.2, 3.1), (0, -2.9, 3.1)], 1.28, M(C(BLUE)), around=14, steps=1)))
    for y, r, c in ((-2.95, 1.38, YELLOW), (-0.9, 1.33, YELLOW)):
        parts.append(paint(tube("hoop", [(0, y + 0.18, 3.1), (0, y - 0.18, 3.1)], r, M(C(c)), around=14, steps=1)))
    parts.append(raw([(1.3 * math.cos(a), 3.1 + 1.3 * math.sin(a), 3.12) for a in np.linspace(0, TAU, 14, endpoint=False)], [tuple(range(14))], [YELLOW] * 14))
    parts.append(paint(turned([(0.42, 4.2), (0.42, 5.2), (0.75, 5.9), (0.6, 6.0)], C(BLUE), 10)))
    move(parts[-1:], 0, 1.9)
    parts.append(paint(blob("dome", (0.6, 0.6, 0.65), (0, -0.2, 4.4), M(C(RED)), around=9, rings=6)))
    parts.append(paint(blob("lamp", (0.4, 0.3, 0.4), (0, -3.2, 3.2), M(C("#fff4c4")), around=8, rings=5), shade=0))
    for s in (-1, 1):  # windows
        parts.append(raw([(s * 1.53, 3.0, -1.5), (s * 1.53, 3.0, -3.1), (s * 1.53, 4.5, -3.1), (s * 1.53, 4.5, -1.5)], [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], ["#fff0b8"] * 4))
    parts.append(prism([(-1.6, 0), (1.6, 0), (1.1, 1.1), (-1.1, 1.1)], 0.9, (0, -3.7, 0.5), RED)[0])
    return parts


def wagon(color, roof_):
    parts = wheels((-1.9, 1.9), 0.75, RED)
    parts += [solid((3.0, 6.2, 0.6), (0, 0, 1.2), roof_), solid((2.9, 5.8, 2.9), (0, 0, 1.8), color), solid((3.5, 6.4, 0.6), (0, 0, 4.7), roof_)]
    for s in (-1, 1):
        for y in (-1.8, 0, 1.8):
            parts.append(raw([(s * 1.48, 2.9, y - 0.6), (s * 1.48, 2.9, y + 0.6), (s * 1.48, 4.2, y + 0.6), (s * 1.48, 4.2, y - 0.6)], [(3, 2, 1, 0) if s > 0 else (0, 1, 2, 3)], ["#fff0b8"] * 4))
    parts.append(paint(log((0, -3.0, 1.4), (0, -3.9, 1.4), 0.2, C("#6b5a56"), 5)))
    return parts


# --- the bed ---

def bed_top(x, z, gap, level):
    y = level + 0.55 * smooth(1.5, 12, gap) * lump(x * 0.13 + z * 0.10, 2.0) + 1.0 * smooth(3, 25, gap)
    return max(y, 4.0)


def on_bed(x, z):
    return BED[0] < x < BED[1] and BED[2] < z < BED[3]


def star(x, z, r, turn):
    return [(x + r * k * math.cos(turn + TAU * i / 10), z + r * k * math.sin(turn + TAU * i / 10)) for i, k in ((i, 1.0 if i % 2 == 0 else 0.5) for i in range(10))]


def bed(world):
    rnd = random.Random(6)
    x0, x1, z0, z1 = BED
    stars, tries = [], 0
    while len(stars) < 46 and tries < 4000:
        tries += 1
        x, z, r = rnd.uniform(x0 + 6, x1 - 34), rnd.uniform(z0 + 6, z1 - 5), rnd.uniform(2.4, 4.0)
        if track.gap(x, z) > r + 1.0 and all(math.hypot(x - a, z - b) > r + q + 3.5 for a, b, q, _, _ in stars):
            stars.append((x, z, r, rnd.uniform(0, 6), rnd.choice(("#ffd95e", "#ff9fb8", "#ffffff", "#ffd95e", "#8fe0c0"))))
    shapes = [(x, z, r, star(x, z, r, t), c) for x, z, r, t, c in stars]

    def colour(x, z, gap, y, n, mx, mz):
        c = rgb("#6fbfe0")
        for sx, sz, r, pts, sc in shapes:
            if math.hypot(mx - sx, mz - sz) < r and _in(mx, mz, pts):
                c = rgb(sc)
        if mx > x1 - 32:
            c = rgb("#fff6ea") if mx > x1 - 28 else rgb("#4f9fd0")
        c = mix(c * (0.72 + 0.28 * smooth(0.0, 5.0, gap)), "#3f7fc0", 0.35 * smooth(0.01, 0.12, 1 - n[1]))
        return mix(c, "#4478b4", 0.55 * soft.at(x, z))
    pillows = [(104, -116, 20, 0.12, "#ffffff"), (103, -80, 14, -0.1, "#ffffff"), (0, -119, 7.0, 0.5, "#ff9fb8"), (-62, -112, 8, -0.4, "#ffd95e")]
    soft = Shade()
    for x, z, r, t, _ in pillows:
        soft.add(x, z, r * 1.05, 0.7)
    for x, z, r in ((-70, -128, 7), (-20, -132, 7), (36, -132, 8)):
        soft.add(x, z, r, 0.8)
    edge = ring([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], 5.0)
    land(world, bed_top, colour, (x0 - 1, x1 + 1, z0 - 1, z1 + 1), [edge] + [s[3] for s in shapes], cuts=[[(x1 - q, z0), (x1 - q, z1)] for q in (28, 32)], inside=on_bed,
         spacing=lambda x, z, g: min(14, 4 + 0.35 * g), sharp=True, seed=4)

    # the sides of the blanket hang down to the floor
    verts, faces, colors, parts = [], [], [], []
    line = [(x1 - (x1 - x0) * k / 74, z1) for k in range(75)]
    rows = [(0.0, 1.0, 0.0), (0.9, 0.93, 0.05), (1.5, 0.80, 0.12), (1.9, 0.35, 0.35), (2.2, 0.0, 0.45)]
    gaps, _, levels = track.gaps(line)
    for (x, z), g, lv in zip(line, gaps, levels):
        top = bed_top(x, z, max(0, g - EDGE), lv)
        fold = math.sin(x * 0.55) * 0.5
        for out, h, dark in rows:
            verts.append((x, 0.5 * (1 - h) + top * h, z + out + fold * (1 - h) * 0.9))
            colors.append(mix(mix("#6fbfe0", "#3c7cba", dark * 0.8), "#a8e0f2", 0.25 * max(0, math.cos(x * 0.55)) * (1 - h)))
    for i in range(len(line) - 1):
        if min(gaps[i], gaps[i + 1]) < -0.4:
            continue
        faces += [(i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5) for j in range(4)]
    for k in range(world.pieces):  # each part of it to its own piece of the lap
        mine = [f for f in faces if world.piece(track.near(verts[f[0]][0], verts[f[0]][2])[0]) == k]
        if mine:
            part = raw(verts, mine, colors)
            if part.data.polygons[0].normal.z < 0:
                part.data.flip_normals()
            import bmesh
            bm = bmesh.new()
            bm.from_mesh(part.data)
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
            bm.to_mesh(part.data)
            bm.free()
            parts.append((part, (k + 0.5) * track.n / world.pieces))
    for part, s in parts:
        world.add(part, s, "blanket")
    # head and foot of the bed
    for x, high, s in ((x1 + 3.0, 46.0, 250), (x0 - 3.0, 24.0, 400)):
        t = Toy()
        long, m = z1 - z0 + 6, 10
        pts = [(-long / 2, 0), (long / 2, 0)] + [(long / 2 * math.cos(math.pi * k / m), high * 0.72 + high * 0.28 * math.sin(math.pi * k / m)) for k in range(m + 1)]
        t.add(prism(pts, 4.0, (0, 0, 0), WOOD, math.pi / 2))
        inner = [(p[0] * 0.86, 3 + (p[1] - 3) * 0.90) for p in pts]
        t.add(prism(inner, 4.6, (0, 0, 0), "#c58a55", math.pi / 2))
        for k in (-1, 1):
            t.add([paint(p) for p in [turned([(3.2, 0), (3.2, high * 0.78), (2.4, high * 0.8)], C(WOOD_DARK), 10)]] + [paint(blob("knob", (4, 4, 4), (0, 0, high * 0.8 + 3), M(C(WOOD)), around=10, rings=7))])
            move(t.near[-2:] + t.far[-2:], 0, k * long / 2)
        t.put(world, x, (z0 + z1) / 2, 0, 1, s=s)
    for x, z, r, turn, own in pillows:
        y = bed_top(x, z, track.gap(x, z), track.level(x, z))
        verts, faces, colors = [], [], []
        n = 12 if r > 10 else 9
        for side in (1, -1):
            base = len(verts)
            for i in range(n + 1):
                for j in range(n + 1):
                    u, v = i / n * 2 - 1, j / n * 2 - 1
                    puff = ((1 - u ** 4) * (1 - v ** 4)) ** 0.5
                    pinch = 1 - 0.10 * (1 - abs(v) ** 2) * abs(u) ** 3 - 0.10 * (1 - abs(u) ** 2) * abs(v) ** 3
                    verts.append((u * r * 0.72 * pinch, side * puff * r * 0.26, v * r * pinch))
                    colors.append(mix(own, mix(own, "#8f96c8", 0.45), 0.65 * (1 - puff) + (0.3 if side < 0 else 0)))
            for i in range(n):
                for j in range(n):
                    q = (base + i * (n + 1) + j, base + i * (n + 1) + j + 1, base + (i + 1) * (n + 1) + j + 1, base + (i + 1) * (n + 1) + j)
                    faces.append(q if side > 0 else q[::-1])
        part = raw(verts, faces, colors)
        from mathutils import Matrix
        part.data.transform(Matrix.Rotation(-0.22, 4, "Y"))
        world.add(move([part], x, z, turn, 1, y + r * 0.24), track.near(x, z)[0], "pillow")
    # friends on the blanket
    x, z = -20, -133
    t = Toy()
    t.near, t.far = bear_parts(), bear_parts(True)
    t.put(world, x, z, 0.1, 1.15, bed_top(x, z, 20, track.level(x, z)) - 0.6)
    for x, z, c, h in ((-70, -128, "#ffb3c8", 0), (38, -133, "#fff2dc", 1)):
        bunny(world, x, z, 0.35 if x < 0 else -0.3, c, bed_top(x, z, 20, track.level(x, z)) - 0.5)


def _in(x, z, pts):
    inside = False
    for (a, b), (c, d) in zip(pts, pts[1:] + pts[:1]):
        if (b > z) != (d > z) and x < (c - a) * (z - b) / (d - b) + a:
            inside = not inside
    return inside


def bunny(world, x, z, turn, color, y):
    t = Toy()
    for rough in (False, True):
        a, r = (6, 4) if rough else (11, 7)
        own = []

        def soft(size, at, c=color, rot=(0, 0, 0)):
            own.append(paint(blob("bunny", size, at, M(C(c)), rot=rot, around=a, rings=r)))
        soft((2.2, 1.9, 2.5), (0, 0, 2.3))
        soft((1.8, 1.65, 1.6), (0, -0.2, 5.6))
        for s in (-1, 1):
            soft((0.55, 0.35, 1.9), (s * 0.85, 0.1, 8.3), rot=(0, s * 0.18, 0))
            soft((0.8, 1.5, 0.75), (s * 1.3, -1.9, 0.75))
            soft((0.55, 0.6, 1.3), (s * 2.0, -0.7, 3.2), rot=(-0.4, -s * 0.4, 0))
            if not rough:
                soft((0.3, 0.14, 1.4), (s * 0.85, -0.2, 8.3), "#ff9fb8", (0, s * 0.18, 0))
                soft((0.18, 0.1, 0.24), (s * 0.65, -1.72, 5.9), "#3a3040")
        soft((0.24, 0.16, 0.17), (0, -1.87, 5.5), "#ff7f9f")
        soft((1.3, 0.5, 1.5), (0, -1.55, 2.2), "#ffffff")
        (t.far if rough else t.near).extend(own)
    t.put(world, x, z, turn, 1.25, y)


# --- the floor ---

def floor(world):
    cx, cz, a, b = RUG
    outer = ring([(cx - a, cz - b), (cx + a, cz - b), (cx + a, cz + b), (cx - a, cz + b)], 8.0)
    inner = ring([(cx - a + 5, cz - b + 5), (cx + a - 5, cz - b + 5), (cx + a - 5, cz + b - 5), (cx - a + 5, cz + b - 5)], 8.0)
    rnd = random.Random(12)
    spots, tries = [], 0
    while len(spots) < 34 and tries < 5000:
        tries += 1
        r = rnd.uniform(5.5, 11)
        x, z = rnd.uniform(cx - a + 6 + r, cx + a - 6 - r), rnd.uniform(cz - b + 6 + r, cz + b - 6 - r)
        if all(math.hypot(x - q[0], z - q[1]) > r + q[2] + 1.5 for q in spots):
            petals, f = rnd.choice((4, 5, 6)), rnd.uniform(0, 6)
            spots.append((x, z, r, rnd.choice(("#ffb28f", "#ffe08a", "#f7a3b5", "#a9dcf0", "#ffd0a0")),
                          [(x + r * (0.82 + 0.18 * math.cos(petals * q + f)) * math.cos(q), z + r * (0.82 + 0.18 * math.cos(petals * q + f)) * math.sin(q)) for q in np.linspace(0, TAU, 20, endpoint=False)]))
    wide = 7.5
    cuts = [[(WEST + 2, z), (EAST - 2, z)] for z in np.arange(NORTH + 4, SOUTH - 2, wide)]
    cuts = [[(p, q[0][1]) for p in np.linspace(q[0][0], q[1][0], 16)] for q in cuts]
    # planks only outside of the carpet
    clean = []
    for line in cuts:
        z = line[0][1]
        if cz - b < z < cz + b:
            clean += [[p for p in line if p[0] < cx - a - 1] + [(cx - a, z)], [(cx + a, z)] + [p for p in line if p[0] > cx + a + 1]]
        else:
            clean.append(line)
    clean = [c for c in clean if len(c) > 1]

    def colour(x, z, gap, y, n, mx, mz):
        dark = 0.45 * (1 - smooth(0.2, 2.6, gap)) + 0.75 * shade.at(x, z)
        if abs(mx - cx) < a and abs(mz - cz) < b:
            c = rgb("#8fd6bd")
            if abs(mx - cx) > a - 5 or abs(mz - cz) > b - 5:
                c = rgb("#4fb3a8")
            for q in spots:
                if math.hypot(mx - q[0], mz - q[1]) < q[2] and _in(mx, mz, q[4]):
                    c = rgb(q[3])
        else:
            k = int((mz - NORTH - 4) // wide)
            c = mix("#e3ab72", "#c98c56", 0.5 + 0.5 * math.sin(k * 2.4) * math.sin(k * 1.1 + 1))
            c = c * (0.94 + 0.10 * math.sin(x * 0.12 + k * 2))
        c = mix(c, "#7a4a4a", 0.55 * dark)
        return c
    land(world, lambda x, z, g, lv: 0.0, colour, (WEST, EAST, NORTH, SOUTH), [outer, inner] + [q[4] for q in spots], cuts=clean, sharp=True,
         inside=lambda x, z: not (BED[0] + 3 < x < BED[1] - 3 and BED[2] < z < BED[3] - 4), spacing=lambda x, z, g: min(30.0, max(4.0, 3.0 + 0.6 * g)))


# --- the walls ---

def walls(tones=("#cdeaf5", "#a4d3ec", "#86b9dc"), window=178, evening=False):
    """tones: the colour of the walls below, above and in the corners; window: where it is in the east wall."""
    parts = []

    def wall(a, b, low=0.0, high=TALL, colour=None, n=14, m=8):
        """From a to b (x, z), seen from inside the room (a on the left)."""
        verts, colors, faces = [], [], []
        for i in range(n + 1):
            for j in range(m + 1):
                x, z = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n
                y = low + (high - low) * j / m
                verts.append((x, y, z))
                c = colour(i / n, y) if colour else mix(WALL_LOW, WALL, smooth(0, 110, y))
                colors.append(rgb(c))
        for i in range(n):
            for j in range(m):
                k = i * (m + 1) + j
                faces.append((k, k + m + 1, k + m + 2, k + 1))
        parts.append(raw(verts, faces, colors, "glowfar"))
    corner = lambda t, y: mix(mix(tones[0], tones[1], smooth(5, 120, y)), tones[2], 0.55 * (1 - smooth(0, 0.16, min(t, 1 - t))))  # noqa: E731
    wall((WEST, NORTH), (EAST, NORTH), colour=corner)
    wall((EAST, NORTH), (EAST, SOUTH), colour=corner)
    wall((EAST, SOUTH), (WEST, SOUTH), colour=corner)
    wall((WEST, SOUTH), (WEST, NORTH), colour=corner)
    # the ceiling and the skirting boards
    parts.append(raw([(WEST, TALL, NORTH), (EAST, TALL, NORTH), (EAST, TALL, SOUTH), (WEST, TALL, SOUTH), (10, TALL, -5)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], ["#e3ecf4"] * 4 + ["#fffbee"], "glowfar"))
    eps = 0.8

    def flat(which, pts, colors, off=eps):
        """A flat shape on a wall: which = n, e, s, w; pts = (metres along the wall seen from inside, from left; height) against the clock."""
        out = []
        for u, y in pts:
            out.append({"n": (WEST + u, y, NORTH + off), "e": (EAST - off, y, NORTH + u), "s": (EAST - u, y, SOUTH - off), "w": (WEST + off, y, SOUTH - u)}[which])
        parts.append(raw(out, [tuple(range(len(pts)))], colors if isinstance(colors, list) else [colors] * len(pts), "glowfar", soft=False))

    def rect(which, u0, y0, u1, y1, low, high=None, off=eps):
        flat(which, [(u0, y0), (u1, y0), (u1, y1), (u0, y1)], [low, low, high or low, high or low], off)
    for which, long in (("n", EAST - WEST), ("s", EAST - WEST), ("e", SOUTH - NORTH), ("w", SOUTH - NORTH)):
        rect(which, 0, 0, long, 9, "#eef4f8", "#ffffff", 1.2)
        rect(which, 0, 9, long, 9.8, "#b9cfe0", None, 1.3)
    # the window in the east: the sun shines in; that is what one sees from the start
    e0 = window
    rect("e", e0, 38, e0 + 92, 132, "#ffffff", "#ffffff", 1.4)
    rect("e", e0 + 4, 42, e0 + 88, 128, "#fff3cf", "#8fd2f7", 1.6)
    for u, y, r in ((22, 52, 15), (44, 48, 13), (66, 54, 17), (80, 48, 12), (10, 47, 10)):  # trees outside
        flat("e", [(e0 + min(88, max(4, u + r * math.cos(q))), max(42, y + r * math.sin(q))) for q in np.linspace(0, TAU, 14, endpoint=False)], [mix("#a9dc9a", "#d8f0b0", 0.5 + 0.5 * math.sin(q)) for q in np.linspace(0, TAU, 14, endpoint=False)], 1.7 + u * 0.004)
    for u, y, r in ((30, 104, 8), (38, 107, 10), (48, 104, 8), (66, 114, 6), (73, 115, 7)):
        flat("e", [(e0 + u + r * 1.3 * math.cos(q), y + r * 0.7 * math.sin(q)) for q in np.linspace(0, TAU, 12, endpoint=False)], "#ffffff", 1.8 + u * 0.004)
    rect("e", e0 + 44, 42, e0 + 48, 128, "#ffffff", None, 2.4)
    rect("e", e0 + 4, 92, e0 + 88, 95.5, "#ffffff", None, 2.4)
    rect("e", e0 - 4, 33, e0 + 96, 38.5, "#dfe7ee", "#ffffff", 4.0)
    for u0 in (e0 - 26, e0 + 88):  # curtains with folds
        verts, colors, faces = [], [], []
        n = 18
        for i in range(n + 1):
            for y, pull in ((22, 1.0), (60, 0.82), (140, 1.0)):
                u = u0 + 15 + (i / n - 0.5) * 30 * pull
                w = math.sin(i * 1.9)
                verts.append((EAST - 5 - 1.6 * w, y, NORTH + u))
                colors.append(mix("#ffc766", "#f0a04a", 0.5 - 0.5 * w))
        for i in range(n):
            faces += [(i * 3 + j, i * 3 + j + 3, i * 3 + j + 4, i * 3 + j + 1) for j in range(2)]
        parts.append(raw(verts, faces, colors, "glowfar"))
    parts.append(paint(log((EAST - 6, -(NORTH + e0 - 32), 141), (EAST - 6, -(NORTH + e0 + 124), 141), 1.6, C("#b9793f"), 6), "glowfar"))
    # pictures
    for which, u, y, w, h, c, m in (("n", 60, 78, 44, 34, "#fff7e2", BLUE), ("n", 250, 92, 36, 44, "#fff7e2", PINK), ("s", 90, 74, 50, 38, "#eafaf2", ORANGE), ("w", 60, 82, 40, 48, "#fff2ea", GREEN), ("e", 60, 84, 50, 38, "#fff7e2", ORANGE)):
        rect(which, u - 2.5, y - 2.5, u + w + 2.5, y + h + 2.5, "#c98d55", "#dfa56a", 1.4)
        rect(which, u, y, u + w, y + h, c, None, 1.8)
        k = min(w, h) * 0.42
        flat(which, [(u + w / 2 - 2 + k * 0.75 * math.cos(q), y + h / 2 + k * 0.45 * math.sin(q)) for q in np.linspace(0, TAU, 16, endpoint=False)], m, 2.0)
        flat(which, [(u + w / 2 + k * 0.5, y + h / 2), (u + w / 2 + k * 1.1, y + h / 2 - k * 0.45), (u + w / 2 + k * 1.1, y + h / 2 + k * 0.45)], m, 2.1)
        flat(which, [(u + w / 2 - k * 0.42 + k * 0.09 * math.cos(q), y + h / 2 + k * 0.12 + k * 0.09 * math.sin(q)) for q in np.linspace(0, TAU, 8, endpoint=False)], "#38405c", 2.3)
    # the door
    rect("s", 200, 0, 262, 118, "#ffffff", None, 1.6)
    rect("s", 204, 0, 258, 114, "#f3d9b0", "#f8e6c6", 1.8)
    for y in (12, 64):
        rect("s", 212, y, 250, y + 40, "#e3bf8c", "#edcfa0", 2.0)
    # little flags
    for which, long in (("n", EAST - WEST), ("w", SOUTH - NORTH), ("s", EAST - WEST)):
        n = int(long / 13)
        for k in range(n):
            t = (k + 0.5) / n
            y = 136 - 20 * abs(math.sin(t * math.pi * 3)) ** 0.8
            flat(which, [(t * long - 5, y), (t * long, y - 13), (t * long + 5, y)], TOYS[(k * 5) % 6], 2.2)
    lamp = [paint(blob("lamp", (17, 17, 11), (10, 5, 146), M(C("#fff6d8")), around=16, rings=8), "glowfar", lambda p, n, c: mix("#ffe6a8", "#ffffff", smooth(-1, 0.3, n.z))), paint(log((10, 5, 155), (10, 5, TALL), 0.8, C("#e8c890"), 5), "glowfar")]
    parts += lamp
    for p in parts:
        p.name = "wall"
    return parts


def steps_with_fans(world, s, side, out, seats, width=5, light=False):
    """A stand of building blocks. light: only those in front have round edges."""
    x, z = track.beside(s, side, out)
    turn = track.yaw(s, side)
    y = track.at(s)[1] if on_bed(x, z) else ground(x, z)
    t = Toy()
    for r in range(3):
        for k in range(width):
            u = (k - (width - 1) / 2) * 2.5
            if light and r:
                t.add(paint(box((2.36, 1.98, 1.3 + r * 1.0), (u, r * 2.0 + 1.0, 0.65 + r * 0.5), C(TOYS[(k * 2 + r * 3) % 6]))))
            else:
                t.block((2.4, 2.0, 1.3 + r * 1.0), (u, r * 2.0 + 1.0, 0), TOYS[(k * 2 + r * 3) % 6])
            for e in (-0.6, 0.6) if (k + r) % 3 else (0,):
                px, pz = turn_at(x, z, turn, u + e, -(r * 2.0 + 0.9))
                seats.append([round(px, 3), round(y + 1.3 + r * 1.0, 3), round(pz, 3), round(turn, 3)])
    t.put(world, x, z, turn, 1, y, s, "stand")
    for u in (-4, 0, 4):
        shade.add(*turn_at(x, z, turn, u, -3), 4.0, 0.6)


def surface(s, u, h):
    v = abs(u / h)
    c = mix("#f3e2c2", "#e6cda2", 0.25 + 0.75 * smooth(0.7, 1.0, v))
    c = mix(c, "#dcc096", 0.45 * smooth(0.3, 1.0, math.sin(u * 2.1 + 1.4 * math.sin(s * 0.05))))
    c = mix(c, "#fbf1dc", 0.5 * smooth(0.4, 1.0, math.sin(u * 1.5 - 1.7 * math.sin(s * 0.037 + 2))))
    for r in track.ramps:
        t = 1 - ((r - s) % track.n) / track.ramp[0]
        if -0.05 <= t <= 1:
            c = mix("#ffd98a", "#ffc05a", t)
    return c


# --- what the three worlds share: signs of the shortcut, sweeps along a road, surprises of the last lap ---

def shining(parts):
    """The parts shine by themselves."""
    parts = parts if isinstance(parts, list) else [parts]
    for p in parts:
        p.data.materials.clear()
        p.data.materials.append(look("glow"))
    return parts


def apron(world, colour, s0, s1, layers=6, step=2.4, lane=None):
    """skirt() of the kit down to the floor, without the walls that would stand under the other road at the forks."""
    lane = lane or track
    other = np.vstack([q.all for q in ([track] if isinstance(lane, Cut) else track.sides)])

    def hidden(x, z):
        return bool((np.hypot(other[:, 0] - x, other[:, 2] - z) - other[:, 5]).min() < 0.25)
    n = max(1, round((s1 - s0) / step))
    heaps = {}
    for k in range(n):
        a, b = s0 + (s1 - s0) * k / n, s0 + (s1 - s0) * (k + 1) / n
        for side in (-1, 1):
            ends = []
            for s in (a, b):
                x, y, z = lane.at(s, side * (lane.half(s) + EDGE + 0.1))
                under = hidden(x, z)
                ends.append((x, y - (0.12 if under else 0.0), z, ground(x, z) - 0.02, under))
            if all(e[4] for e in ends) or max(e[1] - e[3] for e in ends) < 0.04:
                continue
            verts, faces, paints = heaps.setdefault(world.piece(lane.on((a + b) / 2)), ([], [], []))
            for j in range(layers):
                base = len(verts)
                c = rgb(colour(k, j, side))
                for e, v in ((0, j), (1, j), (1, j + 1), (0, j + 1)):
                    x, y, z, low, _ = ends[e]
                    verts.append((x, low + (y - low) * v / layers, z))
                    paints.append(c * (0.62 + 0.38 * (v / layers)))
                q = (base, base + 1, base + 2, base + 3)
                faces.append(q if side > 0 else q[::-1])
    for piece, heap in heaps.items():
        part = raw(*heap, soft=False)
        part.name = "skirt"
        world.add(part, (piece + 0.5) * track.n / world.pieces, "skirt")


def sweep(world, lane, s0, s1, profile, color, step=2.0, ends=True, name="allowedsweep", kind="paint", far=2, chunk=36.0):
    """A long thing along a road: profile(s) -> closed line of (u, height over the road), color(k, j) -> colour of piece k and side j of the line."""
    parts = max(1, round((s1 - s0) / chunk))
    for c in range(parts):
        a, b = s0 + (s1 - s0) * c / parts, s0 + (s1 - s0) * (c + 1) / parts
        made = []
        for wide in (1, far):
            n = max(1, round((b - a) / step / wide))
            verts, faces, colors = [], [], []
            rows = []
            for i in range(n + 1):
                s = a + (b - a) * i / n
                rows.append([np.array(lane.at(s, u, y)) for u, y in profile(s)])
            for i in range(n):
                s = a + (b - a) * (i + 0.5) / n
                line = profile(s)
                turns = 1 if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(line, line[1:] + line[:1])) > 0 else -1
                k = round((a + (b - a) * i / n - s0) / step)
                m = len(rows[i])
                for j in range(m):
                    q = [rows[i][j], rows[i + 1][j], rows[i + 1][(j + 1) % m], rows[i][(j + 1) % m]]
                    (u0, h0), (u1, h1) = line[j], line[(j + 1) % m]
                    out = np.subtract(lane.at(s, (h1 - h0) * turns, (u0 - u1) * turns), lane.at(s))
                    if np.dot(np.cross(q[1] - q[0], q[3] - q[0]) + np.cross(q[3] - q[2], q[1] - q[2]), out) < 0:
                        q = q[::-1]
                    base = len(verts)
                    verts += [tuple(p) for p in q]
                    colors += [rgb(color(k, j))] * 4
                    faces.append((base, base + 1, base + 2, base + 3))
            for i, on, back in ((0, c == 0, -1), (n, c == parts - 1, 1)):
                if on and ends:
                    from mathutils.geometry import tessellate_polygon
                    base = len(verts)
                    verts += [tuple(p) for p in rows[i]]
                    colors += [rgb(color(0, 0)) * 0.85] * len(rows[i])
                    s = s0 if i == 0 else s1
                    x, z = lane.way(s)
                    for t in tessellate_polygon([[(u, y, 0) for u, y in profile(s)]]):
                        p = [rows[i][q] for q in t]
                        if np.dot(np.cross(p[1] - p[0], p[2] - p[0]), (x * back, 0, z * back)) < 0:
                            t = t[::-1]
                        faces.append(tuple(base + q for q in t))
            part = raw(verts, faces, colors, kind, soft=False)
            part.name = name
            made.append(part)
        world.add(made[0], lane.on((a + b) / 2), name, coarse=[made[1]])


def arrows(world, lane, places, color="#ffffff", size=1.0, up=0.045):
    """Big arrows painted on the road, pointing the way."""
    verts, faces, colors = [], [], []
    for s in places:
        for side in (-1, 1):
            for j in range(3):
                base = len(verts)
                for q, fore in ((j / 3, 0.0), ((j + 1) / 3, 0.0), ((j + 1) / 3, 1.5), (j / 3, 1.5)):
                    along = s + (2.6 * (1 - q) + fore) * size
                    verts.append(lane.at(along, side * q * 2.7 * size, up + lane.sink(along) + lane.rise(along)))
                    colors.append(color)
                faces.append((base, base + 1, base + 2, base + 3))
    world.floor(verts, faces, colors)


def weld(world):
    """Points of the ground with the same place and colour become one: the file is a third smaller. Call it right before saving."""
    verts, colors = np.vstack(world.flat[0]), np.vstack(world.flat[2])
    _, first, back = np.unique(np.round(np.hstack([verts, colors]), 3), axis=0, return_index=True, return_inverse=True)
    back = back.ravel()
    faces = [tuple(int(back[i]) for i in f) for f in world.flat[1]]
    world.flat = [[verts[first]], [f for f in faces if len(set(f)) == len(f)], [colors[first]], len(first)]


def edges(world, lane, s0, s1, color, inset=0.3, wide=0.3, step=2.0, up=0.03):
    """Painted lines on both edges from s0 to s1."""
    n = round((s1 - s0) / step)
    for side in (-1, 1):
        verts = []
        for k in range(n + 1):
            s = s0 + (s1 - s0) * k / n
            h = lane.half(s) - inset
            verts += [lane.at(s, side * (h - q), up + lane.sink(s) + lane.rise(s)) for q in (0, wide)]
        world.floor(verts, [(k * 2, k * 2 + 1, k * 2 + 3, k * 2 + 2) for k in range(n)], [color] * len(verts))


def melting(cut, own, main):
    """The colour of the shortcut that becomes the one of the main road where they are one."""
    def colour(s, u, h):
        k = smooth(cut.split_ - 9, cut.split_ - 1, s) * (1 - smooth(cut.join_, cut.join_ + 7, s))
        return mix(main(cut.on(s), 0.0, 7.0), own(s, u, h), k)
    return colour


def cushions(world, colors=(RED, YELLOW), size=1.0):
    """Soft round pillows behind the tips of the walls where the roads part and meet."""
    c = track.cut
    for start, step in ((c.split_, 0.5), (c.join_, -0.5)):
        s = start
        while True:
            s += step
            x0, _, z0 = c.at(s, -c.side * c.half(s))
            a = track.all
            k = int((np.hypot(a[:, 0] - x0, a[:, 2] - z0) - a[:, 5]).argmin())
            d = math.hypot(x0 - a[k, 0], z0 - a[k, 2])
            x, z = x0 + (a[k, 0] - x0) * 0.5 * (d - a[k, 5]) / d, z0 + (a[k, 2] - z0) * 0.5 * (d - a[k, 5]) / d
            if track.gap(x, z) > 2.05 * size:
                break
        t = Toy()
        for i, y in enumerate((0.0, 0.85, 1.7)):
            r = (1.0, 0.98, 0.86)[i] * 1.5 * size
            col = C(colors[i % 2])
            t.add(paint(turned([(r * 0.6, y), (r, y + 0.2), (r * 1.06, y + 0.45), (r, y + 0.72), (r * 0.5, y + 0.92), (0.02, y + 0.92)], col, 12)), [paint(turned([(r, y), (r, y + 0.85), (0.02, y + 0.9)], col, 7))])
        t.put(world, x, z, 0, 1, c.at(s)[1] - 0.1, track.near(x, z)[0], "cushion")


def arrow_sign(size, at, color="#ffd34a", rim="#ffffff"):
    """A shining arrow that points down to the road; at in Blender axes, it looks to -Y."""
    pts = [(0, 0), (1.5, 1.5), (0.62, 1.5), (0.62, 3.0), (-0.62, 3.0), (-0.62, 1.5), (-1.5, 1.5)]
    out = []
    for grow, y, c in ((1.22, 0.0, rim), (1.0, -0.12, color)):
        q = [((x * grow) * size + at[0], ((z - 1.6) * grow + 1.6) * size + at[2], -at[1] - y) for x, z in pts]
        out.append(raw(q, [(0, 1, 6), (2, 3, 4, 5)], [mix(c, "#ffffff", 0.35 * p[1] / 3) for p in pts], "glow", soft=False))
    for p in out:
        if p.data.polygons[0].normal.y > 0:
            p.data.flip_normals()
    return out


def gate(world, lane, s, colors, high=6.6, out=1.5, beam=ORANGE, sign=True, thick=2.0, extra=None):
    """A gate of building blocks over the shortcut with a shining arrow."""
    x, y, z = lane.at(s)
    w = lane.half(s) + out + thick / 2
    t = Toy()
    base = y - ground(x, z) + 0.3
    n = 3
    each = (high + base) / n
    for side in (-1, 1):
        for k in range(n):
            t.block((thick, thick, each), (side * w, 0, -base + k * each), colors[(k + (side > 0)) % len(colors)], turn=0.05 * math.sin(k * 5 + side))
    t.block((2 * w + thick + 1.2, thick * 1.05, 1.5), (0, 0, high), beam)
    for side in (-1, 1):
        t.add(roof(thick * 1.25, 1.7, thick, (side * w, 0, high + 1.5), colors[0]))
    if sign:
        t.add(arrow_sign(1.25, (0, -thick * 0.62, high + 0.25)), [])
    if extra:
        t.add(extra, [])
    for p in t.near + t.far:
        p.name = "allowedgate"
    t.put(world, x, z, lane.yaw(s) + math.pi, 1, y, lane.on(s), "gate")


def balloon(at, r, color, kind="glow"):
    def tint(p, n, c):
        return mix(mix(c * 0.72, c, smooth(-0.8, 0.4, n.z)), "#ffffff", 0.75 * smooth(0.80, 0.97, n.dot((-0.45, -0.6, 0.66))))
    return [paint(blob("balloon", (r, r, r * 1.2), at, M(C(color)), around=10, rings=7), kind, tint), paint(blob("knot", (r * 0.16, r * 0.16, r * 0.16), (at[0], at[1], at[2] - r * 1.24), M(C(color)), around=5, rings=3), kind)]


def late_balloons(world, name, x, z, size=1.0, colors=(RED, YELLOW, BLUE, GREEN, PINK)):
    """A bunch of big balloons beside the road."""
    parts = []
    y = ground(x, z)
    for k, c in enumerate(colors):
        a = TAU * k / (len(colors) - 1)
        u, v, h = (2.9 * math.cos(a), 2.4 * math.sin(a), 9.0 + 1.6 * math.sin(k * 2.2)) if k < len(colors) - 1 else (0, 0, 13.2)
        parts += balloon((u, v, h), 2.4, c)
        parts.append(paint(log((u, v, h - 2.9), (0, 0, 1.3), 0.07, C("#ffffff"), 3), "glow"))
    parts.append(paint(blob("weight", (1.3, 1.3, 1.0), (0, 0, 0.7), M(C(ORANGE)), around=8, rings=5)))
    move(parts, 0, 0, 0, size)
    world.placed(name, parts, (x, y, z))


def late_sky(world, name, x, y, z, turn, size=1.0):
    """Stars and a moon that hang from the ceiling on threads."""
    parts = []

    def five(r, at, c):
        pts = [(r * k * math.sin(TAU * i / 10), r * k * math.cos(TAU * i / 10) + r) for i, k in ((i, 1.0 if i % 2 == 0 else 0.52) for i in range(10))]
        parts.extend(shining(prism(pts, 0.7, at, c, light=0.25)))
        parts.append(paint(log((at[0], at[1], at[2] + 2 * r), (at[0], at[1], 0), 0.06, C("#fff3c4"), 3), "glow"))
    r = 3.6
    moon = [(r * math.cos(a), r * math.sin(a) + r) for a in np.linspace(0.9, TAU - 0.9, 13)]
    moon += [(r * 0.62 + 0.80 * r * math.cos(a) - 0.1, 0.80 * r * math.sin(a) + r) for a in np.linspace(TAU - 1.25, 1.25, 9)]
    parts.extend(shining(prism(moon, 0.8, (0, 0, -13), "#ffe27a", light=0.2)))
    parts.append(paint(log((-0.6, 0, -13 + 2 * r), (-0.6, 0, 0), 0.06, C("#fff3c4"), 3), "glow"))
    for u, h, q, c in ((-8.5, -10.5, 2.0, "#ffd34a"), (-4.8, -15.5, 1.4, "#9be8ff"), (5.6, -14.8, 1.7, "#ffb3cf"), (9.6, -10.0, 2.1, "#ffd34a")):
        five(q, (u, 0, h), c)
    move(parts, 0, 0, 0, size)
    world.placed(name, parts, (x, y, z), turn)


def late_lamps(world, name, lane, s, out=2.2, high=10.5, sag=2.2, n=11, pole="#fff3d6"):
    """Coloured party lamps on a string over the road."""
    x, y, z = lane.at(s)
    w = lane.half(s) + out
    parts = []
    low = ground(x, z) - y
    for side in (-1, 1):
        parts.append(paint(log((side * w, 0, low), (side * w, 0, high + 0.5), 0.32, C(pole), 7)))
        parts += balloon((side * w, 0, high + 1.1), 0.8, YELLOW)
    line = [(w * t, 0, high - sag * (1 - t * t)) for t in np.linspace(-1, 1, n + 2)]
    parts.append(paint(tube("rope", line, 0.07, M(C("#7a5a48")), around=4, steps=1)))
    for k, (u, _, h) in enumerate(line[1:-1]):
        c = TOYS[(k * 5) % 6]
        parts.append(paint(blob("lamp", (0.62, 0.62, 0.8), (u, 0, h - 0.9), M(C(c)), around=9, rings=6), "glow", lambda p, n, q: mix(q, "#ffffff", 0.45 * smooth(0.45, 1.0, -n.y))))
    world.placed(name, parts, (x, y, z), lane.yaw(s) + math.pi)


def late_top(world, name, x, z, size=1.0):
    """A big wind-up top."""
    parts = [paint(turned([(0.05, 0.0), (0.5, 0.8), (3.6, 3.0)], C("#ffd34a"), 14), "glow", lambda p, n, c: mix(c * 0.7, c, smooth(0, 3, p.z))),
             paint(turned([(3.6, 3.0), (4.0, 3.7), (3.6, 4.4)], C("#ffffff"), 14), "glow", lambda p, n, c: rgb(TOYS[int((math.atan2(p.y, p.x) / TAU + 0.501) * 14) % 6])),
             paint(turned([(3.6, 4.4), (2.0, 5.8), (0.7, 6.4), (0.5, 7.8), (0.5, 9.4)], C("#ff6f8e"), 14), "glow", lambda p, n, c: mix(c, "#ffc0d0", smooth(4.4, 6.5, p.z))),
             paint(tube("key", [(-1.7, 0, 9.5), (1.7, 0, 9.5)], 0.42, M(C("#ffd34a")), around=7, steps=1), "glow")]
    for s in (-1, 1):
        parts.append(paint(blob("key", (0.75, 0.75, 0.75), (s * 1.8, 0, 9.5), M(C("#8fe0ff")), around=8, rings=6), "glow"))
    from mathutils import Matrix
    for p in parts:
        p.data.transform(p.matrix_world)
        p.data.transform(Matrix.Rotation(0.14, 4, "X") @ Matrix.Scale(size, 4))
    world.placed(name, parts, (x, ground(x, z), z))


BOOKS = ("#d9574f", "#3f86c9", "#58a866", "#8f6bc4", "#ef9a45", "#3fa7a5")


def pages(k, layer, side):
    """The sides of the piles of books: covers and pages in turn, a new pile every few metres."""
    pile = k // 6
    if layer % 2:
        return mix("#fdf2d8", "#dcc79c", 0.35 * ((k + layer) % 2))
    return BOOKS[(pile * 2 + layer // 2 + (side > 0)) % 6]


def board(s, u, h):
    """The wooden board of the shortcut."""
    c = mix("#f0b868", "#dc9a4c", 0.5 + 0.5 * math.sin(round(s / 4.0) * 2.4))
    c = mix(c, "#c98440", 0.5 * smooth(0.5, 1.0, math.sin(u * 2.3 + 0.8 * math.sin(s * 0.12))))
    for r in track.cut.ramps:
        t = 1 - (r - s) / track.ramp[0]
        if -0.05 <= t <= 1:
            c = mix("#ffd98a", "#ffc05a", t)
    return c


def drawer(world):
    """A drawer full of toys: the board of the shortcut leads through it, the jump is at its front."""
    cut = track.cut
    a, b = 55.0, cut.ramps[0] + 0.4
    (x0, _, z0), (x1, _, z1) = cut.at(a), cut.at(b)
    x, z, turn = (x0 + x1) / 2, (z0 + z1) / 2, math.atan2(x0 - x1, z0 - z1)
    long, w, hole = math.hypot(x1 - x0, z1 - z0), 11.6, 5.85
    t = Toy()
    t.add(paint(box((2 * w, long, 0.3), (0, 0, 0.12), C("#e9bd84"))))
    for side in (-1, 1):
        t.block((1.0, long + 1.6, 4.0), (side * (w + 0.3), 0, 0), WOOD, bevel=0.25)
        wide = w - hole + 0.4
        t.block((wide, 1.0, 2.6), (side * (hole + wide / 2), -long / 2 - 0.3, 0), "#cf9459", bevel=0.25)
        t.block((wide + 1.6, 1.5, 5.2), (side * (hole + wide / 2 + 0.8), long / 2 + 0.6, 0), "#e6b57e", bevel=0.4)
        t.block((wide - 0.9, 0.5, 3.4), (side * (hole + wide / 2 + 0.6), long / 2 + 1.4, 0.9), "#d9a068", bevel=0.2)
        t.add(paint(blob("knob", (0.95, 0.95, 0.95), (side * (hole + wide / 2 + 0.6), long / 2 + 2.2, 2.7), M(C(RED)), around=10, rings=6)))
        rnd = random.Random(8 + side)
        k, v = 0, -long / 2 + 1.9
        while v < long / 2 - 1.6:
            r = rnd.uniform(1.2, 1.55)
            for u in (hole + 1.6, w - 1.7):
                c = TOYS[(k * 5 + (side > 0) * 2) % 6]
                at = (side * u, v + rnd.uniform(-0.3, 0.3))
                if (k + (side > 0)) % 3 == 1:
                    t.block((r * 1.7,) * 3, (*at, 0.27), c, turn=rnd.uniform(0, 1.5))
                    if k % 2:
                        t.add(paint(blob("ball", (r, r, r), (*at, 0.27 + r * 2.7), M(C(TOYS[(k + 2) % 6])), around=9, rings=6)), [paint(blob("ball", (r, r, r), (*at, 0.27 + r * 2.7), M(C(TOYS[(k + 2) % 6])), around=5, rings=4))])
                else:
                    t.add(paint(blob("ball", (r, r, r), (*at, 0.27 + r), M(C(c)), around=9, rings=6)), [paint(blob("ball", (r, r, r), (*at, 0.27 + r), M(C(c)), around=5, rings=4))])
                k += 1
            v += 3.1
    t.put(world, x, z, turn, name="drawer")
    apron(world, lambda k, layer, side: mix("#c98440", "#e0a85e", 0.5 * (k % 2)), 1, cut.n - 1, layers=1, lane=cut)
    for u in (-9, 0, 9):
        for v in (-12, 0, 12):
            shade.add(*turn_at(x, z, turn, u, v), 7.5, 0.55)


def main():
    reset()
    world = World(track, pieces=7, floors=3)
    seats = []
    road(world, surface, [("edge", 0.75, 0.35, "#ffffff", 0, 0), ("mid", 0.0, 0.42, "#ffffff", 4.0, 4.0)], shoulder="#d8b98a", sides=(RED, YELLOW, BLUE), checks=("#ffffff", "#3f4770"), arrows="#ff7f6a", lip="#fff3d6",
         cut_colour=melting(track.cut, board, surface), cut_marks=[])
    edges(world, track.cut, track.cut.split_ + 1, track.cut.ramps[0] - 10.5, "#fff3d6")
    edges(world, track.cut, track.cut.ramps[0] + 0.5, track.cut.join_ - 1, "#fff3d6")
    arrows(world, track.cut, (37, 43, 49), "#ff6a5a")
    block_barrier(world, TOYS, long=2.6, high=0.95, thick=0.95, gap=0.04, bevel=0.12, light=0.30)
    apron(world, pages, 150, 236)
    drawer(world)
    gate(world, track.cut, 48, (YELLOW, BLUE, GREEN), beam=RED)
    cushions(world)
    apron(world, pages, 408, 486)
    # the bear in front of the bed
    t = Toy()
    t.near, t.far = bear_parts(), bear_parts(True)
    t.put(world, 26, -36, 0.12, 2.0, r=4.2)
    for k in (-1, 1):
        shade.add(26 + 5 * k, -28, 6, 0.6)
    castle(world, -20, -34, 0.35, 1.05, 0)
    castle(world, 50, -31, -0.2, 0.95, 1)
    castle(world, *track.beside(66, 1, 14), track.yaw(66, 1), 1.15, 0)
    castle(world, *track.beside(118, 1, 15), track.yaw(118, 1), 1.1, 2)
    castle(world, *track.beside(472, 1, 15), track.yaw(472, 1), 1.1, 1)
    castle(world, *track.beside(552, 1, 16), track.yaw(552, 1), 1.15, 2)
    castle(world, -21, 47, 0.8, 0.8, 2)
    for x, z, turn, size, c, p, m in ((14, 62, 0.4, 1.1, YELLOW, "#fff3d0", BLUE), (50, 60, 0.9, 1.0, RED, "#fff3d0", ORANGE), (-34, 14, 0.5, 1.15, GREEN, "#fff3d0", RED)):
        if track.gap(x, z) > 3.5:
            cube(world, x, z, turn, size, c, p, m)
    rnd = random.Random(21)
    from kart_road import places
    near = [(26, -36, 14), (-20, -34, 14), (50, -31, 10), (-21, 47, 8), (-20, 0, 4), (84, 27, 21), (-31, 28, 8), (-68, 28, 9)] + [(*oval(k / 24), 4.5) for k in range(24)]
    for i, (x, z, r) in enumerate(places(world, 34, 3.4, 13.0, (1.0, 1.5), 4, clear=near + [(*track.beside(s, 1, 14), 12) for s in (66, 118, 472, 552)])):
        if on_bed(x, z) or z < BED[3] + 5:
            continue
        t = Toy()
        kind = i % 4
        c = TOYS[(i * 5) % 6]
        if kind == 3:
            t.add(paint(blob("marble", (1.1, 1.1, 1.1), (0, 0, 1.1), M(C(c)), around=10, rings=7)))
        elif kind == 2:
            t.block((1.9, 1.9, 1.9), (0, 0, 0), c).block((1.7, 1.7, 1.7), (0.1, 0, 1.9), TOYS[(i * 5 + 2) % 6], turn=0.4)
        else:
            t.block((2.0, 2.0, 2.0), (0, 0, 0), c)
        t.put(world, x, z, rnd.uniform(0, 1.5), r, r=1.7)
    steps_with_fans(world, 22, 1, 3.4, seats, 6)
    steps_with_fans(world, 46, -1, 3.4, seats, 5)
    steps_with_fans(world, 568, 1, 3.4, seats, 5)
    steps_with_fans(world, 318, 1, 3.6, seats, 5)
    steps_with_fans(world, 480, -1, 4.0, seats, 4)
    ball(world, *track.beside(92, 1, 18), 7.0)
    ball(world, *track.beside(526, 1, 13), 4.6)
    rings(world, *track.beside(138, 1, 13), 1.6)
    rings(world, -20, 0, 1.0)
    plush_penguin(world, 44, 23, 0.2, 1.3)
    plush_penguin(world, *track.beside(34, 1, 17), track.yaw(34, 1), 1.7)
    drawers(world, -128, 20, math.pi / 2, 1.15)
    drawers(world, 40, 126, math.pi, 1.1)
    nightstand(world, 152, -72, -math.pi / 2 + 0.2)
    bookcase(world, -120, 100, 2.3)
    # pencils that lean on the bed and lie on the floor
    pens = []
    for s, side, dx in ((206, 1, 0), (200, 0, 0), (434, 1, 0), (438, -1, 0)):
        for k in range(3):
            if not side:  # on the left the shortcut comes first
                (fx, fz), (x, z) = (track.cut.beside(112 + k * 3.4, -1, q + 0.5 * k) for q in (3.2, 8.5))
                pens.append((pencil((fx, -fz, 0.9), (x, -z, 19 + 2.5 * ((k * 2) % 3)), 0.95, (RED, GREEN, YELLOW)[k]), s))
                shade.add(fx, fz, 2.4, 0.6)
                continue
            x, z = track.beside(s + k * 3.4, side, 12.5 + 0.5 * k)
            fx, fz = track.beside(s + k * 3.4 + (4 if s < 300 else -4), side, 6.5 + 0.6 * k)
            c = (BLUE, ORANGE, YELLOW, RED, GREEN, "#a57be0")[(k + (3 if side > 0 else 0)) % 6]
            pens.append((pencil((fx, -fz, 0.9), (x, -z, 19 + 2.5 * ((k * 2) % 3)), 0.95, c), s))
            shade.add(fx, fz, 2.4, 0.6)
    for parts, s in pens:
        world.add(parts, s, "pencil")
    for (x, z), a, c in ((track.beside(108, 1, 9), 0.7, GREEN), (track.beside(538, 1, 9), 2.0, RED)):
        world.add(pencil((x - 11 * math.sin(a), -(z - 11 * math.cos(a)), 0.95), (x + 11 * math.sin(a), -(z + 11 * math.cos(a)), 0.95), 0.95, c) if min(track.gap(x + q * 11 * math.sin(a), z + q * 11 * math.cos(a)) for q in (-1, 1)) > 2 else
                  [paint(blob("marble", (1.4, 1.4, 1.4), (x, -z, 1.4), M(C(c)), around=10, rings=7))], None, "pencil")
    way = rails(world)
    bed(world)
    floor(world)
    world.horizon(walls())
    # what moves
    for i, parts in enumerate((engine(), wagon(YELLOW, RED), wagon(BLUE, "#3f78c0"))):
        world.placed("DriveTrain%d" % i, parts, (way[0][0], 0, way[0][2] - i * 7))
    x, z = 14, 22
    top = [paint(turned([(0.05, 0.0), (0.4, 0.6), (3.0, 2.6)], C(YELLOW), 16)), paint(turned([(3.0, 2.6), (3.1, 3.1), (2.0, 4.2)], C(RED), 16), tint=lambda p, n, c: rgb(TOYS[int((math.atan2(p.y, p.x) / TAU + 0.5) * 8) % 4])),
           paint(turned([(2.0, 4.2), (0.7, 4.9), (0.35, 5.2), (0.35, 6.6), (0.6, 6.8), (0.5, 7.3), (0.02, 7.5)], C(BLUE), 12))]
    if track.gap(x, z) > 5:
        world.placed("SpinTop", top, (x, 0, z))
    balloons = []
    for u, v, h, c in ((-2.4, 0, 8.5, RED), (2.2, 0.6, 9.5, YELLOW), (0.2, -1.2, 12.5, BLUE)):
        balloons.append(paint(blob("balloon", (2.3, 2.3, 2.8), (u, v, h), M(C(c)), around=12, rings=9), tint=lambda p, n, q: mix(q, "#ffffff", 0.5 * smooth(0.80, 0.97, n.dot((-0.45, -0.6, 0.66))))))
        balloons.append(paint(log((u, v, h - 2.8), (0, 0, 1.0), 0.05, C("#ffffff"), 3)))
    bx, bz = track.beside(8, -1, 7)
    world.placed("BobBalloons", balloons, (bx, 0, bz))
    late_balloons(world, "LateBalloons0", *track.beside(28, -1, 7), 1.0)
    late_balloons(world, "LateBalloons1", *track.beside(536, -1, 7), 1.0, (PINK, BLUE, YELLOW, RED, GREEN))
    x, y, z = track.at(300, 0)
    late_sky(world, "LateSky", x + 6, y + 25, z, track.yaw(300) + math.pi, 1.15)
    late_lamps(world, "LateLamps", track, 146)
    weld(world)
    world.save({"seats": seats, "fans": 0.10, "fan_size": 1.35,
                "sky": {"top": "#a4d3ec", "horizon": "#cdeaf5", "ground": "#d9b080"},
                "sun": {"color": "#fff0d2", "energy": 0.62, "yaw": 1.15, "pitch": -0.95}, "ambient": {"color": "#efe6ee", "energy": 0.80},
                "paths": {"Train": {"points": way, "speed": 9.0, "gap": 7.3}}, "spin": {"SpinTop": 5.0},
                "dust": "#f3dfb4", "road": "carpet"})
    print("model   seats: %d" % len(seats))


if __name__ == "__main__":
    main()
