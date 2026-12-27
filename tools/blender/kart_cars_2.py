"""The other six karts (docs/references/kart_cars_2.jpg): pirate, donut, dino, fire, monster, royal. How they are made: kart_cars.py.
tools/blender/build.sh "kart_cars_2.py [id ...]" """
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kart_cars import *  # noqa: E402,F401,F403
from kart_cars import WOOD, WOOD_DARK, WOOD_LIGHT, board, both, both as _both, body_shade, grain, smooth, spline, tree  # noqa: E402,F401

SIX = {}


def kart(make):
    SIX[make.__name__] = make
    return make


def spiral(o, around, colors, wide=2, turn=1):
    """The stripes of a candy stick on a rope: every face has one clear colour."""
    o.data.materials.clear()
    for c in colors:
        o.data.materials.append(look(c))
    for k, p in enumerate(o.data.polygons):
        p.material_index = ((k // around) + turn * (k % around)) // wide % len(colors)
    return o


def arc_line(points, n):
    return [tuple(spline(points, t)) for t in np.linspace(0, len(points) - 1, n)]


@kart
def pirate():
    inside = "#5a3420"
    keys = [(-1.42, 0.05, 0.42, 0.86), (-1.32, 0.17, 0.28, 0.86), (-1.05, 0.42, 0.17, 0.83), (-0.6, 0.61, 0.13, 0.79), (-0.1, 0.68, 0.13, 0.77), (0.4, 0.68, 0.15, 0.80), (0.8, 0.63, 0.22, 0.93), (1.1, 0.58, 0.30, 1.0), (1.24, 0.56, 0.34, 1.02)]
    o = hull(keys, WOOD, full=2.9, sharp=50)
    on = tree(o)

    def planks(p, n, c):
        k = math.floor(p.z / 0.115)
        c = mix(c, (WOOD_LIGHT, WOOD_DARK, WOOD)[k % 3], 0.30)
        return mix(c, WOOD_DARK, 0.25 * (0.5 + 0.5 * math.sin(p.y * 9 + k * 2.3)))
    parts = [tint(cut(o, 0.26, inside), body_shade(0.26, inside, more=planks)), lip(on, 0.040, "#c9864a")]
    # dark joints between the planks and the thick golden brown rails, following the ship
    for f, thick, c in ((0.42, 0.014, "#6d3d20"), (0.74, 0.032, WOOD_LIGHT)):
        for s in (-1, 1):
            pts = []
            for t in np.linspace(0.6, len(keys) - 1.02, 11):
                y, w, z0, z1 = spline(keys, t)
                h = f * 2 - 1
                x = w * (1 - abs(h) ** 2.9) ** (1 / 2.9)
                pts.append((s * (x + 0.004), y, (z0 + z1) / 2 + h * (z1 - z0) / 2))
            parts.append(rope(pts, thick, c, around=4, steps=1))
    # the railing on the bow and on the stern
    for s in (-1, 1):
        rail = [(s * w * 0.93, y, z) for y, w, z in ((-1.30, 0.20, 0.99), (-1.02, 0.46, 0.95), (-0.60, 0.62, 0.91), (-0.34, 0.65, 0.86))]
        parts.append(rope(rail, 0.030, WOOD_LIGHT, around=5, steps=1))
        parts += [stick((p[0], p[1], p[2] - 0.17), p, 0.020, WOOD, around=4) for p in rail[:-1]]
        rail = [(s * 0.62, 0.56, 0.92), (s * 0.60, 0.80, 1.07), (s * 0.55, 1.18, 1.10)]
        parts.append(rope(rail, 0.032, WOOD_LIGHT, around=5, steps=1))
        parts += [stick((p[0], p[1], p[2] - 0.17), p, 0.020, WOOD, around=4) for p in ((s * 0.60, 0.80, 1.07), (s * 0.58, 0.99, 1.09))]
        parts.append(turned([(0.045, -0.2), (0.045, 0.03), (0.06, 0.05), (0.05, 0.09), (0.02, 0.12)], (s * 0.55, 1.20, 1.10), GOLD, around=6))
    parts += [board((0, 1.20, 1.10), (1.06, 0.06, 0.05), WOOD_LIGHT)] + [stick((x, 1.20, 0.98), (x, 1.20, 1.09), 0.020, WOOD, around=4) for x in (-0.3, -0.1, 0.1, 0.3)]
    # the stern with its lit windows
    parts += [board((0, 1.26, 0.40 + 0.115 * k), (1.10 - 0.05 * abs(k - 2.6) ** 1.6, 0.045, 0.112), (WOOD, "#a8652f", "#c07f46")[k % 3], seed=k * 1.9, bevel=0.0) for k in range(5)]
    parts += [board((0, 1.285, 0.955), (1.20, 0.07, 0.06), GOLD), board((0, 1.285, 0.36), (0.86, 0.07, 0.05), GOLD)]
    for x in (-0.31, 0, 0.31):
        parts += [box((x, 1.285, 0.70), (0.22, 0.05, 0.26), GOLD, bevel=0.0), box((x, 1.305, 0.70), (0.165, 0.04, 0.205), "#ffe27a", bevel=0.0), box((x, 1.325, 0.70), (0.018, 0.02, 0.21), "#b97a1c", bevel=0.0), box((x, 1.325, 0.70), (0.17, 0.02, 0.018), "#b97a1c", bevel=0.0)]
    parts += both(lambda s: [stick((s * 0.24, 1.10, 0.27), (s * 0.24, 1.42, 0.29), 0.06, "#4b4f5a", around=9), stick((s * 0.24, 1.40, 0.29), (s * 0.24, 1.46, 0.292), 0.075, "#5d626e", around=9), stick((s * 0.24, 1.455, 0.29), (s * 0.24, 1.468, 0.29), 0.05, DARK, around=9)])
    # guns on the sides, only for show
    parts += both(lambda s: [stick((s * 0.60, y, 0.50), (s * 0.80, y, 0.50), 0.045, "#4b4f5a", around=6) for y in (0.02, 0.32)] + [box((s * 0.675, y, 0.50), (0.05, 0.16, 0.16), GOLD, bevel=0.0) for y in (0.02, 0.32)])
    # the chest, low enough to see the penguin over it
    cx, cy, cz = 0.0, 0.98, 0.98
    lid = [(-0.13, 0.0), (0.13, 0.0), (0.13, 0.10), (0.11, 0.16), (0.055, 0.20), (-0.055, 0.20), (-0.11, 0.16), (-0.13, 0.10)]
    for x0, x1, c, k in ((-0.24, 0.24, "#8a4b26", 1.0), (-0.255, -0.195, GOLD, 1.08), (0.195, 0.255, GOLD, 1.08), (-0.03, 0.03, GOLD, 1.06)):
        parts.append(place(slab([(a * k, b * k) for a, b in lid], x0, x1, c, bevel=0.0), (cx, cy, cz), (0, 0, math.pi / 2)))
    parts += [box((0, cy + 0.145, cz + 0.09), (0.10, 0.03, 0.10), "#ffe08a", bevel=0.01, segments=1), box((0, cy + 0.137, cz + 0.115), (0.50, 0.012, 0.03), GOLD, bevel=0.0)]
    # the bow: a beam, an anchor
    parts.append(stick((0, -1.25, 0.84), (0, -1.66, 1.02), 0.050, WOOD_LIGHT, around=6, end=0.035))
    parts.append(ball((0, -1.67, 1.025), 0.048, GOLD, around=6, rings=4))
    for s in (-1, 1):
        x, y, z = s * 0.36, -1.19, 0.52
        parts += [stick((x, y, z + 0.13), (x, y, z - 0.10), 0.018, "#5b6675", around=5), rope([(x - s * -0.09, y + 0.07, z - 0.03), (x + s * 0.05, y + 0.03, z - 0.10), (x, y, z - 0.12), (x - s * 0.06, y - 0.05, z - 0.09), (x - s * 0.09, y - 0.08, z - 0.02)], 0.018, "#5b6675", around=4, steps=1), ring((x, y, z + 0.155), 0.03, 0.010, "#5b6675", count=6, around=3, flat="y")]
    # the mast stands to the left, beside the penguin's face; its flag flies above
    mx, my = 0.46, -0.62
    parts += [stick((mx, my, 0.70), (mx, my, 2.02), 0.045, WOOD_LIGHT, around=8, end=0.034), turned([(0.075, 0.0), (0.08, 0.06), (0.05, 0.08)], (mx, my, 0.80), GOLD, around=8), ball((mx, my, 2.05), 0.055, GOLD, around=7, rings=4)]
    parts.append(stick((mx - 0.30, my, 1.60), (mx + 0.26, my, 1.60), 0.026, WOOD, around=6))
    parts += [ball((mx + dx, my - 0.01, 1.555), (0.10, 0.06, 0.065), "#fff7e6", around=7, rings=4) for dx in (-0.20, 0.0, 0.17)]
    parts += [ring((mx + dx, my, 1.585), 0.045, 0.011, "#e0bd84", count=8, around=3, flat="x") for dx in (-0.10, 0.09, 0.25)]
    parts.append(rope([(mx - 0.02, my - 0.03, 1.66), (0.28, -1.0, 1.24), (0.02, -1.50, 0.97)], 0.014, "#e0bd84", around=3, steps=3))
    # the flag blows backwards; a fish bone on both sides
    fy, fz = my + 0.04, 1.86

    def cloth(u, v):
        return (mx + 0.34 * u + 0.04 * math.sin(u * 5.0) * u, fy + 0.40 * u - (0.10 * u if abs(v - 0.5) < 0.1 else 0) * (u > 0.99), fz + (v - 0.5) * 0.32 * (1 - 0.06 * u) - 0.02 * u)
    flag = [sheet("flag", cloth, 8, 4, look("#2c3140"), both=True)]
    bones = [(0.10, 0.0, 0.055), (0.62, 0.0, 0.0)]
    for side in (-1, 1):
        def at(u, h):
            p = cloth(u, 0.5 + h / 0.32)
            return (p[0] + side * 0.010, p[1], p[2])
        head = [at(0.14 + 0.115 * math.cos(a), 0.07 * math.sin(a)) for a in np.linspace(0, TAU, 9)[:-1]]
        spine = [at(0.24, 0.012), at(0.24, -0.012), at(0.74, -0.012), at(0.74, 0.012)]
        faces = [(head, [tuple(range(8))]), (spine, [(0, 1, 2, 3)])]
        faces += [([at(u - 0.022, h), at(u + 0.022, h), at(u + 0.022, -h), at(u - 0.022, -h)], [(0, 1, 2, 3)]) for u, h in ((0.36, 0.075), (0.48, 0.062), (0.60, 0.048))]
        faces.append(([at(0.72, 0.0), at(0.86, 0.075), at(0.82, 0.0), at(0.86, -0.075)], [(0, 1, 2, 3)]))
        for v, f in faces:
            m = mesh_of("bone", v, f, look("#fffaf0"))
            if m.data.polygons[0].normal.x * side < 0:
                m.data.flip_normals()
            flag.append(m)
    made("SwayFlag", flag, pivot=(mx, my, fz))
    steer((0, -0.44, 0.93), color=WOOD_DARK, body=parts)
    return finish(parts, "soft", wheels=wheel("wood", 0.40, 0.24, "#a9683a", "#c58448", GOLD, "#4a4f5a"), front=(0.74, -0.86, 0.37), back=(0.79, 0.86, 0.40), exhaust=((0.24, 1.47, 0.29), (-0.24, 1.47, 0.29)))


def cookie_wheel(r, wide):
    """Two plain cocoa cookies with cream between them and a fish on each side."""
    w = wide / 2
    cocoa, dark, cream = "#6b3f2a", "#4d2b1d", "#fff3dc"
    bump = lambda k: 1.0 if k % 2 else 0.965  # noqa: E731
    prof = [(-w, r * 0.80, cocoa), (-w * 0.86, r * 0.97, cocoa), (-w * 0.40, r, cream), (-w * 0.34, r * 0.94, cream), (w * 0.34, r * 0.94, cream), (w * 0.40, r, cocoa), (w * 0.86, r * 0.97, cocoa), (w, r * 0.80, cocoa)]
    parts = [spun(prof, 22, wave=bump)]
    light = "#b9794a"
    for s in (-1, 1):
        x = s * (w + 0.006)
        body = [(0.40, 0.0), (0.26, 0.17), (0.02, 0.24), (-0.20, 0.13), (-0.48, 0.28), (-0.40, 0.0), (-0.48, -0.28), (-0.20, -0.13), (0.02, -0.24), (0.26, -0.17)]
        v = [(x, 0, 0)] + [(x, a * r * 1.05, b * r * 1.05) for a, b in body]
        m = mesh_of("fish", v, [(0, 1 + i, 1 + (i + 1) % 10) for i in range(10)], look(light))
        if m.data.polygons[0].normal.x * s < 0:
            m.data.flip_normals()
        parts.append(m)
        if s > 0:
            for k in range(12):
                a = TAU * k / 12
                parts.append(ball((w, 0.66 * r * math.cos(a), 0.66 * r * math.sin(a)), (0.012, 0.028, 0.028), light, around=6, rings=3))
            parts.append(ball((w + 0.006, r * 0.24, r * 0.05), (0.01, 0.018, 0.018), dark, around=6, rings=3))
    for o in parts:
        dye(o, lambda p, n, c: mix(c, "#ffffff", 0.08 * max(0.0, n.x)))
    return parts


@kart
def donut():
    pink, dough, dark = "#ff7fbd", "#e9a24e", "#b56a24"
    ax, ay, tx, ty, tz, cz, cy = 0.775, 0.86, 0.235, 0.26, 0.27, 0.62, 0.10

    def ring_at(a, b, k=1.0):
        """Round the ring at a, round the tube at b (0 = outside, quarter = top)."""
        return ((ax + tx * k * math.cos(b)) * math.cos(a), cy + (ay + ty * k * math.cos(b)) * math.sin(a), cz + tz * k * math.sin(b))
    n = 28
    o = sheet("dough", lambda u, v: ring_at(TAU * u, TAU * (v + 0.52)), n, 8, look(dough), closed=True)
    if sum((p.center - Vector((ax * p.center.x / max(math.hypot(p.center.x, p.center.y - cy), 0.1), cy + ay * (p.center.y - cy) / max(math.hypot(p.center.x, p.center.y - cy), 0.1), cz))).dot(p.normal) for p in o.data.polygons) < 0:
        o.data.flip_normals()
    parts = [tint(o, lambda p, n, c: mix(mix(c, "#ffdf9c", smooth(0.10, 0.0, abs(p.z - 0.60)) * 0.8), dark, 0.75 * smooth(0.50, 0.36, p.z)))]
    # the icing runs down in waves
    drip = lambda a: 0.42 + 0.30 * math.sin(a * 7) + 0.16 * math.sin(a * 11 + 1)  # noqa: E731

    def icing(u, v):
        a = TAU * u
        low = 0.10 - 0.62 * max(0.0, drip(a))
        b = low + (math.pi * 1.06 - low) * v
        return ring_at(a, b, 1.075 - 0.05 * (v == 0.0) - 0.05 * (v == 1.0))
    ice = sheet("icing", icing, 42, 7, look(pink), closed=True)
    if sum(p.normal.z for p in ice.data.polygons) < 0:
        ice.data.flip_normals()
    on = tree(ice)
    parts.append(tint(ice, lambda p, n, c: mix(c, "#ffc4e2", 0.45 * max(0.0, n.z) ** 2)))
    rnd = random.Random(7)
    colors = ("#ffe14a", "#3fc9d8", "#ffffff", "#ff5548", "#8f6bf0", "#7bdc6a")
    count = 0
    for k in range(48):
        a = TAU * (k * 0.381966 % 1.0)
        b = (0.10, 0.75, 1.45, 2.1)[k % 4] + rnd.uniform(-0.2, 0.2)
        p, q = np.array(ring_at(a, b, 1.085)), np.array(ring_at(a, b, 0.9))
        way = (p - q) / np.linalg.norm(p - q)
        side = np.cross(way, (rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.6, 0.6)))
        side /= np.linalg.norm(side)
        parts.append(stick(p - side * 0.045, p + side * 0.045, 0.017, colors[k % 6], around=4))
        count += 1
    # sweets
    for a, c in ((0.98, "#8fe04e"), (2.16, "#ff4a4a"), (4.05, "#a566e8"), (5.4, "#ffab1f")):
        x, y, z = ring_at(a, 1.35, 1.02)
        parts.append(turned([(0.085, -0.03), (0.092, 0.03), (0.075, 0.10), (0.04, 0.135), (0.01, 0.145)], (x, y, z), c, around=8))
    for s in (-1, 1):  # two canes behind, one on each side of the penguin
        x, y = s * 0.66, 0.72
        line = [(x, y, 0.80), (x, y, 1.02), (x, y, 1.24), (x + s * 0.03, y, 1.36), (x + s * 0.12, y, 1.42), (x + s * 0.22, y, 1.37), (x + s * 0.24, y, 1.26)]
        parts.append(spiral(rope(arc_line(line, 20), 0.042, WHITE, around=5, steps=1), 5, (WHITE, "#f0304a"), 3))
    # the floor, and bumpers of candy in front and behind
    parts.append(turned([(0.30, 0.0), (0.62, 0.05), (0.66, 0.10), (0.60, 0.12)], (0, cy, 0.20), "#c98a3e", around=16, deep=1.15))
    for y0, y1 in ((-0.92, -1.17), (1.06, 1.36)):
        line = [(-0.74, y0, 0.38), (-0.52, (y0 + 2 * y1) / 3, 0.37), (0, y1, 0.37), (0.52, (y0 + 2 * y1) / 3, 0.37), (0.74, y0, 0.38)]
        parts.append(spiral(rope(arc_line(line, 21), 0.062, WHITE, around=5, steps=1), 5, (WHITE, "#ff5fa8"), 3))
    parts += both(lambda s: [stick((s * 0.22, 1.05, 0.27), (s * 0.22, 1.42, 0.28), 0.055, "#8a5232", around=8, end=0.07), stick((s * 0.22, 1.41, 0.28), (s * 0.22, 1.425, 0.28), 0.05, "#fff3dc", around=8)])
    steer((0, -0.40, 1.02), color="#7a3f28", metal=WHITE, body=parts)
    return finish(parts, wheels=cookie_wheel(0.39, 0.20), front=(0.80, -0.86, 0.36), back=(0.82, 0.98, 0.39), exhaust=((0.22, 1.43, 0.28), (-0.22, 1.43, 0.28)), axles="#ffd9ec", springy=1.4)


@kart
def dino():
    green, dark, belly, orange = "#5fcb3a", "#2f9e38", "#ffe48a", "#ff8a2b"
    inside = "#1f6b3a"
    parts = [hull([(-1.0, 0.18, 0.40, 0.80), (-0.85, 0.44, 0.24, 0.94), (-0.5, 0.60, 0.15, 0.93), (0.0, 0.68, 0.13, 0.90), (0.45, 0.68, 0.14, 0.94), (0.85, 0.52, 0.22, 0.94), (1.12, 0.30, 0.36, 0.88), (1.28, 0.14, 0.50, 0.80)], green, full=2.2),
             ball((0, -0.86, 0.92), (0.33, 0.30, 0.36), green), ball((0, -1.02, 1.16), (0.36, 0.33, 0.30), green), ball((0, -1.32, 1.05), (0.285, 0.28, 0.20), green), ball((0, -1.24, 0.92), (0.25, 0.26, 0.12), green)]
    parts += both(lambda s: [ball((s * 0.20, -1.08, 1.36), (0.13, 0.13, 0.12), green), ball((s * 0.66, 0.44, 0.42), (0.15, 0.30, 0.30), green), ball((s * 0.60, 0.36, 0.12), (0.13, 0.20, 0.09), green), ball((s * 0.46, -0.98, 0.48), (0.11, 0.20, 0.10), green, rot=(0.5, 0, 0))])
    o = melt(parts, 0.05, 5, 1180)
    on = tree(o)

    def skin(p, n, c):
        front = smooth(-0.25, -0.65, p.y)
        c = mix(c, "#9be85a", 0.5 * smooth(0.75, 1.0, p.z) * smooth(0.3, 0.8, n.z))
        c = mix(c, belly, smooth(0.34, 0.22, p.z) * (abs(p.x) < 0.62))
        c = mix(c, belly, front * smooth(0.27, 0.19, abs(p.x)) * smooth(0.90, 0.80, p.z) * (n.y < -0.1))
        return mix(c, dark, 0.35 * smooth(0.2, -0.6, n.z) * (p.z > 0.4))
    parts = [tint(cut(o, 0.26, inside, sharp=70), body_shade(0.26, inside, more=skin)), lip(on, 0.042, "#8be24f", around=6)]
    for z in (0.40, 0.52, 0.64, 0.76):
        parts.append(stripe(on, [(x, -2.0, z + 0.03 * (x / 0.2) ** 2) for x in np.linspace(-0.19, 0.19, 6)], 0.018, (0, 1, 0), "#e8bd55", (0, 0, 1), 0.012))
    # spots
    for s in (-1, 1):
        for y, z, r in ((0.10, 0.64, 0.085), (-0.16, 0.50, 0.06), (0.74, 0.70, 0.07), (0.62, 0.40, 0.055), (0.44, 0.52, 0.075), (0.98, 0.60, 0.05), (-0.36, 0.72, 0.05), (-0.92, 1.12, 0.045)):
            parts.append(decal(on, round_line(r, 9, 1.2), (s * 2, y, z), (-s, 0, 0), dark, out=0.012, rings=1))
    # the face: eyes, nostrils, a broad smile with teeth
    parts += both(lambda s: eye((s * 0.245, -1.20, 1.34), 0.115, (s * 0.55, -0.85, 0.12), look_in=-s * 0.12))
    parts += both(lambda s: [ball((s * 0.10, -1.565, 1.14), (0.030, 0.018, 0.024), "#2a7a30", around=7, rings=4), decal(on, round_line(0.05, 9), (s * 2, -1.24, 1.06), (-s, 0.25, 0), "#ff9d8a", out=0.012, rings=1)])
    line = []
    for a in np.linspace(-1.35, 1.35, 11):  # round the snout
        start, way = Vector((math.sin(a) * 1.0, -1.18 - math.cos(a) * 1.0, 0.955 + 0.075 * (a / 1.35) ** 2)), Vector((-math.sin(a), math.cos(a), 0))
        hit = on.ray_cast(start, way)
        line.append((np.array(hit[0]), -np.array(way)))
    v = []
    for k, (p, w) in enumerate(line):
        q = 1 - (abs(k - 5) / 5) ** 2
        v += [tuple(p + w * 0.014 + np.array((0, 0, 0.040 * q + 0.004))), tuple(p + w * 0.018 + np.array((0, 0, -0.065 * q)))]
    m = mesh_of("mouth", v, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(10)], look("#8d1f2a"))
    if sum(p.normal.y for p in m.data.polygons) > 0:
        m.data.flip_normals()
    parts.append(m)
    for k in range(1, 10):
        p, w = line[k]
        q = 1 - (abs(k - 5) / 5) ** 2
        parts.append(stick(p + w * 0.012 + np.array((0, 0, 0.042 * q + 0.008)), p + w * 0.026 + np.array((0, 0, 0.042 * q - 0.055)), 0.026, WHITE, around=4, end=0.004))
    parts += both(lambda s: [stick((s * (0.60 + 0.075 * k), 0.17, 0.06), (s * (0.60 + 0.085 * k), 0.09, 0.03), 0.034, WHITE, around=4, end=0.008) for k in (-1, 0, 1)] + [stick((s * (0.46 + 0.05 * k), -1.13, 0.40), (s * (0.46 + 0.055 * k), -1.18, 0.33), 0.024, WHITE, around=4, end=0.006) for k in (-1, 0, 1)])

    def spike(at, way, size):
        at, way = np.array(at, float), np.array(way, float) / np.linalg.norm(way)
        return turned_to([(size * 0.52, -0.03), (size * 0.42, size * 0.35), (size * 0.22, size * 0.8), (0.008, size)], at, way, orange)
    for p, w, r in (((0, -1.10, 1.44), (0, -0.2, 1), 0.15), ((0, -0.90, 1.38), (0, 0.5, 1), 0.17), ((0, -0.72, 1.18), (0, 1, 0.8), 0.15), ((0, 0.92, 0.92), (0, 0.3, 1), 0.15)):
        parts.append(spike(p, w, r))
    # the tail swings; it rises behind and bends to the side
    way = [(0, 1.02, 0.66), (0.02, 1.24, 0.72), (0.10, 1.44, 0.84), (0.23, 1.56, 1.02), (0.36, 1.58, 1.24), (0.44, 1.52, 1.46)]
    size = [0.25, 0.215, 0.165, 0.115, 0.07, 0.022]
    tail = [tint(rope(way, size, green, around=10, steps=2), lambda p, n, c: mix(mix(c, belly, smooth(0.1, -0.7, n.z) * 0.9 if p.y < 1.55 else 0.0), "#9be85a", 0.4 * max(0.0, n.z)))]
    for k in range(1, 5):
        p, q = np.array(way[k]), np.array(way[k + 1]) - np.array(way[k - 1])
        up_ = np.cross(np.cross(q, (0, 0, 1)), q)
        up_ /= np.linalg.norm(up_)
        if up_[1] > 0 and k > 3:
            up_ = -up_
        tail.append(spike(p + up_ * size[k] * 0.85, up_, 0.16 - 0.022 * k))
    made("SwayTail", tail, pivot=(0, 1.06, 0.68))
    parts += both(lambda s: [stick((s * 0.30, 0.98, 0.26), (s * 0.30, 1.32, 0.30), 0.05, METAL, around=8), stick((s * 0.30, 1.31, 0.30), (s * 0.30, 1.325, 0.30), 0.036, DARK, around=8)])
    parts += backrest(0.76, 0.96, "#2f8a45", 0.58, 0.22)
    steer((0, -0.40, 1.02), color="#1f5a35", body=parts)
    return finish(parts, wheels=wheel("tractor", 0.39, 0.31, "#1f7a3c", "#ffd02e", "#fff0a0", "#2f9a50"), front=(0.80, -0.62, 0.35), back=(0.80, 1.0, 0.39), exhaust=((0.30, 1.34, 0.30), (-0.30, 1.34, 0.30)), springy=1.3)


def turned_to(profile, at, way, color, around=7):
    """A small turned thing standing at a point and looking along way."""
    o = turned(profile, (0, 0, 0), color, around=around)
    turn = Vector((0, 0, 1)).rotation_difference(Vector(tuple(way))).to_matrix().to_4x4()
    o.data.transform(turn)
    o.data.transform(__import__("mathutils").Matrix.Translation(tuple(at)))
    return o


@kart
def fire():
    main, yellow, white = "#ec2226", "#ffc62e", "#f7f8fa"
    inside = LEATHER
    hole = (0.0, 0.17, 0.57, 0.63)
    o = box((0, 0.36, 0.56), (1.34, 1.80, 0.68), main, bevel=0.07)
    on = tree(o)
    parts = [tint(cut(o, 0.26, inside, hole=hole, full=3.4), body_shade(0.26, inside)), lip(on, 0.038, "#a3141c", hole=hole, full=3.4)]
    # the cab
    cab = hull([(-1.37, 0.60, 0.30, 0.62), (-1.35, 0.655, 0.23, 0.72), (-1.24, 0.67, 0.22, 0.98), (-1.12, 0.665, 0.22, 1.13), (-0.98, 0.66, 0.22, 1.17), (-0.62, 0.66, 0.22, 1.17), (-0.54, 0.64, 0.22, 1.14), (-0.51, 0.60, 0.26, 1.08)], main, around=20, steps=2, full=6.0, sharp=55)
    cab_on = tree(cab)
    parts.append(cab)
    glass, shine = "#3d5a78", "#a9d8f5"
    pane = [(-0.235, -0.12), (0.235, -0.12), (0.235, 0.10), (0.20, 0.13), (-0.20, 0.13), (-0.235, 0.10)]
    for s in (-1, 1):
        parts += [decal(cab_on, pane, (s * 0.29, -2.2, 0.93), (0, 1, 0), glass, out=0.02, rings=2), decal(cab_on, [(-0.05, -0.09), (0.03, -0.09), (0.12, 0.10), (0.04, 0.10)], (s * 0.29 - 0.05, -2.2, 0.93), (0, 1, 0), shine, out=0.03, rings=1),
                  decal(cab_on, [(-0.19, -0.12), (0.19, -0.12), (0.19, 0.12), (-0.10, 0.12) if s < 0 else (-0.19, 0.12), (-0.19, 0.02) if s < 0 else (-0.19, 0.0)], (s * 2, -0.83, 0.93), (-s, 0, 0), glass, out=0.02, rings=1)]
        parts += [ball((s * 0.47, -1.36, 0.50), (0.095, 0.05, 0.095), CHROME, around=10, rings=4), ball((s * 0.47, -1.385, 0.50), (0.070, 0.045, 0.070), "#fff2b0", around=9, rings=4), box((s * 0.47, -1.37, 0.365), (0.15, 0.05, 0.055), "#ff9a1f", bevel=0.015, segments=1)]
        parts += [stick((s * 0.64, -1.10, 0.74), (s * 0.78, -1.14, 0.80), 0.016, METAL, around=5), box((s * 0.79, -1.14, 0.84), (0.05, 0.07, 0.17), CHROME, bevel=0.02, segments=1)]
        parts.append(box((s * 0.674, 0.36, 0.50), (0.014, 1.76, 0.075), yellow, bevel=0.0))
        parts.append(box((s * 0.676, -0.86, 0.50), (0.014, 0.62, 0.075), yellow, bevel=0.0))
        # the ladder on the side
        parts += [box((s * 0.735, 0.44, z), (0.045, 1.42, 0.045), white, bevel=0.0) for z in (0.64, 0.83)]
        parts += [box((s * 0.735, y, 0.735), (0.03, 0.04, 0.16), white, bevel=0.0) for y in np.linspace(-0.16, 1.04, 6)]
        # fenders
        for y, z, r in ((-0.86, 0.36, 0.44), (0.92, 0.38, 0.46)):
            fender = sheet("fender", lambda u, v: (s * (0.63 + 0.17 * u), y - (r + 0.03 * math.sin(math.pi * u)) * math.cos(math.pi * (0.03 + 0.94 * v)), z + (r + 0.03 * math.sin(math.pi * u)) * math.sin(math.pi * (0.03 + 0.94 * v))), 2, 9, look(white), both=True)
            parts.append(fender)
        parts += [box((s * 0.49, 1.275, 0.72), (0.15, 0.04, 0.13), "#ffd9d2", bevel=0.015, segments=1), box((s * 0.49, 1.285, 0.75), (0.11, 0.045, 0.05), "#ff3b30", bevel=0.0), box((s * 0.49, 1.285, 0.695), (0.11, 0.045, 0.04), "#ffab1f", bevel=0.0)]
        parts += [box((s * 0.28, -0.80, 1.20), (0.22, 0.20, 0.09), "#d3202a", bevel=0.0)]
        parts += [box((s * 0.36, 1.03, 0.98), (0.05, 0.16, 0.22), METAL, bevel=0.02, segments=1)]
    parts += [box((0, -1.37, 0.27), (1.42, 0.16, 0.13), white, bevel=0.04, segments=1), box((0, 1.30, 0.30), (1.38, 0.16, 0.13), white, bevel=0.04, segments=1), box((0, 1.268, 0.52), (1.24, 0.014, 0.075), yellow, bevel=0.0), box((0, -1.365, 0.50), (0.52, 0.05, 0.24), CHROME, bevel=0.02, segments=1)]
    parts += [box((0, -1.392, 0.425 + 0.05 * k), (0.44, 0.02, 0.022), "#59616e", bevel=0.0) for k in range(4)]
    parts.append(box((0, -0.80, 1.195), (0.84, 0.24, 0.05), white, bevel=0.02, segments=1))
    # the round badge with the fish at the back
    at = (0, 3, 0.70)
    parts += [decal(on, round_line(0.135, 14), at, (0, -1, 0), white, out=0.016, rings=1), *fish_on(on, at, (0, -1, 0), 0.15, "#f58a1e")]
    # the hose on its reel, lying across behind the penguin
    prof = [(-0.33, 0.19, METAL), (-0.29, 0.19, METAL), (-0.285, 0.10, "#3f95e8")]
    for k in range(6):
        x = -0.27 + 0.09 * k
        prof += [(x, 0.125, "#3f95e8"), (x + 0.045, 0.158, "#5fb0f5")]
    prof += [(0.27, 0.125, "#3f95e8"), (0.285, 0.10, METAL), (0.29, 0.19, METAL), (0.33, 0.19, METAL)]
    reel = spun(prof, 12, sharp=60)
    parts.append(place(reel, (0, 1.03, 1.02)))
    parts += both(lambda s: ball((s * 0.335, 1.03, 1.02), (0.03, 0.06, 0.06), "#ec2226", around=8, rings=5))
    parts.append(rope([(0.10, 1.17, 0.98), (0.16, 1.25, 0.86), (0.34, 1.33, 0.60), (0.56, 1.40, 0.50)], 0.032, "#3f95e8", around=5, steps=2))
    parts.append(stick((0.52, 1.385, 0.515), (0.64, 1.44, 0.46), 0.030, GOLD, around=7, end=0.045))
    parts += both(lambda s: [stick((s * 0.24, 1.10, 0.20), (s * 0.24, 1.42, 0.20), 0.05, CHROME, around=8), stick((s * 0.24, 1.41, 0.20), (s * 0.24, 1.425, 0.20), 0.036, DARK, around=8)])
    # the light that turns: one half bright, one half dark
    lamp = turned([(0.085, 0.0), (0.085, 0.09), (0.065, 0.15), (0.02, 0.175)], (0, -0.80, 1.22), "#ffd23a", around=10)
    dye(lamp, lambda p, n, c: mix("#ff9d0a", "#fff6c0", smooth(-0.02, 0.04, p.x)))
    made("SpinLight", [lamp], pivot=(0, -0.80, 1.22))
    steer((0, -0.45, 1.00), body=parts)
    return finish(parts, wheels=wheel("tractor", 0.38, 0.28, rim="#ec2226", hub="#ffd9d2"), front=(0.78, -0.86, 0.36), back=(0.78, 0.92, 0.38), exhaust=((0.24, 1.43, 0.20), (-0.24, 1.43, 0.20)))


@kart
def monster():
    main, deep = "#2f8ff0", "#1c62b8"
    inside = LEATHER
    hole = (0.0, 0.17, 0.555, 0.60)
    o = hull([(-1.24, 0.34, 0.70, 0.86), (-1.18, 0.52, 0.60, 0.98), (-0.95, 0.62, 0.55, 1.08), (-0.6, 0.66, 0.57, 1.17), (-0.1, 0.68, 0.57, 1.18), (0.45, 0.68, 0.57, 1.20), (0.85, 0.62, 0.56, 1.18), (1.10, 0.50, 0.62, 1.08), (1.20, 0.34, 0.70, 0.96)], main, full=2.7)
    on = tree(o)
    parts = [tint(cut(o, 0.60, inside, hole=hole, around=24), body_shade(0.60, inside)), lip(on, 0.038, deep, hole=hole)]
    # fenders bulging over the wheels
    parts += both(lambda s: [ball((s * 0.56, y, 0.86), (0.20, 0.34, 0.20), main, around=9, rings=5) for y in (-0.80, 0.84)])
    # the face
    parts += both(lambda s: eye((s * 0.36, -1.15, 0.99), 0.165, (s * 0.22, -1, 0.16), look_in=-s * 0.12, flat=0.6))
    parts += [box((0, -1.215, 0.80), (0.34, 0.06, 0.13), CHROME, bevel=0.04)] + [box((0, -1.245, 0.765 + 0.035 * k), (0.27, 0.02, 0.014), "#59616e", bevel=0.0) for k in range(3)]
    bow = lambda y, d, x: [(-x, y - d * 1.1, 0.66), (-x * 0.55, y - d * 0.2, 0.655), (0, y, 0.655), (x * 0.55, y - d * 0.2, 0.655), (x, y - d * 1.1, 0.66)]  # noqa: E731
    parts += [rope(bow(-1.27, -0.14, 0.50), 0.062, CHROME, around=6, steps=2), rope(bow(1.26, 0.14, 0.52), 0.065, CHROME, around=6, steps=2)]
    # a windscreen without glass, mirrors
    parts.append(rope([(-0.46, -0.54, 1.14), (-0.40, -0.56, 1.33), (-0.2, -0.60, 1.39), (0.2, -0.60, 1.39), (0.40, -0.56, 1.33), (0.46, -0.54, 1.14)], 0.022, CHROME, around=4, steps=2))
    parts += both(lambda s: [stick((s * 0.58, -0.56, 1.10), (s * 0.70, -0.58, 1.20), 0.016, METAL, around=5), ball((s * 0.73, -0.58, 1.24), (0.075, 0.045, 0.060), main, around=7, rings=4)])
    # the back: round red lamps, a plate with the fish, the lid of the boot
    parts += both(lambda s: [ball((s * 0.39, 1.12, 0.92), (0.10, 0.06, 0.10), CHROME, rot=(0, 0, -s * 0.5), around=9, rings=4), ball((s * 0.40, 1.15, 0.92), (0.075, 0.05, 0.075), "#ff3b30", rot=(0, 0, -s * 0.5), around=9, rings=4)])
    at, way, up = (0, 3, 0.86), (0, -1, 0), (0, 0, 1)
    parts += [decal(on, [(-0.19, -0.085), (0.19, -0.085), (0.19, 0.085), (-0.19, 0.085)], at, way, WHITE, out=0.014, rings=2), *fish_on(on, at, way, 0.15, main)]
    parts.append(stripe(on, [(x, 0.94 + 0.10 * (1 - (x / 0.45) ** 2), 2) for x in np.linspace(-0.45, 0.45, 9)], 0.02, (0, 0, -1), deep, (0, 1, 0), 0.008))
    parts += both(lambda s: [stick((s * 0.24, 0.90, 0.50), (s * 0.24, 1.36, 0.48), 0.06, CHROME, around=9, end=0.07), stick((s * 0.24, 1.35, 0.48), (s * 0.24, 1.365, 0.48), 0.052, DARK, around=9)])
    # what is under it: a frame, thick axles, long springs
    parts += both(lambda s: box((s * 0.26, 0, 0.47), (0.09, 1.9, 0.08), "#4a505c", bevel=0.0))
    for y in (-0.88, 0.88):
        parts += [stick((-0.86, y, 0.50), (0.86, y, 0.50), 0.06, "#59616e", around=8), ball((0, y, 0.50), (0.17, 0.13, 0.13), "#6d7684", around=8, rings=4)]
        parts += both(lambda s: spring((s * 0.50, y, 0.50), (s * 0.44, y * 0.90, 0.80), 0.07, "#ffc21f", 3, 0.022))
    parts += backrest(0.76, 1.18, wide=0.62, high=0.24)
    steer((0, -0.40, 1.30), body=parts)
    return finish(parts, wheels=wheel("tractor", 0.52, 0.42, rim=main, hub="#cfe6ff"), front=(0.88, -0.88, 0.50), back=(0.90, 0.88, 0.52), seat=(0, 0.17, 0.62), exhaust=((0.24, 1.37, 0.48), (-0.24, 1.37, 0.48)), springy=1.8, axles=None)


GOLD_MID, GOLD_LIGHT, GOLD_DEEP = "#f5b01c", "#fff0a2", "#b86c10"


def gilded(p, n, c):
    """Painted shine: gold without mirrors looks dull on a phone."""
    side = 0.5 + 0.5 * math.sin(math.atan2(n.y, n.x) * 2.0 + 2.2 + n.z * 1.5 + p.y * 1.5)
    return mix(mix(GOLD_MID, GOLD_LIGHT, 0.75 * side ** 3 + 0.35 * max(0.0, n.z)), GOLD_DEEP, 0.85 * smooth(0.25, -0.8, n.z) + 0.65 * (1 - side) ** 3)


def curl(middle, size, turns, start, s=1, n=20, plane="yz", way=1):
    """A line that rolls up, for the scrolls of the carriage."""
    out = []
    for k in range(n):
        t = k / (n - 1)
        r = size * (1 - 0.80 * t)
        a = start + way * TAU * turns * t
        p = (r * math.cos(a), r * math.sin(a))
        out.append((middle[0], middle[1] + p[0], middle[2] + p[1]) if plane == "yz" else (middle[0] + p[0], middle[1], middle[2] + p[1]))
    return out


@kart
def royal():
    red, gem = "#d81f3a", "#7fe6ff"
    inside = red
    keys = [(-0.98, 0.42, 0.50, 0.74), (-0.92, 0.56, 0.40, 0.80), (-0.7, 0.63, 0.30, 0.82), (-0.25, 0.675, 0.20, 0.80), (0.25, 0.68, 0.18, 0.82), (0.65, 0.64, 0.22, 0.92), (0.95, 0.56, 0.32, 1.02), (1.10, 0.44, 0.44, 1.00)]
    o = hull(keys, GOLD_MID, full=2.6)
    on = tree(o)

    def metal(o):
        return dye(o, gilded)
    body = cut(o, 0.26, inside)
    dark_in = np.array(shapes.linear(inside))
    parts = [dye(body, lambda p, n, c: mix(c, "#3a0714", 0.6 * (1 - smooth(0.26, 0.85, p.z))) if np.abs(np.array(c) - dark_in).max() < 1e-4 else gilded(p, n, c)), metal(lip(on, 0.050, GOLD_MID))]
    # red panels with golden frames and a jewel, on the sides and behind
    side = [(0.30 * math.copysign(abs(math.cos(a)) ** 0.7, math.cos(a)), 0.15 * math.copysign(abs(math.sin(a)) ** 0.7, math.sin(a))) for a in np.arange(14) * TAU / 14]
    for at, way in (((2, 0.08, 0.52), (-1, 0, 0)), ((-2, 0.08, 0.52), (1, 0, 0)), ((0, 3, 0.70), (0, -1, 0))):
        k = 1.0 if at[1] < 1 else 1.05
        parts += [metal(decal(on, [(x * 1.13 * k, z * 1.24) for x, z in side], at, way, GOLD_LIGHT, out=0.016, rings=2)), decal(on, [(x * k, z) for x, z in side], at, way, red, out=0.026, rings=2)]
        hit = on.ray_cast(Vector(at), Vector(way))
        parts.append(jewel(hit[0], hit[1], 0.085, gem))
    # the low back of the throne: red cushions in a golden frame with a small crown
    back = [(-0.40, 0.92), (-0.40, 1.08), (-0.30, 1.17), (-0.14, 1.17), (0, 1.22), (0.14, 1.17), (0.30, 1.17), (0.40, 1.08), (0.40, 0.92)]
    parts.append(metal(rope([(x, 0.86, z) for x, z in back], 0.040, GOLD_MID, around=5, steps=2, up=(0, 1, 0))))
    parts.append(slab([(x, z) for x, z in back], 0.81, 0.90, red))
    for x, z in ((-0.27, 1.01), (-0.09, 1.01), (0.09, 1.01), (0.27, 1.01), (-0.18, 1.10), (0, 1.10), (0.18, 1.10)):
        parts += [ball((x, 0.81, z), (0.088, 0.05, 0.06), "#e8344c", around=6, rings=4), ball((x, 0.90, z), (0.088, 0.045, 0.06), "#e8344c", around=6, rings=4)]
    parts.append(jewel((0, 0.90, 1.235), (0, 0.6, 0.8), 0.06, gem))
    for s in (-1, 1):
        parts.append(metal(rope(curl((s * 0.40, 0.87, 1.15), 0.085, 1.2, -math.pi / 2, plane="xz", way=s, n=11), 0.022, GOLD_MID, around=5, steps=1, up=(0, 1, 0))))
        # the great scrolls beside the back wheels and in front
        line = [(s * 0.60, -0.50, 0.20), (s * 0.62, 0.1, 0.14), (s * 0.60, 0.62, 0.22), (s * 0.54, 1.02, 0.42), (s * 0.52, 1.24, 0.62), (s * 0.52, 1.42, 0.72)] + curl((s * 0.52, 1.40, 0.88), 0.16, 1.25, -math.pi / 2 + 0.5, way=1, n=13)
        parts.append(metal(rope(line, 0.040, GOLD_MID, around=5, steps=1, up=(1, 0, 0))))
        line = [(s * 0.50, -0.60, 0.26), (s * 0.48, -0.95, 0.22), (s * 0.46, -1.20, 0.30)] + curl((s * 0.46, -1.14, 0.44), 0.14, 1.2, -math.pi / 2 - 0.6, way=-1, n=11)
        parts.append(metal(rope(line, 0.040, GOLD_MID, around=5, steps=1, up=(1, 0, 0))))
        parts += [metal(stick((s * 0.24, 1.0, 0.26), (s * 0.24, 1.32, 0.28), 0.05, GOLD_MID, around=8, end=0.075)), stick((s * 0.24, 1.31, 0.28), (s * 0.24, 1.33, 0.28), 0.052, DARK, around=8)]
    # the roll in front
    parts.append(metal(place(spun([(-0.60, 0.05, GOLD_MID), (-0.58, 0.115, GOLD_MID), (-0.50, 0.125, GOLD_MID), (-0.47, 0.095, GOLD_MID), (0.47, 0.095, GOLD_MID), (0.50, 0.125, GOLD_MID), (0.58, 0.115, GOLD_MID), (0.60, 0.05, GOLD_MID)], 12), (0, -0.98, 0.82))))
    parts.append(metal(place(spun([(-0.36, 0.06, GOLD_MID), (-0.34, 0.12, GOLD_MID), (0.34, 0.12, GOLD_MID), (0.36, 0.06, GOLD_MID)], 12), (0, -1.12, 0.36))))
    parts += [jewel((0, -1.24, 0.36), (0, -1, 0), 0.075, "#ff5a7a"), jewel(on.ray_cast(Vector((0, -3, 0.62)), Vector((0, 1, 0)))[0], (0, -1, 0.05), 0.085, gem)]
    lamps = []
    for s in (-1, 1):
        x, y, z = s * 0.66, -0.98, 0.90
        lamps += [metal(turned([(0.03, 0.0), (0.065, 0.03), (0.075, 0.06)], (x, y, z), GOLD_MID, around=6)), turned([(0.060, 0.06), (0.080, 0.20)], (x, y, z), "#fff3b8", around=6), metal(turned([(0.095, 0.20), (0.085, 0.23), (0.03, 0.29), (0.02, 0.31)], (x, y, z), GOLD_MID, around=6)),
                  jewel((x, y, z + 0.32), (0, 0, 1), 0.035, gem)]
    made("SwayLamps", lamps, pivot=(0, -0.98, 0.88))
    st = steer((0, -0.42, 0.98), color=GOLD_MID, metal=GOLD_MID, body=parts)
    assert st
    plain = [np.array(shapes.linear(c)) for c in ("#e0243e", DARK)]

    def rim(q, n, c):
        c = np.array(c)
        if np.abs(c - plain[0]).max() < 1e-4:
            return c
        if np.abs(c - plain[1]).max() < 1e-4:
            return mix("#6d2a10", "#6d2a10", 0)
        zig = math.sin(math.atan2(q.z, q.y) * 8) * n.x if abs(n.x) > 0.5 else math.sin(math.atan2(q.z, q.y) * 16)
        return mix(mix(c, GOLD_LIGHT, 0.55 * max(0.0, zig)), GOLD_DEEP, 0.45 * max(0.0, -zig))
    wheels = [dye(p, rim) for p in wheel_plain("wood", 0.40, 0.24, GOLD_MID, "#ffd45a", "#e0243e", "#e2951a")]
    return finish(parts, wheels=wheels, front=(0.74, -0.86, 0.36), back=(0.79, 0.90, 0.40), exhaust=((0.24, 1.34, 0.28), (-0.24, 1.34, 0.28)), axles=GOLD_MID, springy=1.3)


def jewel(at, way, size, color):
    """A cut stone."""
    o = turned_to([(size, 0.0), (size * 0.95, size * 0.18), (size * 0.5, size * 0.45)], at, np.array(way, float), color, around=6)
    o.data.use_auto_smooth = False
    for p in o.data.polygons:
        p.use_smooth = False
    return dye(o, lambda p, n, c: mix(c, "#ffffff", 0.75 * (math.sin(n.x * 5 + n.z * 7 + n.y * 3) > 0.1)))


if __name__ == "__main__":
    run(SIX, sys.argv)
