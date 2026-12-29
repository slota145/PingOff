"""The second roads of the land of sweets, six more kinds for kart_ways.py: lollies (an avenue of giant lollipops), wafer (a rolled wafer as a tunnel), donuts (through standing
doughnuts), house (through the gingerbread house), cream (a jump between dollops of cream), macarons (a bridge on piles of macarons)."""
import math

import numpy as np

import kart_sweets as sweet
import kart_ways as base
from kart_soft import A, TAU, Heap, ball, lathe, lin, mix, smooth

RIMS = {"lollies": ("#f0568a", "#ffffff"), "wafer": ("#a5672e", "#fff0c8"), "donuts": ("#ff6fb0", "#ffffff"), "house": ("#e8483f", "#ffffff"), "cream": ("#ff7fb8", "#ffffff"), "macarons": ("#8f6fe0", "#fff6d8")}
TONES = ("#f7a8c4", "#a8dcb0", "#f9dc8a", "#c4b0f0", "#f7bd94", "#9fd4f0")


def paint(c, s, u, h):
    k, wave = abs(u) / h, 0.5 + 0.5 * math.sin(s * 0.5 + u * 0.7)
    if c.kind == "lollies":
        return mix(mix("#ffd3e6", "#ffbcd8", wave), "#ffffff", 0.7 * float(smooth(0.72, 0.95, k)))
    if c.kind == "wafer":
        return mix("#f0cf94", "#d9a862", float(smooth(0.35, 0.65, 0.5 + 0.5 * math.sin((s + u * 0.8) * 1.05))))
    if c.kind == "donuts":
        return mix(mix("#d9985a", "#c58246", wave), "#ff9ecb", float(smooth(0.60, 0.80, k + 0.07 * math.sin(s * 0.9))))
    if c.kind == "house":
        return mix(mix("#cf8f4c", "#bd7c3c", wave), "#fff6ec", float(smooth(0.74, 0.88, k + 0.05 * math.sin(s * 0.8))))
    if c.kind == "cream":
        return mix(mix("#fff8ea", "#fbe6d2", wave), "#ffc4dc", 0.6 * float(smooth(0.6, 1.0, k)))
    a, b = base.reach(c)
    n = max(1, round((b - a) / 10.4))
    m = min(n - 1, max(0, int((s - a) / (b - a) * n)))
    d = math.hypot(s - a - (m + 0.5) * (b - a) / n, u)
    return mix(TONES[m % 6], mix(TONES[m % 6], "#fff8ec", 0.75), float(smooth(4.3, 5.2, d)))


def edging(on, heaps, step, sides=(-1, 1), out=0.55):
    """Things in a row along both edges of the road."""
    c = on.c
    n = max(1, round((on.b - on.a) / step))
    for first in range(0, n, 6):
        h, low = Heap(), Heap()
        for k in range(first, min(n, first + 6)):
            s = on.a + (on.b - on.a) * (k + 0.5) / n
            for side in sides:
                x, y, z = c.at(s, side * (c.half(s) + out))
                near, far = heaps[(k + (side > 0)) % len(heaps)]
                h.set(near, (x, y - 0.1, z), k)
                low.set(far, (x, y - 0.1, z), k)
        on.put(h, on.a + (on.b - on.a) * (first + 3) / n, low)


def stick(on, s, side, out, near, low, turn=0.0):
    """Something tall beside the road that looks at those who come."""
    c = on.c
    x, y, z = c.at(s, side * out)
    if on.track.gap(x, z) < 0.9:
        return
    y = on.ground(x, z) - 0.1
    yaw = c.yaw(s) + math.pi + turn
    on.put(Heap().set(near, (x, y, z), yaw), s, Heap().set(low, (x, y, z), yaw))


def bow(on, s, r=7.3, thick=0.42, colours=(sweet.RED, sweet.WHITE)):
    """A sugar cane bent over the road."""
    h, low, n = Heap(), Heap(), 20
    v, f, c, m = [], [], [], 7
    for i in range(n + 1):
        a = math.pi * i / n
        for j in range(m):
            b = TAU * j / m
            q = r + thick * math.cos(b)
            shift = (j / m) * math.pi / n * 1.0
            v.append(base.round_(on, s + thick * math.sin(b), min(math.pi, a + shift), q, -0.3, 1.05))
    for i in range(n):
        for j in range(m):
            k = (j + 1) % m
            f.append((i * m + j, (i + 1) * m + j, (i + 1) * m + k, i * m + k))
            c.append(lin(colours[i % len(colours)]) * (0.86 + 0.14 * math.cos(TAU * j / m)))
    h.faces(v, f, A(c), "paint_both" if on.wild else "paint")
    for i in range(5):
        base.arch(on, low, s - thick, s + thick, r - thick, r + thick, math.pi * i / 5, math.pi * (i + 1) / 5, mix(colours[0], colours[1], 0.5), -0.3, 1.05)
    on.put(h, s, low)


def lollies(on):
    ready = [sweet.lolly_tree(k, 2.5, 7.6) for k in range(6)] + [sweet.lolly_tree(k, 1.7, 5.4) for k in range(6)]
    n = round((on.b - on.a) / 9.0)
    for k in range(n):
        s = on.a + 3 + (on.b - on.a - 6) * k / max(1, n - 1)
        for side in (-1, 1):
            big = (k + (side > 0)) % 2 == 0
            near, low = ready[(k * 2 + (side > 0) * 3) % 6 + (0 if big else 6)]
            stick(on, s, side, 9.1 if big else 7.9, near, low, side * 0.25)
    for q, colours in ((0.10, (sweet.RED, sweet.WHITE)), (0.62, (sweet.BLUE, sweet.WHITE)), (0.92, (sweet.PINK, sweet.WHITE))):
        bow(on, on.a + (on.b - on.a) * q, colours=colours)


def wafer(on):
    c = on.c
    middle, long = (on.a + on.b) / 2, min(48.0, (on.b - on.a) * 0.88)
    a, r0, r1 = middle - long / 2, 6.6, 7.7
    rows, n = round(long / 1.55), 18
    pale, dark = "#f2d49c", "#8a5230"
    for first in range(0, rows, 7):
        h, low = Heap(), Heap()
        last = min(rows, first + 7)
        for r, turned in ((r1, 1), (r0, -1)):
            v, f, col = [], [], []
            for k in range(first, last + 1):
                for i in range(n + 1):
                    e = math.pi * (-0.06 + 1.12 * i / n)
                    v.append(base.round_(on, a + long * k / rows, e, r + (0.05 if (k + i) % 2 else -0.05), 0.0, 1.03))
            for k in range(last - first):
                for i in range(n):
                    p = k * (n + 1) + i
                    q = (p, p + 1, p + n + 2, p + n + 1)
                    f.append(q if turned > 0 else q[::-1])
                    band = (k + first + i * 0.5) % 6 < 2.6
                    col.append(lin(dark if band else pale) * ((0.80 + 0.26 * math.sin(math.pi * (i + 0.5) / n)) if turned > 0 else (0.72 + 0.16 * math.sin(math.pi * (i + 0.5) / n))))
            h.faces(v, f, A(col), "paint_both" if on.wild else "paint")
        s0, s1 = a + long * first / rows, a + long * last / rows
        for i in range(6):
            base.arch(on, low, s0, s1, r0, r1, math.pi * i / 6, math.pi * (i + 1) / 6, mix(pale, dark, 0.38 if i % 2 else 0.22), 0.0, 1.03)
        on.put(h, (s0 + s1) / 2, low)
    for s, way in ((a, -1), (a + long, 1)):  # its layers, seen from the front, with chocolate and cream between them
        h = Heap()
        for r, w, tone in ((r0, 0.32, pale), (r0 + 0.32, 0.28, dark), (r0 + 0.60, 0.25, "#fff4dc"), (r0 + 0.85, 0.30, pale)):
            for i in range(14):
                base.arch(on, h, s - 0.12, s + 0.12, r, r + w, math.pi * i / 14, math.pi * (i + 1) / 14, lin(tone) * (0.92 + 0.08 * (i % 2)), 0.0, 1.03, light=0.15)
        on.put(h, s, False)
        for side in (-1, 1):
            near, low = sweet.cream(1.7), sweet.cream(1.7, around=7)
            x, y, z = c.at(s + way * 0.6, side * 9.7)
            if on.track.gap(x, z) > 1.7:
                on.put(Heap().set(near, (x, y - 0.1, z)), s, Heap().set(low, (x, y - 0.1, z)))


def donuts(on):
    c = on.c
    icings = (sweet.PINK, "#7a4630", "#fff4e8", "#8fd4f4", "#c8a4f4")
    n = 5
    for k in range(n):
        s = on.a + 4 + (on.b - on.a - 8) * k / (n - 1)
        x, y, z = c.at(s)
        big, thick = 8.2, 1.75
        yaw = c.yaw(s) + math.pi
        near = sweet.doughnut(big, thick, icings[k], 30, 36, k)
        low = sweet.doughnut(big, thick, icings[k], 12, 0, k)
        on.put(Heap().set(near, (x, y + 1.6, z), yaw), s, Heap().set(low, (x, y + 1.6, z), yaw))
        for side in (-1, 1):  # what holds it: two biscuits
            stick(on, s, side, 8.6, Heap().set(sweet.cookie(2.3, 0.5, 5, k), (0, 0, 0)), sweet.cookie(2.3, 0.5, 0, k, 8))


def house(on):
    """The gingerbread house: the road leads in at the front door and out at the back."""
    c = on.c
    middle, long = (on.a + on.b) / 2, 21.0
    a, b, w, high, top = middle - long / 2, middle + long / 2, 9.4, 7.6, 14.4
    wall, dark, ice = "#c98542", "#a9682f", "#fff9f2"
    n = 6
    for k in range(n):
        s0, s1 = a + long * k / n, a + long * (k + 1) / n
        h, low = Heap(), Heap()
        for side in (-1, 1):
            base.beam(on, h, s0, s1, side * 6.5, side * w, -0.6, high, mix(wall, dark, 0.12 * (k % 2)))
            base.beam(on, low, s0, s1, side * 6.5, side * w, -0.6, high, wall)
            base.beam(on, h, s0, s1, side * (w - 0.05), side * (w + 0.35), -0.4, 0.5, ice, light=0.15)
            if k in (1, 4):  # windows with warm light
                m = (s0 + s1) / 2
                base.beam(on, h, m - 1.35, m + 1.35, side * w, side * (w + 0.22), 2.2, 5.2, ice, light=0.15)
                for p in (-0.62, 0.62):
                    for q in (2.98, 4.42):
                        base.beam(on, h, m + p - 0.5, m + p + 0.5, side * (w + 0.2), side * (w + 0.27), q - 0.58, q + 0.58, "#ffe08a", "glow")
            # the roof
            pts = []
            for s in (s0 - (0.9 if k == 0 else 0), s1 + (0.9 if k == n - 1 else 0)):
                pts += [on.p(s, side * (w + 1.5), high - 0.7), on.p(s, 0, top), on.p(s, 0, top + 0.8), on.p(s, side * (w + 1.5), high + 0.1)]
            base.box(h, pts, mix("#9a5a2c", "#b36c36", 0.5 * (k % 2)))
            base.box(low, pts, "#a5632f")
            # scales of icing on it, and drops at its edge
            for j in range(5):
                t = (j + 0.5) / 5
                for e in (0.25, 0.75):
                    x = on.p(s0 + (s1 - s0) * e + (0.9 if j % 2 else 0), side * (w + 1.5) * (1 - t), high + 0.15 + (top - high + 0.7) * t)
                    h.pieces(ball(x, (0.62, 0.62, 0.22), ice if (j + k) % 3 else sweet.SPRINKLES[(k + j) % 4], None, 7, 3))
            base.beam(on, h, s0 - 0.05, s1 + 0.05, side * (w + 1.15), side * (w + 1.75), high - 0.85 - 0.35 * (k % 2), high + 0.12, ice, light=0.15)
        base.beam(on, h, s0, s1, -0.75, 0.75, top + 0.45, top + 1.15, ice, light=0.15)
        base.beam(on, h, s0, s1, -6.6, 6.6, high - 0.35, high, mix(dark, "#6f3f1c", 0.3))  # the ceiling
        for u in (-3.0, 3.0):
            if k % 2:
                h.pieces(ball(on.p((s0 + s1) / 2, u, high - 0.55), (0.42, 0.42, 0.36), "#fff0a8", None, 7, 4), kind="glow")
        on.put(h, (s0 + s1) / 2, low)
    for s, way in ((a, -1), (b, 1)):
        h, low = Heap(), Heap()
        for hh, fine in ((h, 12), (low, 5)):
            for i in range(fine):  # the gable: from an arched door up to the roof
                x0, x1 = (-w + 2 * w * q / fine for q in (i, i + 1))
                def door(x):
                    return 7.4 * math.sqrt(max(0.0, 1 - (x / 6.55) ** 2)) ** 0.7 if abs(x) < 6.55 else -0.6
                def roof(x):
                    return high + (top - high) * (1 - abs(x) / w)
                base.box(hh, [on.p(s + way * q, x, y) for q in (-0.1, 0.35) for x, y in ((x0, door(x0)), (x1, door(x1)), (x1, roof(x1)), (x0, roof(x0)))], wall)
        for i in range(15):  # icing round the door, sweets round the gable
            e = math.pi * i / 14
            h.pieces(ball(on.p(s + way * 0.42, -7.0 * math.cos(e), 7.75 * math.sin(e) ** 0.75), (0.52,) * 3, (sweet.RED, ice, sweet.GREEN, ice, sweet.YELLOW, ice)[i % 6], None, 8, 5))
            t = i / 14 * 2 - 1
            if abs(t) < 0.98:
                h.pieces(ball(on.p(s + way * 0.45, w * t, high + (top - high) * (1 - abs(t)) - 0.55), (0.5, 0.5, 0.4), ice, None, 7, 4))
        h.pieces(ball(on.p(s + way * 0.3, 0, 10.6), (1.25,) * 3, ice, None, 14, 8), ball(on.p(s + way * 0.75, 0, 10.6), (0.95,) * 3, "#ffd76a", None, 14, 8), kind="glow")
        on.put(h, s, low)
        for side in (-1, 1):
            stick(on, s + way * 1.4, side, 8.6, sweet.cane(0.45, 6.6, (sweet.RED, sweet.WHITE), 0.9, 9), sweet.cane(0.45, 6.6, (sweet.RED, sweet.WHITE), 2.2, 5))
            stick(on, s + way * 3.6, side, 9.6, *sweet.lolly_tree(1 + side, 1.5, 4.6))
    chimney = Heap()
    m = a + long * 0.72
    base.beam(on, chimney, m - 1.1, m + 1.1, 3.6, 5.8, high + 2, top + 1.8, dark)
    base.beam(on, chimney, m - 1.35, m + 1.35, 3.35, 6.05, top + 1.6, top + 2.5, ice, light=0.15)
    on.put(chimney, m)


def cream(on):
    c = on.c
    ready = [(sweet.cream(0.80, sweet.WHITE, "#f0cfd8", 9), sweet.cream(0.80, sweet.WHITE, "#f0cfd8", 5)), (sweet.cream(0.80, "#ffc4de", "#e88fb8", 9), sweet.cream(0.80, "#ffc4de", "#e88fb8", 5))]
    n = round((on.b - on.a) / 1.75)
    for first in range(0, n, 6):
        h, low = Heap(), Heap()
        for k in range(first, min(n, first + 6)):
            s = on.a + (on.b - on.a) * (k + 0.5) / n
            for side in (-1, 1):
                x, y, z = c.at(s, side * (c.half(s) + 0.86), c.rise(s) * 0.8)
                h.set(ready[k % 2][0], (x, y - 0.15, z), k)
                low.set(ready[k % 2][1], (x, y - 0.15, z), k)
        on.put(h, on.a + (on.b - on.a) * (first + 3) / n, low)
    big, far = sweet.cream(2.6, cherry=True), sweet.cream(2.6, around=7)
    for k, q in enumerate((0.10, 0.34, 0.60, 0.88)):
        for side in (-1, 1):
            s = on.a + (on.b - on.a) * q
            x, y, z = c.at(s, side * 10.6)
            if on.track.gap(x, z) > 2.7:
                y = on.ground(x, z) - 0.2
                on.put(Heap().set(big, (x, y, z), k), s, Heap().set(far, (x, y, z), k))
    s = on.c.ramps[0] + 9 if on.c.ramps else (on.a + on.b) / 2
    for q in (0.0, 10.0):
        bow(on, s + q, 7.6, 0.45, (sweet.PINK, sweet.WHITE) if q else (sweet.YELLOW, sweet.WHITE))


def macarons(on):
    c = on.c
    n = max(1, round((on.b - on.a) / 10.4))
    base.slab(on, ("#fff4e2", "#fbe2d0"), on.a - 2, on.b + 2, 0.5, 0.6)
    for k in range(n):
        s = on.a + (on.b - on.a) * (k + 0.5) / n
        x, y, z = c.at(s)
        down = max(3.4, y - on.ground(x, z) + 1.0)
        h, low, up, j = Heap(), Heap(), -0.62, 0
        while up > -down:
            r = 6.3 - 0.35 * (j % 2)
            up -= 0.46 * r
            for heap, around in ((h, 16), (low, 8)):
                heap.set(sweet.lathe([(q * r, e * r) for q, e in ((0.6, 0.0), (1.0, 0.10), (0.97, 0.17), (0.90, 0.20), (0.90, 0.27), (0.97, 0.30), (1.0, 0.37), (0.6, 0.46))],
                                     [TONES[(k + j) % 6]] * 2 + [mix(TONES[(k + j) % 6], "#fff4e0", 0.5), "#fff8ec", "#fff8ec", mix(TONES[(k + j) % 6], "#fff4e0", 0.5)] + [TONES[(k + j) % 6]] * 2, around), (x, y + up, z))
            j += 1
        on.put(h, s, low)
    small = [(Heap().set(sweet.macaron(0.72, t, 9), (0, 0, 0)), sweet.macaron(0.72, t, 5)) for t in TONES]
    edging(on, small, 1.62, out=0.72)
    for k, q in enumerate((0.0, 0.5, 1.0)):
        s = on.a + (on.b - on.a) * q
        for side in (-1, 1):
            h = Heap()
            x, y, z = c.at(s, side * 6.7)
            for j in range(4):
                h.set(sweet.macaron(1.0 - 0.06 * j, TONES[(k + j) % 6], 10), (x, y - 0.2 + 1.02 * j, z))
            h.pieces(ball((x, -z, y + 4.35), (0.42,) * 3, sweet.RED, None, 8, 5))
            on.put(h, s)
