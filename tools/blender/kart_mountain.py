"""The snowy mountain on a clear cold morning for the kart race (docs/references/kart_tracks_town.jpg, on the right): assets/models/kart/world_mountain.glb and .json.
Hairpins between faces of rock, wooden fences, a peak with a cap of snow, frozen waterfalls and a small pool; the shortcut runs through a shining cave of ice.
Huts, trees, lanterns: kart_town.py; arrows, crystals and the last lap: kart_frost.py; the kit: kart_road.py. Usage: tools/blender/build.sh kart_mountain.py"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import football_things as things  # noqa: E402
import kart_frost as frost  # noqa: E402
import kart_town as town  # noqa: E402
from kart_road import C, M, TAU, Track, World, _spans, _walls, blob, land, log, lump, mix, move, paint, places, raw, reset, rgb, ridge, road, smooth, tube, turn_at, turned  # noqa: E402
from kart_town import PLANK, PLANK_DARK, SNOW, fir, lantern, lantern_far, lights, shade, warm  # noqa: E402

LOW = "#8fb0e8"                 # snow in the shade
ROCK, ROCK_DARK, ROCK_LIGHT = "#a38e93", "#786b84", "#cfbeba"
BLUE, BLUE_LIGHT, VIOLET, VIOLET_LIGHT = "#4fb4f6", "#d2f3ff", "#9566f2", "#e6d4ff"
SUN = 0.75
POOL = (-20.0, 50.0, 12.5, 0.55)  # middle, half of its width, height of the ice
FALL = (-20.0, 33.2)            # the foot of the waterfall
CLIFF = 31.0                    # north of it the ground in the middle is high

track = Track("mountain")
cut = track.cut


# --- the land ---

def inner(x, z):
    a, b = track.xz, np.roll(track.xz, -1, 0)
    hit = ((a[:, 1] > z) != (b[:, 1] > z)) & (x < (b[:, 0] - a[:, 0]) * (z - a[:, 1]) / np.where(b[:, 1] == a[:, 1], 1e-9, b[:, 1] - a[:, 1]) + a[:, 0])
    return bool(hit.sum() % 2)


def terrace(x, z):
    """The height of the nearest road; between two of them it changes suddenly: a face of rock."""
    a = track.sum_
    d = np.maximum(np.hypot(a[:, 0] - x, a[:, 2] - z) - a[:, 5], 0.2)
    k = d.argmin()
    if d[k] > 3.5:  # the higher road pushes the lower one away: the rock stands close beside the lower road
        d = np.maximum(d - 1.5 * np.clip(a[:, 1] - a[k, 1], 0, 5) * smooth(3.5, 6.5, d[k]), 0.2)
    w = (d.min() / d) ** 15
    return float((w * a[:, 1]).sum() / w.sum())


def height(x, z, gap, level):
    y = terrace(x, z)
    y = level + (y - level) * smooth(0.0, 2.0, gap)
    bumps = 0.35 * smooth(1, 8, gap) * lump(x * 0.16 + z * 0.13, 1.0) + 0.25 * smooth(0.5, 3, gap)
    if inner(x, z):
        # below the waterfall the ground is low
        south = smooth(CLIFF - 1.2, CLIFF + 1.2, z + 2.0 * lump(x * 0.13, 0.4) * smooth(8, 16, abs(x - FALL[0])))
        west = smooth(-90, -70, x)
        k = south * west * smooth(2.5, 8.0, gap)
        y = y * (1 - k) + 0.9 * k
        # and the plateau above it is flat
        y += 1.2 * (1 - south) * smooth(6, 14, gap) * smooth(-10, 10, z)
        d = math.hypot(x - POOL[0], (z - POOL[1]) * 1.15) - POOL[2]
        if d < 4:
            y = POOL[3] if d < 0.05 else POOL[3] + 0.25 + (y + bumps - POOL[3] - 0.25) * smooth(0, 4, d)
            return y
    elif gap > 5:
        # outside: down into a wide valley, far away up again
        a = math.atan2(z, x)
        valley = 0.5 + smooth(60, 130, gap) * (12 + 8 * math.sin(a * 5 + 1) * math.sin(a * 3 + 0.4))
        k = smooth(8, 20, gap + 3 * lump(x * 0.09 + z * 0.07, 2.0))
        y = y * (1 - k) + (valley if z > -60 else valley + (y - 1) * smooth(-60, -100, z)) * k
    return y + bumps


def rock(x, y, z, k=0.0):
    """The colour of the stone: soft layers, lighter spots."""
    c = mix(ROCK, ROCK_DARK, 0.5 + 0.5 * math.sin(y * 1.9 + 1.3 * lump(x * 0.13 + z * 0.17, k)))
    return mix(c, ROCK_LIGHT, 0.55 * smooth(0.3, 0.9, lump(x * 0.5 - z * 0.37 + y * 0.3, 1.0 + k)))


def snow(x, z, gap, y, n):
    if inner(x, z):
        d = math.hypot(x - POOL[0], (z - POOL[1]) * 1.15) - POOL[2]
        if d < 0.06:
            return mix(mix("#5fb2ec", "#a9defa", 0.5 + 0.5 * math.sin(x * 0.5 + 1.2 * math.sin(z * 0.6))), "#e8f7ff", 0.75 * smooth(-3.0, -0.2, d))
    c = town.snow_land(x, z, gap, n, SUN, low=LOW, dark="#8fb0e6", bright="#ffe6c6", far="#dbe9fb")
    c = c * np.array((0.86, 0.92, 1.0))
    return mix(c, rock(x, y, z), smooth(0.13, 0.26, 1 - n[1]) * smooth(0.6, 2.0, gap) * (1 - 0.8 * smooth(50, 110, gap)))


def surface(s, u, h):
    return mix(town.snow_road(s, u, h, track.ramps, track.n, track.ramp[0]), "#cfe6fb", 0.35)


def ice_floor(s, u, h):
    """The floor of the cave: blue ice that turns violet, with shining veins."""
    c = mix("#6cc0f8", "#b08cf8", smooth(CAVE[0] + 6, CAVE[1] - 6, s))
    c = mix(c, "#eafaff", 0.8 * smooth(0.55, 1.0, math.sin(u * 1.3 + 2.2 * math.sin(s * 0.16))))
    c = mix(c, "#ffffff", 0.6 * smooth(0.75, 1.0, abs(u / h)))
    on = smooth(CAVE[0] - 14, CAVE[0] - 4, s) * (1 - smooth(CAVE[1] - 1, CAVE[1] + 8, s))
    return mix(surface(cut.on(s), u, h), c, on)


# --- the fence ---

def wooden_fence(world, skip=(), skip_cut=(), long=3.8):
    """Posts and two rails with snow on them along both sides of all roads: the barrier of the mountain."""
    near = [([], [], []) for _ in range(world.pieces)]
    far = [([], [], []) for _ in range(world.pieces)]
    wood, dark = rgb("#b98455"), rgb("#8b5b40")
    for lane, side, gone in _walls(world, skip, skip_cut):
        for a, b, k in _spans(lane, long, gone):
            p = world.piece(lane.on((a + b) / 2))

            def quad(where, pts, colors, both=False):
                verts, faces, paints = where[p]
                n = len(verts)
                verts += [lane.at(s, side * (lane.half(s) + q), y) for s, q, y in pts]
                paints += colors
                f = (n, n + 1, n + 2, n + 3)
                faces.append(f if side < 0 else f[::-1])
                if both:
                    n = len(verts)
                    verts += [lane.at(s, side * (lane.half(s) + q), y) for s, q, y in pts]
                    paints += [c * 0.72 for c in colors]
                    f = (n, n + 1, n + 2, n + 3)
                    faces.append(f if side > 0 else f[::-1])
            tone = 1.0 + 0.12 * lump(k * 1.7, side)
            jig = 0.05 * lump(k * 2.3, 1.0)
            for y, r in ((0.36, 0.13), (0.78, 0.13)):  # the rails lean a little, they are cut from trees
                quad(near, [(a, 0.12, y - r + jig), (b, 0.12, y - r - jig), (b, 0.10, y + r - jig), (a, 0.10, y + r + jig)], [wood * 0.82 * tone] * 2 + [wood * 1.08 * tone] * 2, y > 0.5)
            quad(near, [(a, 0.06, 0.90 + jig), (b, 0.06, 0.90 - jig), (b, 0.17, 1.03 - jig), (a, 0.17, 1.03 + jig)], [rgb("#cfe0fa")] * 2 + [rgb("#ffffff")] * 2)
            quad(near, [(a, 0.17, 1.03 + jig), (b, 0.17, 1.03 - jig), (b, 0.32, 0.88 - jig), (a, 0.32, 0.88 + jig)], [rgb("#ffffff")] * 2 + [rgb("#c2d6f6")] * 2)
            d, w = 0.17, 0.17  # the post
            top = 1.16 + 0.08 * lump(k * 3.1)
            quad(near, [(a - d, 0.03, -0.3), (a + d, 0.03, -0.3), (a + d, 0.03, top), (a - d, 0.03, top)], [dark * 0.8] * 2 + [dark * 1.15] * 2)
            quad(near, [(a + d, 0.03, -0.3), (a + d, 0.03 + 2 * w, -0.3), (a + d, 0.03 + 2 * w, top), (a + d, 0.03, top)], [dark * 0.65] * 2 + [dark * 0.9] * 2)
            quad(near, [(a - d, 0.03 + 2 * w, -0.3), (a - d, 0.03, -0.3), (a - d, 0.03, top), (a - d, 0.03 + 2 * w, top)], [dark * 0.65] * 2 + [dark * 0.9] * 2)
            quad(near, [(a - d * 1.2, -0.02, top), (a + d * 1.2, -0.02, top), (a + d * 1.2, 0.06 + 2 * w, top + 0.10), (a - d * 1.2, 0.06 + 2 * w, top + 0.10)], [rgb("#e6f0ff")] * 2 + [rgb("#ffffff")] * 2)
            # from far away: one board
            quad(far, [(a, 0.1, 0.25), (b, 0.1, 0.25), (b, 0.1, 0.98), (a, 0.1, 0.98)], [wood * 0.9] * 2 + [mix(wood, "#ffffff", 0.35)] * 2, True)
    for k in range(world.pieces):
        if near[k][1]:
            world.add(raw(*near[k], soft=False), (k + 0.5) * track.n / world.pieces, "barrier", coarse=[raw(*far[k], soft=False)])


# --- rocks and the peak ---

def boulder(x, z, y, size, seed, tall=0.8, wide=1.0):
    """A stone with hard edges and snow on it."""
    rnd = random.Random(seed)
    n, rows = 7, 4
    ring = [[None] * n for _ in range(rows)]
    for j in range(rows):
        t = j / (rows - 1)
        r = (1.0, 1.06, 0.80, 0.34)[j]
        for i in range(n):
            a = TAU * (i + 0.3 * (j % 2)) / n
            q = r * rnd.uniform(0.82, 1.15)
            ring[j][i] = (q * wide * math.cos(a), (-0.35, 0.35, 0.80, 1.0)[j] * tall * rnd.uniform(0.92, 1.08) if j else -0.4, q * math.sin(a))
    verts, faces, colors = [], [], []
    for j in range(rows - 1):
        for i in range(n):
            m = (i + 1) % n
            q = [ring[j][i], ring[j][m], ring[j + 1][m], ring[j + 1][i]]
            white = j == 2 or (j == 1 and rnd.random() < 0.35)
            tone = mix(mix(ROCK, ROCK_DARK, rnd.uniform(0, 0.8)), ROCK_LIGHT, 0.4 * rnd.random())
            k = len(verts)
            verts += q
            colors += [mix(SNOW, LOW, 0.15 if j == 2 else 0.5)] * 4 if white else [tone * 0.75] * 2 + [tone] * 2
            faces.append((k + 3, k + 2, k + 1, k))
    k = len(verts)
    verts += ring[-1] + [(0, 1.06 * tall, 0)]
    colors += [SNOW] * (n + 1)
    faces += [(k + (i + 1) % n, k + i, k + n) for i in range(n)]
    shade.add(x, z, size * 1.2 * wide, 0.5)
    return move([raw(verts, faces, colors, soft=False)], x, z, seed * 1.3, size, y)


def peak(world, x, z, reach, high, foot, seed, keep=7.0, around=44, rows=13):
    """A steep mountain of rock with a thick cap of snow; it stops before every road."""
    rnd = random.Random(seed)
    waves = [(rnd.randint(2, 4), rnd.uniform(0, TAU), 0.5), (rnd.randint(5, 7), rnd.uniform(0, TAU), 0.4), (rnd.randint(9, 13), rnd.uniform(0, TAU), 0.28)]
    rough = lambda a: sum(w * math.sin(n * a + f) for n, f, w in waves)  # noqa: E731
    far = []
    for i in range(around):
        a = TAU * i / around
        r = 6.0
        while r < reach * (1 + 0.14 * rough(a)) and track.gap(x + r * math.cos(a), z + r * math.sin(a)) > keep:
            r += 0.5
        far.append(r)
    far = np.array(far)
    for _ in range(2):
        far = np.minimum(far, (np.roll(far, 1) + far * 2 + np.roll(far, -1)) / 4)
    points = []
    for j in range(rows + 1):
        t = j / rows
        row = []
        for i in range(around):
            a = TAU * (i + 0.5 * (j % 2)) / around
            rib = 1 + 0.24 * rough(a + 0.5 * t) * math.sin(math.pi * min(1, t * 1.1))
            r = float(np.interp(i + 0.5 * (j % 2), range(around + 1), [*far, far[0]])) * (1 - t) ** 0.95 * rib * rnd.uniform(0.96, 1.04)
            y = foot - 3 + (high + 3) * (0.55 * t + 0.45 * t ** 2) + high * 0.05 * lump(a * 5 + j, seed) * math.sin(math.pi * t)
            row.append((x + r * math.cos(a), y, z + r * math.sin(a)))
        points.append(row)
    verts, faces, colors = [], [], []
    line = [0.50 + 0.10 * math.sin(i * 0.9 + seed) + 0.13 * lump(i * 1.7, seed) for i in range(around)]
    for j in range(rows):
        for i in range(around):
            m = (i + 1) % around
            p, q = points[j], points[j + 1]
            two = ((p[i], q[i], p[m]), (p[m], q[i], q[m])) if j % 2 == 0 else ((p[i], q[i], q[m]), (p[i], q[m], p[m]))
            for e, tri in enumerate(two):
                nrm = np.cross(np.array(tri[1]) - tri[0], np.array(tri[2]) - tri[0])
                nrm /= np.linalg.norm(nrm) + 1e-9
                if nrm[0] * (tri[0][0] - x) + nrm[2] * (tri[0][2] - z) < 0 and j < rows - 1:
                    nrm = -nrm
                t = (j + 0.33 + 0.33 * e) / rows
                sun = max(0.0, nrm[0] * math.sin(SUN) + nrm[2] * math.cos(SUN))
                if t > line[i] or (nrm[1] > 0.66 and j > 0):
                    c = mix(mix("#7f9fdc", "#e6f0ff", 0.10 + 0.90 * smooth(-0.05, 0.75, sun * 0.9 + 0.35 * nrm[1] + 0.16 * rnd.uniform(-1, 1))), "#fff0da", 0.50 * smooth(0.35, 0.9, sun))
                else:
                    c = mix(rock(*tri[0], seed), ROCK_DARK, 0.22 * rnd.random() + 0.30 * (1 - smooth(0, 0.5, sun)))
                    c = mix(c, "#ffdcc0", 0.25 * sun)
                k = len(verts)
                verts += tri
                colors += [c] * 3
                faces.append((k, k + 1, k + 2))
    part = raw(verts, faces, [c * 0.97 for c in colors], "glowfar", soft=False)
    for f in part.data.polygons:
        if f.normal.x * (f.center.x - x) + f.normal.y * (f.center.y + z) + 0.35 * f.normal.z * abs(f.center.x - x) < 0:
            f.flip()
    part.data.update()
    world.horizon(part)


def crag(world, feet, tops, s, seed=0, rows=5, back=None):
    """A face of rock from a line on the ground to a line above it, [(x, y, z)], in rough steps, with a thick roll of snow on its edge.
    back(x, z) -> height of the ground: the rock stands alone, snow slopes down behind it."""
    rnd = random.Random(seed)
    n = len(feet)
    net = []
    for i, (f, t) in enumerate(zip(feet, tops)):
        f, t = np.array(f, float), np.array(t, float)
        out = f - t
        out[1] = 0
        out /= np.linalg.norm(out) + 1e-9
        row = []
        for j in range(rows):
            v = j / (rows - 1)
            p = f + (t - f) * v
            p[1] = f[1] - 0.5 + (t[1] - f[1] + 0.5) * v
            if 0 < j:
                p = p + out * (rnd.uniform(-0.15, 0.95) if j < rows - 1 else rnd.uniform(0.1, 0.7))
                p[1] += rnd.uniform(-0.3, 0.3) * (t[1] - f[1]) * 0.35 * (j < rows - 1)
            row.append(p)
        lip = row[-1] + out * 0.35 + (0, 0.05, 0)
        row += [lip, row[-2 + 1] + (0, 0.95 + 0.25 * lump(i * 1.3, seed), 0) - out * 0.25, t - out * 2.8 + (0, 0.15, 0)]
        if back:
            row[-1] = t - out * 2.2 + (0, -0.25 * (t[1] - f[1]), 0)
            p = t - out * (3.0 + 0.8 * (t[1] - f[1]))
            row.append(np.array((p[0], min(back(p[0], p[2]), t[1]) - 0.5, p[2])))
        net.append(row)
    verts, faces, colors = [], [], []
    m = len(net[0])
    for i in range(n - 1):
        for j in range(m - 1):
            a, b, c, d = net[i][j], net[i + 1][j], net[i + 1][j + 1], net[i][j + 1]
            for e, tri in enumerate(((a, b, c), (a, c, d)) if (i + j) % 2 else ((a, b, d), (b, c, d))):
                k = len(verts)
                verts += [tuple(p) for p in tri]
                if j >= rows - 1:
                    colors += [mix(SNOW, LOW, (0.55, 0.12, 0.02, 0.15)[j - rows + 1])] * 3
                else:
                    tone = mix(rock(*a, seed), ROCK_LIGHT if (i + e + j) % 3 == 0 else ROCK_DARK, 0.45 * rnd.random())
                    tone = tone * (0.80 + 0.09 * j)
                    if j and (i * 7 + j * 5 + seed) % 9 == 0:
                        tone = mix(SNOW, LOW, 0.25)
                    colors += [tone] * 3
                faces.append((k, k + 1, k + 2))
    part = raw(verts, faces, colors, soft=False)
    for f in part.data.polygons:
        i = min(n - 1, f.index // (2 * (m - 1)))
        w = np.array(feet[i], float) - np.array(tops[i], float)
        face = 0.0 if f.index // 2 % (m - 1) > rows else 1.0  # behind the edge only up counts
        if face * (f.normal.x * w[0] - f.normal.y * w[2]) + 1.2 * f.normal.z * np.hypot(w[0], w[2]) < 0:
            f.flip()
    part.data.update()
    verts, faces, colors = [], [], []  # from far away: a wall and its edge of snow
    for i in range(n - 1):
        a, b, c, d = (net[k][j] for k, j in ((i, 0), (i + 1, 0), (i + 1, rows), (i, rows)))
        e, f = net[i][m - 1], net[i + 1][m - 1]
        g = np.cross(np.array(b) - a, np.array(d) - a)
        w = np.array(feet[i], float) - np.array(tops[i], float)
        ways = 1 if g[0] * w[0] + g[2] * w[2] > 0 else -1
        for q, tone in (((a, b, c, d), rock(*a, seed) * 0.9), ((d, c, f, e), mix(SNOW, LOW, 0.2))):
            k = len(verts)
            verts += [tuple(p) for p in q]
            colors += [tone] * 4
            faces.append((k, k + 1, k + 2, k + 3)[::ways])
    world.add(part, s, "crag", coarse=[raw(verts, faces, colors, soft=False)])


def crags(world, ground, clear):
    """Every place where a higher road lies behind a lower one gets a face of rock."""
    count_ = 0
    for lane, side in ((track, 1), (track, -1), (cut, 1), (cut, -1)):
        run = []

        def flush():
            nonlocal count_
            if len(run) > 3:
                far = np.array([q[1] for q in run])
                for _ in range(3):
                    far[1:-1] = (far[:-2] + far[1:-1] * 2 + far[2:]) / 4
                for k in range(0, len(run) - 1, 8):
                    part = run[k:k + 9]
                    if len(part) < 2:
                        break
                    feet, tops = [], []
                    for (s, _), d in zip(part, far[k:k + 9]):
                        x, z = lane.beside(s, side, d - 0.6)
                        u, w = lane.beside(s, side, d + 1.6)
                        up, low = ground(*lane.beside(s, side, d + 4.0)), ground(*lane.beside(s, side, max(1.0, d - 2.5)))
                        if s in (run[0][0], run[-1][0]):  # it grows out of the snow
                            up = low
                        feet.append((x, low - 0.7, z))
                        tops.append((u, max(up, low + 0.6) + 0.25, w))
                        clear.append((u, w, 2.4))
                    count_ += 1
                    crag(world, feet, tops, lane.on(part[0][0]), count_, 4)
            run.clear()
        for s in np.arange(0, lane.n, 2.3):
            y, hit = lane.at(s)[1], None
            for d in np.arange(3.0, 27.0, 0.5):
                x, z = lane.beside(s, side, d)
                if track.gap(x, z) < d - 1.2:
                    break
                if terrace(x, z) - y > 1.4:
                    hit = d
                    break
            if hit is None or any(math.hypot(x - a, z - b) < q for a, b, q in clear[:CAVE_CLEAR[0]]) or (run and abs(run[-1][1] - hit) > 6.0):
                flush()
            if hit is not None and not any(math.hypot(x - a, z - b) < q for a, b, q in clear[:CAVE_CLEAR[0]]):
                run.append((s, hit))
        flush()
    print("model   crags:", count_)


CAVE_CLEAR = [0]


def frozen_fall(world, x, z, turn, wide, top, foot, s=None, seed=1):
    """A waterfall that is frozen: long columns of ice side by side, thicker below, white at the edges."""
    rnd = random.Random(seed)
    n = max(5, round(wide / 0.75))
    parts = []
    tall = top - foot
    for i in range(n):
        u = (i + 0.5) / n * wide - wide / 2 + rnd.uniform(-0.12, 0.12)
        r = wide / n * rnd.uniform(0.55, 0.85)
        low = 0.0 if rnd.random() < 0.7 else tall * rnd.uniform(0.15, 0.45)
        out = 0.35 * rnd.random()
        c = rnd.choice(("#7cc8f6", "#a4def9", "#66b4ee", "#c4ecfc"))
        parts.append(paint(tube("fall", [(u, 0.9, tall + 0.12), (u, 0.05 - out, tall - 0.15), (u, -0.5 - out, tall * 0.6), (u, -0.8 - out, tall * 0.25 + low * 0.5), (u, -0.95 - out, low)], [r * 0.7, r, r * 0.95, r * 1.05, r * (1.25 if low == 0 else 0.15)], M(C(c)), around=6, steps=1),
                           tint=lambda p, m, k: mix(k, "#ffffff", 0.25 + 0.45 * smooth(tall * 0.75, tall, p.z) + 0.35 * (1 - smooth(0, 1.2, p.z)))))
    for _ in range(5):
        u = rnd.uniform(-0.55, 0.55) * wide
        parts.append(paint(blob("splash", (rnd.uniform(0.7, 1.3), 0.8, rnd.uniform(0.35, 0.6)), (u, -1.4 - rnd.random(), 0.0), M(C("#e6f6ff")), around=8, rings=4)))
    parts.append(paint(blob("cap", (wide * 0.62, 1.1, 0.45), (0, 1.1, tall + 0.1), M(C(SNOW)), around=12, rings=5)))
    world.add(move(parts, x, z, turn, 1, foot), s, "fall")


# --- the cave ---

CAVE = (52.0, 93.0)             # metres of the shortcut


def cave(world, clear):
    """A tunnel of cut ice that shines from inside, blue at the way in, violet at the way out, under a thick back of snow."""
    a, b = CAVE
    rnd = random.Random(9)
    n = 14
    wide, stem, bow = 1.0, 2.4, 4.0   # the walls stand so far outside of the edge, are so high, the vault above them

    def inside(s, q, grow=0.0):
        """q from 0 (left foot) to 1 (right foot)."""
        w = cut.half(s) + wide + grow
        if q < 0.14 or q > 0.86:
            t = (q if q < 0.5 else 1 - q) / 0.14
            return (-1 if q < 0.5 else 1) * w, -0.3 + (stem + 0.3) * t
        f = math.pi * (1 - (q - 0.14) / 0.72)
        return math.cos(f) * w, stem + math.sin(f) * (bow + grow)
    m = 11
    net = []
    for i in range(n + 1):
        s = a + (b - a) * i / n
        row = []
        for j in range(m + 1):
            u, y = inside(s, j / m)
            k = rnd.uniform(-0.05, 0.40) if 0 < j < m else 0.0
            u, y = u * (1 + 0.05 * k), y + (0.45 * k if y > stem else 0.0)
            row.append(cut.at(s, u, y))
        net.append(row)
    verts, faces, colors = [], [], []
    for i in range(n):
        t = (i + 0.5) / n
        for j in range(m):
            deep, pale = mix(BLUE, VIOLET, smooth(0.25, 0.75, t)), mix(BLUE_LIGHT, VIOLET_LIGHT, smooth(0.25, 0.75, t))
            tone = mix(deep, pale, (0.05, 0.25, 0.45, 0.65, 0.12)[rnd.randrange(5)]) * (0.72 + 0.28 * abs(2 * t - 1))
            for tri in ((net[i][j], net[i + 1][j], net[i + 1][j + 1]), (net[i][j], net[i + 1][j + 1], net[i][j + 1])):
                k = len(verts)
                verts += tri
                c = tone * rnd.uniform(0.90, 1.08)
                colors += [c, c, mix(c, pale, 0.25)]
                faces.append((k + 2, k + 1, k))
    # it has to look at the road
    inner_ = raw(verts, faces, colors, "glow", soft=False)
    where = np.array([cut.at(a + (b - a) * i / 20, 0, 2.5) for i in range(21)])
    for p in inner_.data.polygons:
        q = np.array((p.center.x, p.center.z, -p.center.y))
        to = where[np.hypot(*(where - q)[:, [0, 2]].T).argmin()] - q
        if p.normal.x * to[0] + p.normal.z * to[1] - p.normal.y * to[2] < 0:
            p.flip()
    world.add(frost.named([inner_]), 660, "cave")
    # the back of snow, with sides of ice and rock
    verts, faces, colors = [], [], []
    outs = 11
    rows = 16
    for i in range(rows + 1):
        s = a + (b - a) * i / rows
        ends = 1.0 if 0 < i < rows else 0.0
        for j in range(outs + 1):
            q = j / outs
            u, y = inside(s, q, 1.15 + 0.35 * ends + 0.25 * lump(s * 0.5 + j, 1.0))
            if 0.25 < q < 0.75:
                y += 0.5 * ends + 0.35 * lump(s * 0.35 + j * 0.8, 2.0)
            verts.append(cut.at(s, u, max(y, -2.2) if 0 < j < outs else -2.2))
            colors.append(mix(SNOW, LOW, 0.1 + 0.3 * abs(2 * q - 1)) if 0.13 < q < 0.87 else mix("#9ed8f8", "#c2b2f8", smooth(0.3, 0.7, i / rows)))
    w = outs + 1
    for i in range(rows):
        for j in range(outs):
            faces.append((i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j))
    back = raw(verts, faces, colors)
    for p in back.data.polygons:
        q = np.array((p.center.x, p.center.z, -p.center.y))
        to = q - where[np.hypot(*(where - q)[:, [0, 2]].T).argmin()]
        if p.normal.x * to[0] + p.normal.z * to[1] - p.normal.y * to[2] < 0:
            p.flip()
    twin = frost.named([back])
    world.add(twin, 660, "cave")
    # the two mouths: big blocks of ice in a bow, icicles, snow on top
    for s, tones, way in ((a, (BLUE, BLUE_LIGHT), -1), (b, (VIOLET, VIOLET_LIGHT), 1)):
        x, y0, z = cut.at(s)
        wx, wz = cut.way(s)
        parts, glow = [], []
        k = 9
        for i in range(k):
            q0, q1 = i / k + 0.006, (i + 1) / k - 0.006
            inn0, inn1 = inside(s, q0, -0.12), inside(s, q1, -0.12)
            thick = 1.7 + 0.45 * rnd.random()
            out0, out1 = inside(s, q0, thick), inside(s, q1, thick)
            deep = 1.5 + 0.5 * rnd.random()
            c = mix(tones[0], tones[1], rnd.uniform(0.15, 0.75))
            face_, back_ = [(p[0], p[1], deep) for p in (inn0, inn1, out1, out0)], [(p[0], p[1], -0.8) for p in (inn0, inn1, out1, out0)]
            v = [np.array(p) for p in face_ + back_]
            mid = sum(v) / 8
            vs, fs, cs = [], [], []
            for f, tone in (((0, 1, 2, 3), 0.35), ((0, 1, 5, 4), 0.0), ((3, 2, 6, 7), 0.8), ((0, 3, 7, 4), 0.1), ((1, 2, 6, 5), 0.1)):
                b0 = len(vs)
                vs += [tuple(v[e]) for e in f]
                fs.append((b0, b0 + 1, b0 + 2, b0 + 3))
                one = mix(c, "#ffffff", tone * 0.7)
                cs += [one, one, mix(one, "#ffffff", 0.35), mix(one, "#ffffff", 0.35)] if f == (0, 1, 2, 3) else [one] * 4
            parts.append(frost._out(raw(vs, fs, cs, "glow", soft=False), mid))
        for i in range(8):  # icicles
            q = 0.24 + 0.52 * (i + 0.5) / 8
            u, y = inside(s, q, -0.05)
            long = rnd.uniform(0.35, 0.85) * (0.6 + 0.4 * abs(q - 0.5) * 4)
            parts.append(paint(turned([(0.02, -long), (0.15, 0.1)], C(tones[1]), 5), "glow", lambda p, n, c: mix(c, "#ffffff", 0.5 * smooth(-0.8, 0.0, p.z))))
            parts[-1].data.transform(frost._to(u, -deep + 0.1, y))
        pts = [(inside(s, q, 1.95)) for q in np.linspace(0.13, 0.87, 9)]
        parts.append(town.cap_line([(u, -0.5, y) for u, y in pts], 0.75, SNOW, seed=s, step=1.6))
        for sx in (-1, 1):
            parts.append(paint(blob("heap", (1.5, 1.6, 1.0), (sx * (cut.half(s) + 2.6), -0.9, -0.2), M(C(SNOW)), around=9, rings=5)))
        world.add(frost.named(move(parts, x, z, math.atan2(way * wx, way * wz), 1, y0)), cut.on(s), "cave")
        clear.append((x, z, 9.0))
        warm_ = []
        for sx, size, seed in ((-1, 1.7, 2), (1, 1.35, 5)):
            px, _, pz = cut.at(s + way * 3.4, sx * (cut.half(s) + 1.75))
            if track.gap(px, pz) > 1.1:
                warm_ += frost.crystals(px, pz, y0 - 0.2, size, seed + (way > 0), count=5)
        world.add(warm_, cut.on(s), "crystal")
    # crystals along the inner walls
    for i, s in enumerate(np.arange(a + 4, b - 3, 5.5)):
        side = 1 if i % 2 else -1
        x, y, z = cut.at(s, side * (cut.half(s) + 0.62))
        world.add(frost.named(frost.crystals(x, z, y - 0.1, 0.62 + 0.25 * rnd.random(), i, count=4, heap=False)), cut.on(s), "crystal")
    # gems and stones break through the snow on its back
    for i, (s, q) in enumerate(((60, 0.80), (66, 0.10), (72, 0.30), (75, 0.90), (81, 0.12), (86, 0.72), (69, 0.62))):
        u, y = inside(s, q, 1.3)
        x, h, z = cut.at(s, u, y)
        parts = frost.crystals(0, 0, 0, 1.25 + 0.25 * (i % 3), i, count=4, heap=False)
        lean = math.atan2(u, max(y - stem, 0.4)) * 0.8
        wx, wz = cut.way(s)
        for p in parts:
            from slide_kit import put
            put(p, roll=lean)
        world.add(frost.named(move(parts, x, z, math.atan2(-wx, -wz), 1, h - 0.1)), 660, "crystal")
    for i, (s, side) in enumerate(((58, -1), (64, 1), (71, -1), (78, 1), (84, -1), (88, 1))):
        x, z = cut.beside(s, side, 2.9)
        size = min(1.7, (track.gap(x, z) - 0.7) / 1.25)
        if size > 0.7:
            world.add(boulder(x, z, cut.at(s)[1] - 0.4, size, 80 + i, 1.1), 660, "stone")
    for q in np.arange(a, b, 5):
        clear.append((cut.at(q)[0], cut.at(q)[2], 8.5))


def ice_arch(world, s, clear, tones=(BLUE, BLUE_LIGHT)):
    """A round gate of blocks of ice over the main road."""
    rnd = random.Random(int(s))
    h = track.half(s)
    parts = []
    r0, stem = h + 1.35, 2.2
    k = 13

    def at(q, grow):
        if q < 0 or q > 1:
            return (-1 if q < 0 else 1) * (r0 + grow), stem + (q if q < 0 else 1 - q) * 14
        f = math.pi * (1 - q)
        return math.cos(f) * (r0 + grow), stem + math.sin(f) * (r0 * 0.78 + grow)
    cuts = [-0.17] + list(np.linspace(0, 1, k)) + [1.17]
    for q0, q1 in zip(cuts, cuts[1:]):
        thick, deep = 1.25 + 0.3 * rnd.random(), 0.75 + 0.2 * rnd.random()
        p = [at(q0 + 0.004, 0), at(q1 - 0.004, 0), at(q1 - 0.004, thick), at(q0 + 0.004, thick)]
        v = [np.array((u, y, d)) for d in (deep, -deep) for u, y in p]
        c = mix(tones[0], tones[1], rnd.uniform(0.25, 0.85))
        vs, fs, cs = [], [], []
        for f, tone in (((0, 1, 2, 3), 0.3), ((4, 5, 6, 7), 0.2), ((0, 1, 5, 4), 0.0), ((3, 2, 6, 7), 0.8), ((0, 3, 7, 4), 0.1), ((1, 2, 6, 5), 0.1)):
            b0 = len(vs)
            vs += [tuple(v[e]) for e in f]
            fs.append((b0, b0 + 1, b0 + 2, b0 + 3))
            cs += [mix(c, "#ffffff", tone)] * 2 + [mix(c, "#ffffff", tone + 0.25)] * 2
        parts.append(frost._out(raw(vs, fs, cs, "ice", soft=False), sum(v) / 8))
    parts.append(town.cap_line([(at(q, 1.45)[0], 0, at(q, 1.45)[1]) for q in np.linspace(0.12, 0.88, 11)], 0.62, SNOW, seed=s, step=1.8))
    for sx in (-1, 1):
        parts.append(paint(blob("heap", (1.7, 1.5, 0.8), (sx * (r0 + 0.9), 0, 0), M(C(SNOW)), around=9, rings=4)))
    x, y, z = track.at(s)
    wx, wz = track.way(s)
    for p in parts:
        if p.name.startswith("raw"):
            p.name = "icearch"
    world.add(move(parts, x, z, math.atan2(-wx, -wz), 1, y), s, "icearch")
    for side in (-1, 1):
        clear.append((*track.beside(s, side, 2.0), 2.5))


# --- the morning ---

def morning(a, e):
    """Pale gold over the hills, clear blue above."""
    near = max(0.0, math.cos(a - SUN))
    c = mix("#ffe9d2", "#c4e4fb", smooth(0.01, 0.13, e))
    c = mix(c, "#8cc6f6", smooth(0.10, 0.32, e))
    c = mix(c, "#5aa2ee", smooth(0.3, 0.75, e))
    c = mix(c, "#3f86e0", smooth(0.7, 1.4, e))
    c = mix(c, "#ffe0a4", 0.75 * near ** 6 * (1 - smooth(0.0, 0.26, e)))
    return mix(c, "#fffbe4", near ** 40 * (1 - smooth(0.02, 0.20, e)))


def far_peaks():
    """Sharp white mountains on the horizon."""
    rnd = random.Random(5)
    tips = [rnd.uniform(0.35, 1.0) for _ in range(80)]

    def high(a):
        k = (a % TAU) / TAU * 34
        i, t = int(k) % 34, k % 1
        return 24 + 44 * tips[i] * (1 - abs(2 * t - 1)) ** 1.1

    def colour(a, v):
        k = (a % TAU) / TAU * 34 % 1
        lit = 1.0 if (k < 0.5) == (math.sin(a - SUN) > 0) else 0.0
        return mix(mix("#a9b8e4", "#c3cdf0", lit), mix("#dbe6fb", "#fff6ea", lit), smooth(0.2, 0.7, v))
    return ridge(306, high, colour, count_=272)


STANDS = [(16, 1, 10.0), (38, -1, 8.0), (906, 1, 9.0), (262, 1, 8.0), (520, 1, 8.0)]
CABINS = [(62, 1, 11.0, 1.1), (135, 1, 10.0, 1.05), (842, -1, 10.0, 1.1), (880, -1, 10.5, 1.0), (345, 1, 10.0, 1.05), (560, 1, 10.0, 1.1)]
IGLOOS = [(96, 1, 9.5, 3.8), (222, -1, 9.0, 3.6), (816, 1, 9.5, 3.6)]
LIGHTS = [28, 896]
ARCHES = [(118, 0), (384, 1), (838, 0)]


def main():
    reset()
    things.DETAIL[0] = 0.5
    world = World(track, pieces=10, floors=4)
    rnd = random.Random(31)
    seats, clear = [], [(POOL[0], POOL[1], POOL[2] + 1), (FALL[0], FALL[1] - 3, 6.0)]

    def ground(x, z):
        gap, _, level = track.gaps([(x, z)])
        return height(x, z, max(0.0, gap[0] - 0.3), level[0])

    def flat(x, z, r=2.0):
        ys = [ground(x + r * math.cos(q), z + r * math.sin(q)) for q in np.linspace(0, TAU, 5)[:-1]] + [ground(x, z)]
        return max(ys) - min(ys) < 0.55 * r
    road(world, surface, [("edge", 0.35, 0.22, "#ffffff", 0, 0)], shoulder="#a8c2ea", step=2.8, columns=7, cut_colour=ice_floor, sides=("#5fb4f0", "#d6f2ff", "#9a7cf0"), checks=("#ffffff", "#3f4a70"), arrows="#5fa8ff")
    wooden_fence(world)
    # the shortcut
    cave(world, clear)
    frost.tip(world, ("#5fb8ff", "#ffffff", "#a37cf6", "#ffffff"))
    frost.road_arrows(world, [8, 16, 24, 32, 40, 48], colour="#7a5cf0", light="#c9b4ff")
    frost.road_arrows(world, [60, 70, 80, 90], colour="#ffffff", light="#ffffff", size=0.8)
    CAVE_CLEAR[0] = len(clear)
    crags(world, ground, clear)
    # the wall of rock beside the waterfall
    for k, (x0, x1) in enumerate(((-68, -48), (-48, -26), (-14, 4), (4, 20))):
        xs = np.linspace(x0, x1, 10)
        line = [(x, CLIFF - 2.0 * lump(x * 0.13, 0.4) * smooth(8, 16, abs(x - FALL[0])), x) for x in xs]
        crag(world, [(x, 0.5, z + 1.4) for x, z, _ in line], [(x, ground(x, z - 4.5) + 0.3, z - 1.0) for x, z, _ in line], 880, 70 + k, 4)
        clear += [(x, z, 3.0) for x, z, _ in line]
    # rocks that stand beside the road
    for k, (s0, s1, side, out, high) in enumerate(((306, 340, 1, 5.0, 5.0), (444, 466, 1, 5.5, 5.5), (488, 516, 1, 5.0, 4.5), (584, 606, -1, 5.0, 3.6), (150, 172, -1, 4.0, 2.2), (726, 752, 1, 5.5, 3.2), (240, 258, -1, 5.0, 3.0), (411, 439, 1, 7.4, 10.5))):
        ss = np.linspace(s0, s1, max(5, round((s1 - s0) / 2.0)))
        feet, tops = [], []
        for i, s in enumerate(ss):
            up = high * (0.12 + 0.88 * math.sin(math.pi * i / (len(ss) - 1))) * (1 + 0.25 * lump(s * 0.6, k))
            x, z = track.beside(s, side, out - 1.2 * math.sin(math.pi * i / (len(ss) - 1)))
            u, w = track.beside(s, side, out + 2.0)
            feet.append((x, ground(x, z) - 0.9, z))
            tops.append((u, ground(x, z) + up, w))
            clear.append((u, w, 3.4))
        crag(world, feet, tops, (s0 + s1) / 2, 90 + k, 5, ground)
    # the mountains
    peak(world, 78, -122, 50, 66, 13, 3)
    peak(world, 2, -168, 42, 42, 12, 7, around=30, rows=8)
    peak(world, 150, -62, 34, 32, 9, 11, around=26, rows=7)
    peak(world, -150, -120, 34, 36, 3, 5, around=26, rows=7)
    # waterfalls
    frozen_fall(world, FALL[0], FALL[1], 0.0, 9.5, ground(FALL[0], FALL[1] - 5.5) + 0.1, POOL[3], 880, 3)
    x, z = track.beside(425, 1, 5.2)
    y = track.at(425)[1]
    frozen_fall(world, x, z, track.yaw(425, 1), 8.0, y + 9.0, y - 0.4, 425, 5)
    clear.append((x, z, 6.0))
    town.stands(world, STANDS, seats, clear)
    for s, k in ARCHES:
        ice_arch(world, s, clear, ((BLUE, BLUE_LIGHT), (VIOLET, VIOLET_LIGHT))[k])
    for s, side, out, size in CABINS:
        x, z = track.beside(s, side, out)
        clear.append((x, z, 5.0 * size))
        world.add(town.cabin(x, z, track.yaw(s, side) + 0.3 * math.sin(s), size, y=min(ground(x, z), track.at(s)[1]) - 0.1, wood=("#b06a42", "#a8603f", "#bb7748")[s % 3]), s, "cabin", coarse=town.cabin_far(x, z, track.yaw(s, side) + 0.3 * math.sin(s), size, min(ground(x, z), track.at(s)[1]) - 0.1))
    for s, side, out, size in IGLOOS:
        x, z = track.beside(s, side, out)
        clear.append((x, z, 1.3 * size))
        world.add(town.snow_house(x, z, track.yaw(s, side) + 0.4 * math.sin(s * 1.3), size, ground(x, z) - 0.15), s, "igloo", ("frame", "small", "cap", "brick", "rim"))
    for s in LIGHTS:
        lights(world, s)
        for side in (-1, 1):
            clear.append((*track.beside(s, side, 1.7), 0.8))
    for i, s in enumerate(range(10, 924, 52)):
        side = -1 if i % 2 else 1
        x, z = track.beside(s, side, 1.9)
        if track.gap(x, z) > 1.0 and all(math.hypot(x - a, z - b) > q + 0.6 for a, b, q in clear):
            clear.append((x, z, 1.0))
            world.add(lantern(x, z, ground(x, z)), s, "lantern", coarse=lantern_far(x, z, ground(x, z)))
    # crystals beside the road, more of them the higher it goes
    for i, s in enumerate((205, 236, 292, 326, 366, 402, 446, 482, 540, 585, 612, 676, 724, 792)):
        side = 1 if i % 3 else -1
        x, z = track.beside(s, side, 2.6 + (i % 3))
        if track.gap(x, z) > 1.6 and all(math.hypot(x - a, z - b) > q + 1.2 for a, b, q in clear):
            clear.append((x, z, 1.8))
            world.add(frost.crystals(x, z, ground(x, z), 1.3 + 0.5 * (i % 2), i), s, "crystal")
    x, z = POOL[0] + 11, FALL[1] + 2
    world.add(frost.crystals(x, z, ground(x, z), 1.8, 4), 890, "crystal")
    # stones: along the faces of rock and between the roads
    spots = places(world, 70, 3.0, 17.0, (1.0, 2.6), 14, clear=clear, apart=1.1)
    spots.sort(key=lambda q: flat(q[0], q[1], 2.5))
    for i, (x, z, r) in enumerate(spots[:30]):
        if track.gap(x, z) < r * 1.25 + 0.8:
            r = max(0.7, (track.gap(x, z) - 0.8) / 1.25)
        clear.append((x, z, r))
        world.add(boulder(x, z, ground(x, z) - 0.3 * r, r, i, rnd.uniform(0.8, 1.2)), None, "stone")
    for i, q in enumerate((-11.5, -8.0, 8.5, 12.0)):  # beside the waterfall
        x, z = FALL[0] + q, FALL[1] - 0.5 + rnd.random()
        world.add(boulder(x, z, 0.8, 2.6 + 0.8 * rnd.random(), 50 + i, 1.5), 885, "stone")
    trees = [q for q in places(world, 90, 3.4, 16.0, (1.4, 2.5), 3, clear=clear) if flat(q[0], q[1])]
    trees = [q for q in trees if rnd.random() < 1.1 - 0.05 * ground(q[0], q[1])][:33]
    print("model   trees:", len(trees))
    for i, (x, z, k) in enumerate(trees):
        green, y = ("#2f8f6a", "#3aa06c", "#2c8379")[i % 3], ground(x, z) - 0.15
        shade.add(x, z, 1.6 * k, 0.55)
        world.add(fir(x, z, k, green, y), track.near(x, z)[0], "tree", coarse=fir(x, z, k, green, y, True))
    clear += [(x, z, k) for x, z, k in trees]
    for x, z, k in places(world, 74, 18.0, 70.0, (1.8, 3.2), 5, clear=clear + [(78, -122, 42), (2, -168, 34), (150, -62, 28), (-150, -120, 28)], apart=1.0):
        if flat(x, z, 3.0):
            shade.add(x, z, 1.4 * k, 0.4)
            world.add(fir(x, z, k, "#4d9c86", ground(x, z) - 0.7, True), None, "wood")
    for s, side, out in ((52, -1, 4.0), (176, 1, 4.0), (310, -1, 4.0), (860, 1, 4.0)):
        x, z = track.beside(s, side, out)
        if all(math.hypot(x - a, z - b) > q + 0.8 for a, b, q in clear):
            world.add(move(things.snowman_parts(), x, z, track.yaw(s, side), 1.6, ground(x, z)), s, "snowman", True)
            shade.add(x, z, 1.5, 0.5)
    for x, z, r in places(world, 24, 2.2, 9.0, (0.7, 1.6), 9, clear=clear):
        world.add(paint(blob("heap", (r * 1.35, r, r * 0.5), (x, -z, ground(x, z)), M(C(SNOW)), around=8, rings=4)), None, "heap", True)
    ring = [(POOL[0] + POOL[2] * math.cos(q), POOL[1] + POOL[2] / 1.15 * math.sin(q)) for q in np.linspace(0, TAU, 28, endpoint=False)]
    frost.cracks(world, POOL[3] + 0.03, lambda x, z: math.hypot(x - POOL[0], (z - POOL[1]) * 1.15) < POOL[2] - 1, (POOL[0] - 12, POOL[0] + 12, POOL[1] - 11, POOL[1] + 11), 9)

    def spacing(x, z, gap):
        """Fine where the ground is steep."""
        wish = min(22.0, max(3.2, 1.8 + 0.40 * gap))
        if 3 < gap < 40 and wish > 3.4:
            ys = [height(x + dx, z + dz, gap, 0.0) if gap > 2 else 0.0 for dx, dz in ((3, 0), (-3, 0), (0, 3), (0, -3))]
            if max(ys) - min(ys) > 2.2:
                return 3.2
        return wish
    land(world, height, snow, (-215, 215, -225, 200), [ring], step=2.8, spacing=spacing)
    world.horizon(town.horizon(morning, SUN, town.clouds(SUN, ("#dbe8fb", "#ffe6cc"), ("#eef5ff", "#fff3e2"), ("#ffffff", "#ffffff")), (("#b9cbee", "#c9d8f4"), ("#cfdff7", "#dbe7fa"), ("#a9c6e4", "#7fa9c8")), "#ffe9c8"))
    world.horizon(far_peaks())
    # the last lap
    frost.northern_lights(world, "LateLightsA", 2.3, 4.1, morning, tones=("#3dffb0", "#36c8ff", "#9a5cff"), low=0.22, high=0.22, seed=2)
    frost.northern_lights(world, "LateLightsB", 0.8, 2.0, morning, tones=("#ff8be0", "#7a8cff", "#3dffc0"), low=0.22, high=0.18, seed=5)
    frost.lantern_row(world, "LateLanterns", track.n - 58, track.n - 8, 16.5, out=2.4)
    for i, (s, side, out) in enumerate(((78, 1, 8.0), (478, 1, 9.0))):
        x, z = track.beside(s, side, out)
        frost.snowflake(world, "LateFlake%d" % i, x, z, ground(x, z), track.yaw(s - 14) + math.pi, 3.8, 9.0, ("#7a4cf0", "#1f9cf4")[i], ("#efe6ff", "#e2f8ff")[i])
    for i, (x, y, z, size, tones) in enumerate(((40, 42, 5, 11, ("#ff4f8f", "#ffb81f")), (-30, 44, -40, 12, ("#7a3cff", "#1fb0ff")))):
        frost.firework(world, "LateSpark%d" % i, x, y, z, size, tones, i + 1)
    world.save({"seats": seats, "fans": 0.10, "fan_size": 1.35,
                "sky": {"top": "#3f86e0", "horizon": "#e4f0fb", "ground": "#d3e4f8"},
                "sun": {"color": "#fff0d6", "energy": 0.74, "yaw": SUN, "pitch": -0.66}, "ambient": {"color": "#c6daff", "energy": 0.66},
                "fog": {"color": "#d5e7fa", "density": 0.36, "begin": 70, "end": 290},
                "dust": "#ffffff", "road": "snow"})


if __name__ == "__main__":
    main()
