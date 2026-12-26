"""daniel, krzychu, unicorn (docs/references/penguins_13.jpg)."""
import math

import bpy
import numpy as np
from mathutils import Matrix

from penguin_base import belly_and_back, face_mask, lay, oval, plain, smooth, tuft
from shapes import blob, join, material, painted, parent, sheet, tube
from species.dressed import power, unit
from species.friends import glow, hair_uv, in_wing, lively_eyes, lock, smile, smooth_step
from species.heroes import cape, curve, skin
from species.matter import leaf
from species.special import button, set_uv, turned
from species.wild import dark_wings

TAU = 2 * math.pi


# --- shared ---

def ear(p, base, up, look, long, wide, outer, inner, fat=1.75, deep=0.42, hollow=0.72, part="Head"):
    """A hollow ear: a pointed leaf along up that opens towards look."""
    up = unit(up)
    look = unit(np.array(look, float) - up * np.dot(look, up))
    across = np.cross(up, look)

    def point(u, v, k=1.0, rise=0.0, high=1.0):
        a = TAU * u
        w = wide * (0.45 + 0.55 * math.sin(min(1.0, v / 0.42) * math.pi / 2)) * max(0.0, 1 - v ** fat) ** 0.80 * k + 0.003
        d = math.sin(a) * w * deep
        return np.array(base) + across * math.cos(a) * w + look * (d * (0.25 if d > 0 else 1.0) + rise * (1 - v) ** 0.5) + up * v * long * high
    p.add(part, sheet("ear", point, 16, 10, outer, closed=True, caps=True),
          sheet("ear_in", lambda u, v: point(u, 0.10 + 0.9 * v, hollow, wide * 0.10, 0.90), 14, 8, inner, closed=True, caps=True))


def props(p, states, name, part, pivot, objects, hold=None):
    """Something that is there only while a trick shows it (channel "prop" = one of the states; state 0 = always except then)."""
    title = "Prop%s%s" % (states, name)
    thing = p.hold(title, hold, pivot, objects) if hold else p._loose(title, part, pivot, objects)
    thing.scale = (0.001, 0.001, 0.001)  # invisible in the bare model, the game makes it big (penguin.gd)
    return thing


def moved(objects, matrix):
    for o in objects:
        o.data.transform(matrix)
    return objects


# --- daniel: a friendly giant with the antlers of a deer ---

BROWN, MILK = "#744a30", "#f0dfc0"
CHECK = 0.150  # one dark and one light stripe of the shirt, metres


def plaid():
    """Green checks; the picture repeats in both directions."""
    def paint(a, v):
        u = a / TAU + 0.5
        c = plain(np.zeros(u.shape + (3,)), "#5fa463")
        for t in (u, v):
            c = c * (1 - 0.30 * smooth(0.25 - np.abs(t - 0.5), 0.02))[..., None]
        for t in (u, v):
            c = lay(c, "#24563a", (smooth(0.022 - np.abs(t - 0.5), 0.012) * 0.45))
            c = lay(c, "#8cc886", (smooth(0.016 - np.abs(np.abs(t - 0.5) - 0.5), 0.012) * 0.55))
        return c
    mat = painted("shirt", paint, 128)
    mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
    return mat


def daniel_body(p, a, v, s):
    c = belly_and_back(p, a, v, s)
    x, z, front = p[..., 0], p[..., 2], p[..., 1] < 0
    for x0, z0, lean, half in ((-0.05, 0.62, 0.25, 0.085), (0.015, 0.50, 0.35, 0.10), (0.07, 0.60, 0.15, 0.06)):  # a tuft on the chest
        t = (z - z0) / half
        c = lay(c, "#d9c3a2", smooth(0.010 * np.sqrt(np.clip(1 - t * t, 0, 1)) - np.abs(x - x0 - lean * (z - z0)), 0.012) * (np.abs(t) < 1) * front * 0.8)
    return c


def daniel_shirt(p):
    cloth, edge = plaid(), material("shirt_edge", "#2f6b42", 0.9)
    on = skin(p)
    hem, top = 0.330, 1.120

    def open_(z):  # half of the opening in front, as an angle
        return 0.40 + 0.05 * max(0.0, 0.55 - z)

    def shirt(a, z, out=0.0):
        """a goes round from the front (0 .. 2 pi)."""
        k = (z - hem) / (top - hem)
        fold = 0.007 * math.sin(a * 9 + 3 * k) * (1 - k) + 0.006 * math.sin(a * 5 - 4 * k)
        return on(math.atan2(math.sin(a), math.cos(a)), z, 0.024 + 0.030 * (1 - k) ** 1.6 + fold + out)

    def at(u, v, out=0.0):
        z = hem + (top - hem) * v
        w = open_(z)
        return shirt(w + (TAU - 2 * w) * u, z, out)
    across, along = 44, 11
    o = sheet("shirt", at, across, along, cloth)
    set_uv(o, [((i / across - 0.5) * 2.42 / CHECK, (top - hem) * j / along / CHECK) for j in range(along + 1) for i in range(across + 1)])
    p.add("Body", o)
    line = [at(0, v) for v in np.linspace(1, 0, 9)] + [at(u, 0) for u in np.linspace(0, 1, 40)[1:]] + [at(1, v) for v in np.linspace(0, 1, 9)[1:]]
    p.add("Body", tube("edge", line, 0.0125, edge, 6, 1))
    for side in (-1, 1):  # the strips with the buttons
        p.add("Body", tube("strip", [shirt(side * (open_(z) + 0.085), z, 0.003) for z in np.linspace(hem + 0.01, top - 0.02, 9)], 0.0055, edge, 5, 1))
    for z in (0.44, 0.60, 0.76, 0.91):
        q = shirt(-open_(z) - 0.045, z, 0.002)
        p.add("Body", button("button", q, shirt(-open_(z) - 0.045, z, 0.05) - q, 0.017, 0.012, material("button", "#a9a56a", 0.5), 10))

    def pocket(u, v):
        return shirt(0.80 + 0.40 * (u - 0.5), 0.735 + 0.155 * (v - 0.5), 0.011 * min(1.0, 8 * min(u, 1 - u, v, 1 - v) + 0.3))
    q = sheet("pocket", pocket, 6, 6, cloth)
    set_uv(q, [((i / 6) * 0.18 / CHECK + 0.27, (j / 6) * 0.155 / CHECK + 0.1) for j in range(7) for i in range(7)])
    rim = [(0, 1), (0, 0.12), (0.5, 0.0), (1, 0.12), (1, 1), (0.5, 1)]
    flap = [(0, 0.76), (0.25, 0.70), (0.5, 0.60), (0.75, 0.70), (1, 0.76)]
    p.add("Body", q, tube("rim", [pocket(*k) for k in rim], 0.0055, edge, 5, 4, closed=True), tube("flap", [pocket(*k) for k in flap], 0.0055, edge, 5, 2))

    first = 0.30

    def collar(u, v):
        a = first + (TAU - 2 * first) * u
        b = min(a, TAU - a)
        rise = smooth_step((b - first) / 1.3)
        high = 1.055 + 0.075 * rise
        tip = max(0.0, 1 - (b - first) / 0.34)
        if v < 0.35:
            k = v / 0.35
            return on(math.atan2(math.sin(a), math.cos(a)), high - 0.05 * (1 - k), 0.004 + 0.034 * k)
        k = (v - 0.35) / 0.65
        turn = a + (0.10 * tip * k) * (1 if a < math.pi else -1)
        return on(math.atan2(math.sin(turn), math.cos(turn)), high - (0.110 + 0.055 * tip ** 1.3) * k, 0.038 + 0.026 * math.sin(math.pi * min(1.0, 0.15 + 0.7 * k)) + 0.012)
    o = sheet("collar", collar, 48, 7, cloth)
    set_uv(o, [((i / 48 - 0.5) * 2.42 / CHECK, (j / 7) * 0.17 / CHECK + 0.25) for j in range(8) for i in range(49)])
    line = [collar(0, v) for v in np.linspace(0.35, 1, 4)] + [collar(u, 1) for u in np.linspace(0, 1, 44)[1:]] + [collar(1, v) for v in np.linspace(1, 0.35, 4)[1:]]
    p.add("Body", o, tube("edge", line, 0.0095, edge, 6, 1))

    for side, tag in ((-1, "L"), (1, "R")):  # rolled-up sleeves
        c, s = math.cos(0.50 * side), math.sin(0.50 * side)

        def round_(t, u, x, y, c=c, s=s, tag=tag):
            q, w = math.cos(TAU * u) * x, math.sin(TAU * u) * y
            return in_wing(p, tag, t) + np.array((q * c - w * s, q * s + w * c, 0))

        def sleeve(u, v):
            grow = math.sin(math.pi / 2 * min(1.0, 0.04 + v / 0.28)) ** 0.75
            return round_(-0.03 + 0.55 * v, u, 0.086 * grow, (0.150 - 0.012 * v) * grow)

        def cuff(u, v):
            t, k = ((0.47, 0.9), (0.475, 1.10), (0.52, 1.15), (0.60, 1.17), (0.612, 1.08), (0.60, 0.7))[round(v * 5)]
            return round_(t, u, 0.084 * k, 0.135 * k)
        for name, shape, rows, mat in (("sleeve", sleeve, 9, cloth), ("cuff", cuff, 5, cloth)):
            o = sheet(name, shape, 18, rows, mat, closed=True, caps=True)
            hair_uv(o, 18, rows, True, u=(0, 5), v=(0.2, 0.2 + (3.6 if rows == 9 else 1.0)))
            join(p.parts["Wing" + tag], [o])
        for t in (0.475, 0.612):
            join(p.parts["Wing" + tag], [tube("edge", [round_(t, u, 0.084 * 1.13, 0.135 * 1.13) for u in np.linspace(0, 1, 20, endpoint=False)], 0.0075, edge, 5, 1, closed=True)])


def daniel_glasses(p):
    """Rectangular ones, and they stay rectangular from every side."""
    black = material("frame", "#1d1e24", 0.25)
    e, (turn, height) = p.s["eye"], p.s["eye_at"]
    half, high, thick = 0.132, 0.090, 0.0145
    hinge = {}
    middle = p.at("Head", turn, height)
    lean = 0.26  # how far each half is turned to its side
    for side in (-1, 1):
        x = np.array((math.cos(lean * side), math.sin(lean * side), 0))
        out = np.array((math.sin(lean * side), -math.cos(lean * side), 0))
        z = np.array((0, 0, 1.0))
        at = middle * (side, 1, 1) + out * e * 0.80 + z * 0.004 + x * side * 0.002

        def corner(t, grow, at=at, x=x, z=z):
            c, s = power(math.cos(t), 0.30), power(math.sin(t), 0.30)
            return at + x * c * (half + grow) * (1 - 0.055 * (s < 0)) + z * s * (high + grow)

        def frame(u, v, corner=corner, out=out):
            t = TAU * v + math.pi / 4
            brow = 0.010 * max(0.0, math.sin(t)) ** 4  # heavier at the top
            g, o = ((0, -0.016), (0, 0.012), (0.004, 0.017), (2 * thick - 0.004 + brow, 0.017), (2 * thick + brow, 0.012), (2 * thick + brow, -0.016))[round(u * 6) % 6]
            return corner(t, g) + out * o
        p.add("Head", sheet("frame", frame, 6, 40, black, closed=True))
        hinge[side] = at + x * side * (half + thick) + z * high * 0.62
        inner = at - x * side * (half + thick * 0.6) + z * high * 0.42
        p.add("Head", tube("bridge", [inner, (inner[0] * 0.45, inner[1] - 0.012, inner[2] + 0.018), (0, inner[1] - 0.016, inner[2] + 0.022)], [0.019, 0.0165, 0.0165], black, 8, 3, up=(0, 1, 0)))
        line = [hinge[side], hinge[side] + (side * 0.016, 0.035, 0.0)]
        for a, v, o in ((1.18, 0.575, 0.022), (1.50, 0.570, 0.016), (1.82, 0.555, 0.014), (2.02, 0.505, 0.012)):
            line.append(p.at("Head", a * side, v, o))
        p.add("Head", tube("temple", line, [0.019, 0.019, 0.0165, 0.015, 0.015, 0.012], black, 8, 4, wide=0.75))


ANTLER = (((0.150, 0.030, 0.285), 0.045), ((0.265, 0.075, 0.375), 0.044), ((0.385, 0.120, 0.440), 0.043), ((0.465, 0.155, 0.555), 0.041), ((0.480, 0.180, 0.690), 0.038), ((0.455, 0.195, 0.765), 0.035))


def daniel_antlers(p):
    bone, tip = material("horn", "#a87448", 0.75), material("leaf", "#6fae4e", 0.7)
    line = curve([(*q, r) for q, r in ANTLER], 5)
    lamps = {1: [], 2: [], 3: []}
    colors = [glow(material("lamp_" + k, c, 0.3), c, 0.9) for k, c in (("red", "#ff5a52"), ("gold", "#ffd23f"), ("blue", "#4fc3ff"))]
    wire = material("wire", "#2f7a45", 0.6)
    snow = material("snowcap", "#f7fbff", 0.9)
    caps, birds = [], []
    for side in (-1, 1):
        flip = np.array((side, 1, 1))
        p.add("Head", tube("antler", [q[:3] * flip for q in line], list(line[:, 3]), bone, 9, 1), blob("root", (0.060, 0.060, 0.038), ANTLER[0][0] * flip, bone),
              blob("end", (0.0355,) * 3, line[-1][:3] * flip, bone, around=10, rings=6))
        for k, ends, r in ((8, ((0.02, -0.050, 0.080), (0.005, -0.075, 0.150)), 0.036), (14, ((-0.045, -0.040, 0.075), (-0.070, -0.060, 0.160)), 0.036), (4, ((-0.005, -0.040, 0.060), (-0.015, -0.055, 0.105)), 0.033)):
            root = line[k][:3]
            points = [root * flip] + [(root + q) * flip for q in ends]
            p.add("Head", tube("tine", points, [r, r * 0.96, r * 0.82], bone, 9, 4), blob("end", (r * 0.83,) * 3, points[-1], bone, around=9, rings=6))
        for k, (q, along, out, size) in enumerate((((0.170, 0.02, 0.315), (-0.25, -0.35, 1.0), (0.3, -1, 0.2), 0.115), ((0.300, 0.065, 0.380), (0.35, -0.35, -0.75), (0.2, -1, 0.3), 0.080),
                                                   ((0.455, 0.12, 0.520), (1.0, -0.15, 0.25), (0, -1, 0.6), 0.120 if side > 0 else 0.085))):
            p.add("Head", leaf(np.array(q) * flip, np.array(along) * flip, np.array(out) * flip, size, size * 0.30, tip, 0.15))
        # what the trick puts on them: fairy lights (states 1, 2, 3 = both), snow (4), two small birds (5: with the lights)
        coil = []
        for t in np.linspace(0.03, 0.97, 44):
            i = t * (len(line) - 1)
            q = line[int(i)] * (1 - i % 1) + line[min(int(i) + 1, len(line) - 1)] * (i % 1)
            a = t * TAU * 5.5
            coil.append(q[:3] * flip + np.array((math.cos(a) * 0.7, math.sin(a), -math.cos(a) * 0.7)) * (q[3] + 0.005))
        lamps[3].append(tube("wire", coil, 0.0065, wire, 5, 1))
        for i in range(9):
            q = coil[3 + i * 4 + i // 3]
            lamps[1 + i % 2].append(blob("lamp", (0.030, 0.030, 0.038), q + np.array((0, -0.012, -0.012)), colors[(i + (side > 0)) % 3], around=8, rings=6))
        for k in range(1, len(line) - 2, 2):
            q = line[k]
            caps.append(blob("cap", (0.060, 0.054, 0.036), q[:3] * flip + (0, 0, q[3] * 0.75), snow, around=10, rings=6))
        caps.append(blob("cap", (0.050, 0.048, 0.052), line[-1][:3] * flip + (0, 0, 0.020), snow, around=10, rings=6))
        x, y, z = (line[14][:3] + (-0.070, -0.060, 0.165)) * flip if side > 0 else (line[8][:3] + (0.005, -0.075, 0.150)) * flip
        red, fluff, beak_ = material("robin", "#e8643c", 0.8), material("robin_back", "#8a7768", 0.8), material("beak", "#f7a030", 0.38)
        birds += [blob("bird", (0.062, 0.070, 0.060), (x, y, z + 0.070), fluff, around=12), blob("breast", (0.050, 0.040, 0.050), (x, y - 0.036, z + 0.066), red, around=10),
                  blob("bill", (0.012, 0.030, 0.012), (x, y - 0.088, z + 0.086), beak_, taper=0.8, around=6, rings=5), blob("tail", (0.022, 0.055, 0.010), (x, y + 0.085, z + 0.085), fluff, rot=(0.5, 0, 0), around=8, rings=5)]
        birds += [blob("eye", (0.009, 0.009, 0.011), (x + k * 0.034, y - 0.060, z + 0.098), material("eye", "#15110f", 0.12), around=6, rings=5) for k in (-1, 1)]
    props(p, "1356", "LampsA", "Head", (0, 0, 0), lamps[1])
    props(p, "2356", "LampsB", "Head", (0, 0, 0), lamps[2])
    props(p, "12356", "Wire", "Head", (0, 0, 0), lamps[3])
    props(p, "4", "Snow", "Head", (0, 0, 0), caps)
    props(p, "6", "Birds", "Head", (0, 0, 0), birds)


def daniel(p):
    lively_eyes(p, "#a8794e")
    smile(p, 0.12)
    tuft(p, BROWN, size=0.115)
    outer, inner = material("ear", BROWN, 0.8), material("ear_hair", "#f0c9a8", 0.85)
    for side in (-1, 1):
        ear(p, p.at("Head", side * 1.42, 0.665, -0.030), (side, 0.06, 0.20), (side * 0.12, -1.0, -0.10), 0.275, 0.090, outer, inner, fat=1.9)
    daniel_glasses(p)
    daniel_antlers(p)
    dark_wings(p)
    daniel_shirt(p)


# --- krzychu: an elf with a bow ---

PINE, LINEN = "#33705c", "#f3e2c2"
SILVER = "#cbbd9f"


def silver_hair():
    """Silver blond strands with two shining bands (friends.hair() takes the material of this name)."""
    def paint(a, v):
        x = a / TAU + 0.5
        c = plain(np.zeros(a.shape + (3,)), SILVER)
        c = lay(c, "#a3947a", np.clip(0.36 - v, 0, 1) * 1.1)
        streak = np.sin(TAU * x * 21 + 0.7 * np.sin(v * 7)) * 0.5 + np.sin(TAU * x * 34 + 1.2 * np.sin(v * 5 + 2)) * 0.5
        c = lay(c, "#97886d", np.clip(streak - 0.30, 0, 1) * 0.75)
        c = lay(c, "#e6dbc2", np.clip(-streak - 0.20, 0, 1) * 0.75)
        ragged = 0.040 * np.abs(np.sin(TAU * x * 13 + 1.0)) + 0.030 * np.abs(np.sin(TAU * x * 29))
        for at, wide, strong in ((0.80, 0.022, 0.70), (0.30, 0.018, 0.45)):
            c = lay(c, "#fdf4df", smooth(wide + ragged - np.abs(v - at), 0.03) * strong * (0.45 + 0.55 * np.sin(TAU * x * 5 + 0.7) ** 2))
        return c
    mat = painted("hair", paint, 512)
    mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.42
    return mat


def braid(line, size, mat, up=(0, 0, 1)):
    """Two rows of plaited knots along the line; size = one number or one per point."""
    pts = np.array(line, float)
    sizes = [size] * len(pts) if isinstance(size, float) else size
    rows = curve([(*q, r) for q, r in zip(pts, sizes)], 8)
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(rows[:, :3], axis=0), axis=1))])
    out, s, i = [], 0.0, 0
    while s < way[-1]:
        q = np.array([np.interp(s, way, rows[:, k]) for k in range(4)])
        ahead = np.array([np.interp(min(s + 0.01, way[-1]), way, rows[:, k]) - np.interp(max(s - 0.01, 0), way, rows[:, k]) for k in range(3)])
        d = unit(ahead)
        n = unit(np.array(up, float) - d * np.dot(up, d))
        side = np.cross(d, n) * (1 if i % 2 else -1)
        r = q[3]
        slant = unit(d * 0.85 + side * 0.55)
        o = blob("knot", (r * 0.62, r * 0.66, r * 1.15), (0, 0, 0), mat, around=7, rings=5)
        set_uv(o, [(0.40 + 0.9 * v.co.x + 0.02 * (i % 5), 0.50 + 0.35 * v.co.z / r + 0.12 * v.co.y / r) for v in o.data.vertices])
        x = unit(np.cross(slant, n))
        at = q[:3] + side * r * 0.42
        o.data.transform(Matrix([[x[k], np.cross(slant, x)[k], slant[k], at[k]] for k in range(3)] + [[0, 0, 0, 1]]))
        out.append(o)
        s += r * 1.05
        i += 1
    return out


def krzychu_hair(p):
    silver = silver_hair()
    around, rows = 48, 12

    def edge(a):  # a parting in the middle, swept to both sides, then down behind the cheeks
        b = abs(a)
        front = 0.865 - 0.120 * smooth_step(b / 0.80) - 0.030 * math.sin(min(1.0, b / 0.8) * math.pi)
        return front + (0.16 - front) * smooth_step((b - 0.86) / 0.34)

    def crown(u, v):
        a = (u - 0.5) * TAU
        low = edge(a)
        k = 0.0 if v < 0.5 / rows else (v - 1 / rows) / (1 - 1 / rows)
        out = -0.004 if v < 0.5 / rows else 0.026 + 0.032 * k ** 1.4 + 0.004 * math.cos(a * 17) * (1 - k)
        out -= 0.020 * max(0.0, 1 - abs(a) / 0.20) * k ** 1.5
        return p.at("Head", a, low + (1 - low) * min(k, 0.9995), out)
    top = hair_uv(sheet("hair", crown, around, rows, silver), around, rows, False)
    for loop in top.data.loops:
        j, i = divmod(loop.vertex_index, around + 1)
        low = edge((i / around - 0.5) * TAU)
        top.data.uv_layers["UVMap"].data[loop.index].uv[1] = 0.275 + 0.725 * (low + (1 - low) * j / rows)
    p.add("Head", top)

    # the long hair lies on the body, over the hood: the head turns inside it
    lift = p.s["head_z"] - p.body_z
    pivot = np.array((0, 0.27, lift + 0.15))
    locks = 9

    def curtain(u, v):
        x = 2 * u - 1
        wave = (1 - abs(2 * (locks * u % 1.0) - 1)) ** 0.6
        low = -0.375 - 0.055 * (1 - x * x) + 0.018 * (1 - wave)
        z = 0.19 + (low - 0.19) * v
        a = math.pi + x * (1.52 - 0.24 * smooth_step((-0.02 - z) / 0.32))
        r = np.interp(z, (-0.45, -0.30, -0.15, 0.0, 0.10, 0.20), (0.462, 0.440, 0.410, 0.378, 0.330, 0.250))
        r += 0.014 * wave * smooth_step(v * 1.6) - 0.030 * max(0.0, (abs(x) - 0.80) / 0.20) ** 2
        return np.array((r * math.sin(a), -r * math.cos(a) * 0.95 + 0.012, z + lift)) - pivot
    cloth = hair_uv(sheet("curtain", curtain, 45, 9, silver, both=True), 45, 9, False, u=(0.75, 1.25), v=(0.60, 0.0))
    if cloth.data.polygons[45 * 4 + 22].normal.y < 0:
        cloth.data.flip_normals()
    cloth.data.materials[0].use_backface_culling = True
    # the braids meet at the back and end in one with a green ring
    join_ = p.at("Head", math.pi, 0.44, 0.066) + (0, 0, lift) - pivot
    tail = braid([join_, curtain(0.5, 0.52) + (0, 0.036, 0), curtain(0.5, 0.80) + (0, 0.036, 0)], [0.050, 0.047, 0.038], silver, (0, 1, 0))
    end = curtain(0.5, 0.83) + (0, 0.036, 0.012)
    tail += [turned("ring", end + (0, 0, -0.026), (0, 0, 1), ((0.0, 0), (0.006, 0.008), (0.006, 0.026), (0, 0.034)), material("jewel", "#2f9e52", 0.25), (0.027, 0.027), up=(0, 1, 0), around=12),
             tube("tuft", [end + (0, 0, -0.02), end + (0, 0.004, -0.055), end + (0, 0.002, -0.115)], [0.018, 0.031, 0.003], silver, 8, 4)]
    p.sway("CapeHair", "Body", pivot, [cloth] + tail)
    plait = silver.copy()  # hats hide it (wear_head.gd)
    plait.name = "braid"
    for side in (-1, 1):
        way = [p.at("Head", side * a, v, o) for a, v, o in ((0.98, 0.755, 0.030), (1.30, 0.735, 0.046), (1.72, 0.690, 0.052), (2.20, 0.610, 0.056), (2.70, 0.530, 0.058), (3.12, 0.478, 0.060))]
        p.add("Head", *braid(way, [0.034, 0.043, 0.049, 0.052, 0.054, 0.052], plait, (0, 0, 1)))

    for side, tag in ((-1, "L"), (1, "R")):  # long strands before the ears
        root = p.at("Head", 1.08 * side, 0.70, 0.0)
        ways = []
        for turn, long, wide, start in ((1.13, 0.660, 0.050, -0.16), (1.36, 0.560, 0.078, -0.04)):
            line = []
            for k in np.linspace(0, 1, 7):
                z = 0.17 - long * k
                r = float(np.interp(k, (0, 0.15, 0.33, 0.5, 0.75, 1), (0.285, 0.350, 0.382, 0.398, 0.425, 0.440)))
                b = (turn + start * k) * side
                line.append(np.array((r * math.sin(b), -r * 0.96 * math.cos(b), z)) - root)
            ways.append(lock(line, wide, 0.022, (turn * side, (0.1 * turn, 0.1 * turn + 0.20))))
        p.sway("Hair" + tag, "Head", root, ways)


def krzychu_circlet(p):
    gold, green = material("circlet", "#e0ab3a", 0.25), glow(material("gem", "#23b56a", 0.08), "#35d488", 0.35)

    def way(phase, strong):
        line = []
        for a in np.linspace(-1.22, 1.22, 41):
            b = abs(a)
            dip = -0.060 * max(0.0, 1 - b / 0.30) ** 1.2 * strong
            wave = 0.016 * math.sin(b * 6.2 + phase) * smooth_step(b / 0.25)
            v = 0.752 - 0.012 * smooth_step(b / 1.2) + dip + wave
            line.append(p.at("Head", a, v, 0.044 + 0.016 * smooth_step((b - 0.25) / 0.3) + 0.005 * math.cos(b * 6.2 + phase)))
        return line
    p.add("Head", tube("circlet", way(0.0, 1.0), 0.0115, gold, 7, 1), tube("circlet", way(math.pi, 0.35), 0.0095, gold, 7, 1))
    q = p.at("Head", 0, 0.716, 0.048)
    n = unit(p.normal("Head", 0, 0.716))
    up = unit(np.cross(n, (1, 0, 0)))
    up = up if up[2] > 0 else -up

    def stone(u, v):
        k, h = ((1.0, 0.0), (1.0, 0.010), (0.45, 0.026), (0.02, 0.027))[round(v * 3)]
        a = TAU * u
        return q + (np.array((1.0, 0, 0)) * math.cos(a) * 0.026 + up * math.sin(a) * 0.043) * k + n * h
    p.add("Head", sheet("gem", stone, 4, 3, green, closed=True, caps=True, flat=True),
          tube("setting", [q + np.array((1.0, 0, 0)) * x * 0.034 + up * z * 0.053 + n * 0.004 for x, z in ((1, 0), (0, 1), (-1, 0), (0, -1))], 0.0095, gold, 6, 1, closed=True, up=(0, 1, 0)))


def bow_shape(size, wood, wrap):
    """An elf's bow standing upright: the grip at (0, 0, 0), the string behind it (+Y). Returns the objects and the places of the string's ends."""
    line = [(0, 0.150, -0.610), (0, 0.185, -0.540), (0, 0.150, -0.430), (0, 0.055, -0.250), (0, 0.012, -0.110), (0, 0.020, 0.0),
            (0, 0.012, 0.110), (0, 0.055, 0.250), (0, 0.150, 0.430), (0, 0.185, 0.540), (0, 0.150, 0.610)]
    thick = [0.010, 0.017, 0.021, 0.025, 0.026, 0.024, 0.026, 0.025, 0.021, 0.017, 0.010]
    line = [np.array(q) * size for q in line]
    out = [tube("bow", line, [r * size for r in thick], wood, 8, 3, wide=1.25, up=(0, 1, 0)), tube("grip", [line[4] + (0, 0, 0.03), line[5], line[6] - (0, 0, 0.03)], 0.034 * size, wrap, 8, 3)]
    for k in (2, 8):
        a, b = line[k] + (line[k + 1] - line[k]) * 0.05, line[k] + (line[k - 1] - line[k]) * 0.18
        out.append(tube("wrap", [a, b], 0.030 * size, wrap, 8, 2))
    return out, (line[1], line[9])


def fletched(at, way, long, wood, white, size=1.0):
    """The feathered end of an arrow that sticks out of the quiver."""
    d = unit(way)
    x = unit(np.cross(d, (0.2, 1, 0.1)))
    out = [tube("shaft", [np.array(at), np.array(at) + d * long], 0.0085 * size, wood, 6, 1)]
    for turn in (0, 1):
        n = x if turn == 0 else np.cross(d, x)
        for s in (-1, 1):
            def vane(u, v, n=n, s=s):
                low = long * 0.42 + 0.03 * v
                return np.array(at) + d * (low + (long * 0.56) * u + 0.035 * v * (1 - u)) + n * s * (0.004 + 0.040 * size * v)
            out.append(sheet("vane", vane, 2, 1, white, both=True))
    return out


def krzychu_cloak(p):
    wood, wrap = material("wood", "#80502f", 0.6), material("wrap", "#c9b48c", 0.9)
    leather, dark = material("leather", "#8c5a36", 0.7), material("leather_dark", "#5f3a22", 0.7)
    white, line_ = material("vane", "#efe3c8", 0.9), material("string", "#6b4a35", 0.8)
    drape = cape(p, "#62993c", "#45742c", 0.210, 0.135, 0.545, 0.560)
    cloak = bpy.data.objects["SwayCape"]
    pivot = np.array(cloak.location)
    green = material("cape", "#62993c")
    on = skin(p)

    def hood(u, v):
        """The hood lies on the back: a thick fold that hangs down in the middle."""
        x = 2 * u - 1
        k = 1 - abs(x) ** 2.4
        a = math.pi - x * 1.55
        t = TAU * v
        mid = 0.965 - 0.195 * k ** 1.4
        high, thick = 0.050 + 0.130 * k ** 1.4, 0.018 + 0.072 * k
        z = mid + high * math.sin(t)
        fold = 0.012 * math.sin(3 * t + 5 * k) * k
        return on(a, z, 0.045 + 0.030 * k + (thick + fold) * math.cos(t) - 0.030 * k * math.sin(t)) - pivot
    bag = sheet("hood", hood, 28, 10, green)
    if bag.data.polygons[14].normal.y < 0:
        bag.data.flip_normals()
    folds = [tube("fold", [hood(u, v) + (0, 0.004, 0) for u in np.linspace(0.14, 0.86, 15)], 0.008, material("cape_inside", "#45742c"), 5, 1) for v in (0.045, 0.90)]

    # bow and quiver lie across the back and swing with the cloak
    lean = 0.72
    along = np.array((-math.sin(lean), 0, math.cos(lean)))
    slope = Matrix.Rotation(0.18, 4, "X")
    objects = [turned("quiver", (0, 0, -0.23), (0, 0, 1), ((-0.030, 0), (-0.012, 0.012), (0, 0.05), (0.018, 0.43), (0.006, 0.445), (-0.010, 0.42)), leather, (0.066, 0.056), up=(0, 1, 0), around=16)]
    for z, w in ((-0.19, 0.020), (0.175, 0.026)):
        objects.append(turned("band", (0, 0, z), (0, 0, 1), ((0.002, 0), (0.010, 0.004), (0.011, w * 1.4), (0.003, w * 1.6)), dark, (0.066 + (z + 0.2) * 0.04, 0.056 + (z + 0.2) * 0.04), up=(0, 1, 0), around=16))
    for s in (-1, 1):
        objects.append(tube("lace", [(s * 0.045, 0.052, -0.13), (0, 0.072, 0.0), (-s * 0.050, 0.060, 0.14)], 0.0075, dark, 5, 4))
    for i, (x, y, tilt) in enumerate(((-0.030, 0.0, -0.10), (0.012, 0.018, 0.02), (0.038, -0.012, 0.13))):
        objects += fletched((x, y, 0.16), (tilt, 0.05, 1), 0.235 + 0.02 * (i == 1), wood, white)
    # the quiver: x = to its side, z = along it
    moved(objects, Matrix.Scale(1.12, 4))
    place = Matrix.Translation(np.array((-0.205, 0.590, 0.665 - p.body_z)) - pivot) @ slope @ Matrix.Rotation(-lean, 4, "Y")
    moved(objects, place)
    join(cloak, [bag] + folds + objects)
    cloak.name = "SwayCape"
    # the bow is taken in the wing by tricks and in the battle
    bow, ends = bow_shape(1.0, wood, wrap)
    bow.append(tube("string", ends, 0.0065, line_, 5, 1, up=(1, 0, 0)))
    moved(bow, Matrix.Rotation(-math.pi / 2, 4, "Z"))  # the string to the side
    place = Matrix.Translation(np.array((-0.010, 0.645, 0.700 - p.body_z)) - pivot) @ slope @ Matrix.Rotation(-lean - 0.06, 4, "Y")
    moved(bow, place)
    first = bow[0]
    join(first, bow[1:])
    first.name = "Prop0Bow"
    parent(first, cloak)
    # the upper fold closes the gap under the chin
    neck = [on(a, 0.858 + 0.085 * smooth_step(abs(a) / 1.35), 0.002 + 0.012 * abs(a)) for a in np.linspace(-1.75, 1.75, 21)]
    p.add("Body", tube("cowl", neck, [0.020] + [0.050] * 19 + [0.020], green, 10, 1, wide=0.62))
    # the clasp: a golden leaf
    gold = material("clasp", "#e3b244", 0.3)
    q = drape(0.02, 0.52, 0.004)
    p.add("Body", leaf(q + (0.085, -0.004, 0.050), (-1.0, 0, -0.62), (0, -1, 0.25), 0.205, 0.056, gold, -0.05), tube("stem", [q + (0.080, -0.006, 0.047), q + (0.115, 0.004, 0.075)], 0.008, gold, 6, 2),
          tube("vein", [q + (0.075, -0.020, 0.044), q + (0.0, -0.028, -0.004), q + (-0.085, -0.012, -0.056)], 0.0045, material("clasp_dark", "#b07f22", 0.4), 5, 3))


def krzychu_bow(p):
    """The bow in the wing: state 1 = at rest, 2 = drawn with an arrow of ice, 3 = with a fish instead of an arrow."""
    wood, wrap, line_ = material("wood", "#80502f", 0.6), material("wrap", "#c9b48c", 0.9), material("string", "#6b4a35", 0.8)
    ice, tip = glow(material("ice", "#9fdcff", 0.12), "#7fd0ff", 0.35), glow(material("ice_tip", "#e6f8ff", 0.1), "#c6f0ff", 0.5)
    size = 0.80
    at = in_wing(p, "L", 0.86)
    bow, ends = bow_shape(size, wood, wrap)
    props(p, "123", "Bow", None, at, bow, hold="L")
    props(p, "1", "String", None, at, [tube("string", ends, 0.0055, line_, 5, 1, up=(1, 0, 0))], hold="L")
    back = np.array((0, 0.400, 0.0))
    for state, name in (("2", "Arrow"), ("3", "Fish")):
        objects = [tube("string", [ends[0], back], 0.0055, line_, 5, 1, up=(1, 0, 0)), tube("string", [back, ends[1]], 0.0055, line_, 5, 1, up=(1, 0, 0))]
        if state == "2":
            objects += [tube("shaft", [back, (0, -0.20, 0)], 0.013, ice, 7, 1)] + flake((0, -0.24, 0), 0.105, tip)
            for s in (-1, 1):
                objects.append(sheet("vane", lambda u, v, s=s: (s * 0.05 * v, 0.36 - 0.12 * u + 0.05 * v, 0.0), 2, 1, tip, both=True))
        else:
            fish, fin = material("fish", "#6fb3d9", 0.35), material("fish_fin", "#3f86b5", 0.4)
            objects += [blob("fish", (0.040, 0.205, 0.075), (0, 0.06, 0.0), fish, around=14, rings=10), blob("belly", (0.036, 0.170, 0.050), (0, 0.04, -0.026), material("fish_light", "#e9f5fb", 0.4)),
                        blob("tail", (0.014, 0.050, 0.085), (0, 0.275, 0.030), fin, rot=(0.5, 0, 0)), blob("tail", (0.014, 0.050, 0.085), (0, 0.275, -0.030), fin, rot=(-0.5, 0, 0))]
            objects += [blob("eye", (0.010, 0.020, 0.022), (s * 0.034, -0.075, 0.022), material("eye", "#15110f", 0.12), around=8, rings=6) for s in (-1, 1)]
        props(p, state, name, None, at, objects, hold="L")


def flake(at, size, mat):
    """A snowflake seen from the front: the soft tip of an arrow."""
    out = [blob("heart", (size * 0.24, size * 0.20, size * 0.24), at, mat, around=8, rings=6)]
    for i in range(6):
        a = TAU * i / 6
        d = np.array((math.sin(a), 0, math.cos(a)))
        s = np.array((math.cos(a), 0, -math.sin(a)))
        q = np.array(at)
        out += [tube("ray", [q, q + d * size], [size * 0.11, size * 0.07], mat, 6, 1)]
        out += [tube("twig", [q + d * size * 0.55, q + d * size * 0.80 + s * k * size * 0.26], [size * 0.07, size * 0.05], mat, 5, 1) for k in (-1, 1)]
    return out


def krzychu(p):
    lively_eyes(p, "#6fae86")
    smile(p, 0.10)
    krzychu_hair(p)
    outer, inner = material("ear", "#f4d3b4", 0.8), material("ear_hair", "#eeaf98", 0.85)
    for side in (-1, 1):
        ear(p, p.at("Head", side * 1.28, 0.500, -0.012), (side * 0.86, 0.30, 0.56), (side * 0.95, -1.0, 0.0), 0.335, 0.098, outer, inner, fat=1.15, deep=0.36, hollow=0.70)
    krzychu_circlet(p)
    krzychu_cloak(p)
    krzychu_bow(p)
    dark_wings(p)


# --- unicorn ---

LILAC, CLOUD = "#b8a0cb", "#f8e8d6"
PASTEL = ("#f59fbb", "#f9dd8c", "#8fdcb6", "#93c4f3", "#bb9be8")


def mane_paint():
    def paint(a, v):  # soft stripes along the hair
        x = np.clip(a / TAU + 0.5, 0, 0.9999)
        c = plain(np.zeros(x.shape + (3,)), PASTEL[0])
        for i, color in enumerate(PASTEL[1:], 1):
            c = lay(c, color, smooth(x - i / 5 + 0.015 * np.sin(v * 9 + i), 0.055))
        shine = np.sin(TAU * x * 10 + 1.2 * np.sin(v * 6))
        c = lay(c, "#ffffff", np.clip(shine - 0.45, 0, 1) * 0.55)
        return c * (1 - 0.13 * np.clip(-shine - 0.4, 0, 1))[..., None]
    mat = painted("mane", paint, 256)
    mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.45
    return mat


def swoosh(points, widths, thick, across, mat, steps=5, part=(0.0, 1.0)):
    """A flat lock of rainbow hair: the stripes run along it. across = the direction of its width (one, or one per point)."""
    ways = [across] * len(points) if np.ndim(across) == 1 else across
    line = curve([(*q, w, *unit(x)) for q, w, x in zip(points, widths, ways)], steps)
    n = len(line) - 1

    def point(u, v):
        i = round(v * n)
        q, w = line[i][:3], line[i][3]
        d = unit(line[min(i + 1, n)][:3] - line[max(i - 1, 0)][:3])
        x = unit(line[i][4:7] - d * np.dot(line[i][4:7], d))
        out = np.cross(x, d)
        a = TAU * u
        ridge = 1 + 0.16 * math.cos(math.cos(a) * 9)
        return q + x * math.cos(a) * w + out * math.sin(a) * min(thick, w * 0.8) * ridge
    around = 16
    o = sheet("swoosh", point, around, n, mat, closed=True, caps=True)
    layer = o.data.uv_layers["UVMap"].data
    for loop in o.data.loops:
        j, i = divmod(loop.vertex_index, around)
        x = 0.5 - 0.49 * math.cos(TAU * i / around)
        layer[loop.index].uv = (part[0] + (part[1] - part[0]) * x, j / n)
    return o


def unicorn_head(p, a, v, s):
    c = lay(plain(p, LILAC), CLOUD, face_mask(p))
    x, z, front = p[..., 0], p[..., 2], p[..., 1] < 0

    def star(x0, z0, size, turn, color):
        nonlocal c
        dx, dz = x - x0, z - z0
        r, w = np.hypot(dx, dz), np.arctan2(dx, dz) + turn
        k = np.abs(((w / TAU * 5) % 1.0) * 2 - 1)  # 1 at the points
        edge = size * (0.50 + 0.50 * k ** 1.3)
        c = lay(c, color, smooth(edge - r, 0.022) * front)
    star(-0.635, -0.250, 0.125, 0.15, "#f27fa9")
    star(-0.455, -0.345, 0.072, 0.35, "#fbd774")
    star(0.635, -0.250, 0.125, -0.15, "#7fb4f0")
    star(0.455, -0.345, 0.072, -0.35, "#fbd774")
    return c


def unicorn_horn(p):
    gold = material("horn", "#f2c04c", 0.28)
    at = p.at("Head", 0.0, 0.915, -0.035)
    d = unit((0, -0.44, 0.90))
    x = np.array((1.0, 0, 0))
    y = np.cross(d, x)
    long, wide = 0.420, 0.084

    def point(u, v):
        a = TAU * u
        turn = (v * 6.0 - u) % 1.0
        r = wide * (1 - v) ** 0.92 * (0.84 + 0.22 * math.sin(math.pi * turn) ** 0.6) + 0.004
        return at + d * long * v + (x * math.cos(a) + y * math.sin(a)) * r
    p.add("Head", sheet("horn", point, 20, 42, gold, closed=True, caps=True))


def unicorn_mane(p):
    mat = mane_paint()

    def on(a, v, out):
        return p.at("Head", a, v, out)
    # the forelock: a big wave to one side, a small one to the other, and a curl that stands up
    waves = [([on(0.55, 0.985, 0.02), on(-0.10, 0.930, 0.050), on(-0.42, 0.860, 0.060), on(-0.70, 0.785, 0.052), on(-0.98, 0.755, 0.050), on(-1.14, 0.800, 0.070)], [0.050, 0.092, 0.098, 0.080, 0.045, 0.004], (0.35, 0.15, 1.0)),
             ([on(-0.60, 0.985, 0.02), on(0.14, 0.925, 0.046), on(0.38, 0.850, 0.052), on(0.52, 0.765, 0.044), on(0.44, 0.690, 0.036)], [0.040, 0.076, 0.078, 0.054, 0.004], (1.0, 0.10, 0.45)),
             ([on(-2.2, 0.975, 0.01), on(-1.5, 0.940, 0.050), on(-1.25, 0.905, 0.095), on(-1.35, 0.930, 0.140)], [0.035, 0.045, 0.030, 0.003], (0.2, 1.0, 0.3))]
    for i, (line, widths, across) in enumerate(waves):
        p.add("Head", swoosh(line, [w * 1.18 for w in widths], 0.040, across, mat, part=((0.0, 0.62), (1.0, 0.30), (0.55, 0.95))[i]))
    # over the top of the head
    p.add("Head", swoosh([on(0, 0.955, 0.012), on(math.pi, 0.985, 0.040), on(3.05, 0.885, 0.060), on(2.95, 0.780, 0.075), on(2.70, 0.690, 0.075), on(2.45, 0.690, 0.120)], [0.085, 0.120, 0.140, 0.125, 0.065, 0.004], 0.085, (1, 0, 0), mat))
    # the long mane swings behind the neck
    pivot = on(math.pi, 0.850, 0.010)
    locks = []
    for x, long, wide, lag, drift, part in ((0.0, 0.660, 0.125, 0.060, -0.05, (0.2, 0.85)), (0.095, 0.510, 0.100, 0.035, 0.13, (0.45, 1.0)), (-0.100, 0.570, 0.100, 0.045, -0.15, (0.0, 0.5))):
        low = long - 0.42
        line = [on(math.pi - x * k, v, o) - pivot for k, v, o in ((1.0, 0.880, 0.010), (1.8, 0.760, 0.036), (2.1, 0.600, 0.040 + lag * 0.4), (2.0, 0.400, 0.040 + lag * 0.7))]
        line += [np.array((x * 0.8 + drift * 0.8, 0.455 + lag * 0.3, -0.24 - low)) - pivot, np.array((x * 0.6 + drift * 1.4, 0.525 + lag * 0.3, -0.21 - low)) - pivot]
        locks.append(swoosh(line, [wide * k for k in (0.7, 1.0, 1.05, 0.80, 0.38, 0.03)], 0.072, (1, 0.2 * np.sign(x), 0), mat, part=part))
    p.sway("Mane", "Head", pivot, locks)


def unicorn_tail(p):
    mat = bpy.data.materials["mane"]
    root = p.at("Body", math.pi, 0.235, -0.02)
    locks = []
    for x, up, long, part in ((0.0, 0.0, 1.0, (0.2, 0.8)), (0.055, 0.025, 0.82, (0.5, 1.0)), (-0.055, -0.015, 0.86, (0.0, 0.45))):
        line = [(0, -0.02, 0), (x * 0.4, 0.075, 0.060 + up), (x * 1.1, 0.175 * long + 0.02, 0.075 + up), (x * 1.5, 0.265 * long, -0.020), (x * 2.2, 0.325 * long, -0.140 * long), (x * 2.9, 0.425 * long, -0.150 * long + up)]
        locks.append(swoosh([np.array(q, float) for q in line], [0.012, 0.050, 0.088, 0.088, 0.058, 0.003], 0.062, (1, 0, 0), mat, part=part))
    moved(locks, Matrix.Scale(1.02, 4))
    p.sway("Tail", "Body", root, locks)


def unicorn(p):
    lively_eyes(p, "#a48be0")
    smile(p, 0.10)
    outer, inner = material("ear", LILAC, 0.8), material("ear_hair", "#f3a9bf", 0.85)
    for side in (-1, 1):
        ear(p, p.at("Head", side * 1.42, 0.830, -0.030), (side * 0.34, 0.04, 1.0), (side * 0.30, -1.0, 0.0), 0.255, 0.100, outer, inner, fat=1.8)
    unicorn_mane(p)
    unicorn_horn(p)
    unicorn_tail(p)
    dark_wings(p)


SPECIES = {
    "daniel": dict(body=(0.415, 0.575, 0.16), full=0.74, head=0.388, head_z=1.370, top=2.16, back=BROWN, belly=MILK, under="#e6cfa8", leg=BROWN, cap=BROWN,
                   eye=0.064, eye_at=(0.47, 0.560), iris="#5b3a24", beak=(0.116, 0.165, 0.074), beak_at=0.445, foot=1.08, wing=0.70, wing_wide=0.138, wing_out=0.70, tail_long=0.17, neck=0.90,
                   paint_body=daniel_body, dress=daniel),
    "krzychu": dict(body=(0.430, 0.485, 0.18), full=0.76, head=0.368, head_z=1.190, top=1.63, back=PINE, belly=LINEN, under="#efe0c4", leg=PINE,
                    eye=0.063, eye_at=(0.50, 0.535), iris="#2f5a45", beak=(0.114, 0.150, 0.074), beak_at=0.440, wing=0.62, wing_wide=0.135, wing_out=0.80, tail_long=0.10, dress=krzychu),
    "unicorn": dict(body=(0.472, 0.495, 0.13), full=0.76, head=0.415, head_z=1.150, top=1.86, back=LILAC, belly=CLOUD, under="#e9dff3", leg=LILAC,
                    eye=0.068, eye_at=(0.50, 0.540), iris="#5b4a86", beak=(0.114, 0.150, 0.074), beak_at=0.440, foot=1.05, wing=0.62, wing_wide=0.138, wing_out=0.86, tail_long=0.08, neck=0.98,
                    paint_head=unicorn_head, dress=unicorn),
}
