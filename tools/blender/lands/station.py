"""The polar station (docs/references/island_2.jpg): an orange barrel of a hut with two doors, a dish that turns, and a big telescope.
The pictures seen in the telescope (View0-3) are little models too; station.gd shows them in a bubble."""
import math

import numpy as np
from mathutils import Matrix, Vector

from lands.train import along, extrude
from place_base import Land, beam, blob, box, ease, glow, material, tube, turned
from shapes import _object, _outwards, sheet

X, Z, TURN = -0.55, -1.0, 0.38  # the middle of the hut; its right end goes back
LONG, WIDE, BASE, WALL = 4.0, 1.2, 0.32, 0.72  # length, half width, height of the plinth and of the straight walls
SPY = (2.75, 0.45, 1.78)  # the head of the tripod


def build():
    land = Land("station")
    orange, deep, grey = material("orange", "#f58a3a", 0.55), material("deep", "#dd6a22", 0.6), material("grey", "#7d8794", 0.75)
    pale, dark, white = material("pale", "#b9c1cb", 0.6), material("inside", "#3b3f4c", 0.9), material("white", "#f4f3ee", 0.5)
    brass, cream, iron = material("brass", "#d9a034", 0.4), material("cream", "#f6ecd6", 0.5), material("iron", "#5d6672", 0.6)
    glass, door_y = material("window", "#5fa6d6", 0.35), material("doory", "#eaa63a", 0.6)
    shine = material("glint", "#d6f0fb", 0.35)
    g = float(land.height(X, Z))
    c, s = math.cos(TURN), math.sin(TURN)

    def q(a, b, h):  # along the hut (right), across it (back), up
        return (X + a * c - b * s, -Z + a * s + b * c, g + h)
    front, left = (s, -c), (-c, -s)  # where the two sides with doors look (Blender x, y)

    def arch(t, more=0.0):
        """Half width and height of the shell: t = 0 the front foot, 1 the back foot."""
        r = WIDE + more
        curve, total = math.pi * WIDE, math.pi * WIDE + 2 * WALL
        d = t * total
        if d < WALL:
            return -r, BASE + d
        if d > WALL + curve:
            return r, BASE + total - d
        a = (d - WALL) / WIDE
        return -r * math.cos(a), BASE + WALL + r * 0.98 * math.sin(a)

    def shell(a0, a1, more, mat, across=26):
        def point(u, v):
            b, h = arch(u, more)
            return q(a0 + (a1 - a0) * v, b, h)
        o = sheet("shell", point, across, 1, mat, caps=True)
        o.data.flip_normals() if o.data.polygons[across // 2].normal.z < 0 else None
        # the ends have to look outside
        v = [tuple(p.co) for p in o.data.vertices]
        faces = _outwards(v, [list(p.vertices) for p in o.data.polygons] + [[0, across, 2 * across + 1, across + 1]])
        name, _ = o.name, __import__("bpy").data.objects.remove(o)
        o = _object(name, v, faces, mat)
        o.data.use_auto_smooth, o.data.auto_smooth_angle = True, math.radians(40)
        return o
    half = LONG / 2
    hut = [shell(-half + 0.07, half - 0.07, 0.0, orange)]
    for a in (-half + 0.09, half - 0.09):
        hut.append(shell(a - 0.09, a + 0.09, 0.075, deep))
        hut.append(shell(a - 0.05, a + 0.05, 0.11, orange))
    for a in (-0.72, 0.48):
        hut.append(shell(a - 0.045, a + 0.045, 0.045, deep))
        for t in (0.10, 0.20, 0.31, 0.42, 0.53):
            b, h = arch(t, 0.05)
            hut.append(blob("rivet", (0.026, 0.026, 0.026), q(a, b, h), pale, around=6, rings=4))
    b, h = arch(0.30, 0.004)
    # the plinth on feet
    box(q(0, 0, BASE - 0.09), (LONG + 0.24, 2 * WIDE + 0.24, 0.17), grey, TURN)
    for a in (-1.7, -0.55, 0.55, 1.7):
        for b in (-1.08, 1.08):
            box(q(a, b, 0.08), (0.34, 0.24, 0.24), iron, TURN, bevel=0)
    blob("drift", (0.95, 0.30, 0.16), q(1.15, -1.36, 0.03), land.snow, rot=(0, 0, TURN), around=16, rings=6)
    blob("drift", (0.30, 0.95, 0.20), q(2.10, 0.3, 0.03), land.snow, rot=(0, 0, TURN), around=14, rings=6)

    def rounded(w, h, n=10):  # an arch of a door
        r = w / 2
        return [(-r, 0), (r, 0)] + [(r * math.cos(a), h - r * 0.75 + r * 0.75 * math.sin(a)) for a in np.linspace(0, math.pi, n)]

    def door(name, at, out, frame, leaf, reach):
        """at = the foot of the door on the wall; reach = how far the frame stands out."""
        side = (-out[1], out[0])
        at, o3 = np.array(at), np.array((*out, 0.0))
        s3 = np.array((*side, 0.0))
        hut.append(extrude("frame", rounded(1.04, 1.52), at - o3 * 0.35, side, out, 0.35 + reach, frame))
        hut.append(extrude("dark", rounded(0.82, 1.38), at + o3 * reach, side, out, 0.012, dark))
        hinge = at + o3 * (reach + 0.02) - s3 * 0.40
        middle = at + o3 * (reach + 0.075)
        parts = [extrude("leaf", rounded(0.78, 1.34), at + o3 * (reach + 0.02), side, out, 0.055, leaf)]
        up = np.array((0, 0, 0.92))
        parts.append(along(turned("ring", [(0.20, 0), (0.21, 0.03), (0.17, 0.05)], (0, 0, 0), pale, 16), middle + up, (*out, 0)))
        parts.append(along(turned("glass", [(0.165, 0), (0.15, 0.056)], (0, 0, 0), glass, 14), middle + up, (*out, 0)))
        parts.append(blob("knob", (0.05, 0.05, 0.05), middle + s3 * 0.27 + (0, 0, 0.60) + o3 * 0.03, brass, around=8, rings=5))
        return parts, tuple(hinge)
    doors = [door("Door0", q(-half, 0.0, BASE), left, pale, white, 0.13), door("Door1", q(-1.33, -WIDE, BASE), front, pale, door_y, 0.12)]
    # a little lamp over the first door, a grille and a box beside it
    p = np.array(q(-half - 0.03, 0.0, BASE + 1.68))
    hut.append(box(p, (0.10, 0.42, 0.14), glow("signlamp", "#ffe6a0", 0.6), TURN))
    hut.append(box(q(-half - 0.03, -0.84, BASE + 0.32), (0.05, 0.26, 0.26), pale, TURN, bevel=0))
    for k in range(3):
        hut.append(box(q(-half - 0.06, -0.84, BASE + 0.24 + 0.08 * k), (0.03, 0.20, 0.03), iron, TURN, bevel=0))
    hut.append(box(q(-half - 0.03, 0.82, BASE + 0.45), (0.05, 0.12, 0.22), pale, TURN, bevel=0))
    # round windows on the long side: they stand out like portholes; Panes light up in the game
    panes = []
    for a in (-0.13, 1.18):
        w = np.array(q(a, -WIDE + 0.03, BASE + 0.80))
        out = (front[0], front[1], 0.10)
        hut.append(along(turned("porthole", [(0.44, -0.10), (0.44, 0.07), (0.39, 0.12), (0.31, 0.12), (0.30, 0.05)], (0, 0, 0), pale, 22), w, out))
        panes.append(along(turned("pane", [(0.31, 0.02), (0.31, 0.075)], (0, 0, 0), glow("pane", "#4f97c8", 0.05), 20), w, out))
        for k in range(8):
            t = 2 * math.pi * k / 8
            hut.append(blob("bolt", (0.022, 0.022, 0.022), w + np.array((front[0], front[1], 0)) * 0.125 + np.array((c * math.cos(t), s * math.cos(t), math.sin(t))) * 0.35,
                            iron, around=4, rings=3))
        for d, w2 in ((-0.07, 0.035), (0.03, 0.02)):
            o = box((0, 0, 0), (w2, 0.02, 0.34), shine, bevel=0)
            o.data.transform(Matrix.Translation(w + np.array((front[0], front[1], 0)) * 0.085 + np.array((c, s, 0)) * d) @ Matrix.Rotation(TURN, 4, "Z") @ Matrix.Rotation(0.6, 4, "Y"))
            hut.append(o)
    # snow lying on the roof
    def snow(a0, a1, t0, t1, thick, seed):
        def point(u, v):
            x, y = 2 * u - 1, 2 * v - 1
            r = 1 + 0.10 * math.sin(3 * math.atan2(y, x) + seed) + 0.06 * math.sin(7 * math.atan2(y, x) + seed)
            f = max(abs(x), abs(y))
            k = f / max(1e-6, math.hypot(x, y)) * r
            b, h = arch(t0 + (t1 - t0) * (0.5 + 0.5 * y * k), -0.03 + thick * (1 - f ** 5))
            return q(a0 + (a1 - a0) * (0.5 + 0.5 * x * k), b, h)
        o = sheet("snow", point, 14, 10, land.snow)
        if sum(p.normal.z for p in o.data.polygons) < 0:
            o.data.flip_normals()
        return o
    hut.append(snow(-half - 0.12, -0.62, 0.30, 0.86, 0.17, 0.4))
    hut.append(snow(1.55, 2.02, 0.26, 0.44, 0.13, 1.7))
    hut.append(snow(-0.55, 0.30, 0.62, 0.86, 0.14, 2.6))
    b, h = arch(0.52)
    hut.append(turned("socket", [(0.10, 0.0), (0.08, 0.10)], q(-1.35, b, h + 0.08), iron, 10))
    hut.append(beam(q(-1.35, b, h + 0.1), q(-1.35, b, h + 1.02), 0.025, iron, 6))
    body = land.part("Hut", hut, q(0, 0, 0))
    land.part("Panes", panes, q(0, 0, 0), body)
    land.part("Tip", [blob("tip", (0.065, 0.065, 0.065), q(-1.35, b, h + 1.05), glow("tip", "#ff5a4a", 1.0), around=10, rings=6)], q(-1.35, b, h + 1.05), body)
    for k, (parts, hinge) in enumerate(doors):
        land.part("Door%d" % k, parts, hinge, body)
    # steps
    for (a, b), out, name in (((-half - 0.12, 0.0), left, "door0"), ((-1.33, -WIDE - 0.12), front, "door1")):
        for k in range(2):
            d = 0.17 + 0.30 * k
            e = np.array(q(a, b, 0)) + np.array((*out, 0)) * d
            size = (0.32, 1.10, BASE - 0.06 - 0.13 * k)
            box((e[0], e[1], g + size[2] / 2), size if out is left else (1.10, 0.32, size[2]), grey, TURN)
        if out is front:
            for sgn in (-1, 1):
                extrude("side", [(0, 0), (0.72, 0), (0.72, 0.10), (0, 0.46)], q(a + sgn * 0.58 - 0.035, b, 0), out, (c, s), 0.07, iron)
        e = q(a, b, 0)
        land.points[name] = [round(e[0] + out[0] * 0.95, 3), round(g + 0.0, 3), round(-(e[1] + out[1] * 0.95), 3)]
        land.points[name + "_in"] = [round(e[0] - out[0] * 0.05, 3), round(g + BASE, 3), round(-(e[1] - out[1] * 0.05), 3)]

    # --- the dish: it turns on its foot, "Dish" looks to the camera (Godot z) when it is not turned ---
    b, h = arch(0.5)
    a = 0.98
    turned("foot", [(0.36, -0.06), (0.36, 0.10), (0.28, 0.16), (0.15, 0.18), (0.13, 0.40), (0.20, 0.42), (0.20, 0.50)], q(a, b, h), pale, 18)
    neck = np.array(q(a, b, h + 0.50))
    aim = Vector((0, -math.cos(0.75), math.sin(0.75)))
    middle = neck + np.array((0, 0, 0.42)) - np.array(aim) * 0.10
    bowl = [(0.10, -0.03), (0.40, 0.06), (0.66, 0.21), (0.84, 0.40), (0.87, 0.42), (0.83, 0.43), (0.64, 0.27), (0.38, 0.12), (0.02, 0.05)]
    dish = [along(turned("bowl", bowl, (0, 0, 0), white, 22), middle, aim)]
    dish.append(beam(neck, middle, 0.10, grey, 10))
    dish.append(blob("joint", (0.17, 0.17, 0.17), middle - np.array(aim) * 0.04, grey, around=12, rings=8))
    tip = middle + np.array(aim) * 0.84
    side = Vector((1, 0, 0))
    third = aim.cross(side)
    for k in range(3):
        t = 2 * math.pi * k / 3 + 0.5
        edge = Vector(middle) + (side * math.cos(t) + third * math.sin(t)) * 0.62 + aim * 0.24
        dish.append(beam(edge, tip, 0.022, iron, 5))
    dish.append(blob("horn", (0.10, 0.10, 0.10), tip, pale, around=12, rings=8))
    d = land.part("Dish", dish, tuple(neck))
    land.part("Horn", [blob("spark", (0.065, 0.065, 0.065), tip + np.array(aim) * 0.09, glow("horn", "#ff5a4a", 0.6), around=8, rings=6)], tuple(tip), d)

    # --- the telescope: "Telescope" looks along x when it is not turned ---
    tx, tz, th = SPY
    t0 = land.at(tx, tz)
    head = (t0[0], t0[1], t0[2] + th)
    for k in range(3):
        t = 2 * math.pi * k / 3 + 0.5
        foot = (t0[0] + 0.62 * math.cos(t), t0[1] + 0.62 * math.sin(t), float(land.height(tx + 0.62 * math.cos(t), tz - 0.62 * math.sin(t))))
        beam((t0[0] + 0.10 * math.cos(t), t0[1] + 0.10 * math.sin(t), head[2] - 0.42), foot, 0.062, grey, 8, 0.05)
        blob("shoe", (0.085, 0.085, 0.06), foot, iron, around=8, rings=5)
        n = 2 * math.pi * (k + 1) / 3 + 0.5
        beam((t0[0] + 0.40 * math.cos(t), t0[1] + 0.40 * math.sin(t), t0[2] + 0.52), (t0[0] + 0.40 * math.cos(n), t0[1] + 0.40 * math.sin(n), t0[2] + 0.52), 0.028, iron, 5)
    turned("head", [(0.17, -0.50), (0.21, -0.44), (0.21, -0.34), (0.13, -0.28), (0.12, -0.10)], head, brass, 16)
    scope = [blob("ball", (0.17, 0.17, 0.17), head, iron, around=14, rings=8)]
    top = (head[0], head[1], head[2] + 0.22)
    tubes = [([(0.15, -0.78), (0.17, -0.10)], cream), ([(0.20, -0.12), (0.22, 0.62)], cream), ([(0.27, 0.60), (0.29, 1.22)], cream),
             ([(0.10, -0.98), (0.11, -0.80)], iron), ([(0.13, -1.14), (0.17, -1.10), (0.16, -1.02), (0.10, -0.96)], brass),
             ([(0.175, -0.82), (0.195, -0.80), (0.195, -0.70), (0.175, -0.68)], brass), ([(0.20, -0.16), (0.245, -0.14), (0.245, -0.04), (0.215, -0.02)], brass),
             ([(0.24, 0.54), (0.315, 0.57), (0.315, 0.68), (0.28, 0.70)], brass),
             ([(0.30, 1.16), (0.36, 1.18), (0.38, 1.36), (0.34, 1.38), (0.30, 1.36), (0.30, 1.28)], brass)]
    for profile, mat in tubes:
        scope.append(along(turned("tube", profile, (0, 0, 0), mat, 18), top, (1, 0, 0)))
    scope.append(along(turned("lens", [(0.31, 1.24), (0.28, 1.30), (0.15, 1.34), (0.01, 1.35)], (0, 0, 0), glass, 18), top, (1, 0, 0)))
    scope.append(blob("glint", (0.02, 0.05, 0.10), (top[0] + 1.33, top[1] - 0.10, top[2] + 0.10), shine, around=8, rings=5))
    scope.append(along(turned("knob", [(0.10, 0.16), (0.12, 0.20), (0.12, 0.27), (0.08, 0.29)], (0, 0, 0), brass, 14), top, (0, -1, 0)))
    small = (top[0] + 0.12, top[1], top[2] + 0.36)
    scope.append(along(turned("finder", [(0.055, -0.34), (0.06, 0.26)], (0, 0, 0), cream, 10), small, (1, 0, 0)))
    for u in (-0.36, 0.22):
        scope.append(along(turned("finder", [(0.06, u), (0.08, u + 0.01), (0.08, u + 0.09), (0.06, u + 0.10)], (0, 0, 0), brass, 10), small, (1, 0, 0)))
    for u in (-0.12, 0.10):
        scope.append(beam((small[0] + u, small[1], small[2]), (small[0] + u, small[1], small[2] - 0.20), 0.025, brass, 5))
    land.part("Telescope", scope, head)
    views(land)

    for x, z, r in ((-1.95, 1.75, 0.22), (-1.5, 2.15, 0.17), (-0.9, 2.3, 0.2)):  # stepping stones to the yellow door
        blob("stone", (r * 1.3, r, 0.05), land.at(x, z), land.stone, around=10, rings=4)
    land.block_box(X, Z, LONG + 0.3, 2 * WIDE + 0.3, TURN)
    for (a, b) in ((-half - 0.45, 0.0), (-1.33, -WIDE - 0.42)):
        e = q(a, b, 0)
        land.block(e[0], -e[1], 0.40)
    land.block(tx, tz, 0.72)
    land.mark("scope", tx, tz, th)
    land.mark("dish", neck[0], -neck[1], h + 0.5 + 0.42)
    land.finish(care=(0.4, 2.6), tap=(-0.1, -0.7, 1.8, 3.0))


def views(land):
    """What the telescope shows, each in a round frame with two small bubbles: x right, up = height, they look to -y."""
    ring, night = material("frame", "#ffffff", 0.6), material("night", "#26356e", 0.8)
    dot, gold, black = material("dot", "#ffffff", 0.8), material("gold", "#ffcf3f", 0.8), material("black", "#2b2b38", 0.8)
    pink, planet, moon = material("pink", "#ff8fb0", 0.8), material("planet", "#f08b4a", 0.8), material("moon", "#d8dbe6", 0.8)
    rng = np.random.default_rng(5)
    for k in range(4):
        def at(x, y, near=0.0):
            return (x, -0.06 - near, y)
        t = [along(turned("back", [(1.0, 0.0), (1.0, 0.05)], (0, 0, 0), night, 24), (0, 0, 0), (0, -1, 0)),
             tube("ring", [(math.cos(a), -0.04, math.sin(a)) for a in np.linspace(0, 2 * math.pi, 22, endpoint=False)], 0.075, ring, around=5, steps=1, closed=True)]
        for x, y, r in ((-0.86, -0.98, 0.13), (-1.10, -1.24, 0.08)):
            t.append(blob("bubble", (r, 0.05, r), (x, 0, y), ring, around=10, rings=4))
        for _ in range(9):  # far stars
            a, r, w = rng.uniform(0, 6.28), rng.uniform(0.62, 0.85), rng.uniform(0.018, 0.035)
            t.append(blob("star", (w, 0.01, w), at(r * math.cos(a), r * math.sin(a)), dot, around=6, rings=2))
        if k == 0:  # a star with a face
            points = [((0.62 if i % 2 == 0 else 0.34) * math.sin(math.pi * i / 5), (0.62 if i % 2 == 0 else 0.34) * math.cos(math.pi * i / 5)) for i in range(10)]
            t.append(extrude("big", points, at(0, 0), (1, 0), (0, -1), 0.10, gold))
            for s in (-1, 1):
                t.append(blob("eye", (0.05, 0.02, 0.075), at(s * 0.13, 0.06, 0.11), black, around=10, rings=6))
                t.append(blob("cheek", (0.06, 0.015, 0.04), at(s * 0.24, -0.07, 0.10), pink, around=8, rings=4))
            t.append(tube("smile", [at(x, -0.10 - 0.07 * math.cos(x / 0.1 * 1.3), 0.12) for x in np.linspace(-0.11, 0.11, 6)], 0.018, black, around=5, steps=1))
        elif k == 1:  # a planet with a ring
            t.append(blob("ball", (0.42, 0.14, 0.42), at(0, 0), planet, around=18, rings=8))
            for y, w in ((0.14, 0.37), (-0.10, 0.39)):
                t.append(tube("stripe", [at(x, y + 0.1 * x, 0.15 * math.sqrt(max(0, 1 - (x / 0.43) ** 2)) + 0.0) for x in np.linspace(-w, w, 9)], 0.03, gold, around=5, steps=1))
            for i in range(24):  # the ring goes in front below and behind above
                a, b = 2 * math.pi * i / 24, 2 * math.pi * (i + 1) / 24

                def on(v):
                    x, y = 0.74 * math.cos(v), 0.17 * math.sin(v)
                    return at(x * 0.95 - y * 0.3, y + x * 0.32, 0.20 if math.sin((a + b) / 2) < 0 else 0.0)
                if math.sin((a + b) / 2) < 0 or abs(math.cos((a + b) / 2)) > 0.56:
                    t.append(beam(on(a), on(b), 0.045, pink, 5))
        elif k == 2:  # the constellation of the Fish
            fish = [(-0.62, 0.0), (-0.34, 0.24), (0.02, 0.27), (0.32, 0.08), (0.62, 0.30), (0.56, -0.02), (0.62, -0.30), (0.32, -0.08), (0.02, -0.27), (-0.34, -0.24)]
            blue = material("line", "#8fc4ff", 0.8)
            for a, b in zip(fish, fish[1:] + fish[:1]):
                t.append(beam(at(*a), at(*b), 0.018, blue, 5))
            for i, (x, y) in enumerate(fish):
                w = 0.075 if i % 2 == 0 else 0.055
                pts = [((w if j % 2 == 0 else w * 0.4) * math.sin(math.pi * j / 4), (w if j % 2 == 0 else w * 0.4) * math.cos(math.pi * j / 4)) for j in range(8)]
                t.append(extrude("spark", pts, at(x, y, 0.02), (1, 0), (0, -1), 0.03, gold if i % 3 == 0 else dot))
            t.append(blob("eye", (0.06, 0.02, 0.06), at(-0.36, 0.05, 0.02), gold, around=10, rings=6))
        else:  # the moon; the game puts a penguin on it
            t.append(blob("moon", (0.62, 0.10, 0.62), at(0, -0.36), moon, around=22, rings=6))
            grey = material("crater", "#b3b8c9", 0.8)
            for x, y, r in ((-0.30, -0.30, 0.10), (0.33, -0.42, 0.12), (0.02, -0.62, 0.09), (0.18, -0.12, 0.05)):
                t.append(blob("crater", (r, 0.02, r * 0.75), at(x, y, 0.09), grey, around=12, rings=5))
        land.part("View%d" % k, t, (0, 0, 0))
