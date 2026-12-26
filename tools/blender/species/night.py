"""vampire, viking, bee (docs/references/penguins_14.jpg)."""
import math

import numpy as np
from mathutils import Matrix

from penguin_base import lay, oval, plain, smooth
from shapes import blob, material, sheet, tube
from species import faces
from species.dressed import Hat, power, reach, unit
from species.friends import bow_folds, bow_half
from species.heroes import band, cape, curve, flat, grow, shift, skin
from species.special import button, one_sided

TAU = 2 * math.pi


def fringe(place, height, long, out, teeth, mat, seed=1, span=None, sharp=1.0, steps=3):
    """A layer of fur with a ragged lower edge: place(a, down, out) = a point so far below height(a) on the skin.
    span = from this angle to the other side; None = all round."""
    rng = np.random.default_rng(seed)
    size, lean, puffy = rng.uniform(0.72, 1.18, teeth + 1), rng.uniform(-0.35, 0.35, teeth + 1), rng.uniform(0.75, 1.2, teeth + 1)
    n = teeth * steps
    rows = ((0.0, -0.4), (0.10, 0.55), (0.32, 1.0), (0.60, 0.95), (0.85, 0.62), (1.0, 0.28), (0.72, -0.30))

    def point(u, v):
        i = round(u * n) % n if span is None else min(round(u * n), n - 1) if u < 1 else n - 1
        k, f = i // steps, (i % steps) / steps
        down, thick = rows[round(v * 6)]
        tooth = abs(math.sin(math.pi * f)) ** (0.75 * sharp)
        away = max(0.0, down - 0.25) / 0.75
        a = (k + f + lean[k] * tooth * away * 0.8) / teeth
        a = a * TAU - math.pi if span is None else (a * 2 - 1) * span
        edge = 1.0 if span is None else math.sin(math.pi * min(1.0, 0.04 + (1 - abs(a) / span) * 2.0) / 2)
        reach_ = down * long * (1 - away + away * (0.42 + 0.58 * tooth * size[k]))
        return place(a, height(a) + reach_ * edge, out * thick * edge * (0.72 + 0.42 * tooth * puffy[k]))
    return sheet("fringe", point, n, 6, mat, closed=span is None)


# --- vampire ---

NIGHT, LILAC, RED = "#38344c", "#ecdff3", "#c9252f"


def vampire_face(p, a, v, s):
    """A widow's peak between two round halves of the face."""
    c = plain(p, NIGHT)
    x, z, front = np.abs(p[..., 0]), p[..., 2], p[..., 1] < 0.12
    face = np.maximum(oval(x, z, 0.43, 0.10, 0.43, 0.58, 0.03), oval(x, z, 0.0, -0.40, 0.86, 0.48, 0.03))
    c = lay(c, LILAC, face * front)
    c = lay(c, "#cdb6e6", oval(x, z, 0.47, 0.17, 0.25, 0.30, 0.16) * front * 0.55)
    return lay(c, "#f3a3c0", oval(x, z, 0.64, -0.22, 0.17, 0.11, 0.16) * front * 0.75)


def high_collar(p):
    """Stands up round the head: two points at the sides, lower at the back, down to the bow tie in front."""
    black, red = material("cape", "#2a2a31", 0.75), material("collar_red", RED, 0.75)
    one_sided(black, red)
    low = p.s["head_z"] - 0.78 * p.hr

    def edge(u, v):  # u = -1..1 from its right end to the left one
        a = math.pi - u * 2.72
        t = abs(a) if a <= math.pi else TAU - a
        front = min(1.0, max(0.0, (t - 0.42) / 1.35))
        rise = 0.030 + 0.350 * front ** 1.15 - 0.075 * max(0.0, (t - 1.77) / 1.37) ** 0.8
        base = low - 0.075 * max(0.0, math.cos(t)) + 0.01
        foot = faces.skin(p, a, base, 0.022)
        way = unit((foot[0], foot[1], 0))
        point = math.exp(-((t - 1.72) / 0.30) ** 2)
        far = 0.055 + 0.085 * front + 0.075 * point
        return foot + way * (far * v ** 1.35) + np.array((0, 0, rise * v))
    across, along = 44, 6
    o = sheet("collar", lambda u, v: edge(2 * u - 1, v), across, along, black, both=True)
    o.data.materials.append(red)
    count = across * along
    middle = o.data.polygons[across * 3 + across // 2]
    outside = middle.normal.y > 0  # its back looks to the back
    for f in o.data.polygons:
        f.material_index = int((f.index < count) != outside)
    line = [edge(-1, v) for v in (0.1, 0.4, 0.7)] + [edge(u, 1) for u in np.linspace(-1, 1, 45)] + [edge(1, v) for v in (0.7, 0.4, 0.1)]
    p.add("Body", o, tube("edge", line, 0.0100, material("collar_edge", "#a81d28", 0.7), 6, 1))


def vampire(p):
    drape = cape(p, "#2a2a31", "#a81d28", 0.150, 0.105, 0.590, 0.560)
    high_collar(p)
    red, dark = material("bow", "#d8323a", 0.6), material("bow_fold", "#a01f2a", 0.7)
    things = [blob("knot", (0.040, 0.036, 0.044), (0, -0.014, 0), red)]
    for side in (-1, 1):
        things += [bow_half(side, 0.034, red)] + bow_folds(side, dark)
    at = drape(0, 0.42, 0.030)
    for o in things:
        o.data.transform(Matrix.Translation(at) @ Matrix.Rotation(-0.05, 4, "X") @ Matrix.Scale(1.02, 4))
    p.add("Body", *things)
    ink, white = material("arc", "#2b2830"), material("fang", "#ffffff", 0.3)
    for side, tag in ((-1, "L"), (1, "R")):
        faces.gaze(p, tag, ball=(1.30, 1.36), bulge=0.36, pupil=(0.02, -0.20), size=(0.86, 0.94), lid=0.20, lid_color="#b7a0d8", tilt=-0.13)
        p.add("Head", tube("brow", [p.at("Head", side * a, v, 0.006) for a, v in ((0.34, 0.735), (0.46, 0.760), (0.62, 0.745))], [0.004, 0.012, 0.003], ink, 6, 4))
    root = p.at("Head", 0.0, p.s["beak_at"])
    w, long, high = p.s["beak"]
    for side in (-1, 1):  # two tiny teeth, more funny than sharp
        p.add("Head", blob("fang", (0.0155, 0.0125, 0.030), root + (side * w * 0.60, -long * 0.36, -high * 0.55), white, rot=(math.pi, side * 0.10, 0), taper=0.75, axis=2, around=9, rings=6))
    hair = material("tuft", NIGHT)
    for x, y, h, lean, k in ((0.0, 0.02, 0.150, 0.26, 0.036), (-0.030, 0.045, 0.110, 0.42, 0.028), (0.034, 0.055, 0.085, 0.46, 0.024)):
        top = np.array((x, y, p.hr * 0.90))
        p.add("Head", tube("tuft", [top, top + (0.012, h * 0.18, h * 0.55), top + (0.03, h * 0.75, h * 0.86), top + (0.045, h * (0.9 + lean), h * 1.05)], [k, k * 0.95, k * 0.62, 0.002], hair, 8, 3))


# --- viking ---

STEEL, HORN, FIRE = "#94979b", "#ead9b4", "#df6420"


def viking_face(p, a, v, s):
    c = plain(p, s["back"])
    x, z, front = np.abs(p[..., 0]), p[..., 2], p[..., 1] < 0.12
    c = lay(c, s["belly"], np.maximum(oval(x, z, 0.44, 0.10, 0.42, 0.52, 0.03), oval(x, z, 0.0, -0.44, 0.86, 0.45, 0.03)) * front)
    return lay(c, "#f5a18c", oval(x, z, 0.66, -0.10, 0.16, 0.12, 0.14) * front * 0.7)


def viking_helmet(p):
    steel, dark, light = material("steel", STEEL, 0.32), material("steel_dark", "#74777c", 0.4), material("rivet", "#c6ccd4", 0.25)
    horn, tip = material("horn", HORN, 0.45), material("horn_tip", "#c4a877", 0.45)
    hat = Hat(p, 0.150, 0.10)

    def dome(a, e, out=0.0):
        return hat.at(a, e, 0.026 + 0.060 * math.sin(e) ** 1.5 + out)
    p.add("Head", sheet("dome", lambda u, v: dome(TAU * u, math.pi / 2 * min(v, 0.995)), 30, 9, steel, closed=True))
    half = 0.105

    def rim(u, v):
        t, a = TAU * u, TAU * v - math.pi
        return hat.at(a, half * power(math.sin(t), 0.45), 0.036 + 0.014 * power(math.cos(t), 0.5))
    p.add("Head", sheet("rim", rim, 8, 36, dark, closed=True))

    def rivet(at, d, r=0.0165):
        p.add("Head", blob("rivet", (r, r, r), at, light, around=6, rings=3))
    for i in range(12):
        a = TAU * (i + 0.5) / 12
        q = hat.at(a, 0, 0.048)
        rivet(q, unit(q - hat.start))
    for turn in (0.0, math.pi / 2):  # straps of iron over the top
        def strap(u, v, turn=turn):
            e, t = 0.10 + (math.pi - 0.20) * v, TAU * u
            a = turn if e < math.pi / 2 else turn + math.pi
            q = dome(a, e if e < math.pi / 2 else math.pi - e, 0.006 + 0.009 * power(math.sin(t), 0.5))
            return q + np.array((math.cos(turn), math.sin(turn), 0)) * 0.036 * power(math.cos(t), 0.5)
        p.add("Head", sheet("strap", strap, 8, 14, dark, closed=True, caps=True))
        for e in (0.42, 0.80, 1.18):
            for a in (turn, turn + math.pi):
                if turn == 0.0:
                    q = dome(a, e, 0.014)
                    rivet(q, unit(q - hat.start), 0.014)
    p.add("Head", blob("knob", (0.030, 0.030, 0.026), dome(0, 1.55, 0.020), light, around=8, rings=5))
    # the guard over the nose
    start = hat.at(0, -half * 0.6, 0.044)
    low = p.at("Head", 0, 0.530, 0.026)

    def guard(u, v):
        t = TAU * u
        q = start + (low - start) * v
        wide = 0.040 * (1 - 0.35 * v)
        return q + np.array((power(math.cos(t), 0.4) * wide, -0.014 * power(math.sin(t), 0.5), 0))
    p.add("Head", sheet("guard", guard, 10, 5, dark, closed=True, caps=True))
    for side in (-1, 1):
        at = dome(side * math.pi / 2, 0.42, -0.012)
        d = unit((side * 1.0, 0.05, 0.42))
        p.add("Head", tube("cuff", [at, at + d * 0.045], [0.088, 0.080], dark, 16, 1))
        line = [at + d * 0.02, at + (side * 0.125, 0.010, 0.050), at + (side * 0.190, 0.012, 0.155), at + (side * 0.165, 0.012, 0.270), at + (side * 0.105, 0.012, 0.350)]
        p.add("Head", tube("horn", line, [0.072, 0.066, 0.050, 0.030, 0.004], horn, 12, 4, up=(0, 1, 0)))
        ring = curve(line, 6)
        for i in (4, 6):
            way = unit(ring[i + 1] - ring[i])
            p.add("Head", tube("groove", [ring[i] - way * 0.004, ring[i] + way * 0.004], [0.0715, 0.0705] if i == 4 else [0.0685, 0.0675], tip, 14, 1, up=(0, 1, 0)))


def plait(line, sizes, mats, ring, tail):
    """A plait: pairs of thick strands leaning together, a metal ring and a brush at the end."""
    path = curve([(*q, r) for q, r in zip(line, sizes)], 3)
    out = []
    n = len(path) - 1
    for i in range(n):
        q, r = path[i][:3], path[i][3]
        way = unit(path[i + 1][:3] - q)
        front = unit(np.cross(way, np.cross((0, -1, 0.0), way)))
        side = unit(np.cross(way, front))
        for s in (-1, 1):
            a, b = q + side * s * r * 0.95 - way * r * 0.45, q - side * s * r * 0.10 + way * r * 0.75
            out.append(tube("strand", [a - front * 0.3 * r, a * 0.45 + b * 0.55 + front * r * 0.30 + side * s * r * 0.18, b + front * r * 0.05], [r * 0.42, r * 0.66, r * 0.30], mats[(i + (s > 0)) % len(mats)], 6, 2))
    q, r = path[-1][:3], path[-1][3]
    way = unit(q - path[-2][:3])
    out.append(tube("ring", [q - way * r * 0.2, q + way * r * 0.8], [r * 0.95, r * 0.95], ring, 12, 1))
    for i in range(5):
        a = TAU * i / 5
        off = np.array((math.cos(a), math.sin(a), 0)) * r * 0.30
        out.append(tube("brush", [q + off + way * r * 0.6, q + off * 2.6 + way * (r * 0.6 + tail * 0.45), q + off * 0.7 + way * (r * 0.6 + tail)], [r * 0.45, r * 0.55, 0.002], mats[i % len(mats)], 6, 3))
    return out


def viking_beard(p):
    fire, light, dark = material("beard", FIRE, 0.9), material("beard_light", "#ea7630", 0.9), material("beard_dark", "#c65518", 0.9)
    iron = material("rivet", "#c6ccd4", 0.25)
    span = 1.42

    def cheek(a):  # the upper edge: under the beak, then up to the ears; heights on the head, downwards
        return -(0.415 + 0.190 * min(1.0, abs(a) / 1.25) ** 2.2)

    def on_head(a, down, out):
        return p.at("Head", a, max(0.03, -down), out)
    p.add("Head", *(fringe(on_head, lambda a, more=more: cheek(a) + more, long, out, teeth, mat, seed + 9, span)
                    for seed, (more, long, out, teeth, mat) in enumerate(((0.170, 0.190, 0.062, 11, dark), (0.095, 0.180, 0.074, 12, fire), (0.0, 0.180, 0.066, 13, light)))))
    for side in (-1, 1):
        # the moustache falls to both sides of the beak
        root = p.at("Head", side * 0.16, 0.400, 0.045)
        q = [root, p.at("Head", side * 0.42, 0.395, 0.075), p.at("Head", side * 0.70, 0.335, 0.085), p.at("Head", side * 0.92, 0.300, 0.085) + (side * 0.02, 0, -0.03)]
        p.add("Head", tube("moustache", q, [0.030, 0.054, 0.042, 0.003], light, 10, 4), tube("moustache", [r + (0, -0.004, -0.030) for r in q], [0.020, 0.044, 0.030, 0.002], fire, 8, 4))
    # the plaits hang over the chest
    chest, z = skin(p), p.s["head_z"]
    to_head = np.array((0, 0, p.body_z - z))
    chin = p.at("Head", 0, 0.250, 0.030)
    line = [chin, *(chest(0, h, o) + to_head for h, o in ((0.800, 0.100), (0.690, 0.085), (0.590, 0.062)))]
    p.sway("PlaitM", "Head", chin, shift(plait(line, [0.115, 0.108, 0.074, 0.040], (fire, light, fire), iron, 0.115), chin))
    for side, tag in ((-1, "L"), (1, "R")):
        root = p.at("Head", side * 0.70, 0.285, 0.050)
        line = [root, *(chest(side * a, h, o) + to_head for a, h, o in ((0.47, 0.790, 0.070), (0.45, 0.715, 0.055)))]
        p.sway("Plait" + tag, "Head", root, shift(plait(line, [0.050, 0.047, 0.034], (light, fire), iron, 0.085), root))


def viking(p):
    for tag in "LR":  # the same eyes with fewer triangles
        faces.gaze(p, tag, bulge=0.40)
    brown, deep, light = material("fur", "#7a563b", 1.0), material("fur_dark", "#64452f", 1.0), material("fur_light", "#8d6a49", 1.0)

    def height(a):  # low in front, under the beard, and a point in the middle of the back
        return -(p.s["head_z"] - 0.60 * p.hr - 0.075 * max(0.0, math.cos(a)) ** 1.2)

    def place(a, down, out):
        return faces.skin(p, a, -down, out)
    p.add("Body", *(fringe(place, lambda a, more=more: height(a) + more * (1 + 0.3 * max(0.0, -math.cos(a)) ** 6), long, out, teeth, mat, seed)
                    for seed, (more, long, out, teeth, mat) in enumerate(((0.120, 0.170, 0.070, 24, deep), (0.055, 0.165, 0.100, 23, brown), (-0.010, 0.140, 0.108, 21, light), (-0.060, 0.115, 0.080, 19, brown)))))
    viking_helmet(p)
    viking_beard(p)
    leather, edge, gold = material("belt", "#7a4a2c", 0.6), material("belt_edge", "#57331f", 0.7), material("gold", "#e9b13a", 0.28)
    place, z = skin(p), 0.435

    def level(a):
        return z + 0.030 * (1 - math.cos(a)) / 2
    p.add("Body", band(place, level, flat(0.062, 0.024), [edge, leather, leather, leather, leather, edge, edge], 40))
    at = place(0, z, 0.030)

    def frame(k):
        return [at + (power(math.cos(t), 0.45) * 0.098 * k, 0.012 * math.cos(t) ** 2, power(math.sin(t), 0.45) * 0.080 * k) for t in np.linspace(0, TAU, 24, endpoint=False)]
    p.add("Body", tube("buckle", frame(1.0), 0.0175, gold, 6, 1, 1.0, closed=True, up=(0, 1, 0)), tube("pin", [at + (-0.098, -0.012, 0), at + (0, -0.026, 0), at + (0.070, -0.012, 0)], [0.013, 0.012, 0.010], gold, 6, 2))
    for a in (-0.62, -0.44, 0.40, 0.56):
        q = place(a, level(a), 0.024)
        p.add("Body", button("hole", q, unit((q[0], q[1], 0)), 0.010, 0.004, edge, 8))


# --- bee ---

HONEY, COAL, CREAM = "#f7c33b", "#37302e", "#fbeed2"


def bee_body(p, a, v, s):
    c = plain(p, HONEY)
    z = p[..., 2] + 0.05 * np.cos(a) + 0.006 * np.sin(a * 37) * np.sin(a * 11 + 2)  # soft, furry edges
    c = lay(c, "#e79a2c", np.clip((-0.30 - z) / 0.75, 0, 1) * 0.85)
    for middle, half in ((0.40, 0.095), (0.00, 0.105), (-0.42, 0.115)):
        c = lay(c, COAL, smooth(half - np.abs(z - middle), 0.028))
    tail = np.exp(-((np.pi - np.abs(a)) / 0.26) ** 2) * np.clip(1 - np.abs(v - 0.20) / 0.16, 0, 1) ** 0.5
    return lay(c, COAL, smooth(tail - 0.42, 0.08))


def bee_head(p, a, v, s):
    c = plain(p, COAL)
    x, z, front = np.abs(p[..., 0]), p[..., 2], p[..., 1] < 0.12
    c = lay(c, CREAM, np.maximum(oval(x, z, 0.455, 0.10, 0.36, 0.50, 0.03), oval(x, z, 0.0, -0.45, 0.80, 0.43, 0.03)) * front)
    return lay(c, "#f79a8a", oval(x, z, 0.60, -0.22, 0.18, 0.12, 0.13) * front * 0.8)


def bee_wings(p):
    glass, rim = material("gauze", "#d6eefb", 0.15), material("vein", "#7fb6d6", 0.4)
    glass.blend_method = "BLEND"
    glass.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.50
    root = p.at("Body", math.pi - 0.42, 0.66, 0.0)
    for side, tag in ((-1, "L"), (1, "R")):
        pivot = np.array((abs(root[0]) * side, root[1] + 0.028, root[2]))
        parts = []
        for long, wide, lift, back, off in ((0.500, 0.155, 0.50, 0.42, 0.0), (0.340, 0.105, -0.45, 0.50, 0.012)):
            way = unit((side * math.cos(lift) * math.cos(back), math.cos(lift) * math.sin(back), math.sin(lift)))
            up = unit(np.cross(np.cross(way, (0, 0, 1)), way))
            n = np.cross(way, up)

            def leaf(t, k, way=way, up=up, n=n, long=long, wide=wide, off=off):
                """t runs round the outline of a round leaf, narrow at the back of the penguin."""
                x = 0.5 - 0.5 * math.cos(t)
                y = math.sin(t) * (0.24 + 0.76 * x ** 0.8)
                return way * long * (0.5 + (x - 0.5) * k) + up * wide * y * k + n * (0.05 * long * math.sin(math.pi * x) * (1 - k * k) + off)
            parts += [sheet("gauze", lambda u, v: leaf(TAU * u, max(v, 0.01)), 22, 3, glass, closed=True, both=True),
                      tube("rim", [leaf(t, 1.0) for t in np.linspace(0, TAU, 24, endpoint=False)], 0.0085, rim, 5, 1, closed=True, up=n)]
            for y in (-0.42, 0.05, 0.48):
                parts.append(tube("vein", [way * long * 0.04, way * long * 0.45 + up * wide * y * 0.6, way * long * 0.80 + up * wide * y], [0.006, 0.005, 0.002], rim, 5, 3, up=n))
        p.flame("Buzz" + tag, "Body", pivot, parts)


def bee(p):
    for tag in "LR":
        faces.gaze(p, tag, bulge=0.40)
    coal, gold = material("wire", "#2b2625", 0.5), material("ball", "#f8cf45", 0.25)
    for side, tag in ((-1, "L"), (1, "R")):  # springs with a ball, like a carnival headband
        pivot = p.at("Head", 0, 0.985) + (side * 0.105, 0.035, -0.022)
        d = unit((side * 0.52, 0.0, 1.0))
        x = unit(np.cross(d, (0, 1, 0)))
        y = np.cross(d, x)
        spring = [d * -0.01, d * 0.035] + [d * (0.050 + 0.105 * t) + (x * math.cos(TAU * 3.5 * t) + y * math.sin(TAU * 3.5 * t)) * 0.026 for t in np.linspace(0, 1, 29)] + [d * 0.170, d * 0.205]
        p.sway("Feeler" + tag, "Head", pivot, [tube("spring", spring, 0.0085, coal, 5, 1), blob("ball", (0.046, 0.046, 0.046), d * 0.235, gold, around=14, rings=9)])
    soft, light = material("fluff", "#f6d676", 1.0), material("fluff_light", "#fdebad", 1.0)

    def height(a):
        return -(p.s["head_z"] - (0.66 - 0.14 * max(0.0, -math.cos(a))) * p.hr - 0.070 * max(0.0, math.cos(a)) ** 2)

    def place(a, down, out):
        return faces.skin(p, a, -down, out)
    p.add("Body", *(fringe(place, lambda a, more=more: height(a) + more, long, out, teeth, mat, seed + 3, None, 0.8)
                    for seed, (more, long, out, teeth, mat) in enumerate(((0.050, 0.125, 0.058, 19, soft), (0.0, 0.120, 0.076, 18, light), (-0.045, 0.095, 0.060, 17, soft)))))
    bee_wings(p)


SPECIES = {
    "vampire": dict(body=(0.420, 0.52, 0.17), head=0.372, head_z=1.265, top=1.76, back=NIGHT, belly=LILAC, under="#cfc0e6", eye=0.072, eye_at=(0.47, 0.545), iris="#6a4a7c",
                    beak=(0.112, 0.150, 0.068), beak_at=0.430, foot=0.98, wing=0.64, wing_wide=0.130, tail_long=0.14, paint_head=vampire_face, dress=vampire),
    "viking": dict(body=(0.545, 0.500, 0.13), full=0.70, head=0.385, head_z=1.170, top=1.92, back="#5f6d7c", belly="#f4e3c5", under="#ead6b8", eye=0.066, eye_at=(0.46, 0.560),
                   beak=(0.118, 0.165, 0.075), beak_at=0.445, foot=1.20, wing=0.64, wing_wide=0.165, wing_out=0.80, tail_long=0.20, paint_head=viking_face, dress=viking),
    "bee": dict(body=(0.400, 0.400, 0.14), full=0.76, head=0.362, head_z=0.925, top=1.56, back=COAL, belly=HONEY, under="#f2dfc0", leg="#e79a2c", eye=0.076, eye_at=(0.49, 0.545), iris="#5a3a2a",
                beak=(0.108, 0.145, 0.064), foot=0.92, wing=0.46, wing_wide=0.120, wing_out=0.80, tail_long=0.13, paint_body=bee_body, paint_head=bee_head, dress=bee),
}
