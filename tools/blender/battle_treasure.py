"""Snowball battle, things of ninja, diver, rich, king, rainbow and watermelon: assets/models/battle/<name>.glb, made like those of
battle_props.py: they look to -Y. tools/blender/build.sh battle_treasure.py, only some: "battle_treasure.py whale coin"."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import furniture_kit  # noqa: E402
import shapes  # noqa: E402
from battle_props import GOLD, GOLD_DARK, GOLD_LIGHT, SNOW, TAU, WOOD_DARK, ball, blob, dye, look, made, mesh_of, mix, own, place, ring, rope, sheet, slab, smooth, snow_shade, stick, turned, unit  # noqa: E402

RED, PINK, WHITE_RIND, GREEN, GREEN_DARK, SEED = "#f0414f", "#ff7f86", "#fdf3d0", "#6cc455", "#1c6a34", "#3a2320"


# --- ninja ---

def ninjaflake():
    """A big snowflake that lies flat and turns like a throwing star, radius 0.40 m: dark blue below, light above, so that one sees it on snow."""
    parts = []
    for color, grow, z in (("#2f8fd6", 0.020, -0.012), ("#c9f1ff", 0.0, 0.012)):
        for k in range(6):
            a = TAU * k / 6
            d, s = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
            up = np.array((0, 0, z))
            parts.append(stick(up + d * 0.06, up + d * (0.40 + grow), 0.036 + grow, color, "shine", around=6, end=0.026 + grow))
            for at, long in ((0.17, 0.10), (0.28, 0.12)):
                for q in (-1, 1):
                    parts.append(stick(up + d * at, up + d * (at + long * 0.75) + s * q * (long + grow * 0.7), 0.026 + grow, color, "shine", around=5, end=0.018 + grow))
        parts.append(ring((0, 0, z), 0.085, 0.030 + grow, color, "shine", count=6, around=5))
    made("Flake", parts)


# --- diver ---

def bubblefish():
    """A soap bubble, radius 0.5 m, with a goldfish in it that looks to +X; the origin in the middle. Material bubble: see-through."""
    o = blob("bubble", (0.5,) * 3, (0, 0, 0), look("#ffffff", "shine"), around=20, rings=12)
    dye(o, lambda p, n, c: mix(mix("#a5e4ff", "#ffb3ea", 0.5 + 0.5 * math.sin(7 * p.z + 4 * p.x)), "#fff6b8", max(0.0, math.sin(5 * p.x - 6 * p.z + 1)) * 0.6))
    own(made("Bubble", [o]), "bubble")
    parts = [place(o, (-0.05, 0, 0), (0, 0, math.pi)) for o in furniture_kit.fish((0, 0, 0), 0.70, "#ff9a2e", "#f0641c", "shine", eye=False)]
    for s in (-1, 1):
        parts += [ball((0.160, s * 0.094, 0.056), (0.062, 0.037, 0.067), "#ffffff", "shine", 9, 6), ball((0.175, s * 0.122, 0.060), (0.038, 0.020, 0.046), "#2b2c38", "shine", 8, 5)]
    parts.append(ring((0.300, 0, -0.01), 0.032, 0.016, "#d9481a", "shine", 8, 5, "x"))
    made("Fish", parts)
    glints = [ball((-0.21, -0.36, 0.27), (0.045, 0.02, 0.095), "#ffffff", "glow", 8, 5, (0, 0.6, 0)), ball((0.27, -0.33, -0.24), (0.025, 0.015, 0.050), "#ffffff", "glow", 7, 4, (0, 0.8, 0))]
    made("Glints", glints)


def whale():
    """A friendly blue whale, 3.2 m long, looks to -Y; the origin in its middle. FinL, FinR and Tail are nodes of their own."""
    blue, dark, light, belly = "#3f8fdc", "#2563ad", "#7fc0f5", "#f4fbff"
    prof = [(-1.50, 0.10, 0.02), (-1.44, 0.42, 0.0), (-1.20, 0.72, -0.02), (-0.80, 0.90, 0.0), (-0.30, 0.95, 0.0), (0.25, 0.82, 0.02), (0.75, 0.56, 0.10), (1.20, 0.32, 0.24), (1.55, 0.18, 0.42)]
    ys, rs, zs = (np.array([row[k] for row in prof]) for k in range(3))

    def skin(u, v):
        y = -1.50 + 3.05 * (v ** 1.15)
        r, z, a = float(np.interp(y, ys, rs)), float(np.interp(y, ys, zs)), TAU * u
        return r * math.sin(a), y, z + r * 0.86 * -math.cos(a) * (1.06 if math.cos(a) > 0 else 1.0)
    def on(a, y):
        """On the skin: a = 0 below, pi / 2 at the side."""
        r, z = float(np.interp(y, ys, rs)) * 1.005, float(np.interp(y, ys, zs))
        return r * math.sin(a), y, z - r * 0.86 * math.cos(a) * (1.06 if math.cos(a) > 0 else 1.0)
    o = sheet("skin", skin, 26, 18, look(blue, "shine"), closed=True, caps=True)

    def paint(p, n, c):
        z = float(np.interp(p.y, ys, zs))
        r = float(np.interp(p.y, ys, rs))
        low = (z - p.z) / max(0.1, r)  # 1 = below
        c = mix(mix(c, light, 0.75 * max(0.0, n.z) ** 2), dark, 0.45 * smooth(0.1, -0.5, n.z))
        edge = 0.18 + 0.30 * smooth(-0.9, 0.9, p.y)
        white = smooth(edge - 0.05, edge + 0.05, low) * smooth(1.0, 0.7, p.y)
        groove = 0.45 * (abs(math.sin(17 * p.x)) > 0.90) * (p.y < 0.3)
        return mix(c, mix(belly, "#9fc4e6", groove), white)
    parts = [dye(o, paint)]
    for s in (-1, 1):
        at = np.array((s * 0.775, -0.86, 0.13))
        parts += [ball(tuple(at), (0.075, 0.140, 0.165), "#ffffff", "shine", 10, 7, (0, 0, s * 0.30)), ball((s * 0.825, -0.885, 0.135), (0.052, 0.100, 0.125), "#222b45", "shine", 10, 7, (0, 0, s * 0.30)),
                  ball((s * 0.868, -0.93, 0.19), (0.018, 0.034, 0.042), "#ffffff", "glow", 7, 5), ball(on(s * 0.52 * math.pi, -0.98), (0.035, 0.110, 0.070), "#ff9fb5", around=9, rings=5, rot=(0, 0, s * 0.45))]
        parts += [ball((s * x, y, z), (0.035, 0.035, 0.02), light, around=5, rings=3) for x, y, z in ((0.22, -0.55, 0.80), (0.38, -0.35, 0.76), (0.14, -0.25, 0.85))]
    parts.append(rope([on(a, -1.47 + 0.42 * (abs(a) / 1.45) ** 1.6) for a in np.linspace(-1.45, 1.45, 11)], 0.026, "#1f4f8f", around=6, steps=2))
    parts.append(ring((0, -0.62, 0.79), 0.075, 0.030, dark, count=10, around=5))
    body = made("Body", parts)

    def fin(p, n, c):
        return mix(mix(c, light, 0.6 * max(0.0, n.z)), dark, 0.5 * max(0.0, -n.z))
    for s, name in ((1, "FinL"), (-1, "FinR")):
        o = blob("fin", (0.55, 0.24, 0.075), (s * 1.18, -0.18, -0.42), look(blue, "shine"), rot=(0, s * 0.45, s * 0.40), around=14, rings=9)
        made(name, [dye(o, fin)], (s * 0.76, -0.40, -0.22), body)
    lobes = [dye(blob("lobe", (0.50, 0.23, 0.085), (s * 0.40, 1.78, 0.62), look(blue, "shine"), rot=(0.35, 0, s * 0.55), around=14, rings=9), fin) for s in (-1, 1)]
    lobes.append(dye(ball((0, 1.60, 0.47), (0.20, 0.24, 0.16), blue, "shine", 12, 7), fin))
    made("Tail", lobes, (0, 1.40, 0.36), body)


# --- rich ---

def coin_parts(r, thick, relief=True):
    """Stands in the X-Z plane, the fish on both sides."""
    rim = [(r * 0.94, -thick / 2), (r, -thick * 0.30), (r, thick * 0.30), (r * 0.94, thick / 2), (r * 0.80, thick / 2), (r * 0.78, thick * 0.32), (0.01, thick * 0.32)]
    o = turned([(0.01, -thick * 0.32), (r * 0.78, -thick * 0.32), (r * 0.80, -thick / 2)] + rim, (0, 0, 0), GOLD, "shine", 22, 40)
    dye(o, lambda p, n, c: mix(mix(c, GOLD_LIGHT, 0.7 * (0.79 * r < math.hypot(p.x, p.y) < 0.95 * r) * (abs(n.z) > 0.7)), GOLD_DARK, 0.65 * (math.hypot(p.x, p.y) < 0.785 * r) + 0.5 * (abs(n.z) < 0.4)))
    parts = [place(o, turn=(math.pi / 2, 0, 0))]
    if relief:
        for s in (-1, 1):
            body = ball((0, 0, 0), (r * 0.42, thick * 0.42, r * 0.27), "#ffd95e", "shine", 12, 7)
            tail = slab([(r * 0.30, 0), (r * 0.64, -r * 0.28), (r * 0.55, 0), (r * 0.64, r * 0.28)], -thick * 0.32, thick * 0.32, "#ffd95e", "shine")
            eye = ball((-r * 0.22, s * thick * 0.34, r * 0.05), (r * 0.05, thick * 0.2, r * 0.05), "#7a4a10", around=6, rings=4)
            parts += [place(dye(q, lambda p, n, c: mix(c, GOLD_LIGHT, 0.6 * max(0.0, n.z))), (-r * 0.08, s * thick * 0.32, 0)) for q in (body, tail, eye)]
    return parts


def fishcoin():
    """A coin with a fish, radius 0.32 m, its face looks to -Y; the origin in the middle."""
    made("Coin", coin_parts(0.32, 0.11))


def plain_coin(r, thick):
    """A coin for a heap: few triangles, stands like the big one."""
    o = turned([(r * 0.70, -thick * 0.30), (r * 0.76, -thick / 2), (r, -thick * 0.35), (r, thick * 0.35), (r * 0.76, thick / 2), (r * 0.70, thick * 0.30)], (0, 0, 0), GOLD, "shine", 12, 40)
    dye(o, lambda p, n, c: mix(mix(c, GOLD_LIGHT, 0.7 * (math.hypot(p.x, p.y) > 0.73 * r) * (abs(n.z) > 0.5)), GOLD_DARK, 0.5 * (math.hypot(p.x, p.y) < 0.73 * r) + 0.4 * (abs(n.z) < 0.4)))
    return place(o, turn=(math.pi / 2, 0, 0))


def moneysack():
    """A huge sack of coins, 1.9 m high, on the ground; Heap = the coins round its foot, a node of its own."""
    cloth, dark, light = "#c79a63", "#8a5f35", "#e6c391"
    prof = [(0.30, 0.0), (0.66, 0.02), (0.82, 0.18), (0.88, 0.45), (0.82, 0.78), (0.64, 1.08), (0.40, 1.28), (0.31, 1.36), (0.36, 1.46), (0.52, 1.62), (0.56, 1.66), (0.50, 1.64), (0.30, 1.50), (0.01, 1.48)]
    o = turned(prof, (0, 0, 0), cloth, "soft", 28, 60)
    for p in o.data.vertices:  # folds towards the string
        a, k = math.atan2(p.co.y, p.co.x), smooth(0.7, 1.35, p.co.z)
        w = 1 + 0.07 * k * math.sin(9 * a) + 0.025 * math.sin(3 * a + 5 * p.co.z)
        p.co.x, p.co.y = p.co.x * w, p.co.y * w
    o.data.update()

    def weave(p, n, c):
        a = math.atan2(p.y, p.x)
        c = mix(mix(c, light, 0.55 * max(0.0, n.z) + 0.15 * (math.sin(60 * p.z) > 0.5)), dark, 0.55 * smooth(0.2, 1.0, -math.sin(9 * a)) * smooth(0.6, 1.3, p.z))
        return mix(c, dark, 0.55 * smooth(0.35, 0.0, p.z) + 0.8 * (p.z > 1.44 and p.z < 1.55 and math.hypot(p.x, p.y) < 0.4))
    parts = [dye(o, weave), ring((0, 0, 1.365), 0.335, 0.050, "#7a4a22", count=20, around=6)]
    for s in (-1, 1):
        parts.append(rope([(s * 0.06, -0.36, 1.36), (s * 0.17, -0.44, 1.27), (s * 0.20, -0.56, 1.10)], 0.035, "#7a4a22", around=6, steps=3))
        parts.append(ball((s * 0.20, -0.57, 1.08), 0.055, "#a8713a", around=7, rings=5))
    parts += [place(q, (0.05, -0.76, 0.90), (-0.62, 0, 0)) for q in furniture_kit.fish((0, 0, 0), 0.78, "#ffc63a", "#e89a22", "shine")]
    for k, (x, y, z, t) in enumerate(((0.0, -0.10, 1.66, 0.5), (-0.24, 0.02, 1.62, 1.1), (0.25, 0.0, 1.63, 0.2), (0.05, 0.20, 1.64, 0.8), (-0.08, 0.02, 1.76, 0.0))):
        parts.append(place(plain_coin(0.21, 0.07), (x, y, z), (0.9 - 0.3 * (k % 3), t - 0.5, 0.4 * k)))
    body = made("Sack", parts)
    heap = []
    for k in range(13):
        a = TAU * k / 13 + 0.2
        far = 1.02 + 0.16 * (k % 3)
        heap.append(place(plain_coin(0.21, 0.08), (far * math.cos(a), far * math.sin(a), 0.045 + 0.05 * (k % 2)), (math.pi / 2 - 0.25 * (k % 3 - 1), 0, k * 1.0)))
    made("Heap", heap, (0, 0, 0), body)


# --- king ---

def crown_parts(r, high, points, across, gems=True):
    """A golden crown standing on z = 0, open above and below."""
    def edge(u):
        t = abs(((u * points) % 1.0) * 2 - 1)  # 1 = a point, 0 = between
        return 0.42 + 0.58 * t ** 1.25

    def wall(k):
        def f(u, v):
            a = TAU * u - math.pi / 2
            w = r * k * (1 + 0.20 * v * edge(u))
            return w * math.cos(a), w * math.sin(a), high * v * edge(u)
        return f

    def shade(p, n, c):
        z = p.z / high
        inside = n.x * p.x + n.y * p.y < 0
        return mix(mix(mix(c, GOLD_LIGHT, 0.55 * smooth(0.2, 1.0, z) + 0.25 * max(0.0, -n.x)), GOLD_DARK, 0.35 * max(0.0, n.x)), "#b06a10", 0.75 if inside else 0.0)
    out = sheet("out", wall(1.0), across, 4, look(GOLD, "shine"), closed=True)
    back = sheet("in", wall(0.93), across, 4, look(GOLD, "shine"), closed=True)
    back.data.flip_normals()
    parts = [dye(out, shade), dye(back, shade)]
    lip = [wall(0.965)(k / across, 1.0) for k in range(across)]
    parts.append(rope(lip, r * 0.036, GOLD_LIGHT, "shine", 4, 1, True))
    for z, k in ((0.035, 1.02), (0.30, 1.06)):
        parts.append(ring((0, 0, z * high), r * k, r * 0.055, "#ffdf7a", "shine", across // 2, 5))
    colors = ("#e5304a", "#2f8fe8", "#34c06a")
    for k in range(points):
        a = TAU * k / points - math.pi / 2
        d = np.array((math.cos(a), math.sin(a), 0))
        parts.append(ball(tuple(d * r * 1.17 + (0, 0, high * 1.05)), r * 0.105, "#ffdf7a", "shine", 8, 5))
        if gems:
            c = colors[k % 3]
            parts.append(dye(ball(tuple(d * r * 1.095 + (0, 0, high * 0.56)), (r * 0.085, r * 0.05, high * 0.12), c, "shine", 7, 4, (0, 0, a + math.pi / 2)), lambda p, n, col: mix(col, "#ffffff", 0.5 * max(0.0, n.z))))
            b = a + math.pi / points
            parts.append(ball((r * 1.06 * math.cos(b), r * 1.06 * math.sin(b), high * 0.165), (r * 0.07, r * 0.05, r * 0.07), colors[(k + 1) % 3], "shine", 6, 4, (0, 0, b + math.pi / 2)))
    return parts


def royalcrown():
    """A giant crown, radius 1 m, 1.1 m high, standing on the ground."""
    made("Crown", crown_parts(1.0, 1.15, 7, 56))


def snowguard():
    """A small guard of snow with a crown, 1.35 m high: Body, Head, ArmL and ArmR (with a snowball: Ball) are nodes of their own."""
    r = 0.42
    body = [dye(blob("body", (r, r * 0.95, r * 0.88), (0, 0, 0.36), look(SNOW), around=16, rings=10), snow_shade(0.0, 0.68))]
    for z in (0.53, 0.36, 0.19):
        t = (z - 0.36) / (r * 0.88)
        body.append(ball((0, -math.sqrt(1 - t * t) * r * 0.95 - 0.004, z), (0.045, 0.028, 0.045), "#33343e", around=7, rings=4))
    for s in (-1, 1):
        body.append(dye(blob("foot", (0.17, 0.19, 0.12), (s * 0.24, -0.20, 0.07), look(SNOW), around=9, rings=6), snow_shade(-0.02, 0.17)))
    body.append(ring((0, 0, 0.665), 0.235, 0.085, "#c22b46", count=16, around=7))
    body = made("Body", body)
    z = 0.93
    head = [dye(blob("head", (0.31, 0.295, 0.28), (0, 0, z), look(SNOW), around=16, rings=10), snow_shade(z - 0.34, z + 0.08))]
    for s in (-1, 1):
        head += [ball((s * 0.115, -0.268, z + 0.045), (0.042, 0.026, 0.055), "#2b2c38", "shine", 8, 5, (0, 0, s * 0.42)), ball((s * 0.115 + 0.013, -0.292, z + 0.066), (0.014, 0.009, 0.017), "#ffffff", "glow", 6, 4),
                 ball((s * 0.190, -0.228, z - 0.045), (0.042, 0.016, 0.028), "#ffb9c4", around=8, rings=4, rot=(0, 0, s * 0.66))]
        head.append(ball((s * 0.045, -0.272, z - 0.105), 0.016, "#33343e", around=6, rings=4))
        head.append(ball((s * 0.098, -0.256, z - 0.082), 0.016, "#33343e", around=6, rings=4))
    head.append(dye(stick((0, -0.25, z - 0.02), (0, -0.50, z - 0.045), 0.050, "#ff8a26", around=9, end=0.008), lambda p, n, c: mix(c, "#d9601a", 0.6 * max(0.0, -n.z))))
    head += [place(q, (0, 0.02, z + 0.185), (-0.10, 0, 0)) for q in crown_parts(0.235, 0.32, 5, 30)]
    made("Head", head, (0, 0, 0.72), body)
    for s, name in ((1, "ArmL"), (-1, "ArmR")):
        a, b = np.array((s * 0.34, -0.03, 0.50)), np.array((s * 0.64, -0.08, 0.74))
        arm = [stick(a - (s * 0.07, 0, 0.05), b, 0.034, WOOD_DARK, around=6, end=0.025)]
        for d, long in (((0.55, 0, 0.9), 0.13), ((1.0, -0.1, 0.25), 0.13), ((0.0, 0, 1.0), 0.12)):
            q = unit((s * d[0], d[1], d[2]))
            arm.append(stick(b - q * 0.02, b + q * long, 0.020, WOOD_DARK, around=5, end=0.012))
        node = made(name, arm, tuple(a), body)
        if s < 0:
            made("Ball", [dye(ball((-0.70, -0.10, 0.92), 0.155, SNOW, around=12, rings=8), snow_shade(0.76, 1.0))], (-0.70, -0.10, 0.92), node)


# --- watermelon ---

def rind(p, n, c):
    """Stripes from pole to pole (the poles on the Z axis)."""
    a = math.atan2(p.y, p.x)
    wave = math.sin(8 * a + 0.9 * math.sin(11 * p.z / max(0.05, abs(p.length))))
    return mix(mix(c, GREEN_DARK, smooth(-0.05, 0.30, wave)), "#bfe58a", 0.30 * max(0.0, n.z))


def flesh(r):
    def f(p, n, c):
        q = p.length / r
        return mix(mix(mix(c, PINK, smooth(0.55, 0.80, q)), WHITE_RIND, smooth(0.80, 0.86, q)), "#8fcf6a", smooth(0.93, 0.97, q))
    return f


def half(s, r, around=22, rows=9):
    """Half a melon, cut in the X-Z plane, its red side looks to s * Y."""
    def shell(u, v):
        a, t = math.pi * u, math.pi * v
        return r * math.sin(t) * math.cos(a), -s * r * math.sin(t) * math.sin(a), -r * math.cos(t) * 1.06
    o = sheet("shell", shell, around // 2 + 3, rows, look(GREEN, "shine"))
    if sum(p.normal.dot(p.center) for p in o.data.polygons) < 0:
        o.data.flip_normals()
    rows_ = (0.0, 0.35, 0.60, 0.80, 0.86, 0.93, 0.97, 1.0)
    v = [(q * r * math.cos(a), 0, q * r * 1.06 * math.sin(a)) for q in rows_ for a in np.arange(around) * TAU / around]
    f = [(j * around + k, j * around + (k + 1) % around, (j + 1) * around + (k + 1) % around, (j + 1) * around + k) for j in range(len(rows_) - 1) for k in range(around)]
    cut = mesh_of("cut", v, f, look(RED))
    if sum(p.normal.y for p in cut.data.polygons) * s < 0:
        cut.data.flip_normals()
    parts = [dye(o, rind), dye(cut, flesh(r))]
    for q, count, turn in ((0.62, 11, 0.0), (0.36, 6, 0.3)):
        for k in range(count):
            a = TAU * k / count + turn
            parts.append(place(ball((0, 0, 0), (r * 0.028, r * 0.018, r * 0.055), SEED, "shine", 6, 4), (q * r * math.cos(a), 0, q * r * math.sin(a)), (0, math.pi / 2 - a, 0)))
    return parts


def wholemelon():
    """A small melon, radius 0.34 m, origin in the middle; it rolls."""
    r = 0.34
    parts = [dye(blob("melon", (r, r, r * 1.06), (0, 0, 0), look(GREEN, "shine"), around=32, rings=12), rind)]
    parts.append(rope([(0, 0, 0.35), (0.02, 0, 0.42), (0.08, 0, 0.45)], [0.030, 0.022, 0.026], "#7a5a2a", around=6, steps=2))
    parts.append(place(ball((0, 0, 0), (0.055, 0.02, 0.10), "#d8ffb0", "glow", 8, 5), (-0.14, -0.27, 0.16), (0, 0.5, 0)))
    made("Melon", parts)


def melonslice():
    """A quarter slice, 0.75 m wide, points up, the red side looks to -Y; origin in the middle."""
    r, wide, thick = 0.62, 1.15, 0.13
    rows_ = (0.0, 0.35, 0.60, 0.80, 0.86, 0.93, 0.97, 1.0)
    n, parts = 10, []
    ang = np.linspace(-wide / 2, wide / 2, n + 1)
    for s in (-1, 1):
        v = [(q * r * math.sin(a), s * thick / 2, -q * r * math.cos(a)) for q in rows_ for a in ang]
        f = [(j * (n + 1) + k, j * (n + 1) + k + 1, (j + 1) * (n + 1) + k + 1, (j + 1) * (n + 1) + k) for j in range(len(rows_) - 1) for k in range(n)]
        o = mesh_of("side", v, f, look(RED))
        if sum(p.normal.y for p in o.data.polygons) * s < 0:
            o.data.flip_normals()
        parts.append(dye(o, flesh(r)))
        for q, a in ((0.66, -0.36), (0.70, 0.0), (0.66, 0.36), (0.46, -0.20), (0.46, 0.22), (0.27, 0.0)):
            parts.append(place(ball((0, 0, 0), (0.018, 0.012, 0.034), SEED, "shine", 6, 4), (q * r * math.sin(a), s * thick / 2, -q * r * math.cos(a)), (0, -a, 0)))
    v = [(r * math.sin(a), y, -r * math.cos(a)) for y in (-thick / 2, thick / 2) for a in ang]
    o = mesh_of("rind", v, [(k, k + 1, n + 2 + k, n + 1 + k) for k in range(n)], look(GREEN))
    if sum(p.normal.z for p in o.data.polygons) > 0:
        o.data.flip_normals()
    parts.append(dye(o, lambda p, n_, c: mix(c, GREEN_DARK, 0.8 * (math.sin(38 * p.x) > 0.1))))
    for s in (-1, 1):
        a = s * wide / 2
        q = [(0, -thick / 2, 0), (0, thick / 2, 0), (r * math.sin(a), thick / 2, -r * math.cos(a)), (r * math.sin(a), -thick / 2, -r * math.cos(a))]
        o = mesh_of("cut", q, [(0, 1, 2, 3)], look(RED))
        if o.data.polygons[0].normal.x * s < 0:
            o.data.flip_normals()
        parts.append(dye(o, lambda p, n_, c: mix(c, PINK, 0.4)))
    made("Slice", [place(o, (0, 0, 0.36)) for o in parts])


def giantmelon():
    """A giant melon, radius 1 m, origin in its middle. HalfL and HalfR part along X; their red sides look at each other."""
    for s, name in ((1, "HalfL"), (-1, "HalfR")):
        parts = [place(o, turn=(0, 0, math.pi / 2)) for o in half(s, 1.0, 40, 18)]
        made(name, parts)


if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for piece in (ninjaflake, bubblefish, whale, fishcoin, moneysack, royalcrown, snowguard, wholemelon, melonslice, giantmelon):
        if not names or piece.__name__ in names:
            shapes.reset()
            piece()
            shapes.export("battle/" + piece.__name__)
