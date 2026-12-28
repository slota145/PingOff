"""The canyon of the bones in the valley of the dinosaurs -> assets/models/kart/world_bones.glb and .json (docs/references/kart_tracks_dino.jpg, in the middle): the upper
road ends with a ramp and flies over a red canyon in which the own road runs below, then through the ribs of a standing giant; the shortcut runs over the back and
down the tail of a big sleeping long neck. Shared with the other two: kart_valley.py. Usage: tools/blender/build.sh kart_bones.py"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kart_beasts as beasts  # noqa: E402
import kart_dino as dino  # noqa: E402
import kart_road as kit  # noqa: E402
import kart_valley as valley  # noqa: E402
from kart_soft import A, TAU, Heap, ball, curve, cut, ell, lin, lump, melt, mix, node, rope, smooth, turn  # noqa: E402
from shapes import reset  # noqa: E402

UP = (262, 322)                 # the upper road stands on wood here, with the jump in the middle
PLATEAU = (200, 360)            # the upper road that makes the land high
CANYON = (742, 868)             # the lower road between the red walls
STREAM = (752, 838)             # where water runs beside it, on the left
BODY = (45, 101)                # metres of the shortcut on the sleeping one
HEAD, NECK, SHOULDER, HIP, TAIL = 492, 500, 512, 540, 590   # the skeleton along the road; it looks at those who come
VOLCANO = (-205.0, -34.0)
STANDS = [(8, 1), (22, 1), (1092, 1), (1080, 1)]
SKIN, SKIN_DARK, SKIN_LIGHT = "#66c455", "#3a9a4c", "#a8e070"


class Ground:
    """The land: a high plain round the upper road, cut by the canyon."""

    def __init__(self, track):
        self.track = track
        a, b = CANYON
        self.low = track.all[a:b]
        self.high = track.all[PLATEAU[0]:PLATEAU[1]]
        keep = np.ones(track.n, bool)
        keep[a:b] = False
        self.rest = np.vstack([track.all[keep], track.cut.all[30:BODY[0]], track.cut.all[BODY[1]:-20]])

    def room(self, s, side):
        """How wide the floor of the canyon is beside the road."""
        return 2.3 + (6.2 * float(smooth(STREAM[0] - 8, STREAM[0] + 4, s) * (1 - smooth(STREAM[1] - 4, STREAM[1] + 8, s))) if side < 0 else 0.0)

    def plain(self, x, z):
        """The land without the canyon."""
        q = self.rest
        w = 1 / np.maximum(np.hypot(q[:, 0] - x, q[:, 2] - z) - q[:, 5], 0.2) ** 4
        return float((w * q[:, 1]).sum() / w.sum())

    def canyon(self, x, z):
        """Metres from the lower road, its sample, the side."""
        d = np.hypot(self.low[:, 0] - x, self.low[:, 2] - z) - self.low[:, 5]
        i = int(d.argmin())
        p = self.low[i]
        return float(d[i]), CANYON[0] + i, 1 if (x - p[0]) * -p[4] + (z - p[2]) * p[3] > 0 else -1

    def __call__(self, x, z, gap, level):
        d, s, side = self.canyon(x, z)
        up = self.high
        du = np.hypot(up[:, 0] - x, up[:, 2] - z) - up[:, 5]
        i = int(du.argmin())
        gap = min(gap, max(float(du[i]), 0.0)) if UP[0] - 2 <= PLATEAU[0] + i <= UP[1] + 2 else gap
        far = float(smooth(4, 40, gap))
        y = self.plain(x, z) if d < 60 else level
        y = y * (1 - 0.8 * far) + far * (1.6 + 0.07 * max(0, gap - 20)) + (0.3 + 1.2 * far) * dino.hills(x, z) * float(smooth(1.5, 9, gap))
        k = PLATEAU[0] + i
        y -= 0.5 * float(1 - smooth(0.0, 3.0, du[i])) * float(smooth(UP[0] - 4, UP[0] + 2, k) * (1 - smooth(UP[1] - 2, UP[1] + 4, k)))
        if d < 40:
            w = self.room(s, side)
            floor = float(self.low[s - CANYON[0], 1])
            wall = float(smooth(w + 2.3, w + 3.5, d))
            y = floor + (y - floor) * wall if y > floor else y
            if side < 0 and STREAM[0] < s < STREAM[1]:
                y -= 1.1 * float(smooth(1.6, 3.0, d) * (1 - smooth(6.6, 8.0, d)))
        return y


def grass(ground):
    def f(x, z, gap, y, n):
        c = mix("#a4cc4c", "#7cb040", 0.5 + 0.5 * math.sin(x * 0.21 + 1.3 * math.sin(z * 0.13)) * math.cos(z * 0.17))
        c = mix(c, "#d8d060", 0.55 * max(0.0, math.sin(x * 0.11 - z * 0.15)))
        c = mix(c, "#5f9a40", 0.45 * float(smooth(10, 40, gap)))
        c = mix(c, "#dba968", 0.8 * float(1 - smooth(0.3, 2.4 + 0.8 * math.sin(x * 0.9 + z), gap)))
        d, s, side = ground.canyon(x, z)
        red = float(1 - smooth(ground.room(s, side) + 1.5, ground.room(s, side) + 7.0 + 2 * math.sin(x * 0.4), d))
        c = mix(c, "#c97c4c", 0.9 * red)
        c = mix(c, "#a8583c", 0.9 * float(1 - smooth(0.62, 0.80, n[1])))
        return c * (0.80 + 0.20 * n[1])
    return f


STRATA = ("#9c4c38", "#c2693f", "#dd9258", "#b45a3c", "#e2a468", "#c87446")


def canyon(world, ground):
    """The red walls, the stream with its little fall, stones. Returns the clear places."""
    track = world.track
    rnd = random.Random(6)
    a, b = CANYON
    clear, edges = [], []
    for side in (-1, 1):
        def line(step):
            rows = []
            n = round((b - a) / step)
            for i in range(n + 1):
                s = a + (b - a) * i / n
                w = ground.room(s, side)
                x, z = track.beside(s, side, w + 4.4)
                x0, z0 = track.beside(s, side, w)
                gap, _, lv = (q[0] for q in track.gaps([(x, z)]))
                top = ground(x, z, max(gap, 0), lv) - track.at(s)[1]
                own = track.cut.half(0) + 1.4
                near = np.hypot(track.cut.xz[:, 0] - x0, track.cut.xz[:, 1] - z0).min() < own or (side < 0 and s > 846)
                rows.append(None if near or top < 0.7 else (s, w, top))
            return rows

        def build(step):
            h = Heap()
            rows = line(step)
            rough = random.Random(3 + side)
            layers = 7  # the last one is the grassy lip
            v, f, c = [], [], []
            last = None
            for i, row in enumerate(rows):
                if row is None:
                    last = None
                    continue
                s, w, top = row
                base = len(v)
                for j in range(layers + 1):
                    t = min(1.0, j / (layers - 1))
                    out = w + 0.25 + 1.75 * t + 0.42 * (1 if j % 2 else -0.6) * (0 < j < layers) + rough.uniform(-0.25, 0.25) + 2.3 * (j == layers)
                    v.append(valley.P(track, s, side * (track.half(s) + out), -1.4 + (top + 1.4) * t + (0.32, -0.1)[j == layers] * (t == 1.0) + 0.25 * math.sin(s * 0.13) * (0 < j < layers - 1)))
                if last is not None:
                    f += [(last + j, last + j + 1, base + j + 1, base + j) for j in range(layers)]
                    c += [mix(STRATA[(j + (0 if side > 0 else 2)) % 6], "#8a4434", 0.22 * rough.random()) if j < layers - 1 else mix("#b4b24c", "#cf8a50", rough.random()) for j in range(layers)]
                last = base
            if not f:
                return h
            many, faces, cols = [], [], []
            for face, col in zip(f, c):
                faces.append(tuple(range(len(many), len(many) + 4)))
                many += [v[p] for p in face]
                cols += [col] * 4
            return h.faces(many, faces, A(cols), "paint_both", flat=True, shade=0.25)
        world.set(build(3.8), (0, 0, 0), s=(a + b) / 2, hush=True, low=build(9.0))
        for out in (2.2, 3.6):
            run = [track.beside(s, side, ground.room(s, side) + out) for s in range(a + 14, 846 if side < 0 else b - 6, 3)]
            edges.append([q for q in run if track.gap(*q) > 1.0])
        # stones at the foot and on the edge
        for k in range(15):
            s = rnd.uniform(a + 12, b - 24)
            w = ground.room(s, side)
            foot = k % 3
            x, z = track.beside(s, side, w - 0.55 if foot else w + 5.0)
            if track.gap(x, z) < 1.3 or (foot == 0 and any(math.hypot(x - q[0], z - q[2]) < 11 for q in track.all[UP[0]:UP[1]])):
                continue
            r = rnd.uniform(0.6, 1.0) if foot else rnd.uniform(1.2, 2.2)
            gap, _, lv = (q[0] for q in track.gaps([(x, z)]))
            world.set(lump((r, r * 0.9, r * 1.1), "#d58a58", "#8f4a38", 40 + k, 7, 4, 0.13, flat=True), (x, ground(x, z, max(gap, 0), lv) - 0.2, z), k, low=False)
    # the stream
    v, c, f = [], [], []
    n = 24
    for i in range(n + 1):
        s = STREAM[0] + 2 + (STREAM[1] - STREAM[0] - 4) * i / n
        pinch = math.sin(math.pi * min(1, max(0.0, i / n * 0.98 + 0.01))) ** 0.35
        for q in (-1, 0, 1):
            x, y, z = track.at(s, -(track.half(s) + 4.8 + 1.0 * math.sin(s * 0.16) * 0.4 + q * 2.0 * pinch), -0.45)
            v.append((x, y, z))
            c.append("#9ff0e6" if q else "#4cc4d6")
        if i:
            f += [((i - 1) * 3 + j, (i - 1) * 3 + j + 1, i * 3 + j + 1, i * 3 + j) for j in range(2)]
    middle = track.at((STREAM[0] + STREAM[1]) / 2, -12, -0.45)
    world.moving("Sea", [kit.upward(kit.raw(v, f, c, "ice"))], middle)
    # it begins with a little fall from the edge
    s = STREAM[0] + 6
    w = ground.room(s, -1)
    x, z = track.beside(s, -1, w + 4.4)
    gap, _, lv = (q[0] for q in track.gaps([(x, z)]))
    top = ground(x, z, max(gap, 0), lv) - track.at(s)[1]
    v, c, f = [], [], []
    for k, (out, up) in enumerate(((w + 4.4, top + 0.5), (w + 1.5, top + 0.65), (w + 0.4, top * 0.8), (w - 0.3, top * 0.4), (w - 0.8, -0.5))):
        for i in range(7):
            q = i / 6 * 2 - 1
            v.append(valley.P(track, s + q * (1.5 + 0.1 * k), -(track.half(s) + out), up))
            c.append(mix("#6fd2ec", "#f2feff", (i % 2) * 0.7 + 0.3 * (k == 4)))
        if k:
            f += [((k - 1) * 7 + i, (k - 1) * 7 + i + 1, k * 7 + i + 1, k * 7 + i) for i in range(6)]
    h = Heap().faces(v, f, A(c), "glow_both")
    for i in range(5):
        x, y, z = track.at(s + (i - 2) * 0.8, -(track.half(s) + w - 1.0), -0.4)
        h.set(Heap().pieces(ball((0, 0, 0), (0.7, 0.7, 0.55), "#ffffff", None, 6, 4), kind="glow"), (x, y, z))
    world.set(h, (0, 0, 0), hush=True)
    for s in range(a, b, 6):
        for side in (-1, 1):
            x, z = track.beside(s, side, ground.room(s, side) * 0.5 + 0.8)
            clear.append((x, z, ground.room(s, side) * 0.5 + 3.4))
    for s in range(*UP, 5):
        x, _, z = track.at(s)
        clear.append((x, z, 13))
    return clear, edges


def flight(world, ground):
    """The broken wooden bridge before and behind the jump."""
    track = world.track
    a, b = track.jump
    rnd = random.Random(11)
    for p, q in ((UP[0], a), (b, UP[1])):
        valley.planks(world, track, p, q - (0.1 if q == a else 0))
        valley.beams(world, track, p, q, 1.0)
        for m0, m1, crooked in ((p, (p + q) / 2, 0.1), ((p + q) / 2, q, 0.7)) if q == a else ((p, (p + q) / 2, 0.7), ((p + q) / 2, q, 0.1)):
            valley.rails(world, track, m0, m1, out=0.42, step=2.8, broken=crooked, seed=int(m0))
    # splintered boards that stick out over the canyon, below the way of the flight
    for edge, way in ((a, 1), (b, -1)):
        h = Heap()
        for k in range(11):
            u = -6.6 + 13.2 * k / 10
            long = rnd.uniform(0.8, 3.0)
            y = -0.35 - 0.22 * (k % 2)
            down = rnd.uniform(0.05, 0.5) * long
            v = [valley.P(track, edge + way * s, u + e, y - d) for s, e, d in ((-1.5, -0.52, 0), (-1.5, 0.52, 0), (long, 0.45, down), (long + 0.5, 0.0, down * 1.15), (long * 0.8, -0.5, down * 0.8))]
            v += [(x, yy, zz - 0.2) for x, yy, zz in v]
            tone = mix("#d29a58", "#96643a", rnd.random())
            h.faces(v, [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (1, 6, 7, 2), (2, 7, 8, 3), (3, 8, 9, 4), (4, 9, 5, 0)], [tone] * 5 + [tone * 0.6] * 5, "paint_both", flat=True)
        world.set(h, (0, 0, 0), s=edge, hush=True)
    # what carries it: crossed trunks down to the ground, never on the lower road
    for s in (UP[0] + 6, UP[0] + 12.5, a - 2.2, b + 2.2, UP[1] - 4):
        h = Heap()
        feet = []
        for u in (-6.4, -2.2, 2.2, 6.4):
            x, y, z = track.at(s, u)
            if ground.canyon(x, z)[0] < 1.5:
                continue
            gap, _, lv = (q[0] for q in track.gaps([(x, z)]))
            low = ground(x, z, max(gap, 0), lv)
            if y - low < 1.5:
                continue
            feet.append((x, -z, low - 0.5))
            h.pieces(rope([(x, -z, low - 0.5), (x, -z, y - 0.6)], [0.42, 0.36], valley.WOOD_DARK, 2, 7, (0.3, 0.2, 1)))
        h.pieces(rope([valley.P(track, s, -7.2, -0.85), valley.P(track, s, 7.2, -0.85)], [0.36, 0.36], valley.WOOD, 2, 6, (0, 0, 1)))
        for p, q in zip(feet, feet[1:]):
            h.pieces(rope([(p[0], p[1], max(p[2], q[2]) + 0.8), (q[0], q[1], track.at(s)[1] - 1.2)], [0.2, 0.2], valley.WOOD, 2, 5, (0.3, 0.2, 1)))
        world.set(h, (0, 0, 0), s=s, hush=True)


def rex(track, low=False):
    """The standing giant without its head: it walks towards the drivers, legs beside the road, ribs over it."""
    P = lambda s, u, up: valley.P(track, s, u, up)  # noqa: E731
    h = Heap()
    line = [(HEAD + 3, 2.4, 19.8), (NECK, 1.6, 19.6), (NECK + 6, 0.6, 18.0), (SHOULDER, 0, 17.0), ((SHOULDER + HIP) / 2, 0, 17.8), (HIP - 4, 0, 17.4), (HIP + 6, 0.8, 16.4), (HIP + 16, 4.0, 14.6), (HIP + 26, 9.0, 13.0), (HIP + 36, 14.5, 12.8), (HIP + 44, 18.5, 14.8), (HIP + 50, 20.5, 18.4), (HIP + 53, 21.0, 22.0)]
    way = curve(A([P(*q) for q in line]), 500)
    gone = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(way, axis=0), axis=1))])
    where, whole = 0.5, gone[-1]
    while where < whole:
        t = where / whole
        i = int(np.searchsorted(gone, where))
        d = way[min(i + 4, 499)] - way[max(i - 4, 0)]
        r = float(np.interp(t, [0, 0.12, 0.25, 0.5, 0.7, 1.0], [0.95, 1.05, 1.25, 1.3, 0.85, 0.25]))
        thorn = r * float(np.interp(t, [0, 0.12, 0.25, 0.45, 0.65, 0.9], [0.7, 1.2, 2.0, 2.1, 1.1, 0.2]))
        yaw = math.atan2(d[1], d[0]) + math.pi / 2
        pitch = math.atan2(d[2], math.hypot(d[0], d[1]))
        h.set(beasts.vertebra(r, thorn if thorn > 0.2 else 0, 6), (way[i][0], way[i][2], -way[i][1]), yaw, tilt=pitch)
        where += r * 1.95
    n = 9
    for k in range(n):  # ribs: longest behind the shoulders
        s = SHOULDER + 1 + (HIP - SHOULDER - 9) * k / (n - 1)
        deep = (5.6, 4.4, 3.7, 3.4, 3.6, 4.2, 5.2, 6.4, 8.0)[k]
        for side in (-1, 1):
            w = track.half(s) + 1.9
            pts = [P(s, side * 0.7, 17.0), P(s + 0.2, side * w * 0.55, 16.6), P(s, side * w * 0.98, 13.2), P(s - 0.6, side * (w + 0.5), 8.6 + deep * 0.2), P(s - 1.5, side * (w - 0.2), deep)]
            h.pieces(rope(pts, [0.42, 0.52, 0.56, 0.46, 0.22], beasts.BONE, *((5, 4) if low else (8, 5)), tuple(A(P(s + 1, 0, 0)) - A(P(s, 0, 0)))))
    for side in (-1, 1):
        w = track.half(HIP) + 3.6
        hip, knee, heel, foot = P(HIP, side * 2.0, 16.6), P(HIP - 7.5, side * (w + 0.6), 10.2), P(HIP + 0.5, side * (w + 0.4), 4.6), P(HIP - 3.0, side * w, 0.7)
        h.pieces(rope([P(HIP + 3, side * 1.2, 17.6), P(HIP, side * 4.4, 16.4), P(HIP - 4, side * 4.8, 14.8)], [0.8, 1.7, 0.9], beasts.BONE, *((3, 4) if low else (6, 7)), (0.3, 0.2, 1)))
        h.set(beasts.bone(P(HIP, side * 5.0, 16.0), knee, 1.05)).set(beasts.bone(knee, heel, 0.85)).set(beasts.bone(heel, foot, 0.75))
        for k in (-1, 0, 1):
            x, y, z = track.at(HIP - 6.2 + abs(k) * 0.6, side * w + k * 1.5)
            h.pieces(rope([foot, P(HIP - 4.6, side * w + k * 0.9, 0.75), P(HIP - 6.6 + abs(k) * 0.6, side * w + k * 1.7, 0.2)], [0.62, 0.55, 0.16], beasts.BONE, 3 if low else 5, 4 if low else 6, (0.3, 0.2, 1)))
        elbow, hand = P(SHOULDER - 5, side * 9.0, 11.6), P(SHOULDER - 9.0, side * 7.6, 12.6)
        h.set(beasts.bone(P(SHOULDER, side * 6.4, 14.4), elbow, 0.5)).set(beasts.bone(elbow, hand, 0.4))
        for k in (-1, 1):
            h.pieces(rope([hand, P(SHOULDER - 10.4, side * 7.6 + k * 0.6, 12.7), P(SHOULDER - 11.4, side * 7.6 + k * 0.9, 11.6)], [0.3, 0.26, 0.06], beasts.BONE, 3, 4, (0.3, 0.2, 1)))
    return h


def skeleton(world, level):
    track = world.track
    world.set(rex(track), (0, 0, 0), s=(SHOULDER + HIP) / 2, hush=True, low=beasts.far(rex, track, True))
    size = 5.6
    x, y, z = track.at(HEAD - 0.5, 2.6, 18.2)
    wx, wz = track.way(HEAD)
    world.set(beasts.skull(), (x, y - size * 0.55, z), math.atan2(-wx, -wz) - 0.10, size, s=(SHOULDER + HIP) / 2, tilt=0.12, hush=True, low=beasts.far(beasts.skull))
    out = []
    for s, side, r in ((HIP - 3, 1, 6), (HIP - 3, -1, 6), (SHOULDER + 4, 1, 4), (SHOULDER + 4, -1, 4), (SHOULDER + 14, 1, 4), (SHOULDER + 14, -1, 4), (HIP + 22, 1, 5), (HIP + 34, 1, 7)):
        out.append((*track.beside(s, side, 3.6), r))
    # little bones that lie about
    bit = Heap().set(beasts.bone((-1.3, 0, 0.35), (1.3, 0.3, 0.4), 0.3))
    ribs = Heap()
    for k in range(5):
        for side in (-1, 1):
            q = 1.0 - 0.12 * abs(k - 2)
            ribs.pieces(rope([(side * 1.7 * q, k * 1.1, -0.4), (side * 1.9 * q, k * 1.1 - 0.1, 1.2 * q), (side * 0.9 * q, k * 1.1, 2.5 * q), (side * 0.1, k * 1.1, 2.7 * q)], [0.16, 0.2, 0.17, 0.12], beasts.BONE, 5, 3, (0, 1, 0)))
    ribs.pieces(rope([(0, -0.8, 2.3), (0, 2.2, 2.85), (0, 5.2, 2.2)], [0.25, 0.32, 0.2], beasts.BONE, 6, 5))
    for k, (s, side, off, what, big) in enumerate(((412, -1, 6.5, ribs, 1.5), (442, -1, 4.0, bit, 1.2), (612, 1, 7.0, ribs, 1.3), (655, -1, 6.5, ribs, 1.7), (598, -1, 4.0, bit, 1.3), (712, 1, 4.0, bit, 1.1), (345, 1, 5.0, bit, 1.4), (930, -1, 4.4, bit, 1.1), (165, 1, 6.5, ribs, 1.3))):
        x, z = track.beside(s, side, off)
        world.set(what, (x, level(x, z) - 0.15, z), track.yaw(s, side) + 0.6 + k, big, low=False)
        out.append((x, z, 2.0 if what is bit else 5.0))
    return out


# --- the sleeping one ---

def green(s, u, h):
    """The road on its back: soft skin, darker along the middle, light at the edges."""
    c = mix(SKIN, SKIN_LIGHT, 0.30 + 0.25 * math.sin(s * 0.5 + u) + 0.35 * float(smooth(0.55, 1.0, abs(u / h))))
    return mix(c, SKIN_DARK, 0.16 * float(1 - smooth(0.0, 0.7, abs(u / h))))


def path(s, u, h):
    k = float(smooth(BODY[0] - 0.5, BODY[0] + 2.5, s) * (1 - smooth(BODY[1] - 4, BODY[1], s)))
    return mix(mix("#f6dca0", "#e8c07c", 0.5 + 0.5 * math.sin(s * 0.8 + u)), green(s, u, h), k)


def sleeper(world, level):
    """The big one under the shortcut: body, legs, tail, neck and its smiling head at the entrance. Returns the clear places."""
    track, lane = world.track, world.track.cut
    a, b = BODY
    half = lane.half(0)
    wide = lambda s: float(np.interp(s, [a, 49, 54, 61, 70, 80, 88, 95, b], [0.5, 2.6, 5.0, 6.6, 7.0, 6.2, 4.0, 2.0, 0.6]))  # noqa: E731

    def low_(s, side, out):
        x, _, z = lane.at(s, side * (half + out))
        return level(x, z) - 0.6

    def body(step, rows):
        h = Heap()
        for side in (-1, 1):
            n = round((b - a) / step)
            v, c, f = [], [], []
            for i in range(n + 1):
                s = a + (b - a) * i / n
                w, top = wide(s), lane.at(s)[1] - 0.02
                foot = low_(s, side, w)
                for j in range(rows + 1):
                    t = j / rows * math.pi / 2
                    out, up = w * math.sin(t) ** 0.9, foot + (top - foot) * max(0.0, math.cos(t)) ** 0.62
                    v.append(valley.P(lane, s, side * (half - 0.15 + out), up - lane.at(s)[1]))
                    k = j / rows
                    c.append(mix(mix(SKIN_LIGHT, SKIN, float(smooth(0, 0.35, k))), "#f0eea6", 0.85 * float(smooth(0.72, 0.95, k))))
                if i:
                    m = rows + 1
                    f += [((i - 1) * m + j, (i - 1) * m + j + 1, i * m + j + 1, i * m + j) for j in range(rows)]
            h.faces(v, f, A(c), "paint_both", shade=0.42)
        return h
    s_ = lane.on(72)
    world.set(body(2.4, 6), (0, 0, 0), s=s_, hush=True, low=body(7, 3))
    # spots on its back (the road) and on its sides
    rnd = random.Random(3)
    for s, u, r in ((52, 2.4, 1.1), (55.5, -2.2, 1.4), (60, 1.2, 1.5), (64, -2.9, 1.1), (66.5, 2.6, 1.3), (71, -0.8, 1.6), (75.5, 2.7, 1.1), (78, -2.6, 1.3), (82.5, 0.9, 1.3), (87, -2.0, 1.0), (90, 1.8, 0.9), (94, -0.4, 0.8)):
        valley.spot(world, lane, s, u, r, SKIN_DARK, 9)
        valley.spot(world, lane, s, u, r * 0.72, mix(SKIN_DARK, SKIN, 0.35), 8, 0.06)
    for side in (-1, 1):
        for k in range(9):
            s = 52 + 4.6 * k
            w, top, t = wide(s), lane.at(s)[1] - 0.02, 0.45 + 0.35 * (k % 2)
            foot = low_(s, side, w)
            v = []
            r = 0.75 + 0.35 * (k % 3) / 2
            for q in range(9):
                e = TAU * q / 8
                rr = 0 if q == 8 else r
                tt = min(1.3, max(0.12, t + rr * math.sin(e) / max(w, 1)))
                ss = s + rr * math.cos(e)
                ww = wide(ss)
                out, up = ww * math.sin(tt) ** 0.9, foot + (lane.at(ss)[1] - 0.02 - foot) * math.cos(tt) ** 0.62
                v.append(valley.P(lane, ss, side * (half - 0.15 + out + 0.10), up - lane.at(ss)[1] + 0.12))
            world.set(Heap().faces(v, [(8, q, (q + 1) % 8) for q in range(8)], [SKIN_DARK] * 9, "paint_both"), (0, 0, 0), s=s_, hush=True, low=False)
        # soft plates along both edges of its back instead of a wall
        for k in range(18):
            s = 49.2 + (96.5 - 49.2) * k / 17
            r = 0.72 + 0.34 * math.sin(math.pi * k / 17)
            x, y, z = lane.at(s, side * (half + 0.62), -0.25)
            plate = Heap().pieces(ball((0, 0, 0.35), (0.34, 1.12, 1.05), ("#ffb64a", "#ff8f5a")[k % 2], None, 7, 5))
            world.set(plate, (x, y, z), lane.yaw(s), (1, 1, r), s=s_, hush=True, low=Heap().faces([(0, -1.2, 0), (0, 1.2, 0), (0, 0, 1.5)], [(0, 1, 2)], ["#ffa050"] * 3, "paint_both"))
        # folded legs
        for s, big in ((58.5, 1.05), (81.5, 1.35)):
            w = wide(s)
            x, _, z = lane.at(s, side * (half + w - 0.6))
            y = level(x, z)
            yaw = lane.yaw(s) + math.pi
            leg = Heap().pieces(ball((0, 0.4, 1.5), (2.3, 3.5, 2.6), SKIN, None, 12, 7), ball((side * -0.9, -3.0, 0.65), (1.35, 2.1, 1.0), SKIN, None, 9, 5))
            for t in (-1, 0, 1):
                leg.pieces(ball((side * -0.9 + t * 0.8, -4.75 + abs(t) * 0.25, 0.45), (0.38, 0.36, 0.42), "#fbf3d0", None, 6, 4))
            far = Heap().pieces(ball((0, 0.4, 1.5), (2.3, 3.5, 2.6), SKIN, None, 7, 4), ball((side * -0.9, -3.0, 0.65), (1.35, 2.1, 1.0), SKIN, None, 5, 3))
            world.set(leg, (x, y - 0.2, z), yaw + side * 0.25, big, s=s_, hush=True, low=far)
    # the end of the tail leaves the road and curls on the grass
    pts, clear = [], []
    for s, u, r in ((88, -7.0, 0), (94, -8.6, 0), (100, -10.6, 0), (105, -14.4, 0), (106, -19.5, 0), (102, -23.5, 0), (96, -24.0, 0)):
        x, _, z = lane.at(s, u)
        pts.append((x, -z, level(x, z)))
        clear.append((x, z, 3.2))
    rad = [2.3, 1.9, 1.6, 1.25, 0.9, 0.55, 0.15]
    pts = [(x, y, z + r * 0.55) for (x, y, z), r in zip(pts, rad)]
    world.set(Heap().pieces(rope(pts, rad, SKIN, 20, 10, (0, 0, 1))), (0, 0, 0), s=s_, hush=True, low=Heap().pieces(rope(pts, rad, SKIN, 8, 5, (0, 0, 1))))
    # the neck: out of the chest, to the left, back to those who come
    pts = []
    for s, u in ((62, -9.0), (57, -9.4), (51.5, -10.6), (46, -12.4), (41, -12.2), (36.5, -10.2)):
        x, _, z = lane.at(s, u)
        pts.append((x, -z, level(x, z)))
        clear.append((x, z, 4.2))
    rad = [2.4, 2.7, 2.4, 1.9, 1.6, 1.5]
    pts = [(x, y, z + r * 0.72) for (x, y, z), r in zip(pts, rad)]
    world.set(Heap().pieces(rope(pts, rad, SKIN, 20, 12, (0, 0, 1))), (0, 0, 0), s=s_, hush=True, low=Heap().pieces(rope(pts, rad, SKIN, 7, 6, (0, 0, 1))))
    top = curve(A([(x, y, z + r) for (x, y, z), r in zip(pts, rad)]), 10)
    for k in range(1, 9):  # small plates along the neck, as on its back
        x, y, z = top[k]
        d = top[k + 1] - top[k - 1]
        world.set(Heap().pieces(ball((0, 0, 0), (0.24, 0.85 - 0.05 * k, 1.0 - 0.06 * k), ("#ffb64a", "#ff8f5a")[k % 2], None, 7, 5)), (x, z, -y), math.atan2(d[0], -d[1]), s=s_, hush=True, low=False)
    hx, _, hz = lane.at(33.0, -9.6)
    hy = level(hx, hz)
    # the head looks at the road from which they come
    ex, _, ez = track.at(858)
    yaw = math.atan2(ex - hx, ez - hz) - 0.1
    world.set(head(), (hx, hy - 0.1, hz), yaw, 4.0, s=s_, hush=True, low=beasts.far(head))
    clear += [(hx, hz, 5.5)]
    side = A((math.cos(yaw), -math.sin(yaw)))
    front = A((math.sin(yaw), math.cos(yaw)))
    for k, (f_, l_, up, r) in enumerate(((3.0, 3.4, 4.6, 0.5), (2.6, 4.4, 6.2, 0.8), (1.6, 5.8, 8.2, 1.2))):
        x, z = A((hx, hz)) + front * f_ + side * l_
        bubble = Heap().pieces(ball((0, 0, 0), (r, r, r), "#bfeeff", None, 10, 6), ball((-r * 0.4, -r * 0.75, r * 0.45), (r * 0.26, r * 0.2, r * 0.3), "#ffffff", None, 6, 4), kind="glow")
        node("BobBubble%d" % k, bubble, (x, hy + up, z), None, yaw)
    for s in range(a - 4, b + 4, 6):
        for q in (-1, 1):
            x, _, z = lane.at(s, q * (half + 4))
            clear.append((x, z, 7.5))
    return clear


def head():
    """A sleeping head, chin on the ground, 2.4 units long, front -Y."""
    f = melt(0.22, ell((0, 0.15, 0.62), (0.62, 0.72, 0.58)), ell((0, -0.72, 0.42), (0.56, 0.62, 0.42)), ell((0, 0.9, 0.5), (0.48, 0.6, 0.48)))
    f = cut(0.04, f, lambda p: -p[:, 2])
    under = lambda p: p[:, 2] - 0.20 + 0.04 * np.cos(p[:, 0] * 3)  # noqa: E731
    h = Heap().pieces(beasts.body_(f, (-0.8, -1.6, -0.05), (0.8, 1.7, 1.35), 0.07, 900, SKIN, [(under, "#f0eea6")]), field=f,
                      soft=[((s * 0.46, -0.62, 0.42), (0.20, 0.22, 0.16), "#ff8f80") for s in (-1, 1)])
    h.set(beasts.spots(f, [(0.12, 0.3, 1.2, 0.17), (-0.25, 0.05, 1.18, 0.13), (0.0, 0.75, 1.0, 0.15), (0.3, 0.6, 1.0, 0.11)], SKIN_DARK))

    def onto(p):
        p = A(p, float)
        for _ in range(16):
            p = p - beasts.slope(f, p) * np.clip(f(p), -0.08, 0.08)[:, None]
        return p
    if beasts._far[0]:
        return h
    for s in (-1, 1):
        # closed eyes: a happy bow with one lash
        bow = onto([(s * (0.17 + 0.32 * t), -0.52 + 0.14 * t, 0.80 - 0.10 * math.sin(math.pi * t) + 0.05 * t) for t in (0, 0.25, 0.5, 0.75, 1)])
        h.pieces(rope(bow, [0.012, 0.022, 0.026, 0.024, 0.014], "#24502f", 9, 5, (0, 0, 1)))
        q = bow[-1]
        h.pieces(rope([q, q + (s * 0.07, -0.02, 0.03)], [0.016, 0.006], "#24502f", 2, 4, (0, 0, 1)))
        h.pieces(ball(onto([(s * 0.17, -1.32, 0.56)])[0], (0.055, 0.045, 0.045), "#2f6e3c", None, 6, 4))
        smile = onto([(s * x, y, z) for x, y, z in ((0.0, -1.37, 0.28), (0.20, -1.30, 0.25), (0.40, -1.05, 0.27), (0.52, -0.74, 0.38), (0.55, -0.60, 0.52))])
        h.pieces(rope(smile, [0.018, 0.024, 0.024, 0.022, 0.012], "#24402c", 10, 5, (0, 0, 1)))
    return h


def animals(world, level):
    track = world.track
    clear = []

    def place(s, side, out, r):
        x, z = track.beside(s, side, out)
        clear.append((x, z, r))
        return (x, level(x, z) - 0.05, z), track.yaw(s, side)
    nx, ny, nz = beasts.NECK
    look = ("#5aa8d8", "#f6e9b0", "#3a78b8")
    neck, simple = beasts.long_neck(*look), beasts.far(beasts.long_neck, *look)[0]
    at, turn_ = place(676, -1, 11.0, 8.0)
    turn_ += 0.5
    size = 5.0
    world.set(neck[0], at, turn_, size, low=simple)
    root = (at[0] + size * (nx * math.cos(turn_) - ny * math.sin(turn_)), at[1] + size * nz, at[2] - size * (nx * math.sin(turn_) + ny * math.cos(turn_)))
    node("SwayNeck0", Heap().set(neck[1], size=size), root, None, turn_)
    kinds = [(beasts.stego, ("#f0a04a", "#ffe6b0", "#e8503c")), (beasts.trike, ("#e88a6a", "#ffe8cc", "#ffc84a")), (beasts.stego, ("#8fc86a", "#eef2b8", "#f0703c")), (beasts.trike, ("#a48be0", "#f0e6ff", "#ff9a5c"))]
    ready = [(make(*c), beasts.far(make, *c)) for make, c in kinds]
    for kind, s, side, out, more, size in ((0, 58, -1, 8.5, 0.7, 3.4), (1, 104, 1, 6.5, -0.5, 3.0), (2, 190, 1, 7.0, -0.6, 3.0), (3, 236, 1, 6.5, -0.6, 2.7), (0, 372, 1, 6.5, -0.6, 3.0), (1, 462, -1, 6.5, 0.6, 3.0), (2, 630, -1, 6.5, 0.6, 2.8), (3, 962, -1, 6.5, 0.6, 3.0)):
        at, turn_ = place(s, side, out, size * 1.35)
        world.set(ready[kind][0], at, turn_ + more, size, low=ready[kind][1])
    shells = (("#fff1cf", ["#f07a4a", "#f5a45a"], 1), ("#f6e0f4", ["#b46be0", "#f58fc0"], 2), ("#e0f0d8", ["#6cb84a", "#ffcf4a"], 3))
    eggs = [(beasts.egg(*q), beasts.far(beasts.egg, *q)) for q in shells] + [(beasts.baby(), beasts.far(beasts.baby))]
    for s, side, out, size, kind in ((76, 1, 5.2, 4.8, 0), (82, 1, 4.6, 3.5, 3), (142, -1, 5.0, 4.4, 1), (398, -1, 5.0, 4.6, 2), (404, -1, 4.6, 3.4, 3), (572, -1, 5.0, 4.8, 0), (578, -1, 4.6, 3.6, 1), (694, 1, 5.0, 4.4, 2), (986, 1, 5.0, 4.6, 1), (992, 1, 4.6, 3.5, 3), (1030, 1, 5.0, 4.0, 0)):
        at, turn_ = place(s, side, out, size * 0.55)
        world.set(eggs[kind][0], (at[0], at[1] - 0.12 * size * (kind != 3), at[2]), turn_ + 0.3 * math.sin(s), size, roll=0.10 * math.sin(s * 3) if kind != 3 else 0, low=eggs[kind][1])
    return clear


def mesas(world, level):
    """Red table mountains with stripes, near and far."""
    clear = []
    for k, (x, z, r, tall) in enumerate(((152, -40, 15, 26), (168, 8, 20, 34), (-150, -120, 18, 30), (40, -186, 22, 32), (-160, 78, 17, 24), (150, -120, 24, 40), (-60, -190, 20, 26), (46, 176, 24, 28), (-110, 160, 20, 30), (140, 120, 20, 28))):
        steps = [(1.25, 0.0), (1.12, 0.14), (1.14, 0.30), (1.0, 0.33), (0.95, 0.56), (0.98, 0.60), (0.84, 0.64), (0.80, 0.90), (0.84, 0.95), (0.80, 1.0), (0.0, 1.03)]
        v, f, c = [], [], []
        n = 9
        for j, (q, up) in enumerate(steps):
            for i in range(n):
                a = TAU * i / n
                w = r * q * (1 + 0.10 * math.sin(3 * a + k) + 0.06 * math.sin(5 * a + k * 2 + j * 0.4))
                v.append((w * math.cos(a), w * math.sin(a), up * tall - 3.0 * (j == 0)))
        for j in range(len(steps) - 1):
            for i in range(n):
                f.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
                c.append(mix(STRATA[(j + k) % 6], "#8a4434", 0.15 * (i % 2)) if j < 8 else lin("#9cc44c"))
        many, faces, cols = [], [], []
        for face, col in zip(f, c):
            faces.append(tuple(range(len(many), len(many) + 4)))
            many += [v[p] for p in face]
            cols += [col] * 4
        world.set(Heap().faces(many, faces, A(cols), "paint_both", flat=True, shade=0.25), (x, level(x, z) - 1.0, z), hush=True)
        clear.append((x, z, r * 1.3))
    return clear


def sky(a, up):
    c = mix("#ffd9a0", "#ffc9a8", float(smooth(0.0, 0.12, up)))
    c = mix(c, "#b8d4e8", float(smooth(0.10, 0.38, up)))
    return mix(c, "#6aa8e4", float(smooth(0.3, 0.95, up)))


def main():
    reset()
    track = kit.Track("bones")
    track.lift(UP[0], track.lifted[0][0])
    track.lift(track.lifted[0][1], UP[1])
    track.cut.lift(BODY[0] + 2, BODY[1] - 3)
    world = valley.valley(track, pieces=10, floors=4)
    ground = Ground(track)
    level = valley.ground_level(track, ground)
    seats = []
    clear, edges = canyon(world, ground)
    flight(world, ground)
    clear += skeleton(world, level)
    clear += sleeper(world, level)
    clear += animals(world, level)
    clear += mesas(world, level)
    clear += [valley.stand(world, s, side, seats) for s, side in STANDS]
    kit.road(world, valley.main_paint(track, "#ff8a3d"), marks=[], columns=7, step=3.0, checks=("#fff6e0", "#5a4636"), sides=("#d8503c", "#ffc83c", "#7cc850"), lip="#fff2c0", arrows="#fff2c0", cut_colour=valley.cut_paint(track, path))
    valley.mossy_barrier(world, 3.2, skip=[(UP[0], track.jump[0]), (track.jump[1], UP[1])], skip_cut=[(BODY[0] + 3, BODY[1] - 3)])
    valley.chevrons(world, "#fff8c0", "#3fa050")
    valley.fork(world, level)
    kit.land(world, ground, grass(ground), (-270, 265, -275, 240), spacing=lambda x, z, gap: min(26.0, max(4.0, 2.4 + 0.42 * gap) if ground.canyon(x, z)[0] > 14 else 3.4), step=3.5, cuts=edges)
    clear += [valley.flowers_late(world, "LateFlowers0", 126, 1, 7.0, level), valley.flowers_late(world, "LateFlowers1", 950, 1, 7.0, level, ("#6cd8ff", "#ff6fc4", "#ffd24a"))]
    x, y, z = track.at(588)
    valley.butterflies_late(world, "LateButterflies", [(x + 4, y + 5, z + 12, 0.4, 2.4), (x + 12, y + 8, z + 14, 1.4, 1.9), (x - 6, y + 8, z - 13, 2.2, 2.1), (x + 8, y + 6, z - 12, 0.0, 2.0), (x + 20, y + 9, z - 14, 1.0, 2.4), (x + 26, y + 6, z + 13, 3.0, 1.9)])
    mountain = Heap().set(dino.volcano(), (VOLCANO[0], 3.0, VOLCANO[1]), 0.4, 1.15)
    fire = Heap()
    fire.parts["glow"] = mountain.parts.pop("glow") + mountain.parts.pop("glow_both")
    node("Volcano", mountain)
    world.shine.set(fire)
    node("BobSmoke", Heap().set(dino.smoke(), size=1.15), (VOLCANO[0], 58, VOLCANO[1]))
    node("LateFountain", valley.fountain(38), (VOLCANO[0], 55, VOLCANO[1]))
    clear.append((*VOLCANO, 50))

    def dry(x, z, r=1.0):
        d, s, side = ground.canyon(x, z)
        return d > 1.0 + r + (ground.room(s, side) + 3.5) * (s < 852)
    valley.spread(world, clear, level, dry, 0.63,
                  forest=((40, 20, 55, (4.0, 7.5), (-1, 1)), (16, 14, 26, (2.4, 3.4), (-1, 1))), seed=7, crowns=(("#9cbc44", "#4a7a34"), ("#7cac44", "#33703a"), ("#e0a044", "#a05a34")), grass=("#7a9a3c", "#e0d868"))
    flying = dino.flyers(world)
    flying["Flyer"]["points"] = [[80, 26, 60], [20, 24, 50], [-40, 28, 60], [-90, 30, 20], [-60, 32, -40], [-80, 34, -90], [-30, 34, -104], [40, 32, -90], [70, 30, -50], [40, 30, 0], [90, 28, 20]]
    far = kit.dome(sky, 430.0, 32, rows=(-0.12, 0.0, 0.05, 0.12, 0.22, 0.4, 0.75, 1.57))
    world.far = [far, kit.ridge(375, lambda a: 44 + 16 * math.sin(a * 4 + 1) + 10 * math.sin(a * 11), lambda a, v: mix("#e8b09a", "#d8a0b0", v), 1, count_=72),
                 kit.ridge(310, lambda a: 22 + 9 * math.sin(a * 7 + 1) + 5 * math.sin(a * 17), lambda a, v: mix("#c8a868", "#e0a070", v), 2, count_=80)]
    world.distance(dino.clouds(world))
    world.save({"seats": seats, "fans": 0.10, "fan_size": 1.3, "sky": {"top": "#6aa8e4", "horizon": "#ffd9a0", "ground": "#d8b070"}, "sun": {"color": "#ffdca4", "energy": 0.86, "yaw": -2.2, "pitch": -0.70},
                "ambient": {"color": "#f0e0e0", "energy": 0.62}, "fog": {"color": "#ffdcb4", "density": 0.36, "begin": 60, "end": 430}, "dust": "#e0a868",
                "sea": {"deep": "#3fb0c8", "shallow": "#8fe4dc", "foam": "#f2ffff"}, "paths": flying})


if __name__ == "__main__":
    main()
