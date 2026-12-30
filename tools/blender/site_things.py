"""Treasures from the ground and things of the building site (docs/references/site_things.jpg): assets/models/site/{skull,ribs,tail,leg,skeleton,chest,
crystals,crown,fossil,cone,barrier,firework,helmet,hook,silo,sign}.glb. The single bones lie across (the head to -X), the whole skeleton looks to -Y.
Usage: tools/blender/build.sh "site_things.py [id ...]" """
import math
import os
import random
import sys

import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from football_keepers import cone as rod, cut, ell, grow, melt, skin  # noqa: E402
from site_clay import TAU, Clay, build, disc, made, marker, mix, rect, smooth  # noqa: E402

EXTRA = {}
IVORY, IVORY_DARK, IVORY_LIGHT = "#f1e6cb", "#cdb68c", "#fdf8ea"
GOLD, GOLD_DARK, GOLD_LIGHT = "#f5b52e", "#c47f17", "#ffdf72"
WOOD, WOOD_DARK, WOOD_LIGHT = "#a9683a", "#7a4524", "#c98a52"
STEEL, STEEL_DARK, STEEL_LIGHT = "#97a1af", "#6a7484", "#c3cbd6"
ORANGE, ORANGE_DARK, WHITE = "#f6782a", "#d45a17", "#fdfaf5"
EARTH = "#7d5536"


def daylight(p, n, c):
    return mix(mix(c, "#4a2f4a", 0.16 * max(0.0, -n.z)), "#fff6e0", 0.10 * max(0.0, n.z))


def bony(p, n, c):
    return mix(mix(c, IVORY_DARK, 0.55 * smooth(0.35, -0.9, n.z)), IVORY_LIGHT, 0.5 * max(0.0, n.z))


# --- the dinosaur: every bone in its own space, the way of the dinosaur is -Y ---

def along(c, base, at, way, size=1.0, up=(0, 0, 1)):
    """Turns the clay so that its z goes along the way and its y is the upper side."""
    z = Vector(way).normalized()
    x = Vector(up).cross(z).normalized()
    y = z.cross(x)
    m = Matrix((x, y, z)).transposed().to_4x4()
    c.m = base @ Matrix.Translation(at) @ m @ Matrix.Diagonal((size, size, size, 1))


def bone_skull(c, base, detail=1.0):
    """1.25 m long, its neck at the origin, the snout to -Y."""
    c.m = base
    top = melt(0.14, ell((0, -0.24, 0.13), (0.29, 0.30, 0.23)), rod((0, -0.40, 0.11), (0, -0.96, 0.05), 0.235, 0.20), ell((0, -0.72, 0.13), (0.19, 0.40, 0.17)),
               ell((0.17, -0.34, 0.33), (0.10, 0.16, 0.08)), ell((-0.17, -0.34, 0.33), (0.10, 0.16, 0.08)), rod((-0.24, -0.06, -0.02), (0.24, -0.06, -0.02), 0.10, 0.10),
               ell((0.23, -0.30, 0.0), (0.09, 0.28, 0.13)), ell((-0.23, -0.30, 0.0), (0.09, 0.28, 0.13)))
    top = cut(0.05, top, lambda p: -(p[:, 2] + 0.09))
    holes = []
    for s in (-1, 1):
        holes += [ell((0.29 * s, -0.36, 0.17), (0.13, 0.125, 0.13)), ell((0.30 * s, -0.09, 0.13), (0.12, 0.07, 0.13)), ell((0.24 * s, -0.62, 0.12), (0.09, 0.075, 0.07)),
                  ell((0.15 * s, -1.00, 0.13), (0.07, 0.075, 0.05))]
    hole = lambda p: np.min([h(p) for h in holes], axis=0)  # noqa: E731
    f = cut(0.025, top, lambda p: -hole(p))
    c.piece(skin(f, (-0.45, -1.25, -0.2), (0.45, 0.14, 0.52), 0.028, int(1350 * detail), IVORY, [(grow(hole, 0.004), "#6e5443")]))
    jaw = melt(0.10, *[g for s in (-1, 1) for g in (rod((0.25 * s, -0.04, -0.13), (0.23 * s, -0.30, -0.30), 0.075, 0.095), rod((0.23 * s, -0.30, -0.30), (0.10 * s, -0.90, -0.42), 0.095, 0.075))],
               rod((-0.08, -0.92, -0.42), (0.08, -0.92, -0.42), 0.085, 0.085), ell((0, -0.68, -0.47), (0.15, 0.30, 0.04)))
    c.piece(skin(jaw, (-0.42, -1.10, -0.60), (0.42, 0.12, 0.02), 0.034, int(480 * detail), IVORY))
    # the teeth: big round ones, friendly
    n = 7
    for s in (-1, 1):
        for k in range(n):
            t = k / (n - 1)
            y = -0.36 - 0.78 * t
            x = s * (0.235 - 0.05 * t - 0.12 * t ** 6)
            tooth(c, base, (x, y, -0.075), 0.125 - 0.02 * (k % 2), -1)
        for k in range(5):
            t = k / 4
            tooth(c, base, (s * (0.205 - 0.09 * t), -0.44 - 0.48 * t, -0.29 - 0.075 * t), 0.115, 1)
    c.m = base


def tooth(c, base, at, long, up):
    c.m = base @ Matrix.Translation(at)
    pts = [(0.042 * math.cos(TAU * k / 5), 0.042 * math.sin(TAU * k / 5), 0.0) for k in range(5)]
    for k in range(5):
        a, b = pts[k], pts[(k + 1) % 5]
        c.face([a, b, (0, 0, long * up)], WHITE, [(a[0], a[1], 0.03), (b[0], b[1], 0.03), (a[0] + b[0], a[1] + b[1], 0.03)])


def vertebra(c, base, at, way, r, long, spike=0.0, under=0.0, around=8, simple=False):
    """One bone of the back: thicker ends, a spike above, maybe one below."""
    along(c, base, at, way)
    h = long / 2
    if simple:
        c.lathe([(0.0, -h * 0.9), (r, -h * 0.8), (r * 0.74, 0.0), (r, h * 0.8), (0.0, h * 0.9)], IVORY, around, sharp=60, caps=False)
    else:
        c.lathe([(r * 0.62, -h), (r, -h * 0.86), (r * 0.74, -h * 0.1), (r * 0.74, h * 0.1), (r, h * 0.86), (r * 0.62, h)], IVORY, around, sharp=75, caps=False)
    for s in () if simple else (-1, 1):  # the hollow ends
        c.lathe([(r * 0.62, h * s), (0.0, h * 0.75 * s)][::s], "#b79a72", around, caps=False)
    for out, size in ((1, spike), (-1, under)):
        if size and simple:
            c.tube([(0, out * r * 0.5, 0), (0, out * (r + size), -0.25 * size)], [r * 0.42, r * (0.36 if out > 0 else 0.12)], IVORY, 4, up=(1, 0, 0))
        elif size:
            c.tube([(0, out * r * 0.5, 0), (0, out * (r + size * 0.6), -0.05 * size), (0, out * (r + size), -0.35 * size)], [r * 0.42, r * 0.30, r * (0.36 if out > 0 else 0.10)], IVORY, 5, up=(1, 0, 0))


def bone_ribs(c, base, detail=1.0, neck=0):
    """The back from the hips (origin) 1.35 m to the neck, six pairs of ribs; neck = bones more, bent up to the head. Returns the end."""
    def way(t):
        return Vector((0, -1.38 * t, 0.20 * math.sin(t * math.pi * 0.9) + 0.02))
    n = 8
    for k in range(n):
        t = (k + 0.5) / n
        d = way(t + 0.02) - way(t - 0.02)
        r = 0.115 + 0.02 * math.sin(t * math.pi)
        vertebra(c, base, way(t), d, r, 0.172, 0.13 + 0.05 * math.sin(t * math.pi), 0.0, 8 if detail > 0.8 else 7, detail < 0.8)
    at, d = way(1.0), (way(1.0) - way(0.96)).normalized()
    for k in range(neck):
        d = (d + Vector((0, 0.02, 0.62))).normalized()
        nxt = at + d * 0.15
        vertebra(c, base, (at + nxt) / 2, d, 0.105 - 0.006 * k, 0.15, 0.09, 0.0, 7, detail < 0.8)
        at = nxt
    c.m = base
    for k in range(6):
        t = (k + 1.6) / n
        o = way(t)
        big = (0.62, 0.84, 1.0, 1.0, 0.90, 0.70)[k]
        for s in (-1, 1):
            pts = [(0.07 * s, 0, 0.0), (0.30 * s * (0.6 + 0.4 * big), -0.02, 0.0), (0.46 * s * big, -0.03, -0.26 * big), (0.45 * s * big, -0.07, -0.56 * big), (0.26 * s * big, -0.14, -0.86 * big)]
            c.tube([tuple(o + Vector(p)) for p in pts], [0.05, 0.058, 0.058, 0.052, 0.030], IVORY, 5, up=(0, 1, 0), steps=2 if detail > 0.8 else 1)
    return at, d


def bone_tail(c, base, count=11, bend=0.0, long=1.9, fall=-0.34, simple=False):
    """From the hips (origin) backwards (+Y), falling a little; bend = to the side at the end."""
    at, way = Vector((0, 0, 0)), Vector((0, 1, fall)).normalized()
    size = 1.0
    total = sum(0.89 ** k for k in range(count)) + 1.2 * 0.89 ** count
    for k in range(count):
        step = long / total * size
        r = 0.150 * size ** 1.1
        nxt = at + way * step
        vertebra(c, base, (at + nxt) / 2, way, r, step * 0.94, 0.17 * size, 0.15 * size if k < 8 else 0.0, 8 if k < 4 else 7 if k < 7 else 6, simple)
        at = nxt
        size *= 0.89
        t = k / count
        way = (way + Vector((bend * (0.10 + 0.5 * t * t), 0, 0.05 + 0.06 * t))).normalized()
    along(c, base, at, way)
    c.lathe([(0.10 * size, 0), (0.12 * size, 0.03), (0.07 * size, 0.6 * long / total * size), (0.0, 1.3 * long / total * size)], IVORY, 6, sharp=80, caps=False)
    c.m = base


def bone_leg(c, base, detail=1.0):
    """The hip at z = 1.55, the foot on the ground, the knee to the front."""
    c.m = base
    thigh = melt(0.09, rod((0, 0.02, 1.42), (0, -0.20, 0.92), 0.095, 0.105), ell((0.05, 0.03, 1.49), (0.125, 0.12, 0.12)), ell((-0.09, 0.05, 1.44), (0.10, 0.11, 0.11)),
                 ell((0.075, -0.21, 0.87), (0.11, 0.13, 0.12)), ell((-0.075, -0.21, 0.87), (0.11, 0.13, 0.12)))
    c.piece(skin(thigh, (-0.3, -0.45, 0.66), (0.3, 0.26, 1.70), 0.045, int(250 * detail), IVORY))
    c.ball((0, -0.35, 0.80), 0.075, IVORY, 7, 5)
    shin = melt(0.06, rod((0.02, -0.17, 0.70), (0.02, 0.10, 0.36), 0.085, 0.075), ell((0, -0.18, 0.72), (0.15, 0.12, 0.09)), ell((0, 0.11, 0.34), (0.125, 0.10, 0.085)))
    c.piece(skin(shin, (-0.25, -0.4, 0.2), (0.25, 0.3, 0.88), 0.042, int(190 * detail), IVORY))
    c.tube([(-0.10, -0.08, 0.66), (-0.14, 0.06, 0.50), (-0.10, 0.14, 0.36)], [0.032, 0.026, 0.034], IVORY, 5)
    for s in (-1, 0, 1):  # toes: a long bone, two short ones, a claw
        a, b = Vector((0.075 * s, 0.07, 0.27)), Vector((0.15 * s, -0.10, 0.10))
        d = Vector((0.42 * s, -1, 0)).normalized()
        c.tube([a, (a + b) / 2, b], [0.058, 0.044, 0.062], IVORY, 6)
        c.ball(tuple(b), 0.070, IVORY, 6, 4 if detail > 0.8 else 3)
        e = b + d * 0.17
        e.z = 0.075
        c.tube([b, (b + e) / 2, e], [0.056, 0.045, 0.058], IVORY, 6)
        c.ball(tuple(e), 0.060, IVORY, 6, 4 if detail > 0.8 else 3)
        f = e + d * 0.20
        f.z = 0.012
        c.tube([e + d * 0.03, e + d * 0.11 + Vector((0, 0, 0.015)), f], [0.052, 0.040, 0.004], IVORY_LIGHT, 6, caps=False)


def bone_arm(c, base):
    """A tiny arm: the shoulder at the origin, forward and down."""
    c.m = base
    c.tube([(0, 0, 0), (0, 0.06, -0.10), (0, 0.10, -0.20)], [0.052, 0.034, 0.048], IVORY, 6)
    c.ball((0, 0.10, -0.21), 0.05, IVORY, 6, 4)
    c.tube([(0, 0.10, -0.21), (0, -0.02, -0.26), (0, -0.12, -0.28)], [0.042, 0.028, 0.040], IVORY, 6)
    for s in (-1, 1):
        c.tube([(0.02 * s, -0.11, -0.28), (0.05 * s, -0.20, -0.29), (0.05 * s, -0.27, -0.35)], [0.026, 0.024, 0.004], IVORY_LIGHT, 5, caps=False)


def single(bone, size, turn=-math.pi / 2, tilt=0.0, at=(0, 0, 0), name="Bone"):
    """One bone as a treasure: across, resting on the ground, its middle in the origin."""
    c = Clay(bony)
    bone(c, Matrix.Rotation(turn, 4, "Z") @ Matrix.Rotation(tilt, 4, "X") @ Matrix.Diagonal((size, size, size, 1)))
    pts = [p for f in c.faces for p in f[0]]
    low, high = [min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)]
    move = Vector((-(low[0] + high[0]) / 2, -(low[1] + high[1]) / 2, -low[2]))
    c.faces = [([p + move for p in f[0]], *f[1:]) for f in c.faces]
    made(name, [c.part()])


def skull():
    single(bone_skull, 1.28)


def ribs():
    single(bone_ribs, 1.12)


def tail():
    single(lambda c, b: bone_tail(c, b, 12, bend=0.55, long=2.1), 1.0, math.pi / 2, 0.10)


def leg():
    single(bone_leg, 1.05, -math.pi / 3)


def skeleton():
    """4.5 m from the nose to the tail, looks to -Y; the plinth 4.7 x 1.5 m is 0.18 m high."""
    lift = 0.18
    c = Clay(daylight)
    c.box((0, 0, 0.07), (1.50, 4.70, 0.14), "#b98a5a", 0.04, "#d5a873", skip=("-z",))
    c.box((0, 0, 0.15), (1.36, 4.56, 0.06), "#e9dcc0", 0.02, "#f6ecd6", skip=("-z",))
    for x, y, z in ((0, -0.62, 1.72), (0, 1.25, 1.72)):  # thin steel rods which hold it
        c.stick((x, y, lift), (x, y, z), 0.028, STEEL_DARK, 6)
    made("Plinth", [c.part()])
    hip = Vector((0, 0.52, 1.72 + lift))
    size = Matrix.Diagonal((0.92, 0.92, 0.92, 1))
    c = Clay(bony)
    base = Matrix.Translation(hip) @ size
    end, d = bone_ribs(c, base, 0.7, neck=3)
    for s in (-1, 1):  # the hips
        c.m = base
        c.tube([(0.05 * s, -0.12, 0.02), (0.15 * s, 0.0, 0.05), (0.13 * s, 0.24, 0.0)], [0.05, 0.12, 0.05], IVORY, 6)
        c.tube([(0.14 * s, 0.0, 0.0), (0.12 * s, -0.16, -0.36)], [0.06, 0.035], IVORY, 5)
    made("Ribs", [c.part()], tuple(hip))
    c = Clay(bony)
    at = base @ Vector(end)
    bone_skull(c, Matrix.Translation(at + Vector((0, 0.06, 0.02))) @ Matrix.Rotation(0.10, 4, "X") @ Matrix.Diagonal((0.98, 0.98, 0.98, 1)), 0.57)
    made("Skull", [c.part()], tuple(at))
    c = Clay(bony)
    bone_tail(c, base @ Matrix.Translation((0, 0.05, 0.0)), 9, 0.10, 1.80, -0.24, True)
    made("Tail", [c.part()], tuple(hip))
    c = Clay(bony)
    for s, y in ((-1, 0.10), (1, -0.12)):
        bone_leg(c, Matrix.Translation((0.27 * s, hip.y + y * 0.3, lift)) @ Matrix.Rotation(0.0, 4, "Z") @ Matrix.Diagonal((s * 1.0, 1.0, (hip.z - lift) / 1.60, 1)), 0.55)
    made("Legs", [c.part()], (0, hip.y, lift))
    c = Clay(bony)
    for s in (-1, 1):
        bone_arm(c, Matrix.Translation((0.27 * s, -0.66, 1.66)) @ Matrix.Diagonal((1.25, 1.25, 1.25, 1)))
    made("Arms", [c.part()], (0, -0.62, 1.66))


# --- treasures ---

def coin(c, at, turn, r=0.12, thick=0.035):
    """A coin with a fish on both sides, its face along z."""
    c.at(at, turn)
    c.lathe([(r, -thick / 2), (r, thick / 2)], GOLD_DARK, 10, caps=False, kind="shine")
    for s in (-1, 1):
        c.lathe([(r, thick / 2), (r * 0.76, thick / 2 * 0.7)] if s > 0 else [(r * 0.76, -thick / 2 * 0.7), (r, -thick / 2)], GOLD_LIGHT, 10, caps=False, kind="shine")
        z = thick * 0.35 * s
        c.face([(r * 0.77 * math.cos(TAU * k / 10), r * 0.77 * math.sin(TAU * k / 10), z) for k in range(10)], GOLD, out=(0, 0, s), kind="shine")
        if s > 0:
            z += 0.004
            c.face([(r * (0.40 * math.cos(TAU * k / 7) - 0.10), r * 0.27 * math.sin(TAU * k / 7), z) for k in range(7)], "#cf8516", out=(0, 0, s), kind="shine")
            c.face([(r * 0.18, 0, z), (r * 0.58, -r * 0.26, z), (r * 0.48, 0, z), (r * 0.58, r * 0.26, z)], "#cf8516", out=(0, 0, s), kind="shine")


def chest():
    """1.1 m wide, open, full of coins."""
    def wood(p, n, c):
        s = math.sin(p.x * 4 + p.z * 38 + p.y * 9)
        return daylight(p, n, mix(c, WOOD_LIGHT if s > 0 else WOOD_DARK, 0.20 * abs(s)))
    w, d, h = 1.06, 0.70, 0.50
    c = Clay(wood)
    c.box((0, 0, h / 2 + 0.02), (w, d, h), WOOD, 0.0, skip=("+z",))
    for turn, half, long in ((0, d / 2, w), (math.pi, d / 2, w), (math.pi / 2, w / 2, d), (-math.pi / 2, w / 2, d)):
        c.at(turn=(0, 0, turn))
        for z in (0.19, 0.35):  # gaps between the boards
            c.face([(-long / 2, -half - 0.003, z), (long / 2, -half - 0.003, z), (long / 2, -half - 0.003, z + 0.016), (-long / 2, -half - 0.003, z + 0.016)], "#5b3119", out=(0, -1, 0))
        c.box((0, -half - 0.01, h), (long + 0.05, 0.07, 0.10), GOLD, 0.02, GOLD_LIGHT, kind="shine")
        c.box((0, -half - 0.01, 0.05), (long + 0.05, 0.06, 0.10), GOLD, 0.02, GOLD_LIGHT, kind="shine")
        c.box((-long / 2 - 0.0, -half, h / 2), (0.11, 0.11, h), GOLD, 0.02, GOLD_LIGHT, kind="shine")
    c.at()
    c.box((0, -d / 2 - 0.05, h - 0.03), (0.20, 0.05, 0.22), GOLD, 0.02, GOLD_LIGHT, kind="shine")
    c.at((0, -d / 2 - 0.078, 0)).plate(disc(0, h - 0.01, 0.03, 8), (), 0, "#4a2a16").plate([(-0.012, h - 0.10), (0.012, h - 0.10), (0.012, h - 0.02), (-0.012, h - 0.02)], (), 0, "#4a2a16")
    # the lid, thrown open: a half round, hinges at the back edge
    c.at((0, d / 2, h + 0.05), (-1.02, 0, 0))
    n = 8
    r = d / 2 + 0.01
    ring = [(-r + r * math.cos(math.pi * k / n), 0.05 + 0.80 * r * math.sin(math.pi * k / n)) for k in range(n + 1)]  # (y, z)

    def shell(x0, x1, grow_, color, kind, inside=None):
        q = [((y + r) * grow_ - r, (z - 0.05) * grow_ + 0.05) for y, z in [(0, 0.0), *ring, (-2 * r, 0.0)]]
        for i in range(len(q) - 1):
            (a, b), (e, f) = q[i], q[i + 1]
            na, nb = ((a + r), (b - 0.05) * 1.2), ((e + r), (f - 0.05) * 1.2)
            c.face([(x0, a, b), (x1, a, b), (x1, e, f), (x0, e, f)], color, [(0, *na), (0, *na), (0, *nb), (0, *nb)], kind=kind)
        core = [((y + r) * 0.88 - r, (z - 0.05) * 0.86 + 0.05) for y, z in [(0, 0.0), *ring, (-2 * r, 0.0)]]
        for x, s in ((x0, -1), (x1, 1)):
            if inside:
                c.face([(x, y, z) for y, z in q], color, out=(s, 0, 0), kind=kind)
            else:
                for i in range(len(q) - 1):
                    c.face([(x, *q[i]), (x, *q[i + 1]), (x, *core[i + 1]), (x, *core[i])], color, out=(s, 0, 0), kind=kind)
        if inside:
            m = [((y + r) * 0.88 - r, (z - 0.05) * 0.86 + 0.05) for y, z in [(0, 0.0), *ring, (-2 * r, 0.0)]]
            for i in range(len(m) - 1):
                (a, b), (e, f) = m[i], m[i + 1]
                c.face([(x0 + 0.05, a, b), (x1 - 0.05, a, b), (x1 - 0.05, e, f), (x0 + 0.05, e, f)], inside, [(0, -a - r, -b), (0, -a - r, -b), (0, -e - r, -f), (0, -e - r, -f)])
            low = m[0][1]
            for x, s in ((x0 + 0.05, 1), (x1 - 0.05, -1)):
                c.face([(x, y, z) for y, z in m], inside, out=(s, 0, 0))
            c.face([(x0, 0, low), (x1, 0, low), (x1, m[0][0], low), (x0, m[0][0], low)], GOLD, out=(0, 0, -1), kind="shine")
            c.face([(x0, -2 * r, low), (x1, -2 * r, low), (x1, m[-1][0], low), (x0, m[-1][0], low)], GOLD, out=(0, 0, -1), kind="shine")
            for x, e in ((x0, x0 + 0.05), (x1, x1 - 0.05)):
                c.face([(x, 0, low), (e, 0, low), (e, -2 * r, low), (x, -2 * r, low)], GOLD, out=(0, 0, -1), kind="shine")
    shell(-w / 2, w / 2, 1.0, WOOD, "soft", "#6b3b20")
    for x in (-w / 2 + 0.05, 0.0, w / 2 - 0.05):
        shell(x - 0.055, x + 0.055, 1.06, GOLD, "shine")
    c.box((0, -2 * r - 0.03, 0.0), (0.18, 0.05, 0.20), GOLD, 0.02, GOLD_LIGHT, kind="shine")
    c.at().face([(-w / 2, -d / 2, h - 0.10), (w / 2, -d / 2, h - 0.10), (w / 2, d / 2, h - 0.10), (-w / 2, d / 2, h - 0.10)], GOLD_DARK, out=(0, 0, 1), kind="shine")
    for x0, y0, x1, y1 in ((-w, -d, w, -d), (w, -d, w, d), (w, d, -w, d), (-w, d, -w, -d)):
        c.face([(x0 / 2, y0 / 2, h - 0.12), (x1 / 2, y1 / 2, h - 0.12), (x1 / 2, y1 / 2, h + 0.03), (x0 / 2, y0 / 2, h + 0.03)], WOOD_DARK, out=(-x0 - x1, -y0 - y1, 0))
    # the heap of coins
    c.at((0, 0, h - 0.02)).ball((0, 0, -0.04), (w / 2 - 0.04, d / 2 - 0.04, 0.20), "#dc981f", 10, 3, "shine", low=0.5, high=0.98)
    rng = random.Random(4)
    for k in range(15):
        a, t = k * 2.4, math.sqrt((k + 0.4) / 15)
        x, y = 0.43 * t * math.cos(a), 0.24 * t * math.sin(a)
        coin(c, (x, y, h + 0.17 - 0.16 * t * t), (0.5 * y / 0.25 * -0.6 + 0.45 + rng.uniform(-0.2, 0.2), 0.5 * x / 0.45 + rng.uniform(-0.2, 0.2), rng.uniform(-0.7, 0.7)), 0.115)
    coin(c, (0.44, -0.55, 0.025), (0.0, 0.05, 0.3))
    coin(c, (0.62, -0.42, 0.045), (0.25, 0.2, 1.0))
    made("Chest", [c.part()])


def crystals():
    """1.2 m high, on a ring of stones."""
    rng = random.Random(3)
    c = Clay(daylight)
    for k in range(9):
        a = TAU * k / 9 + 0.2
        r = 0.44 if k % 2 else 0.40
        stone(c, (r * math.cos(a), r * math.sin(a) * 0.85, 0.07), (0.20, 0.16, 0.12 + 0.03 * (k % 3)), "#8d8894" if k % 2 else "#a19ba3", rng)
    stone(c, (0, 0, 0.08), (0.42, 0.36, 0.13), "#7d7884", rng)
    blue, violet, pink = ("#4fb2f2", "#b8ecff"), ("#8f7df0", "#b6e2ff"), ("#ea6fd2", "#ffd0f2")

    def gem(at, way, long, wide, colors, turn=0.0):
        along(c, Matrix.Identity(4), at, way, 1.0, (0.2, -1, 0.1))
        n = 6
        ring = [[(wide * k * math.cos(TAU * i / n + turn), wide * k * math.sin(TAU * i / n + turn), z * long) for i in range(n)] for k, z in ((0.72, 0.0), (1.0, 0.70))]
        lows, highs = colors
        for i in range(n):
            j = (i + 1) % n
            side = mix(lows, "#ffffff", 0.05 + 0.28 * (i % 3 == 0))
            c.face([ring[0][i], ring[0][j], ring[1][j], ring[1][i]], [mix(side, "#5a4bc0", 0.30), mix(side, "#5a4bc0", 0.30), mix(side, highs, 0.55), mix(side, highs, 0.55)], kind="shine")
            c.face([ring[1][i], ring[1][j], (0, 0, long)], [mix(side, highs, 0.6), mix(side, highs, 0.6), "#ffffff"] if i % 2 else [highs, highs, mix(highs, lows, 0.25)], kind="shine")
        c.at()
    gem((0, 0.05, 0.05), (0, 0.05, 1), 1.18, 0.20, violet, 0.3)
    gem((-0.14, 0.0, 0.05), (-0.42, 0.05, 1), 0.92, 0.155, blue)
    gem((0.16, 0.02, 0.05), (0.46, 0.08, 1), 0.96, 0.155, pink)
    gem((0.10, -0.16, 0.05), (0.10, -0.24, 1), 0.66, 0.13, blue, 0.2)
    gem((-0.12, -0.18, 0.05), (-0.20, -0.32, 1), 0.60, 0.12, pink, 0.1)
    gem((0.30, -0.10, 0.05), (0.95, -0.35, 1), 0.56, 0.10, blue)
    gem((-0.28, -0.08, 0.05), (-1.05, -0.30, 1), 0.54, 0.10, pink)
    gem((0.02, 0.24, 0.05), (0.15, 0.55, 1), 0.72, 0.14, blue)
    for x, y, col, long in ((0.0, -0.36, blue, 0.26), (0.22, -0.32, pink, 0.24), (-0.26, -0.32, blue, 0.22), (-0.36, 0.20, violet, 0.3), (0.36, 0.22, violet, 0.3)):
        gem((x, y, 0.08), (x * 0.9, y * 0.8, 1), long, 0.065, col)
    made("Crystals", [c.part()])


def stone(c, at, size, color, rng, count=16):
    """A stone with flat sides."""
    import bmesh
    bm = bmesh.new()
    for k in range(count):
        z = 1 - 2 * (k + 0.5) / count
        a = k * 2.399963
        r = math.sqrt(1 - z * z)
        q = Vector((r * math.cos(a), r * math.sin(a), z)) * rng.uniform(0.92, 1.08)
        bm.verts.new((q.x * size[0], q.y * size[1], q.z * size[2]))
    bmesh.ops.convex_hull(bm, input=bm.verts)
    old = c.m
    c.m = old @ Matrix.Translation(at)
    for f in bm.faces:
        c.face([v.co for v in f.verts], mix(color, "#ffffff", rng.uniform(0.0, 0.14)), out=f.calc_center_median())
    c.m = old
    bm.free()


def crown():
    """Radius 0.52 m, eight points, some earth in it."""
    c = Clay(daylight)
    n = 8
    r0, r1, r2 = 0.46, 0.48, 0.565
    band = 0.26
    c.lathe([(r0 + 0.02, 0.0), (r0 + 0.05, 0.03), (r0 + 0.05, 0.08), (r0 + 0.015, 0.10), (r1 + 0.01, band - 0.03), (r1 + 0.03, band), (r1 + 0.03, band + 0.03), (r1, band + 0.05)],
            [GOLD_DARK, GOLD_LIGHT, GOLD, GOLD, GOLD, GOLD_LIGHT, GOLD_LIGHT], 24, caps=False, kind="shine", sharp=60)
    c.lathe([(r1 - 0.03, band + 0.05), (r0 - 0.02, 0.0)], GOLD_DARK, 24, caps=False, kind="shine")
    c.lathe([(r1, band + 0.05), (r1 - 0.03, band + 0.05)], GOLD_LIGHT, 24, caps=False, kind="shine")
    for k in range(n):
        a = TAU * k / n - math.pi / 2
        half = TAU / n / 2
        tall = 0.64
        out = lambda t, r: (r * math.cos(a + t), r * math.sin(a + t))  # noqa: E731,B023
        z0 = band + 0.04
        rows = [(z0, 1.0, r1), (z0 + 0.10, 0.52, r1 + 0.03), (z0 + 0.24, 0.24, r1 + 0.075), (tall, 0.05, r2)]
        for i in range(3):
            (za, wa, ra), (zb, wb, rb) = rows[i], rows[i + 1]
            for shift, sign, col in ((0.0, 1, GOLD), (-0.03, -1, GOLD_DARK)):
                p = [(*out(-half * wa, ra + shift), za), (*out(half * wa, ra + shift), za), (*out(half * wb, rb + shift), zb), (*out(-half * wb, rb + shift), zb)]
                nn = [Vector((q[0], q[1], -0.15)) * sign for q in p]
                c.face(p, [col, col, mix(col, GOLD_LIGHT, 0.5), mix(col, GOLD_LIGHT, 0.5)] if sign > 0 else col, nn, kind="shine")
            for s in (-1, 1):
                p = [(*out(s * half * wa, ra), za), (*out(s * half * wa, ra - 0.03), za), (*out(s * half * wb, rb - 0.03), zb), (*out(s * half * wb, rb), zb)]
                c.face(p, GOLD_LIGHT, out=(-math.sin(a) * s, math.cos(a) * s, 0.6), kind="shine")
        x, y = out(0, r2)
        c.at().ball((x, y, tall + 0.03), 0.055, GOLD_LIGHT, 8, 6, "shine")
        # jewels
        g = (r0 + 0.045)
        for t, color, size in ((0.0, ("#e6397a", "#33b56b", "#3f8fe8", "#e6397a", "#33b56b", "#a24fe0", "#3f8fe8", "#33b56b")[k], 0.052), (half, "#4aa5ee" if k % 2 else "#ef5a86", 0.026)):
            c.at((*out(t, g), 0.165), (0, 0, a + t + math.pi / 2))
            ring = [(size * 0.85 * math.cos(TAU * i / 6), 0, size * 1.15 * math.sin(TAU * i / 6)) for i in range(6)]
            for i in range(6):
                p, q = ring[i], ring[(i + 1) % 6]
                c.face([p, q, (q[0] * 0.5, -size * 0.55, q[2] * 0.5), (p[0] * 0.5, -size * 0.55, p[2] * 0.5)], mix(color, "#ffffff", 0.10 + 0.25 * (i in (1, 2))), out=(p[0] + q[0], -size, p[2] + q[2]), kind="shine")
            c.face([(q[0] * 0.5, -size * 0.55, q[2] * 0.5) for q in ring], mix(color, "#ffffff", 0.3), out=(0, -1, 0), kind="shine")
            c.at()
    rng = random.Random(8)
    c.face([(0.45 * math.cos(TAU * k / 12), 0.45 * math.sin(TAU * k / 12), 0.10) for k in range(12)], "#6b4730", out=(0, 0, 1))
    for x, y, z, r in ((-0.15, 0.10, 0.10, 0.26), (0.20, 0.05, 0.08, 0.22), (0.0, -0.15, 0.06, 0.24)):
        stone(c, (x, y, z), (r, r * 0.9, r * 0.7), EARTH, rng, 14)
    for x, y, r in ((0.36, -0.40, 0.13), (0.50, -0.26, 0.09), (-0.44, -0.36, 0.08), (0.56, -0.44, 0.05), (-0.58, -0.10, 0.06)):
        stone(c, (x, y, r * 0.35), (r, r, r * 0.6), "#8a603e", rng, 12)
    made("Crown", [c.part()])


def fossil():
    """A big spiral shell in a stone, 1.2 m, standing; the shell looks to -Y."""
    c = Clay(daylight)
    rng = random.Random(5)
    n = 9
    rim = [(0.60 * rng.uniform(0.93, 1.04) * math.cos(TAU * k / n + 0.35), 0.58 + 0.60 * rng.uniform(0.93, 1.02) * math.sin(TAU * k / n + 0.35)) for k in range(n)]
    low = min(z for _, z in rim)
    rim = [(x, z - low) for x, z in rim]
    rows = [(0.78, -0.20), (1.0, -0.04), (0.97, 0.12), (0.70, 0.22)]  # (size, y)
    mid = (0.0, sum(z for _, z in rim) / n)

    def at(k, i):
        s, y = rows[i]
        x, z = rim[k % n]
        return (mid[0] + (x - mid[0]) * s, y, mid[1] + (z - mid[1]) * s)
    for i in range(3):
        for k in range(n):
            p = [at(k, i), at(k + 1, i), at(k + 1, i + 1), at(k, i + 1)]
            m = sum((Vector(q) for q in p), Vector()) / 4 - Vector((0, 0, mid[1]))
            tone = mix("#a5a6a3", "#ffffff" if (k + i) % 2 else "#6f7274", 0.16)
            c.face([p[0], p[1], p[2]], tone, out=m)
            c.face([p[0], p[2], p[3]], mix(tone, "#7f8285", 0.12), out=m)
    c.face([at(k, 3) for k in range(n)], "#8f9190", out=(0, 1, 0))
    big = 0.41
    hole = disc(0, 0, big * 1.04, 16)
    c.at((mid[0], 0, mid[1]))
    front = [(at(k, 0)[0] - mid[0], at(k, 0)[2] - mid[1]) for k in range(n)]
    c.plate(front, [hole], -0.20, "#b7b8b4")
    c.wall(hole, -0.20, -0.10, ("#8b8a84", "#6d675f"), inside=True)
    c.plate(hole, (), -0.10, "#85796a")
    pts, rad, col = [], [], []
    turns, count = 2.6, 40
    for k in range(count + 1):
        t = k / count
        a = TAU * turns * t + 2.6
        r = 0.045 + 0.255 * t ** 1.35
        pts.append((r * math.cos(a), -0.165 - 0.045 * (1 - t), r * math.sin(a)))
        rad.append(0.026 + 0.092 * t ** 1.3)
        col.append("#f0dfba" if k % 2 else "#d8bd90")
    c.tube(pts, rad, col, 7, up=(0, 1, 0))
    made("Fossil", [c.part()])


# --- the building site ---

def cone():
    c = Clay(daylight)
    c.box((0, 0, 0.045), (0.70, 0.70, 0.09), ORANGE, 0.035, "#ff9447", skip=("-z",))
    r = lambda z: 0.255 - (z - 0.08) / 0.82 * 0.17  # noqa: E731
    z = [0.08, 0.26, 0.42, 0.58, 0.73, 0.88]
    c.lathe([(0.30, 0.08)] + [(r(q), q) for q in z] + [(r(0.88) - 0.015, 0.90), (0.055, 0.90)], [ORANGE_DARK, ORANGE, WHITE, ORANGE, WHITE, ORANGE, "#ff9447", "#ff9447"], 14, caps=False)
    c.lathe([(0.055, 0.90), (0.05, 0.80), (0.0, 0.80)], "#8e3d10", 14, caps=False)
    made("Cone", [c.part()])


def barrier():
    """2.4 m wide, 1.05 m high, the lamp (Glow) is a node of its own."""
    c = Clay(daylight)
    w, z0, z1 = 1.2, 0.52, 0.86
    c.box((0, 0, (z0 + z1) / 2), (2 * w, 0.14, z1 - z0), WHITE, 0.0)
    for s in (-1, 1):
        c.at(turn=(0, 0, 0 if s < 0 else math.pi)).bands(rect(-w, z0, w, z1), 0.70, 0.235, (ORANGE, WHITE), -0.074)
        c.at().face([(s * (w + 0.003), -0.07, z0), (s * (w + 0.003), 0.07, z0), (s * (w + 0.003), 0.07, z1), (s * (w + 0.003), -0.07, z1)], ORANGE, out=(s, 0, 0))
    c.at()
    c.face([(-w, -0.07, z1 + 0.003), (w, -0.07, z1 + 0.003), (w, 0.07, z1 + 0.003), (-w, 0.07, z1 + 0.003)], "#ff9447", out=(0, 0, 1))
    for x in (-0.86, 0.86):
        for s in (-1, 1):
            c.box((x, s * 0.19, 0.33), (0.13, 0.10, 0.72), STEEL, 0.02, STEEL_LIGHT, turn=(s * 0.26, 0, 0))
        c.box((x, 0, 0.24), (0.10, 0.36, 0.09), STEEL_DARK, 0.0)
    c.box((-0.86, 0, 0.93), (0.17, 0.17, 0.14), STEEL, 0.03, STEEL_LIGHT, skip=("-z",))
    c.box((0.86, 0, 0.90), (0.30, 0.22, 0.08), STEEL, 0.02, STEEL_LIGHT, skip=("-z",))
    body = made("Body", [c.part()])
    g = Clay()
    g.at((0.86, 0, 1.10), (math.pi / 2, 0, 0))
    g.lathe([(0.10, -0.085), (0.165, -0.07), (0.175, 0.0), (0.165, 0.07), (0.10, 0.085)], ["#f58a1c", "#e8720f", "#e8720f", "#f58a1c"], 14, caps=False, kind="glow")
    for s in (-1, 1):
        g.lathe([(0.10, 0.085 * s), (0.055, 0.115 * s), (0.0, 0.125 * s)][::s], ["#ffb02e", "#ffe88a"][::s], 14, caps=False, kind="glow")
    made("Glow", [g.part()], (0.86, 0, 0.94), body)


def firework():
    """The red ball with golden stars, radius 0.38 m, its middle in the origin."""
    c = Clay(lambda p, n, col: mix(mix(col, "#7a1030", 0.35 * smooth(0.2, -1.0, n.z)), "#ff9a8a", 0.25 * smooth(0.3, 1.0, n.z * 0.8 - n.y * 0.4)))
    r = 0.38
    c.ball((0, 0, 0), r, "#e23a3a", 18, 12, "shine")
    dirs = [(0.0, -1.0, 0.0), (0.75, -0.62, 0.45), (-0.80, -0.55, 0.42), (0.66, -0.55, -0.62), (-0.60, -0.60, -0.62), (0.98, 0.35, -0.15), (-0.98, 0.35, -0.12), (0.45, 0.80, 0.50), (-0.45, 0.80, 0.45), (0.0, 0.88, -0.45), (0, 0.1, -1)]
    for k, d in enumerate(dirs):
        z = Vector(d).normalized()
        x = z.cross(Vector((0.1, 0.2, 1))).normalized()
        y = z.cross(x)
        size = 0.145 if k == 0 else 0.10
        ring = []
        for i in range(10):
            a, q = TAU * i / 10 + 0.3 * k + (math.pi / 2 if k == 0 else 0), size * (1 if i % 2 == 0 else 0.46)
            ring.append((z * r + x * math.cos(a) * q + y * math.sin(a) * q).normalized())
        for i in range(10):
            a, b = ring[i], ring[(i + 1) % 10]
            c.face([z * (r + 0.006), a * (r + 0.004), b * (r + 0.004)], ["#ffd75a", "#f6b52c", "#f6b52c"], [z, a, b], kind="shine")
    c.at(turn=(0.12, 0.30, 0))
    c.lathe([(0.125, 0.34), (0.125, 0.45), (0.105, 0.47), (0.075, 0.47), (0.065, 0.42), (0.0, 0.42)], ["#d23238", "#f06058", "#f06058", "#8e1c2a", "#8e1c2a"], 12, caps=False, kind="shine")
    c.tube([(0, 0, 0.42), (0.02, 0, 0.54), (0.10, 0, 0.62), (0.20, 0, 0.64)], 0.026, ["#d9b27a", "#b98d55"] * 2, 6, steps=2)
    for a in (-0.5, 0.0, 0.5):
        c.stick((0.19, 0, 0.64), (0.28, 0.09 * a, 0.65 + 0.09 * a), 0.013, "#efd09a", 4, 0.004)
    made("Ball", [c.part()])


def helmet():
    """A hat for a penguin: the inner radius at the rim is 0.36 m, the origin is in the middle of the lower rim; the visor to -Y."""
    c = Clay(daylight)
    y, dark, pale = "#fb8c1e", "#d96c0c", "#ffb04c"
    n, h, r = 20, 0.33, 0.385
    dome = [(r * math.cos(t), 0.03 + h * math.sin(t)) for t in (0.0, 0.32, 0.66, 1.0, 1.30, math.pi / 2)]
    dome[-1] = (0.0, dome[-1][1])
    c.lathe(dome, y, n, caps=False, kind="shine", sharp=80)
    c.lathe([(0.0, 0.31), (0.24, 0.25), (0.35, 0.12), (0.36, 0.0)], "#8a4a1a", n, caps=False, sharp=80)

    def brim(a, k):
        front = max(0.0, -math.sin(a)) ** 2
        q = 0.445 + 0.115 * front if k else 0.36
        return (q * math.cos(a), q * math.sin(a), (0.035 - 0.05 * front) if k else 0.0)
    for i in range(n):
        a, b = TAU * i / n, TAU * (i + 1) / n
        up = Vector((0, 0, 1))
        p = [(r * math.cos(a), r * math.sin(a), 0.055), (r * math.cos(b), r * math.sin(b), 0.055), brim(b, 1), brim(a, 1)]
        c.face(p, [y, y, pale, pale], [up, up, up + Vector(p[2]) * 0.8, up + Vector(p[3]) * 0.8], kind="shine")
        q = [Vector(p[3]), Vector(p[2]), Vector(p[2]) - up * 0.03, Vector(p[3]) - up * 0.03]
        c.face(q, y, [q[0] * 1, q[1] * 1, q[1] * 1, q[0] * 1], kind="shine")
        c.face([q[3], q[2], brim(b, 0), brim(a, 0)], dark, out=(0, 0, -1), kind="shine")
    for x, w, grow_ in ((0.0, 0.055, 1.055), (-0.17, 0.028, 1.035), (0.17, 0.028, 1.035)):  # ribs from the front to the back
        s = math.sqrt(1 - (x / r) ** 2)
        row = []
        for k in range(9):
            t = math.pi * (0.06 + 0.88 * k / 8)
            row.append((-r * s * grow_ * math.cos(t), 0.03 + h * s * grow_ * math.sin(t), -math.cos(t), math.sin(t)))
        for k in range(8):
            (y0, z0, a0, b0), (y1, z1, a1, b1) = row[k], row[k + 1]
            c.face([(x - w, y0, z0), (x + w, y0, z0), (x + w, y1, z1), (x - w, y1, z1)], pale, [(0, a0, b0), (0, a0, b0), (0, a1, b1), (0, a1, b1)], kind="shine")
            for q in (-1, 1):
                c.face([(x + q * w, y0, z0), (x + q * w, y1, z1), (x + q * (w + 0.02), y1 * 0.93, 0.03 + (z1 - 0.03) * 0.93), (x + q * (w + 0.02), y0 * 0.93, 0.03 + (z0 - 0.03) * 0.93)], y, out=(q, a0 * 0.3, b0 * 0.3), kind="shine")
    for a in (0.0, 0.62, math.pi - 0.62, math.pi, -0.62, math.pi + 0.62):  # small clips
        c.at((r * math.cos(a), r * math.sin(a), 0.09), (0, 0, a + math.pi / 2)).box((0, 0, 0), (0.09, 0.05, 0.09), pale, 0.015, skip=("+y",), kind="shine")
    made("Helmet", [c.part()])


def hook():
    """The block of a crane with its hook, 0.9 m, the origin at the top (the rope)."""
    c = Clay(daylight)
    shape = [(-0.15, -0.02), (-0.20, -0.10), (-0.17, -0.42), (-0.11, -0.50), (0.11, -0.50), (0.17, -0.42), (0.20, -0.10), (0.15, -0.02)]
    c.block(shape, -0.10, 0.10, "#ffc42e", "#e8a01c", front=False, back=False)
    for s in (0, 1):
        c.at(turn=(0, 0, math.pi * s)).bands(shape, -0.62, 0.085, ("#ffc42e", "#2f3038"), -0.10, shift=0.02)
    c.at()
    c.box((0, 0, -0.03), (0.20, 0.13, 0.08), "#e8a01c", 0.02)
    for s in (-1, 1):
        c.stick((s * 0.205, 0, -0.26), (s * 0.14, 0, -0.26), 0.05, STEEL_DARK, 8)
    c.stick((0, 0, -0.49), (0, 0, -0.57), 0.055, STEEL_DARK, 8)
    way = [(0, 0, -0.56), (0.0, 0, -0.63), (0.085, 0, -0.68), (0.115, 0, -0.76), (0.07, 0, -0.85), (-0.02, 0, -0.875), (-0.11, 0, -0.83), (-0.135, 0, -0.74)]
    c.tube(way, [0.042, 0.044, 0.050, 0.056, 0.058, 0.054, 0.042, 0.012], "#7d8898", 7, up=(0, 1, 0), steps=2, kind="shine")
    made("Hook", [c.part()])


def silo():
    """7 m tall; between its legs 3.7 m are free (x) and 3.9 m above the ground, all the way from the front to the back. Tip = the mouth."""
    c = Clay(daylight)
    yellow, pale, dark, blue = "#ffc233", "#ffdc72", "#e09a1c", "#3f9bdc"
    lx, ly = 2.12, 1.45
    for x in (-1, 1):
        for y in (-1, 1):
            c.box((x * lx, y * ly, 0.09), (0.66, 0.66, 0.18), "#b9bcc4", 0.05, "#d5d8de", skip=("-z",))
            c.box((x * lx, y * ly, 2.55), (0.34, 0.34, 4.8), blue, 0.05, "#69b6ea", skip=("-z", "+z"))
        a = math.atan2(2.9, 2 * ly)
        for s, off in ((-1, -0.05), (1, 0.05)):  # crosses only at the sides
            c.box((x * lx + off, 0, 2.5), (0.08, math.hypot(2.9, 2 * ly), 0.17), "#69b6ea", 0.0, turn=(s * a, 0, 0))
        c.box((x * lx, 0, 0.95), (0.16, 2 * ly - 0.3, 0.18), blue, 0.0)
    for y in (-1, 1):
        c.box((0, y * ly, 4.92), (2 * lx + 0.40, 0.36, 0.34), blue, 0.06, "#69b6ea")
    for x in (-1, 1):
        c.box((x * lx, 0, 4.92), (0.36, 2 * ly - 0.2, 0.34), blue, 0.06, "#69b6ea")
    r, n = 1.90, 24
    c.lathe([(0.42, 3.95), (0.42, 4.22), (0.50, 4.24), (r - 0.1, 5.0), (r, 5.12), (r, 6.30), (r + 0.10, 6.36), (r + 0.10, 6.60), (r - 0.04, 6.66), (r - 0.14, 6.60)],
            [STEEL_LIGHT, STEEL_LIGHT, dark, dark, yellow, pale, "#ff7d5a", "#ff9a7a", "#ff9a7a"], n, caps=False, sharp=35)
    for i in range(12):  # the mouth from below
        a, b = TAU * i / 12, TAU * (i + 1) / 12
        c.face([(0.42 * math.cos(a), 0.42 * math.sin(a), 3.95), (0.42 * math.cos(b), 0.42 * math.sin(b), 3.95), (0.34 * math.cos(b), 0.34 * math.sin(b), 4.10), (0.34 * math.cos(a), 0.34 * math.sin(a), 4.10)], "#4d5563", out=(0, 0, -1))
    c.face([(0.34 * math.cos(TAU * i / 12), 0.34 * math.sin(TAU * i / 12), 4.10) for i in range(12)], "#e0b86a", out=(0, 0, -1))
    c.lathe([(r - 0.14, 6.60), (r - 0.16, 6.45), (1.2, 6.72), (0.6, 6.95), (0.0, 7.05)], ["#c96a4c", "#e3bd78", "#edca88", "#f3d598"], n, caps=False, sharp=70)
    for s in (0, 1):  # a happy face in front and behind
        c.at(turn=(0, 0, math.pi * s))
        for x in (-0.62, 0.62):
            y = -math.sqrt(r * r - x * x)
            c.ball((x, y, 5.88), (0.20, 0.06, 0.25), WHITE, 12, 6, rot=(0, 0, math.asin(x / r)))
            c.ball((x * 0.96, y - 0.045, 5.86), (0.11, 0.05, 0.15), "#33343f", 10, 5, rot=(0, 0, math.asin(x / r)))
            c.ball((x * 0.96 - 0.035, y - 0.09, 5.93), (0.035, 0.02, 0.045), WHITE, 6, 4)
            c.ball((x * 1.62, -math.sqrt(r * r - (x * 1.62) ** 2), 5.52), (0.17, 0.04, 0.11), "#ff9a7a", 8, 4, rot=(0, 0, math.asin(x * 1.62 / r)))
        smile = [(0.44 * math.sin(t), -math.sqrt((r + 0.01) ** 2 - (0.44 * math.sin(t)) ** 2), 5.62 - 0.24 * math.cos(t)) for t in np.linspace(-1.35, 1.35, 8)]
        c.tube(smile, 0.045, "#8a4a20", 5, up=(0, 1, 0))
    c.at()
    for z in range(9):  # a ladder at the side
        c.stick((r + 0.38, -0.22, 0.6 + z * 0.62), (r + 0.38, 0.22, 0.6 + z * 0.62), 0.03, STEEL_LIGHT, 4, caps=False)
    for y in (-0.24, 0.24):
        c.stick((r + 0.38, y, 0.1), (r + 0.38, y, 6.2), 0.04, STEEL, 5)
        c.stick((r + 0.38, y, 6.1), (r - 0.02, y, 6.1), 0.04, STEEL, 5)
    body = made("Body", [c.part()])
    marker("Tip", (0, 0, 3.92), to=body)


def sign():
    """A small wooden stand with an empty board, 1.3 m."""
    def wood(p, n, c):
        s = math.sin(p.x * 3 + p.z * 24 + p.y * 9)
        return daylight(p, n, mix(c, WOOD_LIGHT if s > 0 else WOOD_DARK, 0.16 * abs(s)))
    c = Clay(wood)
    for x in (-0.40, 0.40):
        c.box((x, 0.03, 0.55), (0.11, 0.11, 1.10), WOOD, 0.025, WOOD_LIGHT)
        c.box((x, 0.02, 0.045), (0.16, 0.56, 0.09), WOOD_DARK, 0.02, WOOD)
        c.box((x, 0.18, 0.22), (0.08, 0.07, 0.42), WOOD_DARK, 0.0, turn=(0.62, 0, 0))
    c.shade = daylight
    c.box((0, -0.06, 0.84), (1.20, 0.08, 0.74), WOOD, 0.03, WOOD_LIGHT)
    c.box((0, -0.10, 0.84), (1.04, 0.03, 0.58), "#fbf1d8", 0.012, "#ffffff", skip=("+y",))
    c.snow((-0.05, -0.05, 1.20), (0.52, 0.08, 0.08), 1.0, 10, drip=0.08)
    for x in (-0.55, 0.55):
        for z in (0.54, 1.14):
            c.ball((x, -0.105, z), (0.022, 0.012, 0.022), STEEL, 6, 3)
    made("Sign", [c.part()])


THINGS = {f.__name__: f for f in (skull, ribs, tail, leg, skeleton, chest, crystals, crown, fossil, cone, barrier, firework, helmet, hook, silo, sign)}

if __name__ == "__main__":
    build(THINGS, EXTRA)
