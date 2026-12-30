"""The funny snowballs of the season road (docs/references/battle_season_balls.jpg): assets/models/battle/fun_<name>.glb. Radius about 0.2 m, the origin in the
middle, the face (if there is one) looks to -Y (= +Z in the game).
tools/blender/build.sh battle_balls.py, only some: "battle_balls.py hat puffer"; to look at them: tools/gadget_sheet.gd -- <picture.png> fun"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
from battle_props import TAU, lumpy, unit  # noqa: E402
from furniture_kit import ball, blob, dye, look, made, mesh_of, mix, place, ring, rope, sheet, stick, turned  # noqa: E402

R = 0.20


def smooth(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def globe(r, color, kind="soft", around=20, rings=13, shade=None, bump=None):
    """A ball whose points may be moved (bump(direction) -> part of the radius) and painted (shade(direction, normal, colour))."""
    o = blob("ball", (r,) * 3, (0, 0, 0), look(color, kind), around=around, rings=rings)
    dirs = [unit(p.co) for p in o.data.vertices]
    if bump:
        for p, d in zip(o.data.vertices, dirs):
            p.co = tuple(np.array(d) * r * bump(d))
        o.data.update()
    return dye(o, (lambda p, n, c: shade(unit(p), n, c)) if shade else None)


def dot(d, r, size, color, kind="soft", flat=0.35, around=8, rings=5):
    """A flattened drop lying on the ball in the direction d."""
    d = unit(d)
    o = ball((0, 0, 0), (size, size * flat, size), color, kind, around, rings)
    return place(o, tuple(np.array(d) * r), (math.asin(d[2]) * -1, 0, math.atan2(d[0], -d[1])))


def hat():
    """A knitted hat rolled into a ball: braids, a rolled brim, a pompom."""
    around, rows = 40, 17
    red, white = "#d8343a", "#fbf3e8"

    def knit(u, v):
        t = math.pi * (0.03 + 0.94 * v)
        r = R * (1.0 + 0.045 * (0.5 + 0.5 * math.cos(TAU * u * 20 + (math.pi if round(v * rows) % 2 else 0))))
        return (r * math.sin(t) * math.cos(TAU * u), r * math.sin(t) * math.sin(TAU * u), -r * math.cos(t))
    o = sheet("knit", knit, around, rows, look(red), closed=True, caps=True)

    def wool(p, n, c):
        z = p.z / R
        c = mix(white, white, 0) if 0.36 < z < 0.62 or -0.72 < z < -0.40 else c
        return mix(c, "#7a1420", 0.42 * smooth(1.035, 1.0, np.linalg.norm(p) / R) + 0.15 * max(0.0, -n.z))
    parts = [dye(o, wool)]

    def brim(u, v):
        a, b = TAU * u, TAU * v
        q = 0.030 * (1 + 0.20 * math.cos(20 * a))
        r = R * 0.985 + 0.012 + q * math.cos(b)
        return (r * math.cos(a), r * math.sin(a), 0.008 + 1.75 * q * math.sin(b))
    parts.append(dye(sheet("brim", brim, around, 7, look(red), closed=True), lambda p, n, c: mix(c, "#7a1420", 0.45 * smooth(R + 0.040, R + 0.022, math.hypot(p.x, p.y)))))
    pom = lumpy(0.078, 14, 9, 4, 0.04, white, "#e6d6cc")
    layer = pom.data.color_attributes["Color"]
    for loop, c in zip(pom.data.loops, layer.data):
        p = pom.data.vertices[loop.vertex_index].co
        if math.sin(7 * math.atan2(p.y, p.x) + 5 * p.z / 0.078) > 0.35:
            c.color = (*mix(red, white, 0.1), 1.0)
    parts.append(place(pom, (0, 0, R + 0.045)))
    for k in range(14):  # threads
        d = unit((math.cos(k * 2.4), math.sin(k * 2.4), -0.3 + 1.3 * k / 14))
        q = np.array((0, 0, R + 0.045))
        parts.append(stick(tuple(q + np.array(d) * 0.06), tuple(q + np.array(d) * 0.098), 0.012, red if k % 2 else white, around=4, end=0.005))
    made("Ball", parts)


def strip(corners, r, turn, tilt, color="#fbffff"):
    """A short bar painted on the ball: four corners (x, z) on its side to -Y."""
    a, b, c, d = (np.array(q) for q in corners)
    flat = [q for t in np.linspace(0, 1, 4) for q in (a + (b - a) * t, d + (c - d) * t)]
    v = [(x, -math.sqrt(max(0.0, r * r - x * x - z * z)), z) for x, z in flat]
    o = mesh_of("bar", v, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(3)], look(color, "glow"))
    if o.data.polygons[0].normal.y > 0:
        o.data.flip_normals()
    return dye(place(o, turn=(tilt, 0, turn)))


def flakeball():
    """Clear ice with snowflakes on all sides."""
    def ice(d, n, c):
        t = 0.5 + 0.5 * math.sin(5 * d[0] + 3 * d[2] + 2.0 * math.sin(4 * d[1]))
        return mix(mix("#a6dcf6", "#dff6ff", t), "#5fb0df", 0.55 * max(0.0, -n.z) + 0.15)
    parts = [globe(R, "#bfe6fa", "shine", shade=ice)]
    for turn, tilt in ((0, 0), (math.pi / 2, 0), (math.pi, 0), (-math.pi / 2, 0), (0, math.pi / 2), (0, -math.pi / 2)):
        for k in range(6):
            a = k * TAU / 6
            bars = [((0.0, 0.0), (0.0, 0.135))] + [((0.0, h), (s * w, h + w * 0.75)) for h, w in ((0.055, 0.032), (0.090, 0.028)) for s in (-1, 1)]
            for (x0, z0), (x1, z1) in bars:
                p, q = (np.array((x * math.cos(a) - z * math.sin(a), z * math.cos(a) + x * math.sin(a))) for x, z in ((x0, z0), (x1, z1)))
                side = unit((*(np.array((-(q - p)[1], (q - p)[0]))), 0))[:2]
                w = 0.0105
                pts = [tuple(p - np.array(side) * w), tuple(q - np.array(side) * w), tuple(q + np.array(side) * w), tuple(p + np.array(side) * w)]
                parts.append(strip(pts, R * 1.014, turn, tilt))
    made("Ball", parts)


def ginger():
    """A ball of gingerbread with white icing: a wavy ring, a cross and curls on every side."""
    parts = [lumpy(R, 18, 12, 8, 0.035, "#c47a35", "#8a4a1a", light="#e6a860")]
    icing = "#fffaf0"

    def line(points, thick):
        out = []
        for x, z in points:
            y = -math.sqrt(max(0.0, R * R * 1.0 - x * x - z * z))
            out.append((x, y, z))
        return out, thick
    for turn, tilt in ((0, 0), (math.pi, 0), (math.pi / 2, 0), (-math.pi / 2, 0)):
        big = 0.128
        ring_ = [((big + 0.009 * math.cos(9 * a)) * math.cos(a), (big + 0.009 * math.cos(9 * a)) * math.sin(a)) for a in np.arange(36) * TAU / 36]
        lines = [(line(ring_, 0.0085), True)]
        if turn in (0, math.pi):
            lines += [(line([(-0.07, -0.07), (0, 0), (0.07, 0.07)], 0.008), False), (line([(-0.07, 0.07), (0, 0), (0.07, -0.07)], 0.008), False)]
            for s in (-1, 1):
                curl = [(s * (0.078 + (0.026 - 0.0035 * k) * math.cos(0.9 * k)), (0.026 - 0.0035 * k) * math.sin(0.9 * k)) for k in range(7)]
                lines.append((line(curl, 0.0065), False))
            for z in (-0.082, 0.082):
                o = dot((0, -math.sqrt(R * R - z * z), z), R, 0.016, icing)
                parts.append(place(o, turn=(0, 0, turn)))
        else:
            for x, z in ((0, 0), (0.05, 0.05), (-0.05, 0.05), (0.05, -0.05), (-0.05, -0.05)):
                parts.append(place(dot((x, -math.sqrt(R * R - x * x - z * z), z), R, 0.017 if x else 0.026, icing), turn=(0, 0, turn)))
        for (pts, thick), closed in lines:
            o = rope(pts, thick, icing, around=5, steps=1, closed=closed)
            parts.append(place(dye(o), turn=(0, 0, turn)))
    made("Ball", parts)


def bauble():
    """A green Christmas bauble with golden swirls."""
    def paint(d, n, c):
        a = math.atan2(d[1], d[0])
        w = math.sin(3 * a + 4.6 * d[2])
        c = mix("#14803f", "#35b05e", 0.5 + 0.5 * n.z)
        return mix(mix(c, "#0a4a26", 0.45 * max(0.0, -n.z)), "#f7cf52", smooth(0.62, 0.72, w))
    parts = [globe(R, "#1f8f4a", "shine", 48, 20, paint)]
    for k in range(14):
        a, z = k * 2.4, -0.75 + 1.5 * k / 13
        a = (-4.6 * z - math.pi / 2 + TAU * (k % 3)) / 3
        parts.append(dot((math.cos(a) * math.sqrt(1 - z * z), math.sin(a) * math.sqrt(1 - z * z), z), R * 1.005, 0.011 + 0.005 * (k % 2), "#ffe27a", "glow", 0.5, 6, 4))
    gold = turned([(0.052, R - 0.012), (0.056, R + 0.004), (0.050, R + 0.010), (0.050, R + 0.040), (0.040, R + 0.048), (0.004, R + 0.050)], (0, 0, 0), "#f2b632", "shine", 14, 40)
    parts.append(dye(gold, lambda p, n, c: mix(mix(c, "#fff0a8", 0.6 * max(0.0, -n.x)), "#a8690f", 0.6 * max(0.0, n.x))))
    hook = ring((0, 0, 0), 0.026, 0.007, "#d99a25", "shine", 12, 5)
    parts.append(place(dye(hook), (0, 0, R + 0.072), (math.pi / 2, 0, 0)))
    made("Ball", parts)


def coconut():
    """A hairy coconut with three eyes and a paper umbrella stuck in it."""
    def bark(d, n, c):
        a = math.atan2(d[1], d[0])
        t = 0.5 + 0.5 * math.sin(19 * a + 3 * math.sin(3 * d[2]))
        return mix(mix("#6d3f1f", "#a26a3a", t), "#3f2210", 0.5 * max(0.0, -n.z))
    parts = [globe(R, "#8a5530", around=38, rings=14, shade=bark, bump=lambda d: 1.0 + 0.02 * math.sin(19 * math.atan2(d[1], d[0])))]
    for x, z in ((-0.055, 0.115), (0.005, 0.125), (0.032, 0.082)):
        parts.append(dot((x, -math.sqrt(R * R - x * x - z * z), z), R * 0.995, 0.019, "#33190b"))
    for k in range(22):  # hairs
        d = np.array(unit((math.cos(k * 2.4), math.sin(k * 2.4), -0.9 + 1.7 * k / 22)))
        side = np.array(unit(np.cross(d, (0.2, 0.3, 1))))
        parts.append(stick(tuple(d * (R - 0.01)), tuple(d * (R + 0.030) + side * 0.020), 0.0065, "#b98350", around=3, end=0.002))
    lean = (0.0, 0.42, 0)
    tent = []
    n = 8
    for k in range(n):
        a0, a1 = TAU * k / n, TAU * (k + 1) / n
        color = "#e8483f" if k % 2 else "#fff6ea"
        v = [(0, 0, 0.215)] + [(q * 0.135 * math.cos(a), q * 0.135 * math.sin(a), 0.215 - 0.075 * q ** 1.3) for q in (0.5, 1.0) for a in (a0, a1)]
        both = v + [(x, y, z - 0.006) for x, y, z in v]
        f = [(0, 1, 2), (1, 3, 4, 2), (5, 7, 6), (6, 7, 9, 8), (3, 8, 9, 4)]
        tent.append(dye(mesh_of("tent", both, f, look(color)), lambda p, m, c: mix(c, "#a3303a", 0.25 * max(0.0, -m.z))))
    tent.append(stick((0, 0, -0.03), (0, 0, 0.24), 0.007, "#e0b57a", around=5))
    parts += [place(dye(o), (0.075, 0.0, R - 0.035), lean) for o in tent]
    made("Ball", parts)


def puffer():
    """A puffed up fish: big eyes, a mouth like O, spikes, little fins."""
    def skin(d, n, c):
        up = smooth(-0.35, 0.25, d[2])
        c = mix("#fff1cc", "#f8b92f", up)
        c = mix(c, "#ff9a7a", 0.65 * smooth(0.94, 0.985, float(np.dot(d, unit((0.55, -0.80, -0.14))))) + 0.65 * smooth(0.94, 0.985, float(np.dot(d, unit((-0.55, -0.80, -0.14))))))
        return mix(c, "#c87e12", 0.35 * max(0.0, -n.z) * up + 0.25 * smooth(0.55, 1.0, d[2]))
    parts = [globe(R, "#f8b92f", around=26, rings=16, shade=skin)]
    n = 46
    for k in range(n):  # spikes everywhere but on the face
        z = 1 - 2 * (k + 0.5) / n
        a = k * 2.39996
        d = np.array((math.cos(a) * math.sqrt(1 - z * z), math.sin(a) * math.sqrt(1 - z * z), z))
        if d[1] < -0.62 and -0.55 < d[2] < 0.62:
            continue
        parts.append(stick(tuple(d * (R - 0.012)), tuple(d * (R + 0.042)), 0.017, "#ffd873" if z > -0.2 else "#fff0c8", around=5, end=0.002))
    for s in (-1, 1):
        d = unit((s * 0.42, -0.86, 0.22))
        parts.append(dot(d, R * 0.985, 0.054, "#ffffff", "shine", 0.5, 12, 7))
        d2 = unit((s * 0.40, -0.88, 0.21))
        parts.append(dot(d2, R + 0.016, 0.036, "#6b3b1c", "shine", 0.4, 10, 6))
        parts.append(dot(d2, R + 0.024, 0.024, "#1d1410", "shine", 0.4, 9, 5))
        parts.append(ball((s * 0.40 * (R + 0.03) - 0.012, -0.88 * (R + 0.034), 0.21 * R + 0.026), 0.0095, "#ffffff", "glow", 6, 4))
        # a fin like a fan
        v, f = [(0, 0, 0)], []
        for k in range(7):
            a = -0.95 + 1.9 * k / 6
            q = 0.105 * (1 + 0.10 * (k % 2))
            v.append((s * q * math.cos(a), 0.0, q * 0.85 * math.sin(a)))
        v += [(x, 0.014, z) for x, _y, z in v]
        m = 8
        for k in range(1, 7):
            f += [(0, k, k + 1), (m, m + k + 1, m + k), (k, m + k, m + k + 1, k + 1)]
        f += [(0, m, m + 1, 1), (0, 7, m + 7, m)]
        fin = mesh_of("fin", v, shapes._outwards(v, [list(q) for q in f]), look("#ffc94a"))
        for p in fin.data.polygons:
            p.use_smooth = False
        dye(fin, lambda p, n_, c: mix(c, "#e2851c", 0.7 * smooth(0.03, 0.10, abs(p.x)) * (0.5 + 0.5 * math.cos(9 * math.atan2(p.z, abs(p.x) + 1e-6)))))
        parts.append(place(fin, (s * (R - 0.012), -0.01, 0.0), (0, 0, s * 0.35)))
    mouth = ring((0, 0, 0), 0.021, 0.0125, "#f08a4a", "shine", 12, 6)
    parts.append(place(dye(mouth), (0, -R - 0.003, -0.018), (math.pi / 2, 0, 0)))
    parts.append(dot((0, -1, -0.09), R + 0.001, 0.017, "#5a1f1a"))
    tail = ball((0, R + 0.03, 0), (0.014, 0.055, 0.060), "#ffb52e", around=8, rings=5)
    parts.append(tail)
    made("Ball", parts)


def pearl():
    """A pink pearl with little bubbles round it."""
    def shine(d, n, c):
        t = 0.5 + 0.5 * math.sin(3.2 * d[2] + 2.0 * d[0] + 1.0)
        c = mix(mix("#f6c4dc", "#e9e2fb", t), "#fff1c9", 0.45 * smooth(0.5, 1.0, math.sin(4 * d[0] - 3 * d[2])))
        return mix(mix(c, "#d391b8", 0.45 * max(0.0, -n.z)), "#ffffff", 0.75 * smooth(0.78, 0.97, float(np.dot(d, unit((-0.4, -0.5, 0.75))))))
    parts = [globe(R, "#f6c4dc", "shine", 24, 15, shine)]
    for d, r in (((-0.9, -0.5, -0.5), 0.050), ((0.75, -0.3, 0.9), 0.044), ((1.0, 0.2, 0.55), 0.024), ((-0.6, 0.6, 0.8), 0.030), ((0.1, 0.9, -0.7), 0.036)):
        q = np.array(unit(d)) * (R + r + 0.012)
        parts.append(dye(ball(tuple(q), r, "#d9ecff", "shine", 10, 7), lambda p, n, c: mix(c, "#ffffff", 0.8 * max(0.0, n.z)) if n.z > 0 else mix(c, "#e3b4e6", 0.6 * -n.z)))
    made("Ball", parts)


def beach():
    """A beach ball: white, red, yellow, blue, with white caps."""
    around, rings = 24, 14
    colors = ("#ffffff", "#f0463e", "#ffffff", "#ffd02e", "#ffffff", "#2f86dd")
    v = [(0, 0, -R)] + [(R * math.sin(t) * math.cos(TAU * k / around), R * math.sin(t) * math.sin(TAU * k / around), -R * math.cos(t)) for t in (math.pi * i / rings for i in range(1, rings)) for k in range(around)] + [(0, 0, R)]
    f = [(0, 1 + (k + 1) % around, 1 + k) for k in range(around)]
    f += [(1 + j * around + k, 1 + j * around + (k + 1) % around, 1 + (j + 1) * around + (k + 1) % around, 1 + (j + 1) * around + k) for j in range(rings - 2) for k in range(around)]
    f += [(1 + (rings - 2) * around + k, 1 + (rings - 2) * around + (k + 1) % around, len(v) - 1) for k in range(around)]
    order = [k * len(colors) // around for j in range(rings) for k in range(around)]
    o = mesh_of("ball", v, shapes._outwards(v, [list(q) for q in f]), look(colors[0], "shine"))
    o.data.materials.clear()
    for c in colors:
        o.data.materials.append(look(c, "shine"))
    for p, c in zip(o.data.polygons, order):
        p.material_index = c
    parts = [dye(o, lambda p, n, c: mix(c, "#5a5a8a", 0.25 * max(0.0, -n.z)))]
    for s in (-1, 1):
        parts.append(ball((0, 0, s * R * 0.965), (0.042, 0.042, 0.016), "#ffffff", "shine", 12, 5))
    made("Ball", [place(q, turn=(0.55, 0.35, 0)) for q in parts])


def dragon():
    """A dragon's egg with purple scales edged with gold."""
    tall = 1.22

    def r_at(z):  # z -1..1
        return R * 0.98 * math.sqrt(max(0.0, 1 - z * z)) * (1 - 0.13 * z)
    core = turned([(max(0.002, r_at(z)), z * R * tall) for z in np.linspace(-1, 1, 14)], (0, 0, 0), "#5a2590", "shine", 18, 80)
    parts = [dye(core, lambda p, n, c: mix(c, "#3a1268", 0.4 * max(0.0, -n.z)))]
    rows = 8
    for j in range(rows):
        z = -0.93 + 1.80 * j / (rows - 1)
        n = max(5, round(13 * math.sqrt(max(0.05, 1 - (z * 0.93) ** 2))))
        for k in range(n):
            a = TAU * (k + 0.5 * (j % 2)) / n
            wide, high = max(0.030, math.pi * r_at(z * 0.93) / n * 1.18), 0.074
            # a shield: point up (towards the tip), pushed out at its lower end
            pts = [(-1.0, 0.15), (-0.75, -0.55), (0.0, -1.0), (0.75, -0.55), (1.0, 0.15), (0.6, 0.8), (-0.6, 0.8)]

            def lay(x, y, out):
                h = z + y * high / (R * tall)
                h = min(max(h, -0.995), 0.995)
                q = r_at(h) + out
                b = a + x * wide / max(0.05, r_at(h))
                return (q * math.cos(b), q * math.sin(b), h * R * tall)
            # the scale covers the one above it: its lower edge stands off
            v = [lay(0, -0.1, 0.017)] + [lay(x * 0.78, y * 0.80, 0.015 - 0.005 * y) for x, y in pts] + [lay(x, y, 0.010 - 0.006 * y) for x, y in pts] + [lay(x, y, -0.006) for x, y in pts]
            f, gold = [], []
            for i in range(7):
                q = (i + 1) % 7
                f += [(0, 1 + i, 1 + q), (1 + i, 8 + i, 8 + q, 1 + q), (8 + i, 15 + i, 15 + q, 8 + q)]
                gold += [0, 1 if pts[i][1] < 0.2 and pts[q][1] < 0.2 else 0, 1]
            o = mesh_of("scale", v, f, look("#9a55dd", "shine"))
            me = o.data
            me.materials.append(look("#e8b45a", "shine"))
            mid = np.mean([np.array(q) for q in v], axis=0)
            if me.polygons[0].normal.dot(me.polygons[0].center) < 0:
                me.flip_normals()
            for p, g in zip(me.polygons, gold):
                p.material_index = g
                p.use_smooth = False
            up = smooth(-high, high, 0)
            zc = mid[2]
            dye(o, lambda p, m, c, zc=zc: mix(mix(c, "#d7a4ff", 0.55 * smooth(0.03, -0.05, p.z - zc) * (c[0] < 0.5)), "#4a1a80", 0.35 * max(0.0, -m.z)))
            parts.append(o)
    made("Ball", parts)


def cheese():
    """A ball of cheese with holes."""
    holes = [(unit(d), q) for d, q in (((-0.35, -0.8, 0.45), 0.34), ((0.55, -0.75, 0.15), 0.27), ((-0.05, -0.9, -0.35), 0.24), ((-0.8, -0.5, -0.15), 0.22), ((0.5, -0.5, -0.7), 0.30), ((0.2, -0.45, 0.88), 0.22),
              ((0.7, 0.6, 0.4), 0.33), ((-0.5, 0.8, 0.3), 0.36), ((0.1, 0.8, -0.6), 0.30), ((-0.6, 0.2, 0.8), 0.24), ((0.95, 0.1, -0.25), 0.25), ((-0.6, 0.3, -0.75), 0.27), ((0.15, 0.95, 0.35), 0.18))]

    def deep(d):
        return max(smooth(q, q * 0.72, math.acos(min(1.0, max(-1.0, float(np.dot(d, h)))))) for h, q in holes)
    parts = [globe(R, "#ffcf3a", around=44, rings=24, bump=lambda d: 1.0 - 0.17 * deep(d),
                   shade=lambda d, n, c: mix(mix(mix(c, "#ffe88a", 0.5 * max(0.0, n.z)), "#d98f12", 0.35 * max(0.0, -n.z)), "#c97f10", 0.75 * deep(d)))]
    made("Ball", parts)


def doughnut():
    """A jam doughnut with sprinkles."""
    def dough(d, n, c):
        band = smooth(0.16, 0.05, abs(d[2] + 0.12))
        return mix(mix(mix("#c4752a", "#e9a24c", 0.5 + 0.5 * n.z), "#fbe3b0", 0.85 * band), "#fffaf0", 0.75 * smooth(0.45, 0.75, d[2]) * (0.6 + 0.4 * math.sin(23 * d[0]) * math.sin(21 * d[1])))
    body = globe(R, "#d98a3a", around=26, rings=16, shade=dough, bump=lambda d: (1.05 - 0.10 * abs(d[2])) * (1 - 0.035 * smooth(0.12, 0.0, abs(d[2] + 0.12))))
    for p in body.data.vertices:
        p.co.z *= 0.80
    parts = [body]
    top = R * 0.80 * 0.95

    def jam(u, v):
        a = TAU * u
        q = v * (0.095 + 0.022 * math.sin(5 * a) + 0.010 * math.sin(3 * a + 1))
        return (q * math.cos(a), q * math.sin(a), top + 0.030 - 0.045 * v * v - 0.02 * v ** 6)
    parts.append(dye(sheet("jam", jam, 20, 5, look("#d3182f", "shine"), closed=True), lambda p, n, c: mix(c, "#ff6a78", 0.6 * smooth(0.7, 1.0, n.z) * (p.x < 0))))
    parts.append(ball((0.0, 0.0, top + 0.030), (0.034, 0.034, 0.026), "#e22a40", "shine", 10, 6))
    colors = ("#4ab8f0", "#ffd23a", "#f05a9a", "#6fd06a", "#ffffff", "#ff8a2e")
    for k in range(20):
        a, q = k * 2.4, 0.070 + 0.085 * ((k * 0.618) % 1.0)
        x, y = q * math.cos(a), q * math.sin(a)
        z = R * 0.80 * math.sqrt(max(0.05, 1 - (q / (R * 1.02)) ** 2)) * 0.98 + (0.016 if q < 0.10 else 0.004)
        w = 0.013
        parts.append(stick((x - w * math.cos(k), y - w * math.sin(k), z), (x + w * math.cos(k), y + w * math.sin(k), z), 0.0062, colors[k % 6], "shine", 5))
    made("Ball", parts)


def planet():
    """A blue planet with a golden ring."""
    def clouds(d, n, c):
        t = d[2] * 9 + 1.1 * math.sin(2 * math.atan2(d[1], d[0]) + 2 * d[2]) + 0.5 * math.sin(5 * math.atan2(d[1], d[0]))
        c = mix("#1f7fd0", "#59bff2", 0.5 + 0.5 * math.sin(t))
        return mix(mix(c, "#d9f4ff", 0.8 * smooth(0.80, 1.0, math.sin(t * 1.0 + 0.4))), "#123a86", 0.5 * max(0.0, -n.z))
    r = 0.175
    parts = [globe(r, "#2f8fdd", "shine", 30, 20, clouds)]
    rows = [(0.205, "#d9a23c"), (0.225, "#f5d27a"), (0.255, "#fff0b8"), (0.270, "#e6b45a"), (0.300, "#f7dc92"), (0.312, "#c98f2f")]
    n = 32
    for s in (-1, 1):
        v = [(q * math.cos(TAU * k / n), q * math.sin(TAU * k / n), s * 0.006) for q, _c in rows for k in range(n)]
        f, which = [], []
        for j in range(len(rows) - 1):
            for k in range(n):
                q = (j * n + k, (j + 1) * n + k, (j + 1) * n + (k + 1) % n, j * n + (k + 1) % n)
                f.append(q if s > 0 else q[::-1])
                which.append(j)
        o = mesh_of("ring", v, f, look(rows[0][1], "shine"))
        o.data.materials.clear()
        for _q, c in rows[:-1]:
            o.data.materials.append(look(c, "shine"))
        for p, c in zip(o.data.polygons, which):
            p.material_index = c
        parts.append(dye(o))
    edge = [(q * math.cos(TAU * k / n), q * math.sin(TAU * k / n), z) for q in (0.312,) for z in (-0.006, 0.006) for k in range(n)]
    parts.append(dye(mesh_of("edge", edge, [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)], look("#c98f2f", "shine"))))
    made("Ball", [place(o, turn=(0.42, -0.35, 0)) for o in parts])


ALL = {"hat": hat, "flake": flakeball, "ginger": ginger, "bauble": bauble, "coconut": coconut, "puffer": puffer, "pearl": pearl, "beach": beach, "dragon": dragon, "cheese": cheese, "doughnut": doughnut, "planet": planet}

if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for name, piece in ALL.items():
        if not names or name in names:
            shapes.reset()
            piece()
            shapes.export("battle/fun_" + name)
