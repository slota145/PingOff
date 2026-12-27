"""The bay of the pirates on the belly slide (assets/models/slide/pirate.glb, docs/references/battle_arena_2.jpg): lighter relatives of the things in
arena_2.py, one mesh per object; scripts/world/slide/pirate.gd puts them along the track. tools/blender/build.sh slide_pirate.py"""
import math
import os
import random
import sys

import numpy as np
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arena_2  # noqa: E402
import shapes  # noqa: E402
import slide_paint  # noqa: E402
from arena import ROPE, SHADE, SNOW, TAU, WOOD, WOOD_DARK, WOOD_LIGHT, smooth  # noqa: E402
from slide_paint import ball, blob, bones, box, dye, facing, look, made, mesh_of, mix, place, rope, sheet, slab, snow, stick, turned  # noqa: E402

NAVY, RED, CREAM, GOLD, IRON = "#2b3558", "#e0473f", "#fbf1dc", "#ffc52e", "#4d5a75"
TEAL, STEEL = "#1fa3a8", "#8593a8"


def grain(o, top=1.0, seed=0.0):
    """Wood: lighter above, dark stripes round it."""
    return dye(o, lambda p, n, c: mix(mix(c, WOOD_DARK, 0.45 * (1 - smooth(0, top, p.z)) + 0.25 * max(0.0, -n.z)), WOOD_LIGHT, 0.35 * (math.sin(9 * math.atan2(n.y, n.x) + 3 * p.z + seed) > 0.2) + 0.25 * max(0.0, n.z)))


def plank(at, size, color=WOOD, turn=(0, 0, 0)):
    o = box((0, 0, 0), size, color, bevel=0)
    dye(o, lambda p, n, c: mix(mix(c, WOOD_LIGHT, 0.35 * max(0.0, n.z) + 0.2 * (n.y < -0.5)), WOOD_DARK, 0.4 * max(0.0, -n.z)))
    return place(o, at, turn)


def hoop(at, r, thick, color=ROPE, around=9):
    """A rope or an iron band round a pole: a belt of one row."""
    x, y, z = at
    return turned([(r, z - thick), (r + thick * 0.9, z), (r, z + thick)], (x, y, 0), color, around=around, sharp=180)


# --- the ships ---

def ship():
    """The great ship of the pirates: 15 m long, its bow to +Y, the water at z = 0, the sails across; 15 m high."""
    parts = []
    n = 12

    def rail(t):
        """t = 0 stern .. 1 bow: y, half width, height."""
        y = -7.0 + 14.0 * t
        wide = 2.5 * (0.82 + 0.18 * math.sin(math.pi * min(1.0, t * 1.5))) * (1 - max(0.0, (t - 0.5) / 0.5) ** 2.6) + 0.04
        high = 2.5 + 2.4 * max(0.0, 0.32 - t) / 0.32 + 1.5 * max(0.0, (t - 0.6) / 0.4) ** 2
        return y, wide, high

    def skin(t, v):
        y, wide, high = rail(t)
        return y + 1.3 * v * t ** 4 - 0.7 * v * (1 - t) ** 4, wide * (0.55 + 0.45 * math.sin(math.pi / 2 * min(1, v * 1.15)) ** 0.7), -0.8 + (high + 0.8) * v
    bands = ((0.0, 0.42, WOOD_DARK, 2, 0), (0.42, 0.62, WOOD, 1, 0), (0.62, 0.68, GOLD, 1, 0.05), (0.68, 0.92, RED, 1, 0), (0.92, 1.0, GOLD, 1, 0.07))
    for s in (-1, 1):
        for a, b, c, rows, out in bands:
            o = facing(sheet("hull", lambda u, v: (lambda q: (s * (q[1] + out), q[0], q[2]))(skin(u, a + (b - a) * v)), n, rows, look(c)), (s, 0, 0))
            parts.append(dye(o, lambda p, m, q: mix(q, "#3c2414", 0.45 * (1 - smooth(-0.3, 2.0, p.z)))))
        o = facing(sheet("inside", lambda u, v: (lambda q: (s * q[1] * 0.95, q[0], q[2]))(skin(u, 0.72 + 0.28 * v)), n, 1, look(WOOD_DARK)), (-s, 0, 0.1))
        parts.append(dye(o))
        for t in (0.36, 0.49, 0.62):  # ports with cannons
            y, wide, _h = rail(t)
            z = 1.45
            x = wide * 0.985
            parts += [box((s * x, y, z), (0.12, 0.72, 0.66), GOLD, bevel=0), box((s * (x + 0.03), y, z), (0.12, 0.54, 0.48), "#3a2418", bevel=0),
                      stick((s * x, y, z), (s * (x + 0.55), y, z + 0.04), 0.17, IRON, around=7, end=0.14)]
        for t, q in ((0.08, 1.0), (0.40, 0.8), (0.60, 1.0), (0.80, 0.7)):
            y, wide, high = rail(t)
            parts.append(snow((0.22, q, 0.16), (s * (wide - 0.05), y - (0.5 if t < 0.1 else 0), high + 0.06), 8, 4))
    # the stern: windows that shine
    y, wide, high = rail(0.0)
    outline = [(-wide * 0.62, -0.8), (wide * 0.62, -0.8), (wide * 0.98, 1.6), (wide * 1.0, high), (wide * 0.5, high + 0.45), (-wide * 0.5, high + 0.45), (-wide, high), (-wide * 0.98, 1.6)]
    o = slab(outline, -0.1, 0.1, WOOD)
    parts.append(place(dye(o, lambda p, m, c: mix(c, WOOD_DARK, 0.6 * (1 - smooth(-0.5, 2.4, p.z)))), (0, y - 0.62, 0), (0.0, 0, 0)))
    yy = y - 0.76
    for x in (-1.3, 0.0, 1.3):
        parts += [box((x, yy, 3.35), (1.0, 0.10, 1.15), GOLD, bevel=0), dye(box((x, yy - 0.03, 3.35), (0.78, 0.10, 0.93), "#ffe28a", "glow", bevel=0)),
                  box((x, yy - 0.07, 3.35), (0.07, 0.06, 0.95), GOLD, bevel=0), box((x, yy - 0.07, 3.35), (0.80, 0.06, 0.07), GOLD, bevel=0)]
    for z in (2.35, 4.35):
        parts.append(box((0, yy, z), (wide * 2.0, 0.16, 0.16), GOLD, bevel=0))
    parts += bones(lambda x, z, k: (x * 1.9, yy - 0.0 - 0.02 * k + 0.10, 1.35 + z * 1.9), CREAM, NAVY, (0, -1, 0))
    parts.append(snow((1.6, 0.4, 0.22), (0, y - 0.6, high + 0.45), 10, 4))
    for s in (-1, 1):  # lanterns at the stern
        parts += [stick((s * 1.7, y - 0.6, high + 0.1), (s * 1.7, y - 0.6, high + 0.7), 0.05, WOOD_DARK, around=5), ball((s * 1.7, y - 0.6, high + 0.95), (0.24, 0.24, 0.30), "#ffd55e", "glow", 7, 5), snow((0.26, 0.26, 0.12), (s * 1.7, y - 0.6, high + 1.25), 7, 4)]
    # decks
    for t0, t1, v in ((0.0, 0.30, 0.86), (0.30, 1.0, 0.80)):
        at = [skin(t, v if t0 == 0 else v) for t in np.linspace(t0, t1, 6)]
        z = 4.0 if t0 == 0 else 2.0
        v_ = [(s * q[1] * 0.96, q[0], z) for s in (-1, 1) for q in at]
        parts.append(dye(facing(mesh_of("deck", v_, [(k, k + 1, 7 + k, 6 + k) for k in range(5)], look(WOOD_LIGHT)), (0, 0, 1))))
    parts.append(plank((0, rail(0.30)[0], 3.0), (4.6, 0.15, 2.0)))
    parts.append(rope([(0, 6.6, 3.7), (0, 8.6, 4.6), (0, 10.4, 5.2)], [0.26, 0.20, 0.10], WOOD, around=7, steps=1))
    # masts and square sails
    for y, high, sails in ((-0.6, 14.5, ((4.6, 5.1, 3.6, 3.0, "sign"), (9.1, 3.0, 3.3, 2.5, "stripes"))), (3.7, 12.0, ((4.6, 3.4, 3.3, 2.7, "stripes"), (8.3, 2.6, 2.7, 2.1, "plain")))):
        parts.append(turned([(0.26, 1.8), (0.20, high * 0.6), (0.11, high)], (0, y, 0), WOOD, around=8))
        for z0, tall, low, up_, what in sails:
            z1 = z0 + tall
            def cloth(u, v, z0=z0, z1=z1, low=low, up_=up_, y=y):
                w = low + (up_ - low) * v
                belly = 1.0 * math.sin(math.pi * min(1.0, 0.12 + v * 0.95)) * (0.35 + 0.65 * math.sin(math.pi * u))
                return ((2 * u - 1) * w, y + 0.25 + belly, z0 + (z1 - z0) * v + 0.45 * math.sin(math.pi * u) * (1 - v) ** 2)
            cols = 6 if what != "stripes" else 7
            for side in (-1, 1):
                if what == "stripes":
                    for k in range(cols):
                        o = facing(sheet("sail", lambda u, v: cloth((k + u) / cols, v), 1, 5, look((RED, CREAM)[k % 2])), (0, side, 0))
                        parts.append(dye(o, lambda p, m, c: mix(c, "#7a5a86", 0.22 * (1 - smooth(z0, z1, p.z)))))
                else:
                    o = facing(sheet("sail", cloth, cols, 5, look(CREAM if what == "plain" else NAVY)), (0, side, 0))
                    parts.append(dye(o, lambda p, m, c: mix(mix(c, "#7a5a86", 0.22 * (1 - smooth(z0, z1, p.z))), "#ffffff", 0.10 * max(0.0, math.sin(p.x * 2)))))
                if what == "sign":
                    parts += bones(lambda x, z, k: tuple(np.array(cloth(0.5 + x * 0.78, 0.52 + z * 0.92)) + (0, side * 0.05 * k, 0)), CREAM, NAVY, (0, side, 0))
            parts.append(stick((-up_ - 0.35, y + 0.1, z1 + 0.05), (up_ + 0.35, y + 0.1, z1 + 0.05), 0.11, WOOD_DARK, around=6))
            for x, q in ((-up_ * 0.6, 0.9), (up_ * 0.25, 1.1)):
                parts.append(snow((q, 0.17, 0.13), (x, y + 0.1, z1 + 0.18), 7, 4))
        parts.append(turned([(0.35, 0), (0.62, 0.12), (0.70, 0.75), (0.58, 0.75), (0.5, 0.2)], (0, y, high * 0.96 - 0.9), WOOD_LIGHT, around=8))
        parts += pennant((0.05, y, high + 0.15), 1.9 if y < 0 else 1.4, NAVY if y < 0 else RED)
    for a, b in (((0, 3.7, 11.6), (0, 10.3, 5.2)), ((0, -0.6, 13.6), (0, 3.7, 11.6)), ((0, -0.6, 13.6), (0, -6.8, 5.0))):
        parts.append(rope([a, b], 0.045, "#6b533c", around=3, steps=1))
    for s in (-1, 1):  # nets of ropes
        for y, top in ((-0.6, 9.4), (3.7, 8.0)):
            for d in (-0.8, 0.8):
                parts.append(rope([(s * 2.3, y + d, 2.6), (s * 0.15, y, top)], 0.05, "#6b533c", around=3, steps=1))
            for k in (0.18, 0.36, 0.54):
                x = s * (2.3 + (0.15 - 2.3) * k)
                parts.append(rope([(x, y - 0.8 * (1 - k), 2.6 + (top - 2.6) * k), (x, y + 0.8 * (1 - k), 2.6 + (top - 2.6) * k)], 0.035, "#6b533c", around=3, steps=1))
    made("Ship", parts)


def pennant(at, long, color, sign=False):
    """A flag in the wind towards +X, both sides."""
    parts = []
    x, y, z = at

    def cloth(u, v):
        return (x + long * u, y + 0.13 * long * math.sin(u * 5) * u, z - long * 0.55 * v - 0.10 * long * math.sin(u * 4) + long * 0.10 * u * (0.5 - v))
    for side in (-1, 1):
        parts.append(dye(facing(sheet("flag", cloth, 5, 1, look(color)), (0, side, 0)), lambda p, n, c: mix(c, "#ffffff", 0.22 * max(0.0, math.sin((p.x - x) / long * 5)))))
        if sign:
            parts += bones(lambda a, b, k: tuple(np.array(cloth(0.5 + a * 0.85, 0.5 - b * 1.4)) + (0, side * 0.02 * k, 0)), CREAM, color, (0, side, 0))
    return parts


def boats():
    """The two little ships of the battle, stuck in the snow, bow to +X; 4.4 m long."""
    slide_paint.lighter(arena_2)
    arena_2.SHIP.update({"at": (0.0, 0.0), "turn": 0.0})
    for name, team in (("BoatBlue", "blue"), ("BoatOrange", "orange")):
        made(name, arena_2.ship(team) + [place(o, (2.5, -1.35, 0), (0, 0, 0.3)) for o in anchor_parts()])


# --- trees and rocks ---

def crown(top, long, count=7, seed=0):
    parts = []
    for k in range(count):
        a = TAU * k / count + 0.2 + seed
        q = long * (1 + 0.10 * math.sin(3 * k + seed))
        d, s = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
        n = 4
        v = []
        for i in range(n + 1):
            t = i / n
            mid = top + d * q * t + (0, 0, q * (0.34 * math.sin(math.pi * 0.75 * t) - 0.62 * t ** 2.2) + 0.05)
            w = q * 0.23 * math.sin(math.pi * (0.10 + 0.88 * t) ** 0.8) * (0.74 if i % 2 else 1.12)
            v += [tuple(mid + s * w * e + (0, 0, -0.32 * w * abs(e))) for e in (-1, 0, 1)]
        f = [(3 * i + e, 3 * i + e + 1, 3 * i + e + 4, 3 * i + e + 3) for i in range(n) for e in (0, 1)]
        for side in (1, -1):
            o = facing(mesh_of("leaf", v, f, look("#43a558")), (0, 0, side))
            parts.append(dye(o, lambda p, m, c: mix(mix(c, "#2c7a49", 0.75 if side < 0 else 0.25 * (p.z < top[2])), "#f6fbff", 0.0 if side < 0 else 0.92 * smooth(0.60, 0.30, float(np.dot(np.array(p) - top, d)) / q))))
    parts.append(snow((q * 0.24, q * 0.24, q * 0.13), tuple(top + (0, 0, q * 0.09)), 7, 3, color="#ffffff"))
    return parts


def palm_parts(at, high, bend, long, seed=0):
    parts = []
    base = np.array((*at, 0.0))
    line = [base + (bend * t ** 2, 0.10 * bend * t, high * t - 0.15) for t in np.linspace(0, 1, 6)]
    for k, (a, b) in enumerate(zip(line, line[1:])):
        q = high * (0.062 - 0.005 * k)
        o = shapes.tube("ring", [tuple(a), tuple(b + (b - a) * 0.10)], [q * 0.84, q * 1.10], look(("#a3724a", "#8a5c38")[k % 2]), around=6, steps=1)
        parts.append(dye(o, lambda p, n, c: mix(c, "#5f3d24", 0.35 * max(0.0, n.x))))
    top = line[-1]
    for a in (3.9, 5.3):
        parts.append(ball(tuple(top + (0.17 * math.cos(a), 0.17 * math.sin(a), -0.08)), 0.14, "#6d4426", around=6, rings=4))
    return parts + crown(top, long, seed=seed) + [snow((0.55, 0.5, 0.2), (at[0], at[1], 0.05), 7, 3)]


def palm():
    made("Palm", palm_parts((0, 0), 4.2, 0.9, 1.9))


def iceberg():
    """Cliffs of ice with thick hats of snow, instead of the usual icebergs."""
    parts = arena_2.rock(0, 0, 3.0, 3.6, 3) + arena_2.rock(3.4, -0.6, 2.1, 1.9, 5) + arena_2.rock(-3.0, -0.9, 1.9, 1.2, 8)
    made("Iceberg", parts)


def fish_rock():
    """A stone with the sign of the fish, 3 m high."""
    parts = []
    rnd = random.Random(4)
    for x, y, r, h in ((0, 0, 1.55, 2.9), (1.55, 0.2, 0.95, 1.5), (-1.45, 0.3, 0.8, 1.0)):
        rough = [rnd.uniform(0.9, 1.12) for _ in range(9)]

        def stone(u, v):
            a = TAU * u
            k = rough[round(u * 9) % 9] if v < 0.99 else 1.0
            return (x + r * k * (1.05 - 0.32 * v ** 2) * math.cos(a), y + r * k * 0.72 * (1.05 - 0.32 * v ** 2) * math.sin(a), -0.3 + (h + 0.3) * v)
        o = sheet("stone", stone, 9, 3, look("#7f8fb0"), closed=True, flat=True)
        parts.append(dye(o, lambda p, n, c: mix(mix(c, "#55648c", 0.5 * (1 - smooth(0, h, p.z))), "#a9b6d0", 0.4 * max(0.0, -n.x))))
        parts.append(snow((r * 0.86, r * 0.64, 0.34), (x, y, h), 12, 6))
        parts.append(snow((r * 0.9, 0.5, 0.25), (x, y - r * 0.62, 0), 10, 4))
    o = slab([(1.15 * math.cos(a), 0.82 * math.sin(a)) for a in np.arange(12) * TAU / 12], -0.12, 0.12, "#5c6c94", bevel=0.05)
    parts.append(place(o, (0, -1.05, 1.52), (-0.10, 0, 0.0)))
    parts += [place(q, (0, -1.19, 1.52), (-0.10, 0, 0.0)) for q in bones(lambda x, z, k: (x * 1.75, -0.012 * k, z * 1.75), "#fff6df", "#5c6c94", (0, -1, 0))]
    made("FishRock", parts)


# --- treasure and things from the ship ---

def chest_parts(coins=8):
    """Open, full of gold; 1.5 m wide."""
    w, d, h = 1.5, 0.95, 0.62
    wood = "#8d5530"
    parts = [plank((0, 0, h / 2), (w, d, h), wood)]
    for x in (-w / 2 + 0.07, w / 2 - 0.07):
        parts.append(box((x, 0, h / 2), (0.17, d + 0.06, h + 0.04), GOLD, "shine", bevel=0))
    for z in (0.06, h - 0.03):
        parts.append(box((0, 0, z), (w + 0.05, d + 0.05, 0.10), GOLD, "shine", bevel=0))
    parts.append(box((0, -d / 2 - 0.05, h - 0.08), (0.26, 0.08, 0.30), "#ffe07a", "shine", bevel=0.02, segments=1))
    parts.append(ball((0, -d / 2 - 0.09, h - 0.08), (0.045, 0.02, 0.06), "#5b3a20", around=6, rings=4))
    lid = []

    def bow(u, v):
        a = math.pi * u
        return ((v - 0.5) * w, -d / 2 * math.cos(a), 0.42 * math.sin(a))
    for scale, side, c in ((1.0, 1, wood), (0.92, -1, "#6a3c20")):
        lid.append(facing(sheet("lid", lambda u, v: tuple(np.array(bow(u, v)) * scale), 7, 1, look(c)), (0, 0, side)))
    for v in (0.04, 0.96):
        lid.append(rope([tuple(np.array(bow(u, v)) * 1.01) for u in np.linspace(0, 1, 8)], 0.06, GOLD, "shine", around=4, steps=1, wide=1.5))
    for o in lid:
        dye(o)
        place(o, (0, -d / 2, 0))
        place(o, (0, d / 2, h), (-1.2, 0, 0))
    parts += lid
    heap_ = blob("gold", (w * 0.45, d * 0.43, 0.32), (0, 0, h - 0.04), look("#ffcf3d", "glow"), around=12, rings=8)
    parts.append(dye(heap_, lambda p, n, c: mix(c, "#e09a1c", 0.75 * (math.sin(21 * p.x + 2) * math.sin(25 * p.y) > 0.05))))
    rnd = random.Random(2)
    for k in range(coins):  # coins on top and spilt in front
        x, y, z = (rnd.uniform(-0.5, 0.5), rnd.uniform(-0.3, 0.2), h + 0.24) if k < 5 else (rnd.uniform(-1.0, 1.0), rnd.uniform(-0.95, -0.65), 0.08)
        o = slab([(0.13 * math.cos(a), 0.13 * math.sin(a)) for a in np.arange(8) * TAU / 8], -0.02, 0.02, "#ffd84f", "glow")
        parts.append(place(dye(o, lambda p, n, c: mix(c, "#f0a81e", 0.5 * (abs(n.y) < 0.5))), (x, y, z), (rnd.uniform(0.9, 1.6), rnd.uniform(-0.5, 0.5), rnd.uniform(0, 3))))
    for x, c in ((-0.28, "#ff4f6d"), (0.34, "#43c9f0")) if coins else ():
        o = turned([(0.02, -0.12), (0.13, 0.02), (0.08, 0.10)], (x, -0.22, h + 0.36), c, "glow", around=6, sharp=10)
        parts.append(dye(o, lambda p, n, q: mix(q, "#ffffff", 0.45 * max(0.0, -n.x))))
    return parts


def barrel_parts(at, r=0.5, h=1.1, turn=(0, 0, 0), snowy=True):
    x = turned([(r * 0.78, 0.0), (r * 0.98, h * 0.33), (r * 0.98, h * 0.67), (r * 0.80, h), (r * 0.70, h), (r * 0.68, h - 0.08)], (0, 0, 0), WOOD, around=9)
    dye(x, lambda p, n, c: mix(SNOW, SHADE, 0.1) if snowy and p.z > h - 0.12 and math.hypot(p.x, p.y) < r * 0.74 else mix(mix(c, WOOD_DARK, 0.45 * (1 - p.z / h)), WOOD_LIGHT, 0.5 * (math.sin(6 * math.atan2(p.y, p.x)) > 0.2)))
    parts = [x] + [turned([(r * k, h * t - 0.045), (r * k + 0.03, h * t), (r * k, h * t + 0.045)], (0, 0, 0), STEEL, around=10, sharp=180) for t, k in ((0.20, 0.93), (0.80, 0.93))]
    return [place(dye(o), at, turn) for o in parts]


def barrels():
    parts = barrel_parts((-0.62, 0.1, 0)) + barrel_parts((0.50, 0.25, 0)) + barrel_parts((0.0, 0.15, 1.08), turn=(0, 0, 0.4)) + barrel_parts((0.75, -0.55, 0.45), turn=(0, math.pi / 2, 0.5), snowy=False)
    for x, y in ((-0.6, -0.35), (0.35, 0.8), (1.2, -0.2)):
        parts.append(snow((0.6, 0.4, 0.18), (x, y, 0), 7, 3))
    made("Barrels", parts)
    crate = [box((0, 0, 0.55), (1.1, 1.1, 1.1), WOOD_LIGHT, bevel=0)]
    for sy in (-1, 1):
        for a in (-1, 1):
            crate += [plank((a * 0.48, sy * 0.56, 0.55), (0.16, 0.06, 1.12)), plank((0, sy * 0.56, 0.55 + a * 0.48), (1.12, 0.06, 0.16)), plank((sy * 0.56, a * 0.48, 0.55), (0.06, 0.16, 1.12)), plank((sy * 0.56, 0, 0.55 + a * 0.48), (0.06, 1.12, 0.16))]
        crate.append(plank((0, sy * 0.57, 0.55), (1.25, 0.05, 0.15), turn=(0, 0.78, 0)))
    crate.append(snow((0.55, 0.55, 0.16), (0, 0, 1.10), 10, 5))
    # a coil of rope beside it
    crate.append(dye(turned([(0.36, 0.0), (0.44, 0.07), (0.37, 0.14), (0.43, 0.21), (0.35, 0.28), (0.40, 0.35), (0.30, 0.42), (0.18, 0.36)], (1.05, -0.15, 0), ROPE, around=10), lambda p, n, c: mix(c, "#8a6335", 0.6 * (math.cos(p.z / 0.07 * math.pi) > 0))))
    crate += barrel_parts((-0.95, 0.35, 0), 0.42, 0.95) + [snow((0.6, 0.4, 0.16), (-0.6, -0.5, 0), 9, 4)]
    made("Crate", [place(dye(o), turn=(0, 0, 0.0)) for o in crate])


def cannon():
    """It looks to -Y and a bit up; a heap of snowballs beside it."""
    tube_ = turned([(0.02, -0.72), (0.14, -0.68), (0.10, -0.58), (0.30, -0.50), (0.33, -0.30), (0.27, 0.0), (0.22, 0.75), (0.30, 0.82), (0.29, 0.98), (0.19, 0.98), (0.17, 0.80), (0.01, 0.80)], (0, 0, 0), IRON, "shine", around=12)
    dye(tube_, lambda p, n, c: mix("#1d2233" if p.z > 0.79 and math.hypot(p.x, p.y) < 0.2 else c, "#9fb0cc", 0.35 * max(0.0, -n.y)))
    parts = [place(tube_, (0, 0, 0.80), (math.pi / 2 - 0.22, 0, 0))]
    for s in (-1, 1):
        parts.append(place(slab([(-0.75, 0.15), (0.55, 0.15), (0.55, 0.45), (0.1, 0.72), (-0.75, 0.40)], -0.07, 0.07, RED), (s * 0.33, 0, 0.10), (0, 0, -math.pi / 2)))
        for y in (-0.42, 0.55):
            parts.append(place(dye(turned([(0.24, -0.06), (0.24, 0.06)], (0, 0, 0), WOOD_LIGHT, around=10), lambda p, n, c: mix(c, WOOD_DARK, 0.6 * (math.hypot(p.x, p.y) > 0.2) * (abs(n.z) < 0.5))), (s * 0.47, y, 0.24), (0, math.pi / 2, 0)))
    for i, (x, y, z) in enumerate(((1.05, 0, 0.2), (1.45, 0.1, 0.2), (1.22, 0.38, 0.2), (1.24, 0.15, 0.52), (-0.95, -0.3, 0.2))):
        parts.append(dye(ball((x, y, z), 0.22, SNOW, around=9, rings=6), lambda p, n, c: mix(c, SHADE, 0.7 * max(0.0, 0.3 - n.z))))
    parts += [snow((1.0, 0.7, 0.15), (0.3, 0.2, 0), 12, 4), snow((0.22, 0.4, 0.10), (0, 0.15, 1.10), 8, 4)]
    made("Cannon", parts)


def anchor_parts():
    c = STEEL
    parts = [rope([(0.17 * math.cos(a), 0, 1.72 + 0.17 * math.sin(a)) for a in np.arange(8) * TAU / 8], 0.055, c, "shine", around=5, steps=1, closed=True, up=(0, 1, 0)), stick((0, 0, 0.1), (0, 0, 1.56), 0.09, c, "shine", around=6),
             stick((-0.42, 0, 1.32), (0.42, 0, 1.32), 0.07, c, "shine", around=6),
             rope([(-0.70, 0, 0.72), (-0.52, 0, 0.32), (0, 0, 0.10), (0.52, 0, 0.32), (0.70, 0, 0.72)], 0.095, c, "shine", around=5, steps=2)]
    for s in (-1, 1):
        parts.append(place(slab([(-0.20, -0.12), (0.20, -0.12), (0, 0.26)], -0.05, 0.05, c, "shine"), (s * 0.70, 0, 0.78), (0, -s * 0.25, 0)))
    for o in parts:
        dye(o, lambda p, n, q: mix(mix(q, "#22304a", 0.35 * max(0.0, -n.z)), "#ffffff", 0.35 * max(0.0, n.z)))
        o.data.transform(Matrix.Scale(0.62, 4))
        place(o, turn=(-0.25, 0.15, 0))
    return [dye(o) for o in parts] + [snow((0.5, 0.35, 0.16), (0, 0.05, 0), 7, 3)]


def pier():
    """A gangway of planks: it begins on the bank and goes 8 m to +X over the water; posts with ropes, a lantern at its end. z = 0 is the snow."""
    parts = []
    rnd = random.Random(3)
    for k in range(12):
        x = -0.55 + k * 0.74
        parts.append(plank((x, rnd.uniform(-0.07, 0.07), 0.12), (0.66, 2.0, 0.12), (WOOD, "#b67e4a", "#9c6536")[rnd.randrange(3)], (0, 0, rnd.uniform(-0.03, 0.03))))
        if k % 3 == 1:
            parts.append(snow((0.22, 0.45, 0.06), (x, rnd.choice((-0.5, 0.5)), 0.18), 6, 3))
    for y in (-0.95, 0.95):
        parts.append(plank((3.5, y, -0.02), (8.4, 0.14, 0.16), WOOD_DARK))
        tops = []
        for x in (-0.4, 3.6, 7.7):
            parts += [grain(turned([(0.15, -3.0), (0.14, 1.05)], (x, y * 1.12, 0), WOOD, around=7)), snow((0.20, 0.20, 0.12), (x, y * 1.12, 1.07), 6, 3), hoop((x, y * 1.12, 0.78), 0.15, 0.06, around=7)]
            tops.append(np.array((x, y * 1.12, 0.78)))
        for a, b in zip(tops, tops[1:]):
            parts.append(rope([tuple(a * (1 - t) + b * t - (0, 0, 1.3 * t * (1 - t))) for t in np.linspace(0, 1, 6)], 0.05, ROPE, around=3, steps=1))
    parts += [stick((7.7, 1.06, 1.0), (7.7, 1.06, 2.6), 0.07, WOOD_DARK, around=6), stick((7.7, 1.06, 2.5), (7.7, 0.3, 2.5), 0.05, WOOD_DARK, around=5), ball((7.7, 0.35, 2.2), (0.19, 0.19, 0.25), "#ffd55e", "glow", 7, 5), snow((0.22, 0.22, 0.10), (7.7, 0.35, 2.45), 7, 4)]
    made("Pier", parts)


def flagline():
    """Two poles 7 m apart along Y with a string of flags; the sign of the fish on every other one. The flags look to -X and +X."""
    parts = []
    for y in (-3.5, 3.5):
        parts += [grain(turned([(0.13, -0.3), (0.10, 3.4)], (0, y, 0), WOOD, around=7), 3.0), snow((0.17, 0.17, 0.11), (0, y, 3.42), 7, 4), hoop((0, y, 3.05), 0.11, 0.06, around=7), snow((0.42, 0.42, 0.16), (0, y, 0), 8, 4)]

    def line(t):
        return -3.5 + 7 * t, 3.05 - 2.6 * t * (1 - t)
    parts.append(rope([(0, *line(t)) for t in np.linspace(0, 1, 9)], 0.035, ROPE, around=4, steps=1))
    for k in range(6):
        t = (k + 0.7) / 6.4
        y, z = line(t)
        c = (NAVY, RED, NAVY, GOLD, NAVY, TEAL)[k]
        for s in (-1, 1):
            v = [(s * 0.012, y - 0.42, z), (s * 0.012, y + 0.42, z), (s * 0.012 + 0.05, y + 0.36, z - 0.62), (s * 0.012 + 0.07, y, z - 0.98), (s * 0.012 + 0.05, y - 0.36, z - 0.62)]
            parts.append(dye(facing(mesh_of("flag", v, [(0, 1, 2, 3, 4)], look(c)), (s, 0, 0))))
            if c == NAVY:
                parts += bones(lambda a, b, n: (s * (0.012 + 0.012 * n) + 0.04, y + a * 0.68, z - 0.40 + b * 0.75), CREAM, NAVY, (s, 0, 0))
    made("Flagline", parts)


def lookout():
    """A mast in the snow with a basket on top and a flag: 7 m high."""
    parts = [grain(turned([(0.24, -0.4), (0.18, 3.5), (0.12, 7.2)], (0, 0, 0), WOOD, around=8), 6.0), snow((0.9, 0.9, 0.35), (0, 0, 0), 11, 5)]
    basket = turned([(0.40, 4.85), (0.72, 5.0), (0.82, 5.75), (0.70, 5.75), (0.62, 5.1), (0.1, 5.1)], (0, 0, 0), WOOD_LIGHT, around=10)
    parts.append(dye(basket, lambda p, n, c: mix(c, WOOD_DARK, 0.5 * (math.sin(10 * math.atan2(p.y, p.x)) > 0.3))))
    parts += [hoop((0, 0, 5.72), 0.80, 0.07, ROPE, 10), stick((-1.4, 0, 4.2), (1.4, 0, 4.2), 0.09, WOOD_DARK, around=6), snow((0.6, 0.14, 0.12), (-0.7, 0, 4.32), 7, 4), snow((0.45, 0.14, 0.10), (0.85, 0, 4.32), 7, 4)]
    for s in (-1, 1):
        for y in (-1, 1):
            parts.append(rope([(s * 1.2, y * 0.6, 0), (0, 0, 4.7)], 0.035, "#6b533c", around=3, steps=1))
        for k in range(1, 6):
            parts.append(rope([(s * 1.2 * (1 - k / 6.5), -0.6 * (1 - k / 6.5), 0.72 * k), (s * 1.2 * (1 - k / 6.5), 0.6 * (1 - k / 6.5), 0.72 * k)], 0.03, ROPE, around=3, steps=1))
        parts.append(rope([(s * 1.35, 0, 4.15), (s * 1.3, 0, 3.2)], 0.03, ROPE, around=3, steps=1))
    made("Lookout", parts + pennant((0.1, 0, 7.15), 1.9, NAVY, True))


def isle():
    """An islet in the lagoon with palms and a chest: 9 m wide, the water at z = 0."""
    rim = [(1 + 0.10 * math.sin(3 * a + 1) + 0.05 * math.sin(7 * a)) for a in np.arange(14) * TAU / 14]

    def land(u, v):
        a = TAU * u
        k = rim[round(u * 14) % 14]
        r, z = ((4.7, -0.8), (4.55, 0.35), (4.7, 0.55), (4.3, 0.78), (2.6, 1.15), (0.0, 1.35))[round(v * 5)]
        return (r * k * math.cos(a), r * k * 0.8 * math.sin(a), z)
    o = sheet("land", land, 14, 5, look(SNOW), closed=True)
    parts = [dye(o, lambda p, n, c: mix(mix("#3f9fc4", "#aee6f2", smooth(-0.6, 0.35, p.z)), c, smooth(0.36, 0.52, p.z)))]
    top = palm_parts((-1.6, 0.6), 5.4, -1.3, 2.3) + palm_parts((-0.6, 1.2), 4.0, 1.2, 1.9, 1)
    top += [place(q, (1.5, -0.6, 0.0), (0, 0, -0.25)) for q in (dye(o) for o in chest_parts(0))]
    parts += [place(dye(o), (0, 0, 1.12)) for o in top]
    made("Isle", parts)


# --- somebody lives in the barrel ---

def octopus():
    """Jumps out of a barrel (Den) with a hat on; the middle of its head is 0.55 above its origin."""
    skin, light = "#f0705a", "#ffb59a"
    parts = [dye(blob("head", (0.52, 0.48, 0.58), (0, 0, 0.62), look(skin, "soft"), around=14, rings=10), lambda p, n, c: mix(mix(c, light, 0.5 * max(0.0, n.z)), "#b8405a", 0.4 * max(0.0, -n.z)))]
    for k in range(5):  # none in front of its face
        a = -math.pi / 2 + TAU * (k + 0.75) / 5.5
        d = np.array((math.cos(a), math.sin(a), 0))
        line = [d * 0.25 + (0, 0, 0.30), d * 0.60 + (0, 0, 0.22), d * 0.88 + (0, 0, 0.42), d * 0.80 + (0, 0, 0.74)]
        parts.append(dye(rope([tuple(q) for q in line], [0.17, 0.14, 0.10, 0.06], skin, around=6, steps=2), lambda p, n, c: mix(c, light, 0.6 * (n.z < -0.2))))
    for s in (-1, 1):
        parts += [ball((s * 0.18, -0.43, 0.66), (0.115, 0.06, 0.14), "#ffffff", around=9, rings=6), ball((s * 0.17, -0.485, 0.65), (0.06, 0.03, 0.08), "#26222e", around=8, rings=5), ball((s * 0.17 - 0.02, -0.51, 0.68), 0.02, "#ffffff", around=5, rings=4),
                  ball((s * 0.33, -0.36, 0.50), (0.075, 0.03, 0.05), "#ff9c98", around=7, rings=4)]
    parts.append(rope([(-0.10, -0.47, 0.48), (0, -0.485, 0.43), (0.10, -0.47, 0.48)], 0.02, "#5a2030", around=4, steps=2))
    parts += [place(dye(o), (0, 0.02, 1.02), (-0.08, 0.0, 0)) for o in hat(0.50)]
    made("Octopus", parts)
    made("Den", barrel_parts((0, 0, 0), 0.72, 1.25, snowy=False) + barrel_parts((1.5, 0.5, 0)) + barrel_parts((-1.35, 0.9, 0.42), turn=(0, math.pi / 2, 0.5), snowy=False) + [snow((0.95, 0.7, 0.2), (0, -0.35, 0), 11, 4), snow((0.28, 0.12, 0.08), (0.45, -0.42, 1.25), 7, 4)])


def hat(r):
    """A pirate's hat, r = half the head: wide brims turned up in front and behind, gold edge, a fish bone."""
    parts = [dye(blob("crown", (r * 0.80, r * 0.72, r * 0.62), (0, 0, r * 0.12), look(NAVY), around=10, rings=6))]
    for s in (-1, 1):
        def brim(u, v, k=1.0):
            x = (2 * u - 1) * 1.42 * r
            t = 1 - (2 * u - 1) ** 2
            high = r * (0.12 + 0.95 * t ** 0.7)
            return (x, s * r * (0.18 + 0.72 * t ** 0.6 + 0.16 * v * t), -0.04 * r + high * v)
        for side in (1, -1):
            parts.append(dye(facing(sheet("brim", brim, 8, 2, look(NAVY)), (0, s * side, 0)), lambda p, n, c: mix(c, "#4a5a8c", 0.4 * max(0.0, p.z / r - 0.4))))
        parts.append(rope([brim(u, 1.0) for u in np.linspace(0, 1, 9)], r * 0.065, GOLD, around=3, steps=1))
        if s < 0:
            parts += bones(lambda x, z, k: (x * r * 1.15, -r * (0.99 - 0.36 * (x * 1.15) ** 2 + 0.03 * k) - 0.02, r * 0.52 + z * r * 1.15), CREAM, NAVY, (0, -1, 0))
    return parts


def snowman():
    """The captain of the snowmen: a great hat, a red shirt with stripes, a patch on his eye. 1.7 m high."""
    parts = []

    def body(p, n, c):
        return mix(c, "#b9cfe6", 0.75 * max(0.0, 0.15 - n.z))
    parts.append(dye(blob("low", (0.62, 0.60, 0.52), (0, 0, 0.42), look(SNOW), around=16, rings=8), body))
    # the shirt: rings of red and white round the belly
    for k in range(4):
        z0, z1 = 0.36 + 0.13 * k, 0.36 + 0.13 * (k + 1)
        prof = [(0.645 * math.sqrt(max(0.0, 1 - ((z - 0.42) / 0.55) ** 2)), z) for z in (z0, (z0 + z1) / 2, z1)]
        parts.append(dye(facing(sheet("shirt", lambda u, v: (lambda q: (q[0] * math.cos(TAU * u), q[0] * 0.97 * math.sin(TAU * u), q[1]))(prof[round(v * 2)]), 16, 2, look((RED, CREAM)[k % 2]), closed=True), (0, 0, 1)), lambda p, n, c: mix(c, "#7a2040", 0.3 * max(0.0, 0.2 - n.z))))
    parts.append(dye(blob("head", (0.42, 0.40, 0.38), (0, 0, 1.15), look(SNOW), around=14, rings=8), body))
    for i in range(6):
        a = TAU * i / 6
        parts.append(snow((0.28, 0.24, 0.14), (0.60 * math.cos(a), 0.56 * math.sin(a), 0.04), 7, 3))
    parts += [ball((0.15, -0.36, 1.20), (0.055, 0.035, 0.075), "#26222e", around=6, rings=5), ball((0.135, -0.395, 1.225), 0.017, "#ffffff", around=5, rings=4),
              ball((-0.15, -0.355, 1.20), (0.10, 0.045, 0.10), "#26222e", around=8, rings=4), rope([(-0.40, -0.12, 1.05), (-0.20, -0.36, 1.17), (0.05, -0.395, 1.30), (0.28, -0.29, 1.36)], 0.018, "#26222e", around=3, steps=2),
              dye(blob("nose", (0.066, 0.20, 0.066), (0, -0.53, 1.12), look("#f5862a"), taper=0.9, around=7, rings=5)),
              rope([(-0.16, -0.36, 0.985), (0.0, -0.39, 0.94), (0.18, -0.35, 1.00)], 0.022, "#26222e", around=4, steps=2)]
    for s in (-1, 1):
        parts += [stick((s * 0.52, 0, 0.72), (s * 0.80, -0.06, 1.02), 0.045, WOOD_DARK, around=6), ball((s * 0.255, -0.31, 1.06), (0.06, 0.03, 0.04), "#ffb0a4", around=7, rings=4)]
    parts.append(rope([(0.80, -0.06, 1.02), (0.86, -0.06, 1.16), (0.97, -0.06, 1.17), (1.00, -0.06, 1.04)], 0.032, "#dfe6ee", "soft", around=5, steps=3))  # a hook
    for a, b in (((-0.66, -0.05, 0.88), (-0.86, -0.06, 0.92)), ((-0.72, -0.05, 0.95), (-0.72, -0.06, 1.18))):
        parts.append(stick(a, b, 0.028, WOOD_DARK, around=5))
    parts += [place(dye(o), (0, 0.0, 1.36), (-0.06, 0.0, 0)) for o in hat(0.43)]
    made("Snowman", parts)


# --- the gate ---

def arch():
    """Two masts, a board from a ship with the sign of the fish, ropes and flags. Its feet are 3.9 m from the middle, like those of the usual one."""
    parts = []
    for s in (-1, 1):
        x = s * 3.95
        parts += [grain(turned([(0.42, -0.5), (0.36, 2.6), (0.30, 5.4)], (x, 0, 0), WOOD, around=10), 4.5), snow((0.42, 0.42, 0.24), (x, 0, 5.42), 9, 5), snow((1.2, 1.0, 0.45), (x + s * 0.4, -0.1, 0.05), 12, 5)]
        for z in (1.0, 1.16, 1.32, 3.55, 3.71, 3.87):
            parts.append(hoop((x, 0, z), 0.36, 0.10, (ROPE, "#b98f57")[round(z * 100) % 32 == 0], 10))
        parts += [place(o, (x + s * 1.35, -0.25, 0), (0, 0, 0.4)) for o in barrel_parts((0, 0, 0), 0.55, 1.2)]
        parts += [stick((x, 0, 3.0), (s * 2.7, 0, 4.25), 0.14, WOOD_DARK, around=6)]
        parts += [rope([(x - s * 0.3, -0.35, 3.3), (x - s * 0.5, -0.35, 2.95)], 0.035, ROPE, around=4, steps=1), dye(ball((x - s * 0.5, -0.35, 2.65), (0.24, 0.24, 0.30), "#ffd55e", "glow", 8, 6), lambda p, n, c: mix(c, "#ff9d2e", 0.6 * abs(n.z))), snow((0.27, 0.27, 0.12), (x - s * 0.5, -0.35, 2.96), 8, 4)]
        parts += pennant((x, 0, 6.45), 1.5, RED) + [stick((x, 0, 5.3), (x, 0, 6.5), 0.07, WOOD_DARK, around=5)]
    for k, (z, w) in enumerate(((4.30, 7.5), (4.72, 8.3), (5.14, 7.8))):  # three rough boards
        parts.append(box((0.08 * (-1) ** k, -0.05, z), (w, 0.26, 0.40), ("#b67e4a", WOOD, "#9c6536")[k], bevel=0.05, segments=1, edge=WOOD_LIGHT))
        parts += [ball((x, -0.20, z), 0.055, STEEL, "soft", 6, 4) for x in (-3.3, 3.3)]
    for x, q in ((-2.6, 0.9), (-0.8, 1.1), (1.2, 1.0), (2.9, 0.8)):
        parts.append(snow((q, 0.26, 0.17), (x, -0.05, 5.37), 9, 5))
    shield = [(1.25 * math.cos(a), 1.05 * math.sin(a)) for a in np.arange(14) * TAU / 14]
    parts += [place(slab(shield, -0.10, 0.10, GOLD, bevel=0.04), (0, -0.25, 4.85)), place(slab([(x * 0.88, z * 0.86) for x, z in shield], -0.05, 0.05, NAVY), (0, -0.36, 4.85))]
    parts += bones(lambda x, z, k: (x * 1.85, -0.42 - 0.015 * k, 4.85 + z * 1.9), CREAM, NAVY, (0, -1, 0))
    for s in (-1, 1):  # crossed oars behind the shield
        parts += [stick((-s * 1.5, 0.05, 3.55), (s * 1.75, 0.05, 6.35), 0.075, WOOD_LIGHT, around=6), place(blob("blade", (0.20, 0.05, 0.42), (0, 0, 0), look(RED), around=8, rings=6), (s * 1.9, 0.05, 6.5), (0, s * 0.86, 0))]
    line = [(x, -0.3, 4.05 - 0.55 * (1 - (x / 3.3) ** 2)) for x in np.linspace(-3.3, 3.3, 9)]
    parts.append(rope(line, 0.035, ROPE, around=4, steps=1))
    for i in range(8):
        x = -2.8 + i * 0.8
        z = 4.05 - 0.55 * (1 - (x / 3.3) ** 2)
        for side in (-1, 1):
            parts.append(dye(facing(mesh_of("flag", [(x - 0.27, -0.3, z), (x + 0.27, -0.3, z), (x, -0.32, z - 0.58)], [(0, 1, 2)], look((RED, CREAM, TEAL, GOLD)[i % 4])), (0, side, 0))))
    made("Arch", parts)


def posts():
    parts = [grain(turned([(0.14, -0.2), (0.13, 0.90)], (0, 0, 0), WOOD, around=7)), snow((0.19, 0.19, 0.11), (0, 0, 0.90), 7, 4), hoop((0, 0, 0.63), 0.13, 0.08, ROPE, 7)]
    made("Post", parts)
    o = rope([(0, t, 0.63 - 0.96 * t * (1 - t)) for t in np.linspace(0, 1, 7)], 0.042, ROPE, around=4, steps=1)
    made("Rope", [dye(o)])


# --- far away: only round the camera ---

def far():
    """Pale islands and a ship on the horizon, 200 m away: flat colours (paint_glow), the haze is painted already."""
    def hill(x, r, h, c, y=0.0):
        return dye(sheet("hill", lambda u, v: (x + r * math.cos(math.pi * u) * (1 - v * 0.75), y, -4 + (h + 4) * v * (1 - 0.25 * abs(math.cos(math.pi * u)) * (0.5 + 0.5 * math.sin(7 * u + x)))), 9, 3, look(c, "glow")), lambda p, n, q: mix(q, "#e9fbff", 0.75 * smooth(h * 0.35, h * 0.62, p.z)))
    parts = [facing(o, (0, -1, 0)) for o in (hill(0, 26, 17, "#8fd2dc"), hill(-22, 17, 9, "#9fdce2", -1), hill(24, 14, 7, "#9fdce2", -1))]
    for x, h in ((-30, 9), (-26, 12), (22, 11), (28, 8)):
        parts.append(dye(facing(mesh_of("trunk", [(x - 0.4, -2, 0), (x + 0.4, -2, 0), (x + 1.8, -2, h), (x + 1.2, -2, h)], [(0, 1, 2, 3)], look("#7cbcc6", "glow")), (0, -1, 0))))
        for a in (0.2, 0.9, 1.6, 2.3, 2.95):
            d = np.array((math.cos(a), math.sin(a)))
            tip = np.array((x + 1.5, h)) + d * 4.4 - (0, 2.2)
            mid = np.array((x + 1.5, h)) + d * 2.6 + (0, 0.5)
            parts.append(dye(facing(mesh_of("leaf", [(x + 1.5, -2, h), (mid[0], -2, mid[1] - 0.8), (tip[0], -2, tip[1]), (mid[0], -2, mid[1] + 0.8)], [(0, 1, 2, 3)], look("#74bfae", "glow")), (0, -1, 0))))
    made("FarIsle", parts)
    dark, cloth = "#7fb3c4", "#dff3f4"
    parts = [slab([(-9, -2), (9, -2), (12, 5), (7, 3.5), (-6, 3.5), (-8, 6), (-11, 6)], -0.1, 0.1, dark, "glow")]
    for x, h, w in ((-4.5, 17, 4.2), (3.5, 20, 4.8), (9, 14, 2.6)):
        parts.append(slab([(x - 0.25, 2), (x + 0.25, 2), (x + 0.15, h + 2), (x - 0.15, h + 2)], -0.3, -0.2, dark, "glow"))
        parts.append(slab([(x - w, 5), (x + w * 0.9, 5), (x + w * 0.75, h * 0.6), (x - w * 0.8, h * 0.6)], -0.5, -0.4, cloth, "glow"))
        parts.append(slab([(x - w * 0.75, h * 0.63), (x + w * 0.7, h * 0.63), (x + w * 0.5, h), (x - w * 0.55, h)], -0.5, -0.4, "#f3c9c0" if x == 3.5 else cloth, "glow"))
    made("FarShip", [dye(o) for o in parts])
    # a cloud, and a gull 2 m wide
    parts = []
    for x, z, r in ((0, 0, 9), (-9, -1.5, 6.5), (9.5, -1, 7), (-16, -3, 4), (17, -3, 4.5), (3, 4.5, 6)):
        parts.append(dye(blob("puff", (r, 2, r * 0.72), (x, 0, z), look("#ffffff", "glow"), around=12, rings=8), lambda p, n, c: mix(c, "#cfe9f3", 0.8 * smooth(1.5, -4.5, p.z))))
    made("Cloud", parts)
    parts = [ball((0, 0, 0), (0.13, 0.42, 0.13), "#ffffff", around=6, rings=5), ball((0, 0.44, 0.02), (0.05, 0.12, 0.04), "#f5a02a", around=5, rings=4)]
    for s in (-1, 1):
        v = [(0, 0.20, 0.05), (0, -0.15, 0.05), (s * 0.65, 0.12, 0.34), (s * 0.60, -0.16, 0.32), (s * 1.35, -0.18, 0.12)]
        for side in (-1, 1):
            parts.append(dye(facing(mesh_of("wing", v, [(0, 1, 3, 2), (2, 3, 4)], look("#eef4fa")), (0, 0, side)), lambda p, n, c: mix(c, "#5d6b88", smooth(0.9, 1.35, abs(p.x)))))
    made("Gull", parts)


shapes.reset()
for thing in (ship, iceberg, boats, palm, fish_rock, barrels, cannon, pier, flagline, lookout, isle, octopus, snowman, arch, posts, far):
    thing()
made("Chest", chest_parts() + [snow((1.1, 0.75, 0.12), (0, 0, 0), 12, 4)])
slide_paint.ramp("#b9804a", "#9c6536", WOOD, WOOD_DARK)
slide_paint.boost(GOLD, "#17506f", knobs=WOOD_LIGHT)
slide_paint.merged(("Isle", "BoatBlue", "BoatOrange", "Iceberg", "Pier", "Cannon"))
slide_paint.merged(("Chest", "Arch"), ("paint_glow",))
shapes.export("slide/pirate")
slide_paint.count()
