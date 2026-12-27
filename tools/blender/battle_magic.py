"""Snowball battle, things of the robot, the hawaiian, the propeller, the dino, the hero, the astronaut, the alchemist, the wizard and the pirate:
assets/models/battle/<name>.glb, made like those of battle_props.py. They look and fly to -Y; what flies has the origin in the middle, the rest on the snow.
tools/blender/build.sh battle_magic.py, only some: "battle_magic.py robot_glove dino_tail"."""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
from battle_props import GOLD, GOLD_DARK, GOLD_LIGHT, SNOW, TAU, ball, blob, box, dye, look, lumpy, made, marker, mix, place, ring, rope, sheet, slab, smooth, snow_shade, stick, turned  # noqa: E402

INK = "#2b2c38"


def arc(middle, radius, a0, a1, thick, color, kind="soft", y=0.0, steps=5):
    """A bent line on the front of something (a smile, a closed eye), in the X-Z plane; angles from +X."""
    pts = [(middle[0] + radius * math.cos(a), y, middle[1] + radius * math.sin(a)) for a in np.linspace(a0, a1, steps)]
    return rope(pts, thick, color, kind, around=5, steps=2)


# --- the robot ---

def robot_glove():
    """A red boxing glove, 0.75 m long, the fist to -Y, the spring begins at (0, 0.30, 0). The thumb is on top: one sees it from above."""
    red, dark, light = "#e8323c", "#a51523", "#ff8a83"

    def shade(p, n, c):
        return mix(mix(c, dark, 0.65 * max(0.0, -n.z)), light, 0.45 * smooth(0.55, 1.0, n.z - 0.3 * n.y))
    parts = [dye(ball((0, -0.17, 0), (0.235, 0.255, 0.215), red, "shine", 18, 12), shade)]
    parts.append(dye(ball((0, -0.30, -0.055), (0.205, 0.150, 0.150), red, "shine", 16, 9), shade))
    parts.append(dye(ball((-0.17, -0.20, 0.12), (0.085, 0.175, 0.085), red, "shine", 12, 8, (0, 0, -0.45)), shade))
    parts.append(dye(rope([(-0.215, -0.06, 0.03), (-0.12, -0.20, 0.05), (0.02, -0.30, 0.125)], 0.012, dark, around=5, steps=3)))
    cuff = turned([(0.135, 0.0), (0.150, 0.03), (0.150, 0.16), (0.172, 0.19), (0.172, 0.24), (0.150, 0.27), (0.02, 0.27)], (0, 0, 0), "#fff3e6", "shine", 18, 40)
    parts.append(dye(place(cuff, (0, 0.03, 0), (-math.pi / 2, 0, 0)), lambda p, n, c: mix(mix(c, red, 1.0 if p.y > 0.205 else 0.0), "#7a5a68", 0.35 * max(0.0, -n.z))))
    for k in (-1, 1):
        parts.append(rope([(k * 0.05, 0.05, 0.150), (-k * 0.05, 0.10, 0.156), (k * 0.05, 0.15, 0.156)], 0.011, dark, around=5, steps=1))
    made("Glove", parts)


def robot_spring():
    """A coil one metre long, from the origin to -Y; the game stretches it (scale z)."""
    turns, n = 9, 9 * 12
    pts = [(0.085 * math.cos(TAU * turns * k / n), -k / n, 0.085 * math.sin(TAU * turns * k / n)) for k in range(n + 1)]
    made("Spring", [dye(rope(pts, 0.022, "#c3cfde", "shine", around=5, steps=1), lambda p, n_, c: mix(mix(c, "#66748c", 0.8 * max(0.0, -n_.z)), "#ffffff", 0.6 * max(0.0, n_.z)))])


def heater(w, h, r=0.0):
    """The outline of a shield, against the clock seen from the front."""
    out = [(-w * 0.94, h * 0.44), (-w, h * 0.40)]
    for t in np.linspace(0, 1, 9)[1:]:
        out.append((-w * (1 - t ** 2.3), h * 0.40 - h * (0.40 + 0.52) * t ** 0.92 + 0.0))
    right = [(-x, z) for x, z in out[:-1]][::-1]
    return out + right + [(w * 0.45, h * 0.415), (0, h * 0.50), (-w * 0.45, h * 0.415)]


def robot_shield():
    """A big shield of blue light with a silver rim, 1.5 m high, looks to -Y; the origin in its middle."""
    rim = slab(heater(0.62, 1.52), -0.05, 0.05, "#b9c6d8", "shine", 0.03, "#eef4fb")
    parts = [dye(rim, lambda p, n, c: mix(c, "#66779a", 0.5 * max(0.0, -n.z)))]

    def light(p, n, c):
        t = smooth(-0.7, 0.6, p.z + (0.25 if p.x < 0 else -0.10))
        return mix("#1554d6", "#6ff0ff", t)
    # two halves that lean back from a ridge in the middle
    for s in (-1, 1):
        half = [(x * 0.83, z * 0.83) for x, z in heater(0.62, 1.52)]
        half = [q for q in half if q[0] * s >= -1e-6]
        n = len(half)
        half.sort(key=lambda q: q[1])
        v = []
        for x, z in half:
            v += [(0.0, -0.145, z), (x, -0.062, z)]
        f = []
        for k in range(n - 1):
            q = [2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2]
            f.append(q if s > 0 else q[::-1])
        o = shapes._object("half", v, f, look("#38a8ff", "glow"))
        parts.append(dye(o, light))
    parts.append(rope([(-0.40, -0.10, 0.38), (-0.42, -0.10, 0.10), (-0.34, -0.10, -0.12)], 0.022, "#e9ffff", "glow", 6, 3))
    for x, z in ((-0.53, 0.60), (0.53, 0.60), (0, -0.70), (0, 0.69), (-0.52, 0.02), (0.52, 0.02)):
        parts.append(ball((x, -0.055, z), (0.040, 0.026, 0.040), "#f6faff", "shine", 8, 5))
    made("Shield", parts)


def robot_gear():
    """A cog wheel, 0.9 m wide, turned to -Y; the origin in the middle."""
    teeth, r0, r1 = 8, 0.31, 0.44
    out = []
    for k in range(teeth):
        for a, r in ((-0.30, r0), (-0.18, r1), (0.18, r1), (0.30, r0)):
            q = TAU * (k + a) / teeth
            out.append((r * math.cos(q), r * math.sin(q)))

    def shade(p, n, c):
        return mix(mix(c, "#56657d", 0.6 * smooth(0.25, 0.42, math.hypot(p.x, p.z)) * (0.5 - 0.5 * n.z)), "#ffffff", 0.35 * max(0.0, n.z))
    parts = [dye(slab(out, -0.075, 0.075, "#aebccd", "shine", 0.022, "#e3ebf5"), shade)]
    parts.append(dye(ring((0, 0, 0), 0.205, 0.040, "#7d8ca5", "shine", 18, 5, "y")))
    parts[-1].data.transform(shapes.bpy.data.objects[0].matrix_world.__class__.Diagonal((1, 2.0, 1, 1)))
    parts.append(place(turned([(0.115, -0.11), (0.125, -0.09), (0.125, 0.09), (0.115, 0.11), (0.02, 0.11)], (0, 0, 0), GOLD, "shine", 14), turn=(math.pi / 2, 0, 0)))
    made("Gear", parts)


# --- the hawaiian ---

HUSK, HUSK_DARK, HUSK_LIGHT = "#8a5a34", "#573520", "#b9854f"


def hairy(p, n, c):
    k = abs(math.sin(23 * math.atan2(p.y, p.x) + 5 * math.sin(14 * p.z)))
    return mix(mix(c, HUSK_DARK, 0.75 * smooth(0.55, 1.0, k) + 0.3 * max(0.0, -n.z)), HUSK_LIGHT, 0.5 * smooth(0.45, 0.0, k) + 0.25 * max(0.0, n.z))


def hawaii_coconut():
    """A hairy coconut with its three dots like a surprised face. Radius 0.24 m."""
    parts = [dye(blob("nut", (0.235, 0.255, 0.235), (0, 0, 0), look(HUSK), around=22, rings=14), hairy)]
    for x, z, r in ((-0.075, 0.07, 0.036), (0.075, 0.07, 0.036), (0.0, -0.05, 0.044)):
        parts.append(ball((x, -math.sqrt(max(0.0, 1 - (x * x + z * z) / 0.235 ** 2)) * 0.255 + 0.004, z), (r, 0.018, r), "#33201a", around=8, rings=4))
    for k in range(7):  # hair on its head
        a = TAU * k / 7
        parts.append(stick((0.04 * math.cos(a), 0.04 * math.sin(a), 0.215), (0.12 * math.cos(a), 0.12 * math.sin(a), 0.30 + 0.02 * (k % 2)), 0.018, HUSK_LIGHT, around=4, end=0.004))
    made("Coconut", parts)


def hawaii_half():
    """Half a coconut, open to the top: white flesh and milk. Radius 0.26 m, the origin in its middle."""
    r = 0.26
    shell = turned([(0.02, -r), (r * 0.5, -r * 0.87), (r * 0.87, -r * 0.5), (r, 0.0), (r * 0.98, 0.035), (r * 0.86, 0.035)], (0, 0, 0), HUSK, around=20, sharp=80)
    o = turned([(r * 0.90, 0.02), (r * 0.88, 0.045), (r * 0.72, 0.045)], (0, 0, 0), "#fffdf6", "shine", 20, 60)
    bowl = turned([(r * 0.72, 0.045), (r * 0.66, -0.02), (r * 0.52, -0.075), (0.02, -0.09)], (0, 0, 0), "#fffdf6", "shine", 20, 60)
    bowl.data.flip_normals()  # seen from inside
    for v in list(o.data.vertices) + list(bowl.data.vertices):
        if v.co.z > 0.02:
            v.co.z += 0.022 * math.sin(7 * math.atan2(v.co.y, v.co.x)) + 0.012 * math.sin(4 * math.atan2(v.co.y, v.co.x) + 1)
    parts = [dye(bowl, lambda p, n, c: mix(c, "#c3d2e0", 0.65 * smooth(0.21, 0.08, math.hypot(p.x, p.y))))]
    parts += [dye(shell, hairy), dye(o)]
    parts.append(ball((0, 0, -0.055), (0.145, 0.145, 0.018), "#eefaff", "shine", 14, 4))
    made("Half", parts)


def ukulele_outline(k=1.0):
    zs = [0.0, 0.06, 0.16, 0.28, 0.40, 0.50, 0.60, 0.70, 0.78, 0.82]
    ws = [0.06, 0.20, 0.285, 0.300, 0.245, 0.195, 0.205, 0.225, 0.165, 0.05]
    mid = 0.40
    right = [(w * k, mid + (z - mid) * k) for z, w in zip(zs, ws)]
    return right + [(-x, z) for x, z in right][::-1]


def hawaii_ukulele():
    """A big ukulele, 1.55 m high, the strings to -Y; the origin at the bottom of its body."""
    wood, dark, light = "#c67a3a", "#6b3a1e", "#eab070"

    def grain(p, n, c):
        return mix(mix(c, light, 0.55 * smooth(0.30, 0.05, math.hypot(p.x, p.z - 0.42) - 0.05)), dark, 0.25 * smooth(0.6, 1.0, abs(math.sin(40 * p.x + 3 * p.z))) + 0.3 * max(0.0, -n.z))
    parts = [dye(slab(ukulele_outline(), -0.07, 0.09, wood, "shine", 0.022, dark), grain)]
    parts.append(place(turned([(0.105, 0.0), (0.105, 0.010), (0.02, 0.010)], (0, 0, 0), "#3a2016", around=18), (0, -0.068, 0.50), (math.pi / 2, 0, 0)))
    parts.append(ring((0, -0.076, 0.50), 0.112, 0.014, "#fff0c9", count=18, around=5, flat="y"))
    parts.append(box((0, -0.085, 0.20), (0.24, 0.035, 0.045), dark, bevel=0.012, segments=1))
    parts.append(box((0, -0.050, 1.02), (0.095, 0.075, 0.62), dark, bevel=0.014, segments=1))
    for k in range(5):
        parts.append(box((0, -0.090, 0.80 + 0.105 * k), (0.095, 0.012, 0.014), "#f7e9c2", bevel=0.0))
    parts.append(slab([(-0.05, 1.30), (0.05, 1.30), (0.095, 1.40), (0.085, 1.54), (0.03, 1.51), (0, 1.545), (-0.03, 1.51), (-0.085, 1.54), (-0.095, 1.40)], -0.075, -0.015, wood, "shine", 0.012, dark))
    for s in (-1, 1):
        for z in (1.385, 1.475):
            parts.append(ball((s * 0.125, -0.045, z), (0.034, 0.024, 0.026), "#fff6dc", "shine", 7, 5))
    for k in range(4):
        x = (k - 1.5) * 0.021
        parts.append(stick((x * 1.6, -0.108, 0.20), (x, -0.100, 1.40), 0.0055, "#ffffff", "glow", 4))
    for at, col in (((-0.17, -0.085, 0.10), "#ff5d86"), ((0.17, -0.085, 0.66), "#ffd23e")):
        parts += flower(at, 0.085, col, "#fff3a8", (math.pi / 2, 0, 0))
    made("Ukulele", parts)


def flower(at, size, color, middle, turn=(0, 0, 0), petals=5):
    """Lies flat, its face up (before it is turned)."""
    out = []
    for k in range(petals):
        a = TAU * k / petals
        o = ball((0.60 * size * math.cos(a), 0.60 * size * math.sin(a), 0.12 * size), (0.52 * size, 0.40 * size, 0.14 * size), color, around=6, rings=3, rot=(0, -0.35, a))
        out.append(dye(o, lambda p, n, c: mix(c, "#ffffff" if color != "#ffffff" else "#ffd75a", 0.65 * smooth(0.55 * size, 0.10 * size, math.hypot(p.x, p.y)))))
    out.append(ball((0, 0, 0.20 * size), (0.17 * size, 0.17 * size, 0.22 * size), middle, around=5, rings=3))
    return [place(dye(o), at, turn) for o in out]


def hawaii_wreath():
    """Flowers and leaves in a ring, radius 1 m, on the snow."""
    parts, rnd = [], random.Random(5)
    colors = (("#ff4f74", "#ffe27a"), ("#ffffff", "#ffc93c"), ("#ffa63d", "#fff3a8"), ("#ff8fc0", "#ffe27a"), ("#c86bff", "#fff3a8"))
    n = 13
    for k in range(n * 2):
        a = TAU * k / (n * 2)
        leaf = ball((0, 0, 0), (0.17, 0.065, 0.016), "#3fae5a" if k % 2 else "#2f9150", around=6, rings=3)
        dye(leaf, lambda p, m, c: mix(c, "#a4e58a", 0.7 * smooth(0.02, 0.0, abs(p.y)) + 0.2))
        r = 1.0 + (0.12 if k % 2 else -0.12)
        parts.append(place(leaf, (r * math.cos(a), r * math.sin(a), 0.05), (0.2, -0.25, a + (0.5 if k % 2 else 2.6))))
    for k in range(n):
        a = TAU * (k + 0.5) / n
        col, mid = colors[k % len(colors)]
        parts += flower((1.0 * math.cos(a), 1.0 * math.sin(a), 0.07), 0.15 + 0.04 * rnd.random(), col, mid, (0.25 * math.sin(a), -0.25 * math.cos(a), rnd.random() * 6))
    made("Wreath", parts)


# --- the propeller ---

def blades(z, long, wide, colors, count=4, tilt=0.30):
    """A propeller round the z axis; striped blades."""
    out = [ball((0, 0, z), (0.050, 0.050, 0.045), GOLD, "shine", 10, 6)]
    for k in range(count):
        outline = [(0.03, -0.32), (0.55, -0.50), (0.90, -0.50), (1.0, 0.0), (0.90, 0.50), (0.55, 0.50), (0.03, 0.32)]
        v, f, n = [], [], 9
        for side in (0, 1):
            for i in range(n):
                t = i / (n - 1)
                w = wide * float(np.interp(t, [0, 0.55, 0.88, 1.0], [0.45, 1.0, 1.0, 0.45]))
                for s in (-1, 1):
                    v.append((0.03 + long * t, s * w / 2, s * w * 0.5 * tilt + (0.012 if side else -0.012)))
        for i in range(n - 1):
            a, b = 2 * i, 2 * n + 2 * i
            f += [(a, a + 1, a + 3, a + 2), (b, b + 2, b + 3, b + 1), (a, a + 2, b + 2, b), (a + 1, b + 1, b + 3, a + 3)]
        f += [(0, 2 * n, 2 * n + 1, 1), (2 * n - 2, 2 * n - 1, 4 * n - 1, 4 * n - 2)]
        o = shapes._object("blade", v, f, look(colors[0], "soft"))
        for p in o.data.polygons:
            p.use_smooth = False
        dye(o, lambda p, m, c: np.array(mix(colors[int(max(0.0, p.x - 0.031) / long * 7.999) % 2], colors[1], 0.0)))
        out.append(place(o, (0, 0, z), (0, 0, TAU * k / count)))
    return out


def propeller_ball():
    """A snowball that hangs under a small red and white propeller, 0.75 m high; the origin in the middle of the ball."""
    parts = [lumpy(0.22, 16, 11, 12, 0.07)]
    parts += blades(0.50, 0.40, 0.13, ("#ef3f45", "#ffffff"))
    parts.append(stick((0, 0, 0.30), (0, 0, 0.56), 0.022, GOLD_DARK, "shine", 8))
    parts.append(ball((0, 0, 0.575), (0.034, 0.034, 0.034), "#ef3f45", "shine", 8, 5))
    for k in range(3):  # three small arms hold the ball
        a = TAU * k / 3
        c, s = math.cos(a), math.sin(a)
        parts.append(rope([(0, 0, 0.33), (0.13 * c, 0.13 * s, 0.29), (0.205 * c, 0.205 * s, 0.16), (0.215 * c, 0.215 * s, 0.06)], 0.016, "#7d8ca5", "shine", 5, 2))
    made("Ball", parts)


def propeller_toy():
    """Only the propeller, 0.9 m wide, turns round z; the origin in its hub."""
    parts = blades(0.0, 0.42, 0.14, ("#ef3f45", "#ffffff"))
    parts.append(stick((0, 0, -0.16), (0, 0, 0.06), 0.022, GOLD_DARK, "shine", 8))
    parts.append(ball((0, 0, 0.075), (0.034, 0.034, 0.034), "#ef3f45", "shine", 8, 5))
    made("Propeller", parts)


# --- the dino ---

GREEN, GREEN_DARK, GREEN_LIGHT, BELLY = "#58b548", "#2f7d35", "#9be07a", "#f0eaa0"


def scales(p, n, c):
    spot = smooth(0.80, 0.92, math.sin(6.1 * p.x + 2.0) * math.sin(5.7 * p.y + 1.1) + 0.35 * math.sin(7 * p.z))
    return mix(mix(mix(c, GREEN_DARK, 0.6 * spot), GREEN_LIGHT, 0.35 * max(0.0, n.z)), BELLY, 0.95 * smooth(0.35, 0.75, -n.z))


def dino_tail():
    """The tail alone, 2.3 m long: from the origin (its root, 0.45 m high) to -Y, bent like a whip that turns against the clock seen from above."""
    n = 14
    pts, rad = [], []
    for k in range(n + 1):
        t = k / n
        r = 0.15 + 2.15 * t
        a = 0.75 * t ** 1.6
        pts.append((-r * math.sin(a), -r * math.cos(a), 0.45 - 0.12 * math.sin(math.pi * t) + 0.18 * t ** 3))
        rad.append(0.34 * (1 - t) ** 0.75 + 0.045)
    tail = rope(pts, rad, GREEN, "soft", around=14, steps=2)
    parts = [dye(tail, scales)]
    for k in range(1, n - 1, 2):
        t = k / n
        size = 0.44 * (1 - 0.62 * t)
        p, q = np.array(pts[k]), np.array(pts[k + 1])
        d = (q - p) / np.linalg.norm(q - p)
        turn = math.atan2(d[1], d[0])
        spike = slab([(-0.62 * size, -0.25 * size), (0.62 * size, -0.25 * size), (-0.30 * size, 1.05 * size)], -0.09 * (1.2 - t), 0.09 * (1.2 - t), "#ff8c1f", bevel=0.018)
        base = p[2] + rad[k] * 0.92
        dye(spike, lambda v, m, c, size=size: mix(mix(c, "#ffd35a", smooth(0.3 * size, 1.0 * size, v.z)), "#d95c0e", 0.5 * smooth(0.2 * size, -0.2 * size, v.z)))
        parts.append(place(spike, (p[0], p[1], base), (0, 0, turn)))
    made("Tail", parts)


def dino_foot():
    """The foot and the leg of a giant dinosaur: the foot is 2.6 m long, the toes to -Y, the sole on the snow; the leg comes out of a cloud 2.3 m high."""
    parts = [dye(blob("foot", (0.72, 0.92, 0.50), (0, 0.10, 0.42), look(GREEN), around=20, rings=12), scales)]
    parts.append(dye(rope([(0, 0.25, 0.45), (0, 0.55, 1.35), (0, 0.45, 2.1), (0, 0.40, 2.5)], [0.60, 0.56, 0.68, 0.72], GREEN, around=18, steps=5), scales))
    for s in (-1, 0, 1):
        a = s * 0.52
        d = np.array((math.sin(a), -math.cos(a), 0.0))
        p = d * 0.95 + (0, 0.10, 0.30)
        toe = blob("toe", (0.31, 0.62, 0.29), (0, 0, 0), look(GREEN), around=14, rings=9)
        parts.append(dye(place(toe, tuple(p), (0, 0, a)), scales))
        tip = d * 1.40 + (0, 0.10, 0.30)
        end = d * 1.86 + (0, 0.10, 0.08)
        parts.append(dye(rope([tuple(tip), tuple(d * 1.68 + (0, 0.10, 0.29)), tuple(end)], [0.17, 0.13, 0.02], "#fff3d2", "shine", around=9, steps=3), lambda q, n, c: mix(c, "#c9a878", 0.5 * max(0.0, -n.z))))
    parts.append(dye(blob("heel", (0.40, 0.40, 0.34), (0, 0.82, 0.32), look(GREEN), around=12, rings=8), scales))
    for k, (y, z, q) in enumerate(((0.98, 1.05, 0.40), (1.10, 1.60, 0.42))):  # orange spikes behind the leg
        o = slab([(-0.6 * q, -0.3 * q), (0.6 * q, -0.3 * q), (0, q)], -0.08, 0.08, "#ff8c1f", bevel=0.02)
        parts.append(place(o, (0, y, z), (-1.35, 0, 0)))
    for x, y, z, q in ((0, 0.40, 2.62, 0.78), (-0.62, 0.25, 2.42, 0.52), (0.64, 0.30, 2.45, 0.54), (-0.30, -0.22, 2.38, 0.50), (0.34, -0.18, 2.34, 0.46), (-0.40, 0.92, 2.45, 0.52), (0.42, 0.95, 2.48, 0.52), (-1.02, 0.45, 2.36, 0.34), (1.05, 0.50, 2.38, 0.36)):
        parts.append(dye(blob("cloud", (q, q, q * 0.72), (x, y, z), look("#ffffff"), around=12, rings=8), snow_shade(2.05, 2.75)))
    made("Foot", parts)


def dino_print():
    """What the foot leaves: broken ice with the print in it, radius 1.7 m, flat on the snow."""
    rnd = random.Random(8)
    n = 26
    edge = [(r * math.cos(a), r * math.sin(a)) for a, r in ((TAU * k / n, 1.5 * (1 + (0.14 if k % 2 else -0.10) + rnd.uniform(-0.05, 0.05))) for k in range(n))]
    v = [(0, 0, 0.035)] + [(x, y, 0.03) for x, y in edge]
    o = shapes._object("ice", v, [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)], look("#8fd0f2", "glow"))
    parts = [dye(o, lambda p, m, c: mix("#5aaee0", "#d9f3ff", smooth(0.4, 1.6, math.hypot(p.x, p.y))))]

    def flat(at, w, l, turn, z, color):
        q = [(at[0] + w * math.cos(t) * math.cos(turn) - l * math.sin(t) * math.sin(turn), at[1] + w * math.cos(t) * math.sin(turn) + l * math.sin(t) * math.cos(turn), z) for t in np.linspace(0, TAU, 16, endpoint=False)]
        return dye(shapes._object("flat", q, [tuple(range(16))], look(color, "glow")))
    for z, grow, color in ((0.045, 0.07, "#eefbff"), (0.055, 0.0, "#2f7fc4")):
        parts.append(flat((0, 0.22), 0.52 + grow, 0.62 + grow, 0, z, color))
        for s in (-1, 0, 1):
            a = s * 0.52
            parts.append(flat((0.88 * math.sin(a), 0.10 - 0.88 * math.cos(a)), 0.22 + grow, 0.48 + grow, a, z, color))
            tip = (1.43 * math.sin(a), 0.10 - 1.43 * math.cos(a))
            parts.append(flat(tip, 0.075 + grow, 0.14 + grow, a, z, color))
    for k in range(13):  # cracks
        a = TAU * k / 13 + rnd.uniform(-0.12, 0.12)
        r, pts = 0.75, []
        for i in range(5):
            pts.append((r * math.cos(a), r * math.sin(a)))
            r += rnd.uniform(0.18, 0.30)
            a += rnd.uniform(-0.17, 0.17)
        q = []
        for i, (x, y) in enumerate(pts):
            w = 0.040 * (1 - i / 4) + 0.004
            q.append(((x - w * math.sin(a), y + w * math.cos(a), 0.042), (x + w * math.sin(a), y - w * math.cos(a), 0.042)))
        vv = [p for pair in q for p in pair]
        c = shapes._object("crack", vv, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(4)], look("#2f7fc4", "glow"))
        parts.append(dye(c))
    for o in parts:
        for p in o.data.polygons:
            if p.normal.z < 0:
                p.flip()
    made("Print", parts)


# --- the hero ---

def hero_cape():
    """A long red cape in the wind, 1.9 m: fastened at the origin, it flies to +Y. Tail is its loose end (pivot in the middle of the cape)."""
    red, dark, light = "#e02a34", "#941322", "#ff7d72"

    def cloth(a, b):
        def point(u, v):
            t = a + (b - a) * v
            x = (u - 0.5) * (0.62 + 1.05 * t ** 0.8)
            return x, 1.9 * t + 0.10 * math.cos(TAU * u * 1.5) * t, 0.16 * math.sin(6.0 * t) * t ** 0.5 + 0.11 * t * math.cos(TAU * u * 2.5) - 0.10 * (2 * u - 1) ** 2
        return point

    def shade(p, n, c):
        k = math.cos(TAU * (p.x / (0.62 + 1.05 * max(0.0, p.y / 1.9) ** 0.8) + 0.5) * 2.5)
        return mix(mix(c, dark, 0.65 * smooth(0.1, -1.0, k)), light, 0.40 * smooth(0.3, 1.0, k))
    body = made("Cape", [dye(sheet("a", cloth(0.0, 0.5), 20, 7, look(red), both=True), shade), rope([(-0.31, 0, -0.10), (-0.10, -0.03, 0.03), (0.10, -0.03, 0.03), (0.31, 0, -0.10)], 0.055, red, around=7, steps=3)]
                + [ball((s * 0.27, -0.03, -0.02), (0.060, 0.050, 0.060), GOLD, "shine", 9, 6) for s in (-1, 1)])
    made("Tail", [dye(sheet("b", cloth(0.5, 1.0), 20, 7, look(red), both=True), shade)], (0, 0.95, 0), body)


# --- the astronaut ---

def astro_rocket():
    """A white rocket with a red nose and a window, 0.95 m long, flies to -Y; Flame behind it."""
    red, white = "#ea3a40", "#ffffff"
    hull = turned([(0.080, -0.30), (0.125, -0.24), (0.165, -0.06), (0.165, 0.10), (0.135, 0.24), (0.085, 0.36), (0.035, 0.43), (0.003, 0.455)], (0, 0, 0), white, "shine", 18, 50)
    parts = [dye(hull, lambda p, n, c: mix(np.array(mix(white, red, 1.0 if p.z > 0.19 or p.z < -0.245 else 0.0)), "#7d8cb0", 0.45 * max(0.0, n.y)))]
    parts.append(ring((0, 0, -0.245), 0.122, 0.016, "#5f6b84", "shine", 16, 5))
    parts.append(turned([(0.055, -0.36), (0.080, -0.29), (0.03, -0.28)], (0, 0, 0), "#5f6b84", "shine", 12))
    for k in range(4):
        fin = slab([(0.10, -0.02), (0.10, -0.24), (0.20, -0.38), (0.265, -0.37), (0.275, -0.24), (0.20, -0.08)][::-1], -0.022, 0.022, red, "shine", 0.014, "#ff8b80")
        parts.append(place(fin, turn=(0, 0, math.pi / 2 * k + math.pi / 4)))
    for s in (0, math.pi):  # one window up, one down: it may turn
        w = [ring((0, -0.158, 0.06), 0.078, 0.022, GOLD, "shine", 14, 6, "y"), ball((0, -0.152, 0.06), (0.070, 0.026, 0.070), "#59c3ff", "shine", 12, 6), ball((-0.022, -0.176, 0.084), (0.018, 0.006, 0.014), "#ffffff", "glow", 6, 3)]
        parts += [place(dye(o), turn=(0, 0, s)) for o in w]
    # upright, its front to -Y; then the nose goes to -Y and the front up
    turn = (math.pi / 2, 0, 0)
    rocket = made("Rocket", [place(place(dye(o), turn=(0, 0, 0)), turn=turn) for o in parts])
    fire = []
    for r, long, c in ((0.095, 0.42, "#ff7a1f"), (0.066, 0.30, "#ffc52e"), (0.038, 0.19, "#fff6c2")):
        fire.append(turned([(r * 0.6, 0.0), (r, -long * 0.25), (r * 0.62, -long * 0.60), (0.004, -long)], (0, 0, 0), c, "glow", 9, 80))
    for q, z in zip(fire, (0.0, 0.05, 0.085)):
        place(q, (0, -z, 0))
    made("Flame", [place(dye(o), (0, 0.35, 0), turn) for o in fire], (0, 0.35, 0), rocket)


def astro_moon():
    """A sleeping crescent moon, 2.2 m high, looks to -Y; the origin in its middle."""
    gold, dark, light = "#ffd964", "#e0a432", "#fff6c4"
    a0, a1 = math.radians(62), math.radians(318)

    def point(u, v):
        a = a0 + (a1 - a0) * v
        h = 0.005 + 0.37 * math.sin(math.pi * v) ** 0.75
        b = TAU * u
        r = 1.1 - h + h * math.cos(b)
        return r * math.cos(a), -0.72 * h * math.sin(b), r * math.sin(a)
    holes = [(-0.62, 0.62, 0.10), (-0.94, 0.12, 0.07), (-0.45, -0.88, 0.09), (0.12, -0.95, 0.07), (-0.80, -0.42, 0.055), (-0.28, 0.86, 0.06)]

    def shade(p, n, c):
        c = mix(mix(c, dark, 0.65 * smooth(0.15, -0.9, n.z * 0.6 - n.x * 0.5)), light, 0.55 * smooth(0.0, 1.0, 0.6 * n.x + 0.5 * n.z))
        for x, z, r in holes:
            c = mix(c, dark, 0.7 * smooth(r * 1.15, r * 0.7, math.hypot(p.x - x, p.z - z)))
        return c
    parts = [dye(sheet("moon", point, 18, 40, look(gold), closed=True), shade)]
    y = -0.285
    parts.append(dye(blob("nose", (0.17, 0.12, 0.13), (-0.375, -0.09, -0.04), look(gold), around=12, rings=8), lambda p, n, c: mix(c, light, 0.4 + 0.4 * n.z)))
    parts.append(arc((-0.60, 0.20), 0.13, math.pi * 1.08, math.pi * 1.95, 0.026, "#8a5a1c", y=y + 0.01))
    for a in (1.2, 1.5, 1.8):
        parts.append(stick((-0.60 + 0.13 * math.cos(math.pi * a), y + 0.01, 0.20 + 0.13 * math.sin(math.pi * a)), (-0.60 + 0.20 * math.cos(math.pi * a), y - 0.01, 0.20 + 0.20 * math.sin(math.pi * a)), 0.018, "#8a5a1c", around=5, end=0.008))
    parts.append(arc((-0.50, -0.20), 0.17, math.pi * 1.15, math.pi * 1.80, 0.026, "#8a5a1c", y=y + 0.02))
    parts.append(ball((-0.72, y + 0.005, -0.12), (0.10, 0.030, 0.075), "#ff9d7a", around=10, rings=5))
    made("Moon", parts)


# --- the alchemist ---

def flask(main, dark, light):
    """A round bottle, 0.7 m high, the origin in its middle."""
    prof = [(0.03, -0.30), (0.13, -0.285), (0.225, -0.20), (0.26, -0.08), (0.235, 0.05), (0.15, 0.15), (0.088, 0.20), (0.080, 0.30), (0.105, 0.32), (0.105, 0.35), (0.06, 0.355)]
    o = turned(prof, (0, 0, 0), main, "shine", 18, 80)

    def shade(p, n, c):
        if p.z > 0.085:
            return mix("#dff6ff", "#9fd3ea", 0.5 * max(0.0, n.x))
        return mix(mix(mix(c, dark, 0.7 * smooth(0.0, -0.30, p.z)), light, 0.9 * smooth(0.045, 0.08, p.z)), light, 0.35 * max(0.0, -n.x))
    parts = [dye(o, shade), turned([(0.070, 0.33), (0.078, 0.42), (0.070, 0.435), (0.01, 0.435)], (0, 0, 0), "#b97a45", around=10)]
    parts.append(ring((0, 0, 0.20), 0.095, 0.020, GOLD, "shine", 12, 5))
    parts.append(rope([(-0.17, -0.155, 0.02), (-0.20, -0.135, -0.07), (-0.175, -0.14, -0.15)], 0.020, "#ffffff", "glow", 5, 2))
    for x, z, r in ((0.05, -0.02, 0.032), (0.11, -0.12, 0.024), (-0.02, -0.15, 0.028), (0.03, -0.22, 0.018)):
        q = float(np.interp(z, [h for _r, h in prof[:6]], [k for k, _h in prof[:6]]))
        for s in (-1, 1):
            parts.append(ball((x, s * (math.sqrt(q * q - x * x) - 0.004), z), (r, 0.010, r), light, "glow", 7, 3))
    made("Flask", parts)


def alchemist_green():
    flask("#55d938", "#1f9a2a", "#d6ff9c")


def alchemist_pink():
    flask("#ff5fb4", "#c22a86", "#ffd0ee")


def alchemist_blue():
    flask("#38a9ff", "#1c62d0", "#d2f3ff")


def alchemist_cauldron():
    """A black pot on three legs, 1.15 m wide and 1 m high, green slime boils over its rim. The origin on the snow, the slime at z = 0.92."""
    prof = [(0.05, 0.14), (0.30, 0.17), (0.48, 0.30), (0.55, 0.50), (0.50, 0.70), (0.42, 0.80), (0.40, 0.84), (0.50, 0.87), (0.52, 0.92), (0.48, 0.955), (0.40, 0.93), (0.38, 0.80)]
    pot = turned(prof, (0, 0, 0), "#3b4152", "shine", 24, 42)
    parts = [dye(pot, lambda p, n, c: mix(mix(c, "#7f8aa6", 0.55 * max(0.0, n.z) + 0.2 * max(0.0, -n.x)), "#1f2230", 0.5 * max(0.0, -n.z)))]
    for k in range(3):
        a = TAU * k / 3 + math.pi / 6
        parts.append(rope([(0.34 * math.cos(a), 0.34 * math.sin(a), 0.26), (0.46 * math.cos(a), 0.46 * math.sin(a), 0.10), (0.50 * math.cos(a), 0.50 * math.sin(a), 0.0)], [0.085, 0.065, 0.080], "#3b4152", "shine", 8, 3))
    for s in (-1, 1):
        parts.append(ring((s * 0.565, 0, 0.62), 0.105, 0.026, "#7f8aa6", "shine", 12, 5, "x"))

    def slime(u, v):
        a = TAU * u
        drip = 0.06 + 0.34 * max(0.0, math.sin(4 * a + 0.5)) ** 2 + 0.20 * max(0.0, math.sin(3 * a + 2.2)) ** 3
        if v < 0.55:
            r = 0.53 * v / 0.55
            return r * math.cos(a), r * math.sin(a), 0.955 + 0.035 * math.cos(r * 5)
        t = (v - 0.55) / 0.45
        z = 0.945 - drip * t
        r = float(np.interp(z, [0.30, 0.50, 0.70, 0.80, 0.86, 0.95], [0.515, 0.575, 0.535, 0.485, 0.54, 0.54]))
        return r * math.cos(a), r * math.sin(a), z
    o = sheet("slime", slime, 48, 12, look("#5fe03a", "shine"), closed=True)
    parts.append(dye(o, lambda p, n, c: mix(mix(c, "#c9ff8a", 0.6 * smooth(0.93, 0.99, p.z)), "#2fa524", 0.6 * smooth(0.80, 0.45, p.z))))
    for x, y, r in ((0.10, -0.16, 0.13), (-0.22, -0.05, 0.10), (0.24, 0.12, 0.11), (-0.06, 0.20, 0.09), (-0.10, -0.32, 0.07), (0.34, -0.12, 0.06)):
        parts.append(dye(ball((x, y, 0.985), (r, r, r * 0.95), "#7bf04c", "shine", 10, 7), lambda p, n, c: mix(c, "#e9ffc4", 0.7 * smooth(0.5, 1.0, n.z - 0.5 * n.x))))
    made("Cauldron", parts)


# --- the wizard ---

def star_outline(r, inner=0.52):
    return [((r if k % 2 == 0 else r * inner) * math.sin(-TAU * k / 10), (r if k % 2 == 0 else r * inner) * math.cos(TAU * k / 10)) for k in range(10)]


def wizard_wand():
    """A magic wand, 1.75 m long, upright, its star up and turned to -Y; the origin where a wing would hold it (0.35 m above its end)."""
    wood = dye(rope([(0, 0, -0.35), (0.012, 0, 0.1), (-0.008, 0, 0.5), (0, 0, 1.0)], [0.058, 0.050, 0.044, 0.038], "#8a5230", around=10, steps=5), lambda p, n, c: mix(mix(c, "#5c321c", 0.7 * smooth(0.7, 1.0, abs(math.sin(20 * p.z + 6 * p.x)))), "#c98a55", 0.5 * max(0.0, -n.x)))
    parts = [wood]
    for z, r in ((-0.33, 0.062), (-0.12, 0.056), (0.92, 0.050)):
        parts.append(ring((0, 0, z), r, 0.024, GOLD, "shine", 12, 6))
    star = slab(star_outline(0.33), -0.085, 0.085, "#ffd43c", "glow", 0.05, "#fff3a6")
    parts.append(place(dye(star, lambda p, n, c: mix(c, "#fffbe0", 0.75 * smooth(0.28, 0.0, math.hypot(p.x, p.z)))), (0, 0, 1.18)))
    made("Wand", parts)


def wizard_hen():
    """A funny round hen of snow, 0.95 m high, looks to -Y; WingL and WingR flap. The origin on the snow."""
    body = blob("hen", (0.36, 0.42, 0.34), (0, 0.02, 0.42), look("#ffffff"), around=18, rings=12)
    white = snow_shade(0.05, 0.75)
    parts = [dye(body, white), dye(blob("neck", (0.22, 0.21, 0.30), (0, -0.20, 0.68), look("#ffffff"), around=14, rings=9), white)]
    for k in range(3):  # tail
        parts.append(dye(ball(((k - 1) * 0.12, 0.42, 0.62 + 0.05 * (k == 1)), (0.075, 0.13, 0.19), "#ffffff", around=8, rings=6, rot=(-0.55, (k - 1) * 0.35, 0)), lambda p, n, c: mix(c, "#9cc4ea", 0.4 * max(0.0, 0.4 - n.z))))
    for y, z, r in ((-0.30, 0.985, 0.060), (-0.21, 1.02, 0.072), (-0.11, 0.985, 0.058)):
        parts.append(ball((0, y, z), (0.040, r, r * 1.25), "#f0373f", "shine", 8, 6))
    parts.append(dye(blob("beak", (0.070, 0.115, 0.055), (0, -0.455, 0.72), look("#ffad2b"), taper=0.8, around=8, rings=6)))
    for s in (-1, 1):
        parts.append(ball((s * 0.035, -0.425, 0.615), (0.035, 0.032, 0.065), "#f0373f", "shine", 7, 5))
        parts.append(ball((s * 0.105, -0.360, 0.785), (0.060, 0.045, 0.070), "#ffffff", "shine", 10, 6))
        parts.append(ball((s * 0.100, -0.400, 0.785), (0.030, 0.020, 0.038), INK, "shine", 8, 5))
        parts.append(rope([(s * 0.13, 0.02, 0.14), (s * 0.14, -0.02, 0.03)], 0.026, "#ffad2b", around=6, steps=2))
        for t in (-0.6, 0.0, 0.6):
            parts.append(stick((s * 0.14, -0.02, 0.022), (s * 0.14 + 0.13 * math.sin(t), -0.02 - 0.14 * math.cos(t), 0.018), 0.022, "#ffad2b", around=5, end=0.014))
    hen = made("Hen", parts)
    for s, name in ((1, "WingL"), (-1, "WingR")):
        wing = [dye(ball((s * 0.36, 0.05 + 0.08 * k, 0.46 - 0.05 * k), (0.060, 0.18, 0.13 - 0.02 * k), "#f3f9ff", around=9, rings=6, rot=(-0.3, 0, s * 0.10)), lambda p, n, c: mix(c, "#8fbbe6", 0.45 * max(0.0, 0.3 - n.z))) for k in range(3)]
        made(name, wing, (s * 0.31, -0.05, 0.54), hen)


# --- the pirate ---

WOOD, WOOD_DARK, WOOD_LIGHT = "#a8693a", "#6b3d21", "#dba468"


def pirate_cannon():
    """A round black cannon on a wooden carriage, 1.1 m long, looks to -Y: Base (on the snow) and Barrel (pivot in its axle) with the empty Muzzle at its mouth."""
    base = []
    for s in (-1, 1):
        cheek = slab([(-0.46, 0.16), (0.36, 0.16), (0.36, 0.36), (0.18, 0.36), (0.18, 0.48), (-0.02, 0.48), (-0.02, 0.60), (-0.30, 0.60), (-0.34, 0.48), (-0.46, 0.44)], -0.055, 0.055, WOOD, bevel=0.018, edge=WOOD_LIGHT)
        base.append(place(cheek, (s * 0.25, 0, 0), (0, 0, math.pi / 2)))
        for y in (-0.32, 0.24):
            wheel = turned([(0.180, -0.05), (0.180, 0.05)], (0, 0, 0), WOOD, around=14)
            dye(wheel, lambda p, n, c: mix(c, WOOD_DARK if abs(n.z) < 0.5 or math.hypot(p.x, p.y) < 0.07 else WOOD_LIGHT, 0.75))
            base += [place(wheel, (s * 0.36, y, 0.180), (0, math.pi / 2, 0)), ball((s * 0.42, y, 0.180), (0.034, 0.058, 0.058), GOLD, "shine", 8, 5)]
    base += [box((0, y, 0.24), (0.46, 0.12, 0.10), WOOD_DARK, bevel=0.012, segments=1) for y in (-0.30, 0.24)]
    base.append(box((0, 0.0, 0.33), (0.42, 0.68, 0.05), WOOD_LIGHT, bevel=0.01, segments=1))
    made("Base", base)
    iron, light = "#434a5e", "#9aa7c4"
    prof = [(0.04, -0.46), (0.17, -0.43), (0.245, -0.32), (0.262, -0.16), (0.225, 0.28), (0.22, 0.40), (0.275, 0.43), (0.292, 0.50), (0.275, 0.58), (0.190, 0.585), (0.17, 0.40), (0.02, 0.38)]
    o = turned(prof, (0, 0, 0), iron, "shine", 18, 35)
    dye(o, lambda p, n, c: np.array(mix("#14161f", c, 0.0)) if math.hypot(p.x, p.y) < 0.185 and p.z > 0.36 else mix(mix(c, light, 0.55 * max(0.0, -n.y) ** 2), "#23273a", 0.5 * max(0.0, n.y)))
    barrel = [o, blob("knob", (0.075,) * 3, (0, 0, -0.50), look(iron, "shine"), around=9, rings=6)]
    barrel += [ring((0, 0, z), q, 0.028, GOLD, "shine", 16, 5) for z, q in ((-0.20, 0.262), (0.12, 0.236))]
    barrel.append(rope([(0, -0.22, -0.30), (0, -0.30, -0.33), (0.03, -0.35, -0.38), (0.06, -0.43, -0.37)], 0.020, "#d8b27a", around=5, steps=2))
    barrel.append(ball((0.063, -0.45, -0.37), 0.042, "#ffd23c", "glow", 7, 5))
    lift = -0.30
    for q in barrel:  # built upright, its upper side to -Y
        dye(q)
        place(q, turn=(0, 0, math.pi))
        place(q, turn=(math.pi / 2, 0, 0))
        place(q, turn=(lift, 0, 0))
    barrel += [stick((s * 0.18, 0, 0), (s * 0.33, 0, 0), 0.055, "#23273a", "shine", around=9) for s in (-1, 1)]
    for q in barrel:
        place(q, (0, -0.02, 0.64))
    o = made("Barrel", barrel, (0, -0.02, 0.64))
    marker("Muzzle", (0, -0.02 - math.cos(lift) * 0.62, 0.64 - math.sin(lift) * 0.62), 0.0, o)


def pirate_ship():
    """A pirate ship on a wave of snow, 3.4 m long and 3.3 m high, its bow to -Y; the black sail stands along the ship, so that one sees it from the side."""
    def hull(u, v):
        t, f = u * 2 - 1, (v - 0.5) * math.pi  # t = -1 the bow, 1 the stern
        wide = 0.66 * (1 - max(0.0, -t) ** 2.4) ** 0.7 * (1 - 0.18 * max(0.0, t)) + 0.02
        top = 0.86 + 0.34 * max(0.0, -t) ** 2 + (0.42 * smooth(0.42, 0.52, t))
        low = 0.12 + 0.45 * max(0.0, -t) ** 3 + 0.10 * max(0.0, t) ** 2
        return wide * math.copysign(abs(math.sin(f)) ** 0.7, math.sin(f)), 1.45 * t, top - (top - low) * max(0.0, math.cos(f)) ** 0.7
    boards = sheet("hull", hull, 26, 14, look(WOOD), both=True)
    parts = [dye(boards, lambda p, n, c: mix(mix(c, WOOD_DARK, 0.6 * smooth(0.80, 0.98, abs(math.sin(19 * p.z)))), WOOD_LIGHT, 0.4 * max(0.0, n.z)))]
    back = [hull(1.0, v) for v in np.linspace(0, 1, 13)]
    o = shapes._object("back", back + back, [tuple(range(13)), tuple(reversed(range(13, 26)))], look(WOOD))
    parts.append(dye(o, lambda p, n, c: mix(c, WOOD_DARK, 0.6 * smooth(0.80, 0.98, abs(math.sin(19 * p.z))))))
    for s in (0.0, 1.0):
        parts.append(rope([hull(u, s) for u in np.linspace(0.0, 1.0, 13)], 0.045, GOLD, "shine", 5, 1))
    parts.append(rope([hull(1.0, v) for v in (0.0, 0.03, 0.97, 1.0)], 0.045, GOLD, "shine", 6, 1))
    # the deck and the higher one behind
    for z, y0, y1 in ((0.70, -1.30, 0.70), (1.10, 0.66, 1.42)):
        ys = np.linspace(y0, y1, 8)
        v = []
        for y in ys:
            w = hull((y / 1.45 + 1) / 2, 1.0)[0] * 0.97
            v += [(-w, y, z), (w, y, z)]
        o = shapes._object("deck", v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(7)], look(WOOD_LIGHT))
        parts.append(dye(o, lambda p, n, c: mix(c, WOOD_DARK, 0.25)))
    parts.append(box((0, 0.67, 0.90), (1.16, 0.04, 0.42), WOOD_DARK, bevel=0.0))
    for x in (-0.28, 0.28):
        parts.append(box((x, 1.475, 1.00), (0.24, 0.05, 0.20), "#ffe27a", "glow", bevel=0.02, segments=1))
    parts.append(stick((0, -1.30, 1.08), (0, -2.05, 1.45), 0.055, WOOD_LIGHT, around=8, end=0.03))
    # three small cannons on each side
    for s in (-1, 1):
        for y in (-0.62, -0.08, 0.46):
            x = hull((y / 1.45 + 1) / 2, 1.0)[0]
            parts.append(turned([(0.0, -0.10), (0.10, -0.09), (0.085, 0.16), (0.115, 0.18), (0.115, 0.25), (0.070, 0.25), (0.05, 0.12)], (0, 0, 0), "#353b4d", "shine", 10))
            place(parts[-1], (s * (x - 0.02), y, 0.60), (0, s * math.pi / 2, 0))
            parts.append(ring((s * (x + 0.02), y, 0.60), 0.135, 0.024, GOLD, "shine", 10, 4, "x"))
    # the mast, the sails, the flag
    parts.append(stick((0, 0.05, 0.6), (0, 0.05, 3.05), 0.070, WOOD_DARK, around=9, end=0.045))
    parts.append(turned([(0.10, 2.50), (0.19, 2.54), (0.21, 2.70), (0.18, 2.70), (0.16, 2.56)], (0, 0.05, 0), WOOD, around=12))
    for z, w in ((2.42, 0.80), (1.28, 0.88)):
        parts.append(stick((0.0, 0.05 - w, z), (0.0, 0.05 + w, z), 0.040, WOOD_LIGHT, around=7))

    def sail(u, v):
        w = 0.72 + 0.12 * v
        return 0.07 + 0.20 * math.sin(math.pi * v) * (1 - 0.5 * (2 * u - 1) ** 2), 0.05 + (2 * u - 1) * w, 2.40 - 1.10 * v - 0.05 * math.sin(math.pi * u) * v
    cloth = sheet("sail", sail, 26, 20, look("#2c2f3e"), both=True)

    def bones(p, n, c):  # a laughing skull over two fish bones, on both sides
        y, z = (p.y - 0.05) * (1 if n.x > 0 else -1), p.z - 1.88
        head = smooth(0.24, 0.20, math.hypot(y / 1.08, z - 0.06)) + smooth(0.14, 0.11, max(abs(y) * 1.05, abs(z + 0.14)))
        eyes = smooth(0.075, 0.055, math.hypot(abs(y) - 0.095, (z - 0.055))) + smooth(0.035, 0.025, math.hypot(y, z + 0.045))
        cross = max(smooth(0.055, 0.035, abs(z + 0.17 - s * y * 0.55)) for s in (-1, 1)) * smooth(0.46, 0.43, abs(y))
        cross = max(cross, max(smooth(0.08, 0.055, math.hypot(abs(y) - 0.44, z + 0.17 - s * 0.235)) for s in (-1, 1)))
        white = min(1.0, max(head, cross * smooth(0.10, 0.17, math.hypot(y, (z + 0.02) * 0.8))))
        return mix(mix(c, "#4a4f66", 0.4 * smooth(0.3, 1.0, math.sin(9 * p.y))), "#ffffff", white * (1 - min(1.0, eyes)))
    parts.append(dye(cloth, bones))
    jib = shapes._object("jib", [(0.02, -0.12, 2.35), (0.02, -1.95, 1.42), (0.10, -0.55, 1.35)] + [(0.02, -0.12, 2.35), (0.02, -1.95, 1.42), (0.10, -0.55, 1.35)], [(0, 1, 2), (5, 4, 3)], look("#f6ead2"))
    parts.append(dye(jib))
    flag = sheet("flag", lambda u, v: (0.05 * math.sin(6 * u), 0.05 + 0.55 * u, 3.03 - 0.30 * v * (1 - 0.3 * u) - 0.05 * u), 8, 3, look("#e5383f"), both=True)
    parts.append(dye(flag))
    # a wave of snow carries it
    for k in range(16):
        a = TAU * k / 16
        q = 0.30 + 0.08 * math.sin(5 * a)
        parts.append(dye(blob("wave", (q, q * 1.2, q * 0.70), (0.74 * math.cos(a), 1.50 * math.sin(a), 0.12), look(SNOW), around=7, rings=4), snow_shade(0.0, 0.35)))
    made("Ship", parts)


ALL = (robot_glove, robot_spring, robot_shield, robot_gear, hawaii_coconut, hawaii_half, hawaii_ukulele, hawaii_wreath, propeller_ball, propeller_toy, dino_tail, dino_foot,
       dino_print, hero_cape, astro_rocket, astro_moon, alchemist_green, alchemist_pink, alchemist_blue, alchemist_cauldron, wizard_wand, wizard_hen, pirate_cannon, pirate_ship)

if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for piece in ALL:
        if not names or piece.__name__ in names:
            shapes.reset()
            piece()
            shapes.export("battle/" + piece.__name__)
