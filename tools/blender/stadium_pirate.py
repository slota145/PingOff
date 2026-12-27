"""The football stadium on the deck of a pirate ship (docs/references/football_stadiums.jpg, bottom left): assets/models/football/stadium_pirate.glb and
.json. Made of the pieces of stadium_candy.py (nodes and materials are described there); one node more: Sea (flat, material sea) for
assets/shaders/water.gdshader, its colours are in the json. The ship lies along x: its bow at the left, the raised rear deck at the right.
tools/blender/build.sh stadium_pirate.py"""
import math
import os
import random
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
from slide_paint import bones  # noqa: E402
from stadium_candy import (CORNER, LONG, NET, POST, TAU, WIDE, along, ball, bars, blob, box, by_rim, cannons, dye, facing, far_hill, half, lines,  # noqa: E402
                           look, made, mesh_of, mix, net, place, puff, rim, rope, row, save, seat, sheet, slab, smooth, stand_at, stick, turn_to, turned, twin, up)

OAK, OAK_DARK, OAK_LIGHT, DEEP = "#a5673a", "#6f4023", "#cf9354", "#4a2916"
DECK = ("#c58d55", "#bb8350", "#cc9760", "#b87f4b")
PITCH = ("#e6c188", "#ebc992", "#e1ba7f", "#e8c58d")
ROPE, ROPE_DARK, BRASS, IRON, STEEL = "#e3c48b", "#b08a55", "#f0bb45", "#4a5468", "#8a96a8"
NAVY, RED, CREAM = "#2b3558", "#d9483f", "#fff4dc"
SHIP = (25.5, 12.4, 10.5)          # the stern (x), half the width, how long the round bow is; the bow begins at x = BOW
BOW = -12.0
HIGH = 2.3                         # the rear deck
CABIN = 17.6                       # its front wall


def grain(o, seed=0.0, along_=0):
    """Wood: soft stripes along the board, darker below."""
    i, j = [(1, 2), (0, 2), (0, 1)][along_]
    return dye(o, lambda p, n, c: mix(mix(c, OAK_LIGHT, 0.22 * max(0.0, n.z) + 0.10 * (math.sin(17 * p[i] + 13 * p[j] + seed) > 0)), DEEP, 0.28 * max(0.0, 0.15 - n.z)))


def plank(at, size, color=OAK, turn=(0, 0, 0)):
    o = box((0, 0, 0), size, color, bevel=0)
    return place(grain(o, at[0] * 3 + at[2] * 5, int(np.argmax(size))), at, turn)


def pole(a, b, r, color=OAK, end=None, around=8):
    return dye(stick(a, b, r, color, around=around, end=end), lambda p, n, c: mix(mix(c, OAK_LIGHT, 0.35 * max(0.0, -n.x * 0.7 + n.z * 0.7)), DEEP, 0.35 * max(0.0, n.x * 0.7 - n.z * 0.4)))


def lashing(a, b, t, r, rows=3, color=ROPE):
    """Rope wound round a pole from a to b at the part t of its length."""
    a, b = np.array(a), np.array(b)
    d = (b - a) / np.linalg.norm(b - a)
    n = 2 * rows
    side = np.cross(d, (0.3, 0.5, 0.81))
    side /= np.linalg.norm(side)
    top = np.cross(side, d)
    middle = a + (b - a) * t

    def point(u, v):
        k = round(v * n)
        q = r * (1.10 if k % 2 == 0 else 1.45)
        return middle + d * (k / n - 0.5) * rows * 0.085 + (side * math.cos(TAU * u) + top * math.sin(TAU * u)) * q
    return dye(sheet("lashing", point, 8, n, look(color), closed=True), lambda p, m, c: mix(c, ROPE_DARK, 0.6 * max(0.0, 0.3 - m.z)))


# --- the deck ---

def reach(z):
    """Half the length of the pitch at this z."""
    q = abs(z) - (WIDE - CORNER)
    return LONG if q <= 0 else LONG - CORNER + math.sqrt(max(0.0, CORNER ** 2 - q * q))


def boards(z0, z1, wide, colors, end, h, seed, long=(3.2, 5.0), gap=0.028):
    """Planks along x between z0 and z1; end(z) -> x from, x to."""
    rnd = random.Random(seed)
    parts = []
    n = round((z1 - z0) / wide)
    for k in range(n):
        a, b = z0 + (z1 - z0) * k / n + gap / 2, z0 + (z1 - z0) * (k + 1) / n - gap / 2
        zs = np.linspace(a, b, 3 if max(abs(end(a)[0] - end(b)[0]), abs(end(a)[1] - end(b)[1])) > 0.05 else 2)
        x0, x1 = min(end(z)[0] for z in zs), max(end(z)[1] for z in zs)
        cuts = [x0]
        x = x0 + rnd.uniform(1.0, long[0])
        while x < x1 - 1.6:
            cuts.append(x)
            x += rnd.uniform(*long)
        cuts.append(x1)
        for i, (p, q) in enumerate(zip(cuts, cuts[1:])):
            v = [up(max(p + gap / 2, end(z)[0]), z, h) for z in zs] + [up(min(q - gap / 2, end(z)[1]), z, h) for z in zs]
            m = len(zs)
            o = mesh_of("board", v, [(j, m + j, m + j + 1, j + 1) for j in range(m - 1)], look(colors[(k * 3 + i * 2 + rnd.randrange(2)) % len(colors)]))
            parts.append(dye(facing(o, (0, 0, 1))))
    return parts


def ship_end(z):
    """Where the deck begins and ends at this z."""
    q = min(1.0, abs(z) / SHIP[1])
    return BOW - SHIP[2] * math.sqrt(1 - q * q), CABIN + 0.1


def deck():
    n = 26
    v = [up(x, z, -0.045) for x, z in [(SHIP[0], -SHIP[1])] + [(BOW - SHIP[2] * math.sin(a), -SHIP[1] * math.cos(a)) for a in np.linspace(0, math.pi, n)] + [(SHIP[0], SHIP[1])]]
    parts = [dye(facing(mesh_of("under", v, [tuple(range(len(v)))], look("#7a4d2b")), (0, 0, 1)))]
    parts += boards(-SHIP[1], SHIP[1], 0.95, DECK, ship_end, -0.03, 3)
    v = [up(x, s * half(x), 0.0) for s in (-1, 1) for x in (np.linspace(-LONG, LONG, 41) if s < 0 else np.linspace(LONG, -LONG, 41))]
    parts.append(dye(facing(mesh_of("under", v, [tuple(range(len(v)))], look("#b98f58")), (0, 0, 1))))
    parts += boards(-WIDE, WIDE, 0.8, PITCH, lambda z: (-reach(z) - 0.04, reach(z) + 0.04), 0.005, 8)
    for s in (-1, 1):
        parts.append(dye(facing(mesh_of("floor", [up(s * (LONG - 0.02), -2.1, 0.0), up(s * (LONG + 1.62), -2.1, 0.0), up(s * (LONG + 1.62), 2.1, 0.0), up(s * (LONG - 0.02), 2.1, 0.0)], [(0, 1, 2, 3)], look("#d3a76c")), (0, 0, 1))))
    # a soft shadow by the walls, painted
    for side in (-1, 1):
        long = rim(side)[0]
        o = sheet("shade", lambda u, v: by_rim(side, long * v, (0.03, -0.30)[round(u)], 0.009), 1, 60, look("#c99f66"))
        parts.append(dye(facing(o, (0, 0, 1))))
    parts += lines(0.15, "#fffdf4", 0.016)
    # hatches with a grating
    for x, z, turn in ((-14.6, 4.6, 0.15), (13.9, 5.2, -0.1), (0.0, -7.55, 0.0)):
        w, d = (1.7, 1.2) if z > 0 else (1.5, 0.8)
        q = [box((0, 0, 0.02), (w, d, 0.10), OAK_DARK, bevel=0), dye(mesh_of("hole", [(-w / 2 + 0.1, -d / 2 + 0.1, 0.075), (w / 2 - 0.1, -d / 2 + 0.1, 0.075), (w / 2 - 0.1, d / 2 - 0.1, 0.075), (-w / 2 + 0.1, d / 2 - 0.1, 0.075)], [(0, 1, 2, 3)], look("#3a2114")))]
        for k in range(1, 6):
            t = -w / 2 + 0.1 + (w - 0.2) * k / 6
            q.append(dye(mesh_of("bar", [(t - 0.05, -d / 2 + 0.1, 0.085), (t + 0.05, -d / 2 + 0.1, 0.085), (t + 0.05, d / 2 - 0.1, 0.085), (t - 0.05, d / 2 - 0.1, 0.085)], [(0, 1, 2, 3)], look(OAK_LIGHT))))
        for k in range(1, 4):
            t = -d / 2 + 0.1 + (d - 0.2) * k / 4
            q.append(dye(mesh_of("bar", [(-w / 2 + 0.1, t - 0.05, 0.088), (w / 2 - 0.1, t - 0.05, 0.088), (w / 2 - 0.1, t + 0.05, 0.088), (-w / 2 + 0.1, t + 0.05, 0.088)], [(0, 1, 2, 3)], look("#dba566"))))
        parts += [place(dye(o), up(x, z), (0, 0, turn)) for o in q]
    return parts


# --- the wall round the pitch ---

def wall(side):
    """Planks with a round rail on top, ribs, round holes and brass at the ends."""
    long = rim(side)[0]
    parts = [along(side, 0, long, lambda s: [(0.05, -0.05), (0.05, 0.60), (0.47, 0.60), (0.47, -0.05)], look(OAK), 0.4, True, lambda p, n, c: mix(c, DEEP, 0.42 * (1 - smooth(0.0, 0.5, p.z))))]
    parts.append(along(side, 0, long, lambda s: [(0.01, 0.55), (0.0, 0.63), (0.08, 0.71), (0.44, 0.71), (0.54, 0.63), (0.52, 0.55)], look("#c8864a"), 0.4, True, lambda p, n, c: mix(mix(c, "#f0bd7a", 0.55 * max(0.0, n.z)), OAK_DARK, 0.5 * max(0.0, 0.1 - n.z))))
    faces = ((0.045, -1),) + (((0.475, 1),) if side > 0 else ())
    for out, way in faces:
        parts.append(along(side, 0.05, long - 0.05, lambda s: [(out - 0.012, 0.29), (out + 0.012, 0.29), (out + 0.012, 0.32), (out - 0.012, 0.32)], look(DEEP), 0.55, False))
        n = round(long / 1.05)
        for k in range(n + 1):
            s = 0.12 + (long - 0.24) * k / n
            a, b = np.array(by_rim(side, s - 0.07, out, 0)), np.array(by_rim(side, s + 0.07, out, 0))
            out_ = np.array(by_rim(side, s, out + way * 0.045, 0)) - np.array(by_rim(side, s, out, 0))
            v = [tuple(p + d * out_ + (0, 0, h)) for h in (0.0, 0.57) for p, d in ((a, 0), (a, 1), (b, 1), (b, 0))]
            f = [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6]]
            o = mesh_of("rib", v, f, look("#8a5230"))
            for p in o.data.polygons:
                if np.dot(p.normal, np.array(p.center) - np.array(by_rim(side, s, out - way * 0.3, 0.28))) < 0:
                    p.flip()
            parts.append(dye(o, lambda p, m, c: mix(c, DEEP, 0.3 * (1 - smooth(0, 0.4, p.z)))))
            if way > 0 and k < n and k % 2 == 0:  # holes with a ring, seen from outside
                t = s + (long - 0.24) / n / 2
                m, d = np.array(by_rim(side, t, out + 0.02, 0.30)), np.array(by_rim(side, t + 0.05, out, 0)) - np.array(by_rim(side, t - 0.05, out, 0))
                d /= np.linalg.norm(d)
                e = np.array(by_rim(side, t, out + 1, 0)) - np.array(by_rim(side, t, out, 0))
                pts = [tuple(m + d * 0.13 * math.cos(q) + np.array((0, 0, 0.13)) * math.sin(q)) for q in np.arange(10) * TAU / 10]
                parts.append(rope(pts, 0.035, OAK_LIGHT, around=4, steps=1, closed=True, up=tuple(e)))
                parts.append(dye(facing(mesh_of("hole", pts, [tuple(range(10))], look("#3a2114")), e)))
    for s in (0.16, long - 0.16):
        c = np.array(by_rim(side, s, 0.27, 0.40))
        parts.append(box(tuple(c), (0.62, 0.34, 0.74), BRASS, bevel=0.03, segments=1))
    return parts


def goals():
    parts = []
    for s in (-1, 1):
        front, back = bars(s)
        for a, b in front:
            d = (np.array(b) - a) / math.dist(a, b)
            parts.append(pole(tuple(np.array(a) - d * 0.12), tuple(np.array(b) + d * 0.16), POST, "#b06f3d", around=9))
            for t in (0.06, 0.5, 0.94) if abs(d[2]) < 0.5 else (0.10, 0.93):
                parts.append(lashing(a, b, t, POST, 3))
        for a, b in back:
            parts.append(pole(a, b, POST * 0.62, OAK, around=6))
        for a, b in back[2:4]:
            parts.append(lashing(a, b, 0.04, POST * 0.62, 3))
    return parts


# --- places to sit ---

def steps(long, count, rise=0.45, first=0.5, deep=0.85, crates=False):
    """Wooden steps, looking to -Y, the front edge at y = 0; crates = made of boxes."""
    parts = []
    for k in range(count):
        h = first + rise * k
        y0, y1 = deep * k, deep * (k + 1)
        low = 0.0 if k == 0 else h - rise
        front = box((0, (y0 + y1) / 2 + 0.04, (h + low - 0.08) / 2), (long, deep - 0.08, h - low - 0.08), "#9a6138" if not crates else "#c08a50", bevel=0)
        parts.append(dye(front, lambda p, n, c: mix(c, DEEP, 0.40 * (1 - smooth(low, h, p.z)))))
        for j in range(2):  # two boards to sit on
            y = y0 + deep * (j + 0.5) / 2
            parts.append(plank((0.03 * (-1) ** (k + j), y - 0.02, h - 0.04), (long + 0.12, deep / 2 - 0.03, 0.08), ("#c98f56", "#bd824b")[(k + j) % 2]))
        n = round(long / (1.0 if crates else 1.6))
        for i in range(n + 1):
            x = -long / 2 + 0.05 + (long - 0.1) * i / n
            parts.append(plank((x, y0 + 0.02, (h + low - 0.08) / 2), (0.10, 0.06, h - low - 0.08), OAK_DARK if not crates else "#8f5c33"))
            if crates and i < n:  # a cross bar on every box
                a, b = x + 0.05, x + (long - 0.1) / n - 0.05
                z0, z1 = (low + 0.02, h - 0.10) if i % 2 else (h - 0.10, low + 0.02)
                d = np.array((-(z1 - z0), b - a)) / math.hypot(z1 - z0, b - a) * 0.045
                parts.append(dye(facing(mesh_of("cross", [(a + d[0], y0 + 0.025, z0 + d[1]), (a - d[0], y0 + 0.025, z0 - d[1]), (b - d[0], y0 + 0.025, z1 - d[1]), (b + d[0], y0 + 0.025, z1 + d[1])], [(0, 1, 2, 3)], look("#8f5c33")), (0, -1, 0))))
    last, back = first + rise * (count - 1), deep * count
    for s in (-1, 1):  # rails at both ends and behind
        x = s * (long / 2 + 0.10)
        line = [(x, 0.0, first + 0.62), (x, back, last + 0.62)]
        parts += [pole(line[0], line[1], 0.065, "#c8864a", around=6), pole((x, 0.0, 0), (x, 0.0, first + 0.72), 0.085, OAK, around=6), pole((x, back, 0), (x, back, last + 0.72), 0.085, OAK, around=6),
                  ball((x, 0.0, first + 0.80), 0.115, "#c8864a", around=7, rings=5), ball((x, back, last + 0.80), 0.115, "#c8864a", around=7, rings=5)]
        o = slab([(0, 0), (back, 0), (back, last), (0, first)], -0.04, 0.04, OAK)
        parts.append(place(grain(o, 0, 1), (x - s * 0.02, 0, 0), (0, 0, math.pi / 2)))
        for k in range(1, count + 1):
            y = back * k / (count + 0.6)
            parts.append(plank((x, y, first + (last - first) * y / back + 0.29), (0.06, 0.06, 0.60), OAK_LIGHT))
    parts.append(pole((-long / 2, back, last + 0.62), (long / 2, back, last + 0.62), 0.065, "#c8864a", around=6))
    for k in range(1, round(long / 0.55)):
        parts.append(plank((-long / 2 + 0.55 * k, back, last + 0.30), (0.06, 0.06, 0.62), OAK_LIGHT))
    return parts, [first + rise * k for k in range(count)]


def stands():
    parts = []
    rnd = random.Random(5)
    for s in (-1, 1):
        at = (s * 4.45, -7.35)
        p, highs = steps(6.3, 4)
        parts += stand_at(p, at, 0.0)
        for k, h in enumerate(highs):
            row(at, 0.0, 6.15, 8, h + 0.01, 0.85 * k + 0.46, (), rnd)
        at, turn = (s * 10.6, -6.75), -s * 0.62
        p, highs = steps(5.4, 3, crates=True)
        parts += stand_at(p, at, turn)
        for k, h in enumerate(highs):
            row(at, turn, 5.2, 7, h + 0.01, 0.85 * k + 0.46, (), rnd)
    return parts


# --- the ship ---

def hull(s):
    """The line of the ship's side: s = metres from the stern along the back, round the bow and along the front -> x, z and the way outwards."""
    if s < SHIP[0] - BOW:
        return SHIP[0] - s, -SHIP[1], 0.0, -1.0
    t = (s - SHIP[0] + BOW) / BEND * math.pi
    if t < math.pi:
        n = np.array((-math.sin(t) / SHIP[2], -math.cos(t) / SHIP[1]))
        n /= np.linalg.norm(n)
        return BOW - SHIP[2] * math.sin(t), -SHIP[1] * math.cos(t), float(n[0]), float(n[1])
    return BOW + (t - math.pi) / math.pi * BEND, SHIP[1], 0.0, 1.0


BEND = 36.0
ALL = 2 * (SHIP[0] - BOW) + BEND


def bulwark():
    """The side of the ship: planks below, a rail on little posts above."""
    def pulled(profile, color, s0, s1, step, shade=None):
        n = max(1, round((s1 - s0) / step))

        def point(u, v):
            x, z, nx, nz = hull(s0 + (s1 - s0) * v)
            out, h = profile[round(u * len(profile)) % len(profile)]
            return up(x + nx * out, z + nz * out, h)
        return dye(sheet("side", point, len(profile), n, look(color), closed=True, caps=True), shade)
    parts = []
    a, b = SHIP[0] - CABIN, ALL - (SHIP[0] - CABIN)
    straight = SHIP[0] - BOW
    for s0, s1, step in ((a, straight, 9.0), (straight, straight + BEND, 2.0), (straight + BEND, b, 12.0)):
        parts.append(pulled([(0.0, -0.1), (0.0, 0.62), (0.30, 0.62), (0.30, -2.6)], OAK, s0, s1, step, lambda p, n, c: mix(c, DEEP, 0.35 * (1 - smooth(-0.1, 0.5, p.z)))))
        parts.append(pulled([(-0.06, 0.60), (-0.06, 0.72), (0.36, 0.72), (0.36, 0.60)], "#c8864a", s0, s1, step))
        parts.append(pulled([(-0.01, 1.12), (0.02, 1.24), (0.28, 1.24), (0.31, 1.12)], "#c8864a", s0, s1, step, lambda p, n, c: mix(c, "#f0bd7a", 0.45 * max(0.0, n.z))))
        parts.append(pulled([(-0.03, 0.26), (-0.03, 0.30), (0.05, 0.30), (0.05, 0.26)], DEEP, s0, s1, step))
    s = a + 0.4
    k = 0
    while s < straight + BEND:
        x, z, nx, nz = hull(s)
        if not (z < -12 and abs(x) < 7.4):  # behind the stands nobody sees them
            big = k % 5 == 0
            q = turned([(0.05, 0.70), (0.09, 0.86), (0.05, 1.13)], up(x + nx * 0.15, z + nz * 0.15), OAK_LIGHT, around=5, sharp=180) if not big else box(up(x + nx * 0.15, z + nz * 0.15, 0.68), (0.30, 0.30, 1.24), OAK_DARK, bevel=0)
            parts.append(dye(q, lambda p, n, c: mix(c, OAK_DARK, 0.4 * (1 - smooth(0.7, 1.0, p.z)))))
        s += 0.62
        k += 1
    return parts


def cabin():
    """The raised rear deck: a wall with doors, round windows and lanterns, a stair and a rail."""
    x = CABIN
    z0, z1 = -SHIP[1] - 0.1, SHIP[1] + 0.1
    parts = [dye(box(((x + SHIP[0] + 0.3) / 2, 0, HIGH / 2), (SHIP[0] + 0.3 - x, z1 - z0, HIGH), OAK, bevel=0), lambda p, n, c: mix(c, DEEP, 0.40 * (1 - smooth(0, HIGH, p.z)) * (n.z < 0.5)))]
    for k in range(17):  # standing boards
        z = z0 + (z1 - z0) * (k + 0.5) / 17
        parts.append(dye(box((x - 0.02, -z, HIGH / 2), (0.05, (z1 - z0) / 17 - 0.04, HIGH - 0.05), ("#b0713f", "#a4673a", "#ba7b46")[k % 3], bevel=0), lambda p, n, c: mix(c, DEEP, 0.40 * (1 - smooth(0, HIGH * 0.8, p.z)))))
    parts += [plank((x - 0.10, 0, HIGH - 0.02), (0.36, z1 - z0, 0.20), "#c8864a"), plank((x - 0.06, 0, 0.12), (0.2, z1 - z0, 0.24), OAK_DARK)]
    n = 8
    for k in range(n):  # its floor
        a, b = x + 0.1 + (SHIP[0] - x) * k / n, x + 0.1 + (SHIP[0] - x) * (k + 1) / n - 0.03
        parts.append(dye(facing(mesh_of("board", [up(a, z0, HIGH + 0.01), up(b, z0, HIGH + 0.01), up(b, z1, HIGH + 0.01), up(a, z1, HIGH + 0.01)], [(0, 1, 2, 3)], look(DECK[k % 4])), (0, 0, 1))))
    # the rail in front, open where the stair comes up
    for a, b in ((z0, -7.7), (-5.9, z1)):
        parts.append(plank((x + 0.05, -(a + b) / 2, HIGH + 0.82), (0.20, b - a, 0.12), "#c8864a"))
        m = round((b - a) / 0.62)
        for k in range(m + 1):
            z = a + 0.1 + (b - a - 0.2) * k / m
            big = k in (0, m)
            parts.append(turned([(0.05, 0), (0.09, 0.25), (0.05, 0.78)], (x + 0.05, -z, HIGH), OAK_LIGHT, around=5, sharp=180) if not big else box((x + 0.05, -z, HIGH + 0.45), (0.22, 0.22, 1.0), OAK_DARK, bevel=0))
    count = 6
    for k in range(count):  # the stair
        h = HIGH * (k + 1) / (count + 1)
        parts.append(plank((x - 2.0 + 2.0 * (k + 0.5) / count, 6.8, h - 0.05), (2.0 / count + 0.08, 1.6, 0.10), OAK_LIGHT))
        parts.append(dye(box((x - 2.0 + 2.0 * (k + 0.5) / count + 0.06, 6.8, h / 2 - 0.05), (2.0 / count - 0.04, 1.5, h - 0.1), OAK_DARK, bevel=0)))
    for y in (5.98, 7.62):
        parts += [pole((x - 2.15, y, 0.85), (x + 0.02, y, HIGH + 0.85), 0.07, "#c8864a", around=6), pole((x - 2.15, y, 0), (x - 2.15, y, 0.95), 0.09, OAK, around=6), ball((x - 2.15, y, 1.03), 0.12, "#c8864a", around=7, rings=5), pole((x - 1.0, y, 0.6), (x - 1.0, y, 1.9), 0.05, OAK_LIGHT, around=5)]
    # doors and windows: made looking to -Y, turned to the pitch
    front = []
    for z in (-2.6, 2.6):
        arch = [(0.62 * math.cos(a), 1.05 + 0.62 * math.sin(a)) for a in np.linspace(0, math.pi, 9)]
        d = [slab([(-0.62, 0.0), (0.62, 0.0)] + arch, -0.05, 0.05, OAK_DARK), slab([(-0.50, 0.0), (0.50, 0.0)] + [(q * 0.81, 1.05 + (w - 1.05) * 0.81) for q, w in arch], -0.09, 0.0, "#8a5230")]
        d += [box((0, -0.10, w), (0.98, 0.03, 0.08), IRON, bevel=0) for w in (0.35, 1.0)] + [ball((0.33, -0.13, 0.75), 0.06, BRASS, "shine", 7, 5), box((0, -0.095, 0.75), (0.03, 0.02, 1.4), DEEP, bevel=0)]
        front += [place(dye(o), (z, 0, 0)) for o in d]
    for z in (-0.0, 5.4, 8.4, -9.6):
        ring_ = [(z + 0.36 * math.cos(a), -0.06, 1.25 + 0.36 * math.sin(a)) for a in np.arange(12) * TAU / 12]
        front += [rope(ring_, 0.075, BRASS, "shine", around=5, steps=1, closed=True, up=(0, 1, 0)), dye(facing(mesh_of("glass", [(q[0], -0.05, q[2]) for q in ring_], [tuple(range(12))], look("#ffd98a", "glow")), (0, -1, 0)), lambda p, n, c: mix(c, "#ffb04a", smooth(1.45, 0.95, p.z)))]
    for z in (-1.35, 1.35, 4.2):
        front += [place(o, (z, -0.30, 1.15)) for o in lantern(hang=True)]
    parts += [place(dye(o), (x - 0.05, 0, 0), (0, 0, -math.pi / 2)) for o in front]
    parts.append(plank((x + 0.72, 0.3, HIGH + 0.20), (0.8, 10.6, 0.42), "#c98f56"))
    for k in range(10):  # fans by the rail
        z = -4.9 + 1.02 * k
        seat(x + 0.62, HIGH + 0.42, z, turn_to(x, z, 5.0, z * 0.4))
    # the wheel and a mast behind them
    parts += [pole((21.6, 1.5, HIGH - 0.1), (21.6, 1.5, 11.0), 0.36, OAK, 0.28, 10)] + [lashing((21.6, 1.5, HIGH), (21.6, 1.5, 11.0), t, 0.36, 4) for t in (0.12, 0.3)]
    return parts


def rigging():
    """Masts at the sides with rope ladders."""
    parts = []
    for s in (-1, 1):
        x, z = s * 14.9, -9.9
        top = np.array(up(x, z, 9.0))
        parts += [pole(up(x, z, -0.05), up(x, z, 10.5), 0.40, "#b06f3d", 0.28, 10), lashing(up(x, z, 0), up(x, z, 10), 0.10, 0.39, 4), lashing(up(x, z, 0), up(x, z, 10), 0.26, 0.37, 4),
                  dye(turned([(0.62, 0.0), (0.66, 0.12), (0.46, 0.34)], up(x, z), OAK_DARK, around=10)), pole(up(x - 3.0, z, 6.4), up(x + 3.0, z, 6.4), 0.13, OAK, around=7)]
        feet = [np.array(up(x + q, z + 2.3, 0.75)) for q in (-1.5, -0.5, 0.5, 1.5)]
        parts += [plank(up(x, z + 2.3, 0.36), (3.5, 0.34, 0.72), OAK_DARK), plank(up(x, z + 2.3, 0.75), (3.7, 0.44, 0.08), "#c8864a")]
        line = lambda k, t: feet[k] * (1 - t) + (top + ((k - 1.5) * 0.12, -0.35, 0)) * t  # noqa: E731
        for k in range(4):
            parts.append(rope([tuple(line(k, t)) for t in (0.0, 1.0)], 0.045, ROPE, around=4, steps=1))
            parts.append(dye(ball(tuple(feet[k] + (0, 0, 0.12)), (0.10, 0.08, 0.13), DEEP, around=6, rings=4)))
        for i in range(1, 13):
            t = i / 17.0
            parts.append(rope([tuple(line(0, t)), tuple((line(1, t) + line(2, t)) / 2 - (0, 0, 0.06)), tuple(line(3, t))], 0.032, ROPE, around=3, steps=1))
    return parts


# --- things on the deck ---

def lantern(hang=False):
    """0.62 m high, its light shines by itself."""
    parts = [turned([(0.17, 0.0), (0.19, 0.05), (0.12, 0.09)], (0, 0, 0), IRON, around=6), dye(turned([(0.10, 0.09), (0.15, 0.20), (0.13, 0.36), (0.08, 0.40)], (0, 0, 0), "#ffe08a", "glow", around=8, sharp=180), lambda p, n, c: mix(c, "#ffab3d", 0.8 * abs(p.z - 0.22) / 0.2)),
             turned([(0.17, 0.38), (0.15, 0.43), (0.05, 0.52), (0.03, 0.56)], (0, 0, 0), IRON, around=6)]
    for k in range(4):
        a = TAU * (k + 0.5) / 4
        parts.append(stick((0.16 * math.cos(a), 0.16 * math.sin(a), 0.04), (0.15 * math.cos(a), 0.15 * math.sin(a), 0.40), 0.014, IRON, around=3))
    parts.append(rope([(0.07 * math.cos(a), 0, 0.60 + 0.07 * math.sin(a)) for a in np.arange(7) * TAU / 7], 0.016, IRON, around=3, steps=1, closed=True, up=(0, 1, 0)))
    if hang:
        parts.append(stick((0, 0.30, 0.68), (0, -0.04, 0.68), 0.025, IRON, around=4))
    return parts


def barrel(x, z, r=0.46, h=1.05, lying=None, base=0.0):
    o = turned([(r * 0.78, 0.0), (r * 0.98, h * 0.33), (r * 0.98, h * 0.67), (r * 0.80, h), (r * 0.70, h), (r * 0.68, h - 0.06)], (0, 0, 0), "#b07040", around=10)
    dye(o, lambda p, n, c: mix(mix(c, DEEP, 0.35 * (1 - p.z / h)), OAK_LIGHT, 0.45 * (math.sin(5 * math.atan2(p.y, p.x)) > 0.2)))
    parts = [o] + [dye(turned([(r * k, h * t - 0.045), (r * k + 0.028, h * t), (r * k, h * t + 0.045)], (0, 0, 0), STEEL, around=10, sharp=180), lambda p, n, c: mix(c, "#ffffff", 0.3 * max(0.0, -n.x))) for t, k in ((0.20, 0.93), (0.80, 0.93))]
    return [place(place(q, turn=(0, math.pi / 2, lying)) if lying is not None else q, up(x, z, base if lying is None else r)) for q in parts]


def crate(x, z, size, turn=0.0, base=0.0):
    b = size / 2
    parts = [dye(box((0, 0, b), (size * 0.94, size * 0.94, size * 0.96), "#c9924f", bevel=0), lambda p, n, c: mix(c, DEEP, 0.25 * (1 - p.z / size) * (n.z < 0.5)))]
    w = size * 0.13
    for k in range(4):
        q = [box((0, -b, w / 2), (size, 0.05, w), "#a66f3b", bevel=0), box((0, -b, size - w / 2), (size, 0.05, w), "#b67c45", bevel=0)]
        if k != 2:  # nobody sees it from behind
            q += [box((-b + w / 2, -b - 0.005, b), (w, 0.05, size - 2 * w), "#a66f3b", bevel=0), box((0, -b, b), (size * 1.12, 0.03, w), "#b67c45", bevel=0, turn=(0, 0.72 * (-1) ** k, 0))]
        parts += [place(dye(o), turn=(0, 0, k * math.pi / 2)) for o in q]
    for y in (-b + w / 2, b - w / 2):
        parts.append(box((0, y, size - 0.01), (size, w, 0.05), "#b67c45", bevel=0))
    return [place(dye(o), up(x, z, base), (0, 0, turn)) for o in parts]


def chest(x, z, turn):
    """Closed, with brass; 1.2 m wide."""
    w, d, h = 1.25, 0.8, 0.5
    parts = [plank((0, 0, h / 2), (w, d, h), "#9a5c33")]
    for v in (-w / 2 + 0.08, w / 2 - 0.08):
        parts.append(box((v, 0, h / 2), (0.16, d + 0.05, h + 0.02), BRASS, "shine", bevel=0))
    parts.append(box((0, 0, h - 0.02), (w + 0.04, d + 0.04, 0.09), BRASS, "shine", bevel=0))

    def bow(u, v, k=1.0):
        a = math.pi * u
        return (v - 0.5) * w, -d / 2 * math.cos(a) * k, h + 0.34 * math.sin(a) * k
    parts.append(dye(facing(sheet("lid", bow, 8, 1, look("#a86637")), (0, 0, 1)), lambda p, n, c: mix(c, OAK_LIGHT, 0.35 * max(0.0, n.z))))
    for s in (0, 1):
        parts.append(facing(mesh_of("end", [bow(u, s) for u in np.linspace(0, 1, 9)], [tuple(range(9))], look("#8a5230")), (s - 0.5, 0, 0)))
    for v in (0.065, 0.935):
        parts.append(facing(sheet("strap", lambda u, t: bow(u, v + (t - 0.5) * 0.13, 1.04), 8, 1, look(BRASS, "shine")), (0, 0, 1)))
    parts += [box((0, -d / 2 - 0.04, h - 0.02), (0.22, 0.08, 0.26), "#ffdf80", "shine", bevel=0.02, segments=1), ball((0, -d / 2 - 0.085, h - 0.02), (0.035, 0.015, 0.05), DEEP, around=6, rings=4)]
    return [place(dye(o), up(x, z), (0, 0, turn)) for o in parts]


def cannon(x, z, turn, size=1.0):
    """It looks to -Y and a bit up, 0.8 m high."""
    t = turned([(0.02, -0.66), (0.12, -0.62), (0.09, -0.54), (0.27, -0.46), (0.29, -0.30), (0.24, 0.0), (0.19, 0.68), (0.26, 0.74), (0.25, 0.88), (0.17, 0.88), (0.14, 0.72)], (0, 0, 0), IRON, "shine", around=11)
    dye(t, lambda p, n, c: mix("#1d2233" if p.z > 0.70 and math.hypot(p.x, p.y) < 0.18 else c, "#a9b8d0", 0.35 * max(0.0, -n.y)))
    parts = [place(t, (0, 0, 0.52), (math.pi / 2 - 0.32, 0, 0))]
    for s in (-1, 1):
        parts.append(place(grain(slab([(-0.62, 0.08), (0.46, 0.08), (0.46, 0.34), (0.1, 0.56), (-0.62, 0.30)], -0.06, 0.06, "#b8472f"), 0, 1), (s * 0.29, 0, 0.06), (0, 0, -math.pi / 2)))
        for y in (-0.36, 0.44):
            parts.append(place(dye(turned([(0.19, -0.05), (0.19, 0.05)], (0, 0, 0), OAK_LIGHT, around=9), lambda p, n, c: mix(c, OAK_DARK, 0.6 * (abs(n.z) < 0.5))), (s * 0.40, y, 0.19), (0, math.pi / 2, 0)))
    for o in parts:
        o.data.transform(parts[0].matrix_world.__class__.Diagonal((size, size, size, 1)))
    return [place(dye(o), up(x, z), (0, 0, turn)) for o in parts]


def coil(x, z, r=0.42):
    return [dye(turned([(r * 0.9, 0.0), (r * 1.08, 0.06), (r * 0.92, 0.12), (r * 1.05, 0.18), (r * 0.86, 0.24), (r * 0.6, 0.27), (r * 0.42, 0.18), (r * 0.40, 0.02)], up(x, z), ROPE, around=12, sharp=180), lambda p, n, c: mix(c, ROPE_DARK, 0.55 * (math.cos(p.z / 0.06 * math.pi) < 0))),
            rope([up(x + r, z, 0.04), up(x + r * 1.7, z + 0.25, 0.04), up(x + r * 2.3, z - 0.05, 0.04), up(x + r * 2.9, z + 0.2, 0.04)], 0.04, ROPE, around=4, steps=3)]


def palm(x, z, high, bend, long, seed=0.0, pot=True):
    base = np.array(up(x, z, 0.45 if pot else 0.0))
    parts = []
    if pot:
        parts += [dye(turned([(0.36, 0.0), (0.50, 0.50), (0.56, 0.52), (0.56, 0.64), (0.46, 0.64), (0.44, 0.54)], up(x, z), "#c9673f", around=11), lambda p, n, c: mix(mix(c, "#7a3520", 0.35 * (1 - smooth(0, 0.5, p.z))), "#5b3a22", 0.9 * (p.z > 0.53 and math.dist((p.x, p.y), up(x, z)[:2]) < 0.45)))]
    line = [base + (bend * t ** 2, 0.10 * bend * t, high * t) for t in np.linspace(0, 1, 7)]
    for k, (a, b) in enumerate(zip(line, line[1:])):
        q = 0.17 - 0.010 * k
        parts.append(dye(shapes.tube("ring", [tuple(a), tuple(b + (b - a) * 0.08)], [q * 0.84, q * 1.12], look(("#b07f4f", "#99693f")[k % 2]), around=7, steps=1), lambda p, n, c: mix(c, "#5f3d24", 0.35 * max(0.0, n.x))))
    top = line[-1]
    for a in (3.9, 5.0, 6.0):
        parts.append(ball(tuple(top + (0.16 * math.cos(a), 0.16 * math.sin(a), -0.10)), 0.12, "#6d4426", around=6, rings=4))
    for k in range(8):
        a = TAU * k / 8 + 0.2 + seed
        q = long * (1 + 0.10 * math.sin(3 * k + seed))
        d, s = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
        v = []
        for i in range(6):
            t = i / 5
            mid = top + d * q * t + (0, 0, q * (0.40 * math.sin(math.pi * 0.75 * t) - 0.72 * t ** 2.2) + 0.05)
            w = q * 0.20 * math.sin(math.pi * (0.12 + 0.86 * t) ** 0.8) * (0.72 if i % 2 else 1.15)
            v += [tuple(mid + s * w * e + (0, 0, -0.35 * w * abs(e))) for e in (-1, 0, 1)]
        f = [(3 * i + e, 3 * i + e + 1, 3 * i + e + 4, 3 * i + e + 3) for i in range(5) for e in (0, 1)]
        for side in (1, -1):
            parts.append(dye(facing(mesh_of("leaf", v, f, look("#4fb84f")), (0, 0, side)), lambda p, m, c, side=side: mix(mix(c, "#2c7a49", 0.7 if side < 0 else 0.0), "#a5e06a", 0.0 if side < 0 else 0.55 * smooth(0.9, 0.2, math.dist(tuple(p), tuple(top)) / q))))
    return parts


def things():
    parts = cabin() + rigging()
    for x, z, high, bend, long, seed in ((-17.0, -4.6, 2.7, 0.6, 1.75, 0.0), (15.7, -2.9, 2.5, -0.4, 1.6, 0.4), (-8.45, -9.6, 2.0, -0.2, 1.35, 0.8), (8.45, -9.6, 2.0, 0.2, 1.35, 0.3), (-18.4, 5.0, 2.6, 0.5, 1.7, 1.1)):
        parts += palm(x, z, high, bend, long, seed)
    for x, z in ((-13.6, -4.2), (13.7, -4.4), (-13.4, 6.4), (13.4, 6.6)):
        yaw = turn_to(x, z)
        cannons.append([x, 0.8, z, round(yaw, 3)])
        parts += cannon(x, z, yaw)
    parts += cannon(0.0, -9.0, 0.0, 1.15) + [plank(up(0, -9.0, 0.01), (1.6, 1.9, 0.1), OAK_DARK)]
    for x, z, h in ((-0.95, -7.95, 0.0), (0.95, -7.95, 0.0)):
        parts += barrel(x, z, 0.32, 0.72)
    # left: the cargo
    for x, z, size, turn, base in ((-15.3, -1.3, 1.15, 0.15, 0), (-16.6, -1.5, 1.05, -0.1, 0), (-15.8, -1.35, 0.95, 0.35, 1.13), (-17.6, 1.6, 1.0, 0.5, 0), (-16.4, 7.4, 1.0, 0.3, 0), (15.6, 8.0, 0.75, -0.3, 0), (15.7, 3.2, 1.0, -0.2, 0)):
        parts += crate(x, z, size, turn, base)
    for x, z in ((-13.9, -1.9), (-14.2, 0.7), (-15.2, 0.6), (15.9, 0.2), (15.0, -0.6), (16.5, 5.0), (-12.8, -10.9)):
        parts += barrel(x, z)
    parts += barrel(-14.5, 2.3, lying=0.5) + barrel(-7.4, -11.0, 0.40, 0.9) + barrel(7.4, -11.0, 0.40, 0.9)
    parts += chest(-13.0, 3.1, 0.55) + chest(14.6, 1.6, -0.75) + coil(-13.0, 0.9) + coil(12.9, 3.7) + coil(13.2, -1.6, 0.36) + coil(-12.8, 5.2, 0.36)
    for x, z, h in ((-15.35, -0.9, 1.15), (15.6, 3.2, 1.0), (-12.7, -2.9, 0.0), (12.9, -2.8, 0.0), (-6.2 - 1.55, -7.7, 0.0), (7.75, -7.7, 0.0), (-17.6, 1.6, 1.0)):
        parts += [place(dye(o), up(x, z, h)) for o in lantern()]
    for x, z in FLAGS:
        parts += [pole(up(x, z, 0), up(x, z, 3.25), 0.055, OAK_LIGHT, around=6), ball(up(x, z, 3.29), 0.09, BRASS, "shine", 7, 5)]
    return parts


FLAGS = ((-0.62, -10.3), (7.75, -11.2))


def flags():
    """Both flags are one mesh: the game draws them at once."""
    for i, (x, z) in enumerate(FLAGS[:1]):
        long, high = 1.25, 0.80
        cloth = lambda u, v: (long * u, 0.07 * math.sin(5 * u) * u, high * (0.5 - v) - 0.05 * math.sin(4 * u))  # noqa: E731
        o = facing(sheet("cloth", cloth, 7, 3, look(NAVY)), (0, -1, 0))
        parts = [dye(o, lambda p, n, q: mix(q, "#5a6a9c", 0.35 * max(0.0, math.sin(p.x * 5))))]
        for side in (-1, 1):
            parts += bones(lambda a, b, k: tuple(np.array(cloth(0.52 + a * 0.76, 0.5 - b * 1.25)) + (0, side * 0.012 * k, 0)), CREAM, NAVY, (0, side, 0))
        first = made("Cloth1", parts)
        first.location = up(x + 0.05, z, 2.72)
    twin("Cloth2", first, up(FLAGS[1][0] + 0.05, FLAGS[1][1], 2.72))


# --- far away ---

def far():
    parts = []
    # the island: sand, a green forest, two hills behind
    sea = -2.4
    for a, r, wide, high, color, top, tip in ((-0.62, 66, 15, 11, "#8fcfd6", 5, "#aee0e4"), (-0.40, 68, 11, 8, "#9ad6dc", 4, "#b8e6e8"), (-0.52, 60, 19, 3.6, "#5fbf7a", 1.6, "#8ada8a"), (-0.75, 58, 10, 3.0, "#6cc983", 1.2, "#9ae08f"), (-0.55, 57, 24, 0.0, "#f6dfa4", -1.6, "#fff0c4"),
                                              (0.75, 70, 13, 8, "#9fdbe2", 3, "#bfeaec"), (1.05, 68, 9, 5, "#a9e0e6", 2, "#c8eef0"), (-1.55, 66, 12, 7, "#8fd3c8", 3, "#b4e6d8"), (-1.62, 60, 15, 1.8, "#6cc983", 0.5, "#9ae08f"), (-1.6, 59, 18, -1.0, "#f6dfa4", -1.6, "#fff0c4"), (2.4, 68, 14, 7, "#9fdbe2", 3, "#bfeaec")):
        parts.append(far_hill(a, r, wide, high, color, top, tip, sea - 0.2))
    for a, h, lean in ((-0.80, 5.5, 1), (-0.70, 7.0, -1), (-0.45, 6.5, 1), (-0.36, 5.2, 1), (-1.72, 5.5, 1), (-1.50, 6.5, -1)):
        r = 55.5
        t, base = np.array((math.cos(a), math.sin(a))), np.array((r * math.sin(a), -r * math.cos(a)))
        at = lambda q, y: up(*(base + t * q), y)  # noqa: E731
        way = (-math.sin(a), -math.cos(a), 0)
        parts.append(dye(facing(mesh_of("trunk", [at(-0.25, -2), at(0.25, -2), at(lean * 0.9 + 0.2, h - 2), at(lean * 0.9 - 0.2, h - 2)], [(0, 1, 2, 3)], look("#8a6a4a", "glow")), way)))
        for b in (0.15, 0.85, 1.6, 2.35, 3.0):
            d = np.array((math.cos(b), math.sin(b)))
            m, e = d * 1.5 + (0, 0.35), d * 2.6 - (0, 1.1)
            parts.append(dye(facing(mesh_of("leaf", [at(lean * 0.9, h - 2), at(lean * 0.9 + m[0] - 0.2, h - 2 + m[1] - 0.45), at(lean * 0.9 + e[0], h - 2 + e[1]), at(lean * 0.9 + m[0] + 0.2, h - 2 + m[1] + 0.35)], [(0, 1, 2, 3)], look("#3f9f5c", "glow")), way)))
    for a, h, s in ((-0.25, 14, 4.4), (0.45, 17, 5.0), (1.35, 13, 4.6), (-1.2, 16, 4.8), (2.8, 15, 4.5)):
        parts += puff(a, 72, h, s, "#ffffff", "#bfe6f6")
    return parts


def main():
    shapes.reset()
    NET[:] = ["#f3dfb4", 0.05, "#c79f66"]
    made("Ground", deck())
    made("Walls", wall(-1) + wall(1) + goals())
    made("Stands", stands() + bulwark())
    made("Things", things())
    made("Far", far())
    sea = dye(facing(sheet("sea", lambda u, v: up(-150 + 300 * u, -150 + 300 * v, 0), 6, 6, look("#2fb4cf")), (0, 0, 1)))
    made("Sea", [sea]).location = (0, 0, -2.4)
    bpy.data.objects["Sea"].data.materials[0] = shapes.material("sea", "#2fb4cf", 0.3)
    for side, name in ((-1, "NetLeft"), (1, "NetRight")):
        net(name, side)
    flags()
    save("stadium_pirate", {"sky": {"top": "#3fa9ee", "horizon": "#d2f3fb", "ground": "#8fdcea"}, "sun": {"color": "#fff0d2", "energy": 0.85, "yaw": 32, "pitch": -54},
                            "ambient": {"color": "#cfdcf5", "energy": 0.60}, "sea": {"deep": "#1f9fc6", "shallow": "#5cd6dc", "foam": "#e6fbff"}})


if __name__ == "__main__":
    main()
