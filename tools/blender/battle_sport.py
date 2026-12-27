"""Snowball battle, things of gentoo, rockhopper, emperor, chubby, husky, adelie, chick, blue and goofy (their medals are the pattern):
assets/models/battle/<name>.glb, made like those of battle_props.py. They look and fly to -Y. tools/blender/build.sh battle_sport.py"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
from battle_props import GOLD, GOLD_DARK, GOLD_LIGHT, SNOW, TAU, ball, dye, look, lumpy, made, mix, own, place, ring, rope, sheet, slab, smooth, snow_shade, sparkle, stick, turned  # noqa: E402

BLUE, NAVY, SKY = "#2f8df0", "#1a5fc0", "#a9dcff"
CREAM, SHELL = "#f6eed6", "#f8e9c8"
INK, PINK = "#2b2c38", "#ff8fa8"


def moved(o, at, turn=(0, 0, 0)):
    return place(o, at, turn)


def cool(o, low="#7fa6dc", much=0.55):
    """Snow in the light from above: blue below."""
    return dye(o, lambda p, n, c: mix(mix(c, low, much * max(0.0, 0.25 - 0.75 * n.z)), "#ffffff", 0.5 * max(0.0, n.z)))


# --- gentoo ---

def gentoo_ball():
    """A snowball in a great hurry: three streaks of wind behind it. Radius 0.2 m, the origin in its middle."""
    parts = [lumpy(0.20, 14, 9, 3, 0.06)]
    for a, long in ((0.5, 0.62), (2.6, 0.55), (4.5, 0.72)):
        x, z = 0.145 * math.cos(a), 0.145 * math.sin(a)
        parts.append(rope([(x, 0.10, z), (x * 0.95, 0.30, z), (x * 0.7, 0.18 + long, z * 0.7)], [0.034, 0.030, 0.003], "#8ecbff", "glow", around=6, steps=3))
    made("Ball", parts)


def avalanche():
    """A front of snow that rolls to -Y: 5.6 m wide, up to 1.7 m high, full of balls; the origin on the ground below its crest."""
    rnd = random.Random(5)

    def wave(u, v):
        x = (u - 0.5) * 5.6
        side = 1 - abs(2 * u - 1) ** 4
        high = (1.12 + 0.22 * math.sin(3.1 * x + 1) + 0.14 * math.sin(7 * x)) * (0.02 + 0.98 * side ** 0.6)
        a = math.pi * v  # from the foot in front over the crest to the back
        y = -0.62 * math.cos(a) * (1.0 if v < 0.5 else 1.25) + 0.10 * math.sin(5 * x) - 0.30 * side
        return x, y * (0.10 + 0.90 * side) + 0.35 * abs(2 * u - 1) ** 2, high * math.sin(a) ** 0.8 - 0.04
    parts = [dye(sheet("wave", wave, 30, 9, look(SNOW)), lambda p, n, c: mix(mix("#a8c9f4", "#ffffff", smooth(0.10, 0.95, p.z)), "#8db5ec", 0.45 * max(0.0, n.y) + 0.30 * (math.sin(5 * p.x + 4 * p.z) > 0.7)))]
    for i in range(23):
        u = (i + 0.5) / 23
        x = (u - 0.5) * 5.3 + rnd.uniform(-0.1, 0.1)
        r = rnd.uniform(0.20, 0.40) * (1.0 if 0.12 < u < 0.88 else 0.75)
        side = 1 - abs(2 * u - 1) ** 3
        row = i % 4
        y, z = ((-0.80, r * 0.8), (-0.60, 0.66), (0.30, 0.48), (-0.22, 1.14))[row]
        parts.append(moved(lumpy(r, 10, 7, i + 1, 0.07), (x, y + 0.4 * (1 - side), z * (0.5 + 0.5 * side)), (i, i * 2.0, 0)))
    for i in range(9):
        x = rnd.uniform(-2.5, 2.5)
        parts.append(cool(ball((x, rnd.uniform(-1.35, -0.9), rnd.uniform(0.1, 1.5)), rnd.uniform(0.05, 0.11), "#ffffff", around=7, rings=5)))
    made("Front", parts)


# --- rockhopper ---

def soundwave():
    """Three arcs of a loud sound, as on a drawing, flying to -Y, 2 m wide in all. The middle one passes the origin."""
    parts = []
    for r, thick, color in ((1.95, 0.070, "#ffd23c"), (2.35, 0.088, "#ffb81f"), (2.75, 0.105, "#ff9a12")):
        half = 0.37
        pts = [(r * math.sin(a), 2.42 - r * math.cos(a), 0.0) for a in [half * (k / 7 - 1) for k in range(15)]]
        parts.append(rope(pts, [thick * (0.25 + 0.75 * math.sin(math.pi * (k + 0.6) / 15.2)) for k in range(15)], color, "glow", around=6, steps=1, up=(0, 0, 1)))
    made("Wave", [dye(o, lambda p, n, c: c) for o in parts])


def goldfeather():
    """The yellow feather above the eye of the rockhopper, 0.95 m long, its tip to -Y and up, the origin in the middle."""
    outline = [(0.0, -0.32), (0.11, -0.22), (0.10, -0.15), (0.17, -0.08), (0.15, 0.0), (0.20, 0.08), (0.17, 0.15), (0.19, 0.24), (0.14, 0.31), (0.12, 0.41), (0.02, 0.52),
               (-0.07, 0.43), (-0.08, 0.35), (-0.15, 0.29), (-0.13, 0.20), (-0.19, 0.11), (-0.15, 0.03), (-0.18, -0.06), (-0.12, -0.12), (-0.13, -0.20)]
    vane = dye(slab(outline, -0.022, 0.022, "#ffd23c", bevel=0.012), lambda p, n, c: mix(mix(c, "#fff0a0", smooth(0.1, 0.5, p.z)), "#e09a1c", 0.7 * smooth(0.55, 0.95, abs(math.sin(24 * (p.z - 0.8 * abs(p.x))))) * (abs(p.x) > 0.03)))
    parts = [vane, rope([(0.02, 0, -0.52), (0, 0, -0.30), (0.01, 0, 0.1), (0.02, 0, 0.46)], [0.026, 0.030, 0.034, 0.010], "#fff3c0", around=6, steps=3)]
    made("Feather", parts)


def rockguitar():
    """A red electric guitar, 1.75 m long, looks to -Y, the neck up to +X; the origin in the middle of its body."""
    body = [(0.0, 0.29), (0.10, 0.25), (0.16, 0.30), (0.20, 0.42), (0.13, 0.47), (0.30, 0.52), (0.38, 0.36)]
    # drawn with the neck to +Z: a body with two horns
    body = [(-0.09, 0.30), (-0.15, 0.31), (-0.22, 0.43), (-0.30, 0.45), (-0.34, 0.34), (-0.31, 0.17), (-0.25, 0.04), (-0.27, -0.08), (-0.36, -0.22), (-0.36, -0.36), (-0.24, -0.48), (-0.05, -0.52),
            (0.16, -0.51), (0.32, -0.42), (0.37, -0.28), (0.31, -0.12), (0.24, 0.01), (0.25, 0.13), (0.31, 0.24), (0.29, 0.34), (0.21, 0.33), (0.14, 0.26), (0.09, 0.30)][::-1]
    red = dye(slab(body, -0.07, 0.07, "#e8323c", "shine", 0.035, segments=2), lambda p, n, c: mix(mix(c, "#8e1220", 0.7 * smooth(0.24, 0.42, math.hypot(p.x, p.z * 0.75))), "#ff8a80", 0.4 * smooth(0.5, 1.0, n.z)))
    guard = [(-0.10, 0.26), (-0.24, 0.32), (-0.22, 0.10), (-0.16, -0.05), (-0.18, -0.22), (0.0, -0.30), (0.20, -0.36), (0.24, -0.24), (0.14, -0.06), (0.14, 0.16), (0.08, 0.26)][::-1]
    parts = [red, slab(guard, -0.088, -0.06, "#fff7ea", bevel=0.008)]
    for z in (0.15, 0.03, -0.09):
        parts.append(slab([(-0.085, z - 0.026), (0.085, z - 0.026), (0.085, z + 0.026), (-0.085, z + 0.026)], -0.105, -0.08, "#3b3d4c", "shine", bevel=0.010))
    parts.append(slab([(-0.095, -0.26), (0.095, -0.26), (0.095, -0.19), (-0.095, -0.19)], -0.115, -0.08, "#e6ecf4", "shine", bevel=0.012))
    for x, z in ((0.17, -0.17), (0.20, -0.29), (0.10, -0.33)):
        parts.append(ball((x, -0.10, z), (0.032, 0.026, 0.032), GOLD_LIGHT, "shine", 8, 5))
    parts.append(slab([(-0.055, 0.20), (0.055, 0.20), (0.046, 1.02), (-0.046, 1.02)], -0.105, -0.03, "#7a4526", bevel=0.010))
    for k in range(9):
        z = 0.34 + 0.70 * (1 - 0.90 ** k)
        parts.append(slab([(-0.05, z - 0.006), (0.05, z - 0.006), (0.05, z + 0.006), (-0.05, z + 0.006)], -0.113, -0.10, "#f3ead0", "shine"))
    parts.append(slab([(-0.050, 1.0), (0.050, 1.0), (0.085, 1.10), (0.075, 1.24), (0.02, 1.30), (-0.05, 1.22), (-0.075, 1.12)], -0.10, -0.03, "#e9b56c", bevel=0.014))
    for k in range(4):
        z = 1.06 + 0.055 * k
        parts.append(ball((-0.095 + 0.006 * k, -0.065, z), (0.036, 0.022, 0.022), "#e6ecf4", "shine", 7, 4))
    for x in (-0.030, -0.010, 0.010, 0.030):
        parts.append(rope([(x * 1.6, -0.118, -0.22), (x, -0.122, 1.03)], 0.0045, "#f4f7ff", "glow", around=3, steps=1))
    made("Guitar", [place(o, (0, 0, 0), (0, 0.62, 0)) for o in parts])


def _note(x, z, r=0.125):
    return ball((x, 0, z), (r * 1.25, r * 0.85, r * 0.92), "#ffffff", "soft", 12, 7, rot=(0, -0.45, 0))


def rocknote():
    """A round note with a flag, white (the game tints it), 0.75 m high, looks to -Y; the origin in the middle."""
    parts = [_note(-0.09, -0.24, 0.15), stick((0.075, 0, -0.22), (0.075, 0, 0.34), 0.036, "#ffffff", around=7),
             rope([(0.075, 0, 0.34), (0.19, 0, 0.20), (0.27, 0, 0.05), (0.20, 0, -0.08)], [0.052, 0.055, 0.042, 0.012], "#ffffff", around=6, steps=3)]
    made("Note", [dye(o, lambda p, n, c: mix(c, "#b9b9d6", 0.45 * max(0.0, -n.z))) for o in parts])


def rocknotes():
    """Two notes with a beam, else like rocknote."""
    parts = [_note(-0.25, -0.25), _note(0.17, -0.19), stick((-0.115, 0, -0.23), (-0.115, 0, 0.25), 0.034, "#ffffff", around=7), stick((0.305, 0, -0.17), (0.305, 0, 0.31), 0.034, "#ffffff", around=7),
             slab([(-0.15, 0.17), (0.34, 0.23), (0.34, 0.36), (-0.15, 0.30)], -0.045, 0.045, "#ffffff", bevel=0.02)]
    made("Note", [dye(o, lambda p, n, c: mix(c, "#b9b9d6", 0.45 * max(0.0, -n.z))) for o in parts])


# --- emperor ---

def emperoregg():
    """A big speckled egg, its long way along z: 0.68 m high, 0.5 m wide; the origin in the middle."""
    def form(a, t):
        r = 0.25 * math.sin(t) * (1 - 0.16 * math.cos(t))
        return r * math.cos(a), r * math.sin(a), 0.34 * math.cos(t)
    egg = sheet("egg", lambda u, v: form(TAU * u, math.pi * (0.004 + 0.992 * (1 - v))), 18, 12, look(CREAM, "shine"), closed=True, caps=True)
    parts = [dye(egg, lambda p, n, c: mix(mix(c, "#c9b98f", 0.5 * max(0.0, -n.z)), "#ffffff", 0.5 * max(0.0, n.z)))]
    rnd = random.Random(8)
    for k in range(26):
        a, t = k * 2.4, math.acos(1 - 2 * (k + 0.5) / 26)
        x, y, z = form(a, t)
        r = rnd.choice((0.022, 0.034, 0.050))
        q = 1 - (r - 0.011) / math.sqrt(x * x + y * y + z * z)
        parts.append(ball((x * q, y * q, z * q), r, "#74a99c" if k % 3 else "#b98d58", "soft", 6, 4))
    made("Egg", parts)


def giantball():
    """The snowball that takes everything along: radius 1 m, the origin in the middle; twigs, a carrot, a bobble hat and a boot stick in it."""
    def shade(p, n, c):
        return c
    o = lumpy(1.0, 26, 17, 11, 0.055)
    parts = [o]
    for a, tilt in ((0.0, 0.25), (1.57, -0.35)):  # pressed tracks: one sees it roll
        pts = []
        for k in range(26):
            b = TAU * k / 26
            v = (0.985 * math.cos(b), 0.12 * math.sin(3 * b), 0.985 * math.sin(b))
            ca, sa = math.cos(a + tilt), math.sin(a + tilt)
            pts.append((v[0] * ca - v[1] * sa, v[0] * sa + v[1] * ca, v[2]))
        parts.append(rope(pts, 0.045, "#c9dcf6", around=5, steps=1, closed=True))

    def on(a, t, r=1.0):
        return r * math.sin(t) * math.cos(a), r * math.sin(t) * math.sin(a), r * math.cos(t)
    for k in range(11):
        a, t = k * 2.4 + 0.4, math.acos(1 - 2 * (k + 0.5) / 11)
        parts.append(moved(lumpy(0.17 + 0.05 * (k % 3), 8, 6, k, 0.08), on(a, t, 0.93)))
    for a, t in ((0.9, 0.9), (3.6, 1.7), (5.2, 2.3)):
        parts.append(stick(on(a, t, 0.9), on(a + 0.12, t - 0.1, 1.30), 0.045, "#7a4b2a", around=6, end=0.02))
        parts.append(stick(on(a + 0.05, t - 0.04, 1.10), on(a + 0.30, t + 0.12, 1.27), 0.028, "#7a4b2a", around=5, end=0.012))
    parts.append(stick(on(2.2, 1.0, 0.92), on(2.2, 1.0, 1.36), 0.10, "#ff8a2e", around=9, end=0.012))
    hat = [turned([(0.27, 0.0), (0.285, 0.05), (0.27, 0.11)], (0, 0, 0), "#fff3e0", around=14), turned([(0.255, 0.10), (0.24, 0.20), (0.17, 0.30), (0.05, 0.355)], (0, 0, 0), "#e5484d", around=14), ball((0, 0, 0.40), 0.10, "#ffffff", around=9, rings=6)]
    parts += [place(q, on(-1.5, 0.75, 0.95), (0.75, 0, 0)) for q in hat]
    boot = [ball((0, 0, 0.10), (0.12, 0.21, 0.11), "#3b78d8", around=10, rings=6), turned([(0.105, 0.10), (0.115, 0.32), (0.13, 0.33), (0.13, 0.39)], (0, 0.10, 0), "#3b78d8", around=10)]
    parts += [place(q, on(4.1, 2.0, 0.93), (2.0, 0.4, 0.8)) for q in boot]
    made("Ball", parts)


# --- chubby ---

def _splash(u, v, fingers):
    """A wall of snow thrown up in a ring: u around, v up."""
    half, wide = math.pi, 1.0
    a = -math.pi / 2 + half * (2 * u - 1)
    tip = abs(math.sin(fingers * half * (2 * u - 1) / 2)) ** 1.4
    r = wide * (0.62 + 0.42 * v ** 1.5 + 0.10 * v * tip)
    return r * math.cos(a), r * math.sin(a), (0.36 + 0.42 * tip) * math.sin(v * 1.75) ** 0.9


def snowcrown():
    """What a fat belly leaves in the snow: a crown of snow 2.2 m wide and 0.8 m high, drops above it; the origin on the ground in the middle."""
    snow = lambda p, n, c: mix(mix("#8fc3f4", "#ffffff", smooth(-0.05, 0.42, p.z)), "#6fa8e6", 0.35 * max(0.0, -n.z))  # noqa: E731
    parts = [dye(sheet("crown", lambda u, v: _splash(u, v, 9), 54, 6, look(SNOW), closed=False, both=True), snow)]
    for k in range(9):
        a = -math.pi / 2 + math.pi * (2 * (k + 0.5) / 9 - 1)
        parts.append(ball((1.17 * math.cos(a), 1.17 * math.sin(a), 0.76), (0.11, 0.11, 0.13), "#ffffff", around=8, rings=6))
        if k % 2:
            parts.append(ball((1.32 * math.cos(a + 0.2), 1.32 * math.sin(a + 0.2), 1.02), 0.065, "#ffffff", around=7, rings=5))
    parts.append(dye(turned([(0.92, 0.0), (0.70, 0.07), (0.45, 0.05), (0.02, 0.03)], (0, 0, 0.0), SNOW, around=24, sharp=80), lambda p, n, c: mix("#a9d2f8", "#f6fbff", smooth(0.3, 0.9, math.hypot(p.x, p.y)))))
    made("Crown", parts)


def snowsurf():
    """A wave of snow running to -Y, 1.9 m wide, 0.8 m high, its white crest curls over; the origin on the ground in the middle of it."""
    def bow(x):
        return 0.34 * (x / 0.95) ** 2  # the ends stay behind

    def wave(u, v):
        x = (u - 0.5) * 1.9
        side = max(0.0, 1 - abs(2 * u - 1) ** 3) ** 0.6
        y, z = [(0.62, 0.0), (0.42, 0.22), (0.20, 0.52), (-0.04, 0.74), (-0.30, 0.76), (-0.42, 0.60), (-0.30, 0.46), (-0.16, 0.30), (-0.24, 0.10), (-0.40, 0.0)][round(v * 9)]
        k = 0.12 + 0.88 * side
        return x, y * (0.45 + 0.55 * k) + bow(x), z * k * (1 + 0.08 * math.sin(9 * x))
    parts = [dye(sheet("surf", wave, 18, 9, look(SNOW)), lambda p, n, c: mix(mix("#5fa8f0", "#e8f5ff", smooth(0.05, 0.62, p.z)), "#ffffff", 0.7 * smooth(0.5, 0.75, p.z)))]
    if sum(q.normal.z for q in parts[0].data.polygons if q.center.y > 0.2) < 0:
        parts[0].data.flip_normals()
    for k in range(9):
        x = (k - 4) * 0.205
        r = 0.150 - 0.012 * abs(k - 4) + 0.025 * (k % 2)
        high = 1 - 0.85 * (abs(x) / 0.95) ** 3
        parts.append(moved(lumpy(r, 9, 6, k, 0.08), (x, -0.30 + bow(x), 0.70 * high)))
        if k % 2:
            parts.append(ball((x * 1.1, -0.52 + bow(x), 0.88 * high), 0.055, "#ffffff", around=7, rings=5))
        else:
            parts.append(moved(lumpy(r * 0.8, 8, 5, k + 3, 0.08), (x * 1.05, -0.50 + bow(x), 0.08)))
    made("Surf", parts)


# --- husky ---

def _paw(at, r, turn=(0, 0, 0), color="#7489ab"):
    """A print of a paw lying flat, its toes to -Y."""
    parts = [ball((0, 0.10 * r, 0), (0.46 * r, 0.38 * r, 0.10 * r), color, around=10, rings=4)]
    for x, y in ((-0.55, -0.32), (-0.20, -0.62), (0.20, -0.62), (0.55, -0.32)):
        parts.append(ball((x * r, y * r, 0), (0.17 * r, 0.22 * r, 0.10 * r), color, around=7, rings=4))
    return [place(o, at, turn) for o in parts]


def huskyheap():
    """A heap of freshly dug snow to hide behind: 2 m wide, 0.95 m high, a paw print in front (-Y); the origin on the ground in the middle."""
    def hill(u, v):
        a, r = TAU * u, v
        k = 1 + 0.07 * math.sin(3 * a + 1) + 0.05 * math.sin(7 * a)
        return 1.0 * r * k * math.cos(a), 0.50 * r * k * math.sin(a), 0.86 * (math.cos(math.pi * r) * 0.5 + 0.5) ** 0.75 * (1 + 0.10 * math.sin(4 * a) * r) - 0.02
    parts = [cool(sheet("hill", hill, 24, 7, look(SNOW), closed=True))]
    for k in range(15):
        a = TAU * k / 15 + 0.2 * (k % 2)
        r = 0.13 + 0.06 * (k * 7 % 3)
        q = (0.98, 0.62)[k % 2]
        parts.append(moved(lumpy(r, 8, 6, k, 0.08), (q * math.cos(a), q * 0.52 * math.sin(a), 0.08 if k % 2 == 0 else 0.40), (k, 0, k)))
    parts += _paw((0, -0.335, 0.50), 0.27, (1.02, 0, 0))
    made("Heap", parts)


def pawclod():
    """A clod of snow with the print of a paw on both sides; radius 0.22 m, the origin in the middle."""
    parts = [lumpy(0.22, 13, 9, 6, 0.06)]
    for s in (0.0, math.pi):
        for o in _paw((0, -0.205, 0), 0.17, (math.pi / 2, 0, 0)):
            parts.append(place(o, (0, 0, 0), (0, 0, s)))
    made("Clod", parts)


def dogbone():
    """A white bone, 0.62 m long, lying along x; the origin in the middle."""
    parts = [rope([(-0.22, 0, 0), (-0.08, 0, 0), (0.08, 0, 0), (0.22, 0, 0)], [0.085, 0.066, 0.066, 0.085], "#fff6e2", around=9, steps=2)]
    for s in (-1, 1):
        for k in (-1, 1):
            parts.append(ball((s * 0.245, k * 0.075, 0), (0.098, 0.092, 0.088), "#fffaf0", around=10, rings=6))
    made("Bone", [dye(o, lambda p, n, c: mix(c, "#d8b98c", 0.55 * max(0.0, -n.z))) for o in parts])


def howldog():
    """A big husky made of fur and joy, sitting, looks to -Y, 2.1 m high. Head (pivot in the neck, turn x back to howl) and Tail. The origin on the ground."""
    fur, dark, white = "#6f7c8e", "#4b5666", "#f7f9fc"

    def coat(p, n, c):
        return mix(mix(fur, dark, smooth(0.0, 0.8, n.y)), white, smooth(0.35, 0.75, -n.y - 0.25 * abs(n.x)) * (0.3 < p.z))
    parts = [dye(ball((0, 0.14, 0.62), (0.44, 0.46, 0.62), fur, around=16, rings=10, rot=(0.22, 0, 0)), coat), dye(ball((0, -0.12, 0.98), (0.35, 0.33, 0.42), fur, around=14, rings=9), coat)]
    for s in (-1, 1):
        parts.append(dye(ball((s * 0.34, 0.10, 0.34), (0.22, 0.38, 0.32), fur, around=11, rings=7), lambda p, n, c: mix(c, dark, smooth(0.0, 0.9, n.z) * 0.4)))
        parts.append(cool(ball((s * 0.36, -0.30, 0.09), (0.15, 0.24, 0.10), white, around=10, rings=6)))
        parts.append(dye(stick((s * 0.17, -0.27, 0.86), (s * 0.18, -0.40, 0.08), 0.125, fur, around=10, end=0.105), lambda p, n, c: mix(white, c, smooth(0.30, 0.55, p.z))))
        parts.append(cool(ball((s * 0.18, -0.47, 0.085), (0.135, 0.20, 0.095), white, around=10, rings=6)))
        for k in (-1, 0, 1):
            parts.append(ball((s * 0.18 + k * 0.055, -0.655 + 0.012 * abs(k), 0.07), (0.010, 0.014, 0.045), dark, around=4, rings=3))
    for k in range(7):  # the white bib
        a = (k - 3) * 0.32
        parts.append(dye(ball((0.24 * math.sin(a), -0.33 * math.cos(a) + 0.02, 0.98 - 0.10 * math.cos(2 * a)), (0.09, 0.09, 0.17), white, around=7, rings=5), lambda p, n, c: mix(c, "#b9c8dc", 0.5 * max(0.0, -n.z))))
    body = made("Body", parts)
    z = 1.52
    head = [dye(ball((0, -0.10, z), (0.36, 0.33, 0.32), fur, around=16, rings=10), lambda p, n, c: mix(mix(c, dark, smooth(0.3, 0.9, n.z)), white, max(smooth(0.05, 0.25, abs(n.x)) * smooth(0.25, 0.65, -n.y) * smooth(0.45, 0.15, n.z), smooth(0.15, 0.6, -n.z))))]
    for s in (-1, 1):
        ear = [turned([(0.125, 0.0), (0.105, 0.10), (0.06, 0.22), (0.008, 0.31)], (0, 0, 0), dark, around=9, sharp=80, deep=0.55), turned([(0.080, 0.0), (0.060, 0.10), (0.008, 0.22)], (0, -0.036, 0.015), PINK, around=8, sharp=80, deep=0.5)]
        head += [place(o, (s * 0.20, -0.06, z + 0.22), (0.05, s * 0.22, 0)) for o in ear]
        head.append(ball((s * 0.135, -0.385, z + 0.145), (0.062, 0.030, 0.034), white, around=8, rings=5, rot=(0, -s * 0.4, 0)))
        head.append(rope([(s * 0.205, -0.385, z + 0.045), (s * 0.140, -0.420, z + 0.080), (s * 0.075, -0.415, z + 0.050)], 0.017, INK, around=5, steps=3))  # eyes shut: it sings
    head.append(cool(ball((0, -0.43, z - 0.055), (0.165, 0.21, 0.115), white, around=12, rings=7)))
    head.append(ball((0, -0.635, z - 0.005), (0.062, 0.045, 0.045), INK, "shine", 9, 6))
    head.append(ball((0, -0.415, z - 0.165), (0.100, 0.135, 0.060), "#a8344a", around=10, rings=5))
    head.append(ball((0, -0.445, z - 0.165), (0.060, 0.115, 0.030), PINK, around=8, rings=5))
    head.append(cool(ball((0, -0.385, z - 0.215), (0.115, 0.150, 0.050), white, around=10, rings=5)))
    made("Head", head, (0, 0.0, 1.28), body)
    tail = rope([(0, 0.48, 0.22), (0.12, 0.74, 0.34), (0.20, 0.80, 0.66), (0.10, 0.66, 0.94)], [0.10, 0.17, 0.18, 0.03], fur, around=9, steps=4)
    made("Tail", [dye(tail, lambda p, n, c: mix(c, white, smooth(0.62, 0.80, p.z)))], (0, 0.46, 0.22), body)


# --- adelie ---

STEEL, STEEL_DARK, BELLY = "#b3cde8", "#7198c6", "#e9f4ff"


def _herring(long, around, rings):
    """A slim silver fish along y, its nose to -Y."""
    def form(u, v):
        a, y = TAU * u, (v - 0.42) * long
        r = long * 0.135 * max(0.02, math.sin(math.pi * min(1.0, v * 0.985 + 0.012)) ** 0.62 * (1.0 if v < 0.45 else 1.0 - 0.50 * smooth(0.45, 1.0, v)))
        return 0.58 * r * math.cos(a), y, r * math.sin(a)

    def scales(p, n, c):
        c = mix(mix(STEEL, STEEL_DARK, smooth(0.1, 0.8, n.z)), BELLY, smooth(0.15, -0.55, n.z))
        return mix(c, "#ffffff", 0.35 * (math.sin(70 / long * p.y) * math.sin(90 / long * p.z) > 0.35) * (abs(n.z) < 0.6))
    return dye(sheet("fish", form, around, rings, look(STEEL, "shine"), closed=True, caps=True), scales)


def _fins(long):
    q = long
    flat = [[(0.46 * q, 0.03 * q), (0.70 * q, 0.17 * q), (0.63 * q, 0.0), (0.70 * q, -0.17 * q), (0.46 * q, -0.03 * q)],
            [(-0.06 * q, 0.10 * q), (0.05 * q, 0.21 * q), (0.17 * q, 0.19 * q), (0.17 * q, 0.07 * q)],
            [(0.02 * q, -0.10 * q), (0.12 * q, -0.18 * q), (0.20 * q, -0.15 * q), (0.17 * q, -0.07 * q)]]
    return [place(slab(s if k == 2 else s[::-1], -0.012 * q, 0.012 * q, STEEL_DARK, "shine"), (0, 0, 0), (0, 0, math.pi / 2)) for k, s in enumerate(flat)]


def fishsword():
    """A herring held like a little sword: 1.3 m, its nose to -Y, a cord round its tail as the handle, a star on its nose. The origin in the handle."""
    parts = [_herring(1.0, 12, 12)] + _fins(1.0)
    for s in (-1, 1):
        parts.append(ball((s * 0.052, -0.32, 0.030), (0.020, 0.040, 0.040), "#ffffff", "shine", 9, 6))
        parts.append(ball((s * 0.066, -0.325, 0.030), (0.012, 0.022, 0.022), INK, "shine", 7, 5))
    for k in range(5):
        parts.append(ring((0, 0.36 + 0.040 * k, 0), 0.068 - 0.004 * k, 0.026, "#c98a4a" if k % 2 else "#9a5f2c", count=10, around=5, flat="y"))
    parts.append(rope([(-0.17, 0.30, 0), (0, 0.33, 0), (0.17, 0.30, 0)], [0.040, 0.034, 0.040], "#9a5f2c", around=7, steps=3))
    for o in parts:
        place(o, (0, -0.44, 0))
    parts.append(moved(ball((0, 0, 0), 0.055, "#fff6c0", "glow", 6, 4), (0, -0.90, 0.02)))
    for turn in (0, 1, 2, 3):
        a = turn * math.pi / 2
        parts.append(stick((0, -0.90, 0.02), (0.20 * math.cos(a), -0.92, 0.02 + 0.20 * math.sin(a)), 0.034, "#fff6c0", "glow", around=4, end=0.002))
    made("Sword", parts)


def silverfish():
    """One of a whole school: 0.75 m, its nose to -Y, about 250 triangles; the origin in the middle."""
    parts = [_herring(0.62, 8, 8)] + _fins(0.62)
    for s in (-1, 1):
        parts.append(ball((s * 0.036, -0.195, 0.022), (0.014, 0.030, 0.030), "#ffffff", "shine", 6, 4))
        parts.append(ball((s * 0.046, -0.198, 0.022), (0.010, 0.016, 0.016), INK, "shine", 5, 3))
    made("Fish", parts)


# --- chick ---

def _shell(top):
    """Half an egg with a jagged edge, thick, brown outside and white inside. Its middle is the origin."""
    n = 22

    def side(r0):
        def form(u, v):
            a = TAU * u
            jag = 0.10 * (1 if round(u * n) % 2 else -1) + 0.03 * math.sin(3 * a)
            end = math.pi / 2 - jag
            t = 0.02 + (end - 0.02) * v
            r = r0 * math.sin(t)
            z = r0 * (1.28 if top else 1.05) * math.cos(t)
            return r * math.cos(a), r * math.sin(a), z if top else -z
        return form
    out = sheet("out", side(0.56), n, 6, look(SHELL), closed=True)
    inner = sheet("in", side(0.525), n, 5, look("#fffaf0"), closed=True)
    inner.data.flip_normals()
    for o in (out, inner):  # open surfaces: make sure that the outside is outside
        p = max(o.data.polygons, key=lambda q: abs(q.center.z))
        good = (p.normal.z > 0) == top
        if good == (o is inner):
            o.data.flip_normals()
    rim = [side(0.543)(u / n, 1.0) for u in range(n)]
    parts = [dye(out, lambda p, m, c: mix(mix(c, "#c7a877", 0.45 * max(0.0, -m.z)), "#d9bd8d", 0.6 * (math.sin(17 * p.x + 3) * math.sin(15 * p.y + 1) * math.sin(13 * p.z) > 0.35))), inner,
             rope(rim, 0.022, "#fffaf0", around=4, steps=1, closed=True)]
    return parts


def eggshell():
    """The two halves of the egg a chick came out of: Bottom (stands on the ground, 1.1 m wide) and Top (a hat; its origin in its own middle)."""
    made("Bottom", [place(o, (0, 0, 0.56)) for o in _shell(False)])
    made("Top", _shell(True))


def shellshard():
    """A piece of a shell with sharp-looking but harmless corners, 0.5 m, bent; the origin in the middle."""
    outline = [(0.0, 0.30), (-0.20, 0.17), (-0.13, 0.06), (-0.27, -0.10), (-0.07, -0.16), (0.02, -0.27), (0.13, -0.15), (0.26, -0.08), (0.16, 0.06), (0.21, 0.17)]
    v = [(0.0, 0.0, 0.0)] + [(x, 0.9 * (x * x + z * z), z) for x, z in outline]
    parts = []
    for off, color in ((0.0, SHELL), (0.040, "#fffaf0")):
        n = len(outline)
        faces = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
        o = shapes._object("shard", [(x, y + off - 0.05, z) for x, y, z in v], faces, look(color))
        if (o.data.polygons[0].normal.y < 0) != (off == 0.0):
            o.data.flip_normals()
        parts.append(o)
    parts.append(rope([(x, y - 0.03, z) for x, y, z in v[1:]], 0.026, "#d8bf92", around=5, steps=1, closed=True))
    for x, z in ((0.07, 0.08), (-0.10, -0.03), (0.05, -0.12)):
        parts.append(ball((x, -0.05 + 0.9 * (x * x + z * z), z), (0.026, 0.012, 0.026), "#c9a56c", around=6, rings=4))
    made("Shard", parts)


# --- blue ---

def yoyo():
    """A shining blue yo-yo standing on its edge, 0.6 m high; it turns round x (its axle), the string is wound between the halves. The origin in the middle."""
    parts = [place(turned([(0.10, -0.075), (0.115, 0.0), (0.10, 0.075)], (0, 0, 0), "#f4f1e6", around=14), (0, 0, 0), (0, math.pi / 2, 0))]
    for s in (-1, 1):
        half = [turned([(0.12, 0.045), (0.26, 0.060), (0.30, 0.10), (0.295, 0.155), (0.24, 0.195), (0.205, 0.185), (0.19, 0.165), (0.02, 0.165)], (0, 0, 0), BLUE, "shine", 24, 50)]
        half[0] = dye(half[0], lambda p, n, c: mix(mix(c, NAVY, 0.8 * smooth(0.11, 0.06, p.z)), SKY, smooth(0.20, 0.17, math.hypot(p.x, p.y)) * (p.z > 0.12)))
        half.append(ball((0, 0, 0.165), (0.085, 0.085, 0.020), "#ffffff", "shine", 12, 5))
        parts += [place(o, (0, 0, 0), (0, s * math.pi / 2, 0)) for o in half]
    made("Yoyo", parts)


def blueball():
    """A shining blue rubber ball with a light ring, radius 0.25 m; the origin in the middle."""
    o = ball((0, 0, 0), 0.25, BLUE, "shine", 18, 12)
    parts = [dye(o, lambda p, n, c: mix(mix(mix(c, NAVY, 0.65 * smooth(0.2, -0.8, n.z)), "#7cc4ff", 0.7 * smooth(0.4, 1.0, n.z)), "#dff3ff", 0.0))]
    parts.append(ring((0, 0, 0), 0.243, 0.020, "#d8efff", "shine", 22, 5, "x"))
    parts.append(place(ball((0, 0, 0), (0.055, 0.035, 0.016), "#ffffff", "glow", 8, 5), (0.10, -0.105, 0.198), (0.45, 0.42, 0)))
    made("Ball", parts)


# --- goofy ---

def sillyball():
    """A snowball that is dizzy itself: big eyes looking to different sides, the tongue out. Radius 0.25 m, looks to -Y; the origin in the middle."""
    parts = [lumpy(0.25, 15, 10, 9, 0.045)]
    for s, r, x, z in ((-1, 0.100, -0.012, 0.020), (1, 0.118, 0.030, -0.034)):
        at = (s * 0.100, -0.190, 0.085)
        parts.append(ball(at, (r, 0.075, r), "#ffffff", "shine", 13, 8))
        parts.append(ring((at[0], at[1] - 0.012, at[2]), r * 0.99, 0.011, "#5b6f92", count=14, around=4, flat="y"))
        parts.append(ball((at[0] + x, at[1] - 0.068, at[2] + z), (0.040, 0.018, 0.040), INK, "shine", 9, 5))
        parts.append(ball((at[0] + x + 0.012, at[1] - 0.084, at[2] + z + 0.014), 0.011, "#ffffff", "glow", 5, 4))
    parts.append(ball((0.0, -0.222, -0.085), (0.085, 0.035, 0.058), "#a02c3e", around=11, rings=6))
    parts.append(ball((0.028, -0.250, -0.125), (0.042, 0.022, 0.062), "#ff7f96", around=9, rings=6, rot=(0, 0.25, 0)))
    made("Ball", parts)


def partypopper():
    """A cone of paper full of confetti, 1.7 m long, its mouth to -Y and a little up; the origin at its tip, 0.35 m above the ground of the game."""
    colors = ["#ff5d6c", "#ffd23c", "#3fa9f5", "#ff8a3d", "#7ed957", "#b57bff"]

    def cone(u, v):
        a, r = TAU * u, 0.03 + 0.50 * v
        return r * math.cos(a), -1.55 * v, r * math.sin(a)
    o = sheet("cone", cone, 24, 13, look("#ffffff", "shine"), closed=True)
    if o.data.polygons[100].normal.dot(o.data.polygons[100].center) < 0:
        o.data.flip_normals()
    v, f = [], []  # sharp stripes: every face has points of its own
    for p in o.data.polygons:
        b = len(v)
        v += [tuple(o.data.vertices[i].co) for i in p.vertices]
        f.append(list(range(b, b + len(p.vertices))))
    normals = [q.normal.copy() for q in o.data.vertices]
    which = [i for p in o.data.polygons for i in p.vertices]
    body = shapes._object("cone", v, f, look("#ffffff", "shine"))
    body.data.use_auto_smooth = True
    body.data.normals_split_custom_set_from_vertices([normals[i] for i in which])
    band = [int(((math.atan2(p.center.z, p.center.x) / TAU) * 3 - p.center.y * 2.2) % 6) for p in body.data.polygons]
    shapes.bpy.data.objects.remove(o)
    layer = body.data.color_attributes.new("Color", "BYTE_COLOR", "CORNER")
    for p, k in zip(body.data.polygons, band):
        for i in p.loop_indices:
            layer.data[i].color = (*mix(colors[k], "#5a3a78", 0.28 * max(0.0, -p.normal.z)), 1.0)
    from furniture_kit import _paint
    body.data.materials.clear()
    body.data.materials.append(_paint("shine"))
    inner = sheet("inner", lambda u, w: (0.50 * (1 - w) * math.cos(TAU * u), -1.54 + 0.30 * w, 0.50 * (1 - w) * math.sin(TAU * u)), 20, 3, look("#7a3f9a"), both=True)
    parts = [body, inner, ring((0, -1.55, 0), 0.53, 0.050, GOLD, "shine", 24, 7, "y"), ball((0, 0.02, 0), 0.075, GOLD, "shine", 9, 6)]
    parts.append(rope([(0, 0.06, 0), (0.05, 0.22, -0.05), (-0.03, 0.36, -0.10), (0.03, 0.48, -0.16)], 0.018, "#fff3d8", around=5, steps=3))
    parts.append(ring((0.03, 0.53, -0.18), 0.055, 0.018, "#fff3d8", count=9, around=5, flat="x"))
    rnd = random.Random(2)
    for k in range(14):  # what peeps out of the mouth
        a, r = k * 2.4, 0.42 * math.sqrt((k + 0.5) / 14)
        parts.append(ball((r * math.cos(a), -1.52 - rnd.uniform(0.0, 0.10), r * math.sin(a)), rnd.uniform(0.07, 0.11), colors[k % 6], around=7, rings=5))
    made("Popper", [place(q, (0, 0, 0), (-0.38, 0, 0)) for q in parts])


def streamer():
    """A curled ribbon of paper, white (the game tints it), 1.1 m long, flying to -Y; the origin in the middle."""
    def band(u, v):
        a = TAU * 2.5 * u
        r = 0.05 + 0.09 * u
        return r * math.cos(a) + 0.0, (u - 0.5) * 1.05 + 0.085 * (v - 0.5) * 2, r * math.sin(a)
    o = sheet("band", band, 44, 1, look("#ffffff"), both=True)
    made("Ribbon", [dye(o, lambda p, n, c: mix(c, "#9a9ac0", 0.45 * max(0.0, -n.z)))])


PIECES = (gentoo_ball, avalanche, soundwave, goldfeather, rockguitar, rocknote, rocknotes, emperoregg, giantball, snowcrown, snowsurf, huskyheap, pawclod, dogbone, howldog,
          fishsword, silverfish, eggshell, shellshard, yoyo, blueball, sillyball, partypopper, streamer)

if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for piece in PIECES:
        if not names or piece.__name__ in names:
            shapes.reset()
            piece()
            shapes.export("battle/" + piece.__name__)
