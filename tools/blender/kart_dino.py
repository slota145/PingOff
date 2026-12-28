"""The dinosaur world of the kart racing -> assets/models/kart/world_dino.glb and .json (docs/references/kart_tracks.jpg, below on the left): a sandy road
between mossy stones, round a volcano, through the ribs of a giant and over a river; the shortcut is a tunnel with glowing lava in its walls. The animals and plants: kart_beasts.py, what the three
worlds of the valley share: kart_valley.py, the road and the land: kart_road.py. Usage: tools/blender/build.sh kart_dino.py"""
import math
import os
import random
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kart_beasts as beasts  # noqa: E402
import kart_road as kit  # noqa: E402
import kart_valley as valley  # noqa: E402
from kart_soft import A, TAU, Heap, ball, curve, empty, lin, lump, mix, node, rope, smooth  # noqa: E402
from shapes import reset  # noqa: E402

BRIDGE = (300, 322)             # the road runs over the river here
WATER = 0.7
VOLCANO = (-4.0, 6.0)         # in the middle; the other two are seen ahead of the long straights
VOLCANOES = [(-4.0, 6.0, 1.0, 0.0), (200.0, 6.0, 1.35, 0.1), (-196.0, -84.0, 1.2, -0.3)]  # x, z, size, turn
FALL = (27.0, -50.0)            # the waterfall and the way it looks
FALL_WAY = (0.86, -0.51)
STANDS = [(6, 1), (20, 1), (686, 1), (674, -1)]
RIVER = [(34, -54.5, 9), (46, -60, 13), (57, -72, 9.5), (62, -84, 8.5), (66, -98, 9), (78, -118, 13), (92, -150, 20), (100, -200, 26)]  # x, z, half as wide
TUNNEL = (48, 105)              # metres of the shortcut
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


def dark_path(s, u, h):
    """The shortcut: black stone of the volcano with a warm glow at its edges."""
    stone = mix("#a5745c", "#8a5a4e", 0.5 + 0.5 * math.sin(s * 0.9 + 2 * math.sin(u * 1.1)))
    return mix(stone, "#ffab4a", 0.75 * float(smooth(0.62, 1.0, abs(u / h))))


def tunnel(world):
    """The foothill of the volcano over the shortcut, hollow, with lava behind glass in its walls. Returns the clear places."""
    track, c = world.track, world.track.cut
    a, b = TUNNEL
    w = c.half(0) + 0.15
    rnd = random.Random(9)
    inside = [(-w, -0.3), (-w - 0.55, 1.6), (-w - 0.45, 3.6), (-w + 0.2, 5.3), (-2.8, 6.7), (0, 7.2), (2.8, 6.7), (w - 0.2, 5.3), (w + 0.45, 3.6), (w + 0.55, 1.6), (w, -0.3)]

    def room(s):
        """How far the rocks may reach towards the main road."""
        x, _, z = c.at(s)
        return float((np.hypot(track.xz[:, 0] - x, track.xz[:, 1] - z) - track.half_).min()) - 1.9
    bumps = {}

    def bump(i, j, much):
        return bumps.setdefault((round(i * 2), j), rnd.uniform(-1, 1)) * much

    def outside(s):
        r = max(w + 1.3, min(room(s), 15.0))
        t = float(np.sin(math.pi * (s - a) / (b - a)))
        top = 9.2 + 3.6 * t
        left = 13 + 9 * t
        rows = [(-left, -3.0), (-left * 0.82, 1.6), (-left * 0.62, 5.0), (-left * 0.40, 8.0), (-3.4, top), (0.6, top + 0.8), (max(3.0, r * 0.45), top - 0.6), (max(w + 0.5, r * 0.80), 6.6), (max(w + 0.9, r * 0.92), 3.4), (max(w + 1.1, r * 0.98), 1.0), (r + 0.3, -2.0)]
        return [(u + bump(s, j, 0.5 if 0 < j < 7 else 0.2), up + bump(s, j + 20, 0.9 if 0 < j < 7 else 0.2)) for j, (u, up) in enumerate(rows)]

    def rock(i, j, up):
        if j in (2, 6) and i % 4 != 1 or j == 7 and i % 3 == 0:  # moss hangs down from the top
            return mix("#7cc84a", "#4f9e3c", 0.5 + 0.5 * math.sin(i * 1.7 + j))
        return mix(("#d2aa90", "#b98a74", "#c79c84")[(i + j) % 3], "#96705f", 0.3 + 0.3 * math.sin(i * 2.3 + j * 4.1)) * (0.92 + 0.02 * up)

    def warm(i, j, up):
        return mix(mix("#8f4f44", "#6d3a42", 0.5 + 0.5 * math.sin(i * 2.9 + j * 1.7)), "#ff9a4a", 0.55 * float(1 - smooth(0.5, 5.5, up)))
    for p, q in ((a, a + 19), (a + 19, a + 38), (a + 38, b)):
        s = c.on((p + q) / 2)
        world.set(valley.grown(valley.sweep(c, p, q, 3.2, outside, rock), least=0.80), (0, 0, 0), s=s, hush=True, low=valley.grown(valley.sweep(c, p, q, 6.4, outside, rock), least=0.80))
        world.set(valley.sweep(c, p, q, 3.2, lambda s: [(u + math.copysign(0.25 * abs(bump(s, j + 50, 1)), u), up + (0.3 * abs(bump(s, j + 70, 1)) if up > 4 else 0)) for j, (u, up) in enumerate(inside)], warm), (0, 0, 0), s=s, hush=True,
                  low=valley.sweep(c, p, q, 9.5, lambda s: inside, warm))
    # the two ends: from the hole to the rocks round it
    for s in (a, b):
        ring = [valley.P(c, s, *q) for q in inside] + [valley.P(c, s, *q) for q in outside(s)]
        n = len(inside)
        front = Heap().faces(ring, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], ["#7d655e"] * n + ["#b39a8c"] * n, "paint_both", flat=True, shade=0.3)
        world.set(front, (0, 0, 0), s=c.on(s), hush=True)
    valley.stone_gate(world, c, a - 0.3, w + 1.25, 6.7, 1.35, seed=2, crystals="#b06cf0")
    valley.stone_gate(world, c, b + 0.3, w + 1.25, 6.7, 1.35, seed=5)
    # lava behind glass: windows in the walls, low enough to be seen from a kart
    n = 9
    for k in range(n):
        for side in (-1, 1):
            m = a + 4.5 + (b - a - 9) * k / (n - 1) + side * 0.8
            v, colors, f = [valley.P(c, m, side * (w + 0.28), 2.3)], [lin("#fff6a8")], []
            q = 9
            for ring, (r, col) in enumerate(((0.55, "#ffd23c"), (0.86, "#ff8a26"), (1.0, "#d8401c"))):
                for i in range(q):
                    t = TAU * i / q
                    e = r * (1 + 0.13 * math.sin(3 * t + k * 2 + side))
                    v.append(valley.P(c, m + 2.35 * e * math.cos(t), side * (w + 0.30 - 0.06 * ring * (ring < 2)), 2.3 + 1.7 * e * math.sin(t)))
                    colors.append(mix(col, "#fff6a8", 0.35 * max(0, math.sin(t * 2 + k))))
            f += [(0, 1 + i, 1 + (i + 1) % q) for i in range(q)]
            for ring in range(2):
                f += [(1 + ring * q + i, 1 + ring * q + (i + 1) % q, 1 + (ring + 1) * q + (i + 1) % q, 1 + (ring + 1) * q + i) for i in range(q)]
            h = Heap().faces(v, f, A(colors), "glow_both")
            shine = [valley.P(c, m + x, side * (w + 0.14), up) for x, up in ((-0.9, 2.5), (-0.5, 2.5), (0.5, 3.4), (0.1, 3.4))]
            world.set(h.faces(shine, [(0, 1, 2, 3)], ["#fffbe0"] * 4, "glow_both"), (0, 0, 0), hush=True)
        if k % 2:
            x, y, z = c.at(a + 6 + (b - a - 12) * k / (n - 1), 1.6 * (1 if k % 4 == 1 else -1), 7.4)
            world.set(valley.crystal(("#7ad8ff", "#d08cff")[k % 4 == 1], k, 4, 1.7), (x, y, z), 0.5 * k, s=c.on(m), roll=math.pi, hush=True)
    # streams of lava on the side of the main road and a crown of stones
    for m, low_, side in ((62, 1.5, 1), (77, 2.4, 1), (92, 1.5, 1), (70, 3.0, -1), (86, 3.0, -1)):
        rows = outside(m)
        us, ups = [q[0] for q in rows[5:]], [q[1] for q in rows[5:]]
        if side < 0:
            us, ups = [q[0] for q in rows[5::-1]], [q[1] for q in rows[5::-1]]
        v, colors, f = [], [], []
        for i in range(8):
            t = i / 7 * 0.78 * (len(us) - 1)
            u, up = float(np.interp(t, range(len(us)), us)), float(np.interp(t, range(len(us)), ups))
            half = (0.95 + 0.35 * math.sin(i * 1.9 + m)) * (0.5 if i == 7 else 1)
            for q in (-1, 0, 1):
                v.append(valley.P(c, m + q * half + 0.5 * math.sin(i * 1.1), u + side * (0.75 if q == 0 else 0.35), up + (0.75 if q == 0 else 0.30)))
                colors.append(mix("#ffe45c" if q == 0 else "#ff7a26", "#f2551c", i / 9))
            if i:
                f += [((i - 1) * 3 + q, (i - 1) * 3 + q + 1, i * 3 + q + 1, i * 3 + q) for q in range(2)]
        world.set(Heap().faces(v, f, A(colors), "glow_both"), (0, 0, 0), hush=True)
    # boulders, crystals and ferns at its foot, on the side of the main road
    for k, m in enumerate((57, 64, 72, 80, 88, 96)):
        u = min(room(m), 15.0) + 0.5
        x, y, z = c.at(m, u - (0.6 if room(m) < 9 else 0), -0.5)
        r = 1.0 + 0.5 * (k % 2) if room(m) < 9 else 1.6 + 0.6 * (k % 3)
        if k % 3 == 1:
            world.set(valley.crystal(("#ff9ad0", "#b06cf0")[k % 2], k, 5, 1.6 + r), (x, y + 0.2, z), k, hush=True)
        else:
            world.set(beasts.rock(k % 4, (1.1, 1.0, 1.1)), (x, y, z), k, r, hush=True, low=lump((r, r, r), "#b7ada2", "#7d746f", k, 5, 3))
    out = []
    for m in range(a - 4, b + 6, 7):
        t = max(0.0, math.sin(math.pi * (m - a) / (b - a)))
        x, _, z = c.at(m, -8 - 6 * t)
        out += [(x, z, 9 + 5 * t), (*[c.at(m, 5)[i] for i in (0, 2)], 6)]
    return out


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
    for kind, s, side, out, more, size in ((st, 100, 1, 6.5, -0.6, 3.0), (tr, 205, 1, 6.0, -0.5, 2.7), (st2, 258, 1, 6.5, -0.4, 3.2), (tr2, 432, 1, 6.0, -0.7, 2.8), (st, 598, -1, 6.0, 0.7, 2.8), (st2, 672, 1, 6.0, -0.7, 2.6), (tr2, 40, 1, 6.5, -0.7, 2.8)):
        at, turn = spot(s, side, out, size * 1.35)
        world.set(kind[0], at, turn + more, size, low=kind[1])
    shells = (("#f6f0e4", ["#9a7be0", "#5cc4c8", "#8fb0ee"], 2), ("#fff1cf", ["#f07a4a", "#f5a45a"], 1), ("#d8f3ff", ["#f58fc0", "#ffcf4a"], 3))
    eggs = [(beasts.egg(*q), beasts.far(beasts.egg, *q)) for q in shells] + [(beasts.baby(), beasts.far(beasts.baby))]
    for s, side, out, size, kind in ((14, -1, 5.2, 4.6, 1), (19, -1, 4.6, 3.2, 0), (128, 1, 6.0, 5.6, 0), (134, 1, 5.0, 4.0, 2), (122, 1, 4.6, 3.6, 3), (285, 1, 6.0, 5.2, 1), (291, 1, 4.6, 3.6, 0), (372, 1, 5.0, 4.6, 2), (378, 1, 4.6, 3.4, 3), (464, 1, 5.0, 5.0, 0),
                                     (606, 1, 5.6, 5.4, 1), (612, 1, 5.0, 4.0, 3), (619, 1, 5.2, 4.6, 2), (690, -1, 5.0, 3.8, 3)):
        at, turn = spot(s, side, out, size * 0.55)
        world.set(eggs[kind][0], (at[0], at[1] - 0.12 * size * (kind != 3), at[2]), turn + 0.3 * math.sin(s), size, roll=0.10 * math.sin(s * 3) if kind != 3 else 0, low=eggs[kind][1])
    return clear


def flyers(world):
    """Three of them circle in a row."""
    body, right, left = beasts.flyer()
    whole = Heap().set(body)
    whole.set(right, (0.12, 0, 0), roll=-0.28)
    whole.set(left, (-0.12, 0, 0), roll=0.28)
    first = node("DriveFlyer0", Heap().set(whole, size=3.2), (40, 24, 60))
    for k, size in ((1, 0.8), (2, 0.9)):  # the same model again
        one = first.copy()
        one.name = "DriveFlyer%d" % k
        one.scale = (size,) * 3
        bpy.context.collection.objects.link(one)
    return {"Flyer": {"points": [[70, 21, 62], [30, 19, 72], [-30, 22, 66], [-62, 25, 40], [-66, 24, -10], [-50, 20, -44], [0, 20, -52], [50, 23, -50], [84, 25, -20], [88, 23, 30]], "speed": 11.0, "gap": 74.0}}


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
    world = valley.valley(track, pieces=8, floors=3)
    clear = [(*track.beside((BRIDGE[0] + BRIDGE[1]) / 2, side, 4), 9) for side in (-1, 1)]
    clear += skeleton(world)
    clear += waterfall(world)
    clear += animals(world)
    clear += tunnel(world)
    level = valley.ground_level(track, height(track))
    seats = []
    clear += [valley.stand(world, s, side, seats) for s, side in STANDS]
    kit.road(world, valley.main_paint(track), marks=[], columns=7, step=3.0, shoulder="#8a6a40", checks=("#fff6e0", "#5a4636"), sides=("#e8603c", "#ffc83c", "#6cc446"), lip="#fff2c0", arrows="#fff2c0", cut_colour=valley.cut_paint(track, dark_path))
    valley.mossy_barrier(world, skip_cut=[TUNNEL])
    valley.chevrons(world)
    valley.fork(world, level)
    bridge(world)
    water(world)
    kit.land(world, height(track), grass, (-265, 275, -220, 220), spacing=lambda x, z, gap: min(26.0, max(4.0, 2.4 + 0.42 * gap)), step=3.5)
    clear += [valley.flowers_late(world, "LateFlowers0", 113, 1, 6.5, level), valley.flowers_late(world, "LateFlowers1", 586, 1, 6.5, level, ("#ffb03c", "#ff6fc4", "#6cd8ff"))]
    x, y, z = track.at(268, 0)
    valley.butterflies_late(world, "LateButterflies", [(x - 22, y + 4, z - 9, 0.4, 2.4), (x - 14, y + 7, z - 6, 1.4, 1.9), (x - 30, y + 6.5, z - 7, 2.2, 2.1), (x - 6, y + 4.5, z - 13, 0.0, 2.0), (x - 38, y + 8, z - 12, 1.0, 2.4), (x - 24, y + 9.5, z - 14, 3.0, 1.7)])
    node("LateFountain", valley.fountain(), (VOLCANO[0], 48, VOLCANO[1]))

    def dry(x, z, r=1.0):
        return river(x, z) > r and all(math.hypot(x - a, z - b) > 34 * q for a, b, q, _ in VOLCANOES)
    valley.spread(world, clear, level, dry, 0.94)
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
    world.save({"seats": seats, "fans": 0.10, "fan_size": 1.3, "sky": {"top": "#5cbcec", "horizon": "#fff0b8", "ground": "#8fcf7a"}, "sun": {"color": "#fff0d0", "energy": 0.78, "yaw": 0.7, "pitch": -0.9},
                "ambient": {"color": "#dcecf0", "energy": 0.62}, "fog": {"color": "#d8efd8", "density": 0.35, "begin": 60, "end": 420}, "dust": "#e8c890", "paths": paths})


if __name__ == "__main__":
    main()
