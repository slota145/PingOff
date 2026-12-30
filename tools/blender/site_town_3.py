"""More buildings of the penguin town (docs/references/site_town_3.jpg): assets/models/site/t_{aquarium,pizza,wheel,treehouse,stars,toys}.glb.
A crane puts them together like those of site_town.py: Part0 (the lowest) .. Part3, each with its origin in the middle of its bottom. The big wheel is
SpinWheel (it turns round its axle, Blender's Y), its cabins are Hang0 .. Hang7 (they hang from their origins and should be kept upright).
The front is -Y, a door is 1.9 m high. After every change: tools/blender/build.sh "site_break.py t_aquarium ..."
Usage: tools/blender/build.sh "site_town_3.py [id ...]" """
import math
import os
import sys

import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from football_keepers import cone as rod, ell, melt, skin  # noqa: E402
from site_clay import SNOW, SNOW_LOW, TAU, Clay, _curve, arch, build, disc, made, mix, rect, shrink, smooth  # noqa: E402
from site_town import (BACK, CREAM_LIGHT, EXTRA, FRONT, GOLD, GOLD_DARK, GOLD_LIGHT, LEFT, RIGHT, WOOD, WOOD_DARK, Parts, lay, pane,  # noqa: E402
                       ring_frame, rounded, sun)

A = np.array
PARTY = ("#ee5b62", "#4bb36a", "#ffc23c", "#4a9fe0")


# --- what several of them need ---

def bunting(c, a, b, sag, colors, count=6, wide=0.20):
    """A cord with small flags, cheaper than that of site_town.py."""
    a, b = Vector(a), Vector(b)

    def at(t):
        return a + (b - a) * t - Vector((0, 0, sag * 4 * t * (1 - t)))
    c.tube([at(k / 6) for k in range(7)], 0.022, "#b98a4a", 3, caps=False)
    d = (b - a).normalized()
    side = Vector((-d.y, d.x, 0)).normalized()
    for k in range(count):
        p = at((k + 0.7) / (count + 0.4))
        for s in (-1, 1):
            c.face([p - d * wide / 2, p + d * wide / 2, p - Vector((0, 0, wide * 1.25))], colors[k % len(colors)], out=side * s)


def drift(c, path, half, thick=0.16, seed=0.0, step=0.24, hang=0.16):
    """Snow lying along an edge: a soft cushion with a wavy border which hangs over a little on both sides. path = points on the edge."""
    pts = [Vector(p) for p in path]
    long = [(b - a).length for a, b in zip(pts, pts[1:])]
    whole = sum(long)
    n = max(5, round(whole / step))
    rows = []
    for i in range(n + 1):
        t = i / n
        s, k = t * whole, 0
        while k < len(long) - 1 and s > long[k]:
            s -= long[k]
            k += 1
        p = pts[k] + (pts[k + 1] - pts[k]) * (s / long[k])
        # the corner is rounded: the way is taken a bit before and behind
        a, b = (_along(pts, long, t * whole + q) for q in (-0.22, 0.22))
        way = b - a
        way.z = 0
        way.normalize()
        side = Vector((way.y, -way.x, 0))
        end = (1 - abs(2 * t - 1) ** 5) ** 0.5 if 0 < i < n else 0.0
        w0 = half * (1 + 0.20 * math.sin(s * 3.1 + seed + k) + 0.10 * math.sin(s * 7.0 + seed * 2)) * end + 0.02
        w1 = half * (1 + 0.24 * math.sin(s * 2.7 + seed * 1.7 + 2 + k) + 0.10 * math.sin(s * 6.1 + seed)) * end + 0.02
        h = thick * (0.35 + 0.65 * end)
        d0, d1 = (hang * end * (0.55 + 0.6 * max(0.0, math.sin(s * 4.0 + seed + q))) for q in (0.0, 2.2))
        up = Vector((0, 0, 1))
        rows.append([(p - side * w0 - up * d0, -side - up * 0.2, SNOW_LOW), (p - side * w0 + up * h * 0.35, -side + up * 0.4, "#e6f0fb"), (p - side * w0 * 0.62 + up * h * 0.9, up - side * 0.35, SNOW),
                     (p + side * w1 * 0.62 + up * h * 0.9, up + side * 0.35, SNOW), (p + side * w1 + up * h * 0.35, side + up * 0.4, "#e6f0fb"), (p + side * w1 - up * d1, side - up * 0.2, SNOW_LOW)])
    for a, b in zip(rows, rows[1:]):
        for k in range(5):
            q = [a[k], a[k + 1], b[k + 1], b[k]]
            c.face([v[0] for v in q], [v[2] for v in q], [v[1] for v in q])


def _along(pts, long, s):
    s = min(max(s, 0.0), sum(long))
    for k, q in enumerate(long):
        if s <= q or k == len(long) - 1:
            return pts[k] + (pts[k + 1] - pts[k]) * (s / q)
        s -= q


def hull(c, w, d, h, low, high, holes=None, deep=0.5, inside=("#8a6a55", "#5d4640"), sides=None):
    """Four walls; holes = {side: [(outline, depth or None, colour of the back or None)]}: niches behind which something can stand."""
    for turn, half, long in ((FRONT, d / 2, w), (BACK, d / 2, w), (RIGHT, w / 2, d), (LEFT, w / 2, d)):
        c.at(turn=(0, 0, turn))
        some = (holes or {}).get(turn, [])
        one = (sides or {}).get(turn)
        q = [(-long / 2, 0.0), (long / 2, 0.0), (long / 2, h), (-long / 2, h)]
        if some:
            doors = [s for s in some if s[0][0][1] < 0.01]
            outline = [(-long / 2, 0.0)]
            for s in doors:  # a door is a notch in the lower edge
                outline += [s[0][0], *s[0][2:][::-1], s[0][1]]
            outline += q[1:]
            c.plate(outline, [s[0] for s in some if s not in doors], -half, one or mix(low, high, 0.6))
            for ring, much, back in some:
                far = -half + (much or deep)
                c.wall(ring, -half, far, inside, inside=True)
                c.face([(x, far, z) for x, z in ring], [mix(back or inside[1], "#fff0d0", 0.05 + 0.18 * (z - ring[0][1])) for x, z in ring], out=(0, -1, 0))
        else:
            c.face([(x, -half, z) for x, z in q], [one or low] * 2 + [one or high] * 2, out=(0, -1, 0))
    c.at()


def bricks(c, x0, x1, z0, z1, y, colors, wide=0.42, tall=0.17, some=1.0, seed=0.0):
    """Painted bricks on a wall; some = how many of them there are."""
    rows = max(1, round((z1 - z0) / tall))
    tall = (z1 - z0) / rows
    for r in range(rows):
        n = max(1, round((x1 - x0) / wide))
        step = (x1 - x0) / n
        for k in range(-1, n + 1):
            a, b = x0 + (k + 0.5 * (r % 2)) * step, x0 + (k + 1 + 0.5 * (r % 2)) * step
            a, b = max(a, x0) + 0.016, min(b, x1) - 0.016
            luck = abs(math.sin(k * 127.1 + r * 311.7 + seed * 7.7) * 4375.85)
            if b - a < 0.06 or luck - math.floor(luck) > some:
                continue
            z = z0 + r * tall
            c.face([(a, y, z + 0.014), (b, y, z + 0.014), (b, y, z + tall - 0.014), (a, y, z + tall - 0.014)], colors[int(luck * 3) % len(colors)], out=(0, -1, 0))


def awning(c, x, y, z0, z1, wide, out, count, one, two, flare=0.10):
    """A striped awning on a wall that looks to -Y; its lower edge is scalloped."""
    (col1, low1), (col2, low2) = one, two
    up = Vector((0, -(z0 - z1), out))
    for k in range(count):
        u0, u1 = k / count - 0.5, (k + 1) / count - 0.5
        a0, a1, b0, b1 = x + u0 * wide, x + u1 * wide, x + u0 * (wide + 2 * flare), x + u1 * (wide + 2 * flare)
        col, low = (col1, low1) if k % 2 == 0 else (col2, low2)
        ym, zm = y - out * 0.55, z0 + (z1 - z0) * 0.40  # a bit round
        m0, m1 = (a0 + b0) / 2, (a1 + b1) / 2
        n0, n1, n2 = Vector((0, -0.4, 1)), up.normalized(), Vector((0, -1, 0.35))
        c.face([(a0, y, z0), (a1, y, z0), (m1, ym, zm), (m0, ym, zm)], col, [n0, n0, n1, n1])
        c.face([(m0, ym, zm), (m1, ym, zm), (b1, y - out, z1), (b0, y - out, z1)], col, [n1, n1, n2, n2])
        e = (b1 - b0) / 2
        hang = [(b0, z1)] + [(b0 + e - e * math.cos(math.pi * i / 4), z1 - 0.10 - 0.14 * math.sin(math.pi * i / 4)) for i in range(5)] + [(b1, z1)]
        c.face([(px, y - out, pz) for px, pz in hang], [col] * 7 if k % 2 == 0 else mix(col, low, 0.3), out=(0, -1, 0))
        c.face([(px, y - out + 0.02, pz) for px, pz in hang], low, out=(0, 1, 0))
        c.face([(a0, y, z0 - 0.06), (a1, y, z0 - 0.06), (b1, y - out + 0.02, z1 - 0.05), (b0, y - out + 0.02, z1 - 0.05)], low, out=-up)
    for s in (-1, 1):
        c.face([(x + s * wide / 2, y, z0), (x + s * (wide / 2 + flare / 2), y - out * 0.55, z0 + (z1 - z0) * 0.4), (x + s * (wide / 2 + flare), y - out, z1), (x + s * (wide / 2 + flare), y - out, z1 - 0.10), (x + s * wide / 2, y, z1 - 0.10)], col1, out=(s, 0, 0))


def planks(c, x0, y0, x1, y1, z, colors, wide=0.42):
    """A floor of boards lying along Y."""
    n = max(1, round((x1 - x0) / wide))
    for k in range(n):
        a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
        c.face([(a, y0, z), (b, y0, z), (b, y1, z), (a, y1, z)], colors[k % len(colors)], out=(0, 0, 1))


def coral(c, at, size, color, seed=0.0, turn=0.0, flat=1.0, light=None, few=False):
    """A branching coral, lying in a plane turned round Z."""
    old = c.m
    c.m = old @ Matrix.Translation(at) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Diagonal((size, size * flat, size, 1))
    light = light or mix(color, "#ffffff", 0.3)

    def branch(p, lean, long, r):
        q = p + Vector((math.sin(lean) * long * 0.5, 0.05 * math.sin(seed + lean * 9), math.cos(lean) * long * 0.5))
        e = q + Vector((math.sin(lean * 0.6) * long * 0.5, 0.06 * math.cos(seed + lean * 7), math.cos(lean * 0.6) * long * 0.5))
        tip = [e] if few else [e, e + (e - q).normalized() * r * 0.7]
        c.tube([p, q, *tip], [r * 1.1, r, r * 0.6] if few else [r * 1.1, r, r * 1.05, r * 0.4], [color, mix(color, light, 0.5), light][:len(tip) + 1], 4, up=(0.3, 1, 0), caps=False)
        return q, e
    q, e = branch(Vector((0, 0, 0)), 0.05, 0.62, 0.085)
    for s, start, lean, long in ((-1, q, 0.95, 0.52), (1, q, 0.85, 0.60), (-1, e, 0.62, 0.42), (1, e, 0.50, 0.46)):
        a, b = branch(start - Vector((0, 0, 0.05)), s * lean + 0.12 * math.sin(seed + long * 9), long, 0.066)
        branch(a, s * lean * 0.1 + s * 0.12 * math.sin(seed * 3 + long), long * 0.62, 0.055)
    branch(e, 0.05 * math.sin(seed), 0.40, 0.06)
    c.m = old


# --- the aquarium ---

BOWL = [(1.80, 0.0), (2.16, 0.28), (2.40, 0.75), (2.51, 1.35), (2.50, 1.95), (2.36, 2.60), (2.14, 3.05), (1.98, 3.32), (1.94, 3.60)]


def bowl(z):
    """The radius of the bowl at a height and how much it leans outwards there."""
    zs, rs = [q[1] for q in BOWL], [q[0] for q in BOWL]
    e = 0.12
    r = float(np.interp(z, zs, rs))
    r = (r * 2 + float(np.interp(z - e, zs, rs)) + float(np.interp(z + e, zs, rs))) / 4 if e < z < zs[-1] - e else r
    return r, math.atan2(float(np.interp(z + e, zs, rs)) - float(np.interp(z - e, zs, rs)), min(z + e, zs[-1]) - max(z - e, 0))


def fish(c, body, face, fin):
    """A chubby fish of about 1 m looking to +X, its side to -Y."""
    n = 9
    c.ball((0, 0, 0), (0.42, 0.24, 0.30), lambda i, k: face if math.cos(TAU * (k + 0.5) / n) > 0.55 else mix(body, "#ffffff", 0.05 * i - 0.05), n, 5, "shine")
    for q, tint in (([(-0.34, 0.02), (-0.46, -0.10), (-0.70, -0.26), (-0.62, -0.02), (-0.72, 0.26), (-0.48, 0.12)], fin), ([(-0.22, 0.22), (0.14, 0.24), (0.06, 0.40), (-0.12, 0.46), (-0.26, 0.38)], fin),
                    ([(-0.16, -0.24), (0.06, -0.27), (-0.04, -0.43), (-0.20, -0.40)], fin)):
        c.block(q, -0.09, 0.0, tint, back=False)
    c.block([(-0.02, -0.02), (-0.20, 0.07), (-0.24, -0.06), (-0.16, -0.15)], -0.29, -0.2, fin, back=False)
    c.ball((0.24, -0.19, 0.06), (0.085, 0.05, 0.095), "#ffffff", 7, 3, "shine")
    c.ball((0.262, -0.225, 0.06), (0.05, 0.035, 0.062), "#1f2433", 6, 3, "shine")


def t_aquarium():
    parts = Parts("t_aquarium")
    w, d, h = 5.7, 5.1, 2.75
    blue, deep, pale = "#3f83c4", "#2c639c", "#74aee2"
    white, wave = "#e9f6fc", "#a6dcf0"
    c = Clay(sun)
    dx = -0.45
    door = arch(dx - 0.58, 0.0, dx + 0.58, 2.0, 8)
    hull(c, w, d, h, "#d3ecf7", white, {FRONT: [(door, 1.5, "#2d5c8c")]}, inside=("#8fc3e4", "#3a6da3"), sides={FRONT: white})
    for turn, half, long in ((FRONT, d / 2, w), (BACK, d / 2, w), (RIGHT, w / 2, d), (LEFT, w / 2, d)):
        c.at(turn=(0, 0, turn))
        spans = [(-long / 2, long / 2)] if turn != FRONT else [(-long / 2, dx - 0.72), (dx + 0.72, long / 2)]
        for x0, x1 in spans:
            c.box(((x0 + x1) / 2, -half - 0.03, 0.17), (x1 - x0, 0.16, 0.34), blue, 0.04, pale, skip=("+y", "-z"))
            n = max(4, round((x1 - x0) / 0.35))
            for tone, base, y in ((wave, 0.80, 0.006), ("#6fbfe2", 0.52, 0.011))[:2 if turn in (FRONT, RIGHT) else 1]:  # waves painted on the wall
                top = [(x0 + (x1 - x0) * i / n, base + 0.13 * math.sin((x0 + (x1 - x0) * i / n) * 2.1 + base * 5)) for i in range(n + 1)]
                for a, b in zip(top, top[1:]):
                    c.face([(a[0], -half - y, 0.3), (b[0], -half - y, 0.3), (b[0], -half - y, b[1]), (a[0], -half - y, a[1])], tone, out=(0, -1, 0))
        rooms = {FRONT: ((-2.02, 1.42), (1.42, 1.32)), RIGHT: ((-1.18, 1.42), (1.18, 1.42)), LEFT: ((-1.18, 1.42), (1.18, 1.42)), BACK: ((0.0, 1.42),)}[turn]
        for x, z in rooms:
            r = 0.42
            q = disc(x, z, r, 12)
            pane(c, q, -half - 0.012, "#4c9ccb", "#aee2f6")
            for s, e in ((-0.14, 0.05), (0.02, 0.025)):
                c.face([(x + s - 0.12, -half - 0.018, z - 0.24), (x + s - 0.12 + e, -half - 0.018, z - 0.24), (x + s + 0.16 + e, -half - 0.018, z + 0.26), (x + s + 0.16, -half - 0.018, z + 0.26)], "#c3ecfa", out=(0, -1, 0), kind="lit")
            ring_frame(c, q, -half, 0.13, 0.11, "#98abc2", "#cfdbe8")
        for x0, x1 in ((-long / 2 + 0.2, -0.45), (0.45, long / 2 - 0.2)) if turn != BACK else ():
            bunting(c, (x0, -half - 0.10, h - 0.12), (x1, -half - 0.10, h - 0.12), 0.26, PARTY[:3], 5, 0.22)
    c.at()
    ring_frame(c, arch(dx - 0.58, 0.2, dx + 0.58, 2.0, 8), -d / 2, 0.20, 0.18, "#f6bd3a", "#ffda72", 1)
    for s in (-1, 1):  # the feet of the frame
        c.box((dx + s * 0.68, -d / 2 - 0.09, 0.05), (0.24, 0.24, 0.10), GOLD_DARK, 0.02)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (w / 2 + 0.02), sy * (d / 2 + 0.02)
            c.at((x, y, 0))
            c.lathe([(0.24, 0.0), (0.24, h)], "#3f93d2", 12, caps=False)
            c.lathe([(0.24, h - 0.24), (0.32, h - 0.18), (0.32, h)], "#dfe9f2", 10, caps=False)
            for k in range(9):  # bubbles and stars painted on the columns
                a, z = 2.4 * k + sx, 0.80 + 0.19 * k
                q = Vector((math.cos(a), math.sin(a), 0)) * 0.246
                t = Vector((-math.sin(a), math.cos(a), 0)) * 0.05
                u = Vector((0, 0, 0.05 + 0.03 * (k % 2)))
                c.face([q + Vector((0, 0, z)) - u, q + Vector((0, 0, z)) + t, q + Vector((0, 0, z)) + u, q + Vector((0, 0, z)) - t], ("#ffe27a", "#d8f3ff", "#9fe3c0")[k % 3], out=q)
            px, py = sx * 0.20, sy * 0.22
            c.at((x + px, y + py, 0)).lathe([(0.38, 0.0), (0.38, 0.40), (0.34, 0.45), (0.26, 0.45), (0.0, 0.40)], ["#a9b1bf", "#cfd6e0", "#d9dfe8", "#6d6a72"], 11, caps=False)
            color = "#f0a92f" if sx > 0 and sy < 0 else "#ef6f8e"
            c.at()
            coral(c, (x + px, y + py, 0.36), 0.98, color, sx + 2 * sy, 0.5 if sx * sy < 0 else -0.5, few=sy > 0 or sx < 0)
    parts.add(c, 0.0)
    # the roof: a thick blue rim round a wooden floor, the foot of the bowl
    c = Clay(sun)
    rw, rd, z = w + 0.62, d + 0.62, h
    lay(c, rounded(rw - 0.2, rd - 0.2, 0.12, 2), z, z + 0.16, deep, 0.0, top=False)
    lay(c, rounded(rw, rd, 0.16, 2), z + 0.14, z + 0.62, blue, 0.07, pale, hole=rounded(rw - 0.75, rd - 0.75, 0.08, 2))
    floor = z + 0.46
    planks(c, -rw / 2 + 0.36, -rd / 2 + 0.36, rw / 2 - 0.36, rd / 2 - 0.36, floor, ("#d9a266", "#cf9558", "#e0ad74"))
    c.lathe([(2.26, floor), (2.26, floor + 0.12), (2.12, floor + 0.18), (2.12, floor + 0.36), (2.02, floor + 0.44), (1.6, floor + 0.44)], [deep, pale, blue, pale, blue], 26, caps=False)
    top, x, y = z + 0.62, rw / 2 - 0.19, rd / 2 - 0.19
    drift(c, [(-x, 0.4, top), (-x, -y, top), (-0.9, -y, top)], 0.27, 0.15, 0.5)
    drift(c, [(0.5, -y, top), (2.3, -y, top)], 0.27, 0.14, 2.0)
    drift(c, [(x, -0.2, top), (x, y, top), (0.9, y, top)], 0.27, 0.15, 3.1)
    drift(c, [(-2.6, y, top), (-0.8, y, top)], 0.26, 0.14, 4.4)
    parts.add(c, h)
    # the bowl
    c = Clay(sun)
    z0 = floor + 0.40
    line = 2.98  # how high the water is

    def tone(z):
        t = z / line
        return mix("#2b9fce", "#58c3e6", t / 0.6) if t < 0.6 else mix("#58c3e6", "#8fdcf2", (t - 0.6) / 0.4)
    zs = [0.62, 1.1, 1.7, 2.35, line]  # below it is sand
    n = 32

    def point(a, z, out=0.0):
        """a = 0 is the front, it grows to the right."""
        r, lean = bowl(z)
        m = Vector((math.sin(a) * math.cos(lean), -math.cos(a) * math.cos(lean), -math.sin(lean)))
        return Vector((math.sin(a) * r, -math.cos(a) * r, z0 + z)) + m * out, m

    def patch(a0, a1, low, high, out, colors, na=2, nz=4, kind="shine"):
        """A piece of the skin of the bowl; low, high = heights or functions of the angle."""
        lo, hi = (q if callable(q) else (lambda a, q=q: q) for q in (low, high))
        for i in range(na):
            for k in range(nz):
                q = [(a0 + (a1 - a0) * u / na, v / nz) for u, v in ((i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1))]
                pts = [point(a, lo(a) + (hi(a) - lo(a)) * v, out) for a, v in q]
                c.face([p for p, _ in pts], [mix(colors[0], colors[1], v) for _, v in q], [m for _, m in pts], kind=kind)
    for low, high in zip(zs, zs[1:]):
        patch(0, TAU, low, high, 0.0, (tone(low), tone(high)), n, 1)
    patch(0, TAU, line, 3.60, 0.0, ("#b5e6f5", "#dcf5fc"), n, 2)

    def shore(a):
        return 0.86 + 0.08 * math.sin(3 * a + 1) + 0.05 * math.sin(7 * a)
    patch(0, TAU, 0.0, shore, 0.03, ("#c9a873", "#ecd3a0"), n, 3, "soft")
    patch(0, TAU, lambda a: shore(a) - 0.01, lambda a: shore(a) + 0.045, 0.036, ("#f8e6bd", "#f8e6bd"), n, 1, "soft")
    patch(0, TAU, lambda a: line - 0.10 + 0.035 * math.sin(6 * a), lambda a: line - 0.02 + 0.045 * math.sin(6 * a + 0.5), 0.014, ("#e2f8fe", "#f2fcff"), n, 1)
    for a, wide, low, high in ((-0.60, 0.17, 1.25, 2.72), (-0.34, 0.06, 1.55, 2.66), (1.72, 0.10, 1.2, 2.6), (2.5, 0.15, 1.3, 2.7), (-2.2, 0.12, 1.3, 2.7)):  # light on the glass
        patch(a - wide, a + wide, low, high, 0.012, ("#7fd2ec", "#d2f3fc"), 2, 4)

    def on(a, z, size, out=0.02, flat=0.5, flip=1, roll=0.0):
        p, m = point(a, z, out)
        c.at(tuple(p), (-math.asin(max(-1, min(1, m.z))), 0, a), (size * flip, size * flat, size))
        if roll:
            c.m = c.m @ Matrix.Rotation(roll, 4, "Y")

    def weed(a, long, color, seed, r=0.075):
        """A blade of sea grass on the skin of the bowl."""
        n_ = 5
        pts = [point(a + 0.045 * math.sin(k * 1.35 + seed) * (k > 0) + 0.012 * k, 0.62 + long * k / n_, 0.035)[0] for k in range(n_ + 1)]
        c.at().tube(pts, [r * 0.8, r, r * 1.05, r, r * 0.75, 0.008], [mix(color, "#c6ef8a", 0.07 * k) for k in range(n_)], 4, caps=False)

    def bush(a, long, color):
        """A plant with small leaves."""
        for lean, much in ((0.0, 1.0), (-0.09, 0.72), (0.10, 0.66)):
            pts = [point(a + lean * t * (1.6 - 0.6 * t), 0.66 + long * much * t, 0.03)[0] for t in (0, 0.33, 0.66, 1.0)]
            c.at().tube(pts, [0.045, 0.04, 0.035, 0.015], color, 3, caps=False)
            for k in range(1, 6):
                t = k / 5.5
                for s in (-1, 1):
                    on(a + lean * t * (1.6 - 0.6 * t) + s * 0.04, 0.66 + long * much * t + 0.05, 1.0, 0.03, 0.6, 1, s * 0.75)
                    leaf = mix(color, "#bff0a0", 0.12 + 0.06 * k)
                    c.face([(0, 0, -0.12), (0.07, -0.05, 0.0), (0, -0.04, 0.14), (-0.07, -0.05, 0.0)], [leaf, mix(leaf, "#ffffff", 0.2), leaf, mix(leaf, "#1a5a4a", 0.25)], out=(0, -1, 0))
    for a in (-0.16, 2.95):  # the same garden in front and behind
        for k, (q, long) in enumerate(((-0.12, 1.15), (-0.03, 1.75), (0.07, 1.4), (0.15, 0.95))[:4 if a < 1 else 3]):
            weed(a + q, long, ("#2f9a63", "#3fae6b", "#37a55f", "#5cc07c")[k], k * 1.3 + a)
        on(a + 0.32, 0.60, 1.0, 0.05, 0.7)
        if a < 1:
            coral(c, (0, 0, 0), 1.12, "#f0708c", a)
        bush(a + 1.55, 1.45, "#2c9270")
        on(a + 1.24, 0.58, 0.85, 0.05, 0.8)
        for k in range(7 if a < 1 else 4):  # the violet one: many fingers
            lean = (k - (3 if a < 1 else 2)) * 0.36
            c.tube([(0, 0, 0), (0.42 * math.sin(lean), -0.04, 0.42 * math.cos(lean)), (0.72 * math.sin(lean * 0.9), 0.02 * (k % 2), 0.72 * math.cos(lean * 0.9)), (0.78 * math.sin(lean * 0.9), 0, 0.78 * math.cos(lean * 0.9))], [0.08, 0.10, 0.10, 0.03],
                   ["#9a5fd0", "#ab72de", "#c79af0"], 4, up=(0, 1, 0), caps=False)
        for q, z, r in ((0.60, 0.70, 0.17), (0.92, 0.55, 0.23), (1.62, 0.60, 0.15), (0.10, 0.48, 0.13)):
            on(a + q, z, r, 0.0, 0.55)
            c.ball((0, 0, 0), (1.15, 1, 0.72), ("#8f9fb2", "#7489a3")[int(r * 100) % 2], 7, 3)
    for a, z, s, flip, k in ((0.16, 2.02, 1.02, 1, 0), (1.08, 2.04, 1.10, -1, 1), (0.62, 1.52, 1.06, -1, 2), (3.0, 1.95, 1.05, -1, 0), (-1.45, 1.75, 1.05, -1, 1)):
        body, face, fin = (("#f0647a", "#ffd9a0", "#e04a62"), ("#3f6fd8", "#8fb8f6", "#2f55b4"), ("#ffb92e", "#ffe08a", "#f0952a"))[k]
        on(a, z, s, 0.0, 0.75, flip)
        fish(c, body, face, fin)
    for k in range(14):  # bubbles
        a, z = k * 2.39996, 1.45 + 1.25 * ((k * 0.618) % 1.0)
        on(a, z, 1.0, 0.012, 1.0)
        r = 0.045 + 0.03 * (k % 3) / 2
        c.face([(r * math.cos(TAU * i / 8), 0, r * math.sin(TAU * i / 8)) for i in range(8)], "#e6faff", out=(0, -1, 0), kind="shine")
        c.face([(0.62 * r * math.cos(TAU * i / 6) + 0.1 * r, -0.004, 0.62 * r * math.sin(TAU * i / 6) - 0.1 * r) for i in range(6)], tone(z), out=(0, -1, 0), kind="shine")
    c.at()
    parts.add(c, z0)
    # the rim, open at the top: one sees the water
    c = Clay(sun)
    zr, zw = z0 + 3.62, z0 + 3.08
    ring = [(2.07 * math.cos(TAU * k / 28), 2.07 * math.sin(TAU * k / 28), zr) for k in range(28)]
    c.tube(ring, 0.18, "#c4eaf8", 6, closed=True, kind="shine")
    for k in range(28):
        a, b = TAU * k / 28, TAU * (k + 1) / 28
        u, v = Vector((math.cos(a), math.sin(a), 0)), Vector((math.cos(b), math.sin(b), 0))
        z1 = Vector((0, 0, 1))
        c.face([u * 1.94 + z1 * zr, v * 1.94 + z1 * zr, v * 2.05 + z1 * zw, u * 2.05 + z1 * zw], ["#dff5fc", "#dff5fc", "#9bdcf0", "#9bdcf0"], [-u, -v, -v, -u], kind="shine")
        c.face([u * 2.07 + z1 * zw, v * 2.07 + z1 * zw, v * 1.0 + z1 * (zw + 0.02), u * 1.0 + z1 * (zw + 0.02)], ["#7fd3ec", "#7fd3ec", "#52b9de", "#52b9de"], [(0, 0, 1)] * 4, kind="shine")
        c.face([v * 1.0 + z1 * (zw + 0.02), u * 1.0 + z1 * (zw + 0.02), z1 * (zw + 0.02)], "#52b9de", [(0, 0, 1)] * 3, kind="shine")
    for x, y, long, turn in ((-0.5, -0.5, 1.1, 0.1), (0.5, 0.2, 1.2, -0.2), (-0.4, 0.8, 0.9, 0.2), (0.7, -0.9, 0.7, 0.3), (0.3, 1.2, 0.6, -0.1), (-1.1, 0.2, 0.6, 0.4)):
        q = [(-long / 2 + long * i / 5, 0.07 * math.sin(i * 1.7)) for i in range(6)]
        for i in range(5):
            (xa, ya), (xb, yb) = q[i], q[i + 1]
            e0, e1 = 0.035 * (i > 0), 0.035 * (i < 4)
            ca, sa = math.cos(turn), math.sin(turn)
            c.face([(x + u * ca - v * sa, y + u * sa + v * ca, zw + 0.03) for u, v in ((xa, ya - e0), (xb, yb - e1), (xb, yb + e1), (xa, ya + e0))], "#d5f5fd", out=(0, 0, 1), kind="shine")
    for a0, a1, seed in ((-2.75, -1.75, 0.3), (0.55, 1.45, 1.9), (2.05, 2.75, 3.0)):
        drift(c, [(2.07 * math.cos(a0 + (a1 - a0) * k / 8), 2.07 * math.sin(a0 + (a1 - a0) * k / 8), zr + 0.10) for k in range(9)], 0.24, 0.17, seed, 0.2, 0.17)
    parts.add(c, zw)


# --- the pizza house ---

def pastry(c, x, y, z, r, k):
    """A bun, a twisted roll or a cup cake."""
    if k % 3 == 0:
        c.ball((x, y, z + r * 0.35), (r, r * 0.8, r * 0.55), "#d98f45", 7, 4)
        c.ball((x, y - r * 0.2, z + r * 0.75), (r * 0.55, r * 0.45, r * 0.28), "#f2bd72", 6, 3)
    elif k % 3 == 1:
        c.tube([(x + r * 0.62 * math.cos(t), y - 0.02, z + r * 0.72 + r * 0.5 * math.sin(t)) for t in [TAU * i / 6 for i in range(6)]], r * 0.30, "#e0a052", 4, closed=True, up=(0, 1, 0))
    else:
        c.ball((x, y, z + r * 0.45), (r * 0.8, r * 0.7, r * 0.5), "#c9653f", 6, 3)
        c.ball((x, y, z + r * 0.95), (r * 0.6, r * 0.55, r * 0.4), "#ffe3c4", 6, 3)


def t_pizza():
    parts = Parts("t_pizza")
    w, d, h = 5.9, 5.2, 2.95
    wall, light, stone, deep, pale = "#f3cb6e", "#f9da8c", "#c96b4d", "#a84e38", "#e08c6c"
    c = Clay(sun)
    ox = -0.15
    oven = arch(ox - 0.62, 0.42, ox + 0.62, 1.66, 8)
    left = arch(-2.52, 0.98, -1.42, 1.98, 8)
    right = arch(1.42, 0.72, 2.30, 2.02, 7)
    side = [arch(-1.92, 0.86, -0.72, 2.22, 7), arch(0.62, 0.86, 1.82, 2.22, 7)]
    niche = ("#c79d6c", "#5d4338")
    hull(c, w, d, h, wall, light, {FRONT: [(oven, 0.8, "#3c2723"), (left, 0.5, None), (right, 0.5, None)], RIGHT: [(q, 0.5, None) for q in side]}, inside=niche, sides={RIGHT: "#f6c868"})
    clay = ("#d57a59", "#bf6045", "#e08a68", "#c96b4d")
    for turn, half, long in ((FRONT, d / 2, w), (BACK, d / 2, w), (RIGHT, w / 2, d), (LEFT, w / 2, d)):
        c.at(turn=(0, 0, turn))
        spans = [(-long / 2 - 0.06, long / 2 + 0.06)] if turn != FRONT else [(-long / 2 - 0.06, ox - 0.85), (ox + 0.85, long / 2 + 0.06)]
        if turn == LEFT:
            spans = [(-long / 2 - 0.06, -0.62), (0.62, long / 2 + 0.06)]
        for x0, x1 in spans:
            c.box(((x0 + x1) / 2, -half + 0.0, 0.29), (x1 - x0, 0.20, 0.58), deep, 0.04, pale, skip=("+y", "-z"))
            bricks(c, x0 + 0.03, x1 - 0.03, 0.03, 0.54, -half - 0.105, clay, 0.44, 0.17)
        bricks(c, -long / 2 + 0.1, long / 2 - 0.1, 0.62, h - 0.1, -half - 0.006, ("#e5b354", "#ffe3a0"), 0.42, 0.2, 0.0 if turn == FRONT else 0.10, turn)
        for x0, x1 in (((-2.8, -1.35), (0.95, 2.8)) if turn == FRONT else ((-long / 2 + 0.15, -0.05), (0.05, long / 2 - 0.15)) if turn in (RIGHT, LEFT) else ()):
            bunting(c, (x0, -half - 0.10, h - 0.10), (x1, -half - 0.10, h - 0.10), 0.22, PARTY, 6, 0.21)
    for x, z in ((-2.75, 2.35), (2.62, 1.2), (2.55, 2.2), (-1.2, 0.8), (1.1, 0.9), (-2.72, 0.85)):
        c.at()
        bricks(c, x - 0.2, x + 0.2, z - 0.15, z + 0.15, -d / 2 - 0.006, ("#e5b354", "#eec063"), 0.3, 0.15, 0.6, x)
    c.at()
    y = -d / 2
    # the oven: an arch of stones, embers, a fire
    big = arch(ox - 0.62 - 0.24, 0.0, ox + 0.62 + 0.24, 1.90, 8)
    n = len(big)
    c.box((ox, y - 0.06, 0.21), (1.7, 0.34, 0.42), stone, 0.04, pale, skip=("+y", "-z"))
    bricks(c, ox - 0.80, ox + 0.80, 0.03, 0.38, y - 0.235, clay, 0.42, 0.175)
    c.box((ox, y - 0.10, 0.47), (1.42, 0.40, 0.12), "#8f7f7c", 0.03, "#b3a5a0", skip=("+y",))
    small = arch(ox - 0.60, 0.50, ox + 0.60, 1.64, 8)
    stones = [((small[1][0], 0.50), (small[1][0], 0.80), (big[1][0], 0.50), (big[1][0], 0.80)), ((small[1][0], 0.80), small[2], (big[1][0], 0.80), big[2])]
    stones += [(small[i], small[i + 1], big[i], big[i + 1]) for i in range(2, n - 1)]
    stones += [((small[0][0], 0.80), small[-1], (big[0][0], 0.80), big[-1]), ((small[0][0], 0.50), (small[0][0], 0.80), (big[0][0], 0.50), (big[0][0], 0.80))]
    for i, (a, b, p, q) in enumerate(stones):
        ring = [Vector(v) for v in (a, b, q, p)]
        mid = sum(ring, Vector((0, 0))) / 4
        c.block([tuple(mid + (v - mid) * 0.94) for v in ring], y - 0.20, y + 0.05, clay[(i * 3) % 4], stone, back=False, bevel=0.035, edge=pale)
    for k, (x, r) in enumerate(((-0.28, 0.10), (0.05, 0.11), (0.32, 0.10))):
        c.stick((ox + x - 0.16, y + 0.35 + 0.05 * k, 0.55), (ox + x + 0.18, y + 0.28, 0.60), r, "#5b3626", 6)
    for x, yy, r, tall, col in ((-0.20, 0.42, 0.20, 0.62, "#ff7a22"), (0.08, 0.46, 0.25, 0.80, "#ff8a22"), (0.33, 0.40, 0.17, 0.52, "#ff7a22"), (-0.08, 0.30, 0.14, 0.42, "#ffd23c"), (0.16, 0.28, 0.14, 0.46, "#ffdf5a")):
        c.at((ox + x, y + yy, 0.50)).lathe([(r * 0.6, 0.0), (r, tall * 0.25), (r * 0.72, tall * 0.55), (0.0, tall)], col, 7, caps=False, sharp=90, kind="glow")
    c.at()
    # what lies in the windows
    for x0, x1, z, count, r in ((-2.42, -1.52, 0.98, 2, 0.20), (1.50, 2.22, 0.72, 1, 0.24), (1.50, 2.22, 1.28, 2, 0.14)):
        if z > 1:
            c.box(((x0 + x1) / 2, y + 0.26, z - 0.03), (x1 - x0 + 0.14, 0.44, 0.05), "#8fb3a8", 0.0, skip=("+y", "+x", "-x"))
        for k in range(count):
            pastry(c, x0 + (x1 - x0) * (k + 0.5) / count, y + 0.22, z, r, k + int(z * 3))
    for ring in side:
        x0, x1, z0 = ring[0][0], ring[1][0], ring[0][1]
        c.at(turn=(0, 0, RIGHT))
        c.box(((x0 + x1) / 2, -w / 2 + 0.26, z0 + 0.62), (x1 - x0, 0.44, 0.05), "#8fb3a8", 0.0, skip=("+y", "+x", "-x"))
        c.box(((x0 + x1) / 2 + 0.1, -w / 2 + 0.20, z0 + 0.03), (0.86, 0.36, 0.05), "#5fa8c4", 0.0, skip=("-z",))
        for k in range(2):
            pastry(c, x0 + 0.34 + 0.54 * k, -w / 2 + 0.22, z0 + 0.05, 0.19, k + (x0 > 0))
            pastry(c, x0 + 0.32 + 0.56 * k, -w / 2 + 0.24, z0 + 0.65, 0.17, k + 1 + (x0 > 0))
    for turn, half, rings in ((FRONT, d / 2, (left, right)), (RIGHT, w / 2, side)):
        c.at(turn=(0, 0, turn))
        for q in rings:
            ring_frame(c, q, -half, 0.09, 0.06, "#dba94e", "#f7d07c", 1)
            c.box(((q[0][0] + q[1][0]) / 2, -half - 0.08, q[0][1] - 0.06), (q[1][0] - q[0][0] + 0.30, 0.24, 0.13), "#f3e2bd", 0.03, "#fff5dc", skip=("+y",))
    # a door for the guests on the left side, windows at the back
    c.at(turn=(0, 0, LEFT))
    door = arch(-0.46, 0.06, 0.46, 1.96, 7)
    c.plate(door, (), -w / 2 - 0.02, "#4aa06a")
    ring_frame(c, arch(-0.46, 0.15, 0.46, 1.96, 7), -w / 2, 0.15, 0.13, stone, pale, 1)
    q = arch(-0.26, 1.10, 0.26, 1.76, 6)
    pane(c, q, -w / 2 - 0.035)
    ring_frame(c, q, -w / 2 - 0.02, 0.05, 0.04, "#77c493", "#a5e0b6")
    c.ball((0.33, -w / 2 - 0.07, 0.95), 0.06, GOLD_LIGHT, 6, 4)
    c.box((0, -w / 2 - 0.20, 0.05), (1.2, 0.44, 0.10), "#d9cdbd", 0.03, skip=("-z",))
    c.at(turn=(0, 0, BACK))
    for x in (-1.6, 1.6):
        q = arch(x - 0.5, 0.95, x + 0.5, 2.15, 7)
        pane(c, q, -d / 2 - 0.012)
        ring_frame(c, q, -d / 2, 0.09, 0.07, "#dba94e", "#f7d07c", 1)
        c.box((x, -d / 2 - 0.08, 0.89), (1.3, 0.22, 0.13), "#f3e2bd", 0.03, "#fff5dc", skip=("+y",))
    c.at()
    red, white = ("#d9403c", "#a82c30"), ("#fff6e6", "#dccbb4")
    awning(c, -1.97, y, 2.32, 1.92, 1.16, 0.40, 7, red, white, 0.05)
    awning(c, ox, y, 2.80, 2.22, 1.72, 0.58, 7, red, white, 0.10)
    parts.add(c, 0.0)
    # the roof
    c = Clay(sun)
    rw, rd, z = w + 0.42, d + 0.42, h
    lay(c, rounded(rw, rd, 0.12, 2), z, z + 0.42, "#c65f43", 0.06, "#e48b6b", hole=rounded(rw - 0.7, rd - 0.7, 0.08, 2))
    lay(c, rounded(rw - 0.16, rd - 0.16, 0.08, 2), z - 0.10, z + 0.02, deep, 0.0, top=False)
    floor = z + 0.28
    planks(c, -rw / 2 + 0.34, -rd / 2 + 0.34, rw / 2 - 0.34, rd / 2 - 0.34, floor, ("#d58f68", "#c98159", "#dc9a74"), 0.5)
    c.box((0, 0.05, floor + 0.14), (3.7, 3.7, 0.28), "#dfb271", 0.05, "#f2cd92", skip=("-z",))
    top, x, yy = z + 0.42, rw / 2 - 0.17, rd / 2 - 0.17
    drift(c, [(-x, 0.7, top), (-x, -yy, top), (-1.3, -yy, top)], 0.26, 0.15, 1.0)
    drift(c, [(0.8, -yy, top), (2.7, -yy, top)], 0.26, 0.14, 2.6)
    drift(c, [(x, 0.9, top), (x, yy, top), (1.2, yy, top)], 0.27, 0.15, 0.2)
    drift(c, [(-2.7, yy, top), (-1.0, yy, top)], 0.26, 0.14, 3.3)
    parts.add(c, h - 0.10)
    # the giant pizza, leaning on a brick stand
    c = Clay(sun)
    lean, twist = 0.90, 0.16
    z = floor + 0.28
    r = 2.50
    middle = Vector((0.0, -0.12, z + (r + 0.30) * math.sin(lean) + 0.12))
    n_, u_ = Vector((0, -math.sin(lean), math.cos(lean))), Vector((0, math.cos(lean), math.sin(lean)))
    a, b = middle - n_ * 0.22 - u_ * 2.05, middle - n_ * 0.22 + u_ * 1.35
    c.at((0, 0, 0), (0, 0, math.pi / 2)).block([(a.y, z), (1.62, z), (1.62, b.z - 0.35), (b.y + 0.12, b.z), (a.y, a.z)], -1.25, 1.25, "#dba55f", "#cf9550", bevel=0.05, edge="#eec183")
    for s in (-1, 1):
        c.at((s * 1.25, 0, 0), (0, 0, s * math.pi / 2))
        for k in range(6):
            zz = z + 0.10 + 0.42 * k
            back = 1.5
            front_ = max(a.y, a.y + (zz + 0.3 - a.z) / math.tan(lean)) + 0.12 if zz + 0.3 > a.z else a.y + 0.1
            if back - front_ > 0.5:
                x0, x1 = (front_, back) if s > 0 else (-back, -front_)
                bricks(c, x0, x1, zz, zz + 0.42, -0.006, ("#e8b873", "#cd9049"), 0.5, 0.21, 0.35, k)
    c.at()
    c.m = Matrix.Translation(middle) @ Matrix.Rotation(twist, 4, "Z") @ Matrix.Rotation(lean, 4, "X")
    m = 38
    ring, thick = [], []
    for k in range(m):
        t = TAU * k / m
        part = (t * 9 / TAU) % 1.0
        ring.append(((r + 0.03 * math.sin(5 * t)) * math.cos(t), (r + 0.03 * math.sin(5 * t)) * math.sin(t), 0.02))
        thick.append(0.30 + 0.05 * math.sin(math.pi * part) + 0.02 * math.sin(3 * t))
    old = c.shade
    c.shade = lambda p, n, col: sun(p, n, mix(mix(col, "#bd6a22", 0.55 * (0.5 + 0.5 * math.sin(p.x * 3.3 + p.z * 2.1) * math.sin(p.z * 3.9 - p.x * 1.3)) + 0.12 * max(0.0, 0.5 - n.dot(n_))), "#ffd488", 0.30 * max(0.0, n.dot(n_)) ** 3))
    c.tube(ring, thick, "#e89f3c", 8, closed=True)
    c.shade = old
    for k in range(9):
        t = TAU * k / 9
        q = Vector((math.cos(t), math.sin(t), 0))
        c.tube([q * (r + 0.315 * math.cos(s)) + Vector((0, 0, 0.02 + 0.315 * math.sin(s))) for s in [math.pi * (-0.15 + 1.3 * i / 7) for i in range(8)]], 0.03, "#b86f28", 3, caps=False, up=(-math.sin(t), math.cos(t), 0))
        t += 0.35
        q = Vector((math.cos(t), math.sin(t), 0))
        c.ball(tuple(q * (r + 0.03) + Vector((0, 0, 0.29))), (0.30, 0.10, 0.085), "#fbd489", 7, 3, rot=(0, 0, t + math.pi / 2))
    c.lathe([(0.0, -0.20), (r, -0.20)], "#c98a42", 24, caps=False)
    c.face([(2.26 * (1 + 0.015 * math.sin(7 * t)) * math.cos(t), 2.26 * (1 + 0.015 * math.sin(7 * t)) * math.sin(t), 0.13) for t in [TAU * k / 30 for k in range(30)]], "#cf3f2c", out=(0, 0, 1))
    n = 40

    def cheese(i, k):
        t = TAU * (k % n) / n
        q = (0.0, 0.7, 1.35, 1.88, 1.99)[i] * (1 + (0.035 * math.sin(6 * t + 1) + 0.028 * math.sin(11 * t)) * (i > 2))
        bump = 0.5 + 0.5 * math.sin(3.1 * q * math.cos(t) + 2) * math.sin(3.7 * q * math.sin(t) + i)
        return Vector((q * math.cos(t), q * math.sin(t), (0.21 + 0.02 * bump) if i < 4 else 0.13)), mix(mix("#ffc93f", "#ffe98a", bump), "#eba53a", (0, 0, 0, 0.12, 0.65)[i])
    for i in range(4):
        for k in range(n):
            q = [cheese(i, k), cheese(i + 1, k), cheese(i + 1, k + 1), cheese(i, k + 1)]
            up = Vector((0, 0, 1))
            t = TAU * (k + 0.5) / n
            edge = Vector((math.cos(t), math.sin(t), 0.6))
            q = q[:3] if i == 0 else q
            c.face([v[0] for v in q], [v[1] for v in q], [up if (v[0].length < 1.85) else edge for v in q])
    for k in range(6):  # cut into slices
        t = TAU * k / 6 + 0.26
        q, s = Vector((math.cos(t), math.sin(t), 0)), Vector((-math.sin(t), math.cos(t), 0)) * 0.02
        up = Vector((0, 0, 0.236))
        c.face([q * 0.05 - s + up, q * 1.86 - s + up, q * 1.86 + s + up, q * 0.05 + s + up], "#dd9a35", out=(0, 0, 1))
    for k in range(14):  # spots of browned cheese
        t, q = k * 2.4, 0.35 + 1.4 * ((k * 0.618) % 1.0)
        x, yy, s = q * math.cos(t), q * math.sin(t), 0.06 + 0.03 * (k % 3)
        c.face([(x + s * 1.4 * math.cos(TAU * i / 7 + k), yy + s * math.sin(TAU * i / 7 + k), 0.238) for i in range(7)], ("#f2a944", "#fff3c0", "#e8963a")[k % 3], out=(0, 0, 1))
    base = Matrix(c.m)

    def put(x, yy, turn=0.0, z=0.225):
        c.m = base @ Matrix.Translation((x, yy, z)) @ Matrix.Rotation(turn, 4, "Z")
    for x, yy, s in ((-0.62, 1.28, 1.0), (0.62, 1.42, 1.05), (1.45, 0.62, 1.05), (1.36, -0.45, 1.05), (0.42, -1.36, 1.05), (-1.22, -0.98, 1.05), (-1.50, 0.28, 1.0), (0.06, 0.04, 0.80)):
        put(x, yy, x * 3)
        q = 0.36 * s
        c.lathe([(q, 0.0), (q, 0.045), (q - 0.05, 0.075), (0.0, 0.06)], ["#9f2b2a", "#b8362f", "#d4544a"], 12, caps=False)
        for k in range(5):
            t = 2.4 * k + x
            e = 0.11 + 0.032 * k
            c.face([(e * s * math.cos(t) + 0.034 * math.cos(TAU * i / 5), e * s * math.sin(t) + 0.034 * math.sin(TAU * i / 5), 0.076) for i in range(5)], "#f09a86", out=(0, 0, 1))
    shroom = [(-0.05, -0.17), (0.05, -0.17), (0.05, 0.0), (0.17, -0.03), (0.17, 0.05), (0.10, 0.14), (0.0, 0.17), (-0.10, 0.14), (-0.17, 0.05), (-0.17, -0.03), (-0.05, 0.0)]
    for x, yy, t in ((-0.72, 0.62, 0.5), (0.68, 0.52, -0.3), (-0.66, -0.12, 1.0), (-0.12, -0.62, -0.5), (0.72, 0.98, -1.1), (0.78, -0.86, 0.6)):
        put(x, yy, t)
        c.m = c.m @ Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Diagonal((1.25, 1, 1.25, 1)) @ Matrix.Rotation(math.pi, 4, "Y")
        c.block(shroom, 0.0, 0.06, "#c8a276", front=False, back=False)
        c.plate(shroom, (), 0.06, "#fff1dc", (0, 1, 0))
    for x, yy, t in ((-1.12, 0.86, 0.3), (-0.12, 0.82, 2.0), (1.12, 1.18, 0.9), (0.80, -0.02, 2.6), (-0.98, 0.34, 1.0), (-1.72, -0.40, 2.2), (-0.32, -1.52, 0.9), (1.10, -1.08, 0.2), (0.16, 1.02, -0.8)):
        put(x, yy, t)
        c.tube([(0.17 * math.cos(s), 0.17 * math.sin(s), 0.03) for s in (0.2, 1.1, 2.0, 2.9)], [0.03, 0.05, 0.05, 0.03], "#3f9a3a", 4)
    for x, yy, col in ((0.12, 1.70, "#5d8f34"), (1.72, 0.08, "#5d8f34"), (-0.72, -1.18, "#5a4636"), (-0.88, -1.52, "#5a4636"), (-1.75, 0.80, "#5d8f34"), (0.98, -1.50, "#5d8f34"), (-0.30, 0.42, "#c9542f")):
        put(x, yy)
        c.ball((0, 0, 0.0), (0.105, 0.09, 0.075), col, 7, 3)
        c.ball((0.01, 0, 0.055), (0.04, 0.035, 0.03), mix(col, "#d9f09a", 0.35), 5, 2)
    c.at()
    # snow on the crust, flags down to the roof
    path = [middle + Matrix.Rotation(twist, 3, "Z") @ (u_ * (r * math.sin(t)) + Vector((1, 0, 0)) * (r * math.cos(t)) + n_ * 0.12) + Vector((0, 0, 0.22)) for t in [0.48 + 0.62 * k / 8 for k in range(9)]]
    drift(c, path, 0.27, 0.17, 1.2, 0.2, 0.18)
    bunting(c, (1.75, 0.75, middle.z + 0.55), (2.75, 2.0, z + 0.25), 0.22, PARTY, 5, 0.22)
    bunting(c, (-1.75, 0.55, middle.z + 0.55), (-2.75, 2.0, z + 0.25), 0.22, PARTY, 5, 0.22)
    parts.add(c, z)


# --- the big wheel ---

def beam(c, a, b, wide, deep_, color, edge):
    """A straight bar with four sides in a plane with constant y."""
    a, b = Vector(a), Vector(b)
    way = b - a
    c.box(tuple((a + b) / 2), (wide, deep_, way.length), color, 0.04, edge, turn=(0, math.atan2(way.x, way.z), 0))


def railing(c, pts, z, tall, color, light, gap=0.45, r=0.045):
    """A railing along points (x, y)."""
    for a, b in zip(pts, pts[1:]):
        a, b = Vector((*a, 0)), Vector((*b, 0))
        n = max(1, round((b - a).length / gap))
        for k in range(n + 1):
            p = a + (b - a) * k / n
            thick = r * 1.5 if k in (0, n) else r
            c.stick((p.x, p.y, z), (p.x, p.y, z + tall), thick, color, 5, caps=False)
        c.stick((a.x, a.y, z + tall), (b.x, b.y, z + tall), r * 1.6, light, 6)
    for p in pts:
        c.ball((*p, z + tall), r * 2.1, light, 6, 4)


def cabin(c, color, dark, pale):
    """A cabin hanging from the origin."""
    n = 12

    def side(i, k):
        return color if k % 3 == 1 else ["#5b9fcb", "#5b9fcb", "#d3f1fc", "#d3f1fc"]
    c.lathe([(0.0, -1.42), (0.36, -1.40), (0.56, -1.22), (0.645, -0.98), (0.65, -0.88)], [dark, dark, color, color], n, caps=False, sharp=80)
    c.lathe([(0.675, -0.92), (0.675, -0.84)], pale, n, caps=False)
    c.lathe([(0.64, -0.86), (0.60, -0.40)], side, n, caps=False, kind="shine")
    c.lathe([(0.65, -0.44), (0.65, -0.36), (0.55, -0.21), (0.30, -0.10), (0.0, -0.07)], [pale, color, color, mix(color, pale, 0.5)], n, caps=False, sharp=80)
    c.stick((0, -0.34, -0.02), (0, 0.34, -0.02), 0.11, dark, 7)


def t_wheel():
    parts = Parts("t_wheel")
    w, d, h = 6.9, 5.4, 0.62
    y0 = 0.25  # the middle: the steps stand before the platform
    stone, pale, dark = "#c9b8a6", "#e2d5c6", "#a8968a"
    c = Clay(sun)
    c.box((0, y0, h / 2), (w, d, h), stone, 0.06, pale, skip=("-z",))
    c.box((0, y0, h - 0.06), (w + 0.12, d + 0.12, 0.16), "#d6c7b6", 0.05, pale)
    c.box((0, y0, 0.05), (w + 0.08, d + 0.08, 0.10), dark, 0.02, skip=("-z",))
    for turn, half, long, off in ((FRONT, d / 2 - y0, w, 0), (BACK, d / 2 + y0, w, 0), (RIGHT, w / 2, d, y0), (LEFT, w / 2, d, -y0)):
        c.at(turn=(0, 0, turn))
        n = 24
        for k in range(n):  # a golden wave
            x = [-long / 2 + 0.15 + (long - 0.3) * (k + q) / n for q in (0, 1)]
            if turn == FRONT and abs(sum(x) / 2) < 1.15:
                continue
            z = [0.31 + 0.065 * math.sin(v * 5.5) for v in x]
            c.face([(x[0] + off, -half - 0.006, z[0] - 0.045), (x[1] + off, -half - 0.006, z[1] - 0.045), (x[1] + off, -half - 0.006, z[1] + 0.045), (x[0] + off, -half - 0.006, z[0] + 0.045)], "#f2bd3f", out=(0, -1, 0))
    c.at()
    front = y0 - d / 2
    for k in range(3):
        z = h - 0.14 - 0.16 * k
        c.box((0, front - 0.12 - 0.22 * k, z / 2), (1.7, 0.26, z), ("#d9ccbd", "#cbbcab")[k % 2], 0.03, pale, skip=("-z",))
    for s in (-1, 1):
        c.at((s * 0.98, 0, 0), (0, 0, math.pi / 2)).block([(front + 0.02, 0.0), (front - 0.86, 0.0), (front - 0.86, 0.22), (front - 0.72, 0.28), (front - 0.05, h + 0.10), (front + 0.02, h + 0.10)], -0.12, 0.12, stone, pale, bevel=0.03, edge=pale)
    c.at()
    c.snow((2.5, y0 + 2.2, h), (0.7, 0.35, 0.13), 0.7, 12)
    c.snow((-2.6, y0 - 2.1, h), (0.6, 0.32, 0.12), 2.0, 12)
    x, a, b = w / 2 - 0.14, front + 0.14, y0 + d / 2 - 0.14
    for s in (-1, 1):
        railing(c, [(s * 1.0, a), (s * x, a), (s * x, b)], h, 0.62, "#efb23a", "#ffd062", 0.5)
    railing(c, [(-x, b), (x, b)], h, 0.62, "#efb23a", "#ffd062", 0.62)
    for s, seed in ((-1, 0.4), (1, 2.2)):
        drift(c, [(s * x, b - 1.6, h + 0.68), (s * x, b, h + 0.68), (s * (x - 1.0), b, h + 0.68)], 0.10, 0.10, seed, 0.25, 0.06)
    parts.add(c, 0.0)
    # the legs
    c = Clay(sun)
    red, low, high = "#dc4a48", "#b73540", "#f5807a"
    zc, big = 5.42, 2.86
    for sy in (-1, 1):
        y = y0 + sy * 1.22
        for sx in (-1, 1):
            foot, top = Vector((sx * 1.62, y, h + 0.10)), Vector((sx * 0.16, y, zc - 0.12))
            beam(c, foot, top, 0.38, 0.30, red, high)
            c.box((foot.x + sx * 0.02, y, h + 0.12), (0.78, 0.62, 0.24), GOLD, 0.05, GOLD_LIGHT, skip=("-z",))
            for k in range(8):  # lamps
                p = foot + (top - foot) * (0.13 + 0.107 * k)
                c.ball((p.x, y + sy * 0.155, p.z), (0.08, 0.05, 0.08), "#ffe07a", 6, 3)
    parts.add(c, h)
    # the axle with its caps; the wheel hangs from it
    c = Clay(sun)
    c.stick((0, y0 - 1.4, zc), (0, y0 + 1.4, zc), 0.20, GOLD_DARK, 10)
    for sy in (-1, 1):
        c.at((0, y0 + sy * 1.22, zc), (math.pi / 2 if sy < 0 else -math.pi / 2, 0, 0))
        c.lathe([(0.52, -0.20), (0.58, -0.12), (0.58, 0.14), (0.50, 0.22), (0.34, 0.24)], [low, red, high, red], 18, caps=False)
        c.lathe([(0.34, 0.22), (0.32, 0.30), (0.20, 0.36), (0.0, 0.38)], [GOLD, GOLD_LIGHT, "#ffe894"], 14, caps=False)
        c.lathe([(0.0, -0.20), (0.52, -0.20)], low, 14, caps=False)
    c.at()
    last = parts.add(c, zc - 0.58)
    c = Clay(sun)
    gold, bright, brown = "#f2bd52", "#ffd87c", "#d99a34"

    def on(t, r, y):
        return Vector((r * math.sin(t), y0 + y, zc + r * math.cos(t)))
    for sy in (-1, 1):
        y = sy * 0.80
        for r, thick, n, around, col in ((big, 0.12, 32, 6, gold), (1.62, 0.07, 22, 4, bright)):
            c.tube([on(TAU * k / n, r, y) for k in range(n)], thick, col, around, closed=True, up=(0, 1, 0))
        for k in range(8):
            t = TAU * k / 8
            c.stick(on(t, 0.3, y), on(t, big, y), 0.065, bright if k % 2 else gold, 4, caps=False)
            c.ball(tuple(on(t, big, y + sy * 0.07)), (0.10, 0.10, 0.10), "#5aa9e6", 6, 4)
        c.at((0, y0 + y, zc), (math.pi / 2 if sy < 0 else -math.pi / 2, 0, 0)).lathe([(0.44, -0.08), (0.44, 0.06), (0.0, 0.08)], [brown, gold], 14, caps=False)
        c.lathe([(0.0, -0.08), (0.44, -0.08)], brown, 14, caps=False)
        c.at()
    for k in range(8):
        t = TAU * k / 8
        c.stick(on(t, big, -0.80), on(t, big, 0.80), 0.05, brown, 4, caps=False)
    for k in range(8):
        c.stick(on(TAU * k / 8, 1.62, -0.80), on(TAU * k / 8, 1.62, 0.80), 0.04, brown, 4, caps=False)
        for i in range(4):  # flags along the front rim, their points to the axle
            t = TAU * (k + 0.20 + 0.20 * i) / 8
            for y in (-0.84,):
                q = [on(t - 0.042, big - 0.09, y), on(t + 0.042, big - 0.09, y), on(t, big - 0.40, y)]
                for s in (-1, 1):
                    c.face(q, PARTY[(i + k) % 4], out=(0, s, 0))
    wheel = made("SpinWheel", [c.part()], (0, y0, zc), last)
    paints = (("#e2504e", "#b43440", "#f98a80"), ("#f5c23e", "#cf9226", "#ffe07e"), ("#4fb35a", "#34873f", "#8bd98c"), ("#a066cf", "#7743a6", "#c89bec"),
              ("#f2913a", "#c76a22", "#ffbd77"), ("#ef7fb0", "#c25486", "#ffb3d2"), ("#9a6bd4", "#7046a8", "#c3a0f0"), ("#4b93d6", "#2f69a8", "#8cc3f2"))
    for k in range(8):
        p = on(TAU * k / 8, big, 0.0)
        c = Clay(sun)
        c.at(tuple(p))
        cabin(c, *paints[k])
        if k == 0:
            c.snow((0, 0, -0.12), (0.34, 0.34, 0.10), 1.0, 10)
        made("Hang%d" % k, [c.part()], tuple(p), wheel)


# --- the tree house ---

def wave(p, f, seed=0.0):
    """A soft pattern in space, 0 .. 1."""
    return 0.5 + 0.5 * math.sin(p.x * f + seed + 1.3 * math.sin(p.z * f * 0.7)) * math.sin(p.z * f * 1.1 - p.y * f * 0.8 + seed * 2)


def rope_rail(c, pts, z, tall, sag=0.16, r=0.085):
    """Wooden posts with a rope between them."""
    for x, y, *more in pts:
        dz = more[0] if more else 0.0
        c.stick((x, y, z + dz - 0.12), (x, y, z + dz + tall), r, "#9a5c30", 6, caps=False)
        c.ball((x, y, z + dz + tall), (r * 1.25, r * 1.25, r * 0.8), "#c88a52", 6, 3)
        c.stick((x, y, z + dz + tall - 0.20), (x, y, z + dz + tall - 0.12), r * 1.25, "#e6cf9c", 6, caps=False)
    for p, q in zip(pts, pts[1:]):
        a, b = (Vector((v[0], v[1], z + (v[2] if len(v) > 2 else 0.0) + tall - 0.16)) for v in (p, q))
        c.tube([a + (b - a) * t - Vector((0, 0, sag * 4 * t * (1 - t))) for t in (0, 0.25, 0.5, 0.75, 1.0)], 0.038, "#e6cf9c", 4, caps=False)


def t_treehouse():
    parts = Parts("t_treehouse")
    g = 0.24
    c = Clay(sun)
    n = 36
    edge = [(3.42 * (1 + 0.035 * math.sin(3 * t + 0.6) + 0.02 * math.sin(5 * t)) * math.cos(t), 2.98 * (1 + 0.035 * math.sin(3 * t + 0.6) + 0.02 * math.sin(5 * t)) * math.sin(t)) for t in [TAU * k / n for k in range(n)]]
    lay(c, edge, 0.0, g, "#79c152", 0.10, "#a4de78", bottom=False)
    path = [(-1.75 + 1.05 * math.cos(t), max(-2.32 + 0.62 * math.sin(t), -2.75 + 0.08 * math.cos(3 * t))) for t in [TAU * k / 18 for k in range(18)]]
    c.face([(*p, g + 0.006) for p in path], "#dcb27c", out=(0, 0, 1))
    c.face([(-1.75 + (x + 1.75) * 0.86, -2.35 + (y + 2.35) * 0.82, g + 0.012) for x, y in path], "#ecca98", out=(0, 0, 1))
    for k in range(9):  # light and dark spots in the grass
        t = 2.4 * k
        x, y, r = 2.6 * math.cos(t) * (0.75 + 0.06 * (k % 5)), 2.3 * math.sin(t) * (0.8 + 0.05 * (k % 4)), 0.26 + 0.07 * (k % 3)
        if not (x < -0.6 and y < -1.4):
            c.face([(x + 1.5 * r * math.cos(TAU * i / 9), y + 0.8 * r * math.sin(TAU * i / 9), g + 0.004) for i in range(9)], ("#8fd267", "#69b045")[k % 2], out=(0, 0, 1))
    for k, (x, y) in enumerate(((-2.7, -0.9), (-2.9, 0.5), (-0.4, -2.55), (0.9, -2.45), (2.5, -1.2), (2.9, 0.5), (1.9, 1.9), (0.2, 2.6), (-1.8, 1.9), (1.9, -2.0))):
        for i in range(5):  # tufts
            a = (i - 2) * 0.42 + 0.1 * math.sin(k)
            tall = (0.26, 0.38, 0.46, 0.36, 0.24)[i]
            u = Vector((0.045, 0.02, 0))
            p = Vector((x + 0.06 * (i - 2), y - 0.04 * (i % 2), g - 0.02))
            tip = p + Vector((math.sin(a) * tall, -0.03, math.cos(a) * tall))
            for s in (-1, 1):
                c.face([p - u, p + u, tip], [["#5aa53c", "#5aa53c", "#b2e27e"], ["#4f9a35", "#4f9a35", "#9bd468"]][i % 2], out=(0, s, 0.4))
    # the trunk with its roots and arms
    bones = [rod((0.0, 0.45, 0.2), (-0.05, 0.5, 2.2), 1.08, 0.84), rod((-0.05, 0.5, 2.0), (-0.1, 0.45, 4.05), 0.82, 0.86)]
    for k, (a, far) in enumerate(((-0.35, 2.15), (0.75, 2.0), (1.7, 1.75), (2.75, 2.1), (3.75, 1.9), (4.62, 1.75), (5.25, 2.2))):
        u = Vector((math.cos(a), math.sin(a), 0))
        p, q, e = Vector((0, 0.45, 0.72)) + u * 0.75, Vector((0, 0.45, 0.36)) + u * (far * 0.66), Vector((0, 0.45, 0.18)) + u * far
        bones += [rod(p, q, 0.36, 0.27), rod(q, e, 0.27, 0.10)]
    for a, b, e, r in (((-0.3, 0.3, 2.7), (-1.35, -0.15, 3.15), (-2.1, -0.4, 3.95), 0.36), ((0.3, 0.2, 2.6), (1.25, -0.45, 3.1), (2.1, -1.0, 3.9), 0.36), ((0.2, 0.7, 3.6), (1.0, 0.75, 4.6), (1.7, 0.8, 5.7), 0.38), ((-0.4, 0.9, 3.6), (-1.0, 1.3, 4.6), (-1.6, 1.4, 5.6), 0.36),
                       ((0.0, 0.8, 3.8), (0.1, 1.0, 4.9), (0.2, 1.2, 6.0), 0.38)):
        bones += [rod(a, b, r * 1.1, r * 0.8), rod(b, e, r * 0.8, r * 0.52)]
    bark = skin(melt(0.30, *bones), (-2.8, -2.3, -0.02), (2.8, 3.0, 6.3), 0.13, 850, "#96602f")

    def old_wood(p, n_, col):
        a = math.atan2(p.y - 0.45, p.x)
        t = 0.5 + 0.5 * math.sin(a * 9 + 1.1 * math.sin(p.z * 1.6) + 0.6 * math.sin(p.z * 4))
        return sun(p, n_, mix(mix("#6b3a18", "#b06f33", t), "#cf8f48", 0.35 * max(0.0, n_.x * 0.5 - n_.y * 0.5) + 0.12 * wave(p, 5.0)))
    c.shade = old_wood
    c.piece(bark)
    c.shade = sun
    # the slide: a yellow pipe from behind the trunk to the front
    way = [(0.75, 1.55, 3.55), (1.55, 1.05, 3.30), (1.98, 0.10, 2.80), (1.68, -0.95, 2.22), (0.72, -1.66, 1.68), (-0.35, -1.86, 1.16), (-1.10, -2.12, 0.82), (-1.52, -2.66, 0.70)]
    pts, _, _ = _curve([A(p, float) for p in way], [0.46] * len(way), "#ffffff", 2, False)
    yellow, dark, light = "#fbc62f", "#dd9a1c", "#ffe27a"
    c.tube(pts, 0.46, yellow, 11, caps=False, kind="shine")
    for k in (1, 4, 7, 11):
        p, q = Vector(pts[k]), Vector(pts[k + 1])
        d = (q - p).normalized()
        c.tube([p - d * 0.05, p - d * 0.05, p + d * 0.05, p + d * 0.05], [0.44, 0.525, 0.525, 0.44], [dark, light, dark], 11, caps=False, kind="shine")
    end, d = Vector(pts[-1]), (Vector(pts[-1]) - Vector(pts[-2])).normalized()
    s = d.cross(Vector((0, 0, 1))).normalized()
    t = s.cross(d)
    for i in range(12):  # the mouth: a thick rim, dark inside
        a, b = TAU * i / 12, TAU * (i + 1) / 12
        u, v = s * math.cos(a) + t * math.sin(a), s * math.cos(b) + t * math.sin(b)
        c.face([end + u * 0.46, end + v * 0.46, end + v * 0.53 + d * 0.05, end + u * 0.53 + d * 0.05], light, [u - d, v - d, v, u], kind="shine")
        c.face([end + u * 0.53 + d * 0.05, end + v * 0.53 + d * 0.05, end + v * 0.41 + d * 0.09, end + u * 0.41 + d * 0.09], light, [d] * 4, kind="shine")
        c.face([end + u * 0.41 + d * 0.09, end + v * 0.41 + d * 0.09, end + v * 0.40 - d * 0.8, end + u * 0.40 - d * 0.8], ["#f0ae25", "#f0ae25", "#8f5a12", "#8f5a12"], [-u, -v, -v, -u], kind="shine")
        c.face([end + u * 0.40 - d * 0.8, end + v * 0.40 - d * 0.8, end - d * 0.8], "#7a4c10", [d] * 3, kind="shine")
    parts.add(c, 0.0)
    # the two decks, the bridge and the ropes
    c = Clay(sun)
    z = 4.18
    boards = ("#c08048", "#b17240", "#cb8d55")

    def deck(x0, y0, x1, y1):
        m = round((x1 - x0) / 0.26)
        for k in range(m):
            wide = (x1 - x0) / m
            c.box((x0 + wide * (k + 0.5), (y0 + y1) / 2 + 0.02 * math.sin(k * 5), z - 0.05), (wide - 0.02, y1 - y0, 0.10), boards[k % 3], 0.0)
        for y in (y0 + 0.10, y1 - 0.10):
            c.box(((x0 + x1) / 2, y, z - 0.19), (x1 - x0 + 0.06, 0.16, 0.18), "#8f5730", 0.02, "#a86b3e")
        for x in (x0 + 0.06, x1 - 0.06):
            c.box((x, (y0 + y1) / 2, z - 0.18), (0.14, y1 - y0 - 0.3, 0.16), "#8f5730", 0.0)
    ax0, ay0, ax1, ay1 = -2.62, -2.45, 0.28, 0.20
    bx0, by0, bx1, by1 = 1.62, -2.05, 3.05, -0.65
    deck(ax0, ay0, ax1, ay1)
    deck(bx0, by0, bx1, by1)
    e = 0.10
    rope_rail(c, [(ax0 + e, ay1 - e), (ax0 + e, -1.05), (ax0 + e, ay0 + e), (-1.6, ay0 + e), (-0.7, ay0 + e), (ax1 - e, ay0 + e)], z, 0.62)
    rope_rail(c, [(bx0 + e, by0 + e), (bx1 - e, by0 + e), (bx1 - e, by1 - e), (bx0 + e, by1 - e)], z, 0.62)
    m = 7
    for k in range(m):
        t = (k + 0.5) / m
        c.box((ax1 + (bx0 - ax1) * t, -1.35, z - 0.06 - 0.20 * 4 * t * (1 - t)), ((bx0 - ax1) / m - 0.03, 1.10, 0.08), boards[k % 3], 0.0)
    for y in (by0 + e, by1 - e):
        for up in (0.46, 0.0):
            line = [Vector((ax1 - e + (bx0 - ax1 + 2 * e) * t, y, z + up - 0.20 * 4 * t * (1 - t) * (1.5 if up else 1))) for t in [i / 8 for i in range(9)]]
            c.tube(line, 0.034, "#e6cf9c", 4, caps=False)
        for i in range(1, 6):
            t = i / 6
            x = ax1 - e + (bx0 - ax1 + 2 * e) * t
            c.stick((x, y, z - 0.8 * t * (1 - t)), (x, y, z + 0.46 - 1.2 * t * (1 - t)), 0.022, "#e6cf9c", 4, caps=False)
    c.stick((ax1 - e, by1 - e, z - 0.1), (ax1 - e, by1 - e, z + 0.62), 0.085, "#9a5c30", 7)
    # the rope with a knot, the lights
    c.tube([(2.62, by0 + 0.05, z - 0.1), (2.64, by0 + 0.05, z - 0.55), (2.60, by0 + 0.05, z - 1.0), (2.63, by0 + 0.05, z - 1.25)], 0.045, "#e6cf9c", 5)
    c.ball((2.62, by0 + 0.05, z - 1.05), 0.085, "#d9bd84", 6, 4)
    line = [(ax0 + 0.2 + 1.35 * t, ay0 + 0.02 + 0.3 * t, z - 0.25 - 1.15 * 4 * t * (1 - t)) for t in [k / 8 for k in range(9)]]
    c.tube(line, 0.034, "#a98a55", 4, caps=False)
    for k in range(1, 8):
        x, y, zz = line[k]
        c.stick((x, y, zz), (x, y - 0.02, zz - 0.09), 0.035, "#5d6b4a", 4, caps=False)
        c.ball((x, y - 0.03, zz - 0.17), (0.07, 0.07, 0.10), ("#ffb43a", "#59b8f0", "#ff7d72", "#ffe36a", "#7ad08a")[k % 5], 6, 3)
    parts.add(c, z - 1.42)
    # the little house
    c = Clay(sun)
    hx, hy, hw, hd, tall, top = -1.24, -0.88, 1.90, 1.75, 1.62, 1.02
    wood = ("#d29a5c", "#c78e50", "#dca768")
    c.box((hx, hy, z + 0.06), (hw + 0.12, hd + 0.12, 0.12), WOOD_DARK, 0.02, WOOD)
    door = [(-0.36, 0.12), (0.36, 0.12), (0.36, 1.22), (-0.36, 1.22)]
    for turn, half, long in ((FRONT, hd / 2, hw), (BACK, hd / 2, hw), (RIGHT, hw / 2, hd), (LEFT, hw / 2, hd)):
        c.at((hx, hy, z), (0, 0, turn))
        m = 8
        for k in range(m):  # boards, the gable at the front and the back
            x0, x1 = -long / 2 + long * k / m, -long / 2 + long * (k + 1) / m - (0.0 if turn == FRONT else 0.012)
            tops = [tall + (top * (1 - abs(x) / (long / 2)) if turn in (FRONT, BACK) else 0.0) for x in (x0, x1)]
            opened = turn == FRONT and abs(x0 + x1) / 2 < 0.36
            low = 1.22 if opened else 0.0
            c.face([(x0, -half, low), (x1, -half, low), (x1, -half, tops[1]), (x0, -half, tops[0])], wood[(k * 2 + int(turn)) % 3], out=(0, -1, 0))
        c.face([(-long / 2, -half + 0.012, 0), (long / 2, -half + 0.012, 0), (long / 2, -half + 0.012, tall), (-long / 2, -half + 0.012, tall)], "#8a5a30", out=(0, -1, 0)) if turn != FRONT else None
        for s in (-1, 1):
            c.box((s * (long / 2 - 0.03), -half - 0.02, tall / 2), (0.13, 0.10, tall), "#bd7e49", 0.0, skip=("+y", "-z", "+z"))
        if turn == FRONT:
            c.wall(door, -half, -half + 0.9, ("#8f5c33", "#4a2c1c"), inside=True)
            c.face([(x, -half + 0.9, zz) for x, zz in door], "#4a2c1c", out=(0, -1, 0))
            c.box((-0.42, -half - 0.04, 0.68), (0.11, 0.10, 1.12), "#b17240", 0.02, "#d59a60")
            c.box((0.42, -half - 0.04, 0.68), (0.11, 0.10, 1.12), "#b17240", 0.02, "#d59a60")
            c.box((0, -half - 0.06, 1.30), (1.16, 0.15, 0.15), "#b17240", 0.03, "#d59a60")
            q = disc(0, 1.86, 0.20, 12)
            c.face([(x, -half - 0.01, zz) for x, zz in q], "#4a2c1c", out=(0, -1, 0), kind="lit")
            ring_frame(c, q, -half, 0.09, 0.08, "#a86b3e", "#d59a60")
        else:
            q = rect(-0.34, 0.62, 0.34, 1.24)
            c.face([(x, -half - 0.01, zz) for x, zz in q], ["#5b3826", "#5b3826", "#7b5236", "#7b5236"], out=(0, -1, 0), kind="lit")
            for x, zz, a, b in ((0, 1.28, 0.86, 0.10), (0, 0.57, 0.92, 0.12), (-0.38, 0.92, 0.09, 0.66), (0.38, 0.92, 0.09, 0.66)):
                c.box((x, -half - 0.04, zz), (a, 0.10, b), "#bd7e49", 0.02 if turn == RIGHT else 0.0, "#d59a60", skip=("+y",))
    c.at((hx, hy, z))
    slope = math.atan2(top, hw / 2)
    long = (hw / 2 + 0.30) / math.cos(slope)
    ridge = tall + top + 0.05
    red = ("#e2483f", "#d23c36", "#ec5a4e")
    for s in (-1, 1):
        m = 6
        for k in range(m):  # red boards running down the slope
            y0 = -hd / 2 - 0.26 + (hd + 0.52) * (k + 0.5) / m
            mid = Vector((s * math.cos(slope) * long / 2, y0, ridge - math.sin(slope) * long / 2))
            c.box(tuple(mid), (long, (hd + 0.52) / m - 0.022, 0.10), red[(k + (s > 0)) % 3], 0.025, "#f8806f", turn=(0, s * slope, 0), skip=("-x",) if s > 0 else ("+x",))
        n_ = Vector((s * math.sin(slope), 0, math.cos(slope)))
        for t, y, sx, sy, seed in (((0.42, -0.30, 0.17, 0.24, 1.0), (0.66, 0.22, 0.10, 0.13, 2.0)) if s > 0 else ((0.5, 0.35, 0.20, 0.28, 0.4),)):
            p = Vector((s * math.cos(slope) * long * t, y, ridge - math.sin(slope) * long * t)) + n_ * 0.045
            c.m = Matrix.Translation(Vector((hx, hy, z)) + p) @ Matrix.Rotation(s * slope, 4, "Y")
            c.snow((0, 0, 0), (sx, sy, 0.09), seed, 8)
        c.at((hx, hy, z))
    # snow on the ridge, folded over it
    n = 14
    rows = []
    for i in range(n + 1):
        t = i / n
        y = -hd / 2 - 0.28 + (hd + 0.50) * t
        end = (1 - abs(2 * t - 1) ** 6) ** 0.5
        row = []
        for s in (-1, 1):
            far = (0.44 + 0.16 * math.sin(t * 17 + s) + 0.07 * math.sin(t * 31 + s * 2)) * (0.65 + 0.35 * end)
            n_ = Vector((s * math.sin(slope), 0, math.cos(slope)))
            down = Vector((s * math.cos(slope), 0, -math.sin(slope)))
            base = Vector((0, y, ridge))
            row.append([(base + down * far + n_ * 0.03, down, SNOW_LOW), (base + down * (far - 0.03) + n_ * (0.10 + 0.06 * end), down * 0.6 + n_, "#edf4fc"), (base + down * far * 0.45 + n_ * (0.12 + 0.10 * end), n_, SNOW)])
        rows.append(row[0] + [(Vector((0, y, ridge + 0.17 + 0.12 * end)), Vector((0, 0, 1)), SNOW)] + row[1][::-1])
    for a, b in zip(rows, rows[1:]):
        for k in range(6):
            q = [a[k], a[k + 1], b[k + 1], b[k]]
            c.face([v[0] for v in q], [v[2] for v in q], [v[1] for v in q])
    for row, y in ((rows[0], -1), (rows[-1], 1)):
        c.face([v[0] for v in row[:4]], [v[2] for v in row[:4]], out=(0, y, 0))
        c.face([v[0] for v in row[3:]], [v[2] for v in row[3:]], out=(0, y, 0))
    c.at()
    parts.add(c, z)
    # the crown: big soft clouds with small ones on them, only what one sees of the balls
    clouds = [(-2.42, 1.15, 5.45, 1.12), (-2.38, 0.62, 7.05, 1.16), (-1.05, 1.15, 8.10, 1.46), (0.62, 1.25, 8.05, 1.42), (1.95, 0.95, 7.05, 1.24), (2.42, 0.15, 5.55, 1.12), (1.65, 1.80, 5.75, 1.20),
              (-0.75, 1.85, 6.10, 1.25), (0.35, 0.40, 6.85, 1.22), (1.35, -0.25, 6.55, 0.95)]
    balls = []
    for i, (x, y, zz, big) in enumerate(clouds):
        balls.append((Vector((x, y, zz)), big, 12, 7))
        m = 6
        for k in range(m):
            u = 0.92 - 1.60 * (k + 0.5) / m
            t, v = k * 2.39996 + i * 1.3, math.sqrt(1 - u * u)
            q = big * (0.60 + 0.06 * math.sin(k * 3 + i))
            at = Vector((x, y, zz)) + Vector((v * math.cos(t), v * math.sin(t), u)) * (big - q * 0.70)
            if at.y + q < 3.15 and abs(at.x) + q < 3.62 and not any((at - o[0]).length + q * 0.72 < o[1] for o in balls):
                balls.append((at, q, 9, 5))

    def leaves(p, n_, col):
        """Light on top, dark in the folds between the balls."""
        room = sorted((p - o[0]).length / o[1] - 1 for o in balls)[1]
        t = 0.62 * (0.5 + 0.5 * n_.z) + 0.36 * smooth(-0.05, 0.30, room) + 0.14 * smooth(5.0, 9.0, p.z) + 0.10 * (wave(p, 3.2) - 0.5)
        return mix("#236a34", "#4fa03d", t / 0.5) if t < 0.5 else mix("#4fa03d", "#b4e069", (t - 0.5) / 0.5)
    c = Clay(leaves)
    for i, (at, q, around, rings) in enumerate(balls):
        ps = [[at + Vector((math.sin(b) * math.cos(a), math.sin(b) * math.sin(a), -math.cos(b))) * q for a in [TAU * (k + i * 0.37) / around for k in range(around)]] for b in [math.pi * j / rings for j in range(rings + 1)]]
        for j in range(rings):
            for k in range(around):
                f = [ps[j][k], ps[j][(k + 1) % around], ps[j + 1][(k + 1) % around], ps[j + 1][k]]
                f = f[1:] if j == 0 else f[:3] if j == rings - 1 else f
                if not any(all((v - o[0]).length < o[1] * 0.98 for v in f) for o in balls if o[0] is not at):
                    c.face(f, "#5fae48", [v - at for v in f])
    parts.add(c, 4.0)


# --- the observatory ---

def round_bricks(c, r, z0, z1, colors, rows, around, some, seed=0.0, keep=()):
    """Stones painted on a round tower; keep = (angle, half width, top) of places which stay free. The angle 0 is the front, it grows to the right."""
    tall = (z1 - z0) / rows
    for i in range(rows):
        for k in range(around):
            luck = abs(math.sin(k * 127.1 + i * 311.7 + seed * 7.7) * 4375.85)
            if luck - math.floor(luck) > some:
                continue
            a, b = TAU * (k + 0.5 * (i % 2) + 0.05) / around, TAU * (k + 0.5 * (i % 2) + 0.95 - 0.3 * (k % 3 == 0)) / around
            z = z0 + i * tall
            if any(abs((((a + b) / 2 - at + math.pi) % TAU) - math.pi) < wide and low < z + tall and z < high for at, wide, low, high in keep):
                continue
            up = Vector((0, 0, 1))
            for a, b in ((a, (a + b) / 2), ((a + b) / 2, b)):  # bent like the wall
                u, v = Vector((math.sin(a), -math.cos(a), 0)), Vector((math.sin(b), -math.cos(b), 0))
                c.face([u * r + up * (z + 0.02), v * r + up * (z + 0.02), v * r + up * (z + tall - 0.02), u * r + up * (z + tall - 0.02)], colors[int(luck * 3) % len(colors)], [u, v, v, u])


def tower_window(c, a, r, z, frame, sill, wide=0.62, tall=1.0, stones=None):
    """A window with a round top on a round tower."""
    c.at(turn=(0, 0, a))
    q = arch(-wide / 2, z, wide / 2, z + tall, 6)
    pane(c, q, -r - 0.02, "#41699f", "#8fc0e4")
    if stones:
        ring_frame(c, shrink(q, -0.055), -r + 0.03, 0.13, 0.11, stones[0], stones[1], 1)
    ring_frame(c, q, -r, 0.06, 0.09, frame, mix(frame, "#ffffff", 0.35), 1)
    c.box((0, -r - 0.05, z + tall * 0.5), (0.055, 0.05, tall), frame, 0.0, skip=("+y", "+z", "-z"))
    c.box((0, -r - 0.054, z + tall * 0.52), (wide, 0.05, 0.055), frame, 0.0, skip=("+y", "+x", "-x"))
    c.box((0, -r - 0.10, z - 0.07), (wide + 0.40, 0.28, 0.14), sill, 0.03, "#eef1f6", skip=("+y",))
    c.at()


def t_stars():
    parts = Parts("t_stars")
    grey, light, dark = "#93a4bd", "#b6c5d9", "#74849f"
    blue, deep, pale = "#5b87bd", "#3f669c", "#8db3de"
    r0, r1, h0, h1 = 2.82, 2.28, 2.95, 5.15
    c = Clay(sun)
    doors = [(0.0, 0.30, 0.0, 2.5)]
    rooms = (-0.82, 0.70, 1.42, 2.2, 3.1, -2.35, -1.6)
    c.lathe([(r0 + 0.02, 0.5), (r0, h0)], [light], 36, caps=False)
    round_bricks(c, r0 + 0.028, 0.72, h0 - 0.12, (grey, "#a3b3ca", "#8091ad"), 7, 24, 0.34, 1.0, doors + [(a, 0.24, 0.8, 2.2) for a in rooms])
    m = 22
    for k in range(m):  # big stones round the foot
        a, b = TAU * (k + 0.03) / m, TAU * (k + 0.97) / m
        if abs(((a + b) / 2 + math.pi) % TAU - math.pi) < 0.22:
            continue
        col = ("#8794ab", "#7a88a1", "#95a2b7")[(k * 2) % 3]
        u, v = Vector((math.sin(a), -math.cos(a), 0)), Vector((math.sin(b), -math.cos(b), 0))
        up = Vector((0, 0, 1))
        for ra, za, rb, zb, tilt, tone in ((r0 + 0.24, 0.0, r0 + 0.24, 0.46, 0.0, col), (r0 + 0.24, 0.46, r0 + 0.16, 0.54, 1.0, light), (r0 + 0.16, 0.54, r0 - 0.02, 0.56, 3.0, light)):
            c.face([u * ra + up * za, v * ra + up * za, v * rb + up * zb, u * rb + up * zb], tone, [u + up * tilt, v + up * tilt, v + up * tilt, u + up * tilt])
    c.lathe([(r0 + 0.215, 0.0), (r0 + 0.215, 0.47)], dark, 36, caps=False)
    for a in rooms:
        tower_window(c, a, r0, 1.12, "#f0b93e", light, stones=(grey, light))
    # the yellow door
    door = arch(-0.50, 0.32, 0.50, 2.22, 8)
    y = -r0
    c.block(arch(-0.80, 0.0, 0.80, 2.52, 9), y - 0.16, y + 0.4, grey, light, back=False, bevel=0.05, edge=light)
    c.plate(door, (), y - 0.175, "#f8bf35")
    ring_frame(c, door, y - 0.16, 0.14, 0.10, "#b9c5d6", "#dfe7f0", 1)
    for x in (-0.25, 0.0, 0.25):
        c.face([(x - 0.012, y - 0.18, 0.34), (x + 0.012, y - 0.18, 0.34), (x + 0.012, y - 0.18, 1.95), (x - 0.012, y - 0.18, 1.95)], "#dc9b22", out=(0, -1, 0))
    q = disc(0, 1.66, 0.22, 12)
    pane(c, q, y - 0.19, "#4f86bd", "#a8dcf4")
    ring_frame(c, q, y - 0.175, 0.07, 0.06, "#8e9db3", "#d3dce8")
    c.ball((0.36, y - 0.23, 1.16), 0.065, GOLD_LIGHT, 7, 5)
    c.box((0, y - 0.21, 0.08), (1.66, 0.42, 0.16), "#a7b3c6", 0.03, light, skip=("-z",))
    c.box((0, y - 0.13, 0.23), (1.34, 0.34, 0.16), "#b7c2d2", 0.03, "#dbe3ed", skip=("-z",))
    parts.add(c, 0.0)
    # the gallery and the upper floor
    c = Clay(sun)
    g = h0 + 0.36
    c.lathe([(r0 - 0.1, h0 - 0.05), (r0 + 0.10, h0 + 0.02), (r0 + 0.30, h0 + 0.06), (r0 + 0.33, h0 + 0.12), (r0 + 0.33, g - 0.06), (r0 + 0.27, g), (r1, g)], [deep, deep, pale, blue, pale, "#a3b6cf"], 40, caps=False)
    rail = r0 + 0.20
    c.tube([(rail * math.cos(TAU * k / 36), rail * math.sin(TAU * k / 36), g + 0.72) for k in range(36)], 0.075, blue, 6, closed=True)
    for k in range(28):
        a = TAU * k / 28
        c.stick((rail * math.cos(a), rail * math.sin(a), g - 0.02), (rail * math.cos(a), rail * math.sin(a), g + 0.70), 0.042, "#4b74aa", 5, caps=False)
    c.lathe([(r1, g - 0.02), (r1, h1)], "#f3e4cf", 32, caps=False)
    rooms = (0.72, 1.45, 2.4, -2.6, -1.5, -0.75)
    round_bricks(c, r1 + 0.026, g + 0.06, h1 - 0.05, ("#dfcab0", "#e8d6bf", "#d6bfa6"), 6, 20, 0.36, 3.0, [(0.0, 0.32, 0, 9)] + [(a, 0.27, 3.6, 4.9) for a in rooms])
    for a in rooms:
        tower_window(c, a, r1, g + 0.62, "#f0b93e", "#f3e4cf", 0.56, 0.86, ("#d9c4ab", "#f7ecdc"))
    c.at()
    door = arch(-0.36, g, 0.36, g + 1.52, 7)
    c.block(arch(-0.50, g, 0.50, g + 1.66, 8), -r1 - 0.10, -r1 + 0.2, "#a9b7cb", light, back=False, bevel=0.04, edge=light)
    c.plate(door, (), -r1 - 0.112, "#5b8cc4")
    ring_frame(c, door, -r1 - 0.10, 0.07, 0.05, deep, pale, 1)
    c.ball((-0.24, -r1 - 0.15, g + 0.72), 0.05, GOLD_LIGHT, 6, 4)
    a0 = 1.9
    drift(c, [(rail * math.sin(a), -rail * math.cos(a), g + 0.76) for a in [a0 + 0.10 * k for k in range(9)]], 0.12, 0.10, 0.4, 0.2, 0.07)
    parts.add(c, h0 - 0.05)
    # the silver dome with a gap
    c = Clay(sun)
    R, z = 2.32, h1 + 0.42
    c.lathe([(r1 - 0.05, h1 - 0.04), (r1 + 0.22, h1 + 0.02), (r1 + 0.26, h1 + 0.08), (r1 + 0.26, z - 0.08), (r1 + 0.18, z), (r1 - 0.2, z)], [deep, pale, blue, pale, pale], 36, caps=False)
    turn = -0.26
    c.at((0, 0, z), (0, 0, turn))
    gap, back = 0.60, 1.92  # half the width of the gap; the angle where it ends behind the top
    silver, bright, shade_ = "#bcc6d3", "#ccd5df", "#8592a5"

    def ball(y, t, r=R):
        q = math.sqrt(max(r * r - y * y, 0.0))
        return Vector((q * math.cos(t), y, q * math.sin(t)))

    def steel(t, y):
        return mix(silver, "#a3afc0", 0.55 * (1 - math.sin(t)))
    for s in (-1, 1):
        ys = [gap, 0.95, 1.35, 1.72, 2.02, 2.22, R]
        for a, b in zip(ys, ys[1:]):
            for k in range(16):
                t0, t1 = math.pi * k / 16, math.pi * (k + 1) / 16
                q = [ball(s * a, t0), ball(s * a, t1), ball(s * b, t1), ball(s * b, t0)]
                q = q if b < R else q[:3]
                c.face(q, [steel(t, 0) for t in (t0, t1, t1, t0)][:len(q)], q, kind="shine")
    for k in range(6):  # behind the gap it is closed
        t0, t1 = back + (math.pi - back) * k / 6, back + (math.pi - back) * (k + 1) / 6
        for a, b in ((-gap, 0), (0, gap)):
            q = [ball(a, t0), ball(a, t1), ball(b, t1), ball(b, t0)]
            c.face(q, [steel(t, 0) for t in (t0, t1, t1, t0)], q, kind="shine")
    for a in (0.62, 1.08, 1.55, 2.02, 2.5, -0.62, -1.08, -1.55, -2.02, -2.5):  # seams from the top to the edge
        line = []
        for k in range(9):
            t = 0.02 + 1.30 * k / 8
            v = Vector((math.cos(t) * math.cos(a), math.cos(t) * math.sin(a), math.sin(t)))
            if abs(v.y * R) < gap + 0.12:
                break
            line.append(v)
        w_ = Vector((-math.sin(a), math.cos(a), 0)) * 0.018
        for p, q in zip(line, line[1:]):
            c.face([p * (R + 0.014) - w_, p * (R + 0.014) + w_, q * (R + 0.014) + w_, q * (R + 0.014) - w_], shade_, [p, p, q, q], kind="shine")
    night = "#232d57"
    for s in (-1, 1):  # the arches beside the gap; inside it is night
        n = 14
        for k in range(n):
            t0, t1 = (back + 0.05) * k / n, (back + 0.05) * (k + 1) / n
            in0, in1, out0, out1 = ball(s * gap, t0, R + 0.13), ball(s * gap, t1, R + 0.13), ball(s * (gap + 0.24), t0, R + 0.13), ball(s * (gap + 0.24), t1, R + 0.13)
            low0, low1 = ball(s * (gap + 0.24), t0, R - 0.02), ball(s * (gap + 0.24), t1, R - 0.02)
            deep0, deep1 = ball(s * gap, t0) * 0.90, ball(s * gap, t1) * 0.90
            deep0.y = deep1.y = s * gap
            c.face([in0, in1, out1, out0], bright, [in0, in1, out1, out0], kind="shine")
            c.face([out0, out1, low1, low0], shade_, out=(0, s, 0), kind="shine")
            c.face([in0, in1, deep1, deep0], "#9aa7ba", out=(0, -s, 0), kind="shine")
            c.face([deep0, deep1, Vector((0, s * gap, 0))], night, out=(0, -s, 0))
        for k in range(9):  # stars
            t, q = 0.35 + 0.17 * k, R * (0.45 + 0.4 * ((k * 0.618) % 1.0))
            p = Vector((q * math.cos(t), s * (gap - 0.006), q * math.sin(t)))
            e = 0.035 + 0.02 * (k % 2)
            c.face([p + Vector((e, 0, 0)), p + Vector((0, 0, e)), p - Vector((e, 0, 0)), p - Vector((0, 0, e))], ("#ffffff", "#ffe9a0")[k % 2], out=(0, -s, 0))
    a, b = ball(0, back, R + 0.1), Vector((0, 0, 0))
    c.face([(a.x, -gap, a.z), (a.x, gap, a.z), (0, gap, 0), (0, -gap, 0)], [night, night, "#182044", "#182044"], out=(1, 0, 0.4))
    for k in range(7):
        t, y = 0.35 + 0.09 * k, gap * 0.75 * math.sin(k * 2.4)
        p = Vector((a.x * t + 0.01, y, a.z * t))
        c.face([p + Vector((0, 0.04, 0)), p + Vector((0, 0, 0.05)), p - Vector((0, 0.04, 0)), p - Vector((0, 0, 0.05))], "#ffffff", out=(1, 0, 0.3))
    c.box(tuple(ball(0, back, R + 0.05)), (0.16, 2 * gap + 0.48, 0.24), bright, 0.03, turn=(0, -(back - math.pi / 2), 0), kind="shine")
    c.face([(0, -gap, 0.01), (R, -gap, 0.01), (R, gap, 0.01), (0, gap, 0.01)], "#39457a", out=(0, 0, 1))
    c.box((R - 0.02, 0, 0.12), (0.16, 2 * gap + 0.1, 0.26), silver, 0.03, bright, kind="shine")
    base = Matrix(c.m)
    # snow beside the gap
    c.m = base
    drift(c, [ball(-gap - 0.18, t, R + 0.10) for t in [1.02 + 0.09 * k for k in range(11)]], 0.30, 0.16, 0.6, 0.2, 0.15)
    drift(c, [ball(gap + 0.16, t, R + 0.10) for t in [1.45 + 0.08 * k for k in range(7)]], 0.22, 0.13, 2.6, 0.2, 0.12)
    c.at()
    for a in (-0.35, 0.95, 2.9):
        drift(c, [((r1 + 0.16) * math.sin(a + 0.07 * k), -(r1 + 0.16) * math.cos(a + 0.07 * k), z) for k in range(6)], 0.12, 0.09, a, 0.18, 0.06)
    parts.add(c, h1 - 0.05)
    # the telescope
    c = Clay(sun)
    c.at((0, 0, z), (0, 0, turn))
    pivot = Vector((1.05, 0, 1.22))
    for x, y in ((0.55, 0.0), (1.40, 0.34), (1.40, -0.34)):
        c.stick((x + 0.12, y, 0.02), (pivot.x + (x - 1.05) * 0.25, y * 0.4, pivot.z - 0.22), 0.065, "#c98e35", 6)
    c.box((1.05, 0, 0.50), (0.50, 0.42, 0.08), "#a8702a", 0.02, "#d9a24a")
    c.stick((1.05, -0.40, 1.18), (1.05, 0.40, 1.18), 0.12, GOLD, 8)
    c.ball((1.05, 0, 0.98), (0.20, 0.20, 0.20), GOLD_DARK, 8, 5)
    lean = math.radians(60)  # from upright
    c.m = c.m @ Matrix.Translation(pivot) @ Matrix.Rotation(lean, 4, "Y")
    ivory = "#fff5e2"
    c.lathe([(0.0, -0.95), (0.12, -0.95), (0.14, -0.80), (0.20, -0.78), (0.22, -0.46), (0.30, -0.42)], [GOLD, GOLD, GOLD_DARK, "#e6d5ba", GOLD], 14, caps=False)
    c.lathe([(0.30, -0.42), (0.36, -0.38), (0.36, -0.24), (0.31, -0.20)], [GOLD_LIGHT, GOLD, GOLD_DARK], 16, caps=False)
    c.lathe([(0.31, -0.20), (0.35, 0.62)], ivory, 16, caps=False)
    c.lathe([(0.34, 0.60), (0.42, 0.63), (0.42, 0.78), (0.37, 0.82)], [GOLD_DARK, GOLD, GOLD_LIGHT], 16, caps=False)
    c.lathe([(0.38, 0.80), (0.44, 1.78)], ivory, 16, caps=False)
    c.lathe([(0.44, 1.74), (0.57, 1.80), (0.61, 1.88), (0.61, 2.22), (0.57, 2.30), (0.46, 2.30), (0.44, 2.18)], [GOLD_DARK, GOLD, GOLD, GOLD_LIGHT, GOLD_LIGHT, GOLD_DARK], 18, caps=False)
    c.lathe([(0.45, 2.18), (0.28, 2.25), (0.0, 2.28)], ["#3f86c4", "#7cc4ee"], 18, caps=False, sharp=90, kind="shine")
    c.face([(-0.20 + 0.13 * math.cos(TAU * k / 8), 0.12 + 0.08 * math.sin(TAU * k / 8), 2.285) for k in range(8)], "#e2f6ff", out=(0, 0, 1), kind="shine")
    c.at()
    parts.add(c, z)


# --- the toy shop ---

def little_bear(c, x, y, z, s, color="#b87840"):
    """A small teddy sitting in the window."""
    pale = mix(color, "#ffe2b8", 0.6)
    c.ball((x, y, z + 0.24 * s), (0.20 * s, 0.17 * s, 0.24 * s), color, 7, 4)
    c.ball((x, y - 0.09 * s, z + 0.24 * s), (0.13 * s, 0.10 * s, 0.17 * s), pale, 6, 3)
    c.ball((x, y - 0.02, z + 0.58 * s), (0.20 * s, 0.17 * s, 0.18 * s), color, 8, 5)
    c.ball((x, y - 0.15 * s, z + 0.54 * s), (0.09 * s, 0.07 * s, 0.07 * s), pale, 5, 3)
    c.ball((x, y - 0.215 * s, z + 0.56 * s), 0.03 * s, "#3a2620", 5, 3)
    for q in (-1, 1):
        c.ball((x + q * 0.16 * s, y, z + 0.73 * s), (0.08 * s, 0.05 * s, 0.08 * s), color, 5, 3)
        c.ball((x + q * 0.075 * s, y - 0.16 * s, z + 0.62 * s), 0.025 * s, "#2b1d1a", 5, 3)
        c.ball((x + q * 0.17 * s, y - 0.16 * s, z + 0.09 * s), (0.09 * s, 0.13 * s, 0.09 * s), color, 5, 3)
        c.ball((x + q * 0.21 * s, y - 0.06 * s, z + 0.30 * s), (0.07 * s, 0.08 * s, 0.14 * s), color, 5, 3)


def striped_ball(c, x, y, z, r, colors=("#ee5b62", "#fff3dc", "#4a9fe0", "#fff3dc", "#ffc23c", "#fff3dc")):
    c.ball((x, y, z + r), r, lambda i, k: colors[(k // 2) % len(colors)], 12, 5, "shine", rot=(0.7, 0.3, 0))


def bear_parts():
    """The giant teddy, sitting at the origin and looking to -Y. Gives the formulas of its body and its head."""
    fur, cream = "#c27632", "#f0c88c"
    body = [ell((0, 0.30, 1.35), (1.22, 1.05, 1.42)), ell((0, 0.20, 0.75), (1.28, 1.05, 0.80))]
    for s in (-1, 1):
        body += [rod((s * 0.98, 0.22, 2.20), (s * 1.50, -0.10, 1.35), 0.42, 0.44), rod((s * 1.50, -0.10, 1.35), (s * 1.46, -0.45, 0.92), 0.44, 0.45)]
        body += [rod((s * 0.62, -0.20, 0.52), (s * 1.06, -1.30, 0.52), 0.56, 0.52)]
    f = melt(0.16, *body, *[ell((s * 1.14, -1.62, 0.72), (0.56, 0.34, 0.70)) for s in (-1, 1)])
    belly = ell((0, -0.75, 1.30), (0.80, 0.62, 1.05))
    pads = [ell((s * 1.15, -2.02, 0.70), (0.36, 0.30, 0.46)) for s in (-1, 1)]
    head = melt(0.10, ell((0, 0, 3.66), (1.28, 1.14, 1.14)), *[ell((s * 0.96, 0.12, 4.48), (0.44, 0.26, 0.44)) for s in (-1, 1)], ell((0, -0.98, 3.32), (0.52, 0.36, 0.40)))
    snout = ell((0, -1.12, 3.32), (0.54, 0.42, 0.42))
    ears = [ell((s * 0.97, -0.16, 4.49), (0.27, 0.16, 0.27)) for s in (-1, 1)]
    return fur, cream, f, belly, pads, head, snout, ears


def t_toys():
    parts = Parts("t_toys")
    w, d, h = 5.8, 5.1, 2.62
    teal, light, deep, pale = "#2fa294", "#48b8a8", "#1f7d74", "#6fd0c0"
    c = Clay(sun)
    dx = 0.05
    door = rect(dx - 0.48, 0.16, dx + 0.48, 2.06)
    left, right = rect(-2.42, 0.62, -0.78, 1.86), rect(0.88, 0.62, 2.46, 1.86)
    side = [arch(-1.72, 0.66, -0.52, 2.06, 7), arch(0.52, 0.66, 1.72, 2.06, 7)]
    hull(c, w, d, h, teal, light, {FRONT: [(left, 0.55, None), (right, 0.55, None)], RIGHT: [(q, 0.5, None) for q in side]}, inside=("#e6c48e", "#a9886a"), sides={RIGHT: "#2b998c"})
    for turn, half, long in ((FRONT, d / 2, w), (BACK, d / 2, w), (RIGHT, w / 2, d), (LEFT, w / 2, d)):
        c.at(turn=(0, 0, turn))
        spans = [(-long / 2 - 0.07, long / 2 + 0.07)] if turn != FRONT else [(-long / 2 - 0.07, dx - 0.60), (dx + 0.60, long / 2 + 0.07)]
        for x0, x1 in spans:
            c.box(((x0 + x1) / 2, -half - 0.01, 0.20), (x1 - x0, 0.20, 0.40), teal, 0.05, pale, skip=("+y", "-z"))
        for x in (-long / 2 + 0.08, long / 2 - 0.08):
            c.box((x, -half - 0.02, h / 2 + 0.1), (0.18, 0.12, h - 0.4), light, 0.0, skip=("+y", "+z", "-z"))
        if turn in (BACK, LEFT):
            for x in (0.0,):
                q = arch(x - 0.55, 0.7, x + 0.55, 2.0, 6)
                pane(c, q, -half - 0.012)
                ring_frame(c, q, -half, 0.10, 0.08, "#f0d49a", CREAM_LIGHT, 1)
                c.box((x, -half - 0.06, 0.63), (1.36, 0.18, 0.13), "#f0d49a", 0.03, CREAM_LIGHT, skip=("+y",))
    c.at()
    y = -d / 2
    red, ruby, rose = "#dd4a45", "#b23238", "#f47e74"
    c.box((dx, y + 0.02, 1.13), (1.14, 0.16, 2.10), "#e8c98e", 0.04, CREAM_LIGHT, skip=("+y",))
    c.box((dx, y - 0.05, 1.10), (0.94, 0.12, 1.90), red, 0.03, rose, skip=("+y",))
    for z0, z1 in ((0.28, 0.92),):
        for s in (-1, 1):
            c.box((dx + s * 0.21, y - 0.115, (z0 + z1) / 2), (0.32, 0.05, z1 - z0), ruby, 0.02, rose, skip=("+y",))
    q = [(x + dx, z) for x, z in rect(-0.32, 1.14, 0.32, 1.92, 0.05)]
    pane(c, q, y - 0.125, "#6fb6de", "#d3f0fb")
    ring_frame(c, q, y - 0.11, 0.05, 0.05, rose, "#ffb0a4")
    c.ball((dx + 0.36, y - 0.16, 1.02), 0.06, GOLD_LIGHT, 7, 5)
    c.box((dx, y - 0.34, 0.08), (1.30, 0.62, 0.16), "#c8b39b", 0.04, "#e8d8c4", skip=("-z",))
    for turn, half, rings in ((FRONT, d / 2, (left, right)), (RIGHT, w / 2, side)):
        c.at(turn=(0, 0, turn))
        for q in rings:
            ring_frame(c, q, -half, 0.10, 0.08, "#f0d49a", CREAM_LIGHT, 0 if turn == FRONT else 1)
            c.box(((q[0][0] + q[1][0]) / 2, -half - 0.07, q[0][1] - 0.06), (q[1][0] - q[0][0] + 0.30, 0.22, 0.13), "#f0d49a", 0.03, CREAM_LIGHT, skip=("+y",))
    c.at()
    # toys in the windows
    zz, yy = 0.62, y + 0.28

    def cube(x, z, s, color, turn=0.2):
        c.box((x, yy, z + s / 2), (s, s, s), color, 0.03, mix(color, "#ffffff", 0.4), turn=(0, 0, turn))
        c.at((x, yy, z + s / 2), (0, 0, turn)).face([(-s * 0.22, -s / 2 - 0.006, 0), (0, -s / 2 - 0.006, -s * 0.22), (s * 0.22, -s / 2 - 0.006, 0), (0, -s / 2 - 0.006, s * 0.22)], mix(color, "#ffffff", 0.65), out=(0, -1, 0))
        c.at()
    cube(-1.95, zz, 0.46, "#54b689", 0.15)
    cube(-1.35, zz, 0.44, "#f07a86", -0.2)
    cube(-1.86, zz + 0.46, 0.40, "#f7c544", -0.1)
    striped_ball(c, -1.33, yy, zz + 0.44, 0.21)
    cube(1.38, zz, 0.46, "#54b689", 0.1)
    c.at((1.38, yy, zz + 0.46)).lathe([(0.24, 0.0), (0.0, 0.46)], "#ee5b62", 4, sharp=20)
    c.at()
    striped_ball(c, 2.02, yy, zz, 0.27)
    c.m = Matrix.Rotation(RIGHT, 4, "Z")
    little_bear(c, -1.12, -w / 2 + 0.24, 0.66, 1.35)
    for k, (x, z) in enumerate(((0.82, 0.66), (1.24, 0.66), (1.46, 0.92), (1.02, 1.00), (1.20, 1.36))):
        r = (0.23, 0.21, 0.17, 0.20, 0.17)[k]
        if k % 2:
            c.ball((x, -w / 2 + 0.26, z + r), r, ("#4a9fe0", "#ffc23c", "#ee6f9d")[k % 3], 8, 4, "shine")
        else:
            striped_ball(c, x, -w / 2 + 0.26, z, r)
    c.at()
    n = 13
    awning(c, -0.02, y, h - 0.04, h - 0.54, w - 0.1, 0.54, n, ("#e5534c", "#b23b3a"), ("#ffe9a8", "#dcbf7c"), 0.10)
    parts.add(c, 0.0)
    # the cream board, the round gable with a ribbon, the roof
    c = Clay(sun)
    cream, tan, white = "#f7e0ae", "#dcb878", "#fff2d2"
    rw, rd = w + 0.34, d + 0.34
    lay(c, rounded(rw - 0.16, rd - 0.16, 0.08, 2), h - 0.02, h + 0.80, cream, 0.0, hole=rounded(rw - 0.72, rd - 0.72, 0.06, 2), top=False)
    lay(c, rounded(rw, rd, 0.10, 2), h - 0.06, h + 0.12, tan, 0.05, white, top=False)
    lay(c, rounded(rw + 0.04, rd + 0.04, 0.12, 2), h + 0.72, h + 0.94, tan, 0.06, white, hole=rounded(rw - 0.72, rd - 0.72, 0.06, 2))
    floor = h + 0.70
    planks(c, -rw / 2 + 0.34, -rd / 2 + 0.34, rw / 2 - 0.34, rd / 2 - 0.34, floor, ("#d9b98a", "#d2b080", "#dfc196"), 0.7)
    gx, gz, gr = -0.45, h + 0.72, 0.96
    front = -rd / 2
    line = [(gx - gr - 0.34, h + 0.94), (gx - gr - 0.14, h + 0.97), (gx - gr + 0.02, h + 1.04)] + [(gx - gr * math.cos(t) * 0.94, gz + 0.96 * math.sin(t) + 0.06) for t in [0.40 + (math.pi - 0.80) * k / 8 for k in range(9)]] + [(gx + gr - 0.02, h + 1.04), (gx + gr + 0.14, h + 0.97), (gx + gr + 0.34, h + 0.94)]
    c.block([(line[0][0], h + 0.10), (line[-1][0], h + 0.10), *line[::-1]], front - 0.05, front + 0.32, cream, tan, bevel=0.0)
    c.tube([(x, front - 0.02, z) for x, z in line], 0.085, white, 5, up=(0, 1, 0))
    ribbon = [(-0.66, 0.02), (-0.56, -0.17), (-0.36, -0.10), (0.0, -0.16), (0.36, -0.10), (0.56, -0.17), (0.66, 0.02), (0.55, 0.20), (0.40, 0.15), (0.0, 0.10), (-0.40, 0.15), (-0.55, 0.20)]
    c.at((gx, front - 0.05, h + 0.66)).block([(x * 1.02, z * 1.15) for x, z in ribbon], -0.09, 0.0, "#4bb9a4", "#2c8c80", back=False, bevel=0.03, edge="#86dccb")
    for s in (-1, 1):  # its rolled ends
        c.ball((s * 0.62, -0.05, 0.03), (0.13, 0.08, 0.19), "#5fc9b5", 7, 3)
    c.ball((0, -0.03, 0.34), (0.22, 0.10, 0.24), "#e39a4a", 10, 6)
    c.at()
    for x0, x1, m in ((-rw / 2 + 0.12, gx - 0.86, 5), (gx + 0.86, rw / 2 - 0.12, 7)):
        bunting(c, (x0, front - 0.03, h + 0.68), (x1, front - 0.03, h + 0.68), 0.16, ("#ee5b62", "#4bb9a4", "#ffc23c"), m, 0.21)
    for turn in (RIGHT, LEFT):
        c.at(turn=(0, 0, turn))
        for a, b in ((-rd / 2 + 0.12, 0.0), (0.0, rd / 2 - 0.12)):
            bunting(c, (a, -rw / 2 - 0.03, h + 0.68), (b, -rw / 2 - 0.03, h + 0.68), 0.16, ("#4bb9a4", "#ffc23c", "#ee5b62"), 6, 0.21)
    c.at()
    top, x, yb = h + 0.94, rw / 2 - 0.17, rd / 2 - 0.17
    drift(c, [(-x, 1.6, top), (-x, -yb, top), (gx - 1.45, -yb, top)], 0.25, 0.14, 0.7, 0.32)
    drift(c, [(gx + 1.30, -yb, top), (x, -yb, top), (x, -0.9, top)], 0.26, 0.15, 2.1)
    drift(c, [(x, 0.2, top), (x, yb, top), (-0.2, yb, top)], 0.25, 0.14, 1.4, 0.32)
    parts.add(c, h - 0.06)
    # the bear
    fur, creamy, f, belly, pads, head, snout, ears = bear_parts()
    place = Matrix.Translation((0.0, 0.42, floor - 0.02)) @ Matrix.Rotation(0.22, 4, "Z")
    seam = "#8a5228"

    def furry(p, n_, col):
        t = wave(p, 6.0) * 0.5 + wave(p, 13.0, 2.0) * 0.5
        return mix(mix(mix(col, "#5a2f1c", 0.30 * max(0.0, -n_.z) + 0.10 * (1 - t)), "#ffd9a0", 0.16 * t), "#fff0d0", 0.16 * max(0.0, n_.z))

    def touch(g, x, z):
        """Where the skin is, looked at from the front."""
        ys = np.linspace(-2.6, 0.5, 400)
        v = g(np.stack([np.full(400, x), ys, np.full(400, z)], 1))
        k = int(np.argmax(v < 0))
        return Vector((x, float(ys[k]), z))

    def stitches(c, g, pts, r=0.018):
        for a, b in zip(pts[::2], pts[1::2]):
            p, q = touch(g, *a), touch(g, *b)
            c.tube([p + Vector((0, -0.004, 0)), q + Vector((0, -0.004, 0))], r, seam, 3)
    c = Clay(furry)
    c.m = place
    c.piece(skin(f, (-2.1, -2.15, -0.12), (2.1, 1.55, 2.95), 0.115, 1000, fur, [(belly, creamy), *[(q, creamy) for q in pads]]))
    stitches(c, f, [(0.02, 0.55 + 0.15 * k) for k in range(12)])
    for s in (-1, 1):
        for k in range(4):  # toes
            t = -0.55 + 0.37 * k
            a = touch(f, s * 1.15 + 0.40 * math.sin(t), 0.86 + 0.42 * math.cos(t))
            c.tube([a + Vector((0, -0.005, 0)), a + Vector((0.05 * math.sin(t), 0.06, 0.13 * math.cos(t)))], [0.022, 0.016], seam, 3)
        for sx, sy, sz, at, tilt, seed in ((0.34, 0.38, 0.13, (s * 1.22, 0.14, 2.46), (0.0, s * 0.72, 0), s), (0.24, 0.17, 0.10, (s * 1.12, -1.55, 1.40), (0.1, 0, 0), s * 2)):
            if s < 0 or sz > 0.11:
                zs_ = np.linspace(3.2, 0.5, 300)
                high = float(zs_[int(np.argmax(f(np.stack([np.full(300, at[0]), np.full(300, at[1]), zs_], 1)) < 0))])
                c.m = place @ Matrix.Translation((at[0], at[1], high - 0.03)) @ Matrix.Rotation(tilt[1], 4, "Y") @ Matrix.Rotation(tilt[0], 4, "X")
                c.snow((0, 0, 0), (sx, sy, sz), seed, 10)
                c.m = place
    parts.add(c, floor - 0.03)
    c = Clay(furry)
    c.m = place
    c.piece(skin(head, (-1.6, -1.6, 2.4), (1.6, 1.3, 5.1), 0.10, 860, fur, [(snout, creamy), *[(q, "#e3b27c") for q in ears]]))
    stitches(c, head, [(0.0, 3.86 + 0.10 * k) for k in range(8)])
    for s in (-1, 1):
        p = touch(head, s * 0.46, 3.74)
        c.ball(tuple(p + Vector((0, 0.02, 0))), (0.125, 0.075, 0.155), "#2a1a18", 9, 5, "shine", rot=(0, 0, s * 0.35))
        c.ball(tuple(p + Vector((0.045 - 0.01 * s, -0.052, 0.055))), (0.042, 0.025, 0.048), "#ffffff", 6, 4, "shine")
        c.ball(tuple(p + Vector((-0.04, -0.05, -0.05))), (0.02, 0.014, 0.024), "#b98a70", 5, 3, "shine")
        q = touch(head, s * 0.80, 3.40)  # rosy cheeks
        c.ball(tuple(q + Vector((-s * 0.02, 0.05, 0))), (0.17, 0.07, 0.12), "#d98458", 7, 3, rot=(0, 0, s * 0.72))
        line = [touch(head, s * x, z) + Vector((0, -0.008, 0)) for x, z in ((0.0, 3.17), (0.06, 3.10), (0.15, 3.085), (0.24, 3.13), (0.29, 3.20))]
        c.tube(line, [0.024, 0.024, 0.024, 0.022, 0.014], "#5a3020", 4)
    c.tube([touch(head, 0, z) + Vector((0, -0.008, 0)) for z in (3.36, 3.26, 3.17)], 0.022, "#5a3020", 4)
    p = touch(head, 0, 3.46)
    c.ball(tuple(p + Vector((0, 0.0, 0.0))), (0.19, 0.12, 0.125), "#4a2a22", 10, 7, "shine")
    c.ball(tuple(p + Vector((-0.05, -0.095, 0.055))), (0.06, 0.03, 0.03), "#c9a596", 6, 4, "shine")
    c.shade = sun
    # the scarf
    stripes = ("#e04848", "#ffc93c")
    m = 22
    pts = [(1.02 * math.sin(TAU * k / m), 0.12 - 0.98 * math.cos(TAU * k / m), 2.62 + 0.03 * math.sin(3 * TAU * k / m)) for k in range(m)]
    c.tube(pts, 0.25, [stripes[k % 2] for k in range(m)], 7, closed=True, wide=0.8)
    hang = [(0.42, -1.02, 2.62), (0.44, -1.10, 2.30), (0.47, -1.08, 2.00), (0.50, -1.02, 1.70), (0.52, -0.98, 1.42)]
    ys = [min(p[1], touch(f, p[0], p[2]).y - 0.09) for p in hang]
    for k in range(4):
        a, b = Vector((hang[k][0], ys[k] - 0.06, hang[k][2])), Vector((hang[k + 1][0], ys[k + 1] - 0.06, hang[k + 1][2]))
        for i in range(2):
            p, q = a + (b - a) * i / 2, a + (b - a) * (i + 1) / 2
            way = q - p
            c.box(tuple((p + q) / 2), (0.52, 0.16, way.length + 0.02), stripes[i], 0.04, skip=("+y",), turn=(-math.atan2(way.y, -way.z), 0, 0))
    e = Vector((hang[-1][0], ys[-1] - 0.06, hang[-1][2]))
    for k in range(5):
        x = e.x - 0.20 + 0.10 * k
        c.stick((x, e.y, e.z), (x + 0.01 * (k - 2), e.y - 0.01, e.z - 0.20), 0.038, stripes[k % 2], 5, 0.030)
    c.ball((0.42, -1.10, 2.60), (0.27, 0.16, 0.23), stripes[0], 8, 5)
    for s in (-1, 1):
        c.m = place @ Matrix.Translation((s * 1.0, 0.12, 4.88)) @ Matrix.Rotation(s * 0.22, 4, "Y")
        c.snow((0, 0, -0.03), (0.33, 0.24, 0.12), s + 1, 10)
        c.m = place
    c.at()
    parts.add(c, floor + 2.0)


TOWN = {f.__name__: f for f in (t_aquarium, t_pizza, t_wheel, t_treehouse, t_stars, t_toys)}

if __name__ == "__main__":
    build(TOWN, EXTRA)
