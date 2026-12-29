"""The space world of the kart racing -> assets/models/kart/world_space.glb and .json (docs/references/kart_tracks_space.jpg, in the middle): a rainbow road
between planets, with blocks of coloured glass on both sides; it crosses above itself on a white bridge. The shortcut runs over the golden ring of the big smiling planet.
What floats around: kart_planets.py, kart_orbit.py, the road: kart_road.py.
Usage: tools/blender/build.sh kart_space.py"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kart_orbit as orbit  # noqa: E402
import kart_planets as planets  # noqa: E402
import kart_road as kit  # noqa: E402
import kart_valley as valley  # noqa: E402
from kart_orbit import P  # noqa: E402
from kart_soft import A, TAU, Heap, ball, lin, mix, node, one_kind, ringed, smooth, star, wild  # noqa: E402
from shapes import reset  # noqa: E402

RAINBOW = ["#ff8fae", "#ffad7a", "#ffdf80", "#9fe8a0", "#86dcf0", "#93adfa", "#c49bf5"]
GOLDEN = ["#ffb52e", "#fff0b8", "#ff9fd0", "#fff0b8"]
GLASS = ["#c47dff", "#ffe45c", "#55dcf5", "#ff82cb"]
GOLD = ["#f2a93a", "#ffe7a0", "#ffc84e", "#fff4cf", "#ffc84e", "#ffe7a0", "#f2a93a"]
BRIDGE = (250, 316)             # samples of the white bridge
SMILER = (-55.0, 14.0, -62.0)    # the big planet, its size
BIG = 15.5
NIGHT, VIOLET, PINK, BLUE = "#17103f", "#3a1f78", "#8a3f9f", "#2b4aa8"


def rainbow(s, u, h):
    k = (u / h + 1) / 2 * 6
    i = int(min(5, max(0, k)))
    c = mix(RAINBOW[i], RAINBOW[i + 1], smooth(0.1, 0.9, k - i))
    return c * (0.95 + 0.05 * math.sin(s * 0.12 + u * 0.3))


def bars(world):
    """Thin bright lines across the road, like in a net, every 12 metres."""
    track = world.track
    n = round(track.n / 12)
    verts, faces, colors = [], [], []
    for k in range(1, n):
        s = track.n * k / n
        if track.rise(s) or track.rise(s + 2) or track.rise(s - 2):
            continue
        h, base = track.half(s) - 0.3, len(verts)
        for j in range(8):
            u = -h + 2 * h * j / 7
            verts += [track.at(s, u, 0.03), track.at(s + 0.13, u, 0.03)]
            colors += [mix(rainbow(s, u, h), "#ffffff", 0.75)] * 2
        faces += [(base + j * 2, base + j * 2 + 1, base + j * 2 + 3, base + j * 2 + 2) for j in range(7)]
    world.floor(verts, faces, colors)


def golden(s, u, h):
    """The road on the ring: bands of gold and cream with fine sparkles."""
    k = (u / h + 1) / 2 * 6
    i = int(min(5, max(0, k)))
    return mix(GOLD[i], GOLD[i + 1], smooth(0.25, 0.75, k - i)) * (0.95 + 0.05 * math.sin(s * 0.5 + u * 2))


def ring_paint(track, soft=24):
    """The shortcut leaves the rainbow at its violet edge and turns into gold."""
    c = track.cut

    def f(s, u, h):
        k = float(smooth(c.split_ - soft, c.split_ + 3, s) * (1 - smooth(c.join_ - 3, c.join_ + soft, s)))
        i = c.on(s)
        x, _, z = c.at(s, u)
        m = track.near(x, z)[0] if k < 1 else i
        half = track.half(m)
        px, _, pz = track.at(m)
        across = min(half, math.hypot(x - px, z - pz))
        return mix(rainbow(i, across * c.side, half), golden(s, u, h), k)
    return f


def hull(world):
    """The side and the round belly of the road with glowing stripes; seen where it passes over itself. The bridge is white, the shortcut golden."""
    track = world.track
    normal, gold, white = (["#f2e6ff", "#6a4fc8", "#5a7ae8", "#e88fd8"], ["#fff4cf", "#e8963a", "#f2b04a", "#ffd878"], ["#ffffff", "#eef0ff", "#cfd4f2", "#b9bfe6"])

    def colour(k, j, side, lane):
        on = BRIDGE[0] < k * 5 < BRIDGE[1] and lane is track
        return lin((white if on else normal if lane is track else gold)[j]) * (1.0 if j == 0 or on else 1.15 if k % 2 else 0.85)
    orbit.belly(world, lambda h: [(h + 0.80, 0.02), (h + 0.86, -0.38), (h * 0.62, -1.05), (h * 0.2, -1.35), (0, -1.35)], colour)


def bridge(world):
    """The white toy bridge where the road crosses above itself: railings, two arches and four legs that stand on floating stones."""
    track = world.track
    a, b = BRIDGE
    n = 22
    for side in (-1, 1):
        for part in range(2):
            h, low = Heap(), Heap()
            for i in range(n // 2 * part, n // 2 * (part + 1)):
                s0, s1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
                u0, u1 = (side * (track.half(s) + 0.42) for s in (s0, s1))
                for up, r in ((1.42, 0.17), (0.86, 0.09)):
                    one = orbit.bar(P(track, s0, u0, up), P(track, s1, u1, up), r, "#ffffff", 6 if r > 0.1 else 4)
                    h.set(one)
                    low.set(one if r > 0.1 else Heap())
                turned = track.yaw(s0)
                x, y, z = track.at(s0, u0, -0.3)
                h.set(orbit.block(0.42, 0.42, 1.85, "#f4f2ff", "#ff9fd8" if i % 2 else "#8fd8ff", cham=0.08, bevel=0.1), (x, y, z), turned)
                q = [P(track, s0, u0 - 0.36, 0.0), P(track, s1, u1 - 0.36, 0.0), P(track, s1, u1 - 0.36, 0.34), P(track, s0, u0 - 0.36, 0.34), P(track, s1, u1 + 0.36, 0.34), P(track, s0, u0 + 0.36, 0.34), P(track, s1, u1 + 0.36, -0.9), P(track, s0, u0 + 0.36, -0.9)]
                curb = Heap().faces(q, [(0, 1, 2, 3), (3, 2, 4, 5), (5, 4, 6, 7)], ["#dcdcf4", "#ffffff", "#e8e6fb"], "paint_both", flat=True)
                h.set(curb)
                low.set(curb)
            world.set(h, (0, 0, 0), s=a + 1 if part == 0 else b - 1, hush=True, low=low)
    # the arches between the legs, the legs and what they stand on
    s0, s1 = 263.0, 317.0
    rows = 14
    h = Heap()
    for side in (-1, 1):
        v, f = [], []
        for i in range(rows + 1):
            t = i / rows
            s = s0 + (s1 - s0) * t
            u = side * (track.half(s) + 0.1)
            v += [P(track, s, u, -0.3), P(track, s, u, -1.6 - 6.0 * (2 * t - 1) ** 4), P(track, s, u - side * 1.1, -1.6 - 6.0 * (2 * t - 1) ** 4)]
        for i in range(rows):
            f += [(3 * i, 3 * i + 3, 3 * i + 4, 3 * i + 1), (3 * i + 1, 3 * i + 4, 3 * i + 5, 3 * i + 2)]
        h.faces(v, f, ["#fbfaff", "#c9cbee"] * rows, "paint_both", flat=True)
    for s in (s0, s1):
        x, y, z = track.at(s)
        foot = -5.0
        for side in (-1, 1):
            u = side * (track.half(s) - 0.5)
            px, _, pz = track.at(s, u)
            h.set(orbit.block(2.0, 2.4, y - foot - 0.8, "#f2f1ff", "#ffffff", "#b4b6e4", cham=0.4), (px, foot, pz), track.yaw(s))
            h.set(orbit.block(2.7, 3.1, 1.0, "#ffffff", "#ffffff", "#c9cbee", cham=0.5), (px, y - 2.3, pz), track.yaw(s))
            h.set(orbit.block(3.0, 3.4, 1.2, "#ff9fd8" if side > 0 else "#8fd8ff", None, None, cham=0.6), (px, foot, pz), track.yaw(s))
        h.set(orbit.bar(P(track, s, -track.half(s) + 0.6, -y + 1.0), P(track, s, track.half(s) - 0.6, -y + 1.0), 0.55, "#e4e4fa", 7))
        rock = planets.stone(3, 0)
        h.set(rock, (x, foot - 5.2, z), track.yaw(s), (11.5, 6.5, 8.6))
        for k, e in enumerate((-1, 1)):
            gx, _, gz = track.at(s, e * 10.6)
            h.set(planets.crystal(3.4, 0.8, *planets.GEMS[k]), (gx, foot - 1.2, gz), 0.4 * e)
    world.set(h, (0, 0, 0), s=(s0 + s1) / 2, hush=True)


def smiler(world):
    """The big purple planet with its face, and the golden ring round it, that carries the shortcut."""
    track, c = world.track, world.track.cut
    cx, cy, cz = SMILER
    P_ = planets
    one = Heap().set(P_.lit(Heap().set(P_.planet(P_.bands(["#7a48cc", "#9a62e4", "#c98af5", "#a86cf0", "#e2acff", "#b478f2", "#8a55dc", "#c08cf6", "#9560e0"], 0.09, 2), 34, 22), tilt=0.12, roll=-0.10)))
    for lon in (math.atan2(0.72, 0.70), math.atan2(0.72, 0.70) + math.pi):  # one towards those who come over the bridge, one for the ring
        one.set(orbit.smile(lon, 0.20, 1.2, cheeks="#ff9ab0"))
    world.distance(Heap().set(one, SMILER, 0.0, BIG))
    # the ring: along the shortcut, then back round the other side of the planet
    a, b = c.split_ - 1, c.join_ + 1
    rows = []  # middle (x, y, z), to the inside (x, z), half of the road or of the band there, room outside, room inside

    def free(x, z):
        return float((np.hypot(track.xz[:, 0] - x, track.xz[:, 1] - z) - track.half_).min())
    for s in np.linspace(a, b, 46):
        x, y, z = c.at(s)
        q = A((cx - x, cz - z))
        dist = np.linalg.norm(q)
        w = c.way(s)
        inside = A((-w[1], w[0])) * c.side
        edge = c.half(s) + 0.8
        rows.append((x, y, z, *inside, edge, max(0.0, min(3.0, free(x - inside[0] * edge, z - inside[1] * edge) - 1.1)), min(7.0, dist - edge - BIG * 0.93), False))
    ang = lambda p: math.atan2(p[0] - cx, p[2] - cz)  # noqa: E731
    t0, t1 = ang(rows[-1]), ang(rows[0])
    while t1 > t0:
        t1 -= TAU
    if t0 - t1 > math.pi * 1.6:
        t1 += TAU
    both = np.vstack([track.all, c.all])
    n = 40
    far = []
    for i in range(-1, n + 2):  # how far out it may reach
        e = t0 + (t1 - t0) * i / n
        d = A((math.sin(e), math.cos(e)))
        r = 17.0
        while r < 44 and (np.hypot(both[:, 0] - cx - d[0] * r, both[:, 2] - cz - d[1] * r) - both[:, 5]).min() > 1.1:
            r += 0.2
        far.append(min(r, 27 + 60 * (abs(i / n - 0.5)) ** 3))
    calm = [min(far[max(0, i - 3):i + 4]) for i in range(len(far))]
    calm = [min(far[i], float(np.mean(calm[max(0, i - 3):i + 4]))) for i in range(len(far))]
    for i, r in zip(range(-1, n + 2), calm):
        t = i / n
        e = t0 + (t1 - t0) * t
        d = A((math.sin(e), math.cos(e)))
        k = float(smooth(0, 0.3, t) * (1 - smooth(0.7, 1, t)))
        inner = max(16.4, r - 7.0 - 3.0 * k)
        half, mid = (r - inner) / 2, (r + inner) / 2
        y = rows[45][1] + (rows[0][1] - rows[45][1]) * float(smooth(0, 1, t))
        rows.append((cx + d[0] * mid, y - 0.15, cz + d[1] * mid, -d[0], -d[1], half * 0.55, half * 0.45, half * 0.45, True))
    rows.append(rows[0])
    bands = [(-1, 1.0, "#d98a34"), (-1, 0.72, "#ffe9b0"), (-1, 0.40, "#f7b84a"), (1, 0.0, "#ffe9b0"), (1, 0.22, "#f4ad42"), (1, 0.50, "#fff0c4"), (1, 0.62, "#f7bd55"), (1, 1.0, None)]
    for side in range(2):  # the outer and the inner bands
        own = [q for q in bands if q[0] == (-1, 1)[side]]
        for i in range(len(rows) - 1):
            if rows[i][8] != rows[i + 1][8]:
                continue
            v, f, col = [], [], []
            stops = [q[1] for q in own] + ([0.0] if side == 0 else [])
            for p in rows[i:i + 2]:
                for q in stops:
                    u = -(p[5] + q * p[6]) if side == 0 else p[5] + q * p[7]
                    v.append((p[0] + p[3] * u, -(p[2] + p[4] * u), p[1] - 0.16 + (0.10 if q in (0.0,) else 0)))
            m = len(stops)
            for j in range(m - 1):
                f.append((j, j + 1, m + j + 1, m + j))
                col.append(own[j][2])
            world.set(Heap().faces(v, f, col, "paint_both", flat=True), (0, 0, 0), s=c.on(a + (b - a) * min(i, 45) / 45) if i < 45 else 440, hush=True)
    for i in range(46, len(rows) - 2):  # where no road runs
        v, f = [], []
        for p in rows[i:i + 2]:
            for q in np.linspace(-1, 1, 7):
                v.append((p[0] + p[3] * q * p[5], -(p[2] + p[4] * q * p[5]), p[1] - 0.10))
        f = [(j, j + 1, 8 + j, 7 + j) for j in range(6)]
        world.set(Heap().faces(v, f, GOLD[:6], "paint_both", flat=True), (0, 0, 0), s=440, hush=True)


def glass(world, long=2.7, gap=0.16, high=0.92, thick=0.80, out=0.06):
    """Thick glowing blocks with bright edges. From far away: three plain faces."""
    for track, side, gone in kit._walls(world, [BRIDGE], ()):
        for a, b, k in orbit.spans(track, long, gone):
            a, b = a + gap / 2, b - gap / 2
            c = lin((GLASS if track.closed else GOLDEN)[(k + (2 if side > 0 else 0)) % 4])
            pale, deep, heart = mix(c, "#ffffff", 0.80), c * 0.94, mix(c, "#ffffff", 0.35)

            def at(p, q, y):
                s = a + (b - a) * p
                x, yy, z = track.at(s, side * (track.half(s) + out + thick * q), y)
                return x, -z, yy
            e, g, t = 0.16 / (b - a), 0.18, high - 0.15
            v, col, f = [], [], []

            def quad(points, colors):
                base = len(v)
                v.extend(at(*p) for p in points)
                col.extend(colors)
                f.append(tuple(range(base, base + len(points))) if side > 0 else tuple(range(base + len(points) - 1, base - 1, -1)))
            # front: a darker heart that gets lighter upwards, inside a bright frame
            quad([(e, 0, 0.12), (1 - e, 0, 0.12), (1 - e, 0, t), (e, 0, t)], [deep, deep, heart, heart])
            quad([(0, 0, -0.04), (1, 0, -0.04), (1 - e, 0, 0.12), (e, 0, 0.12)], [pale] * 4)
            quad([(0, g, high * 0.9), (0, 0, -0.04), (e, 0, 0.12), (e, 0, t)], [pale] * 4)
            quad([(1, 0, -0.04), (1, g, high * 0.9), (1 - e, 0, t), (1 - e, 0, 0.12)], [pale] * 4)
            quad([(e, 0, t), (1 - e, 0, t), (1, g, high), (0, g, high)], [pale] * 4)
            quad([(0, g, high), (1, g, high), (1, 1 - g, high), (0, 1 - g, high)], [mix(c, "#ffffff", 0.30)] * 4)
            quad([(0, 1 - g, high), (1, 1 - g, high), (1, 1, 0), (0, 1, 0)], [pale, pale, deep, deep])
            quad([(0, 1, -0.04), (0, 0, -0.04), (0, g, high), (0, 1 - g, high)], [deep] * 4)
            quad([(1, 0, -0.04), (1, 1, -0.04), (1, 1 - g, high), (1, g, high)], [deep] * 4)
            fine, near = Heap().faces(v, f, A(col), flat=True), (v, col, f)
            v, col, f = [], [], []
            quad([(0, 0, 0), (1, 0, 0), (1, 0, high), (0, 0, high)], [c, c, pale, pale])
            quad([(0, 0, high), (1, 0, high), (1, 1, high), (0, 1, high)], [mix(c, "#ffffff", 0.5)] * 4)
            quad([(1, 1, 0), (0, 1, 0), (0, 1, high), (1, 1, high)], [c, c, pale, pale])
            world.set(fine, (0, 0, 0), s=track.on((a + b) / 2), low=Heap().faces(v, f, A(col), flat=True))


def arch(world, s, stars=True):
    """A small rainbow over the road, 10 metres high, with a star on top."""
    track = world.track
    h = track.half(s) + 1.7
    v, c, f = [], [], []
    x0, y0, z0 = track.at(s)
    wx, wz = track.way(s)
    n = 22
    for side in (-0.35, 0.35):
        for j in range(6):
            for i in range(n + 1):
                a = math.pi * i / n
                r = h + 0.42 * j
                u, y = r * math.cos(a), r * math.sin(a) * 1.13 - 0.2
                v.append((x0 - wz * u + wx * side, -(z0 + wx * u + wz * side), y0 + y))
    m = 6 * (n + 1)
    for j in range(5):
        for i in range(n):
            a = j * (n + 1) + i
            f += [(a, a + 1, a + n + 2, a + n + 1), (m + a, m + a + n + 1, m + a + n + 2, m + a + 1)]
            c += [RAINBOW[j if j < 3 else j + 1]] * 2
    for j in (0, 5):
        for i in range(n):
            a = j * (n + 1) + i
            f.append((a, m + a, m + a + 1, a + 1))
            c.append("#fff4d8")
    world.set(Heap().faces(v, f, [c[i] for i in range(len(c))], "paint_both", flat=True), (0, 0, 0), s=s)
    yaw = track.yaw(s) + math.pi
    if stars:
        world.set(one_kind(star(1.5, "#ffc93c", "#fff0a0"), "paint_both"), (x0, y0 + h * 1.13 + 3.0, z0), yaw, s=s)
    for side in (-1, 1):  # little clouds at both ends
        for k, (d, e, r) in enumerate(((0, 0, 1.5), (1.5, 0.5, 1.1), (0.6, -1.4, 1.1), (0.5, 1.6, 1.0))):
            x, y, z = track.at(s + e, side * (h + 1.4 + d))
            b = ball((x, -z, y - 0.4), (r, r, r * 0.8), "#ffffff", None, 8, 5)
            b.shade = np.array([lin("#cfc0ff") * (1 - q) + q for q in 0.5 + 0.5 * b.n[:, 2]])
            b.soft = []
            world.set(Heap().pieces(b), (0, 0, 0), s=s, low=False)


def sky(a, up):
    """Dark violet with bright clouds of colour, also below."""
    x, y, z = math.sin(a) * math.cos(up), math.sin(up), math.cos(a) * math.cos(up)
    n = 0.5 + 0.5 * math.sin(x * 2.6 + 1.7 * math.sin(y * 3.1 + 1.0) + z * 1.9)
    m = 0.5 + 0.5 * math.sin(z * 3.0 - 1.5 * math.sin(x * 2.7) + y * 4.0 + 2.0)
    q = 0.5 + 0.5 * math.sin(x * 7 + z * 5 + 3 * math.sin(y * 5 + x * 2))
    band = math.exp(-((y - 0.32 * math.sin(a + 0.6) - 0.05) / 0.30) ** 2)
    c = mix(NIGHT, VIOLET, 0.75 * band + 0.25 * n)
    c = mix(c, PINK, 0.62 * band * float(smooth(0.45, 1.0, n * (0.6 + 0.4 * q))))
    c = mix(c, BLUE, 0.60 * band * float(smooth(0.5, 1.0, m * (0.6 + 0.4 * q))))
    return c


def heaven(world, radius=430.0, colours=sky, seed=9, low=-0.75, many=(700, 90)):
    """The dome, all round and below, and the stars in it."""
    rows = [-1.57, -1.25, -0.95, -0.7, -0.5, -0.34, -0.2, -0.08, 0.04, 0.16, 0.28, 0.42, 0.58, 0.78, 1.0, 1.25, 1.57]
    world.horizon(kit.dome(colours, radius, 44, rows=[q for q in rows if q > low * 2.1]))
    rnd = random.Random(seed)
    v, c, f = [], [], []

    def spark(points, big, thin, color):
        up = math.asin(rnd.uniform(low, 0.95))
        a = rnd.uniform(0, TAU)
        d = A((math.sin(a) * math.cos(up), -math.cos(a) * math.cos(up), math.sin(up)))
        side = np.cross(d, (0, 0, 1.0))
        side /= np.linalg.norm(side)
        high = np.cross(side, d)
        base = len(v)
        n = points * 2 if points > 2 else 4
        for i in range(n):
            r = big if i % 2 == 0 or points == 2 else big * thin
            b = TAU * i / n
            v.append(d * (radius - 12) + side * r * math.sin(b) + high * r * math.cos(b) * (1.25 if points == 4 else 1))
            c.append(lin(color))
        f.append(tuple(range(base, base + n)))
    for _ in range(many[0]):
        spark(2, rnd.uniform(0.8, 1.7), 1, rnd.choice(("#ffffff", "#d8e4ff", "#ffe9c0", "#e6d0ff")))
    for _ in range(many[1]):
        spark(4, rnd.uniform(3.0, 6.0), 0.16, rnd.choice(("#ffffff", "#dff2ff", "#fff3cf")))
    # fans of triangles would leave the thin arms: every star is cut from its middle
    h = Heap()
    v2, f2, c2 = list(v), [], list(c)
    for one in f:
        m = len(v2)
        v2.append(np.mean([v[i] for i in one], axis=0))
        c2.append(c[one[0]])
        f2 += [(m, one[i], one[(i + 1) % len(one)]) for i in range(len(one))] if len(one) > 4 else []
        if len(one) == 4:
            f2.append(one)
    world.distance(h.faces(v2, f2, A(c2), "glowfar", normals=[(0, 0, 1)] * len(v2)))


def planets_(world):
    P = planets
    stripes = lambda *c: P.planet(P.bands(list(c)), 24, 14)  # noqa: E731
    lilac = stripes("#3f7fd8", "#6cb4f5", "#b8e4ff", "#5fa4f0", "#d0f0ff", "#4a8ae0", "#8fd0ff").set(ringed(1.35, 2.05, ["#8f7ff0", "#ffb8e8", "#a8e8ff", "#c9b0ff"], 44, "glow"))
    teal = stripes("#2fa8a8", "#6fe0cf", "#3fc0b8", "#a8f5e0", "#4fd0c0", "#8fecd8", "#35b0b0").set(ringed(1.3, 1.75, ["#bfeaff", "#7fc8f0", "#dff6ff"], 44, "glow"))
    orange = stripes("#e8703c", "#ffb05a", "#ffd890", "#f08a4a", "#ffc070", "#e8703c")
    home = P.planet(P.islands("#4aa0f0", "#7ae08a"), 26, 16)
    pink = stripes("#ff8fc8", "#ffc0e0", "#ff9fd0", "#ffe0f0", "#ff8fc8").set(ringed(1.3, 1.6, ["#fff0a8", "#ffd86b"], 40, "glow"))
    blue = stripes("#3f6fe0", "#5a9af5", "#8fc8ff", "#4f86ee")
    for one, at, size, tilt, roll in ((lilac, (-215, 34, 4), 34, 0.35, 0.25), (orange, (130, 38, -165), 26, 0.2, 0.3), (teal, (-2, 34, 205), 30, 0.30, -0.35), (home, (46, -6, 18), 15, 0.3, 0.2),
                                      (blue, (-200, 6, 128), 20, 0.1, 0.4), (orange, (205, -34, 120), 18, 0.4, 0.0), (teal, (165, 70, -80), 13, 0.35, 0.3),
                                      (pink, (-175, 52, -215), 25, 0.4, -0.3), (blue, (-20, -90, -20), 34, 0.0, 0.0), (home, (-120, 78, 190), 15, 0.2, 0.1), (lilac, (60, 92, -235), 17, 0.5, -0.3)):
        world.distance(P.lit(Heap().set(one, at, 0.0, size, tilt=tilt, roll=roll)))
    # the cheese moon has its own light and turns slowly
    moon = Heap().set(P.cheese(), size=1.0)
    moon.set(one_kind(ringed(1.28, 1.95, ["#7fe8d8", "#9f86f5", "#ff9fd8", "#8fd8ff", "#c0a8ff"], 56), "paint_both"))
    obj = node("SpinMoon", Heap().set(moon, size=36.0), (192, 34, 30))
    obj.rotation_euler = (0.30, -0.34, 0.0)


def floating(world, many=118, satellites=((70, 1, 9, 5.5, 4.0, 0.5), (246, -1, 9, 6, 3.6, -0.6), (470, -1, 9, 6, 4.0, 0.6)), clear=(), seed=5, grey=None):
    """Stones with crystals, stars and a few machines beside the road; the speed is felt by them."""
    track = world.track
    rnd = random.Random(seed)
    P = planets
    stones = [P.stone(k) for k in range(5)]
    plain = [P.stone(k, 0) for k in range(5)]
    if grey:
        for one in stones + plain:
            one.paint(lambda v, n, c: np.where(c.max(1, keepdims=True) - c.min(1, keepdims=True) > 0.5, c, (c * 0.25 + lin(grey) * 0.75) * (0.6 + 0.8 * c.mean(1, keepdims=True))))
    rows = np.vstack([q.all for q in (track, track.cut)])
    gold = [star(1, *c) for c in (("#ffc42e", "#fff0a0"), ("#ffd86b", "#fff8d0"), ("#ff9fd8", "#ffe0f4"))]
    done = list(clear)
    first = len(done)

    def free(x, y, z, r):
        d = np.hypot(rows[:, 0] - x, rows[:, 2] - z) - rows[:, 5]
        over = y - rows[:, 1]
        return not bool(((d < r + 1.6) & (over < 6.5 + r)).any() or ((d < r + 0.5)).any()) and all(math.dist((x, y, z), q[:3]) > r + q[3] + 1.5 for q in done)
    for k in range(4000):
        if len(done) - first >= many:
            break
        s, side, out = rnd.uniform(0, track.n), rnd.choice((-1, 1)), rnd.uniform(3.5, 26)
        x, z = track.beside(s, side, out)
        kind = len(done) % 5
        r = rnd.uniform(0.9, 1.7) * (1 + out / 24) if kind in (0, 1, 2) else rnd.uniform(0.7, 1.1) * (1 + out / 30)
        y = track.all[int(s) % track.n][1] + (rnd.uniform(-3.0, 1.2) if kind in (0, 1, 2) else rnd.uniform(1.5, 8.0))
        if not free(x, y, z, r):
            continue
        done.append((x, y, z, r))
        if kind in (0, 1, 2):
            i = rnd.randrange(5)
            world.set(stones[i], (x, y, z), rnd.uniform(0, TAU), r, s=s, low=plain[i])
        else:
            world.set(gold[k % 3], (x, y, z), track.yaw(s) + math.pi + rnd.uniform(-0.5, 0.5), r, s=s, roll=rnd.uniform(-0.4, 0.4))
    for s, side, out, up, size, turn in satellites:
        x, z = track.beside(s, side, out)
        world.set(P.satellite(), (x, track.y[s] + up, z), track.yaw(s, side) + turn, size, s=s, roll=0.3)


def gate(world, s):
    """The way onto the ring: a golden hoop with stars."""
    c = world.track.cut
    h = Heap().set(orbit.hoop(6.6, 0.55, lambda a: mix("#f2a43a", "#fff0b8", 0.5 + 0.5 * math.sin(a * 8)), 30, 6), (0, 1.6, 0))
    h.set(orbit.hoop(6.0, 0.16, "#fff6cc", 26, 4, "glow"), (0, 1.6, 0))
    for k, (q, one) in enumerate(((0.62, 0.8), (0.27, 1.0), (0.0, 1.5), (-0.27, 1.0), (-0.62, 0.8))):
        h.set(star(one, *(("#ff8fd0", "#ffe6f6") if k % 2 else ("#ffc42e", "#fff6c0"))), (6.9 * math.sin(q * 1.9), 1.6 + 6.9 * math.cos(q * 1.9) + (0.7 if k == 2 else 0), 0.55))
    x, y, z = c.at(s)
    world.set(h, (x, y, z), c.yaw(s) + math.pi, s=c.on(s), hush=True)


def main():
    reset()
    track = kit.Track("space")
    world = valley.valley(track, pieces=8, floors=3)
    c = track.cut
    marks = [("mid", u, 0.09, "#ffffff", 0, 0) for u in (-2.75, -0.92, 0.92, 2.75)]
    kit.road(world, rainbow, marks=marks, columns=9, step=3.0, shoulder="#e9dcff", checks=("#ffffff", "#4a3a8a"), sides=("#ff7ac0", "#ffd84a", "#5ad0ff"), lip="#ffffff", arrows="#ffffff",
             cut_colour=ring_paint(track), cut_marks=[("edge", 0.22, 0.16, "#ffffff", 0, 0)])
    orbit.neon(world, track, ("edge", 0.38), 0.20, "#ffffff", up=0.015, shine=False)  # as marks they would leave slits in the road where the shortcut opens
    for u in (-4.6, 4.6):
        orbit.neon(world, track, u, 0.09, "#ffffff", up=0.015, shine=False)
    verts, faces = [], []
    s = np.linspace(c.split_ - 3, c.join_ + 3, 60)
    for u, w in ((-2.9, 0.55), (-1.0, 0.2), (1.0, 0.2), (2.9, 0.55)):  # the bands of the ring
        e = len(verts)
        for i, q in enumerate(s):
            verts += [c.at(q, u - w / 2, 0.035 + c.sink(q)), c.at(q, u + w / 2, 0.035 + c.sink(q))]
            faces += [(e + 2 * i, e + 2 * i + 1, e + 2 * i + 3, e + 2 * i + 2)] if i < len(s) - 1 else []
    world.floor(verts, faces, ["#fff3c8"] * len(verts))
    bars(world)
    hull(world)
    glass(world)
    bridge(world)
    smiler(world)
    valley.chevrons(world, "#fff6b0", "#8a3fe0", c.split_ - 9, 4, 5.5)
    valley.chevrons(world, "#ffffff", "#e0508a", c.split_ + 26, 3, 5.5)
    sx, sz, m = orbit.fork(world, ("#ff5fb4", "#ffe45c"), plate="#ffe2a0", size=1.1)
    gate(world, m + 5)
    for s in (76, 395, 474, 762):
        arch(world, s)
    seats = []
    clear = [orbit.stand(world, s, side, seats) for s, side in ((32, 1), (56, -1), (776, 1), (790, -1))]
    clear = [(x, 1.0, z, r) for x, z, r in clear] + [(*SMILER, BIG + 6), (track.at(284)[0], 3.0, track.at(284)[2], 22.0), (sx, track.level(sx, sz) + 3, sz, 6)]
    planets_(world)
    floating(world, clear=clear)
    heaven(world)
    node("DriveRocket0", Heap().set(planets.rocket(), size=5.0), (60, 30, 10))
    node("DriveComet0", Heap().set(planets.comet(), size=2.2), (-100, 70, 60))
    x, y, z = track.at(655, -17)
    node("BobSaucer", Heap().set(planets.saucer(), size=4.2), (x, 7.0, z))
    orbit.late_comets("LateComets", (-150, 50, -60), 7, 2, 3.4, 0.9)
    orbit.late_ring("LateStars", track, 90, 12.0)
    orbit.late_ring("LateStars2", track, 640, 12.0)
    orbit.late_fireworks("LateFireworks", (190, 40, 60))
    world.save({"seats": seats, "fans": 0.18, "fan_size": 1.3, "sky": {"top": NIGHT, "horizon": VIOLET, "ground": NIGHT}, "sun": {"color": "#fff4e6", "energy": 0.50, "yaw": 0.7, "pitch": -0.85},
                "ambient": {"color": "#e2dcff", "energy": 0.90}, "dust": "#ffe9a8", "spin": {"SpinMoon": 0.12},
                "paths": {"Rocket": {"points": [[60, 26, 100], [120, 30, 80], [150, 32, 20], [130, 34, -40], [70, 34, -70], [0, 34, -80], [-60, 38, -125], [-130, 34, -120], [-145, 30, -60], [-120, 28, 10], [-115, 26, 80], [-40, 24, 105]], "speed": 24.0},
                          "Comet": {"points": [[-260, 120, 160], [-60, 150, 280], [200, 130, 220], [310, 110, 0], [220, 130, -230], [-20, 150, -300], [-250, 125, -190], [-320, 110, 0]], "speed": 45.0}}})


if __name__ == "__main__":
    main()
