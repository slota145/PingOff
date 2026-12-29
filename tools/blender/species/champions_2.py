"""The three champions of the second map of the kart race, rivals only: champ_candy, champ_sea, champ_castle (docs/references/kart_champions_2.jpg).
Like champions.py: they are seen from behind most of the time."""
import math

import bmesh
import numpy as np
from mathutils import Matrix

from penguin_base import lay, plain, smooth
from shapes import blob, material, painted, sheet, tube
from species.champions import BLACK, COMMON, clear, looks_out
from species.dressed import power
from species.friends import bow_folds, bow_half, bow_tie, hair_uv, lively_eyes, smile, smooth_step
from species.heroes import cape, skin
from species.special import button, one_sided, turned
from species.wild import dark_wings, unit

TAU = 2 * math.pi


def behind(p, things, at, big=1.0, lean=0.0):
    """Things made for the front (at -Y) go to the back."""
    for o in things:
        o.data.transform(Matrix.Translation(at) @ Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Rotation(lean, 4, "X") @ Matrix.Scale(big, 4))
    p.add("Body", *things)


# --- champ_candy: a cupcake on the head, a striped apron ---

PINK, CAKE, PAPER, PAPER_DARK, STRIPE = "#ff9cc6", "#c9803c", "#ffe0a4", "#e3a95c", "#f0637a"


def cupcake(p):
    lean, tip = 0.05, 0.10  # to the back, to its left
    up = unit((math.sin(tip), math.sin(lean), 1.0))
    x = unit(np.cross((0, 1, 0), up))
    y = np.cross(up, x)
    base = np.array((0.0, 0.015, 0.250))

    def at(a, r, h):
        return base + x * math.sin(a) * r - y * math.cos(a) * r + up * h
    # the paper cup in folds: every second point lies deeper
    n = 52

    def fold(u, v):
        i = round(u * n) % n
        deep = 0.026 * (i % 2) * (0.35 + 0.65 * v)
        return at(TAU * i / n, 0.262 + 0.112 * v - deep, 0.02 + 0.268 * v - 0.010 * (i % 2) * (v > 0.9))
    o = sheet("paper", fold, n, 3, material("paper", PAPER, 0.85), closed=True, flat=True)
    o.data.materials.append(material("paper_dark", PAPER_DARK, 0.9))
    for f in o.data.polygons:
        f.material_index = (f.index % n) % 2
    p.add("Head", o)
    p.add("Head", tube("crumb", [at(a, 0.352, 0.292) for a in np.linspace(0, TAU, 24, endpoint=False)], 0.030, material("cake", CAKE, 0.95), 7, 1, closed=True))
    rows = ((0.330, 0.275), (0.404, 0.282), (0.438, 0.325), (0.418, 0.385), (0.352, 0.418), (0.366, 0.448), (0.336, 0.505), (0.262, 0.530), (0.262, 0.556), (0.222, 0.606), (0.130, 0.632), (0.060, 0.645), (0.001, 0.648))
    m = len(rows) - 1
    icing = material("icing", PINK, 0.35)

    def swirl(u, v):
        k = round(v * m)
        r, h = rows[k]
        a = TAU * u
        wave = math.sin(a * 6 + k * 0.7)
        drop = 0.052 * max(0.0, math.sin(a * 5 + 0.6)) ** 1.5 * max(0.0, 1 - k / 2.5)
        return at(a, r * (1 + 0.040 * wave), h + 0.010 * wave - drop + 0.018 * math.sin(a + k * 0.5) * (2 < k < 11))
    p.add("Head", sheet("icing", swirl, 40, m, icing, closed=True))
    light = material("icing_light", "#ffd0e4", 0.3)
    for a0, k in ((-0.9, 2), (0.35, 5), (1.9, 2), (3.0, 5), (4.0, 2)):  # shining places
        p.add("Head", tube("shine", [np.array(swirl((a0 + t) / TAU, (k + 0.0) / m)) + unit(np.array(swirl((a0 + t) / TAU, k / m)) - base - up * 0.3) * 0.004 for t in np.linspace(0, 0.42, 5)], [0.004, 0.013, 0.015, 0.013, 0.004], light, 6, 2))
    rng = np.random.default_rng(5)
    tints = ["#5cc4f0", "#ffd84a", "#ff5f7e", "#7bd46a", "#ffffff"]
    for i in range(44):  # hundreds and thousands
        k = (1, 2, 2, 3, 5, 5, 6, 8, 9)[i % 9]
        u = (i * 0.381 + rng.uniform(0, 0.02)) % 1.0
        q = np.array(swirl(u, k / m))
        out = unit(q - (base + up * (rows[k][1] - 0.10)))
        side = unit(np.cross(out, up)) * math.cos(i * 1.7) + unit(np.cross(out, np.cross(out, up))) * math.sin(i * 1.7)
        q = q + out * 0.006
        p.add("Head", tube("sprinkle", [q - side * 0.026, q + side * 0.026], 0.0125, material("sprinkle%d" % (i % 5), tints[i % 5], 0.4), 6, 2))
    top = base + up * 0.700
    red = material("cherry", "#e0202f", 0.15)
    p.add("Head", blob("cherry", (0.088, 0.088, 0.080), top, red, around=18, rings=11), blob("glint", (0.024, 0.014, 0.018), top + (-0.034, -0.068, 0.036), material("glint", "#ffd9dc", 0.2), rot=(-0.5, 0, -0.4), around=8, rings=5),
          tube("stem", [top + up * 0.066, top + up * 0.13 + x * 0.018, top + up * 0.185 + x * 0.062, top + up * 0.215 + x * 0.115], [0.012, 0.010, 0.010, 0.015], material("stem", "#7a5a2c", 0.7), 6, 3))


def apron(p):
    def paint(a, v):
        u = a / TAU + 0.5
        c = plain(np.zeros(u.shape + (3,)), "#fff8f4")
        return lay(c, STRIPE, smooth(0.25 - np.abs(u - 0.5), 0.02))
    cloth = painted("stripes", paint, 128)
    cloth.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
    edge = material("apron_edge", "#e04a66", 0.85)
    body = skin(p)
    low, waist, high = 0.200, 0.520, 0.800

    def half(z):
        return 0.60 + 0.02 * (z - waist) / 0.28 if z > waist + 0.05 else 0.62 + 0.62 * smooth_step((waist + 0.05 - z) / 0.12)

    def front(u, v):
        z = high - (high - low) * v
        b = u * 2 - 1
        z += 0.050 * abs(b) ** 4 * v
        return body(b * half(z), z, 0.024 + 0.010 * math.cos(b * 13) * v ** 2)
    o = sheet("apron", front, 24, 14, cloth)
    if sum(f.normal.y for f in o.data.polygons) > 0:
        o.data.flip_normals()
    hair_uv(o, 24, 14, False, u=(0, 9), v=(0, 1))
    p.add("Body", o)
    rim = [front(0, v) for v in np.linspace(0, 1, 13)] + [front(u, 1) for u in np.linspace(0, 1, 15)[1:]] + [front(1, v) for v in np.linspace(1, 0, 13)[1:]] + [front(u, 0) for u in np.linspace(1, 0, 7)[1:-1]]
    p.add("Body", tube("rim", rim, 0.0125, edge, 6, 1, closed=True))
    for side in (-1, 1):  # over the shoulders and round the waist
        p.add("Body", tube("strap", [body(side * a, z, 0.016) for a, z in ((0.60, 0.795), (0.95, 0.875), (1.6, 0.925), (2.4, 0.935), (math.pi, 0.935))], 0.016, edge, 7, 3, wide=1.7),
              tube("belt", [body(side * a, waist - 0.015 + 0.02 * math.cos(a), 0.012) for a in np.linspace(1.10, math.pi, 9)], 0.017, edge, 7, 2, wide=1.0))
    knot = np.array(body(math.pi, waist, 0.045))
    dark = material("apron_fold", "#b8324c", 0.85)
    things = [blob("knot", (0.048, 0.044, 0.052), (0, -0.010, 0), edge)]
    for side in (-1, 1):
        things += [bow_half(side, 0.036, edge)] + bow_folds(side, dark)
    behind(p, things, knot, 1.45)
    ends = []
    for side in (-1, 1):
        o = tube("end", [(side * 0.02, 0.01, -0.02), (side * 0.07, 0.045, -0.11), (side * 0.10, 0.05, -0.20), (side * 0.15, 0.075, -0.275)], [0.018, 0.026, 0.030, 0.034], edge, 7, 3, wide=1.0)
        ends.append(o)
    p.sway("Apron", "Body", knot, ends)


def champ_candy(p):
    lively_eyes(p, "#5b82c4")
    cupcake(p)
    apron(p)
    smile(p, 0.45)
    dark_wings(p)


# --- champ_sea: a brass helmet of a diver ---

BRASS, BRASS_DARK, BRASS_LIGHT = "#d9a133", "#a8701f", "#f6cf6a"
GLOBE = 0.470
MIDDLE = np.array((0, 0, 0.030))


def helmet(p):
    def metal(a, v):
        c = plain(np.zeros(a.shape + (3,)), BRASS)
        for at, wide, color, k in ((-0.9, 0.35, BRASS_LIGHT, 0.85), (0.2, 0.25, BRASS_LIGHT, 0.5), (1.2, 0.35, "#b57d24", 0.6), (2.3, 0.30, BRASS_LIGHT, 0.7), (-2.2, 0.35, "#b57d24", 0.6)):
            c = lay(c, color, np.exp(-((a - at) / wide) ** 2) * k)
        return c
    brass = painted("brass", metal, 256)
    brass.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.30
    plain_, dark, bolt = material("brass_plain", BRASS, 0.30), material("brass_dark", BRASS_DARK, 0.45), material("bolt", BRASS_LIGHT, 0.25)
    lining = material("lining", "#6b4f26", 0.8)

    def ball(turn, tilt, r):
        s = math.sin(tilt)
        return MIDDLE + r * np.array((s * math.cos(turn), -math.cos(tilt), s * math.sin(turn)))
    hole = math.radians(52)

    def shell(r, turn_):
        return lambda u, v: ball(TAU * u * turn_, hole + (math.pi - hole) * v * 0.9999, r)
    o = sheet("shell", shell(GLOBE, -1), 36, 11, brass, closed=True)
    hair_uv(o, 36, 11, True, v=(0, 1))
    one_sided(brass, lining)
    p.add("Head", o, sheet("lining", shell(GLOBE * 0.95, 1), 28, 4, lining, closed=True))
    turns = np.linspace(0, TAU, 28, endpoint=False)

    def ring(tilt, r):
        return [ball(t, math.radians(tilt), r) for t in turns]
    p.add("Head", tube("rim", ring(53, GLOBE * 1.01), 0.040, plain_, 9, 1, closed=True, up=(0, 1, 0)), tube("rim", ring(45, GLOBE * 1.055), 0.018, dark, 7, 1, closed=True, up=(0, 1, 0)),
          tube("rim", ring(62, GLOBE * 1.01), 0.016, dark, 6, 1, closed=True, up=(0, 1, 0)))
    for k in range(10):
        q = ball(TAU * (k + 0.5) / 10, math.radians(52), GLOBE * 1.01 + 0.040)
        p.add("Head", blob("bolt", (0.021, 0.021, 0.021), q, bolt, around=8, rings=6))
    # a seam over the top and round the back
    for turn in (math.pi / 2, 0.0):
        p.add("Head", tube("seam", [ball(turn if t > 0 else turn + math.pi, abs(t), GLOBE * 1.003) for t in np.linspace(math.radians(66), TAU - math.radians(66), 25)], 0.010, dark, 5, 1, up=(1, 0, 0) if turn else (0, 0, 1)))
    for side in (-1, 1):  # round windows with bars
        d = unit((side, 0.12, 0.02))
        at = MIDDLE + d * (GLOBE - 0.030)
        p.add("Head", button("port", at, d, 0.150, 0.060, plain_, 22), button("port", at + d * 0.058, d, 0.112, 0.008, material("pane", "#2f5f78", 0.2), 20))
        e, f = unit(np.cross(d, (0, 0, 1))), np.array((0, 0, 1.0))
        c = at + d * 0.074
        p.add("Head", tube("frame", [c + (e * math.cos(t) + f * math.sin(t)) * 0.122 for t in np.linspace(0, TAU, 18, endpoint=False)], 0.022, plain_, 7, 1, closed=True, up=tuple(d)))
        for g, h in ((e, f), (f, e)):
            for s in (-0.040, 0.040):
                p.add("Head", tube("bar", [c + h * s + g * k * 0.114 + d * 0.012 * (1 - abs(k)) for k in (-1, 0, 1)], 0.0105, plain_, 6, 1, up=tuple(d)))
        for k in range(6):
            t = TAU * (k + 0.5) / 6
            p.add("Head", blob("bolt", (0.014, 0.014, 0.014), c + (e * math.cos(t) + f * math.sin(t)) * 0.124 + d * 0.020, bolt, around=7, rings=5))
    # a round window behind and the hose to the bottle
    d = unit((0, 1, 0.42))
    at = MIDDLE + d * (GLOBE - 0.028)
    p.add("Head", button("port", at, d, 0.118, 0.052, plain_, 20), button("port", at + d * 0.050, d, 0.088, 0.008, material("pane", "#2f5f78", 0.2), 18), blob("glint", (0.020, 0.010, 0.030), at + d * 0.062 + (-0.034, 0, 0.026), material("glint", "#cdefff", 0.2), around=8, rings=5))
    # glass
    glass = clear("#bfeaf8", 0.16)

    def dome(turn, v, out=0.0):
        return ball(turn, hole * v, GLOBE * (1.0 + 0.09 * (1 - v ** 4)) + out)
    p.add("Head", looks_out(sheet("glass", lambda u, v: dome(TAU * u, max(v, 0.001)), 28, 7, glass, closed=True), (0, -1, 0)))
    glint = material("glint_w", "#ffffff", 0.2)
    for t0, t1, k, r in ((2.75, 2.05, 0.80, 0.013), (2.98, 2.90, 0.80, 0.011)):
        p.add("Head", tube("glint", [dome(t, k, -0.004) for t in np.linspace(t0, t1, 6)], [r * 0.4, r, r * 1.1, r * 1.1, r, r * 0.4], glint, 6, 2, up=(0, 1, 0)))


def starfish(p):
    d = unit((0.42, -0.42, 0.80))
    at = MIDDLE + d * (GLOBE - 0.008)
    e = unit(np.cross((0, 0, 1), d))
    f = np.cross(d, e)
    orange, spot, ink = material("star", "#ff7f3a", 0.7), material("star_spot", "#ffc27a", 0.7), material("eye", "#15110f", 0.12)

    def point(u, v):
        a = TAU * u
        k = abs(math.cos(2.5 * a))
        r = (0.092 + 0.118 * k ** 1.7) * math.sin(math.pi / 2 * min(1.0, v * 1.0001))
        thick = 0.062 * max(0.0, math.cos(math.pi / 2 * v)) ** 0.6
        return at + (e * math.cos(a) + f * math.sin(a)) * r + d * (thick - 0.55 * r * r / GLOBE)
    o = sheet("star", lambda u, v: point(u, max(0.004, v)), 40, 6, orange, closed=True)
    p.add("Head", looks_out(o, tuple(d)))
    for i in range(5):
        for r, big in ((0.120, 0.014), (0.160, 0.010)):
            q = at + (e * math.cos(TAU * i / 5) + f * math.sin(TAU * i / 5)) * r + d * (0.036 - 0.15 * r)
            p.add("Head", blob("spot", (big, big, big), q, spot, around=7, rings=5))
    for side in (-1, 1):
        q = at + e * side * 0.036 + f * 0.012 + d * 0.058
        p.add("Head", blob("eye", (0.016, 0.016, 0.020), q, ink, around=9, rings=6), blob("shine", (0.006, 0.006, 0.006), q + d * 0.013 + f * 0.006, material("shine", "#ffffff", 0.2), around=6, rings=4))
    p.add("Head", tube("smile", [at + e * t * 0.030 - f * (0.012 + 0.014 * (1 - t * t)) + d * 0.060 for t in np.linspace(-1, 1, 7)], 0.0055, ink, 5, 1))


def collar(p):
    body = skin(p)
    brass, dark, bolt = material("brass_plain", BRASS, 0.30), material("brass_dark", BRASS_DARK, 0.45), material("bolt", BRASS_LIGHT, 0.25)
    rows = ((0.905, 0.010), (0.880, 0.040), (0.840, 0.034), (0.770, 0.046), (0.700, 0.050), (0.672, 0.046), (0.660, 0.020))

    def plate(u, v):
        a = TAU * u - math.pi
        z, out = rows[round(v * 6)]
        front = max(0.0, math.cos(a)) ** 2 + max(0.0, -math.cos(a)) ** 2 * 0.6
        return body(a, z - 0.055 * front * v, out)
    p.add("Body", sheet("plate", plate, 40, 6, brass, closed=True))
    for v, r in ((1 / 6, 0.030), (5 / 6, 0.016)):
        p.add("Body", tube("edge", [plate(u, round(v * 6) / 6) for u in np.linspace(0, 1, 36, endpoint=False)], r, dark if v > 0.5 else brass, 7, 1, closed=True))
    for k in range(10):
        q = np.array(plate((k + 0.5) / 10, 4 / 6))
        p.add("Body", blob("bolt", (0.021, 0.021, 0.021), q, bolt, around=8, rings=6))
    # one bottle of air on the back, with straps and a valve
    low = 0.300 - p.body_z
    teal, band = material("bottle", "#2fa6a0", 0.35), material("band", "#6b4a2c", 0.8)
    y = float(np.array(body(math.pi, 0.45, 0.115))[1])
    p.add("Body", turned("bottle", (0, y, low), (0, 0, 1), ((-0.085, 0), (-0.030, 0.012), (0, 0.045), (0, 0.310), (-0.022, 0.350), (-0.070, 0.378), (-0.100, 0.385)), teal, (0.128, 0.128), up=(0, 1, 0), around=20))
    for z in (0.085, 0.265):
        p.add("Body", turned("band", (0, y, low + z), (0, 0, 1), ((0.002, 0), (0.009, 0.004), (0.009, 0.034), (0.002, 0.038)), band, (0.128, 0.128), up=(0, 1, 0), around=20))
        p.add("Body", tube("strap", [body(a, 0.300 + z + 0.02, 0.012) for a in np.linspace(math.pi - 1.9, math.pi + 1.9, 13)], 0.014, band, 6, 1, wide=1.0))
    p.add("Body", turned("valve", (0, y, low + 0.380), (0, 0, 1), ((0, 0), (0, 0.030), (-0.010, 0.040), (-0.010, 0.062)), brass, (0.040, 0.040), up=(0, 1, 0), around=12),
          tube("hose", [(0.02, y, low + 0.415), (0.10, y + 0.02, low + 0.47), (0.15, y - 0.06, low + 0.56), (0.12, y - 0.20, low + 0.66)], 0.024, material("hose", "#46505c", 0.6), 8, 4))


def champ_sea(p):
    mesh = bmesh.new()  # nobody can see the back of the head in the helmet
    mesh.from_mesh(p.parts["Head"].data)
    bmesh.ops.delete(mesh, geom=[f for f in mesh.faces if f.calc_center_median().y > 0.2 * p.hr], context="FACES")
    mesh.to_mesh(p.parts["Head"].data)
    mesh.free()
    lively_eyes(p, "#5b82c4")
    helmet(p)
    starfish(p)
    collar(p)
    smile(p, 0.45)
    dark_wings(p)


# --- champ_castle: a small count with a high collar ---

NIGHT, CLOAK, WINE = "#463a62", "#4a2a72", "#b02556"


def high_collar(p):
    outside, inside = material("cape", CLOAK, 0.75), material("cape_wine", WINE, 0.7)
    body = skin(p)

    def leaf(side, out):
        def point(u, v):
            a = 0.80 + (math.pi - 0.80) * u  # from the front corner to the middle of the neck
            low = np.array(body(a, 0.905 - 0.060 * (1 - u) ** 2, 0.035))
            corner = max(0.0, 1 - u / 0.42)
            high = 0.205 + 0.190 * corner ** 1.3
            flare = (0.140 + 0.240 * corner) * v ** 1.3
            e = 1.15 * corner + a * (1 - corner) + 0.45 * corner  # the front corners stand out to the sides and show their lining
            q = low + np.array((math.sin(e), -math.cos(e) * 0.75, 0)) * (flare + out) + (0, 0.10 * corner * v, high * v)
            return q * (side, 1, 1)
        return point
    for side in (-1, 1):
        for out, mat, sign in ((0.0, inside, -1), (0.013, outside, 1)):
            o = sheet("collar", leaf(side, out), 16, 7, mat)
            q = np.array([f.normal.x * f.center.x + f.normal.y * f.center.y for f in o.data.polygons]).sum()
            if q * sign < 0:
                o.data.flip_normals()
            p.add("Body", o)
        f = leaf(side, 0.006)
        p.add("Body", tube("edge", [f(0, v) for v in np.linspace(0, 1, 6)] + [f(u, 1) for u in np.linspace(0, 1, 13)[1:]], 0.012, outside, 6, 1))


def tuft(p):
    hair = material("tuft", NIGHT)
    for x, h, lean, k in ((-0.045, 0.085, -0.055, 0.034), (0.0, 0.120, 0.0, 0.036), (0.045, 0.085, 0.060, 0.034)):
        top = np.array((x, 0.02, p.hr * 0.92))
        p.add("Head", tube("tuft", [top, top + (lean * 0.4, 0.01, h * 0.55), top + (lean, 0.03, h)], [k, k * 0.72, 0.003], hair, 8, 3))


def champ_castle(p):
    lively_eyes(p, "#7a4fc0")
    cape(p, CLOAK, WINE, 0.120, 0.200, 0.620, 0.600)
    high_collar(p)
    bow_tie(p)
    tuft(p)
    root = p.at("Head", 0.0, p.s["beak_at"])
    w, long, high = p.s["beak"]
    for side in (-1, 1):  # two tiny teeth, more funny than sharp
        p.add("Head", blob("fang", (0.016, 0.013, 0.031), root + (side * w * 0.60, -long * 0.36, -high * 0.55), material("fang", "#ffffff", 0.3), rot=(math.pi, side * 0.10, 0), taper=0.75, axis=2, around=9, rings=6))
    smile(p, 0.45)


SPECIES = {
    "champ_candy": dict(COMMON, top=2.22, dress=champ_candy),
    "champ_sea": dict(COMMON, top=1.80, dress=champ_sea),
    "champ_castle": dict(COMMON, top=1.72, back=NIGHT, cap=NIGHT, under="#5c4d80", dress=champ_castle),
}
