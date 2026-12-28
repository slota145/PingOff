"""What the three snowy kart worlds (kart_town.py, kart_village.py, kart_mountain.py) share besides kart_road.py: the way into a shortcut (gate, arrows on the road,
the sign and the cushion where the roads part), planks on a road, snow banks, cracks in the ice, and the big glowing things of the last lap (Late*).
Importing it builds nothing. Local places of a thing: x to the right, front = -Y (Blender), as in stadium_snow.py."""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kart_road import C, M, TAU, blob, box, cap_line, log, lump, mix, move, paint, raw, rgb, smooth, tube, turned  # noqa: E402

SNOW, SNOW_LOW = "#ffffff", "#aebdf2"
WOOD, WOOD_DARK = "#b9794e", "#8a5236"
FLAGS = ("#ff6f91", "#ffd35c", "#4fcfc6", "#7ca8ff", "#ff9d4a")
GOLD, GOLD_LIGHT = "#ffc62e", "#fff2a8"


def named(parts, name="allowed"):
    for p in parts:
        p.name = name
    return parts


def face(points, colour, depth=0.0, kind="paint", middle=None):
    """A flat shape in the plane of a sign, looking to the front: points (x, up) counted against the clock as seen from the front."""
    n = len(points)
    cx, cy = (sum(p[k] for p in points) / n for k in (0, 1))
    verts = [(x, y, depth) for x, y in points] + [(cx, cy, depth)]
    return raw(verts, [(i, (i + 1) % n, n) for i in range(n)], [colour] * n + [colour if middle is None else middle], kind, soft=False)


def arrow(x, y, size, side, depth, kind="glow", colour=GOLD, middle=GOLD_LIGHT):
    """A fat arrow to the right (side 1) or to the left (-1) as two flat pieces."""
    k = side * size
    head = [(x + 0.05 * k, y - 0.62 * size), (x + 0.95 * k, y), (x + 0.05 * k, y + 0.62 * size)]
    tail = [(x - 0.95 * k, y - 0.27 * size), (x + 0.07 * k, y - 0.27 * size), (x + 0.07 * k, y + 0.27 * size), (x - 0.95 * k, y + 0.27 * size)]
    if side < 0:
        head, tail = head[::-1], tail[::-1]
    return [face(head, colour, depth, kind, middle), face(tail, colour, depth, kind, middle)]


def chevron(x, y, size, depth, colour=GOLD, middle=GOLD_LIGHT):
    """An arrow head that points up: straight on."""
    out = []
    for s in (-1, 1):
        q = [(x, y + 0.5 * size), (x, y + 0.05 * size), (x + s * 0.9 * size, y - 0.5 * size), (x + s * 0.9 * size, y - 0.05 * size)]
        out.append(face(q if s > 0 else q[::-1], colour, depth, "glow", middle))
    return out


def lamp(x, y, z, size=1.0, light="#ffce6b", iron="#4a4a72"):
    """A hanging lantern; z = its lower end."""
    parts = [paint(turned([(0.20 * size, 0.0), (0.30 * size, 0.55 * size)], C(light), 6), "glow", lambda p, n, c: mix(c, "#fff6c8", 0.7 if p.z < 0.3 * size else 0.1)),
             paint(turned([(0.40 * size, 0.53 * size), (0.14 * size, 0.84 * size), (0.02, 0.9 * size)], C(iron), 6)),
             paint(turned([(0.24 * size, -0.07 * size), (0.22 * size, 0.03 * size)], C(iron), 6))]
    for p in parts:
        p.data.transform(_to(x, y, z))
    return parts


def _to(x, y, z):
    from mathutils import Matrix
    return Matrix.Translation((x, y, z))


def way_in(cut, need=0.9, start=None):
    """The first place of the shortcut where something of this half width stands free between the two roads: metres of the shortcut."""
    s = cut.split_ if start is None else start
    main = cut.main
    while s < cut.join_:
        x, _, z = cut.at(s, -cut.side * (cut.half(s) + need + 0.65))
        d = np.hypot(main.all[:, 0] - x, main.all[:, 2] - z) - main.all[:, 5]
        if d.min() > need + 0.65:
            return s
        s += 0.5
    return s


def tip(world, colours=FLAGS, kind="snow"):
    """What stands where the two roads part: a soft striped cushion with snow on it, behind it a sign with a shining arrow into the shortcut."""
    cut = world.track.cut
    s = way_in(cut, 0.55)
    x, y, z = cut.at(s, -cut.side * (cut.half(s) + 1.2))
    parts = []
    r = 0.62
    for k in range(4):
        h = 0.42
        parts.append(paint(turned([(r * 0.8, k * h - 0.1), (r, k * h + 0.08), (r, k * h + 0.30), (r * 0.8, k * h + h)], C(colours[k % len(colours)]), 10)))
    parts.append(paint(blob("cap", (0.72, 0.72, 0.34), (0, 0, 1.72), M(C(SNOW)), around=10, rings=5)))
    world.add(move(parts, x, z, 0, 1, y), cut.on(s), "tip")
    s = way_in(cut, 1.5)
    x, y, z = cut.at(s, -cut.side * (cut.half(s) + 2.1))
    parts = []
    for u in (-0.9, 0.9):
        parts.append(paint(log((u, 0, -0.6), (u, 0, 4.2), 0.13, C(WOOD_DARK), 6)))
    for k in range(3):
        parts.append(paint(box((3.0 - 0.12 * (k % 2), 0.16, 0.62), (0, -0.12, 2.35 + 0.66 * k), C(WOOD)), tint=lambda p, n, c, k=k: mix(c, WOOD_DARK, 0.25 * (k % 2))))
    parts.append(cap_line([(-1.55, -0.12, 4.05), (0, -0.12, 4.1), (1.55, -0.12, 4.05)], 0.20, SNOW, seed=2))
    parts += arrow(0, 3.0, 1.25, cut.side, 0.24)
    wx, wz = world.track.way(cut.split)
    world.add(move(parts, x, z, math.atan2(-wx, -wz), 1, y), cut.on(s), "tip")


def road_arrows(world, spots, colour="#ffb52e", size=1.0, light="#fff0a0", up=0.065, lane=None):
    """Arrow heads painted on the shortcut (its own metres), pointing along it."""
    lane = lane or world.track.cut
    verts, faces, colors = [], [], []
    for s in spots:
        for side in (-1, 1):
            base = len(verts)
            for ds, u in ((1.5, 0.0), (0.45, 0.0), (-1.1, 1.55), (-0.05, 1.55)):
                verts.append(lane.at(s + ds * size, side * u * size, up))
                colors.append(mix(colour, light, 0.75 if u == 0 else 0.0))
            faces.append((base, base + 1, base + 2, base + 3))
    world.floor(verts, faces, colors)


def planks(world, lane, a, b, colours=(WOOD, "#a86a43", "#c48a5b"), up=0.035, long=0.62, over=0.25):
    """A strip of wooden planks across the road."""
    rnd = random.Random(int(a * 7))
    n = round((b - a) / long)
    verts, faces, colors = [], [], []
    for k in range(n):
        s0, s1 = a + (b - a) * (k + 0.05) / n, a + (b - a) * (k + 0.95) / n
        c = mix(rnd.choice(colours), WOOD_DARK, rnd.uniform(0, 0.25))
        h = lane.half(a) + over
        base = len(verts)
        for s, tone in ((s0, 0.86), (s1, 1.06)):
            for i in range(4):
                verts.append(lane.at(s, -h + 2 * h * i / 3, up))
                colors.append(c * tone * (0.94 if i in (0, 3) else 1.0))
        faces += [(base + i, base + i + 1, base + 5 + i, base + 4 + i) for i in range(3)]
    world.floor(verts, faces, colors)
    dark = [lane.at(s, u, up - 0.012) for s in np.linspace(a, b, max(3, round((b - a) / 2))) for u in (-lane.half(a) - over, 0, lane.half(a) + over)]
    m = len(dark) // 3
    world.floor(dark, [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(m - 1) for j in range(2)], [WOOD_DARK] * len(dark))


def snow_bank(world, lane, a, b, sides=(-1, 1), high=0.62, wide=1.05, step=1.6, low=0.0, seed=0.0, flags=9.0):
    """A low soft wall of shovelled snow instead of a barrier, with little flags on sticks in it."""
    n = round((b - a) / step)
    for side in sides:
        verts, faces, colors = [], [], []
        for i in range(n + 1):
            s = a + (b - a) * i / n
            h = lane.half(s) + 0.04
            end = min(1.0, 0.35 + min(i, n - i) * 0.4)
            t = high * end * (1 + 0.22 * lump(s * 0.9, seed + side))
            for q, y, k in ((0.0, -0.05 - low, 0.75), (0.08, t * 0.62, 0.35), (0.36, t, 0.0), (0.68, t * 0.92, 0.05), (wide, -0.12 - low, 0.7)):
                verts.append(lane.at(s, side * (h + q), y))
                colors.append(mix(SNOW, "#9db4ee", k))
        for i in range(n):
            for j in range(4):
                q = (i * 5 + j, (i + 1) * 5 + j, (i + 1) * 5 + j + 1, i * 5 + j + 1)
                faces.append(q if side > 0 else q[::-1])
        world.add(raw(verts, faces, colors), lane.on((a + b) / 2), "bank")
        if flags:
            for i, s in enumerate(np.arange(a + 2, b - 1, flags)):
                x, y, z = lane.at(s, side * (lane.half(s) + 0.5))
                world.add(move(little_flag(FLAGS[(i + (side > 0)) % len(FLAGS)]), x, z, lane.yaw(s, side) + 0.4, 1, y + 0.3), lane.on(s), "flags", ("log",))


def little_flag(colour, high=1.8, stick=WOOD_DARK, long=1.0):
    tall = 0.42 * long
    cloth = raw([(0.03, high, 0.0), (0.03, high - 2 * tall, 0.0), (long, high - tall, 0.0)] * 2, [(0, 1, 2), (5, 4, 3)], [colour, mix(colour, "#5a4a8a", 0.2), mix(colour, "#ffffff", 0.35)] * 2, soft=False)
    return [paint(log((0, 0, -0.5), (0, 0, high + 0.1), 0.045, C(stick), 4)), cloth]


def bunting(a, b, sag=0.8, count=9, colours=FLAGS, half=0.30, long=0.62, line="#8a6a78"):
    """Little flags on a line between two places (Godot axes), for things that do not move."""
    a, b = np.array(a, float), np.array(b, float)
    at = lambda t: a + (b - a) * t - np.array((0, sag * 4 * t * (1 - t), 0))  # noqa: E731
    verts, faces, colors = [], [], []
    for k in range(count):
        t, d = (k + 0.5) / count, half / np.linalg.norm(b - a)
        for turn in (1, -1):
            n = len(verts)
            verts += [tuple(at(t - d)), tuple(at(t + d)), tuple(at(t) - (0, long, 0))]
            colors += [colours[k % len(colours)]] * 2 + [mix(colours[k % len(colours)], "#ffffff", 0.25)]
            faces.append((n, n + 2, n + 1) if turn > 0 else (n, n + 1, n + 2))
    rope = [(p[0], -p[2], p[1] + 0.02) for p in (at(t) for t in np.linspace(0, 1, 7))]
    return [raw(verts, faces, colors, soft=False), paint(tube("log", rope, 0.03, M(C(line)), around=3, steps=1))]


def gate(world, s=None, lane=None, wood=WOOD, dark=WOOD_DARK, high=6.5, light="#ffce6b"):
    """The wooden gate over the way into the shortcut: a bowed beam with snow, little flags on it, three shining arrow heads and two lanterns."""
    lane = lane or world.track.cut
    s = way_in(lane, 0.75) if s is None else s
    w = lane.half(s) + 1.35
    parts = []
    for side in (-1, 1):
        u = side * w
        parts.append(paint(turned([(0.52, -1.0), (0.50, 0.5), (0.36, 0.6), (0.33, high + 0.7)], C(wood), 8), tint=lambda p, n, c: c * (0.86 + 0.14 * math.sin(p.z * 5))))
        parts[-1].data.transform(_to(u, 0, 0))
        parts.append(paint(blob("cap", (0.55, 0.55, 0.36), (u, 0, high + 0.85), M(C(SNOW)), around=8, rings=5)))
        parts.append(paint(blob("heap", (1.0, 0.8, 0.4), (u + side * 0.2, 0, 0.0), M(C(SNOW)), around=8, rings=4)))
        parts.append(paint(log((u, 0, high - 1.3), (u - side * 1.3, 0, high + 0.15), 0.15, C(dark), 6)))
        parts += lamp(u + side * 0.05, -0.62, 3.0, 1.25, light)
        parts.append(paint(log((u, 0, 4.25), (u + side * 0.05, -0.75, 4.25), 0.07, C(dark), 5)))
        parts += _at(little_flag(FLAGS[0 if side > 0 else 1], 1.7, dark, 1.3), u, 0, high + 1.0, 0 if side > 0 else math.pi)
    bow = [(w * q, 0.0, high + 0.25 + 0.75 * (1 - q * q)) for q in np.linspace(-1, 1, 9)]
    parts.append(paint(tube("beam", bow, 0.34, M(C(wood)), around=7, steps=1), tint=lambda p, n, c: c * (0.9 + 0.1 * math.sin(p.x * 4))))
    parts.append(cap_line([(x, y, z + 0.32) for x, y, z in bow], 0.30, SNOW, seed=3))
    n = 9
    for i in range(n):  # the flags hang from the beam (above 6 m)
        q = (i + 0.5) / n * 2 - 1
        x, z = w * q * 0.92, high + 0.05 + 0.75 * (1 - q * q)
        c = FLAGS[i % len(FLAGS)]
        parts.append(raw([(x - 0.36, z, 0.36), (x + 0.36, z, 0.36), (x, z - 0.62, 0.36)] * 2, [(0, 2, 1), (3, 4, 5)], [c, c, mix(c, "#ffffff", 0.3)] * 2, soft=False))
    board = [(-1.9, high + 1.35), (1.9, high + 1.35), (2.15, high + 2.3), (1.6, high + 3.1), (-1.6, high + 3.1), (-2.15, high + 2.3)]
    parts.append(face(board, "#5a3c78", 0.40, middle="#7a58a0"))
    parts.append(face([(-x, y) for x, y in board], "#5a3c78", 0.40, middle="#7a58a0"))
    back = face([(x, y) for x, y in board], dark, 0.0)
    back.data.transform(_flip())
    parts.append(back)
    parts.append(paint(tube("frame", [(x, -0.3, y) for x, y in board], 0.14, M(C(wood)), around=5, steps=1, closed=True, up=(0, 1, 0))))
    parts.append(cap_line([(-1.6, -0.2, high + 3.2), (0, -0.2, high + 3.24), (1.6, -0.2, high + 3.2)], 0.22, SNOW, seed=1))
    for x in (-1.15, 0.0, 1.15):
        parts += chevron(x, high + 2.2, 0.62 if x else 0.9, 0.52)
    x, y, z = lane.at(s)
    wx, wz = lane.way(s)
    world.add(move(parts, x, z, math.atan2(-wx, -wz), 1, y), lane.on(s), "gate")
    return s


def _flip():
    from mathutils import Matrix
    return Matrix.Rotation(math.pi, 4, "Z")


def _at(parts, x, y, z, turn=0.0):
    from mathutils import Matrix
    for p in parts:
        p.data.transform(Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, "Z"))
    return parts


def cracks(world, y, inside, bounds, count=26, seed=4, colour="#eef7ff", wide=0.10):
    """Long thin cracks in the ice of a lake: inside(x, z) -> bool."""
    rnd = random.Random(seed)
    x0, x1, z0, z1 = bounds
    verts, faces, colors = [], [], []
    done = 0
    for _ in range(count * 40):
        if done >= count:
            break
        x, z = rnd.uniform(x0, x1), rnd.uniform(z0, z1)
        if not inside(x, z):
            continue
        done += 1
        a = rnd.uniform(0, TAU)
        last = None
        for k in range(rnd.randint(3, 6)):
            w = wide * (1.0 if k else 0.3)
            here = len(verts)
            verts += [(x - math.sin(a) * w, y, z + math.cos(a) * w), (x + math.sin(a) * w, y, z - math.cos(a) * w)]
            colors += [colour] * 2
            if last is not None:
                faces.append((last, last + 1, here + 1, here))
            last = here
            step = rnd.uniform(2.0, 5.0)
            x, z = x + math.cos(a) * step, z + math.sin(a) * step
            a += rnd.uniform(-0.9, 0.9)
            if not inside(x, z):
                break
    world.floor(verts, faces, colors)


# --- crystals ---

def crystals(x, z, y, size, seed, tones=(("#2fa8f8", "#b4ecff"), ("#7f48f2", "#d2b8ff")), count=5, kind="glow", heap=True):
    """A bunch of gems that shine, bigger in the middle."""
    rnd = random.Random(seed)
    parts = []
    for k in range(count):
        a = TAU * k / max(1, count - 1) + rnd.uniform(-0.3, 0.3)
        lean = 0.0 if k == 0 else rnd.uniform(0.35, 0.65)
        long = (1.9 if k == 0 else rnd.uniform(0.8, 1.35))
        r = 0.30 if k == 0 else 0.20
        deep, pale = tones[(seed + (k > 2)) % len(tones)]
        n = 5
        d = np.array((math.sin(lean) * math.cos(a), math.cos(lean), math.sin(lean) * math.sin(a)))
        side = np.cross(d, (0.3, 0.2, 1.0))
        side /= np.linalg.norm(side)
        up = np.cross(d, side)
        foot = np.array((0.25 * math.cos(a), -0.15, 0.25 * math.sin(a))) * (k > 0)
        verts, faces, colors = [], [], []
        ring = lambda t, w: [foot + d * long * t + (side * math.cos(TAU * i / n) + up * math.sin(TAU * i / n)) * r * w for i in range(n)]  # noqa: E731
        rows = [ring(0, 0.7), ring(0.65, 1.0)]
        top = foot + d * long
        for i in range(n):  # every side has its own tone, so it looks cut
            m = (i + 1) % n
            tone = mix(deep, pale, (0.10, 0.55, 0.95, 0.40, 0.0)[i])
            b = len(verts)
            verts += [rows[0][i], rows[0][m], rows[1][m], rows[1][i], rows[1][i], rows[1][m], top]
            colors += [tone * 0.72] * 2 + [tone] * 2 + [mix(tone, "#ffffff", 0.25)] * 2 + [mix(tone, "#ffffff", 0.7)]
            faces += [(b, b + 1, b + 2, b + 3), (b + 4, b + 5, b + 6)]
        parts.append(_out(raw([tuple(v) for v in verts], faces, colors, kind, soft=False), foot + d * long * 0.5))
    if heap:
        parts.append(paint(blob("heap", (0.85, 0.85, 0.2), (0, 0, 0), M(C(SNOW)), around=8, rings=3)))
    return move(parts, x, z, seed * 1.1, size, y)


def _out(part, middle):
    """Every face looks away from the middle (Godot axes)."""
    m = np.array((middle[0], -middle[2], middle[1]))
    for p in part.data.polygons:
        if np.dot(np.array(p.normal), np.array(p.center) - m) < 0:
            p.flip()
    part.data.update()
    return part


# --- the last lap ---

def northern_lights(world, name, start, end, sky, tones=("#7dffc4", "#4fd8f2", "#b58cff"), far=292.0, low=0.16, high=0.17, seed=1, folds=4.0):
    """A glowing ribbon over the hills; its edges have the colour of the sky behind them. sky(angle, up) -> colour."""
    n = 46
    verts, colors, faces = [], [], []
    for i in range(n + 1):
        t = i / n
        a = start + (end - start) * t
        ends = smooth(0, 0.22, t) * smooth(0, 0.22, 1 - t)
        base = low + 0.045 * math.sin(t * folds * 3 + seed) + 0.02 * math.sin(t * 17 + seed)
        ray = 0.72 + 0.28 * math.sin(t * 60 + 4 * math.sin(t * 9 + seed))
        c = mix(mix(tones[0], tones[1], 0.5 + 0.5 * math.sin(t * 7 + seed)), tones[2], 0.5 + 0.5 * math.sin(t * 5 + seed * 2))
        for v, k in ((0.0, 0.0), (0.07, 0.95), (0.25, 0.80), (0.60, 0.42), (1.0, 0.0)):
            e = base + high * (0.05 + 0.95 * ends) * v * (0.7 + 0.3 * ray)
            verts.append((far * math.sin(a) * math.cos(e), far * math.sin(e), far * math.cos(a) * math.cos(e)))
            pale = mix(mix(tones[0], c, 0.6 + v), "#ffffff", 0.35 * (v < 0.1))
            colors.append(mix(sky(a, e), pale, k * ends * (0.75 + 0.25 * ray)))
    for i in range(n):
        for j in range(4):
            q = (i * 5 + j, i * 5 + j + 1, (i + 1) * 5 + j + 1, (i + 1) * 5 + j)
            faces.append(q if end > start else q[::-1])
    m = (start + end) / 2
    world.moving(name, [raw(verts, faces, colors, "glowfar")], (far * math.sin(m), 0, far * math.cos(m)))


def firework(world, name, x, y, z, size, tones, seed=1, rays=26):
    """A frozen burst of light, high up."""
    rnd = random.Random(seed)
    parts = []
    for k in range(rays):
        h = 1 - 2 * (k + 0.5) / rays
        a = k * 2.39996 + seed
        d = np.array((math.sqrt(1 - h * h) * math.cos(a), h, math.sqrt(1 - h * h) * math.sin(a)))
        c = tones[k % len(tones)]
        long = size * rnd.uniform(0.82, 1.0)
        side = np.cross(d, (0.2, 1.0, 0.1))
        side /= np.linalg.norm(side)
        up = np.cross(d, side)
        verts = [d * long * 0.18] + [d * long * 0.80 + (side * math.cos(q) + up * math.sin(q)) * size * 0.034 for q in (0, TAU / 3, TAU * 2 / 3)]
        parts.append(_out(raw([tuple(v) for v in verts], [(0, 1, 2), (0, 2, 3), (0, 3, 1)], [mix(c, "#ffffff", 0.8), c, c, c], "glow", soft=False), d * long * 0.6))
        p = d * long
        r = size * 0.075
        star = [d * r * 1.5, side * r, up * r, -side * r, -up * r, -d * r * 1.5]
        parts.append(_out(raw([tuple(p + v) for v in star], [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1), (5, 1, 2), (5, 2, 3), (5, 3, 4), (5, 4, 1)], [mix(c, "#ffffff", 0.85)] + [mix(c, "#ffffff", 0.3)] * 4 + [c], "glow", soft=False), p))
    parts.append(paint(blob("heart", (size * 0.12,) * 3, (0, 0, 0), M(C("#fffbe0")), around=7, rings=5), "glow"))
    for p in parts:
        p.data.transform(_to(x, -z, y))
    world.moving(name, parts, (x, y, z))


def snowflake(world, name, x, z, y, turn, size=3.4, high=6.0, colour="#8fe6ff", light="#ffffff", pole="#7f8fe0"):
    """A giant shining snowflake on a pole."""
    verts, faces, colors = [], [], []

    def bar(x0, y0, x1, y1, w0, w1, c0, c1):
        d = np.array((x1 - x0, y1 - y0))
        q = np.array((-d[1], d[0])) / np.linalg.norm(d)
        for depth, flip in ((0.18, False), (-0.18, True)):
            b = len(verts)
            verts.extend([(x0 - q[0] * w0, y0 - q[1] * w0, depth * 0.6), (x1 - q[0] * w1, y1 - q[1] * w1, depth * 0.6), (x1 + q[0] * w1, y1 + q[1] * w1, depth * 0.6), (x0 + q[0] * w0, y0 + q[1] * w0, depth * 0.6),
                          (x0, y0, depth * 1.5), (x1, y1, depth * 1.5)])
            colors.extend([c0, c1, c1, c0, mix(c0, light, 0.8), mix(c1, light, 0.8)])
            f = [(b, b + 1, b + 5, b + 4), (b + 4, b + 5, b + 2, b + 3)]
            faces.extend(f if not flip else [i[::-1] for i in f])
    for k in range(6):
        a = TAU * k / 6 + TAU / 12
        c, s = math.cos(a), math.sin(a)
        bar(0, 0, c * size, s * size, 0.26, 0.20, colour, light)
        for t, long in ((0.42, 0.30), (0.68, 0.26)):
            for e in (-1, 1):
                b = a + e * 0.95
                bar(c * size * t, s * size * t, c * size * t + math.cos(b) * size * long, s * size * t + math.sin(b) * size * long, 0.19, 0.14, colour, light)
        b = a
        bar(c * size * 0.97, s * size * 0.97, c * size * 1.09, s * size * 1.09, 0.30, 0.05, colour, light)
    flake = raw(verts, faces, colors, "glow", soft=False)
    flake.data.transform(_to(0, 0, high))
    parts = [flake, paint(turned([(0.30, -1.0), (0.16, high - size * 0.9)], C(pole), 6)), paint(blob("heap", (1.2, 1.2, 0.5), (0, 0, 0), M(C(SNOW)), around=8, rings=4))]
    world.moving(name, move(parts, x, z, turn, 1, y), (x, y, z))


def lantern_row(world, name, a, b, step=11.0, tones=("#ff7a5c", "#ffc93c", "#ff8dc0", "#7fd8ff"), out=2.0, size=1.0):
    """Big round paper lanterns on bent poles on both sides of the road, all in one node."""
    track = world.track
    parts, spots = [], []
    n = max(1, round((b - a) / step))
    for i in range(n + 1):
        s = a + (b - a) * i / n
        for side in (-1, 1):
            x, z = track.beside(s, side, out)
            if track.gap(x, z) < 0.9:
                continue
            y = track.at(s)[1]
            c = tones[(i + (side > 0)) % len(tones)]
            own = [paint(tube("pole", [(0, 0, -0.8), (0, 0, 3.6), (0, -0.35, 5.0), (0, -1.3, 5.6)], 0.11, M(C("#7a4a3a")), around=5, steps=2))]
            r = 0.95
            ball = turned([(0.30, -1.0), (0.80, -0.62), (1.0, 0.0), (0.80, 0.62), (0.30, 1.0)], C(c), 10)
            paint(ball, "glow", lambda p, m, k: mix(k, "#fff6c0", 0.60 * (1 - abs(p.z)) + 0.10 * math.sin(math.atan2(p.y, p.x) * 10)))
            put_ = [ball, paint(turned([(0.32, 0.96), (0.32, 1.12), (0.02, 1.2)], C("#5a3c78"), 8)), paint(turned([(0.02, -1.2), (0.32, -1.12), (0.32, -0.96)], C("#5a3c78"), 8))]
            for p in put_:
                p.data.transform(_to(0, -1.3, 4.35))
            own += put_
            parts += move(own, x, z, track.yaw(s, side), size, y)
            spots.append((x, y, z))
    m = np.mean(spots, axis=0)
    world.moving(name, parts, tuple(m))
