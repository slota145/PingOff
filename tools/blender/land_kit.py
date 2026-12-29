"""The big maps of the snowball battle (docs/references/battle_map_<id>.jpg), what they have in common. A map is one file land_<id>.py: it makes a
Land, puts things on it and calls write(). Whatever is put with solid=... is a wall for the game at the same time, so the picture and the rules fit.
Places are (x, z) like in the game: x right, z towards the camera; the oval is A x B metres (half axes), nobody walks outside. px(x, y) turns a
point of the reference picture (2576 x 1449) into such a place.
The camera looks down at 53 degrees from the front and never turns: a wall hides what is right behind it, so nothing in the middle is higher than
about 1.4 m, except props named in fade= (they become thin when the player is behind them).
Writes assets/models/battle/land_<id>.glb (nodes Ground, Walls and named ones that move: SpinY*, SpinZ*...), its props <id>_<name>.glb and
land_<id>.json: edge, walls, bushes, water, belts, pads, movers, springs, looks (props: [x, z, turn, scale, height]), fade, theme."""
import json
import math
import os
import random
import sys

import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
from arena import trim  # noqa: E402
from furniture_kit import (ball, blob, box, dye, finish, look, made, mesh_of, mix, place, ring, rope, sheet, slab, stick, turned)  # noqa: E402,F401
from shapes import export, reset  # noqa: E402

TAU = 2 * math.pi
A, B = 21.0, 14.0
WOOD, WOOD_DARK, WOOD_LIGHT = "#a8703f", "#7d4e2b", "#cd9a5f"
STONE, STONE_DARK, STONE_LIGHT = "#9aa5b1", "#6f7c8c", "#c9d2da"
STARTS = [(-18.6, 0.0), (0.0, -11.9), (18.6, 0.0), (0.0, 11.9)]


def px(x, y):
    return round((x - 1288) * 0.01708, 2), round((y - 740) * 0.02087, 2)


def up(x, z, h=0.0):
    return (x, -z, h)


def noise(x, z):
    return 0.5 * math.sin(0.83 * x + 1.7) * math.cos(0.71 * z + 0.4) + 0.3 * math.sin(1.9 * x - 1.3 * z + 2.0) + 0.2 * math.sin(2.7 * z + 1.1 * x)


def tone(a, b, t):
    """Between two colours, as a "#rrggbb" for box(), stick()... (mix() gives a linear colour: only for dye())."""
    return "#%02x%02x%02x" % tuple(round(255 * (p * (1 - t) + q * t)) for p, q in zip(shapes.rgb(a), shapes.rgb(b)))


def smooth(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def outside(x, z):
    """Metres from the oval, about: < 0 inside."""
    r = math.hypot(x / A, z / B)
    return (r - 1) * math.hypot(x, z) / max(r, 1e-6) if r > 0.01 else -B


def rim(a, out=0.0):
    """A point of the oval, a = angle (0 = right, growing towards the camera), pushed outwards."""
    x, z = A * math.cos(a), B * math.sin(a)
    n = np.array((x / A ** 2, z / B ** 2))
    n /= np.linalg.norm(n)
    return float(x + n[0] * out), float(z + n[1] * out)


def rim_line(a0, a1, out=0.0, step=1.0):
    """Points along the oval from angle to angle (radians), about step metres apart."""
    n = max(2, round(abs(a1 - a0) * 17.5 / step))
    return [rim(a0 + (a1 - a0) * k / n, out) for k in range(n + 1)]


def curve(points, step=0.6, closed=True):
    """A soft line through the points."""
    p = [np.array(q, float) for q in points]
    n = len(p)
    out = []
    for i in range(n if closed else n - 1):
        a, b, c, d = (p[(i + k) % n] if closed else p[min(max(i + k, 0), n - 1)] for k in (-1, 0, 1, 2))
        m = max(1, round(np.linalg.norm(c - b) / step))
        for k in range(m):
            t = k / m
            q = 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
            out.append((float(q[0]), float(q[1])))
    return out if closed else out + [tuple(map(float, p[-1]))]


def circle(x, z, r, n=24, flat=1.0):
    return [(x + r * math.cos(TAU * k / n), z + r * flat * math.sin(TAU * k / n)) for k in range(n)]


def inside(x, z, line):
    odd = False
    for (ax, az), (bx, bz) in zip(line, line[1:] + line[:1]):
        if (az > z) != (bz > z) and x < (bx - ax) * (z - az) / (bz - az) + ax:
            odd = not odd
    return odd


def to_line(x, z, line, closed=True):
    q = np.array((x, z))
    best = 1e9
    for a, b in zip(line, line[1:] + (line[:1] if closed else [])):
        a, b = np.array(a), np.array(b)
        d = b - a
        best = min(best, float(np.linalg.norm(a + d * min(max(np.dot(q - a, d) / max(np.dot(d, d), 1e-9), 0), 1) - q)))
    return best


def ground(kind, kinds, lines, step=1.15):
    """The floor, one mesh for every kind. lines = closed or open lists of points: borders between the kinds run along them (the oval and circles
    must be there, too, if the kind changes there). kind(x, z) -> name; kinds = {name: (height, shade(x, z) -> colour[, skirt colour])}; height
    None = a hole. Where a higher floor meets a lower one it gets a skirt; the bottom of water is a kind like the others, about -0.5 high, with
    the water itself drawn by water()."""
    def ticks(half, to=70):
        n = math.ceil(half / step)
        q = [half * k / n for k in range(n + 1)]
        while q[-1] < to:
            q.append(q[-1] + (q[-1] - q[-2]) * 1.55)
        return [-k for k in reversed(q[1:])] + q
    borders = [np.array(q) for q in lines]
    points = [(x + 0.24 * step * noise(z * 3, x * 2) * (abs(x) < A and abs(z) < B), z) for z in ticks(B + 2) for x in ticks(A + 2)]
    v = [Vector(q) for q in points if min(float(np.min(np.hypot(*(line - np.array(q)).T))) for line in borders) > 0.42]
    edges = []
    for line in lines:
        closed = math.dist(line[0], line[-1]) < 2.0 and len(line) > 3
        n = len(v)
        v += [Vector(q) for q in line]
        edges += [(n + k, n + (k + 1) % len(line)) for k in range(len(line) if closed else len(line) - 1)]
    v2, _e, faces, *_rest = delaunay_2d_cdt(v, edges, [], 0, 1e-5)
    of = []
    for q in faces:
        m = sum((v2[k] for k in q), Vector((0, 0))) / len(q)
        of.append(kind(m.x, m.y))
    parts = []
    sides = {}
    for q, name in zip(faces, of):
        for a, b in zip(q, q[1:] + q[:1]):
            sides.setdefault((min(a, b), max(a, b)), []).append(name)
    for name, (height, shade, *skirt) in kinds.items():
        mine = [q for q, k in zip(faces, of) if k == name]
        if height is None or not mine:
            continue
        number, spots, f = {}, [], []
        for q in mine:
            for k in q:
                if k not in number:
                    number[k] = len(spots)
                    spots.append(up(v2[k].x, v2[k].y, height + 0.02 * noise(v2[k].x, v2[k].y)))
            f.append(tuple(number[k] for k in q))
        o = mesh_of("floor", spots, f, look("#ffffff"))
        if sum(p.normal.z for p in o.data.polygons) < 0:
            o.data.flip_normals()
        parts.append(dye(o, lambda p, n, c, shade=shade: shade(p.x, -p.y)))
        w, wf = [], []
        for (a, b), two in sides.items():
            if len(two) == 2 and name in two and two[0] != two[1]:
                other = kinds[two[1] if two[0] == name else two[0]][0]
                if other is not None and other < height - 0.001:
                    n = len(w)
                    for k, h in ((a, height), (b, height), (b, other), (a, other)):
                        w.append(up(v2[k].x, v2[k].y, h + (0.02 * noise(v2[k].x, v2[k].y) if h == height else -0.03)))
                    m = (v2[a] + v2[b]) / 2
                    d = (v2[b] - v2[a]).orthogonal().normalized() * 0.05
                    wf.append((n, n + 1, n + 2, n + 3) if (kind(m.x + d.x, m.y + d.y) == name) else (n + 3, n + 2, n + 1, n))
        if w:
            colour = skirt[0] if skirt else "#8a6a45"
            o = mesh_of("skirt", w, wf, look(colour))
            # every side looks to where the lower floor is
            parts.append(dye(o, lambda p, n, c, h=height: mix(c, "#ffffff", 0.16 * smooth(h - 0.3, h, p.z))))
    return parts


def water(line, deep, shallow, height=-0.16, glitter="#ffffff"):
    """A pond in a closed line; painted darker to the middle."""
    from mathutils.geometry import tessellate_polygon
    inner = []
    cx, cz = np.mean(np.array(line), axis=0)
    rows = [line] + [[(cx + (x - cx) * k, cz + (z - cz) * k) for x, z in line] for k in (0.8, 0.55)]
    del inner
    v = [up(x, z, height) for row in rows for x, z in row]
    n = len(line)
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(2) for i in range(n)]
    f += [tuple(2 * n + k for k in t) for t in tessellate_polygon([[Vector((x, z, 0)) for x, z in rows[2]]])]
    o = mesh_of("water", v, f, look(deep, "shine"))
    for p in o.data.polygons:
        if p.normal.z < 0:
            p.flip()
    far = max(to_line(x, z, line) for x, z in rows[2])
    return dye(o, lambda p, m, c: mix(mix(shallow, deep, min(1.0, to_line(p.x, -p.y, line) / max(far, 0.1))), glitter, 0.28 if math.sin(2.6 * p.x + 3.4 * p.y) * math.sin(1.7 * p.x - 2.1 * p.y) > 0.55 else 0.0))


def cut_by_bridge(pond, a, b, wide):
    """What is left of the water (a list of closed lines) when a bridge from a to b (x, z), so wide, goes over it."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    n = np.array((-d[1], d[0]))
    out = []
    for line in pond:
        q = np.array(line)
        middle = (a + b) / 2
        if not inside(*middle, line):
            out.append(line)
            continue
        for s in (1, -1):
            keep, side = [], lambda p: float(np.dot(p - middle, n)) * s - wide / 2
            for i in range(len(q)):
                p0, p1 = q[i], q[(i + 1) % len(q)]
                s0, s1 = side(p0), side(p1)
                if s0 >= 0:
                    keep.append(tuple(map(float, p0)))
                if (s0 >= 0) != (s1 >= 0):
                    keep.append(tuple(map(float, p0 + (p1 - p0) * s0 / (s0 - s1))))
            if len(keep) > 2:
                out.append(keep)
    return out


def bridge(a, b, wide, color=WOOD, high=0.42, rail=0.62, planks=None, post=True):
    """A bowed bridge from a to b; the game walks over it as if it were flat, so it stays low."""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    long = float(np.linalg.norm(d))
    turn = math.atan2(-d[1], d[0])
    dark, light = tone(color, "#2e2018", 0.35), tone(color, "#ffffff", 0.25)
    parts = []
    n = planks or max(5, round(long / 0.36))

    def bow(t):
        return 0.04 + high * 0.5 * math.sin(math.pi * t)
    for k in range(n):
        t = (k + 0.5) / n
        lean = math.atan2(bow(min(1, t + 0.02)) - bow(max(0, t - 0.02)), 0.04 * long)
        o = box((long * t, 0, bow(t)), (long / n - 0.03, wide, 0.10), color, bevel=0.015, segments=1, edge=light, turn=(0, -lean, 0))
        parts.append(dye(o, lambda p, m, c, k=k: mix(mix(c, dark, 0.22 * (k % 2) + 0.3 * (m.z < 0.3)), light, 0.35 * max(0.0, m.z))))
    for s in (-1, 1):
        y = s * (wide / 2 - 0.02)
        if post:
            for t in (0.03, 0.5, 0.97):
                o = box((long * t, y, bow(t) + rail / 2 - 0.05), (0.15, 0.15, rail + 0.1), color, bevel=0.03, segments=1, edge=light)
                parts.append(dye(o, lambda p, m, c: mix(c, dark, 0.35 * (m.z < 0.3))))
        line = [(long * t, y, bow(t) + rail - 0.10) for t in np.linspace(0.03, 0.97, 6)]
        parts.append(dye(rope(line, 0.055, light, around=5, steps=2)))
    for o in parts:
        place(o, up(*map(float, a)), (0, 0, turn))
    return parts


def fence(points, color=WOOD, high=0.85, rails=2, gap=1.5):
    """Posts with rails along the points; not solid by itself: Land.wall()."""
    dark, light = tone(color, "#2e2018", 0.4), tone(color, "#ffffff", 0.3)
    parts = []

    def shade(p, n, c):
        return mix(mix(c, dark, 0.40 * max(0.0, 0.5 - n.z) * (1.15 - p.z)), "#ffffff", 0.16 * max(0.0, n.z))
    for a, b in zip(points, points[1:]):
        a, b = np.array(a, float), np.array(b, float)
        long = float(np.linalg.norm(b - a))
        turn = math.atan2(-(b - a)[1], (b - a)[0])
        m = (a + b) / 2
        for k in range(rails):
            o = box((0, 0, high * (0.36 + 0.42 * k)), (long, 0.09, 0.16), light, bevel=0.02, segments=1)
            parts.append(place(dye(o, shade), up(*map(float, m)), (0, 0, turn)))
        n = max(1, round(long / gap))
        for k in range(n + 1):
            q = a + (b - a) * k / n
            if k == n and not np.allclose(b, points[-1]):
                continue
            o = box((0, 0, high / 2), (0.19, 0.19, high), color, bevel=0.04, segments=1, edge=light)
            parts.append(place(dye(o, shade), up(*map(float, q)), (0, 0, turn)))
    return parts


def rock(x, z, r, high=0.8, color=STONE, seed=0, flat=1.0, moss=None):
    rnd = random.Random(seed * 7 + round(x * 13) + round(z * 31))
    v = blob("rock", (r * 1.05, r * 0.95 * flat, r * high), (0, 0, 0), look(color), around=9, rings=6)
    for p in v.data.vertices:
        p.co *= rnd.uniform(0.88, 1.10)
    finish(v, 0, 1, sharp=20)
    for p in v.data.polygons:
        p.use_smooth = False
    dark, light = mix(color, "#2a3550", 0.35), mix(color, "#ffffff", 0.45)
    dye(v, lambda p, n, c: mix(mix(c, dark, 0.8 * max(0.0, 0.45 - n.z)), moss if moss and n.z > 0.75 else light, 0.75 if n.z > 0.72 else 0.2 * max(0.0, n.z)))
    return place(v, up(x, z, r * high * 0.42), (0, 0, rnd.uniform(0, 6)))


def crate(x, z, size, turn=0.0, low=0.0, color=WOOD_LIGHT):
    h, b = size / 2, size * 0.12
    frame = tone(color, WOOD_DARK, 0.5)
    parts = [box((0, 0, h), (size * 0.94,) * 3, color, bevel=0, edge=None)]
    for s in (-1, 1):
        for t in (-1, 1):
            parts.append(box((s * (h - b / 2), t * (h - b / 2), h), (b, b, size), frame, bevel=0))
            for u in (0, 1):
                parts.append(box((0, t * (h - b / 2), size * u + (b / 2) * (1 - 2 * u)), (size - 2 * b, b, b), frame, bevel=0))
                parts.append(box((t * (h - b / 2), 0, size * u + (b / 2) * (1 - 2 * u)), (b, size - 2 * b, b), frame, bevel=0))
        o = box((0, s * (h - 0.04 * size), h), (size * 1.02, size * 0.05, size * 0.1), frame, bevel=0, turn=(0, s * 0.72, 0))
        parts.append(o)
        parts.append(place(box((0, s * (h - 0.04 * size), h), (size * 1.02, size * 0.05, size * 0.1), frame, bevel=0, turn=(0, s * 0.72, 0)), turn=(0, 0, math.pi / 2)))
    for o in parts:
        dye(o, lambda p, n, c: mix(mix(c, WOOD_DARK, 0.35 * (1 - p.z / size) + 0.16 * (n.z < 0.5)), "#ffffff", 0.12 * max(0.0, n.z)))
        place(o, up(x, z, low), (0, 0, math.radians(turn)))
    return parts


def barrel(x, z, r=0.42, high=1.0, color=WOOD, hoop="#6f7f93", low=0.0, metal=False, lying=None):
    """Standing, or lying with its axis turned by lying degrees. metal = an oil drum with ribs."""
    rows = [(r * 0.98, 0.0), (r, high * 0.03), (r, high * 0.97), (r * 0.94, high), (r * 0.80, high), (r * 0.80, high - 0.05), (0.01, high - 0.05)] if metal else \
        [(r * 0.84, 0.0), (r * 0.98, high * 0.3), (r * 1.02, high * 0.5), (r * 0.98, high * 0.7), (r * 0.84, high), (r * 0.72, high), (r * 0.72, high - 0.06), (0.01, high - 0.06)]
    dark = mix(color, "#1c1830", 0.35)
    parts = [dye(turned(rows, (0, 0, 0), color, "shine" if metal else "soft", around=14),
                 lambda p, n, c: mix(mix(c, dark, 0.45 * (1 - p.z / high) + (0.25 if not metal and math.sin(14 * math.atan2(p.y, p.x)) > 0.8 else 0)), "#ffffff", 0.22 * max(0.0, n.z)))]
    for t in (0.33, 0.67) if metal else (0.2, 0.8):
        parts.append(dye(ring((0, 0, high * t), r * (1.0 if metal else 0.955), 0.035, color if metal else hoop, count=14, around=4), lambda p, n, c: mix(c, "#ffffff", 0.25 * max(0.0, n.z))))
    for o in parts:
        if lying is not None:
            place(o, (0, 0, -high / 2))
            place(o, (0, 0, r), (0, math.pi / 2, 0))
        place(o, up(x, z, low), (0, 0, math.radians(lying or 0)))
    return parts


def flowers(x, z, r, colors, count=6, seed=0, high=0.34):
    """Chunky little flowers in a round spot."""
    rnd = random.Random(seed * 11 + round(x * 7) + round(z * 5))
    out = []
    for i in range(count):
        a, q = rnd.uniform(0, TAU), r * math.sqrt(rnd.random())
        h = high * rnd.uniform(0.8, 1.25)
        c = rnd.choice(colors)
        px_, pz_ = x + q * math.cos(a), z + q * math.sin(a)
        out.append(stick(up(px_, pz_, 0), up(px_, pz_, h), 0.025, "#4f9a3a", around=3))
        out.append(ball(up(px_, pz_, h), (0.13, 0.13, 0.07), c, around=7, rings=3))
        out.append(ball(up(px_, pz_ + 0.02, h + 0.05), 0.045, "#ffd23c", around=5, rings=3))
    return out


def grass_tufts(spots, color="#7cc24a"):
    out = []
    for i, (x, z) in enumerate(spots):
        rnd = random.Random(i)
        for k in range(3):
            a = rnd.uniform(0, TAU)
            out.append(stick(up(x + 0.06 * math.cos(a), z), up(x + 0.18 * math.cos(a), z + 0.05 * math.sin(a), rnd.uniform(0.16, 0.28)), 0.04, color, around=3, end=0.004))
    return out


def blades(r, count, high, low_color, top_color, thick=0.085, seed=1, lean=0.16, base=None):
    """A round clump of high grass, one to hide in: one part. The light tops, dark below."""
    rnd = random.Random(seed)
    v, f = [], []
    for i in range(count):
        q = r * math.sqrt((i + 0.5) / count) * 0.94
        a = i * 2.39996
        x, y = q * math.cos(a), q * math.sin(a)
        h = high * rnd.uniform(0.78, 1.12) * (1.0 - 0.18 * (q / r) ** 2)
        lx, ly = lean * math.cos(a) * q / r + rnd.uniform(-0.12, 0.12), lean * math.sin(a) * q / r + rnd.uniform(-0.08, 0.08)
        t = rnd.uniform(-0.5, 0.5)
        dx, dy = thick * math.cos(t), thick * math.sin(t)
        n = len(v)
        v += [(x - dx, y - dy, 0), (x + dx, y + dy, 0), (x + dx * 0.9 + lx * 0.4, y + dy * 0.9 + ly * 0.4, h * 0.55), (x - dx * 0.9 + lx * 0.4, y - dy * 0.9 + ly * 0.4, h * 0.55), (x + lx, y + ly, h)]
        f += [(n, n + 1, n + 2, n + 3), (n + 3, n + 2, n + 4)]
    o = mesh_of("blades", v, f, look(low_color))
    for p in o.data.polygons:
        if p.normal.y > 0:
            p.flip()
    o.data.update()
    # lit from above like one soft bush, not every blade by itself
    o.data.use_auto_smooth = True
    o.data.normals_split_custom_set_from_vertices([Vector((p.co.x * 0.25, p.co.y * 0.25 - 0.35, 1)).normalized() for p in o.data.vertices])
    dye(o, lambda p, n, c: mix(low_color, top_color, smooth(0.05, high * 0.95, p.z)))
    parts = [o]
    if base:
        parts.append(dye(blob("base", (r * 1.0, r * 0.95, 0.10), (0, 0, 0), look(base), around=16, rings=4)))
    return parts


class Land:
    def __init__(self, name, theme):
        """theme for the game: sky [top, horizon] colours, ground = colour of the dust under the feet, sun, light..."""
        self.name = name
        self.parts, self.floor = [], []
        self.data = {"edge": [[round(A * math.cos(a), 3), round(B * math.sin(a), 3)] for a in np.arange(56) * TAU / 56],
                     "walls": [], "bushes": [], "puddles": [], "water": [], "belts": [], "pads": [], "movers": [], "springs": [], "looks": {}, "fade": [], "theme": theme}

    def add(self, parts):
        self.parts += parts if isinstance(parts, list) else [parts]

    # --- walls of the game ---

    def round(self, x, z, r, high, parts=()):
        self.data["walls"].append({"at": [x, z], "round": r, "high": high})
        self.add(list(parts))

    def wall(self, p, q, thick, high, parts=()):
        """A straight wall from p to q."""
        a, b = np.array(p, float), np.array(q, float)
        d = b - a
        turn = (math.degrees(math.atan2(-d[1], d[0])) + 90) % 180 - 90
        self.data["walls"].append({"at": [round(float(k), 3) for k in (a + b) / 2], "size": [round(float(np.linalg.norm(d)), 3), thick], "turn": round(turn, 2), "high": high})
        self.add(list(parts))

    def walls(self, points, thick, high, parts=()):
        for p, q in zip(points, points[1:]):
            self.wall(p, q, thick, high)
        self.add(list(parts))

    def block(self, x, z, wide, deep, turn, high, parts=()):
        self.data["walls"].append({"at": [x, z], "size": [wide, deep], "turn": turn, "high": high})
        self.add(list(parts))

    # --- the rest ---

    def prop(self, name, x, z, turn=0.0, scale=1.0, height=0.0, fade=False):
        """A model of its own: <id>_<name>.glb (made with self.save())."""
        key = "%s_%s" % (self.name, name)
        self.data["looks"].setdefault(key, []).append([round(x, 3), round(z, 3), turn, round(scale, 3), height])
        if fade and key not in self.data["fade"]:
            self.data["fade"].append(key)

    def hide(self, spots, name, r, patch, scale=None):
        """High grass to hide in: many round clumps are one patch."""
        for i, (x, z) in enumerate(spots):
            self.data["bushes"].append({"at": [round(x, 3), round(z, 3)], "round": r, "patch": patch})
            self.prop(name, x, z, (67 * i) % 40 - 20, scale or 1.0)

    def pond(self, line, bridges=()):
        """bridges: (a, b, wide)."""
        left = [line]
        for a, b, wide in bridges:
            left = cut_by_bridge(left, a, b, wide)
        self.data["water"] += [[[round(x, 3), round(z, 3)] for x, z in q] for q in left]

    def belt(self, a, b, wide, fast=2.4):
        """Carries from a to b."""
        a, b = np.array(a, float), np.array(b, float)
        d = b - a
        self.data["belts"].append({"at": [round(float(k), 3) for k in (a + b) / 2], "size": [round(float(np.linalg.norm(d)), 3), wide], "turn": round(math.degrees(math.atan2(-d[1], d[0])), 2), "fast": fast})

    def pad(self, x, z, r, to, look_):
        """Throws whoever steps on it to another place; look = how the game shows it (BattleStage)."""
        self.data["pads"].append({"at": [x, z], "round": r, "to": list(to), "look": look_})

    def mover(self, path, r, high, fast, name, start=0.0, roll=True):
        """Goes round on a closed path. name = its model <id>_<name>.glb, looking to -Y; roll = turns like a wheel round its x."""
        self.data["movers"].append({"path": [[round(x, 3), round(z, 3)] for x, z in path], "round": r, "high": high, "fast": fast, "from": start, "look": "%s_%s" % (self.name, name), "roll": roll})

    def spring(self, x, z, r):
        """Hearts come back here."""
        self.data["springs"].append([x, z, r])

    def save(self, name, parts, node="Prop", cut=True):
        """Writes one prop. Call before write(); parts may also be {node name: parts} with pivots {name: (x, y, z)} in node."""
        reset() if not parts else None
        o = made(node, parts)
        if cut:
            trim(o)
        export("battle/%s_%s" % (self.name, name))

    def write(self):
        """Ground and Walls are made and exported with whatever nodes are in the scene, then the rules."""
        if self.floor:
            made("Ground", self.floor)
        if self.parts:
            trim(made("Walls", self.parts))
        export("battle/land_" + self.name)
        self.check()
        with open(os.path.join(shapes.OUT, "battle/land_%s.json" % self.name), "w") as f:
            f.write("{\n" + ",\n".join('"%s": %s' % (k, json.dumps(v)) for k, v in self.data.items()) + "\n}\n")

    def check(self):
        """Prints places that are cut off or only reached through ways narrower than two penguins."""
        d, step = self.data, 0.25

        def free(x, z):
            q = -outside(x, z)
            for w in d["walls"]:
                dx, dz = x - w["at"][0], z - w["at"][1]
                if "round" in w:
                    q = min(q, math.hypot(dx, dz) - w["round"])
                else:
                    a = math.radians(w["turn"])
                    u, v = abs(dx * math.cos(a) - dz * math.sin(a)) - w["size"][0] / 2, abs(dx * math.sin(a) + dz * math.cos(a)) - w["size"][1] / 2
                    q = min(q, math.hypot(max(u, 0), max(v, 0)) + min(max(u, v), 0))
            for line in d["water"]:
                line = [tuple(p) for p in line]
                if abs(x - line[0][0]) < 14 and abs(z - line[0][1]) < 14:
                    near = to_line(x, z, line)
                    q = min(q, -near if inside(x, z, line) else near + 0.2)
            return q
        nx, nz = int(A / step), int(B / step)
        room = {(i, j): free(i * step, j * step) for i in range(-nx, nx + 1) for j in range(-nz, nz + 1)}

        def reach(size):
            start = next(k for r in range(12) for k in [(round(STARTS[0][0] / step) + r, 0)] if room.get(k, -1) > size)
            todo, seen = [start], {start}
            while todo:
                i, j = todo.pop()
                for q in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                    if q not in seen and room.get(q, -1) > size:
                        seen.add(q)
                        todo.append(q)
            return seen
        small, wide = reach(0.5), reach(0.85)
        lost = [q for q, k in room.items() if k > 0.5 and q not in small]
        near = {(i + a, j + b) for i, j in wide for a in range(-6, 7, 3) for b in range(-6, 7, 3)}
        away = [q for q in small if q not in near]
        print("model check %s: %d places, %d cut off %s, %d only through narrow ways %s" % (self.name, len(small), len(lost), [(i * step, j * step) for i, j in lost[::max(1, len(lost) // 5)]][:6], len(away), [(i * step, j * step) for i, j in away[::max(1, len(away) // 5)]][:6]))
        for i, j in [(round(x / step), round(z / step)) for x, z in STARTS]:
            if (i, j) not in wide:
                print("model check: Error, a start is not free", i * step, j * step)
