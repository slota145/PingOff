"""angel, devil, knight (docs/references/penguins_12.jpg)."""
import math

import numpy as np
from mathutils import Matrix

from shapes import blob, join, material, sheet, tube
from species.dressed import power, unit
from species.friends import glow, lively_eyes, paint_front, paint_sweet
from species.heroes import band, flat, shift, skin
from species.special import button, one_sided, turned
from species.wild import dark_wings

TAU = 2 * math.pi


def heart(at, toward, up, size, thick, mat, name="heart", point=0.0):
    """A plump heart; point > 0 makes its tip longer."""
    n = unit(toward)
    x = unit(np.cross(up, n))
    y = np.cross(n, x)

    def place(u, v):
        t, k = TAU * u, (v - 0.5) * math.pi
        wide = max(math.cos(k), 0.001) ** 0.65
        q = math.sin(t) ** 3, (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16
        low = point * max(0.0, -q[1]) ** 3
        return np.array(at) + (x * q[0] + y * (q[1] - low)) * size * wide + n * thick * math.sin(k)
    return sheet(name, place, 26, 6, mat, closed=True)


def back_plane(side, turn, bow):
    """Wings on a back lie in a plane: o = outwards, h = up, y = to the back; turn = how far they point back."""
    def place(o, h, y=0.0):
        b = bow * o * o + y
        return np.array((side * (o * math.cos(turn) - b * math.sin(turn)), o * math.sin(turn) + b * math.cos(turn), h))
    return place


# --- angel ---

def feather(place, base, tip, width, y, mat, curl=0.0):
    """A flat round feather from base to tip (o, h)."""
    base, tip = np.array(base, float), np.array(tip, float)
    d = tip - base
    across = np.array((-d[1], d[0])) / np.linalg.norm(d)

    def point(u, v):
        t, a = v, TAU * u
        wide = width * (0.45 + 0.55 * math.sin(min(1.0, t / 0.6) * math.pi / 2)) * math.sqrt(max(0.0, 1 - max(0.0, (t - 0.72) / 0.28) ** 2))
        q = base + d * t + across * (wide * math.cos(a) + curl * math.sin(math.pi * t))
        return place(q[0], q[1], y + 0.013 * (1 - 0.5 * t) * math.sin(a))
    return sheet("feather", point, 6, 7, mat, closed=True, caps=True)


def feather_wing(p, side, tag):
    white, soft, shade = material("feather", "#ffffff", 0.75), material("feather_soft", "#eceffa", 0.8), material("feather_shade", "#dde3f1", 0.8)
    place = back_plane(side, 0.40, 0.10)
    arm = [(0.00, 0.00), (0.09, 0.14), (0.21, 0.215), (0.33, 0.185), (0.43, 0.085)]
    parts = [tube("arm", [place(-0.09, -0.05, -0.05)] + [place(*q) for q in arm], [0.050, 0.056, 0.056, 0.050, 0.044, 0.026], white, 10, 4, up=(0.3, 1, 0))]
    line = np.array(arm)

    def along(t):  # 0 = the tip of the arm .. 1 = the shoulder
        k = (1 - t) * (len(line) - 1)
        i = min(int(k), len(line) - 2)
        return line[i] + (line[i + 1] - line[i]) * (k - i)
    tips = [(0.700, -0.290), (0.620, -0.365), (0.520, -0.385), (0.415, -0.365), (0.320, -0.315), (0.230, -0.245), (0.140, -0.170), (0.055, -0.105)]
    for i, tip in enumerate(tips):
        parts.append(feather(place, along(i / 7 * 0.94), tip, 0.056, 0.004 * (i % 2), white if i % 2 else soft, 0.030 - 0.006 * i))
    for face in (-1, 1):
        for row, (count, reach, width, mat, y) in enumerate(((8, 0.60, 0.047, shade, 0.017), (7, 0.38, 0.042, soft, 0.028), (6, 0.21, 0.036, white, 0.040))):
            for i in range(count):
                t = (i + 0.35) / count
                k = t * 7
                j = min(int(k), 6)
                goal = np.array(tips[j]) * (1 - k + j) + np.array(tips[j + 1]) * (k - j)
                start = along(t * 0.94)
                parts.append(feather(place, start, start + (goal - start) * reach, width, face * (y + 0.003 * (i % 2)), mat, 0.012))
    p.flap("Wing" + tag, "Body", np.array((side * 0.205, 0.300, 0.985 - p.body_z)), (0, -side, 0), parts)


def angel(p):
    dark_wings(p)
    lively_eyes(p, "#7fb6e8")
    for side, tag in ((-1, "L"), (1, "R")):
        feather_wing(p, side, tag)
    # the halo floats over the head; pulled down (flame -1) it sits on it like a hoop
    gold = glow(material("halo", "#f3c24a", 0.25), "#ffbf3a", 0.45)
    ring = [(0.262 * math.sin(a), 0.262 * math.cos(a) * 0.96, 0.225 + 0.035 * math.cos(a)) for a in np.linspace(0, TAU, 24, endpoint=False)]
    p.flame("Halo", "Head", (0, 0.0, 0.255), [tube("halo", ring, 0.032, gold, 10, 2, closed=True, wide=0.75)])
    # a gold cord with a heart
    cord = material("gold", "#efb63a", 0.28)
    place = skin(p)

    def neck(a, out=0.013):
        k = (1 - math.cos(a)) / 2
        return place(a, 0.855 + 0.185 * min(1.0, k * 1.55) ** 0.72, out)
    p.add("Body", tube("cord", [neck(a) for a in np.linspace(-math.pi, math.pi, 36, endpoint=False)], 0.011, cord, 7, 1, closed=True))
    top = neck(0.0, 0.014)
    p.sway("Heart", "Body", top, [heart((0, -0.058, -0.105), (0, -1, 0.42), (0, 0, 1), 0.074, 0.036, cord, point=0.15), tube("loop", [(0, -0.004, 0.012), (0, -0.022, -0.030), (0, -0.040, -0.058)], 0.013, cord, 7, 2)])


# --- devil ---

def bat_wing(p, side, tag):
    """A small leather wing: membranes with hollows between four fingers."""
    leather, bone, light = material("leather", "#702130", 0.6), material("bone", "#571623", 0.5), material("membrane", "#c25c5c", 0.65)
    place = back_plane(side, 0.40, 0.16)
    wrist = np.array((0.185, 0.255))
    tips = [np.array(q) for q in ((0.500, -0.010), (0.355, -0.085), (0.200, -0.080), (0.040, -0.030))]

    def rim(u):
        k = min(u * 3, 2.9999)
        i, f = int(k), k % 1.0
        q = tips[i] * (1 - f) + tips[i + 1] * f
        return q + (wrist - q) * 0.27 * math.sin(math.pi * f) ** 0.8

    def surface(y):
        def point(u, v):
            q = wrist + (rim(u) - wrist) * max(v, 0.001)
            if u < 1 / 3:
                q = q + np.array((0.050, 0.060)) * math.sin(math.pi * v) * (1 - u * 3)
            return place(q[0], q[1], y + 0.012 * math.sin(math.pi * v) * abs(math.sin(math.pi * u * 3)))
        return point
    parts = [sheet("membrane", surface(-0.006), 21, 7, light), sheet("leather", surface(0.006), 21, 7, leather)]
    one_sided(light, leather)
    for o, toward in zip(parts, (-1, 1)):  # the light side looks to the front
        if sum(f.normal.y * f.area for f in o.data.polygons) * toward < 0:
            o.data.flip_normals()
    for i, tip in enumerate(tips):
        bend = np.array((0.050, 0.060)) if i == 0 else np.zeros(2)
        line = [wrist + (tip - wrist) * t + bend * math.sin(math.pi * t) for t in (0, 0.33, 0.66, 1.02)]
        parts.append(tube("finger", [place(*q) for q in line], [0.021, 0.017, 0.013, 0.005], bone, 8, 3, up=(0.3, 1, 0)))
    parts += [tube("bone", [place(-0.08, -0.03, -0.06)] + [place(*q) for q in ((0.03, 0.05), (0.10, 0.165), wrist)], [0.045, 0.038, 0.030, 0.025], bone, 10, 4, up=(0.3, 1, 0)),
              blob("bone", (0.025, 0.025, 0.034), place(wrist[0] - 0.004, wrist[1] + 0.022), bone, around=9, rings=6)]
    p.flap("Wing" + tag, "Body", np.array((side * 0.215, 0.290, 0.760 - p.body_z)), (0, -side, 0), parts)


def devil(p):
    dark_wings(p)
    lively_eyes(p, "#b5604a")
    red = material("horn", "#e02f2c", 0.22)
    for side in (-1, 1):
        line = [np.array(q) * (side, 1, 1) for q in ((0.215, 0.010, 0.215), (0.262, 0.010, 0.300), (0.288, 0.012, 0.375), (0.272, 0.014, 0.450), (0.240, 0.014, 0.490))]
        p.add("Head", tube("horn", line, [0.078, 0.071, 0.054, 0.028, 0.004], red, 14, 5, up=(0, 1, 0)))
        bat_wing(p, side, "L" if side < 0 else "R")
    for x, size, lean in ((-0.045, 0.080, -0.70), (0.010, 0.100, 0.10), (0.050, 0.070, 0.75)):
        p.add("Head", blob("tuft", (0.042, 0.032, size), (x + math.sin(lean) * 0.03, 0.0, p.hr * 0.97), material("tuft", p.s["back"]), rot=(-0.25, lean, 0), taper=0.78, axis=2, around=9))
    # one naughty fang
    root = p.at("Head", 0.0, p.s["beak_at"])
    p.add("Head", blob("fang", (0.017, 0.013, 0.034), root + np.array((0.062, -0.062, -0.034)), material("fang", "#fffdf4", 0.25), rot=(0.12, math.pi - 0.05, 0), taper=0.92, axis=2, around=9))
    # a thin tail with a heart
    skin_color, tip = material("tail", p.s["back"]), material("tail_heart", "#e02f2c", 0.3)
    pivot = np.array((0.0, 0.40, 0.235))
    line = [np.array(q) - pivot for q in ((0.0, 0.33, 0.265), (0.0, 0.46, 0.190), (-0.075, 0.585, 0.165), (-0.170, 0.665, 0.240), (-0.215, 0.680, 0.365), (-0.255, 0.700, 0.460), (-0.330, 0.730, 0.505))]
    way = unit(line[-1] - line[-2] + (0, 0, 0.03))
    p.sway("Tail", "Body", pivot - (0, 0, p.body_z), [tube("tail", line, [0.055, 0.036, 0.028, 0.025, 0.023, 0.021, 0.018], skin_color, 10, 4),
                                                      heart(line[-1] + way * 0.052, unit(np.array((0.75, 0.75, 0.0)) - way * way.dot((0.75, 0.75, 0.0))), -way, 0.085, 0.030, tip, "tail_heart", 0.35)])


# --- knight ---

LIFT = 0.92  # how far the visor is turned up


def steel():
    return material("steel", "#9ea3ab", 0.30), material("steel_light", "#c0c5cc", 0.28), material("steel_dark", "#4f5866", 0.45)


def rivet(at, mat, size=0.013):
    return blob("rivet", (size, size, size), at, mat, around=6, rings=3)


def helmet(p):
    plain, light, dark = steel()
    r, half = p.hr + 0.050, p.hr * 0.95 + 0.062
    rows = [(1.10, -0.290), (1.08, -0.287), (1.00, -0.235), (0.985, -0.150), (1.0, -0.05)] + [(math.cos(t) ** 0.94, half * math.sin(t)) for t in np.linspace(0.12, math.pi / 2, 9)]
    top_open = 0.185

    def wide(z):  # half the opening of the face: a round arch that gets narrower over the cheeks
        if z >= top_open:
            return 0.0
        k = min(1.0, (top_open - z) / 0.16)
        return 0.98 * math.sqrt(1 - (1 - k) ** 2) - 0.34 * max(0.0, min(1.0, (-0.10 - z) / 0.16)) ** 1.3

    def wall(a, z, out=0.0):
        zs, fs = [q[1] for q in rows], [q[0] for q in rows]
        f = np.interp(z, zs[1:], fs[1:]) * r + out
        return np.array((f * math.sin(a), -f * 0.95 * math.cos(a), z))
    across, extra = 34, [0.180, 0.165, 0.130, 0.085, 0.02]
    zs = sorted([q[1] for q in rows[1:]] + extra)
    n = len(zs) - 1

    def shell(u, v):
        z = zs[round(v * n)]
        w = wide(z)
        return wall(w + (TAU - 2 * w) * u, z)
    dome = sheet("shell", shell, across, n, plain)
    half_line = [(wide(z), z) for z in np.interp(np.linspace(0, 1, 15) ** 1.6, (0, 1), (top_open - 0.001, -0.287))]
    edge = [wall(-a, z, 0.004) for a, z in half_line[::-1]] + [wall(a, z, 0.004) for a, z in half_line[1:]]
    p.add("Head", dome, tube("edge", edge, 0.018, light, 6, 1, up=(0, 0.3, 1)))
    # the rim at the neck and the ridge over the top
    w = wide(-0.28)
    rim = np.linspace(w, TAU - w, 26)
    p.add("Head", tube("edge", [wall(a, -0.283, 0.002) for a in rim], 0.021, light, 6, 1),
          tube("ridge", [wall(0, z, 0.0) for z in (0.20, 0.28, 0.34)] + [(0, 0, half)] + [wall(math.pi, z, 0.0) for z in (0.34, 0.24, 0.10, -0.05, -0.18, -0.28)], 0.020, light, 6, 1, wide=1.5, up=(1, 0, 0)))
    # the visor, made closed and turned up round its hinges
    pivot = np.array((0.0, 0.0, 0.035))

    def visor(a, t, out=0.0):
        k = abs(a) / 1.50
        z0, z1 = -0.135 * (1 - k ** 1.6) - 0.045 * k, 0.215 * (1 - k ** 1.8) + 0.045 * k
        far = r + 0.032 + 0.115 * (1 - k) ** 1.5 * math.sin(math.pi * (0.20 + 0.62 * t)) + out
        return np.array((math.sin(a) * far, -math.cos(a) * far * 0.95, z0 + (z1 - z0) * t)) - pivot
    turns = [-1.50, -1.25, -1.0, -0.8, -0.6, -0.4, -0.2, -0.05, 0.05, 0.2, 0.4, 0.6, 0.8, 1.0, 1.25, 1.50]
    ring = ((0.0, -0.016), (0.0, 0.010), (0.12, 0.012), (0.14, 0.0), (0.5, 0.0), (0.86, 0.0), (0.88, 0.012), (1.0, 0.010), (1.0, -0.016), (0.5, -0.016))
    parts = [sheet("visor", lambda u, v: visor(turns[round(v * 15)], *ring[round(u * 10) % 10]), 10, 15, light, closed=True, caps=True)]
    for a in (0.17, 0.40, 0.63, 0.86):
        for q in (-a, a):
            high = 0.0 if a < 0.7 else 0.08
            parts.append(sheet("slit", lambda u, v, q=q, high=high: visor(q + 0.048 * power(math.cos(TAU * u), 0.5) * v, 0.5 + (0.26 - high) * power(math.sin(TAU * u), 0.5) * v, 0.004), 12, 1, dark))
    for side in (-1, 1):
        parts += [turned("hinge", (side * (r + 0.005), 0, 0), (side, 0, 0), ((0, 0), (0, 0.040), (-0.012, 0.050)), plain, (0.060, 0.060), around=16),
                  button("bolt", (side * (r + 0.052), 0, 0), (side, 0, 0), 0.030, 0.016, light, 12)]
    for o in parts:
        o.data.transform(Matrix.Rotation(-LIFT, 4, "X"))
    p.flap("Visor", "Head", pivot, (1, 0, 0), parts)
    # the plume waves up and falls to the back
    blues = [material("plume", "#3d78c2", 0.8), material("plume_light", "#5a93d6", 0.8), material("plume_dark", "#2c5c9f", 0.8)]
    root = np.array((0, 0.045, half + 0.012))
    curls = ((0.00, 0.33, 0.13, 0.0, 0.066, 0), (-0.09, 0.26, 0.17, 0.10, 0.058, 2), (0.08, 0.30, 0.18, 0.06, 0.058, 1), (-0.04, 0.38, 0.22, 0.05, 0.056, 1), (0.05, 0.40, 0.24, -0.06, 0.056, 2),
             (-0.01, 0.24, 0.07, 0.30, 0.052, 1), (-0.14, 0.17, 0.09, 0.34, 0.046, 0), (0.14, 0.20, 0.13, 0.26, 0.048, 0), (0.09, 0.42, 0.13, -0.22, 0.050, 0))  # side, how long, how high, shorter, how thick, colour
    tufts = [turned("knob", (0, 0, -0.020), (0, 0.1, 1), ((0, 0), (0, 0.040), (-0.012, 0.055)), light, (0.050, 0.050), up=(0, 1, 0), around=16)]
    for x, long, high, short, thick, mat in curls:
        k = 1 - short
        tufts.append(tube("plume", [(0, 0, 0), (x * 0.5, -0.030 + 0.02 * short, 0.09 + high * 0.35), (x * 1.0, 0.075, 0.150 + high * 0.55), (x * 1.35, 0.075 + long * 0.55, 0.115 + high * 0.55 - 0.05 * short),
                                    (x * 1.55 + 0.015, 0.075 + long * 0.85 * k, 0.010 + high * 0.2), (x * 1.75 + 0.05, 0.130 + long * 0.98 * k, -0.130 + 0.22 * short)],
                          [0.028, thick * 0.85, thick * 1.10, thick, thick * 0.65, 0.004], blues[mat], 6, 4, up=(1, 0.2, 0)))
    p.sway("Plume", "Head", root, tufts)


def armour(p):
    plain, light, dark = steel()
    leather, gold, blue = material("belt", "#7b4a32", 0.7), material("gold", "#eeb636", 0.28), material("cape", "#34598c", 0.85)
    place = skin(p)
    waist = 0.500
    chin, neck = p.s["head_z"] - 0.92 * p.hr, p.s["head_z"] - 0.62 * p.hr

    def top(a):
        s = min(1.0, abs(a) / 1.5)
        return chin + (neck - chin) * s * s * (3 - 2 * s)

    def plate(a, t, out=0.0):
        """The breastplate: t = 0 at the belt .. 1 under the collar; a sharp ridge in the middle."""
        a = (a + math.pi) % TAU - math.pi
        z = waist + (top(a) - 0.045 - waist) * t
        ridge = 0.036 * max(0.0, 1 - abs(a) / 0.55) * math.sin(math.pi * (0.12 + 0.80 * t))
        swell = 0.050 + 0.022 * math.sin(math.pi * min(1.0, t * 1.1)) * max(0.0, math.cos(a))
        return place(a, z, swell + ridge + out)
    turns = [0, 0.09, 0.2, 0.36, 0.55, 0.78, 1.02, 1.28, 1.56, 1.9, 2.3, 2.7]
    turns = [-a for a in turns[:0:-1]] + turns + [math.pi]
    p.add("Body", sheet("plate", lambda u, v: plate(turns[round(u * len(turns)) % len(turns)], v), len(turns), 8, plain, closed=True))
    # the lower part of the breastplate is a second sheet of steel
    seam = [(a, 0.42 - 0.20 * (1 - math.cos(a * 1.6)) if abs(a) < 1.9 else 0.02) for a in np.linspace(-1.55, 1.55, 23)]
    p.add("Body", tube("seam", [plate(a, t, 0.001) for a, t in seam], 0.0085, light, 6, 1))
    rivets = [plate(a, t, 0.004) for a, t in ((-0.24, 0.52), (0.24, 0.52), (-0.62, 0.43), (0.62, 0.43), (-0.98, 0.30), (0.98, 0.30), (-0.55, 0.13), (0.55, 0.13), (-0.95, 0.13), (0.95, 0.13))]
    # the collar: two steel rings
    p.add("Body", band(place, lambda a: top(a) - 0.034, [(-0.050, 0.030), (-0.050, 0.075), (-0.036, 0.086), (0.0, 0.078), (0.040, 0.070), (0.052, 0.058), (0.052, 0.020)], [light] * 7, 32))
    rivets += [place(a, top(a) - 0.040, 0.082) for a in (-0.75, -0.25, 0.25, 0.75)]
    # belt, skirt of plates with blue cloth between them
    p.add("Body", band(place, lambda a: waist - 0.010, flat(0.032, 0.074, 0.03), [leather] * 7, 32, "belt"))

    def lame(side, high, low, out, flare):
        first, last = 0.27, 2.35

        def point(u, v):
            a = side * (first + (last - first) * u + 0.05 * (1 - v) * (1 - u))
            drop = high + (low - high) * v
            return place(a, drop + 0.012 * math.sin(math.pi * u), out + flare * v)
        return sheet("lame", point, 14, 3, plain)
    for side in (-1, 1):
        p.add("Body", lame(side, waist - 0.02, 0.375, 0.045, 0.030), lame(side, 0.400, 0.275, 0.040, 0.046))
        for low, out in ((0.375, 0.083), (0.275, 0.094)):
            line = [place(side * a, low + 0.012 * math.sin(math.pi * (a - 0.27) / 2.08), out) for a in np.linspace(0.27, 2.35, 14)]
            p.add("Body", tube("edge", line, 0.010, light, 5, 1))
        rivets += [place(side * a, z, out) for a, z, out in ((0.40, 0.425, 0.062), (0.95, 0.425, 0.062), (0.40, 0.325, 0.070), (0.95, 0.325, 0.070))]

    def cloth(u, v):
        x = u * 2 - 1
        return place(0.30 * x, waist - 0.02 - (0.235 - 0.075 * abs(x)) * v, 0.040 + 0.012 * v + 0.006 * math.cos(x * 9))
    p.add("Body", sheet("tabard", cloth, 12, 5, material("tabard", "#34598c", 0.85)))
    p.add("Body", *[rivet(q, light) for q in rivets])
    cape(p, place, plate, top, blue, gold)


def cape(p, place, plate, top, blue, gold):
    inside = material("cape_inside", "#27446c", 0.85)
    one_sided(blue, inside)
    span, hem = 1.30, 0.215

    def hang(u, v):  # u = -1 .. 1 across the back, v = 0 at the collar .. 1 at the hem
        a = math.pi - u * span
        start = plate(a, 0.99, 0.012)
        b = u * 1.05
        end = np.array((0.545 * math.sin(b) / math.sin(1.05), 0.660 - 0.30 * (1 - math.cos(b)), hem + 0.030 * abs(u) ** 2 - p.body_z))
        q = start + (end - start) * np.array((v ** 0.62, v ** 0.78, v))
        fold = math.cos(u * 12.5) * 0.7 + math.cos(u * 21.0 + 1.0) * 0.3 * v
        q[:2] += np.array((math.sin(b), math.cos(b))) * (fold * 0.034 * v ** 0.8 + 0.050 * math.sin(math.pi * min(1.0, v * 1.15)) ** 2)
        return q

    def cloth_at(u, v):
        return hang(1 - 2 * u, v)
    o = sheet("cloak", cloth_at, 30, 8, blue, both=True)
    o.data.materials.append(inside)
    count = len(o.data.polygons) // 2
    for f in o.data.polygons:
        f.material_index = 1 if f.index >= count else 0
    if o.data.polygons[count // 2].normal.y < 0:
        o.data.flip_normals()
    edge = [cloth_at(0, v) for v in np.linspace(0, 1, 7)] + [cloth_at(u, 1) for u in np.linspace(0, 1, 31)[1:]] + [cloth_at(1, v) for v in np.linspace(1, 0, 7)[1:]]
    pivot = plate(math.pi, 0.99, 0.012)
    p.sway("Cape", "Body", pivot, shift([o, tube("edge", edge, 0.012, blue, 5, 1)], pivot))
    # it goes over the shoulders to two gold buttons
    for side in (-1, 1):
        p.add("Body", tube("strap", [plate(side * a, t, 0.010) for a, t in ((1.95, 0.97), (1.45, 0.96), (1.05, 0.91), (0.72, 0.82))], [0.050, 0.060, 0.055, 0.030], blue, 8, 4, wide=1.0),
              button("brooch", plate(side * 0.74, 0.82, 0.018), unit((side * 0.55, -1, 0.1)), 0.050, 0.034, gold, 16))


def limbs(p):
    """Steel on the shoulders, the elbows and the arms, and over the ankles; toes stay free."""
    plain, light, dark = steel()
    leather = material("belt", "#7b4a32", 0.7)
    long = p.s["wing"]
    for side, tag in ((-1, "L"), (1, "R")):
        wing = p.parts["Wing" + tag]
        wing.location.x += side * 0.045
        c, s = math.cos(0.5 * side), math.sin(0.5 * side)

        def around(t, a, r1, r2, side=side):
            """Round the arm: t = 0 the shoulder .. 1 the tip."""
            x, y = math.cos(a) * r1 + side * 0.07 * math.sin(math.pi * t), math.sin(a) * r2 + 0.10 * long * t * t
            return np.array((x * c - y * s, x * s + y * c, 0.05 - long * t))

        def sleeve(name, mat, rows, sides=14):
            return sheet(name, lambda u, v: around(*[(t, TAU * u, a, b) for t, a, b in (rows[round(v * (len(rows) - 1))],)][0]), sides, len(rows) - 1, mat, closed=True)
        parts = [sleeve("pauldron", plain, ((-0.07, 0.004, 0.006), (-0.055, 0.060, 0.075), (-0.01, 0.112, 0.138), (0.06, 0.142, 0.176), (0.14, 0.152, 0.192), (0.22, 0.148, 0.190), (0.25, 0.140, 0.182), (0.23, 0.085, 0.13)), 16),
                 sleeve("edge", light, ((0.215, 0.146, 0.186), (0.22, 0.162, 0.202), (0.245, 0.164, 0.204), (0.26, 0.152, 0.194), (0.25, 0.115, 0.160)), 16),
                 sleeve("lame", plain, ((0.24, 0.085, 0.135), (0.27, 0.126, 0.172), (0.36, 0.120, 0.162), (0.375, 0.110, 0.150), (0.35, 0.06, 0.11)), 16),
                 sleeve("elbow", light, ((0.39, 0.055, 0.115), (0.42, 0.095, 0.138), (0.49, 0.114, 0.156), (0.56, 0.095, 0.138), (0.58, 0.05, 0.105))),
                 sleeve("bracer", plain, ((0.605, 0.050, 0.095), (0.61, 0.084, 0.120), (0.72, 0.084, 0.118), (0.85, 0.096, 0.122), (0.855, 0.084, 0.110), (0.84, 0.04, 0.07)))]
        for t in (0.59, 0.73):
            w = 0.112 if t < 0.6 else 0.122
            parts.append(sleeve("strap", leather, ((t - 0.022, 0.050, w - 0.02), (t - 0.018, w - 0.034, w + 0.003), (t + 0.018, w - 0.034, w + 0.003), (t + 0.022, 0.050, w - 0.02))))
        parts += [rivet(around(0.17, a, 0.154, 0.194), light) for a in ((math.pi if side < 0 else 0) + k for k in (-0.7, 0.0, 0.7))]
        join(wing, parts)
        foot = p.parts["Foot" + tag]
        k = p.s["foot"]
        plates = [blob("sabaton", (0.108 * k, 0.118 * k, 0.074 * k), (0, -0.008, 0.012), plain, around=12, rings=7),
                  turned("greave", (0, 0.010, 0.040), (0, 0, 1), ((-0.004, 0), (0.014, 0.004), (0.014, 0.026), (0.0, 0.032), (0.004, 0.100), (-0.02, 0.112)), light, (0.108, 0.108), up=(0, 1, 0), around=14)]
        plates += [rivet((x * 0.118, y * 0.118 + 0.010, 0.095), light) for x, y in ((0.7, -0.72), (-0.7, -0.72))]
        join(foot, plates)


def shield(p):
    """Held by the right wing (+X) at its own place, looking to the side and to the front."""
    plain, light, dark = steel()
    gold = material("gold", "#eeb636", 0.28)
    n = unit((0.70, -0.72, 0.02))
    x = unit(np.cross((0, 0, 1), n))
    y = np.cross(n, x)
    wide, high = 0.225, 0.255
    middle = n * 0.105 + np.array((0.02, -0.02, 0.055))

    def on(a, b, out=0.0):  # a, b in metres on the face
        dome = 0.050 * (1 - (a / wide) ** 2 - (b / high) ** 2)
        return middle + x * a + y * b + n * (dome + out)

    def face(u, v):
        t = TAU * u
        k, out = ((0.0, 0.0), (0.4, 0.0), (0.72, 0.0), (0.80, 0.0), (0.815, 0.018), (0.985, 0.020), (1.03, 0.0), (1.0, -0.018), (0.7, -0.016), (0.0, -0.016))[round(v * 9)]
        return on(math.cos(t) * wide * max(k, 0.004), math.sin(t) * high * max(k, 0.004), out)
    o = sheet("shield", face, 26, 9, plain, closed=True)
    o.data.materials.append(light)
    for f in o.data.polygons:
        if 3 <= f.index // 26 <= 6:
            f.material_index = 1
    parts = [o] + [rivet(on(math.cos(t) * wide * 0.90, math.sin(t) * high * 0.90, 0.022), plain, 0.014) for t in np.linspace(0, TAU, 8, endpoint=False)]

    def body(u, v):  # the golden fish, its nose to the left of the viewer
        t, k = TAU * u, max(math.cos((v - 0.5) * math.pi), 0.001) ** 0.7
        a = math.cos(t)
        return on(-0.020 + a * 0.088 * k, math.sin(t) * 0.055 * k * (1 - 0.35 * max(0.0, a)), 0.008 + 0.020 * math.sin((v - 0.5) * math.pi))
    parts.append(sheet("fish", body, 20, 6, gold, closed=True))

    def fin(points):
        middle_ = np.mean(points, axis=0)

        def point(u, v):
            q = np.array(points[round(u * len(points)) % len(points)])
            k = (1.0, 0.9, 0.0)[round(v * 2)]
            q = middle_ + (q - middle_) * k
            return on(q[0], q[1], (0.002, 0.016, 0.020)[round(v * 2)])
        return sheet("fin", point, len(points), 2, gold, closed=True)
    parts += [fin([(0.050, 0.010), (0.085, 0.032), (0.130, 0.058), (0.112, 0.0), (0.128, -0.056), (0.085, -0.030), (0.050, -0.010)]),
              fin([(-0.050, 0.040), (-0.020, 0.062), (0.022, 0.094), (0.032, 0.040), (0.0, 0.035)]), fin([(-0.030, -0.040), (0.0, -0.066), (0.025, -0.080), (0.022, -0.036)]),
              blob("fish_eye", (0.009, 0.009, 0.009), on(-0.066, 0.014, 0.024), material("ink", "#5a3a10", 0.5), around=8, rings=5)]
    at = np.array((0.052, 0.010, -p.s["wing"] * 0.62))
    p.hold("Shield", "R", at, parts)


def knight(p):
    lively_eyes(p, "#6f9fd8")
    helmet(p)
    armour(p)
    limbs(p)
    shield(p)


SWEET = dict(paint_body=paint_front, paint_head=paint_sweet)
SPECIES = {
    "angel": dict(SWEET, body=(0.392, 0.545, 0.20), full=0.84, head=0.372, head_z=1.265, top=1.78, back="#b9c7d3", leg="#b9c7d3", belly="#ffffff", belly_edge=1.02, under="#e4e8f4",
                  eye=0.066, eye_at=(0.49, 0.545), iris="#2f6da8", beak=(0.112, 0.150, 0.068), beak_at=0.435, foot=0.95, wing=0.60, wing_wide=0.122, wing_out=0.62, tail_long=0.24,
                  brow=(0.43, 0.575, 0.085), cheek_z=-0.22, cheek_x=0.60, dress=angel),
    "devil": dict(SWEET, body=(0.405, 0.430, 0.22), full=0.80, head=0.378, head_z=1.045, top=1.50, back="#8c2736", leg="#8c2736", belly="#fbeacb", belly_edge=1.08, under="#dcb9a6",
                  eye=0.068, eye_at=(0.47, 0.540), iris="#6b2c22", beak=(0.108, 0.140, 0.066), beak_at=0.435, foot=0.95, wing=0.54, wing_wide=0.125, wing_out=0.86, tail_long=0.20,
                  brow=(0.43, 0.570, 0.090), cheek_z=-0.24, cheek_x=0.60, rosy=0.75, dress=devil),
    "knight": dict(SWEET, body=(0.420, 0.540, 0.16), full=0.76, head=0.335, head_z=1.290, top=1.86, back="#39435a", leg="#8a94a4", belly="#fbfaf6", belly_edge=0.98, under="#39435a",
                   eye=0.062, eye_at=(0.47, 0.520), iris="#2f5f98", beak=(0.108, 0.150, 0.064), beak_at=0.425, foot=1.02, wing=0.62, wing_wide=0.120, wing_out=0.80, tail_long=0.12,
                   cheek_z=-0.28, dress=knight),
}
