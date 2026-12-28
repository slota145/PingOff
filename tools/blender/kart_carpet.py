"""The play rug for the kart race (docs/references/kart_tracks_room.jpg, left): assets/models/kart/world_carpet.glb and .json. A round rug with printed streets, ponds
and meadows on the floor of the giant child's room; the toy road runs round a wooden railway in the shape of an eight, the shortcut goes straight through a big cardboard box.
The toys come from kart_room.py, the shared kit and the names of the nodes: kart_road.py. Usage: tools/blender/build.sh kart_carpet.py"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kart_room as room  # noqa: E402
from kart_road import C, EDGE, M, TAU, Track, World, blob, block_barrier, box, land, log, mix, move, paint, places, raw, reset, rgb, road, smooth, tube, turn_at, turned  # noqa: E402
from kart_room import BLUE, CREAM, GREEN, ORANGE, PINK, RED, TOYS, WOOD, WOOD_DARK, YELLOW, Toy, arch, prism, roof, shade  # noqa: E402

track = room.track = Track("carpet")
room.WEST, room.EAST, room.NORTH, room.SOUTH = WEST, EAST, NORTH, SOUTH = -196.0, 196.0, -208.0, 186.0
room.BED = (9e5,) * 4                                # no bed here
MIDDLE, RUG = (0.0, -7.0), 147.0                     # the rug
BOX = (55.0, 101.0)                                  # the cardboard box stands over these metres of the shortcut
BOX_WIDE, BOX_HIGH, HOLE = 12.6, 15.5, 6.5           # half width inside, height, half width of the holes
GRASS, GRASS_2, STREET, WATER, SAND = "#a6d376", "#bfe08c", "#c9c6bb", "#74c6e8", "#f3dfa6"
CARD, CARD_DARK, CARD_LIGHT = "#d8a869", "#ab7b43", "#ecc98f"
TRAIN_AT = 430                                       # here a toy train crosses the road


def ground(x, z):
    gap, _, level = track.gaps([(x, z)])
    return hill(max(gap[0] - EDGE, 0.0), level[0])


def hill(gap, level):
    return level * (1 - smooth(5.0, 42.0, gap))


room.ground = ground


# --- the rug ---

def curve(points, step=5.0):
    """A soft line through (x, z) points."""
    out = []
    p = [np.array(q, float) for q in points]
    p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
    for i in range(1, len(p) - 2):
        n = max(2, round(np.linalg.norm(p[i + 1] - p[i]) / step))
        for k in range(n):
            t = k / n
            out.append(0.5 * (2 * p[i] + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t * t + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3))
    return np.array(out + [p[-2]])


def circle(r, x=MIDDLE[0], z=MIDDLE[1], n=72, wave=0.0, k=3, turn=0.0, flat=1.0):
    return [(x + r * (1 + wave * math.sin(k * a + turn)) * math.cos(a), z + r * flat * (1 + wave * math.sin(k * a + turn)) * math.sin(a)) for a in np.linspace(0, TAU, n, endpoint=False)]


STREETS = [curve(circle(126, n=30) + circle(126, n=30)[:1], 9), curve([(-132, -12), (-104, -20), (-92, 2), (-112, 14), (-131, 10)]), curve([(-48, 116), (-36, 96), (-40, 60), (-52, 30), (-46, -6), (-38, -40), (-46, -72), (-34, -100), (-36, -128)]),
           curve([(-52, 30), (-34, 20), (-12, 27)]), curve([(36, -128), (38, -98), (44, -72), (38, -40), (44, -8), (47, 24), (40, 58), (46, 92), (54, 114)]), curve([(38, -40), (20, -46), (8, -40)]), curve([(126, -18), (138, 2), (127, 22)])]
WIDTH = [11.0, 9.0, 9.0, 8.0, 9.0, 8.0, 9.0]
PONDS = [(-122, -28, 13, 0.6), (126, 42, 9, 1.4), (-14, 117, 13, 2.0), (70, 112, 8, 0.4), (-68, -127, 9, 3.0), (84, -122, 9, 1.0), (-6, 38, 8, 0.2), (17, -62, 8, 2.2), (-128, 40, 9, 2.5), (24, 72, 6, 1.0)]


def street(x, z):
    """How far from the middle of the nearest printed street, in halves of its width."""
    return min(float(np.hypot(w[:, 0] - x, w[:, 1] - z).min()) / (b / 2) for w, b in zip(FINE, WIDTH))


FINE = [np.array([a + (b - a) * t for a, b in zip(w, w[1:]) for t in (0, 0.25, 0.5, 0.75)]) for w in STREETS]


def sides(line, half):
    d = np.gradient(line, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    n = np.stack([-d[:, 1], d[:, 0]], 1)
    return line + n * half, line - n * half


def rug(world):
    ponds = [(circle(r, x, z, 20, 0.12, 3, t, 0.75), circle(r + 2.0, x, z, 20, 0.12, 3, t, 0.75)) for x, z, r, t in PONDS]
    edge, band = circle(RUG), circle(RUG - 5.0)
    rnd = random.Random(3)
    spots = []
    while len(spots) < 40:  # lighter meadows
        a, d, r = rnd.uniform(0, TAU), RUG * math.sqrt(rnd.random()), rnd.uniform(8, 16)
        x, z = MIDDLE[0] + d * math.cos(a), MIDDLE[1] + d * math.sin(a)
        if d < RUG - 8 - r and all(math.hypot(x - p, z - q) > r + s + 1 for p, q, s, _ in spots):
            spots.append((x, z, r, circle(r * 0.85, x, z, 14, 0.14, 3, a)))
    cuts = []
    for k, (line, wide) in enumerate(zip(STREETS, WIDTH)):
        cuts += [[tuple(p) for p in s] for s in sides(line, wide / 2)]
    plank = 9.0
    boards = []
    for z in np.arange(NORTH + 5, SOUTH - 2, plank):
        d = RUG ** 2 - (z - MIDDLE[1]) ** 2
        if d > 0:
            w = math.sqrt(d)
            boards += [[(p, z) for p in np.linspace(WEST + 2, MIDDLE[0] - w - 0.5, 5)], [(p, z) for p in np.linspace(MIDDLE[0] + w + 0.5, EAST - 2, 5)]]
        else:
            boards.append([(p, z) for p in np.linspace(WEST + 2, EAST - 2, 12)])
    frame = box_frame()
    corners = [frame(u, v)[:2] for u, v in ((-1, 0), (1, 0), (1, 1), (-1, 1))]

    def colour(x, z, gap, y, n, mx, mz):
        d = math.hypot(mx - MIDDLE[0], mz - MIDDLE[1])
        dark = 0.42 * (1 - smooth(0.2, 2.6, gap)) + 0.7 * shade.at(x, z)
        if d > RUG:
            k = int((mz - NORTH - 5) // plank)
            c = mix("#dfa56c", "#c58750", 0.5 + 0.5 * math.sin(k * 2.4) * math.sin(k * 1.1 + 1)) * (0.94 + 0.10 * math.sin(x * 0.11 + k * 2))
            return mix(c, "#7a4a4a", 0.55 * max(dark, 0.6 * (1 - smooth(0.0, 5.0, math.hypot(x - MIDDLE[0], z - MIDDLE[1]) - RUG))))
        if room._in(mx, mz, corners):
            return mix(CARD, CARD_DARK, 0.35)
        if d > RUG - 5:
            c = rgb("#4f9ec4")
        else:
            c = rgb(GRASS)
            for sx, sz, r, pts in spots:
                if math.hypot(mx - sx, mz - sz) < r and room._in(mx, mz, pts):
                    c = rgb(GRASS_2)
            for (px, pz, r, _), (water, sand) in zip(PONDS, ponds):
                if math.hypot(mx - px, mz - pz) < r * 1.5 + 2:
                    if room._in(mx, mz, water):
                        return mix(mix(WATER, "#a6e0f4", 0.5 + 0.5 * math.sin(x * 0.5 + z * 0.3)), "#3f6f9a", 0.5 * dark)
                    if room._in(mx, mz, sand):
                        c = rgb(SAND)
            if street(mx, mz) < 1.0:
                c = rgb(STREET)
        c = c * (0.97 + 0.05 * math.sin(x * 1.7) * math.sin(z * 1.9))
        return mix(c, "#4a6a5a", 0.5 * dark)
    land(world, lambda x, z, g, lv: hill(g, lv), colour, (WEST, EAST, NORTH, SOUTH), [edge, band, corners] + [q for p in ponds for q in p] + [s[3] for s in spots], cuts=cuts + boards, sharp=True,
         spacing=lambda x, z, g: min(26.0, max(4.0, 3.0 + 0.5 * g)))
    # dashes on the streets, printed flowers and little printed roofs
    for line in STREETS:
        far = 0.0
        for a, b in zip(line, line[1:]):
            d = np.linalg.norm(b - a)
            n = max(1, round(d / 5.0))
            for k in range(n):
                p, q = a + (b - a) * (k + 0.2) / n, a + (b - a) * (k + 0.75) / n
                if track.gap(*p) > 1.5 and track.gap(*q) > 1.5 and not room._in(*p, corners):
                    e = (q - p) / np.linalg.norm(q - p) * 0.32
                    world.floor([(x, ground(x, z) + 0.05, z) for x, z in ((p[0] - e[1], p[1] + e[0]), (p[0] + e[1], p[1] - e[0]), (q[0] + e[1], q[1] - e[0]), (q[0] - e[1], q[1] + e[0]))], [(0, 1, 2, 3)], ["#f7f5ec"] * 4)
            far += d
    placed = 0
    while placed < 70:
        a, d = rnd.uniform(0, TAU), RUG * math.sqrt(rnd.random())
        x, z = MIDDLE[0] + d * math.cos(a), MIDDLE[1] + d * math.sin(a)
        if d > RUG - 9 or track.gap(x, z) < 2.6 or street(x, z) < 1.4 or any(math.hypot(x - p, z - q) < r + 4 for p, q, r, _ in PONDS):
            continue
        placed += 1
        y, r, c = ground(x, z) + 0.05, rnd.uniform(0.7, 1.15), rnd.choice(("#ff9fb8", "#fff3b0", "#ffffff", "#ffb35c", "#c9a6ee"))
        pts = [(x + r * (0.7 + 0.3 * math.cos(5 * q)) * math.cos(q), y, z + r * (0.7 + 0.3 * math.cos(5 * q)) * math.sin(q)) for q in np.linspace(0, TAU, 15, endpoint=False)]
        world.floor(pts, [tuple(range(15))], [c] * 15)
        world.floor([(x + 0.28 * r * math.cos(q), y + 0.03, z + 0.28 * r * math.sin(q)) for q in np.linspace(0, TAU, 5, endpoint=False)], [tuple(range(5))], ["#f5a63c"] * 5)
    # the thick edge of the rug
    line = circle(RUG + 0.3, n=96)
    for k in range(8):
        part = [line[(k * 12 + i) % 96] for i in range(13)]
        a = np.array(part[6])
        world.add(paint(tube("rim", [(x, -z, 0.25) for x, z in part], 0.75, M(C("#3f86b4")), around=6, steps=1)), track.near(*a)[0], "rim")


# --- the railway: an eight with a bridge ---

def eight(t):
    """x, height, z."""
    q = TAU * t
    d = abs((t - 0.25 + 0.5) % 1.0 - 0.5)
    return 31.0 * math.sin(2 * q), 0.25 + 6.9 * (1 - smooth(0.028, 0.165, d)), -4.0 + 63.0 * math.cos(q)


def railway(world):
    n = 400
    pts = [eight(k / n) for k in range(n)]
    long = [0.0]
    for a, b in zip(pts, pts[1:] + pts[:1]):
        long.append(long[-1] + math.dist(a, b))
    m = 120
    even = [np.array(eight(np.interp(long[-1] * k / m, long, np.arange(n + 1) / n))) for k in range(m)]
    side = []
    for k in range(m):
        d = even[(k + 1) % m] - even[k - 1]
        side.append(np.array((-d[2], 0, d[0])) / math.hypot(d[0], d[2]))
    wood, light, groove = "#d9a463", "#ecc084", "#9a6a3a"
    # across: outer edge, groove, middle, groove, outer edge, then the sides
    cross = [(-2.5, 0.0, None), (-2.5, 0.75, wood), (-1.75, 0.75, light), (-1.25, 0.75, groove), (1.25, 0.75, light), (1.75, 0.75, groove), (2.5, 0.75, light), (2.5, 0.0, wood)]
    for c in range(6):
        for rough in (False, True):
            verts, faces, colors = [], [], []
            step = 2 if rough else 1
            use = [cross[0], cross[1], cross[6], cross[7]] if rough else cross
            for k in range(c * 20, (c + 1) * 20, step):
                a, b = k % m, (k + step) % m
                for (u0, y0, _), (u1, y1, col) in zip(use, use[1:]):
                    base = len(verts)
                    for i, u, y in ((a, u0, y0), (a, u1, y1), (b, u1, y1), (b, u0, y0)):
                        p = even[i] + side[i] * u
                        verts.append((p[0], p[1] + y - 0.2 + ground(p[0], p[2]), p[2]))
                    tone = rgb(col) * (0.93 if (k // 2) % 5 == 4 and not rough else 1.0) * (0.78 if y0 != y1 else 1.0)
                    colors += [tone] * 4
                    faces.append((base, base + 1, base + 2, base + 3))
                if even[a][1] > 1.5:  # below the bridge it is thick
                    base = len(verts)
                    for i, u in ((a, -2.5), (a, 2.5), (b, 2.5), (b, -2.5)):
                        p = even[i] + side[i] * u
                        verts.append((p[0], p[1] - 0.2 + ground(p[0], p[2]), p[2]))
                    colors += [rgb(wood) * 0.55] * 4
                    faces.append((base + 3, base + 2, base + 1, base))
            part = raw(verts, faces, colors, soft=False)
            if part.data.polygons[1].normal.z < 0:
                part.data.flip_normals()
            part.name = "rail"
            where = track.near(even[c * 20 + 10][0], even[c * 20 + 10][2])[0]
            if rough:
                world.low[world.piece(where)].append(part)
            else:
                world.add(part, where, "rails", True)
    # wooden arches carry the bridge
    for i, t in enumerate(0.25 + q for q in (-0.125, -0.09, -0.06, -0.034, 0.034, 0.06, 0.09, 0.125)):
        x, y, z = eight(t)
        a, b = eight(t - 0.005), eight(t + 0.005)
        toy = Toy()
        toy.add(arch(5.6, y - 0.1, 2.6, (0, 0, 0), (YELLOW, RED, BLUE, GREEN)[i % 4], hole=0.5))
        toy.put(world, x, z, math.atan2(b[0] - a[0], b[2] - a[2]), name="arch")
        shade.add(x, z, 3.6, 0.6)
    way = [[round(float(p[0]), 2), round(float(p[1]) + ground(p[0], p[2]) + 0.05, 2), round(float(p[2]), 2)] for p in even]
    for k in range(0, m, 3):
        if even[k][1] < 2:
            shade.add(even[k][0], even[k][2], 3.4, 0.5)
    return way


# --- toys of this rug ---

def house(world, x, z, turn, size=1.0, top=RED, wall=CREAM, kind=0):
    """A toy house: kind 0 with windows and a door, 1 with an open arch, 2 with a second floor on pillars."""
    t = Toy()
    frame, pane = "#ffffff", "#7cc4ea"

    def window(u, h, y, w=1.3):
        out = []
        for grow, off, c in ((0.22, 0.03, frame), (0.0, 0.06, pane)):
            q = w / 2 + grow
            out.append(raw([(u - q, h - q, y + off), (u + q, h - q, y + off), (u + q, h + q, y + off), (u - q, h + q, y + off)], [(0, 1, 2, 3)], [c, c, mix(c, "#ffffff", 0.4), mix(c, "#ffffff", 0.4)]))
        for a, b in (((-0.06, -w / 2), (0.06, w / 2)), ((-w / 2, -0.06), (w / 2, 0.06))):
            out.append(raw([(u + a[0], h + a[1], y + 0.09), (u + b[0], h + a[1], y + 0.09), (u + b[0], h + b[1], y + 0.09), (u + a[0], h + b[1], y + 0.09)], [(0, 1, 2, 3)], [frame] * 4))
        return out
    if kind == 1:
        t.add(arch(6.0, 5.0, 5.0, (0, 0, 0), wall, hole=0.7))
        t.add(paint(box((5.6, 0.4, 4.6), (0, 0.6, 2.3), C("#b98a58"))), [])
        t.add(roof(7.2, 3.4, 6.0, (0, 0, 5.0), top))
        for k in (1, 3):
            t.add(move(window(0, 2.9, 3.0, 1.6), 0, 0, k * math.pi / 2), [])
    elif kind == 2:
        t.add(arch(5.0, 4.6, 4.6, (0, 0, 0), wall, hole=0.76)).add(paint(box((4.6, 0.4, 4.2), (0, 0.6, 2.1), C("#b98a58"))), []).block((5.8, 5.2, 0.7), (0, 0, 4.6), GREEN)
        t.block((4.4, 4.0, 4.2), (0, 0, 5.3), wall, bevel=0.12)
        for k in range(4):
            t.add(move(window(0, 7.4, 2.0 if k % 2 == 0 else 2.2, 1.5), 0, 0, k * math.pi / 2), [])
        t.add(roof(6.0, 3.2, 5.0, (0, 0, 9.5), top))
    else:
        t.block((6.0, 5.0, 4.8), (0, 0, 0), wall, bevel=0.12)
        t.add(roof(7.4, 3.8, 6.2, (0, 0, 4.7), top))
        t.add(paint(box((1.0, 1.0, 2.4), (1.9, 1.0, 7.6), C("#c9714f"))))
        t.add(window(-1.6, 2.7, 2.5) + window(1.6, 2.7, 2.5), [])
        t.add(raw([(-0.62, 0.05, 2.56), (0.62, 0.05, 2.56), (0.62, 2.3, 2.56), (-0.62, 2.3, 2.56)], [(0, 1, 2, 3)], [WOOD_DARK] * 4))
        for k in (1, 2, 3):
            t.add(move(window(0, 2.7, 3.0 if k % 2 else 2.5, 1.5), 0, 0, k * math.pi / 2), [])
        t.add(window(0, 6.2, 3.1, 0.9), [])
    t.put(world, x, z, turn, size, name="house", r=5.0)


def tree(world, x, z, size=1.0, kind=0):
    t = Toy()
    if kind == 0:
        for rough in (False, True):
            n = 5 if rough else 8
            own = [paint(turned([(0.55, 0), (0.45, 2.0)], C("#a5703f"), 4 if rough else 6))]
            for r, y, h, c in ((2.5, 1.5, 3.0, "#3f9450"), (2.0, 3.2, 2.8, "#4aa35a"), (1.45, 4.9, 2.7, "#57b266")):
                own.append(paint(turned([(r * 0.8, y), (r, y + 0.15), (0.05, y + h)], C(c), n), tint=lambda p, k, q, y=y, h=h: mix(q * 0.85, mix(q, "#c9ec9a", 0.35), smooth(y, y + h, p.z))))
            (t.far if rough else t.near).extend(own)
    else:
        for rough in (False, True):
            n, r = (5, 3) if rough else (9, 5)
            own = [paint(turned([(0.6, 0), (0.45, 2.6)], C("#a5703f"), 4 if rough else 6))]
            for u, v, h, q in ((0, 0, 4.3, 2.3), (1.3, 0.3, 3.7, 1.5), (-1.3, -0.3, 3.8, 1.6)):
                own.append(paint(blob("crown", (q, q, q * 0.9), (u, v, h), M(C("#62b85a")), around=n, rings=r), tint=lambda p, k, c: mix(c * 0.85, "#a8dc78", 0.6 * smooth(-0.2, 1.0, k.z))))
            (t.far if rough else t.near).extend(own)
    t.put(world, x, z, 0.7 * x, size, name="tree", r=2.6)


def cone(world, x, z, size=1.0):
    t = Toy()
    t.block((2.6, 2.6, 0.4), (0, 0, 0), ORANGE)
    for k, c in enumerate((ORANGE, "#ffffff", ORANGE, "#ffffff", ORANGE)):
        r = lambda q: 1.05 - 0.17 * q  # noqa: E731
        t.add(paint(turned([(r(k), 0.4 + k * 0.7), (r(k + 1), 0.4 + (k + 1) * 0.7)] + ([(0.02, 3.95)] if k == 4 else []), C(c), 7)))
    t.put(world, x, z, 0.3, size, name="cone", r=1.6)


def lantern(world, x, z, turn):
    """A toy street lamp; it bends towards its front."""
    t = Toy()
    t.add([paint(turned([(0.9, 0), (0.8, 0.5), (0.28, 0.9), (0.24, 8.6)], C("#6b5548"), 8)), paint(tube("arm", [(0, 0, 8.5), (0, -0.7, 9.3), (0, -2.0, 9.4), (0, -2.5, 8.9)], 0.2, M(C("#6b5548")), around=5, steps=2))])
    t.near.append(paint(turned([(0.75, 7.7), (0.95, 7.9), (0.6, 8.9)], C("#ffe28a"), 8), "glow", lambda p, n, c: mix("#ffd05a", "#fff6cf", smooth(8.9, 7.7, p.z))))
    move(t.near[-1:], 0, 2.5)
    t.put(world, x, z, turn, 1.0, name="lantern", r=1.4)


def railing(world, points, color="#b9783f"):
    """A little wooden fence through (x, z) points."""
    parts = []
    for i, (x, z) in enumerate(points):
        y = ground(x, z)
        parts += move([paint(turned([(0.32, -0.2), (0.32, 1.9), (0.02, 2.2)], C(color), 6))], x, z, y=y)
        if i:
            a, b = points[i - 1], (x, z)
            for h in (0.8, 1.5):
                parts.append(paint(log((a[0], -a[1], ground(*a) + h), (b[0], -b[1], y + h), 0.17, C("#d39a5c"), 4)))
    for p in parts:
        p.name = "fence"
    world.add(parts, track.near(*points[0])[0], "fence", ("fence",))


def pile(world, x, z, turn, size=1.0, seed=0):
    t = Toy()
    c = [TOYS[(seed + k * 5) % 6] for k in range(4)]
    t.block((3, 3, 3), (-1.7, 0, 0), c[0], 0.1).block((3, 3, 3), (1.7, 0.2, 0), c[1], -0.15).block((3, 3, 3), (0, 0.1, 3), c[2], 0.25)
    t.put(world, x, z, turn, size, name="blocks", r=3.4)


def cubby(world, x, z, turn, cols, rows, size=1.0):
    """The big open shelf with coloured boxes."""
    t = Toy()
    w, h, d = 30.0, 27.0, 22.0
    wide, tall = cols * w + 2, rows * h + 2
    t.add(paint(box((wide, 1.0, tall), (0, d / 2 - 0.5, tall / 2), C("#a86f3f"))))
    for k in range(cols + 1):
        t.add(paint(box((2.2, d, tall), (-wide / 2 + 1.1 + k * (wide - 2.2) / cols, 0, tall / 2), C(WOOD))))
    for k in range(rows + 1):
        t.add(paint(box((wide, d + 0.3, 2.2), (0, 0, 1.1 + k * (tall - 2.2) / rows), C("#e2ad74"))))
    colors = (YELLOW, "#5aa0dc", PINK, "#7cc05e", ORANGE, "#6fc7c0")
    for i in range(cols):
        for j in range(rows):
            u, y = (i - (cols - 1) / 2) * (wide - 2.2) / cols, 2.4 + j * (tall - 2.2) / rows
            if (i + j * 2) % 5 == 3:  # toys instead of a box
                t.block((8, 8, 8), (u - 5, -2, y), RED).block((7, 7, 7), (u + 4, -1, y), BLUE, 0.4).block((6, 6, 6), (u - 2, -1.5, y + 8), YELLOW, 0.3)
                continue
            c = colors[(i * 2 + j * 3) % 6]
            t.add(paint(box((w - 5.5, d - 2, h - 7), (u, -1.2, y + (h - 7) / 2), C(c))))
            t.add(paint(box((9.5, 0.4, 2.8), (u, -d / 2 - 0.3, y + h - 13), C("#5d4a55"))), [])
    t.put(world, x, z, turn, size, name="shelf")
    for u in np.linspace(-0.5, 0.5, cols * 2 + 1):
        shade.add(*turn_at(x, z, turn, u * wide * size, 2), 16 * size, 0.6)


# --- the cardboard box ---

def box_frame():
    """(u -1..1 across, v 0..1 along) -> x, z, and the numbers of the box."""
    cut = track.cut
    (x0, _, z0), (x1, _, z1) = cut.at(BOX[0]), cut.at(BOX[1])
    long = math.hypot(x1 - x0, z1 - z0)
    dx, dz = (x1 - x0) / long, (z1 - z0) / long

    def at(u, v, off=0.0):
        w = u * BOX_WIDE + off
        return x0 + dx * long * v - dz * w, z0 + dz * long * v + dx * w, long
    return at


def cardboard(world):
    """The box: a tunnel with arched holes, tape, open flaps, crayon pictures inside and light that falls through round holes."""
    at = box_frame()
    long = at(0, 0)[2]
    cut = track.cut
    s_mid = cut.on(sum(BOX) / 2)
    y0, y1 = cut.at(BOX[0])[1], cut.at(BOX[1])[1]
    top = y1 + BOX_HIGH
    P = lambda u, y, v, off=0.0: (*(q := at(u, v, off))[:1], y, q[1])  # noqa: E731
    parts, glow = [], []

    def plate(points, colors, look="paint", face=None):
        """A flat piece; face = a point on the side where it is seen from."""
        a, b, c = (np.array(points[i]) for i in (0, 1, 2))
        n = np.cross(b - a, c - a)
        faces = [tuple(range(len(points)))]
        if face is not None and np.dot(n, np.array(face) - a) < 0:
            faces = [faces[0][::-1]]
        (glow if look == "glow" else parts).append(raw(points, faces, colors if isinstance(colors, list) else [colors] * len(points), look, soft=False))
    inside, far_out = P(0, top - 6, 0.5), 400.0
    # the walls
    for u in (-1, 1):
        n = 8
        for k in range(n):
            a, b = k / n, (k + 1) / n
            low = -1.0
            tone = lambda v: mix(CARD, CARD_DARK, 0.25 + 0.12 * math.sin(v * 9))  # noqa: E731
            out = P(u * 9, 5, a)
            plate([P(u, low, a, u * 0.35), P(u, low, b, u * 0.35), P(u, top, b, u * 0.35), P(u, top, a, u * 0.35)], [tone(a) * 0.72, tone(b) * 0.72, mix(tone(b), CARD_LIGHT, 0.35), mix(tone(a), CARD_LIGHT, 0.35)], face=out)
            inner = lambda v, h: mix("#b98750", "#d9ab6c", 0.35 + 0.35 * math.cos((v - 0.5) * 6.0) + 0.25 * h)  # noqa: E731
            plate([P(u, low, a), P(u, low, b), P(u, top, b), P(u, top, a)], [inner(a, 0), inner(b, 0), inner(b, 0.6), inner(a, 0.6)], "glow", inside)
    n = 8
    for k in range(n):
        a, b = k / n, (k + 1) / n
        plate([P(-1, top, a), P(1, top, a), P(1, top, b), P(-1, top, b)], [mix("#a87842", "#c4935a", 0.5 + 0.5 * math.cos((v - 0.5) * 5)) for v in (a, a, b, b)], "glow", inside)
    up = P(0, far_out, 0.5)
    plate([P(-1, top + 0.3, 0, -0.35), P(1, top + 0.3, 0, 0.35), P(1, top + 0.3, 1, 0.35), P(-1, top + 0.3, 1, -0.35)], [CARD_LIGHT] * 4, face=up)
    plate([P(0, top + 0.36, 0, -1.6), P(0, top + 0.36, 0, 1.6), P(0, top + 0.36, 1, 1.6), P(0, top + 0.36, 1, -1.6)], "#f4e3bd", face=up)
    # the two ends with their holes
    for v, y, way in ((0.0, y0, -1), (1.0, y1, 1)):
        m = 12
        rim = [(HOLE, y - 1.0), (HOLE, y + 3.2)] + [(HOLE * math.cos(math.pi * k / m), y + 3.2 + 6.4 * math.sin(math.pi * k / m)) for k in range(1, m)] + [(-HOLE, y + 3.2), (-HOLE, y - 1.0)]
        w = BOX_WIDE + 0.35
        border = [(w, y - 1.0), (w, y + 3.2)] + [(w * max(-1, min(1, 1.6 * math.cos(math.pi * k / m))), y + 3.2 + (top + 0.3 - y - 3.2) * min(1, 1.6 * math.sin(math.pi * k / m))) for k in range(1, m)] + [(-w, y + 3.2), (-w, y - 1.0)]
        shell = way * 0.5 / long
        for i in range(len(rim) - 1):
            pts = [P(0, q[1], v + shell, q[0]) for q in (rim[i], border[i], border[i + 1], rim[i + 1])]
            plate(pts, [mix(CARD, CARD_LIGHT, 0.75 * smooth(y, top, q[1])) for q in (rim[i], border[i], border[i + 1], rim[i + 1])], face=P(0, 5, v + way))
            plate([P(0, q[1], v, q[0]) for q in (rim[i], border[i], border[i + 1], rim[i + 1])], [mix("#b98750", "#d9ab6c", 0.4)] * 4, "glow", inside)
            a, b = rim[i], rim[i + 1]  # the cut edge, light like torn paper
            plate([P(0, a[1], v + shell, a[0]), P(0, b[1], v + shell, b[0]), P(0, b[1], v, b[0]), P(0, a[1], v, a[0])], "#f6dcae", "glow", P(0, y + 4, v))
        # tape over the hole and the cut out doors, folded to the sides
        plate([P(0, top + 0.36, v + way * 0.55 / long, -1.6), P(0, top + 0.36, v + way * 0.55 / long, 1.6), P(0, top - 2.6, v + way * 0.56 / long, 1.6), P(0, top - 2.6, v + way * 0.56 / long, -1.6)], "#f4e3bd", face=P(0, 5, v + way))
        a, b = v + shell, v + way * 6.5 / long
        for flip in (1, -1):
            plate([P(0, top + 0.3, a, -w * 0.9), P(0, top + 0.3, a, w * 0.9), P(0, top + 4.6, b, w * 0.82), P(0, top + 4.6, b, -w * 0.82)][::flip], [mix(CARD, CARD_LIGHT, q if flip > 0 else 0.2) for q in (0.3, 0.3, 1.0, 1.0)])
        for side in (-1, 1):
            u0, y2 = side * (HOLE + 0.1), y
            for flip in (1, -1):
                pts = [P(0, y2, a, u0), P(0, y2, v + way * 4.6 / long, side * (HOLE + 4.4)), P(0, y2 + 5.2, v + way * 4.6 / long, side * (HOLE + 4.4)), P(0, y2 + 6.6, v + way * 2.5 / long, side * (HOLE + 2.2)), P(0, y2 + 3.4, a, u0)]
                if track.gap(pts[1][0], pts[1][2]) > 0.2:
                    plate(pts[::flip], [mix(CARD, CARD_LIGHT, 0.5 if flip > 0 else 0.15)] * 5)
    # flaps along the top, half open
    for u in (-1, 1):
        for k in range(2):
            a, b = 0.04 + k * 0.48, 0.48 + k * 0.48
            for flip in (1, -1):
                plate([P(u, top + 0.3, a, u * 0.35), P(u, top + 0.3, b, u * 0.35), P(u, top + 3.4, b, u * 5.0), P(u, top + 3.4, a, u * 5.0)][::flip], [mix(CARD, CARD_LIGHT, q) for q in (0.2, 0.2, 0.9, 0.9)])

    # crayons: lines on the walls. u = which wall, (v metres from the entrance, height over the road)
    def crayon(u, points, color, wide=0.34, closed=False, out=False):
        pts = [np.array(p, float) for p in points] + ([np.array(points[0], float)] if closed else [])
        verts, faces, colors = [], [], []
        off = u * 0.42 if out else -u * 0.06
        for a, b in zip(pts, pts[1:]):
            d = b - a
            e = np.array((-d[1], d[0])) / max(np.linalg.norm(d), 1e-6) * wide / 2
            d = d / max(np.linalg.norm(d), 1e-6) * wide * 0.3
            base = len(verts)
            for q in (a - d + e, a - d - e, b + d - e, b + d + e):
                verts.append(P(u, base_y(q[0]) + q[1], q[0] / long, off))
                colors.append(rgb(color))
            f = (base, base + 1, base + 2, base + 3)
            n = np.cross(np.subtract(verts[base + 1], verts[base]), np.subtract(verts[base + 2], verts[base]))
            target = np.subtract(P(u * 9, 5, 0.5) if out else inside, verts[base])
            faces.append(f if np.dot(n, target) > 0 else f[::-1])
        part = raw(verts, faces, colors, "paint" if out else "glow", soft=False)
        (parts if out else glow).append(part)
    base_y = lambda v: y0 + (y1 - y0) * v / long  # noqa: E731

    def round_(x, y, r, flat=1.0, n=16, a=0.0, b=TAU):
        return [(x + r * math.cos(q), y + r * flat * math.sin(q)) for q in np.linspace(a, b, n + 1)]

    def sun(u, x, y, r=1.6, **k):
        crayon(u, round_(x, y, r), "#ffd02e", 0.5, **k)
        crayon(u, round_(x, y, r * 0.5), "#ffd02e", 0.6, **k)
        for q in np.linspace(0, TAU, 9)[:-1]:
            crayon(u, [(x + r * 1.35 * math.cos(q), y + r * 1.35 * math.sin(q)), (x + r * 2.0 * math.cos(q), y + r * 2.0 * math.sin(q))], "#ff9f2e", 0.4, **k)

    def home(u, x, y, **k):
        crayon(u, [(x - 2.2, y), (x - 2.2, y + 3.2), (x + 2.2, y + 3.2), (x + 2.2, y)], "#e5483f", closed=True, **k)
        crayon(u, [(x - 2.8, y + 3.2), (x, y + 6.0), (x + 2.8, y + 3.2)], "#2f7fd6", 0.45, **k)
        crayon(u, [(x - 0.6, y), (x - 0.6, y + 1.8), (x + 0.6, y + 1.8), (x + 0.6, y)], "#8a4f2a", **k)

    def flower(u, x, y, c, **k):
        crayon(u, [(x, y), (x + 0.15, y + 1.5), (x, y + 2.8)], "#3f9a45", **k)
        for q in np.linspace(0, TAU, 6)[:-1]:
            crayon(u, round_(x + 0.95 * math.cos(q), y + 3.6 + 0.95 * math.sin(q), 0.5, n=7), c, 0.32, **k)
        crayon(u, round_(x, y + 3.6, 0.3, n=6), "#ffd02e", 0.5, **k)

    def pinguin(u, x, y, **k):
        crayon(u, round_(x, y + 2.4, 1.7, 1.35), "#2f3f7a", 0.42, **k)
        crayon(u, round_(x, y + 2.0, 1.05, 1.35, 12), "#ffffff", 0.36, **k)
        for q in (-1, 1):
            crayon(u, round_(x + q * 0.55, y + 3.6, 0.16, n=5), "#2f3f7a", 0.26, **k)
            crayon(u, [(x + q * 1.6, y + 2.8), (x + q * 2.6, y + 1.8)], "#2f3f7a", 0.4, **k)
            crayon(u, [(x + q * 0.4, y + 0.1), (x + q * 1.2, y - 0.1)], "#ff9327", 0.45, **k)
        crayon(u, [(x - 0.35, y + 3.1), (x + 0.35, y + 3.1), (x, y + 2.65)], "#ff9327", 0.3, True, **k)

    def swimmer(u, x, y, c, r=1.5, **k):
        crayon(u, round_(x, y, r, 0.6), c, 0.4, **k)
        crayon(u, [(x + r, y), (x + r * 1.7, y + r * 0.6), (x + r * 1.7, y - r * 0.6)], c, 0.4, True, **k)
        crayon(u, round_(x - r * 0.5, y + r * 0.15, 0.14, n=5), "#2f3f7a", 0.24, **k)

    def rainbow(u, x, y, **k):
        for i, c in enumerate(("#e5483f", "#ff9f2e", "#ffd83a", "#4fb052", "#3f86e0")):
            crayon(u, round_(x, y, 5.4 - i * 0.62, n=14, a=0, b=math.pi), c, 0.5, **k)
    ends = 1.5
    for u, first in ((-1, 0), (1, 1)):
        for k in range(3):
            v = ends + 5 + k * (long - 13) / 2
            [lambda: (home(u, v, 1.7), flower(u, v + 4.6, 1.6, "#f0609a")), lambda: (rainbow(u, v, 2.4), pinguin(u, v, 1.8)), lambda: (sun(u, v, 7.6), flower(u, v - 2.6, 1.6, "#a05be0"), flower(u, v + 2.4, 1.7, "#ff7a3a"))][(k + first) % 3]()
        for k in range(2):
            v = ends + 5 + (k + 0.5) * (long - 13) / 2
            [lambda: (swimmer(u, v, 3.2, "#ff7a2e"), swimmer(u, v + 1.6, 5.8, "#3f86e0", 1.1)), lambda: pinguin(u, v, 1.7)][(k + first) % 2]()
        # round holes: the bright room is seen through them
        for k in range(4):
            v, y, r = ends + 4.5 + k * (long - 12) / 3, 11.0 + 0.8 * math.sin(k * 2 + first), 1.25
            for grow, off, c in ((1.22, 0.05, "#f6dcae"), (1.0, 0.09, "#fffdf0")):
                pts = [P(u, base_y(v) + y + r * grow * math.sin(q), (v + r * grow * math.cos(q)) / long, -u * off) for q in np.linspace(0, TAU, 12, endpoint=False)]
                plate(pts, c, "glow", inside)
            pts = [P(u, base_y(v) + y + r * math.sin(q), (v + r * math.cos(q)) / long, u * 0.42) for q in np.linspace(0, TAU, 12, endpoint=False)]
            plate(pts, "#8a5f33", face=P(u * 9, 5, 0.5))
            # and the spot of light on the floor
            sv = BOX[0] + (v + 2) / long * (BOX[1] - BOX[0])
            su = u * (2.2 + 0.6 * math.sin(k))
            world.floor([cut.at(sv + 1.9 * math.cos(q), su + 1.05 * math.sin(q), 0.05) for q in np.linspace(0, TAU, 14, endpoint=False)], [tuple(range(14))], ["#f4e9c4"] * 14)
        # pictures outside
        k = {"out": True}
        sun(u, long * 0.17, 9.6, 1.5, **k), home(u, long * 0.40, 3.0, **k), pinguin(u, long * 0.62, 3.0, **k), rainbow(u, long * 0.84, 4.2, **k)
    for p in parts + glow:
        p.name = "allowedbox"
    world.add([p for p in parts], s_mid, "cardboard")
    world.add(glow, s_mid, "cardboard")
    for k in range(9):
        for u in (-1.15, 1.15):
            x, z, _ = at(u, k / 8)
            shade.add(x, z, 5.0, 0.6)


# --- all together ---

def asphalt(s, u, h):
    v = abs(u / h)
    c = mix("#868b99", "#767b8b", 0.3 + 0.7 * smooth(0.65, 1.0, v))
    c = mix(c, "#9a9fab", 0.35 * smooth(0.35, 1.0, math.sin(u * 1.9 + 1.2 * math.sin(s * 0.06))))
    for r in track.ramps:
        t = 1 - ((r - s) % track.n) / track.ramp[0]
        if -0.05 <= t <= 1:
            c = mix("#e9b877", "#ffc56a", t)
    return c


def card_road(s, u, h):
    """The shortcut: cardboard strips."""
    c = mix("#e6bd82", "#d3a263", 0.5 + 0.5 * math.sin(round(s / 6.0) * 2.4))
    return mix(c, "#b98750", 0.45 * smooth(BOX[0] - 2, BOX[0] + 3, s) * (1 - smooth(BOX[1] - 3, BOX[1] + 2, s)))


def stripes(k, side):
    """Eight blocks red and white, eight blue and white, four yellow and orange."""
    q = (k + (7 if side > 0 else 0)) % 20
    pair = ("#ee5a52", "#4b8fe0", "#ffc93f")[0 if q < 8 else 1 if q < 16 else 2]
    return pair if q % 2 == 0 else "#ffffff" if q < 16 else "#ffa53d"


def main():
    reset()
    world = World(track, pieces=9, floors=4)
    seats = []
    cut = track.cut
    road(world, asphalt, [("edge", 0.75, 0.3, "#f2f3f6", 0, 0), ("mid", 0.0, 0.42, "#ffffff", 4.0, 5.0)], shoulder="#6d7281", columns=6, sides=(RED, YELLOW, BLUE), checks=("#ffffff", "#3f4356"), arrows="#ff7f6a", lip="#fff3d6",
         cut_colour=room.melting(cut, card_road, asphalt), cut_marks=[])
    room.arrows(world, cut, (44, 50, 62, 78, 94, 106), "#ff7a4a")
    room.edges(world, cut, cut.split_ + 1, cut.join_ - 1, "#fff3d6")
    block_barrier(world, stripes, long=3.2, high=0.95, thick=0.9, gap=0.05, bevel=0.12, light=0.28)
    cardboard(world)
    room.gate(world, cut, 48.5, (RED, YELLOW, BLUE), beam=GREEN)
    room.cushions(world)
    way = railway(world)
    # houses along the road, all looking at it
    clear = [(*eight(k / 40)[::2], 5.0) for k in range(40)] + [(x, z, r) for x, z, r, _ in PONDS]
    x, _, z = track.at(TRAIN_AT)
    clear += [(x, z + k * 5, 7.0) for k in range(-5, 6)]
    clear += [(*box_frame()(u, v)[:2], 7.0) for u in (-1, 0, 1) for v in (-0.1, 0.1, 0.3, 0.5, 0.7, 0.9, 1.1)]
    clear += [(*track.beside(64, 1, 7), 5), (*track.beside(480, 1, 7), 5)]
    # fans
    for s, side, wide in ((24, 1, 6), (48, -1, 5), (822, 1, 6), (330, -1, 5), (520, 1, 5), (672, -1, 5)):
        x, z = track.beside(s, side, 4.5)
        room.steps_with_fans(world, s, side, 3.4, seats, wide, True)
        clear.append((x, z, 7.5))
    # things that are seen from far
    for f, args, r in ((room.ball, (*track.beside(94, 1, 12), 6.0), 7), (room.rings, (*track.beside(372, 1, 13), 1.5), 5), (room.rings, (*track.beside(216, -1, 15), 1.4), 5),
                       (room.plush_penguin, (*track.beside(560, 1, 14), track.yaw(560, 1), 1.6), 6), (room.plush_penguin, (*track.beside(130, -1, 13), track.yaw(130, -1), 1.3), 5),
                       (pile, (*track.beside(150, -1, 7), 0.4, 1.2, 2), 5), (pile, (12, 48, 0.3, 1.2, 1), 5), (pile, (2, -40, 0.8, 1.1, 4), 5), (pile, (*track.beside(465, 1, 8), 0.4, 1.2, 3), 5),
                       (pile, (*track.beside(620, -1, 9), 0.4, 1.3, 0), 5), (pile, (*track.beside(700, 1, 9), 1.2, 1.2, 5), 5)):
        at = args[:2]
        if track.gap(*at) > r * 0.6:
            f(world, *args)
            clear.append((*at, r))
        else:
            print("model   no room for", f.__name__, at)
    room.castle(world, -70, 62, 0.9, 1.0, 0)
    clear += [(-70, 62, 14)]
    tops = (RED, BLUE, RED, ORANGE, GREEN, RED, BLUE)

    def free(x, z, r):
        return track.gap(x, z) > r and all(math.hypot(x - a, z - b) > q + r * 0.7 for a, b, q in clear) and math.hypot(x - MIDDLE[0], z - MIDDLE[1]) < RUG - 4
    k = 0
    for s in list(range(16, 845, 23)):
        for side in ((1, -1) if (s // 23) % 2 else (-1, 1)):
            for out in (7.0, 9.0, 12.0):
                x, z = track.beside(s, side, out)
                size = (1.15, 1.35, 1.0)[k % 3]
                if free(x, z, 5.2 * size):
                    house(world, x, z, track.yaw(s, side), size, tops[k % 7], (CREAM, "#fff1cf", "#f3d6a8")[k % 3], (0, 0, 1, 0, 2)[k % 5])
                    clear.append((x, z, 5.0 * size))
                    k += 1
                    break
            else:
                continue
            break
    print("model   houses:", k)
    for i, (x, z, r) in enumerate(places(world, 92, 3.4, 20.0, (0.95, 1.5), 9, clear=[(a, b, q + 1) for a, b, q in clear], apart=1.9)):
        if math.hypot(x - MIDDLE[0], z - MIDDLE[1]) < RUG - 7 and street(x, z) > 1.15 and track.gap(x, z) > 2.9 * r:
            tree(world, x, z, r, 1 if i % 4 == 0 else 0)
            clear.append((x, z, 2.5 * r))
    for s, side in ((36, 1), (210, 1), (350, -1), (540, -1), (770, 1), (690, 1)):
        x, z = track.beside(s, side, 2.4)
        if track.gap(x, z) > 1.8:
            lantern(world, x, z, track.yaw(s, side))
    for s, side in ((62, -1), (250, 1), (452, -1), (560, -1), (640, 1), (740, 1)):
        for j in range(3):
            x, z = track.beside(s + j * 4, side, 2.6 + 0.5 * (j % 2))
            if track.gap(x, z) > 1.8 and all(math.hypot(x - a, z - b) > q + 1 for a, b, q in clear):
                cone(world, x, z, 0.9)
    for s, side in ((72, 1), (290, 1), (492, 1), (600, -1), (756, -1), (790, 1), (395, 1), (182, -1)):
        pts = [track.beside(s + j * 3.4, side, 2.6) for j in range(6)]
        if all(track.gap(*p) > 1.6 and all(math.hypot(p[0] - a, p[1] - b) > q * 0.6 + 1 for a, b, q in clear) for p in pts):
            railing(world, pts)
    # big things on the floor round the rug
    for x, z, size, c in ((-150, 120, 9, RED), (-138, 134, 7, YELLOW), (128, 128, 9, GREEN), (150, 118, 7, YELLOW), (160, -110, 8, BLUE), (-160, -96, 8, PINK), (-150, 60, 6, ORANGE), (152, 30, 7, RED)):
        t = Toy()
        t.block((size,) * 3, (0, 0, 0), c, bevel=0.5)
        t.put(world, x, z, x * 0.1, name="block", r=size * 0.8)
    cubby(world, -42, -190, 0.0, 5, 3, 1.05)
    cubby(world, -178, 40, math.pi / 2, 4, 3, 1.0)
    room.bookcase(world, 120, -178, -0.35)
    room.drawers(world, 60, 172, math.pi, 1.2)
    rug(world)
    world.horizon(room.walls(("#e2f1d8", "#b9ddbb", "#93c19f"), 150))
    for i, parts in enumerate((room.engine(), room.wagon(GREEN, "#3f8f4f"), room.wagon(ORANGE, "#c9703a"), room.wagon(BLUE, "#3f78c0"))):
        world.placed("DriveTrain%d" % i, parts, (way[0][0], way[0][1], way[0][2] - i * 7))
    # the last lap
    room.late_balloons(world, "LateBalloons0", *track.beside(64, 1, 7), 1.1)
    room.late_balloons(world, "LateBalloons1", *track.beside(480, 1, 7), 1.1, (PINK, BLUE, YELLOW, RED, GREEN))
    x, y, z = track.at(300)
    room.late_lamps(world, "LateLamps", track, 588)
    room.late_top(world, "LateTop", -18, 8, 1.7)
    x, y, z = track.at(740)
    room.late_sky(world, "LateSky", x - 20, 27, z + 6, track.yaw(705) + math.pi, 1.25)
    room.weld(world)
    world.save({"seats": seats, "fans": 0.10, "fan_size": 1.35,
                "sky": {"top": "#b9ddbb", "horizon": "#e2f1d8", "ground": "#d9b080"},
                "sun": {"color": "#ffefcf", "energy": 0.68, "yaw": 1.9, "pitch": -0.85}, "ambient": {"color": "#eef0e6", "energy": 0.78},
                "paths": {"Train": {"points": way, "speed": 10.0, "gap": 7.3}},
                "dust": "#e4e0d2", "road": "carpet"})
    print("model   seats: %d" % len(seats))


if __name__ == "__main__":
    main()
