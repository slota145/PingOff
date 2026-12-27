"""The kit of the islands of the galleon game (sea_islands.py, sea_scenery.py, sea_things.py): soft terraces with cliffs, beaches, paths, stairs, piers, palms, rocks of
stone and ice, and the map of places where a penguin may walk. Everything is written in Godot axes: x, y up, z towards the player; 0 = the calm water.
A model is a Heap of kart_soft.py; every island has a full version (Near), a simple one for far away (Low) and lights (Glow)."""
import json
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils.geometry import delaunay_2d_cdt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kart_soft  # noqa: E402
from kart_soft import Heap, frond, lathe, lin, lump, mix, node, one_kind, smooth, tuft  # noqa: E402,F401
from shapes import OUT, export, reset  # noqa: E402,F401

A = np.array
TAU = 2 * math.pi
FILE = os.path.join(OUT, "sea", "islands.json")
SHADE = 0.55
DEBUG = 0
SKIN = "paint_both"
kart_soft.ROUGH["paint"] = 0.55

WOOD, WOOD_DARK, WOOD_LIGHT = "#b0713c", "#7d4826", "#d49a5c"
SAND, SAND_DARK, SAND_WET = "#fbe2a4", "#ecc67e", "#d9ae6c"
GRASS, GRASS_DARK, GRASS_LIGHT = "#86c944", "#5aa536", "#b4e262"
SNOW, SNOW_DARK = "#fbfdff", "#cfe4f8"
ICE, ICE_DARK, ICE_LIGHT = "#8fd3f2", "#4a9fd6", "#d3f2fc"
STONE, STONE_DARK, STONE_LIGHT = "#a69c94", "#6f6666", "#cbc3b8"
EARTH, EARTH_DARK, EARTH_LIGHT = "#a5745a", "#6d4740", "#c9977a"


def out(name, heap, at=(0, 0, 0), parent=None):
    """A node; every triangle is turned to the side its normals look to (the game lights both sides)."""
    for parts in heap.parts.values():
        for i, (v, t, n, c) in enumerate(parts):
            cr = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
            bad = np.sum(cr * n.sum(1), 1) < 0
            if bad.any():
                t, n, c = t.copy(), n.copy(), c.copy()
                t[bad], n[bad], c[bad] = t[bad][:, ::-1], n[bad][:, ::-1], c[bad][:, ::-1]
                parts[i] = (v, t, n, c)
    return node(name, heap, at, parent)


# --- small shapes, all in Godot axes ---

def put(h, v, faces, colors, flat=False, shade=SHADE, kind=SKIN, normals=None, up=False):
    """up: every face looks up."""
    v = np.asarray(v, float)
    if up:
        faces = [f if np.cross(v[f[1]] - v[f[0]], v[f[2]] - v[f[0]])[1] >= 0 else f[::-1] for f in faces]
    if normals is not None:
        normals = np.asarray(normals, float)[:, [0, 2, 1]] * (1, -1, 1)
    return h.faces(np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1), faces, colors, kind, flat, normals, 0 if kind.startswith("glow") else shade)


def solid(h, v, faces, colors, **more):
    """A convex body: every face is turned to look outside."""
    v = np.asarray(v, float)
    m = v.mean(0)
    out = []
    for f in faces:
        n = np.cross(v[f[1]] - v[f[0]], v[f[2]] - v[f[0]])
        if len(f) > 3 and np.linalg.norm(n) < 1e-6:
            n = np.cross(v[f[2]] - v[f[0]], v[f[3]] - v[f[0]])
        out.append(f if n @ (v[list(f)].mean(0) - m) >= 0 else f[::-1])
    return put(h, v, out, colors, **more)


def rot(turn=0.0, tilt=0.0, roll=0.0):
    """Godot axes: roll round z, then tilt round x, then turn round y."""
    c, s = math.cos, math.sin
    y = A([[c(turn), 0, s(turn)], [0, 1, 0], [-s(turn), 0, c(turn)]])
    x = A([[1, 0, 0], [0, c(tilt), -s(tilt)], [0, s(tilt), c(tilt)]])
    z = A([[c(roll), -s(roll), 0], [s(roll), c(roll), 0], [0, 0, 1]])
    return y @ x @ z


def box(size, at, color, turn=0.0, tilt=0.0, roll=0.0, top=None, bevel=0.0, kind=SKIN, h=None, shade=SHADE):
    """top: another colour of the upper face. bevel: soft upper edges."""
    h = h or Heap()
    x, y, z = (s / 2 for s in size)
    r = rot(turn, tilt, roll)
    if bevel:
        b = bevel
        rows = [(x, -y, z), (x, y - b, z), (x - b, y, z - b)]
    else:
        rows = [(x, -y, z), (x, y, z)]
    v = [(sx * a, q, sz * c) for a, q, c in rows for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    f = [(k * 4 + i, k * 4 + (i + 1) % 4, k * 4 + 4 + (i + 1) % 4, k * 4 + 4 + i) for k in range(len(rows) - 1) for i in range(4)]
    n = len(f)
    f += [(0, 1, 2, 3), tuple(range(len(v) - 4, len(v)))]
    c = [color] * n + [color, color if top is None else top]
    if bevel:
        c[4:8] = [mix(color, "#ffffff", 0.22)] * 4
    if len(f) == len(v):  # as many faces as points: the colours are those of the faces
        f.append(f[0])
        c.append(c[0])
    return solid(h, A(v) @ r.T + A(at, float), f, [lin(q) for q in c], flat=True, kind=kind, shade=shade)


def post(a, b, r, color, around=7, end=None, r2=None, cap=0.0, h=None, kind=SKIN, bands=None, steps=1, foot=False):
    """A round pole from a to b (closed above); bands(t) -> colour along it."""
    h = h or Heap()
    a, b = A(a, float), A(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    u = np.cross(d, (0.02, 0.03, 1.0) if abs(d[2]) < 0.9 else (1.0, 0.03, 0.02))
    u /= np.linalg.norm(u)
    w = np.cross(d, u)
    r2 = r if r2 is None else r2
    v, c, n, f = [], [], [], []
    for k in range(steps + 1):
        t = k / steps
        for i in range(around):
            q = TAU * i / around
            e = u * math.cos(q) + w * math.sin(q)
            v.append(a + (b - a) * t + e * (r + (r2 - r) * t))
            n.append(e)
            c.append(lin(bands(t) if bands else color))
    for k in range(steps):
        for i in range(around):
            j = (i + 1) % around
            f.append((k * around + i, k * around + j, (k + 1) * around + j, (k + 1) * around + i))
    v.append(b + d * cap)
    n.append(d)
    c.append(lin(end or color))
    m = len(v)
    for i in range(around):
        v.append(v[steps * around + i])
        n.append(d)
        c.append(lin(end or color))
    f += [(m - 1, m + i, m + (i + 1) % around) for i in range(around)]
    if foot:
        m = len(v)
        for i in range(around):
            v.append(v[i])
            n.append(-d)
            c.append(lin(end or color))
        f.append(tuple(m + i for i in reversed(range(around))))
    return put(h, v, f, A(c), normals=n, kind=kind)


def rope(points, r, color, around=4, h=None, closed=False, kind=SKIN, sizes=None):
    h = h or Heap()
    p = A(points, float)
    m = len(p)
    d = np.roll(p, -1, 0) - np.roll(p, 1, 0) if closed else np.gradient(p, axis=0)
    d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
    v, n, f = [], [], []
    u = np.cross(d[0], (0.1, 1.0, 0.2) if abs(d[0][1]) < 0.9 else (1.0, 0.1, 0.2))
    for i in range(m):
        u = u - d[i] * (u @ d[i])
        u /= np.linalg.norm(u)
        w = np.cross(d[i], u)
        for k in range(around):
            q = TAU * k / around
            e = u * math.cos(q) + w * math.sin(q)
            v.append(p[i] + e * (sizes[i] if sizes is not None else r))
            n.append(e)
    for i in range(m if closed else m - 1):
        i2 = (i + 1) % m
        f += [(i * around + k, i * around + (k + 1) % around, i2 * around + (k + 1) % around, i2 * around + k) for k in range(around)]
    c = [lin(color(i / (m - 1)) if callable(color) else color) for i in range(m) for _ in range(around)]
    return put(h, v, f, A(c), normals=n, kind=kind)


def sag(a, b, down, count=6):
    a, b = A(a, float), A(b, float)
    return [tuple(a + (b - a) * t - A((0, down * 4 * t * (1 - t), 0))) for t in np.linspace(0, 1, count + 1)]


def disc(at, r, color, middle=None, around=12, wobble=0.0, seed=0, kind=SKIN, h=None, rz=None):
    h = h or Heap()
    v, c = [at], [lin(middle or color)]
    for i in range(around):
        a = TAU * i / around
        k = 1 + wobble * math.sin(3 * a + seed) + 0.5 * wobble * math.sin(5 * a + 2 * seed)
        v.append((at[0] + r * k * math.sin(a), at[1], at[2] + (rz or r) * k * math.cos(a)))
        c.append(lin(color))
    return put(h, v, [(0, 1 + i, 1 + (i + 1) % around) for i in range(around)], A(c), kind=kind, shade=0)


def gem(at, toward, long, wide, color, light, sides=6, h=None, kind="glow"):
    """A crystal with painted facets."""
    h = h or Heap()
    d = A(toward, float) / np.linalg.norm(toward)
    x = np.cross(d, (0.3, 0.2, 1.0))
    x /= np.linalg.norm(x)
    y = np.cross(d, x)
    v, c, f = [], [], []
    for z, w in ((0, 0.72), (0.66, 1.0)):
        v += [A(at) + d * z * long + (x * math.cos(TAU * i / sides) + y * math.sin(TAU * i / sides)) * w * wide for i in range(sides)]
    v.append(A(at) + d * long)
    for i in range(sides):
        j = (i + 1) % sides
        k = 0.5 + 0.5 * math.sin(i * 2.4 + 0.6)
        f.append((i, j, sides + j, sides + i))
        c.append(mix(color, light, 0.55 * k))
        f.append((sides + i, sides + j, 2 * sides))
        c.append(mix(color, light, 0.45 + 0.55 * (1 - k)))
    return solid(h, v, f, A(c), flat=True, kind=kind)


def crystals(count, tall, color, light, seed=1, kind="glow", sides=6):
    rnd = random.Random(seed)
    h = Heap()
    gem((0, -0.2, 0), (0.06, 1, 0.1), tall, tall * 0.17, color, light, sides, h, kind)
    for i in range(count - 1):
        a = TAU * i / (count - 1) + rnd.uniform(-0.2, 0.2)
        q = rnd.uniform(0.35, 0.72)
        gem((math.sin(a) * tall * 0.13, -0.2, math.cos(a) * tall * 0.13), (math.sin(a) * 0.6, 1, math.cos(a) * 0.6), tall * q, tall * 0.13 * (0.6 + 0.6 * q), color, light, sides, h, kind)
    return h


# --- rocks and ice ---

def chunk(rx, rz, tall, seed=1, sides=7, colors=(ICE, ICE_DARK, ICE_LIGHT), cap=SNOW, cap_low=SNOW_DARK, thick=0.8, taper=0.72, lean=(0, 0), slant=0.12, deep=2.5, low=False, rough=0.16, drip=0.5):
    """A block with flat sides and a soft thick cover (snow, moss) on its top. It stands at (0, 0, 0) and goes on deep metres below it."""
    rnd = random.Random(seed)
    h = Heap()
    turn = rnd.uniform(0, TAU)
    ang = [turn + TAU * (i + rnd.uniform(-0.25, 0.25)) / sides for i in range(sides)]
    rad = [1 + rnd.uniform(-rough, rough) for _ in range(sides)]
    sx, sz = rnd.uniform(-slant, slant), rnd.uniform(-slant, slant)
    levels = [(-deep, 1.10), (tall, taper)] if low else [(-deep, 1.10), (tall * rnd.uniform(0.35, 0.6), (1 + taper) / 2 + 0.07), (tall, taper)]
    rows = []
    for k, (y, r) in enumerate(levels):
        t = max(y, 0) / tall
        row = []
        for i in range(sides):
            j = 1 + (rnd.uniform(-0.10, 0.10) if 0 < k < len(levels) - 1 else 0)
            x, z = rx * r * rad[i] * j * math.sin(ang[i]), rz * r * rad[i] * j * math.cos(ang[i])
            row.append((x + lean[0] * t, y + ((sx * x + sz * z) if k == len(levels) - 1 else (rnd.uniform(-0.12, 0.12) * tall if k else 0)), z + lean[1] * t))
        rows.append(row)
    v = [p for row in rows for p in row]
    f, c = [], []
    for k in range(len(rows) - 1):
        for i in range(sides):
            j = (i + 1) % sides
            tone = rnd.random()
            a, b, p, q = k * sides + i, k * sides + j, (k + 1) * sides + i, (k + 1) * sides + j
            for tri in (((a, b, q), (a, q, p)) if rnd.random() < 0.5 else ((a, b, p), (b, q, p))):
                m = 0.5 * tone + 0.5 * rnd.random()
                base = mix(colors[0], colors[1], max(0, 0.55 - m) * 1.8)
                f.append(tri)
                c.append(mix(base, colors[2], max(0, m - 0.5) * 1.7))
    top = len(v) - sides
    f.append(tuple(range(top, top + sides)))
    c.append(lin(cap or colors[2]))
    if cap and low:  # the cover of the simple one: a band below its edge
        edge = A(rows[-1])
        m = len(v)
        v += list((edge - edge.mean(0)) * (1.06, 1, 1.06) + edge.mean(0) - (0, thick * 0.75, 0)) + list((edge - edge.mean(0)) * (1.04, 1, 1.04) + edge.mean(0) + (0, thick * 0.5, 0))
        for i in range(sides):
            f.append((m + i, m + (i + 1) % sides, m + sides + (i + 1) % sides, m + sides + i))
            c.append(mix(cap, cap_low, 0.35))
        f[-sides - 1] = tuple(m + sides + i for i in range(sides))
    put(h, v, f, A(c), flat=True, shade=0.45)
    if not cap or low:
        return h
    top = A(rows[-1])
    mid = top.mean(0)
    v, c, f = [], [], []
    m = sides * 2
    ring = [top[i // 2] if i % 2 == 0 else (top[i // 2] + top[(i // 2 + 1) % sides]) / 2 for i in range(m)]
    for y, r in ((None, 1.10), (0.10, 1.13), (0.72, 0.99), (1.0, 0.62)):
        for i in range(m):
            p = mid + (ring[i] - mid) * (r - (0.03 if i % 2 else 0) * (r > 1), 1, r - (0.03 if i % 2 else 0) * (r > 1))
            p[1] += thick * (-drip * rnd.uniform(0.3, 1.4) if y is None else y)
            v.append(p)
            c.append(mix(cap, cap_low, 0.75 if y is None else 0.25 if y < 0.5 else 0))
    v.append(mid + (0, thick * 1.05, 0))
    c.append(lin(cap))
    for k in range(3):
        for i in range(m):
            j = (i + 1) % m
            f.append((k * m + i, k * m + j, (k + 1) * m + j, (k + 1) * m + i))
    f += [(3 * m + i, 3 * m + (i + 1) % m, 4 * m) for i in range(m)]
    return put(h, v, f, A(c), shade=0.4)


def stone(r, tall=None, seed=1, color=STONE, dark=STONE_DARK, around=8, rings=4):
    return lump((r, r * 0.86, tall or r * 0.8), color, dark, seed, around, rings, 0.16, True, SKIN, -0.35)


# --- plants ---

def palm(tall=9.0, lean=1.6, turn=0.0, seed=1, leaf=4.4, count=8, colors=("#3f9a34", "#a4e04e"), wood=("#c08a54", "#7f5233"), low=False):
    """A chubby palm; it leans towards turn."""
    h = Heap()
    rnd = random.Random(seed)
    n = 3 if low else 7
    way = A((math.sin(turn), 0, math.cos(turn)))
    pts = [way * lean * (t ** 1.8) + A((0, tall * t - 0.4 * (t == 0), 0)) for t in np.linspace(0, 1, n)]
    v, c, f = [], [], []
    around = 4 if low else 6
    for i, p in enumerate(pts):
        t = i / (n - 1)
        r = 0.46 * (1 - 0.52 * t) + 0.22 * max(0, 1 - 6 * t)
        rows = ((0.0, 1.14), ) if low or i == n - 1 else ((0.0, 0.92), (0.80, 1.14))
        for y, k in rows:
            q = p if y == 0 else p + (pts[i + 1] - p) * y
            for a in range(around):
                v.append(q + A((math.sin(TAU * a / around), 0, math.cos(TAU * a / around))) * r * k)
                c.append(mix(wood[0], wood[1], 0.75 if y == 0 and not low else 0.05 + 0.2 * (low > 0)))
    for k in range(len(v) // around - 1):
        for a in range(around):
            b = (a + 1) % around
            f.append((k * around + a, k * around + b, (k + 1) * around + b, (k + 1) * around + a))
    put(h, v, f, A(c), shade=0.5)
    top = pts[-1]
    if not low:
        for k in range(3):
            a = turn + TAU * k / 3 + 0.5
            h.set(lump((0.30, 0.30, 0.34), "#9a6436", "#5f3a22", k, 5, 2, 0.02, low=-1.0), (top[0] + 0.36 * math.sin(a), top[1] - 0.30, top[2] + 0.36 * math.cos(a)))
    m = count - 2 if low else count
    for k in range(m):
        a = turn + TAU * k / m + rnd.uniform(-0.16, 0.16)
        up = 0.62 if k % 2 else 0.30
        long = leaf * rnd.uniform(0.90, 1.08)
        if low:
            q = [A((0, 0, 0)), A((0, 0.32 * long * (0.8 + up), 0.45 * long)), A((0, (up - 0.75) * long * 0.8, 0.98 * long))]
            w = [0.15, 0.85, 0.0]
            v = [q[0], q[1] + (-w[1], -0.25, 0), q[1] + (0, 0.1, 0), q[1] + (w[1], -0.25, 0), q[2]]
            r = rot(a)
            put(h, [r @ p + top for p in v], [(0, 1, 2), (0, 2, 3), (1, 4, 2), (2, 4, 3)], [mix(*colors, x) for x in (0.2, 0.3, 0.75, 0.3, 0.6)], normals=[(0, 1, 0)] * 5, shade=0)
        else:
            h.set(frond(long, up, 0.62 + 0.5 * up, 0.90, 5, colors[0], colors[1], fold=0.42), tuple(top + (0, 0.05, 0)), a)
    if not low:
        h.set(lump((0.42, 0.42, 0.45), colors[1], colors[0], 5, 6, 3, 0.05), tuple(top - (0, 0.05, 0)))
    return h


def fern(size=1.4, count=8, seed=1, colors=("#2f8f3c", "#8fd84a"), teeth=3):
    h = Heap()
    rnd = random.Random(seed)
    for k in range(count):
        h.set(frond(size * rnd.uniform(0.8, 1.15), 1.12 - 0.42 * (k % 2), 0.62, size * 0.25, teeth, *colors, fold=0.3), (0, 0, 0), TAU * k / count + rnd.uniform(-0.2, 0.2))
    return h


def bush(r=1.3, seed=1, colors=("#74bf3c", "#3b8a35"), around=7, rings=3):
    rnd = random.Random(seed)
    h = Heap()
    for k, (x, z, s) in enumerate(((0, 0, 1.0), (0.75, 0.2, 0.68), (-0.7, 0.3, 0.74))):
        h.set(lump((r * s, r * s * 0.92, r * s * 1.02), mix(colors[0], "#c8ec6a", 0.22 * (k == 1)), colors[1], seed * 7 + k, around, rings, 0.13, kind=SKIN), (x * r, 0, z * r), rnd.uniform(0, 6))
    return h


def bush_low(r=1.3, colors=("#74bf3c", "#3b8a35")):
    return Heap().set(lump((r * 1.45, r, r * 0.86), colors[0], colors[1], 3, 5, 2, 0.05, kind=SKIN), (0, 0, 0))


def tree(tall=7.0, r=2.6, seed=1, colors=("#6fbe3e", "#33812f")):
    h = Heap()
    rope([(0, -0.3, 0), (0.15, tall * 0.35, 0.1), (-0.1, tall * 0.75, 0)], 0.4, lambda t: mix("#6b4630", "#99683f", t), 7, h, sizes=[0.75, 0.42, 0.36])
    for s in (-1, 1):
        rope([(0, tall * 0.42, 0), (s * r * 0.5, tall * 0.72, 0.2)], 0.2, "#8a5c3a", 5, h)
    for k, (x, y, z, s) in enumerate(((0, 0.82, 0, 1.0), (0.85, 0.72, 0.2, 0.66), (-0.85, 0.74, 0.1, 0.7), (0.1, 0.70, 0.75, 0.62))):
        h.set(lump((r * s, r * s, r * s * 0.66), colors[0], colors[1], seed * 5 + k, 7, 3, 0.12, low=-0.9, kind=SKIN), (x * r, tall * y, z * r))
    return h


def tree_low(tall=7.0, r=2.6, colors=("#6fbe3e", "#33812f")):
    h = post((0, -0.3, 0), (0, tall * 0.8, 0), 0.5, "#8a5c3a", 4)
    return h.set(lump((r * 1.5, r * 1.3, r * 0.8), colors[0], colors[1], 2, 6, 3, 0.08, low=-0.9, kind=SKIN), (0, tall * 0.74, 0))


def pine(tall=6.0, seed=1, green="#2f8f78", dark="#1d5f5c", low=False):
    h = Heap()
    if low:
        h.set(lathe([(tall * 0.27, tall * 0.15), (0.02, tall)], ["#7cc0b4", SNOW], 6))
        return h
    post((0, -0.4, 0), (0, tall * 0.25, 0), tall * 0.05, "#8a5a3a", 6, h=h)
    for k, (r, y, t) in enumerate(((0.29, 0.14, 0.36), (0.23, 0.37, 0.34), (0.165, 0.59, 0.41))):
        def wob(a, i, k=k):
            return 1 + (0.12 if i < 3 else 0.03) * math.cos(a * 6 + k * 1.5)
        h.set(lathe([(r * 0.3 * tall, (y + 0.02) * tall), (r * tall, y * tall), (r * 0.80 * tall, (y + 0.07) * tall), (r * 0.86 * tall, (y + 0.065) * tall), (r * 0.74 * tall, (y + 0.13) * tall), (0.01, (y + t) * tall)],
                    [dark, green, green, SNOW_DARK, SNOW, SNOW], 12, wob))
    return h


def flat_star(r, color, light, h=None):
    """A chubby starfish lying on the ground."""
    h = h or Heap()
    v, c = [(0, 0.16 * r + 0.05, 0)], [lin(light)]
    for i in range(10):
        a = TAU * i / 10
        q = r if i % 2 == 0 else r * 0.45
        v.append((q * math.sin(a), 0.05, q * math.cos(a)))
        c.append(lin(color))
    return put(h, v, [(0, 1 + i, 1 + (i + 1) % 10) for i in range(10)], A(c), flat=False, shade=0.3)


def shell(r, color="#f7c9b8", light="#fff3e6"):
    h = Heap()
    v, c = [(0, 0.06, -r * 0.6)], [lin(color)]
    n = 7
    for i in range(n):
        a = -1.15 + 2.3 * i / (n - 1)
        v += [(r * math.sin(a) * 0.95, 0.03, r * math.cos(a) * 0.9)]
        c += [lin(light if i % 2 else color)]
    for i in range(n - 1):
        a = -1.15 + 2.3 * (i + 0.5) / (n - 1)
        v.append((r * 0.55 * math.sin(a), 0.32 * r, r * 0.35 * math.cos(a)))
        c.append(lin(light if i % 2 else color))
    f = []
    for i in range(n - 1):
        m = 1 + n + i
        f += [(0, 1 + i, m), (1 + i, 2 + i, m), (2 + i, 0, m)]
    return put(h, v, f, A(c), shade=0.3, up=True)


# --- things made of wood and cloth ---

def crate(s=1.1, color="#c98f52"):
    h = box((s, s, s), (0, s / 2, 0), "#9a6234", top="#b0763f")
    e, q = s * 0.36, s / 2 + 0.015
    for k in range(4):
        m = rot(k * math.pi / 2).T
        for a, b in ((-e, -0.03 * s), (0.03 * s, e)):  # two boards on every side
            put(h, A([(a, s / 2 - e, q), (b, s / 2 - e, q), (b, s / 2 + e, q), (a, s / 2 + e, q)]) @ m, [(0, 1, 2, 3)], [lin(color)] * 2 + [mix(color, "#ffffff", 0.2)] * 2, normals=[m.T @ (0, 0, 1)] * 4, shade=0.3)
    for a, b in ((-e, -0.03 * s), (0.03 * s, e)):
        put(h, [(a, s + 0.015, -e), (b, s + 0.015, -e), (b, s + 0.015, e), (a, s + 0.015, e)], [(0, 1, 2, 3)], [mix(color, "#ffffff", 0.25)] * 4, up=True, shade=0.1)
    return h


def crate_low(s=1.1):
    return box((s, s, s), (0, s / 2, 0), "#b87c44")


BARREL = ((0.40, 0.0), (0.47, 0.16), (0.475, 0.26), (0.50, 0.42), (0.50, 0.58), (0.475, 0.74), (0.47, 0.84), (0.40, 1.0), (0.34, 1.0), (0.33, 0.94), (0.0, 0.94))


def barrel(tall=1.2, wide=0.9, around=10, wood="#b9763e", hoop="#6f7683"):
    cols = [hoop, hoop, wood, wood, wood, wood, hoop, hoop, "#8a5530", "#8a5530", "#c98a50"]
    pr, co = [], []
    for k, (r, y) in enumerate(BARREL):  # hard edges between hoops and wood
        for c in ([cols[k]] if k in (0, 7, 8, 9, 10) else [cols[k - 1] if k not in (4,) else wood, cols[k]]):
            pr.append((r * wide, y * tall))
            co.append(c)
    return lathe(pr, lambda a, k: mix(co[k], "#6b3f22", 0.22 * (co[k] == wood) * (0.5 + 0.5 * math.sin(a * around / 2 + 0.7))), around)


def barrel_low(tall=1.2, wide=0.9):
    return lathe([(0.42 * wide, 0), (0.5 * wide, tall / 2), (0.42 * wide, tall), (0, tall)], ["#8f6a4c", "#b9763e", "#8f6a4c", "#c98a50"], 6)


def lantern(h, glow, x, y, z, high=3.0, reach=0.8, turn=0.0, color=WOOD_DARK, light="#ffe28a"):
    """A lamp hanging from a post."""
    dx, dz = math.sin(turn), math.cos(turn)
    post((x, y - 0.4, z), (x, y + high, z), 0.13, color, 6, h=h, cap=0.08)
    post((x - dx * 0.2, y + high - 0.3, z - dz * 0.2), (x + dx * (reach + 0.15), y + high - 0.3, z + dz * (reach + 0.15)), 0.08, color, 5, h=h)
    a = (x + dx * reach, y + high - 0.85, z + dz * reach)
    h.set(lathe([(0.24, 0.24), (0.26, 0.30), (0.05, 0.50)], ["#4d5568"] * 3, 6), a)
    h.set(lathe([(0.02, -0.30), (0.22, -0.28), (0.24, -0.20)], ["#4d5568"] * 3, 6), a)
    glow.set(lathe([(0.17, -0.22), (0.22, 0.0), (0.17, 0.25)], [light, "#fff7cf", light], 6, kind="glow"), a)


def flag(colors=("#3cc3d6", "#ffd23c", "#ec5048"), long=2.2, high=1.0):
    """Flat cloth, its origin at the pole, stretched along -z."""
    h = Heap()
    n = 6
    v = [(0, s * high * (0.5 - 0.46 * i / n), -long * i / n) for i in range(n + 1) for s in (-1, 1)]
    f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)]
    c = [lin(colors[min(i * len(colors) // n, len(colors) - 1)]) for i in range(n)]
    return put(h, v, f + [f[0]] * (len(f) == len(v)), A(c), kind=SKIN, flat=True, shade=0)


def stairs(h, low, a, b, wide=3.0, color="#cfc2ad", side="#9c8f80", rise=0.28):
    """Stone stairs from the foot a up to b (points on the ground); nearly a ramp for far away."""
    a, b = A(a, float), A(b, float)
    d = (b - a) * (1, 0, 1)
    run = np.linalg.norm(d)
    d /= run
    turn = math.atan2(d[0], d[2])
    up = b[1] - a[1]
    n = max(2, math.ceil(up / rise))
    if run / n < 0.3:
        print("model   ERROR? stairs too steep: %.2f per step" % (run / n))
    r = rot(turn)
    for k in range(n):
        y, z = up * (k + 1) / n, run * k / n
        q = wide / 2 * (1 + 0.02 * math.sin(k * 2.7))
        t = run / n + (0.04 if k < n - 1 else 1.0)
        v = [(-q, y - up / n - 0.5, z), (q, y - up / n - 0.5, z), (q, y - 0.07, z - 0.05), (-q, y - 0.07, z - 0.05), (-q, y, z), (q, y, z), (q, y, z + t), (-q, y, z + t), (-q, y - 1.4, z + t), (q, y - 1.4, z + t)]
        tone = mix(color, "#ffffff", 0.10 * (k % 2))
        solid(h, A(v) @ r.T + a, [(0, 1, 2, 3), (3, 2, 5, 4), (4, 5, 6, 7), (1, 9, 6, 5), (1, 5, 2), (0, 4, 7, 8), (0, 3, 4)],
            [lin(side), mix(color, "#ffffff", 0.35), tone, lin(side), lin(side), lin(side), lin(side)], flat=True, shade=0.4)
    q = wide / 2
    v = [(-q, -0.3, 0), (q, -0.3, 0), (q, up, run + 0.6), (-q, up, run + 0.6), (-q, -1, run), (q, -1, run)]
    solid(low, A(v) @ r.T + a + (0, 0.05, 0), [(0, 3, 2, 1), (1, 5, 2), (0, 3, 4)], [lin(color), lin(side), lin(side)], flat=True, shade=0.3)


def pier(h, low, x, z0, z1, y=1.2, wide=3.6, wood=WOOD, dark=WOOD_DARK, light=WOOD_LIGHT, snow=False, step=0.62, seed=3):
    """Boards on posts from z0 (on land) to z1 (over the water)."""
    rnd = random.Random(seed)
    n = round((z1 - z0) / step)
    d = (z1 - z0) / n
    for k in range(n):
        w = wide + rnd.uniform(-0.12, 0.12)
        c = mix(wood, light, rnd.uniform(0.1, 0.9))
        box((w, 0.20, d - 0.05), (x + rnd.uniform(-0.05, 0.05), y - 0.10, z0 + d * (k + 0.5)), c, bevel=0.05, h=h)
        if snow and k % 3 != 1:
            for s in (-1, 1):
                q = rnd.uniform(0.3, 0.8)
                disc((x + s * (w / 2 - q * 0.5), y + 0.02, z0 + d * (k + 0.5)), q * 0.6, SNOW_DARK, SNOW, 6, 0.1, k, h=h, rz=d * 0.55)
    put(h, [(x + a * (wide / 2 - 0.2), y - 0.07, z) for z in (z0 + 0.05, z1 - 0.05) for a in (-1, 1)], [(0, 1, 3, 2)], [lin("#4a2c1c")] * 4, up=True, shade=0)
    box((wide - 0.3, 0.8, 0.8), (x, y - 0.24 - 0.4, z0 - 0.38), dark, top=wood, h=h)  # a step
    for s in (-1, 1):
        box((0.24, 0.30, z1 - z0 - 0.1), (x + s * (wide / 2 - 0.45), y - 0.34, (z0 + z1) / 2), dark, h=h)
        m = max(2, round((z1 - z0) / 4.2))
        for k in range(m + 1):
            z = z1 - 0.35 - (z1 - z0 - 1.0) * k / m
            q = (x + s * (wide / 2 + 0.12), z)
            r = 0.30
            tall = y + 0.95
            post((q[0], -3.2, q[1]), (q[0], tall, q[1]), r, "#a5693a", 8, "#e2b47c", 0.92 * r, 0.03, h)
            if snow:
                h.set(lump((0.36, 0.36, 0.26), SNOW, SNOW_DARK, k, 7, 3, 0.05), (q[0], tall - 0.02, q[1]))
            h.set(lathe([(r, 0.02), (r + 0.10, 0.07), (r + 0.05, 0.14), (r + 0.10, 0.21), (r, 0.27)], ["#c9a565", "#f0d6a4", "#b98f52", "#f0d6a4", "#c9a565"], 8), (q[0], y, q[1]))
            if k in (0, m):
                post((q[0], -3, q[1]), (q[0], tall, q[1]), r, "#a5693a", 4, "#e2b47c", h=low)
    box((wide, 0.4, z1 - z0), (x, y - 0.2, (z0 + z1) / 2), wood, h=low, top=mix(wood, light, 0.5))


def rope_bridge(h, low, a, b, wide=2.6, down=0.7):
    """Planks from a to b (points on the ground) with ropes on posts."""
    a, b = A(a, float), A(b, float)
    d = (b - a) * (1, 0, 1)
    long = np.linalg.norm(d)
    d /= long
    side = A((d[2], 0, -d[0]))
    turn = math.atan2(d[0], d[2])
    n = round(long / 0.55)
    path = [A(p) for p in sag(a, b, down, n)]
    for k in range(n):
        m = (path[k] + path[k + 1]) / 2
        tilt = -math.asin((path[k + 1][1] - path[k][1]) / np.linalg.norm(path[k + 1] - path[k]))
        box((wide, 0.14, long / n - 0.07), m - (0, 0.05, 0), mix(WOOD, WOOD_LIGHT, 0.2 + 0.6 * ((k * 7) % 5) / 4), turn, tilt, h=h)
    v = [p + side * s * (wide / 2 - 0.15) - (0, 0.13, 0) for p in path for s in (-1, 1)]
    put(h, v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], [lin("#7a5230")] * len(v), up=True, shade=0)
    for s in (-1, 1):
        o = side * s * (wide / 2 + 0.05)
        for p in (a, b):
            post(p + o - (0, 0.6, 0), p + o + (0, 1.5, 0), 0.2, "#a5693a", 7, "#e2b47c", h=h, cap=0.03)
        rail = [A(p) for p in sag(a + o + (0, 1.3, 0), b + o + (0, 1.3, 0), down + 0.15, 8)]
        rope(rail, 0.08, "#e0bd82", 3, h)
        foot = [A(p) for p in sag(a + o, b + o, down, 8)]
        rope(foot, 0.07, "#c79c62", 3, h)
        for p, q in list(zip(rail, foot))[1:-1]:
            rope([p, q], 0.045, "#e0bd82", 3, h)
    v = [p + side * s * wide / 2 for p in (a, (a + b) / 2 - (0, down, 0), b) for s in (-1, 1)]
    put(low, v, [(0, 1, 3, 2), (2, 3, 5, 4)], [lin(WOOD)] * 2 + [lin(WOOD_LIGHT)] * 2 + [lin(WOOD)] * 2, up=True)


# --- the ground ---

def loop(points, step=1.5):
    """A soft closed line through (x, z) points in equal steps, against the clock seen from above (x right, z down)."""
    p = A(points, float)
    n = len(p)
    out = []
    for i in range(n):
        q = [p[(i + k) % n] for k in (-1, 0, 1, 2)]
        for t in np.linspace(0, 1, 16, endpoint=False):
            out.append(0.5 * (2 * q[1] + (q[2] - q[0]) * t + (2 * q[0] - 5 * q[1] + 4 * q[2] - q[3]) * t * t + (3 * q[1] - q[0] - 3 * q[2] + q[3]) * t ** 3))
    out = A(out)
    nxt = np.roll(out, -1, 0)
    if np.sum(out[:, 0] * nxt[:, 1] - nxt[:, 0] * out[:, 1]) > 0:
        out = out[::-1]
    gone = np.concatenate([[0], np.cumsum(np.linalg.norm(np.roll(out, -1, 0) - out, axis=1))])
    m = max(8, round(gone[-1] / step))
    ring = np.vstack([out, out[:1]])
    s = np.arange(m) * gone[-1] / m
    return np.stack([np.interp(s, gone, ring[:, 0]), np.interp(s, gone, ring[:, 1])], 1)


def polar(radii, middle=(0, 0), start=0.0, squash=1.0):
    """Points round a middle; the first one is in front (+z), then on the right (+x)."""
    n = len(radii)
    return [(middle[0] + r * math.sin(start + TAU * i / n), middle[1] + squash * r * math.cos(start + TAU * i / n)) for i, r in enumerate(radii)]


def way(points, step=1.6):
    """A soft open line through (x, z) points."""
    p = A(points, float)
    n = len(p)
    out = []
    for i in range(n - 1):
        q = [p[min(max(i + k, 0), n - 1)] for k in (-1, 0, 1, 2)]
        m = max(1, round(np.linalg.norm(q[2] - q[1]) / step))
        for t in np.arange(m) / m:
            out.append(0.5 * (2 * q[1] + (q[2] - q[0]) * t + (2 * q[0] - 5 * q[1] + 4 * q[2] - q[3]) * t * t + (3 * q[1] - q[0] - 3 * q[2] + q[3]) * t ** 3))
    return A(out + [p[-1]])


def within(points, poly):
    points, poly = np.asarray(points, float), np.asarray(poly, float)
    x, z = points[:, 0][:, None], points[:, 1][:, None]
    a, b = poly, np.roll(poly, -1, 0)
    cross = (a[:, 1] > z) != (b[:, 1] > z)
    at = (b[:, 0] - a[:, 0]) * (z - a[:, 1]) / np.where(b[:, 1] == a[:, 1], 1e-9, b[:, 1] - a[:, 1]) + a[:, 0]
    return (np.sum(cross & (x < at), 1) % 2) == 1


def far(points, line, closed=True):
    """The distance of points from a line."""
    p = np.asarray(points, float)[:, None]
    a = np.asarray(line, float)
    b = np.roll(a, -1, 0) if closed else a[1:]
    a = a if closed else a[:-1]
    d = b - a
    t = np.clip(np.sum((p - a) * d, 2) / np.maximum(np.sum(d * d, 1), 1e-9), 0, 1)
    return np.sqrt(np.min(np.sum((p - a - t[..., None] * d) ** 2, 2), 1))


def outward(line):
    d = np.roll(line, -1, 0) - np.roll(line, 1, 0)
    n = np.stack([-d[:, 1], d[:, 0]], 1)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    if np.mean(within(line + n * 0.05, line)) > 0.5:
        n = -n
    return n


def wave(x, z, size=7.0, seed=0.0):
    """Soft disorder, -1..1."""
    x, z = np.asarray(x) / size, np.asarray(z) / size
    return (np.sin(x * 2.1 + z * 1.3 + seed) + np.sin(z * 2.7 - x * 0.9 + 1.7 * seed + 1) + 0.6 * np.sin(x * 4.3 + 2.2 * seed) * np.sin(z * 3.9 + seed)) / 2.6


class Zone:
    """A part of the ground with its own colour and sharp edges: a path (open line, wide) or a patch (closed line)."""

    def __init__(self, line, color, dark, wide=None, bump=0.0, over=None):
        self.line, self.color, self.dark, self.wide, self.bump, self.over = A(line, float), color, dark, wide, bump, over

    def lines(self, step):
        if self.wide is None:
            return [(loop(self.line, step), True)]
        p = way(self.line, step)
        d = np.gradient(p, axis=0)
        n = np.stack([-d[:, 1], d[:, 0]], 1)
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        return [(p + n * s * self.wide / 2, False) for s in (-1, 1)]

    def inside(self, points):
        """How deep inside, below zero: outside."""
        if self.wide is None:
            q = loop(self.line, 1.5)
            d = far(points, q)
            return np.where(within(points, q), d, -d)
        return self.wide / 2 - far(points, way(self.line, 1.0), False)


class Plate:
    def __init__(self, points, top, colors, cliff, base, over, lip, seed, beach):
        self.points, self.top, self.colors, self.cliff, self.base, self.over, self.lip, self.seed, self.beach = points, top, colors, cliff, base, over, lip, seed, beach
        self.ring = loop(points, 1.5)
        self.zones = []


class Island:
    def __init__(self, name):
        self.name = name
        self.near, self.low, self.glow = Heap(), Heap(), Heap()
        self.under = Heap()     # the pier: on both, but not a part of the shore
        self.moving = []        # (name, heap, at)
        self.tally = {}
        self.plates = []
        self.solids = []        # (outline, height): nobody walks deeper inside of these
        self.stops, self.digs = {}, []
        self.pier_at = None
        self.free = []          # places for nothing else: (x, z, r)

    # the ground

    def plate(self, points, top, colors=(GRASS, GRASS_DARK, GRASS_LIGHT), cliff=(EARTH, EARTH_DARK, EARTH_LIGHT), base=-3.0, over=None, lip=True, seed=1):
        """A terrace: top = height or function of (x, z) arrays; its cliff goes down to base. over: the plate it stands on (hides what is below)."""
        t = top if callable(top) else (lambda x, z, y=top: np.full(np.shape(x), float(y)))
        p = Plate(points, t, colors, cliff, base, over, lip, seed, False)
        self.plates.append(p)
        return p

    def beach(self, points, high=1.3, hills=(), colors=(SAND, SAND_DARK, "#fff0c4"), wet=SAND_WET, sea=("#b9d9a0", "#58b8a8"), soft=2.6, seed=1):
        """Sand which goes flat into the water; hills = [(x, z, height, size)]."""
        p = Plate(points, None, colors, None, -3.4, None, False, seed, True)
        ring = p.ring

        def top(x, z):
            x, z = np.asarray(x, float), np.asarray(z, float)
            q = np.stack([x.ravel(), z.ravel()], 1)
            d = far(q, ring).reshape(x.shape)
            y = high * (1 - np.exp(-d / soft)) + 0.10 * wave(x, z, 5.0, seed) * smooth(1, 4, d)
            for hx, hz, hh, hs in hills:
                y = y + hh * np.exp(-((x - hx) ** 2 + (z - hz) ** 2) / hs ** 2) * smooth(0, 3, d)
            return y
        p.top, p.wet, p.sea = top, wet, sea
        self.plates.append(p)
        return p

    def path(self, plate, points, color="#ddd0b8", dark="#b8a78c", wide=2.8, stones=True, stone=("#efe6d6", "#c9bda8")):
        z = Zone(points, color, dark, wide)
        z.stones = stone if stones else None
        plate.zones.append(z)
        return z

    def patch(self, plate, points, color=GRASS, dark=GRASS_DARK, bump=0.18, tufts=True):
        z = Zone(points, color, dark, None, bump)
        z.stones = None
        z.tufts = tufts
        plate.zones.append(z)
        return z

    def height(self, x, z):
        """The highest ground here."""
        q = A([[x, z]], float)
        best = -3.0
        for p in self.plates:
            if within(q, p.ring)[0]:
                best = max(best, float(self._top(p, q)[0]))
        return best

    def _top(self, p, q):
        y = p.top(q[:, 0], q[:, 1])
        for zone in p.zones:
            if zone.bump:
                y = y + zone.bump * smooth(0, 0.9, zone.inside(q))
        return y

    def _ground(self, p, h, step, cell, low):
        ring = loop(p.points, step)
        rows = [(ring, True)]
        if p.beach and not low:
            n = outward(ring)
            for d in (1.3, 3.0):
                inner = ring - n * d
                rows.append((inner[far(inner, ring) > d * 0.9], None))
        pts, edges = [], []

        def add(line, closed, check=True):
            base = len(pts)
            line = A(line)
            ok = within(line, ring) & (far(line, ring) > 0.35) if check else np.ones(len(line), bool)
            number = {}
            for i in np.nonzero(ok)[0]:
                number[i] = base + len(number)
                pts.append(tuple(line[i]))
            if closed is None:
                return
            for i in range(len(line) if closed else len(line) - 1):
                j = (i + 1) % len(line)
                if i in number and j in number:
                    edges.append((number[i], number[j]))
        add(ring, True, False)
        for zone in p.zones:
            for line, closed in zone.lines(step * (1.1 if not low else 0.9)):
                add(line, closed)
        for line, closed in rows[1:]:
            line = A([q for q in line if min(np.hypot(*(A(pts) - q).T)) > step * 0.45])
            if len(line):
                add(line, None)
        others = [q for q in self.plates if q.over is p]
        rnd = random.Random(p.seed)
        fixed = A(pts)
        lo, hi = ring.min(0), ring.max(0)
        spots = [(lo[0] + (i + 0.5 * (j % 2) + rnd.uniform(-0.22, 0.22)) * cell, lo[1] + (j + rnd.uniform(-0.22, 0.22)) * cell * 0.87)
                 for i in range(int((hi[0] - lo[0]) / cell) + 2) for j in range(int((hi[1] - lo[1]) / cell / 0.87) + 2)]
        spots = A(spots)
        spots = spots[within(spots, ring)]
        for s in spots:
            if np.hypot(*(fixed - s).T).min() > cell * 0.52:
                pts.append(tuple(s))
        for q in others:  # soft shadow at the foot of the next terrace
            if not low:
                line = q.ring + outward(q.ring) * 1.3
                add(line[::2], None)
        flat, _, faces, *_ = delaunay_2d_cdt([(float(x), float(z)) for x, z in pts], edges, [], 0, 1e-3)
        flat = A([tuple(q) for q in flat])
        faces = A([f for f in faces if len(f) == 3])
        mid = flat[faces].mean(1)
        keep = within(mid, ring)
        for q in others:
            keep &= ~(within(mid, q.ring) & (far(mid, q.ring) > (1.6 if not low else 3.0)))
        faces, mid = faces[keep], mid[keep]
        # all look up
        a, b, c = flat[faces[:, 0]], flat[faces[:, 1]], flat[faces[:, 2]]
        turned = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]) > 0
        faces[turned] = faces[turned][:, ::-1]
        y = self._top(p, flat)
        v = np.stack([flat[:, 0], y, flat[:, 1]], 1)
        if p.beach:
            on = far(flat, ring) < 0.02
            v[on, 1] = 0.0
        pn = np.zeros_like(v)
        cr = np.cross(v[faces[:, 1]] - v[faces[:, 0]], v[faces[:, 2]] - v[faces[:, 0]])
        for k in range(3):
            np.add.at(pn, faces[:, k], cr)
        pn /= np.maximum(np.linalg.norm(pn, axis=1, keepdims=True), 1e-9)
        # colours by corners, sharp at the edges of the zones
        corner = flat[faces].reshape(-1, 2)
        k = 0.5 + 0.5 * wave(corner[:, 0], corner[:, 1], 6.0, p.seed)
        col = mix(p.colors[0], p.colors[1], np.clip(k * 1.4 - 0.75, 0, 1))
        col = col + (lin(p.colors[2]) - col) * np.clip(0.75 - 1.6 * k, 0, 1)[:, None]
        edge = far(corner, ring)
        if p.beach:
            col = col + (lin(p.wet) - col) * (0.95 * (1 - smooth(0.2, 2.6, edge)))[:, None]
        elif p.lip:
            col = col + (lin(p.colors[2]) - col) * (0.5 * (1 - smooth(0.1, 1.4, edge)))[:, None]
        for zone in p.zones:
            is_in = np.repeat(zone.inside(mid) > 0, 3)
            deep = np.maximum(zone.inside(corner), 0)
            tone = mix(zone.dark, zone.color, 0.35 + 0.65 * smooth(0, 0.8, deep)) * (1 + 0.05 * wave(corner[:, 0], corner[:, 1], 2.5, 3))[:, None]
            col = np.where(is_in[:, None], tone, col)
        for q in others:
            out = np.where(within(corner, q.ring), 0, far(corner, q.ring))
            col = col * (1 - 0.34 * (1 - smooth(0.3, 2.4, out)))[:, None]
        put(h, v[faces].reshape(-1, 3), A([(i, i + 1, i + 2) for i in range(0, len(corner), 3)]), col, normals=pn[faces].reshape(-1, 3), shade=0.25)
        return ring

    def _shore(self, p, h, ring, low):
        """The sand under water."""
        n = outward(ring)
        rows = [(0, 0.0, lin(p.wet)), (1.7, -0.75, mix(p.wet, p.sea[0], 0.6)), (3.3, -2.1, lin(p.sea[0])), (4.8, -3.6, lin(p.sea[1]))]
        if low:
            rows = [rows[0], rows[2], rows[3]]
        m = len(ring)
        v = [(x + a * d, y, z + b * d) for d, y, _ in rows for (x, z), (a, b) in zip(ring, n)]
        c = [col for _, _, col in rows for _ in range(m)]
        f = [(k * m + i, k * m + (i + 1) % m, (k + 1) * m + (i + 1) % m, (k + 1) * m + i) for k in range(len(rows) - 1) for i in range(m)]
        f = f if self._up(v, f[0]) else [q[::-1] for q in f]
        put(h, v, f, A(c), shade=0.2)

    @staticmethod
    def _up(v, f):
        a, b, c = (A(v[i], float) for i in f[:3])
        return np.cross(b - a, c - a)[1] > 0

    def _cliff(self, p, h, ring, low):
        rnd = random.Random(p.seed + 5)
        n = outward(ring)
        m = len(ring)
        top = self._top(p, ring)
        base = p.base if callable(p.base) else (lambda x, z: p.base)
        foot = A([base(x, z) for x, z in ring])
        side = np.stack([n[:, 0], 0 * n[:, 0], n[:, 1]], 1)
        at = np.stack([ring[:, 0], 0 * top, ring[:, 1]], 1)
        up = A((0, 1.0, 0))
        tall = np.maximum(top - foot, 0.3)

        def strip(rows, colors, flat, shade, normals=None):
            v = np.concatenate(rows)
            f = [(k * m + i, k * m + (i + 1) % m, (k + 1) * m + (i + 1) % m, (k + 1) * m + i) for k in range(len(rows) - 1) for i in range(m)]
            a, b, c = v[f[0][0]], v[f[0][1]], v[f[0][2]]
            if np.cross(b - a, c - a) @ (side[0] + 0.3 * up) < 0:
                f = [q[::-1] for q in f]
            put(h, v, f, colors, flat=flat, shade=shade, normals=normals)
        g = p.colors
        reach = np.minimum(0.45, tall * 0.25)[:, None]
        hang = np.minimum(A([rnd.uniform(0.25, 0.5) + (0.38 if i % 2 else 0.0) for i in range(m)]), tall * 0.45)[:, None]
        if low:
            hang = hang * 0 + np.minimum(0.55, tall * 0.4)[:, None]
        if p.lip:
            lip = [at + top[:, None] * up, at + side * reach * 0.75 + (top[:, None] - 0.10) * up, at + side * reach + (top[:, None] - hang) * up]
            nn = [side * 0.35 + up, side + up * 0.5, side - up * 0.2]
            cc = [np.tile(lin(g[2]), (m, 1)), np.tile(mix(g[0], g[2], 0.35), (m, 1)), np.tile(mix(g[0], g[1], 0.8), (m, 1))]
            if low:
                lip, nn, cc = [lip[0], lip[2]], [nn[0], nn[2]], [cc[0], cc[2]]
            strip(lip, np.concatenate(cc), False, 0.3, np.concatenate(nn) / np.linalg.norm(np.concatenate(nn), axis=1, keepdims=True))
        # the rock: broad columns with flat faces
        jag = A([0.75 if (i // 2) % 2 else 0.0 for i in range(m)]) * A([rnd.uniform(0.5, 1.1) for _ in range(m)]) + A([rnd.uniform(-0.12, 0.2) for _ in range(m)])
        jag = np.minimum(jag, tall * 0.35)
        if low:
            jag = jag * 0 + np.minimum(0.4, tall * 0.2)
        start = (top - (hang[:, 0] * 0.6 if p.lip else 0))[:, None]
        rows = [at + side * (reach * (0.55 if p.lip else 0)) + start * up]
        steps = [0.45, 1.0] if not low else [1.0]
        if tall.max() > 7 and not low:
            steps = [0.28, 0.62, 1.0]
        for t in steps:
            wob = A([rnd.uniform(-0.07, 0.07) if t < 1 and not low else 0 for _ in range(m)])
            y = start[:, 0] + (foot - start[:, 0]) * (t + wob)
            out = 0.12 + jag * (0.55 + 0.45 * t) + 0.10 * tall * t
            rows.append(at + side * out[:, None] + y[:, None] * up)
        dark, light = p.cliff[1], p.cliff[2]
        k = len(rows) - 1
        v = np.concatenate(rows)
        f, c = [], []
        for r in range(k):
            for i in range(m):
                j = (i + 1) % m
                tone = 0.5 + 0.5 * math.sin((i // 2) * 2.4 + p.seed + r)
                a, b, q, s = r * m + i, r * m + j, (r + 1) * m + j, (r + 1) * m + i
                for tri in ((a, b, q), (a, q, s)):
                    x = 0.55 * tone + 0.45 * rnd.random()
                    col = mix(p.cliff[0], dark, 0.95 * max(0, 0.55 - x) * 1.8)
                    col = mix(col, light, max(0, x - 0.55) * 1.7)
                    wet = v[list(tri)][:, 1].mean() < 0.3
                    f.append(tri)
                    c.append(col * (0.80 if wet else 1.0) * (0.92 if r == 0 and p.lip else 1))
        a, b, q = (v[i] for i in f[0])
        if np.cross(b - a, q - a) @ side[0] < 0:
            f = [t[::-1] for t in f]
        put(h, v, f, A(c), flat=True, shade=0.45)

    def ground(self, step=1.5, cell=2.8, low_step=5.0, low_cell=9.0):
        """Builds all terraces; call it when all of them, their paths and patches are known."""
        rnd = random.Random(9)
        for low, h in ((False, self.near), (True, self.low)):
            was = h.count()
            for p in self.plates:
                ring = self._ground(p, h, low_step if low else step, low_cell if low else cell, low)
                (self._shore if p.beach else self._cliff)(p, h, ring, low)
            print("model   ground %s: %d" % ("low" if low else "near", h.count() - was))
        for p in self.plates:
            for zone in p.zones:
                if zone.stones:
                    line = way(zone.line, 1.08)
                    d = np.gradient(line, axis=0)
                    for i, (x, z) in enumerate(line):
                        n = A((-d[i][1], d[i][0])) / np.linalg.norm(d[i])
                        cols = max(2, round(zone.wide / 1.2))
                        for k in range(cols):
                            u = (k + 0.5 + 0.28 * (-1) ** i) / cols * zone.wide - zone.wide / 2
                            if abs(u) > zone.wide / 2 - 0.25:
                                continue
                            q = A((x, z)) + n * u + (rnd.uniform(-0.1, 0.1), rnd.uniform(-0.1, 0.1))
                            if not within([q], p.ring)[0] or any(r.over is p and within([q], r.ring)[0] for r in self.plates):
                                continue
                            y = self._top(p, A([q]))[0]
                            s = rnd.uniform(0.40, 0.54)
                            pts = [(q[0] + s * math.sin(TAU * j / 5 + i) * rnd.uniform(0.85, 1.15), y + 0.035, q[1] + s * math.cos(TAU * j / 5 + i) * rnd.uniform(0.85, 1.15)) for j in range(5)]
                            put(self.near, pts, [(0, 1, 2, 3, 4)], [mix(zone.stones[0], zone.stones[1], rnd.random())] * 5, normals=[(0, 1, 0)] * 5, shade=0)

    # ways up and over

    def edge(self, plate, inner, outer):
        """Where the line from a point on a plate to one outside of it crosses the edge; and the direction outwards."""
        a, b = A(inner, float), A(outer, float)
        d = (b - a) / np.linalg.norm(b - a)
        s = np.arange(0, np.linalg.norm(b - a) + 4, 0.05)
        q = a + d * s[:, None]
        out = np.nonzero(~within(q, plate.ring))[0]
        if not len(out) or out[0] == 0:
            print("model   ERROR? no edge between", inner, outer)
            return a, d
        return q[out[0]], d

    def climb(self, plate, inner, outer, wide=3.2, color="#cfc2ad", side="#9c8f80"):
        """Stairs up to a plate, from outside, along the line outer - inner. Call it after ground()."""
        e, d = self.edge(plate, inner, outer)
        t = e - d * 0.4
        top = float(self._top(plate, A([t]))[0])
        b = e + d * 0.62
        run = 1.0
        for _ in range(8):
            a = b + d * run
            low = self.height(*a)
            run = max(0.6, (top - low) / 0.28 * 0.47)
        self.debug = getattr(self, "debug", []) + [(tuple(b + d * (run + 1)), tuple(b - d * 1.5))] * DEBUG
        stairs(self.near, self.low, (a[0], low - 0.02, a[1]), (b[0], top + 0.03, b[1]), wide, color, side)
        n, half = A((-d[1], d[0])), wide / 2 - 0.05
        self.solids.append(([b + n * half - d * 0.9, a + n * half, a - n * half, b - n * half - d * 0.9],
                            lambda x, z, a=a, b=b, d=d, run=run, low=low, top=top: low + (top - low) * np.clip(((a[0] - x) * d[0] + (a[1] - z) * d[1]) / run, 0, 1)))
        for q in np.linspace(0, run + 1.6, 5):
            self.free.append((*(b + d * q), wide * 0.62))
        self.free.append((*(e - d * 1.5), wide * 0.6))

    def bridge(self, one, two, a, b, wide=2.6, down=0.6):
        p, d = self.edge(one, a, b)
        q, d2 = self.edge(two, b, a)
        ya, yb = (float(self._top(o, A([k]))[0]) + 0.05 for o, k in ((one, p - d * 0.4), (two, q - d2 * 0.4)))
        p, q = p + d * 0.42, q + d2 * 0.42
        for e, dd, y in ((p, d, ya), (q, d2, yb)):  # boards that lie on the ground
            m = e - dd * 0.75
            box((wide, 0.16, 1.8), (m[0], y - 0.07, m[1]), WOOD, math.atan2(dd[0], dd[1]), h=self.near, top=WOOD_LIGHT)
        rope_bridge(self.near, self.low, (p[0], ya, p[1]), (q[0], yb, q[1]), wide, down)
        self.debug = getattr(self, "debug", []) + [(tuple(p - d * 2), tuple(q + d * 2))] * DEBUG
        self.free += [(*(p - d * 1.5), 2.0), (*(q - d2 * 1.5), 2.0)]

    # things on it

    def set(self, heap, x, z, turn=0.0, size=1.0, y=None, low=None, sink=0.05, tilt=0.0, roll=0.0, clear=None):
        """low: what stands there far away: another heap, False = nothing, None = the same."""
        y = self.height(x, z) - sink if y is None else y
        self.near.set(heap, (x, y, z), turn, size, None, tilt, roll)
        who = sys._getframe(1)
        who = who.f_back if who.f_code.co_name in ("scatter", "spread", "palm") else who
        who = "%s:%d" % (who.f_code.co_name, who.f_lineno)
        self.tally[who] = self.tally.get(who, 0) + heap.count()
        if low is not False:
            self.low.set(heap if low is None else low, (x, y, z), turn, size, None, tilt, roll)
        if clear:
            self.free.append((x, z, clear))

    def palm(self, x, z, tall=9.0, lean=1.6, turn=0.0, seed=1, **more):
        self.set(palm(tall, lean, turn, seed, **more), x, z, low=palm(tall, lean, turn, seed, low=True, **{k: v for k, v in more.items() if k != "count"}), clear=0.9)

    def scatter(self, what, count, plate, size=(0.8, 1.2), seed=1, apart=1.5, low=False, edge=0.8, avoid=0.4, box=None, sink=0.05):
        """what(k) -> heap; on free ground of a plate, not on paths."""
        rnd = random.Random(seed)
        lo, hi = plate.ring.min(0), plate.ring.max(0)
        done = 0
        others = [q for q in self.plates if q.over is plate]
        for _ in range(count * 40):
            if done >= count:
                return
            q = A([[rnd.uniform(lo[0], hi[0]), rnd.uniform(lo[1], hi[1])]])
            if box and not (box[0] < q[0, 0] < box[1] and box[2] < q[0, 1] < box[3]):
                continue
            if not within(q, plate.ring)[0] or far(q, plate.ring)[0] < edge or any(within(q, o.ring)[0] or far(q, o.ring)[0] < apart * 0.7 for o in others):
                continue
            if any(z.wide and z.inside(q)[0] > -avoid for z in plate.zones) or any(math.hypot(q[0, 0] - a, q[0, 1] - b) < r + apart * 0.5 for a, b, r in self.free):
                continue
            s = rnd.uniform(*size)
            one = what(done)
            self.set(one, q[0, 0], q[0, 1], rnd.uniform(0, TAU), s, low=low(done) if callable(low) else low, sink=sink)
            self.free.append((q[0, 0], q[0, 1], apart * 0.5 * s))
            done += 1

    def pier(self, x, z0, z1, y=1.2, wide=3.6, flag_colors=("#3cc3d6", "#ffd23c", "#ec5048"), **more):
        pier(self.under, self.low, x, z0, z1, y, wide, **more)
        self.pier_at = (x, z1, y)
        post((x - wide / 2 - 0.12, y, z1 - 5.0), (x - wide / 2 - 0.12, y + 5.0, z1 - 5.0), 0.10, "#c08a54", 6, h=self.under, cap=0.0)
        self.under.set(lump((0.2, 0.2, 0.2), "#ffd65a", "#c98a1c", 1, 6, 3, 0, low=-1.2), (x - wide / 2 - 0.12, y + 5.0, z1 - 5.0))
        self.moving.append(("Flag%d" % sum(m[0].startswith("Flag") for m in self.moving), flag(flag_colors), (x - wide / 2 - 0.12, y + 4.3, z1 - 5.0)))
        self.free.append((x, z0, 3.5))

    # the end

    def finish(self, most=16000):
        shore = self.near
        heap = Heap().set(shore).set(self.under)
        near = one_kind(heap, SKIN)
        low = one_kind(self.low, SKIN)
        data = {}
        data["outlines"] = [outline(shore)]
        data["outline"] = data["outlines"][0]
        data["radius"] = round(max(math.hypot(*q) for q in data["outline"]), 1)
        data["height"] = round(max(v[:, 2].max() for v, *_ in near.parts[SKIN]), 1)
        x, z1, y = self.pier_at
        data["pier"] = [x, round(z1 + 0.4 + 3.25, 2), round(math.pi / 2, 4)]
        data["pier_top"] = [x, y, z1 - 1.4]
        v = np.concatenate([v for v, *_ in shore.parts[SKIN]])
        shallow = v[(v[:, 2] > -2) & (np.abs(v[:, 0] - x) < 30)]
        reach = (-shallow[:, 1]).max()
        shallow = v[(v[:, 2] > -2) & (np.abs(v[:, 0] - x) < 14)]
        line = [q for q in data["outline"] if abs(q[0] - x) < 4]
        print("model   pier end z %.1f, shore in front of it %.1f; the island is deeper than 2 m from z %.1f on (%.1f near the ship)" % (z1, max([q[1] for q in line] or [0]), reach, (-shallow[:, 1]).max()))
        if reach > z1:
            print("model   ERROR? shallow water beyond the pier")
        data["debug"] = getattr(self, "debug", [])
        walk(near, data, self.stops, self.digs, self.solids + [(p.ring, p.top) for p in self.plates if not p.beach])
        del data["debug"]
        if near.count() > most:
            print("model   most: " + ", ".join("%s %d" % q for q in sorted(self.tally.items(), key=lambda q: -q[1])[:12]))
        for name, h, limit in (("Near", near, most), ("Low", low, 2000)):
            m = len(out(name, h).data.polygons)
            if m > limit:
                print("model   ERROR? %s has %d triangles" % (name, m))
        if self.glow.parts:
            out("Glow", one_kind(self.glow, "glow_both"))
        for name, h, at in self.moving:
            out(name, h, at)
        write(self.name, data)
        export("sea/" + self.name)


def write(name, data):
    """Every script keeps the entries of the others."""
    all_ = json.load(open(FILE)) if os.path.exists(FILE) else {}
    all_[name] = data

    def tidy(q):
        return [tidy(k) for k in q] if isinstance(q, (list, tuple)) else {k: tidy(v) for k, v in q.items()} if isinstance(q, dict) else round(float(q), 3) if isinstance(q, (float, np.floating)) else q
    with open(FILE, "w") as f:
        f.write("{\n" + ",\n".join('%s: %s' % (json.dumps(k), json.dumps(tidy(all_[k]), separators=(",", ":"))) for k in sorted(all_)) + "\n}\n")


def outline(heap, count=36, reach=99.0, middle=(0, 0), grow=0.0):
    """The water line of a model as a closed line seen from its middle; what lies further away than reach is left out."""
    points = []
    for parts in heap.parts.values():
        for v, t, *_ in parts:
            q = v[t]
            y = q[..., 2]
            for a, b in ((0, 1), (1, 2), (2, 0)):
                cut = (y[:, a] > 0) != (y[:, b] > 0)
                k = (y[cut, a] / (y[cut, a] - y[cut, b]))[:, None]
                points.append(q[cut, a] * (1 - k) + q[cut, b] * k)
    p = np.concatenate(points)
    x, z = p[:, 0] - middle[0], -p[:, 1] - middle[1]
    r, a = np.hypot(x, z), np.arctan2(x, z) % TAU
    ok = r < reach
    r, a = r[ok], a[ok]
    out = []
    last = 1.0
    for k in range(count):
        d = np.abs((a - TAU * k / count + math.pi) % TAU - math.pi)
        near = d < TAU / count * 0.6
        last = r[near].max() if near.any() else last
        out.append([round(middle[0] + (last + grow) * math.sin(TAU * k / count), 2), round(middle[1] + (last + grow) * math.cos(TAU * k / count), 2)])
    return out


# --- where a penguin may walk ---

STEP, FINE, BODY, TALL = 0.5, 0.25, 0.45, 1.7


def walk(heap, data, stops, digs, solids=()):
    """Straight lines from above through the finished model: floors with room for a penguin over them, all reachable from the pier."""
    v = np.concatenate([p[0][p[1]] for parts in heap.parts.values() for p in parts])
    v = np.stack([v[..., 0], v[..., 2], -v[..., 1]], -1)
    v = v[v[..., 1].max(1) > -0.5]
    lo = np.floor(v.min((0, 1))[[0, 2]] / STEP) * STEP
    hi = np.ceil(v.max((0, 1))[[0, 2]] / STEP) * STEP
    w, d = (np.round((hi - lo) / FINE).astype(int) + 1)
    hits = [[] for _ in range(w * d)]
    n = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
    for q, m in zip(v, n):
        if abs(m[1]) < 1e-9:
            continue
        a = np.ceil((q[:, [0, 2]].min(0) - lo) / FINE - 1e-6).astype(int)
        b = np.floor((q[:, [0, 2]].max(0) - lo) / FINE + 1e-6).astype(int)
        if (b < a).any():
            continue
        i, j = np.meshgrid(np.arange(a[0], b[0] + 1), np.arange(a[1], b[1] + 1), indexing="ij")
        x, z = lo[0] + i.ravel() * FINE, lo[1] + j.ravel() * FINE
        e = [(q[(k + 1) % 3, 0] - q[k, 0]) * (z - q[k, 2]) - (q[(k + 1) % 3, 2] - q[k, 2]) * (x - q[k, 0]) for k in range(3)]
        s = 1 if e[0][0] + e[1][0] + e[2][0] > 0 else -1
        ok = (e[0] * s > -1e-7) & (e[1] * s > -1e-7) & (e[2] * s > -1e-7)
        y = q[0, 1] - (m[0] * (x - q[0, 0]) + m[2] * (z - q[0, 2])) / m[1]
        up = abs(m[1]) / np.linalg.norm(m) > 0.55
        for c, h in zip((j.ravel() * w + i.ravel())[ok], y[ok]):
            hits[c].append((h, up))
    for q in v.reshape(-1, 3):  # thin things between the lines
        i, j = round((q[0] - lo[0]) / FINE), round((q[2] - lo[1]) / FINE)
        hits[j * w + i].append((q[1], False))
    deep = np.full(w * d, 0.12)
    spots = np.stack([a.ravel() for a in np.meshgrid(lo[0] + np.arange(w) * FINE, lo[1] + np.arange(d) * FINE)], 1)
    for poly, level in solids:
        ok = within(spots, poly)
        deep[ok] = np.maximum(deep[ok], level(spots[ok, 0], spots[ok, 1]) - 0.62)
    floors = []
    for one, least in zip(hits, deep):
        one.sort()
        ys = [h for h, _ in one]
        good = []
        for h, up in one:
            if up and h > least and not any(h + 0.42 < y < h + TALL for y in ys):
                if good and h - good[-1] < 0.42:
                    good[-1] = h
                else:
                    good.append(h)
        floors.append(good)
    # from the pier on; every step at most as high as a stair
    x, y, z = data["pier_top"]
    first = (round((z - lo[1]) / FINE)) * w + round((x - lo[0]) / FINE)
    level = np.full(w * d, -99.0)
    level[first] = min(floors[first], key=lambda h: abs(h - y))
    todo = [first]
    while todo:
        c = todo.pop()
        i, j = c % w, c // w
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if 0 <= i + a < w and 0 <= j + b < d:
                k = (j + b) * w + i + a
                if level[k] > -90:
                    continue
                fit = [h for h in floors[k] if abs(h - level[c]) < 0.34]
                if fit:
                    level[k] = max(fit)
                    todo.append(k)
    for line in data.get("debug", []):
        (ax, az), (bx, bz) = line
        for t in np.linspace(0, 1, 26):
            x_, z_ = ax + (bx - ax) * t, az + (bz - az) * t
            k = round((z_ - lo[1]) / FINE) * w + round((x_ - lo[0]) / FINE)
            print("model  %.1f %.1f level %.2f floors %s hits %s" % (x_, z_, level[k], np.round(floors[k], 2), [(round(h, 2), int(u)) for h, u in hits[k] if h > 0]))
    grid = level.reshape(d, w)
    # room for the whole body: floor of nearly the same height all round
    r = BODY
    ring = [(round(r * math.sin(TAU * k / 12) / FINE), round(r * math.cos(TAU * k / 12) / FINE)) for k in range(12)]
    pad = np.pad(grid, 3, constant_values=-99.0)
    ok = grid > -90
    for a, b in set(ring) | {(1, 0), (-1, 0), (0, 1), (0, -1)}:
        near = pad[3 + b:3 + b + d, 3 + a:3 + a + w]
        ok &= (near > -90) & (np.abs(near - grid) < 0.62)
    grid = np.where(ok, grid, -99.0)
    # only what hangs together in the coarse map
    coarse = grid[::2, ::2]
    h, wide = coarse.shape
    # the start: the walkable cell next to the end of the pier
    cells = np.argwhere(coarse > -90)
    px = lo + cells[:, ::-1] * STEP
    start = tuple(cells[np.argmin(np.hypot(px[:, 0] - x, px[:, 1] - z))])
    seen = np.zeros(coarse.shape, bool)
    seen[start] = True
    todo = [start]
    while todo:
        j, i = todo.pop()
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            p, q = j + a, i + b
            if 0 <= p < h and 0 <= q < wide and not seen[p, q] and coarse[p, q] > -90 and abs(coarse[p, q] - coarse[j, i]) < 0.66:
                seen[p, q] = True
                todo.append((p, q))
    lost = (coarse > -90).sum() - seen.sum()
    coarse = np.where(seen, coarse, -99.0)
    cells = np.argwhere(seen)
    j0, i0 = cells.min(0)
    j1, i1 = cells.max(0)
    coarse = coarse[j0:j1 + 1, i0:i1 + 1]
    data["walk"] = {"step": STEP, "x0": lo[0] + i0 * STEP, "z0": lo[1] + j0 * STEP, "w": int(i1 - i0 + 1), "h": int(j1 - j0 + 1), "y": [-99 if q < -90 else round(float(q), 2) for q in coarse.ravel()]}
    px = lo + cells[:, ::-1] * STEP
    ys = grid[::2, ::2][seen]

    def snap(what, p):
        k = np.argmin(np.hypot(px[:, 0] - p[0], px[:, 1] - p[1]))
        gap = math.hypot(px[k, 0] - p[0], px[k, 1] - p[1])
        if gap > 1.0:
            print("model   ERROR? %s at (%.1f, %.1f) cannot be reached: %.1f m" % (what, *p, gap))
        return [round(px[k, 0], 2), round(float(ys[k]), 2), round(px[k, 1], 2)]
    data["stops"] = {k: snap(k, p) for k, p in stops.items()}
    data["dig"] = [snap("dig", p) for p in digs]
    data["pier_top"] = snap("pier", (x, z))
    print("model   walk: %d cells of %d x %d, %d lost" % (seen.sum(), data["walk"]["w"], data["walk"]["h"], lost))


# --- helpers for special places ---

def place(h, other, at, matrix, size=1.0):
    """Puts a heap down turned by any matrix (Godot axes: its columns are where x, y and z go)."""
    c = A([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)
    m = c @ A(matrix, float) @ c.T
    move = c @ A(at, float)
    for kind, parts in other.parts.items():
        for v, t, n, col in parts:
            h.put(kind, v * size @ m.T + move, t, n @ m.T, col)
    return h


def aim(d, near=(0.0, 0.0, 1.0)):
    """A matrix whose y looks along d."""
    y = A(d, float) / np.linalg.norm(d)
    x = np.cross(y, near)
    x /= np.linalg.norm(x)
    return np.stack([x, y, np.cross(x, y)], 1)


def spread(isl, plate, what, count, out=0.6, seed=1, y=-1.2, clear=None, size=(0.7, 1.3), low=0.35, jump=None):
    """Stones and floes along the shore of a plate; none near the pier."""
    rnd = random.Random(seed)
    ring = plate.ring
    n = outward(ring)
    for k in range(count):
        for _ in range(60):
            i = rnd.randrange(len(ring))
            q = ring[i] + n[i] * out * rnd.uniform(0.5, 1.5)
            if clear and clear(q[0], q[1]):
                continue
            if any(p is not plate and within([q], p.ring)[0] for p in isl.plates) or any(math.hypot(q[0] - a, q[1] - b) < 1.6 + r for a, b, r in isl.free):
                continue
            s = rnd.uniform(*size)
            isl.set(what(k), q[0], q[1], rnd.uniform(0, TAU), s, y=y * s, low=None if rnd.random() < low else False)
            isl.free.append((q[0], q[1], s))
            break
