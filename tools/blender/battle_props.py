"""What moves in the snowball battle: assets/models/battle/<name>.glb. The things of the round (flags, bush, snowman, fish, heart, cup) and
everything that flies (docs/references/battle_throws.jpg). They look and fly to -Y (= +Z in the game); balls have the origin in the middle.
Names of the materials are made for the game: paint, paint_shine, paint_glow, and own ones to colour or fade: flag, bush, scarf, frost, bubble.
tools/blender/build.sh battle_props.py, only some: "battle_props.py bush heart"."""
import math
import os
import random
import sys

import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import furniture_kit  # noqa: E402
import shapes  # noqa: E402
from arena import DEEP, ICE, ICE_DARK, SHADE, SNOW, TAU, TEAM, WOOD, WOOD_DARK, WOOD_LIGHT, smooth, snow_shade  # noqa: E402
from furniture_kit import ball, blob, box, dye, look, made, marker, mesh_of, mix, place, ring, rope, sheet, slab, stick, turned  # noqa: E402

GOLD, GOLD_DARK, GOLD_LIGHT = "#ffc63a", "#cf8518", "#fff0a8"


def own(o, *names):
    """Materials of their own for a node, so that the game can fade or colour only this."""
    for i, name in enumerate(names):
        mat = o.data.materials[i].copy()
        mat.name = name
        o.data.materials[i] = mat
    return o


def unit(d):
    return np.array(d, float) / np.linalg.norm(d)


# --- the round ---

def flag(team):
    """The pole stands at the origin; Cloth hangs from it at x = 0.05 towards +X. UV.y of the cloth: 0 at the pole, 1 at the end."""
    main, dark, light = TEAM[team]
    pole = stick((0, 0, -0.25), (0, 0, 1.75), 0.055, WOOD, around=7, end=0.045)
    parts = [dye(pole, lambda p, n, c: mix(c, WOOD_DARK, 0.5 * (n.x > 0.2) + 0.2 * (n.x < -0.8))), ball((0, 0, 1.78), 0.075, WOOD_LIGHT, around=8, rings=5)]
    parts += [ring((0, 0, z), 0.062, 0.024, dark, count=8, around=4) for z in (1.62, 1.05)]
    made("Pole", parts)
    nx, nz, long, high = 9, 5, 1.05, 0.62
    v, uv, f = [], [], []
    for side in (0, 1):
        for i in range(nx + 1):
            for j in range(nz + 1):
                t, k = i / nx, j / nz * 2 - 1
                x = 0.05 + (long - 0.26 * (1 - abs(k)) * smooth(0.6, 1.0, t)) * t
                v.append((x, 0.07 * math.sin(5.2 * t) * t ** 0.6, 1.34 + k * high / 2 * (1 - 0.10 * t) + 0.05 * math.sin(4 * t)))
                uv.append((0.0, 1 - t))  # the exporter turns v round
        for i in range(nx):
            for j in range(nz):
                q = [side * (nx + 1) * (nz + 1) + w for w in (i * (nz + 1) + j, (i + 1) * (nz + 1) + j, (i + 1) * (nz + 1) + j + 1, i * (nz + 1) + j + 1)]
                f.append(q[::-1] if side else q)
    o = mesh_of("cloth", v, f, look(main), uv)
    dye(o, lambda p, n, c: mix(mix(c, light, 0.5 + 0.5 * math.cos(5.2 * p.x) if p.x > 0.1 else 0), dark, 0.75 if p.x < 0.12 else 0.35 * max(0.0, -math.cos(5.2 * p.x))))
    own(made("Cloth", [o], (0.05, 0, 1.34)), "flag")


def flag_blue():
    flag("blue")


def flag_orange():
    flag("orange")


def bush():
    """A frosted bush, 1.2 m round and 1.75 m high: one mesh, one material "bush"."""
    rnd = random.Random(12)
    parts = []

    def twig(a, b, r0, r1, t0, t1):
        o = stick(a, b, r0, SNOW, around=4, end=r1)
        long = np.linalg.norm(np.array(b) - np.array(a))
        for p in o.data.polygons:
            p.use_smooth = True
        o.data.use_auto_smooth, o.data.auto_smooth_angle = True, math.pi

        def shade(p, n, c):
            t = t0 + (t1 - t0) * min(1.0, np.linalg.norm(np.array(p) - np.array(a)) / long)
            frost = mix("#9fcbe6", "#f6fcff", 0.30 + 0.70 * smooth(0.2, 0.9, t) + 0.35 * n.z)
            return mix("#8a6650", frost, smooth(0.08, 0.30, t) + 0.35 * max(0.0, n.z))
        parts.append(dye(o, shade))

    def grow(a, d, long, r, t, deep):
        d = unit(d)
        b = a + d * long
        t1 = t + long / 1.9
        twig(tuple(a), tuple(b), r, r * 0.72 if deep else r * 0.55, t, t1)
        if not deep:
            return
        side = unit(np.cross(d, (rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0.3)))
        for s in (-1, 1):
            grow(b, d * 0.95 + side * s * rnd.uniform(0.45, 0.70) + (0, 0, 0.18), long * rnd.uniform(0.58, 0.78), r * 0.72, t1, deep - 1)
        if deep == 2:
            grow(b, d + (0, 0, 0.1), long * 0.8, r * 0.7, t1, 1)
    n = 9
    for i in range(n):
        a = TAU * i / n + rnd.uniform(-0.2, 0.2)
        inner = i % 3 == 0
        lean = 0.35 if inner else 0.95
        start = np.array((0.30 * math.cos(a), 0.30 * math.sin(a), 0.0)) * (0.4 if inner else 1.0)
        grow(start, (math.cos(a) * lean, math.sin(a) * lean, 1.0), 0.68 if inner else rnd.uniform(0.56, 0.66), 0.062, 0.0, 2)
    for x, y, r in ((0.30, 0.25, 0.44), (-0.32, 0.12, 0.42), (0.05, -0.28, 0.46)):
        parts.append(dye(blob("foot", (r * 1.15, r, r * 0.30), (x, y, 0), look(SNOW), around=9, rings=5), snow_shade(0.0, 0.2)))
    own(made("Bush", parts), "bush")


def snowman():
    """What is left of a penguin that was hit: Body, Head, ArmL, ArmR, Scarf are nodes of their own beside each other (pivots: ground, neck, shoulders)."""
    r = 0.56
    body = [dye(blob("body", (r, r * 0.96, r * 0.90), (0, 0, 0.46), look(SNOW), around=16, rings=9), snow_shade(0.0, 0.85))]
    for z in (0.68, 0.48, 0.28):
        t = (z - 0.46) / (r * 0.90)
        body.append(ball((0.0, -math.sqrt(1 - t * t) * r * 0.96 - 0.005, z), (0.05, 0.03, 0.05), "#33343e", around=7, rings=4))
    for k in range(6):
        a = TAU * k / 6 + 0.3
        q = 0.13 + 0.05 * math.sin(5 * a)
        body.append(dye(blob("clod", (q * 1.25, q * 1.1, q * 0.85), (0.56 * math.cos(a), 0.54 * math.sin(a), 0.05), look(SNOW), around=7, rings=4), snow_shade(-0.02, 0.17)))
    made("Body", body)
    z = 1.17
    head = [dye(blob("head", (0.39, 0.37, 0.355), (0, 0, z), look(SNOW), around=16, rings=9), snow_shade(z - 0.42, z + 0.10))]
    for x, y, h, q in ((0, 0.02, 0.34, 0.20), (-0.17, -0.06, 0.29, 0.14), (0.16, -0.08, 0.28, 0.15), (0.02, -0.17, 0.30, 0.13), (0.10, 0.15, 0.29, 0.16), (-0.13, 0.14, 0.29, 0.15), (0.03, 0.0, 0.46, 0.12)):
        head.append(dye(blob("tuft", (q, q, q * 0.72), (x, y, z + h), look("#ffffff"), around=7, rings=5), snow_shade(z + 0.16, z + 0.34)))
    for s in (-1, 1):
        head.append(ball((s * 0.150, -0.335, z + 0.045), (0.050, 0.030, 0.062), "#2b2c38", around=8, rings=5, rot=(0, 0, s * 0.42)))
        head.append(ball((s * 0.150 + 0.016, -0.364, z + 0.068), (0.017, 0.010, 0.019), "#ffffff", around=6, rings=4))
        head.append(ball((s * 0.235, -0.292, z - 0.055), (0.052, 0.018, 0.034), "#ffc9cf", around=8, rings=4, rot=(0, 0, s * 0.66)))
    beak = blob("beak", (0.082, 0.135, 0.060), (0, -0.40, z - 0.030), look("#f9952e"), taper=0.75, around=8, rings=6)
    head.append(dye(beak, lambda p, n, c: mix(c, "#d96f17", 0.7 * max(0.0, -n.z))))
    made("Head", head, (0, 0, 0.86))
    for s, name in ((1, "ArmL"), (-1, "ArmR")):
        a, b = np.array((s * 0.47, -0.05, 0.66)), np.array((s * 0.80, -0.10, 0.92))
        arm = [stick(a - (s * 0.08, 0, 0.06), b, 0.036, WOOD_DARK, around=6, end=0.026)]
        for d, long in (((0.55, 0, 0.9), 0.17), ((1.0, -0.1, 0.25), 0.17), ((0.0, 0, 1.0), 0.15)):
            q = unit((s * d[0], d[1], d[2]))
            arm.append(stick(b - q * 0.02, b + q * long, 0.022, WOOD_DARK, around=5, end=0.012))
        made(name, arm, tuple(a))
    # the scarf is checked in light colours: tint the material "scarf" with the colour of the team
    around, white, brown = 20, "#ffffff", "#bfa588"

    def band(u, v):
        a, c = TAU * v, TAU * u
        k = 1 + 0.05 * math.sin(3 * a + 1)
        q = 0.325 + math.cos(c) * 0.075 * k
        return (q * math.sin(a), -q * math.cos(a) * 0.97, 0.865 + math.sin(c) * 0.085 * k - 0.02 * math.cos(a))
    o = sheet("band", band, 7, around, look(white), closed=True)
    scarf = [stripes(o, lambda p: int((math.atan2(p.x, -p.y) + 7) / (TAU / around * 2) + 0.01) % 2, (white, brown))]
    for x, long, lean in ((0.13, 0.36, 0.06), (0.21, 0.26, 0.12)):
        def end(u, v):
            c, s = math.cos(TAU * u), math.sin(TAU * u)
            w = 0.075 + 0.015 * v
            return (x + lean * v + abs(c) ** 0.6 * math.copysign(w, c), -0.41 - 0.115 * math.sin(math.pi * 0.62 * v) - 0.02 * (x > 0.2) + 0.028 * s, 0.87 - long * v)
        scarf.append(stripes(sheet("end", end, 8, 6, look(white), closed=True, caps=True), lambda p: int((0.87 - p.z) / 0.061 + 0.02) % 2, (white, brown)))
    own(made("Scarf", scarf, (0, 0, 0.865)), "scarf")


def stripes(o, which, colors, shade=None):
    """Whole faces get one of the colours: which(middle of the face) -> number. Sharp borders without a texture."""
    me = o.data
    mats = [look(c, me.materials[0]["kind"]) for c in colors]
    me.materials.clear()
    for m in mats:
        me.materials.append(m)
    for p in me.polygons:
        p.material_index = which(p.center)
    return dye(o, shade or (lambda p, n, c: mix(c, "#5b6d8c", 0.18 * max(0.0, 0.3 - n.z))))


def fish():
    """Lies on the snow on its side, 0.85 m long, looking to -X; the origin on the ground below it."""
    parts = [place(o, (0.04, 0, 0.115), (-math.pi / 2, 0, 0)) for o in furniture_kit.fish((0, 0, 0), 0.72, "#ff9f33", "#f2751c", "shine")]
    for y in (0.052,):
        parts += [ball((-0.200, y, 0.198), (0.056, 0.056, 0.024), "#ffffff", around=10, rings=5), ball((-0.208, y, 0.214), (0.034, 0.034, 0.018), "#2b2c38", around=8, rings=5)]
    made("Fish", parts)


def heart():
    """0.5 m wide, looks to -Y; the origin in its middle."""
    n, rows = 28, 5
    shape = [(0.0155 * 15.2 * math.copysign(abs(math.sin(t)) ** 2.3, math.sin(t)), 0.0155 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) + 0.035) for t in np.arange(n) * TAU / n]

    def point(u, v):
        x, z = shape[round(u * n) % n]
        k = math.sin(math.pi * v) ** 0.55 if 0 < v < 1 else 0.0
        return (x * k, -0.105 * math.cos(math.pi * v), z * k + 0.02 * (1 - k))
    o = sheet("heart", point, n, 2 * rows, look("#f23a4a", "shine"), closed=True)
    shine = place(ball((0, 0, 0), (0.040, 0.012, 0.068), "#ffd3da", "shine", 9, 5), (-0.125, -0.092, 0.105), (0.25, -0.6, 0))
    made("Heart", [dye(o, lambda p, m, c: mix(mix(c, "#ff7d84", 0.6 * smooth(0.0, 0.2, p.z - p.x * 0.3)), "#c02238", 0.7 * smooth(0.0, -0.2, p.z))), shine])


def cup():
    """The golden cup with a fish, 0.95 m high; the origin on the ground."""
    prof = [(0.25, 0.0), (0.26, 0.04), (0.25, 0.10), (0.18, 0.13), (0.17, 0.18), (0.075, 0.24), (0.060, 0.31), (0.10, 0.37), (0.24, 0.46), (0.31, 0.62), (0.33, 0.84), (0.365, 0.88), (0.355, 0.92), (0.30, 0.90), (0.275, 0.72), (0.02, 0.62)]
    o = turned(prof, (0, 0, 0), GOLD, "shine", 20, 42)

    def shade(p, n, c):
        inside = n.x * p.x + n.y * p.y < 0 and p.z > 0.6
        return mix(mix(c, GOLD_LIGHT, 0.85 if p.z > 0.87 or 0.03 < p.z < 0.11 else 0.6 * max(0.0, -n.x)), GOLD_DARK, 0.9 if inside else 0.6 * max(0.0, -n.z) + 0.35 * max(0.0, n.x))
    parts = [dye(o, shade)]
    for s in (-1, 1):
        o = rope([(s * 0.31, 0, 0.79), (s * 0.45, 0, 0.82), (s * 0.51, 0, 0.70), (s * 0.43, 0, 0.56), (s * 0.33, 0, 0.50), (s * 0.34, 0, 0.43)], 0.034, GOLD, "shine", around=6, steps=2)
        parts.append(dye(o, lambda p, n, c: mix(c, GOLD_DARK, 0.5 * max(0.0, -n.z))))
    for o in furniture_kit.fish((0, 0, 0), 0.36, "#ffe27a", "#f0a52a", "shine"):
        parts.append(place(o, (-0.03, -0.315, 0.68), (0.10, 0, 0)))
    made("Cup", parts)


# --- balls ---

def lumpy(r, around, rings, seed, much, color=SNOW, dark=SHADE, kind="soft", light="#ffffff"):
    """A pressed ball: flat spots with soft edges."""
    rnd = random.Random(seed)
    spots = [unit([rnd.gauss(0, 1) for _ in range(3)]) for _ in range(11)]

    def pressed(d):
        return max(smooth(0.74, 0.97, float(np.dot(d, q))) for q in spots)
    o = blob("ball", (1, 1, 1), (0, 0, 0), look(color, kind), around=around, rings=rings)
    for p in o.data.vertices:
        d = unit(p.co)
        p.co = tuple(d * r * (1 - much * pressed(d)))
    o.data.update()

    def shade(p, n, c):
        d = unit(p)
        k = pressed(d)
        return mix(mix(c, dark, 2.2 * k * (1 - k) + 0.20 * k + 0.10 + 0.25 * max(0.0, -d[2])), light, 0.25 * max(0.0, d[2]))
    return dye(o, shade)


def snowball():
    made("Ball", [lumpy(0.17, 14, 10, 3, 0.10)])


def bigball():
    """Rolls: pressed bands, twigs and stones show how it turns. Radius 0.5 m, origin in the middle."""
    r = 0.5
    rnd = random.Random(5)
    parts = [lumpy(r, 22, 14, 5, 0.07)]
    for tilt, a0 in ((0.4, 0.0), (1.5, 1.0)):   # a trail of snow pressed on in a spiral
        pts = []
        for t in np.linspace(0, 1, 11):
            a, b = a0 + t * 4.2, -0.5 + t
            q = Matrix.Rotation(tilt, 3, "X") @ Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)))
            pts.append(tuple(q * (r - 0.012)))
        parts.append(dye(rope(pts, [0.01] + [0.052] * 9 + [0.01], SNOW, around=6, steps=2), lambda p, n, c: mix(c, SHADE, 0.75 - 0.75 * (np.linalg.norm(p) - r) / 0.040)))
    for k in range(6):
        d = unit([rnd.gauss(0, 1) for _ in range(3)])
        side = unit(np.cross(d, (0.3, 0.8, 0.5)))
        if k % 2:
            parts.append(ball(tuple(d * (r - 0.02)), 0.055, "#7f8da2", around=6, rings=4))
        else:
            a = d * (r - 0.05) - side * 0.10
            parts.append(stick(a, a + d * 0.13 + side * 0.20, 0.020, WOOD_DARK, around=5, end=0.012))
            parts.append(stick(a + d * 0.07 + side * 0.11, a + d * 0.17 + side * 0.08, 0.013, WOOD_DARK, around=4, end=0.008))
    made("Ball", parts)


def star_points(big, small, count=5):
    return [((big if k % 2 == 0 else small) * math.sin(-k * math.pi / count), (big if k % 2 == 0 else small) * math.cos(k * math.pi / count)) for k in range(2 * count)]


def on_ball(points, r, turn, color, kind="shine", tilt=0.0):
    """A flat drawing laid on a ball, on its side to -Y, then turned."""
    line = []
    for a, b in zip(points, points[1:] + points[:1]):
        line += [a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)]
    n = len(line)
    v = [(0, 0)] + [(x * k, z * k) for k in (0.45, 0.75, 1.0) for x, z in line]
    f = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)] + [(1 + j * n + k, 1 + j * n + n + k, 1 + j * n + n + (k + 1) % n, 1 + j * n + (k + 1) % n) for j in range(2) for k in range(n)]
    o = mesh_of("drawing", [(x, -math.sqrt(max(0.0, r * r - x * x - z * z)), z) for x, z in v], f, look(color, kind))
    if o.data.polygons[0].normal.y > 0:
        o.data.flip_normals()
    return place(dye(o), turn=(tilt, 0, turn))


def bouncyball():
    """A white rubber ball with a star on both sides; radius 0.22 m, origin in the middle."""
    r = 0.22
    o = blob("ball", (r,) * 3, (0, 0, 0), look("#f4f3f8", "shine"), around=20, rings=14)
    parts = [dye(o, lambda p, n, c: mix(c, "#b9b6d6", 0.75 * max(0.0, 0.1 - n.z)))]
    for turn in (0.35, 0.35 + math.pi):
        parts.append(on_ball(star_points(0.165, 0.085), r + 0.008, turn, GOLD_DARK, tilt=0.15))
        parts.append(on_ball(star_points(0.143, 0.071), r + 0.016, turn, "#ffd23f", tilt=0.15))
    made("Ball", parts)


def goldball():
    made("Ball", [lumpy(0.20, 18, 12, 4, 0.09, "#ffcb45", "#c98414", "shine", "#fff6c0")])


def melonball():
    """A snowball with a slice of watermelon stuck in it."""
    parts = [lumpy(0.19, 14, 10, 7, 0.09)]
    r, wide = 0.235, 1.15
    rows = [(0.0, "#f04a55"), (0.84, "#f56a70"), (0.88, "#fdf3d8"), (0.93, "#cfe9a0"), (0.95, "#2f8a45"), (1.0, "#2f8a45")]
    n = 8
    slice_ = []
    for side in (-1, 1):
        for (r0, c0), (r1, _c) in zip(rows[:-1], rows[1:]):
            v = [(side * 0.055, -q * r * math.sin(a), q * r * math.cos(a)) for q in (r0, r1) for a in np.linspace(-wide, wide, n + 1) / 2]
            f = [(k, k + 1, n + 2 + k, n + 1 + k) for k in range(n)]
            o = mesh_of("slice", v, f if side < 0 else [q[::-1] for q in f], look(c0))
            for p in o.data.polygons:
                p.use_smooth = False
            slice_.append(dye(o))
    v = [(x, -r * math.sin(a), r * math.cos(a)) for x in (-0.055, 0.055) for a in np.linspace(-wide, wide, n + 1) / 2]
    o = mesh_of("rind", v, [(k, n + 1 + k, n + 2 + k, k + 1) for k in range(n)], look("#2f8a45"))
    if sum(p.normal.z for p in o.data.polygons) < 0:
        o.data.flip_normals()
    slice_.append(stripes(o, lambda p: int((math.atan2(p.y, p.z) + 3) * 6.5) % 2, ("#2f8a45", "#1d6635")))
    for s in (-1, 1):
        a = s * wide / 2
        q = [(-0.055, 0, 0), (0.055, 0, 0), (0.055, -r * math.sin(a), r * math.cos(a)), (-0.055, -r * math.sin(a), r * math.cos(a))]
        o = mesh_of("cut", q, [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], look("#f04a55"))
        slice_.append(o)
    for a, q in ((-0.35, 0.55), (0.0, 0.66), (0.35, 0.55), (0.1, 0.40), (-0.12, 0.42)):
        for s in (-1, 1):
            slice_.append(ball((s * 0.056, -q * r * math.sin(a), q * r * math.cos(a)), (0.007, 0.010, 0.017), "#3a2320", around=6, rings=4))
    for o in slice_:
        dye(o)
        parts.append(place(o, (0.05, -0.05, 0.06), (0.55, 0.35, 0.95)))
    made("Ball", parts)


def rainbowball():
    colors = ("#f4f4fb", "#ef5a62", "#f79a3c", "#fbd748", "#62bf62", "#4b98e2", "#9a62d4")
    around, rings, r = 28, 14, 0.21
    v = [(0, 0, -r)]
    for i in range(1, rings):  # rows of points turned a little: the borders of the colours swirl
        t = math.pi * i / rings
        for k in range(around):
            a = TAU * (k + 0.75 * i) / around
            v.append((r * math.sin(t) * math.cos(a), r * math.sin(t) * math.sin(a), -r * math.cos(t)))
    v.append((0, 0, r))
    f = [(0, 1 + (k + 1) % around, 1 + k) for k in range(around)]
    f += [(1 + j * around + k, 1 + j * around + (k + 1) % around, 1 + (j + 1) * around + (k + 1) % around, 1 + (j + 1) * around + k) for j in range(rings - 2) for k in range(around)]
    f += [(1 + (rings - 2) * around + k, 1 + (rings - 2) * around + (k + 1) % around, len(v) - 1) for k in range(around)]
    order = [k % around // 2 % 7 for j in range(rings) for k in range(around)]
    o = mesh_of("ball", v, shapes._outwards(v, [list(q) for q in f]), look(colors[0], "shine"))
    me = o.data
    me.materials.clear()
    for c in colors:
        me.materials.append(look(c, "shine"))
    for p, c in zip(me.polygons, order):
        p.material_index = c
    made("Ball", [dye(o, lambda p, n, c: mix(mix(c, "#4a4a8a", 0.22 * max(0.0, -n.z)), "#ffffff", 0.22 * max(0.0, n.z)))])


def sparkle(at, r, color="#fff6cf"):
    """A little star with four rays that shines."""
    pts = [((r if k % 2 == 0 else r * 0.22) * math.sin(k * math.pi / 4), (r if k % 2 == 0 else r * 0.22) * math.cos(k * math.pi / 4)) for k in range(8)]
    v = [(x, 0, z) for x, z in pts] + [(0, -r * 0.16, 0), (0, r * 0.16, 0)]
    f = [(8, (k + 1) % 8, k) for k in range(8)] + [(9, k, (k + 1) % 8) for k in range(8)]
    o = mesh_of("sparkle", v, shapes._outwards(v, [list(q) for q in f]), look(color, "glow"))
    return place(dye(o), at)


def magicball():
    r = 0.21
    o = lumpy(r, 20, 14, 6, 0.04, "#d9fbff", "#b9a5ff", "glow")
    layer = o.data.color_attributes["Color"]
    for loop, c in zip(o.data.loops, layer.data):
        p = unit(o.data.vertices[loop.vertex_index].co)
        t = 0.5 + 0.5 * math.sin(2.6 * p[2] + 1.4 * p[0] + 0.6)
        now = mix(mix("#a98cf5", "#7fe6ee", t), "#f4ffff", 0.75 * smooth(0.1, 1.0, float(np.dot(p, unit((-0.4, -0.5, 0.8))))))
        c.color = (*now, 1.0)
    parts = [o]
    rnd = random.Random(3)
    for k in range(9):
        d = unit([rnd.gauss(0, 1) for _ in range(3)])
        parts.append(sparkle(tuple(d * r * rnd.uniform(1.06, 1.42)), rnd.uniform(0.045, 0.085)))
    made("Ball", parts)


def soapbubble():
    """Radius 0.5 m, see-through: material bubble (alpha 0.38), with shining spots."""
    r = 0.5
    o = blob("bubble", (r,) * 3, (0, 0, 0), look("#ffffff", "shine"), around=22, rings=13)
    dye(o, lambda p, n, c: mix(mix("#c9f1ff", "#ffc9ee", 0.5 + 0.5 * math.sin(7 * p.z + 4 * p.x)), "#fff6b8", max(0.0, math.sin(5 * p.x - 6 * p.z + 1)) * 0.6))
    own(made("Bubble", [o]), "bubble")
    mat = o.data.materials[0]
    mat.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.38
    mat.blend_method = "BLEND"
    glints = []
    for turn, tilt, w, h in ((-0.5, 0.75, 0.10, 0.17), (-0.95, 0.35, 0.045, 0.07), (2.4, -0.6, 0.07, 0.12)):
        pts = [(w * math.cos(a), h * math.sin(a)) for a in np.arange(10) * TAU / 10]
        glints.append(on_ball(pts, r * 1.004, turn, "#ffffff", "glow", tilt))
    made("Glints", glints)


def star():
    """A fat star that shines, 0.6 m wide, looks to -Y; the origin in the middle."""
    v = []
    n = 5
    pts = star_points(0.31, 0.165)
    ring_ = []
    for k in range(2 * n):  # blunt corners
        a, b, c = (np.array(pts[(k + q) % (2 * n)]) for q in (-1, 0, 1))
        cut = 0.22 if k % 2 == 0 else 0.10
        ring_ += [b + (a - b) * cut, b + (a - b) * cut * 0.25 + (c - b) * cut * 0.25 if k % 2 == 0 else b, b + (c - b) * cut]
    m = len(ring_)
    rows = [(0.0, -0.13), (0.45, -0.115), (0.82, -0.075), (1.0, 0.0), (0.82, 0.075), (0.45, 0.115), (0.0, 0.13)]
    for k, y in rows[1:-1]:
        v += [(x * k, y, z * k) for x, z in ring_]
    v += [(0, rows[0][1], 0), (0, rows[-1][1], 0)]
    f = [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(4) for i in range(m)]
    f += [(len(v) - 2, (i + 1) % m, i) for i in range(m)] + [(len(v) - 1, 4 * m + i, 4 * m + (i + 1) % m) for i in range(m)]
    o = mesh_of("star", v, shapes._outwards(v, [list(q) for q in f]), look("#ffd640", "glow"))
    made("Star", [dye(o, lambda p, n_, c: mix(mix(c, "#fff6b4", 0.9 * smooth(0.0, 0.8, 0.5 * n_.z - 0.5 * n_.x + 0.3 * abs(n_.y))), "#f2a21e", 0.8 * smooth(0.0, 0.9, -0.7 * n_.z + 0.4 * n_.x)))])


# --- other things that fly ---

def flake(at, r, color="#e9fbff", kind="shine", thick=0.02):
    """A snowflake: six arms with little branches."""
    out = []
    for k in range(6):
        a = math.pi * k / 3
        d, s = np.array((math.sin(a), 0, math.cos(a))), np.array((math.cos(a), 0, -math.sin(a)))
        out.append(stick((0, 0, 0), d * r, thick, color, kind, around=3))
        for q in (-1, 1):
            out.append(stick(d * r * 0.58, d * r * 0.85 + s * q * r * 0.26, thick * 0.8, color, kind, around=3))
    return [place(o, at) for o in out]


def frost():
    """A cloud of cold breath with snowflakes, flies to -Y with a tail behind; material frost to fade. The origin in the middle, 0.95 m long."""
    puffs = [((0, -0.10, 0), 0.23), ((0.17, -0.02, 0.08), 0.16), ((-0.17, -0.03, 0.06), 0.17), ((0.03, -0.05, 0.19), 0.16), ((-0.04, -0.04, -0.17), 0.16), ((0.13, -0.22, -0.08), 0.14),
             ((-0.12, -0.23, 0.09), 0.14), ((0.0, -0.30, -0.02), 0.13), ((0.13, 0.08, -0.10), 0.13), ((-0.12, 0.10, -0.06), 0.13), ((0.02, 0.13, 0.07), 0.14)]
    parts = []
    for (x, y, z), r in puffs:
        parts.append(dye(ball((x, y, z), (r, r, r * 0.95), "#f2fbff", around=8, rings=6), lambda p, n, c: mix(c, "#a5d3e8", 0.75 * max(0.0, 0.35 - n.z))))
    tail = rope([(0, 0.10, 0.0), (0.05, 0.28, -0.05), (0.02, 0.42, -0.10), (-0.06, 0.60, -0.10)], [0.13, 0.085, 0.045, 0.006], "#e2f4fb", around=6, steps=2)
    parts.append(dye(tail, lambda p, n, c: mix(c, "#a5d3e8", 0.7 * max(0.0, 0.3 - n.z))))
    cloud = own(made("Cloud", parts), "frost")
    flakes = flake((0.0, -0.44, 0.02), 0.125, "#8fd6f2") + flake((0.24, -0.20, 0.17), 0.095, "#8fd6f2") + flake((-0.22, -0.22, -0.10), 0.085, "#8fd6f2")
    made("Flakes", flakes, to=cloud)


def icicle():
    """Three points of ice flying to -Y; the middle at the origin, 0.62 m long."""
    parts = []
    for x, z, long, r, turn in ((0, 0, 0.62, 0.085, 0.0), (0.075, 0.03, 0.36, 0.055, 0.22), (-0.07, 0.035, 0.32, 0.050, -0.25)):
        o = shapes.crystal("ice", (0, 0, 0), (0, 0, 1), 1.0, 1.0, look(ICE, "shine"))
        for p in o.data.vertices:  # wide at the back, a long point
            step = 0 if p.co.z < 0.1 else 1 if p.co.z < 0.8 else 2
            q, k = math.hypot(p.co.x, p.co.y) or 1, (0.35, 1.0, 0.02)[step]
            p.co = (p.co.x / q * r * k, p.co.y / q * r * k, (0.0, 0.16 * long, long)[step])
        o.data.update()
        dye(o, lambda p, n, c, long=long: mix(mix(ICE_DARK, "#eefbff", p.z / long), "#ffffff", 0.45 * (math.sin(5 * math.atan2(n.y, n.x) + 1) > 0.2)))
        parts.append(place(o, (x, 0.31 if x == 0 else 0.33, z), (math.pi / 2, 0, turn)))
    made("Icicle", parts)


def boomerang():
    """Of ice, lies flat and turns round z; about 0.75 m from tip to tip, the origin in the middle."""
    a, b = np.array((-0.36, 0.20, 0)), np.array((0.36, 0.20, 0))
    top = np.array((0, -0.24, 0))

    def mid(t):  # two straight arms with a soft knee
        k = 0.16
        if t < 0.5 - k:
            return a + (top - a) * t / 0.5
        if t > 0.5 + k:
            return b + (top - b) * (1 - t) / 0.5
        p, q, s = a + (top - a) * (0.5 - k) / 0.5, b + (top - b) * (0.5 - k) / 0.5, (t - 0.5 + k) / (2 * k)
        return p * (1 - s) ** 2 + top * 2 * s * (1 - s) + q * s * s

    def point(u, v):
        p, d = mid(v), unit(mid(min(v + 0.01, 1)) - mid(max(v - 0.01, 0)))
        side = np.cross((0, 0, 1), d)
        w = (0.072 + 0.025 * math.sin(math.pi * v)) * (max(1e-3, 1 - abs(2 * v - 1) ** 9)) ** 0.5
        c, s = math.cos(TAU * u), math.sin(TAU * u)
        return tuple(p + side * c * w + np.array((0, 0.02, s * 0.040 * min(1.0, w / 0.05))))
    o = sheet("ice", point, 10, 22, look("#8fdcf2", "shine"), closed=True)

    def shade(p, n, c):
        x = abs(p.x)
        now = mix(c, "#ddf8ff", 0.75 * max(0.0, n.z) * (0.5 + 0.5 * math.sin(21 * p.x + 9 * p.y)) + 0.9 * (x > 0.27))
        return mix(now, "#3b9ccb", 0.6 * max(0.0, 0.25 - n.z))
    parts = [dye(o, shade)]
    for s in (-1, 1):  # frost on the tips
        d = unit((top - (a if s < 0 else b)))
        q = np.array((s * 0.36, 0.22, 0.012)) + d * 0.05
        parts.append(place(ball((0, 0, 0), (0.085, 0.066, 0.040), "#f6fdff", around=9, rings=5), tuple(q), (0, 0, math.atan2(d[1], d[0]))))
    made("Boomerang", parts)


def potion():
    """A bottle of something cold, 0.52 m high, the origin in its middle. The glass is painted, not see-through."""
    prof = [(0.10, 0.0), (0.165, 0.015), (0.205, 0.08), (0.212, 0.16), (0.185, 0.25), (0.115, 0.32), (0.072, 0.355), (0.070, 0.41), (0.098, 0.42), (0.100, 0.455), (0.066, 0.460), (0.02, 0.455)]
    o = turned(prof, (0, 0, 0), "#dff5fd", "shine", 18, 40)
    dye(o, lambda p, n, c: mix(mix("#1f86d8", "#5cc8f4", p.z / 0.24), "#e9fbff", 0.45 * max(0.0, -n.x) * (n.z > -0.3)) if p.z < 0.24 else mix(c, "#9fd4ea", 0.5 * max(0.0, 0.2 - n.z)))
    cork = turned([(0.052, 0.42), (0.056, 0.50), (0.066, 0.545), (0.060, 0.560)], (0, 0, 0), "#b8793f", around=12)
    parts = [o, dye(cork, lambda p, n, c: mix(c, "#e0ae72", 0.8 * max(0.0, n.z)))]
    for x, z, r in ((-0.09, 0.17, 0.026), (0.07, 0.19, 0.020), (0.02, 0.09, 0.030), (-0.06, 0.07, 0.016)):
        q = float(np.interp(z, [h for _r, h in prof], [k for k, _h in prof]))
        parts.append(ball((x, -math.sqrt(q * q - x * x) - 0.002, z), (r, 0.008, r), "#c9f1ff", "shine", 6, 3))
    for k in range(9):  # frost climbing up from the bottom
        a = TAU * k / 9
        h = 0.07 + 0.045 * (k % 3)
        o = blob("frost", (0.050, 0.022, h), (0.192 * math.cos(a), 0.192 * math.sin(a), 0.035 + h * 0.75), look("#eefaff"), rot=(0, 0, a + math.pi / 2), taper=0.8, axis=2, around=6, rings=4)
        parts.append(o)
    parts.append(ring((0, 0, 0.375), 0.080, 0.014, "#8a5a30", count=10, around=4))
    tag = [slab([(-0.06, -0.085), (0.06, -0.085), (0.06, 0.05), (0.03, 0.085), (-0.03, 0.085), (-0.06, 0.05)], -0.008, 0.008, "#fbf0d8", bevel=0.004, edge="#c9a878")] + flake((0, -0.012, -0.012), 0.045, "#4aa8dd", "soft", 0.007)
    for o in tag:
        dye(o)
        parts.append(place(o, (0.13, -0.165, 0.285), (-0.35, -0.25, 0.65)))
    made("Potion", [place(dye(o), (0, 0, -0.27)) for o in parts])


def rocketball():
    """A little rocket with a snowball for a nose, 0.75 m long, flies to -Y; Flame (paint_glow) behind it, its origin where it comes out."""
    # built upright, the nose up
    hull = turned([(0.075, -0.20), (0.115, -0.15), (0.135, 0.02), (0.125, 0.12)], (0, 0, 0), "#ffc23a", "shine", 16, 50)
    parts = [dye(hull, lambda p, n, c: mix(c, "#e8932a", 0.7 * max(0.0, n.x))), turned([(0.070, -0.265), (0.082, -0.20), (0.05, -0.19)], (0, 0, 0), "#6b7486", "shine", 14, 40)]
    parts.append(ring((0, 0, -0.145), 0.116, 0.018, "#e24a3b", "shine", count=16, around=5))
    nose = lumpy(0.165, 14, 10, 9, 0.08)
    parts.append(place(nose, (0, 0, 0.20)))
    for k in range(4):
        fin = slab([(0.09, 0.00), (0.09, -0.17), (0.20, -0.30), (0.235, -0.27), (0.225, -0.14), (0.16, -0.04)][::-1], -0.016, 0.016, "#e24a3b", "shine", bevel=0.010, edge="#ff8069")
        parts.append(place(fin, turn=(0, 0, math.pi / 2 * k + math.pi / 4)))
    turn = (math.pi / 2, 0, 0)
    rocket = made("Rocket", [place(dye(o), turn=turn) for o in parts])
    fire = []
    for r, long, c, y in ((0.085, 0.30, "#ff7a1f", 0.0), (0.055, 0.22, "#ffc52e", -0.010), (0.030, 0.14, "#fff6c2", -0.02)):
        fire.append(turned([(r * 0.6, 0.0), (r, -long * 0.25), (r * 0.62, -long * 0.60), (0.004, -long)], (0, 0, 0), c, "glow", 9, 80))
        place(fire[-1], (0, -y * 0, y))
    # the inner tongues show at the sides: three of them side by side
    for q, (x, z) in zip(fire, ((0, 0), (0.045, 0.012), (-0.035, 0.02))):
        place(q, (x, 0, z))
    made("Flame", [place(dye(o), (0, 0.262, 0), turn) for o in fire], (0, 0.262, 0), rocket)


def icefish():
    """Of clear ice, 0.75 m long, flies to -Y with its nose first; the origin in the middle."""
    parts = []
    for o in furniture_kit.fish((0, 0, 0), 0.62, "#8fdcf0", "#6cc4e4", "shine"):
        layer = o.data.color_attributes["Color"]
        for loop, c in zip(o.data.loops, layer.data):
            p = o.data.vertices[loop.vertex_index].co
            if sum(c.color[:3]) > 0.3:
                k = max(0.0, math.sin(26 * p.x) * math.sin(26 * p.z)) * 0.5 + 0.55 * smooth(0.0, 0.2, p.z)
                c.color = (*mix(np.array(c.color[:3]), "#eafcff", k), 1.0)
        parts.append(place(o, (0, 0.04, 0), (0, 0, math.pi / 2)))
    for s in (-1, 1):
        parts.append(ball((s * 0.078, -0.150, 0.045), (0.018, 0.046, 0.046), "#f4fdff", "shine", 10, 6))
        parts.append(ball((s * 0.090, -0.156, 0.045), (0.014, 0.027, 0.029), "#22405c", "shine", 8, 5))
    made("Fish", parts)


def iglooshield():
    """A wall like an igloo to hide behind: 1.9 m wide, 1.55 m high, door and front to -Y, a wooden handle on the side. The origin on the ground."""
    r, high = 0.95, 1.55
    rows = 6
    core = turned([(r * 0.95, 0.0)] + [(r * 0.955 * math.cos(t), high * 0.965 * math.sin(t)) for t in (0.3, 0.6, 0.9, 1.2)] + [(0.02, high * 0.965)], (0, 0, 0), "#8db4d8", around=20, sharp=80)
    parts = [dye(core)]
    rnd = random.Random(2)
    for row in range(rows):
        t0, t1 = [math.asin(min(1.0, q)) for q in (row / rows, (row + 1) / rows)]
        t0, t1 = 0.92 * t0 + 0.08 * row / rows * math.pi / 2, 0.92 * t1 + 0.08 * (row + 1) / rows * math.pi / 2
        count = (12, 12, 11, 9, 7, 1)[row]
        for k in range(count):
            a0, a1 = TAU * (k + row % 2 / 2) / count, TAU * (k + 1 + row % 2 / 2) / count
            if count == 1:
                parts.append(dye(turned([(r * math.cos(t0) * 0.96, high * math.sin(t0) + 0.01), (r * math.cos(t0) * 0.80, high * math.sin(t0) + 0.075), (0.02, high)], (0, 0, 0), SNOW, around=12, sharp=50)))
                continue
            am = (a0 + a1) / 2
            if row < 3 and abs((am + math.pi / 2 + math.pi) % TAU - math.pi) < 0.36:
                continue
            ga, gt = 0.016 / math.cos(t0) ** 0.6, 0.016
            q = [((a0 + ga, t0 + gt), 0.985), ((a1 - ga, t0 + gt), 0.985), ((a1 - ga, t1 - gt), 0.985), ((a0 + ga, t1 - gt), 0.985)]
            m = [((a0 + 3 * ga, t0 + 3 * gt), 1.03), ((a1 - 3 * ga, t0 + 3 * gt), 1.03), ((a1 - 3 * ga, t1 - 3 * gt), 1.03), ((a0 + 3 * ga, t1 - 3 * gt), 1.03)]
            v = [(r * f * math.cos(t) * math.cos(a), r * f * math.cos(t) * math.sin(a), high * f * math.sin(t)) for (a, t), f in q + m]
            o = mesh_of("brick", v, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], look(SNOW))
            for p in o.data.polygons:
                p.use_smooth = False
            c0 = mix(SNOW, "#cfe2f4", rnd.random())
            dye(o, lambda p, n, c, c0=c0: mix(c0, SHADE, 0.55 * max(0.0, 0.45 - n.z)))
            parts.append(o)
    # the door: an arch of blocks round a dark niche
    niche = [(-0.27, 0.0), (0.27, 0.0), (0.27, 0.45)] + [(0.27 * math.cos(a), 0.45 + 0.27 * math.sin(a)) for a in np.linspace(0, math.pi, 8)[1:-1]] + [(-0.27, 0.45)]
    parts.append(dye(slab(niche, -r * 1.05, -r * 0.6, "#56779f"), lambda p, n, c: mix(c, "#8fb2d6", 0.8 - p.z)))
    for k in range(7):
        a0, a1 = math.pi * k / 7 + 0.02, math.pi * (k + 1) / 7 - 0.02
        q = [(rr * math.cos(a), 0.45 + rr * math.sin(a)) for rr, a in ((0.27, a0), (0.44, a0), (0.44, a1), (0.27, a1))]
        parts.append(slab(q, -r * 1.24, -r * 0.62, SNOW, bevel=0.018))
    for s in (-1, 1):
        for z0, z1 in ((0.0, 0.22), (0.235, 0.44)):
            parts.append(box((s * 0.355, -r * 0.93, (z0 + z1) / 2), (0.17, r * 0.62, z1 - z0), SNOW, bevel=0.018, segments=1))
    parts.append(rope([(r * 0.86, 0.10, 1.00), (r * 1.13, 0.10, 0.98), (r * 1.22, 0.10, 0.72), (r * 1.18, 0.10, 0.45), (r * 0.94, 0.10, 0.42)], 0.045, WOOD, around=7, steps=2))
    for z in (0.99, 0.43):
        parts.append(ring((r * 1.05, 0.10, z), 0.050, 0.020, "#7f8da2", count=8, around=4, flat="x"))
    for o in parts:
        dye(o, lambda p, n, c: mix(c, SHADE if c[0] > 0.8 else "#5c3a20", 0.55 * max(0.0, 0.5 - n.z)))
    made("Igloo", parts)


def cannon():
    """A snow cannon looking to -Y: Base (on the ground), Barrel (pivot in its axle, turn it round x to aim) with the empty Muzzle at its mouth. 1.2 m long."""
    steel, dark, light = "#6f7f9c", "#4a566f", "#a9b8cf"
    base = []
    for s in (-1, 1):
        cheek = slab([(-0.50, 0.17), (0.42, 0.17), (0.42, 0.34), (0.26, 0.34), (0.26, 0.45), (0.08, 0.45), (0.08, 0.60), (-0.30, 0.60), (-0.34, 0.45), (-0.50, 0.42)], -0.05, 0.05, WOOD, bevel=0.018, edge=WOOD_LIGHT)
        base.append(place(cheek, (s * 0.255, 0, 0), (0, 0, math.pi / 2)))
        for y in (-0.33, 0.28):
            wheel = turned([(0.170, -0.045), (0.170, 0.045)], (0, 0, 0), WOOD, around=12)
            dye(wheel, lambda p, n, c: mix(c, WOOD_LIGHT, 0.7 * abs(n.z)))
            base += [place(wheel, (s * 0.36, y, 0.175), (0, math.pi / 2, 0)), ball((s * 0.41, y, 0.175), (0.030, 0.055, 0.055), WOOD_DARK, around=6, rings=4)]
    base += [box((0, y, 0.24), (0.46, 0.12, 0.10), WOOD_DARK, bevel=0.012, segments=1) for y in (-0.33, 0.28)]
    base.append(box((0, 0.02, 0.33), (0.44, 0.72, 0.05), WOOD_LIGHT, bevel=0.01, segments=1))
    made("Base", base)
    prof = [(0.04, -0.50), (0.15, -0.46), (0.215, -0.36), (0.235, -0.20), (0.205, 0.30), (0.20, 0.46), (0.255, 0.49), (0.270, 0.56), (0.255, 0.64), (0.185, 0.645), (0.17, 0.45), (0.02, 0.42)]
    o = turned(prof, (0, 0, 0), steel, "shine", 15, 35)
    dye(o, lambda p, n, c: np.array(mix("#2a3446", c, 0.0)) if math.hypot(p.x, p.y) < 0.18 and p.z > 0.4 else mix(mix(c, light, 0.6 if p.z > 0.47 else 0.45 * max(0.0, -n.y)), dark, 0.45 * max(0.0, n.y)))
    barrel = [o, blob("knob", (0.065,) * 3, (0, 0, -0.53), look(steel, "shine"), around=8, rings=5)]
    barrel += [ring((0, 0, z), q, 0.026, light, "shine", count=14, around=4) for z, q in ((-0.22, 0.232), (0.14, 0.212))]
    barrel.append(rope([(0, 0.20, -0.33), (0, 0.27, -0.36), (0.02, 0.31, -0.42), (0.05, 0.36, -0.42)], 0.020, "#c99a5a", around=5, steps=2))
    barrel.append(place(lumpy(0.165, 12, 8, 3, 0.09), (0, 0, 0.62)))
    lift = -0.28
    for q in barrel:
        dye(q)
        place(q, turn=(math.pi / 2, 0, 0))
        place(q, turn=(lift, 0, 0))
    barrel += [stick((s * 0.18, 0, 0), (s * 0.33, 0, 0), 0.055, dark, "shine", around=9) for s in (-1, 1)]
    for q in barrel:
        place(q, (0, -0.02, 0.62))
    o = made("Barrel", barrel, (0, -0.02, 0.62))
    marker("Muzzle", (0, -0.02 - math.cos(lift) * 0.70, 0.62 - math.sin(lift) * 0.70), 0.0, o)


# --- for two special penguins ---

def rounded(w, h, r, steps=5):
    """A rectangle with round corners against the clock: (x, z)."""
    out = []
    for cx, cz, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 1), (-w / 2 + r, -h / 2 + r, 2), (w / 2 - r, -h / 2 + r, 3)):
        out += [(cx + r * math.cos(a), cz + r * math.sin(a)) for a in np.linspace(a0, a0 + 1, steps) * math.pi / 2]
    return out


def phonescreen():
    """A big phone in the air, looks to -Y: 1.2 m wide, 2.2 m high, 0.1 m above the ground (the origin). Screen: a mesh of its own, paint_glow, UV 0..1 from the upper left corner."""
    w, h, mid = 1.2, 2.2, 1.2
    parts = [slab(rounded(w, h, 0.17), -0.055, 0.075, "#3c4a72", "shine", bevel=0.03, edge="#8fa6e0")]
    parts.append(slab(rounded(0.26, 0.055, 0.027, 3), -0.075, -0.05, "#20263c"))
    parts[-1].data.transform(Matrix.Translation((0, 0, h / 2 - 0.10)))
    for z, long in ((0.45, 0.26), (0.12, 0.14)):
        parts.append(box((w / 2 + 0.008, 0.01, z), (0.03, 0.045, long), "#8fa6e0", "shine", bevel=0.01, segments=1))
    parts.append(ball((0.36, 0.080, 0.86), (0.10, 0.03, 0.10), "#20263c", "shine", 12, 6))
    parts.append(ball((0.36, 0.105, 0.86), (0.05, 0.015, 0.05), "#8fd8ff", "shine", 10, 5))
    frame = made("Phone", [place(dye(o), (0, 0, mid)) for o in parts], (0, 0, 0))
    sw, sh = w - 0.13, h - 0.13
    pts = rounded(sw, sh, 0.12)
    v = [(0, 0)] + pts
    n = len(pts)
    o = mesh_of("screen", [(x, -0.062, mid + z) for x, z in v], [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)], look("#ffffff", "glow"), [(x / sw + 0.5, z / sh + 0.5) for x, z in v])
    if o.data.polygons[0].normal.y > 0:
        o.data.flip_normals()
    dye(o, lambda p, m, c: mix("#7fd4ff", "#d58cff", smooth(-0.9, 0.9, (p.z - mid) * 0.6 + p.x)))
    made("Screen", [o], (0, 0, mid), frame)


def pixelblock():
    """A cube of snow, 0.6 m, with glowing edges and little cubes that stick out; the origin in the middle."""
    s = 0.6
    o = box((0, 0, 0), (s, s, s), SNOW, bevel=0)
    for p in o.data.polygons:
        p.use_smooth = False
    parts = [dye(o, lambda p, n, c: mix(c, SHADE, 0.45 - 0.4 * n.z))]
    b = 0.050
    for i in range(3):
        for p in (-1, 1):
            for q in (-1, 1):
                at = [0, 0, 0]
                at[(i + 1) % 3], at[(i + 2) % 3] = p * s / 2, q * s / 2
                size = [b, b, b]
                size[i] = s + b
                parts.append(box(tuple(at), tuple(size), "#5fe3ff", "glow", bevel=0))
    rnd = random.Random(4)
    for axis in range(3):
        for sign in (-1, 1):
            used = set()
            for _ in range(4):
                cell = (rnd.randrange(4), rnd.randrange(4))
                if cell in used:
                    continue
                used.add(cell)
                at = [0, 0, 0]
                at[axis] = sign * s / 2
                at[(axis + 1) % 3], at[(axis + 2) % 3] = ((q - 1.5) * 0.125 for q in cell)
                size = [0.122] * 3
                size[axis] = 0.05
                parts.append(box(tuple(at), tuple(size), ("#dcebfa", "#bfe3f7", "#ffffff")[rnd.randrange(3)], bevel=0))
    for o in parts:
        for p in o.data.polygons:
            p.use_smooth = False
    made("Block", parts)


def drone():
    """A friendly snowball that flies: 0.8 m wide, looks to -Y; Prop0..Prop3 turn round z. The origin in the middle of the ball."""
    parts = [lumpy(0.20, 14, 9, 8, 0.03)]
    parts.append(ring((0, 0, -0.02), 0.200, 0.022, "#4d9fe0", "shine", count=14, around=4))
    for s in (-1, 1):
        parts.append(ball((s * 0.075, -0.178, 0.055), (0.036, 0.022, 0.046), "#2b2c38", "shine", 8, 5, (0, 0, s * 0.35)))
        parts.append(ball((s * 0.075 + 0.012, -0.200, 0.072), (0.012, 0.008, 0.014), "#ffffff", "glow", 6, 4))
        parts.append(ball((s * 0.130, -0.150, 0.005), (0.026, 0.012, 0.017), "#ffb9c4", around=6, rings=3, rot=(0, 0, s * 0.70)))
        parts.append(rope([(s * 0.10, y, z) for y, z in ((-0.13, -0.13), (-0.15, -0.23), (0.0, -0.25), (0.15, -0.23), (0.13, -0.13))], 0.014, "#4a566f", around=4, steps=1))
    parts.append(dye(blob("beak", (0.034, 0.055, 0.026), (0, -0.215, 0.010), look("#f9952e"), taper=0.7, around=6, rings=5)))
    parts.append(ball((0, 0, 0.215), (0.030, 0.030, 0.022), "#ff5a5a", "glow", 8, 5))
    spots = []
    for k in range(4):
        a = math.pi / 4 + math.pi / 2 * k
        x, y = 0.32 * math.cos(a), 0.32 * math.sin(a)
        spots.append((x, y))
        parts.append(stick((x * 0.5, y * 0.5, 0.05), (x, y, 0.10), 0.022, "#5f7090", "shine", around=6))
        parts.append(turned([(0.034, 0.07), (0.040, 0.10), (0.034, 0.135)], (x, y, 0), "#4d9fe0", "shine", 9))
    body = made("Drone", parts)
    for k, (x, y) in enumerate(spots):
        blades = [ball((0, 0, 0), (0.022, 0.022, 0.018), "#ffc63a", "shine", 5, 3)]
        for s in (-1, 1):
            blades.append(ball((s * 0.075, 0, 0.004), (0.070, 0.022, 0.006), "#dff3ff", around=6, rings=3, rot=(s * 0.25, 0, 0)))
        made("Prop%d" % k, [place(dye(o), (x, y, 0.150)) for o in blades], (x, y, 0.150), body)


ALL = (flag_blue, flag_orange, bush, snowman, fish, heart, cup, snowball, bigball, cannon, frost, icicle, bouncyball, boomerang, melonball, magicball, potion, goldball, rocketball,
       rainbowball, icefish, iglooshield, phonescreen, pixelblock, drone, soapbubble, star)

if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    os.makedirs(os.path.join(shapes.OUT, "battle"), exist_ok=True)
    for piece in ALL:
        if not names or piece.__name__ in names:
            shapes.reset()
            piece()
            shapes.export("battle/" + piece.__name__)
