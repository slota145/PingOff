"""firefighter, ninja, wizard (docs/references/penguins_6.jpg), hero (docs/references/penguins_7.jpg, third row)."""
import math

import numpy as np
from mathutils import Matrix, Vector

from penguin_base import lay, oval, plain
from shapes import blob, material, sheet, tube
from species.dressed import Hat, power, reach, unit
from species.special import button, one_sided, turned

TAU = 2 * math.pi


# --- places on the body and on clothes: S(a, z, out), a = angle from the front, z = height above the ground ---

def skin(p):
    """The skin of the body, pushed out horizontally."""
    def place(a, z, out=0.0):
        v = math.acos(min(1.0, max(-1.0, (p.body_z - z) / p.h))) / math.pi
        n = p.normal("Body", a, v)
        return p.at("Body", a, v) + unit((n[0], n[1], 0)) * out
    return place


def grow(place, more):
    return lambda a, z, out=0.0: place(a, z, out + more)


def curve(points, steps):
    """A smooth line through points of any dimension."""
    q = np.array(points, float)
    out = []
    for i in range(len(q) - 1):
        a, b, c, d = q[max(i - 1, 0)], q[i], q[i + 1], q[min(i + 2, len(q) - 1)]
        out += [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in np.arange(steps) / steps]
    return np.array(out + [q[-1]])


def band(place, height, outline, mats, along=48, name="band"):
    """A belt all round: outline = (up, out) of its cross-section, going round it; mats = the material of each side of the outline."""
    n = len(outline)

    def point(u, v):
        a = TAU * v - math.pi
        up, out = outline[round(u * n) % n]
        return place(a, height(a) + up, out)
    obj = sheet(name, point, n, along, mats[0], closed=True)
    names = []
    for m in mats:
        if m.name not in names:
            names.append(m.name)
            if m != mats[0]:
                obj.data.materials.append(m)
    for f in obj.data.polygons:
        f.material_index = names.index(mats[f.index % n].name)
    return obj


def flat(half, thick, low=-0.01):
    """The outline of a belt with soft edges."""
    return [(-half, low), (-half, thick * 0.6), (-half * 0.90, thick), (0, thick * 1.06), (half * 0.90, thick), (half, thick * 0.6), (half, low)]


def ribbon(place, path, width, thick, mat, steps=5):
    """A flat strip that lies on clothes: path = (a, z)."""
    line = curve(path, steps)
    at = [place(a, z) for a, z in line]
    n = len(line) - 1
    e = 0.01

    def point(u, v):
        i = round(v * n)
        a, z = line[i]
        out = unit(np.cross(place(a + e, z) - place(a - e, z), place(a, z + e) - place(a, z - e)))
        side = unit(np.cross(at[min(i + 1, n)] - at[max(i - 1, 0)], out))
        t = TAU * u
        return at[i] + side * power(math.cos(t), 0.5) * width + out * (math.sin(t) * thick)
    return sheet("ribbon", point, 8, n, mat, closed=True, caps=True)


def tail(points, side, widths, mat, thick=0.010, notch=0.045, steps=4):
    """The loose end of a ribbon with a cut-out at its tip: points = its middle, side = across it."""
    line = curve([(*q, w) for q, w in zip(points, widths)], steps)
    n = len(line) - 1
    side = unit(side)
    xs = (-1, -0.5, 0, 0.5, 1, 0.5, 0, -0.5)

    def point(u, v):
        i, k = round(v * n), round(u * 8) % 8
        q, w = line[i][:3], line[i][3]
        way = unit(line[min(i + 1, n)][:3] - line[max(i - 1, 0)][:3])
        out = unit(np.cross(way, side))
        x = xs[k]
        lift = (thick if k in (1, 2, 3) else -thick if k > 4 else 0) + 0.006 * math.sin(5 * v + x * 2.5)
        return q + side * x * w + out * lift + way * notch * (abs(x) - 0.5) * max(0.0, v * 3 - 2)
    return sheet("tail", point, 8, n, mat, closed=True, caps=True)


def star(surface, u0, v0, size, mat, turn=0.0, lift=0.007):
    """A five-pointed star that lies on surface(u, v)."""
    e = 0.02
    across, along = (surface(u0 + e, v0) - surface(u0 - e, v0)) / (2 * e), (surface(u0, v0 + e) - surface(u0, v0 - e)) / (2 * e)
    n = unit(np.cross(across, along))
    if n.dot(surface(u0, v0) - surface(u0 + 0.5, v0)) < 0:
        n = -n
    long, high = np.linalg.norm(across), np.linalg.norm(along)

    def point(u, v):
        i = round(u * 10) % 10
        r = size * (1.0 if i % 2 == 0 else 0.48) * (0.02, 1.0, 1.0)[round(v * 2)]
        t = TAU * i / 10 + turn
        return surface(u0 + math.sin(t) * r / long, v0 + math.cos(t) * r / high) + n * (lift, lift, 0.001)[round(v * 2)]
    return sheet("star", point, 10, 2, mat, closed=True)


def shift(objects, by):
    for o in objects:
        o.data.transform(Matrix.Translation(-np.array(by, float)))
    return objects


def paint_face(p, a, v, s):
    """Crisp white ovals round the eyes, a white muzzle and pink cheeks."""
    c = plain(p, s["back"])
    x, z, front = np.abs(p[..., 0]), p[..., 2], p[..., 1] < 0.10
    face = np.maximum(oval(x, z, 0.46, 0.12, 0.37, 0.50, 0.03), oval(x, z, 0.0, -0.44, 0.82, 0.43, 0.03))
    c = lay(c, s["belly"], face * front)
    if s.get("masked"):  # nothing dark between the cheeks and the hood
        c = lay(c, s["belly"], oval(x, z, 0.62, -0.10, 0.36, 0.44, 0.03) * front)
    return lay(c, "#f79f90", oval(x, z, 0.62, -0.19, 0.17, 0.11, 0.14) * front * 0.70)


# --- firefighter ---

def helmet(p):
    hat = Hat(p, 0.165, 0.27)
    red, dark = material("helmet", "#d6262b", 0.22), material("helmet_dark", "#a81a22", 0.4)
    gold, light = material("gold", "#eeb32f", 0.28), material("gold_light", "#ffd766", 0.28)

    def dome(a, e, out=0.0):
        return hat.at(a, e, 0.034 + 0.140 * math.sin(e) ** 1.35 + out)
    p.add("Head", sheet("dome", lambda u, v: dome(TAU * u, math.pi / 2 * min(v, 0.995)), 40, 13, red, closed=True))
    for k in range(1, 10):  # ribs from the brim to the top
        if k != 5:
            p.add("Head", tube("rib", [dome(k * TAU / 10, e, 0.004) for e in np.linspace(0.02, 1.38, 9)], [0.020] * 6 + [0.017, 0.013, 0.006], red, 7, 2))
    # the comb runs from the shield over the top to the back
    comb = [dome(0, e, 0.012) for e in np.linspace(0.75, 1.5, 5)] + [dome(math.pi, e, 0.012 - 0.008 * (1.5 - e)) for e in np.linspace(1.5, 0.04, 8)]
    p.add("Head", tube("comb", comb, [0.036] * 6 + [0.034] * 7, red, 8, 2))

    def brim(u, v, under=0.0):  # wide, longer and lower at the back
        a = TAU * u - math.pi
        back = (1 - math.cos(a)) / 2
        wide = 0.150 + 0.015 * math.sin(a) ** 2 + 0.055 * back ** 2
        base = hat.at(a, 0.0, 0.006)
        way = unit((math.sin(a), -math.cos(a), 0))
        flat_way = way - hat.up * way.dot(hat.up)
        return base + unit(flat_way) * wide * v - hat.up * (0.070 * v * v * (0.45 + 0.75 * math.sin(a) ** 2 + 0.35 * back) + under)
    p.add("Head", sheet("brim", lambda u, v: brim(u, v), 48, 4, red, closed=True), sheet("brim", lambda u, v: brim(u, v, 0.022), 48, 3, dark, closed=True),
          tube("edge", [brim(i / 48, 1.0, 0.011) for i in range(48)], 0.0195, red, 8, 1, closed=True),
          tube("fold", [dome(TAU * i / 40, 0.03, 0.006) for i in range(40)], 0.020, dark, 6, 1, closed=True))
    # the front shield
    foot = dome(0, 0.02, 0.018)
    up = unit(dome(0, 0.80, 0.030) - foot)
    out = unit(np.cross((1, 0, 0), up))

    def plate(outline, scale, middle, high, rise, mat, name):
        """An outline (x, height on the plate) pushed out in steps; bent round the helmet."""
        n = len(outline)

        def point(u, v):
            x, y = outline[round(u * n) % n]
            i = round(v * (len(scale) - 1))
            x, y = x * scale[i], middle + (y - middle) * scale[i]
            return foot + np.array((x, 0, 0)) + up * y + out * (high + rise[i] - 1.35 * x * x)
        return sheet(name, point, n, len(scale) - 1, mat, closed=True, caps=True)
    half = curve([(0.172, 0.0), (0.168, 0.10), (0.150, 0.230), (0.128, 0.285), (0.080, 0.325), (0.064, 0.370), (0.052, 0.402), (0.022, 0.412)], 2)
    shape = [tuple(q) for q in half] + [(-x, y) for x, y in half[::-1]]
    p.add("Head", plate(shape, (1, 1, 0.93, 0.90, 0.6, 0.3, 0.02), 0.18, 0.012, (-0.085, 0.018, 0.030, 0.026, 0.026, 0.026, 0.026), red, "shield"))
    half = [(0.0, 0.070), (0.045, 0.094), (0.082, 0.138), (0.096, 0.190), (0.095, 0.246), (0.062, 0.249), (0.028, 0.261), (0.0, 0.278)]
    badge = half + [(-x, y) for x, y in half[-2:0:-1]]
    p.add("Head", plate(badge, (1, 1, 0.90, 0.80), 0.175, 0.038, (-0.004, 0.012, 0.018, 0.010), gold, "badge"),
          plate(badge, (0.80, 0.74, 0.30, 0.02), 0.175, 0.038, (0.008, 0.016, 0.024, 0.026), light, "badge"))


def fire_belt(p):
    yellow, grey, black = material("reflex", "#e6ee2a", 0.45), material("silver", "#b9bdbb", 0.3), material("buckle", "#2f3036", 0.4)
    z = 0.500
    outline = [(-0.076, -0.01), (-0.076, 0.012), (-0.070, 0.021), (-0.027, 0.0235), (0.027, 0.0235), (0.070, 0.021), (0.076, 0.012), (0.076, -0.01)]
    place = skin(p)

    def height(a):
        return z + 0.030 * (1 - math.cos(a)) / 2
    p.add("Body", band(place, height, outline, [yellow, yellow, yellow, grey, yellow, yellow, yellow, yellow], 56))
    for a in (-0.62, 0.62):
        p.add("Body", ribbon(grow(place, 0.022), [(a, height(a) - 0.082), (a, height(a)), (a, height(a) + 0.082)], 0.026, 0.014, yellow, 2))
    at = place(0, z, 0.006)
    p.add("Body", turned("buckle", at, (0, -1, 0), ((0, 0), (0, 0.040), (-0.008, 0.052), (-0.022, 0.056)), black, (0.108, 0.086), corner=0.42, around=28),
          turned("plate", at, (0, -1, 0), ((-0.030, 0.050), (-0.032, 0.061), (-0.038, 0.063)), material("buckle_light", "#45464e", 0.35), (0.108, 0.086), corner=0.42, around=24))


def nozzle(p):
    """The end of a fire hose, hidden in the right wing: the channel "flame" (about 8) makes it nine times as long."""
    long, t = p.s["wing"], 0.80
    at = Matrix.Rotation(0.50, 3, "Z") @ Vector((0.07 * math.sin(math.pi * t), 0.10 * long * t * t, 0.05 - long * t))  # as in shape_body()
    brass, red = material("gold", "#eeb32f", 0.28), material("helmet", "#d6262b", 0.22)

    def ring(profile, mat):
        n = len(profile) - 1
        return sheet("nozzle", lambda u, v: (math.cos(TAU * u) * profile[round(v * n)][0], math.sin(TAU * u) * profile[round(v * n)][0], -profile[round(v * n)][1]), 14, n, mat,
                     closed=True, caps=True)
    p.flame("Nozzle", "WingR", at, [ring([(0.012, 0.0), (0.012, 0.018), (0.010, 0.019), (0.008, 0.032), (0.011, 0.034), (0.011, 0.038), (0.008, 0.0385), (0.007, 0.036)], brass),
                                    ring([(0.0145, 0.0165), (0.0155, 0.0175), (0.0155, 0.0205), (0.0145, 0.0215)], red)])


def firefighter(p):
    helmet(p)
    fire_belt(p)
    nozzle(p)


# --- ninja ---

INDIGO = "#47416a"


def hood(p):
    cloth, fold, red = material("cloth", INDIGO, 0.85), material("fold", "#38345a", 0.85), material("red", "#d8322f", 0.7)
    r = p.hr

    def edge(t):
        """The opening round the face."""
        x, z = 0.83 * r * math.cos(t), (-0.10 + (0.68 if math.sin(t) > 0 else 0.66) * math.sin(t)) * r
        return unit(reach(p, np.array((x, 0, z)), np.array((0.0, -1.0, 0.0))))

    def shell(t, v, out=0.0):
        d = edge(t)
        start = math.acos(-d[1])
        side = unit((d[0], 0, d[2]))
        tilt = start + (math.pi - start) * min(v, 0.998)
        way = np.array((0, -math.cos(tilt), 0)) + side * math.sin(tilt)
        k = min(1.0, v * 5)
        return reach(p, np.zeros(3), way) + way * (0.014 + 0.012 * k + out)
    p.add("Head", sheet("hood", lambda u, v: shell(TAU * u, v), 40, 14, cloth, closed=True),
          tube("rim", [shell(TAU * i / 40, 0.0, 0.002) for i in range(40)], 0.021, cloth, 7, 1, closed=True))
    hat = Hat(p, 0.168, 0.235)
    half = 0.200

    def wrap(u, v):
        t = TAU * u
        a = TAU * v - math.pi
        narrow = 1 - 0.32 * (1 - math.cos(a)) / 2 ** 1.0
        crease = 0.005 * math.sin(4 * math.sin(t) + 3 * math.cos(a))
        return hat.at(a, half * narrow * power(math.sin(t), 0.75), 0.026 + 0.020 * power(math.cos(t), 0.6) + crease)
    p.add("Head", sheet("headband", wrap, 14, 48, red, closed=True))
    knot = hat.at(math.pi, -0.02, 0.055)
    p.add("Head", blob("knot", (0.052, 0.040, 0.050), knot, red, rot=(0.2, 0, 0)))
    for side in (-1, 1):
        p.add("Head", blob("loop", (0.050, 0.026, 0.034), knot + (side * 0.055, -0.014, 0.004), red, rot=(0, side * 0.35, 0)))
        pivot = knot + (side * 0.018, 0.012, -0.012)
        far = 1.0 if side > 0 else 0.88
        p.sway("Band" + ("L" if side < 0 else "R"), "Head", pivot,
               [tail([(0, 0, 0), (side * 0.035, 0.070, -0.085 * far), (side * 0.080, 0.130, -0.21 * far), (side * 0.120, 0.230, -0.35 * far)], (1, 0.15 * side, 0.12 * side),
                     (0.024, 0.042, 0.054, 0.066), red)])


def jacket(p):
    cloth, fold, red = material("cloth", INDIGO, 0.85), material("fold", "#38345a", 0.85), material("red", "#d8322f", 0.7)
    body = skin(p)
    waist, hem, top = 0.460, 0.255, 0.800

    def low(a):
        return hem + 0.075 * ((1 - math.cos(a)) / 2) ** 2

    def coat(a, z, out=0.0):
        """The jacket: on the skin down to the waist, then a skirt over the hips."""
        q = body(a, z, 0.024 + out)
        if z < waist:
            k = (waist - z) / (waist - hem)
            edge = body(a, waist, 0.024)
            way = unit((edge[0], edge[1], 0))
            r = np.hypot(edge[0], edge[1]) + 0.036 * k + out
            q = way * max(r, np.hypot(q[0], q[1])) + np.array((0, 0, q[2]))
            q[:2] += way[:2] * 0.006 * math.sin(a * 7) * k
        return q
    rows = [0.0, *np.linspace(top, waist, 9)]

    def point(u, v):
        a, i = TAU * u - math.pi, round(v * 15)
        if i == 0:
            return body(a, top + 0.01, -0.01)
        if i <= 9:
            return coat(a, rows[i])
        if i <= 13:
            return coat(a, waist + (low(a) - waist) * (i - 9) / 4)
        return coat(a, low(a) - (0.006 if i == 14 else -0.02), -0.012 if i == 14 else -0.024)
    p.add("Body", sheet("jacket", point, 48, 15, cloth, closed=True))
    # lapels: the left one lies over the right one and goes on down the skirt
    light = material("lapel", "#575080", 0.85)
    over = grow(coat, 0.004)
    p.add("Body", ribbon(over, [(-1.15, 0.80), (-0.72, 0.765), (-0.30, 0.685), (0.12, 0.590), (0.40, 0.505)], 0.046, 0.011, light),
          ribbon(grow(coat, 0.012), [(1.15, 0.80), (0.72, 0.765), (0.30, 0.685), (-0.12, 0.590), (-0.42, 0.500)], 0.048, 0.013, light),
          ribbon(grow(coat, 0.010), [(-0.34, 0.43), (-0.35, 0.32), (-0.36, hem - 0.001)], 0.034, 0.010, light, 3),
          tube("line", [coat(a, z, 0.024) for a, z in curve([(0.80, 0.742), (0.30, 0.648), (-0.12, 0.543), (-0.32, 0.50)], 5)], 0.0065, fold, 5, 1),
          tube("line", [coat(a, z, 0.013) for a, z in curve([(-0.80, 0.742), (-0.30, 0.648), (-0.02, 0.585)], 5)], 0.0065, fold, 5, 1),
          tube("line", [coat(-0.265, z, 0.008) for z in np.linspace(0.42, hem + 0.004, 7)], 0.0065, fold, 5, 1))
    # the sash
    p.add("Body", band(grow(coat, 0.011), lambda a: waist + 0.006 * math.sin(a * 3), [(-0.048, -0.01), (-0.047, 0.012), (-0.036, 0.024), (-0.012, 0.022), (0.004, 0.016), (0.014, 0.025),
                                                                                    (0.036, 0.024), (0.047, 0.012), (0.048, -0.01)], [red] * 9, name="sash"))
    knot = coat(0, waist, 0.040)
    p.add("Body", blob("knot", (0.050, 0.036, 0.044), knot, red))
    for side in (-1, 1):
        p.add("Body", blob("loop", (0.046, 0.022, 0.032), knot + (side * 0.052, 0.014, 0.0), red, rot=(0, side * 0.3, 0)))
        p.sway("Sash" + ("L" if side < 0 else "R"), "Body", knot + (side * 0.020, -0.010, -0.016),
               [tail([(0, 0, 0), (side * 0.030, -0.018, -0.055), (side * 0.062, -0.024, -0.120), (side * 0.088, -0.036, -0.180)], (1, 0, 0.42 * side), (0.022, 0.037, 0.048, 0.056), red, notch=0.030)])
    # the hood falls in folds round the neck
    bottom = p.s["head_z"] - p.hr
    for z, out, thick, droop in ((bottom + 0.110, 0.030, 0.050, 0.060), (bottom + 0.075, 0.032, 0.036, 0.075)):
        ring = []
        for i in range(30):
            a = TAU * i / 30
            front = max(0.0, math.cos(a)) ** 1.5
            ring.append(body(a, z - droop * front, out + 0.050 * front))
        p.add("Body", tube("cowl", ring, [thick * (1 + 0.08 * math.sin(i * 1.9)) for i in range(30)], cloth, 9, 1, closed=True, wide=0.75))


def ninja(p):
    hood(p)
    jacket(p)


# --- capes: a draped collar on the shoulders and a cloth that sways ---

def cape(p, color, dark, hem, corner, wide, back, stars=None):
    """hem, corner = heights of the edge in the middle and at the corners; wide, back = how far it goes to the sides and to the back.
    stars = a gold material: a golden border with stars. Returns the place of the brooch."""
    cloth, inside = material("cape", color, 0.75), material("cape_inside", dark, 0.85)
    one_sided(cloth, inside)
    body = skin(p)
    neck = p.s["head_z"] - 0.60 * p.hr
    chin = p.s["head_z"] - 1.02 * p.hr

    def drape(a, t, out=0.0):
        """Across the collar: t = 0 at the neck, 1 at its lower edge; a = 0 in front."""
        s = min(1.0, abs(a) / 1.35)
        s = s * s * (3 - 2 * s)
        high = chin + (neck - chin) * s
        drop = 0.085 + 0.130 * s
        thick = 0.024 + 0.045 * s
        ripple = 0.013 * s * math.sin(t * 13.0 + 1.6 * math.cos(a) + 0.8 * math.sin(3 * a))
        return body(a, high - drop * t, -0.012 + (thick + ripple) * math.sin(math.pi * min(1.0, 0.04 + 0.96 * t)) ** 0.55 + 0.030 * s * t + out)
    p.add("Body", sheet("collar", lambda u, v: drape(TAU * u - math.pi, v), 46, 12, cloth, closed=True))
    top = neck - 0.135
    span = 1.42

    def hang(u, v):
        """The cloth: u = -1 .. 1 from its right edge to the left one, v = 0 at the collar .. 1 at the hem."""
        a = math.pi - u * span
        start = body(a, top, 0.030)
        b = u * 1.12
        end = np.array((wide * math.sin(b) / math.sin(1.12), back - 0.20 * (1 - math.cos(b)) * 1.6, hem + (corner - hem) * abs(u) ** 2.2 - p.body_z))
        s = v
        q = start + (end - start) * np.array((s ** 0.80, s ** 0.92, s))
        fold = math.cos(u * 11.5) * 0.65 + math.cos(u * 19.0 + 1.0) * 0.30 * s
        q[:2] += np.array((math.sin(b), math.cos(b))) * (fold * 0.040 * s ** 0.8 + 0.055 * math.sin(math.pi * min(1.0, s * 1.15)) ** 2)
        for k, deep in ((0.22, 0.012), (0.42, 0.010)):  # sagging folds under the neck
            q[1] += deep * math.sin(math.pi * min(1.0, s * 1.3)) * math.cos((s - k + 0.30 * u * u) * 18) * (1 - s)
        return q

    def cloth_at(u, v):
        return hang(1 - 2 * u, v)
    def above(u, v, out):
        e = 0.01
        n = np.cross(cloth_at(u - e, v) - cloth_at(u + e, v), cloth_at(u, v + e) - cloth_at(u, v - e))
        return cloth_at(u, v) + unit(n) * math.copysign(out, n[1])
    across, along = 40, 10
    o = sheet("cloak", cloth_at, across, along, cloth, both=True)
    o.data.materials.append(inside)
    count = len(o.data.polygons) // 2
    for f in o.data.polygons:
        f.material_index = 1 if f.index >= count else 0
    if o.data.polygons[count // 2].normal.y < 0:
        o.data.flip_normals()
    edge = [cloth_at(0, v) for v in np.linspace(0, 1, 9)] + [cloth_at(u, 1) for u in np.linspace(0, 1, 41)[1:]] + [cloth_at(1, v) for v in np.linspace(1, 0, 9)[1:]]
    objects = [o, tube("edge", edge, 0.0125, cloth, 6, 1)]
    if stars:
        objects.append(tube("border", [above(0.035, v, 0.012) for v in np.linspace(0.45, 0.90, 5)] + [above(u, 0.915, 0.012) for u in np.linspace(0.035, 0.965, 40)]
                            + [above(0.965, v, 0.012) for v in np.linspace(0.90, 0.45, 5)], 0.0085, stars, 5, 1))
        for u, v, size, turn in ((0.085, 0.79, 0.044, 0.2), (0.24, 0.73, 0.040, -0.15), (0.80, 0.73, 0.038, 0.25), (0.915, 0.79, 0.044, -0.2), (0.42, 0.80, 0.030, 0.3), (0.62, 0.77, 0.032, -0.2)):
            objects.append(star(cloth_at, u, v, size * 1.3, stars, math.pi + turn, lift=0.012))
    pivot = body(math.pi, top, 0.030)
    p.sway("Cape", "Body", pivot, shift(objects, pivot))
    return drape


# --- wizard ---

def wizard_hat(p, gold):
    felt, dark = material("felt", "#754a9c", 0.8), material("felt_dark", "#59367c", 0.85)
    hat = Hat(p, 0.200, 0.26)

    def brim(u, v, under=0.0):
        a = TAU * u - math.pi
        rear = (1 - math.cos(a)) / 2
        side = math.sin(a) ** 2
        wide = 0.270 + 0.030 * side - 0.050 * rear
        for tear in (2.55, -2.62):  # an old hat with two small tears
            wide -= 0.045 * max(0.0, 1 - abs(a - tear) / 0.07)
        base = hat.at(a, 0.0, 0.0)
        way = np.array((math.sin(a), -math.cos(a), 0))
        flat_way = unit(way - hat.up * way.dot(hat.up))
        wave = 0.016 * math.sin(3 * a + 0.8) * v
        return base + flat_way * wide * v - hat.up * (0.085 * v ** 1.6 * (0.35 + 0.75 * side + 0.35 * rear) + under + wave)
    turns = sorted(list(np.linspace(0, 1, 49)[:-1]) + [(t + math.pi) / TAU for tear in (2.55, -2.62) for t in (tear - 0.07, tear, tear + 0.07)])
    n = len(turns)
    for under, mat in ((0.0, felt), (0.018, dark)):
        p.add("Head", sheet("brim", lambda u, v: brim(turns[round(u * n) % n], v, under), n, 3, mat, closed=True))
    p.add("Head", tube("edge", [brim(u, 1.0, 0.009) for u in turns], 0.0155, felt, 5, 1, closed=True))
    # the cone leans back and bends over to its left; the last piece of it dangles
    ring = np.array([hat.at(a, 0.0, 0.0) for a in np.linspace(0, TAU, 24, endpoint=False)])
    middle = ring.mean(axis=0)
    path = curve([middle, middle + (0.005, 0.045, 0.13), middle + (0.015, 0.115, 0.255), middle + (0.050, 0.195, 0.365), middle + (0.120, 0.270, 0.410), middle + (0.200, 0.335, 0.365)], 5)
    sizes = curve([(0.325,), (0.280,), (0.215,), (0.145,), (0.095,), (0.066,)], 5)[:, 0]
    m = len(path) - 1
    axis = unit((0.6, 0.45, 0))
    across = unit(np.cross(axis, (0, 0, 1)))

    ways = [hat.up] + [unit(path[min(i + 1, m)] - path[i - 1]) for i in range(1, m + 1)]

    def cone(u, v):
        k = min(max(v, 0.0), 1.0) * m
        i = min(int(k), m - 1)
        f = k - i
        q, r = path[i] * (1 - f) + path[i + 1] * f, sizes[i] * (1 - f) + sizes[i + 1] * f
        way = unit(ways[i] * (1 - f) + ways[i + 1] * f)
        e1 = across
        e2 = unit(np.cross(way, e1))
        t = TAU * u
        crumple = 1 + 0.030 * math.sin(v * 24 + 1.5 * math.sin(t)) * min(1.0, v * 2.5)
        d = e1 * math.cos(t) + e2 * math.sin(t)
        q = q + d * r * crumple
        k = max(0.0, 1 - v / 0.22)  # the lowest part follows the head
        q = q * (1 - k) + hat.at(math.atan2(d[0], -d[1]), 0.0, 0.014) * k
        ray = q - hat.start  # never inside the head
        return q if v > 0.6 else hat.start + unit(ray) * max(np.linalg.norm(ray), np.linalg.norm(reach(p, hat.start, unit(ray)) - hat.start) + 0.014)
    p.add("Head", sheet("cone", cone, 30, 19, felt, closed=True, caps=True))
    low = [cone(i / 32, 0.045) for i in range(32)]
    high = [cone(i / 32, 0.145) for i in range(32)]
    mid = np.mean(low, axis=0)

    def ribbon_at(u, v):
        i = round(v * 32) % 32
        t = TAU * u
        q = low[i] + (high[i] - low[i]) * (0.5 + 0.5 * power(math.sin(t), 0.7))
        away = unit((q[0] - mid[0], q[1] - mid[1], 0))
        return q + away * (0.004 + 0.012 * power(math.cos(t), 0.6))
    p.add("Head", sheet("ribbon", ribbon_at, 10, 32, dark, closed=True))
    for u, v, size, turn in ((0.02, 0.34, 0.040, 0.3), (0.13, 0.27, 0.046, -0.2), (0.16, 0.50, 0.036, 0.2), (0.27, 0.36, 0.043, 0.1), (0.38, 0.25, 0.044, -0.3), (0.41, 0.48, 0.036, 0.3),
                             (0.52, 0.33, 0.044, 0.0), (0.64, 0.26, 0.046, 0.3), (0.67, 0.47, 0.038, -0.2), (0.78, 0.33, 0.044, 0.2), (0.90, 0.26, 0.044, -0.1), (0.92, 0.47, 0.036, 0.2),
                             (0.30, 0.62, 0.028, 0.0), (0.78, 0.62, 0.030, 0.4), (0.04, 0.63, 0.026, 0.4), (0.54, 0.60, 0.028, 0.1)):
        p.add("Head", star(cone, u, v, size * 1.25, gold, turn))
    pivot = path[-1] + (-0.012, -0.006, 0.008)
    tip = [(-0.010, -0.006, 0.004), (0.040, 0.030, -0.030), (0.068, 0.055, -0.095), (0.100, 0.085, -0.165), (0.145, 0.125, -0.205)]
    p.sway("Tip", "Head", pivot, [tube("tip", tip, [0.064, 0.062, 0.048, 0.028, 0.006], felt, 12, 4),
                                  blob("star", (0.017, 0.006, 0.017), (0.074, 0.010, -0.080), gold, around=10, rings=4)])


def beard(p):
    white, grey = material("beard", "#fbfbfd", 0.95), material("beard_grey", "#cfd3de", 0.95)
    pivot = p.at("Head", 0.0, 0.340, 0.012)
    out = [blob("beard", (0.140, 0.052, 0.150), (0, 0.000, -0.080), white, rot=(math.pi + 0.08, 0, 0), taper=0.45, axis=2, around=14, rings=8)]
    # rows of feathers, the longest in the middle
    for row, (count, wide, start, long, y) in enumerate(((9, 0.150, -0.045, 0.150, -0.006), (8, 0.120, -0.030, 0.125, -0.030), (5, 0.075, -0.020, 0.100, -0.045))):
        for i in range(count):
            k = i / (count - 1) * 2 - 1
            size = long * (1 - 0.55 * abs(k) ** 1.3) * (0.92 if i % 2 else 1.0)
            lean = 0.34 * k
            at = (k * wide * 0.86 - math.sin(lean) * size * -0.45, y + 0.030 * k * k, start - 0.018 * (1 - abs(k)) - size * 0.55)
            out.append(blob("feather", (0.042, 0.026, size * 0.68), at, grey if (i + row) % 3 == 1 else white, rot=(math.pi + 0.10, lean, 0), taper=0.80, axis=2, around=6, rings=6))
    for side in (-1, 1):  # a moustache with tips that curl up
        out.append(tube("moustache", [(side * 0.030, -0.020, -0.010), (side * 0.080, -0.022, -0.012), (side * 0.128, 0.000, -0.012), (side * 0.158, 0.024, 0.016), (side * 0.166, 0.036, 0.056)],
                        [0.026, 0.032, 0.034, 0.022, 0.003], white, 9, 3))
    for o in out:
        o.data.transform(Matrix.Diagonal((1.18, 1.30, 1.48, 1.0)))
    p.sway("Beard", "Head", pivot, out)


def wizard(p):
    gold = material("gold", "#f2b83c", 0.4)
    drape = cape(p, "#754a9c", "#4c2f6e", 0.330, 0.240, 0.640, 0.630, stars=gold)
    for side in (-1, 1):
        at = drape(side * 0.34, 0.60)
        p.add("Body", button("clasp", at - (0, -0.012, 0), (side * 0.3, -1, 0.1), 0.045, 0.030, gold, 18), button("clasp", at + (0, -0.014, 0), (side * 0.2, -1, 0.1), 0.026, 0.014, material("gold_dark", "#c88a22", 0.4), 14))
    wizard_hat(p, gold)
    beard(p)


# --- hero ---

def mask(p):
    blue = material("mask", "#2a6fc0", 0.6)
    e = p.s["eye"]
    turn, height = p.s["eye_at"]
    level = p.at("Head", turn, height)[2]
    start = np.array((0.0, 0.0, level))

    def edges(a):
        """The lower and the upper edge above the middle of the eyes, in metres."""
        x = abs(a)
        up = np.interp(x, (0, 0.10, 0.28, 0.52, 0.85, 1.15, 1.6, 2.4, math.pi), (0.070, 0.074, 0.112, 0.122, 0.124, 0.110, 0.080, 0.062, 0.050))
        low = np.interp(x, (0, 0.12, 0.28, 0.50, 0.75, 1.00, 1.30, 1.8, 2.5, math.pi), (-0.010, -0.040, -0.105, -0.128, -0.118, -0.075, -0.035, -0.022, -0.026, -0.030))
        return low, up

    def soft(a):
        parts = np.array([edges(a + d) for d in np.linspace(-0.08, 0.08, 7)])
        return parts.mean(axis=0)

    def on_head(a, z, out):
        way = np.array((math.sin(a), -math.cos(a), 0.0))
        return reach(p, start + (0, 0, z), way) + way * out
    lines = np.array([(-0.004, 0.0), (0.012, 0.02), (0.017, 0.10), (0.017, 0.35), (0.017, 0.65), (0.017, 0.90), (0.012, 0.98), (-0.004, 1.0)])

    def point(u, v):
        a = TAU * v - math.pi
        out, k = lines[round(u * 8) % 8]
        low, up = soft(a)
        return on_head(a, low + (up - low) * k, out)
    p.add("Head", sheet("mask", point, 8, 72, blue, closed=True))
    # openings for the eyes: the face shows, the eyes sit in them
    face = material("opening", p.s["belly"], 0.7)
    for side, tag in ((-1, "L"), (1, "R")):
        a = turn * side
        c, s = math.cos(a), math.sin(a)
        n = np.array((s, -c, 0.0))
        x = np.array((c, s, 0.0))
        at = p.at("Head", a, height)

        def hole(t, k, out):
            q = at + x * math.cos(t) * e * 1.42 * k
            q = on_head(math.atan2(q[0], -q[1]), math.sin(t) * e * 1.54 * k, 0.0)
            return q + n * out
        p.add("Head", sheet("opening", lambda u, v: hole(TAU * u, (0.02, 0.5, 1.0)[round(v * 2)], 0.021), 24, 2, face, closed=True),
              tube("rim", [hole(t, 1.03, 0.017) for t in np.linspace(0, TAU, 28, endpoint=False)], 0.0085, blue, 6, 1, closed=True))
        for part in ("Eye", "Happy"):
            p.parts[part + tag].location = np.array(p.parts[part + tag].location) + n * 0.022
    knot = on_head(math.pi, 0.010, 0.030)
    p.add("Head", blob("knot", (0.036, 0.030, 0.038), knot, blue))
    for side in (-1, 1):
        p.sway("Mask" + ("L" if side < 0 else "R"), "Head", knot + (side * 0.014, 0.010, -0.010),
               [tail([(0, 0, 0), (side * 0.045, 0.065, -0.025), (side * 0.085, 0.135, -0.075), (side * 0.105, 0.200, -0.150)], (0.8, 0.1 * side, 0.55 * side), (0.018, 0.042, 0.052, 0.030), blue,
                     notch=-0.030)])


def hero_belt(p):
    gold, deep = material("gold", "#f0b62f", 0.3), material("gold_dark", "#c98a1c", 0.35)
    place = skin(p)
    z = 0.440

    def height(a):
        return z + 0.030 * (1 - math.cos(a)) / 2
    p.add("Body", band(place, height, flat(0.066, 0.022), [gold] * 7, 56))
    for a in (-0.98, -0.62, 0.62, 0.98):
        p.add("Body", ribbon(grow(place, 0.020), [(a, height(a) - 0.074), (a, height(a)), (a, height(a) + 0.074)], 0.021, 0.014, gold, 2))
    at = place(0, z, 0.010)
    p.add("Body", turned("buckle", at, (0, -1, 0), ((0, 0), (0, 0.030), (-0.008, 0.042), (-0.018, 0.042), (-0.024, 0.032)), gold, (0.140, 0.100), around=32),
          turned("plate", at, (0, -1, 0), ((-0.022, 0.028), (-0.024, 0.034), (-0.06, 0.036)), deep, (0.140, 0.100), around=28))
    y = at[1] - 0.038
    middle = at[2]
    p.add("Body", blob("fish", (0.062, 0.016, 0.036), (-0.014, y, middle), gold, around=16, rings=10),
          blob("fin", (0.018, 0.010, 0.040), (0.068, y, middle + 0.014), gold, rot=(0, 0.75, 0), taper=0.0, around=10, rings=6),
          blob("fin", (0.018, 0.010, 0.040), (0.068, y, middle - 0.014), gold, rot=(0, -0.75, 0), taper=0.0, around=10, rings=6),
          blob("fish_eye", (0.0075, 0.006, 0.0075), (-0.046, y - 0.012, middle + 0.008), material("ink", "#5a3a10", 0.5), around=8, rings=5))


def hero(p):
    drape = cape(p, "#d3302f", "#96202a", 0.520, 0.330, 0.620, 0.760)
    gold, deep = material("gold", "#f0b62f", 0.3), material("gold_dark", "#c98a1c", 0.35)
    at = drape(0, 0.55, -0.008)
    d = unit((0, -1, 0.05))
    p.add("Body", button("brooch", at, d, 0.066, 0.046, gold, 24), tube("ring", [at + d * 0.043 + (0.046 * math.cos(t), 0, 0.046 * math.sin(t)) for t in np.linspace(0, TAU, 20, endpoint=False)],
                                                                       0.006, deep, 6, 1, closed=True, up=(0, 1, 0)))
    mask(p)
    hero_belt(p)


CREAM = dict(belly="#f8ecd6", under="#e6d6ca", paint_head=paint_face)
SPECIES = {
    "firefighter": dict(CREAM, body=(0.475, 0.49, 0.15), full=0.72, head=0.425, head_z=1.19, top=1.82, back="#363b47", eye=0.074, foot=1.08, wing=0.64, wing_wide=0.150,
                        dress=firefighter),
    "ninja": dict(CREAM, masked=True, body=(0.370, 0.43, 0.14), head=0.365, head_z=1.055, top=1.43, back="#3b4456", eye=0.063, beak=(0.112, 0.155, 0.068), foot=0.95, wing=0.58,
                  wing_wide=0.125, tail_long=0.17, dress=ninja),
    "wizard": dict(CREAM, body=(0.515, 0.56, 0.26), head=0.390, head_z=1.33, top=2.03, back="#474b60", eye=0.070, wing=0.62, dress=wizard),
    "hero": dict(CREAM, body=(0.480, 0.54, -0.12), full=0.60, head=0.365, head_z=1.335, back="#3f455b", eye=0.064, eye_at=(0.50, 0.560), beak=(0.118, 0.160, 0.072), beak_at=0.450,
                 wing=0.72, wing_wide=0.150, wing_out=0.72, neck=0.95, foot=1.05, dress=hero),
}
