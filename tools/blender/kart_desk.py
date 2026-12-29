"""The desk in the evening for the kart race (docs/references/kart_tracks_room.jpg, right): assets/models/kart/world_desk.glb and .json. The toy road is an eight on a
huge wooden desk under a warm lamp; it crosses itself over a ruler on towers of building blocks, the shortcut runs over the keys of a red toy piano. The room lies far below.
The toys come from kart_room.py, the shared kit and the names of the nodes: kart_road.py. Usage: tools/blender/build.sh kart_desk.py"""
import math
import os
import random
import sys

import numpy as np
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kart_room as room  # noqa: E402
from kart_road import C, M, TAU, Track, World, blob, block_barrier, box, land, log, mix, move, paint, places, raw, reset, rgb, ring, road, smooth, tube, turn_at, turned  # noqa: E402
from kart_room import BLUE, GREEN, ORANGE, PINK, RED, TOYS, YELLOW, Toy, shade  # noqa: E402

track = room.track = Track("desk")
room.BED = (9e5,) * 4                                # no bed here
DESK = (-186.0, 178.0, -118.0, 112.0)                # the top of the desk: x from, to, z from, to
DEEP = -96.0                                         # the floor of the room
WEST, EAST, NORTH, SOUTH, TALL = -330.0, 320.0, -190.0, 300.0, 170.0
RULER = (337.0, 401.0)                               # the ruler carries these metres of the road
PIANO = (42.0, 86.0)                                 # the piano lies under these metres of the shortcut
LAMP, LIGHT = (84.0, -14.0), (62.0, 2.0)             # the foot of the lamp and the middle of its light


def glow_at(x, z):
    """How much light of the lamp falls there."""
    return 1 - smooth(20.0, 175.0, math.hypot(x - LIGHT[0], z - LIGHT[1]))


# --- the desk ---

def desk(world):
    x0, x1, z0, z1 = DESK
    plank = 23.0
    lines = [[(p, z) for p in np.linspace(x0 + 1, x1 - 1, 18)] for z in np.arange(z0 + plank, z1 - 3, plank)]
    lines += [[(p, z + 0.7) for p, z in line] for line in lines]
    rug = [(x, z) for x, z in SHEET]

    def colour(x, z, gap, y, n, mx, mz):
        k = int((mz - z0) // plank)
        c = mix("#e0b07a", "#cf9a64", 0.5 + 0.5 * math.sin(k * 2.7 + 1))
        c = mix(c, "#ba8350", 0.42 * smooth(0.1, 1.0, math.sin(z * 0.9 + 2.2 * math.sin(x * 0.028 + k * 2) + k)))
        if 0 <= (mz - z0) - k * plank < 0.7 and k:
            c = rgb("#8a5532")
        if room._in(mx, mz, rug):
            c = rgb("#fff1d8")
        dark = 0.5 * (1 - smooth(0.2, 2.8, gap)) + 0.85 * shade.at(x, z)
        light = glow_at(x, z)
        c = c * np.array(mix((0.72, 0.66, 0.80), (1.12, 1.06, 0.94), light))
        return mix(c, "#4a2f4a", 0.55 * dark)
    land(world, lambda x, z, g, lv: 0.0, colour, DESK, [rug], cuts=lines, sharp=True, spacing=lambda x, z, g: min(24.0, max(4.5, 3.2 + 0.5 * g)))
    # the round edge and what is below it
    front = lambda p, n, c: c * (0.62 + 0.38 * smooth(-0.8, 0.8, n.z))  # noqa: E731
    for a, b in (((x0, z0), (x1, z0)), ((x1, z0), (x1, z1)), ((x1, z1), (x0, z1)), ((x0, z1), (x0, z0))):
        m = 6
        for k in range(m):
            p, q = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in (k / m, (k + 1) / m)]
            world.add(paint(tube("edge", [(p[0], -p[1], -2.4), (q[0], -q[1], -2.4)], 2.45, M(C("#b97843")), around=8, steps=1), tint=front), track.near((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)[0], "edge")


SHEET = ring([(-122, 92), (-62, 92), (-62, 104), (-122, 104)], 12.0)


def far_room():
    """The dark blue room round the desk: floor, walls, a window with the night, shelves and the chair. All of it shines a little by itself."""
    parts = []

    def quad(pts, colors):
        parts.append(raw(pts, [(0, 1, 2, 3)], colors if isinstance(colors, list) else [colors] * 4, "glowfar", soft=False))
    wall = lambda y: mix("#4d5f96", "#7c86b8", smooth(DEEP, 90, y))  # noqa: E731

    def side(a, b):
        verts, colors, faces = [], [], []
        n, m = 12, 7
        for i in range(n + 1):
            for j in range(m + 1):
                x, z = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n
                y = DEEP + (TALL - DEEP) * j / m
                verts.append((x, y, z))
                near = 1 - smooth(60, 330, math.hypot(x - 110, z + 60) + 0.8 * abs(y - 25))  # the lamp shines on the wall
                corner = 0.35 * (1 - smooth(0, 0.15, min(i / n, 1 - i / n)))
                colors.append(mix(mix(wall(y), "#ffd9a0", 0.72 * near), "#39457c", corner))
        for i in range(n):
            for j in range(m):
                k = i * (m + 1) + j
                faces.append((k, k + m + 1, k + m + 2, k + 1))
        parts.append(raw(verts, faces, colors, "glowfar"))
    corners = [(WEST, NORTH), (EAST, NORTH), (EAST, SOUTH), (WEST, SOUTH)]
    for a, b in zip(corners, corners[1:] + corners[:1]):
        side(a, b)
    n = 8
    for i in range(n):  # the floor far below
        z, z2 = NORTH + (SOUTH - NORTH) * i / n, NORTH + (SOUTH - NORTH) * (i + 1) / n
        c = mix("#6b4a52", "#7a5558", (i * 0.37) % 1)
        quad([(WEST, DEEP, z), (EAST, DEEP, z), (EAST, DEEP, z2), (WEST, DEEP, z2)], c)
    quad([(WEST, TALL, NORTH), (EAST, TALL, NORTH), (EAST, TALL, SOUTH), (WEST, TALL, SOUTH)], ["#8d92bd", "#c9b9b0", "#8d92bd", "#7a82b2"])
    rnd = random.Random(5)

    def rect(which, u0, y0, u1, y1, low, high=None, off=1.0):
        out = []
        for u, y in ((u0, y0), (u1, y0), (u1, y1), (u0, y1)):
            out.append({"n": (u, y, NORTH + off), "e": (EAST - off, y, u), "s": (u, y, SOUTH - off), "w": (WEST + off, y, u)}[which])
        quad(out, [low, low] + [low if high is None else high] * 2)

    def disc(which, u, y, r, c, off, n=14, inner=1.0):
        pts = []
        for k in range(n):
            q = r * (1.0 if k % 2 == 0 else inner)
            a = TAU * k / n + math.pi / 2
            p, h = u + q * math.cos(a), y + q * math.sin(a)
            pts.append({"n": (p, h, NORTH + off), "e": (EAST - off, h, p), "s": (p, h, SOUTH - off), "w": (WEST + off, h, p)}[which])
        parts.append(raw([tuple(np.mean(pts, 0))] + pts, [(0, k + 1, (k + 1) % n + 1) for k in range(n)], [c] * (n + 1), "glowfar", soft=False))
    # windows with the moon: left behind the desk and in the west
    for which, u0, u1, y0, y1 in (("n", -190, -60, 28, 142), ("w", -60, 60, 24, 140)):
        rect(which, u0 - 6, y0 - 6, u1 + 6, y1 + 6, "#e9e6f0", "#cfd2e8", 1.4)
        rect(which, u0, y0, u1, y1, "#7f7fc4", "#27326f", 1.8)
        for k in range(16):
            disc(which, rnd.uniform(u0 + 6, u1 - 6), rnd.uniform(y0 + 24, y1 - 5), rnd.uniform(1.0, 2.0), "#fff6cf", 2.2, 10, 0.45)
        m = u0 + (u1 - u0) * 0.72
        disc(which, m, y1 - 30, 13, "#fff1b8", 2.3, 20)
        disc(which, m - 6, y1 - 27, 10.5, "#333e7d", 2.5, 18)
        for q in range(5):  # hills outside
            disc(which, u0 + 14 + q * (u1 - u0 - 28) / 4, y0 + 2, 13.5, mix("#3d4a86", "#4b5a96", q % 2), 2.6 + q * 0.05, 16)
        rect(which, u0 - 6, y0 - 14, u1 + 6, y0, "#d9d6e6", "#f2eef6", 5.0)
        rect(which, (u0 + u1) / 2 - 2, y0, (u0 + u1) / 2 + 2, y1, "#e9e6f0", None, 4.0)
        rect(which, u0, (y0 + y1) / 2 + 8, u1, (y0 + y1) / 2 + 12, "#e9e6f0", None, 4.0)
        for u, w in ((u0 - 24, 34), (u1 - 10, 34)):  # curtains
            for k in range(6):
                rect(which, u + k * w / 6, y0 - 24, u + (k + 1) * w / 6, y1 + 16, *(("#b8604f", "#d07a5c") if k % 2 else ("#a5524a", "#bd6a54")), 6.0)
    # children's pictures
    for which, u, y, w, h, c in (("n", 20, 74, 54, 44, "#fff6e2"), ("n", 96, 62, 46, 56, "#f3fbf2"), ("n", 176, 78, 60, 44, "#fff2ea"), ("e", -60, 60, 60, 46, "#fff6e2"), ("e", 40, 70, 48, 56, "#eef6ff"), ("s", -120, 60, 70, 50, "#fff6e2"), ("s", 60, 64, 54, 64, "#eefaf2"), ("w", -150, 60, 50, 60, "#fff6e2")):
        rect(which, u, y, u + w, y + h, mix(c, "#c9a58a", 0.25), mix(c, "#e9c79a", 0.12), 1.6)
        k = int(abs(u)) % 3
        cx, cy = u + w / 2, y + h / 2
        if k == 0:  # sun and house
            disc(which, u + w * 0.24, y + h * 0.74, 7, "#ffc83a", 2.0, 18, 0.62)
            rect(which, cx, y + 6, cx + 16, y + 18, "#e8615a", None, 2.0)
            disc(which, cx + 8, y + 22, 12, "#4b8fd8", 2.2, 3)
        elif k == 1:  # a fish
            for q in range(1):
                disc(which, cx - 3, cy, 12, "#ff9a3d", 2.0, 14)
                disc(which, cx + 13, cy, 8, "#ff9a3d", 2.1, 3)
                disc(which, cx - 8, cy + 3, 1.8, "#3a3f58", 2.3, 8)
        else:  # a rainbow
            for q, col in enumerate(("#ee6158", "#ffcf4f", "#63bf62", "#4b9be6", mix(c, "#c9a58a", 0.2))):
                disc(which, cx, y + 10, 20 - q * 3.6, col, 2.0 + q * 0.12, 20)
            rect(which, u, y, u + w, y + 10, mix(c, "#c9a58a", 0.25), None, 2.9)
        for q in (-1, 1):
            rect(which, cx + q * (w / 2 - 3) - 4, y + h - 3, cx + q * (w / 2 - 3) + 4, y + h + 2, "#ffe08a", None, 2.2)
    for which, long in (("s", 11), ("w", 9), ("n", 11)):  # little flags on a string
        for k in range(long * 2):
            a, b = {"s": (WEST, EAST), "w": (NORTH, SOUTH), "n": (WEST, EAST)}[which]
            u = a + (b - a) * (k + 0.5) / long / 2
            y = 158 - 20 * abs(math.sin((k + 0.5) / long / 2 * math.pi * 3)) ** 0.8
            disc(which, u, y, 9, mix(TOYS[(k * 5) % 6], "#6a5a9a", 0.18), 3.0, 3)
            parts[-1].data.transform(Matrix.Translation((0, 0, 2 * y)) @ Matrix.Scale(-1, 4, (0, 0, 1)))
    # a wardrobe in the corner that one sees from the ruler
    own = []
    for size, at, c in (((120, 40, 226), (0, 0, 113), "#8f6a86"), ((126, 46, 8), (0, 0, 228), "#a57e98"), ((54, 2, 200), (-28.5, -21, 112), "#a8809c"), ((54, 2, 200), (28.5, -21, 112), "#a8809c"),
                        ((42, 1, 84), (-28.5, -22.4, 160), "#bd97ac"), ((42, 1, 84), (28.5, -22.4, 160), "#bd97ac"), ((40, 30, 30), (-24, 0, 247), "#d98a4c"), ((26, 26, 22), (26, 0, 243), "#4f8fc8")):
        own.append(paint(box(size, at, C(c)), "glowfar", lambda p, n, q: q * (0.72 + 0.2 * -n.y + 0.12 * n.z)))
    for q in (-1, 1):
        own.append(paint(blob("knob", (3.2, 3.2, 3.2), (q * 6, -23.5, 118), M(C("#ffd06a")), around=8, rings=5), "glowfar"))
    parts.extend(move(own, -250, 232, 0.86 * math.pi, 1, DEEP))
    # shelves that stand on the floor of the room, books in them
    for x, z, w, face in ((262, -166, 100, 0.0), (-286, -150, 74, 0.4), (292, 140, 90, -math.pi / 2), (-20, 276, 130, math.pi)):
        own = []
        high, deep = 200, 26
        put_ = lambda s, at, c: own.append(paint(box(s, at, C(c)), "glowfar", lambda p, n, q: q * (0.50 + 0.28 * smooth(-1, 1, n.z) + 0.24 * smooth(0, 200, p.z)) * np.array((1.0, 0.93, 1.0))))  # noqa: E731
        put_((w, 1.0, high), (0, deep / 2, high / 2), "#6e4a3a")
        for q in (-1, 1):
            put_((3.4, deep, high), (q * w / 2, 0, high / 2), "#a9714a")
        for r in range(6):
            y = 4 + r * 38
            put_((w, deep, 3), (0, 0, y), "#b9805a")
            u = -w / 2 + 5
            while u < w / 2 - 9 and r < 5 and r > 1:
                t = rnd.uniform(4.5, 8)
                if rnd.random() > 0.2:
                    tall = rnd.uniform(20, 31)
                    put_((t * 0.92, 15, tall), (u + t / 2, -3, y + 1.5 + tall / 2), rnd.choice((RED, BLUE, GREEN, YELLOW, "#8f77d6", "#e8a06a", "#5fb8b8")))
                u += t
        move(own, x, z, face, 1, DEEP)
        parts.extend(own)
    # the chair: only its back looks over the edge
    own = []
    for q in (-1, 1):
        own.append(paint(tube("post", [(q * 34, 0, -20), (q * 36, 7, 42)], 3.2, M(C("#b9783f")), around=8, steps=1), "glowfar", lambda p, n, c: c * (0.62 + 0.38 * smooth(-1, 1, -n.y + n.z * 0.6))))
    for h, k in ((38, 1.0), (16, 0.7)):
        line = [(36 * t, 6 * h / 42 + 6 * (1 - t * t), h + 4 * (1 - t * t)) for t in np.linspace(-1, 1, 9)]
        own.append(paint(tube("back", line, [7.5 * k + 1.4 * (1 - t * t) for t in np.linspace(-1, 1, 9)], M(C("#cf8f52")), around=8, steps=1, wide=0.24), "glowfar", lambda p, n, c: c * (0.66 + 0.36 * smooth(-1, 1, -n.y + n.z * 0.6))))
    own.append(paint(box((84, 70, 6), (0, -34, -42), C("#c98a50")), "glowfar", lambda p, n, c: c * (0.6 + 0.3 * n.z)))
    move(own, -40, 158, 0.12, 1.15, 0)
    parts.extend(own)
    for p in parts:
        p.name = "wall"
    return parts


# --- the ruler and the piano ---

def ruler(world):
    """The bridge: a wooden ruler with marks, a raised edge on both sides, on towers of blocks."""
    s0, s1 = RULER

    def body(s):
        h = track.half(s) + 1.1
        return [(-h, -0.75), (-h, 0.95), (-h + 1.14, 0.95), (-h + 1.14, -0.1), (h - 1.14, -0.1), (h - 1.14, 0.95), (h, 0.95), (h, -0.75)]
    tones = ("#d9a157", "#ffdc98", "#e8b368", "#e8b368", "#e8b368", "#ffdc98", "#d9a157", "#b98549")
    room.sweep(world, track, s0, s1, body, lambda k, j: tones[j], step=6.0, name="allowedruler")
    for k in range(int((s1 - s0) / 1.6)):  # the marks: long, short, short, short, short, middle ...
        s = s0 + 0.9 + k * 1.6
        long = 3.4 if k % 10 == 0 else 2.4 if k % 5 == 0 else 1.4
        for side in (-1, 1):
            h = track.half(s) - 0.15
            world.floor([track.at(s + a, side * u, 0.035) for a, u in ((-0.13, h), (0.13, h), (0.13, h - long), (-0.13, h - long))], [(0, 1, 2, 3)], ["#7a4a28"] * 4)
    world.floor([track.at(s + a, u, 0.03) for s, e in ((s0, 1), (s1, -1)) for a, u in ((0, -7), (0, 7), (e * 0.7, 7), (e * 0.7, -7))], [(0, 1, 2, 3), (4, 5, 6, 7)], ["#b9c1cf"] * 8)
    for s, n in ((s0 + 9, 0), (s1 - 9, 3)):
        x, y, z = track.at(s)
        t = Toy()
        each = (y - 0.72) / 3
        for r in range(3):
            for k in range(4):
                t.block((3.5, 3.6, each), ((k - 1.5) * 3.6, 0, r * each), TOYS[(n + k * 2 + r * 3) % 6], bevel=0.16)
        for p in t.near + t.far:
            p.name = "allowedtower"
        t.put(world, x, z, track.yaw(s), 1, 0.0, s, "tower")
        for k in (-5, 0, 5):
            shade.add(*turn_at(x, z, track.yaw(s), k, 0), 4.5, 0.7)
    for k in range(9):  # the shadow of the ruler
        x, _, z = track.at(s0 + 6 + k * 6.5)
        shade.add(x, z, 9.0, 0.45)


def piano(world):
    """A red toy piano; the shortcut is its keyboard."""
    cut = track.cut
    a, b = PIANO
    low = lambda s: -cut.at(s)[1] - 0.02  # noqa: E731
    h = cut.half_[60]
    red, light, dark = "#e5483f", "#ff7a68", "#b8322f"
    # in front a low lip, behind the high part with the buttons (on the right of the road)
    lip = lambda s: [(-h - 0.06, 0.9), (-h - 0.35, 1.05), (-h - 1.3, 0.95), (-h - 1.5, 0.6), (-h - 1.5, low(s)), (-h + 0.02, low(s)), (-h + 0.02, -0.05), (-h - 0.06, 0.0)]  # noqa: E731
    back = lambda s: [(h + 0.06, 0.0), (h + 0.06, 1.15), (h + 0.4, 1.4), (h + 7.2, 2.9), (h + 7.9, 2.7), (h + 8.1, 2.2), (h + 8.1, low(s)), (h - 0.02, low(s)), (h - 0.02, -0.05)]  # noqa: E731
    room.sweep(world, cut, a, b, lip, lambda k, j: (light, red, red, red, dark, dark, red, light)[j], step=3.0, name="allowedpiano")
    room.sweep(world, cut, a, b, back, lambda k, j: (red, light, red, light, red, red, dark, dark, red)[j], step=3.0, name="allowedpiano")
    # the ends
    parts = []
    for s, out in ((a, -1), (b, 1)):
        q = [cut.at(s, u, y) for u, y in ((-h - 1.5, low(s)), (h + 8.1, low(s)), (h + 8.1, -0.05), (-h - 1.5, -0.05))]
        n = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))
        x, z = cut.way(s)
        face = (0, 1, 2, 3) if (n[0] * x + n[2] * z) * out > 0 else (3, 2, 1, 0)
        parts.append(raw(q, [face], [rgb(dark), rgb(dark), rgb(red), rgb(red)], soft=False))
    # the keys: white ones, and black ones that reach from the back over the half of the road
    white = 2.75
    n = int((b - a) / white)
    white = (b - a) / n
    for k in range(n):
        s = a + k * white
        for s_a, s_b, u0, u1, up, c in [(s, s + white, -h, h, 0.02, "#f8f6ee"), (s - 0.10, s + 0.10, -h, h, 0.035, "#8c8a98")] + ([(s - 0.62, s + 0.62, -0.2, h, 0.05, "#2f3044"), (s - 0.42, s + 0.42, 0.1, h, 0.065, "#4d4f6b")] if k and k % 7 not in (0, 3) else []):
            world.floor([cut.at(q, u, up) for q in (s_a, s_b) for u in (u0, (u0 + u1) / 2, u1)], [(0, 1, 4, 3), (1, 2, 5, 4)], [c] * 6)
    # coloured buttons and a big blue one
    slope = lambda u: 1.4 + 1.5 * (u - h - 0.4) / 6.8  # noqa: E731
    colors = (YELLOW, GREEN, "#5fc3e8", PINK, ORANGE, "#a57be0")
    k = 0
    for s in np.arange(a + 3.5, b - 9, 4.2):
        for u in (h + 2.4, h + 5.2):
            x, y, z = cut.at(s + (1.4 if u > h + 4 else 0), u, slope(u))
            parts += move([paint(turned([(0.95, -0.2), (0.95, 0.35), (0.7, 0.6), (0.02, 0.66)], C(colors[k % 6]), 10))], x, z, y=y)
            k += 1
    x, y, z = cut.at(b - 5.0, h + 3.9, slope(h + 3.9))
    parts += move([paint(turned([(2.4, -0.4), (2.4, 0.5), (1.9, 1.0), (0.02, 1.15)], C("#3f8fe0"), 14)), paint(turned([(2.75, -0.4), (2.75, 0.2), (2.4, 0.22)], C("#ffd86a"), 14))], x, z, y=y)
    for p in parts:
        p.name = "allowedpiano"
    world.add(parts, cut.on((a + b) / 2), "piano")
    for s in np.arange(a, b + 1, 5.0):
        for u in (-4, 4, 11):
            shade.add(*cut.at(s, u)[::2], 6.0, 0.6)


def note(size, at, color, two=False):
    """A shining music note; at in Blender axes, the foot of its head."""
    parts = []
    x, y, z = at
    heads = (0.0, 1.9) if two else (0.0,)
    for q in heads:
        parts.append(paint(blob("note", (0.72 * size, 0.3 * size, 0.55 * size), (x + q * size, y, z + 0.5 * size), M(C(color)), rot=(0, -0.4, 0), around=10, rings=6), "glow", lambda p, n, c: mix(c, "#ffffff", 0.35 * smooth(0, 1, n.z))))
        parts.append(paint(box((0.24 * size, 0.24 * size, 3.0 * size), (x + (q + 0.58) * size, y, z + 2.0 * size), C(color)), "glow"))
    if two:
        parts.append(paint(box((2.14 * size, 0.26 * size, 0.6 * size), (x + 1.53 * size, y, z + 3.4 * size), C(color)), "glow"))
    else:
        parts.append(paint(tube("flag", [(x + 0.6 * size, y, z + 3.4 * size), (x + 1.2 * size, y, z + 2.8 * size), (x + 1.35 * size, y, z + 2.0 * size)], [0.28 * size, 0.2 * size, 0.05 * size], M(C(color)), around=5, steps=2), "glow"))
    return parts


# --- what lies on the desk ---

def lamp(world):
    """The desk lamp with its arms; it hangs over the road and lights the desk."""
    x, z = LAMP
    blue, bright = "#4f7fae", "#6f9fcb"
    t = Toy()
    t.add([paint(turned([(13, 0), (13, 1.4), (11.6, 2.8), (3.2, 3.6), (2.6, 5.6), (0.02, 5.8)], C(blue), 22))])
    t.add(paint(blob("button", (1.6, 1.6, 0.8), (-7.5, -5, 3.3), M(C(RED)), around=10, rings=5)))
    lx, lz = LIGHT[0] - x, -(LIGHT[1] - z)
    elbow, head = (20.0, 9.0, 41.0), (lx + 3, lz, 62.0)
    for off in (-1.2, 1.2):
        t.add([paint(tube("arm", [(off, 0, 5), (elbow[0] + off, elbow[1], elbow[2])], 0.7, M(C(bright)), around=6, steps=1)),
               paint(tube("arm", [(elbow[0] + off, elbow[1], elbow[2]), (head[0] + off, head[1], head[2] + 3)], 0.7, M(C(bright)), around=6, steps=1))])
    t.add([paint(blob("joint", (2.6, 2.6, 2.6), elbow, M(C(blue)), around=10, rings=6)), paint(blob("joint", (2.2, 2.2, 2.2), (0, 0, 6), M(C(blue)), around=10, rings=6))])
    shade_ = [paint(turned([(15.5, -9), (14.2, -4), (9.0, 4), (5.0, 7.5), (4.4, 12), (2.4, 13.6), (0.02, 14)], C(blue), 20))]
    inner = [paint(turned([(0.02, 5.5), (8.4, 3.4), (13.6, -4.2), (15.4, -9)], C("#fff0c0"), 20), "glow", lambda p, n, c: mix("#fff8dd", "#ffd078", smooth(2, 14, math.hypot(p.x, p.y))))]
    bulb = [paint(blob("bulb", (5.0, 5.0, 5.6), (0, 0, -2.0), M(C("#fffbe6")), around=14, rings=8), "glow")]
    for p in inner + bulb:
        if p in inner:
            p.data.flip_normals() if p.data.polygons[len(p.data.polygons) // 2].normal.z > 0 else None
    for p in shade_ + inner + bulb:
        move([p], head[0], -head[1], 0, 1, head[2])
    t.add(shade_)
    t.near += inner + bulb
    for p in t.near + t.far:
        p.name = "allowedlamp"
    t.put(world, x, z, 0, 1, 0, track.near(x, z)[0], "lamp")
    shade.add(x, z, 13.5, 0.7)


def light_cone(world):
    """The light under the lamp, thin as mist. The node is called Glow so that it throws no shadow."""
    x, z = LIGHT[0] + 3, LIGHT[1]
    part = paint(turned([(44, 1.0), (15.3, 53.0)], C("#fff0c4"), 24), "glass", shade=0)
    layer = part.data.color_attributes["Color"]
    for v in part.data.vertices:
        layer.data[v.index].color = (1.0, 0.88, 0.60, 0.05 + 0.85 * smooth(1.0, 53.0, v.co.z))
    room.move([part], x, z)
    world.moving("GlowCone", [part], (x, 0, z))


def cup(world, x, z, size=1.0):
    """A blue cup full of pencils."""
    t = Toy()
    t.add(paint(turned([(8.6, 0), (9.4, 1), (9.8, 21), (10.3, 22), (9.4, 22.4), (8.8, 21)], C("#4f93c4"), 18)))
    t.add(paint(turned([(10.05, 13), (10.05, 16.5), (9.8, 16.6)], C("#a9d8ee"), 18)))
    t.add(paint(turned([(9.0, 19.0), (0.02, 19.0)], C("#2c4a68"), 14)))
    for k, c in enumerate((YELLOW, GREEN, RED, BLUE, "#a57be0", ORANGE)):
        a = TAU * k / 6 + 0.3
        t.add(room.pencil((-3.0 * math.cos(a), -3.0 * math.sin(a), 4), (9.4 * math.cos(a), 9.4 * math.sin(a), 42 + 5 * math.sin(k * 2.3)), 1.55, c))
    t.put(world, x, z, 0.3, size, name="cup", r=11.5)


def water(world, x, z, size=1.0):
    """A glass of water."""
    t = Toy()
    t.add(paint(turned([(7.4, 0), (7.8, 0.8), (8.9, 14.0)], C("#7fc9ea"), 18), tint=lambda p, n, c: mix("#5fb4e2", "#a8e0f5", smooth(0, 14, p.z))))
    t.add(paint(turned([(8.9, 14.0), (0.02, 14.0)], C("#d3f3fc"), 18), shade=0.2))
    t.add(paint(turned([(8.9, 14.0), (9.7, 23.0), (9.9, 23.6), (9.3, 23.8), (8.4, 14.2)], C("#e6f6fd"), 18, both=False)))
    t.add(paint(tube("shine", [(-6.6, -5.6, 3.5), (-7.4, -6.2, 19)], 0.6, M(C("#ffffff")), around=4, steps=1), shade=0), [])
    t.put(world, x, z, 0, size, name="glass", r=9.5)
    shade.add(x, z, 9.5, 0.4)


def notebook(world, x, z, turn, size=1.0):
    """An open notebook with lines, a pencil and a drawing."""
    t = Toy()
    for s in (-1, 1):
        t.add(paint(box((26, 36, 0.6), (s * 13.4, 0, 0.35), C("#4b8fd8"))))
        t.block((24.5, 34, 1.5), (s * 12.6, 0, 0.6), "#fffaf0", bevel=0.3)
        own = [raw([(s * 12.6 - 10.5, 2.14, 13 - k * 3.4), (s * 12.6 + 10.5, 2.14, 13 - k * 3.4), (s * 12.6 + 10.5, 2.14, 12.65 - k * 3.4), (s * 12.6 - 10.5, 2.14, 12.65 - k * 3.4)], [(0, 1, 2, 3)], ["#a9c8ea"] * 4) for k in range(8 if s > 0 else 3)]
        t.add(own, [])
    fish = room.fish(5.2, "#ff9a4a", (0, 0, 0))
    for p in fish:  # drawn on the left page
        for v in p.data.vertices:
            q = tuple(v.co)
            v.co = (q[0] - 12.6, q[2] + 5.0, 2.16 + abs(q[1]))
        for f in p.data.polygons:
            f.flip() if f.normal.z < 0 else None
    t.add(fish, [])
    for k in range(9):
        t.add(paint(tube("ring", [(1.5 * math.cos(q), -15 + k * 3.75, 1.6 + 1.5 * math.sin(q)) for q in np.linspace(-0.3, math.pi + 0.3, 6)], 0.28, M(C("#b9c0cf")), around=4, steps=1)), [])
    t.add(room.pencil((20, -12, 3.0), (6, 9, 3.0), 0.95, BLUE))
    t.put(world, x, z, turn, size, name="notebook")
    for u in (-14, 0, 14):
        for v in (-9, 9):
            shade.add(*turn_at(x, z, turn, u * size, v * size), 11 * size, 0.55)


def books(world, x, z, turn, colors, size=1.0, top=True):
    """A pile of big books."""
    t = Toy()
    y = 0.0
    for k, c in enumerate(colors):
        w, d, h, a = 34 - k * 2.0, 25 - k * 1.2, 5.2 - 0.4 * (k % 2), 0.12 * math.sin(k * 2.6 + 1)
        own = Toy()
        for q in (0.0, h - 0.7):
            own.block((w, d, 0.7), (0, 0, q), c, bevel=0.15)
        own.add(paint(box((w - 1.4, d - 1.4, h - 1.4), (0.5, 0, h / 2), C("#f7ecd2")), tint=lambda p, n, q: q * (0.92 + 0.08 * math.sin(p.z * 9))))
        own.add(paint(box((0.9, d, h - 0.2), (-w / 2 + 0.3, 0, h / 2), C(c))))
        if top and k == len(colors) - 1:
            own.add(raw([(-9, h + 0.05, -4.5), (9, h + 0.05, -4.5), (9, h + 0.05, 5), (-9, h + 0.05, 5)][::-1], [(0, 1, 2, 3)], ["#fff3d0"] * 4), [])
        move(own.near + own.far, 0, 0, a, 1, y)
        t.near += own.near
        t.far += own.far
        y += h
    t.add(raw([(8, 0.6, 12.0), (10, 0.6, 12.0), (10.6, 0.4, 16.5), (8.4, 0.4, 16.5)], [(0, 1, 2, 3)], [RED] * 4), [])
    t.put(world, x, z, turn, size, name="book")
    for u in (-10, 0, 10):
        shade.add(*turn_at(x, z, turn, u * size, 0), 14 * size, 0.6)


def clip(world, x, z, turn, color, size=1.0):
    """A huge paper clip."""
    pts = []

    def bow(cx, cy, r, a, b, n=5):
        pts.extend((cx + r * math.cos(q), cy + r * math.sin(q)) for q in np.linspace(a, b, n))
    pts.append((-1.0, -2.6))
    bow(0.0, 3.0, 1.0, math.pi, 0)
    bow(-0.35, -3.0, 1.35, 0, -math.pi)
    bow(0.0, 4.0, 1.75, math.pi, 0)
    pts.append((1.75, -2.6))
    parts = [paint(tube("clip", [(a * 1.35, b * 1.35, 0.42) for a, b in pts], 0.34, M(C(color)), around=5, steps=1), tint=lambda p, n, c: mix(c, "#ffffff", 0.45 * smooth(0.5, 1.0, n.z)))]
    t = Toy()
    t.add(parts, [])
    t.put(world, x, z, turn, size, name="clip")


def crayon(world, x, z, turn, color, long=9.0, r=1.05):
    t = Toy()
    d = long / 2
    for a, b, c, q in ((-d, d * 0.62, color, r), (-d * 0.75, -d * 0.55, "#fff3d6", r * 1.03), (d * 0.28, d * 0.48, "#fff3d6", r * 1.03)):
        t.add(paint(tube("crayon", [(a, 0, r), (b, 0, r)], q, M(C(color if q == r else c)), around=8, steps=1)))
    t.add(paint(tube("crayon", [(d * 0.62, 0, r), (d * 0.70, 0, r), (d, 0, r)], [r * 0.72, r * 0.66, r * 0.28], M(C(color)), around=8, steps=1)))
    t.put(world, x, z, turn, 1, name="crayon", r=0.1)
    for q in (-0.3, 0.3):
        shade.add(*turn_at(x, z, turn, q * long, 0), 2.6, 0.55)


def eraser(world, x, z, turn, size=1.0):
    t = Toy()
    t.block((9, 5, 3.4), (0, 0, 0), "#ff9fb8", bevel=0.6).block((5.4, 5.25, 3.6), (1.9, 0, 0), "#4b8fd8", bevel=0.3)
    t.put(world, x, z, turn, size, name="eraser", r=5.0)


def blocks(world, x, z, turn, size=1.0, seed=0):
    t = Toy()
    t.block((3, 3, 3), (-1.6, 0, 0), TOYS[seed % 6], 0.1).block((3, 3, 3), (1.7, 0.2, 0), TOYS[(seed + 2) % 6], -0.12).block((3, 3, 3), (0, 0.1, 3), TOYS[(seed + 4) % 6], 0.25)
    t.put(world, x, z, turn, size, name="blocks", r=3.2)


def fence(world, s0, s1, side, out=2.0):
    """A small wooden fence beside the road."""
    n = max(2, round(abs(s1 - s0) / 4.2))
    last = None
    parts = []
    for k in range(n + 1):
        x, z = track.beside(s0 + (s1 - s0) * k / n, side, out)
        if track.gap(x, z) < 1.4:
            last = None
            continue
        parts += move([paint(turned([(0.36, 0), (0.36, 2.0), (0.02, 2.35)], C("#a9693a"), 6))], x, z)
        if last:
            for h in (0.8, 1.55):
                parts.append(paint(log((last[0], -last[1], h), (x, -z, h), 0.19, C("#cf9050"), 4)))
        last = (x, z)
    for p in parts:
        p.name = "fence"
    world.add(parts, (s0 + s1) / 2, "fence", True)


# --- all together ---

def asphalt(s, u, h):
    v = abs(u / h)
    c = mix("#7f8496", "#6e7388", 0.3 + 0.7 * smooth(0.65, 1.0, v))
    c = mix(c, "#9398a8", 0.35 * smooth(0.35, 1.0, math.sin(u * 1.9 + 1.2 * math.sin(s * 0.06))))
    if RULER[0] - 0.6 <= s <= RULER[1] + 0.6:
        c = mix("#efc27e", "#dfa960", 0.35 + 0.35 * math.sin(u * 1.4 + 0.7 * math.sin(s * 0.08)))
    for r in track.ramps:
        t = 1 - ((r - s) % track.n) / track.ramp[0]
        if -0.05 <= t <= 1:
            c = mix("#e9b877", "#ffc56a", t)
    x, _, z = track.at(s, u)
    return c * np.array(mix((0.84, 0.80, 0.94), (1.12, 1.06, 0.96), glow_at(x, z)))


def key_road(s, u, h):
    """The shortcut before and after the keys: a red ribbon."""
    return mix("#ef6a5c", "#ff9a78", 0.5 + 0.5 * math.sin(s * 0.8))


def barrier(k, side):
    """Wooden bricks with a coloured one now and then."""
    q = (k + (5 if side > 0 else 0)) % 8
    return ("#e2ae6c", "#cf9452", "#4f9fd8", "#e2ae6c", "#cf9452", "#f0605a", "#e2ae6c", "#ffc94a")[q]


def main():
    reset()
    world = World(track, pieces=9, floors=4)
    seats = []
    cut = track.cut
    road(world, asphalt, [("edge", 0.75, 0.3, "#eef0f6", 0, 0), ("mid", 0.0, 0.42, "#ffffff", 4.0, 5.0)], shoulder="#5f6478", columns=6, sides=(RED, YELLOW, BLUE), checks=("#ffffff", "#3f4356"), arrows="#ff7f6a", lip="#fff3d6",
         cut_colour=room.melting(cut, key_road, asphalt), cut_marks=[])
    room.arrows(world, cut, (cut.split_ + 1, PIANO[1] + 1.5), "#fff3d0")
    room.edges(world, cut, cut.split_ + 1, PIANO[0], "#fff3d6")
    block_barrier(world, barrier, long=3.2, high=0.95, thick=0.85, gap=0.05, bevel=0.12, light=0.28, skip=(RULER,), skip_cut=(PIANO,))
    # what carries the high road
    room.apron(world, room.pages, 160, RULER[0], layers=6, step=2.8)
    room.apron(world, room.pages, RULER[1], 524, layers=6, step=2.8)
    room.apron(world, room.pages, 1, PIANO[0], layers=6, step=2.8, lane=cut)
    room.apron(world, lambda k, j, side: TOYS[(k // 2 + (side > 0) * 3) % 6], PIANO[1], cut.n - 1, layers=1, step=2.0, lane=cut)
    ruler(world)
    piano(world)
    notes = note(1.0, (-4.6, -1.3, 8.9), "#ffe27a") + note(1.0, (2.6, -1.3, 8.9), "#8fe0ff", True)
    room.gate(world, cut, PIANO[0] - 1.5, (RED, "#ffffff", BLUE), beam=YELLOW, extra=notes, out=2.0)
    room.cushions(world, (RED, "#ffffff"))
    lamp(world)
    clear = [(*LAMP, 15), (*track.beside(56, -1, 7), 5)]

    def spot(f, x, z, r, *args):
        """Puts something down if there is room."""
        if track.gap(x, z) < r * 0.9 or not (DESK[0] + r * 0.7 < x < DESK[1] - r * 0.7 and DESK[2] + r * 0.7 < z < DESK[3] - r * 0.7):
            print("model   no room for %s at (%.0f, %.0f): %.1f" % (f.__name__, x, z, track.gap(x, z)))
            return
        f(world, x, z, *args)
        clear.append((x, z, r))
    spot(cup, 34, -84, 11, 1.15)
    spot(water, 68, -92, 10, 1.1)
    spot(cup, 160, 86, 11, 1.0)
    spot(notebook, -35, 86, 22, 0.25, 1.0)
    spot(books, 0, -76, 17, -0.3, ("#4b8fd8", "#58a866", "#d9574f"), 1.0)
    spot(books, -166, 76, 15, 0.5, ("#8f6bc4", "#ef9a45", "#3fa7a5", "#d9574f"), 0.85)
    spot(books, 162, -92, 14, 0.7, ("#d9574f", "#ffcf4f", "#4b8fd8"), 0.85)
    spot(notebook, -160, -98, 18, 0.35, 0.8)
    spot(room.rings, 104, 14, 5, 1.5)
    spot(room.plush_penguin, -102, -18, 7, 0.5, 1.9)
    spot(room.ball, -86, -40, 8, 6.5)
    spot(room.rings, 154, 48, 5, 1.4)
    spot(room.plush_penguin, 60, 40, 5, 0.6, 1.5)
    spot(eraser, 40, 4, 6, 0.6, 1.5)
    spot(eraser, -60, -86, 6, -0.4, 1.5)
    spot(eraser, 82, 96, 6, 0.3, 1.4)
    # stands
    for s, side, wide in ((20, -1, 6), (52, 1, 5), (858, -1, 5), (212, -1, 5), (640, -1, 5), (712, 1, 5)):
        room.steps_with_fans(world, s, side, 3.4, seats, wide, True)
        clear.append((*track.beside(s, side, 5.5), 8))
    # pencils on the desk, three in the left loop like in the picture
    pens = (YELLOW, GREEN, RED, BLUE, "#a57be0", ORANGE)
    for k, (x, z, a) in enumerate([(-94, 10, 0.25), (-88, 17, -0.15), (-104, 2, 0.4), (90, 38, 1.2), (20, 96, 0.2), (-20, -94, 0.1), (120, -98, 0.3), (-110, -96, -0.2), (166, 10, 1.45), (-172, -30, 1.7), (28, -8, 0.8), (-40, -22, 1.0), (-172, 20, 1.5), (120, 90, 0.35)]):
        d = 11.5 * np.array((math.cos(a), math.sin(a)))
        if min(track.gap(x + q * d[0], z + q * d[1]) for q in (-1, -0.5, 0, 0.5, 1)) > 2.2 and all(math.hypot(x + e * d[0] - p, z + e * d[1] - q) > r + 1.5 for p, q, r in clear for e in (-1, 0, 1)):
            world.add(room.pencil((x - d[0], -(z - d[1]), 1.15), (x + d[0], -(z + d[1]), 1.15), 1.2, pens[k % 6]), track.near(x, z)[0], "pencil")
            clear += [(x + q * d[0], z + q * d[1], 3.5) for q in (-1, 0, 1)]
            for q in (-0.7, 0, 0.7):
                shade.add(x + q * d[0], z + q * d[1], 3.8, 0.5)
    for s0, s1, side in ((84, 112, 1), (558, 590, -1), (672, 700, -1), (826, 846, 1), (128, 150, -1)):
        fence(world, s0, s1, side)
        clear += [(*track.beside(s0 + (s1 - s0) * t, side, 2.0), 2.0) for t in np.linspace(0, 1, 9)]
    # small things everywhere beside the road
    rnd = random.Random(17)
    n = 0
    for i, (x, z, r) in enumerate(places(world, 82, 3.2, 15.0, (2.0, 2.6), 6, clear=[(a, b, q + 1) for a, b, q in clear], apart=1.7)):
        if not (DESK[0] + 6 < x < DESK[1] - 6 and DESK[2] + 6 < z < DESK[3] - 6):
            continue
        n += 1
        turn, c = rnd.uniform(0, TAU), pens[(i * 5) % 6]
        far = track.gap(x, z)
        if i % 4 == 0 and far > 4.0:
            blocks(world, x, z, turn, 1.0, i)
        elif i % 4 == 1 and far > 5.0:
            crayon(world, x, z, turn, c)
        elif i % 4 == 2 and far > 6.2:
            clip(world, x, z, turn, ("#e85a78", "#4b9be6", "#ffcf4f", "#63bf62")[i % 7 % 4])
        elif i % 8 == 3:
            t = Toy()
            t.add(paint(blob("marble", (1.6, 1.6, 1.6), (0, 0, 1.6), M(C(c)), around=10, rings=7), tint=lambda p, k, q: mix(q, "#ffffff", 0.7 * smooth(0.85, 0.97, k.dot((-0.45, -0.6, 0.66))))))
            t.put(world, x, z, 0, 1, name="marble", r=1.9)
        else:
            t = Toy()
            t.block((2.5, 2.5, 2.5), (0, 0, 0), TOYS[i % 6])
            t.put(world, x, z, turn, 1, name="blocks", r=2.0)
    print("model   small things:", n)
    desk(world)
    world.horizon(far_room())
    light_cone(world)
    # the last lap
    room.late_balloons(world, "LateBalloons0", *track.beside(56, -1, 7), 1.1)
    room.late_lamps(world, "LateLamps", track, 150)
    x, y, z = track.at(655)
    room.late_sky(world, "LateSky", x + 4, 40, z - 24, track.yaw(628) + math.pi, 1.3)
    room.late_top(world, "LateTop", -20, 52, 1.5)
    room.weld(world)
    world.save({"seats": seats, "fans": 0.10, "fan_size": 1.35,
                "sky": {"top": "#4d5f96", "horizon": "#7c86b8", "ground": "#7a5558"},
                "sun": {"color": "#ffd9a0", "energy": 0.92, "yaw": 0.75, "pitch": -1.05}, "ambient": {"color": "#d9c6de", "energy": 0.78},
                "dust": "#e6cfae", "road": "wood"})
    print("model   seats: %d" % len(seats))


if __name__ == "__main__":
    main()
