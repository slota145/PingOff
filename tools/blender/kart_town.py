"""The snowy penguin town at sunset for the kart race (docs/references/kart_tracks.jpg, top left): assets/models/kart/world_town.glb and .json.
A frozen lake in the middle, igloos and log houses with warm windows, strings of lights over the road, a stone bridge over the inlet of the lake;
the shortcut runs over the ice. kart_village.py and kart_mountain.py use the houses, lanterns, trees and the sky of this file.
The shared kit and the names of the nodes: kart_road.py, gates, arrows and the things of the last lap: kart_frost.py. Usage: tools/blender/build.sh kart_town.py"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import football_things as things  # noqa: E402
import kart_frost as frost  # noqa: E402
from kart_road import (C, M, TAU, Track, World, blob, box, cap_line, cloth_barrier, dome, land, log, lump, mix, move, outward, paint, places, raw, reset, rgb, ridge,  # noqa: E402
                       ring, road, sheet, skirt, smooth, tube, turn_at, turned)
from stadium_snow import Shade, fence, igloo, pennants, stand  # noqa: E402

SNOW, SNOW_LOW = "#ffffff", "#aebdf2"
CLOTH = ("#ffd35c", "#5fd6d0", "#ff8dbb", "#5fd6d0")
WARM, BULB = "#ffce6b", "#ffe9a8"
PLANK, PLANK_DARK = "#b9794e", "#925a3a"
ICE = -1.27                     # the height of the frozen lake
BRIDGE = 249                    # the middle of the bridge along the lap
SPAN, FOOT = 5.0, 9.0           # half of the arch and of the whole bridge
SUN = 1.95                      # where the sun sets: angle from +z to +x

track = Track("town")
shade, warm = Shade(), Shade()


# --- the lake and its inlet ---

def _main_gap(x, z):
    """How far from the edge of the main road, whatever the shortcut does."""
    a = track.all
    return float((np.hypot(a[:, 0] - x, a[:, 2] - z) - a[:, 5]).min())


def _cut_gap(x, z):
    """How far from the part of the shortcut that lies on the land."""
    a = track.cut.all[track.cut.y > -0.66]
    return float((np.hypot(a[:, 0] - x, a[:, 2] - z) - a[:, 5]).min())


def _lake():
    """The shore: as far from the middle as the main road allows, and closer to it where the shortcut crosses the ice."""
    cx, cz, n = 12.0, 14.0, 144
    far = []
    for k in range(n):
        a = TAU * k / n
        r = 8.0
        while r < 112:
            x, z = cx + r * math.cos(a), cz + r * math.sin(a)
            east = smooth(62, 84, x) * smooth(6, 22, z)
            if _main_gap(x, z) < (15.5 + 3.5 * lump(k * 0.21, 1.0)) * (1 - east) + 6.5 * east or _cut_gap(x, z) < 3.4 or (r > 66 and east < 0.05):
                break
            r += 0.5
        far.append(r)
    far = np.array(far)
    for _ in range(3):
        far = (np.roll(far, 1) + far * 2 + np.roll(far, -1)) / 4
    return cx, cz, far


LAKE = _lake()
_b = track.at(BRIDGE)
_w = track.way(BRIDGE)
ACROSS = (-_w[1], _w[0])        # out of the lake, to the right of the road


def lake_line(grow=0.0):
    cx, cz, far = LAKE
    n = len(far)
    return [(cx + (r + grow) * math.cos(TAU * k / n), cz + (r + grow) * math.sin(TAU * k / n)) for k, r in enumerate(far)]


def _pond():
    """The lake goes on behind the shortcut: middle, direction, half lengths of an oval."""
    s, cut = (ON_ICE[0] + ON_ICE[1]) / 2, track.cut
    x, _, z = cut.at(s, -cut.side * 2.2)
    return x, z, cut.way(s), 17.5, 10.0


ON_ICE = (55.0, 90.0)           # metres of the shortcut on the frozen lake
POND = _pond()


def pond_line(grow=0.0):
    x, z, (wx, wz), a, b = POND
    return [(x + wx * (a + grow) * math.cos(q) - wz * (b + grow) * math.sin(q), z + wz * (a + grow) * math.cos(q) + wx * (b + grow) * math.sin(q)) for q in np.linspace(0, TAU, 36, endpoint=False)]


def river_wide(t):
    """Half of the width of the inlet, t metres outside of the middle of the road."""
    return SPAN - 0.3 + 0.8 * smooth(9, 25, abs(t)) + 0.6 * lump(t * 0.25, 2.0) * smooth(9, 14, abs(t))


def river_line(grow=0.0):
    ts = [q for q in np.arange(-46, 41, 2.5)]
    one = [(_b[0] + ACROSS[0] * t + _w[0] * (river_wide(t) + grow), _b[2] + ACROSS[1] * t + _w[1] * (river_wide(t) + grow)) for t in ts]
    two = [(_b[0] + ACROSS[0] * t - _w[0] * (river_wide(t) + grow), _b[2] + ACROSS[1] * t - _w[1] * (river_wide(t) + grow)) for t in ts]
    end = [(_b[0] + ACROSS[0] * (43 + grow) + _w[0] * q, _b[2] + ACROSS[1] * (43 + grow) + _w[1] * q) for q in (3, 0, -3)]
    return one + end + two[::-1]


def shore(x, z):
    """Metres from the shore: below zero on the ice."""
    cx, cz, far = LAKE
    a = math.atan2(z - cz, x - cx) % TAU
    r = np.interp(a / TAU * len(far), range(len(far) + 1), [*far, far[0]])
    d = math.hypot(x - cx, z - cz) - r
    px, pz, (wx, wz), long, wide = POND
    d = min(d, (math.hypot(((x - px) * wx + (z - pz) * wz) / long, ((z - pz) * wx - (x - px) * wz) / wide) - 1) * wide)
    t = (x - _b[0]) * ACROSS[0] + (z - _b[2]) * ACROSS[1]
    v = abs((x - _b[0]) * _w[0] + (z - _b[2]) * _w[1])
    if t > -46:
        d = min(d, v - river_wide(t) if t < 40 else math.hypot(max(0, v - 3), t - 40) - 3)
    return d


def height(x, z, gap, level):
    a = math.atan2(z, x)
    y = level + 0.35 * smooth(1, 8, gap) * lump(x * 0.16 + z * 0.13, 1.0) + 0.25 * smooth(0.5, 3, gap)
    outside_ = smooth(16, 90, gap) * (0 if track.gap(0, 0) < 0 else 1)
    if (x - LAKE[0]) ** 2 / 100 ** 2 + (z - LAKE[1]) ** 2 / 80 ** 2 > 0.35:
        y += outside_ * (15 + 8 * math.sin(a * 5 + 1) * math.sin(a * 3 + 0.4))
    d = shore(x, z)
    if d < 11:
        k = smooth(-0.6, 9.0 if gap > 6 else 4.0, d)
        y = (ICE + 0.25) * (1 - k) + y * k
    return ICE if d < 0.05 else max(y, ICE + 0.22)


def snow(x, z, gap, y, n):
    d = shore(x, z)
    if d < 0.06:  # the ice: lilac blue like the sky, paler scratches, snow drifting over it
        c = mix("#5f97e2", "#a5cbf8", 0.5 + 0.5 * math.sin(x * 0.21 + 1.3 * math.sin(z * 0.17)) * math.sin(z * 0.24 + 0.6))
        c = mix(c, "#e9b9e2", 0.45 * smooth(0.2, 0.9, math.sin(x * 0.09 - z * 0.05 + 1.0)))
        return mix(c, "#d6e6ff", 0.7 * smooth(-3.0, -0.2, d))
    return snow_land(x, z, gap, n, SUN)


def snow_land(x, z, gap, n, sun, low=SNOW_LOW, dark="#94a6ea", bright="#ffd7c9", far="#dcd0f2"):
    """Snow with soft shadows, warm light in front of the windows and a glow where the sun shines on it."""
    c = mix("#ffffff", low, 0.60 * (1 - smooth(0.3, 2.6, gap)) + 0.75 * shade.at(x, z) + 0.35 * max(0.0, lump(x * 0.3 + z * 0.5, 2.0) * lump(x * 0.2 - z * 0.27, 0.7)))
    c = mix(c, dark, 0.6 * smooth(0.02, 0.35, 1 - n[1]))
    c = mix(c, bright, 0.45 * max(0.0, n[0] * math.sin(sun) + n[2] * math.cos(sun)) * 3)
    c = mix(c, "#ffcf86", 0.75 * warm.at(x, z))
    return mix(c, far, 0.7 * smooth(45, 120, gap))


def snow_road(s, u, h, ramps, n, high):
    """Packed snow with the soft curves of many wheels."""
    v = u / h
    c = mix("#e3edff", "#bcd0f8", 0.30 + 0.7 * smooth(0.72, 1.0, abs(v)))
    a = math.sin(u * 1.9 + 1.6 * math.sin(s * 0.045) + 0.5 * math.sin(s * 0.11))
    b = math.sin(u * 3.3 - 2.0 * math.sin(s * 0.031 + 1))
    c = mix(c, "#adc4f6", 0.6 * smooth(0.35, 1.0, a) + 0.25 * smooth(0.5, 1, b))
    c = mix(c, "#ffffff", 0.75 * smooth(0.45, 1.0, -a))
    for r in ramps:  # the way up can be seen: blue at the foot, white at the edge
        t = 1 - ((r - s) % n) / high
        if -0.05 <= t <= 1:
            c = mix(mix("#8fb4f2", "#ffffff", smooth(0.0, 0.95, t)), c, 0.25)
    return c


def surface(s, u, h):
    return snow_road(s, u, h, track.ramps, track.n, track.ramp[0])


def ice_road(s, u, h):
    """The shortcut: snow at both ends, in between smooth swept ice, darker than the lake, with white scratches of skates."""
    v = u / h
    c = mix("#7fb2f0", "#a9d4fb", 0.5 + 0.5 * math.sin(s * 0.33 + 1.5 * math.sin(u * 0.5)))
    c = mix(c, "#e6f4ff", 0.75 * smooth(0.55, 1.0, math.sin(u * 1.5 + 1.8 * math.sin(s * 0.09))))
    c = mix(c, "#f2f8ff", 0.8 * smooth(0.7, 1.0, abs(v)))
    on = smooth(ON_ICE[0] - 6, ON_ICE[0] + 1, s) * (1 - smooth(ON_ICE[1] - 1, ON_ICE[1] + 6, s))
    under = snow_road(track.cut.on(s), u, h, (), 1, 1)
    return mix(mix(under, "#bfe0fb", 0.35 * smooth(track.cut.split_ - 6, track.cut.split_ + 6, s)), c, on)


# --- the bridge ---

def bridge(world):
    """Stone sides with an arch, and a white railing that swings over it like a bow."""
    stone, dark, light = "#a9b7e6", "#7484c4", "#e4eaff"
    parts = []
    base = ICE - 0.3
    for side in (-1, 1):
        def at(s, y, out):
            x, _, z = track.at(BRIDGE + s, side * (track.half(BRIDGE + s) + out))
            return x, y, z
        top = lambda s: track.at(BRIDGE + s)[1] - 0.05  # noqa: E731
        arch = lambda s: ICE + math.sqrt(max(0.0, 1 - (s / SPAN) ** 2)) * (top(0) - 0.75 - ICE) if abs(s) < SPAN else base  # noqa: E731
        cuts = [-FOOT, -7.3, -5.8, -SPAN - 1e-3] + [SPAN * math.sin(q) for q in np.linspace(-math.pi / 2, math.pi / 2, 13)] + [SPAN + 1e-3, 5.8, 7.3, FOOT]
        verts, faces, colors = [], [], []
        rnd = random.Random(4)
        for a, b in zip(cuts, cuts[1:]):
            if b - a < 0.01:
                continue
            for row in range(5):
                k = len(verts)
                tone = mix(stone, dark, rnd.uniform(0, 0.45))
                for s, v in ((a, row / 5), (b, row / 5), (b, (row + 1) / 5), (a, (row + 1) / 5)):
                    lo = arch(s)
                    verts.append(at(s, lo + (top(s) - lo) * v, 0.62))
                    colors.append(tone * (0.7 + 0.3 * v))
                q = (k, k + 1, k + 2, k + 3)
                faces.append(q if side > 0 else q[::-1])
        parts.append(raw(verts, faces, colors, soft=False))
        rim = [at(SPAN * math.sin(q) * 1.04, ICE + math.cos(q) * (top(0) - 0.72 - ICE), 0.66) for q in np.linspace(-math.pi / 2, math.pi / 2, 13)]
        parts.append(paint(tube("rim", [(x, -z, y) for x, y, z in rim], 0.24, M(C(light)), around=5, steps=1)))
        # the railing: from post to post, higher in the middle
        bow = lambda s: 1.15 + 1.25 * math.cos(s / FOOT * math.pi / 2)  # noqa: E731
        ss = np.linspace(-FOOT, FOOT, 13)
        for low, r, c in ((0.0, 0.18, light), (-0.62, 0.11, stone), (None, 0.20, stone)):
            way = [at(s, track.at(BRIDGE + s)[1] + (bow(s) + low if low is not None else 0.08), 0.40) for s in ss]
            parts.append(paint(tube("rail", [(x, -z, y) for x, y, z in way], r, M(C(c)), around=6, steps=1)))
        parts.append(cap_line([(x, -z, y + 0.17) for x, y, z in (at(s, track.at(BRIDGE + s)[1] + bow(s), 0.40) for s in ss)], 0.20, SNOW, seed=side))
        for s in np.linspace(-FOOT, FOOT, 17):
            foot = at(s, track.at(BRIDGE + s)[1], 0.34)
            parts.append(paint(log((foot[0], -foot[2], foot[1]), (foot[0], -foot[2], foot[1] + bow(s)), 0.10, C(light), 5)))
        for s in (-FOOT, FOOT):
            x, y, z = at(s, track.at(BRIDGE + s)[1], 0.75)
            parts.append(paint(turned([(0.55, -1.0), (0.52, 1.7), (0.66, 1.75), (0.62, 2.0)], C(stone), 8), "paint"))
            move(parts[-1:], x, z, 0, 1, y)
            parts.append(paint(blob("ball", (0.62, 0.62, 0.55), (x, -z, y + 2.25), M(C(SNOW)), around=8, rings=5)))
    # below the road
    n = 10
    verts, faces, colors = [], [], []
    for i in range(n + 1):
        q = math.pi * (i / n - 0.5)
        for side in (-1, 1):
            s = SPAN * math.sin(q)
            x, _, z = track.at(BRIDGE + s, side * (track.half(BRIDGE) + 0.6))
            verts.append((x, ICE + math.cos(q) * (track.at(BRIDGE)[1] - 0.8 - ICE), z))
            colors.append(mix(dark, "#3d468c", 0.4 + 0.3 * math.cos(q)))
    faces = [(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2) for i in range(n)]
    faces += [f[::-1] for f in faces]
    parts.append(raw(verts, faces, colors, soft=False))
    h = track.half(BRIDGE) + 1
    world.floor([track.at(BRIDGE + s, u, ICE - 0.02 - track.at(BRIDGE + s)[1]) for s in (-SPAN - 1, SPAN + 1) for u in (-h, h)], [(0, 1, 3, 2)], ["#7f93d8"] * 4)
    for p in parts:
        p.name = "bridge"
    world.add(parts, BRIDGE, "bridge")


# --- houses ---

def window(parts, x, y, z, w, h, turn=0.0, frame="#7b472e", round_=False):
    """A warm window with a cross and snow on its sill; built at (x, y) on a wall that looks to -Y, then turned round the house."""
    own = []
    if round_:
        own.append(paint(tube("frame", [(x + w * math.cos(a), y - 0.06, z + w * math.sin(a)) for a in np.linspace(0, TAU, 10, endpoint=False)], 0.10, M(C(frame)), around=5, steps=1, closed=True, up=(0, 1, 0))))
        own.append(paint(turned([(w, 0.0), (0.01, 0.02)], C(WARM), 10), "glow", lambda p, n, c: mix(c, "#fff3b8", 1 - math.hypot(p.x, p.y) / w)))
        own[-1].data.transform(_face(x, y - 0.05, z))
        w = h = w * 1.9
    else:
        own.append(raw([(x - w / 2, z - h / 2, -y + 0.05), (x + w / 2, z - h / 2, -y + 0.05), (x + w / 2, z + h / 2, -y + 0.05), (x - w / 2, z + h / 2, -y + 0.05), (x, z - h * 0.1, -y + 0.06)],
                       [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], [WARM, WARM, "#ffc35c", "#ffc35c", "#fff3b8"], "glow"))
        for sx in (-1, 1):
            own.append(paint(box((0.13, 0.16, h + 0.2), (x + sx * w / 2, y - 0.05, z), C(frame))))
        for sz in (-1, 1):
            own.append(paint(box((w + 0.3, 0.2, 0.14), (x, y - 0.06, z + sz * h / 2), C(frame if sz > 0 else SNOW))))
    own.append(paint(box((0.08, 0.10, h), (x, y - 0.06, z), C(frame))))
    own.append(paint(box((w, 0.10, 0.08), (x, y - 0.06, z), C(frame))))
    for p in own:
        p.name = "small"
    parts += move(own, 0, 0, turn)


def _face(x, y, z):
    from mathutils import Matrix
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.pi / 2, 4, "X")


def cabin(x, z, turn, size=1.0, wood="#b06a42", dark="#7d452c", y=0.0, big=(6.4, 5.2)):
    """A house of logs under a thick roof of snow; the door looks to the front."""
    w, d = big
    high, top = 2.7, 5.6
    parts = []
    verts, faces, colors = [], [], []
    rows = 7
    for a, b, wide in (((-w / 2, -d / 2), (w / 2, -d / 2), True), ((w / 2, -d / 2), (w / 2, d / 2), False), ((w / 2, d / 2), (-w / 2, d / 2), True), ((-w / 2, d / 2), (-w / 2, -d / 2), False)):
        out = (0, -1) if a[1] == b[1] and a[1] < 0 else (0, 1) if a[1] == b[1] else (1, 0) if a[0] > 0 else (-1, 0)
        for r in range(rows):
            z0, z1 = -0.5 + (high + 0.5) * r / rows, -0.5 + (high + 0.5) * (r + 1) / rows
            k = len(verts)
            for h, q, tone in ((z0, 0.0, 0.62), ((z0 + z1) / 2, 0.13, 1.05), (z1, 0.0, 0.62)):
                for p in (a, b):
                    verts.append((p[0] + out[0] * q, h, -(p[1] + out[1] * q)))
                    colors.append(mix(wood, dark, 0.35 * (r % 2)) * tone)
            faces += [(k, k + 1, k + 3, k + 2), (k + 2, k + 3, k + 5, k + 4)]
    parts.append(raw(verts, faces, colors))
    for s in (-1, 1):  # the gables: planks
        verts, colors, faces = [], [], []
        for i in range(8):
            for e in (0, 1):
                u = -w / 2 + w * (i + e) / 8
                for h in (high, high + (top - high) * (1 - abs(u) / (w / 2)) + 0.01):
                    verts.append((u, h, s * d / 2))
                    colors.append(mix(wood, dark, 0.75 * (i % 2)) * (0.8 if h == high else 0.95))
            k = i * 4
            q = (k, k + 2, k + 3, k + 1)
            faces.append(q if s > 0 else q[::-1])
        parts.append(raw(verts, faces, colors, soft=False))
    for sx in (-1, 1):  # crossed ends of the logs
        for sy in (-1, 1):
            for r in range(4):
                h = 0.15 + r * 0.72
                parts.append(paint(log((sx * (w / 2 + 0.36), sy * d / 2, h), (sx * (w / 2 - 0.2), sy * d / 2, h), 0.19, C(wood), 5)))
    # the roof: a board below, snow above that hangs over it
    long = d / 2 + 0.75
    tilt = (top - high) / (w / 2)
    for s in (-1, 1):
        board = [(0.0, top + 0.05), (s * (w / 2 + 0.75), high - 0.75 * tilt + 0.05)]
        for lift, c, over in ((0.0, dark, 0.0),):
            v = [(board[0][0], board[0][1], long), (board[1][0], board[1][1], long), (board[1][0], board[1][1], -long), (board[0][0], board[0][1], -long)]
            v += [(p[0], p[1] - 0.22, p[2]) for p in v]
            f = [(0, 1, 2, 3), (7, 6, 5, 4), (4, 5, 1, 0), (5, 6, 2, 1), (6, 7, 3, 2)]
            parts.append(raw([v[i] for q in f for i in q], [tuple(range(i * 4, i * 4 + 4)) if s > 0 else tuple(range(i * 4 + 3, i * 4 - 1, -1)) for i in range(5)], [c] * 20, soft=False))
    cross = [(-w / 2 - 0.95, high - 0.85 * tilt + 0.02), (-w / 2 - 1.0, high - 0.85 * tilt + 0.40), (-w * 0.3, high + (top - high) * 0.40 + 0.72), (0.0, top + 0.62),
             (w * 0.3, high + (top - high) * 0.40 + 0.72), (w / 2 + 1.0, high - 0.85 * tilt + 0.40), (w / 2 + 0.95, high - 0.85 * tilt + 0.02)]
    verts, colors, faces = [], [], []
    lengths = [-long - 0.12, -long * 0.6, 0, long * 0.6, long + 0.12]
    for i, v in enumerate(lengths):
        for j, (u, h) in enumerate(cross):
            low = 0.10 * lump(v * 2.0 + j, x) if j in (0, 6) else 0.0
            verts.append((u, h + low - (0.12 if i in (0, 4) and 0 < j < 6 else 0), v))
            colors.append(mix(SNOW, SNOW_LOW, 0.75 if j in (0, 6) else 0.15))
    m = len(cross)
    faces = [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(4) for j in range(m - 1)]
    parts.append(raw(verts, faces, colors))
    for i, v in ((0, lengths[0]), (4, lengths[-1])):  # the thick front edge of the snow
        k, verts, colors, faces = 0, [], [], []
        for j, (u, h) in enumerate(cross):
            under = high + (top - high) * (1 - abs(u) / (w / 2)) + 0.05
            verts += [(u, h - (0.12 if 0 < j < 6 else 0) + (0.10 * lump(v * 2.0 + j, x) if j in (0, 6) else 0), v), (u * 0.985, max(under, h - 0.75) - 0.03 if 0 < j < 6 else h - 0.05, v)]
            colors += [mix(SNOW, SNOW_LOW, 0.25), mix(SNOW, SNOW_LOW, 0.7)]
        q = [(j * 2, j * 2 + 1, j * 2 + 3, j * 2 + 2) for j in range(m - 1)]
        parts.append(raw(verts, q if v > 0 else [f[::-1] for f in q], colors, soft=False))
    # the chimney, the door, the windows
    parts.append(paint(box((0.95, 0.95, 2.6), (w * 0.27, 0.6, 5.0), C("#a08a9e")), tint=lambda p, n, c: c * (0.85 + 0.2 * (math.sin(p.z * 9) > 0))))
    parts.append(paint(box((1.2, 1.2, 0.25), (w * 0.27, 0.6, 6.3), C("#7f6c84"))))
    parts.append(paint(blob("cap", (0.66, 0.66, 0.26), (w * 0.27, 0.6, 6.45), M(C(SNOW)), around=7, rings=4)))
    parts.append(paint(box((1.25, 0.16, 2.0), (0, -d / 2 - 0.12, 1.0), C("#8a4b30")), tint=lambda p, n, c: c * (1.15 if n.y < -0.5 else 0.8)))
    parts.append(paint(box((1.6, 0.12, 0.22), (0, -d / 2 - 0.16, 2.1), C(dark))))
    parts.append(paint(blob("knob", (0.08, 0.08, 0.08), (0.42, -d / 2 - 0.24, 0.95), M(C("#ffc93c")), around=5, rings=3)))
    parts.append(paint(box((2.2, 1.0, 0.24), (0, -d / 2 - 0.6, 0.02), C(SNOW))))
    for s in (-1, 1):
        window(parts, s * w * 0.32, -d / 2 - 0.12, 1.45, 1.05, 1.05)
    window(parts, 0, -d / 2, 3.75, 0.52, 0, round_=True)
    for t in (1, -1):
        window(parts, 0, -w / 2 - 0.12, 1.45, 1.3, 1.1, turn=t * math.pi / 2)
    shade.add(x, z, 4.4 * size, 0.55)
    warm.add(*turn_at(x, z, turn, 0, 5.0 * size), 3.2 * size, 0.8)
    return move(parts, x, z, turn, size, y)


def cabin_far(x, z, turn, size=1.0, y=0.0, wood="#a5643f"):
    """The same from far away."""
    w, d, high, top = 6.4, 5.2, 2.7, 5.6
    verts, faces, colors = [], [], []

    def flat(pts, *tones):
        k = len(verts)
        verts.extend(pts)
        colors.extend(tones if len(tones) == len(pts) else [tones[0]] * len(pts))
        faces.append(tuple(range(k, k + len(pts))))
    for s in (-1, 1):
        front = [(-w / 2, -0.5, d / 2), (w / 2, -0.5, d / 2), (w / 2, high, d / 2), (0, top, d / 2), (-w / 2, high, d / 2)]
        flat([(s * a, b, s * c) for a, b, c in front], wood)
        flat([(s * w / 2, -0.5, s * d / 2), (s * w / 2, -0.5, -s * d / 2), (s * w / 2, high, -s * d / 2), (s * w / 2, high, s * d / 2)], rgb(wood) * 0.85)
        flat([(s * 0, top + 0.6, s * (d / 2 + 0.8)), (s * (w / 2 + 1), high - 0.4, s * (d / 2 + 0.8)), (s * (w / 2 + 1), high - 0.4, -s * (d / 2 + 0.8)), (s * 0, top + 0.6, -s * (d / 2 + 0.8))], SNOW)
        gable = [(-w / 2 - 1, high - 0.4), (0, top + 0.1), (w / 2 + 1, high - 0.4), (0, top + 0.6)]
        flat([(s * a, b, s * (d / 2 + 0.8)) for a, b in gable], mix(SNOW, SNOW_LOW, 0.4))
        flat([(u, h, d / 2 + 0.05) for u, h in ((s * 2 - 0.6, 0.9), (s * 2 + 0.6, 0.9), (s * 2 + 0.6, 2.0), (s * 2 - 0.6, 2.0))], WARM)
    return move([raw(verts, faces, colors, soft=False)], x, z, turn, size, y)


def snow_house(x, z, turn, size, y, chimney=True):
    """An igloo with light in the door and in a window."""
    parts = igloo(0, 0, 0, 1.0, "#f1f1ff", "#aab2e6", "#e89a3c")
    rim = [(-0.345 * math.cos(math.pi * t), 0.05 + 0.52 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 9)]
    parts.append(raw([(0, 0.18, 1.345)] + [(u, v, 1.345) for u, v in rim], [(0, i + 1, i) for i in range(1, 9)], ["#fff0b0"] + ["#ffbe58"] * 9, "glow"))
    for a in (0.95, -0.95):
        own = [raw([(0, 0.10, 0.03)] + [(0.17 * math.cos(q) * 1.1, 0.03 + (0.17 * math.sin(q) if q <= math.pi else 0.0), 0.03) for q in np.linspace(0, math.pi, 7)] + [(-0.187, -0.17, 0.03), (0.187, -0.17, 0.03)],
                   [(0, i, i % 9 + 1) for i in range(1, 10)], ["#fff3b8"] + [WARM] * 9, "glow")]
        own.append(paint(tube("frame", [(0.19 * math.cos(q) * 1.1, -0.04, 0.03 + 0.19 * math.sin(q)) for q in np.linspace(0, math.pi, 7)] + [(-0.205, -0.04, -0.19), (0.205, -0.04, -0.19)], 0.035,
                              M(C("#dfe2fb")), around=4, steps=1, closed=True, up=(0, 1, 0))))
        own.append(paint(box((0.03, 0.03, 0.36), (0, -0.045, 0.0), C("#b77a48"))))
        own.append(paint(box((0.36, 0.03, 0.03), (0, -0.045, 0.02), C("#b77a48"))))
        for p in own:
            from slide_kit import put
            put(p, tilt=-0.45)
            put(p, (0.0, -0.94, 0.42))
        for p in own:
            p.name = "small"
        parts += move(own, 0, 0, a)
    if chimney:
        parts.append(paint(box((0.24, 0.24, 0.5), (0.28, 0.25, 0.98), C("#9d9bb8"))))
        parts.append(paint(box((0.30, 0.30, 0.07), (0.28, 0.25, 1.22), C("#7c7a9e"))))
        parts.append(paint(blob("cap", (0.16, 0.16, 0.07), (0.28, 0.25, 1.27), M(C(SNOW)), around=6, rings=3)))
    parts.append(paint(blob("drift", (1.25, 1.2, 0.13), (0, 0, 0.0), M(C(SNOW)), around=12, rings=4)))
    shade.add(x, z, 1.5 * size, 0.5)
    warm.add(*turn_at(x, z, turn, 0, 2.0 * size), 1.0 * size, 0.9)
    return move(parts, x, z, turn, size, y)


def lantern(x, z, y):
    iron = "#4a4a72"
    parts = [paint(turned([(0.26, -0.3), (0.22, 0.25), (0.09, 0.4), (0.07, 2.5), (0.2, 2.6)], C(iron), 6))]
    parts.append(paint(turned([(0.20, 2.62), (0.36, 3.3)], C(WARM), 6), "glow", lambda p, n, c: mix(c, "#fff6c8", 0.7 if p.z < 3 else 0.1)))
    for i in range(6):
        a = TAU * i / 6
        parts.append(paint(log((0.21 * math.cos(a), 0.21 * math.sin(a), 2.6), (0.37 * math.cos(a), 0.37 * math.sin(a), 3.32), 0.035, C(iron), 4)))
    parts.append(paint(turned([(0.48, 3.28), (0.20, 3.62), (0.02, 3.7)], C(iron), 6)))
    parts.append(paint(turned([(0.46, 3.36), (0.34, 3.58), (0.02, 3.84)], C(SNOW), 6)))
    parts.append(paint(blob("heap", (0.6, 0.6, 0.22), (0, 0, 0.0), M(C(SNOW)), around=7, rings=3)))
    warm.add(x, z, 2.1, 0.75)
    return move(parts, x, z, x, 1.15, y)


def lantern_far(x, z, y):
    """The same from far away."""
    head = [(-0.4, 3.0), (0.4, 3.0), (0.55, 3.9), (-0.55, 3.9)]
    verts, faces, colors = [], [], []
    for turn in range(4):
        c, s = math.cos(turn * math.pi / 2), math.sin(turn * math.pi / 2)
        for pts, d, tone in (([(-0.1, -0.3), (0.1, -0.3), (0.1, 3.0), (-0.1, 3.0)], 0.1, "#4a4a72"), (head, 0.4, WARM), ([(-0.55, 3.9), (0.55, 3.9), (0.05, 4.4), (-0.05, 4.4)], 0.5, SNOW)):
            k = len(verts)
            verts += [(x + u * c + d * s, y + h, z - u * s + d * c) for u, h in pts]
            colors += [tone] * 4
            faces.append((k, k + 1, k + 2, k + 3))
    return [raw(verts, faces, colors, soft=False)]


def fir(x, z, size, green, y, low=False):
    """A tree under heavy rounded snow. low: for far away."""
    parts = []
    tiers = ((1.62, 0.80, 1.75), (1.28, 1.85, 1.55), (0.92, 2.80, 1.75)) if not low else ((1.6, 0.8, 2.3), (1.05, 2.2, 2.3))
    n = 5 if low else 8
    for k, (r, h, tall) in enumerate(tiers):
        turn = k * 0.9 + x
        if low:
            parts.append(turned([(r, h), (r * 0.8, h + 0.5)], C(green), n, phase=turn))
            parts.append(turned([(r * 0.9, h + 0.35), (0.03, h + tall)], C(SNOW), n, phase=turn))
            continue
        parts.append(turned([(r * 0.25, h + 0.25), (r, h), (r * 0.80, h + 0.45)], C(green), n + 1, 0.16, 3, phase=turn))
        parts.append(turned([(r * 0.93, h + 0.20), (r * 0.86, h + 0.52), (r * 0.46, h + tall * 0.60), (0.03 if k == 2 else 0.2, h + tall)], C(SNOW), n, 0.20, 4, phase=turn))
    if not low:
        parts.append(turned([(0.36, -0.4), (0.24, 1.2)], C("#8a5238"), 5))
    for p in parts:
        paint(p, tint=lambda q, m, c: mix(c, SNOW_LOW, 0.45 * (1 - smooth(-0.1, 0.5, m.z))) if c[0] > 0.8 else c)
    return move(parts, x, z, x * 7 + z, size, y)


def lights(world, s):
    """Two poles and a string of lights high over the road."""
    ends = []
    if any(world.track.gap(*world.track.beside(s, side, 1.7)) < 1.0 for side in (-1, 1)):
        return
    for side in (-1, 1):
        x, z = world.track.beside(s, side, 1.7)
        y = world.track.at(s)[1]
        world.add(move([paint(turned([(0.24, -0.6), (0.17, 10.3)], C("#8c5640"), 6)), paint(turned([(0.26, 10.2), (0.28, 10.4), (0.02, 10.65)], C(SNOW), 6)),
                        paint(blob("heap", (0.8, 0.8, 0.3), (0, 0, 0), M(C(SNOW)), around=7, rings=3))], x, z, 0, 1, y), s, "lights")
        ends.append(np.array((x, y + 10.0, z)))
    a, b = ends
    way = lambda t: a + (b - a) * t - np.array((0, 2.4 * 4 * t * (1 - t), 0))  # noqa: E731
    parts = [paint(tube("cable", [(p[0], -p[2], p[1]) for p in map(way, np.linspace(0, 1, 11))], 0.05, M(C("#5d4465")), around=3, steps=1), "glow")]
    for t in (np.arange(12) + 0.5) / 12:
        x, y, z = way(t)
        parts.append(paint(blob("bulb", (0.25, 0.25, 0.30), (x, -z, y - 0.30), M(C(BULB)), around=5, rings=3), "glow", lambda p, n, c: mix("#ffc862", "#fffbe0", 0.5 + 0.5 * n.z * -1)))
    world.add(parts, s, "lights")


# --- the evening ---

def evening(a, e):
    """Lilac above, pink below, gold where the sun goes down; long soft clouds."""
    near = math.cos((a - SUN))
    c = mix("#ffcfa0", "#f9aecb", smooth(0.02, 0.13, e))
    c = mix(c, "#c3a3e8", smooth(0.10, 0.24, e))
    c = mix(c, "#8fa3f0", smooth(0.20, 0.45, e))
    c = mix(c, "#6c8ce8", smooth(0.45, 1.3, e))
    gold = max(0.0, near) ** 6 * (1 - smooth(0.0, 0.34, e))
    c = mix(c, "#ffd46e", 0.95 * gold)
    c = mix(c, "#fff3bd", max(0.0, near) ** 40 * (1 - smooth(0.03, 0.22, e)))
    return c


def clouds(sun=SUN, bellies=("#f7b6cf", "#ffdca0"), middles=("#e9a9d6", "#ffc7a8"), tops=("#d3a5e6", "#f5b4d2")):
    """Flat long clouds with light bellies."""
    rnd = random.Random(8)
    parts = []
    for k in range(11):
        a, e = TAU * (k + rnd.uniform(-0.3, 0.3)) / 11, rnd.uniform(0.13, 0.42)
        r, long, tall = 318, rnd.uniform(0.22, 0.42), rnd.uniform(0.03, 0.05)
        warm_ = 0.5 + 0.5 * math.cos(a - sun)
        n = 22
        verts, colors, faces = [], [], []
        for i in range(n + 1):
            t = i / n
            swell = math.sin(math.pi * t) ** 0.6
            up = tall * swell * (0.55 + 0.75 * abs(math.sin(t * 9 + k)) * (0.6 + 0.4 * math.sin(t * 5 + 2 * k)))
            for v, c in ((-tall * 0.35 * swell, mix(*bellies, warm_)), (0.0, mix(*middles, warm_)), (max(0.0, up), mix(*tops, warm_))):
                aa, ee = a + long * (t - 0.5), e + v
                verts.append((r * math.sin(aa) * math.cos(ee), r * math.sin(ee), r * math.cos(aa) * math.cos(ee)))
                colors.append(c)
        faces = [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(n) for j in range(2)]
        parts.append(raw(verts, faces, colors, "glowfar"))
    return parts


def horizon(sky=evening, sun=SUN, cloud=None, hills=(("#e7b5da", "#a99ae2"), ("#efc6e2", "#c3b0ec"), ("#cdb4e4", "#8380c4")), glow="#ffcf9a"):
    parts = [dome(sky)] + (cloud or clouds())

    def tint(low, high):
        return lambda a, v: mix(mix(low, high, v), glow, 0.45 * max(0.0, math.cos(a - sun)) ** 5)
    parts.append(ridge(300, lambda a: 30 + 15 * math.sin(a * 5 + 1) * math.sin(a * 2.3) + 7 * math.sin(a * 13), tint(*hills[0]), count_=120))
    parts.append(ridge(275, lambda a: 19 + 8 * math.sin(a * 4 + 3) + 4 * math.sin(a * 11 + 1), tint(*hills[1]), count_=90))
    rnd = random.Random(2)
    tips = [rnd.uniform(0.3, 1.0) for _ in range(400)]

    def wood(a):
        k = a / TAU * 95
        return 13 + 5 * math.sin(a * 4 + 3) + (9 * tips[int(k) % 95]) * (1 - abs(2 * (k % 1) - 1))
    parts.append(ridge(250, wood, tint(*hills[2]), count_=190))
    for p in parts:
        p.name = "sky"
    return parts


STANDS = [(18, 1, 10.0), (42, -1, 8.0), (302, 1, 10.0), (521, -1, 8.0), (644, 1, 8.0)]
CABINS = [(82, 1, 12.0, 1.15), (118, 1, 14.0, 1.0), (176, 1, 11.0, 1.2), (352, -1, 10.0, 1.0), (392, 1, 11.0, 1.2), (446, 1, 11.0, 1.1), (560, 1, 11.0, 1.15), (598, 1, 13.5, 1.25), (608, -1, 9.0, 0.95)]
IGLOOS = [(142, 1, 11.0, 4.6), (200, 1, 10.0, 3.8), (326, 1, 10.0, 4.6), (372, -1, 10.0, 3.6), (420, 1, 10.5, 4.4), (468, -1, 10.0, 3.8), (512, 1, 10.0, 4.4), (578, 1, 9.0, 3.4), (628, -1, 11.0, 4.0)]
LIGHTS = [28, 106, 134, 172, 330, 366, 408, 448, 540, 580, 620]
LANTERNS = [(12, -1), (36, 1), (72, 1), (150, -1), (178, -1), (128, 1), (154, 1), (164, -1), (190, 1), (218, 1), (238, 1), (266, 1), (268, -1), (292, -1), (318, -1), (342, 1), (384, 1), (398, -1), (432, -1), (456, 1),
            (476, 1), (500, -1), (530, 1), (550, -1), (570, 1), (590, -1), (612, 1), (650, -1)]


def stands(world, spots, seats, clear, flags=3):
    """Benches with fans: spots = [(s, side, width)]; the first ones have little flags over them."""
    for i, (s, side, width) in enumerate(spots):
        x, z = world.track.beside(s, side, 3.6)
        turn = world.track.yaw(s, side)
        y = world.track.at(s)[1]
        own = []
        stand_ = stand(x, z, turn, width, PLANK, PLANK_DARK, SNOW, seats=own, shade=shade, seed=i, rail=False, gap=1.32, first=1.3, rise=0.8, deep=1.5)
        for p in stand_:
            p.location.z = 0
            move([p], 0, 0, 0, 1, y - 0.1)
        seats += [[a, round(b + y - 0.1, 3), c, d] for a, b, c, d in own]
        world.add(stand_, s, "stand", ("snow", "cap"))
        clear.append((*turn_at(x, z, turn, 0, -2.2), width / 2 + 1.5))
        if i < flags:  # little flags over the fans
            ends = []
            for e in (-1, 1):
                px, pz = turn_at(x, z, turn, e * (width / 2 + 0.3), -4.7)
                world.add([paint(log((px, -pz, y - 0.5), (px, -pz, y + 6.6), 0.12, C(PLANK), 6)), paint(blob("knob", (0.2, 0.2, 0.18), (px, -pz, y + 6.7), M(C(SNOW)), around=6, rings=4))], s, "poles")
                ends.append((px, y + 6.4, pz))
            hung, line = pennants(*ends, 0.8, 11, ("#ff7a9c", "#ffd35c", "#5fd6d0", "#7ca8ff"), half=0.38, long=0.9)
            world.add(line, s, "poles", True)
            world.moving("ClothPennants%d" % i, [hung], ((ends[0][0] + ends[1][0]) / 2, y + 6.4, (ends[0][2] + ends[1][2]) / 2))


def over_the_ice(world, seats, clear, ground):
    """Everything around the shortcut and on the lake."""
    cut = track.cut
    a, b = ON_ICE
    s = frost.gate(world)
    x, _, z = cut.at(s)
    clear.append((x, z, 8.0))
    frost.tip(world)
    frost.road_arrows(world, [6, 14, 22, 30, *np.arange(s + 4, a - 9, 7), 64, 73, 82])
    frost.planks(world, cut, a - 7, a)
    frost.planks(world, cut, b, b + 7)
    skirt(world, lambda k, j, side: mix(SNOW, "#a9bdf0", 0.25 + 0.15 * (k % 2)), a - 11, b + 11, bottom=lambda x, z: ICE - 0.1, step=2.0, layers=1, soft=True, lane=cut)
    frost.snow_bank(world, cut, a - 7, b + 7, low=0.15)
    frost.cracks(world, ICE + 0.025, lambda x, z: shore(x, z) < -2 and track.gap(x, z) > 1.5, (-60, 125, -45, 75), 46)
    # snowmen beside the way down, one of them on the ice
    for q, side, out, size in ((s + 3, -1, 3.0, 1.7), (68, 1, 3.4, 1.9), (b + 2, -1, 3.0, 1.5)):
        x, z = cut.beside(q, side, out)
        world.add(move(things.snowman_parts(), x, z, cut.yaw(q, side) - 0.3 * side, size, max(ICE, ground(x, z)) - 0.05), cut.on(q), "snowman", True)
        clear.append((x, z, 2.0))
    # penguins stand on the ice and cheer
    rnd = random.Random(3)
    for q, side in [(q, -1) for q in np.arange(a + 4, b - 6, 2.1)] + [(q, 1) for q in np.arange(a + 9, b - 8, 2.3)]:
        x, z = cut.beside(q, side, 2.0 + rnd.uniform(0, 1.2))
        seats.append([round(x, 3), round(ICE, 3), round(z, 3), round(cut.yaw(q, side), 3)])
    # floes of thicker ice and a hole for fishing
    for x, z, r in ((40, 38, 3.2), (52, 30, 2.0), (-18, 30, 3.0), (20, -14, 2.6), (74, 14, 2.4), (-30, 4, 2.2), (6, 44, 2.0)):
        n = 7
        rim = [(x + r * (1 + 0.22 * lump(i * 2.1, x)) * math.cos(TAU * i / n), z + r * (1 + 0.22 * lump(i * 2.1, x)) * math.sin(TAU * i / n)) for i in range(n)]
        verts, faces, colors = [(x, ICE + 0.42, z)], [], [SNOW]
        for k, y, c in ((0.86, ICE + 0.40, "#f4f9ff"), (1.0, ICE + 0.30, "#cfe5ff"), (1.0, ICE - 0.05, "#7fb0ee")):
            verts += [(x + (px - x) * k, y, z + (pz - z) * k) for px, pz in rim]
            colors += [c] * n
        faces = [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)]
        faces += [(1 + j * n + i, 1 + j * n + (i + 1) % n, 1 + (j + 1) * n + (i + 1) % n, 1 + (j + 1) * n + i) for j in range(2) for i in range(n)]
        world.add(raw(verts, faces, colors, soft=False), None, "floe")
    jetty(world, 1.02, 15.0)
    jetty(world, 3.35, 12.0)
    for q, side in ((b + 9, 1), (b + 20, -1), (b + 31, 1)):
        x, z = cut.beside(q, side, 1.8)
        if track.gap(x, z) > 1.2:
            world.add(lantern(x, z, ground(x, z)), cut.on(q), "lantern", coarse=lantern_far(x, z, ground(x, z)))
            clear.append((x, z, 1.0))
    pts = [cut.beside(b + 13 + 2.6 * i, -1, 3.0) for i in range(8)]
    for i in range(7):
        world.add(move(fence(pts[i:i + 2], PLANK, PLANK_DARK, SNOW, 1.1), 0, 0, 0, 1, ground(*pts[i])), cut.on(b + 14 + 2.6 * i), "fence", True)
    x, z = track.beside(560, -1, 6.0)
    world.add(move(sledge(), x, z, 0.8, 1.7, ground(x, z)), None, "sledge", ("log",))


def jetty(world, a, long):
    """A wooden pier from the shore out over the ice. a: angle from the middle of the lake, +x to +z."""
    cx, cz, far = LAKE
    r = float(np.interp(a / TAU * len(far), range(len(far)), far)) + 2.0
    n = round(long / 0.75)
    y = ICE + 1.0
    parts = []
    for i in range(n):
        parts.append(paint(box((3.4 + 0.2 * (i % 2), 0.66, 0.16), (0, i * 0.75, y + 0.02 * (i % 3)), C(PLANK if i % 2 else PLANK_DARK))))
    for i in (0, n // 2, n - 1):
        for s in (-1, 1):
            parts.append(paint(log((s * 1.75, i * 0.75, ICE - 0.2), (s * 1.75, i * 0.75, y + 1.0), 0.17, C(PLANK_DARK), 6)))
            parts.append(paint(blob("cap", (0.26, 0.26, 0.18), (s * 1.75, i * 0.75, y + 1.02), M(C(SNOW)), around=6, rings=3)))
    parts.append(cap_line([(-1.4, 0.4, y + 0.1), (-1.3, n * 0.4, y + 0.12), (-1.5, n * 0.7, y + 0.1)], 0.24, SNOW, seed=2))
    parts += move(frost.lamp(0, 0, 0, 1.1), 1.75, -(n - 1) * 0.75, 0, 1, y + 1.1)
    x, z = cx + r * math.cos(a), cz + r * math.sin(a)
    shade.add(x - 5 * math.cos(a), z - 5 * math.sin(a), 3.0, 0.4)
    world.add(move(parts, x, z, math.atan2(math.cos(a), math.sin(a))), None, "jetty", ("log", "cap"))


def sledge():
    parts = [paint(box((1.0, 0.26, 0.09), (0, 0.32 * k, 0.5), C(PLANK if k % 2 else "#d99a62"))) for k in range(-3, 4)]
    for s in (-1, 1):
        parts.append(paint(tube("runner", [(s * 0.42, 1.2, 0.08), (s * 0.42, -1.0, 0.06), (s * 0.42, -1.45, 0.3), (s * 0.42, -1.35, 0.62)], 0.065, M(C("#c9465a")), around=5, steps=2)))
        for y in (-0.7, 0.7):
            parts.append(paint(log((s * 0.42, y, 0.08), (s * 0.40, y, 0.5), 0.05, C(PLANK_DARK), 4)))
    return parts


def main():
    reset()
    things.DETAIL[0] = 0.58
    world = World(track, pieces=8, floors=3)
    seats, clear = [], [(_b[0] + ACROSS[0] * t, _b[2] + ACROSS[1] * t, 7.0) for t in range(-44, 46, 6)]

    def ground(x, z):
        gap, _, level = track.gaps([(x, z)])
        return height(x, z, max(0.0, gap[0] - 0.3), level[0])
    road(world, surface, [("edge", 0.35, 0.22, "#f7fbff", 0, 0)], shoulder="#a9b6ea", step=2.5, cut_colour=ice_road, sides=("#ff9cc0", "#ffd766", "#67c3ea"), checks=("#ffffff", "#454a70"))
    cloth_barrier(world, CLOTH, SNOW, SNOW_LOW, skip=[(BRIDGE - FOOT, BRIDGE + FOOT)], skip_cut=[(ON_ICE[0] - 7, ON_ICE[1] + 7)])
    bridge(world)
    over_the_ice(world, seats, clear, ground)
    stands(world, STANDS, seats, clear)
    for s, side, out, size in CABINS:
        x, z = track.beside(s, side, out)
        clear.append((x, z, 5.0 * size))
        world.add(cabin(x, z, track.yaw(s, side) + 0.35 * math.sin(s), size, y=ground(x, z) - 0.1, wood=("#b06a42", "#a8603f", "#bb7748")[s % 3]), s, "cabin", coarse=cabin_far(x, z, track.yaw(s, side) + 0.35 * math.sin(s), size, ground(x, z) - 0.1))
    for s, side, out, size in IGLOOS:
        x, z = track.beside(s, side, out)
        clear.append((x, z, 1.3 * size))
        world.add(snow_house(x, z, track.yaw(s, side) + 0.4 * math.sin(s * 1.3), size, ground(x, z) - 0.15), s, "igloo", ("frame", "small", "cap", "brick", "rim"))
    for s, side in LANTERNS:
        x, z = track.beside(s, side, 1.9)
        if track.gap(x, z) < 1.0:
            print("model   no room for a lantern at", s, side)
            continue
        clear.append((x, z, 1.0))
        world.add(lantern(x, z, ground(x, z)), s, "lantern", coarse=lantern_far(x, z, ground(x, z)))
    for s in LIGHTS:
        lights(world, s)
        for side in (-1, 1):
            clear.append((*track.beside(s, side, 1.7), 0.8))
    trees = places(world, 42, 4.6, 17.0, (1.5, 2.5), 3, sides=(1, 1, -1), clear=clear)
    trees = [(x, z, k) for x, z, k in trees if shore(x, z) > 1.5]
    for i, (x, z, k) in enumerate(trees):
        near = track.near(x, z)
        size = k if near[1] > 0 else k * 0.72
        green, y = ("#2f8f6a", "#3aa06c", "#2c8379")[i % 3], ground(x, z) - 0.1
        shade.add(x, z, 1.6 * size, 0.55)
        world.add(fir(x, z, size, green, y), near[0], "tree", coarse=fir(x, z, size, green, y, True))
    clear += [(x, z, k) for x, z, k in trees]
    woods = places(world, 78, 19.0, 60.0, (1.8, 3.2), 5, sides=(1,), clear=clear, apart=1.0)
    for i, (x, z, k) in enumerate(woods):
        shade.add(x, z, 1.4 * k, 0.4)
        world.add(fir(x, z, k, "#4a9488", ground(x, z) - 0.6, True), None, "wood")
    for k, (s, side, out) in enumerate(((104, 1, 6.0), (186, -1, 5.0), (412, -1, 5.0), (534, 1, 5.5))):
        x, z = track.beside(s, side, out)
        world.add(move(things.snowman_parts(), x, z, track.yaw(s, side), 1.5, ground(x, z)), s, "snowman", True)
        shade.add(x, z, 1.5, 0.5)
    for s0, side, n in ((380, 1, 5), (584, 1, 5), (160, 1, 5), (22, -1, 6)):
        pts = [track.beside(s0 + 2.6 * i, side, 5.2 + 0.4 * math.sin(i)) for i in range(n)]
        y = np.mean([ground(*p) for p in pts])
        world.add(move(fence(pts, PLANK, PLANK_DARK, SNOW, 1.1), 0, 0, 0, 1, y), s0, "fence", True)
    for x, z, r in places(world, 34, 2.2, 9.0, (0.7, 1.7), 9, clear=clear):
        if shore(x, z) > 1.5:
            world.add(paint(blob("heap", (r * 1.35, r, r * 0.5), (x, -z, ground(x, z)), M(C(SNOW)), around=8, rings=4)), None, "heap", True)
    land(world, height, snow, (-215, 235, -190, 185), [lake_line(), lake_line(0.7), pond_line(), pond_line(0.7), river_line(), river_line(0.7)])
    world.horizon(horizon())
    # the last lap
    frost.northern_lights(world, "LateLightsA", 0.55, 1.75, evening, low=0.20, seed=1)
    frost.northern_lights(world, "LateLightsB", 3.3, 4.9, evening, low=0.19, seed=3, tones=("#ffd1f0", "#8fe6ff", "#8effc8"))
    frost.lantern_row(world, "LateLanterns", track.n - 58, track.n - 8, 16.5, out=2.4)
    for i, (s, side, out) in enumerate(((272, 1, 9.0), (470, 1, 9.0))):
        x, z = track.beside(s, side, out)
        frost.snowflake(world, "LateFlake%d" % i, x, z, ground(x, z), track.yaw(s - 14) + math.pi, 3.6, 8.5, colour=("#2fb4ff", "#ff6fb8")[i], light=("#dff8ff", "#fff0f8")[i])
    world.save({"seats": seats, "fans": 0.14, "fan_size": 1.35,
                "sky": {"top": "#6f82de", "horizon": "#ffc3a1", "ground": "#d9c3ea"},
                "sun": {"color": "#ffd9b4", "energy": 0.74, "yaw": SUN, "pitch": -0.62}, "ambient": {"color": "#dcd9ff", "energy": 0.86},
                "fog": {"color": "#edc6e6", "density": 0.40, "begin": 60, "end": 260},
                "dust": "#f4f6ff", "road": "snow"})


if __name__ == "__main__":
    main()
