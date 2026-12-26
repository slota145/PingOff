"""beanie, hawaii, pirate (docs/references/penguins_3.jpg)."""
import math

import numpy as np

from shapes import blob, egg_radius, material, painted, rgb, sheet, tube

TAU = 2 * math.pi


def unit(x):
    return np.array(x, float) / np.linalg.norm(x)


def power(x, k):
    return math.copysign(abs(x) ** k, x)


def reach(p, start, way):
    """The place where a ray from a point inside the head leaves the skin."""
    radius, half, pear, full, depth = p.head_shape
    near, far = 0.0, 3.0 * radius
    for _ in range(30):
        middle = (near + far) / 2
        x, y, z = start + way * middle
        inside = abs(z) < half and math.hypot(x, y / depth) < egg_radius(math.acos(-z / half), radius, pear, full)
        near, far = (middle, far) if inside else (near, middle)
    return start + way * near


class Hat:
    """Places round a hat that sits on the skin of the head, tipped to the back by an angle; height = the middle of its rim."""

    def __init__(self, p, height, tip):
        self.p, self.start = p, np.array((0.0, 0.0, height))
        self.up = np.array((0.0, math.sin(tip), math.cos(tip)))
        self.front = np.array((0.0, -math.cos(tip), math.sin(tip)))

    def at(self, a, e, out=0.0):
        """a = angle from the front (+ = its left), e = angle above the rim, out = metres above the skin."""
        way = (np.array((1.0, 0, 0)) * math.sin(a) + self.front * math.cos(a)) * math.cos(e) + self.up * math.sin(e)
        return reach(self.p, self.start, way) + way * out


def set_uv(obj, across, along):
    """The sheet's own u and v as texture coordinates."""
    layer = obj.data.uv_layers["UVMap"].data
    for loop in obj.data.loops:
        j, i = divmod(loop.vertex_index, across + 1)
        layer[loop.index].uv = (i / across, j / along)


# --- beanie ---

def knitting(a, v):
    """Braids of slanted stitches, a dark furrow between them."""
    ribs, rows = 16, 9
    x = (a / TAU * ribs) % 1.0 * 2 - 1  # -1..1 across a braid
    y = (v * rows + np.abs(x) * 0.75) % 1.0
    stitch = np.clip(np.sin(math.pi * y), 0, 1) ** 0.55 * np.clip((1 - np.abs(x)) * 3.2, 0, 1) ** 0.8
    stitch *= 0.72 + 0.28 * np.clip(np.abs(x) * 7, 0, 1)
    return np.array(rgb("#a8262b")) * (1 - stitch[..., None]) + np.array(rgb("#e2473f")) * stitch[..., None]


def beanie(p):
    hat = Hat(p, 0.085, 0.37)
    ribs = 16

    def crown(u, v):
        a = (u - 0.5) * TAU
        e = 0.12 + (math.pi / 2 - 0.12) * v
        rib = abs(math.sin(math.pi * u * ribs)) ** 0.7
        return hat.at(a, e, 0.030 + 0.088 * math.sin(e) ** 2.6 + 0.014 * rib * math.cos(e) ** 0.6)
    wool = sheet("wool", crown, ribs * 6, 14, painted("hat", knitting))
    set_uv(wool, ribs * 6, 14)
    folds = 24

    def cuff(u, v):  # a thick roll with narrow furrows
        a = (math.floor(v * folds + 1e-6) + (0.0, 0.16, 0.5, 0.84)[round(v * folds * 4) % 4]) / folds * TAU + math.pi
        deep = 0.012 if round(v * folds * 4) % 4 == 0 else 0.0
        s = TAU * u
        return hat.at(a, 0.185 + 0.225 * power(math.sin(s), 0.7), 0.050 - deep + (0.036 - deep * 0.6) * power(math.cos(s), 0.7))
    p.add("Head", wool, sheet("cuff", cuff, 10, folds * 4, material("cuff", "#e8e0d3", 0.95), closed=True))
    white = material("pompom", "#fbf8f2", 1.0)
    middle = np.array((0, 0.025, 0.110))
    fluff = [blob("pompom", (0.132, 0.132, 0.128), middle, white)]
    count = 64
    for i in range(count):
        z = 1 - 2 * (i + 0.5) / count
        a = i * 2.39996
        way = np.array((math.cos(a) * math.sqrt(1 - z * z), math.sin(a) * math.sqrt(1 - z * z), z))
        size = 0.037 + 0.006 * math.sin(i * 1.7)
        fluff.append(blob("fluff", (size, size, size), middle + way * (0.111 + 0.005 * math.sin(i * 2.9)), white, around=8, rings=5))
    p.sway("Pompom", "Head", hat.at(0, math.pi / 2, 0.095), fluff)


# --- hawaii ---

def flower(at, normal, size, petal, throat, spin=0.0, fine=False):
    """Five round petals with a crease, a warm throat and a yellow button. Closed at the back."""
    n = unit(normal)
    x = unit(np.cross((0.0, 0.0, 1.0), n))
    y = np.cross(n, x)
    steps = 8 if fine else 6
    rows = (0.0, 0.30, 0.68, 1.0, 0.0)

    def point(u, v):
        k = round(v * 4)
        a = TAU * u
        q = abs(math.cos(2.5 * a))  # 1 in the middle of a petal, 0 between petals
        far = size * rows[k] * (0.42 + 0.58 * q ** 0.36 if rows[k] > 0.3 else 1.0)
        lift = (0.05, 0.10, 0.27, 0.20, -0.06)[k] * size - (0.05 * size * q ** 6 if k == 2 else 0) - (0.10 * size * (1 - q) if k in (2, 3) else 0)
        b = a + spin
        return np.array(at) + (x * math.sin(b) + y * math.cos(b)) * far + n * lift
    obj = sheet("flower", point, 5 * steps, 4, petal, closed=True)
    obj.data.materials.append(throat)
    for f in obj.data.polygons:
        if f.index < 5 * steps:
            f.material_index = 1
    button = blob("button", (size * 0.13,) * 3, np.array(at) + n * size * 0.09, material("button", "#ffd84a"), around=6, rings=4)
    return [obj, button]


def garland(p):
    def ring(a, out=0.0):
        k = min(1.0, abs(a) / 1.55)
        k = k * k * (3 - 2 * k)
        return p.at("Body", a, 0.550 + 0.190 * k - 0.030 * max(0.0, abs(a) - 1.7), out + 0.045 * k)
    p.add("Body", tube("string", [ring(a, 0.014) for a in np.linspace(-math.pi, math.pi, 28, endpoint=False)], 0.013,
                       material("string", "#5f9a52"), around=5, steps=1, closed=True))
    colors = {"pink": ("#f0659a", "#c22f6c"), "yellow": ("#ffcf45", "#ee8426"), "orange": ("#fb9a3c", "#de5a24")}
    order = ("pink", "yellow", "pink", "yellow", "orange", "pink", "yellow", "orange", "pink")
    turn = np.linspace(0, math.pi, 200)
    path = np.array([ring(a) for a in turn])
    length = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    for side in (1, -1):
        for i in range(len(order)):
            if side < 0 and i in (0, len(order) - 1):
                continue
            a = float(np.interp(length[-1] * i / (len(order) - 1), length, turn)) * side
            v = 0.60 + 0.16 * min(1.0, abs(a) / 1.55)
            petal, throat = colors[order[i]]
            p.add("Body", *flower(ring(a, 0.024 + 0.012 * (i % 2)), p.normal("Body", a, v), 0.116, material(order[i], petal, 0.6),
                                  material(order[i] + "_throat", throat, 0.6), spin=i * 0.9 * side))


def sunglasses(p):
    pink = material("frame", "#e6487f", 0.3)
    glass = material("glass", "#33253a", 0.06)
    foot = p.at("Head", 0.0, 0.700, 0.012)  # the bridge rests on the forehead, the glasses lean back
    lean = 0.62
    up = np.array((0, math.sin(lean), math.cos(lean)))
    out = np.array((0, -math.cos(lean), math.sin(lean)))

    def place(x, h, o=0.0):
        return foot + np.array((x, 0.55 * x * x, 0)) + up * h + out * o
    for side in (-1, 1):
        def edge(t, k=1.0):  # a rounded lens, wider at the top and at the outer side
            c, s = math.cos(t), math.sin(t)
            h = power(s, 0.75) * 0.092 * k
            return side * (0.163 + power(c, 0.75) * (0.120 + 0.16 * h) * k), 0.096 + h + 0.10 * power(c, 0.75) * h
        p.add("Head", tube("frame", [place(*edge(t)) for t in np.linspace(0, TAU, 24, endpoint=False)], 0.0185, pink, around=8, steps=1, closed=True),
              sheet("lens", lambda u, v: place(*edge(TAU * u, v), 0.012 * (1 - v * v)), 20, 3, glass, closed=True, both=True))
        hinge = place(side * 0.300, 0.145)
        p.add("Head", blob("hinge", (0.026, 0.022, 0.026), hinge, pink))
        path = [hinge]
        for k, a, v in ((0.35, 1.15, 0.72), (0.8, 1.50, 0.60), (1.0, 1.75, 0.50)):
            skin = p.at("Head", a * side, v, 0.020)
            path.append(np.array((side * max(abs(skin[0]), 0.325 + 0.045 * k), skin[1], skin[2])))
        p.add("Head", tube("temple", path, [0.017, 0.016, 0.016, 0.013], pink, around=7, steps=5))
    p.add("Head", tube("bridge", [place(x, h) for x, h in ((-0.052, 0.112), (-0.02, 0.128), (0.02, 0.128), (0.052, 0.112))], 0.017, pink, around=8, steps=3))
    for x in (-0.20, 0.125):  # a glint on the dark glass
        p.add("Head", tube("glint", [place(x, 0.062, 0.013), place(x + 0.052, 0.138, 0.013)], 0.008, material("glint", "#8d7c98", 0.2), around=5, steps=3, wide=1.0))


def hawaii(p):
    garland(p)
    sunglasses(p)
    a, v = 1.50, 0.600
    p.add("Head", *flower(p.at("Head", a, v, 0.050), p.normal("Head", a, v) + np.array((0, -0.55, 0.05)), 0.155,
                          material("yellow", "#ffcf45", 0.6), material("bloom", "#ee7a26", 0.6), spin=0.2, fine=True))


# --- pirate ---

def tricorn(p):
    hat = Hat(p, 0.150, 0.235)
    red = material("felt", "#8c2438", 0.85)
    gold = material("gold", "#e9b23c", 0.35)
    # round the hat: how far the brim goes out, and the height of its edge above the rim in front
    angles = (0.0, 0.10, 0.165, 0.200, 0.215, 0.33, 0.55, 0.80, 1.15, 1.50, 1.90, 2.40, math.pi)
    height = (0.215, 0.225, 0.265, 0.345, 0.375, 0.380, 0.372, 0.318, 0.180, 0.070, 0.050, 0.095, 0.130)
    wide = (0.055, 0.055, 0.055, 0.055, 0.055, 0.060, 0.070, 0.095, 0.155, 0.215, 0.190, 0.140, 0.125)
    half = np.concatenate([np.linspace(0, 0.165, 6)[:-1], np.linspace(0.165, 0.24, 6)[:-1], np.linspace(0.24, 0.9, 11)[:-1], np.linspace(0.9, math.pi, 21)])
    turn = np.concatenate([-half[:0:-1], half[:-1]])
    count = len(turn)
    low = hat.at(0, 0)[2]

    def soft(a, table):  # the table, rounded a little
        w = 0.006 if a < 0.26 else 0.22 if a > 1.3 else 0.10
        return float(np.mean(np.interp(math.pi - np.abs(math.pi - np.abs(a + np.linspace(-w, w, 9))), angles, table)))

    def brim(u, v, out=0.0):
        a = turn[round(u * count) % count]
        base = hat.at(a, 0, -0.004)
        way = np.array((math.sin(a), -math.cos(a), 0))
        t = math.pi / 2 * v
        rise = low + soft(abs(a), height) - base[2]
        droop = 0.030 * min(1.0, abs(a) / 1.2) * math.sin(math.pi * min(1.0, v * 1.6))
        return base + way * (soft(abs(a), wide) * math.sin(t) + out) + np.array((0, 0, rise * (1 - math.cos(t)) - droop))
    p.add("Head", sheet("brim", brim, count, 10, red, closed=True, both=True),
          tube("trim", [brim(i / count, 1.0) for i in range(count)], 0.0185, gold, around=7, steps=1, closed=True),
          sheet("crown", lambda u, v: hat.at(TAU * u, math.pi / 2 * min(v, 0.995), 0.004 + 0.070 * math.sin(math.pi / 2 * v) ** 0.6), 32, 11, red, closed=True))
    front = [brim((count // 2) / count, v) for v in np.linspace(0, 1, 40)]
    skull(p, lambda z: float(np.interp(z, [q[2] for q in front], [q[1] for q in front])), low + 0.103)


def skull(p, face, z):
    bone = material("bone", "#f7efdf", 0.6)
    dark = material("socket", "#4a1a24", 0.8)

    def put(name, size, x, h, out, mat, **more):
        p.add("Head", blob(name, size, (x, face(z + h) - out + 0.6 * x * x, z + h), mat, **more))
    put("skull", (0.084, 0.026, 0.068), 0, 0.022, 0.002, bone, around=18, rings=10)
    put("jaw", (0.050, 0.022, 0.040), 0, -0.040, 0.002, bone)
    for side in (-1, 1):
        put("socket", (0.024, 0.012, 0.026), side * 0.035, 0.014, 0.020, dark, rot=(0, 0.25 * side, 0))
        put("gap", (0.0032, 0.010, 0.013), side * 0.015, -0.066, 0.015, dark, around=6, rings=4)
    put("nose", (0.008, 0.010, 0.010), 0, -0.021, 0.021, dark, around=8, rings=6)


def patch(p):
    black = material("patch", "#26221f", 0.6)
    a, v = -p.s["eye_at"][0], p.s["eye_at"][1]
    n = p.normal("Head", a, v)
    middle = p.at("Head", a, v, -0.004)
    x = np.array((math.cos(a), math.sin(a), 0))
    y = np.cross(x, n) * -1
    y = y if y[2] > 0 else -y
    slope = 0.42

    def shield(u, k):  # flat at the top, round at the bottom, turned along the strap
        t = TAU * u
        c, s = power(math.cos(t), 0.80), math.sin(t)
        up = 0.112 * power(s, 0.62) if s > 0 else 0.128 * s
        wide = 0.120 * c * (1.0 + 0.05 * s)
        turn = 0.16
        return (wide * math.cos(turn) - up * math.sin(turn)) * k, (wide * math.sin(turn) + up * math.cos(turn)) * k

    def dome(u, w):
        across, up = shield(u, math.sin(math.pi / 2 * min(1.0, w * 1.2)))
        q = middle + x * across + y * up
        if w > 0.99:  # the hem goes into the skin
            return reach(p, np.zeros(3), unit(q)) * 0.985
        skin = reach(p, np.zeros(3), unit(q))
        return skin + n * (0.018 + 0.046 * (1 - (min(1.0, w * 1.2) ** 3.5)))
    p.add("Head", sheet("patch", dome, 28, 6, black, closed=True))
    start = np.array((0, 0, middle[2] - slope * middle[0]))

    def strap(t):
        way = unit((math.sin(t), -math.cos(t), slope * math.sin(t)))
        return reach(p, start, way) + unit((way[0], way[1], 0)) * 0.006
    p.add("Head", tube("strap", [strap(t) for t in np.linspace(0, TAU, 48, endpoint=False)], 0.021, black, around=6, steps=1, closed=True, wide=0.6))


def belt(p):
    leather = material("leather", "#84492a", 0.65)
    seam = material("seam", "#5b2f1b", 0.7)
    gold = material("gold", "#e9b23c", 0.35)
    r, h = p.r, p.h

    def at(x, up, out):
        """x = metres along the belt from the buckle, up = metres from its middle."""
        a = x / r
        z = -0.125 + 0.045 * (1 - math.cos(a)) / 2 + up
        return p.at("Body", a, math.acos(-z / h) / math.pi, out)
    around = TAU * r

    def band(u, v):
        s = TAU * u
        return at(v * around, 0.078 * power(math.sin(s), 0.6), 0.012 + 0.018 * power(math.cos(s), 0.6))
    p.add("Body", sheet("belt", band, 10, 52, leather, closed=True))
    for up in (-0.063, 0.063):
        p.add("Body", tube("seam", [at(around * i / 40, up, 0.0300) for i in range(40)], 0.0045, seam, around=4, steps=1, closed=True))

    def tongue(u, v):  # the loose end of the belt, round at the tip
        s = TAU * u
        k = max(0.02, 1 - max(0.0, (v - 0.72) / 0.28) ** 2.4) ** 0.5
        return at(0.02 + 0.285 * v, 0.075 * k * power(math.sin(s), 0.6), 0.034 + 0.018 * power(math.cos(s), 0.6))
    p.add("Body", sheet("tongue", tongue, 12, 12, leather, closed=True, caps=True))

    def button(name, x, out, size, mat):
        a = x / r
        p.add("Body", blob(name, size, at(x, 0, out), mat, rot=(0, 0, a), around=8, rings=6))
    for x, out in ((0.195, 0.051), (-0.20, 0.031), (-0.30, 0.031)):
        button("hole", x, out, (0.011, 0.005, 0.011), seam)
    square = [at(0.128 * power(math.cos(t), 0.42), 0.112 * power(math.sin(t), 0.42), 0.046) for t in np.linspace(0, TAU, 24, endpoint=False)]
    p.add("Body", tube("buckle", square, 0.0205, gold, around=8, steps=1, closed=True))
    for side in (-1, 1):
        button("prong", side * 0.078, 0.052, (0.044, 0.016, 0.015), gold)


def pirate(p):
    tricorn(p)
    patch(p)
    belt(p)


SPECIES = {
    "beanie": dict(body=(0.43, 0.46, 0.18), head=0.405, head_z=1.10, top=1.82, back="#23788c", dress=beanie),
    "hawaii": dict(body=(0.42, 0.53, 0.18), head=0.375, head_z=1.27, top=1.66, back="#3f4453", dress=hawaii),
    "pirate": dict(body=(0.49, 0.47, 0.16), head=0.42, head_z=1.14, top=1.76, back="#404046", dress=pirate),
}
