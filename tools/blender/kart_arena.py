"""The four round arenas of the balloon battle with karts (docs/references/kart_arenas.jpg): assets/models/kart/arena_<id>.glb and the numbers for the rules in
assets/models/kart/arenas.json. Every arena has its own file (kart_arena_snow.py, _room, _dino, _space); this one is what they share and the script that builds them.
The picture and the rules come from the same numbers: the heights in the json are read from the triangles that are drawn, every obstacle is built from its solids,
and check() stops the script if something is too narrow, a start looks into a wall or a way of the computer touches anything.
Usage: tools/blender/build.sh "kart_arena.py snow" (or room, dino, space, candy, sea, castle; without a name all; the last three share kart_arena_plan.py)

Places are written as in Godot (x, y up, z); an angle runs from +z to +x; yaw = rotation.y: forward is (sin yaw, cos yaw). Models are heaps (kart_soft.py).
arenas.json, for every arena:
  radius         inside of the barrier: a circle round (0, 0)
  step, size, ground   heights in centimetres, size * size of them, row by row (z, in it x); the first at (-(size - 1) / 2 * step, the same)
  solids         ["disc", x, z, radius, top] or ["box", x, z, half_x, half_z, yaw, top, corner radius]; top = height of its upper side over y = 0 (not over the ground)
  starts [x, z, yaw], boxes [x, z], coins [x, z], nav [x, z], links [from, to]
  ramps [x, z, yaw, half wide, half long, high], bridges the same, passages [x, z, yaw, half wide, half long] (tunnels, ribs)
  sky, sun, ambient, fog, sea, dust, road, spin, bob, sway: the same words as in the world_*.json (scripts/world/kart/kart_world.gd)
Nodes: Part0..3 (quarters) and Part4 (the middle), Ground0..3, Far (all that shines by itself and the sky, material glowfar), Sea, and what moves: Spin*, Bob*, Sway*, Cloth*."""
import importlib
import json
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils.geometry import delaunay_2d_cdt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kart_soft import A, TAU, Heap, ball, lathe, lin, lump, mix, node, one_kind, rope, smooth  # noqa: E402,F401
from shapes import OUT, reset  # noqa: E402

FOLDER = os.path.join(OUT, "kart")
FILE = os.path.join(FOLDER, "arenas.json")
ORDER = ("snow", "room", "dino", "space", "candy", "sea", "castle")
STEP = 0.5
SIZE = 189                      # 47 m to every side
FREE = 9.0                      # so much room is left between two obstacles and between an obstacle and the barrier
ROOM = 2.2                      # and so much beside a way of the computer
STEEP = 25.5                    # degrees


def polar(angle, r):
    """Degrees and metres -> (x, z)."""
    a = math.radians(angle)
    return r * math.sin(a), r * math.cos(a)


def there(x, z, yaw, u, v):
    """The place u along the local x and v along the local z of something that stands at (x, z)."""
    c, s = math.cos(yaw), math.sin(yaw)
    return x + u * c + v * s, z - u * s + v * c


def local(x, z, yaw, px, pz):
    c, s = math.cos(yaw), math.sin(yaw)
    dx, dz = np.asarray(px) - x, np.asarray(pz) - z
    return dx * c - dz * s, dx * s + dz * c


def waves(x, z, seed=0.0, size=1.0):
    """-1..1, soft, never the same."""
    x, z = np.asarray(x, float) / size, np.asarray(z, float) / size
    return (np.sin(x * 1.1 + z * 0.7 + seed) + np.sin(x * -0.8 + z * 1.3 + seed * 2.1 + 1) + 0.6 * np.sin(x * 2.3 + z * 1.9 + seed * 3.7) + 0.6 * np.sin(x * 1.7 - z * 2.6 + seed * 1.3)) / 2.6


class Solid:
    def __init__(self, kind, numbers, group):
        self.kind, self.n, self.group = kind, numbers, group

    def gap(self, x, z):
        """How far away it is, below zero inside."""
        x, z = np.asarray(x, float), np.asarray(z, float)
        if self.kind == "disc":
            return np.hypot(x - self.n[0], z - self.n[1]) - self.n[2]
        px, pz, hx, hz, yaw, _, corner = self.n
        u, v = local(px, pz, yaw, x, z)
        qx, qz = np.abs(u) - hx + corner, np.abs(v) - hz + corner
        return np.hypot(np.maximum(qx, 0), np.maximum(qz, 0)) + np.minimum(np.maximum(qx, qz), 0) - corner

    def edge(self):
        """Points on its outline."""
        if self.kind == "disc":
            a = np.arange(32) * TAU / 32
            return self.n[0] + self.n[2] * np.sin(a), self.n[1] + self.n[2] * np.cos(a)
        x, z, hx, hz, yaw, _, corner = self.n
        t = np.linspace(-1, 1, 13)
        u = np.concatenate([t * (hx - corner), t * (hx - corner), np.full(13, -hx), np.full(13, hx)])
        v = np.concatenate([np.full(13, -hz), np.full(13, hz), t * (hz - corner), t * (hz - corner)])
        return there(x, z, yaw, u, v)


def rise(t, soft=0.28):
    """The side view of a ramp: 1 in the middle (t = 0), 0 at the foot (t = 1), round above and soft below. The steepest part is 1 / (1 - soft) of high / half long."""
    t = np.clip(np.abs(np.asarray(t, float)), 0, 1)
    m = 1 / (1 - soft)
    return np.where(t < soft, 1 - m * t * t / (2 * soft), np.where(t > 1 - soft, m * (1 - t) ** 2 / (2 * soft), 1 - m * (t - soft / 2)))


class Arena:
    def __init__(self, which, radius=46.0):
        self.id, self.radius = which, radius
        self.quarters = [Heap() for _ in range(5)]
        self.shine = Heap()
        self.tops = []           # what one drives on: (points, triangles)
        self.solids, self.shades, self.holes = [], [], []
        self.ramps, self.bridges, self.passages = [], [], []
        self.starts, self.boxes, self.coins, self.nav, self.links = [], [], [], [], []
        self.tally = {}

    # --- obstacles ---

    def disc(self, x, z, radius, top, group, shade=0.45):
        self.solids.append(Solid("disc", [x, z, radius, top], group))
        if shade:
            self.dark(x, z, radius * 1.25, shade)

    def box(self, x, z, half_x, half_z, yaw, top, corner, group, shade=0.45):
        self.solids.append(Solid("box", [x, z, half_x, half_z, yaw, top, corner], group))
        if shade:
            n = max(1, round(max(half_x, half_z) / min(half_x, half_z)))
            for k in range(n):
                q = (k + 0.5) / n * 2 - 1
                u, v = (q * half_x * (1 - 1 / n), 0) if half_x > half_z else (0, q * half_z * (1 - 1 / n))
                self.dark(*there(x, z, yaw, u, v), min(half_x, half_z) * 1.3 + 0.5, shade)

    def dark(self, x, z, r, much=0.45):
        """A soft shadow painted on the ground."""
        self.shades.append((x, z, r, much))

    def shadow(self, x, z):
        out = np.zeros(np.shape(x))
        for sx, sz, r, much in self.shades:
            d = np.hypot(np.asarray(x) - sx, np.asarray(z) - sz)
            out = np.maximum(out, much * (1 - smooth(0.55, 1.45, d / r)))
        return out

    # --- things ---

    def set(self, heap, at, turn=0.0, size=1.0, tilt=0.0, roll=0.0, tint=None, part=None):
        """Puts a model down; the quarter is found by its place (within 13 m of the middle: the middle), what glows goes to Far."""
        who = sys._getframe(1).f_code.co_name
        self.tally[who] = self.tally.get(who, 0) + heap.count()
        if part is None:
            part = 4 if math.hypot(at[0], at[2]) < 13 and any(at[k] for k in (0, 2)) else (int(at[0] > 0) + 2 * int(at[2] > 0))
        for kind, parts in Heap().set(heap, at, turn, size, tint, tilt, roll).parts.items():
            if kind.startswith("glow"):
                self.shine.parts.setdefault("glowfar", []).extend(parts)
            else:
                self.quarters[part].parts.setdefault("paint_both", []).extend(parts)

    def round(self, heap):
        """A long thing in world coordinates (barriers, roads): every triangle goes to its quarter."""
        who = sys._getframe(1).f_code.co_name
        self.tally[who] = self.tally.get(who, 0) + heap.count()
        for kind, parts in heap.parts.items():
            for v, t, n, c in parts:
                if kind.startswith("glow"):
                    self.shine.put("glowfar", v, t, n, c)
                    continue
                m = v[t].mean(1)
                q = (m[:, 0] > 0).astype(int) + 2 * (m[:, 1] < 0)
                for k in range(4):
                    if (q == k).any():
                        used, back = np.unique(t[q == k], return_inverse=True)
                        self.quarters[k].put("paint_both", v[used], back.reshape(-1, 3), n[q == k], c[q == k])

    def deck(self, points, faces, colors, flat=False):
        """Something to drive on over the ground (Godot axes): it is drawn and it is in the heights."""
        points = np.asarray(points, float)
        tris = A([(f[0], f[k], f[k + 1]) for f in faces for k in range(1, len(f) - 1)])
        cr = np.cross(points[tris[:, 1]] - points[tris[:, 0]], points[tris[:, 2]] - points[tris[:, 0]])
        tris[cr[:, 1] < 0] = tris[cr[:, 1] < 0][:, ::-1]
        self.tops.append((points, tris))
        self.round(Heap().faces(points * (1, 1, -1) @ A([[1, 0, 0], [0, 0, 1], [0, 1, 0]]), [tuple(t) for t in tris], colors, "paint_both", flat=flat))

    def ramp(self, x, z, yaw, colour, side, wide=8.4, half=6.4, high=2.0, columns=6, sides=4, edge=None, levels=(0, 0.33, 0.67, 1)):
        """A ramp for both directions along its local z. colour(u, t, y) -> colours of the surface (u = metres from the middle, t = -1..1 along);
        side(t, v) -> colours of its flat sides (v = 0 at the foot .. 1 above), asked at the levels."""
        k = len(self.ramps)
        name = "ramp%d" % k
        cuts = [0, 0.09, 0.18, 0.28, 0.5, 0.72, 0.81, 0.90, 1.0]
        ts = A([-c for c in cuts[:0:-1]] + cuts)
        w = wide / 2
        us = np.linspace(-w, w, columns + 1)
        U, T = np.meshgrid(us, ts)
        Y = high * rise(T)
        px, pz = there(x, z, yaw, U, T * half)
        n = columns + 1
        f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(ts) - 1) for j in range(columns)]
        self.deck(np.stack([px, Y, pz], -1).reshape(-1, 3), f, colour(U.ravel(), T.ravel(), Y.ravel()))
        h = Heap()
        rows = len(levels) - 1
        for s in (-1, 1):
            v, c, f = [], [], []
            for i, t in enumerate(ts):
                y = high * float(rise(t))
                for j, q in enumerate(levels):
                    out = edge(t, q) if edge else 0.0
                    gx, gz = there(x, z, yaw, s * (w + out), t * half)
                    v.append((gx, -gz, y * q - 0.02 * (1 - q)))
                    c.append(side(t, q))
                if i:
                    for j in range(rows):
                        a = (i - 1) * (rows + 1) + j
                        q = (a, a + 1, a + rows + 2, a + rows + 1)
                        f.append(q if s > 0 else q[::-1])
            h.faces(v, f, A(c), "paint_both")
        self.round(h)
        self.holes.append((x, z, yaw, w, half))
        self.ramps.append([x, z, yaw, w, half, high])
        # its sides are solid where they are higher than a step
        long = 0.86 * half
        for s in (-1, 1):
            for i in range(2 * sides):
                a, b = (-long + 2 * long * (i + e) / (2 * sides) for e in (0, 1))
                top = high * min(float(rise(a / half)), float(rise(b / half)))
                self.box(*there(x, z, yaw, s * (w - 0.15), (a + b) / 2), 0.15, (b - a) / 2, yaw, max(top, 0.10), 0.0, name, shade=0)
            self.dark(*there(x, z, yaw, s * (w + 0.2), 0), 3.4, 0.42)

    def on_ramp(self, k, points, color, up=0.04):
        """A flat picture on the last or any ramp: points = [(u, t)] of a round shape, u metres from the middle, t = -1..1 along."""
        x, z, yaw, _, half, high = self.ramps[k]
        points = [(sum(p[0] for p in points) / len(points), sum(p[1] for p in points) / len(points))] + list(points)
        v = []
        for u, t in points:
            px, pz = there(x, z, yaw, u, t * half)
            v.append((px, -pz, high * float(rise(t)) + up))
        n = len(points) - 1
        h = Heap().faces(v, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], [color] * (n + 1), "paint_both")
        for v, t, m, c in h.parts["paint_both"]:
            if m[..., 2].mean() < 0:
                t[:] = t[:, ::-1]
                m *= -1
        self.round(h)

    def ramp_line(self, k, u0, u1, color, t0=-0.97, t1=0.97, kind="glow", side=0, up=0.035):
        """A line along a ramp; color(t) -> colour. side = -1 or 1: on that flat side instead, u0 and u1 are then parts of its height (0 .. 1)."""
        x, z, yaw, w, half, high = self.ramps[k]
        v, c = [], []
        ts = np.linspace(t0, t1, max(2, round((t1 - t0) * 11)))
        for t in ts:
            for u in (u0, u1):
                y = high * float(rise(t))
                px, pz = there(x, z, yaw, side * (w + 0.04) if side else u, t * half)
                v.append((px, -pz, y * u if side else y + up))
                c.append(lin(color(t)))
        f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(ts) - 1)]
        self.round(Heap().faces(v, f if side < 0 else [q[::-1] for q in f], A(c), kind))

    # --- the ground ---

    def ground(self, height, colour, rim, lines=(), cell=1.7, fine=1.0, sharp=None, bent=0.015, seed=2, inside=None, square=False):
        """The land as a net of triangles up to rim(angle in radians) -> metres. height(x, z) -> y and colour(x, z, y, normals) -> colours take many points at once.
        lines = [closed line of (x, z)]: edges that stay sharp; sharp(x, z of the middles, colours of the corners (n, 3, 3)) -> new colours of the corners;
        where the ground is bent more than that, the net is finer; square: the net is a chequered one (cell metres), for patterns."""
        rnd = np.random.RandomState(seed)
        pts, edges = [], []

        def loop(points):
            base = len(pts)
            pts.extend((float(a), float(b)) for a, b in points)
            edges.extend((base + i, base + (i + 1) % len(points)) for i in range(len(points)))
        n = 150
        loop([(rim(TAU * k / n) * math.sin(TAU * k / n), rim(TAU * k / n) * math.cos(TAU * k / n)) for k in range(n)])
        for line in lines:
            loop(line)
        for x, z, yaw, w, l in self.holes:
            loop([there(x, z, yaw, u * w, v * l) for u, v in ((-1, -1), (-0.33, -1), (0.33, -1), (1, -1), (1, -0.33), (1, 0.33), (1, 1), (0.33, 1), (-0.33, 1), (-1, 1), (-1, 0.33), (-1, -0.33))])
        fixed = A(pts)

        def net(step, clear):
            m = int(70 / step)
            i, j = np.meshgrid(np.arange(-m, m), np.arange(-m, m))
            x = (i + 0.5 * (j % 2)) * step + rnd.uniform(-0.12, 0.12, i.shape) * step
            z = j * step * 0.87 + rnd.uniform(-0.12, 0.12, i.shape) * step
            if square:
                x, z = i * step, j * step
            x, z = x.ravel(), z.ravel()
            r = np.hypot(x, z)
            keep = r < A([rim(a) for a in np.arctan2(x, z)]) - step * 0.45
            x, z = x[keep], z[keep]
            near = np.full(len(x), 99.0)
            for k in range(0, len(clear), 300):
                near = np.minimum(near, np.hypot(x[:, None] - clear[None, k:k + 300, 0], z[:, None] - clear[None, k:k + 300, 1]).min(1))
            keep = near > step * (0.12 if square else 0.55)
            return x[keep], z[keep]

        def bend(x, z):
            e = 0.9
            h = height(x, z)
            return np.maximum(np.abs(height(x + e, z) + height(x - e, z) - 2 * h), np.abs(height(x, z + e) + height(x, z - e) - 2 * h))
        x, z = net(fine, fixed)
        keep = bend(x, z) > bent
        small = np.stack([x[keep], z[keep]], 1)
        x, z = net(cell, np.vstack([fixed, small]))
        every = np.vstack([fixed, small, np.stack([x, z], 1)])
        flat, _, faces, *_ = delaunay_2d_cdt([tuple(map(float, p)) for p in every], edges, [], 0, 1e-4)
        flat = A([tuple(v) for v in flat])
        faces = A([tuple(f) for f in faces if len(f) == 3])
        m = flat[faces].mean(1)
        keep = np.hypot(m[:, 0], m[:, 1]) < A([rim(a) for a in np.arctan2(m[:, 0], m[:, 1])])
        for hx, hz, yaw, w, l in self.holes:
            u, v = local(hx, hz, yaw, m[:, 0], m[:, 1])
            keep &= ~((np.abs(u) < w) & (np.abs(v) < l))
        if inside is not None:
            keep &= inside(m[:, 0], m[:, 1])
        faces = faces[keep]
        x, z = flat[:, 0], flat[:, 1]
        y = height(x, z)
        points = np.stack([x, y, z], 1)
        cr = np.cross(points[faces[:, 1]] - points[faces[:, 0]], points[faces[:, 2]] - points[faces[:, 0]])
        faces[cr[:, 1] < 0] = faces[cr[:, 1] < 0][:, ::-1]
        e = 0.35
        normal = np.stack([(height(x - e, z) - height(x + e, z)) / (2 * e), np.ones(len(x)), (height(x, z - e) - height(x, z + e)) / (2 * e)], 1)
        normal /= np.linalg.norm(normal, axis=1, keepdims=True)
        self.tops.append((points, faces))
        colors = np.asarray(colour(x, z, y, normal)) * (1 - 0.55 * self.shadow(x, z))[:, None] ** A((1.15, 1.0, 0.75))
        corner = colors[faces]
        m = points[faces].mean(1)
        if sharp:
            corner = np.asarray(sharp(m[:, 0], m[:, 2], corner))
        self.lands = []
        turned_ = np.stack([points[:, 0], -points[:, 2], points[:, 1]], 1)
        nb = np.stack([normal[:, 0], -normal[:, 2], normal[:, 1]], 1)
        q = (m[:, 0] > 0).astype(int) + 2 * (m[:, 2] > 0)
        for k in range(4):
            used, back = np.unique(faces[q == k], return_inverse=True)
            back = back.reshape(-1, 3)
            self.lands.append(Heap().put("paint_both", turned_[used], back, nb[used][back], corner[q == k]))
        print("model   ground: %d" % len(faces))

    def heights(self):
        """What a kart drives on, read from the triangles."""
        out = np.full((SIZE, SIZE), -99.0)
        half = (SIZE - 1) / 2
        for v, t in self.tops:
            for a, b, c in v[t]:
                lo = np.ceil((np.minimum(np.minimum(a, b), c)[[0, 2]] - 1e-6) / STEP + half).astype(int)
                hi = np.floor((np.maximum(np.maximum(a, b), c)[[0, 2]] + 1e-6) / STEP + half).astype(int)
                lo, hi = np.maximum(lo, 0), np.minimum(hi, SIZE - 1)
                if (hi < lo).any():
                    continue
                gx, gz = np.meshgrid((np.arange(lo[0], hi[0] + 1) - half) * STEP, (np.arange(lo[1], hi[1] + 1) - half) * STEP)
                d = (b[2] - c[2]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[2] - c[2])
                if abs(d) < 1e-9:
                    continue
                p = ((b[2] - c[2]) * (gx - c[0]) + (c[0] - b[0]) * (gz - c[2])) / d
                q = ((c[2] - a[2]) * (gx - c[0]) + (a[0] - c[0]) * (gz - c[2])) / d
                r = 1 - p - q
                hit = (p > -1e-5) & (q > -1e-5) & (r > -1e-5)
                y = p * a[1] + q * b[1] + r * c[1]
                cells = out[lo[1]:hi[1] + 1, lo[0]:hi[0] + 1]
                cells[hit] = np.maximum(cells[hit], y[hit])
        empty = out < -90
        gx, gz = np.meshgrid((np.arange(SIZE) - half) * STEP, (np.arange(SIZE) - half) * STEP)
        if (empty & (self.clear(gx, gz) > 0)).any():
            raise ValueError("ERROR %s: there are holes in the ground" % self.id)
        out[empty] = 0.0
        self.grid = np.round(out * 100).astype(int)

    def level(self, x, z):
        """The height between four numbers of the json, as the game reads it."""
        half = (SIZE - 1) / 2
        i, j = (np.clip(np.asarray(q, float) / STEP + half, 0, SIZE - 1.001) for q in (x, z))
        a, b = i.astype(int), j.astype(int)
        i, j, g = i - a, j - b, self.grid / 100
        return (g[b, a] * (1 - i) + g[b, a + 1] * i) * (1 - j) + (g[b + 1, a] * (1 - i) + g[b + 1, a + 1] * i) * j

    def clear(self, x, z):
        """How far it is to the next thing one cannot drive through."""
        out = self.radius - np.hypot(x, z)
        for s in self.solids:
            out = np.minimum(out, s.gap(x, z))
        return out

    def _room(self, x, z):
        """clear(), quickly and roughly: the nearest of the points of the grid."""
        half = (SIZE - 1) / 2
        if not hasattr(self, "rooms"):
            gx, gz = np.meshgrid((np.arange(SIZE) - half) * STEP, (np.arange(SIZE) - half) * STEP)
            self.rooms = self.clear(gx, gz)
        i, j = (np.clip(np.round(np.asarray(q, float) / STEP + half), 0, SIZE - 1).astype(int) for q in (x, z))
        return self.rooms[j, i]

    # --- the places for the game ---

    def way(self, a, b, room=ROOM):
        """Can a kart drive straight from a to b?"""
        n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 0.25))
        t = np.linspace(0, 1, n)
        x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        return bool((self.clear(x, z) >= room).all() and (np.abs(np.diff(self.level(x, z))) < 0.17).all())

    def _spread(self, chosen, count, room, apart=(), far=0.0, seed=1, edge=0.0):
        """Fills up a list of places until there are so many, each as far as possible from all others."""
        g = np.arange(-self.radius, self.radius + 0.1, 1.0)
        x, z = (q.ravel() for q in np.meshgrid(g, g))
        keep = (self.clear(x, z) > room) & (np.hypot(x, z) < self.radius - edge)
        for px, pz in apart:
            keep &= np.hypot(x - px, z - pz) > far
        x, z = x[keep], z[keep]
        near = np.full(len(x), 1e3) + np.random.RandomState(seed).uniform(0, 0.5, len(x))
        near = np.minimum(near, 2.0 * (self.radius - np.hypot(x, z)))  # not all along the barrier
        for p in chosen:
            near = np.minimum(near, np.hypot(x - p[0], z - p[1]))
        while len(chosen) < count:
            k = int(near.argmax())
            chosen.append((float(x[k]), float(z[k])))
            near = np.minimum(near, np.hypot(x - x[k], z - z[k]))
        return chosen

    def places(self, first=22.5, prizes=(0, 2), rows=8):
        """Finds starts, presents, coins and the net of ways. prizes = the ramps with a present on top, over the others lies a row of coins."""
        self.heights()
        # the starts: near the barrier, looking to the middle as far as nothing is in the way
        for k in range(8):
            best = None
            for da in range(-14, 15, 2):
                for r in (40.0, 38.5, 37.0):
                    x, z = polar(first + 45 * k + da, r)
                    if self.clear(x, z) < 4.0 or np.ptp(self.level(x + A((0, 3, -3, 0, 0)), z + A((0, 0, 0, 3, -3)))) > 0.05:
                        continue
                    for off in range(-44, 45, 4):
                        yaw = math.atan2(-x, -z) + math.radians(off)
                        t = np.arange(1, 26, 0.5)
                        px, pz = x + t * math.sin(yaw), z + t * math.cos(yaw)
                        side = A((-1.6, 0, 1.6))[:, None]
                        bad = (self._room(px, pz) < 2.0) | (np.ptp(self.level(px + side * math.cos(yaw), pz - side * math.sin(yaw)), axis=0) > 0.5)
                        far = float(t[bad.argmax()]) if bad.any() else 26.0
                        score = min(far, 24) - 0.35 * abs(da) - 0.30 * abs(off) - 0.4 * (40 - r)
                        if best is None or score > best[0]:
                            best = (score, x, z, yaw)
            if best is None:
                raise ValueError("ERROR %s: no place for start %d" % (self.id, k))
            self.starts.append(best[1:])
        here = [(x, z) for x, z, _ in self.starts]
        tops = [(r[0], r[1]) for r in self.ramps]
        self.boxes = [tops[k] for k in prizes] + [(b[0], b[1]) for b in self.bridges]
        self._spread(self.boxes, 14, 4.0, here + tops, 7.0, 3, 6)
        # the coins: rows of five, over ramps and on bows round the middle
        lines = []
        for k, (x, z, yaw, _, half, _) in enumerate(self.ramps):
            if k not in prizes:
                lines.append([there(x, z, yaw, 0, 2.6 * (i - 2)) for i in range(5)])
        some = []
        for r in np.arange(13.0, 42, 1.5):
            for a in range(0, 360, 5):
                for lean in (0, 1.0, -1.0):
                    row = [polar(a + math.degrees((i - 2) * 2.4 / r), r + lean * (i - 2)) for i in range(5)]
                    x, z = A(row).T
                    if self._room(x, z).min() > 2.6 and np.ptp(self.level(x, z)) < 0.4 and min(math.hypot(p[0] - q[0], p[1] - q[1]) for p in row for q in self.boxes + here) > 3.5:
                        some.append(row)
        while len(lines) < rows:
            lines.append(max(some, key=lambda row: min(math.hypot(row[2][0] - q[2][0], row[2][1] - q[2][1]) for q in lines)))
        self.coins = [p for row in lines for p in row]
        # the ways
        self.nav = []
        for x, z, yaw, _, half, _ in self.ramps + self.bridges:
            self.nav += [there(x, z, yaw, 0, v) for v in (0, half + 2.0, -half - 2.0)]
        for x, z, yaw, _, half in self.passages:
            self.nav += [there(x, z, yaw, 0, v) for v in (0, half + 2.5, -half - 2.5)]
        self.nav += [polar(first + 30 * k, self.radius - 4.6) for k in range(12)]  # a round way along the barrier
        self._spread(self.nav, 42, 3.4, (), 0, 5, 4.5)
        pairs, home = [], list(range(len(self.nav)))
        some = sorted((math.hypot(a[0] - b[0], a[1] - b[1]), j, i) for i, a in enumerate(self.nav) for j, b in enumerate(self.nav[:i]))
        for d, j, i in some:
            a, b = self.nav[i], self.nav[j]
            m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            plain = not any(math.hypot(q[0] - m[0], q[1] - m[1]) < d * 0.34 for k, q in enumerate(self.nav) if k not in (i, j))
            if d < 34 and (plain or home[i] != home[j]) and self.way(a, b, ROOM + 0.1):  # the neighbours, and whatever joins two nets
                pairs.append((j, i))
                home = [home[i] if h == home[j] else h for h in home]
        for k in range(len(self.nav)):  # no blind ends
            for d, j, i in some:
                if sum(k in q for q in pairs) > 1 or d > 40:
                    break
                if k in (i, j) and (j, i) not in pairs and self.way(self.nav[i], self.nav[j], ROOM + 0.1):
                    pairs.append((j, i))
        self.links = sorted(pairs)

    # --- the check ---

    def check(self):
        wrong = []
        groups = {}
        for s in self.solids:
            groups.setdefault(s.group, []).append(s)
        names = list(groups)
        least = (1e3, "")
        for i, a in enumerate(names):
            x, z = (np.concatenate(q) for q in zip(*[s.edge() for s in groups[a]]))
            d = float((self.radius - np.hypot(x, z)).min())
            least = min(least, (d, a + " - barrier"))
            if d < FREE:
                wrong.append("%s is only %.1f m from the barrier" % (a, d))
            for b in names[:i]:
                d = min(float(s.gap(x, z).min()) for s in groups[b])
                least = min(least, (d, a + " - " + b))
                if d < FREE:
                    wrong.append("only %.1f m between %s and %s" % (d, a, b))
        for what, places_, room in (("start", self.starts, 3.0), ("present", self.boxes, 2.4), ("coin", self.coins, 1.6), ("waypoint", self.nav, ROOM)):
            for k, p in enumerate(places_):
                if self.clear(p[0], p[1]) < room:
                    wrong.append("%s %d at (%.1f, %.1f) touches something" % (what, k, p[0], p[1]))
        for k, (x, z, yaw) in enumerate(self.starts):
            t = np.arange(0, 12.1, 0.25)
            if self.clear(x + t * math.sin(yaw), z + t * math.cos(yaw)).min() < 1.6:
                wrong.append("start %d looks at an obstacle" % k)
            off = (yaw - math.atan2(-x, -z) + math.pi) % TAU - math.pi
            if abs(off) > math.radians(50):
                wrong.append("start %d does not look to the middle" % k)
        for i, j in self.links:
            if not self.way(self.nav[i], self.nav[j]):
                wrong.append("the way %d - %d touches something" % (i, j))
        seen, todo = {0}, [0]
        while todo:
            i = todo.pop()
            for a, b in self.links:
                for p, q in ((a, b), (b, a)):
                    if p == i and q not in seen:
                        seen.add(q)
                        todo.append(q)
        if len(seen) < len(self.nav):
            wrong.append("no way to waypoints %s" % [(k, self.nav[k]) for k in sorted(set(range(len(self.nav))) - seen)])
        # a kart (1.5 m to every side) reaches every free place, and the ground is never too steep
        half = (SIZE - 1) / 2
        gx, gz = np.meshgrid((np.arange(SIZE) - half) * STEP, (np.arange(SIZE) - half) * STEP)
        room = self.clear(gx, gz)
        g = self.grid / 100
        free = room > 1.5
        reach = np.zeros_like(free)
        j, i = np.argwhere(free)[0]
        reach[j, i] = True
        while True:
            more = reach.copy()
            more[1:] |= reach[:-1]
            more[:-1] |= reach[1:]
            more[:, 1:] |= reach[:, :-1]
            more[:, :-1] |= reach[:, 1:]
            more &= free
            if (more == reach).all():
                break
            reach = more
        if (free & ~reach).any():
            wrong.append("%d places cannot be reached" % (free & ~reach).sum())
        steep = np.zeros_like(g)
        steep[1:-1, 1:-1] = np.hypot(g[1:-1, 2:] - g[1:-1, :-2], g[2:, 1:-1] - g[:-2, 1:-1]) / (2 * STEP)
        angle = np.degrees(np.arctan(np.where(room > 0.8, steep, 0)))
        if angle.max() > STEEP:
            j, i = np.unravel_index(angle.argmax(), angle.shape)
            wrong.append("%.0f degrees steep at (%.1f, %.1f)" % (angle.max(), gx[j, i], gz[j, i]))
        for what, list_, wide in (("ramp", self.ramps, 7.0), ("bridge", self.bridges, 5.5), ("passage", self.passages, 7.9)):
            for p in list_:
                if p[3] * 2 < wide:
                    wrong.append("%s only %.1f m wide" % (what, p[3] * 2))
        low, most = self.radius, len([s for s in self.solids])
        print("model   check %s: %d solids, narrowest place %.1f m (%s), %.0f degrees, heights %.2f .. %.2f, %d ways between %d waypoints, %d coins" % (
            self.id, most, *least, angle.max(), g[np.hypot(gx, gz) < low].min(), g[np.hypot(gx, gz) < low].max(), len(self.links), len(self.nav), len(self.coins)))
        if wrong:
            raise ValueError("ERROR arena %s:\n  " % self.id + "\n  ".join("line " + w for w in wrong))

    def save(self, air):
        self.check()
        print("model   ", sorted(self.tally.items(), key=lambda q: -q[1]))
        for k, heap in enumerate(self.quarters):
            if heap.parts:
                node("Part%d" % k, heap)
        for k, heap in enumerate(self.lands):
            node("Ground%d" % k, heap)
        if self.shine.parts:
            node("Far", self.shine)
        total = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
        bpy.ops.export_scene.gltf(filepath=os.path.join(FOLDER, "arena_%s.glb" % self.id), export_format="GLB", export_yup=True, export_apply=False, export_animations=False)

        def tidy(rows, digits=2):
            return [[v if isinstance(v, str) else round(float(v), 3 if k in (2, 5) else digits) for k, v in enumerate(row)] for row in rows]
        data = {"radius": self.radius, **air, "starts": tidy(self.starts), "boxes": tidy(self.boxes), "coins": tidy(self.coins), "nav": tidy(self.nav), "links": self.links,
                "ramps": tidy(self.ramps), "bridges": tidy(self.bridges), "passages": tidy(self.passages), "solids": tidy([[s.kind] + list(s.n) for s in self.solids]),
                "step": STEP, "size": SIZE, "ground": self.grid.ravel().tolist()}
        every = {}
        if os.path.exists(FILE):
            with open(FILE) as f:
                every = json.load(f)
        every[self.id] = data
        with open(FILE, "w") as f:
            f.write("{\n" + ",\n".join('"%s": {\n%s\n}' % (k, ",\n".join('"%s": %s' % (a, json.dumps(b, separators=(",", ":"))) for a, b in every[k].items())) for k in ORDER if k in every) + "\n}\n")
        print("model kart/arena_%s: %d triangles, %d nodes" % (self.id, total, len(bpy.data.objects)))


# --- shapes the arenas share ---

def ring(r, count, wave=None):
    """A closed line round the middle; wave(angle) -> metres added."""
    return [((r + (wave(TAU * k / count) if wave else 0)) * math.sin(TAU * k / count), (r + (wave(TAU * k / count) if wave else 0)) * math.cos(TAU * k / count)) for k in range(count)]


def bow(r, a, b, step):
    """A piece of a circle: [(x, z, outward x, outward z)], angles in degrees."""
    n = max(1, round(math.radians(abs(b - a)) * r / step))
    out = []
    for k in range(n + 1):
        q = math.radians(a + (b - a) * k / n)
        out.append((r * math.sin(q), r * math.cos(q), math.sin(q), math.cos(q)))
    return out


def sweep(way, profile, colour, flat=False, ends=True, kind="paint_both", lift=lambda k: 0.0, shade=0.0):
    """A section [(out, y)] drawn along a way of bow(); the section runs from the foot of the inner side over the top to the foot outside.
    colour(k, j) -> colour of a point; flat: of the face between k, k + 1 and j, j + 1."""
    v, c, f = [], [], []
    m = len(profile)
    point = [[(x + nx * o, -(z + nz * o), y + lift(k)) for o, y in profile] for k, (x, z, nx, nz) in enumerate(way)]
    for k in range(len(way) - 1):
        for j in range(m - 1):
            if flat:
                b = len(v)
                v += [point[k][j], point[k + 1][j], point[k + 1][j + 1], point[k][j + 1]]
                c += [colour(k, j)] * 4
                f.append((b, b + 1, b + 2, b + 3))
            else:
                f.append((k * m + j, (k + 1) * m + j, (k + 1) * m + j + 1, k * m + j + 1))
    if not flat:
        v = [p for row in point for p in row]
        c = [colour(k, j) for k in range(len(way)) for j in range(m)]
    h = Heap().faces(v, f, A([lin(q) for q in c]), kind, flat=flat, shade=shade)
    if ends:
        for k, turn in ((0, 1), (len(way) - 1, 0)):
            q = tuple(range(m))
            h.faces(point[k], [q if not turn else q[::-1]], A([lin(colour(min(k, len(way) - 2) if flat else k, min(j, m - 2) if flat else j)) for j in range(m)]) * 0.9, kind, flat=True, shade=shade)
    return _outside(h, way)


def _outside(h, way):
    """Turns a sweep inside out if the way runs the other way round."""
    (x0, z0, nx, nz), (x1, z1, _, _) = way[0], way[1]
    if (x1 - x0) * nz - (z1 - z0) * nx > 0:
        return h
    for parts in h.parts.values():
        for i, (v, t, n, c) in enumerate(parts):
            parts[i] = (v, t[:, ::-1], -n[:, ::-1], c[:, ::-1])
    return h


def block(size, color, bevel=0.16, light=0.30, low=0.78, at=(0, 0, 0), turn=0.0, tilt=0.0, roll=0.0):
    """A plain toy block with soft pale edges, standing on (0, 0, 0). size = (x, deep, high)."""
    x, y, z = (s / 2 for s in size)
    b = min(bevel, x * 0.4, y * 0.4, z * 0.4)
    c = lin(color)
    pts = {}

    def p(sx, sy, sz, axis):
        return tuple(s * (h - (0 if a == axis else b)) for a, (s, h) in enumerate(((sx, x), (sy, y), (sz, z))))
    faces = []
    for axis in range(3):
        for s in (-1, 1):
            q = []
            for u, w in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                k = [u, w]
                k.insert(axis, s)
                q.append(p(*k, axis))
            faces.append((q, False))
    for a in range(3):
        o = [k for k in range(3) if k != a]
        for s0 in (-1, 1):
            for s1 in (-1, 1):
                q = []
                for e, ax in ((-1, o[0]), (1, o[0]), (1, o[1]), (-1, o[1])):
                    k = [0, 0, 0]
                    k[a], k[o[0]], k[o[1]] = e, s0, s1
                    q.append(p(*k, ax))
                faces.append((q, True))
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                faces.append(([p(sx, sy, sz, k) for k in range(3)], True))
    v, f, col = [], [], []
    for q, soft in faces:
        n = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))
        if np.dot(n, np.mean(q, 0)) < 0:
            q = q[::-1]
        f.append(tuple(range(len(v), len(v) + len(q))))
        for w in q:
            v.append((w[0], w[1], w[2] + z))
            t = c * (low + (1.02 - low) * (w[2] + z) / (2 * z))
            col.append(mix(t, "#ffffff", light) if soft else t)
    h = Heap().faces(v, f, A(col), "paint_both", flat=True, shade=0.25)
    return Heap().set(h, at, turn, tilt=tilt, roll=roll) if any(at) or turn or tilt or roll else h


def archway(size, hole, color, n=10, inner=None, at=(0, 0, 0), turn=0.0, light=0.25):
    """A block with a round gate through it, front -Y. size = (x, deep, high), hole = (wide, high) or a list of (middle, wide, high)."""
    wide, deep, high = size
    holes = [(0, *hole)] if isinstance(hole, tuple) else hole
    c, dark = lin(color), lin(inner or color) * 0.62
    xs = {-wide / 2, wide / 2}
    for m, w, h in holes:
        xs |= {m - w / 2 * math.cos(math.pi * k / n) for k in range(n + 1)}
    xs = sorted(xs)

    def low(x, left):
        """The lower edge right (or left) of x."""
        for m, w, h in holes:
            if m - w / 2 < x < m + w / 2 or (abs(x - m + w / 2) < 1e-6 and not left) or (abs(x - m - w / 2) < 1e-6 and left):
                r = math.sqrt(max(0.0, 1 - ((x - m) / (w / 2)) ** 2))
                straight = max(0.0, h - w / 2)
                return straight + (h - straight) * r
        return 0.0
    v, f, col = [], [], []

    def quad(pts, tones):
        f.append(tuple(range(len(v), len(v) + 4)))
        v.extend(pts)
        col.extend(tones)
    tone = lambda z: c * (0.78 + 0.24 * z / high)  # noqa: E731
    for a, b in zip(xs, xs[1:]):
        if b - a < 1e-6:
            continue
        p, q = low(a, False), low(b, True)
        quad([(a, -deep / 2, p), (b, -deep / 2, q), (b, -deep / 2, high), (a, -deep / 2, high)], [tone(p), tone(q), tone(high), tone(high)])
        quad([(b, deep / 2, q), (a, deep / 2, p), (a, deep / 2, high), (b, deep / 2, high)], [tone(q), tone(p), tone(high), tone(high)])
        if p > 0 or q > 0:
            quad([(a, deep / 2, p), (b, deep / 2, q), (b, -deep / 2, q), (a, -deep / 2, p)], [dark] * 4)
            for m, w, h in holes:
                for x, z in ((a, p), (b, q)):
                    if min(abs(x - m + w / 2), abs(x - m - w / 2)) < 1e-6 and z > 0:
                        s = 1 if x < m else -1
                        quad([(x, -s * deep / 2, 0), (x, s * deep / 2, 0), (x, s * deep / 2, z), (x, -s * deep / 2, z)], [dark] * 4)
    edge = mix(c, "#ffffff", light)
    quad([(-wide / 2, -deep / 2, high), (wide / 2, -deep / 2, high), (wide / 2, deep / 2, high), (-wide / 2, deep / 2, high)], [edge] * 4)
    for s in (-1, 1):
        quad([(s * wide / 2, -s * deep / 2, 0), (s * wide / 2, s * deep / 2, 0), (s * wide / 2, s * deep / 2, high), (s * wide / 2, -s * deep / 2, high)], [tone(0) * 0.9, tone(0) * 0.9, tone(high) * 0.95, tone(high) * 0.95])
    return Heap().set(Heap().faces(v, f, A(col), "paint_both", flat=True, shade=0.22), at, turn)


def pyramid(size, color, at=(0, 0, 0), turn=0.0, ridge=False):
    """A roof with four sides, or with ridge=True a wedge whose ridge runs from front to back. size = (x, deep, high)."""
    x, y, z = size[0] / 2, size[1] / 2, size[2]
    v = [(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0)] + ([(0, -y, z), (0, y, z)] if ridge else [(0, 0, z)])
    f = [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)] if ridge else [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]
    f.append((3, 2, 1, 0))
    c = lin(color)
    return Heap().set(Heap().faces(v, f, A([c * 0.84] * 4 + [mix(c, "#ffffff", 0.18)] * (len(v) - 4)), "paint_both", flat=True, shade=0.25), at, turn)


def sky(colour, radius=430.0, around=32, rows=(-0.12, 0.0, 0.05, 0.12, 0.22, 0.4, 0.75, 1.57)):
    """colour(angle, up in radians) -> colour."""
    v, c, f = [], [], []
    for e in rows:
        for k in range(around):
            a = TAU * k / around
            v.append((radius * math.sin(a) * math.cos(e), -radius * math.cos(a) * math.cos(e), radius * math.sin(e)))
            c.append(lin(colour(a, e)))
    for j in range(len(rows) - 1):
        for k in range(around):
            m = (k + 1) % around
            f.append((j * around + k, j * around + m, (j + 1) * around + m, (j + 1) * around + k))
    return Heap().faces(v, f, A(c), "glowfar")


def hills(far, high, colour, count=90, low=-6.0):
    """A row of hills far away: high(angle) -> metres, colour(angle, 0 foot .. 1 top)."""
    v, c, f = [], [], []
    for k in range(count):
        a = TAU * k / count
        h = high(a)
        for q in (0.0, 0.5, 1.0):
            v.append((far * math.sin(a), -far * math.cos(a), low + (h - low) * q))
            c.append(lin(colour(a, q)))
    for k in range(count):
        m = (k + 1) % count
        for j in range(2):
            f.append((k * 3 + j, m * 3 + j, m * 3 + j + 1, k * 3 + j + 1))
    return Heap().faces(v, f, A(c), "glowfar")


def main():
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else list(ORDER)
    for name in names:
        reset()
        importlib.import_module("kart_arena_" + name).build()


if __name__ == "__main__":
    main()
