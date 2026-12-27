"""The goalkeepers of the football game (docs/references/football_keepers.jpg): walrus, bear, octopus -> assets/models/football/keeper_<name>.glb.
The skin is a soft formula (a distance field: balls and cones that melt into each other), cut into triangles here and painted with vertex colours: one
material, no textures. Edges of colours (belly, stripes, pupils) are cut exactly into the triangles. Blender axes: Z up, the front is -Y (+Z in the game).
Nodes: Body (turns in the hips) with Head, ArmL (-X), ArmR in it; LegL, LegR or Tent0..7; in the Head EyesOpen, EyesHappy, EyesShut, BrowL, BrowR,
MouthHappy, MouthSad, the walrus also Moustache. Arms hang along -Z in their own space. Animations: scripts/world/football/football_keeper.gd.
Usage: tools/blender/build.sh "football_keepers.py [walrus bear octopus]" """
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapes import OUT, export, linear, material, reset  # noqa: E402

A = np.array


# --- soft formulas: functions of points (n, 3) -> distance to the skin, below zero inside ---

def turn(rx=0.0, ry=0.0, rz=0.0):
    c, s = np.cos, np.sin
    x = A([[1, 0, 0], [0, c(rx), -s(rx)], [0, s(rx), c(rx)]])
    y = A([[c(ry), 0, s(ry)], [0, 1, 0], [-s(ry), 0, c(ry)]])
    z = A([[c(rz), -s(rz), 0], [s(rz), c(rz), 0], [0, 0, 1]])
    return z @ y @ x


def ell(at, size, rot=None):
    at, size = A(at, float), A(size, float)

    def f(p):
        q = p - at
        if rot is not None:
            q = q @ rot
        a = np.linalg.norm(q / size, axis=1)
        return a * (a - 1) / np.maximum(np.linalg.norm(q / size ** 2, axis=1), 1e-9)
    return f


def cone(a, b, ra, rb):
    a, b = A(a, float), A(b, float)

    def f(p):
        d = b - a
        t = np.clip((p - a) @ d / (d @ d), 0, 1)
        return np.linalg.norm(p - a - t[:, None] * d, axis=1) - (ra + (rb - ra) * t)
    return f


def melt(k, *parts):
    def f(p):
        out = parts[0](p)
        for g in parts[1:]:
            d = g(p)
            h = np.maximum(k - np.abs(out - d), 0) / k
            out = np.minimum(out, d) - h * h * k / 4
        return out
    return f


def cut(k, a, b):
    """What a and b share, with an edge rounded by k."""
    n = melt(k, lambda p: -a(p), lambda p: -b(p))
    return lambda p: -n(p)


def grow(f, by):
    return lambda p: f(p) - by


def slope(f, p, e=0.004):
    g = np.stack([f(p + d) - f(p - d) for d in np.eye(3) * e], axis=1)
    return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)


def settle(f, p, steps=4):
    for _ in range(steps):
        p = p - slope(f, p) * np.clip(f(p), -0.03, 0.03)[:, None]
    return p


# --- pieces: (points, triangles, normals, colours of the triangles, softly painted) ---

class Piece:
    def __init__(self, v, t, n, color):
        self.v, self.t, self.n = v, t, n
        self.c = np.tile(A(linear(color)), (len(t), 1)) if isinstance(color, str) else color
        self.shade = np.ones((len(v), 3))

    def moved(self, at=(0, 0, 0), rot=None):
        if rot is not None:
            self.v, self.n = self.v @ rot.T, self.n @ rot.T
        self.v = self.v + A(at, float)
        return self


def sign(x):
    return int(x > 0) - int(x < 0)


def halve(v, t, c, f):
    """Cuts the triangles along f = 0, so that a colour can end there sharply."""
    d = f(v)
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
    e = e[(d[e[:, 0]] < 0) != (d[e[:, 1]] < 0)]
    # points close to the line move onto it: no thin splinters
    both = np.concatenate([e, e[:, ::-1]])
    k = d[both[:, 0]] / (d[both[:, 0]] - d[both[:, 1]])
    order = np.argsort(-k)
    both, k = both[order], k[order]
    near = k < 0.28
    v = v.copy()
    old = v.copy()
    v[both[near, 0]] = old[both[near, 0]] + (old[both[near, 1]] - old[both[near, 0]]) * k[near, None]
    d[both[near, 0]] = 0
    v, d = list(map(tuple, v)), list(d)
    tris, colors, made = [], [], {}

    def mid(a, b):
        key = (min(a, b), max(a, b))
        if key not in made:
            q = d[a] / (d[a] - d[b])
            made[key] = len(v)
            v.append(tuple(A(v[a]) + (A(v[b]) - A(v[a])) * q))
            d.append(0.0)
        return made[key]
    for one, color in zip(t.tolist(), c):
        s = [sign(d[i]) for i in one]
        if not (1 in s and -1 in s):
            out = [one]
        else:
            ring = []
            for i in range(3):
                a, b = one[i], one[(i + 1) % 3]
                ring.append(a)
                if s[i] * s[(i + 1) % 3] < 0:
                    ring.append(mid(a, b))
            out = []
            for side in (1, -1):
                part = [i for i in ring if sign(d[i]) in (0, side)]
                out += [[part[0], part[i], part[i + 1]] for i in range(1, len(part) - 1)]
        tris += out
        colors += [color] * len(out)
    return A(v), A(tris), A(colors)


def skin(f, low, high, step, target, color, paints=(), clip=None):
    """The skin of a formula as about target triangles. paints: [(formula, colour)], painted where it is below zero, one over another."""
    low, high = A(low, float), A(high, float)
    n = np.ceil((high - low) / step).astype(int) + 1
    grid = np.stack(np.meshgrid(*[low[i] + np.arange(n[i]) * step for i in range(3)], indexing="ij"), -1)
    d = f(grid.reshape(-1, 3)).reshape(n)
    inside = d < 0
    corners = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    total, count = np.zeros((*(n - 1), 3)), np.zeros(n - 1)

    def at(c, a=d):
        return a[c[0]:n[0] - 1 + c[0], c[1]:n[1] - 1 + c[1], c[2]:n[2] - 1 + c[2]]
    for a in corners:
        for axis in range(3):
            if a[axis]:
                continue
            b = tuple(1 if i == axis else a[i] for i in range(3))
            cross = at(a, inside) != at(b, inside)
            q = np.where(cross, at(a) / np.where(cross, at(a) - at(b), 1), 0)
            for i in range(3):
                total[..., i] += cross * (a[i] + (q if i == axis else 0))
            count += cross
    used = count > 0
    number = np.full(n - 1, -1)
    number[used] = np.arange(used.sum())
    v = low + (np.argwhere(used) + total[used] / count[used][:, None]) * step
    quads = []
    for axis in range(3):
        u, w = [i for i in range(3) if i != axis]
        s = [slice(None)] * 3
        s2 = list(s)
        s[axis], s2[axis] = slice(0, -1), slice(1, None)
        a, b = inside[tuple(s)], inside[tuple(s2)]
        cells = np.argwhere(a != b)
        cells = cells[(cells[:, u] > 0) & (cells[:, w] > 0) & (cells[:, u] < n[u] - 1) & (cells[:, w] < n[w] - 1)]
        eu, ew = np.eye(3, dtype=int)[u], np.eye(3, dtype=int)[w]
        q = np.stack([number[tuple((cells - o).T)] for o in (eu + ew, ew, 0 * eu, eu)], 1)
        out = a[tuple(cells.T)]
        if axis == 1:
            out = ~out
        q[~out] = q[~out][:, ::-1]
        quads.append(q)
    quads = np.concatenate(quads)
    # fewer triangles
    mesh = bpy.data.meshes.new("skin")
    mesh.from_pydata(v.tolist(), [], quads.tolist())
    obj = bpy.data.objects.new("skin", mesh)
    bpy.context.collection.objects.link(obj)
    less = obj.modifiers.new("less", "DECIMATE")
    less.ratio = min(1.0, target / (2 * len(quads)))
    less.use_collapse_triangulate = True
    done = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    v = A([p.co[:] for p in done.vertices], float)
    t = A([p.vertices[:] for p in done.polygons if len(p.vertices) == 3])
    bpy.data.objects.remove(obj)
    v = settle(f, v)
    c = np.tile(A(linear(color)), (len(t), 1))
    if clip:
        v, t, c = halve(v, t, c, clip)
        keep = clip(v[t].mean(1)) < 0
        t, c = t[keep], c[keep]
    for g, paint in paints:
        v, t, c = halve(v, t, c, g)
        v = settle(f, v, 2) if not clip else v
        c[g(v[t].mean(1)) < 0] = linear(paint)
    normal = slope(f, v)
    facing = np.einsum("ij,ij->i", np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]), normal[t].mean(1))
    t[facing < 0] = t[facing < 0][:, ::-1]
    return Piece(v, t, normal, c)


def ball(at, size, color, rot=None, around=14, rings=9, paints=()):
    f = ell((0, 0, 0), size)
    v = [(0, 0, -1)]
    for i in range(1, rings):
        a = math.pi * i / rings
        v += [(math.sin(a) * math.cos(2 * math.pi * j / around), math.sin(a) * math.sin(2 * math.pi * j / around), -math.cos(a)) for j in range(around)]
    v.append((0, 0, 1))
    t = []
    for j in range(around):
        k = (j + 1) % around
        t.append((0, 1 + k, 1 + j))
        for i in range(rings - 2):
            a, b = 1 + i * around, 1 + (i + 1) * around
            t += [(a + j, a + k, b + k), (a + j, b + k, b + j)]
        t.append((1 + (rings - 2) * around + j, 1 + (rings - 2) * around + k, len(v) - 1))
    v, t = A(v, float) * A(size, float), A(t)
    c = np.tile(A(linear(color)), (len(t), 1))
    for g, paint in paints:
        v, t, c = halve(v, t, c, g)
        c[g(v[t].mean(1)) < 0] = linear(paint)
    return Piece(v, t, slope(f, v), c).moved(at, rot)


def curve(points, count):
    p = A(points, float)
    out = []
    for s in np.linspace(0, len(p) - 1, count):
        i = min(int(s), len(p) - 2)
        t = s - i
        a, b, c, d = (p[min(max(i + k, 0), len(p) - 1)] for k in (-1, 0, 1, 2))
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return A(out)


def rope(points, radius, color, count=10, around=6, side=(1, 0, 0), under=None):
    """A tube through points whose radius may change. side: roughly across it. under = (colour, from, to): these columns of it are painted."""
    path = curve(points, count)
    rad = np.interp(np.linspace(0, 1, count), np.linspace(0, 1, len(np.atleast_1d(radius))), np.atleast_1d(radius))
    d = np.gradient(path, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    up = np.cross(d, A(side, float))
    up /= np.linalg.norm(up, axis=1, keepdims=True)
    across = np.cross(up, d)
    a = 2 * np.pi * np.arange(around) / around
    n = np.cos(a)[None, :, None] * across[:, None] + np.sin(a)[None, :, None] * up[:, None]
    v = (path[:, None] + n * rad[:, None, None]).reshape(-1, 3)
    v = np.concatenate([v, [path[0] - d[0] * rad[0] * 0.7, path[-1] + d[-1] * rad[-1] * 0.7]])
    n = np.concatenate([n.reshape(-1, 3), [-d[0], d[-1]]])
    t, c = [], []
    for j in range(around):
        k = (j + 1) % around
        own = linear(under[0] if under and under[1] <= j < under[2] else color)
        for i in range(count - 1):
            p, q = i * around, (i + 1) * around
            t += [(p + j, q + k, p + k), (p + j, q + j, q + k)]
            c += [own, own]
        t += [(len(v) - 2, j, k), (len(v) - 1, (count - 1) * around + k, (count - 1) * around + j)]
        c += [own, own]
    v, t = A(v), A(t)
    facing = np.einsum("ij,ij->i", np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]), n[t].mean(1))
    t[facing < 0] = t[facing < 0][:, ::-1]
    return Piece(v, t, n, A(c))


def onto(f, x, z, y=-1.2):
    """The place of the skin seen from the front at (x, z)."""
    p = np.stack(np.broadcast_arrays(np.asarray(x, float), np.full(np.shape(x), y), np.asarray(z, float)), -1).reshape(-1, 3)
    for _ in range(90):
        p[:, 1] += np.clip(f(p), -0.02, 0.05) * 0.8
    return p


def sticker(f, shape, box, step, colors, up=0.006):
    """A flat drawing laid on the skin from the front: shape(x, z) below zero is drawn; colors = [(formula or None, colour)]."""
    x0, x1, z0, z1 = box
    nx, nz = int((x1 - x0) / step) + 2, int((z1 - z0) / step) + 2
    x, z = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(z0, z1, nz))
    v = np.stack([x.ravel(), 0 * x.ravel(), z.ravel()], 1)
    t = []
    for j in range(nz - 1):
        for i in range(nx - 1):
            a = j * nx + i
            t += [(a, a + 1, a + nx + 1), (a, a + nx + 1, a + nx)]
    t = A(t)
    c = np.tile(A(linear(colors[0][1])), (len(t), 1))
    for g, color in [(shape, None), *colors[1:]]:
        g3 = lambda p, g=g: g(p[:, 0], p[:, 2])  # noqa: E731
        v, t, c = halve(v, t, c, g3)
        inside = g3(v[t].mean(1)) < 0
        if color is None:
            t, c = t[inside], c[inside]
        else:
            c[inside] = linear(color)
    used = np.unique(t)
    back = np.zeros(len(v), int)
    back[used] = np.arange(len(used))
    v, t = v[used], back[t]
    p = onto(f, v[:, 0], v[:, 2])
    n = slope(f, p)
    return Piece(p + n * up, t, n, c)


# --- faces ---

def eyes(f, x, z, size, iris, front=0.55):
    """Open, laughing (^ ^) and shut eyes. front: how much they look straight ahead and not to the side."""
    w, h = size
    out = {"EyesOpen": [], "EyesHappy": [], "EyesShut": []}
    for s in (-1, 1):
        at = onto(f, [x * s], [z])[0]
        n = slope(f, at[None])[0]
        n = n * (1 - front) + A((0, -1.0, 0)) * front
        yaw, pitch = math.atan2(n[0], -n[1]), math.atan2(n[2], math.hypot(n[0], n[1]))
        rot = turn(rz=yaw) @ turn(rx=-pitch)

        def disc(cx, cz, rx, rz):
            return lambda p: np.where(p[:, 1] < 0.0, np.hypot((p[:, 0] - cx) / rx, (p[:, 2] - cz) / rz) - 1, 1.0) * min(rx, rz)
        cx = -0.10 * w * s
        out["EyesOpen"].append(ball(at + n * 0.004, (w, w * 0.42, h), "#ffffff", rot, 12, 7, [
            (disc(cx, -0.04 * h, 0.70 * w, 0.72 * h), iris), (disc(cx, -0.02 * h, 0.52 * w, 0.55 * h), "#120d12"),
            (disc(cx - 0.20 * w, 0.30 * h, 0.23 * w, 0.23 * h), "#ffffff"), (disc(cx + 0.22 * w, -0.34 * h, 0.12 * w, 0.12 * h), "#cfd6e6")]))
        out["EyesOpen"].append(ball(at - n * 0.004, (w * 1.10, w * 0.30, h * 1.09), "#2a2028", rot, 12, 6))  # a thin dark line round it
        for name, sign in (("EyesHappy", 1), ("EyesShut", -1)):
            k = np.linspace(-1, 1, 9)
            line = np.stack([k * w * 1.05, 0 * k, sign * (0.5 - k * k) * h * (0.95 if sign > 0 else 0.6)], 1) @ rot.T + at
            line = onto(f, line[:, 0], line[:, 2])
            out[name].append(rope(line + slope(f, line) * 0.008, [0.010, 0.022, 0.026, 0.022, 0.010], "#241c22", 12, 6, n))
    return out


def brows(f, x, z, wide, color, thick=0.020, bend=0.35):
    out = {}
    for s, tag in ((-1, "L"), (1, "R")):
        k = np.linspace(-1, 1, 5)
        p = onto(f, x * s + k * wide, z + (0.4 - k * k) * wide * bend - k * s * wide * 0.12)
        piece = rope(p + slope(f, p) * 0.006, [thick * 0.5, thick, thick * 1.1, thick, thick * 0.5], color, 9, 6, slope(f, p[2:3])[0])
        out["Brow" + tag] = ([piece], tuple(p[2]))
    return out


# --- an arm with a glove, hanging along -Z from (0, 0, 0); s = -1 left (-X), 1 right ---

def arm(s, long, thick, glove, coat, hand, dark, fingers=3):
    """long: down to the wrist; thick: radius at the shoulder and at the wrist; glove: size of the hand."""
    g = glove
    w = -long
    upper = melt(0.05, ell((0, 0, 0), (thick[0],) * 3), cone((0, 0, 0), (0, 0, w - 0.05 * g), thick[0], thick[1]))
    parts = [skin(upper, (-0.3, -0.3, w - 0.3), (0.3, 0.3, 0.3), 0.032, 150, coat, clip=lambda p: w - 0.02 - p[:, 2])]
    face = turn(rz=-0.60 * s)  # the back of the hand shows from the front and from the side
    palm = ell((0, 0.0, w - 0.17 * g), (0.092 * g, 0.140 * g, 0.140 * g))
    row = [(-0.088, 0.31), (0.0, 0.35), (0.088, 0.32)] if fingers == 3 else [(-0.062, 0.33), (0.066, 0.33)]
    bones = [cone((0, y * 0.8 * g, w - 0.20 * g), (-0.045 * s * g, y * 1.12 * g, w - deep * g), 0.058 * g if fingers == 3 else 0.076 * g, 0.050 * g if fingers == 3 else 0.066 * g) for y, deep in row]
    thumb = cone((0, -0.09 * g, w - 0.12 * g), (-0.05 * s * g, -0.215 * g, w - 0.225 * g), 0.056 * g, 0.048 * g)
    fist = melt(0.035 * g, melt(0.06 * g, palm, cone((0, 0, w), (0, 0, w - 0.1 * g), 0.09 * g, 0.10 * g)), *bones, thumb)
    pad = lambda p: np.where(p[:, 0] * s > 0.0, np.maximum(np.abs(p[:, 1]) - 0.085 * g, np.abs(p[:, 2] - w + 0.155 * g) - 0.045 * g), 1.0)  # noqa: E731
    parts.append(skin(fist, (-0.2 * g, -0.32 * g, w - 0.45 * g), (0.2 * g, 0.24 * g, w + 0.12 * g), 0.020 * g, 460 if fingers == 3 else 360, hand, [(pad, dark)]).moved(rot=face))
    cuff = cut(0.03 * g, cone((0, 0, w + 0.2), (0, 0, w - 0.2), 0.138 * g, 0.125 * g), lambda p: np.abs(p[:, 2] - w + 0.005) - 0.062 * g)
    parts.append(skin(cuff, (-0.2 * g, -0.2 * g, w - 0.12 * g), (0.2 * g, 0.2 * g, w + 0.12 * g), 0.024 * g, 120, hand,
                      [(lambda p: p[:, 2] - w + 0.045 * g, dark)]))
    return parts


def leg(s, hip, knee, foot_at, foot, coat, out=0.35, toes=4, dark=None):
    """A short leg with a big foot, in the space of the whole keeper."""
    fx, fy = foot_at
    rot = turn(rz=out * s)
    f = melt(0.10, cone(hip[0], knee[0], hip[1], knee[1]), ell((fx, fy, foot[2] * 0.85), foot, rot))
    front = []
    for i in range(toes):
        k = (i - (toes - 1) / 2) / max(1, (toes - 1) / 2)
        way = rot @ A((k * foot[0] * 0.72, -foot[1] * (0.86 - 0.20 * k * k), 0))
        front.append(ell((fx + way[0], fy + way[1], foot[2] * 0.62), (foot[0] * 0.30, foot[1] * 0.30, foot[2] * 0.66), rot))
    f = melt(0.03, f, *front)
    g = cut(0.02, f, lambda p: 0.004 - p[:, 2])
    low = A((fx - foot[0] * 1.8, fy - foot[1] * 1.6, -0.03))
    high = A((fx + foot[0] * 1.8, max(fy + foot[1] * 1.3, hip[0][1] + hip[1] * 1.2), hip[0][2] + hip[1] * 1.3))
    return skin(g, low, high, 0.028, 380, coat)


# --- putting together ---

def paint_soft(piece, field, soft=()):
    """Shade in the folds and below, light on top, like a glossy toy. soft: [(place, size, colour)]: blurred spots (blush)."""
    v, n = piece.v, piece.n
    if field is not None:
        shade = sum(np.clip(field(v + n * r) / r, 0, 1) for r in (0.05, 0.12, 0.24)) / 3
    else:
        shade = np.ones(len(v))
    shade = 0.45 + 0.55 * np.clip(shade * 1.08, 0, 1)
    up = 0.5 + 0.5 * n[:, 2]
    warm = A((0.80, 0.82, 0.95)) * (1 - up[:, None]) + A((1.05, 1.04, 1.02)) * up[:, None]
    piece.shade = warm * (shade[:, None] ** A((1.0, 1.05, 0.92)))
    piece.soft = [(np.exp(-(((v - A(at)) / A(size)) ** 2).sum(1) * 1.4)[:, None], A(linear(color))) for at, size, color in soft]
    return piece


def make(name, pieces, pivot=(0, 0, 0), parent=None, field=None, soft=(), rot=None):
    """One node: joins the pieces (in the space of the keeper), its origin in pivot. rot: pieces are already round their own pivot and hang turned."""
    pivot = A(pivot, float)
    verts, tris, normals, colors = [], [], [], []
    count = 0
    for piece in pieces:
        if not hasattr(piece, "soft"):
            paint_soft(piece, field, soft)
        corner = piece.c[:, None] * piece.shade[piece.t]
        for mask, color in piece.soft:
            corner = corner * (1 - mask[piece.t]) + color * mask[piece.t]
        verts.append(piece.v if rot is not None else piece.v - pivot)
        tris.append(piece.t + count)
        normals.append(piece.n[piece.t])
        colors.append(corner)
        count += len(piece.v)
    verts, tris = np.concatenate(verts), np.concatenate(tris)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts.tolist(), [], tris.tolist())
    normals, colors = np.concatenate(normals).reshape(-1, 3), np.clip(np.concatenate(colors).reshape(-1, 3), 0, 1)
    assert len(mesh.loops) == len(colors), name
    layer = mesh.color_attributes.new(name="Color", type="FLOAT_COLOR", domain="CORNER")
    mesh.color_attributes.active_color = layer
    layer.data.foreach_set("color", np.concatenate([colors, np.ones((len(colors), 1))], 1).ravel())
    for p in mesh.polygons:
        p.use_smooth = True
    mesh.use_auto_smooth = True
    mesh.normals_split_custom_set(normals.tolist())
    mesh.materials.append(material("paint", "#ffffff", 0.5))
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj["at"] = pivot.tolist()
    obj.location = pivot - (A(parent["at"][:]) if parent else 0)
    obj.parent = parent
    if rot:
        obj.rotation_euler = rot
    print("model   %s: %d" % (name, len(tris)))
    return obj


def headband(f, middle, rot, rows, colors, around=30):
    """A ribbon round the head: rows = [(height in its plane, how far off the skin)], colors between them."""
    v, t, c = [], [], []
    for up, off in rows:
        for i in range(around):
            a = 2 * math.pi * i / around
            way = rot @ A((math.sin(a), -math.cos(a), 0))
            low, high = 0.0, 1.0
            at = middle + rot @ A((0, 0, up))
            for _ in range(18):
                half = (low + high) / 2
                low, high = (half, high) if f((at + way * half)[None])[0] < 0 else (low, half)
            v.append(at + way * (low + off))
    for j, color in enumerate(colors):
        for i in range(around):
            k = (i + 1) % around
            t += [(j * around + i, j * around + k, (j + 1) * around + k), (j * around + i, (j + 1) * around + k, (j + 1) * around + i)]
            c += [linear(color)] * 2
    v, t = A(v), A(t)
    n = slope(f, v)
    n = n + rot @ A((0, 0, 1.0)) * np.repeat([-0.8, -0.35, 0, 0, 0.35, 0.8], around)[:, None]
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    facing = np.einsum("ij,ij->i", np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]), n[t].mean(1))
    t[facing < 0] = t[facing < 0][:, ::-1]
    return Piece(v, t, n, A(c))


def face(head, f, look, extra):
    for name, pieces in look.items():
        pieces, pivot = pieces if isinstance(pieces, tuple) else (pieces, head["at"][:])
        make(name, pieces, pivot, head)
    for name, pieces, pivot in extra:
        make(name, pieces, pivot, head)


def limbs(body, field, shoulder, out, rounds):
    for s, tag in ((-1, "L"), (1, "R")):
        make("Arm" + tag, arm(s, *rounds), (shoulder[0] * s, shoulder[1], shoulder[2]), body, rot=(0, -out * s, 0))


def walrus():
    coat, dark, belly = "#a8684a", "#5f382b", "#e0b594"
    shoulder = (0.44, 0.0, 1.20)
    head = melt(0.22, ell((0, -0.07, 1.64), (0.355, 0.42, 0.37)), ell((0, -0.15, 1.44), (0.445, 0.41, 0.28)), ell((0, -0.38, 1.50), (0.22, 0.16, 0.15)))
    torso = melt(0.22, ell((0, 0.04, 0.76), (0.60, 0.57, 0.56)), ell((0, 0.05, 1.12), (0.43, 0.40, 0.50)))
    tail = melt(0.07, cone((0, 0.50, 0.50), (0, 0.84, 0.47), 0.17, 0.075), *[
        ell((s * (0.07 + 0.075 * i), 0.97 - 0.035 * i, 0.46), (0.062, 0.14, 0.045), turn(rz=-s * (0.15 + 0.38 * i))) for s in (-1, 1) for i in range(3)])
    stub = [ell((s * shoulder[0], 0, shoulder[2]), (0.15, 0.15, 0.15)) for s in (-1, 1)] + [ell((s * 0.31, 0, 0.36), (0.17, 0.19, 0.18)) for s in (-1, 1)]
    body = melt(0.12, melt(0.16, torso, tail), *stub, grow(head, -0.055))
    patch = lambda p: np.where(p[:, 1] < 0.05, np.hypot(p[:, 0] / (0.475 - 0.10 * (p[:, 2] - 0.72)), (p[:, 2] - 0.73) / 0.47) - 1, 1.0) * 0.45  # noqa: E731
    everything = melt(0.05, body, head)
    trunk = make("Body", [skin(body, (-0.72, -0.72, 0.1), (0.72, 1.25, 1.78), 0.04, 1080, coat, [(patch, belly)], clip=lambda p: p[:, 2] - 1.66)], (0, 0, 0.45), field=everything)
    parts = [skin(head, (-0.55, -0.7, 1.05), (0.55, 0.4, 2.1), 0.034, 820, coat)]
    nose = onto(head, [0], [1.655])[0]
    parts.append(ball(nose + A((0, -0.030, 0)), (0.105, 0.065, 0.062), "#54332b", around=12, rings=8))
    parts.append(sticker(head, lambda x, z: np.hypot(x / 0.085, (z - 1.375) / 0.05) - 1, (-0.1, 0.1, 1.3, 1.45), 0.05, [(None, "#4a1f22")], 0.010))
    for s in (-1, 1):
        at = onto(head, [0.185 * s], [1.41])[0]
        parts.append(rope([at + A((0, -0.03, 0.02)), at + A((0.008 * s, -0.075, -0.14)), at + A((-0.012 * s, -0.060, -0.31))], [0.056, 0.050, 0.036, 0.012], "#fff0c4", 8, 8))
    skull = make("Head", parts, (0, -0.05, 1.33), trunk, everything)
    look = eyes(head, 0.170, 1.735, (0.094, 0.108), "#6b4226")
    look.update(brows(head, 0.180, 1.880, 0.066, dark))
    # the moustache: thick tufts that fan out from under the nose
    mid = onto(head, [0], [1.52])[0]
    tufts = []
    for s in (-1, 1):
        root = mid + A((0.05 * s, -0.005, 0.03))
        for a, long, w in ((0.12, 0.20, 0.110), (-0.18, 0.275, 0.105), (-0.50, 0.295, 0.098), (-0.86, 0.265, 0.092), (-1.25, 0.205, 0.080)):
            end = root + A((math.cos(a) * long * s, 0.11 * math.cos(a) ** 2 - 0.02, math.sin(a) * long))
            tufts.append(cone(root + A((0, -0.03, 0)), end, w, w * 0.52))
    hair = melt(0.022, *tufts)
    fur = skin(hair, mid + A((-0.45, -0.2, -0.32)), mid + A((0.45, 0.2, 0.25)), 0.020, 700, "#f0dcc0")
    make("Moustache", [paint_soft(fur, hair)], tuple(mid + A((0, 0, 0.02))), skull)
    face(skull, head, look, [])
    limbs(trunk, everything, shoulder, 0.62, (0.50, (0.165, 0.115), 1.25, coat, "#ff8a1e", "#d96a0c"))
    for s, tag in ((-1, "L"), (1, "R")):
        piece = leg(s, ((s * 0.31, 0, 0.36), 0.20), ((s * 0.34, 0, 0.14), 0.15), (0.39 * s, -0.10), (0.20, 0.25, 0.085), coat)
        make("Leg" + tag, [piece], (0.31 * s, 0, 0.38), None, everything)


def bear():
    coat, grey = "#f7f8fc", "#c9d2e4"
    shoulder = (0.335, 0.0, 1.04)
    head = melt(0.16, ell((0, -0.04, 1.42), (0.375, 0.36, 0.33)), ell((0, -0.08, 1.28), (0.415, 0.36, 0.23)), ell((0, -0.40, 1.285), (0.165, 0.150, 0.115)))
    ears = [cut(0.03, ell((s * 0.355, 0.02, 1.62), (0.115, 0.075, 0.115)), lambda p: -ell((s * 0.365, -0.075, 1.62), (0.070, 0.045, 0.070))(p)) for s in (-1, 1)]
    inner = [ell((s * 0.365, -0.06, 1.62), (0.073, 0.06, 0.073)) for s in (-1, 1)]
    face_ = melt(0.05, head, *ears)
    torso = melt(0.20, ell((0, 0.0, 0.66), (0.465, 0.45, 0.44)), ell((0, 0.02, 1.00), (0.335, 0.31, 0.32)))
    stub = [ell((s * shoulder[0], 0, shoulder[2]), (0.125,) * 3) for s in (-1, 1)] + [ell((s * 0.24, 0, 0.36), (0.15, 0.17, 0.16)) for s in (-1, 1)]
    body = melt(0.10, torso, ell((0, 0.50, 0.50), (0.110, 0.110, 0.110)), *stub, grow(head, -0.055))
    everything = melt(0.05, body, head)
    trunk = make("Body", [skin(body, (-0.6, -0.6, 0.1), (0.6, 0.7, 1.4), 0.036, 850, coat, clip=lambda p: p[:, 2] - 1.27)], (0, 0, 0.42), field=everything)
    capped = melt(0.05, everything, *ears)
    parts = [skin(face_, (-0.55, -0.62, 0.95), (0.55, 0.45, 1.85), 0.030, 900, coat, [(lambda p: np.minimum(inner[0](p), inner[1](p)), "#b9b3c6")])]
    nose = onto(head, [0], [1.345])[0]
    parts.append(ball(nose + A((0, -0.018, 0.0)), (0.088, 0.055, 0.062), "#1c1a22", around=14, rings=8,
                      paints=[(lambda p: np.where(p[:, 1] < 0, np.hypot((p[:, 0] + 0.02) / 0.032, (p[:, 2] - 0.030) / 0.014) - 1, 1) * 0.02, "#8d92a6")]))
    # the cap
    tilt = turn(rx=0.10)
    plane = A((0, 0.0, 1.0)) @ tilt.T
    edge = A((0, 0.0, 1.635))
    level = lambda p: (p - edge) @ plane  # noqa: E731
    dome = cut(0.02, melt(0.02, ell((0, 0.01, 1.62), (0.322, 0.340, 0.285))), lambda p: -level(p))
    brim = cut(0.022, cut(0.03, ell((0, -0.20, 1.655), (0.300, 0.420, 0.5)), lambda p: p[:, 1] + 0.12), lambda p: np.abs(level(p) + 0.7 * p[:, 0] ** 2 - 0.018) - 0.024)
    hole = lambda p: np.where(p[:, 1] > 0.1, np.hypot(p[:, 0] / 0.115, level(p) / 0.115) - 1, 1.0) * 0.1  # noqa: E731
    strap = lambda p: np.where(p[:, 1] > 0.1, np.abs(level(p) - 0.018) - 0.018, 1.0)  # noqa: E731
    green, deep = "#35b545", "#1f8a35"
    cap = skin(dome, (-0.4, -0.4, 1.5), (0.4, 0.45, 1.98), 0.030, 380, green, [(hole, "#eef1f8"), (strap, green)])
    visor = skin(brim, (-0.4, -0.7, 1.45), (0.4, 0.05, 1.8), 0.018, 260, green, [(lambda p: level(p) + 0.7 * p[:, 0] ** 2 + 0.004, deep)])
    parts += [paint_soft(cap, melt(0.01, dome, brim)), paint_soft(visor, melt(0.01, dome, brim)), ball((0, 0.01, 1.895), (0.038, 0.038, 0.024), green, around=8, rings=5)]
    skull = make("Head", parts, (0, -0.02, 1.16), trunk, capped)
    look = eyes(head, 0.150, 1.440, (0.080, 0.095), "#4a3a36")
    look.update(brows(melt(0.01, head), 0.165, 1.585, 0.062, "#3a3640", 0.017))
    ink = "#4c4656"

    def line(points, r=0.0085):
        p = onto(head, [q[0] for q in points], [q[1] for q in points])
        return rope(p + slope(head, p) * 0.003, [r * 0.6, r, r, r * 0.6], ink, 9, 5, (0, -1, 0.3))
    stem = line([(0, 1.30), (0, 1.27), (0, 1.245)])
    smile = [line([(0, 1.245), (0.05 * s, 1.225), (0.105 * s, 1.238), (0.150 * s, 1.283)]) for s in (-1, 1)]
    frown = [line([(-0.095, 1.195), (-0.05, 1.232), (0, 1.243), (0.05, 1.232), (0.095, 1.195)])]
    face(skull, head, look, [("MouthHappy", [stem] + smile, skull["at"][:]), ("MouthSad", [line([(0, 1.30), (0, 1.27), (0, 1.245)])] + frown, skull["at"][:])])
    limbs(trunk, everything, shoulder, 0.66, (0.42, (0.135, 0.105), 1.14, coat, "#2f8fe6", "#1c6cbc"))
    for s, tag in ((-1, "L"), (1, "R")):
        piece = leg(s, ((s * 0.24, 0, 0.36), 0.175), ((s * 0.25, 0, 0.14), 0.15), (0.255 * s, -0.07), (0.165, 0.200, 0.092), coat, 0.10, 3)
        make("Leg" + tag, [piece], (0.24 * s, 0, 0.36), None, everything)


def octopus():
    coat, pink = "#aa66c8", "#f7b0dc"
    shoulder = (0.385, -0.02, 0.62)
    head = melt(0.25, ell((0, 0, 1.17), (0.575, 0.555, 0.525)), ell((0, -0.02, 0.86), (0.46, 0.44, 0.34)))
    turns = [math.pi / 8 + math.pi / 4 * i for i in range(8)]  # from the front, to +X

    def out(a, r, z):
        return (math.sin(a) * r, -math.cos(a) * r, z)
    roots = [cone(out(a, 0.20, 0.62), out(a, 0.40, 0.33), 0.16, 0.135) for a in turns]
    stub = [ell((s * shoulder[0], shoulder[1], shoulder[2]), (0.085,) * 3) for s in (-1, 1)]
    skirt = melt(0.09, melt(0.10, ell((0, 0, 0.62), (0.36, 0.36, 0.30)), *roots), *stub, grow(head, -0.045))
    everything = melt(0.05, skirt, head)
    trunk = make("Body", [skin(skirt, (-0.7, -0.7, 0.1), (0.7, 0.7, 1.0), 0.034, 800, coat, clip=lambda p: p[:, 2] - 0.80)], (0, 0, 0.40), field=everything)
    slant = turn(rx=-0.27)
    plane = A((0, 0, 1.0)) @ slant.T
    level = lambda p: (p - A((0, 0, 1.36))) @ plane  # noqa: E731
    parts = [skin(head, (-0.7, -0.7, 0.4), (0.7, 0.7, 1.8), 0.040, 800, coat)]
    strip = headband(head, A((0, 0, 1.36)), slant, [(-0.092, 0.004), (-0.080, 0.032), (-0.036, 0.040), (0.036, 0.040), (0.080, 0.032), (0.092, 0.004)],
                     ["#e8343c", "#e8343c", "#ffffff", "#e8343c", "#e8343c"])
    parts.append(paint_soft(strip, None))
    blush = [(onto(head, [s * 0.335], [0.855])[0], (0.085, 0.12, 0.065), "#f06aa8") for s in (-1, 1)]
    skull = make("Head", parts, (0, 0, 0.62), trunk, everything, blush)
    look = eyes(head, 0.205, 1.045, (0.118, 0.132), "#5b2f8a", 0.5)
    look.update(brows(head, 0.215, 1.245, 0.080, "#5f3391", 0.021))
    smile = sticker(head, lambda x, z: np.maximum(np.hypot(x / 0.155, (z - 0.845) / 0.150) - 1, (z - 0.838 - 1.6 * x * x) / 0.15) * 0.15, (-0.18, 0.18, 0.67, 0.90), 0.035,
                    [(None, "#6b1530"), (lambda x, z: (np.hypot(x / 0.095, (z - 0.695) / 0.065) - 1) * 0.06, "#f2706f")], 0.007)
    p = onto(head, 0.1 * A([-1, -0.5, 0, 0.5, 1.0]), 0.79 - 0.055 * A([1, 0.25, 0, 0.25, 1.0]))
    sad = rope(p + slope(head, p) * 0.004, [0.010, 0.016, 0.016, 0.010], "#4a1a5c", 10, 6, (0, -1, 0))
    face(skull, head, look, [("MouthHappy", [smile], skull["at"][:]), ("MouthSad", [sad], skull["at"][:])])
    limbs(trunk, everything, shoulder, 1.02, (0.31, (0.090, 0.076), 1.05, coat, "#ea3440", "#b81f2e", 2))
    for i, a in enumerate(turns):
        long = 1.0 if i in (0, 3, 4, 7) else 1.06
        line = [(0.20, 0.58), (0.36, 0.37), (0.49, 0.17), (0.63, 0.095), (0.78, 0.130), (0.875, 0.245), (0.860, 0.365)]
        path = [out(a, 0.2 + (r - 0.2) * long, z) for r, z in line]
        side = out(a + math.pi / 2, 1, 0)
        parts = [rope(path, [0.130, 0.128, 0.115, 0.095, 0.080, 0.058, 0.022], coat, 12, 8, side, (pink, 5, 7))]
        if parts[0].v[8 * 7 + 6][2] > curve(path, 12)[7][2]:  # the pink belongs below
            parts = [rope(path, [0.130, 0.128, 0.115, 0.095, 0.080, 0.058, 0.022], coat, 12, 8, side, (pink, 1, 3))]
        whole = curve(path, 40)
        d = np.gradient(whole, axis=0)
        for k, size in ((27, 0.042), (32, 0.034), (36, 0.025)):
            down = np.cross(d[k], side)
            down /= np.linalg.norm(down)
            down = down if down @ A(out(a, 0.35, -0.4)) > 0 else -down
            rad = np.interp(k / 39, np.linspace(0, 1, 7), [0.130, 0.128, 0.115, 0.095, 0.080, 0.058, 0.022])
            yaw = turn(rz=math.atan2(down[0], -down[1])) @ turn(rx=-math.asin(np.clip(down[2], -1, 1)))
            parts.append(ball(whole[k] + down * rad * 0.95, (size, size * 0.42, size), "#fff0fa", yaw, 6, 4))
        shade = [paint_soft(q, None) for q in parts]
        make("Tent%d" % i, shade, out(a, 0.24, 0.52), None)


if __name__ == "__main__":
    os.makedirs(os.path.join(OUT, "football"), exist_ok=True)
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for one in names or ("walrus", "bear", "octopus"):
        reset()
        globals()[one]()
        export("football/keeper_" + one)
