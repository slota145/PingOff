"""The mountain and the harbour of "the last one on the floe" (docs/references/floe_map.jpg). `cable` stands in the coordinates of the island (Blender
x, y, z = map x, -map y, height) and is put at 0, 0, 0. Usage: tools/blender/build.sh "floe_north_2.py [name ...]". Sizes: FloeLayout.KINDS; front = -Y."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from floe_kit import M, SNOW, TINT, build, put  # noqa: E402
from floe_north import (BEAM, DARK, ICE, IRON, LOGS, PLANKS, STONE, STONE2, TAU, WINDOW, arch, block, boards, door, done, icicle, lantern, logs, mark,  # noqa: E402
                        snow_roof, soft, turned, turned_at, window)
from shapes import _object, blob, sheet, tube  # noqa: E402
from slide_kit import ROPE, box, log  # noqa: E402

STEEL = ("steel", "#8d97ab")
RED = ("red", "#f2584a")
YELLOW = ("yellow", "#f5b83a")
AMBER = ("amber", "#d9962c")
WHITE = ("cream", "#fff8ee")
GLASS = ("glass", "#8fd6f2")
FISH = ("fish", "#4a9fe0")


def circle(r, z, n, radius, what, thin=5):
    return tube("ring", [(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, TAU, n, endpoint=False)], radius, M(what), around=thin, steps=1, closed=True)


def around_z(part, degrees, at=(0, 0, 0)):
    return put(part, at, math.radians(degrees))


# --- mountain ---

def observatory():
    walls = (("tan0", "#cda277"), ("tan1", "#c19569"), ("tan2", "#d6ad83"))
    parts = [turned([(3.04, -0.4), (3.04, 0.22), (2.94, 0.32)], STONE2, 24)]
    n, r = 18, 2.88
    parts.append(turned([(2.80, 0.2), (2.80, 2.4)], ("mortar", "#9c7650"), 18))
    for j, (low, high) in enumerate(((0.28, 0.95), (0.95, 1.62), (1.62, 2.28))):  # big soft stones
        for i in range(n):
            a, b = TAU * (i + 0.5 * (j % 2)) / n, TAU * (i + 1 + 0.5 * (j % 2)) / n
            corner = [(r * math.sin(q), -r * math.cos(q), z) for q, z in ((a, low), (b, low), (b, high), (a, high))]
            parts.append(block(corner, (0, 0, (low + high) / 2), walls[(i * 2 + j) % 3], 0.05, 0.22))
    parts += [turned([(2.95, 2.22), (3.06, 2.28), (3.06, 2.44), (2.90, 2.52)], STONE, 24), turned([(3.09, 2.38), (3.10, 2.52), (2.90, 2.64), (2.62, 2.54)], SNOW, 24, 0.03, 8)]
    # the dome: panels, and a dark gap with rails from the front to beyond the top
    dome, top, base = 2.70, 2.62, 2.42
    white, blue = ("dome0", "#e9f1fa"), ("dome1", "#cfdff0")
    m, rows = 16, 5

    def at(a, t, more=0.0):
        w = (dome + more) * math.cos(t)
        return (w * math.sin(a), -w * math.cos(a), base + (top + more) * math.sin(t))
    for i in range(m):
        a, b = TAU * i / m, TAU * (i + 1) / m
        points = [at(q, 1.48 * k / rows) for k in range(rows + 1) for q in (a, b)]
        parts.append(_object("panel", points, [(k * 2, k * 2 + 1, k * 2 + 3, k * 2 + 2) for k in range(rows)], M((white, blue)[i % 2])))
    gap = 0.46

    def band(x0, x1, more, what, t0=0.10, t1=1.95, count=9):
        """A stripe over the dome along x = x0..x1."""
        points = []
        for k in range(count + 1):
            t = t0 + (t1 - t0) * k / count
            for x in (x0, x1):
                w = math.sqrt((dome + more) ** 2 - x * x)
                points.append((x, -w * math.cos(t), base + (top + more) * math.sin(t) * w / (dome + more)))
        return _object("band", points, [(k * 2, k * 2 + 1, k * 2 + 3, k * 2 + 2) for k in range(count)], M(what))
    parts.append(band(-gap, gap, 0.10, ("night", "#2b3560")))
    for s in (-1, 1):
        rail = [(s * (gap + 0.04), -(dome + 0.08) * math.cos(t), base + (top + 0.08) * math.sin(t)) for t in np.linspace(0.06, 1.98, 9)]
        parts.append(tube("rail", rail, 0.09, M(STEEL), around=5, steps=1))

        def snow(u, v, s=s):  # a soft blanket on the dome beside the gap
            q = 2 * u - 1
            p = 0.27 + v * (0.70 + 0.10 * math.sin(11 * u + s)) * (1 - 0.55 * q * q)
            t = 1.62 + 1.02 * q
            thick = 0.015 + 0.18 * (1 - q ** 4) * (1 - (2 * v - 1) ** 4)
            return (s * (dome + thick) * math.sin(p), -(dome + thick) * math.cos(p) * math.cos(t), base + (top + thick) * math.cos(p) * math.sin(t))
        blanket = sheet("snow", snow, 14, 5, M(SNOW))
        if blanket.data.polygons[22].normal.z < 0:
            blanket.data.flip_normals()
        parts.append(blanket)
    parts.append(soft((1.12, 0.14, 0.14), (0, -(dome + 0.02) * math.cos(0.08), base + 0.24), STEEL, 0.04))
    parts.append(soft((1.12, 0.16, 0.14), (0, 0.98, base + top * 0.945), STEEL, 0.04))
    # little stars in the gap
    for x, t in ((-0.2, 0.42), (0.25, 1.05), (-0.12, 1.32), (0.12, 0.30)):
        y, z = -(dome + 0.13) * math.cos(t), base + (top + 0.13) * math.sin(t)
        parts.append(put(_object("star", [(-0.055, 0, 0), (0, 0, -0.055), (0.055, 0, 0), (0, 0, 0.055)], [(0, 1, 2, 3)], M(WINDOW)), (x, y, z), 0, 1, -t))
    # the telescope looks out
    scope = [turned([(0.0, -0.1), (0.24, -0.1), (0.24, 1.15)], WHITE, 12), turned([(0.27, 0.60), (0.27, 0.74)], AMBER, 12), turned([(0.24, 1.10), (0.31, 1.13), (0.31, 1.62), (0.25, 1.62), (0.24, 1.48)], AMBER, 12),
             turned([(0.25, 1.50), (0.14, 1.55), (0.0, 1.56)], GLASS, 12)]
    parts += [put(p, (0, -1.45, base + 1.35), 0, 1.0, 0.85) for p in scope]
    # the door to the right, because the cable comes from the left
    for p in door(0.98, 1.62, LOGS, 0.12) + [soft((1.5, 0.55, 0.36), (0, -0.22, 0.0), STONE, 0.06), arch(1.30, 1.90, 0, 0, 0.09, STONE, at=0.12)]:
        parts.append(around_z(put(p, (0, -2.93, 0)), 32))
    parts += [around_z(p, 32) for p in lantern((0.86, -3.02, 1.42), 0.62)]
    for turn in (-62, -18, 78, 128, 180, 232):
        parts += [around_z(put(p, (0, -2.90, 1.32)), turn) for p in window(0.62, 0.66, (0, 0, 0))]
    for a in (0.0, 1.35, 2.3, 3.3, 4.3, 5.5):
        parts.append(blob("drift", (1.0, 0.34, 0.34), (3.04 * math.sin(a), -3.04 * math.cos(a), -0.04), M(SNOW), rot=(0, 0, a), around=9, rings=4))
    return done("observatory", parts)


def station():
    parts = []
    for s in (-1, 1):
        for y in (-1, 1):
            parts += [soft((0.46, 0.46, 0.85), (1.9 * s, 1.36 * y, 0.02), STONE, 0.09), soft((0.28, 0.28, 2.5), (1.9 * s, 1.36 * y, 1.40), BEAM, 0.06), blob("snow", (0.34, 0.32, 0.12), (1.9 * s, 1.40 * y, 0.43), M(SNOW), around=8, rings=4),
                      soft((0.95, 0.15, 0.16), (1.56 * s, 1.40 * y, 2.36), BEAM, 0.04, roll=0.80 * s)]
        # the wall: planks below, warm windows above, the same from both sides
        for side in (0, 1):
            parts += [put(p, (s * 1.9 + (0.10 if side else -0.10), 0, 0), math.pi / 2 if side else -math.pi / 2) for p in logs(1.28, -0.35, 2.55, 9)]
            for y in (-0.60, 0.60):
                parts += window(0.72, 0.80, (s * 1.9 + (0.13 if side else -0.13), y, 1.58), math.pi / 2 if side else -math.pi / 2, sill=False)
        parts.append(soft((0.24, 2.6, 0.12), (1.9 * s, 0, 2.58), BEAM, 0.04))
    parts += boards(2.55, 2.0, 2.42, 3.62)
    parts.append(snow_roof(2.58, 2.10, 2.53, 3.74, 0.44, 0.24, parts=7))
    for y in (-1.40, 1.40):  # the gables: a beam, a post and a red sun of boards
        s = math.copysign(1.0, y)
        parts += [soft((4.1, 0.18, 0.22), (0, y, 2.58), BEAM, 0.05), soft((0.18, 0.14, 0.95), (0, y, 3.05), BEAM, 0.04)]
        for k in range(5):
            a = math.pi * (k + 0.5) / 5
            parts.append(soft((0.34, 0.07, 0.10), (0.34 * math.cos(a), y + s * 0.09, 2.74 + 0.34 * math.sin(a)), (RED, YELLOW)[k % 2], 0.03, roll=-a))
        parts.append(blob("sun", (0.15, 0.08, 0.15), (0, y + s * 0.09, 2.74), M(RED), around=8, rings=5))
    # two wheels under the roof
    for x in (-0.75, 0.75):
        parts += [put(p, (x, 0, 3.0), 0, 1, 0, math.pi / 2) for p in (turned([(0.36, -0.07), (0.42, -0.09), (0.33, 0.0), (0.42, 0.09), (0.36, 0.07)], RED, 12), turned([(0.36, -0.05), (0.0, -0.05)], STEEL, 12), turned([(0.36, 0.05), (0.0, 0.05)], STEEL, 12))]
    parts.append(log((-1.2, 0, 3.0), (1.2, 0, 3.0), 0.06, IRON, 6))
    parts += [put(p, (0, -1.72, 1.98)) for p in lantern((0, 0, 0), 0.75)]
    parts.append(log((0, -1.72, 2.40), (0, -1.50, 2.55), 0.03, IRON, 4))
    for s in (-1, 1):
        parts.append(blob("drift", (0.42, 1.3, 0.34), (2.12 * s, 0.1, -0.02), M(SNOW), around=10, rings=5))
        for y, long_ in ((-1.5, 0.28), (-0.4, 0.2), (1.1, 0.3)):
            parts.append(icicle((2.60 * s, y, 2.42), long_))
    return done("station", parts)


# the way of the cable: metres along it from the lower station, height; posts at the two in the middle (docs: snow is at 5.7 and 16.7 there)
FROM, TO = np.array((-7.0, -6.0)), np.array((6.0, 14.0))
LINE = ((0.0, 6.0), (5.5, 11.05), (17.4, 22.15), (20.3, 21.75))
SNOW_AT = {5.5: 5.67, 17.4: 16.62, 20.3: 17.80}
ROPES = 1.05


def cabin(colour):
    """Hangs from (0, 0, 0): the bottom is 2.15 m lower. Its door looks to the side, -Y."""
    n = 12

    def shape(u, v):
        a = TAU * u
        k = (0.72, 0.92, 1.0, 0.98, 0.84, 0.62)[round(v * 5)]
        z = (-2.12, -2.02, -1.66, -1.10, -0.82, -0.72)[round(v * 5)]
        c, s = math.cos(a), math.sin(a)
        q = (abs(c) ** 4 + abs(s) ** 4) ** -0.25  # a round square
        return (0.66 * k * q * c, 0.60 * k * q * s, z)
    parts = [sheet("body", shape, n, 5, M(colour), closed=True, caps=True)]
    for turn, wide in ((0, 0.70), (90, 0.62), (180, 0.70), (270, 0.62)):
        off = 0.625 if turn % 180 == 0 else 0.685
        parts.append(around_z(soft((wide + 0.16, 0.06, 0.68), (0, -off + 0.02, -1.30), WHITE, 0.03), turn))
        for s in (-1, 1):
            w = wide / 4 - 0.02
            x = s * wide / 4
            pane = _object("pane", [(x - w, -off - 0.02, -1.57), (x + w, -off - 0.02, -1.57), (x + w, -off - 0.02, -1.03), (x - w, -off - 0.02, -1.03)], [(0, 1, 2, 3)], M(GLASS))
            parts.append(around_z(mark(pane, "shade", lambda p: 0.22 if p.z < -1.3 else 0.0), turn))
    parts += [blob("roof", (0.62, 0.58, 0.22), (0, 0, -0.74), M(SNOW), around=10, rings=5), tube("arm", [(0, 0, -0.60), (0.0, 0.0, -0.34), (0.0, 0.0, -0.02)], [0.09, 0.055, 0.055], M(STEEL), around=6, steps=1, up=(0, 1, 0)),
              soft((0.62, 0.12, 0.14), (0, 0, 0.0), STEEL, 0.04, roll=-0.75)]
    for s in (-1, 1):
        parts.append(blob("wheel", (0.12, 0.07, 0.12), (0.20 * s, 0, 0.19 * s + 0.08), M(IRON), around=8, rings=4))
    return parts


def cable():
    way = TO - FROM
    way /= np.linalg.norm(way)
    turn = math.atan2(way[1], way[0])  # the model is built along +X and then turned

    def high(s):
        for (a, h), (b, k) in zip(LINE, LINE[1:]):
            if s <= b:
                t = (s - a) / (b - a)
                return h + (k - h) * t - 4 * t * (1 - t) * 0.018 * (b - a)
        return LINE[-1][1]
    parts = []
    for side in (-1, 1):
        points = [(s, side * ROPES, high(s)) for s in (0.0, 2.7, 5.5, 8.5, 11.5, 14.5, 17.4, 18.9, 20.3)]
        parts.append(tube("rope", points, 0.05, M(IRON), around=4, steps=1))
    for s, bottom in SNOW_AT.items():
        if s > 20:
            continue
        top = high(s)
        for k in (-1, 1):  # a slim A of steel with a yoke
            parts.append(log((s, k * 0.52, bottom - 0.7), (s, k * 0.12, top - 0.10), 0.10, STEEL, 6))
            parts.append(blob("heap", (0.42, 0.42, 0.26), (s, k * 0.50, bottom - 0.02), M(SNOW), around=8, rings=4))
        for z in (0.30, 0.58):
            w = 0.52 - 0.40 * z
            h = bottom + (top - bottom) * z
            parts.append(log((s, -w, h), (s, w, h), 0.05, STEEL, 5))
        parts += [soft((0.20, 2 * ROPES + 0.5, 0.18), (s, 0, top - 0.16), RED, 0.05), blob("snow", (0.14, ROPES + 0.2, 0.09), (s, 0, top - 0.04), M(SNOW), around=6, rings=4)]
        for side in (-1, 1):
            parts.append(put(turned([(0.10, -0.05), (0.20, -0.07), (0.15, 0.0), (0.20, 0.07), (0.10, 0.05)], IRON, 8), (s, side * ROPES, top - 0.12), 0, 1, math.pi / 2))
    # the upper end: a gate of beams with a little roof in front of the observatory
    s, ground, top = LINE[-1][0], SNOW_AT[20.3], LINE[-1][1]
    for side in (-1, 1):
        parts += [soft((0.26, 0.26, 4.9), (s, side * 1.62, ground + 1.85), BEAM, 0.06), soft((0.50, 0.50, 0.8), (s, side * 1.62, ground + 0.05), STONE, 0.10), blob("snow", (0.34, 0.34, 0.12), (s, side * 1.62, ground + 0.46), M(SNOW), around=8, rings=4),
                  put(turned([(0.24, -0.06), (0.34, -0.08), (0.27, 0.0), (0.34, 0.08), (0.24, 0.06), (0.0, 0.05)], RED, 10), (s, side * ROPES, top), 0, 1, math.pi / 2),
                  soft((0.12, 0.85, 0.13), (s, side * 1.36, top - 0.28), BEAM, 0.04, tilt=-0.8 * side)]
    parts += [soft((0.24, 3.9, 0.24), (s, 0, top + 0.10), BEAM, 0.06), soft((1.2, 0.16, 0.16), (s + 0.5, 1.62, top + 0.22), BEAM, 0.04), soft((1.2, 0.16, 0.16), (s + 0.5, -1.62, top + 0.22), BEAM, 0.04)]
    parts += [put(p, (s + 0.1, 0, 0), math.pi / 2) for p in boards(2.1, 0.75, top + 0.30, top + 0.95, thick=0.09) + [snow_roof(2.12, 0.82, top + 0.36, top + 1.03, 0.34, 0.14, parts=3)]]
    for at, side, colour in ((8.0, -1, RED), (13.4, -1, FISH), (10.8, 1, YELLOW)):
        parts += [put(p, (at, side * ROPES, high(at) - 0.10), 0 if side < 0 else math.pi) for p in cabin(colour)]
    for p in parts:
        put(p, (FROM[0], FROM[1], 0), turn)
    return done("cable", parts, 0.0)


# --- harbour ---

def wave_wall(long_, low, high, count, what, deep=0.07):
    """A wall of folded metal in the plane y = 0, seen from -Y."""
    xs, ys = [], []
    step = long_ / count
    for i in range(count):
        for k, y in ((0.0, 0.0), (0.30, 0.0), (0.45, -deep), (0.85, -deep)):
            xs.append(-long_ / 2 + (i + k) * step)
            ys.append(y)
    xs.append(long_ / 2)
    ys.append(0.0)
    points = [(x, y, z) for z in (low, high) for x, y in zip(xs, ys, strict=True)]
    n = len(xs)
    part = _object("wall", points, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], M(what))
    mark(part, "shade", lambda p: 0.30 if p.y > -deep / 2 else 0.0)
    return part


def container():
    """The colour comes from the game (TINT), so everything of it is painted white and grey."""
    metal, frame = ("metal", "#f4f4f4"), ("frame", "#dcdcdc")
    x, y, z = 3.0, 1.25, 2.5
    paint = [put(wave_wall(2 * x - 0.24, 0.12, z - 0.12, 13, metal), (0, -y + 0.09, 0)), put(wave_wall(2 * x - 0.24, 0.12, z - 0.12, 13, metal), (0, y - 0.09, 0), math.pi), put(wave_wall(2 * y - 0.24, 0.12, z - 0.12, 5, metal), (-x + 0.09, 0, 0), -math.pi / 2)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            paint.append(soft((0.20, 0.20, z), (sx * (x - 0.09), sy * (y - 0.09), z / 2), frame, 0.04))
        for h in (0.09, z - 0.09):
            paint.append(box((0.16, 2 * y - 0.3, 0.17), (sx * (x - 0.09), 0, h), frame))
    for sy in (-1, 1):
        for h in (0.09, z - 0.09):
            paint.append(box((2 * x - 0.3, 0.16, 0.17), (0, sy * (y - 0.09), h), frame))
    paint.append(_object("top", [(-x + 0.1, -y + 0.1, z - 0.05), (x - 0.1, -y + 0.1, z - 0.05), (x - 0.1, y - 0.1, z - 0.05), (-x + 0.1, y - 0.1, z - 0.05)], [(0, 1, 2, 3)], M(metal)))
    for s in (-1, 1):  # the doors
        paint.append(soft((0.08, 1.02, 2.1), (x - 0.08, s * 0.54, z / 2), metal, 0.03))
    for p in paint:
        mark(p, "alpha", TINT)
    rest = [box((2 * x - 0.4, 2 * y - 0.4, 0.5), (0, 0, -0.18), DARK)]
    for s in (-1, 1):
        rest += [log((x, s * 0.30, 0.25), (x, s * 0.30, 2.25), 0.03, STEEL, 5), log((x, s * 0.78, 0.25), (x, s * 0.78, 2.25), 0.03, STEEL, 5), box((0.07, 0.34, 0.07), (x + 0.02, s * 0.42, 1.12), IRON)]

    def snow(u, v):  # a thin blanket on a part of the roof, so another one can stand on top
        a = TAU * u
        k = (1.0, 0.94, 0.0)[round(v * 2)]
        r = 1.0 + 0.10 * math.sin(3 * a) + 0.06 * math.sin(5 * a + 1)
        return (0.25 + 2.35 * k * r * math.copysign(abs(math.cos(a)) ** 0.6, math.cos(a)), min(1.12, max(-1.12, 1.02 * k * r * math.copysign(abs(math.sin(a)) ** 0.6, math.sin(a)))), z + (-0.06, 0.04, 0.07)[round(v * 2)])
    rest.append(sheet("snow", snow, 18, 2, M(SNOW), closed=True))
    for bx, by, a, b in ((-1.6, -1.25, 1.1, 0.26), (1.3, -1.25, 0.8, 0.22), (0.4, 1.25, 1.7, 0.24), (-3.0, 0.3, 0.24, 0.8)):
        rest.append(blob("drift", (a, b, 0.24), (bx, by, -0.02), M(SNOW), around=8, rings=4))
    return done("container", paint + rest)


def lattice(a, b, wide0, wide1, floors, what, thick=0.055, up=(0, 1, 0)):
    """A square lattice of steel from a to b."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    side = np.cross(d, up)
    side /= np.linalg.norm(side)
    top = np.cross(side, d)

    def corner(k, i):
        t = i / floors
        w = wide0 + (wide1 - wide0) * t
        sx, sy = ((-1, -1), (1, -1), (1, 1), (-1, 1))[k % 4]
        return tuple(a + (b - a) * t + (side * sx + top * sy) * w)
    out = [log(corner(k, 0), corner(k, floors), thick * 1.5, what, 5) for k in range(4)]
    for i in range(floors):
        for k in range(4):
            out.append(log(corner(k, i + (k + i) % 2), corner(k + 1, i + 1 - (k + i) % 2), thick * 0.8, what, 3))
            if i:
                out.append(log(corner(k, i), corner(k + 1, i), thick * 0.8, what, 3))
    return out


def crane():
    parts = [soft((2.25, 2.25, 0.95), (0, 0, 0.05), STONE, 0.12), soft((1.9, 1.9, 0.18), (0, 0, 0.58), STONE2, 0.06)]
    parts += lattice((0, 0, 0.6), (0, 0, 6.6), 0.78, 0.66, 5, YELLOW)
    parts += [soft((0.95, 0.95, 5.6), (0, 0, 3.4), AMBER, 0.05)]  # a core, so nobody looks through what stops snowballs
    for k in range(6):
        parts.append(box((0.42, 0.06, 0.05), (0, -0.52, 1.0 + k * 0.9), IRON))
    parts += [turned([(0.95, 6.5), (1.02, 6.6), (1.02, 6.78), (0.80, 6.88)], IRON, 14), soft((2.5, 1.5, 0.24), (0.25, 0, 6.98), AMBER, 0.06),
              soft((1.15, 1.45, 1.45), (0.10, 0, 7.75), YELLOW, 0.12), soft((1.0, 1.25, 1.0), (1.25, 0, 7.55), STEEL, 0.10)]
    # the cabin with windows
    for turn, w in ((0, 0.80), (180, 0.80), (270, 1.05)):
        off = 0.73 if turn % 180 == 0 else 0.50
        parts.append(around_z(soft((w + 0.12, 0.06, 0.78), (0, -off, 7.88), IRON, 0.03), turn, (0.10, 0, 0)))
        parts.append(around_z(_object("pane", [(-w / 2, -off - 0.035, 7.56), (w / 2, -off - 0.035, 7.56), (w / 2, -off - 0.035, 8.20), (-w / 2, -off - 0.035, 8.20)], [(0, 1, 2, 3)], M(GLASS)), turn, (0.10, 0, 0)))
    parts += [blob("snow", (0.72, 0.84, 0.24), (0.12, 0, 8.48), M(SNOW), around=12, rings=5), blob("snow", (0.60, 0.72, 0.20), (1.28, 0, 8.05), M(SNOW), around=10, rings=5)]
    # the arm goes up to the left, held by two ropes over a mast
    tip = (-6.9, 0, 10.4)
    parts += lattice((-0.55, 0, 7.45), tip, 0.34, 0.16, 6, YELLOW, 0.045)
    for s in (-1, 1):
        parts += [log((0.55, s * 0.42, 8.3), (0.55, s * 0.12, 10.05), 0.07, YELLOW, 5), log((0.55, s * 0.12, 10.05), (tip[0] + 0.3, s * 0.12, tip[2] + 0.10), 0.03, IRON, 3), log((0.55, s * 0.12, 10.05), (1.6, s * 0.45, 8.0), 0.03, IRON, 3)]
    parts += [put(turned([(0.20, -0.10), (0.32, -0.13), (0.24, 0.0), (0.32, 0.13), (0.20, 0.10), (0.0, 0.09)], RED, 10), tip, 0, 1, math.pi / 2), blob("top", (0.17, 0.17, 0.17), (0.55, 0, 10.12), M(RED), around=8, rings=5)]
    for k in (0.3, 0.62):
        parts.append(blob("snow", (0.75, 0.20, 0.13), (-0.55 + (tip[0] + 0.55) * k, 0, 7.45 + (tip[2] - 7.45) * k + 0.36), M(SNOW), rot=(0, 0.435, 0), around=8, rings=4))
    x = tip[0] - 0.22
    parts += [log((x, 0, 10.4), (x, 0, 5.9), 0.03, IRON, 4), blob("ball", (0.22, 0.22, 0.26), (x, 0, 5.85), M(RED), around=8, rings=6),
              tube("hook", [(x, 0, 5.65), (x, 0, 5.42), (x + 0.16, 0, 5.27), (x + 0.05, 0, 5.12), (x - 0.12, 0, 5.22)], 0.05, M(STEEL), around=5, steps=1, up=(0, 1, 0))]
    # a crate in a sling
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(log((x, 0, 5.16), (x + 0.55 * sx, 0.55 * sy, 4.42), 0.025, ROPE, 3))
    parts += [soft((1.15, 1.15, 0.95), (x, 0, 3.95), PLANKS[0], 0.06), blob("snow", (0.56, 0.56, 0.15), (x, 0, 4.43), M(SNOW), around=8, rings=4)]
    for z in (3.55, 4.33):
        parts.append(soft((1.24, 1.24, 0.15), (x, 0, z), BEAM, 0.04))
    for a in (0.3, 1.9, 3.4, 5.0):
        parts.append(blob("drift", (0.75, 0.34, 0.26), (1.22 * math.sin(a), -1.22 * math.cos(a), -0.02), M(SNOW), rot=(0, 0, a), around=8, rings=4))
    return done("crane", parts)


def lighthouse():
    n = 20
    parts = [turned([(2.42, -0.4), (2.40, 0.34), (2.30, 0.46), (2.10, 0.46)], STONE2, n), turned([(2.36, 0.40), (2.26, 0.56), (2.0, 0.60)], SNOW, n, 0.10, 7)]
    edges = [0.45, 1.95, 3.40, 4.80, 6.15, 7.45]

    def wide(z):
        return 1.42 + 0.84 * (1 - z / 7.6) ** 1.25
    for i, (a, b) in enumerate(zip(edges, edges[1:])):
        out = 0.0 if i % 2 else 0.035
        parts.append(turned([(wide(a) + out, a), (wide((a + b) / 2) + out, (a + b) / 2), (wide(b) + out, b)], WHITE if i % 2 else RED, n))
    # the gallery
    parts += [turned([(1.44, 7.30), (1.62, 7.45), (1.95, 7.70)], WHITE, n), turned([(1.95, 7.66), (2.06, 7.70), (2.06, 7.86), (1.2, 7.90)], STONE2, n), turned([(2.03, 7.84), (1.97, 7.97), (1.70, 7.99), (1.55, 7.86)], SNOW, n, 0.08, 6)]
    for i in range(12):
        a = TAU * i / 12
        c, s = math.cos(a), math.sin(a)
        parts.append(log((1.94 * c, 1.94 * s, 7.80), (1.94 * c, 1.94 * s, 8.52), 0.04, IRON, 4))
    parts += [circle(1.94, 8.52, 16, 0.055, RED), circle(1.94, 8.20, 16, 0.03, IRON, 3)]
    # the light
    parts += [turned([(1.18, 7.86), (1.18, 8.22), (1.08, 8.28)], RED, 14), mark(turned([(1.0, 8.24), (1.02, 8.9), (1.0, 9.58)], ("glowlight", "#ffe07a"), 14), "shade", 0.0)]
    for i in range(7):
        a = TAU * i / 7
        parts.append(log((1.04 * math.cos(a), 1.04 * math.sin(a), 8.24), (1.04 * math.cos(a), 1.04 * math.sin(a), 9.60), 0.045, IRON, 4))
    parts += [circle(1.05, 8.92, 14, 0.03, IRON, 3), turned([(1.0, 9.56), (1.36, 9.56), (1.38, 9.68), (1.18, 10.05), (0.76, 10.42), (0.18, 10.66)], RED, 16), turned([(1.17, 9.98), (1.12, 10.20), (0.74, 10.54), (0.20, 10.78), (0.0, 10.80)], SNOW, 16, 0.16, 5),
              blob("ball", (0.20, 0.20, 0.20), (0, 0, 10.88), M(RED), around=8, rings=6), turned([(0.05, 11.0), (0.0, 11.35)], IRON, 5)]
    # door, steps and windows
    parts += [put(p, (0, -wide(1.2) - 0.05, 0.42)) for p in door(1.05, 1.66, LOGS)] + [put(arch(1.36, 1.92, 0, 0, 0.12, STONE), (0, -wide(1.2) - 0.03, 0.42))]
    parts += [soft((1.7, 0.60, 0.80), (0, -2.44, 0.02), STONE, 0.07), soft((1.9, 0.50, 0.50), (0, -2.78, -0.02), STONE2, 0.07)]
    for turn, z in ((0, 4.1), (0, 5.6), (120, 2.7), (120, 5.4), (240, 3.9), (240, 6.5)):
        lean = math.atan2(wide(z - 0.4) - wide(z + 0.4), 0.8)
        for p in window(0.42, 0.62, (0, 0, 0)):
            parts.append(around_z(put(p, (0, -wide(z) - 0.02, z), 0, 1, -lean), turn))
    for a in (0.75, 1.7, 2.6, 3.6, 4.5, 5.5):
        parts.append(blob("drift", (0.95, 0.36, 0.38), (2.36 * math.sin(a), -2.36 * math.cos(a), -0.03), M(SNOW), rot=(0, 0, a), around=9, rings=4))
    return done("lighthouse", parts, 0.10)


def pier():
    parts = []
    n = 12
    for i in range(n):
        x = -3 + 6 * (i + 0.5) / n
        parts.append(box((6 / n - 0.03, 2.2 + 0.10 * math.sin(i * 2.3), 0.17), (x, 0.03 * math.sin(i * 4.1), 0.665), PLANKS[(i * 2 + i // 4) % 3], turn=0.012 * math.sin(i * 1.7)))
    for y in (-0.80, 0.80):
        parts.append(box((5.9, 0.20, 0.24), (0, y, 0.46), DARK))
    for k, x in enumerate((-2.8, 0.0, 2.8)):
        parts.append(box((0.18, 2.2, 0.20), (x, 0, 0.26), DARK))
        for y in (-1.06, 1.06):
            tall = 1.36 - 0.10 * ((k + (y > 0)) % 2)
            parts += [turned_at([(0.17, -3.2), (0.165, 0.2), (0.15, tall)], LOGS[(k + (y > 0)) % 3], 8, (x, y, 0)), turned_at([(0.15, tall - 0.04), (0.20, tall + 0.02), (0.14, tall + 0.11), (0.0, tall + 0.14)], SNOW, 8, (x, y, 0)),
                      turned_at([(0.24, -0.06), (0.21, 0.06), (0.15, 0.12)], ICE, 8, (x, y, 0))]
            parts.append(turned_at([(0.15, 0.94), (0.20, 0.98), (0.165, 1.02), (0.20, 1.06), (0.15, 1.10)], ROPE, 8, (x, y, 0)))
    # crossed boards below, a coil of rope and snow on top
    for y in (-1.0, 1.0):
        for s in (-1, 1):
            parts.append(log((s * 0.15, y, -0.9), (s * 2.7, y, 0.35), 0.07, DARK, 4))
    for r, z in ((0.26, 0.80), (0.24, 0.89), (0.18, 0.97)):
        parts.append(put(circle(r, z, 9, 0.05, ROPE, 4), (2.2, 0.70, 0)))
    for x, y, a, b in ((-1.6, 0.75, 0.75, 0.32), (0.9, -0.80, 0.9, 0.26), (2.5, -0.55, 0.42, 0.5), (-2.6, -0.7, 0.34, 0.4)):
        parts.append(blob("snow", (a, b, 0.09), (x, y, 0.76), M(SNOW), around=9, rings=4))
    return done("pier", parts, 0.0)


def bridge():
    """18 m long; one walks at the height 0, the rails are low and thin. Red like in the picture, for the way to the sweets."""
    half, wide = 9.0, 1.7
    parts = []
    n = 30
    for i in range(n):
        x = -half + 2 * half * (i + 0.5) / n
        parts.append(box((2 * half / n - 0.05, 2 * wide - 0.14, 0.16), (x, 0, -0.085 + 0.012 * (i % 2)), PLANKS[(i * 2 + i // 5) % 3]))
    beam = ("redwood", "#c9402f")

    def rise(x):
        return 1 - (x / half) ** 2
    for y in (-1, 1):
        # a deep beam that bends upwards below, so the bridge looks like an arch
        def side(u, v, y=y):
            x = -half + 2 * half * u
            low = -0.55 - 1.75 * (1 - rise(x) ** 0.55)
            return (x, y * (wide - 0.06 + (0.08 if 0.2 < v < 0.8 else 0.0)), low + (0.02 - low) * v)
        wall = sheet("beam", side, 16, 3, M(RED), both=True)
        parts.append(mark(wall, "shade", lambda p: 0.28 if p.z < -0.45 else 0.0))
        for z, r, what in ((0.46, 0.055, RED), (0.24, 0.035, WHITE)):
            parts.append(tube("rail", [(x, y * wide, (z + 0.30 * rise(x)) if z > 0.3 else z + 0.14 * rise(x)) for x in np.linspace(-half + 0.1, half - 0.1, 13)], r, M(what), around=5, steps=1))
        parts.append(tube("snow", [(x, y * wide, 0.52 + 0.30 * rise(x) + 0.012 * math.sin(x * 3)) for x in np.linspace(-half + 0.5, half - 0.5, 15)], [0.03] + [0.055, 0.07] * 6 + [0.06, 0.03], M(SNOW), around=5, steps=1))
        for i in range(9):
            x = -half + 0.15 + (2 * half - 0.3) * i / 8
            end = i in (0, 8)
            top = 0.95 if end else 0.50 + 0.30 * rise(x)
            parts.append(soft((0.24, 0.24, top + 0.6), (x, y * wide, (top - 0.6) / 2), RED, 0.05) if end else box((0.11, 0.11, top + 0.3), (x, y * wide, (top - 0.3) / 2), RED))
            if end:
                parts.append(blob("cap", (0.19, 0.19, 0.12), (x, y * wide, 1.0), M(SNOW), around=8, rings=4))
        for x, long_ in ((-6.2, 0.35), (-3.4, 0.25), (-0.5, 0.4), (2.4, 0.3), (5.6, 0.38)):
            parts.append(icicle((x, y * (wide - 0.02), -0.55 - 1.75 * (1 - rise(x) ** 0.55) + 0.04), long_, 0.07))
    for x in (-5.4, 0.0, 5.4):  # legs in the water
        for y in (-1.25, 1.25):
            parts.append(turned_at([(0.22, -5.6), (0.19, -0.2)], BEAM, 7, (x, y, 0)))
        parts += [log((x, -1.25, -2.3), (x, 1.25, -0.7), 0.09, DARK, 5), log((x, 1.25, -2.3), (x, -1.25, -0.7), 0.09, DARK, 5), box((0.26, 3.2, 0.26), (x, 0, -0.35), DARK)]
    for x, y, a, b in ((-7.6, 1.1, 1.0, 0.45), (-4.0, -1.2, 1.2, 0.36), (-0.6, 1.25, 1.3, 0.32), (3.2, -1.2, 1.0, 0.36), (6.6, 1.2, 1.3, 0.36), (8.2, -1.1, 0.7, 0.45)):
        parts.append(blob("snow", (a, b, 0.10), (x, y, -0.01), M(SNOW), around=9, rings=4))
    return done("bridge", parts, 0.0, dirt=0.0)


if __name__ == "__main__":
    build({"observatory": observatory, "station": station, "cable": cable, "container": container, "crane": crane, "lighthouse": lighthouse, "pier": pier, "bridge": bridge})
