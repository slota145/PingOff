"""The second roads of the merry ghost castle, six more kinds for kart_ways.py: pumpkin (through hollow giant pumpkins), maze (between hedges with arches), library (tall shelves,
books that fly), banquet (over the long table, between plates and cakes), gears (inside of the big clock), ghosts (a bridge of light that ghosts watch over)."""
import math

import numpy as np

import kart_ghosts as spooky
import kart_sweets as sweet
import kart_ways as base
from kart_soft import A, TAU, Heap, ball, lathe, lin, mix, rope, smooth
from kart_sweet_ways import edging, stick

RIMS = {"pumpkin": ("#e8641c", "#fff0b0"), "maze": ("#3f9a4c", "#f4ffc0"), "library": ("#8a4fd0", "#fff0c8"), "banquet": ("#d8405a", "#ffffff"), "gears": ("#c8842a", "#fff2b0"), "ghosts": ("#4fa8f0", "#f0ffff")}


def paint(c, s, u, h):
    k, wave = abs(u) / h, 0.5 + 0.5 * math.sin(s * 0.5 + u * 0.7)
    if c.kind == "pumpkin":
        return mix(mix("#f0a860", "#e08c44", wave), "#c4662c", 0.6 * float(smooth(0.6, 1.0, k)))
    if c.kind == "maze":
        return mix(mix("#d8c49c", "#c4ac84", wave), "#8ab068", 0.6 * float(smooth(0.72, 1.0, k + 0.06 * math.sin(s * 0.9))))
    if c.kind == "library":  # long boards
        board = math.floor(u / 1.1)
        return mix(mix("#b87c4c", "#9c6238", ((board * 7) % 5) / 4), "#d8a468", 0.25 * wave)
    if c.kind == "banquet":
        return mix(mix("#fffaf4", "#ece4f0", wave), "#e8607a", 0.85 * float(smooth(0.70, 0.74, k) * (1 - smooth(0.84, 0.88, k))))
    if c.kind == "gears":
        return mix(mix("#a8764a", "#8c5c38", 0.5 + 0.5 * math.sin(s * 1.6)), "#e8b44c", 0.7 * float(smooth(0.80, 0.86, k)))
    return mix(mix("#8fdcff", "#b4a8ff", 0.5 + 0.5 * math.sin(s * 0.22 + 0.5 * math.sin(u * 0.6))), "#ffffff", 0.7 * float(smooth(0.72, 0.98, k)))


# --- through a pumpkin ---

def shell(on, s0, s1, r=6.7, which=0):
    """One hollow pumpkin round the road; its ribs run along it, a face shines over each mouth."""
    c, mid, long = on.c, (s0 + s1) / 2, s1 - s0
    fine, rows = 36, 8
    first, last = -0.03, 1.03

    def out(e, t):  # how far away its skin is
        rib = 1 - 0.09 * abs(math.cos(e * 4.5)) ** 5
        return (r + 0.8 + 3.0 * math.sin(math.pi * t) ** 0.6) * rib
    h, low = Heap(), Heap()
    for heap, n, m in ((h, fine, rows), (low, 9, 3)):
        v, f, col = [], [], []
        for k in range(m + 1):
            t = k / m
            for i in range(n + 1):
                e = math.pi * (first + (last - first) * i / n)
                v.append(base.round_(on, s0 + long * t, e, out(e, t) if heap is h else r + 0.8 + 3 * math.sin(math.pi * t) ** 0.6, -0.3, 1.10))
                col.append(mix(mix("#d8661e", "#ff9d3a", 0.35 + 0.65 * max(0.0, math.sin(e))), "#b84a16", 0.75 * abs(math.cos(e * 4.5)) ** 5 if heap is h else 0.1))
        for k in range(m):
            for i in range(n):
                p = k * (n + 1) + i
                f.append((p, p + 1, p + n + 2, p + n + 1))
        heap.faces(v, f, A(col), "paint_both", shade=0.35)
    v, f, col, n = [], [], [], 16  # warm light inside
    for k in range(4):
        for i in range(n + 1):
            e = math.pi * (first + (last - first) * i / n)
            v.append(base.round_(on, s0 + long * k / 3, e, r, -0.3, 1.10))
            col.append(mix("#ffb04a", "#ffd884", 0.5 + 0.5 * math.sin(e * 9)))
    for k in range(3):
        for i in range(n):
            p = k * (n + 1) + i
            f.append((p, p + n + 1, p + n + 2, p + 1))
    h.faces(v, f, A(col), "glow_both", shade=0)
    low.faces(v, f, A(col), "glow_both", shade=0)
    for s, way, t in ((s0, -1, 0.0), (s1, 1, 1.0)):
        v, col = [], []
        for i in range(fine + 1):
            e = math.pi * (first + (last - first) * i / fine)
            tooth = 0.7 if (i // 3) % 3 == 1 and 0.2 < i / fine < 0.8 else 0.0  # its teeth
            v += [base.round_(on, s + way * 0.05, e, r - tooth, -0.3, 1.10), base.round_(on, s, e, out(e, t), -0.3, 1.10)]
            col += [lin("#ffd070"), lin("#f08a30")]
        h.faces(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(fine)], A(col), "paint_both")
        # the eyes stand like two flat lights over the mouth
        x, y, z = c.at(s + way * 0.9, 0, 7.6)
        yaw = c.yaw(s) + (0 if way > 0 else math.pi)
        for side in (-1, 1):
            tri = [(-1.15, 0), (1.15, 0.12 * side), (0.25 * side, 1.9)] if which % 2 else [(1.15 * math.cos(a), 1.5 * math.sin(a)) for a in [math.pi * j / 7 for j in range(8)]]
            for q, d, tone, kind in ((1.32, 0.0, "#a8400f", "paint_both"), (1.0, -0.12, "#ffd860", "glow_both")):
                cx, cz = sum(p[0] for p in tri) / len(tri), sum(p[1] for p in tri) / len(tri)
                h.set(Heap().faces([(side * 2.6 + cx + (p[0] - cx) * q, d, cz + (p[1] - cz) * q) for p in tri], [tuple(range(len(tri)))], [tone] * len(tri), kind), (x, y, z), yaw)
    top = on.p(mid, 0, 10.2)
    h.pieces(rope([top, on.p(mid + 0.4, 0.2, 12.2), on.p(mid + 1.6, 1.2, 14.0)], [1.5, 0.95, 0.85], "#5f8a3a", 5, 8, (0, 1, 0)))
    h.set(spooky.vine([(top[0], top[1], top[2] + 0.4), *[on.p(mid + 0.6 * q, -1.6 * q, 10.9 - 0.45 * q * q) for q in (1, 2, 3, 4)]], 0.22, which))
    on.put(h, mid, low)


def pumpkin(on):
    """Two giants, small ones between and beside them."""
    long = on.b - on.a
    one = min(24.0, long * 0.40)
    shell(on, on.a + 1.5, on.a + 1.5 + one, which=0)
    shell(on, on.b - 1.5 - one, on.b - 1.5, which=1)
    s = (on.a + on.b) / 2
    ready = [(spooky.jack(1.5, k), spooky.pumpkin(1.5, True)) for k in range(3)]
    for k, q in enumerate((-3.4, 0.0, 3.4)):
        for side in (-1, 1):
            stick(on, s + q, side, 7.4 + 0.6 * (k % 2), *ready[(k + (side > 0)) % 3], turn=side * 0.5)


# --- the maze ---

def maze(on):
    c = on.c
    n = round((on.b - on.a) / 6.0)
    for k in range(n):
        s0, s1 = (on.a + (on.b - on.a) * q / n for q in (k, k + 1))
        h, low = Heap(), Heap()
        for side in (-1, 1):
            x, _, z = c.at((s0 + s1) / 2, side * 7.6)
            if on.track.gap(x, z) < 0.9:
                continue
            v, col, lo = [], [], []
            m = 6
            shape = ((6.55, -0.2), (6.45, 1.6), (6.6, 3.1), (7.2, 3.6), (8.1, 3.5), (8.6, 3.0), (8.7, -0.6))
            for j in range(m + 1):
                s = s0 + (s1 - s0) * j / m
                for i, (u, y) in enumerate(shape):
                    w = 0.14 * math.sin(s * 2.3 + i * 1.9) if j not in (0, m) else 0.0
                    v.append(on.p(s, side * (u + w), y + w))
                    col.append(mix(mix("#2f6a4c", "#6fb458", min(1.0, 0.2 + 0.27 * y)), "#9fd06a", 0.55 * max(0.0, math.sin(s * 3.1 + i * 2.7))))
            w = len(shape)
            f = [(j * w + i, (j + 1) * w + i, (j + 1) * w + i + 1, j * w + i + 1) for j in range(m) for i in range(w - 1)] + [tuple(range(w)), tuple(range(m * w, m * w + w))]
            h.faces(v, f, A(col), "paint_both", shade=0.3)
            base.beam(on, low, s0, s1, side * 6.5, side * 8.7, -0.5, 3.4, "#57985a")
            for j in range(3):
                q = on.rnd.random()
                p = on.p(s0 + (s1 - s0) * (j + q) / 3, side * 6.42, 1.0 + 2.0 * on.rnd.random())
                h.pieces(ball(p, (0.20,) * 3, ("#ff9ad0", "#ffe07a", "#ffffff")[j], None, 5, 3))
            if k % 2 == (side > 0):
                x, y, z = on.p((s0 + s1) / 2, side * 7.6, 3.4)
                h.set(spooky.jack(0.85, k), (x, z, -y), c.yaw((s0 + s1) / 2, side))
                low.set(spooky.pumpkin(0.85, True), (x, z, -y))
        if h.parts:
            on.put(h, (s0 + s1) / 2, low)
    for q in (0.03, 0.5, 0.97):  # arches cut out of the hedge
        s = on.a + (on.b - on.a) * q
        h, low = Heap(), Heap()
        for i in range(14):
            base.arch(on, h, s - 1.0, s + 1.0, 6.5, 8.0 + 0.25 * (i % 2), math.pi * i / 14, math.pi * (i + 1) / 14, ("#5fa456", "#4c8f50")[i % 2], -0.2, 1.12)
            x = base.round_(on, s - 1.05 if i % 2 else s + 1.05, math.pi * (i + 0.5) / 14, 7.2, -0.2, 1.12)
            h.pieces(ball(x, (0.24,) * 3, ("#ff9ad0", "#ffe07a", "#ffffff")[i % 3], None, 5, 3))
        for i in range(5):
            base.arch(on, low, s - 1.0, s + 1.0, 6.5, 8.1, math.pi * i / 5, math.pi * (i + 1) / 5, "#569a54", -0.2, 1.12)
        x, y, z = c.at(s - 0.6, 0, 7.6)
        h.set(spooky.jack(1.3, 1), (x, y, z), c.yaw(s) + math.pi)
        low.set(spooky.pumpkin(1.3, True), (x, y, z), c.yaw(s) + math.pi)
        on.put(h, s, low)


# --- the library ---

def library(on):
    c = on.c
    n = round((on.b - on.a) / 5.0)
    ready = [(spooky.shelf(4.7, 7.6, k), spooky.shelf(4.7, 7.6, k, True)) for k in range(4)]
    for k in range(n):
        s = on.a + (on.b - on.a) * (k + 0.5) / n
        for side in (-1, 1):
            x, y, z = c.at(s, side * 7.3)
            if on.track.gap(x, z) < 1.3:
                continue
            yaw = c.yaw(s, side)
            near, low = ready[(k * 3 + (side > 0)) % 4]
            g = min(y, on.ground(x, z)) - 0.1
            on.put(Heap().set(near, (x, g, z), yaw), s, Heap().set(low, (x, g, z), yaw))
    for k in range(max(3, round((on.b - on.a) / 7.0))):  # books that fly
        s = on.a + 4 + 7.0 * k
        h = Heap()
        for j in range(2):
            x, y, z = c.at(s + 3.1 * j, (-3.6, 2.2, 0.2, 3.9, -1.6)[(2 * k + j) % 5], 6.6 + 1.1 * ((k + 2 * j) % 3))
            h.set(spooky.book(1.05, open_=True, seed=k + 3 * j), (x, y, z), 0.7 * math.sin(k * 2.1 + j), tilt=0.25 * math.sin(k + j))
        on.put(h, s + 2)
    for q in (0.12, 0.5, 0.88):  # beams with candles
        s = on.a + (on.b - on.a) * q
        h, low = Heap(), Heap()
        for heap in (h, low):
            base.beam(on, heap, s - 0.35, s + 0.35, -8.0, 8.0, 9.9, 10.6, "#7a4a30")
        for side in (-1, 1):
            base.beam(on, h, s - 0.4, s + 0.4, side * 7.7 - 0.4, side * 7.7 + 0.4, -0.5, 10.6, "#8f5a38")
        for i in range(5):
            x, y, z = c.at(s, -5.0 + 2.5 * i, 10.6)
            h.set(spooky.candle(0.26, 1.0), (x, y, z))
        on.put(h, s, low)


# --- the long table ---

def apart(on, x, z):
    """How far a place is from the main road."""
    return float((np.hypot(on.track.xz[:, 0] - x, on.track.xz[:, 1] - z) - on.track.half_).min())


def way(yaw):
    """Turns a ball so that its long side lies along the road (Blender axes)."""
    a = yaw - math.pi / 2
    return A([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])


def plate(k, low=False):
    """A big plate with something good on it."""
    n = 9 if low else 20
    h = lathe([(1.2, 0.0), (2.6, 0.32), (2.5, 0.40), (1.7, 0.2), (0, 0.2)], ["#cfc4e0", "#ffffff", ("#e8607a", "#f2b63c", "#5fa8e8")[k % 3], "#ffffff", "#f4f0fa"], n)
    if k % 4 == 0:  # jelly
        h.set(lathe([(1.5, 0.2), (1.35, 1.0), (1.05, 1.7), (0.4, 1.95), (0, 1.9)], ["#c8286a", "#f0508c", "#ff7ab0", "#ffb0d0", "#ffb0d0"], n, lambda a, j: 1 + 0.07 * math.cos(6 * a)))
        h.pieces(ball((0, 0, 2.15), (0.3,) * 3, "#e8303c", None, 7, 5))
    elif k % 4 == 1:  # a cake with icing
        h.set(lathe([(1.7, 0.2), (1.7, 1.0), (1.78, 1.05), (1.7, 1.55), (0, 1.62)], ["#b8743c", "#d8944c", "#fff4f8", "#ffc8dc", "#ffdcea"], n))
        for i in range(0 if low else 7):
            a = TAU * i / 7
            h.pieces(ball((1.35 * math.cos(a), 1.35 * math.sin(a), 1.72), (0.22,) * 3, "#e8304c", None, 6, 4))
        h.set(spooky.candle(0.16, 0.9, "#8fe0ff", low), (0, 1.55, 0))
    elif k % 4 == 2:  # fruit
        for i, (x, y, z, tone) in enumerate(((-0.75, 0, 0.85, "#e84a4a"), (0.7, 0.25, 0.85, "#6fc04a"), (0.05, -0.8, 0.85, "#ffb03a"), (0, 0.1, 1.75, "#a060d8"))):
            h.pieces(ball((x, y, z), (0.78,) * 3, tone, None, 6 if low else 10, 4 if low else 6))
    else:  # a small pumpkin pie with a face
        h.set(spooky.pumpkin(1.35, low), (0, 0.2, 0))
        if not low:
            h.set(spooky.face(1.35, 0), (0, 0.2, 0))
    return h


def banquet(on):
    """The road is the white cloth of a table as high as a hill."""
    c = on.c
    n = max(1, round((on.b - on.a) / 4.0))
    for k in range(n):  # the table: a board, and the cloth that hangs down in folds
        s0, s1 = (on.a - 2 + (on.b - on.a + 4) * q / n for q in (k, k + 1))
        h, low = Heap(), Heap()
        for heap in (h, low):
            base.box(heap, [on.p(s, u, y) for s in (s0, s1) for u, y in ((-c.half(s) - 0.3, -0.7), (c.half(s) + 0.3, -0.7), (c.half(s) + 0.3, -0.07), (-c.half(s) - 0.3, -0.07))], "#8a5a38")
        for side in (-1, 1):
            v, col, m = [], [], 8
            for j in range(m + 1):
                s = s0 + (s1 - s0) * j / m
                half = c.half(s)
                fold = 0.22 * math.cos(TAU * j / 4)
                for u, y, tone in ((0.0, 0.02, "#ffffff"), (3.3, 0.02, "#fffaf6"), (3.6 + 0.3 * fold, -0.25, "#f6eef8"), (3.75 + fold, -2.1, "#e4d8ee"), (3.8 + 1.2 * fold, -2.6, "#e8607a")):
                    v.append(on.p(s, side * (half + u), y))
                    col.append(mix(tone, "#b8a4d0", 0.18 * (j % 4 == 2) if y < 0 else 0))
            f = [(j * 5 + i, (j + 1) * 5 + i, (j + 1) * 5 + i + 1, j * 5 + i + 1) for j in range(m) for i in range(4)]
            free = all(apart(on, q[0], q[2]) > 0.6 for q in (c.at(s, side * (c.half(s) + 3.9)) for s in (s0, s1)))
            if free:
                h.faces(v, f, A(col), "paint_both", shade=0.2)
                low.faces([v[0], v[3], v[m * 5 + 3], v[m * 5], v[2], v[m * 5 + 2]], [(0, 4, 5, 3), (4, 1, 2, 5)], ["#ffffff", "#e4d8ee", "#e4d8ee", "#ffffff", "#f6eef8", "#f6eef8"], "paint_both")
        on.put(h, (s0 + s1) / 2, low)
    n = round((on.b - on.a) / 1.6)
    for first in range(0, n, 8):  # a braid of red and gold along both edges, and a stripe in the cloth
        h, low = Heap(), Heap()
        for k in range(first, min(n, first + 8)):
            s = on.a + (on.b - on.a) * (k + 0.5) / n
            for side in (-1, 1):
                h.pieces(ball(on.p(s, side * (c.half(s) + 0.42), 0.26), (0.86, 0.40, 0.40), ("#e8485f", "#f2b63c")[k % 2], way(c.yaw(s)), 7, 4))
        s0, s1 = (on.a + (on.b - on.a) * q / n for q in (first, min(n, first + 8)))
        for side in (-1, 1):
            base.beam(on, low, s0, s1, side * (c.half(s0) + 0.1), side * (c.half(s0) + 0.8), -0.1, 0.6, "#e8485f")
            for q in range(4):
                e0, e1 = s0 + (s1 - s0) * q / 4, s0 + (s1 - s0) * (q + 1) / 4
                on.world.floor([c.at(e, side * (c.half(e) - w), 0.04) for e in (e0, e1) for w in (0.55, 1.05)], [(0, 1, 3, 2)], ["#f0708a"] * 4)
        on.put(h, (s0 + s1) / 2, low)
    ready = [(plate(k), plate(k, True)) for k in range(4)]
    sticks = (spooky.candelabra(1.5), spooky.candelabra(1.5, True))
    m = round((on.b - on.a) / 5.6)
    for k in range(m):
        s = on.a + (on.b - on.a) * (k + 0.5) / m
        for side in (-1, 1):
            out = c.half(s) + (2.2 if (k + (side > 0)) % 3 else 1.5)
            x, y, z = c.at(s, side * out)
            if apart(on, x, z) < 2.4:
                continue
            tall = (k + (side > 0)) % 3 == 0
            near, low = sticks if tall else ready[(k + 2 * (side > 0)) % 4]
            size = 1.0 if tall else 0.80
            yaw = c.yaw(s, side) if not tall else c.yaw(s)
            on.put(Heap().set(near, (x, y + 0.02, z), yaw, size), s, Heap().set(low, (x, y + 0.02, z), yaw, size))
    for q in (0.0, 1.0):  # a fork and a spoon as a gate
        s = on.a + (on.b - on.a) * (0.06 + 0.88 * q)
        h = Heap()
        silver, light = "#b8bcd8", "#f4f6ff"
        for side in (-1, 1):
            foot, bend, head = on.p(s, side * 7.0, -0.3), on.p(s, side * 6.9, 5.0), on.p(s, side * 3.2, 9.4)
            h.pieces(rope([foot, bend, on.p(s, side * 5.6, 7.8), head], [0.5, 0.34, 0.30, 0.42], silver, 9, 6, (0.1, 0.1, 0.1)))
            x, y, z = c.at(s, side * 2.2, 10.0)
            if side < 0:
                h.set(Heap().pieces(ball((0, 0, 0), (1.5, 0.35, 1.0), light, None, 14, 7)), (x, y, z), c.yaw(s) + math.pi)
            else:
                h.set(Heap().pieces(ball((0, 0, 0), (1.1, 0.3, 0.75), light, None, 12, 6)), (x, y, z), c.yaw(s) + math.pi)
                for j in (-1, 0, 1):
                    h.pieces(rope([on.p(s, side * 1.7, 10.0 + 0.42 * j), on.p(s, side * 0.2, 10.4 + 0.42 * j)], [0.16, 0.12], light, 2, 5, (0.1, 0.1, 0.1)))
        on.put(h, s)


# --- inside of the clock ---

def gears(on):
    """Frames of wood with golden gears; the biggest ones really turn (Spin*)."""
    from kart_soft import node
    c = on.c
    tones = (spooky.GOLD, "#d88a4a", "#e8d08a")
    n = max(3, round((on.b - on.a) / 9.0))
    for k in range(n + 1):
        s = on.a + (on.b - on.a) * k / n
        h, low = Heap(), Heap()
        for heap in (h, low):
            for side in (-1, 1):
                base.beam(on, heap, s - 0.5, s + 0.5, side * 7.2 - 0.5, side * 7.2 + 0.5, -0.8, 9.0, "#8a5a3a")
            base.beam(on, heap, s - 0.5, s + 0.5, -7.9, 7.9, 9.0, 10.0, "#a06c44")
        for side in (-1, 1):
            base.beam(on, h, s - 0.6, s + 0.6, side * 7.2 - 0.65, side * 7.2 + 0.65, 2.2, 2.7, spooky.GOLD)
            base.beam(on, h, s - 0.6, s + 0.6, side * 7.2 - 0.65, side * 7.2 + 0.65, 7.6, 8.1, spooky.GOLD)
            base.box(h, [on.p(q, side * u, y) for q in (s - 0.3, s + 0.3) for u, y in ((6.7, 6.6), (6.7, 7.5), (4.4, 9.0), (3.7, 9.0))], "#8a5a3a")
        if k in (0, n):  # the face of the clock over each end
            x, y, z = c.at(s + (-0.8 if k == 0 else 0.8), 0, 12.3)
            yaw = c.yaw(s) + (math.pi if k == 0 else 0)
            h.set(spooky.dial(3.1), (x, y, z), yaw)
            low.set(spooky.dial(3.1, True), (x, y, z), yaw)
            q = c.at(s + (-0.6 if k == 0 else 0.6), 0, 12.3)
            h.set(spooky.dial(3.1), q, yaw + math.pi)
            for side in (-1, 1):
                a, b, d = on.p(s, side * 7.2, 9.9)
                h.set(lathe([(1.1, 0), (0.7, 1.5), (0, 3.4)], [spooky.ROOF, "#8a70c8", "#b8a0e8"], 8), (a, d, -b))
        on.put(h, s, low)
        if k == n:
            break
        s += (on.b - on.a) / n / 2
        for side in (-1, 1):  # gears that stand beside the road
            x, y, z = c.at(s, side * 8.0)
            if on.track.gap(x, z) < 1.4:
                continue
            g, small = Heap(), Heap()
            for r, dy, ds, thick in ((2.9, 3.0, -0.8, 0.7), (1.7, 5.9, 2.5, 0.6)):
                q = c.at(s + ds, side * 8.0, dy)
                yaw = c.yaw(s, side)
                g.set(spooky.gear(r, thick, 12 if r > 2 else 9, tones[(k + (r > 2)) % 3]), q, yaw, tilt=math.pi / 2)
                small.set(spooky.gear(r, thick, 8, tones[(k + (r > 2)) % 3], True), q, yaw, tilt=math.pi / 2)
            on.put(g, s, small)
    for k in range(3):  # over the road: they turn
        s = on.a + (on.b - on.a) * (0.2 + 0.3 * k)
        x, y, z = c.at(s, 0, 11.4)
        r = (4.2, 5.0, 4.2)[k]
        node("SpinGear%d" % k, spooky.gear(r, 0.8, 14, tones[k]), (x, y, z))
        on.put(Heap().set(lathe([(0.35, -2.2), (0.35, 0.9), (0, 1.3)], ["#6a5a8a", "#8a7ab0", "#b8a8e0"], 7), (x, y, z)), s)


# --- the bridge of light ---

def ghosts(on):
    c = on.c
    base.slab(on, ("#7fc4ff", "#a99cff"), on.a - 2, on.b + 2, 0.5, 0.55)
    n = max(2, round((on.b - on.a) / 2.2))
    for first in range(0, n, 8):
        h, low = Heap(), Heap()
        for k in range(first, min(n, first + 8)):
            s = on.a + (on.b - on.a) * (k + 0.5) / n
            for side in (-1, 1):
                x, y, z = c.at(s, side * (c.half(s) + 0.5))
                h.set(lathe([(0.34, -0.3), (0.28, 0.75), (0.42, 0.95), (0, 1.0)], ["#7f8ff0", "#c0e8ff", "#ffffff", "#ffffff"], 6, kind="glow"), (x, y, z), k)
                h.set(spooky.flame((0, 0, 0), 0.22, ("#8ff0ff", "#d8a8ff", "#ffe89a")[k % 3]), (x, y + 1.05, z))
                low.set(lathe([(0.34, -0.3), (0.34, 0.9), (0, 1.7)], ["#9ad8ff", "#ffffff", "#ffffff"], 3, kind="glow"), (x, y, z))
        on.put(h, on.a + (on.b - on.a) * (first + 4) / n, low)
    m = max(3, round((on.b - on.a) / 9.0))
    places = []
    for k in range(m + 1):
        s = on.a + (on.b - on.a) * k / m
        h = Heap()
        base.ring(on, h, s, 7.6, 0.26, ("#8fe8ff", "#c8a8ff")[k % 2], -0.2, 18, 4, part=math.pi)
        for i in range(5):  # little stars on each arch
            e = math.pi * (i + 0.5) / 5
            x, y, z = base.round_(on, s, e, 8.1, -0.2)
            h.pieces(ball((x, y, z), (0.26,) * 3, "#ffffff", None, 5, 3), kind="glow")
        on.put(h, s)
        if k < m:
            s += (on.b - on.a) / m / 2
            side = -1 if k % 2 else 1
            for q in (side, -side) if k % 2 == 0 else (side,):
                x, y, z = c.at(s, q * 8.6)
                if on.track.gap(x, z) > 1.8:
                    places.append((x, y + 0.6, z, c.yaw(s, q), 1.45))
    for k in range(0, len(places), 4):
        spooky.ghosts(on.world, "Bridge%d" % k, places[k:k + 4])
