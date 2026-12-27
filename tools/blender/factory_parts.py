"""Parts of the factory of inventions (docs/references/factory_belts.jpg, factory_orders.jpg): assets/models/factory/{belt_straight,belt_right,belt_left,belt_end,
splitter,crossing,arm,arm_long,chest,plate}.glb, and the small kit of shapes that factory_goods.py and factory_machines.py use too.
One tile = 1 m, origin in its middle on the floor; belts flow towards +x. The game lays the moving rubber itself at y = 0.46.
Arms bend in the plane x-y (their joints turn round z), the wrist hangs at the end of Fore.
Usage: tools/blender/build.sh "factory_parts.py [name ...]" """
import math
import os
import sys

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sea_land import A, OUT, SKIN, TAU, Heap, export, lin, lump, mix, out, put, reset, rope, rot  # noqa: E402,F401

ORANGE, ORANGE_DARK, ORANGE_LIGHT = "#f7ab30", "#d9821c", "#ffc95c"
TEAL, TEAL_DARK, TEAL_LIGHT = "#3fae9f", "#2b8079", "#74d3bf"
STEEL, STEEL_DARK, STEEL_LIGHT = "#929aab", "#5f6679", "#c6cedb"
RUBBER = "#3d434f"
WOOD, WOOD_DARK, WOOD_LIGHT = "#c4834a", "#8a5230", "#e6b57c"
SNOW, SNOW_DARK = "#fdfeff", "#bcd9f2"
CREAM = "#fbeccb"
GOLD, GOLD_DARK, GOLD_LIGHT = "#fcc94e", "#dd9a2c", "#ffe694"
SHADE = 0.42
NONE = np.eye(3)


# --- the kit: chubby shapes in Godot axes; soft edges come from the normals, not from many triangles ---

def aim(a, b, side=(0, 0, 1)):
    """A rotation that lays +y on the way from a to b and keeps +z near side."""
    y = A(b, float) - A(a, float)
    y /= np.linalg.norm(y)
    x = np.cross(y, A(side, float))
    x /= np.linalg.norm(x)
    return np.stack([x, y, np.cross(x, y)], 1)


def place(h, other, at=(0, 0, 0), r=NONE, size=1.0):
    """Another heap put down here, r = a rotation in Godot axes."""
    c = A([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)  # Godot -> Blender
    m = c @ r @ c.T
    s = c @ (A(size, float) * np.ones(3)) if not np.isscalar(size) else np.ones(3) * size
    s = np.abs(s)
    for kind, parts in other.parts.items():
        for v, t, n, col in parts:
            k = (n / s) @ m.T
            h.put(kind, (v * s) @ m.T + c @ A(at, float), t, k / np.maximum(np.linalg.norm(k, axis=2, keepdims=True), 1e-9), col)
    return h


def rbox(size, at, color, r=0.04, turn=NONE, top=None, taper=1.0, h=None, bottom=False, kind=SKIN, low=None):
    """A box with round edges (30 triangles, 44 with its bottom). taper: how wide it is above; top, low: other colours above and below."""
    h = Heap() if h is None else h
    half = A(size, float) / 2
    v, n, c, at_ = [], [], [], {}
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                s = A((sx, sy, sz), float)
                for k in range(3):
                    p = s * (half - r)
                    p[k] = s[k] * half[k]
                    if sy < 0 and not bottom:
                        p[1] = -half[1]
                    f = 1 + (taper - 1) * (p[1] / half[1] + 1) / 2
                    at_[sx, sy, sz, k] = len(v)
                    v.append(p * (f, 1, f))
                    n.append(np.eye(3)[k] * s)
                    c.append(lin(top if top is not None and sy > 0 and k == 1 else low if low is not None and sy < 0 else color))
    faces = []
    q = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for s in (-1, 1):
        faces.append([at_[s, a, b, 0] for a, b in q])
        faces.append([at_[a, b, s, 2] for a, b in q])
        if s > 0 or bottom:
            faces.append([at_[a, s, b, 1] for a, b in q])
        for u in (-1, 1):
            faces.append([at_[s, -1, u, 0], at_[s, -1, u, 2], at_[s, 1, u, 2], at_[s, 1, u, 0]])
            if u > 0 or bottom:
                faces.append([at_[s, u, -1, 0], at_[s, u, -1, 1], at_[s, u, 1, 1], at_[s, u, 1, 0]])
                faces.append([at_[-1, u, s, 2], at_[-1, u, s, 1], at_[1, u, s, 1], at_[1, u, s, 2]])
                for w in (-1, 1):
                    faces.append([at_[s, u, w, k] for k in range(3)])
    return put(h, A(v) @ turn.T + A(at, float), faces, A(c), normals=A(n) @ turn.T, shade=SHADE, kind=kind)


def beam(a, b, wide, deep, color, r=0.03, side=(0, 0, 1), h=None, **more):
    """A box with round edges from a to b."""
    a, b = A(a, float), A(b, float)
    return rbox((wide, np.linalg.norm(b - a), deep), (a + b) / 2, color, r, aim(a, b, side), h=h, bottom=True, **more)


def slab(outline, deep, at, color, bevel=0.03, turn=NONE, side=None, h=None, back=True, hard=50, kind=SKIN):
    """A flat shape (x, y) with round edges, deep along z round its middle. side: another colour round it; back False: closed only in front."""
    h = Heap() if h is None else h
    p = A(outline, float)
    if np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]) < 0:
        p = p[::-1]
    m = len(p)
    d = np.roll(p, -1, 0) - p
    e = np.stack([d[:, 1], -d[:, 0]], 1) / np.linalg.norm(d, axis=1, keepdims=True)  # outside of the edge i -> i + 1
    before = np.roll(e, 1, 0)
    cos = np.sum(e * before, 1)
    inner = p - (e + before) / np.maximum(1 + cos, 0.35)[:, None] * bevel
    mean = (e + before) / np.maximum(np.linalg.norm(e + before, axis=1, keepdims=True), 1e-9)
    soft = cos > math.cos(math.radians(hard))
    v, n, c, f = [], [], [], []
    face, side = lin(color), lin(color if side is None else side)

    def add(q, z, nn, cc):
        v.append((q[0], q[1], z))
        n.append(nn)
        c.append(cc)
        return len(v) - 1
    z = deep / 2
    ends = ((1, z), (-1, -z)) if back else ((1, z), )
    caps = [[add(inner[i], w, (0, 0, s), face) for i in range(m)] for s, w in ends]
    for i in range(m):
        j = (i + 1) % m
        rows = []
        for q, k in ((i, i), (j, j)):
            nn = (*(mean[k] if soft[k] else e[i]), 0)
            rows.append([add(p[q], z - bevel if bevel else z, nn, side), add(p[q], -z + (bevel if back else 0), nn, side)])
        f.append([rows[0][0], rows[1][0], rows[1][1], rows[0][1]])
        if bevel:
            f.append([caps[0][i], caps[0][j], rows[1][0], rows[0][0]])
            if back:
                f.append([caps[1][i], caps[1][j], rows[1][1], rows[0][1]])
    for tri in tessellate_polygon([[Vector((*q, 0)) for q in inner]]):
        for cap in caps:
            f.append([cap[i] for i in tri])
    return put(h, A(v) @ turn.T + A(at, float), f, A(c), normals=A(n) @ turn.T, shade=SHADE, kind=kind)


def spun(profile, around=12, at=(0, 0, 0), turn=NONE, h=None, hard=38, arc=None, wobble=None, tone=None, kind=SKIN):
    """Turned round y: profile = [(radius, y, colour)] from below (outside) to the top. Two points at one place = another colour there; soft where it bends
    less than hard. arc = (from, to) for only a part of it (0 = +z, a quarter = +x); tone(a, y) -> factor of the colour."""
    h = Heap() if h is None else h
    v, n, c, f = [], [], [], []
    seg = [(profile[k], profile[k + 1]) for k in range(len(profile) - 1)]
    seg = [(a, b) for a, b in seg if abs(a[0] - b[0]) + abs(a[1] - b[1]) > 1e-6]
    nor = []
    for a, b in seg:
        q = A((b[1] - a[1], a[0] - b[0]))
        nor.append(q / np.linalg.norm(q))
    start, end = arc or (0, TAU)
    steps = around if arc is None else around + 1
    ang = [start + (end - start) * i / around for i in range(steps)]
    for k, (a, b) in enumerate(seg):
        rows = []
        for q, other in ((a, k - 1), (b, k + 1)):
            m = nor[k]
            if 0 <= other < len(seg) and nor[other] @ nor[k] > math.cos(math.radians(hard)):
                m = nor[other] + nor[k]
                m = m / np.linalg.norm(m)
            row = []
            for t in ang:
                w = q[0] * (wobble(t, q[1]) if wobble else 1)
                row.append(len(v))
                v.append((w * math.sin(t), q[1], w * math.cos(t)))
                n.append((m[0] * math.sin(t), m[1], m[0] * math.cos(t)))
                c.append(lin(q[2]) * (tone(t, q[1]) if tone else 1))
            rows.append(row)
        for i in range(around):
            j = (i + 1) % steps
            if a[0] < 1e-6:
                f.append([rows[0][i], rows[1][i], rows[1][j]])
            elif b[0] < 1e-6:
                f.append([rows[0][i], rows[0][j], rows[1][i]])
            else:
                f.append([rows[0][i], rows[0][j], rows[1][j], rows[1][i]])
    return put(h, A(v) @ A(turn).T + A(at, float), f, A(c), normals=A(n) @ A(turn).T, shade=SHADE, kind=kind)


def pin(a, b, r, color, around=8, end=None, h=None, bevel=0.0, both=False, kind=SKIN):
    """A round bolt or pole from a to b, closed at b (both: at a too)."""
    long = np.linalg.norm(A(b, float) - A(a, float))
    end = color if end is None else end
    p = [(r, 0, color), (r, long - bevel, color)]
    if bevel:
        p.append((r - bevel, long, end))
    p += [(p[-1][0], long, end), (0, long, end)]
    if both:
        p = [(0, 0, end), (r, 0, end), (r, 0, color)] + p[1:]
    return spun(p, around, a, aim(a, b, (0.03, 0.02, 1) if abs((A(b) - A(a))[2]) < 0.9 * long else (1, 0.02, 0.03)), h, kind=kind)


def ball(at, r, color, dark=None, around=9, rings=6, size=(1, 1, 1), h=None, light=None, cut=-1.0, turn=NONE, kind=SKIN, wobble=None):
    """A sphere, darker below; cut: where it begins (-1 = the whole)."""
    dark = color if dark is None else dark
    a0 = math.asin(cut)
    p = []
    for k in range(rings + 1):
        b = a0 + (math.pi / 2 - a0) * k / rings
        t = 0.5 + 0.5 * math.sin(b)
        c = mix(dark, color, min(1, t * 1.5))
        p.append((max(r * math.cos(b), 0) if k < rings else 0, r * math.sin(b), mix(c, light, max(0, t * 2 - 1.2)) if light else c))
    one = spun(p, around, hard=80, kind=kind, wobble=wobble)
    h = Heap() if h is None else h
    return place(h, one, at, turn, size)


def around_(r, count, start=0.0, y=0.0):
    return [(r * math.sin(start + TAU * i / count), y, r * math.cos(start + TAU * i / count)) for i in range(count)]


def round_end(r, x=0.0, y=0.0, a=0.0, b=TAU, steps=6):
    """Points of an arc in the plane x-y (0 = +x, a quarter = +y)."""
    return [(x + r * math.cos(a + (b - a) * i / steps), y + r * math.sin(a + (b - a) * i / steps)) for i in range(steps + 1)]


def soft_box(wide, high, r, steps=3, x=0.0, y=0.0):
    """The outline of a rectangle with round corners."""
    p = []
    for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        p += round_end(r, x + sx * (wide / 2 - r), y + sy * (high / 2 - r), k * math.pi / 2, (k + 1) * math.pi / 2, steps)
    return p


def bake(heap, solids, power=0.75, far=0.45, rays=40):
    """Soft shadows where shapes meet: rays from every corner into all the shapes of solids (heaps with places)."""
    v, t, k = [], [], 0
    for other, at in solids:
        move = A((at[0], -at[2], at[1]), float)
        for parts in other.parts.values():
            for p, q, _, _ in parts:
                v.append(p + move)
                t.append(q + k)
                k += len(p)
    tree = BVHTree.FromPolygons([Vector(p) for p in np.concatenate(v)], [tuple(map(int, q)) for q in np.concatenate(t)])
    way = []
    for i in range(rays):
        z = 1 - (2 * i + 1) / rays
        a = i * 2.399963
        way.append((math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z))
    way = A(way)

    def f(at):
        move = A((at[0], -at[2], at[1]), float)
        seen = {}

        def paint(p, n, c):
            occ = np.zeros(len(p))
            for i in range(len(p)):
                key = tuple(np.round(np.concatenate([p[i], n[i]]), 3))
                if key not in seen:
                    w = way @ n[i]
                    o = p[i] + move + n[i] * 0.012
                    dark = total = 0.0
                    for d, q in zip(way, w):
                        if q <= 0.05:
                            continue
                        total += q
                        hit = tree.ray_cast(Vector(o), Vector(d), far)
                        if hit[0] is not None:
                            dark += q * (1 - hit[3] / far) ** 0.7
                    seen[key] = dark / max(total, 1e-6)
                occ[i] = min(seen[key], 0.75)
            occ = (occ * power)[:, None]
            return np.clip(c, 0, 1) ** (1 + 0.7 * occ) * (1 - 0.55 * occ)
        heap.paint(paint)
    return f


def save(name, nodes, power=0.75, folder="factory"):
    """nodes = {name: heap or (heap, place) or (heap, place, name of the parent)}; places are those in the model."""
    ready = {}
    for k, q in nodes.items():
        q = q if isinstance(q, tuple) else (q, )
        ready[k] = (q[0], q[1] if len(q) > 1 else (0, 0, 0), q[2] if len(q) > 2 else None)
    still = [(h, at) for k, (h, at, _) in ready.items() if k == "Body" or len(ready) == 1]
    copy = [(Heap().set(h), at) for h, at in still]
    made = {}
    for k, (h, at, parent) in ready.items():
        if not k.startswith("Lamp"):
            bake(h, copy if k == "Body" and copy else [(Heap().set(h), at)], power)(at)
        p = ready[parent][1] if parent else (0, 0, 0)
        made[k] = out(k, h, tuple(A(at, float) - A(p, float)), made.get(parent))
    pts = np.concatenate([p + A((at[0], -at[2], at[1])) for h, at, _ in ready.values() for q in h.parts.values() for p, *_ in q])
    lo, hi = pts.min(0), pts.max(0)
    count = sum(h.count() for h, _, _ in ready.values())
    print("model %s: %d triangles, x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f" % (name, count, lo[0], hi[0], lo[2], hi[2], -hi[1], -lo[1]))
    os.makedirs(os.path.join(OUT, folder), exist_ok=True)
    export(folder + "/" + name)


def main(book):
    for one in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []) or book:
        reset()
        book[one]()


# --- belts ---

# across a rail: (how far from the middle of the belt, y, colour), from its inner foot over the top to its outer foot
RAIL = ((0.37, 0.36, ORANGE_DARK), (0.37, 0.505, ORANGE), (0.392, 0.53, ORANGE_LIGHT), (0.448, 0.53, ORANGE_LIGHT), (0.47, 0.505, ORANGE), (0.47, 0.315, ORANGE),
        (0.47, 0.315, TEAL), (0.47, 0.265, TEAL), (0.41, 0.265, TEAL_DARK))


def rail(h, line, foot=True):
    """A rail along a line: line(t, off) -> (x, z), t from 0 to 1 in the given steps."""
    pts, steps = line
    v, n, c, f = [], [], [], []
    for (o0, y0, c0), (o1, y1, c1) in zip(RAIL, RAIL[1:]):
        if abs(o0 - o1) < 0.01 and abs(y0 - y1) < 0.01:
            continue
        flat = A((y1 - y0, o0 - o1))
        flat = -flat / np.linalg.norm(flat)
        if y0 > 0.5 and y1 > 0.5:  # the round top
            ends = ((-1, 0.6) if o0 < 0.38 else (0, 1), (0, 1) if o1 < 0.46 else (1, 0.6))
        elif abs(y1 - y0) > 0.1:
            ends = (flat, flat)
        else:
            ends = (flat, flat)
        rows = []
        for o, y, col, m in ((o0, y0, c0, ends[0]), (o1, y1, c1, ends[1])):
            row = []
            for t in steps:
                p, q = A(pts(t, o)), A(pts(t, o + 0.01))
                s = (q - p) / 0.01
                nn = A((s[0] * m[0], m[1], s[1] * m[0]))
                row.append(len(v))
                v.append((p[0], y, p[1]))
                n.append(nn / np.linalg.norm(nn))
                c.append(lin(col if abs(y0 - y1) + abs(o0 - o1) > 0.03 or o < 0.46 else c1))
            rows.append(row)
        f += [[rows[0][i], rows[0][i + 1], rows[1][i + 1], rows[1][i]] for i in range(len(steps) - 1)]
    put(h, v, f, A(c), normals=n, shade=SHADE)
    for t, u in ((steps[0], steps[1]), (steps[-1], steps[-2])):  # closed at both ends
        d = A(pts(t, 0.42)) - A(pts(u, 0.42))
        q = [(*pts(t, o), y) for o, y, _ in (RAIL[1], RAIL[2], RAIL[3], RAIL[4], RAIL[7], RAIL[8])]
        put(h, [(x, y, z) for x, z, y in q], [tuple(range(6))], [lin(ORANGE)] * 4 + [lin(TEAL)] * 2, normals=[(d[0], 0, d[1])] * 6, shade=0.3)


def corner(x, z, start, far):
    """Lines round a corner of the tile. far: +1 = the outer rail, -1 = the inner one."""
    def line(t, o):
        a = start + t * math.pi / 2
        r = 0.5 + far * o
        return x + r * math.sin(a), z + r * math.cos(a)
    return line


def rivet(h, at, way, r=0.034, color=STEEL_LIGHT):
    a = A(at, float)
    w = A(way, float) / np.linalg.norm(way)
    spun([(r, 0, STEEL_DARK), (r * 0.72, 0.018, color), (0, 0.022, color)], 6, a, aim(a, a + w, (0.01, 1, 0.02)), h, hard=80)


def leg(h, x, z, top=0.30, r=0.05):
    spun([(0.095, 0, STEEL), (r, 0.05, STEEL_DARK), (r, 0.05, STEEL), (r, top, STEEL_DARK)], 6, (x, 0, z), h=h)


def under(h, pts, y=0.44, color=RUBBER):
    """The dark plate below the rubber."""
    v = [(x, y, z) for x, z in pts]
    put(h, v, [(i, i + 1, i + 3, i + 2) for i in range(0, len(v) - 2, 2)], [lin(color)] * len(v), normals=[(0, 1, 0)] * len(v), shade=0)


def belt_straight():
    h = Heap()
    for s in (-1, 1):
        rail(h, (lambda t, o, s=s: (t - 0.5, s * o), (0, 1)))
        for x in (-0.33, 0, 0.33):
            rivet(h, (x, 0.41, s * 0.468), (0, 0, s))
        leg(h, 0, s * 0.385)
    under(h, [(x, z) for x in (-0.5, 0.5) for z in (-0.38, 0.38)])
    save("belt_straight", {"Body": h}, 0.5)


def belt_corner(name, s):
    """s = +1: leaves at +z (right), -1: at -z (left)."""
    h = Heap()
    start = math.pi / 2 if s > 0 else 0
    rail(h, (corner(-0.5, s * 0.5, start, 1), np.linspace(0, 1, 7)))
    rail(h, (corner(-0.5, s * 0.5, start, -1), np.linspace(0, 1, 4)))
    q = [(r * math.sin(a), r * math.cos(a)) for a in start + np.linspace(0, math.pi / 2, 7) for r in (0.12, 0.88)]
    under(h, [(-0.5 + x, s * 0.5 + z) for x, z in q])
    for t in (0.17, 0.5, 0.83):
        x, z = corner(-0.5, s * 0.5, start, 1)(t, 0.460)
        rivet(h, (x, 0.41, z), (x + 0.5, 0, z - s * 0.5))
    x, z = corner(-0.5, s * 0.5, start, 1)(0.5, 0.375)
    leg(h, x, z)
    leg(h, -0.38, s * 0.38)
    save(name, {"Body": h}, 0.5)


def belt_right():
    belt_corner("belt_right", 1)


def belt_left():
    belt_corner("belt_left", -1)


def belt_end():
    h = Heap()
    a = np.linspace(math.pi / 2, -math.pi / 2, 5)

    def sweep(o0, o1, rx, ry, y, c, x=0.5):
        v = [(x + rx * math.cos(q), y + ry * math.sin(q), o) for q in a for o in (o0, o1)]
        n = [(math.cos(q), math.sin(q), 0) for q in a for _ in range(2)]
        put(h, v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(4)], [lin(c)] * 10, normals=n, shade=SHADE)
    sweep(-0.37, 0.37, 0.05, 0.10, 0.36, RUBBER)
    for s in (-1, 1):
        sweep(s * 0.37, s * 0.47, 0.06, 0.1325, 0.3975, ORANGE_LIGHT)
        for o, c in ((0.47, ORANGE), (0.37, ORANGE_DARK)):
            v = [(0.5 + 0.06 * math.cos(q), 0.3975 + 0.1325 * math.sin(q), s * o) for q in a]
            put(h, v, [(0, i, i + 1) for i in range(1, 4)], [lin(c)] * 5, normals=[(0, 0, s if o > 0.4 else -s)] * 5, shade=SHADE)
        spun([(0.05, 0, STEEL_DARK), (0.04, 0.02, STEEL_LIGHT), (0, 0.024, STEEL_LIGHT)], 8, (0.49, 0.40, s * 0.47), aim((0, 0, 0), (0, 0, s), (0, 1, 0)), h, hard=80)
    save("belt_end", {"Body": h}, 0.3)


def corners(h, tall=0.30):
    """The rails of the four corners of a tile and the edges below the rubber."""
    for k in range(4):
        a = k * math.pi / 2
        x, z = (0.5, 0.5, -0.5, -0.5)[k], (0.5, -0.5, -0.5, 0.5)[k]
        rail(h, (corner(x, z, (1, 1.5, 0, 0.5)[k] * math.pi, -1), np.linspace(0, 1, 4)))
        r = rot(a)
        v = [(-0.38, 0.45, 0.47), (0.38, 0.45, 0.47), (0.38, 0.315, 0.47), (-0.38, 0.315, 0.47), (0.38, 0.265, 0.47), (-0.38, 0.265, 0.47)]
        put(h, A(v) @ r.T, [(0, 1, 2, 3), (3, 2, 4, 5)], [lin(ORANGE), lin(TEAL)], normals=[r @ (0, 0, 1)] * 6, shade=SHADE)
        if tall:
            leg(h, x * 0.76, z * 0.76)
    under(h, [(x, z) for x in (-0.47, 0.47) for z in (-0.47, 0.47)])


def splitter():
    h, f = Heap(), Heap()
    corners(h)
    for k in range(3):  # a Y: one tail and two prongs
        a = (math.pi / 2, math.pi / 2 + 2.25, math.pi / 2 - 2.25)[k]
        long = 0.33
        d = A((math.sin(a), 0, math.cos(a)))
        rbox((0.085, 0.085, long), d * long / 2, STEEL, 0.022, rot(a), STEEL_LIGHT, h=f)
    spun([(0.10, -0.045, STEEL_DARK), (0.10, 0.05, STEEL), (0.07, 0.085, STEEL_LIGHT), (0.07, 0.085, ORANGE), (0, 0.095, ORANGE_LIGHT)], 9, h=f)
    save("splitter", {"Body": h, "SpinY_fork": (f, (0, 0.525, 0))}, 0.5)


def crossing():
    h = Heap()
    inner = [(0.40, 0.0), (0.40, 0.86)] + round_end(0.23, 0.17, 0.86, 0, math.pi / 2, 3)[1:]
    outer = [(0.50, 0.0), (0.50, 0.88)] + round_end(0.31, 0.19, 0.88, 0, math.pi / 2, 3)[1:]
    path = [(p, q) for p, q in zip(inner, outer)] + [((-p[0], p[1]), (-q[0], q[1])) for p, q in zip(inner[::-1], outer[::-1])]
    for k in range(4):
        r = rot(k * math.pi / 2)
        v, n, c, f = [], [], [], []

        def add(p, z, m, col):
            v.append((p[0], p[1], z))
            n.append(m)
            c.append(lin(col))
            return len(v) - 1
        rows = []
        for i, (p, q) in enumerate(path):
            p, q = A(p), A(q)
            d = q - p
            d = d / np.linalg.norm(d) if 1 < i < len(path) - 2 else A((np.sign(q[0]), 0))
            b = 0.024
            rows.append([add(p, 0.41, (-d[0], -d[1], 0), ORANGE_DARK), add(p, 0.5, (-d[0], -d[1], 0), ORANGE_DARK), add(p, 0.5, (0, 0, 1), ORANGE), add(q - d * b, 0.5, (0, 0, 1), ORANGE),
                         add(q, 0.5 - b, (d[0], d[1], 0), ORANGE_LIGHT), add(q, 0.41, (d[0], d[1], 0), ORANGE_LIGHT)])
        for i in range(len(rows) - 1):
            legs = i in (0, len(rows) - 2)
            for a, b in ((0, 1), (2, 3), (3, 4), (4, 5)):
                if legs and a == 4:
                    continue  # the neighbour closes the post
                f.append([rows[i][a], rows[i + 1][a], rows[i + 1][b], rows[i][b]])
        put(h, A(v) @ r.T, f, A(c), normals=A(n) @ r.T, shade=SHADE)
    # the roof: a cushion with cut corners between the arches
    v, n, f, c = [], [], [], []
    for y, e, w in ((0.84, 0.455, 0.455), (0.98, 0.44, 0.452), (1.10, 0.34, 0.45), (1.17, 0.20, 0.44), (1.225, 0.14, 0.31), (1.245, 0.0, 0.0)):
        for x, z in ((e, w), (w, e), (w, -e), (e, -w), (-e, -w), (-w, -e), (-w, e), (-e, w)):
            v.append((x, y, z))
            m = A((x, 0, z)) / max(np.hypot(x, z), 1e-9)
            up = (y - 0.84) / 0.36
            n.append((m[0] * (1.05 - up), 0.08 + up, m[2] * (1.05 - up)))
            c.append(mix(TEAL_DARK, TEAL_LIGHT, 0.35 + 0.75 * up))
    for k in range(5):
        for i in range(8):
            j = (i + 1) % 8
            if k > 2 or i % 2 == 0:
                f.append([8 * k + i, 8 * k + j, 8 * k + 8 + j, 8 * k + 8 + i])
    n = A(n)
    put(h, v, f, A(c), normals=n / np.linalg.norm(n, axis=1, keepdims=True), shade=0.2)
    under(h, [(x, z) for x in (-0.5, 0.5) for z in (-0.38, 0.38)])
    under(h, [(x, z) for x in (-0.38, 0.38) for z in (-0.5, 0.5)], 0.439)
    for k in range(4):  # an edge below the rubber
        r = rot(k * math.pi / 2)
        for y0, y1, c in ((0.45, 0.315, ORANGE), (0.315, 0.265, TEAL)):
            put(h, A([(-0.4, y0, 0.46), (0.4, y0, 0.46), (0.4, y1, 0.46), (-0.4, y1, 0.46)]) @ r.T, [(0, 1, 2, 3)], [lin(c)] * 4, normals=[r @ (0, 0, 1)] * 4, shade=SHADE)
        rivet(h, r @ (0.0, 1.135, 0.5), r @ (0, 0, 1), 0.03)
    save("crossing", {"Body": h}, 0.55)


def tunnel():
    """The beginning of a tunnel: a slope down under a mint roof. Its end is the same, turned round."""
    h = Heap()
    path = [(0.40, 0.0), (0.40, 0.62)] + round_end(0.24, 0.16, 0.62, 0, math.pi / 2, 4)[1:]
    path += [(-a, b) for a, b in path[::-1]]

    def arch(x0, x1, thick, out, front, inner):
        v, n, c, f = [], [], [], []
        for i, (z, y) in enumerate(path):
            p, q = A(path[max(i - 1, 0)]), A(path[min(i + 1, len(path) - 1)])
            m = A((-(q - p)[1], (q - p)[0]))
            m = -m / np.linalg.norm(m)
            if i in (0, len(path) - 1):
                m = A((np.sign(z), 0))
            o = A((z, y)) + m * thick
            for x, (pz, py), nn, col in ((x0, (z, y), (0, -m[1], -m[0]), inner), (x1, (z, y), (0, -m[1], -m[0]), inner), (x0, (z, y), (-1, 0, 0), front), (x0, o, (-1, 0, 0), front),
                                         (x0, o, (0, m[1], m[0]), out), (x1, o, (0, m[1], m[0]), out), (x1, o, (1, 0, 0), front), (x1, (z, y), (1, 0, 0), front)):
                v.append((x, py, pz))
                n.append(nn)
                c.append(lin(col))
        for i in range(len(path) - 1):
            for a in (0, 2, 4, 6):
                f.append([8 * i + a, 8 * i + a + 1, 8 * i + 9 + a, 8 * i + 8 + a])
        put(h, A(v), f, A(c), normals=A(n), shade=SHADE)
    arch(0.02, 0.46, 0.07, TEAL_LIGHT, TEAL, "#1d3b42")
    arch(-0.05, 0.07, 0.105, ORANGE_LIGHT, ORANGE, ORANGE_DARK)
    arch(0.38, 0.49, 0.105, ORANGE_LIGHT, ORANGE, ORANGE_DARK)
    for x, s, c in ((0.44, -1, "#14282e"), (0.47, 1, TEAL)):  # closed behind
        put(h, [(x, 0.4, 0)] + [(x, y, z) for z, y in path], [(0, i, i + 1) for i in range(1, len(path))] + [(0, len(path), 1)], [lin(c)] * (len(path) + 1), normals=[(s, 0, 0)] * (len(path) + 1), shade=0)
    v = [(-0.5, 0.445, z) for z in (-0.38, 0.38)] + [(0.3, 0.105, z) for z in (-0.38, 0.38)]
    put(h, v, [(0, 1, 3, 2)], [lin(RUBBER)] * 4, normals=[(0.4, 0.9, 0)] * 4, shade=0)
    for s in (-1, 1):
        beam((-0.48, 0.40, s * 0.42), (0.24, 0.10, s * 0.42), 0.09, 0.20, ORANGE, 0.03, (0, 0, 1), h)
        rivet(h, (-0.30, 0.33, s * 0.468), (0, 0, s))
        rivet(h, (0.22, 0.40, s * 0.47), (0, 0, s), 0.045)
    save("tunnel", {"Body": h}, 0.5)


# --- arms ---

def link(h, long, wide, deep, color, dark, bolt, end=0.8):
    """A chubby link from its joint (0, 0, 0) up to (0, long, 0); the joints turn round z."""
    r0, r1 = wide / 2, wide / 2 * end
    outline = round_end(r0, 0, 0, math.pi * 1.06, math.pi * 1.94, 3) + round_end(r1, 0, long, 0.05, math.pi - 0.05, 3)
    slab(outline, deep, (0, 0, 0), color, 0.022, h=h)
    for s in (-1, 1):
        w = r1 * 0.46
        z = s * (deep / 2 + 0.003)
        a, b = r0 * 1.25, long - r1 * 1.35
        put(h, [(-w, a, z), (w, a, z), (w, b, z), (-w, b, z)], [(0, 1, 2, 3)], [lin(dark)] * 4, normals=[(0, 0, s)] * 4, shade=0)
        pin((0, long, s * deep * 0.4), (0, long, s * (deep / 2 + 0.03)), r1 * 0.60, bolt, 6, h=h)


def claw(shut, hub, hub_dark):
    """Hangs from the wrist: three chubby fingers."""
    h = Heap()
    spun([(0.0, -0.10, hub_dark), (0.075, -0.115, hub_dark), (0.10, -0.075, hub), (0.075, -0.035, hub), (0.05, -0.03, STEEL), (0.045, 0.03, STEEL)], 7, h=h, hard=60)
    for k in range(3):
        a = TAU * k / 3 + math.pi / 6
        # the fingers as three rows of a bent bar: (how far out, how high, thick, wide)
        rows = ((0.05, -0.085, 0.034, 0.055), (0.185, -0.12, 0.034, 0.050), (0.195, -0.225, 0.030, 0.045), (0.125, -0.31, 0.018, 0.036)) if shut else \
            ((0.05, -0.085, 0.034, 0.055), (0.20, -0.105, 0.034, 0.050), (0.255, -0.20, 0.030, 0.045), (0.215, -0.285, 0.018, 0.036))
        v, n, c = [], [], []
        for i, (x, y, t, w) in enumerate(rows):
            p, q = rows[max(i - 1, 0)], rows[min(i + 1, 3)]
            d = A((q[0] - p[0], q[1] - p[1]))
            d /= np.linalg.norm(d)
            o = A((-d[1], d[0]))  # outside and above
            for s, u in ((1, -1), (1, 1), (-1, 1), (-1, -1)):
                v.append((x + s * o[0] * t, y + s * o[1] * t, u * w))
                m = A((s * o[0], s * o[1], u * 0.8))
                n.append(m / np.linalg.norm(m))
                c.append(mix(STEEL, STEEL_LIGHT if s > 0 else STEEL_DARK, 0.65))
        f = [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for i in range(3) for j in range(4)] + [(12, 13, 14, 15)]
        r = rot(a - math.pi / 2)
        put(h, A(v) @ r.T, f, A(c), normals=A(n) @ r.T, shade=SHADE)
    return h


def make_arm(name, long, color, dark, light, foot, foot_light, bolt, hub, hub_dark, wide):
    base, post, upper, fore = Heap(), Heap(), Heap(), Heap()
    spun([(0.40, 0, foot), (0.40, 0.06, foot), (0.36, 0.09, foot_light), (0.27, 0.095, foot), (0.27, 0.095, dark), (0.265, 0.26, color), (0.235, 0.30, light)], 11, h=base)
    for p in around_(0.32, 6, 0.3, 0.098):
        v = [A(p) + q for q in around_(0.026, 5)]
        put(base, v, [(0, 1, 2, 3, 4)], [lin(STEEL_LIGHT if name == "arm_long" else "#d7ece6")] * 5, normals=[(0, 1, 0)] * 5, shade=0)
    spun([(0.238, -0.01, dark), (0.232, 0.045, color), (0.0, 0.05, color)], 11, h=post)
    for s in (-1, 1):  # the fork
        outline = [(-0.155, 0.02), (0.155, 0.02)] + round_end(0.125, 0, 0.22, 0, math.pi, 4)
        slab(outline, 0.07, (0, 0, s * 0.135), color, 0.02, rot(0 if s > 0 else math.pi), h=post, back=False, side=light)
        pin((0, 0.22, s * 0.15), (0, 0.22, s * 0.20), 0.068, bolt, 6, h=post)
    link(upper, long, wide * 1.18, 0.175, color, dark, bolt, 0.88)
    link(fore, long, wide * 0.90, 0.125, light, dark, bolt, 0.78)
    top = 0.52 + 2 * long
    save(name, {"Base": base, "Post": (post, (0, 0.30, 0)), "Upper": (upper, (0, 0.52, 0)), "Fore": (fore, (0, 0.52 + long, 0)), "Claw": (claw(False, hub, hub_dark), (0, top, 0)),
                "ClawShut": (claw(True, hub, hub_dark), (0, top, 0))}, 0.5)


def arm():
    make_arm("arm", 0.62, "#f9b233", "#d98a1c", "#ffc654", TEAL_DARK, TEAL_LIGHT, STEEL, "#f9a42c", "#c9761a", 0.20)


def arm_long():
    make_arm("arm_long", 1.08, "#4d9ce6", "#2f6fbd", "#74bdf5", "#5a668e", "#8d9ac0", "#f9b233", "#f9b233", "#c9761a", 0.225)


# --- the chest and the plate ---

def boards(h, x0, x1, y0, y1, z, rows, r=NONE, at=(0, 0, 0), color=WOOD, e=0.006):
    """Flat boards on a side (its normal is +z before r turns it), lying one above another."""
    for k in range(rows):
        a, b = y0 + (y1 - y0) * k / rows + e, y0 + (y1 - y0) * (k + 1) / rows - e
        v = A([(x0, a, z), (x1, a, z), (x1, b, z), (x0, b, z)]) @ r.T + A(at)
        c = mix(color, WOOD_LIGHT, (0.18, 0.42, 0.05, 0.3)[(k * 3 + int(abs(x0) * 7)) % 4])
        put(h, v, [(0, 1, 2, 3)], A([c * 0.86, c * 0.86, c * 1.08, c * 1.08]), normals=[r @ (0, 0, 1)] * 4, shade=0.3)


def chest():
    w, d, y = 0.84, 0.64, 0.42  # outside size, the height of the edge
    h, lid = Heap(), Heap()
    seam = "#6b3a1e"
    for k in range(4):
        r = rot(k * math.pi / 2)
        long, deep = (w, d) if k % 2 == 0 else (d, w)
        a = long / 2 - 0.02
        put(h, A([(-a, 0.03, deep / 2 - 0.026), (a, 0.03, deep / 2 - 0.026), (a, y, deep / 2 - 0.026), (-a, y, deep / 2 - 0.026)]) @ r.T, [(0, 1, 2, 3)], [lin(seam)] * 4, normals=[r @ (0, 0, 1)] * 4, shade=0)
        boards(h, -a + 0.05, a - 0.05, 0.05, y - 0.045, deep / 2 - 0.018, 3, r)
        # the inside
        i = 0.055
        put(h, A([(-a, 0.06, i - deep / 2), (a, 0.06, i - deep / 2), (a, y, i - deep / 2), (-a, y, i - deep / 2)]) @ r.T, [(0, 1, 2, 3)], [lin("#5a3018")] * 2 + [lin("#9a5c30")] * 2, normals=[r @ (0, 0, 1)] * 4, shade=0)
        rbox((long, 0.055, 0.06), r @ (0, y - 0.0275, deep / 2 - 0.03), WOOD, 0.014, r, WOOD_LIGHT, h=h)
        s = r @ (0, 0, 1)
        sx, sz = ((1, 1), (1, -1), (-1, -1), (-1, 1))[k]
        for q in (0.075, y - 0.065):  # iron corners
            rbox((0.105, 0.13, 0.105), (sx * (w / 2 - 0.036), q, sz * (d / 2 - 0.036)), STEEL, 0.026, h=h, top=STEEL_LIGHT)
    put(h, [(-w / 2 + 0.05, 0.065, -d / 2 + 0.05), (w / 2 - 0.05, 0.065, -d / 2 + 0.05), (w / 2 - 0.05, 0.065, d / 2 - 0.05), (-w / 2 + 0.05, 0.065, d / 2 - 0.05)], [(0, 1, 2, 3)], [lin("#4a2713")] * 4, normals=[(0, 1, 0)] * 4, shade=0)
    slab(soft_box(0.15, 0.15, 0.03, 1), 0.05, (0, y - 0.075, d / 2 + 0.012), STEEL_LIGHT, 0.014, h=h, back=False)
    put(h, [(-0.018, y - 0.115, d / 2 + 0.04), (0.018, y - 0.115, d / 2 + 0.04), (0.018, y - 0.055, d / 2 + 0.04), (-0.018, y - 0.055, d / 2 + 0.04)], [(0, 1, 2, 3)], [lin("#3a3f4c")] * 4, normals=[(0, 0, 1)] * 4, shade=0)
    for s in (-1, 1):  # rope handles
        rope([(s * (w / 2 - 0.02), 0.27, -0.11), (s * (w / 2 + 0.055), 0.23, -0.10), (s * (w / 2 + 0.065), 0.17, 0), (s * (w / 2 + 0.055), 0.23, 0.10), (s * (w / 2 - 0.02), 0.27, 0.11)], 0.024, "#e3b876", 4, h)
    # the lid; its origin lies at the hinge behind
    m = 6
    arc = [(-d / 2 * math.cos(math.pi * i / m), 0.035 + 0.23 * math.sin(math.pi * i / m)) for i in range(m + 1)]

    def cover(x0, x1, lift, col, inside=None, e=0.0):
        v, n, c, f = [], [], [], []
        for i in range(m):
            p, q = A(arc[i]), A(arc[i + 1])
            dd = q - p
            nn = A((-dd[1], dd[0])) / np.linalg.norm(dd)
            k = len(v)
            for u in (p + dd * e + nn * lift, q - dd * e + nn * lift):
                for x in (x0, x1):
                    v.append((x, u[1], u[0] + d / 2))
                    n.append((0, nn[1], nn[0]))
                    c.append(mix(col, WOOD_LIGHT, (0.1, 0.4, 0.22)[i % 3]) if inside is None else lin(inside))
            f.append((k, k + 1, k + 3, k + 2))
        put(lid, v, f, A(c), normals=n, shade=0.35)
    cover(-w / 2 + 0.02, w / 2 - 0.02, -0.006, WOOD, seam)
    cover(-w / 2 + 0.05, w / 2 - 0.05, 0.004, WOOD, None, 0.06)
    for s in (-1, 1):
        cover(*sorted((s * w / 2, s * (w / 2 - 0.10))), 0.016, WOOD, STEEL)
        side = [(z, q) for z, q in arc]
        v = [(s * w / 2, q + 0.008, z + d / 2) for z, q in side]
        put(lid, v, [tuple(range(m + 1))], [mix(WOOD_DARK, WOOD, 0.8)] * (m + 1), normals=[(s, 0, 0)] * (m + 1), shade=0)
    for z in (0.02, d - 0.02):
        rbox((w, 0.05, 0.06), (0, 0.027, z), WOOD, 0.014, NONE, WOOD_LIGHT, h=lid)
    slab([(-0.045, -0.06), (0.045, -0.06), (0.045, 0.10), (-0.045, 0.10)], 0.04, (0, 0.04, d + 0.03), STEEL, 0.012, h=lid, back=False)
    save("chest", {"Body": h, "Lid": (lid, (0, y, -d / 2))}, 0.6)


def plate():
    h = Heap()

    def shine(a, y):  # broad soft streaks like on polished metal
        return 1 + 0.06 * math.cos(2 * (a - 0.7)) * (y > 0.3)
    spun([(0.95, 0, TEAL_DARK), (0.95, 0.03, TEAL), (0.93, 0.22, TEAL), (0.93, 0.22, GOLD_DARK), (0.95, 0.24, GOLD_DARK), (0.95, 0.37, GOLD), (0.90, 0.42, GOLD_LIGHT), (0.80, 0.42, GOLD), (0.76, 0.375, GOLD_DARK), (0.76, 0.375, GOLD), (0, 0.375, GOLD)], 28, h=h, tone=shine)
    # a light stripe across the plate
    v = []
    for a, b in ((-0.30, -0.04), (0.06, 0.14)):
        k = len(v)
        for o in (a, b):
            q = math.sqrt(0.70 ** 2 - o * o)
            v += [A((o * 0.75 + s * q * 0.66, 0.379, o * 0.66 - s * q * 0.75)) for s in (-1, 1)]
        put(h, v[k:], [(0, 1, 3, 2)], [lin(GOLD_LIGHT)] * 4, normals=[(0, 1, 0)] * 4, shade=0)
    rbox((0.26, 0.12, 0.07), (0, 0.10, 0.925), TEAL_LIGHT, 0.02, h=h)
    save("plate", {"Body": h}, 0.4)


ALL = {"belt_straight": belt_straight, "belt_right": belt_right, "belt_left": belt_left, "belt_end": belt_end, "splitter": splitter, "crossing": crossing, "tunnel": tunnel, "arm": arm, "arm_long": arm_long,
       "chest": chest, "plate": plate}

if __name__ == "__main__":
    main(ALL)
