"""The railway (docs/references/island_2.jpg): a wooden shelter, a lantern and a little steam train on a closed track round them."""
import math

import numpy as np
from mathutils import Matrix, Vector

from place_base import Land, beam, blob, box, ease, glow, material, tube, turned
from shapes import _object, _outwards, sheet

# The track is a stadium: two straight pieces (half length A) and two half circles (radius R) round (0, Z0). The same numbers are in train.gd.
A, R, Z0 = 1.5, 2.4, -0.55
LONG = 4 * A + 2 * math.pi * R


def along(o, at, axis):
    """An object made upright round the origin, laid so that its up looks along the axis (Blender directions)."""
    o.data.transform(Matrix.Translation(Vector(at)) @ Vector((0, 0, 1)).rotation_difference(Vector(axis)).to_matrix().to_4x4())
    return o


def extrude(name, outline, at, side, out, depth, mat):
    """A flat shape [(side, up), ...] standing at a point, so thick in the direction out (it begins at the point)."""
    side, out, at = np.array((*side, 0.0)), np.array((*out, 0.0)), np.array(at, float)
    v = [tuple(at + side * a + np.array((0, 0, h)) + out * d) for d in (0.0, depth) for a, h in outline]
    n = len(outline)
    f = [list(range(n)), [n + i for i in reversed(range(n))]] + [[i, n + i, n + (i + 1) % n, (i + 1) % n] for i in range(n)]
    o = _object(name, v, _outwards(v, f), mat)
    o.data.use_auto_smooth, o.data.auto_smooth_angle = True, math.radians(42)
    return o


def path(s):
    """(x, z) and the direction so many metres along the track; the train goes to the left in front."""
    s %= LONG
    if s < 2 * A:
        return (A - s, Z0 + R), (-1.0, 0.0)
    s -= 2 * A
    if s < math.pi * R:
        a = s / R
        return (-A - R * math.sin(a), Z0 + R * math.cos(a)), (-math.cos(a), -math.sin(a))
    s -= math.pi * R
    if s < 2 * A:
        return (-A + s, Z0 - R), (1.0, 0.0)
    a = (s - 2 * A) / R
    return (A + R * math.sin(a), Z0 - R * math.cos(a)), (math.cos(a), math.sin(a))


def off_track(x, z):
    return np.abs(np.hypot(np.maximum(np.abs(x) - A, 0), z - Z0) - R)


def wheel(x, y, r, mat, rim, hub):
    side = 1 if y > 0 else -1
    things = [along(turned("wheel", [(r * 0.86, -0.045), (r, -0.03), (r, 0.03), (r * 0.86, 0.045)], (0, 0, 0), rim, 16), (x, y, r), (0, side, 0)),
              along(turned("face", [(r * 0.74, 0.03), (r * 0.70, 0.06)], (0, 0, 0), mat, 14), (x, y, r), (0, side, 0)),
              along(turned("hub", [(r * 0.26, 0.05), (r * 0.20, 0.10)], (0, 0, 0), hub, 8), (x, y, r), (0, side, 0))]
    for k in range(4):
        a = 2 * math.pi * k / 4
        things.append(beam((x + 0.2 * r * math.cos(a), y + side * 0.06, r + 0.2 * r * math.sin(a)),
                           (x + 0.72 * r * math.cos(a), y + side * 0.06, r + 0.72 * r * math.sin(a)), 0.028, hub, 4))
    return things


def axle(land, name, x, r, parent, mats, up):
    things = [beam((x, -0.40, r), (x, 0.40, r), 0.04, mats[1], 6)] + wheel(x, -0.41, r, *mats) + wheel(x, 0.41, r, *mats)
    for o in things:
        o.data.transform(Matrix.Translation((0, 0, up)))
    return land.part(name, things, (x, 0, r + up), parent)


def engine(land, rail):
    blue, red, yellow = material("tblue", "#2f7fc4", 0.45), material("tred", "#d23a31", 0.5), material("tyellow", "#f4b92a", 0.5)
    dark, brass = material("iron", "#46505e", 0.6), material("brass", "#e9b43a", 0.4)
    deep = material("tdeep", "#235f98", 0.5)
    t = []
    t.append(box((-0.05, 0, 0.44), (1.62, 0.70, 0.12), dark))
    t.append(box((0.30, 0, 0.545), (1.02, 0.96, 0.07), yellow))  # the board along the boiler
    for s in (-1, 1):
        t.append(box((0.30, s * 0.47, 0.50), (1.04, 0.05, 0.14), yellow))
    # the boiler with brass hoops, and its round face
    c = 0.90
    t.append(along(turned("boiler", [(0.36, 0.0), (0.38, 0.03), (0.38, 1.0), (0.35, 1.04)], (0, 0, 0), blue, 20), (-0.22, 0, c), (1, 0, 0)))
    for x in (0.04, 0.42):
        t.append(along(turned("hoop", [(0.385, 0), (0.40, 0.01), (0.40, 0.06), (0.385, 0.07)], (0, 0, 0), brass, 20), (x, 0, c), (1, 0, 0)))
    t.append(along(turned("face", [(0.40, 0.0), (0.40, 0.08), (0.34, 0.12)], (0, 0, 0), deep, 20), (0.74, 0, c), (1, 0, 0)))
    t.append(along(turned("lamp", [(0.20, 0.0), (0.21, 0.09), (0.18, 0.11)], (0, 0, 0), brass, 16), (0.84, 0, c + 0.02), (1, 0, 0)))
    t.append(along(turned("light", [(0.155, 0.0), (0.12, 0.05), (0.04, 0.08)], (0, 0, 0), glow("light", "#ffe08a", 0.9), 14), (0.95, 0, c + 0.02), (1, 0, 0)))
    t.append(turned("chimney", [(0.13, 1.18), (0.12, 1.62), (0.20, 1.80), (0.24, 1.88), (0.24, 1.96), (0.17, 1.97), (0.13, 1.84)], (0.52, 0, 0), blue, 16))
    t.append(turned("collar", [(0.17, 1.20), (0.19, 1.24), (0.17, 1.30)], (0.52, 0, 0), brass, 14))
    t.append(turned("collar", [(0.245, 1.88), (0.26, 1.90), (0.26, 1.945), (0.245, 1.96)], (0.52, 0, 0), deep, 16))
    t.append(turned("steam", [(0.16, 1.20), (0.17, 1.32), (0.15, 1.42), (0.09, 1.49), (0.01, 1.51)], (0.10, 0, 0), brass, 14))
    # the cow catcher
    t.append(box((0.84, 0, 0.44), (0.12, 0.92, 0.14), red))
    for k in range(7):
        y = -0.42 + 0.14 * k
        t.append(beam((0.88, y, 0.44), (1.10 - 0.55 * abs(y) ** 1.5, y * 1.08, 0.16), 0.035, red, 5))
    t.append(tube("bar", [(1.12 - 0.55 * abs(y) ** 1.5, y * 1.08, 0.15) for y in np.linspace(-0.44, 0.44, 7)], 0.04, red, around=5, steps=1))
    # the cab, open at the back
    x0, x1, w = -0.98, -0.24, 0.52
    t.append(box(((x0 + x1) / 2, 0, 0.50), (x1 - x0, 2 * w, 0.08), dark))
    for s in (-1, 1):
        t.append(box(((x0 + x1) / 2, s * w, 0.80), (x1 - x0, 0.07, 0.58), red))
        t.append(box(((x0 + x1) / 2, s * w, 1.11), (x1 - x0 + 0.04, 0.11, 0.06), yellow))
        for x in (x0 + 0.05, x1 - 0.05):
            t.append(box((x, s * w, 1.55), (0.10, 0.08, 0.92), red))
        t.append(box(((x0 + x1) / 2, s * w, 1.94), (x1 - x0, 0.08, 0.12), red))
        t.append(box((x1, s * (w - 0.09), 1.5), (0.07, 0.20, 0.9), red))
    t.append(box((x1, 0, 0.98), (0.07, 2 * w, 0.90), red))
    t.append(box((x1, 0, 1.92), (0.07, 2 * w, 0.16), red))

    def roof(u, v):
        a = (u - 0.5) * 2
        return (x0 - 0.16 + (x1 - x0 + 0.32) * v, a * 0.68, 1.98 + 0.22 * math.sqrt(max(0.0, 1 - 0.92 * a * a)))
    t.append(sheet("roof", roof, 12, 1, yellow))
    t.append(sheet("roof", lambda u, v: tuple(np.array(roof(1 - u, v)) - (0, 0, 0.07)), 12, 1, material("tamber", "#d79a1e", 0.6)))
    for v in (0.0, 1.0):
        t.append(tube("edge", [tuple(np.array(roof(u, v)) - (0, 0, 0.035)) for u in np.linspace(0, 1, 11)], 0.05, yellow, around=6, steps=1))
    for u in (0.0, 1.0):
        t.append(beam(np.array(roof(u, 0)) - (0, 0, 0.035), np.array(roof(u, 1)) - (0, 0, 0.035), 0.05, yellow, 6))
    body = land.part("Engine", t, (0, 0, 0))
    mats = (red, dark, brass)
    axle(land, "EngineBig", -0.55, 0.30, body, (blue, dark, brass), rail)
    axle(land, "EngineSmall0", 0.10, 0.20, body, mats, rail)
    axle(land, "EngineSmall1", 0.56, 0.20, body, mats, rail)
    rod = []
    for s in (-1, 1):
        rod.append(box((0.0, s * 0.54, 0.30 + rail), (1.16, 0.045, 0.085), brass, bevel=0.02))
        for x in (-0.55, 0.10, 0.56):
            rod.append(along(turned("pin", [(0.05, 0), (0.04, 0.05)], (0, 0, 0), dark, 8), (x, s * 0.55, 0.30 + rail), (0, s, 0)))
    land.part("Rod", rod, (0, 0, 0.30 + rail), body)
    return body


def wagon(land, name, rail, rim):
    wood, pale, dark = material("wwood", "#b27a48", 0.85), material("wpale", "#c58d58", 0.85), material("iron", "#46505e", 0.6)
    t = [box((0, 0, 0.42), (1.12, 0.60, 0.10), dark), box((0, 0, 0.50), (1.10, 0.96, 0.07), wood)]
    for s in (-1, 1):
        for k in range(3):
            t.append(box((0, s * (0.47 + 0.02 * k), 0.60 + 0.155 * k), (1.12 + 0.03 * k, 0.06, 0.145), (wood, pale)[k % 2], bevel=0))
            t.append(box((s * (0.55 + 0.02 * k), 0, 0.60 + 0.155 * k), (0.06, 0.94 + 0.04 * k, 0.145), (wood, pale)[k % 2], bevel=0))
        t.append(box((0, s * 0.51, 1.01), (1.26, 0.10, 0.07), rim))
        t.append(box((s * 0.59, 0, 1.01), (0.10, 1.10, 0.07), rim))
        for q in (-1, 1):
            t.append(box((s * 0.40, q * 0.545, 0.76), (0.09, 0.05, 0.50), material("wdark", "#7f5130", 0.85), bevel=0))
    t.append(beam((0.50, 0, 0.42), (0.86, 0, 0.42), 0.045, dark, 6))  # the coupling
    body = land.part(name, t, (0, 0, 0))
    for i, x in enumerate((-0.33, 0.33)):
        axle(land, "%sWheel%d" % (name, i), x, 0.18, body, (rim, dark, material("brass", "#e9b43a", 0.4)), rail)
    return body


def shelter(land):
    wood, pale, dark = land.wood, material("plank", "#b8804f", 0.85), material("dark", "#7b4a2b", 0.85)
    roof_mat = material("shingle", "#a56a3e", 0.85)
    cx, cz, w, d, deck = -0.35, -0.72, 3.0, 2.3, 0.42
    g = float(land.height(cx, cz))

    def p(x, z, h):
        return (cx + x, -(cz + z), g + h)
    n = 12
    for i in range(n):  # planks of the deck
        box(p(-w / 2 + (i + 0.5) * w / n, 0, deck - 0.045), (w / n - 0.02, d, 0.09), (pale, material("plank2", "#ad7545", 0.85))[i % 2], bevel=0)
    for s in (-1, 1):
        box(p(0, s * (d / 2 - 0.05), deck - 0.16), (w - 0.06, 0.12, 0.16), wood)
        box(p(s * (w / 2 - 0.08), 0, deck - 0.16), (0.12, d - 0.06, 0.16), wood)
        for x in (-1, 0, 1):
            box(p(x * (w / 2 - 0.16), s * (d / 2 - 0.14), 0.12), (0.24, 0.24, 0.34), dark, bevel=0)
    # posts, beams, braces
    px, pz, eave = w / 2 - 0.16, d / 2 - 0.16, 2.42
    for sx in (-1, 1):
        for sz in (-1, 1):
            box(p(sx * px, sz * pz, (deck + eave) / 2), (0.19, 0.19, eave - deck), wood)
            beam(p(sx * px, sz * pz, eave - 0.52), p(sx * (px - 0.46), sz * pz, eave - 0.04), 0.06, pale, 6)
            beam(p(sx * px, sz * pz, eave - 0.52), p(sx * px, sz * (pz - 0.40), eave - 0.04), 0.06, pale, 6)
        box(p(sx * px, 0, eave + 0.02), (0.16, d + 0.02, 0.16), wood)
    for sz in (-1, 1):
        box(p(0, sz * pz, eave + 0.02), (w + 0.05, 0.16, 0.17), wood)
    # the roof: ridge along x
    ridge, span, over = 3.38, d / 2 + 0.26, w / 2 + 0.24
    slope = math.atan2(ridge - eave + 0.02, span)
    length = math.hypot(ridge - eave + 0.02, span)
    for s in (-1, 1):
        for k in range(5):  # boards, each a little over the next one
            t = (k + 0.5) / 5
            o = box((0, 0, 0), (2 * over, length / 5 + 0.05, 0.09), (roof_mat, material("shingle2", "#b0754a", 0.85))[k % 2], bevel=0.02)
            o.data.transform(Matrix.Translation(p(0, s * span * t, ridge - (ridge - eave + 0.02) * t + 0.02)) @ Matrix.Rotation(s * (slope - 0.05), 4, "X"))
    for sx in (-1, 1):  # gable boards and the triangle under them
        for s in (-1, 1):
            beam(p(sx * over, 0, ridge + 0.03), p(sx * over, s * (span + 0.05), eave - 0.05), 0.085, wood, 6)
        box(p(sx * px, 0, (eave + ridge) / 2 - 0.02), (0.13, 0.15, ridge - eave - 0.1), wood)
        for s in (-1, 1):
            beam(p(sx * px, 0, ridge - 0.12), p(sx * px, s * pz, eave + 0.05), 0.07, wood, 6)

    def on_roof(x, t, lift):  # t: -1 the back edge, 0 the ridge, 1 the front edge
        return p(x, span * t, ridge - (ridge - eave + 0.02) * abs(t) + 0.06 + lift)

    def snow(u, v):
        x, q = (u * 2 - 1) * (over + 0.06), v * 2 - 1
        edge = 0.38 + 0.13 * math.sin(x * 3.1 + 1.0) + 0.08 * math.sin(x * 6.3) + (0.30 * ease((-x - 0.9) / 0.6))
        if q < 0:
            edge = 0.8
        body = (1 - abs(q) ** 5) * (1 - abs(2 * u - 1) ** 9)
        return on_roof(x, q * edge, -0.06 + 0.20 * body - 0.03 * math.exp(-(q * 5) ** 2))
    sheet("snow", snow, 24, 14, land.snow)
    for x, t, a, b in ((1.05, 0.78, 0.42, 0.26), (-0.55, 0.88, 0.40, 0.22), (1.45, 0.60, 0.24, 0.30)):
        blob("patch", (a, b, 0.09), on_roof(x, t, 0.02), land.snow, rot=(slope, 0, 0), around=14, rings=6)
    # the empty name board on the roof
    o = box((0, 0, 0), (1.35, 0.09, 0.40), pale, bevel=0.03)
    o.data.transform(Matrix.Translation(on_roof(0.30, 0.50, 0.16)) @ Matrix.Rotation(-0.35, 4, "X"))
    for s in (-1, 1):
        o = blob("nail", (0.035, 0.035, 0.035), (0, 0, 0), dark, around=6, rings=4)
        o.data.transform(Matrix.Translation(on_roof(0.30 + s * 0.58, 0.53, 0.18)))
    # railings at the back and at the sides
    def rail_line(a, b, count):
        a, b = np.array(a), np.array(b)
        for h in (deck + 0.18, deck + 0.68):
            beam(p(*a, h), p(*b, h), 0.05, pale, 6)
        for t in (np.arange(count) + 0.5) / count:
            q = a + (b - a) * t
            beam(p(*q, deck + 0.18), p(*q, deck + 0.68), 0.032, wood, 5)
    rail_line((-px, -pz), (px, -pz), 12)
    rail_line((-px, -pz), (-px, pz), 8)
    rail_line((px, -pz), (px, pz), 8)
    # the bench
    light = material("bench", "#e2b27c", 0.85)
    bx, bz = 0.15, -0.50
    box(p(bx, bz, deck + 0.42), (1.5, 0.42, 0.07), light)
    for k in (0, 1):
        box(p(bx, bz - 0.24, deck + 0.62 + 0.2 * k), (1.5, 0.06, 0.16), light)
    for s in (-1, 1):
        box(p(bx + s * 0.62, bz, deck + 0.2), (0.09, 0.38, 0.40), dark, bevel=0)
        box(p(bx + s * 0.62, bz - 0.25, deck + 0.5), (0.09, 0.07, 0.72), dark, bevel=0)
    land.block_box(cx, cz, w, d)


def lantern(land, x, z):
    iron, wood = material("iron", "#46505e", 0.6), land.wood
    g = land.at(x, z)

    def p(dx, h, dy=0.0):
        return (g[0] + dx, g[1] + dy, g[2] + h)
    turned("foot", [(0.20, -0.1), (0.19, 0.42), (0.15, 0.48)], g, land.stone, 12)
    box(p(0, 1.45), (0.17, 0.17, 2.1), wood)
    box(p(0.26, 2.36), (0.86, 0.13, 0.13), wood)
    beam(p(0.03, 1.95), p(0.40, 2.32), 0.05, wood, 6)
    blob("snow", (0.17, 0.15, 0.09), p(0.0, 2.52), land.snow, around=10, rings=5)
    blob("snow", (0.30, 0.09, 0.05), p(0.36, 2.44), land.snow, around=10, rings=5)
    beam(p(0.56, 2.32), p(0.56, 2.16), 0.02, iron, 5)
    q = p(0.56, 0)
    turned("hat", [(0.20, 2.02), (0.20, 2.05), (0.06, 2.17), (0.02, 2.20)], q, iron, 6)
    turned("glass", [(0.11, 1.68), (0.155, 2.02)], q, glow("lantern", "#ffd76a", 1.0), 6)
    turned("tray", [(0.07, 1.60), (0.13, 1.64), (0.13, 1.69)], q, iron, 6)
    for k in range(6):
        a = 2 * math.pi * k / 6
        beam((q[0] + 0.12 * math.cos(a), q[1] + 0.12 * math.sin(a), q[2] + 1.67), (q[0] + 0.17 * math.cos(a), q[1] + 0.17 * math.sin(a), q[2] + 2.03), 0.014, iron, 4)
    land.block(x, z, 0.25)


def build():
    land = Land("train", shape=lambda x, z, h: h * (1 - ease((1.0 - off_track(x, z)) / 0.4)))
    steel, tie = material("steel", "#8b95a3", 0.45), material("tie", "#8d5a35", 0.9)
    count = 40
    for i in range(count):
        (x, z), (dx, dz) = path(LONG * i / count)
        box((x, -z, 0.01), (0.17, 1.12, 0.09), (tie, material("tie2", "#a06a40", 0.9))[i % 2], math.atan2(-dz, dx), bevel=0)
    for side in (-1, 1):
        rail = []
        for s in np.linspace(0, LONG, 64, endpoint=False):
            (x, z), (dx, dz) = path(s)
            rail.append((x - dz * side * 0.41, -(z + dx * side * 0.41), 0.085))
        tube("rail", rail, 0.045, steel, around=5, steps=1, closed=True)
    up = 0.12  # the top of the rails
    stop = 2.95  # where the engine stands, metres along the track (train.gd too)
    bodies = [engine(land, up), wagon(land, "WagonA", up, material("tblue", "#2f7fc4", 0.45)), wagon(land, "WagonB", up, material("tred", "#d23a31", 0.5))]
    for body, behind in zip(bodies, (0.0, 1.70, 3.02)):
        (x, z), (dx, dz) = path(stop - behind)
        body.location = (x, -z, 0)
        body.rotation_euler = (0, 0, math.atan2(-dz, dx))
    shelter(land)
    lantern(land, 1.95, -0.95)
    for x, z, w in ((2.55, 0.1, 0.24), (-2.6, -1.7, 0.30), (3.3, 2.0, 0.3)):
        blob("drift", (w * 1.4, w, 0.09), land.at(x, z), land.snow, around=12, rings=5)
    land.block_box(-0.05, Z0 + R, 4.5, 0.85)
    land.mark("shelter", -0.35, -0.72, 0.42)
    land.finish(care=(0.9, 3.0), tap=(-0.1, 0.7, 1.2, 2.7))
