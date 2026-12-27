"""The things of the kart race (docs/references/kart_things.jpg, kart_powers.jpg): assets/models/kart/{gate,lights,cube,strip,tires,arrow,podium,cup,chili,
snowball,puddle,magnet,cloud,rainbow}.glb. Metres, Z up, the front is -Y (in the game +Z, on the road: the way of driving; the racers see the back, +Y).
Usage: tools/blender/build.sh "kart_things.py [name ...]" """
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import football_things as F  # noqa: E402
from football_things import GOLD, ICE, ICE_DARK, ICE_LIGHT, SNOW, blob, gold, heap, icy, log, plate, star, tube, turned  # noqa: E402,F401
from shapes import _object, linear, reset, sheet  # noqa: E402
from slide_kit import M, box, put  # noqa: E402
from stadium_snow import C, OUT, TAU, flag_cloth, group, mix, paint, raw, smooth  # noqa: E402

INK = "#26344f"


def cap(size, at, seed=0.0):
    """Snow lying on something."""
    def bump(p, n, c):
        return mix(c, "#cfe3f7", 0.5 * smooth(0.2, -0.6, n.z))
    return paint(blob("snow", size, at, M(C(SNOW)), around=14, rings=7), "paint", bump, 0.6)


def block(size, at, color=ICE, turn=0.0, roll=0.0):
    """A block of ice with soft edges: a box whose middle is lighter."""
    parts = [paint(box(size, (0, 0, 0), C(color)), "ice", icy, 0.6)]
    x, y, z = size
    for s in (-1, 1):
        parts.append(paint(box((x * 0.70, 0.02, z * 0.66), (0, s * (y / 2 + 0.005), 0), C(ICE_LIGHT)), "ice", lambda p, n, c: mix(c, ICE, 0.75 * smooth(-0.1, 0.3, math.sin(p.x * 2.2 + p.z * 2.6))), 0.3))
    for p in parts:
        put(p, at, turn, 1.0, 0, roll)
    return parts


# --- on and beside the road ---

def gate():
    """17.6 m between the posts, 7 m to the arch."""
    parts = []
    for s in (-1, 1):
        x = 8.9 * s
        parts += [heap((1.9, 1.7, 0.45), (x, 0, -0.05), s, 16)]
        for k in range(4):
            wide = 1.9 - 0.12 * k
            parts += block((wide, wide, 1.62), (x + 0.04 * (-1) ** k, 0, 0.75 + k * 1.64), ICE if k % 2 else "#9ed4ef", 0.05 * (-1) ** k)
        parts += [cap((1.12, 1.12, 0.42), (x, 0, 6.95)), cap((0.5, 0.5, 0.3), (x - 0.7 * s, 0.6, 6.75))]
    n = 9
    for k in range(n):  # the arch
        a = -0.92 + 1.84 * (k + 0.5) / n
        x, z = 10.2 * math.sin(a), 8.85 - 10.2 * (1 - math.cos(a)) * 0.62
        parts += block((2.02, 1.25, 1.15), (x, 0, z), ICE if k % 2 else "#9ed4ef", 0.0, a * 0.62)
        parts.append(cap((1.08, 0.72, 0.26), (x + 0.4 * math.sin(a), 0, z + 0.62)))
    squares = []
    for i in range(20):  # the chequered band on both sides
        for j in range(2):
            x = -7.6 + i * 0.8
            for s in (-1, 1):
                squares.append(paint(box((0.8, 0.05, 0.62), (x, s * 0.42, 6.35 - 0.62 * j - 0.012 * (x / 1.5) ** 2 * -1), C(INK if (i + j) % 2 else "#ffffff")), "paint", None, 0.35))
    parts += squares
    for s in (-1, 1):
        parts.append(paint(log((0.25 * s, 0, 9.2), (1.55 * s, 0, 11.3), 0.075, C("#6b7690"), 7), "ice"))
        parts.append(paint(blob("knob", (0.14, 0.14, 0.14), (1.58 * s, 0, 11.35), M(C(GOLD)), around=8, rings=6), "gold", gold, 0.4))
        cloth = []
        for i in range(4):
            for j in range(3):
                q = [((i + a) * 0.42, (j + b) * 0.42) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
                pts = [(0.95 * s + s * u + 0.10 * s * v, -(0.10 * math.sin(u * 3.2)), 10.05 + v * 0.95 + 0.10 * math.sin(u * 2.5)) for u, v in q]
                col = [linear(INK if (i + j) % 2 else "#ffffff")] * 4
                pts = [(x, z, -y) for x, y, z in pts]
                cloth.append(raw(pts, [(0, 1, 2, 3)], col, "paint", soft=False))
                cloth.append(raw([(x, y, z - 0.02) for x, y, z in pts], [(3, 2, 1, 0)], col, "paint", soft=False))
        parts += cloth
    group("Gate", parts)


def lights():
    """A post with three lamps which look back at the racers; Red, Yellow and Green are the burning ones."""
    parts = [heap((0.85, 0.75, 0.3), (0, 0, -0.03), 1.0, 14), paint(log((0, 0, 0), (0, 0, 4.3), 0.17, C("#a5683c"), 9), "paint", lambda p, n, c: mix(c, "#7d4a2b", 0.6 * (math.sin(p.z * 7 + n.x * 4) > 0.4)))]
    parts += [cap((0.27, 0.27, 0.2), (0, 0, 4.36)), paint(box((0.95, 0.5, 2.5), (0, 0.32, 2.95), C("#55657f")), "ice", None, 0.6), paint(box((1.05, 0.42, 2.6), (0, 0.27, 2.95), C("#3b4860")), "ice", None, 0.6)]
    parts.append(cap((0.62, 0.42, 0.18), (0, 0.32, 4.26)))
    for k, (name, on, off) in enumerate((("Red", "#ff4a45", "#6d2f36"), ("Yellow", "#ffd22e", "#6f5a2c"), ("Green", "#4dea6c", "#285c3c"))):
        z = 3.75 - k * 0.80
        parts.append(paint(blob("lamp", (0.30, 0.10, 0.30), (0, 0.58, z), M(C(off)), around=16, rings=8), "ice", None, 0.3))
        hood = [(0.36 * math.cos(a), 0.75, z + 0.36 * math.sin(a)) for a in np.linspace(0.05, math.pi - 0.05, 9)]
        parts.append(paint(tube("hood", hood, 0.05, M(C("#2c3850")), around=6, steps=1, wide=3.2, up=(0, 1, 0.01)), "ice", None, 0.6))
        lit = [paint(blob("on", (0.31, 0.14, 0.31), (0, 0.59, z), M(C(on)), around=16, rings=8), "glow", lambda p, n, c, on=on, z=z: mix(on, "#ffffff", 0.75 * smooth(0.2, 0.0, math.hypot(p.x + 0.07, p.z - z - 0.08))), 0)]
        group(name, lit)
    group("Post", parts)


def cube():
    """A present: a star in a cube of ice, 1.5 m, its origin in the middle."""
    s = 0.72

    def pane(p, n, c):
        return mix("#7fd0f7", "#f2fcff", 0.65 * smooth(-0.5, 0.9, p.z / s * 0.5 - 0.4 * p.x / s + 0.2 * p.y))
    glass = [paint(box((2 * s, 2 * s, 2 * s), (0, 0, 0), C("#bfe6fa")), "glass", pane, 0.2)]
    parts = []
    for k in range(4):
        for a, b in (((s, s, -s), (s, s, s)), ((-s, s, s), (s, s, s)), ((-s, s, -s), (s, s, -s))):
            parts.append(put(paint(tube("edge", [a, b], 0.055, M(C("#c8edfc")), around=6, steps=1, up=(0.3, 0.2, 0.9)), "ice", None, 0.4), (0, 0, 0), k * math.pi / 2))
        for z in (-s, s):
            parts.append(put(paint(blob("corner", (0.085, 0.085, 0.085), (s, s, z), M(C("#e9f9ff")), around=7, rings=5), "ice", None, 0.4), (0, 0, 0), k * math.pi / 2))
        parts.append(put(paint(box((0.10, 0.01, 0.42), (-0.42, -s - 0.012, 0.30), C("#ffffff")), "glow", None, 0), (0, 0, 0), k * math.pi / 2))
    group("Ice", parts)
    group("Star", [star(0.62, 0.26, "#ff9000", "#ffe838")])
    group("Glass", glass)
    bpy.data.materials["glass"].node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.11


def strip():
    """4.2 m wide, 3.2 m long, the arrows point forward."""
    parts = []
    parts.append(paint(box((4.3, 3.3, 0.05), (0, 0, 0.0), C("#9fb0cc")), "ice", None, 0.5))
    w, l = 2.0, 1.5
    verts, colors, faces = [], [], []
    for i, y in enumerate((-l, 0, l)):  # forward = Godot +z
        verts += [(-w, 0.045, y), (w, 0.045, y)]
        colors += [linear(("#0b4f93", "#1280c4", "#2fb6ea")[i])] * 2
    faces = [(0, 2, 3, 1), (2, 4, 5, 3)]
    parts.append(raw(verts, faces, colors, "glow"))

    def flat(q, color, y):
        n = sum(q[i][0] * q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0] * q[i][1] for i in range(len(q)))
        q = q if n < 0 else q[::-1]
        return raw([(x, y, z) for x, z in q], [tuple(range(len(q)))], [linear(color)] * len(q), "glow")
    for k in range(3):
        z = -1.32 + k * 0.92
        for g, color, y in ((0.09, "#35d6ff", 0.055), (0.0, "#e6fdff", 0.062)):
            for s in (-1, 1):
                parts.append(flat([(s * (1.45 + g), z - g), (s * (1.45 + g), z + 0.42 + g * 0.6), (0, z + 0.98 + g * 1.4), (0, z + 0.52 - g * 1.4)], color, y))
    for s in (-1, 1):
        parts.append(flat([(s * w, -l), (s * (w - 0.09), -l), (s * (w - 0.09), l), (s * w, l)], "#8ff0ff", 0.058))
    group("Strip", parts)


def tires():
    parts = []
    for k, (color, dark, x, y) in enumerate((("#e8505a", "#b8323f", 0, 0), ("#ffc93c", "#d99a1c", 0.12, -0.05), ("#4a78c8", "#2f5597", -0.06, 0.04))):
        z = 0.38 + k * 0.62
        ring = [(0.62 * math.cos(a), 0.62 * math.sin(a), 0) for a in np.linspace(0, TAU, 20, endpoint=False)]
        parts.append(paint(tube("tire", ring, 0.33, M(C(color)), around=10, steps=1, closed=True), "ice",
                           lambda p, n, c, d=dark: mix(c, d, 0.75 * (math.hypot(p.x, p.y) > 0.86 and math.sin(math.atan2(p.y, p.x) * 20 + abs(p.z) * 9) > 0.1)), 0.7))
        put(parts[-1], (x, y, z))
    parts += [cap((0.80, 0.34, 0.15), (-0.06, 0.42, 2.0)), cap((0.34, 0.60, 0.13), (-0.62, 0.05, 1.98)), cap((0.32, 0.36, 0.12), (0.5, -0.12, 1.97)), heap((1.45, 1.3, 0.14), (0, 0, -0.02), 2.0, 16)]
    group("Tires", parts)


def arrow():
    """A sign as high as a kart with its penguin; it points to +X and looks forward (-Y)."""
    parts = [heap((0.95, 0.8, 0.32), (0, 0, -0.03), 3.0, 14), paint(log((0, 0.12, 0), (0, 0.12, 3.5), 0.16, C("#a5683c"), 9)), cap((0.26, 0.26, 0.2), (0, 0.12, 3.55))]
    out = [(-1.45, 1.75), (0.35, 1.75), (0.35, 1.28), (1.6, 2.25), (0.35, 3.22), (0.35, 2.75), (-1.45, 2.75)]
    for grow, y0, y1, color in ((0.0, -0.16, 0.12, "#e79a16"), (-0.12, -0.20, 0.0, "#ffd23c")):
        mid = (0.0, 2.25)
        pts = [(mid[0] + (x - mid[0]) * (1 + grow), mid[1] + (z - mid[1]) * (1 + grow)) for x, z in out]
        n = len(pts)
        for y in (y0, y1):
            q = [(x, y, z) for x, z in pts]
            part = _object("face", q, [(0, 1, 5, 6), (2, 3, 4), (1, 2, 4, 5)], M(C(color)))
            for p in part.data.polygons:
                if (p.normal.y > 0) != (y > -0.1):
                    p.flip()
            parts.append(paint(part, "ice", None, 0.4))
        side = _object("side", [(x, y, z) for y in (y0, y1) for x, z in pts], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], M(C(color)))
        for p in side.data.polygons:
            p.use_smooth = False
        parts.append(paint(side, "ice", None, 0.6))
    parts += [cap((0.75, 0.24, 0.13), (-0.75, -0.02, 2.80)), cap((0.30, 0.2, 0.09), (-0.2, -0.05, 2.78))]
    group("Arrow", parts)


def podium():
    """Tops at 1.45, 1.0 and 0.75 m, 1.75 m apart; the first in the middle, the second on the left of who looks at them."""
    parts = [paint(turned([(0, 0), (3.3, 0.0), (3.36, 0.06), (3.34, 0.22), (3.2, 0.26), (0, 0.26)], C("#8fcdee"), 32), "ice", icy, 0.6)]
    for x, tall, r in ((0, 1.45, 0.98), (-1.75, 1.0, 0.92), (1.75, 0.75, 0.92)):
        parts.append(paint(put(turned([(r * 0.96, 0.2), (r, 0.3), (r, tall - 0.12), (r * 0.94, tall - 0.06), (0, tall - 0.05)], C("#a9dcf5"), 20), (x, 0, 0)), "ice",
                           lambda p, n, c: mix(icy(p, n, c), "#eafaff", 0.45 * (math.sin(p.x * 5 + p.z * 4) > 0.5)), 0.6))
        parts.append(put(paint(sheet("snow", lambda u, v, r=r: ((r + 0.05) * (1.0 if v < 0.99 else 0.0) * math.cos(TAU * u), (r + 0.05) * (1.0 if v < 0.99 else 0.0) * math.sin(TAU * u),
                                                             (-0.10 - 0.10 * max(0.0, math.sin(TAU * u * 5)) if v < 0.3 else 0.0)), 30, 2, M(C(SNOW)), closed=True), "paint", None, 0.6), (x, 0, tall)))
    for x, z, text in ((0, 0.78, 1), (-1.75, 0.55, 2), (1.75, 0.45, 3)):
        r = 0.98 if x == 0 else 0.92
        color, light = (("#ffb31a", "#ffe98a"), ("#c3d0de", "#ffffff"), ("#e08d4c", "#ffcf9e"))[text - 1]
        parts.append(put(star(0.30, 0.08, color, light, "ice"), (x, -r - 0.02, z)))
        for k in range(text):
            parts.append(paint(blob("dot", (0.05, 0.03, 0.05), (x + (k - (text - 1) / 2) * 0.17, -r - 0.10 + 0.04 * abs(k - (text - 1) / 2), z), M(C(INK)), around=7, rings=5), "ice", None, 0))
    group("Podium", parts)


def cup():
    """The football cup with a wheel on it."""
    def wheel(*_args, **_more):
        parts = [paint(put(turned([(0.0, 0.0), (0.05, 0.03), (0.055, 0.045), (0.07, 0.02), (0.115, 0.02), (0.13, 0.05), (0.17, 0.045), (0.18, 0.0)], C("#2c313d"), 20), (0, 0, 0), 0, 1.0, math.pi / 2), "ice",
                       lambda p, n, c: np.array(linear(GOLD if math.hypot(p.x, p.z) < 0.118 else "#2c313d")), 0.4)]
        for k in range(5):
            a = TAU * k / 5
            parts.append(paint(log((0, -0.045, 0), (0.12 * math.cos(a), -0.045, 0.12 * math.sin(a)), 0.016, C("#fff0a0"), 5), "gold", None, 0.2))
        from shapes import join
        join(parts[0], parts[1:])
        return parts[0]
    old, F.star = F.star, wheel
    F.cup()
    F.star = old


# --- powers ---

def eyes(parts, x, y, z, r, brow=0.0, lift=0.0):
    for s in (-1, 1):
        parts.append(paint(blob("eye", (r, r * 0.45, r * 1.2), (x * s, y, z), M(C(INK)), around=9, rings=6), "ice", None, 0))
        parts.append(paint(blob("shine", (r * 0.36, r * 0.2, r * 0.4), (x * s - r * 0.3, y - r * 0.38, z + r * 0.45), M(C("#ffffff")), around=6, rings=4), "ice", None, 0))
        if brow:
            parts.append(paint(tube("brow", [(s * (x - r * 1.3), y - 0.02, z + r * 1.0 + lift), (s * (x + r * 1.2), y + 0.02, z + r * 2.2 + lift)], brow, M(C(INK)), around=5, steps=1), "ice", None, 0))


def chili():
    """A rocket of hot pepper, 1.3 m, it flies forward (-Y)."""
    red = "#f0352b"
    prof = [(0.0, 0.70), (0.07, 0.66), (0.15, 0.55), (0.235, 0.30), (0.27, 0.05), (0.255, -0.20), (0.20, -0.36), (0.0, -0.38)]
    parts = [put(paint(turned([(r, z) for r, z in prof[::-1]], C(red), 14), "ice", lambda p, n, c: mix(c, "#ff9a80", 0.65 * smooth(0.55, 0.95, math.cos(math.atan2(n.y, n.x) - 1.57))), 0.7), (0, 0, 0), 0, 1.0, math.pi / 2)]
    parts.append(paint(tube("stalk", [(0, -0.62, 0), (0, -0.76, 0.05), (0, -0.88, 0.14)], [0.07, 0.045, 0.055], M(C("#4aa83c")), around=7, steps=2), "ice"))
    for k in range(5):
        a = TAU * k / 5
        parts.append(paint(blob("leaf", (0.06, 0.16, 0.05), (0.10 * math.cos(a), -0.60, 0.10 * math.sin(a)), M(C("#57b944")), around=6, rings=4), "ice"))
    parts.append(paint(put(turned([(0.0, 0.0), (0.17, 0.0), (0.20, 0.14), (0.0, 0.10)], C("#8d98ab"), 12), (0, 0.36, 0), 0, 1.0, -math.pi / 2), "ice"))
    for k in range(4):
        a = TAU * k / 4 + math.pi / 4
        fin = plate([(0.20, 0.0), (0.46, -0.30), (0.46, -0.52), (0.22, -0.36)], 0.035, "ice", "#d3241f", None)  # x out, z = forward
        parts.append(put(put(fin, (0, 0, 0), 0, 1.0, math.pi / 2), (0, 0, 0), 0, 1.0, 0, a))
    flame = [paint(put(turned([(0.0, 0.0), (0.16, 0.05), (0.19, 0.20), (0.10, 0.55), (0.0, 0.85)], C("#ff8a1e"), 10), (0, 0.44, 0), 0, 1.0, -math.pi / 2), "glow", lambda p, n, c: mix("#ffe45a", "#ff6a14", smooth(0.45, 1.1, p.y)), 0),
             paint(put(turned([(0.0, 0.0), (0.09, 0.05), (0.10, 0.18), (0.0, 0.55)], C("#fff6b8"), 8), (0, 0.44, 0.09), 0, 1.0, -math.pi / 2), "glow", None, 0)]
    group("Chili", parts)
    group("Flame", flame)


def snowball():
    """The grumpy one: 0.75 m radius around the origin."""
    def bumpy(p, n, c):
        k = math.sin(p.x * 7 + p.z * 5) * math.sin(p.y * 8 - p.z * 6 + 1)
        return mix(c, "#b9d5f0", 0.42 * smooth(0.1, 0.8, k) + 0.3 * smooth(0.0, -0.9, n.z))
    ball = blob("ball", (0.75, 0.75, 0.75), (0, 0, 0), M(C(SNOW)), around=18, rings=12)
    for v in ball.data.vertices:
        p = v.co
        v.co = p * (1 + 0.035 * math.sin(p.x * 9 + p.z * 4) + 0.03 * math.sin(p.y * 10 - p.z * 7))
    parts = [paint(ball, "paint", bumpy, 0.4)]
    eyes(parts, 0.24, -0.70, 0.14, 0.105, 0.05, 0.03)
    parts.append(paint(tube("mouth", [(x, -0.74 + 0.25 * x * x, -0.20 - 1.6 * x * x) for x in np.linspace(-0.2, 0.2, 6)], 0.032, M(C(INK)), around=5, steps=1), "ice", None, 0))
    for s in (-1, 1):
        parts.append(paint(blob("cheek", (0.10, 0.03, 0.065), (0.42 * s, -0.60, -0.06), M(C("#a9cdf2")), rot=(0, 0, 0.6 * s), around=8, rings=5), "paint", None, 0))
    group("Snowball", parts)


def puddle():
    def shape(u, v, big, up):
        r = big * (1 - v) * (1 + 0.13 * math.sin(TAU * u * 3 + 0.6) + 0.07 * math.sin(TAU * u * 5))
        return r * math.cos(TAU * u), r * 0.85 * math.sin(TAU * u), up
    parts = []
    for big, up, color, light in ((1.45, 0.02, "#5fb8e6", "#5fb8e6"), (1.30, 0.03, "#9adcf8", "#d3f3ff")):
        part = sheet("water", lambda u, v, b=big, h=up: shape(u, v, b, h), 24, 3, M(C(color)), closed=True)
        if sum(p.normal.z for p in part.data.polygons) < 0:
            part.data.flip_normals()
        parts.append(paint(part, "ice", lambda p, n, c, a=color, b=light: mix(a, b, smooth(1.0, 0.2, math.hypot(p.x, p.y))), 0))
    for x, y, r in ((1.35, -0.75, 0.16), (-1.45, 0.65, 0.13), (-1.2, -0.85, 0.10)):
        parts.append(paint(blob("drop", (r, r * 0.8, 0.03), (x, y, 0.02), M(C("#9adcf8")), around=9, rings=4), "ice", None, 0.2))
    fish = "#ff9430"
    body = [paint(blob("fish", (0.36, 0.52, 0.36), (0, 0, 0.42), M(C(fish)), around=14, rings=10), "ice", lambda p, n, c: mix(mix(c, "#ffd79a", 0.7 * smooth(0.0, -0.7, n.z)), "#e06a14", 0.35 * (math.sin(p.y * 16) * math.sin(p.x * 14 + p.z * 14) > 0.45 and p.y > -0.12)), 0.5)]
    for s in (-1, 1):
        body.append(paint(blob("white", (0.115, 0.06, 0.13), (0.17 * s, -0.40, 0.56), M(C("#ffffff")), rot=(0, 0, 0.35 * s), around=10, rings=6), "ice", None, 0.1))
        body.append(paint(blob("eye", (0.062, 0.04, 0.078), (0.165 * s, -0.45, 0.56), M(C(INK)), rot=(0, 0, 0.35 * s), around=8, rings=5), "ice", None, 0))
        body.append(paint(blob("fin", (0.20, 0.10, 0.05), (0.42 * s, 0.02, 0.30), M(C("#ff7a1a")), rot=(0, -0.5 * s, 0.4 * s), around=7, rings=4), "ice"))
        body.append(paint(blob("tail", (0.07, 0.26, 0.17), (0.0, 0.66, 0.50 + 0.15 * s), M(C("#ff7a1a")), rot=(0.7 * s, 0, 0), around=7, rings=5), "ice"))
    body.append(paint(blob("mouth", (0.10, 0.05, 0.075), (0, -0.50, 0.36), M(C("#8c2a1c")), around=8, rings=5), "ice", None, 0))
    body.append(paint(blob("back", (0.05, 0.24, 0.17), (0, 0.05, 0.76), M(C("#ff7a1a")), around=7, rings=5), "ice"))
    for a in np.linspace(0, TAU, 7, endpoint=False):
        body.append(paint(blob("splash", (0.06, 0.06, 0.12), (0.62 * math.cos(a), 0.62 * math.sin(a), 0.12 + 0.08 * math.sin(a * 3)), M(C("#dff6ff")), around=6, rings=4), "ice", None, 0.2))
    group("Water", parts)
    group("Fish", body)


def magnet():
    """A horseshoe in the plane XZ, 1.2 m, its ends up."""
    way = [(-0.40, 0.55), (-0.40, 0.25)] + [(0.40 * math.cos(a), 0.40 * math.sin(a)) for a in np.linspace(math.pi, TAU, 9)] + [(0.40, 0.25), (0.40, 0.55)]
    parts = [paint(tube("red", [(x, 0, z) for x, z in way], 0.155, M(C("#f03a36")), around=10, steps=2, up=(0, 1, 0)), "ice", lambda p, n, c: mix(c, "#ff9d92", 0.6 * smooth(0.5, 0.95, n.x * -0.5 + n.z * 0.7)), 0.7)]
    for s in (-1, 1):
        parts.append(paint(log((0.40 * s, 0, 0.50), (0.40 * s, 0, 0.82), 0.168, C("#dfe6ef"), 10), "ice", None, 0.7))
        parts.append(paint(blob("end", (0.165, 0.165, 0.03), (0.40 * s, 0, 0.82), M(C("#f4f8fc")), around=10, rings=4), "ice", None, 0.3))
        bolt = [(0.30 * s, 1.24), (0.42 * s, 1.24), (0.36 * s, 1.12), (0.46 * s, 1.12), (0.30 * s, 0.93), (0.35 * s, 1.07), (0.25 * s, 1.07)]
        parts.append(plate(bolt, 0.03, "glow", "#ffe04a", None))
    group("Magnet", parts)


def cloud():
    """A friendly cloud 1.7 m wide which snows on somebody; the origin in its middle."""
    def soft(p, n, c):
        return mix(c, "#9db9dc", 0.75 * smooth(0.1, -0.9, n.z))
    parts = [paint(blob("puff", (r, r * 0.8, r * k), (x, y, z), M(C("#eef5fd")), around=14, rings=9), "paint", soft, 0.3)
             for x, y, z, r, k in ((0, 0, 0.05, 0.50, 0.95), (-0.45, 0.02, -0.06, 0.36, 0.9), (0.45, 0.02, -0.04, 0.38, 0.9), (0.2, 0.08, 0.22, 0.34, 1.0), (-0.72, 0, -0.14, 0.22, 0.9), (0.74, 0, -0.14, 0.23, 0.9))]
    for front in (-1, 1):  # a face for those behind, too
        face = []
        eyes(face, 0.17, -0.40, 0.06, 0.062)
        face.append(paint(tube("smile", [(x, -0.415, -0.10 + 1.7 * x * x) for x in np.linspace(-0.12, 0.12, 6)], 0.018, M(C(INK)), around=5, steps=1), "ice", None, 0))
        for s in (-1, 1):
            face.append(paint(blob("cheek", (0.065, 0.02, 0.042), (0.30 * s, -0.375, -0.06), M(C("#ffadb6")), around=7, rings=4), "paint", None, 0))
        for p in face:
            parts.append(put(p, (0, 0, 0), 0 if front < 0 else math.pi))
    group("Cloud", parts)
    flakes = []
    rng = np.random.default_rng(3)
    for k in range(12):
        x, y, z = rng.uniform(-0.75, 0.75), rng.uniform(-0.45, 0.45), -0.5 - k * 0.085
        for a in range(3):
            t = a * math.pi / 3
            flakes.append(put(paint(box((0.17, 0.025, 0.035), (0, 0, 0), C("#ffffff")), "glow", None, 0), (x, y, z), 0, 1.0, 0, t))
    group("Flakes", flakes)


def rainbow():
    """The ribbon behind a kart: from the origin 7 m back (+Y), 1.8 m wide, waving, with stars."""
    colors = ("#ff5a5f", "#ff9f3a", "#ffe04a", "#5fd86a", "#4fb4ff", "#a878f0")
    n, long = 14, 7.0

    def at(u, t):
        return u * (1.0 - 0.35 * t) * 0.92, 0.10 + 0.55 * t + 0.16 * math.sin(t * 8.0) * t, -t * long
    parts = []
    for k, color in enumerate(colors):
        verts, faces, cols = [], [], []
        for i in range(n + 1):
            t = i / n
            for u in (-1 + k / 3, -1 + (k + 1) / 3):
                verts.append(at(u, t))
                cols.append(linear(color))
        for i in range(n):
            a = i * 2
            faces += [(a, a + 1, a + 3, a + 2)]
        up = raw(verts, faces, cols, "glow", soft=False)
        down = raw([(x, y - 0.03, z) for x, y, z in verts], [f[::-1] for f in faces], cols, "glow", soft=False)
        parts += [up, down]
    for t, u, r in ((0.15, 1.1, 0.16), (0.3, -1.15, 0.2), (0.48, 1.05, 0.17), (0.65, -0.95, 0.15), (0.85, 0.8, 0.18), (0.95, -0.4, 0.14)):
        x, y, z = at(u, t)
        parts.append(put(star(r, r * 0.35, "#ffd23c", "#fffbe0"), (x, -z, y + 0.25)))
    group("Rainbow", parts)


THINGS = {f.__name__: f for f in (gate, lights, cube, strip, tires, arrow, podium, cup, chili, snowball, puddle, magnet, cloud, rainbow)}

if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for one in names or THINGS:
        reset()
        THINGS[one]()
        bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "kart", one + ".glb"), export_format="GLB", export_yup=True, export_apply=False, export_animations=False)
        print("model kart/%s: %d triangles" % (one, sum(len(p.vertices) - 2 for o in bpy.data.objects if o.type == "MESH" for p in o.data.polygons)))
