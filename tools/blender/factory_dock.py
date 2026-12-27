"""Who comes for the orders of the factory (docs/references/factory_orders.jpg): assets/models/factory/{sled,husky,truck,boat,parcel,star_shelf,helmet,goggles}.glb.
Vehicles look to -x, origin on the ground in the middle (the boat: at the water line).
Usage: tools/blender/build.sh "factory_dock.py [name ...]" """
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from factory_halls import arch_line, band, bar  # noqa: E402
from factory_inventions import (A, GOLD, GOLD_DARK, GOLD_LIGHT, IRON, IRON_DARK, IRON_LIGHT, OAK, OAK_DARK, OAK_LIGHT, RED, SNOW, SNOW_DARK, TAU, WHITE, Heap, axis, lin, lump, mix, orb, place, post,  # noqa: E402,F401
                                prism, put, rbox, rope, rot, run, save, smooth, star_shape, turned)

HALF = math.pi / 2


def tyre(r, wide, side=1, hub=IRON_LIGHT):
    """A rubber wheel round z, its outer face looks to side * z."""
    w = wide / 2
    return turned([(r * 0.6, -w, "#2c3038"), (r * 0.88, -w), (r, -w * 0.6, "#4a505c"), (r, w * 0.6, "#4a505c"), (r * 0.88, w), (r * 0.62, w * 0.95, "#2c3038"), (r * 0.62, w * 0.95, IRON), (r * 0.50, w * 0.9, hub), (r * 0.20, w * 1.0, IRON), (r * 0.18, w * 1.2, hub), (0, w * 1.22, "#f0f4fa")],
                  "#3a3f49", d=(0, 0, side), around=14, shade=0.35)


def star(size, thick=0.34, color="#ffcb2b", light="#ffea86", deep="#f0a81e"):
    """A puffy golden star, its face to +z, origin in its middle."""
    h = Heap()
    p = star_shape(size, 0.55, 0.13)
    m = len(p)
    rows = [(1.0, 0.0, deep, 1.0), (0.94, 0.55, color, 0.45), (0.70, 0.90, color, 0.12)]
    for s in (1, -1):
        v, c, n, f = [], [], [], []
        for k, z, col, out_ in rows:
            for i, (x, y) in enumerate(p):
                v.append((x * k, y * k, s * z * thick * size * 0.5))
                e = A((x / size * out_, y / size * out_, s * (1 - out_ + 0.02)))
                e[1] += 0.25
                n.append(e / np.linalg.norm(e))
                c.append(mix(deep, col, 0.6 + 0.5 * (y / size * 0.5 + 0.5)))
        v.append((0, 0, s * thick * size * 0.5))
        n.append((0, 0, s))
        c.append(lin(light))
        for r in range(2):
            f += [(r * m + i, r * m + (i + 1) % m, (r + 1) * m + (i + 1) % m, (r + 1) * m + i) for i in range(m)]
        f += [(2 * m + i, 2 * m + (i + 1) % m, 3 * m) for i in range(m)]
        if s < 0:
            f = [q for q in f]
        put(h, v, f, A(c), normals=n, shade=0.12)
    return h


def sled():
    """A red sled, 2.3 m long; the penguin sits at (-0.15, 0.50, 0)."""
    h = Heap()
    red, deep = "#d93a32", "#9c2230"
    # the sides: high behind, a curl in front
    top = [(-1.00, 0.86), (-0.88, 0.80), (-0.72, 0.68), (-0.45, 0.62), (-0.10, 0.64), (0.25, 0.74), (0.55, 0.94), (0.78, 1.20), (0.92, 1.38)]
    low = [(0.86, 0.96), (0.72, 0.62), (0.50, 0.40), (0.20, 0.33), (-0.50, 0.33), (-0.82, 0.38), (-0.98, 0.52), (-1.05, 0.72)]
    w = 0.52
    for s in (-1, 1):
        # the side as strips from the upper to the lower edge
        n = 12
        t = np.linspace(0, 1, n)
        up = np.stack([np.interp(t, np.linspace(0, 1, len(top)), [p[i] for p in top]) for i in (0, 1)], 1)
        dn = np.stack([np.interp(t, np.linspace(0, 1, len(low)), [p[i] for p in low[::-1]]) for i in (0, 1)], 1)
        for z, nz, a, b in ((w, 1, "#ee4b3e", deep), (w - 0.07, -1, deep, "#7d1a28")):
            v = [(p[0], p[1], s * (z + bow)) for q in range(3) for p, bow in zip(up + (dn - up) * q / 2, [0.05 * (q == 1)] * n)]
            c = [mix(a, b, q / 2 * 0.85) for q in range(3) for _ in range(n)]
            put(h, v, [(r * n + i, r * n + i + 1, (r + 1) * n + i + 1, (r + 1) * n + i) for r in range(2) for i in range(n - 1)], A(c), normals=[(0, 0.25 * (1 - q) * nz, s * nz) for q in range(3) for _ in range(n)], shade=0.35)
        rope([(p[0], p[1], s * (w - 0.03)) for p in up] + [(1.0, 1.43, s * (w - 0.03)), (1.03, 1.36, s * (w - 0.03))], 0.052, GOLD, 6, h, sizes=[0.05] * n + [0.05, 0.03])
        rope([(p[0], p[1], s * (w + 0.0)) for p in dn], 0.028, GOLD_DARK, 4, h)
        # a golden pattern
        for x, y in ((-0.55, 0.47), (-0.15, 0.48), (0.25, 0.52), (0.55, 0.68)):
            orb(0.045, GOLD, (x, y, s * (w + 0.045)), 6, 3, h, size=(1, 1, 0.5))
        rope([(-0.75, 0.50, s * (w + 0.05)), (-0.35, 0.40, s * (w + 0.055)), (0.05, 0.42, s * (w + 0.055)), (0.42, 0.52, s * (w + 0.05)), (0.66, 0.76, s * (w + 0.03))], 0.014, GOLD, 3, h)
        # the runner
        rope([(-1.02, 0.36, s * 0.46), (-1.18, 0.30, s * 0.46), (-1.20, 0.16, s * 0.46), (-1.06, 0.06, s * 0.46), (-0.8, 0.045, s * 0.46), (0.9, 0.045, s * 0.46), (1.05, 0.06, s * 0.46)], 0.045, OAK_LIGHT, 6, h)
        for x in (-0.6, 0.0, 0.55):
            post((x, 0.05, s * 0.46), (x + 0.02, 0.38, s * 0.42), 0.04, OAK, 6, h=h)
    # floor, front roll, back
    rbox((1.35, 0.06, 0.98), (-0.12, 0.38, 0), OAK, 0.02, h=h, top=OAK_LIGHT)
    turned([(0, -0.54, GOLD_LIGHT), (0.11, -0.54, GOLD), (0.11, -0.47, GOLD), (0.10, -0.47, red), (0.10, 0.47, red), (0.11, 0.47, GOLD), (0.11, 0.54, GOLD), (0, 0.54, GOLD_LIGHT)], red, (-1.0, 0.84, 0), (0, 0, 1), 10, h)
    v = [(-1.03, 0.80, z) for z in (-0.5, 0.5)] + [(-1.05, 0.62, z) for z in (-0.5, 0.5)] + [(-0.95, 0.44, z) for z in (-0.5, 0.5)] + [(-0.75, 0.34, z) for z in (-0.5, 0.5)]
    put(h, v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(3)], [lin("#ee4b3e")] * 2 + [lin(red)] * 4 + [lin(deep)] * 2, normals=[(-1, 0.2, 0)] * 4 + [(-0.8, -0.5, 0)] * 4, shade=0.3)
    v = [(0.93, 1.36, z) for z in (-0.5, 0.5)] + [(0.76, 1.02, z) for z in (-0.5, 0.5)] + [(0.62, 0.60, z) for z in (-0.5, 0.5)] + [(0.48, 0.38, z) for z in (-0.5, 0.5)]
    for off, nn, a, b in ((0.0, -1, "#ee4b3e", deep), (0.05, 1, red, deep)):
        put(h, A(v) + (off, 0, 0), [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(3)], [mix(a, b, k / 3) for k in range(4) for _ in (0, 1)], normals=[(nn * 0.9, 0.35 * -nn, 0)] * 8, shade=0.3)
    # the seat with a cushion, blankets behind
    rbox((0.55, 0.12, 0.86), (-0.15, 0.45, 0), "#b52a36", 0.05, h=h, top="#e8584c")
    for x, y, r, c, l in ((0.36, 0.60, 0.17, "#d8772e", "#f2a45a"), (0.58, 0.84, 0.16, "#5f9a86", "#93c9b0"), (0.62, 1.08, 0.14, "#e0b060", "#f7d894")):
        turned([(0, -0.42, l), (r * 0.8, -0.42, l), (r, -0.38), (r, -0.20), (r, -0.20, l), (r, -0.12, l), (r, -0.12), (r, 0.12), (r, 0.12, l), (r, 0.20, l), (r, 0.20), (r, 0.38), (r * 0.8, 0.42, l), (0, 0.42, l)], c, (x, y, 0), (0, 0, 1), 10, h)
    save("sled", [("Body", h, (0, 0, 0), None)])


def husky():
    """A happy running dog, 0.8 m long, looks to -x."""
    grey, white, dark = "#7f8898", "#f8f6f2", "#565e6e"
    h = Heap()
    back = turned([(0.0, -0.33), (0.10, -0.31), (0.165, -0.18), (0.155, 0.02), (0.185, 0.20), (0.15, 0.32), (0.0, 0.38)], grey, d=(-1, 0, 0), around=9)

    def coat(p, n, c):
        k = smooth(0.0, -0.06, p[:, 2]) if False else 1 - smooth(-0.075, -0.015, p[:, 2])
        k = np.maximum(k, (1 - smooth(-0.32, -0.24, p[:, 0])) * (1 - smooth(0.02, 0.08, p[:, 2])))
        return c + (lin(white) - c) * k[:, None]
    back.paint(coat)
    h.set(back, (0, 0.36, 0))
    for x, dx, z in ((-0.22, -0.13, 0.10), (-0.20, 0.02, -0.10), (0.20, 0.13, 0.10), (0.22, -0.02, -0.10)):
        rope([(x, 0.34, z), (x + dx * 0.3 + (0.04 if x > 0 else 0), 0.17, z * 1.05), (x + dx, 0.05, z * 1.05)], 0.06, lambda t: mix(grey, white, t * 1.8), 6, h, sizes=[0.085, 0.052, 0.045])
        orb(0.055, white, (x + dx - 0.025, 0.042, z * 1.05), 6, 3, h, size=(1.35, 0.75, 1))
    turned([(0.17, 0.10, "#8f2a2a"), (0.198, 0.12, "#c43c38"), (0.196, 0.18, "#c43c38"), (0.16, 0.20, "#8f2a2a")], "#c43c38", (0, 0.36, 0), (-1, 0, 0), 9, h)
    head = Heap()
    skull = orb(0.17, grey, (0, 0, 0), 9, 6)
    # the white mask
    skull.paint(lambda p, n, c: c + (lin(white) - c) * np.maximum((1 - smooth(-0.05, 0.01, p[:, 2])) * smooth(0.10, -0.02, p[:, 0]) if False else (p[:, 0] < 0.03) * (np.abs(p[:, 1]) > 0.02) * (p[:, 2] < 0.075), 0)[:, None])
    head.set(skull, (-0.06, 0.10, 0), 0, (1, 1.05, 0.95))
    turned([(0.10, 0.0), (0.085, 0.07), (0.055, 0.12), (0, 0.135)], white, (-0.17, 0.055, 0), (-1, -0.12, 0), 8, head)
    orb(0.032, "#23262e", (-0.305, 0.075, 0), 6, 4, head)
    put(head, [(-0.285, 0.010, -0.035), (-0.285, 0.010, 0.035), (-0.20, -0.035, 0.05), (-0.20, -0.035, -0.05)], [(0, 1, 2, 3)], [lin("#e8607a")] * 4, normals=[(-0.4, -0.8, 0)] * 4, shade=0)
    for s in (-1, 1):
        # laughing eyes: little dark arcs
        rope([(-0.195, 0.125, s * 0.105), (-0.205, 0.155, s * 0.080), (-0.215, 0.130, s * 0.050)], 0.012, "#23262e", 3, head)
        v = [(-0.10, 0.20, s * 0.03), (0.02, 0.20, s * 0.05), (-0.03, 0.17, s * 0.155), (-0.06, 0.37, s * 0.115)]
        put(head, v, [(0, 1, 3), (1, 2, 3), (2, 0, 3)], [lin(dark)] * 3 + [lin(grey)], flat=False, shade=0.2, normals=[(-0.5, 0.2, -s * 0.5), (0.7, 0.2, -s * 0.3), (0, 0, s), (0, 1, 0)])
        put(head, [(-0.103, 0.215, s * 0.05), (-0.065, 0.20, s * 0.13), (-0.083, 0.33, s * 0.11)], [(0, 1, 2)], [lin("#f4c0c0")] * 3, normals=[(-1, 0.2, 0)] * 3, shade=0)
    tail = Heap()
    rope([(0, 0, 0), (0.10, 0.10, 0), (0.12, 0.22, 0), (0.05, 0.31, 0), (-0.04, 0.29, 0)], 0.05, lambda t: mix(grey, white, max(0, t * 2 - 0.9)), 7, tail, sizes=[0.045, 0.07, 0.085, 0.07, 0.01])
    save("husky", [("Body", h, (0, 0, 0), None), ("Tail", tail, (0.29, 0.42, 0), None), ("Head", head, (-0.31, 0.47, 0), None)])


def truck():
    """A yellow truck with a snow plough, 3.7 m long; the driver sits at (-0.62, 0.78, 0) behind open windows, 1.15 m of room over the seat."""
    h = Heap()
    yellow, deep, light = "#ffc42e", "#d9921a", "#ffdc6a"
    # frame, box
    rbox((3.0, 0.16, 0.9), (0.15, 0.46, 0), IRON_DARK, 0.03, h=h)
    rbox((1.85, 1.62, 1.66), (0.92, 1.42, 0), yellow, 0.10, h=h, top=light)
    for z in (-0.845, 0.845):
        for x in (0.16, 1.68):
            for y in (0.78, 2.06):
                orb(0.035, GOLD_LIGHT, (x, y, z), 5, 3, h, deep)
        s = 1 if z > 0 else -1
        for x0, y0, x1, y1 in ((0.10, 0.70, 1.74, 0.76), (0.10, 2.08, 1.74, 2.14)):
            put(h, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], [lin(deep)] * 4, normals=[(0, 0, s)] * 4, shade=0)
    rbox((0.05, 1.3, 1.3), (1.85, 1.40, 0), light, 0.02, h=h)
    rbox((0.04, 1.3, 0.04), (1.885, 1.40, 0), deep, 0.01, h=h)
    # cab: the lower part, pillars, roof
    rbox((0.98, 0.62, 1.50), (-0.52, 0.80, 0), yellow, 0.08, h=h)
    rbox((0.10, 1.10, 1.44), (-0.08, 1.50, 0), yellow, 0.04, h=h)
    rbox((1.12, 0.16, 1.54), (-0.54, 2.10, 0), yellow, 0.075, h=h, top=light)
    for s in (-1, 1):
        rope([(-1.06, 1.05, s * 0.69), (-1.02, 1.45, s * 0.69), (-0.94, 2.06, s * 0.68)], 0.055, yellow, 6, h)
        rope([(-0.92, 1.10, s * 0.74), (0.0, 1.10, s * 0.74)], 0.035, deep, 5, h)
        rbox((0.18, 0.05, 0.03), (-0.25, 0.98, s * 0.765), IRON_LIGHT, 0.012, h=h)
        for x in (-0.86, -0.12):
            put(h, [(x, 0.58, s * 0.755), (x + 0.018, 0.58, s * 0.755), (x + 0.018, 1.06, s * 0.755), (x, 1.06, s * 0.755)], [(0, 1, 2, 3)], [lin(deep)] * 4, normals=[(0, 0, s)] * 4, shade=0)
        # mirror
        rope([(-1.02, 1.25, s * 0.74), (-1.10, 1.32, s * 0.92)], 0.02, IRON, 4, h)
        rbox((0.06, 0.24, 0.15), (-1.10, 1.36, s * 0.95), IRON, 0.025, h=h)
    rbox((0.85, 0.05, 1.30), (-0.52, 1.085, 0), "#7a5230", 0.02, h=h)  # hidden floor behind the door line
    # hood with its face
    rbox((0.72, 0.60, 1.40), (-1.28, 0.78, 0), yellow, 0.14, h=h, top=light)
    rbox((0.06, 0.32, 0.66), (-1.635, 0.82, 0), IRON_DARK, 0.02, h=h)
    for k in range(4):
        rbox((0.05, 0.035, 0.58), (-1.665, 0.71 + 0.075 * k, 0), IRON_LIGHT, 0.012, h=h)
    for s in (-1, 1):
        turned([(0.15, -0.03, deep), (0.15, 0.02, deep), (0.115, 0.05, IRON_LIGHT), (0.115, 0.05, "#fff3b8"), (0.07, 0.085, "#fffbe0"), (0, 0.095, "#ffffff")], deep, (-1.63, 0.84, s * 0.51), (-1, 0, 0), 11, h, 0.15)
        orb(0.05, "#ff9a3c", (-1.60, 0.62, s * 0.57), 6, 3, h)
    rbox((0.14, 0.17, 1.52), (-1.68, 0.44, 0), IRON, 0.05, h=h, top=IRON_LIGHT)
    # fenders
    for x in (-1.22, 1.12):
        for s in (-1, 1):
            one = Heap()
            band(one, arch_line(0, 0.86, 0.50, 7), 0.10, -0.24, 0.0, yellow, light)
            h.set(one, (x, 0.40, s * 0.86), 0 if s > 0 else math.pi)
    # exhaust under the box
    turned([(0.09, -0.3, IRON_DARK), (0.12, -0.28, IRON), (0.12, 0.28, IRON_LIGHT), (0.09, 0.30, IRON_DARK), (0, 0.30, IRON_DARK)], IRON, (0.24, 0.42, 0.62), (1, 0, 0), 8, h)
    rbox((0.12, 0.20, 1.5), (1.86, 0.48, 0), IRON_DARK, 0.03, h=h)
    for s in (-1, 1):
        rbox((0.03, 0.10, 0.16), (1.93, 0.50, s * 0.62), RED, 0.012, h=h)
    # the plough: a bent blade
    n = 6
    prof = [(-2.02 + 0.20 * math.sin(math.pi * (0.05 + 0.85 * i / n)) - 0.10 * (i / n) ** 2, 0.05 + 0.80 * i / n) for i in range(n + 1)]
    for off, nn, c0, c1 in ((0.0, -1, light, yellow), (0.06, 1, deep, deep)):
        v, nrm, c = [], [], []
        for i, (x, y) in enumerate(prof):
            a = prof[min(i + 1, n)]
            b = prof[max(i - 1, 0)]
            t = A((a[0] - b[0], a[1] - b[1]))
            t /= np.linalg.norm(t)
            for z in (-0.98, 0.98):
                v.append((x + off, y, z))
                nrm.append((nn * t[1], -nn * t[0], 0))
                c.append(mix(c1, c0, 0.5 + 0.5 * math.sin(i * 1.0)))
        put(h, v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], A(c), normals=nrm, shade=0.3)
    for z in (-0.98, 0.98):
        rope([(x + 0.03, y, z) for x, y in prof], 0.04, deep, 5, h)
    rope([(prof[-1][0] + 0.03, prof[-1][1], z) for z in (-0.98, 0.98)], 0.045, light, 6, h)
    rbox((0.07, 0.17, 1.94), (prof[0][0] - 0.02, 0.10, 0), IRON, 0.02, h=h, top=IRON_LIGHT)
    for k in range(6):
        orb(0.03, IRON_LIGHT, (prof[0][0] - 0.065, 0.11, -0.80 + 0.32 * k), 5, 3, h)
    for s in (-1, 1):
        rope([(-1.6, 0.40, s * 0.35), (prof[2][0] + 0.05, 0.34, s * 0.4)], 0.05, IRON_DARK, 5, h)
    # steering wheel
    rope([(-0.90 + 0.05 * math.sin(TAU * i / 10), 1.22 + 0.14 * math.sin(TAU * i / 10), 0.15 * math.cos(TAU * i / 10)) for i in range(10)], 0.022, "#3a3f49", 4, h, True)
    parts = [("Body", Heap().set(h, (0.08, 0, 0)), (0, 0, 0), None)]
    for i, (x, s) in enumerate(((-1.22, 1), (-1.22, -1), (1.12, 1), (1.12, -1))):
        parts.append(("SpinZ_" + "abcd"[i], tyre(0.34, 0.24, s), (x + 0.08, 0.34, s * 0.74), None))
    save("truck", parts)


def boat():
    """A wooden boat, 3.3 m long; the penguin stands at (-0.62, 0.22, 0)."""
    h = Heap()
    n = 15
    wood = ["#8a5229", "#a9693a", "#c98a50", "#b87842", "#d49a5c"]

    def half(t):
        return 0.80 * (1 - (1 - min(t / 0.42, 1)) ** 2.3) * (1 - 0.22 * max(0, (t - 0.55) / 0.45) ** 2)

    def x_(t):
        return -1.65 + 3.25 * t

    def edge(t):
        return 0.62 + 0.42 * (1 - t) ** 3.2 + 0.16 * t ** 3
    levels = [(0.0, 0.05), (0.25, 0.60), (0.5, 0.84), (0.75, 0.95), (1.0, 1.0)]
    ts = [i / (n - 1) for i in range(n)]
    low = -0.42
    for s in (-1, 1):
        for k in range(4):
            v, c, nn = [], [], []
            for t in ts:
                for lv, w in levels[k:k + 2]:
                    y = low + (edge(t) - low) * lv
                    v.append((x_(t) - 0.16 * (lv - 0.5) * (1 - t) ** 3 + (0.35 * (1 - lv) * (1 - t) ** 4), y, s * half(t) * w))
                    c.append(mix(wood[k], wood[k + 1], 0.25 + 0.5 * (lv - levels[k][0]) / 0.25))
                    dt = (half(min(t + 0.03, 1)) - half(max(t - 0.03, 0))) / (0.06 * 3.25)
                    e = A((-dt * w, -0.9 * (1 - lv) ** 1.5 - 0.05, s))
                    nn.append(e / np.linalg.norm(e))
            put(h, v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)], A(c), normals=nn, shade=0.4)
            if k:
                rope([(p[0], p[1], p[2] + s * 0.004) for p in v[::2][1:]], 0.010, OAK_DARK, 3, h)
        # inside
        v = []
        for t in ts:
            v += [(x_(t) - 0.05 * (1 - t) ** 3 + 0.05, edge(t), s * max(half(t) - 0.05, 0)), (x_(t) + 0.14 * (1 - t) ** 3 + 0.02, 0.20, s * max(half(t) * 0.86 - 0.03, 0))]
        put(h, v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)], [lin("#b87842"), lin("#7d4a28")] * n, normals=[(0, 0.2, -s)] * len(v), shade=0.3)
        # the red edge
        rope([(x_(t) - 0.08 * (1 - t) ** 3, edge(t) + 0.02, s * half(t)) for t in ts], 0.075, "#d9503c", 6, h)
    # stern
    t = 1.0
    rows = [(low + (edge(t) - low) * lv, half(t) * w) for lv, w in levels]
    for off, nx, c0 in ((0.0, 1, wood[2]), (-0.06, -1, wood[1])):
        put(h, [(x_(1) + off, y, z) for y, w in rows for z in (-w, w)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(4)], [mix(c0, wood[3], (i % 2) * 0.6) for i in range(5) for _ in (0, 1)], normals=[(nx, 0, 0)] * 10, shade=0.35)
    rope([(x_(1), edge(1) + 0.02, z) for z in (-half(1), 0, half(1))], 0.075, "#d9503c", 6, h)
    # stem in front
    rope([(-1.65 - 0.16 * (lv - 0.5) + 0.35 * (1 - lv) - 0.01, low + 1.46 * lv, 0) for lv in (0, 0.35, 0.7, 1.08)], 0.07, "#c04434", 6, h, sizes=[0.05, 0.075, 0.08, 0.09])
    # the deck of boards
    m = 7
    for k in range(m):
        t0, t1 = 0.10 + 0.89 * k / m, 0.10 + 0.89 * (k + 1) / m
        a, b = half(t0) * 0.88, half(t1) * 0.88
        put(h, [(x_(t0) + 0.01, 0.20, -a), (x_(t0) + 0.01, 0.20, a), (x_(t1) - 0.01, 0.20, b), (x_(t1) - 0.01, 0.20, -b)], [(0, 1, 2, 3)], [mix(OAK_LIGHT, OAK, 0.4 * (k % 2))] * 4, normals=[(0, 1, 0)] * 4, shade=0)
    # cabin
    cx = 0.52
    rbox((0.92, 1.15, 0.92), (cx, 0.75, 0), "#fbefd8", 0.05, h=h)
    rbox((0.96, 0.10, 0.96), (cx, 0.27, 0), "#d9503c", 0.02, h=h)
    rbox((1.14, 0.13, 1.14), (cx, 1.38, 0), "#d9503c", 0.05, h=h, top="#ee7458")
    for s in (-1, 1):
        turned([(0.23, 0.0), (0.23, 0.03), (0.19, 0.05, IRON_LIGHT), (0.155, 0.03, IRON_DARK), (0.155, 0.02, "#6fc0e8"), (0, 0.022, "#c9efff")], IRON, (cx, 0.88, s * 0.46), (0, 0, s), 12, h, 0.2)
    rbox((0.04, 0.46, 0.62), (cx - 0.465, 0.95, 0), IRON, 0.02, h=h)
    put(h, [(cx - 0.488, y, z) for y, z in ((0.77, -0.26), (0.77, 0.26), (1.13, 0.26), (1.13, -0.26))], [(0, 1, 2, 3)], [lin("#5fb2e0"), lin("#5fb2e0"), lin("#c9efff"), lin("#8fd4f2")], normals=[(-1, 0, 0)] * 4, shade=0)
    turned([(0.17, 0), (0.17, 0.12), (0.15, 0.14), (0.15, 0.22), (0.15, 0.22, "#e0623c"), (0.155, 0.34, "#e0623c"), (0.155, 0.34), (0.17, 0.44), (0.185, 0.46, IRON), (0.185, 0.54, IRON), (0.12, 0.55, IRON_DARK), (0.12, 0.46, "#20242c"), (0, 0.46, "#20242c")], "#59606e", (cx + 0.18, 1.43, -0.05), around=12, h=h)
    turned([(0.05, 0.0), (0.05, 0.12), (0.075, 0.12, IRON_LIGHT), (0.075, 0.22, "#fff3b8"), (0, 0.23, "#fff3b8")], IRON, (cx - 0.38, 1.44, 0.32), (-0.6, 1, 0), 8, h)
    # steering wheel on a post
    post((-1.02, 0.2, 0), (-1.0, 0.68, 0), 0.05, OAK_DARK, 6, h=h)
    rope([(-1.0, 0.72 + 0.20 * math.sin(TAU * i / 12), 0.20 * math.cos(TAU * i / 12)) for i in range(12)], 0.028, "#9a5a30", 5, h, True)
    for i in range(4):
        q = math.pi * i / 4
        e = A((0, math.sin(q), math.cos(q))) * 0.29
        rope([A((-1.0, 0.72, 0)) - e, A((-1.0, 0.72, 0)) + e], 0.018, OAK, 4, h)
    orb(0.05, GOLD, (-1.03, 0.72, 0), 6, 4, h)
    # old tyres on ropes
    for t in (0.40, 0.72):
        for s in (-1, 1):
            c = A((x_(t), 0.30, s * (half(t) + 0.05)))
            rope([c + (0.17 * math.sin(TAU * i / 10), 0.17 * math.cos(TAU * i / 10), 0) for i in range(10)], 0.062, "#3a3f49", 6, h, True)
            rope([c + (0, 0.14, 0.02 * s), c + (0, 0.40, 0.02 * s), (x_(t), edge(t) + 0.08, s * (half(t) - 0.04))], 0.02, "#e0bd82", 4, h)
    save("boat", [("Body", h, (0, 0, 0), None), ("Smoke_a", None, (cx + 0.18, 2.0, -0.05), None)])


def parcel():
    """A brown box with a ribbon, 0.6 m."""
    h = Heap()
    card, tape = "#d9a566", "#e8453f"
    rbox((0.54, 0.38, 0.54), (0, 0.19, 0), card, 0.02, h=h)
    rbox((0.60, 0.13, 0.60), (0, 0.42, 0), card, 0.025, h=h, top="#ebbf84")
    w = 0.055
    for k in range(4):
        r = rot(HALF * k)
        for q, y0, y1 in ((0.273, 0.0, 0.36), (0.304, 0.36, 0.48)):
            put(h, [r @ p for p in A([(-w, y0, q), (w, y0, q), (w, y1, q), (-w, y1, q)])], [(0, 1, 2, 3)], [lin(tape)] * 4, normals=[r @ (0, 0, 1)] * 4, shade=0.2)
    for a, b in ((w, 0.285), (0.285, w)):
        put(h, [(-a, 0.489, -b), (-a, 0.489, b), (a, 0.489, b), (a, 0.489, -b)], [(0, 1, 2, 3)], [lin("#f5675a")] * 4, normals=[(0, 1, 0)] * 4, shade=0)
    for s in (-1, 1):
        v = [(0, 0.49, z) for z in (-0.05, 0.05)] + [(s * 0.13, 0.62, z) for z in (-0.075, 0.075)] + [(s * 0.23, 0.60, z) for z in (-0.085, 0.085)] + [(s * 0.17, 0.51, z) for z in (-0.07, 0.07)] + [(0, 0.50, z) for z in (-0.04, 0.04)]
        put(h, v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(4)], [lin("#ff8a7a")] * 2 + [lin("#f5675a")] * 4 + [lin("#b52a36")] * 4, shade=0.2)
    orb(0.055, "#f5675a", (0, 0.53, 0), 5, 3, h, "#b52a36")
    save("parcel", [("Body", h, (0, 0, 0), None)])


def star_shelf():
    """A shelf for six golden stars, 2.1 m wide, front +z."""
    h = Heap()
    w, d, t = 2.1, 0.50, 0.09
    for s in (-1, 1):
        rbox((0.11, 0.98, d), (s * (w / 2 - 0.06), 0.49, 0), OAK, 0.025, h=h)
        rbox((0.15, 0.09, d + 0.06), (s * (w / 2 - 0.06), 0.045, 0), OAK_DARK, 0.025, h=h)
    rbox((w - 0.1, t, d - 0.04), (0, 0.24, 0), OAK_LIGHT, 0.02, h=h)
    rbox((w + 0.16, 0.11, d + 0.10), (0, 1.02, 0), OAK, 0.035, h=h, top=OAK_LIGHT)
    put(h, [(-w / 2 + 0.1, 0.2, -d / 2 + 0.03), (w / 2 - 0.1, 0.2, -d / 2 + 0.03), (w / 2 - 0.1, 0.99, -d / 2 + 0.03), (-w / 2 + 0.1, 0.99, -d / 2 + 0.03)], [(0, 1, 2, 3)], [lin("#6f4022"), lin("#6f4022"), lin("#8a5229"), lin("#8a5229")], normals=[(0, 0, 1)] * 4, shade=0)
    put(h, [(-w / 2, 0.05, -d / 2 + 0.01), (w / 2, 0.05, -d / 2 + 0.01), (w / 2, 0.99, -d / 2 + 0.01), (-w / 2, 0.99, -d / 2 + 0.01)], [(0, 3, 2, 1)], [lin(OAK_DARK)] * 4, normals=[(0, 0, -1)] * 4, shade=0)
    for s in (-1, 1):
        h.set(lump((0.16, 0.10, 0.05), SNOW, SNOW_DARK, 3, 8, 2, 0.1), (s * 0.95, 1.07, -0.1))
    parts = [("Body", h, (0, 0, 0), None)]
    for i in range(6):
        big = 0.30 if i < 3 else 0.24
        one = star(big)
        y = 1.075 + big * 0.80 if i < 3 else 0.285 + big * 0.80
        parts.append(("Star%d" % i, one, ((i % 3 - 1) * 0.62, y, 0.06), None))
    save("star_shelf", parts)


def helmet():
    """A yellow hard hat for a head of radius 0.5; origin = the middle of the head."""
    h = Heap()
    yellow, light, deep = "#ffbf26", "#ffe07a", "#d68a12"
    dome = turned([(0.545, 0.10), (0.56, 0.17), (0.535, 0.33), (0.43, 0.50), (0.25, 0.61), (0.0, 0.645)], yellow, around=14)
    dome.paint(lambda p, n, c: c + (lin(light) - c) * (0.65 * smooth(0.25, 0.62, p[:, 2]))[:, None])
    h.set(dome)
    # the brim, longer in front
    n = 14
    v, c, nn = [], [], []
    for r, y, dy in ((0.54, 0.14, 1), (0.61, 0.11, 1), (0.63, 0.075, 0), (0.60, 0.05, -1), (0.49, 0.07, -1)):
        for i in range(n):
            a = TAU * i / n
            f = max(0, math.cos(a)) ** 1.6
            q = r + (0.17 * f if r > 0.55 else 0)
            v.append((q * math.sin(a), y - (0.035 * f if r > 0.55 else 0), q * math.cos(a)))
            nn.append(A((math.sin(a) * (1 - 0.6 * abs(dy)), dy * 0.9, math.cos(a) * (1 - 0.6 * abs(dy)))) / np.linalg.norm((1 - 0.6 * abs(dy), dy * 0.9)))
            c.append(lin(light if r == 0.61 else deep if dy < 0 else yellow))
    put(h, v, [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(4) for i in range(n)], A(c), normals=nn, shade=0.4)
    # three ridges from the front to the back
    for x, k in ((0.0, 1.0), (-0.19, 0.93), (0.19, 0.93)):
        line = []
        for z in (0.50, 0.42, 0.20, -0.20, -0.42, -0.50):
            z *= k
            r = math.hypot(x, z)
            line.append((x, float(np.interp(r, [0.0, 0.25, 0.43, 0.535, 0.56], [0.645, 0.61, 0.50, 0.33, 0.17])) + 0.012, z))
        rope(line, 0.035, light if not x else "#ffd050", 4 if not x else 3, h, sizes=[0.01] + [0.05 if not x else 0.036] * 4 + [0.01])
    save("helmet", [("Body", h, (0, 0, 0), None)])


def goggles():
    """Safety goggles with a strap, the same head."""
    h = Heap()
    n = 12
    v, c = [], []
    for i in range(n + 1):  # the strap from eye to eye behind the head
        a = 0.68 + (TAU - 1.36) * i / n
        for y in (-0.055, 0.055):
            v.append((0.525 * math.sin(a), 0.06 + y, 0.525 * math.cos(a)))
            c.append(mix("#8a5434", "#5e3826", 0.5 - 0.5 * math.copysign(1, y)))
    put(h, v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], A(c), normals=[(p[0], 0, p[2]) for p in A(v) / 0.525], shade=0.3)
    for s in (-1, 1):
        d = A((s * 0.36, 0.05, 1.0))
        at = A((s * 0.185, 0.07, 0.49))
        turned([(0.185, -0.08), (0.185, 0.03), (0.17, 0.065, "#b9c4d2"), (0.135, 0.065, "#b9c4d2"), (0.13, 0.03, "#7fcdf0"), (0, 0.055, "#c4f0ff")], "#7c8798", at, d, 9, h, 0.3)
        m = axis(d)
        put(h, [m @ A(p) + at for p in ((0.02, 0.06, 0.06), (0.08, 0.055, 0.02), (0.05, 0.055, 0.09))], [(0, 1, 2)], [lin("#ffffff")] * 3, normals=[d / np.linalg.norm(d)] * 3, shade=0)
    rope([(-0.05, 0.08, 0.56), (0.05, 0.08, 0.56)], 0.035, "#7c8798", 4, h)
    save("goggles", [("Body", h, (0, 0, 0), None)])


ALL = {"sled": sled, "husky": husky, "truck": truck, "boat": boat, "parcel": parcel, "star_shelf": star_shelf, "helmet": helmet, "goggles": goggles}

if __name__ == "__main__":
    run(ALL)
