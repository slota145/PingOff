"""The penguin village in the late evening for the kart race (docs/references/kart_tracks_town.jpg, in the middle): assets/models/kart/world_village.glb and .json.
An eight between wooden houses with lit windows, a wooden arched bridge where the road crosses itself, a square with a big shining tree; the shortcut
runs over the long snowy roof of the red barn. Houses, trees, lanterns: kart_town.py; gates and the last lap: kart_frost.py; the kit: kart_road.py.
Usage: tools/blender/build.sh kart_village.py"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import football_things as things  # noqa: E402
import kart_frost as frost  # noqa: E402
import kart_town as town  # noqa: E402
from kart_road import C, M, TAU, Track, World, blob, box, cap_line, cloth_barrier, land, log, lump, mix, move, paint, places, raw, reset, road, skirt, smooth, tube, turn_at, turned  # noqa: E402
from kart_town import PLANK, PLANK_DARK, SNOW, SNOW_LOW, WARM, fence, fir, lantern, lantern_far, lights, shade, warm  # noqa: E402

CLOTH = ("#ff8f5c", "#ffd35c", "#5f9df0", "#ff7a94")
RED, RED_DARK, CREAM = "#cf4a48", "#9c2f3a", "#ffe9d2"
SUN = 1.15                      # where the last light of the sun is
BRIDGE = (266, 310)             # samples of the bridge over the own road
ROOF = (44, 94)                 # metres of the shortcut on the barn
LOW = 0.15                      # the yard round the barn

track = Track("village")
cut = track.cut
cut.lift(*ROOF)


# --- the land ---

def inner(x, z):
    """Inside one of the two loops of the road?"""
    a = track.xz
    b = np.roll(a, -1, 0)
    hit = ((a[:, 1] > z) != (b[:, 1] > z)) & (x < (b[:, 0] - a[:, 0]) * (z - a[:, 1]) / np.where(b[:, 1] == a[:, 1], 1e-9, b[:, 1] - a[:, 1]) + a[:, 0])
    return bool(hit.sum() % 2)


def _far(lane, a, b, x, z):
    """How far from the edge of a piece of a road (below zero: under it)."""
    q = lane.all[int(a):int(b) + 1]
    return float((np.hypot(q[:, 0] - x, q[:, 2] - z) - q[:, 5]).min())


def _foot(x, z):
    """How deep the walls at the ends of the bridge go: nowhere near the lower road."""
    q = track.all[740:830]
    if (np.hypot(q[:, 0] - x, q[:, 2] - z) - q[:, 5]).min() > 1.6:
        return -0.2
    q = track.all[BRIDGE[0] - 12:BRIDGE[1] + 13]
    return float(q[np.hypot(q[:, 0] - x, q[:, 2] - z).argmin(), 1])


def height(x, z, gap, level):
    y = level + 0.35 * smooth(1, 8, gap) * lump(x * 0.16 + z * 0.13, 1.0) + 0.25 * smooth(0.5, 3, gap)
    a = math.atan2(z, x)
    if gap > 14 and not inner(x, z):
        y += smooth(16, 90, gap) * (14 + 8 * math.sin(a * 5 + 1) * math.sin(a * 3 + 0.4))
    # below the bridge lies the lower road, nothing else
    under = _far(track, BRIDGE[0] + 1, BRIDGE[1] - 1, x, z)
    if under < 8:
        y = min(y, 0.12 + 7.0 * smooth(0.4, 8.0, under))
    # the yard round the barn
    yard = _far(cut, ROOF[0] + 2, ROOF[1] - 4, x, z)
    if yard < 13:
        y = min(y, LOW + 5.0 * smooth(3.0, 13.0, yard) + (level - LOW) * (1 - smooth(0.0, 5.0, gap)))
    return y


def snow(x, z, gap, y, n):
    return town.snow_land(x, z, gap, n, SUN, low="#9fa6ea", dark="#7f86d8", bright="#ffc3c4", far="#b9ace4")


def surface(s, u, h):
    return mix(town.snow_road(s, u, h, track.ramps, track.n, track.ramp[0]), "#aab4f0", 0.14)


def roof_road(s, u, h):
    """The shortcut: trodden snow, warmer and with a soft pattern of footprints and sledges."""
    c = mix("#fff6ee", "#f3d9e0", 0.5 + 0.5 * math.sin(u * 2.3 + 0.8 * math.sin(s * 0.2)))
    c = mix(c, "#e2b9cf", 0.55 * smooth(0.72, 1.0, abs(u / h)))
    r = cut.ramps[0]
    t = 1 - (r - s) / track.ramp[0]
    if -0.05 <= t <= 1:
        c = mix(mix("#f08aa8", "#ffffff", smooth(0.0, 0.95, t)), c, 0.2)
    return mix(surface(cut.on(s) + 40, u, h), c, smooth(cut.split_ - 8, cut.split_ + 2, s) * (1 - smooth(ROOF[1] + 4, ROOF[1] + 18, s)))


# --- the bridge ---

def bridge(world):
    """A wooden bow over the lower road: arches of thick beams on both sides, planks, a railing that swings with the road."""
    a, b = BRIDGE
    wood, dark, deep = "#c0804f", "#8f5a3c", "#5f3b35"
    parts = []

    def at(s, side, out, y):
        x, h, z = track.at(s, side * (track.half(s) + out))
        return x, -z, h + y

    def lower(s, side, out):
        """How far the edge of the bridge is from the road below."""
        x, _, z = track.at(s, side * (track.half(s) + out))
        q = track.all[740:830]
        return float((np.hypot(q[:, 0] - x, q[:, 2] - z) - q[:, 5]).min())
    frost.planks(world, track, a - 3, b + 3, ("#c48a5b", "#b5764a", "#d09a68"), long=0.8, over=0.35)
    for side in (-1, 1):
        parts.append(paint(tube("beam", [at(s, side, 0.42, -0.42) for s in np.linspace(a - 8, b + 8, 16)], 0.42, M(C(dark)), around=6, steps=1)))
        free = [s for s in np.arange(a - 6, b + 6, 0.5) if lower(s, side, 0.42) < 0.9]
        s0, s1 = free[0] - 3.5, free[-1] + 3.5
        top = track.at((s0 + s1) / 2)[1] - 0.9

        def bow(q):
            """The arch: q from -1 to 1, its height over the ground."""
            return top * math.sqrt(max(0.0, 1 - q * q))
        way = []
        for q in np.sin(np.linspace(-math.pi / 2, math.pi / 2, 17)):
            s = (s0 + s1) / 2 + (s1 - s0) / 2 * q
            x, y, _ = at(s, side, 0.42, 0)
            way.append((x, y, bow(q)))
        parts.append(paint(tube("arch", way, 0.44, M(C(wood)), around=7, steps=1), tint=lambda p, n, c: c * (0.88 + 0.12 * math.sin(p.x * 3))))
        for q in np.linspace(-0.92, 0.92, 9):  # posts between the arch and the road
            s = (s0 + s1) / 2 + (s1 - s0) / 2 * q
            x, y, z = at(s, side, 0.42, -0.4)
            if z - bow(q) > 0.5:
                parts.append(paint(log((x, y, bow(q)), (x, y, z), 0.17, C(dark), 5)))
        # the railing
        mid, half = (a + b) / 2, (b - a) / 2 + 6
        rise = lambda s: 1.15 + 0.95 * math.cos((s - mid) / half * math.pi / 2)  # noqa: E731
        ss = np.linspace(mid - half, mid + half, 21)
        for low, r, c in ((0.0, 0.17, wood), (0.52, 0.11, dark)):
            parts.append(paint(tube("rail", [at(s, side, 0.42, rise(s) - low * rise(s)) for s in ss], r, M(C(c)), around=5, steps=1)))
        parts.append(cap_line([at(s, side, 0.42, rise(s) + 0.15) for s in ss], 0.19, SNOW, seed=side, step=2.0))
        for i, s in enumerate(ss):
            tall = rise(s) + (0.5 if i % 5 == 0 else 0.0)
            parts.append(paint(log(at(s, side, 0.42, -0.3), at(s, side, 0.42, tall), 0.20 if i % 5 == 0 else 0.12, C(dark), 5)))
            if i % 5 == 0:
                x, y, z = at(s, side, 0.42, tall)
                parts += frost.named(move(frost.lamp(0, 0, 0, 1.25), x, -y, 0, 1, z))
    # below: dark planks and beams across
    verts, faces, colors = [], [], []
    ss = np.linspace(a - 0.5, b + 0.5, 18)
    for s in ss:
        for u in (-1, 1):
            verts.append(track.at(s, u * (track.half(s) + 0.5), -0.34))
            colors.append(mix(deep, dark, 0.5))
    faces = [(i * 2, i * 2 + 2, i * 2 + 3, i * 2 + 1) for i in range(len(ss) - 1)]
    parts.append(raw(verts, faces + [f[::-1] for f in faces], colors, soft=False))
    for s in ss[1:-1:2]:
        parts.append(paint(log(at(s, -1, 0.4, -0.5), at(s, 1, 0.4, -0.5), 0.2, C(dark), 5)))
    # what carries both ends: a wall of rounded logs that keeps away from the lower road
    q = track.all[740:830]
    for s, way in ((a - 0.5, 1), (b + 0.5, -1)):
        x, y, z = track.at(s)
        wx, wz = track.way(s)
        h = track.half(s) + 0.42
        rim = []
        for k in range(17):
            f = -math.pi / 2 + math.pi * k / 16
            dx, dz = way * wx * math.cos(f) - wz * math.sin(f), way * wz * math.cos(f) + wx * math.sin(f)
            r = h
            while r > 1 and (np.hypot(q[:, 0] - x - dx * r, q[:, 2] - z - dz * r) - q[:, 5]).min() < 0.75:
                r -= 0.1
            rim.append((x + dx * r, z + dz * r))
        rows = 8
        verts, faces, colors = [], [], []
        for (x0, z0), (x1, z1) in zip(rim, rim[1:]):
            r0, r1 = math.hypot(x0 - x, z0 - z), math.hypot(x1 - x, z1 - z)
            for j in range(rows):
                y0, y1 = -0.4 + (y + 0.1) * j / rows, -0.4 + (y + 0.1) * (j + 1) / rows
                n = len(verts)
                for yy, out, tone in ((y0, 0, 0.62), ((y0 + y1) / 2, 0.16, 1.0), (y1, 0, 0.62)):
                    verts += [(x0 + (x0 - x) / r0 * out, yy, z0 + (z0 - z) / r0 * out), (x1 + (x1 - x) / r1 * out, yy, z1 + (z1 - z) / r1 * out)]
                    colors += [mix(dark, wood, 0.3 * (j % 2)) * tone * (0.7 + 0.3 * j / rows)] * 2
                faces += [(n, n + 1, n + 3, n + 2), (n + 2, n + 3, n + 5, n + 4)]
        parts.append(frost._out(raw(verts, faces, colors, soft=False), (x, y / 2, z)))
    frost.named(parts)
    world.add(parts, 287, "bridge", coarse=[])
    # its simple version for far away: beams and the underside
    far = []
    for side in (-1, 1):
        far.append(paint(tube("allowed", [at(s, side, 0.42, 0.5) for s in np.linspace(a - 8, b + 8, 8)], 0.6, M(C(dark)), around=4, steps=1)))
        far.append(paint(tube("allowed", [at(s, side, 0.42, 1.9) for s in np.linspace(a - 4, b + 4, 7)], 0.2, M(C(SNOW)), around=4, steps=1)))
    under = raw(verts, faces, colors, soft=False)
    under.name = "allowed"
    world.add([], 287, coarse=far + [under])


# --- the barn below the shortcut ---

def cross_door(parts, x, y, w, h, z0=0.0, wall=0.0):
    """A big door with white crosses on a wall that looks to the front; wall = its depth."""
    parts.append(paint(box((w, 0.14, h), (x, wall - 0.08, z0 + h / 2), C(RED_DARK))))
    for sx in (-1, 1):
        cx = x + sx * w / 4
        for a, b in (((-1, 0), (1, 1)), ((-1, 1), (1, 0))):
            parts.append(paint(tube("small", [(cx + a[0] * w / 4.6, wall - 0.2, z0 + 0.1 + a[1] * (h - 0.2)), (cx + b[0] * w / 4.6, wall - 0.2, z0 + 0.1 + b[1] * (h - 0.2))], 0.10, M(C(CREAM)), around=4, steps=1)))
        parts.append(paint(box((0.2, 0.2, h), (cx - w / 4 + 0.05, wall - 0.12, z0 + h / 2), C(CREAM))))
        parts.append(paint(box((0.2, 0.2, h), (cx + w / 4 - 0.05, wall - 0.12, z0 + h / 2), C(CREAM))))
        parts.append(paint(box((w / 2, 0.2, 0.2), (cx, wall - 0.12, z0 + h - 0.05), C(CREAM))))


def pane(parts, x, z, w, h, wall, frame=CREAM, sill=True):
    """A cheap lit window on a wall that looks to the front."""
    verts, faces, colors = [], [], []
    for u0, u1, v0, v1, out, c in ((-w / 2 - 0.14, w / 2 + 0.14, -h / 2 - 0.14, h / 2 + 0.14, 0.04, frame), (-0.045, 0.045, -h / 2, h / 2, 0.10, frame), (-w / 2, w / 2, -0.045, 0.045, 0.10, frame)):
        k = len(verts)
        verts += [(x + u0, z + v0, out - wall), (x + u1, z + v0, out - wall), (x + u1, z + v1, out - wall), (x + u0, z + v1, out - wall)]
        faces.append((k, k + 1, k + 2, k + 3))
        colors += [c] * 4
    parts.append(raw(verts, faces, colors, soft=False))
    parts.append(raw([(x + a * w / 2, z + b * h / 2, 0.07 - wall) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], [WARM, WARM, "#fff3b0", "#fff3b0"], "glow", soft=False))
    if sill:
        parts.append(paint(box((w + 0.4, 0.24, 0.13), (x, wall - 0.1, z - h / 2 - 0.12), C(SNOW))))
        parts[-1].name = "small"


def long_barn(world, ground):
    """The house whose roof is the shortcut: red planks, white crosses, snow hanging over the edge, warm windows."""
    a, b = ROOF
    tops = lambda s: cut.at(s)[1] + cut.rise(s) - 0.12  # noqa: E731
    out = 0.55
    ss = np.arange(a, b - 0.4, 0.8)
    for side in (-1, 1):
        verts, faces, colors = [], [], []
        for i, (s0, s1) in enumerate(zip(ss, [*ss[1:], b - 0.65])):
            c = mix(RED, RED_DARK, 0.55 * (i % 2) + 0.12 * lump(i * 1.7))
            if i % 10 == 0:
                c = mix(CREAM, RED, 0.05)
            n = len(verts)
            for s in (s0, s1):
                x, y, z = cut.at(s, side * (cut.half(s) + out))
                verts += [(x, -0.5, z), (x, tops(s) - 0.1, z)]
                colors += [c * 0.72, c]
            q = (n, n + 2, n + 3, n + 1)
            faces.append(q if side > 0 else q[::-1])
        world.add(raw(verts, faces, colors, soft=False), 430, "barn")
        # the snow hangs over the wall in soft tongues
        verts, faces, colors = [], [], []
        rows = np.arange(a, b - 0.4, 1.25)
        for i, s in enumerate(rows):
            h = cut.half(s)
            droop = 0.55 + 0.35 * lump(s * 1.3, side)
            for q, y, k in ((0.02, 0.05, 0.55), (0.10, 0.50, 0.15), (0.50, 0.66 + 0.1 * lump(s, 2.0 + side), 0.0), (1.10, 0.30, 0.1), (1.25, -0.25 - droop * 0.5, 0.4), (0.95, -0.45 - droop, 0.85), (0.5, -0.35 - droop * 0.6, 1.0)):
                verts.append(cut.at(s, side * (h + q), y + cut.rise(s)))
                colors.append(mix(SNOW, SNOW_LOW, k))
        m = 7
        for i in range(len(rows) - 1):
            for j in range(m - 1):
                q = (i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1)
                faces.append(q if side > 0 else q[::-1])
        part = raw(verts, faces, colors)
        world.add(part, 430, "barn")
    # windows and doors, seen from the road on the left and from the yard on the right
    for side, spots in ((-1, ((50, "pane"), (56, "door"), (62, "pane"), (67, "pane"), (73, "door"), (79, "pane"), (85, "pane"))), (1, ((50, "pane"), (55, "pane"), (78, "pane"), (84, "door"), (89, "pane")))):
        for s, what in spots:
            own = []
            if what == "door":
                cross_door(own, 0, 0, 3.6, 2.8)
            else:
                pane(own, 0, 1.9, 1.2, 1.2, 0.0)
            x, y, z = cut.at(s, side * (cut.half(s) + out))
            world.add(move(own, x, z, cut.yaw(s, side) + math.pi, 1, 0.0 if what == "door" else 0.1), 430, "barn", ("small",))
            warm.add(*cut.beside(s, side, 2.6), 2.4, 0.7)
    # the wall below the edge where one jumps off
    s = b - 0.65
    verts, faces, colors = [], [], []
    n = 12
    for i in range(n):
        c = mix(RED, RED_DARK, 0.55 * (i % 2))
        k = len(verts)
        for q in (i / n, (i + 1) / n):
            x, _, z = cut.at(s, (2 * q - 1) * (cut.half(s) + out))
            verts += [(x, -0.4, z), (x, tops(s) - 0.0, z)]
            colors += [c * 0.75, c]
        faces.append((k, k + 1, k + 3, k + 2))
    faces += [f[::-1] for f in faces]
    world.add(frost.named([raw(verts, faces, colors, soft=False)]), 440, "barn")
    # hay, a cart, milk cans in front of it
    for s, side, off in ((59.5, -1, 1.8), (60.8, -1, 2.2), (70, -1, 1.9), (82, 1, 2.0)):
        x, z = cut.beside(s, side, off + 0.6)
        r = 0.62
        own = [paint(turned([(0.05, -0.6), (r, -0.6), (r, 0.6), (0.05, 0.6)], C("#e8b84e"), 9), tint=lambda p, m, c: c * (0.85 + 0.2 * math.sin(math.hypot(p.x, p.y) * 22)))]
        for p in own:
            from slide_kit import put
            put(p, (0, 0, r), 0, 1.0, math.pi / 2)
        own.append(paint(blob("cap", (0.4, 0.62, 0.14), (0, 0, 2 * r), M(C(SNOW)), around=7, rings=3)))
        world.add(move(own, x, z, cut.yaw(s, side), 1.15, ground(x, z)), 430, "hay")


def barn(x, z, turn, size, y):
    """A tall red barn with a bent roof."""
    w, d, wall, knee, top = 8.6, 9.5, 4.4, 6.9, 8.8
    parts = []
    shape = [(-w / 2, -0.5), (w / 2, -0.5), (w / 2, wall), (w * 0.33, knee), (0.0, top), (-w * 0.33, knee), (-w / 2, wall)]

    def roof_at(u):
        return float(np.interp(abs(u), [0, w * 0.33, w / 2], [top, knee, wall]))
    for s in (-1, 1):
        verts, faces, colors = [], [], []
        n = 12
        for i in range(n):
            u0, u1 = -w / 2 + w * i / n, -w / 2 + w * (i + 1) / n
            c = mix(RED, RED_DARK, 0.5 * (i % 2))
            k = len(verts)
            verts += [(u0, -0.5, s * d / 2), (u1, -0.5, s * d / 2), (u1, roof_at(u1), s * d / 2), (u0, roof_at(u0), s * d / 2)]
            colors += [c * 0.75] * 2 + [c] * 2
            faces.append((k, k + 1, k + 2, k + 3) if s > 0 else (k + 3, k + 2, k + 1, k))
        parts.append(raw(verts, faces, colors, soft=False))
        n = 12
        verts, faces, colors = [], [], []
        for i in range(n):
            v0, v1 = -d / 2 + d * i / n, -d / 2 + d * (i + 1) / n
            c = mix(RED, RED_DARK, 0.5 * (i % 2))
            k = len(verts)
            verts += [(s * w / 2, -0.5, v0), (s * w / 2, -0.5, v1), (s * w / 2, wall, v1), (s * w / 2, wall, v0)]
            colors += [c * 0.75] * 2 + [c] * 2
            faces.append((k + 3, k + 2, k + 1, k) if s > 0 else (k, k + 1, k + 2, k + 3))
        parts.append(raw(verts, faces, colors, soft=False))
    long = d / 2 + 0.8
    cross = [(-w / 2 - 0.7, wall - 0.75), (-w / 2 - 0.75, wall - 0.25), (-w * 0.35, knee + 0.45), (0.0, top + 0.6), (w * 0.35, knee + 0.45), (w / 2 + 0.75, wall - 0.25), (w / 2 + 0.7, wall - 0.75)]
    verts, colors, faces = [], [], []
    vs = [-long, -long * 0.4, long * 0.4, long]
    for i, v in enumerate(vs):
        for j, (u, h) in enumerate(cross):
            verts.append((u, h + (0.18 * lump(v + j, 1.0) if j in (0, 6) else 0.0), v))
            colors.append(mix(SNOW, SNOW_LOW, 0.8 if j in (0, 6) else 0.1))
    m = len(cross)
    parts.append(raw(verts, [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(3) for j in range(m - 1)], colors))
    for v, s in ((long, 1), (-long, -1)):
        verts, faces, colors = [], [], []
        for u, h in cross:
            low = roof_at(min(w / 2, abs(u))) - (0.72 if abs(u) > w / 2 else 0.12)
            verts += [(u, h, v), (u * 0.96, min(low, h - 0.05), v)]
            colors += [mix(SNOW, SNOW_LOW, 0.2), mix(SNOW, SNOW_LOW, 0.8)]
        q = [(j * 2, j * 2 + 1, j * 2 + 3, j * 2 + 2) for j in range(m - 1)]
        parts.append(raw(verts, q + [f[::-1] for f in q], colors, soft=False))
    parts.append(paint(tube("trim", [(u, -d / 2 - 0.1, h) for u, h in shape[2:]], 0.17, M(C(CREAM)), around=4, steps=1)))
    for s in (-1, 1):
        parts.append(paint(box((0.34, 0.34, wall + 0.5), (s * w / 2, -d / 2, wall / 2 - 0.25), C(CREAM))))
    cross_door(parts, 0, 0, 4.0, 3.5, wall=-d / 2)
    pane(parts, 0, 5.9, 1.7, 1.5, -d / 2)
    for s in (-1, 1):
        pane(parts, s * 3.15, 2.0, 0.95, 1.1, -d / 2)
    side = []
    for q in (-2.4, 0.0, 2.4):
        pane(side, q, 2.2, 1.1, 1.1, -w / 2)
    again = []
    for q in (-2.4, 0.0, 2.4):
        pane(again, q, 2.2, 1.1, 1.1, -w / 2)
    parts += move(side, 0, 0, math.pi / 2) + move(again, 0, 0, -math.pi / 2)
    shade.add(x, z, 6.5 * size, 0.55)
    warm.add(*turn_at(x, z, turn, 0, 7.0 * size), 4.0 * size, 0.8)
    return move(parts, x, z, turn, size, y)


# --- houses ---

PAINTS = (("#c98a5a", "#99603f"), ("#e59a8c", "#b86a68"), ("#9fbf9a", "#6d9078"), ("#eebf6e", "#c08a48"), ("#86aede", "#587fb8"), ("#d9776a", "#a34f50"), ("#c6a0dc", "#9270b4"))


def cottage(x, z, turn, size, y, kind, awning=False, storeys=1, simple=False):
    """A wooden house with a steep snowy roof, lit windows and a chimney. simple: for far away."""
    colour, dark = PAINTS[kind % len(PAINTS)]
    beam = "#6f4433"
    w, d = 6.2, 5.4
    high = 2.7 + 2.3 * (storeys - 1)
    top = high + 3.2
    parts = []
    verts, faces, colors = [], [], []
    rows = 1 if simple else 4 * storeys
    corners = [(-w / 2, d / 2), (w / 2, d / 2), (w / 2, -d / 2), (-w / 2, -d / 2)]
    for i in range(4):
        (x0, z0), (x1, z1) = corners[i], corners[(i + 1) % 4]
        for r in range(rows):
            k = len(verts)
            y0, y1 = -0.6 + (high + 0.6) * r / rows, -0.6 + (high + 0.6) * (r + 1) / rows
            c = mix(colour, dark, 0.0 if simple else 0.42 * (r % 2)) * (1.0 if i % 2 == 0 else 0.88)
            verts += [(x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0)]
            colors += [c * 0.82] * 2 + [c] * 2
            faces.append((k, k + 1, k + 2, k + 3))
    for s in (-1, 1):
        k = len(verts)
        verts += [(-w / 2, high, s * d / 2), (w / 2, high, s * d / 2), (0, top, s * d / 2)]
        colors += [dark, dark, colour]
        faces.append((k, k + 1, k + 2) if s > 0 else (k + 2, k + 1, k))
    parts.append(raw(verts, faces, colors, soft=False))
    long, tilt = d / 2 + 0.7, (top - high) / (w / 2)
    edge = w / 2 + 0.75
    cross = [(-edge, high - 0.75 * tilt), (-edge - 0.05, high - 0.75 * tilt + 0.42), (-w * 0.28, high + (top - high) * 0.44 + 0.66), (0.0, top + 0.55),
             (w * 0.28, high + (top - high) * 0.44 + 0.66), (edge + 0.05, high - 0.75 * tilt + 0.42), (edge, high - 0.75 * tilt)]
    vs = (-long, long) if simple else (-long, 0, long)
    verts, faces, colors = [], [], []
    m = len(cross)
    for v in vs:
        for j, (u, h) in enumerate(cross):
            verts.append((u, h + (0.12 * lump(v + j, x) if j in (0, 6) else 0.0), v))
            colors.append(mix(SNOW, SNOW_LOW, 0.8 if j in (0, 6) else 0.12))
    parts.append(raw(verts, [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(len(vs) - 1) for j in range(m - 1)], colors))
    for v, s in ((long, 1), (-long, -1)):  # the snow and the dark board below it, from the front
        for up, down, c0, c1 in ((0.0, -0.40, mix(SNOW, SNOW_LOW, 0.15), mix(SNOW, SNOW_LOW, 0.6)), (-0.40, -0.68, beam, dark)):
            verts, faces, colors = [], [], []
            for u, h in cross[1:-1]:
                verts += [(u, h + up, v), (u * 0.99, h + down, v)]
                colors += [c0, c1]
            q = [(j * 2, j * 2 + 1, j * 2 + 3, j * 2 + 2) for j in range(m - 3)]
            parts.append(raw(verts, q if s > 0 else [f[::-1] for f in q], colors, soft=False))
    if simple:
        verts = [(u, h, d / 2 + 0.05) for u0, h0 in ((-1.9, 1.5), (1.9, 1.5)) for u, h in ((u0 - 0.6, h0 - 0.6), (u0 + 0.6, h0 - 0.6), (u0 + 0.6, h0 + 0.6), (u0 - 0.6, h0 + 0.6))]
        parts.append(raw(verts, [(0, 1, 2, 3), (4, 5, 6, 7)], [WARM] * 8, soft=False))
        return move(parts, x, z, turn, size, y)
    # the dark side below the roof
    verts, faces, colors = [], [], []
    for s in (-1, 1):
        k = len(verts)
        verts += [(s * edge, high - 0.75 * tilt, -long), (s * edge, high - 0.75 * tilt, long), (s * w * 0.42, high + 0.1, long), (s * w * 0.42, high + 0.1, -long)]
        colors += [beam] * 4
        faces += [(k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 1, k)]
    parts.append(raw(verts, faces, colors, soft=False))
    for sx in (-1, 1):
        for sy in (-1,):
            parts.append(paint(box((0.3, 0.3, high + 0.6), (sx * w / 2, sy * d / 2, high / 2 - 0.3), C(beam))))
    parts.append(paint(box((1.25, 0.16, 2.0), (0, -d / 2 - 0.08, 1.0), C(PAINTS[(kind + 3) % len(PAINTS)][1]))))
    parts.append(paint(box((1.6, 0.2, 0.2), (0, -d / 2 - 0.1, 2.08), C(beam))))
    parts.append(paint(box((2.0, 1.0, 0.22), (0, -d / 2 - 0.55, 0.0), C(SNOW))))
    for r in range(storeys):
        for u in (-1.95, 1.95) if r == 0 else (-1.9, 0.0, 1.9):
            pane(parts, u, 1.45 + 2.3 * r, 1.1, 1.1, -d / 2, beam)
        for t in (1, -1):
            own = []
            pane(own, 0, 1.45 + 2.3 * r, 1.3, 1.1, -w / 2, beam, False)
            parts += move(own, 0, 0, t * math.pi / 2)
    pane(parts, 0, high + 0.95, 0.95, 0.9, -d / 2, beam, False)
    if awning:  # a shop: striped cloth over a window
        verts, faces, colors = [], [], []
        for i in range(8):
            k = len(verts)
            u0, u1 = -3.0 + 0.27 * i, -3.0 + 0.27 * (i + 1)
            c = "#ffffff" if i % 2 else ("#5f9df0", "#ff7a94", "#4fc4b0")[kind % 3]
            for u, v in ((u0, u1), (u1, u0)):
                verts += [(u0, 2.55, d / 2 + 0.05), (u0, 2.1, d / 2 + 1.0), (u1, 2.1, d / 2 + 1.0), (u1, 2.55, d / 2 + 0.05), (u0, 1.85, d / 2 + 1.0), (u1, 1.85, d / 2 + 1.0)]
                colors += [c] * 6
            faces += [(k, k + 1, k + 2, k + 3), (k + 1, k + 4, k + 5, k + 2), (k + 9, k + 8, k + 7, k + 6)]
        parts.append(raw(verts, faces, colors, soft=False))
    parts.append(paint(box((0.9, 0.9, 2.4), (w * 0.27, 0.5, top - 0.6), C("#a77f86")), tint=lambda p, n, c: c * (0.85 + 0.2 * (math.sin(p.z * 9) > 0))))
    parts.append(paint(box((1.1, 1.1, 0.22), (w * 0.27, 0.5, top + 0.62), C("#7c5f70"))))
    parts.append(paint(blob("cap", (0.6, 0.6, 0.22), (w * 0.27, 0.5, top + 0.75), M(C(SNOW)), around=6, rings=3)))
    shade.add(x, z, 4.2 * size, 0.55)
    warm.add(*turn_at(x, z, turn, 0, 4.8 * size), 3.2 * size, 0.9)
    return move(parts, x, z, turn, size, y)


def smoke(world, k, x, y, z):
    """Three soft puffs over a chimney that float up and down."""
    world.moving("BobSmoke%d" % k, [paint(blob("puff", (r, r, r * 0.85), (x + dx, -z, y + dy), M(C("#d9cdf4")), around=7, rings=5), tint=lambda p, n, c: mix(c, "#ffd9cf", 0.5 - 0.5 * n.z)) for r, dx, dy in ((0.45, 0.0, 0.5), (0.7, 0.45, 1.5), (0.95, 1.2, 2.8))], (x, y, z))


def bench(x, z, turn, y):
    parts = [paint(box((2.0, 0.17, 0.09), (0, -0.2 + 0.21 * k, 0.55), C(PLANK if k % 2 else "#c98a5a"))) for k in range(3)]
    parts += [paint(box((2.0, 0.09, 0.2), (0, 0.38, 0.85 + 0.27 * k), C(PLANK))) for k in range(2)]
    for s in (-1, 1):
        parts.append(paint(box((0.13, 0.62, 0.6), (s * 0.8, 0.05, 0.25), C("#4a4a72"))))
        parts.append(paint(box((0.13, 0.1, 0.8), (s * 0.8, 0.42, 0.85), C("#4a4a72"))))
    parts.append(paint(blob("cap", (0.7, 0.26, 0.09), (0.2, 0.0, 0.6), M(C(SNOW)), around=7, rings=3)))
    return move(parts, x, z, turn, 1.15, y)


def big_tree(world, x, z, y):
    """The shining tree on the square: garlands, balls and a star."""
    size = 3.6
    parts = fir(x, z, size, "#2c8a68", y)
    for p in parts:
        p.name = "allowed"
    rnd = random.Random(6)
    tones = ("#ffd24a", "#ff6f91", "#6fe0ff", "#ffab4a", "#b6ff8a")
    for k in range(46):
        t = k / 46
        level = 1 + 3.0 * t
        r = float(np.interp(level, [0.8, 1.75, 1.85, 2.7, 2.8, 4.2], [1.62, 0.95, 1.30, 0.75, 0.95, 0.12])) * 1.02
        a = k * 1.45
        parts.append(paint(blob("bulb", (0.30, 0.30, 0.30), (x + size * r * math.cos(a), -z + size * r * math.sin(a), y + size * level + rnd.uniform(-0.1, 0.1)), M(C(tones[k % 5])), around=5, rings=3), "glow", lambda p, n, c: mix(c, "#ffffff", 0.35 + 0.35 * n.z)))
    star = [(0.95 * (1 if i % 2 == 0 else 0.45) * math.sin(TAU * i / 10), 0.95 * (1 if i % 2 == 0 else 0.45) * math.cos(TAU * i / 10)) for i in range(10)]
    for turn in (0.0, math.pi):
        f = frost.face(star[::-1], "#ffc62e", 0.12, "glow", "#fff6c0")
        parts += move([f], x, z, turn, 1.4, y + size * 4.62)
    warm.add(x, z, 8.0, 0.8)
    shade.add(x, z, 5.0, 0.3)
    world.add(parts, None, "bigtree", coarse=fir(x, z, size, "#2c8a68", y, True))


# --- the sky ---

def dusk(a, e):
    """Deep blue above, violet, a last band of pink and gold over the hills."""
    near = max(0.0, math.cos(a - SUN))
    c = mix("#ff9f9a", "#e38ac4", smooth(0.02, 0.11, e))
    c = mix(c, "#9a7ad8", smooth(0.08, 0.22, e))
    c = mix(c, "#6266c8", smooth(0.18, 0.42, e))
    c = mix(c, "#434fae", smooth(0.4, 1.2, e))
    c = mix(c, "#ffbf6a", 0.9 * near ** 5 * (1 - smooth(0.0, 0.26, e)))
    return mix(c, "#ffe7a0", near ** 40 * (1 - smooth(0.02, 0.16, e)))


def stars():
    """Little four-pointed stars and a round moon."""
    rnd = random.Random(12)
    verts, faces, colors = [], [], []

    def spot(a, e, r, c, shape, middle, far=312):
        k = len(verts)
        for q, d in [(0.0, 0.0)] + shape:
            aa, ee = a + d * r * math.cos(q) / math.cos(e), e + d * r * math.sin(q)
            verts.append((far * math.sin(aa) * math.cos(ee), far * math.sin(ee), far * math.cos(aa) * math.cos(ee)))
            colors.append(middle if d == 0 else c)
        n = len(shape)
        faces.extend((k, k + 1 + (i + 1) % n, k + 1 + i) for i in range(n))
        faces.extend((k, k + 1 + i, k + 1 + (i + 1) % n) for i in range(n))
    for _ in range(70):
        a, e = rnd.uniform(0, TAU), rnd.uniform(0.26, 1.0)
        if abs(math.remainder(a - 4.4, TAU)) < 0.12:
            continue
        spot(a, e, rnd.uniform(0.004, 0.009), "#c9ccff", [(TAU * i / 8, 1.0 if i % 2 == 0 else 0.32) for i in range(8)], "#ffffff")
    ring = [(TAU * i / 20, 1.0) for i in range(20)]
    spot(4.4, 0.42, 0.075, dusk(4.4, 0.42), ring, "#c8bff0", 314)
    spot(4.4, 0.42, 0.046, "#fff0cf", ring, "#fffbe8", 306)
    return raw(verts, faces, colors, "glowfar", soft=False)


STANDS = [(18, 1, 10.0), (44, -1, 8.0), (1032, 1, 9.0), (470, -1, 9.0), (842, 1, 8.0)]
LIGHTS = [30, 80, 150, 212, 428, 498, 590, 726, 822, 890, 1015]


def main():
    reset()
    things.DETAIL[0] = 0.5
    world = World(track, pieces=11, floors=4)
    rnd = random.Random(21)
    seats, clear = [], []

    def ground(x, z):
        gap, _, level = track.gaps([(x, z)])
        return height(x, z, max(0.0, gap[0] - 0.3), level[0])

    def free(x, z, r):
        return track.gap(x, z) > r and all(math.hypot(x - a, z - b) > r + q for a, b, q in clear)
    road(world, surface, [("edge", 0.35, 0.22, "#f0ecff", 0, 0)], shoulder="#9aa2e2", step=3.2, columns=6, cut_colour=roof_road, sides=("#ff8fa8", "#ffd766", "#7fa8f4"), checks=("#ffffff", "#3f3f68"), arrows="#ff8fb4")
    cloth_barrier(world, CLOTH, SNOW, SNOW_LOW, panel=5.0, skip=[(BRIDGE[0] - 6, BRIDGE[1] + 6)], skip_cut=[(ROOF[0] - 8, ROOF[1])])
    bridge(world)
    for s in range(BRIDGE[0] - 4, BRIDGE[1] + 5, 6):
        clear.append((track.at(s)[0], track.at(s)[2], 10.0))
    for a, b in ((BRIDGE[0] - 9, BRIDGE[0] + 1), (BRIDGE[1] - 1, BRIDGE[1] + 9)):
        skirt(world, lambda k, j, side: mix("#8f5a3c", "#5f3b35", 0.6 * (j % 2)), a, b, bottom=_foot, step=1.25, layers=5, out=0.38)
    # the shortcut
    s = frost.gate(world)
    x, _, z = cut.at(s)
    clear.append((x, z, 8.0))
    frost.tip(world)
    frost.road_arrows(world, [7, 15, 23, 31, 52, 60, 68, 76, 106, 114], colour="#ff7a50")
    frost.planks(world, cut, ROOF[0] - 8, ROOF[0] + 1)
    for side in (-1, 1):  # wooden rails beside the ramp up
        pts = [cut.at(q, side * (cut.half(q) + 0.35), 0.0) for q in np.linspace(ROOF[0] - 8, ROOF[0] + 0.5, 5)]
        for y, r in ((0.95, 0.14), (0.5, 0.10)):
            world.add(paint(tube("rail", [(p[0], -p[2], p[1] + y) for p in pts], r, M(C(PLANK)), around=5, steps=1)), 390, "ramp")
        world.add(cap_line([(p[0], -p[2], p[1] + 1.1) for p in pts], 0.16, SNOW, seed=side), 390, "ramp")
        for p in pts:
            world.add(paint(log((p[0], -p[2], p[1] - 0.8), (p[0], -p[2], p[1] + 1.15), 0.16, C(PLANK_DARK), 5)), 390, "ramp")
    skirt(world, lambda k, j, side: mix(PLANK, PLANK_DARK, 0.3 + 0.5 * (k % 2)), ROOF[0] - 5, ROOF[0] + 1, bottom=-0.3, step=0.8, layers=1, lane=cut, out=0.42)
    long_barn(world, ground)
    x, z = cut.beside(69, 1, 9.4)
    world.add(barn(x, z, math.atan2(-60 - x, -42 - z), 1.12, LOW - 0.1), 430, "barn", ("small", "trim"))
    for q in range(40, 100, 6):
        clear.append((cut.at(q)[0], cut.at(q)[2], 7.0))
    clear.append((x, z, 7.5))
    for q in range(392, 500, 10):  # the barn shall be seen from the road
        clear.append((*track.beside(q, 1, 7.0), 4.0))
    for q in (12, 20, 28, 36):
        clear.append((*cut.beside(q, 1, 6.0), 5.0))
    for q in (318, 330, 342):
        clear.append((*track.beside(q, 1, 9.0), 5.0))
    for q, side in ((48, 1), (88, 1), (92, -1)):
        x, z = cut.beside(q, side, 3.4)
        if track.gap(x, z) > 1:
            world.add(lantern(x, z, ground(x, z)), cut.on(q), "lantern", coarse=lantern_far(x, z, ground(x, z)))
    town.stands(world, STANDS, seats, clear)
    for s in LIGHTS:
        if all(track.gap(*track.beside(s, side, 1.7)) > 0.6 for side in (-1, 1)):
            lights(world, s)
            for side in (-1, 1):
                clear.append((*track.beside(s, side, 1.7), 0.8))
        else:
            print("model   no room for lights at", s)
    # the square with the big tree
    tx, tz = 6.0, 60.0
    big_tree(world, tx, tz, ground(tx, tz) - 0.2)
    clear.append((tx, tz, 8.0))
    posts = [(tx + 13 * math.cos(q), tz + 13 * math.sin(q)) for q in np.linspace(0, TAU, 6, endpoint=False)]
    for k, (x, z) in enumerate(posts):
        y = ground(x, z)
        world.add(lantern(x, z, y), None, "lantern", coarse=lantern_far(x, z, y))
        clear.append((x, z, 0.8))
        x1, z1 = posts[(k + 1) % 6]
        world.add(frost.bunting((x, y + 3.3, z), (x1, ground(x1, z1) + 3.3, z1), 0.7, 14), None, "bunting", True)
        q = math.atan2(z - tz, x - tx) + TAU / 12
        bx, bz = tx + 10.5 * math.cos(q), tz + 10.5 * math.sin(q)
        if k % 2:
            world.add(bench(bx, bz, math.atan2(tx - bx, tz - bz), ground(bx, bz)), None, "bench", True)
        for e in range(3 if k % 2 == 0 else 0):
            px, pz = bx + 1.2 * (e - 1) * math.sin(q), bz - 1.2 * (e - 1) * math.cos(q)
            seats.append([round(px, 3), round(ground(px, pz), 3), round(pz, 3), round(math.atan2(tx - px, tz - pz) + math.pi, 3)])
    # houses in rows along the road, close to it, and a second row round the square
    homes = []
    for s in range(56, 1050, 23):
        for side in (-1, 1):
            q = s + (11 if side > 0 else 0)
            size = 1.0 + 0.16 * lump(q * 0.37, side)
            for out in (6.4, 9.0):
                x, z = track.beside(q, side, out * size + 0.4 * lump(q, 1.0))
                if track.gap(x, z) > 5.0 * size and free(x, z, 4.6 * size) and abs(track.at(q)[1] - ground(x, z)) < 1.8:
                    homes.append((q, side, x, z, size, track.yaw(q, side) + 0.25 * math.sin(q)))
                    clear.append((x, z, 4.4 * size))
                    break
    for q in np.linspace(0, TAU, 9, endpoint=False):
        x, z = tx + 25 * math.cos(q + 0.2), tz + 20 * math.sin(q + 0.2)
        if free(x, z, 4.8):
            homes.append((None, 1, x, z, 1.0, math.atan2(tx - x, tz - z)))
            clear.append((x, z, 4.6))
    # not all of them: some gaps between the houses for trees and the view
    homes = [h for i, h in enumerate(homes) if i % 6 not in (2, 5)]
    print("model   houses:", len(homes), [h[0] for h in homes])
    for i, (q, side, x, z, size, turn) in enumerate(homes):
        y, kind, storeys = ground(x, z) - 0.1, (i * 3 + (side > 0)) % 7, 2 if i % 4 == 1 else 1
        world.add(cottage(x, z, turn, size, y, kind, i % 3 == 0, storeys), q, "house", coarse=cottage(x, z, turn, size, y, kind, False, storeys, True))
        if i % 9 == 2 and i < 54:
            cx, cz = turn_at(x, z, turn, 6.2 * 0.27 * size, -0.5 * size)
            smoke(world, i // 9, cx, y + (2.7 + 2.3 * (storeys - 1) + 3.2 + 0.7) * size, cz)
        if i % 10 == 3 and q:
            bx, bz = turn_at(x, z, turn, 3.6 * size, 4.0 * size)
            if track.gap(bx, bz) > 1.6:
                world.add(bench(bx, bz, turn, ground(bx, bz)), q, "bench", True)
    # lanterns with little flags between them
    last = None
    for s in range(8, 1050, 31):
        side = 1 if (s // 31) % 4 < 2 else -1
        x, z = track.beside(s, side, 1.9)
        if not free(x, z, 0.9) or BRIDGE[0] - 12 < s < BRIDGE[1] + 12:
            last = None
            continue
        y = ground(x, z)
        world.add(lantern(x, z, y), s, "lantern", coarse=lantern_far(x, z, y))
        if last and last[3] == side and track.gap((x + last[0]) / 2, (z + last[2]) / 2) > 1.0:
            world.add(frost.bunting((last[0], last[1] + 3.5, last[2]), (x, y + 3.5, z), 0.9, 15), s, "bunting", True)
        last = (x, y, z, side)
        clear.append((x, z, 0.9))
    trees = places(world, 24, 3.4, 15.0, (1.3, 2.3), 3, clear=clear)
    for i, (x, z, k) in enumerate(trees):
        green, y = ("#2a7f68", "#33906a", "#28747a")[i % 3], ground(x, z) - 0.1
        shade.add(x, z, 1.6 * k, 0.55)
        world.add(fir(x, z, k, green, y), track.near(x, z)[0], "tree", coarse=fir(x, z, k, green, y, True))
    clear += [(x, z, k) for x, z, k in trees]
    for x, z, k in places(world, 52, 17.0, 60.0, (1.8, 3.2), 5, clear=clear, apart=1.0):
        shade.add(x, z, 1.4 * k, 0.4)
        world.add(fir(x, z, k, "#3f7f90", ground(x, z) - 0.6, True), None, "wood")
    for s, side, out in ((64, 1, 3.4), (250, -1, 4.0), (600, -1, 3.6), (1000, -1, 3.6)):
        x, z = track.beside(s, side, out)
        if free(x, z, 1.2):
            world.add(move(things.snowman_parts(), x, z, track.yaw(s, side), 1.6, ground(x, z)), s, "snowman", True)
            shade.add(x, z, 1.5, 0.5)
    for s0, side, n in ((225, 1, 5), (450, 1, 7), (700, 1, 6)):
        pts = [track.beside(s0 + 2.6 * i, side, 2.4) for i in range(n)]
        for i in range(n - 1):
            if min(track.gap(*p) for p in pts[i:i + 2]) > 1.2:
                world.add(move(fence(pts[i:i + 2], PLANK, PLANK_DARK, SNOW, 1.1), 0, 0, 0, 1, ground(*pts[i])), s0 + 2.6 * i, "fence", True)
    for x, z, r in places(world, 30, 2.2, 9.0, (0.7, 1.6), 9, clear=clear):
        world.add(paint(blob("heap", (r * 1.35, r, r * 0.5), (x, -z, ground(x, z)), M(C(SNOW)), around=8, rings=4)), None, "heap", True)
    # groups of penguins in front of their houses
    for q, side, x, z, size, turn in homes[::5]:
        for e in range(3):
            px, pz = turn_at(x, z, turn, -3.4 + 1.25 * e, 4.3 * size + rnd.uniform(-0.3, 0.3))
            if track.gap(px, pz) > 0.9:
                seats.append([round(px, 3), round(ground(px, pz), 3), round(pz, 3), round(turn, 3)])
    land(world, height, snow, (-215, 215, -235, 200), step=3.0, spacing=lambda x, z, gap: min(22.0, max(3.4, 1.9 + 0.38 * gap)))
    world.horizon(town.horizon(dusk, SUN, town.clouds(SUN, ("#c987c8", "#ffb08a"), ("#a57ad0", "#f090a8"), ("#8a70cc", "#c080c4")), (("#a884cc", "#6f68bc"), ("#b890d0", "#7f74c4"), ("#8f7cc4", "#524e9c")), "#ff9f7a"))
    world.horizon(stars())
    # the last lap
    frost.northern_lights(world, "LateLightsA", 0.6, 2.2, dusk, low=0.21, high=0.20, seed=2)
    frost.northern_lights(world, "LateLightsB", 3.5, 5.3, dusk, low=0.20, high=0.20, seed=4, tones=("#ff9be0", "#7fd4ff", "#7dffc4"))
    frost.lantern_row(world, "LateLanterns", track.n - 62, track.n - 8, 18, out=2.4)
    for i, (x, y, z, size, tones) in enumerate(((60, 34, 40, 11, ("#ffc21f", "#ff5a3c")), (-60, 38, 30, 12, ("#38d0ff", "#a46cff")), (20, 36, -100, 12, ("#ff4fa0", "#ffc21f")))):
        frost.firework(world, "LateSpark%d" % i, x, y, z, size, tones, i + 1)
    world.save({"seats": seats, "fans": 0.16, "fan_size": 1.35,
                "sky": {"top": "#434fae", "horizon": "#f094b0", "ground": "#a79ae0"},
                "sun": {"color": "#ffc7b8", "energy": 0.56, "yaw": SUN, "pitch": -0.60}, "ambient": {"color": "#c9c8ff", "energy": 0.80},
                "fog": {"color": "#b792d6", "density": 0.42, "begin": 60, "end": 270},
                "dust": "#e9ebff", "road": "snow"})


if __name__ == "__main__":
    main()
