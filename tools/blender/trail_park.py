"""The amusement park of the trail (docs/references/trail_lands.jpg, upper right): the striped tent, the big wheel (it turns in the game), balloons, bulbs on striped poles,
the popcorn cart and the gate of candy canes with a red bow.
Usage: tools/blender/build.sh "trail_park.py [land_park] [gate_park] [wheel_trail] [seat_trail]". Axes and the empty strip: trail_kit.py."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from floe_kit import M, SNOW, TINT, put  # noqa: E402
from floe_north import TAU, done, mark, soft, turned  # noqa: E402
from floe_park import CREAM, LILAC, OAK, PINK, RED, RED2, TEAL, YELLOW, around, beam, bulb, lump, pennant, plate, wedges  # noqa: E402
from shapes import _object, blob, tube  # noqa: E402
from slide_kit import log  # noqa: E402
from trail_kit import Land, boulder, build, far_fir, fir, garland, gate_place, little_flag, note, smooth, wave  # noqa: E402

GOLD, GOLD2 = ("pgold", "#ffd04e"), ("pgold2", "#f0ae35")
LIGHTS = (("glowb0", "#ff6b6b"), ("glowb1", "#ffd24a"), ("glowb2", "#5fd0f2"), ("glowb3", "#7fdc7a"), ("glowb4", "#ff9ac0"))
BALLOONS = (("bal0", "#f0626a"), ("bal1", "#ffc53d"), ("bal2", "#45b8dc"), ("bal3", "#9c7be0"), ("bal4", "#f58a3c"), ("bal5", "#f47fae"))
TENT_RED, TENT_YELLOW = ("tentred", "#e8534e"), ("tentyellow", "#ffcf5c")
STEEL = ("wheelviolet", "#9a72cc")
STEEL2 = ("wheelviolet2", "#7f58b4")
AXLE = 4.0
RIM = 2.75


def candy(points, r, turns=3.0, stripes=1, fine=6, sides=6):
    """A stick along the points (in one plane x-z) with red and white stripes that wind around it: sides: of the stick, half of them red."""
    pts = [np.array(p, float) for p in points]
    far = np.concatenate([[0], np.cumsum([np.linalg.norm(b - a) for a, b in zip(pts, pts[1:])])])
    steps = max(4, round(turns * fine))
    n, own = sides, sides // 2 // stripes
    rings = []
    for j in range(steps + 1):
        s = far[-1] * j / steps
        p, q, o = (np.array([np.interp(k, far, [w[i] for w in pts]) for i in range(3)]) for k in (s, min(far[-1], s + 0.12), max(0.0, s - 0.12)))
        d = (q - o) / np.linalg.norm(q - o)
        side = np.cross((0, 1, 0), d)
        rings.append([tuple(p + r * (side * math.cos(a) + np.array((0, 1, 0)) * math.sin(a))) for a in (TAU * (i / n + turns * j / steps) for i in range(n))])
    parts = []
    for c, what in enumerate((RED, ("white", "#ffffff"))):
        verts, faces = [], []
        for i in range(stripes):
            k = (i * 2 + c) * own
            at = len(verts)
            verts += [ring[(k + m) % n] for ring in rings for m in range(own + 1)]
            faces += [(at + j * (own + 1) + m, at + j * (own + 1) + m + 1, at + (j + 1) * (own + 1) + m + 1, at + (j + 1) * (own + 1) + m) for j in range(steps) for m in range(own)]
        part = _object("candy", verts, faces, M(what))
        f = part.data.polygons[0]
        if f.normal.dot(f.center - (part.data.vertices[0].co * 0 + type(f.center)(tuple((pts[0] + (pts[1] - pts[0]) * 0.02))))) < 0:
            part.data.flip_normals()
        parts.append(part)
    parts.append(blob("tip", (r * 0.98, r * 0.98, r * 0.98), tuple(pts[-1]), M(("white", "#ffffff")), around=8, rings=4))
    return parts


def tent():
    """Twelve sides in stripes, a bent roof with a scalloped edge, an open door to -Y."""
    n, r, high, top = 16, 2.6, 2.05, 4.75
    colors = (TENT_RED, TENT_YELLOW)
    parts = []

    def wall(u, v):
        a = TAU * u - math.pi / 2
        w = r * (1.10 - 0.10 * v)
        return (w * math.cos(a), w * math.sin(a), -0.1 + (high + 0.1) * v)
    door = 1.45 / n

    def front(z):
        return -r * (1.10 - 0.10 * (z + 0.1) / (high + 0.1))
    stripes = [((i + 0.0) / n, (i + 1.0) / n, 2, colors[i % 2]) for i in range(n)]
    parts += [mark(p, "shade", lambda q: 0.30 * smooth((q.z - high + 0.75) / 0.45)) for p in wedges(wall, stripes, 4, lambda c: (c.x, c.y, 0.1))]
    dark = [wall(u, v) for u, v in ((-door, 0), (door, 0), (door * 0.5, 0.72), (0, 0.92), (-door * 0.5, 0.72))]
    parts.append(plate([(x * 0.96, front(z) - 0.05, z) for x, y, z in dark], ("tentdark", "#7c2f38"), (0, -1, 0)))
    parts.append(plate([(x * 0.55, front(z * 0.72) - 0.09, z * 0.72) for x, y, z in dark], ("tentdark2", "#5c2230"), (0, -1, 0)))
    for s in (-1, 1):  # the cloth of the door thrown to the sides
        a, b, c, d = wall(s * door * 1.35, 0), wall(s * door * 0.62, 0.10), wall(s * door * 0.72, 0.45), wall(0.0, 1.0)
        e = wall(s * door * 1.35, 0.55)
        parts.append(plate([(p[0], front(p[2]) - 0.10 - 0.02 * k, p[2]) for k, p in enumerate((a, b, c, d, e))], (TENT_RED, TENT_YELLOW)[s > 0], (0, -1, 0)))

    def roof(u, v):
        a = TAU * u - math.pi / 2
        q = (1 - v) ** 1.25
        w = 0.05 + (r + 0.28) * q
        return (w * math.cos(a), w * math.sin(a), high - 0.03 + (top - high) * (1 - q ** 0.72))
    parts += wedges(roof, [(i / n, (i + 1) / n, 1, colors[i % 2]) for i in range(n)], 6, lambda c: (c.x, c.y, 2.0))
    for i in range(n):  # the scalloped edge
        a0, a1 = TAU * i / n - math.pi / 2, TAU * (i + 1) / n - math.pi / 2
        points = []
        for k in range(5):
            t = k / 4
            a = a0 + (a1 - a0) * t
            w = (r + 0.31)
            points.append((w * math.cos(a), w * math.sin(a), high - 0.03 - 0.36 * math.sin(math.pi * t) ** 0.6))
        top_ = [(1.0 * (r + 0.30) * math.cos(a), (r + 0.30) * math.sin(a), high + 0.02) for a in (a1, a0)]
        parts.append(mark(plate(points + top_, colors[(i + 1) % 2], (math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2), 0)), "shade", 0.04))
    parts += [log((0, 0, top - 0.15), (0, 0, top + 1.0), 0.05, OAK[1], 5), blob("ball", (0.11, 0.11, 0.11), (0, 0, top + 1.03), M(GOLD), around=7, rings=5), pennant((0.03, 0, top + 0.95), 0.75, 0.42, RED)]
    for a in (-2.35, -0.80, 0.4, 2.7):  # ropes and pegs
        top_ = ((r + 0.25) * math.cos(a), (r + 0.25) * math.sin(a), high - 0.05)
        foot = ((r + 1.35) * math.cos(a), (r + 1.35) * math.sin(a), 0.10)
        parts += [log(top_, foot, 0.022, ("rope", "#b98a55"), 3), log((foot[0], foot[1], -0.1), (foot[0] * 1.03, foot[1] * 1.03, 0.30), 0.055, OAK[1], 5)]
    for a in np.linspace(-0.9, 3.9, 9):
        parts.append(lump((0.75, 0.32, 0.20), ((r + 0.32) * math.cos(a), (r + 0.32) * math.sin(a), 0), (0, 0, a + math.pi / 2), 8))
    return done("tent", parts, 0.08)


def striped_post(high=2.6, r=0.13):
    """A white and red pole with a golden ball."""
    parts = candy([(0, 0, -0.2), (0, 0, high)], r, high * 1.75)
    parts += [turned([(0.19, high - 0.05), (0.20, high + 0.04), (0.10, high + 0.08)], GOLD2, 8), blob("ball", (0.22, 0.22, 0.22), (0, 0, high + 0.24), M(GOLD), around=9, rings=6), turned([(0.42, -0.05), (0.30, 0.09), (0.08, 0.15)], SNOW, 8)]
    return done("post", parts, 0.05)


def lamp_bulb(p, what):
    """A coloured lamp under its little cap."""
    return [put(turned([(0.0, -0.36), (0.10, -0.26), (0.115, -0.17), (0.06, -0.07)], what, 6), tuple(p)), put(turned([(0.065, -0.09), (0.05, 0.0)], ("cap", "#4c5a68"), 4), tuple(p))]


def balloons(count=6, seed=0, pot=True):
    parts = []
    spots = ((0.0, -0.10, 2.10), (-0.42, 0.05, 2.25), (0.42, 0.08, 2.22), (-0.22, 0.12, 2.72), (0.24, 0.10, 2.70), (-0.02, -0.28, 2.42), (0.55, -0.12, 1.85))
    for i in range(count):
        x, y, z = spots[i]
        what = BALLOONS[(i + seed) % 6]
        parts.append(tube("string", [(0, 0, 0.42), (x * 0.45, y * 0.5, 1.1), (x, y, z - 0.42)], 0.012, M(("string", "#7d8794")), around=3, steps=1))
        parts += [put(turned([(0.0, -0.42), (0.07, -0.40), (0.16, -0.31), (0.31, -0.08), (0.335, 0.08), (0.24, 0.29), (0.0, 0.37)], what, 10), (x, y, z)),
                  mark(blob("shine", (0.055, 0.03, 0.10), (x - 0.13, y - 0.255, z + 0.14), M(("shine", "#ffffff")), rot=(0.3, 0.4, 0), around=5, rings=3), "shade", 0.0)]
    if pot:
        parts += [turned([(0.0, 0.0), (0.21, 0.0), (0.27, 0.34), (0.33, 0.35), (0.33, 0.46), (0.25, 0.46), (0.0, 0.42)], ("pot", "#c77a4c"), 10), lump((0.28, 0.28, 0.08), (0, 0, 0.44), n=8)]
    for i in range(count):
        layer = parts[i * 3 + 1]
        mark(layer, "alpha", 0.0)
    return done("balloons", parts, 0.05, moves=lambda p: 0.55 * smooth((p.z - 0.6) / 1.6))


def cart():
    """The popcorn stand: 2.7 m high, so it stands behind the path."""
    parts = [soft((1.7, 1.05, 0.16), (0, 0, 0.42), OAK[1], 0.04)]
    n = 7
    for i in range(n):  # the striped box
        x = -0.80 + 1.60 * (i + 0.5) / n
        what = (RED, YELLOW)[i % 2]
        for s in (-1, 1):
            parts.append(mark(plate([(x - 0.8 / n, s * 0.50, 0.46), (x + 0.8 / n, s * 0.50, 0.46), (x + 0.8 / n, s * 0.50, 1.08), (x - 0.8 / n, s * 0.50, 1.08)], what, (0, s, 0)), "shade", lambda p: 0.12 if p.z < 0.6 else 0.0))
    for s in (-1, 1):
        for i in range(4):
            y = -0.5 + (i + 0.5) / 4
            parts.append(plate([(s * 0.80, y - 0.125, 0.46), (s * 0.80, y + 0.125, 0.46), (s * 0.80, y + 0.125, 1.08), (s * 0.80, y - 0.125, 1.08)], (RED, YELLOW)[i % 2], (s, 0, 0)))
    parts += [soft((1.95, 1.25, 0.12), (0, 0, 1.13), CREAM, 0.05), soft((0.5, 0.06, 0.34), (0.05, -0.53, 0.78), CREAM, 0.03), blob("corn", (0.13, 0.03, 0.12), (0.05, -0.57, 0.80), M(YELLOW), around=7, rings=4)]
    for x in (-0.84, 0.84):
        for y in (-0.5, 0.5):
            parts.append(log((x, y, 1.15), (x, y, 2.15), 0.045, OAK[1], 5))
    # paper cups full of popcorn
    for x, y, s in ((-0.50, -0.25, 1.0), (-0.12, -0.32, 0.85), (0.46, -0.22, 1.1), (0.18, 0.15, 1.0)):
        for k in range(8):
            a, b = TAU * k / 8, TAU * (k + 1) / 8
            parts.append(plate([(x + 0.11 * s * math.cos(a), y + 0.11 * s * math.sin(a), 1.19), (x + 0.11 * s * math.cos(b), y + 0.11 * s * math.sin(b), 1.19), (x + 0.16 * s * math.cos(b), y + 0.16 * s * math.sin(b), 1.19 + 0.34 * s), (x + 0.16 * s * math.cos(a), y + 0.16 * s * math.sin(a), 1.19 + 0.34 * s)],
                               (RED, ("white", "#ffffff"))[k % 2], (math.cos((a + b) / 2), math.sin((a + b) / 2), 0)))
        for k in range(5):
            a = TAU * k / 5
            q = 0.0 if k == 0 else 0.09 * s
            parts.append(blob("pop", (0.075, 0.075, 0.065), (x + q * math.cos(a), y + q * math.sin(a), 1.22 + 0.34 * s + (0.05 if k == 0 else 0)), M(("popcorn", "#fff0bd")), around=5, rings=3))
    m = 9
    for s in (-1, 1):  # the awning
        for i in range(m):
            x0, x1 = -1.02 + 2.04 * i / m, -1.02 + 2.04 * (i + 1) / m
            what = (RED, YELLOW)[i % 2]
            parts.append(plate([(x0, s * 0.72, 2.12), (x1, s * 0.72, 2.12), (x1, 0, 2.52), (x0, 0, 2.52)], what, (0, s, 1)))
            mid = (x0 + x1) / 2
            parts.append(plate([(x0, s * 0.73, 2.13), (x1, s * 0.73, 2.13), (x1, s * 0.73, 1.98), (mid + 0.05, s * 0.73, 1.88), (mid - 0.05, s * 0.73, 1.88), (x0, s * 0.73, 1.98)], what, (0, s, 0)))
    parts += [plate([(-1.0, -0.70, 2.11), (1.0, -0.70, 2.11), (1.0, 0.70, 2.11), (-1.0, 0.70, 2.11)], OAK[2], (0, 0, -1)), blob("snow", (1.10, 0.66, 0.30), (0, 0.04, 2.46), M(SNOW), around=16, rings=7), blob("snow2", (0.55, 0.36, 0.14), (-0.45, -0.38, 2.36), M(SNOW), rot=(0.4, 0, 0), around=9, rings=5)]
    for x in (-1.02, 1.02):
        parts.append(plate([(x, -0.72, 2.12), (x, 0.72, 2.12), (x, 0, 2.52)], RED2, (x, 0, 0)))
    for y in (-0.62, 0.62):  # wheels with spokes
        ring = [(0.55 + 0.36 * math.cos(a), y, 0.38 + 0.36 * math.sin(a)) for a in np.linspace(0, TAU, 14, endpoint=False)]
        parts.append(tube("tyre", ring, 0.055, M(OAK[1]), around=5, steps=1, closed=True, up=(0, 1, 0)))
        parts += [log((0.55 - 0.34 * math.cos(a), y, 0.38 - 0.34 * math.sin(a)), (0.55 + 0.34 * math.cos(a), y, 0.38 + 0.34 * math.sin(a)), 0.028, OAK[0], 4) for a in np.linspace(0, math.pi, 4, endpoint=False)]
        parts += [blob("hub", (0.08, 0.05, 0.08), (0.55, y, 0.38), M(GOLD), around=6, rings=4), soft((0.12, 0.12, 0.50), (-0.70, y * 0.75, 0.20), OAK[1], 0.03)]
    parts += [log((-0.80, -0.35, 0.95), (-1.25, -0.35, 1.02), 0.04, OAK[1], 5), log((-0.80, 0.35, 0.95), (-1.25, 0.35, 1.02), 0.04, OAK[1], 5), log((-1.25, -0.42, 1.02), (-1.25, 0.42, 1.02), 0.05, OAK[0], 5)]
    parts += [lump((0.6, 0.35, 0.14), (-0.5, -0.55, 0), n=8), lump((0.5, 0.3, 0.16), (0.7, 0.7, 0), n=8)]
    return done("cart", parts, 0.10)


def wheel_stand():
    """The violet legs of the big wheel; the axle is at the height AXLE."""
    parts = []
    for y in (-0.62, 0.62):
        for x in (-1, 1):
            parts.append(beam((1.40 * x, 1.25 * y, 0.0), (0.12 * x, y, AXLE + 0.05), 0.30, 0.18, STEEL, 0.05))
            parts += [soft((0.62, 0.55, 0.30), (1.43 * x, 1.27 * y, 0.05), STEEL2, 0.06), lump((0.55, 0.45, 0.17), (1.48 * x, 1.40 * y, 0.04), n=9)]
        parts.append(beam((-0.76, 1.13 * y, 1.85), (0.76, 1.13 * y, 1.85), 0.14, 0.14, STEEL2, 0.03))
        s = 1 if y > 0 else -1
        parts.append(put(turned([(0.0, 0.0), (0.44, 0.0), (0.44, 0.16), (0.30, 0.18), (0.28, 0.24), (0.0, 0.26)], STEEL, 14), (0, y + 0.02 * s, AXLE), 0, 1, -s * math.pi / 2))
        parts.append(put(turned([(0.24, 0.0), (0.22, 0.05), (0.0, 0.06)], ("hubteal", "#58c9b9"), 12), (0, y + 0.28 * s, AXLE), 0, 1, -s * math.pi / 2))
        parts.append(put(turned([(0.13, 0.0), (0.0, 0.05)], YELLOW, 10), (0, y + 0.34 * s, AXLE), 0, 1, -s * math.pi / 2))
    for at in ((0.0, -0.9), (0.6, 0.9), (-0.7, 0.2)):
        parts.append(lump((0.8, 0.45, 0.14), (at[0], at[1], 0.0), n=9))
    return done("wheel_stand", parts, 0.08)


def wheel_trail():
    """The big wheel; turns round the z of the game. Eight seats hang on it (seat_trail), the first at angle 0."""
    parts = []

    def at(a, r, y):
        return (r * math.cos(a), y, r * math.sin(a))
    for y in (-0.40, 0.40):
        parts.append(tube("rim", [at(TAU * k / 32, RIM, y) for k in range(32)], 0.095, M(PINK if y < 0 else ("rimlilac", "#e77f9b")), around=5, steps=1, closed=True, up=(0, 1, 0)))
        parts.append(tube("inner", [at(TAU * k / 28, RIM - 0.42, y) for k in range(28)], 0.070, M(YELLOW), around=4, steps=1, closed=True, up=(0, 1, 0)))
        s = 1 if y > 0 else -1
        for k in range(8):
            a = TAU * k / 8
            parts.append(log(at(a, 0.2, y), at(a, RIM, y), 0.055, GOLD, 5))
            parts.append(bulb(at(a + TAU / 16, RIM, y + 0.07 * s), (0, s, 0), 0.115, LIGHTS[k % 5], 6))
    for k in range(8):
        a = TAU * k / 8
        parts.append(log(at(a, RIM, -0.44), at(a, RIM, 0.44), 0.06, GOLD2, 5))
    parts.append(put(turned([(0.0, -0.5), (0.34, -0.5), (0.34, 0.5), (0.0, 0.5)], PINK, 12), (0, 0, 0), 0, 1, math.pi / 2))
    note("park", [{"model": "wheel_trail", "at": [25.6, AXLE, -7.9], "turn": -0.20, "spin": 0.3, "seats": {"model": "seat_trail", "count": 8, "radius": RIM}}])
    return done("wheel_trail", parts, 0.0)


def seat_trail():
    """Hangs from the origin and stays upright. The bowl and the roof take the colour of the game (TINT)."""
    white = ("tinted", "#ffffff")
    own = [turned([(0.0, -1.16), (0.26, -1.13), (0.42, -0.98), (0.47, -0.76), (0.40, -0.74)], white, 10), turned([(0.50, -0.30), (0.46, -0.24), (0.27, -0.09), (0.0, -0.02)], white, 10)]
    for p in own:
        mark(p, "alpha", TINT)
    parts = own + [turned([(0.42, -0.80), (0.0, -0.86)], OAK[2], 10), turned([(0.485, -0.81), (0.50, -0.76), (0.47, -0.72)], GOLD, 10)]
    parts += [log(around(TAU * k / 4 + 0.6, 0.42, -0.76), around(TAU * k / 4 + 0.6, 0.40, -0.26), 0.022, GOLD2, 3) for k in range(4)]
    parts += [turned([(0.36, -0.15), (0.24, -0.02), (0.0, 0.05)], SNOW, 9, 0.12, 4), turned([(0.0, -0.32), (0.47, -0.29)], CREAM, 10)]
    return done("seat_trail", parts, 0.0)


def land_park():
    def hills(x, z):
        return smooth((-z - 11.0) / 7.0) * (0.8 * math.sin(x * 0.27 + 2.0) - 0.5) + smooth((-z - 6.0) / 4.0) * 0.15 * wave(x, z, 4.0)
    land = Land({"path": "#b6cdee", "edge": "#90b0e0", "lip": "#aec6ea", "shade": "#c2d4f4"}, hills, 0.9, 3.0)
    land.add(tent(), 13.8, -11.0, 0.12, 1.28, 4.3)
    land.add(wheel_stand(), 25.6, -7.9, -0.20, 1.0, 2.4)
    land.add(cart(), 5.6, -5.0, 0.30, 1.12, 1.4)
    for x, z, k, turn, size in ((8.6, -5.2, 6, 0.2, 1.15), (19.4, -7.7, 7, 1.0, 1.25), (33.0, -7.7, 6, 0.5, 1.2), (2.6, -5.2, 5, 2.0, 1.1)):
        land.add(balloons(k, int(x)), x, z, turn, size, 0.7)
    # striped poles with bulbs: in front of the tent, by the wheel, and low ones on the side of the player
    line = ((18.2, -7.0), (21.6, -4.8), (25.2, -3.6), (28.8, -4.9), (31.6, -7.0), (35.2, -8.0), (38.0, -6.8))
    posts = [(9.9, -5.4)] + list(line)
    for x, z in posts:
        land.add(striped_post, x, z, x, 1.0, 0.7)

    def lights(a, b, y, sag, count, shift):
        p, q = ((x, -z, land.height(x, z) + y) for x, z in (a, b))
        land.raw("lights", garland(p, q, sag, [LIGHTS[(i + shift) % 5] for i in range(count)], lamp_bulb))
    for i in range(len(line) - 1):
        lights(line[i], line[i + 1], 2.55, 0.75, 7, i * 2)
    lights((9.9, -5.4), (12.2, -7.4), 2.55, 0.4, 4, 1)
    far = ((17.6, -13.6), (21.8, -14.2), (29.6, -13.4), (33.8, -13.8))
    for x, z in far:
        land.add(lambda: striped_post(3.6, 0.15), x, z, x, 1.0, 0.8)
    for a, b in ((far[0], far[1]), (far[2], far[3])):
        p, q = ((x, -z, land.height(x, z) + 3.5) for x, z in (a, b))
        t = (np.array(q) - np.array(p)) / np.linalg.norm(np.array(q) - np.array(p))
        land.raw("bunting", garland(p, q, 0.6, [(RED, YELLOW, TEAL, LILAC)[i % 4] for i in range(9)], little_flag(t, 0.18, 0.42), 0.025))
    low = ((11.2, 5.2), (13.9, 3.7), (17.0, 3.8), (19.8, 5.8))
    for x, z in low:
        land.add(short_post, x, z, x, 1.0, 0.5)
    for i in range(3):
        lights(low[i], low[i + 1], 0.55, 0.16, 7, i)
    for i, (x, z) in enumerate(((32.0, 4.6), (35.0, 3.9), (3.8, 8.2))):  # little sweets by the way
        land.add(lollies, x, z, i * 1.3, 1.0, 0.5)
    big = ((1.4, -8.0, 1.05), (4.2, -9.0, 1.15), (7.8, -10.0, 1.1), (2.2, -12.4, 1.1), (20.6, -10.8, 1.1), (30.8, -10.6, 1.15), (34.2, -11.0, 1.05), (37.6, -10.6, 1.15), (38.6, -13.4, 1.1), (9.4, -13.4, 1.1))
    for i, (x, z, s) in enumerate(big):
        land.add(fir, x, z, i * 1.7, s, 1.75 * s)
    slope = ((0.9, -16.2), (3.6, -16.4), (6.2, -15.2), (8.6, -17.0), (11.8, -16.0), (15.4, -16.8), (19.4, -16.4), (23.4, -16.6), (25.4, -14.4), (27.6, -16.8), (31.6, -16.6), (35.6, -16.0), (39.0, -16.8), (36.0, -13.6))
    for i, (x, z) in enumerate(slope):
        land.add(far_fir, x, z, i * 2.1, 1.3 + 0.3 * math.sin(i * 1.9), 1.5)
    for i, (x, z, r) in enumerate(((11.4, 8.0, 0.55), (28.0, 7.6, 0.6), (37.4, 7.8, 0.5), (0.9, 7.8, 0.5))):
        land.add(boulder(r, ("stone", "#a9b2c6"), i), x, z, i, 1.0, r * 1.5)
    return land.finish()


def short_post():
    return striped_post(0.55, 0.10)


def lollies():
    """Two round sweets on sticks and a small cane, under 1 m."""
    parts = []
    for x, r, z, what in ((-0.3, 0.26, 0.66, 0), (0.28, 0.21, 0.50, 2)):
        parts.append(log((x, 0, -0.1), (x, 0, z), 0.035, ("white", "#ffffff"), 5))
        for k, (q, c) in enumerate(((1.0, BALLOONS[what]), (0.70, ("white", "#ffffff")), (0.42, BALLOONS[what + 1]))):
            parts.append(put(turned([(r * q, -0.05 - k * 0.012), (r * q, 0.05 + k * 0.012), (0.0, 0.06 + k * 0.012)], c, 12), (x, 0, z), 0, 1, math.pi / 2))
            if k:
                parts.append(put(turned([(r * q, 0.0), (0.0, 0.06 + k * 0.012)], c, 12), (x, 0, z), 0, 1, -math.pi / 2))
    parts.append(turned([(0.55, -0.05), (0.35, 0.08), (0.05, 0.13)], SNOW, 9))
    return done("lollies", parts, 0.03)


def cane(at, high, r, hook, lean=0.0, twist=1.0):
    """A candy cane whose hook goes to +X."""
    x, y = at
    top = high - hook
    path = [(x + lean * z / high, y, z) for z in np.linspace(-0.2, top, 6)]
    path += [(x + lean * top / high + hook - hook * math.cos(a), y, top + hook * math.sin(a)) for a in np.linspace(0, math.pi * 1.08, 9)[1:]]
    return candy(path, r, high * twist, 1, 7, 8)


def gate_park():
    parts = []
    half = 2.35
    parts += cane((-half, 0), 5.2, 0.34, 0.62) + cane((half, 0), 4.9, 0.34, 0.62)
    parts += cane((-half - 0.75, -0.35), 2.7, 0.21, 0.40, -0.15, 1.5) + cane((half + 0.85, -0.3), 2.5, 0.21, 0.40, 0.15, 1.5)
    for s in (-1, 1):
        for z in (3.70, 3.95):
            parts.append(tube("tie", [(s * half + 0.37 * math.cos(a), 0.37 * math.sin(a), z) for a in np.linspace(0, TAU, 12, endpoint=False)], 0.09, M(GOLD if z < 3.8 else RED), around=5, steps=1, closed=True))
        parts += [lump((1.0, 0.75, 0.28), (s * half, 0, 0), n=11, rings=5), lump((0.6, 0.5, 0.20), (s * (half + 0.75), -0.35, 0), n=9, rings=4)]
    # the ribbon and its big bow
    for s in (-1, 1):
        parts.append(tube("ribbon", [(s * 0.2, -0.10, 4.18), (s * 1.2, -0.12, 4.02), (s * (half - 0.30), -0.10, 3.86)], [0.10, 0.12, 0.10], M(RED), around=5, steps=2, wide=1.0, up=(0, 1, 0)))
        for grow, what, y in ((1.0, GOLD, 0.03), (0.90, RED, -0.05)):
            loop = [(0.05, 4.18), (0.55, 4.72), (1.12, 4.80), (1.22, 4.30), (0.62, 4.02)]
            mid = np.mean(loop, axis=0)
            p = [mid + (np.array(q) - mid) * grow for q in loop]
            parts.append(tube("loop", [(s * u, y, z) for u, z in p], 0.17 * grow, M(what), around=6, steps=3, closed=True, wide=0.9, up=(0, 1, 0)))
            tail = [(0.08, 4.10), (0.42, 3.72), (0.62, 3.42)]
            parts.append(tube("tail", [(s * u, y - 0.06, z) for u, z in tail], [0.08 * grow, 0.17 * grow, 0.22 * grow], M(what), around=5, steps=2, wide=1.0, up=(0, 1, 0)))
        parts.append(mark(plate([(s * u, -0.02, z) for u, z in ((0.25, 4.22), (0.60, 4.60), (1.05, 4.65), (1.08, 4.36), (0.62, 4.16))], RED2, (0, -1, 0)), "shade", 0.15))
    parts.append(blob("knot", (0.27, 0.22, 0.27), (0, -0.14, 4.16), M(RED), around=10, rings=7))
    parts.append(tube("edge", [(0.24 * math.cos(a), -0.27, 4.16 + 0.24 * math.sin(a)) for a in np.linspace(0, TAU, 12, endpoint=False)], 0.035, M(GOLD), around=4, steps=1, closed=True, up=(0, 1, 0)))
    for x, z in ((-half + 0.62, 5.52), (half + 0.62, 5.22)):
        parts.append(blob("cap", (0.55, 0.26, 0.14), (x, 0, z), M(SNOW), around=9, rings=5))
    return gate_place(done("gate_park", parts, 0.05))


if __name__ == "__main__":
    build({"land_park": land_park, "gate_park": gate_park, "wheel_trail": wheel_trail, "seat_trail": seat_trail})
