"""Snowball battle, things of fijap (sock, washhatch), banana (banana_b, banana_bunch, banana_peel) and catfish (kitten_fish, giant_catfish).
Like battle_props.py: they look to -Y. tools/blender/build.sh "battle_silly.py [name ...]" """
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
from battle_props import TAU, ball, dye, look, made, mix, on_ball, own, ring, rope, sheet, smooth, turned  # noqa: E402

PI = math.pi
RED, YELLOW, BLUE, FOAM = "#ea4f58", "#ffce45", "#4b9fd6", "#f6fcff"
SKIN, SKIN_DARK, PULP, CUT = "#ffd23a", "#e29b1c", "#fff1c4", "#5a3a20"
FUR, TABBY, MILK, FIN, RIB, PINK = "#ffb052", "#e07628", "#fff3dc", "#ffd873", "#f0a03c", "#ffa3b6"
SNOWCAT, SHADE, INK = "#ffffff", "#b9d6f0", "#3f6f9c"


def along(line, t):
    """A place on a line of points, smooth; and its way."""
    p = [np.array(q, float) for q in line]
    f = min(max(t, 0.0), 1.0) * (len(p) - 1)
    k = min(int(f), len(p) - 2)
    f -= k
    a, b, c, d = p[max(k - 1, 0)], p[k], p[k + 1], p[min(k + 2, len(p) - 1)]
    at = 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)
    way = 0.5 * ((c - a) + 2 * (2 * a - 5 * b + 4 * c - d) * f + 3 * (3 * b - a - 3 * c + d) * f * f)
    return at, way / max(1e-6, np.linalg.norm(way))


# --- fijap ---

def sock():
    """A wet striped sock, 0.62 m high, seen from -Y, with foam on its toes and drops hanging from it; its middle at the origin."""
    line = [(0.115, 0, 0.30), (0.105, 0, 0.18), (0.095, 0, 0.06), (0.075, 0, -0.07), (0.0, 0, -0.165), (-0.11, 0, -0.20), (-0.20, 0, -0.215)]

    def point(u, v):
        at, way = along(line, v)
        side = np.array((way[2], 0, -way[0]))
        r = 0.098 + 0.022 * math.exp(-((v - 0.58) / 0.14) ** 2)
        r *= math.sqrt(max(0.0, 1 - (max(0.0, v - 0.80) / 0.205) ** 2)) + 0.02
        return at + side * math.cos(TAU * u) * r + np.array((0, 1, 0)) * math.sin(TAU * u) * r * 0.62

    leg = sheet("sock", point, 12, 20, look(YELLOW), closed=True, caps=True)
    for color in (RED, BLUE):
        leg.data.materials.append(look(color))
    for f in leg.data.polygons:  # stripes of two rings each; the toes and the heel are blue
        k, c = f.index // 12, f.center
        f.material_index = 2 if k >= 18 or (c.x > 0.050 and -0.20 < c.z < -0.075) else (0, 2, 0, 1)[k // 2 % 4]
    parts = [dye(leg, lambda p, n, c: mix(mix(c, "#7a3a5a", 0.20 * (0.5 - 0.5 * n.z)), "#ffffff", 0.16 * max(0.0, n.z)))]
    parts.append(ball((0.110, 0, 0.305), (0.112, 0.074, 0.045), RED, around=12, rings=5, rot=(0, 0.08, 0)))
    parts.append(ball((0.112, 0, 0.338), (0.082, 0.050, 0.018), "#9d2f3f", around=10, rings=3, rot=(0, 0.08, 0)))
    for x, y, z, r in ((-0.10, -0.03, -0.115, 0.062), (-0.165, -0.02, -0.125, 0.048), (-0.045, -0.04, -0.105, 0.046), (-0.12, -0.05, -0.075, 0.040), (0.06, -0.06, 0.225, 0.030)):
        parts.append(dye(ball((x, y, z), r, FOAM, "shine", around=7, rings=5), lambda p, n, c: mix(c, "#a8d8f2", 0.55 * max(0.0, 0.3 - n.z))))
    for x, z, r in ((-0.13, -0.335, 0.024), (0.06, -0.275, 0.028), (-0.02, -0.305, 0.019)):
        parts.append(turned([(0.0, -r), (r, 0.0), (r * 0.5, r * 1.6), (0.0, r * 2.9)], (x, 0, z), "#7ccdf5", "shine", around=6))
    made("Sock", parts)


def washhatch():
    """The round door of a washing machine lying on the snow, one metre in radius: Ring, Water (turns round Z), Foam (turns), Door (hinged on the left, at -X)."""
    steel, dark, light = "#aebccb", "#6f8296", "#e9f1f8"

    def metal(p, n, c):
        return mix(mix(c, dark, 0.5 * max(0.0, -n.z) + 0.25 * max(0.0, n.y)), light, 0.65 * smooth(0.55, 1.0, n.z) * (0.6 + 0.4 * math.sin(3 * math.atan2(p.y, p.x) + 0.8)))
    rim = [dye(turned([(0.80, 0.02), (0.83, 0.10), (0.87, 0.135), (0.94, 0.140), (0.995, 0.105), (1.0, 0.0)], (0, 0, 0), steel, "shine", around=40), metal)]
    rim.append(dye(ring((0, 0, 0.105), 0.835, 0.022, "#4d6076", count=36, around=6), lambda p, n, c: c))
    for k in range(8):
        a = TAU * (k + 0.5) / 8
        rim.append(ball((0.915 * math.cos(a), 0.915 * math.sin(a), 0.140), (0.026, 0.026, 0.014), dark, "shine", around=8, rings=4))
    rim.append(ball((0.985, 0, 0.09), (0.05, 0.10, 0.07), dark, "shine", around=10, rings=6))
    made("Ring", rim)

    # a whirl: light arms wind into the dark middle
    def whirl(u, v):
        a, r = TAU * u, 0.03 + 0.82 * v
        return r * math.cos(a), r * math.sin(a), 0.075 - 0.055 * (1 - v) ** 2

    def water(p, n, c):
        r = math.hypot(p.x, p.y)
        arm = 0.5 + 0.5 * math.sin(3 * math.atan2(p.y, p.x) + 9.0 * r)
        c = mix("#1f4f8c", "#4fa9e8", smooth(0.05, 0.75, r))
        return mix(c, "#eefaff", smooth(0.62, 0.95, arm) * (0.35 + 0.65 * r))
    made("Water", [dye(sheet("water", whirl, 48, 12, look(BLUE, "glow"), closed=True), water)])

    lather = []
    for arm in range(3):
        for k in range(8):
            r = 0.24 + 0.064 * k
            a = TAU * arm / 3 - 9.0 / 3 * r + PI / 6
            size = 0.050 + 0.0085 * k + 0.012 * ((k * 5 + arm) % 3)
            lather.append(dye(ball((r * math.cos(a), r * math.sin(a), 0.085 + 0.02 * (k % 2)), (size, size, size * 0.8), FOAM, around=8, rings=5), lambda p, n, c: mix(c, "#a9d6f0", 0.5 * max(0.0, 0.35 - n.z))))
    made("Foam", lather)

    door = [dye(ring((0, 0, 0), 0.80, 0.075, steel, "shine", count=32, around=8), metal), ball((0.86, 0, 0.0), (0.07, 0.13, 0.05), dark, "shine", around=10, rings=6)]
    door.append(ball((-0.86, 0, 0), (0.09, 0.17, 0.05), dark, "shine", around=10, rings=6))
    body = made("Door", door)
    glass = dye(ball((0, 0, 0.0), (0.76, 0.76, 0.24), "#bfe6f8", "shine", around=24, rings=10), lambda p, n, c: mix(c, "#ffffff", 0.75 * smooth(0.10, 0.02, abs(p.x + 0.5 * p.y - 0.25)) + 0.4 * smooth(0.6, 0.76, math.hypot(p.x, p.y))))
    pane = own(made("Glass", [glass], (0, 0, 0), body), "bubble")
    mat = pane.data.materials[0]
    mat.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.45
    mat.blend_method = "BLEND"
    # hinged at the left of the ring: at the origin it would lie shut on the ring
    for o in (body,):
        o.data.transform(__import__("mathutils").Matrix.Translation((0.90, 0, 0)))
        pane.data.transform(__import__("mathutils").Matrix.Translation((0.90, 0, 0)))
        o.location = (-0.90, 0, 0.14)


# --- banana ---

def one_banana(move, long=1.0, around=10, steps=16):
    """A ripe banana bent in the plane X-Y, 0.62 m from end to end, five soft edges; move(point) puts it somewhere."""
    line = [(-0.300, 0.105, 0), (-0.235, 0.020, 0), (-0.110, -0.052, 0), (0.040, -0.062, 0), (0.170, 0.000, 0), (0.250, 0.110, 0), (0.285, 0.215, 0)]
    sizes = np.array([(0.0, 0.020), (0.04, 0.034), (0.16, 0.068), (0.36, 0.090), (0.58, 0.089), (0.74, 0.064), (0.83, 0.034), (0.93, 0.026), (1.0, 0.031)])

    def point(u, v):
        at, way = along(line, v)
        side = np.array((-way[1], way[0], 0))
        r = float(np.interp(v, sizes[:, 0], sizes[:, 1])) * (1 + 0.055 * math.cos(5 * TAU * u))
        return move((at + side * math.cos(TAU * u) * r + np.array((0, 0, 1)) * math.sin(TAU * u) * r) * long)

    def ripe(k):
        v = k / (around * steps)
        return v
    o = sheet("banana", point, around, steps, look(SKIN), closed=True, caps=True)
    # the colour goes by the ring of points, so it follows every bend
    rings = [i // around / steps for i in range(len(o.data.vertices))]
    edge = [math.cos(5 * TAU * (i % around) / around) for i in range(len(o.data.vertices))]
    places = {tuple(round(c, 5) for c in v.co): (rings[v.index], edge[v.index]) for v in o.data.vertices}

    def shade(p, n, c):
        v, e = places.get(tuple(round(q, 5) for q in p), (0.5, 0.0))
        c = mix(mix(c, SKIN_DARK, 0.30 * max(0.0, -n.z) + 0.16 * max(0.0, e)), "#fff08a", 0.30 * max(0.0, n.z))
        c = mix(c, "#a9c43c", 0.85 * smooth(0.74, 0.88, v))
        return mix(c, CUT, max(smooth(0.955, 0.985, v), smooth(0.05, 0.02, v)))
    return dye(o, shade)


def banana_b():
    """A flying banana, flat in X-Y: it spins like a boomerang. 0.6 m long, its middle at the origin."""
    made("Banana", [one_banana(lambda p: p + np.array((0.0, -0.01, 0)))])


def banana_bunch():
    """Two bananas from one stem, standing in the plane X-Z, 0.7 m high."""
    parts = []
    for s, lean in ((-1, 0.10), (1, -0.42)):
        ca, sa = math.cos(lean - 1.15), math.sin(lean - 1.15)

        def move(p, s=s, ca=ca, sa=sa):
            x, z = p[0] - 0.285, p[1] - 0.215
            return np.array((-(x * ca - z * sa) * 0.95 - 0.02, 0.045 * s - 0.10 * s * x + p[2], -(x * sa + z * ca) * -0.95 + 0.30))
        parts.append(one_banana(move, 1.0, 9, 13))
    parts.append(rope([(-0.02, 0, 0.27), (-0.02, 0, 0.36)], [0.055, 0.040], CUT, around=8, steps=1))
    made("Bunch", parts)


def banana_peel():
    """An empty peel lying on the snow, 0.9 m wide: four strips and the stem on top."""
    parts = []
    for i in range(4):
        a = TAU * i / 4 + 0.45
        way, across = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))

        def strip(u, v, way=way, across=across, i=i):
            c, s = math.cos(TAU * u), math.sin(TAU * u)
            wide = 0.115 * math.sin(PI * (0.16 + 0.82 * v)) ** 0.8
            high = 0.21 * (1 - v) ** 1.7 + 0.035 * math.sin(PI * v) + 0.16 * max(0.0, v - 0.7) * (1 if i % 2 else 0.4)
            return way * (0.02 + 0.47 * v) + across * (c * wide + 0.07 * math.sin(i * 2.1 + 0.6) * v * v) + np.array((0, 0, high + 0.012 - 0.30 * wide * c * c * 0.4 + s * 0.012))
        parts.append(dye(sheet("strip", strip, 8, 7, look(SKIN), closed=True, caps=True),
                         lambda p, n, c: mix(mix(mix(c, SKIN_DARK, 0.25 * smooth(0.25, 0.48, math.hypot(p.x, p.y))), PULP, smooth(-0.1, -0.5, n.z)), "#fff08a", 0.25 * max(0.0, n.z))))
    parts.append(dye(rope([(0, 0, 0.17), (0, 0, 0.27), (0.02, 0, 0.35)], [0.075, 0.042, 0.034], SKIN, around=9, steps=2), lambda p, n, c: mix(mix(c, "#a9c43c", 0.8 * smooth(0.22, 0.31, p.z)), CUT, smooth(0.335, 0.350, p.z))))
    made("Peel", parts)


# --- catfish ---

def fish_skin(rows, color, shade, around, steps, tall=1.0):
    """A fat fish along Y, its nose at -Y: rows = (y, half width, middle height)."""
    rows = np.array(rows)

    def point(u, v):
        y = rows[0, 0] + (rows[-1, 0] - rows[0, 0]) * (0.5 - 0.5 * math.cos(PI * v))
        r, z = np.interp(y, rows[:, 0], rows[:, 1]) + 0.002, np.interp(y, rows[:, 0], rows[:, 2])
        return math.cos(TAU * u) * r, y, z + math.sin(TAU * u) * r * tall
    return dye(sheet("skin", point, around, steps, look(color), closed=True, caps=True), shade)


def fan(edge, root, thick, color, rib):
    """A fin between its root and its edge, thick in the middle; stripes of another colour along it."""
    n = len(edge) - 1

    def at(line, u):
        return along(line, u)[0]
    a, b, m = np.array(root[0], float), np.array(root[-1], float), np.array(edge[len(edge) // 2], float)
    normal = np.cross(b - a, m - a)
    normal = normal / np.linalg.norm(normal)
    out = []
    count = n * 2
    for s in (-1, 1):
        def point(u, v, s=s):
            k = u if s > 0 else 1 - u
            swell = math.sin(PI * min(1.0, max(0.0, k))) ** 0.5 * (1 - v) + 0.02
            return at(root, k) * (1 - v) + at(edge, k) * v + normal * s * thick * swell
        o = sheet("fin", point, count, 4, look(color))
        ribs = {tuple(round(c, 5) for c in v.co): (v.index % (count + 1)) % 2 for v in o.data.vertices}
        out.append(dye(o, lambda p, n_, c, ribs=ribs: mix(c, rib, 0.75 * ribs.get(tuple(round(q, 5) for q in p), 0))))
    return out


def cat_ears(places, tall, wide, fur, inner, y, deep=0.42):
    parts = []
    for s in (-1, 1):
        x, z = places
        for k, color, front in ((1.0, fur, 0.0), (0.64, inner, -wide * 0.30)):
            foot = np.array((s * x, y + front, z))
            tip = foot + np.array((s * tall * 0.30, 0.02, tall * (1.0 if k == 1.0 else 0.72)))

            def cone(u, v, foot=foot, tip=tip, k=k):
                r = wide * k * (1 - v) ** 0.75
                return foot * (1 - v) + tip * v + np.array((math.cos(TAU * u) * r, math.sin(TAU * u) * r * deep, 0))
            parts.append(sheet("ear", cone, 9, 4, look(color), closed=True))
    return parts


def happy_face(parts, skin, x, y, z, size, ink):
    """Two closed laughing eyes, bows in front of the face; skin(x, z) -> y of the surface."""
    for s in (-1, 1):
        line = []
        for k in range(5):
            a = PI * k / 4
            px, pz = s * x + math.cos(a) * size, z + math.sin(a) * size * 0.62
            line.append((px, skin(px, pz) - size * 0.14, pz))
        parts.append(rope(line, [size * 0.13] + [size * 0.21] * 3 + [size * 0.13], ink, around=4, steps=1, up=(0, 1, 0)))


def surface(rows, tall):
    """y of the front of a fish_skin at (x, z)."""
    rows = np.array(rows)

    def y_of(x, z):
        for y in np.linspace(rows[0, 0], rows[len(rows) // 2, 0], 80):
            r, m = np.interp(y, rows[:, 0], rows[:, 1]), np.interp(y, rows[:, 0], rows[:, 2])
            if (x / max(r, 1e-6)) ** 2 + ((z - m) / max(r * tall, 1e-6)) ** 2 <= 1:
                return float(y)
        return 0.0
    return y_of


KITTEN = [(-0.285, 0.0, 0.055), (-0.278, 0.055, 0.055), (-0.255, 0.100, 0.055), (-0.205, 0.140, 0.052), (-0.135, 0.153, 0.045), (-0.065, 0.135, 0.020), (0.00, 0.122, 0.000), (0.08, 0.108, -0.005),
          (0.16, 0.075, 0.002), (0.23, 0.040, 0.020), (0.265, 0.024, 0.030), (0.27, 0.0, 0.030)]


def kitten_fish():
    """A kitten of snow with the tail of a fish, 0.65 m long, leaping with its paws ahead; its middle at the origin."""
    def snow(p, n, c):
        scale = smooth(0.4, 0.9, math.sin(p.y * 62) * math.sin(math.atan2(p.z, p.x) * 9 + 3.1 * math.floor(p.y * 62 / PI))) * smooth(0.0, 0.05, p.y) * smooth(-0.3, 0.2, n.z)
        bands = max(smooth(0.030, 0.012, abs(p.y - y)) for y in (-0.02, 0.07, 0.16)) * smooth(-0.35, 0.0, n.z)  # tabby, but of snow
        return mix(mix(c, SHADE, 0.70 * max(0.0, 0.25 - n.z) + 0.3 * scale), "#86b4e4", 0.75 * bands)
    parts = [fish_skin(KITTEN, "#f4faff", snow, 12, 13, 0.95)]
    parts += cat_ears((0.076, 0.112), 0.158, 0.064, "#dcebfb", "#7fb0e2", -0.150)
    y_of = surface(KITTEN, 0.95)
    happy_face(parts, y_of, 0.067, 0, 0.070, 0.026, INK)
    parts.append(ball((0, y_of(0, 0.040) - 0.004, 0.040), (0.016, 0.011, 0.011), "#5b83ad", "shine", around=7, rings=4))
    parts.append(ball((0, y_of(0, 0.006) + 0.006, 0.006), (0.024, 0.016, 0.020), "#c86a86", around=7, rings=4))
    for s in (-1, 1):
        parts.append(rope([(0, y_of(0, 0.028) - 0.004, 0.028), (s * 0.022, y_of(0.022, 0.018) - 0.004, 0.018), (s * 0.044, y_of(0.044, 0.028) - 0.003, 0.028)], [0.005, 0.006, 0.003], INK, around=4, steps=1, up=(0, 1, 0)))
        for k in range(2):
            z = 0.040 - 0.026 * k
            parts.append(rope([(s * 0.095, y_of(0.095, z) + 0.004, z), (s * 0.195, y_of(0.095, z) + 0.015, z + 0.020 - 0.032 * k)], [0.0050, 0.0025], INK, around=4, steps=1, up=(0, 1, 0)))
        # the front paws reach ahead, the back ones trail behind
        parts.append(rope([(s * 0.075, -0.090, -0.060), (s * 0.115, -0.180, -0.095), (s * 0.120, -0.245, -0.100)], [0.044, 0.042, 0.047], "#cfe3f8", around=6, steps=1))
        parts.append(rope([(s * 0.070, 0.050, -0.070), (s * 0.115, 0.095, -0.100), (s * 0.125, 0.140, -0.100)], [0.040, 0.038, 0.040], "#cfe3f8", around=6, steps=1))
    parts += fan([(-0.130, 0.330, 0.115), (-0.105, 0.375, 0.110), (-0.045, 0.345, 0.070), (0, 0.315, 0.050), (0.045, 0.345, 0.070), (0.105, 0.375, 0.110), (0.130, 0.330, 0.115)],
                 [(-0.020, 0.245, 0.030), (-0.013, 0.25, 0.030), (-0.006, 0.25, 0.030), (0, 0.25, 0.030), (0.006, 0.25, 0.030), (0.013, 0.25, 0.030), (0.020, 0.245, 0.030)], 0.020, "#a9cdf3", "#6fa3dc")
    parts += fan([(0, -0.020, 0.185), (0, 0.040, 0.205), (0, 0.105, 0.170)], [(0, -0.015, 0.110), (0, 0.040, 0.100), (0, 0.090, 0.085)], 0.018, "#a9cdf3", "#6fa3dc")
    made("Kitten", parts)


GIANT = [(-1.20, 0.0, 0.10), (-1.17, 0.24, 0.10), (-1.08, 0.45, 0.11), (-0.92, 0.62, 0.12), (-0.68, 0.715, 0.13), (-0.42, 0.70, 0.12), (-0.18, 0.655, 0.08), (0.10, 0.60, 0.04), (0.42, 0.50, 0.03), (0.72, 0.35, 0.05),
         (0.95, 0.20, 0.09), (1.06, 0.12, 0.11), (1.08, 0.0, 0.11)]


def giant_catfish():
    """Half a ginger cat, half a fat fish, laughing, 3 m long: it swims through the snow. Nodes: Body, Tail (turns round Z at its root), FinL, FinR."""
    def coat(p, n, c):
        side = math.atan2(abs(p.x), p.z - 0.08)  # 0 on the back, PI under the belly
        c = mix(c, "#ffc985", 0.45 * max(0.0, n.z))
        if p.y > -0.25:  # stripes round the back, pointed at their ends
            for at, low, wide in ((-0.04, 1.95, 0.105), (0.24, 2.0, 0.100), (0.51, 1.9, 0.090), (0.76, 1.8, 0.070)):
                w = wide * max(0.0, 1 - (side / low) ** 2.2)
                c = mix(c, TABBY, 0.92 * smooth(w, w - 0.045, abs(p.y - at - 0.05 * math.cos(2 * side))) if w > 0 else 0.0)
        else:
            for x0 in (0.0, 0.20):  # on the forehead
                c = mix(c, TABBY, 0.92 * smooth(0.090, 0.04, abs(abs(p.x) - x0)) * smooth(0.52, 0.62, p.z))
            for z0 in (0.20, -0.06):  # on the cheeks
                c = mix(c, TABBY, 0.92 * smooth(0.085, 0.045, abs(p.z - z0)) * smooth(0.55, 0.63, abs(p.x)) * smooth(-0.98, -0.88, p.y))
        belly = smooth(1.75, 1.95, side + 0.25 * smooth(-0.6, -1.1, p.y) + (0.35 if p.y < -0.9 and p.z < 0.10 else 0.0))
        return mix(mix(c, MILK, belly), "#8a3d22", 0.14 * max(0.0, -n.z))
    parts = [fish_skin(GIANT, FUR, coat, 28, 34, 0.96)]
    parts += cat_ears((0.33, 0.50), 0.62, 0.260, FUR, PINK, -0.70, 0.70)
    y_of = surface(GIANT, 0.96)
    happy_face(parts, y_of, 0.27, 0, 0.24, 0.115, "#6b2f1c")
    for s in (-1, 1):
        parts.append(ball((0.125 * s, y_of(0.12, 0.0) + 0.02, 0.005), (0.165, 0.110, 0.110), MILK, around=12, rings=7))
        parts.append(ball((0.42 * s, y_of(0.42, 0.07) + 0.02, 0.07), (0.085, 0.040, 0.055), "#ff9a7d", around=10, rings=5, rot=(0, 0, 0.6 * s)))
        for k in range(3):
            z = 0.05 - 0.065 * k
            parts.append(rope([(s * 0.22, -1.20, z), (s * 0.52, -1.17, z + 0.10 - 0.075 * k), (s * 0.80, -1.02, z + 0.12 - 0.13 * k)], [0.020, 0.017, 0.007], "#ffffff", around=4, steps=2, up=(0, 1, 0)))
    parts.append(ball((0, y_of(0, 0.08) - 0.085, 0.095), (0.080, 0.052, 0.052), PINK, "shine", around=12, rings=6))
    # a wide open mouth
    parts.append(ball((0, y_of(0, -0.13) + 0.035, -0.150), (0.180, 0.105, 0.140), "#7d2430", around=14, rings=8))
    parts.append(ball((0, y_of(0, -0.13) - 0.015, -0.215), (0.110, 0.080, 0.062), "#f0707a", around=12, rings=6))
    parts.append(rope([(math.sin(a) * 0.190, y_of(0, -0.15) + 0.015 + 0.07 * abs(math.sin(a)) ** 2, -0.140 - math.cos(a) * 0.150) for a in np.linspace(-1.45, 1.45, 9)], [0.015] + [0.034] * 7 + [0.015], MILK, around=6, steps=1, up=(0, 1, 0)))
    # collar and bell
    around = [(math.cos(a) * 0.695, -0.30 - 0.10 * math.sin(a), 0.10 + math.sin(a) * 0.675) for a in np.arange(24) * TAU / 24]
    parts.append(rope(around, 0.050, "#d8323c", "shine", around=7, steps=1, closed=True, up=(0, 1, 0)))
    parts.append(ball((0, -0.32, -0.665), 0.135, "#ffc63a", "shine", around=12, rings=8))
    parts.append(ring((0, -0.32, -0.665), 0.138, 0.020, "#d08a1c", "shine", count=14, around=5))
    # the comb of a fish on its back
    parts += fan([(0, -0.36, 1.02), (0, -0.16, 1.20), (0, 0.08, 1.17), (0, 0.30, 1.00), (0, 0.46, 0.76)], [(0, -0.24, 0.70), (0, -0.10, 0.67), (0, 0.08, 0.63), (0, 0.24, 0.57), (0, 0.38, 0.50)], 0.055, FIN, RIB)
    body = made("Body", parts)
    root = [(0, 0.98, 0.20), (0, 1.0, 0.17), (0, 1.01, 0.14), (0, 1.02, 0.11), (0, 1.01, 0.08), (0, 1.0, 0.05), (0, 0.98, 0.02)]
    made("Tail", fan([(0, 1.38, 0.66), (0, 1.62, 0.70), (0, 1.60, 0.40), (0, 1.46, 0.13), (0, 1.58, -0.12), (0, 1.55, -0.36), (0, 1.32, -0.34)], root, 0.050, FIN, RIB), (0, 1.0, 0.11), body)
    for s, name in ((-1, "FinL"), (1, "FinR")):
        made(name, fan([(s * 0.98, -0.10, 0.02), (s * 1.12, 0.10, -0.10), (s * 1.04, 0.26, -0.26), (s * 0.80, 0.28, -0.36)], [(s * 0.58, -0.22, 0.00), (s * 0.60, -0.12, -0.08), (s * 0.58, -0.04, -0.16), (s * 0.52, 0.02, -0.24)], 0.045, FIN, RIB),
             (s * 0.58, -0.10, -0.1), body)


if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for piece in (sock, washhatch, banana_b, banana_bunch, banana_peel, kitten_fish, giant_catfish):
        if not names or piece.__name__ in names:
            shapes.reset()
            piece()
            shapes.export("battle/" + piece.__name__)
