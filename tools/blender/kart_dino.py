"""The dinosaur world of the kart racing -> assets/models/kart/world_dino.glb and .json (docs/references/kart_tracks.jpg, below on the left): a sandy road
between mossy stones, round a volcano, through the ribs of a giant and over a river. The animals and plants: kart_beasts.py, the road and the land:
kart_road.py. Usage: tools/blender/build.sh kart_dino.py"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kart_beasts as beasts  # noqa: E402
import kart_road as kit  # noqa: E402
from kart_soft import A, TAU, Heap, ball, lin, lump, mix, node, rope, smooth, tuft, wild  # noqa: E402
from shapes import reset  # noqa: E402

BRIDGE = (300, 322)             # the road runs over the river here
WATER = 0.7
VOLCANO = (-4.0, 6.0)         # in the middle; the other two are seen ahead of the long straights
VOLCANOES = [(-4.0, 6.0, 1.0, 0.0), (200.0, 6.0, 1.35, 0.1), (-196.0, -84.0, 1.2, -0.3)]  # x, z, size, turn
FALL = (27.0, -50.0)            # the waterfall and the way it looks
FALL_WAY = (0.86, -0.51)
RIVER = [(34, -54.5, 9), (46, -60, 13), (57, -72, 9.5), (62, -84, 8.5), (66, -98, 9), (78, -118, 13), (92, -150, 20), (100, -200, 26)]  # x, z, half as wide
SPINE = (341, 365)              # the ribs stand here
HIGH = 12.4


def river(x, z):
    """How far from the water: below zero in it."""
    best = 1e9
    for (ax, az, aw), (bx, bz, bw) in zip(RIVER, RIVER[1:]):
        dx, dz = bx - ax, bz - az
        t = min(1.0, max(0.0, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz)))
        best = min(best, math.hypot(x - ax - dx * t, z - az - dz * t) - aw - (bw - aw) * t)
    return best


def hills(x, z):
    return math.sin(x * 0.047 + 1.0) * math.cos(z * 0.053) + 0.6 * math.sin(x * 0.09 - z * 0.07 + 2.0)


def inner(track, x, z):
    return track.near(x, z)[1] < 0


def height(track):
    def f(x, z, gap, level):
        far = float(smooth(4, 40, gap))
        out = not inner(track, x, z)
        y = level * (1 - far) + far * ((2.5 + 0.09 * max(0, gap - 20)) if out else 1.2) + (0.35 + 1.3 * far) * hills(x, z) * float(smooth(1.0, 9, gap))
        if not out:  # the foot of the volcano
            r = math.hypot(x - VOLCANO[0], z - VOLCANO[1])
            y += 5.0 * float(smooth(46, 26, r)) if r < 46 else 0.0
        else:
            y += 0.0
        cliff = math.hypot(x - FALL[0] + FALL_WAY[0] * 8, z - FALL[1] + FALL_WAY[1] * 8)
        y += 5.0 * float(1 - smooth(5, 15, cliff))
        w = river(x, z)
        bank = float(smooth(-1.5, 7.0, w))
        return (WATER - 1.6) * (1 - bank) + y * bank
    return f


def grass(x, z, gap, y, n):
    c = mix("#7cc84a", "#4fa83c", 0.5 + 0.5 * math.sin(x * 0.21 + 1.3 * math.sin(z * 0.13)) * math.cos(z * 0.17))
    c = mix(c, "#a9dc5a", 0.55 * max(0.0, math.sin(x * 0.11 - z * 0.15)))
    c = mix(c, "#2f8a42", 0.55 * float(smooth(10, 40, gap)))
    c = mix(c, "#d9b56c", 0.75 * float(1 - smooth(0.3, 1.9 + 0.7 * math.sin(x * 0.9 + z), gap)))
    c = mix(c, "#e0c07c", 0.95 * float(1 - smooth(0.5, 3.0, river(x, z))))
    return c * (0.80 + 0.20 * n[1])


def ramp_paint(track):
    """The road; the ramps glow in a warm orange so that they are seen from afar."""
    def f(s, u, h):
        up = track.rise(s)
        return mix(sand(s, u, h), "#ff9a3d", 0.85 * float(smooth(0.0, 0.5, up))) if up > 0 else sand(s, u, h)
    return f


def sand(s, u, h):
    k = u / h
    rut = sum(math.exp(-((u - q - 0.7 * math.sin(s * 0.035 + p)) / 0.42) ** 2) for q, p in ((-3.0, 0.3), (-1.2, 0.0), (1.6, 0.8), (3.5, 0.5)))
    c = mix("#ecc98c", "#d9ab68", 0.38 * min(1, rut) + 0.10 * math.sin(s * 0.31 + u * 0.8))
    c = mix(c, "#f7deae", 0.35 * max(0, math.sin(s * 0.09 + u * 0.35)))
    return mix(c, "#c3904f", 0.6 * float(smooth(0.80, 1.0, abs(k))))


def mossy_barrier(world, long=2.6, out=0.06, skip=()):
    """Low walls of brown stones under thick cushions of moss."""
    track = world.track
    rnd = random.Random(8)
    for side in (-1, 1):
        n = round(track.n / long)
        for k in range(n):
            a, b = track.n * k / n, track.n * (k + 1) / n
            if any(f < b and a < t for f, t in skip):
                continue
            stone = mix("#b98654", "#94653f", rnd.random())
            moss = mix("#8fd043", "#6dbb3a", rnd.random())
            dark = mix(moss, "#3a8a34", 0.65)
            tall = 0.86 + 0.14 * rnd.random()
            v, c, f = [], [], []

            def at(s, q, y):
                x, yy, z = track.at(s, side * (track.half(s) + out + q), y)
                return x, -z, yy
            # the stone: front and back
            e = 0.05
            for i, s in enumerate((a + e, b - e)):
                v += [at(s, 0.03, -0.08), at(s, 0.03, tall * 0.66)]
                c += [stone * (0.5 + 0.1 * i), stone * (0.85 + 0.2 * i)]
            for s in (a + e, b - e):
                v += [at(s, 0.80, -0.35), at(s, 0.80, tall * 0.7)]
                c += [stone * 0.5, stone * 0.8]
            f += [(0, 2, 3, 1), (6, 4, 5, 7)]
            # the cushion
            j = len(v)
            for i in range(3):
                s = a + (b - a) * i / 2
                full = (0.80, 1.0, 0.80)[i]
                drip = 0.10 * math.sin(k * 3.1 + i * 2.3)
                v += [at(s, 0.06 - 0.09 * full, tall * (0.46 if i == 1 else 0.60) + drip), at(s, 0.06, tall * 0.92 * full), at(s, 0.55, tall * full * 1.04), at(s, 0.90, tall * 0.55)]
                c += [mix(dark, moss, 0.2), mix(moss, "#c8ec6a", 0.55 * full), moss, dark]
            for i in range(2):
                for q in range(3):
                    f.append((j + i * 4 + q, j + i * 4 + 4 + q, j + i * 4 + 5 + q, j + i * 4 + 1 + q))
            if side < 0:
                f = [q[::-1] for q in f]
            v2 = [at(q, d, y) for q in (a, b) for d, y in ((0.0, -0.05), (0.0, 0.55), (0.0, 0.55), (0.3, 0.92), (0.3, 0.92), (0.9, 0.3))]
            simple = Heap().faces(v2, [q if side > 0 else q[::-1] for q in ((0, 6, 7, 1), (2, 8, 9, 3), (4, 10, 11, 5))], [stone * 0.75] * 2 + [dark] + [moss] * 2 + [dark] + [stone * 0.8] * 2 + [dark] + [moss] * 2 + [dark])
            world.set(Heap().faces(v, f, A(c)), (0, 0, 0), s=(a + b) / 2, low=simple)


def bones(track, low=False):
    """All of the giant without its head. low: for the distance."""
    a, b = SPINE

    def P(s, u, up):
        """Blender axes, up over the road."""
        x, y, z = track.at(s, u, up)
        return x, -z, y
    heap = Heap()
    n = 8
    for k in range(n):
        s = a + (b - a) * k / (n - 1)
        swell = 0.90 + 0.10 * math.sin(math.pi * (k + 0.5) / n)
        for side in (-1, 1):
            wide = track.half(s) + 2.1
            pts = [P(s - 0.8, side * wide, -0.8), P(s - 0.5, side * (wide + 1.1), 3.2), P(s - 0.1, side * (wide + 0.6) * swell, 7.4 * swell), P(s + 0.1, side * wide * 0.62, 10.9 * swell), P(s, side * 0.6, HIGH * (0.75 + 0.25 * swell) - 0.2)]
            heap.pieces(rope(pts, [0.30, 0.42, 0.50, 0.46, 0.40], beasts.BONE, *((6, 4) if low else (9, 5)), (*[q - r for q, r in zip(P(s + 1, 0, 0), P(s, 0, 0))],)))
    # the back, the neck down to the head on the right, the tail down to the left
    top = HIGH + 0.1
    line = [(a - 10.0, 12.6, 5.9), (a - 7.6, 10.8, 8.4), (a - 5.6, 7.6, 10.6), (a - 3.4, 3.4, 12.0)] + [(a - 1 + (b - a + 2) * k / 8, 0, top + 0.35 * math.sin(math.pi * k / 8)) for k in range(9)] + \
           [(b + 5, -2.4, 11.4), (b + 9, -6.6, 9.4), (b + 12, -10.8, 6.6), (b + 15, -13.6, 3.6), (b + 19, -15.6, 1.3), (b + 24, -17.4, 0.7), (b + 29, -20, 1.5)]
    pts = A([P(*q) for q in line])
    from kart_soft import curve
    way = curve(pts, 400)
    gone = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(way, axis=0), axis=1))])
    where = 0.9
    whole = gone[-1]
    while where < whole:
        t = where / whole
        i = int(np.searchsorted(gone, where))
        d = way[min(i + 3, 399)] - way[max(i - 3, 0)]
        r = 0.78 * float(np.interp(t, [0, 0.12, 0.25, 0.55, 0.72, 1.0], [0.75, 0.85, 1.0, 1.05, 0.72, 0.16]))
        thorn = r * float(np.interp(t, [0, 0.15, 0.3, 0.5, 0.7, 0.9], [0.4, 0.8, 1.7, 1.8, 1.0, 0.0]))
        yaw = math.atan2(d[1], d[0]) + math.pi / 2 + math.pi
        pitch = math.atan2(d[2], math.hypot(d[0], d[1]))
        heap.set(beasts.vertebra(r, thorn if thorn > 0.15 else 0, 6), (way[i][0], way[i][2], -way[i][1]), yaw + math.pi, tilt=pitch)
        where += r * 2.0
    # arms and legs beside the road
    for s, side, knee in ((a - 2.5, 1, 5.0), (a - 2.5, -1, 5.0), (b + 2.5, 1, 5.6), (b + 2.5, -1, 5.6)):
        w = track.half(s) + 3.4
        heap.set(beasts.bone(P(s, side * (w - 1.0), 9.2), P(s - 1.2, side * (w + 0.7), knee), 0.55))
        heap.set(beasts.bone(P(s - 1.2, side * (w + 0.7), knee), P(s + 0.2, side * w, 0.5), 0.45))
        for k in (-1, 0, 1) if not low else ():
            heap.pieces(rope([P(s, side * w, 0.3), P(s - 2.0, side * w + k * 0.8, 0.15)], [0.26, 0.3], beasts.BONE, 3, 5))
    return heap


def skeleton(world):
    track = world.track
    a, b = SPINE
    world.set(bones(track), (0, 0, 0), s=(a + b) / 2, low=beasts.far(bones, track, True))
    x, y, z = track.at(a - 10.2, 12.9)
    way_ = track.way(a - 10)
    world.set(beasts.skull(), (x, y + 2.7, z), math.atan2(-way_[0], -way_[1]) - 0.32, 3.7, s=(a + b) / 2, tilt=0.10, low=beasts.far(beasts.skull))
    return [(*track.beside(a - 10, 1, 7), 8), (*track.beside((a + b) / 2, 1, 4), 5), (*track.beside((a + b) / 2, -1, 4), 5), (*track.beside(a, -1, 4), 5), (*track.beside(b, 1, 4), 5), (*track.beside(b + 16, -1, 8), 8), (*track.beside(b + 24, -1, 9), 6)]


def volcano():
    """The mountain with its glowing top and streams of lava, foot at y = 0."""
    rnd = random.Random(4)
    waves = [(5, 0.3, 1.0), (9, 1.8, 0.55), (13, 4.0, 0.35)]
    prof = [(40, 0), (31, 5), (24, 12), (18.5, 20), (14, 29), (10.5, 38), (8.0, 46), (7.0, 49.5), (5.6, 48.5), (4.5, 45.5)]
    around = 32

    def wob(a, k):
        return 1 + 0.075 * sum(w * math.sin(m * a + p + k * 0.12) for m, p, w in waves) * (1.0 if k < 6 else 0.6)

    v, c, f = [], [], []
    for k, (r, z) in enumerate(prof):
        for i in range(around):
            a = TAU * i / around
            q = r * wob(a, k)
            v.append((q * math.cos(a), q * math.sin(a), z + (1.6 * math.sin(5 * a + 1) if 5 < k < 8 else 0)))
            ridge = wob(a, k) - 1
            col = mix("#8a6f6a", "#a98a7c", 0.5 + ridge * 6)
            col = mix(col, "#5fa646", 0.9 * float(1 - smooth(3, 17 + 5 * math.sin(a * 5), z)))
            col = mix(col, "#6b4a4c", float(smooth(33, 46, z)) * 0.8)
            col = mix(col, "#ff7a3a", 0.75 * float(smooth(44, 50, z)))
            c.append(col)
    for k in range(len(prof) - 1):
        for i in range(around):
            j = (i + 1) % around
            f.append((k * around + i, k * around + j, (k + 1) * around + j, (k + 1) * around + i))
    h = Heap().faces(v, f, A(c), "paint_both", shade=0.35)
    # lava: the lake on top and streams that run down in the valleys
    lake = [(0, 0, 47.6)] + [(5.4 * math.cos(TAU * i / 16), 5.4 * math.sin(TAU * i / 16), 46.8) for i in range(16)]
    h.faces(lake, [(0, 1 + i, 1 + (i + 1) % 16) for i in range(16)], ["#fff3a0"] + ["#ffae34"] * 16, "glow")

    def on(a, z):
        ks = [q[1] for q in prof[:8]]
        r = float(np.interp(z, ks, [q[0] * wob(a, k) for k, q in enumerate(prof[:8])]))
        return r
    for n, (a0, low, w) in enumerate(((0.25, 17, 1.5), (1.25, 26, 1.1), (2.1, 14, 1.6), (3.15, 24, 1.2), (4.0, 15, 1.5), (4.75, 28, 1.0), (5.5, 20, 1.4))):
        v, c, f = [], [], []
        rows = 11
        for i in range(rows):
            t = i / (rows - 1)
            z = 50.2 - (50.2 - low) * t
            a = a0 + 0.16 * math.sin(t * 6 + n * 2) * t
            r = on(a, min(z, 49.4)) + 0.45
            half = 1.5 * w * (1.0 + 0.4 * math.sin(t * 9 + n)) * (1.0 if i < rows - 1 else 0.35)
            for q in (-1, -0.45, 0.45, 1):
                b = a + q * half / max(r, 1)
                bulge = 0.35 if abs(q) < 0.9 else -0.45
                rr = on(b, min(z, 49.4)) + bulge + 0.2
                v.append((rr * math.cos(b), rr * math.sin(b), z + (0.3 if abs(q) < 0.9 else 0)))
                c.append(mix("#ffd84a" if abs(q) < 0.9 else "#ff6a22", "#f2451c", t * 0.55))
            if i:
                f += [((i - 1) * 4 + q, (i - 1) * 4 + q + 1, i * 4 + q + 1, i * 4 + q) for q in range(3)]
        h.faces(v, f, A(c), "glow_both")
    return h


def smoke():
    h = Heap()
    for k, (x, y, z, r) in enumerate(((0, 0, 3, 4.2), (2.5, 1, 7.5, 5.0), (-2.2, -1, 8.5, 4.2), (6.5, 0, 12.5, 6.2), (1.5, 1.5, 13.5, 5.0), (12, -1, 17, 6.8), (6.5, 1, 19, 5.4), (19, 0, 20.5, 6.0), (14, 1, 23, 5.0), (26, 0, 23, 4.6))):
        b = ball((x, y, z), (r, r, r * 0.88), "#f3dfe0", None, 8, 4)
        k2 = smooth(-6, 14, b.v[:, 2])[:, None]
        b.shade = np.ones_like(b.v)
        b.soft = [((0.75 * (1 - k2)) * (0.5 - 0.5 * b.n[:, 2:]) + 0.35 * (1 - k2), lin("#ff9a5a")), (0.45 * k2 * (0.5 - 0.5 * b.n[:, 2:]), lin("#b8a0b8"))]
        h.pieces(b, kind="glowfar")
    return h


def waterfall(world):
    """The cliff with the fall; returns the clear places."""
    fx, fz = FALL
    wx, wz = FALL_WAY
    turn = math.atan2(wx, wz)
    h = Heap()
    rnd = random.Random(2)
    for k, (x, y, z, sx, sy, sz) in enumerate(((-8.5, 2, 0, 5.2, 4.5, 13), (8.6, 2, 0, 5.4, 4.6, 14.5), (0, 6.0, 0, 8.5, 5.5, 16.5), (-13.0, 6.5, 0, 4.0, 4.0, 8), (13.0, 6.5, 0, 4.0, 4.0, 9), (-6.4, -1.5, 0, 2.2, 2.4, 6), (6.4, -1.5, 0, 2.3, 2.3, 5), (-9.5, -4, 0, 2.4, 2.2, 2.6), (9.8, -4, 0, 2.6, 2.2, 3.0))):
        rock = lump((sx, sy, sz), "#a8917f", "#6f5d58", 30 + k, 10, 6, 0.13, low=-0.2)
        rock.paint(lambda v, n, c: np.where(n[:, 2:] > 0.60, mix("#7cc84a", "#5fae40", 0.5 + 0.5 * np.sin(v[:, 0] * 3)), c))
        h.set(rock, (x, z, -y))
    # the falling water: a bent sheet with streaks
    v, c, f = [], [], []
    cols, prof = 12, [(4.0, 11.9), (1.0, 11.8), (-0.6, 11.0), (-1.2, 8.5), (-1.5, 5.0), (-1.9, 1.5), (-2.2, -0.3)]
    for k, (y, z) in enumerate(prof):
        for i in range(cols + 1):
            q = i / cols * 2 - 1
            v.append((q * (3.6 + 0.12 * k), y - 0.35 * math.cos(i * 2.6), z))
            c.append(mix("#7fd8e8", "#f4ffff", 0.35 + 0.65 * (i % 2) * (0.5 + 0.08 * k) + (0.4 if k == 6 else 0)))
    for k in range(len(prof) - 1):
        for i in range(cols):
            a = k * (cols + 1) + i
            f.append((a, a + cols + 1, a + cols + 2, a + 1))
    h.faces(v, f, A(c), "glow_both")
    for k in range(9):
        b = ball(((k - 4) * 0.95, -2.8 - 0.5 * (k % 2), 0.1), (0.9, 0.8, 0.7 + 0.25 * (k % 3)), "#f2ffff", None, 7, 5)
        b.shade = 0.88 + 0.12 * np.clip(b.n[:, 2:], 0, 1) * np.ones(3)
        h.pieces(b, kind="glow")
    world.set(h, (fx, WATER, fz), turn, 1.0)
    return [(fx - wx * 2, fz - wz * 2, 17)]


def water(world):
    """The river: one flat net a bit wider than its bed."""
    v, c, f = [], [], []
    pts = []
    for (ax, az, aw), (bx, bz, bw) in zip(RIVER, RIVER[1:]):
        m = 5
        pts += [(ax + (bx - ax) * i / m, az + (bz - az) * i / m, aw + (bw - aw) * i / m) for i in range(m)]
    pts = [(RIVER[0][0] - 7, RIVER[0][1] - 3, 9)] + pts + [RIVER[-1]]
    for i, (x, z, w) in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        dx, dz = b[0] - a[0], b[1] - a[1]
        k = math.hypot(dx, dz)
        for q in (-1.25, -0.85, 0, 0.85, 1.25):
            v.append((x - dz / k * w * q, WATER, z + dx / k * w * q))
            c.append("#8fe6dc" if abs(q) > 1 else "#5fd0d8" if abs(q) > 0.5 else "#3fb4cc")
        if i:
            f += [((i - 1) * 5 + j, (i - 1) * 5 + j + 1, i * 5 + j + 1, i * 5 + j) for j in range(4)]
    world.moving("Sea", [kit.upward(kit.raw(v, f, c, "ice"))], (62, WATER, -84))


def bridge(world):
    """Stone arches below the deck, on both sides."""
    track = world.track
    a, b = BRIDGE
    h = Heap()
    n = 22
    for side in (-1, 1):
        v, c, f = [], [], []
        for i in range(n + 1):
            s = a - 2 + (b - a + 4) * i / n
            x, y, z = track.at(s, side * (track.half(s) + 0.95))
            t = (s - a) / (b - a)
            arch = abs(math.sin(math.pi * 2 * t)) ** 0.5 if 0 < t < 1 else 0
            low = -0.6 + (y - 1.5 + 0.6) * arch
            for q in (y + 0.05, y - 0.75, low):
                v.append((x, -z, q))
            stone = mix("#c9a77c", "#a98258", (i % 2) * 0.8)
            c += [stone * 1.05, stone, stone * 0.7]
        for i in range(n):
            for j in range(2):
                q = (i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3)
                f.append(q)
        h.faces(v, f, A(c), "paint_both", flat=True)
    # its floor, seen from the banks
    v = []
    for i in range(n + 1):
        s = a - 2 + (b - a + 4) * i / n
        for side in (-1, 1):
            x, y, z = track.at(s, side * (track.half(s) + 0.95), -0.7)
            v.append((x, -z, y))
    h.faces(v, [(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2) for i in range(n)], ["#7a5f48"] * len(v), "paint_both")
    for k in (0.0, 0.5, 1.0):
        s = a + (b - a) * k
        for side in (-1, 1):
            x, y, z = track.at(s, side * (track.half(s) + 1.3))
            h.set(lump((1.0, 1.0, y - WATER + 1.2 if k != 0.5 else 2.6), "#b99368", "#7a5f48", 5, 7, 4, 0.08), (x, WATER - 0.8, z))
    world.set(h, (0, 0, 0), s=(a + b) / 2)


CROWNS = (("#5cb846", "#1d6b3a"), ("#45a34a", "#17603c"), ("#7cc850", "#2c7f3c"))
GREENS = (("#6cc446", "#23793a"), ("#4fb04a", "#1a6640"), ("#93d452", "#3a8f3a"))


def spread(world, clear):
    track = world.track
    ground = height(track)
    rnd = random.Random(12)

    def level(x, z):
        gap, _, lv = (q[0] for q in track.gaps([(x, z)]))
        return ground(x, z, max(gap - kit.EDGE, 0), lv)

    def dry(x, z, r=1.0):
        return river(x, z) > r and all(math.hypot(x - a, z - b) > 34 * q for a, b, q, _ in VOLCANOES)
    palms = [beasts.palm(k, 9.5 + k % 3, 8 - k % 2) for k in range(4)]
    small = [beasts.palm(k + 10, 9.0, 7, 3, True) for k in range(3)]
    ferns = [beasts.fern(k, 1.7) for k in range(3)] + [beasts.fern(9, 1.6, 7, 5, "#1f7a4a", "#5fd07a")]
    broads = [beasts.broad(k, 2.0) for k in range(2)]
    bushes = [beasts.bush(k, col, dark) for k, (col, dark) in enumerate(GREENS)]
    woods = [lump((1, 1, 0.95), col, dark, 60 + k, 6, 3, 0.12) for k, (col, dark) in enumerate(CROWNS)]
    crown = [lump((1, 1, 0.95), col, dark, 60 + k, 8, 4, 0.16) for k, (col, dark) in enumerate(CROWNS)]
    taken = list(clear)

    def scatter(what, count, near, far, size, seed, sides=(-1, 1), apart=1.2, sink=0.05, low=False):
        for x, z, r in kit.places(world, count, near, far, size, seed, sides, clear=taken, apart=apart):
            if not dry(x, z, 1.0 + r):
                continue
            which = rnd.randrange(len(what))
            world.set(what[which], (x, level(x, z) - sink, z), rnd.uniform(0, TAU), r if what is not palms and what is not small else rnd.uniform(0.85, 1.12), tint=(rnd.uniform(0.9, 1.08), rnd.uniform(0.92, 1.05), rnd.uniform(0.85, 1.1)), low=low and low[which % len(low)])
            taken.append((x, z, r * 0.7))
    scatter(palms, 27, 3.6, 8.0, (1.9, 2.2), 21, (-1, 1, 1), 3.2, low=[beasts.palm(k, 9.5 + k % 3, 6, 3, True) for k in range(4)])
    scatter(small, 40, 14, 34, (2.2, 2.6), 22, apart=1.7, low=[beasts.palm(k + 10, 9.0, 5, 2, True) for k in range(3)])
    scatter(ferns, 46, 2.2, 6.0, (1.0, 1.5), 23, apart=1.8)
    scatter(broads, 22, 2.4, 7.0, (0.9, 1.3), 24, apart=1.8)
    scatter(bushes, 40, 5.5, 15.0, (1.2, 2.4), 25, (-1, 1, 1), 1.4, low=[lump((1.7, 0.95, 1), col, dark, 3, 6, 3) for col, dark in GREENS])
    scatter(crown, 74, 20, 52, (5.0, 9.0), 26, (1,), 0.75, 0.6, low=woods)
    scatter(crown, 20, 16, 26, (3.0, 4.2), 27, (-1,), 1.0, 0.6, low=woods)
    scatter([beasts.rock(k) for k in range(4)], 26, 2.2, 9.0, (0.8, 1.5), 28, apart=2.0)
    blossoms = [beasts.flower(1, "#ff8fc0"), beasts.flower(2, "#ffd84a"), beasts.flower(3, "#ffffff"), beasts.flower(4, "#c79bff")]
    blades = [tuft(6, 0.95, "#3f9a3c", "#9fe052", 50 + k, 0.09) for k in range(3)]
    scatter([beasts.mushroom(1), beasts.mushroom(2, "#f58a3c")], 16, 1.8, 4.5, (1.0, 1.9), 29, apart=1.5)
    scatter(blossoms, 80, 1.5, 5.5, (0.9, 1.4), 30, apart=1.0)
    scatter(blades, 260, 1.35, 6.0, (0.8, 1.5), 31, apart=0.6)
    return level


def animals(world):
    """The big ones; returns the clear places."""
    track = world.track
    ground = height(track)
    clear = []

    def spot(s, side, out, r):
        x, z = track.beside(s, side, out)
        gap, _, lv = (q[0] for q in track.gaps([(x, z)]))
        clear.append((x, z, r))
        return (x, ground(x, z, max(gap - kit.EDGE, 0), lv) - 0.05, z), track.yaw(s, side)
    # long necks: the neck is its own node and sways
    nx, ny, nz = beasts.NECK
    colors = {"green": ("#6cc24a", "#e9e79a", "#3f9638"), "teal": ("#4fbcae", "#f6e9b0", "#2f8f8c")}
    necks = {k: beasts.long_neck(*c) for k, c in colors.items()}
    simple = {k: beasts.far(beasts.long_neck, *c)[0] for k, c in colors.items()}
    for k, (kind, s, side, out, more, size) in enumerate((("green", 58, -1, 10.5, 0.55, 5.0), ("teal", 497, 1, 11.0, -0.5, 5.0), ("teal", 176, 1, 10.0, -0.6, 3.6))):
        at, turn = spot(s, side, out, 8.0)
        turn += more
        world.set(necks[kind][0], at, turn, size, low=simple[kind])
        root = (at[0] + size * (nx * math.cos(turn) - ny * math.sin(turn)), at[1] + size * nz, at[2] - size * (nx * math.sin(turn) + ny * math.cos(turn)))
        if k == 2:  # the far one stands still: one draw call less
            world.set(necks[kind][1], root, turn, size, low=beasts.far(beasts.long_neck, *colors[kind])[1])
            continue
        node("SwayNeck%d" % (k + 1), Heap().set(necks[kind][1], size=size), root, None, turn)
    st, tr, st2, tr2 = ((make(*c), beasts.far(make, *c)) for make, c in ((beasts.stego, ()), (beasts.trike, ()), (beasts.stego, ("#f08a6a", "#ffe6c0", "#f7c948")), (beasts.trike, ("#b48be6", "#f4e6ff", "#ffb03c"))))
    for kind, s, side, out, more, size in ((st, 100, 1, 6.5, -0.6, 3.0), (tr, 205, 1, 6.0, -0.5, 2.7), (st2, 258, 1, 6.5, -0.4, 3.2), (tr2, 432, 1, 6.0, -0.7, 2.8), (st, 566, -1, 6.0, 0.7, 2.8), (st2, 672, 1, 6.0, -0.7, 2.6), (tr2, 26, 1, 6.5, -0.7, 2.8)):
        at, turn = spot(s, side, out, size * 1.35)
        world.set(kind[0], at, turn + more, size, low=kind[1])
    shells = (("#f6f0e4", ["#9a7be0", "#5cc4c8", "#8fb0ee"], 2), ("#fff1cf", ["#f07a4a", "#f5a45a"], 1), ("#d8f3ff", ["#f58fc0", "#ffcf4a"], 3))
    eggs = [(beasts.egg(*q), beasts.far(beasts.egg, *q)) for q in shells] + [(beasts.baby(), beasts.far(beasts.baby))]
    for s, side, out, size, kind in ((14, -1, 5.2, 4.6, 1), (19, -1, 4.6, 3.2, 0), (128, 1, 6.0, 5.6, 0), (134, 1, 5.0, 4.0, 2), (122, 1, 4.6, 3.6, 3), (285, 1, 6.0, 5.2, 1), (291, 1, 4.6, 3.6, 0), (408, -1, 5.0, 4.6, 2), (414, -1, 4.6, 3.4, 3), (464, 1, 5.0, 5.0, 0),
                                     (606, 1, 5.6, 5.4, 1), (612, 1, 5.0, 4.0, 3), (619, 1, 5.2, 4.6, 2), (690, -1, 5.0, 3.8, 3)):
        at, turn = spot(s, side, out, size * 0.55)
        world.set(eggs[kind][0], (at[0], at[1] - 0.12 * size * (kind != 3), at[2]), turn + 0.3 * math.sin(s), size, roll=0.10 * math.sin(s * 3) if kind != 3 else 0, low=eggs[kind][1])
    return clear


def flyers(world):
    """Two of them circle; the wings beat (Sway)."""
    body, right, left = beasts.flyer()
    whole = Heap().set(body)
    whole.set(right, (0.12, 0, 0), roll=-0.28)
    whole.set(left, (-0.12, 0, 0), roll=0.28)
    node("DriveFlyer0", Heap().set(whole, size=3.2), (40, 24, 60))
    return {"Flyer": {"points": [[70, 21, 62], [30, 19, 72], [-30, 22, 66], [-62, 25, 40], [-66, 24, -10], [-50, 20, -44], [0, 20, -52], [50, 23, -50], [84, 25, -20], [88, 23, 30]], "speed": 11.0}}


def sky(a, up):
    c = mix("#fff0b8", "#bfe8ee", float(smooth(0.02, 0.22, up)))
    c = mix(c, "#5cbcec", float(smooth(0.16, 0.75, up)))
    return c


def clouds(world):
    rnd = random.Random(6)
    h = Heap()
    for k in range(11):
        a = TAU * k / 11 + rnd.uniform(-0.2, 0.2)
        r, y, big = 360, rnd.uniform(62, 120), rnd.uniform(0.8, 1.4)
        for x, z, q in ((0, 0, 11), (13, -2, 8), (-13, -2.5, 7.5), (5, 5, 8), (22, -4, 5)):
            b = ball((0, 0, 0), (q * big * 1.25, 3, q * big * 0.8), "#ffffff", None, 8, 4)
            b.v[:, 2] = np.maximum(b.v[:, 2], -q * big * 0.25)
            t = np.clip(0.5 + 0.5 * b.v[:, 2] / (q * big), 0, 1)
            b.shade, b.soft = np.ones_like(b.v), [((1 - t)[:, None] * 0.9, lin("#ffcfae"))]
            h.set(Heap().pieces(b, kind="glowfar"), ((r * math.sin(a) + x * big * math.cos(a)), y + z * big, r * math.cos(a) - x * big * math.sin(a)), a + math.pi)
    return h


def main():
    reset()
    track = kit.Track("dino")
    world = wild(track, pieces=8, floors=3)
    clear = [(*track.beside((BRIDGE[0] + BRIDGE[1]) / 2, side, 4), 9) for side in (-1, 1)]
    clear += skeleton(world)
    clear += waterfall(world)
    clear += animals(world)
    kit.road(world, ramp_paint(track), marks=[], columns=7, step=3.0, shoulder="#8a6a40", checks=("#fff6e0", "#5a4636"), sides=("#e8603c", "#ffc83c", "#6cc446"), lip="#fff2c0", arrows="#fff2c0")
    mossy_barrier(world)
    bridge(world)
    water(world)
    kit.land(world, height(track), grass, (-265, 275, -220, 220), spacing=lambda x, z, gap: min(26.0, max(4.0, 2.4 + 0.42 * gap)), step=3.5)
    spread(world, clear)
    mountain = volcano()
    puffs, rocks, fire = smoke(), Heap(), Heap()
    for x, z, size, turn in VOLCANOES:
        one = Heap().set(mountain, (x, 3.0, z), turn, size)
        fire.parts.setdefault("glow", []).extend(one.parts.pop("glow") + one.parts.pop("glow_both"))
        rocks.set(one)
    node("Volcano", rocks)
    world.shine.set(fire)
    node("BobSmoke", Heap().set(puffs, (0, 0, 0)).set(puffs, (VOLCANOES[1][0] - VOLCANO[0], 17, VOLCANOES[1][1] - VOLCANO[1]), 2.0, 1.35).set(puffs, (VOLCANOES[2][0] - VOLCANO[0], 10, VOLCANOES[2][1] - VOLCANO[1]), 0.4, 1.2),
         (VOLCANO[0], 51, VOLCANO[1]))
    paths = flyers(world)
    far = kit.dome(sky, 430.0, 32, rows=(-0.12, 0.0, 0.05, 0.12, 0.22, 0.4, 0.75, 1.57))
    world.far = [far, kit.ridge(375, lambda a: 46 + 16 * math.sin(a * 5) + 10 * math.sin(a * 11 + 2), lambda a, v: mix("#a8dcd0", "#9fc4dc", v), 1, count_=72),
                   kit.ridge(310, lambda a: 24 + 9 * math.sin(a * 7 + 1) + 5 * math.sin(a * 17), lambda a, v: mix("#7cc88c", "#86cfa8", v), 2, count_=80)]
    world.distance(clouds(world))
    world.save({"sky": {"top": "#5cbcec", "horizon": "#fff0b8", "ground": "#8fcf7a"}, "sun": {"color": "#fff0d0", "energy": 0.78, "yaw": 0.7, "pitch": -0.9},
                "ambient": {"color": "#dcecf0", "energy": 0.62}, "fog": {"color": "#d8efd8", "density": 0.35, "begin": 60, "end": 420}, "dust": "#e8c890", "paths": paths})


if __name__ == "__main__":
    main()
