"""Scenery of the galleon game which nobody walks on (docs/references/sea_seas.jpg, sea_map.jpg): assets/models/sea/{arch,berg_a,berg_b,rocks_a,rocks_b,shelf,ghost,
coral}.glb with the nodes Near, Low, sometimes Glow and Flag0, and their entries in islands.json (outline(s), radius, height).
Usage: tools/blender/build.sh "sea_scenery.py [name ...]" """
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sea_harbor as B  # noqa: E402
from sea_land import (A, ICE, ICE_DARK, ICE_LIGHT, SKIN, SNOW, SNOW_DARK, STONE, STONE_DARK, STONE_LIGHT, TAU, Heap, Island, box, chunk, crystals, disc, export, fern, flag, lathe,  # noqa: E402,F401
                      lin, lump, mix, one_kind, out, outline, palm, post, put, reset, rope, sag, smooth, stone, tuft, write)

FROST = (ICE, ICE_DARK, ICE_LIGHT)
ROCK = (STONE, STONE_DARK, STONE_LIGHT)


def finish(name, near, low, glow=None, moving=(), middles=((0, 0, 99.0),), most=16000, kind=SKIN):
    """middles: (x, z, reach) of every part that stands in the water by itself."""
    data = {"outlines": [outline(near, 24 if len(middles) > 1 else 32, r, (x, z)) for x, z, r in middles]}
    data["outline"] = data["outlines"][0] if data["outlines"] else []
    data["radius"] = round(max(np.linalg.norm(v[:, :2], axis=1)[v[:, 2] > -0.8].max() for parts in near.parts.values() for v, *_ in parts if (v[:, 2] > -0.8).any()), 1)
    data["height"] = round(max(v[:, 2].max() for parts in near.parts.values() for v, *_ in parts), 1)
    for k, h, limit in (("Near", near, most), ("Low", low, 2000)):
        out(k, one_kind(h, kind))
        if h.count() > limit:
            print("model   ERROR? %s has %d triangles" % (k, h.count()))
    if glow and glow.parts:
        out("Glow", one_kind(glow, "glow_both"))
    for k, h, at in moving:
        out(k, h, at)
    write(name, data)
    export("sea/" + name)


def both(near, low, at, turn=0.0, **more):
    near.set(chunk(**more), at, turn)
    low.set(chunk(low=True, **more), at, turn)


def arch():
    """An iceberg with a gate: 16 m wide, 26 m high; the ship sails through along z."""
    near, low = Heap(), Heap()
    W, H = 8.2, 26.3
    for g, n, m in ((near, 26, 10), (low, 10, 6)):
        rnd = random.Random(4)
        rows = []
        for k in range(n + 1):
            t = k / n
            a = math.pi * t
            # the inner line: straight legs, a round top
            c, s = math.cos(a), math.sin(a)
            q = 0.62
            x, y = -W * math.copysign(abs(c) ** q, c), H * abs(s) ** 0.75
            if k in (0, n):
                y = -4.0
            nx, ny = -c, 0.62 * s
            r = math.hypot(nx, ny)
            nx, ny = nx / r, ny / r
            foot = (1 - s) ** 1.6
            left = 1.25 if x < 0 else 1.0
            thick = (6.4 + 8.0 * foot * left + 2.4 * math.sin(3.1 * a + 0.6) * s) * (1.12 if t < 0.5 else 0.92)
            deep = 5.0 + 4.5 * foot + 0.8 * math.sin(5 * a)
            row = []
            for i in range(m):
                b = TAU * (i + 0.5) / m
                o, z = (0.5 - 0.5 * math.cos(b)), math.sin(b)
                o = o ** 0.8 * thick * (1 + rnd.uniform(-0.13, 0.13) * (o > 0.15)) + (rnd.uniform(0, 0.7) if o <= 0.15 else 0)
                zz = z * deep * (1 + rnd.uniform(-0.14, 0.14))
                row.append((x + nx * o, y + ny * o, zz))
            rows.append(row)
        v = A([p for row in rows for p in row])
        f, c = [], []
        for k in range(n):
            mid = (A(rows[k]).mean(0) + A(rows[k + 1]).mean(0)) / 2
            for i in range(m):
                j = (i + 1) % m
                a, b, q, s = k * m + i, k * m + j, (k + 1) * m + j, (k + 1) * m + i
                for t in ((a, b, q), (a, q, s)):
                    nn = np.cross(v[t[1]] - v[t[0]], v[t[2]] - v[t[0]])
                    p = v[list(t)].mean(0)
                    if nn @ (p - mid) < 0:
                        t, nn = t[::-1], -nn
                    up = nn[1] / max(np.linalg.norm(nn), 1e-9)
                    inner = i in (0, m - 1)
                    x = rnd.random()
                    col = mix(mix(ICE, ICE_DARK, 0.75 * x if not inner else 0.35 + 0.5 * x), ICE_LIGHT, 0.75 * rnd.random() * (not inner))
                    f.append(t)
                    c.append(lin(SNOW) if up > 0.55 else col)
        put(g, v, f, A(c), flat=True, shade=0.4)
        # a thick blanket on the top
        for k in range(2 if g is near else 0, 0, -1):
            pass
        if g is near:
            top = [max(row, key=lambda p: p[1]) for row in rows]
            ks = [k for k in range(len(rows)) if A(rows[k])[:, 1].max() > 14]
            v, c, f = [], [], []
            for e, k in enumerate(ks):
                row = A(rows[k])
                y = row[:, 1].max()
                x = row[row[:, 1] > y - 1.2][:, 0].mean()
                w = 4.6 + 0.6 * math.sin(k * 1.7)
                if e in (0, len(ks) - 1):
                    w *= 0.6
                for z, d in ((-w, -1.7 - 0.8 * math.sin(k * 2.3)), (-w * 0.97, 0.0), (-w * 0.6, 0.75), (0, 1.0), (w * 0.6, 0.75), (w * 0.97, 0.0), (w, -1.7 - 0.9 * math.sin(k * 2.9 + 1))):
                    v.append((x, y + d - 0.15, z))
                    c.append(mix(SNOW, SNOW_DARK, 0.8 if d < -0.5 else 0.1 if d < 0.5 else 0))
            f = [(e * 7 + i, e * 7 + i + 1, e * 7 + 8 + i, e * 7 + 7 + i) for e in range(len(ks) - 1) for i in range(6)]
            put(near, v, f, A(c), up=True, shade=0.35)
    for k, (x, z, rx, rz, t, s) in enumerate(((-20, 6, 5.0, 4.4, 10.5, 7), (-23, -3, 6.0, 5.4, 15.0, 8), (-17.0, -8, 4.2, 3.6, 7.5, 7), (-27, 5, 3.6, 3.4, 5.0, 6), (18.5, 5.0, 4.4, 4.0, 8.5, 7), (20.5, -4.5, 5.2, 4.8, 11.5, 8), (25.5, 1, 3.6, 3.8, 5.6, 6), (-15.2, 10, 2.6, 2.4, 3.6, 6), (15.6, 9.0, 2.4, 2.2, 3.0, 6), (16.0, -9.4, 2.8, 2.6, 4.4, 6))):
        both(near, low, (x, 0, z), rx=rx, rz=rz, tall=t, seed=30 + k, sides=s, colors=FROST, thick=1.0 if t > 6 else 0.7, taper=0.66, slant=0.2)
    for k in range(13):  # icicles in the gate
        a = math.pi * (0.24 + 0.52 * k / 12)
        x, y = -W * math.copysign(abs(math.cos(a)) ** 0.62, math.cos(a)), H * math.sin(a) ** 0.75
        long = 1.0 + 1.6 * abs(math.sin(k * 2.3))
        near.set(lathe([(0.02, -long * 0.4), (0.26, 0.2), (0.45, 1.2)], ["#f4fdff", ICE_LIGHT, ICE], 6), (x, y + 0.3, 2.2 * math.sin(k * 1.9)))
    finish("arch", near, low, middles=((-19, 0, 14.0), (18, 0, 12.0)))


def berg(name, blocks, extra=(), thick=1.2):
    near, low, glow = Heap(), Heap(), Heap()
    for k, (x, z, rx, rz, t, s) in enumerate(blocks):
        both(near, low, (x, 0, z), rx=rx, rz=rz, tall=t, seed=len(name) * 7 + ord(name[-1]) + k, sides=s, colors=FROST, thick=thick if t > 5 else 0.6, taper=0.62 if t > 8 else 0.8, slant=0.24 if t > 8 else 0.1, deep=3.5)
    for x, z, r in extra:  # flat ice round it
        both(near, low, (x, 0, z), rx=r, rz=r * 0.85, tall=0.6, seed=int(r * 10), sides=8, colors=FROST, thick=0.35, taper=0.97, slant=0.02, deep=1.4, drip=0.3)
    finish(name, near, low, glow, middles=((0, 0, 99.0),))


def berg_a():
    """A sharp mountain of ice, 25 m."""
    berg("berg_a", ((0, -2, 7.4, 6.8, 24, 8), (-6.5, 2, 6.0, 5.6, 16, 7), (6.5, 0.5, 5.6, 5.4, 18.5, 7), (0.5, 6.5, 5.6, 4.4, 9.5, 7), (-11.5, -3, 4.6, 4.4, 9, 7), (12.0, 4.5, 4.2, 3.8, 7.5, 7), (-7.5, 8.5, 3.8, 3.4, 5.0, 6), (7.5, 8.0, 3.2, 3.0, 4.4, 6), (5, -8, 5.0, 4.2, 10, 7), (-5, -8.5, 4.6, 4.0, 7, 7)), ((-13, 7, 4.4), (12.5, 10, 3.6), (1, 12, 3.4)))


def berg_b():
    """A long table of ice with one high end."""
    berg("berg_b", ((-9, 0, 7.8, 6.6, 15, 8), (-2, 1, 6.4, 6.4, 10.5, 8), (5, 0, 6.6, 6.2, 8.0, 8), (12.5, 1, 6.0, 5.6, 6.0, 8), (-14.5, 3, 4.4, 4.2, 9.5, 7), (0, 7, 4.8, 3.6, 5.0, 7), (9, 6.5, 3.8, 3.0, 3.6, 7), (-6.5, 7.5, 3.6, 3.2, 6.0, 6), (2, -6, 5.0, 3.6, 6.6, 7)), ((17.5, 6, 3.6), (-15, 10, 4.2), (5, 11, 3.2)), 1.3)


def rocks_a():
    """High rocks with green tops and one palm."""
    near, low = Heap(), Heap()
    for k, (x, z, rx, rz, t, s) in enumerate(((0, -1, 5.4, 5.0, 14.5, 8), (-5.6, 1.4, 4.0, 3.8, 9.0, 7), (5.4, 1.6, 4.2, 3.8, 7.6, 7), (1.6, 5.4, 3.4, 2.8, 4.4, 7), (-9.8, 3.6, 2.6, 2.4, 4.0, 6), (10.4, 0.6, 2.8, 2.6, 3.6, 6), (-3.4, 6.4, 2.2, 2.0, 2.2, 6), (4.5, -5.5, 3.6, 3.0, 5.6, 7), (-5, -5, 3.2, 3.0, 5.0, 7))):
        both(near, low, (x, 0, z), rx=rx, rz=rz, tall=t, seed=60 + k, sides=s, colors=ROCK, cap="#8fcc48" if t > 4 else None, cap_low="#5a9a38", thick=0.7, taper=0.66, slant=0.16, deep=3.5, rough=0.2)
    for g, q in ((near, False), (low, True)):
        g.set(palm(6.5, 1.8, 1.2, 3, low=q), (5.6, 7.9, 1.6))
    for k, (x, y, z) in enumerate(((0.5, 15.1, 0), (-1.4, 15.0, -1.6), (-5.6, 9.5, 1.6), (-6.4, 9.5, 0.4), (4.0, 8.1, 2.6))):
        near.set(fern(1.4, 7, k), (x, y, z))
    finish("rocks_a", near, low)


def rocks_b():
    """Low rocks a wave washes round."""
    near, low = Heap(), Heap()
    for k, (x, z, rx, rz, t, s) in enumerate(((-3, 0, 4.4, 3.8, 5.2, 8), (3.6, 1.0, 3.6, 3.2, 3.4, 7), (0.6, 4.4, 2.6, 2.2, 1.8, 7), (8.4, -1.0, 2.6, 2.4, 2.4, 6), (-8.6, 1.8, 2.8, 2.4, 2.8, 7), (-6.4, 5.4, 1.8, 1.6, 1.3, 6), (2.2, -4.4, 3.0, 2.6, 2.6, 7), (7.0, 5.2, 1.6, 1.5, 1.1, 6))):
        both(near, low, (x, 0, z), rx=rx, rz=rz, tall=t, seed=80 + k, sides=s, colors=ROCK, cap="#8fcc48" if t > 3 else None, cap_low="#5a9a38", thick=0.5, taper=0.68, slant=0.14, deep=3.0, rough=0.2)
    for k, (x, y, z) in enumerate(((-3.2, 5.7, 0), (-2, 5.6, 1), (3.6, 3.8, 1.0))):
        near.set(fern(1.2, 7, k), (x, y, z))
    finish("rocks_b", near, low)


def shelf():
    """The edge of the thick ice in the north, 120 m long (along x), its front looks along +z."""
    isl = Island("shelf")
    front = [(-60, 6), (-52, 9), (-45, 5), (-38, 8.5), (-29, 12), (-22, 8), (-15, 3.5), (-8, 6), (0, 11), (8, 12), (15, 7), (22, 4), (30, 7.5), (38, 12), (46, 8), (53, 5), (60, 7)]
    ice = isl.plate(front + [(61, -4), (61, -16), (40, -17.5), (20, -17), (0, -17.5), (-20, -17), (-40, -17.5), (-61, -16), (-61, -4)],
                    lambda x, z: 5.4 + 0.8 * np.sin(x * 0.11) + 0.5 * np.sin(x * 0.23 + 1) + 0.10 * np.maximum(4 - z, 0), ("#f6fbff", "#dbebfa", "#ffffff"), FROST, seed=3)
    isl.ground(1.7, 4.5, 6.0, 12.0)
    near, low = isl.near, isl.low
    rnd = random.Random(8)
    for k, (x, z, rx, rz, t) in enumerate(((-52, -9, 7, 5, 11), (-43, -11, 6, 5, 15), (-33, -12, 5.4, 4.4, 10), (-6, -11, 6.4, 5, 12), (3, -12, 7, 5, 17), (12, -11.5, 5, 4.4, 11), (34, -12, 5.6, 4.6, 10), (43, -11, 6.6, 5, 14.5), (52, -11, 5.4, 4.6, 9.5))):
        both(near, low, (x, 3, z), rx=rx, rz=rz, tall=t - 3, seed=100 + k, sides=8, colors=FROST, thick=1.2, taper=0.6, slant=0.22, deep=1)
    for k in range(16):
        x = -56 + 7.4 * k + rnd.uniform(-1, 1)
        z = rnd.uniform(-5, 2)
        near.set(lump((2.6, 2.0, 0.9), SNOW, SNOW_DARK, k, 9, 4, 0.1, kind=SKIN), (x, isl.height(x, z) - 0.1, z), k)
    for k in range(13):  # blocks that broke off
        x = -55 + 9.2 * k + rnd.uniform(-2, 2)
        z = float(np.interp(x, [p[0] for p in front], [p[1] for p in front])) + rnd.uniform(3.2, 5.0)
        s = rnd.uniform(1.4, 3.0)
        both(near, low, (x, 0, z), k, rx=s, rz=s * 0.85, tall=rnd.uniform(0.5, 1.5), seed=130 + k, sides=7, colors=FROST, thick=0.4, taper=0.92, slant=0.08, deep=1.5, drip=0.35)
    finish("shelf", near, low)
    # seen from the middle a long line is too rough: the front by itself
    import json
    from sea_land import FILE
    data = json.load(open(FILE))["shelf"]
    line = [[x, z + 1.2] for x, z in front] + [[62, -18], [-62, -18]]
    data["outline"], data["outlines"] = line, [line]
    write("shelf", data)


def ghost():
    """A sleeping ship of pale turquoise light, 27 m long, its bow towards +z. Not scary: warm lamps, round windows."""
    near, low, glow = Heap(), Heap(), Heap()
    pale, mid, dark, white = "#8fe8e2", "#57c2c8", "#2f8fa6", "#d4fff8"
    long, wide, deep = 24.0, 7.6, 5.2
    ship, plain = Heap(), Heap()
    at = B.hull(ship, long, wide, deep, 0.34, 7, wood=(mid, pale), rim=white, inside=dark, seats=0, n=14, low=plain, stern=0.72)
    # decks
    v = [(s * at(t, 0.72)[0] * 0.95, at(0, 0.72)[1] + 1.2 * abs(t) ** 3, at(t, 0.72)[2]) for t in np.linspace(-0.99, 0.93, 13) for s in (-1, 1)]
    put(ship, v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(12)], [mix(mid, pale, 0.3 + 0.4 * (i % 2)) for i in range(12)], up=True, flat=True, shade=0.3)
    y0 = deep * 0.72
    # the castle at the stern, two floors
    for g in (ship, plain):
        box((6.0, 2.6, 6.2), (0, y0 + 2.5, -9.4), mid, h=g, top=pale)
        box((5.4, 2.0, 3.4), (0, y0 + 4.7, -10.9), mid, h=g, top=pale)
        box((4.4, 1.5, 3.8), (0, y0 + 2.4, 8.0), mid, h=g, top=pale)
    for k in range(5):
        for s in (-1, 1):
            box((0.10, 0.20, 6.2), (s * 3.04, y0 + 1.5 + 0.5 * k, -9.4), pale, h=ship)
    for y, w, z0, z1 in ((y0 + 3.8, 3.0, -6.3, -9.0), (y0 + 5.7, 2.7, -9.2, -12.6)):
        pts = [(-w, z0), (-w, z1), (w, z1), (w, z0)]
        rope([(x, y + 0.85, z) for x, z in pts], 0.09, white, 5, ship, closed=True)
        for i in range(4):
            (xa, za), (xb, zb) = pts[i], pts[(i + 1) % 4]
            for q in np.linspace(0, 1, 5)[:-1]:
                post((xa + (xb - xa) * q, y - 0.05, za + (zb - za) * q), (xa + (xb - xa) * q, y + 0.85, za + (zb - za) * q), 0.07, white, 5, h=ship)
    # steps
    for k in range(6):
        box((1.6, 0.2, 0.34), (0, y0 + 0.9 + 0.40 * k, -5.0 - 0.24 * k), white, h=ship)
    # bowsprit and masts with sails
    post((0, y0 + 2.8, 8.6), (0, y0 + 6.0, 16.4), 0.26, pale, 8, white, 0.14, h=ship)
    post((0, y0 + 2.8, 8.6), (0, y0 + 6.0, 16.4), 0.26, pale, 4, white, 0.14, h=plain)
    for z, tall, sails in ((4.8, 17.0, ((6.6, 3.9, 7.4, 8.4), (5.0, 3.0, 11.6, 6.2))), (-2.6, 21.0, ((7.8, 4.6, 7.6, 9.6), (6.0, 3.6, 12.8, 7.2), (3.8, 2.4, 16.8, 4.8))), (-9.8, 16.5, ((5.2, 3.2, 10.6, 6.2),))):
        for g, n in ((ship, 8), (plain, 4)):
            post((0, y0 - 0.5, z), (0, tall, z), 0.34, pale, n, white, 0.16, h=g)
        for w, high, y, foot in sails:
            post((-w / 2 - 0.5, y + high, z + 0.35), (w / 2 + 0.5, y + high, z + 0.35), 0.13, white, 6, h=ship, foot=True)
            for g, a, b in ((ship, 6, 5), (plain, 2, 2)):
                v, c = [], []
                for j in range(b + 1):
                    for i in range(a + 1):
                        u, q = i / a * 2 - 1, j / b
                        ww = w + (foot - w) * q
                        v.append((u * ww / 2, y + high * (1 - q) - 0.12 + 0.35 * q * (1 - u * u) * (q > 0.9), z + 0.45 + 1.5 * math.sin(math.pi * min(1, q * 0.86 + 0.06)) * (1 - 0.65 * u * u)))
                        c.append(mix("#b9f6ee", "#6fd0d6", 0.10 + 0.55 * (i % 2 == 0) * (g is ship) + 0.2 * q))
                put(g, v, [(j * (a + 1) + i, j * (a + 1) + i + 1, (j + 1) * (a + 1) + i + 1, (j + 1) * (a + 1) + i) for j in range(b) for i in range(a)], A(c), shade=0.15)
        for s in (-1, 1):
            for k in (-0.9, 0.0, 0.9):
                rope([(s * 3.5, y0 + 1.0, z + k), (0, tall * 0.80, z)], 0.045, white, 3, ship)
        if z == -2.6:
            ship.set(lathe([(0.55, 0.0), (1.0, 0.1), (1.05, 0.9), (0.95, 0.9)], [mid, pale, white, mid], 10), (0, 16.0, z))
    for g in (ship, plain):
        for z0, y1, n in ((4.4, 13.0, 5),):
            v = [(0, y1, z0), (0, y0 + 5.6, 15.4), (0.9, y0 + 4.4, 7.0), (0.9, y0 + 7.0, 9.0)]
            put(g, v, [(0, 1, 3), (0, 3, 2), (1, 2, 3)], [lin("#b9f6ee"), lin("#8fe2de"), lin("#6fd0d6"), lin("#d4fff8")], shade=0.1)
    for a, b in (((0, 20.0, -2.6), (0, 16.4, 4.8)), ((0, 16.4, 4.8), (0, y0 + 6.0, 16.2)), ((0, 15.9, -9.8), (0, 18.0, -2.6))):
        rope(sag(a, b, 0.4, 4), 0.045, white, 3, ship)
    # round windows and lamps
    warm = ("#ffb84a", "#fff2b0")
    for s in (-1, 1):
        for t in (-0.42, -0.22, -0.02, 0.18, 0.38):
            x, y, z = at(t, 0.52)
            q = Heap()
            put(q, [(0, 0, 0)] + [(0, 0.34 * math.cos(TAU * i / 8), 0.34 * math.sin(TAU * i / 8)) for i in range(8)], [(0, 1 + i, 1 + (i + 1) % 8) for i in range(8)], [lin(warm[1])] + [lin(warm[0])] * 8, normals=[(s, 0, 0)] * 9, kind="glow")
            glow.set(q, (s * (x + 0.10), y, z))
            rope([(s * (x + 0.08), y + 0.40 * math.cos(TAU * i / 8), z + 0.40 * math.sin(TAU * i / 8)) for i in range(8)], 0.09, white, 4, ship, True)
        for z in (-11.4, -9.8, -8.2):
            put(glow, [(s * 3.09, y0 + 1.9 + b, z + a) for a, b in ((-0.45, 0), (0.45, 0), (0.45, 1.0), (0, 1.3), (-0.45, 1.0))], [(0, 1, 2, 3, 4)], [lin(warm[0])] * 2 + [lin(warm[1])] * 3, normals=[(s, 0, 0)] * 5, kind="glow")
    for x in (-1.7, 0, 1.7):
        put(glow, [(x + a, y0 + 1.9 + b, -12.56) for a, b in ((-0.55, 0), (0.55, 0), (0.55, 1.1), (0, 1.5), (-0.55, 1.1))], [(0, 1, 2, 3, 4)], [lin(warm[0])] * 2 + [lin(warm[1])] * 3, normals=[(0, 0, -1)] * 5, kind="glow")
    for x, y, z in ((0, y0 + 7.6, -12.9), (2.9, y0 + 5.2, -6.2), (-2.9, y0 + 5.2, -6.2), (0, y0 + 4.6, 14.6)):
        ship.set(lathe([(0.42, 0.45), (0.46, 0.55), (0.08, 0.95)], [dark, mid, mid], 7), (x, y, z))
        ship.set(lathe([(0.05, -0.62), (0.40, -0.55), (0.42, -0.42)], [dark] * 3, 7), (x, y, z))
        glow.set(lathe([(0.30, -0.45), (0.38, 0.0), (0.30, 0.48)], [warm[0], "#fffbe0", warm[0]], 7, kind="glow"), (x, y, z))
    post((0, y0 + 5.6, -12.7), (0, y0 + 7.2, -12.9), 0.09, white, 5, h=ship)
    near.set(ship, (0, -1.7, 0))
    low.set(plain, (0, -1.7, 0))
    glow = Heap().set(glow, (0, -1.7, 0))
    # crystals that grow where it lies
    for k, (x, z, t) in enumerate(((7.5, 5, 3.4), (-7.0, -5, 2.8), (6.2, -10, 2.2))):
        glow.set(crystals(5, t, *((("#38c8d8", "#dcfff8"), ("#b46af5", "#f6dcff"))[k % 2]), k), (x, -0.6, z))
        both(near, low, (x, 0, z), rx=1.8, rz=1.5, tall=0.5, seed=k, sides=6, colors=("#4f4f86", "#2f2f5e", "#7a78b0"), cap=None, taper=0.7, deep=1.6)
    finish("ghost", near, low, glow, [("Flag0", one_kind(flag(("#d4fff8", "#8fe8e2"), 2.6, 1.2), "glow_both"), (0, 18.6, -2.6))], kind="glow_both")


def coral():
    """A garden just under the water, 26 m wide; nothing is higher than y = -0.7, so ships sail over it."""
    near, low = Heap(), Heap()
    rnd = random.Random(5)

    def edge(a, k):
        return 1 + 0.12 * math.sin(3 * a + 1) + 0.08 * math.sin(5 * a)
    near.set(lathe([(14.0, -3.6), (12.0, -2.5), (8.0, -2.0), (4.0, -1.9), (0.0, -1.8)], ["#3f9fae", "#7fc8b4", "#e0dca8", "#f0e2ae", "#f0e2ae"], 26, edge, shade=0.2), (0, 0, 0))
    low.set(lathe([(13.0, -3.0), (8.0, -2.0), (0.0, -1.8)], ["#4fa8b0", "#d8d8a6", "#f0e2ae"], 12, edge, shade=0.2), (0, 0, 0))
    looks = (("#ff7f9c", "#ffc4d0"), ("#ff9d4a", "#ffd9a0"), ("#c58af0", "#ecd0ff"), ("#ffd24a", "#fff0b0"), ("#f0605a", "#ffb09a"))
    for k in range(34):
        a, r = rnd.uniform(0, TAU), 11.5 * math.sqrt(rnd.random())
        x, z = r * math.sin(a), r * math.cos(a)
        base = -1.85 - 0.45 * smooth(6, 12, r)
        color, light = looks[k % 5]
        h = Heap()
        s = rnd.uniform(0.7, 1.1)
        if k % 3 == 0:  # branches
            for i in range(6):
                b = TAU * i / 6 + k
                rope([(0, 0, 0), (0.35 * math.sin(b), 0.45 * s, 0.35 * math.cos(b)), (0.62 * math.sin(b + 0.3), s * (0.85 + 0.2 * (i % 2)), 0.62 * math.cos(b + 0.3))], 0, lambda t: mix(color, light, t), 5, h, sizes=[0.20, 0.17, 0.15])
                h.set(lump((0.19, 0.19, 0.17), light, color, i, 5, 2, 0, low=-0.6), (0.62 * math.sin(b + 0.3), s * (0.85 + 0.2 * (i % 2)), 0.62 * math.cos(b + 0.3)))
        elif k % 3 == 1:  # a brain
            h.set(lump((1.1 * s, 1.0 * s, 0.75 * s), light, color, k, 10, 4, 0.06, kind=SKIN), (0, 0, 0))
        else:  # plates
            for i in range(3):
                b = TAU * i / 3 + k
                h.set(lathe([(0.12, 0.0), (0.62, 0.14), (0.60, 0.20), (0.0, 0.10)], [color, light, light, color], 9), (0.4 * math.sin(b), 0.2 + 0.24 * i * s, 0.4 * math.cos(b)))
        near.set(h, (x, base, z), rnd.uniform(0, 6))
        if k % 3 == 1:
            low.set(lump((1.3, 1.2, 0.8), light, color, k, 5, 2, 0, kind=SKIN), (x, base, z))
        elif k % 3 == 0:
            low.set(lump((0.7, 0.7, 0.9), light, color, k, 4, 2, 0, kind=SKIN), (x, base, z))
    for k in range(18):
        a, r = rnd.uniform(0, TAU), rnd.uniform(3, 12.5)
        one = stone(rnd.uniform(0.7, 1.5), rnd.uniform(0.5, 0.9), k, "#9fa6a4", "#5f7478")
        near.set(one, (r * math.sin(a), -2.05 - 0.4 * smooth(6, 12, r), r * math.cos(a)), k)
        if k % 2:
            low.set(lump((1.2, 1.1, 0.7), "#9fa6a4", "#5f7478", k, 5, 2, 0.1, True, SKIN), (r * math.sin(a), -2.05 - 0.4 * smooth(6, 12, r), r * math.cos(a)), k)
    for k in range(5):  # starfish
        a = TAU * k / 5
        from sea_land import flat_star
        near.set(flat_star(0.8, "#ff7a4a", "#ffb088"), (6 * math.sin(a), -1.98, 6 * math.cos(a)), a)
    top = max(v[:, 2].max() for parts in near.parts.values() for v, *_ in parts)
    print("model   highest coral %.2f" % top)
    for k, h, limit in (("Near", near, 16000), ("Low", low, 2000)):
        out(k, one_kind(h, SKIN))
    write("coral", {"outline": [], "outlines": [], "radius": 14.0, "height": round(float(top), 2)})
    export("sea/coral")


ALL = {"arch": arch, "berg_a": berg_a, "berg_b": berg_b, "rocks_a": rocks_a, "rocks_b": rocks_b, "shelf": shelf, "ghost": ghost, "coral": coral}

if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for one in names or ALL:
        reset()
        print("model --- " + one)
        ALL[one]()
