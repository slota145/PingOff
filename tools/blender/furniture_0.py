"""The first furniture of the ice house (docs/references/igloo_house.jpg): assets/models/house/<id>.glb. How to: furniture_kit.py.
Run through tools/blender/build.sh, only some: "furniture_0.py bed sofa"."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from furniture_kit import *  # noqa: E402,F403

PATCH = ("#e4746a", "#f4c667", "#6fb7ad", "#6c9fd0", "#f09a5c", "#8cc1a4")


def arched(half, low, high, top, n=12):
    """The outline of a board with a round top: half = half its width, high at the sides, top in the middle."""
    return [(-half, low), (half, low)] + [(half * math.cos(a), high + (top - high) * math.sin(a)) for a in np.linspace(0, math.pi, n)]


def bed():
    w, y0, y1 = 0.74, -1.18, 1.18  # the middles of the posts
    parts = []
    for x in (-w, w):
        parts += post(x, y1, 1.10, 0.19, knob=0.125) + post(x, y0, 0.72, 0.19, knob=0.125)
        parts.append(board((x, 0, 0.36), (0.09, 2.3, 0.26)))
    for y, high, top in ((y1, 0.92, 1.28), (y0, 0.56, 0.76)):
        parts.append(wooden(slab(arched(w, 0.20, high, top), y - 0.055, y + 0.055, WOOD, bevel=0.03), "x"))
        parts.append(wooden(slab(arched(w - 0.17, 0.30, high - 0.10, top - 0.15), y - 0.078, y - 0.05, LIGHT, bevel=0.012), "x"))
        parts.append(wooden(rope([(x, y, z + 0.015) for x, z in arched(w - 0.03, 0.2, high, top)[2:]], 0.055, LIGHT, around=8, steps=1), "x"))
    parts.append(soft(box((0, 0, 0.50), (1.32, 2.24, 0.26), "#f6efe2", bevel=0.09, segments=3)))
    body = made("Body", parts)
    for x in (0,):
        made("Pillow", pillow((x, 0.80, 0.73), (1.16, 0.74, 0.40), "#f8ecd4", (0.34, 0, 0.0), button="#e6d2ae"), (x, 0.80, 0.62), body)

    def cover(high, wide=0.72, long=1.52):
        """high = how much the one inside lifts the quilt."""
        def point(u, v):
            a = 2 * u - 1
            y = -1.10 + long * v
            lump = high * math.exp(-(a / 0.74) ** 6) * min(1.0, 6.0 * v) ** 0.55 * (0.80 + 0.20 * math.sin(math.pi * min(1.0, 0.24 + 0.72 * v)))
            if abs(a) > 0.86:
                return math.copysign(wide + 0.015, a), y, 0.655 - (abs(a) - 0.86) / 0.14 * 0.24
            return a / 0.86 * wide, y, 0.66 + lump
        return point

    def trim(high, long=1.52):
        point = cover(high, long=long)
        o = sheet("trim", lambda u, v: (lambda p: (p[0], p[1] - 0.02, p[2] + 0.035 + 0.05 * math.sin(math.pi * v)))(point(u, 0.86 + 0.16 * v)), 20, 5, look("#fbf3e2"), both=True)
        return soft(o)
    made("Quilt", quilt(cover(0.03), 6, 6, PATCH, 2, both=False) + [trim(0.03)], (0, 0, 0.6), body)
    made("QuiltUp", quilt(cover(0.74, long=1.16), 6, 6, PATCH, 3, both=False) + [trim(0.74, 1.16)], (0, 0, 0.6), body)  # with somebody inside
    lie((0, 0.06, 0.46))
    stand((1.35, -0.1, 0), math.pi / 2)


def bedside():
    parts = [board((0, 0.02, 0.38), (0.70, 0.62, 0.52)), board((0, 0, 0.68), (0.84, 0.74, 0.08), LIGHT, 0.03)]
    parts.append(board((0, 0.02, 0.10), (0.74, 0.66, 0.08)))
    for x in (-0.28, 0.28):
        for y in (-0.24, 0.26):
            parts.append(leg((x, y), 0.10, 0.055))
    body = made("Body", parts)
    for name, z in (("Drawer", 0.51), ("DrawerLow", 0.27)):
        made(name, [board((0, -0.31, z), (0.56, 0.05, 0.19), LIGHT, 0.02), box((0, -0.12, z), (0.50, 0.34, 0.14), DEEP, bevel=0.01, segments=1), ball((0, -0.36, z), 0.035, BRASS, "shine", 10, 7)], (0, -0.3, z), body)
    made("Foot", [wooden(turned([(0.17, 0.0), (0.18, 0.03), (0.12, 0.055), (0.045, 0.07), (0.035, 0.24)], (0, 0.02, 0.72), WOOD), "x")], (0, 0.02, 0.72), body)
    made("Lamp", fish((0, 0.02, 1.17), 0.62, "#ffc64f", "#f08c30", "glow"), (0, 0.02, 0.95), body)
    stand((0, -0.95, 0), math.pi)


def sofa():
    c, dark = CORAL, "#d9604f"
    parts = [box((0, 0.10, 0.30), (2.16, 0.96, 0.30), c, bevel=0.09, segments=3)]
    for x in (-1.0, 1.0):
        parts.append(box((x, 0.02, 0.44), (0.30, 1.06, 0.60), c, bevel=0.13, segments=4))
        parts.append(place(turned([(0.10, 0.0), (0.175, 0.03), (0.19, 0.10), (0.19, 0.98), (0.175, 1.04), (0.10, 1.07)], (0, 0, 0), c, around=18, sharp=60), (x * 1.02, 0.545, 0.76), (math.pi / 2, 0, 0)))
        parts.append(ball((x * 1.02, -0.525, 0.76), (0.05, 0.03, 0.05), dark))
    for x in (-0.44, 0.44):
        for k, y in enumerate((0.46,)):
            back = box((0, 0, 0), (0.92, 0.36, 0.92), c, bevel=0.17, segments=5)
            for v in back.data.vertices:  # a round top
                v.co.z += (0.09 * (1 - (2 * v.co.x / 0.92) ** 2)) if v.co.z > 0 else 0
            parts.append(place(back, (x, y, 0.88), (-0.16, 0, 0)))
    for x in (-0.95, 0.95):
        for y in (-0.36, 0.50):
            parts.append(wooden(turned([(0.05, 0.0), (0.075, 0.17)], (x, y, 0.0), WOOD, around=10), "z"))
    body = made("Body", parts)
    for name, x in (("SeatL", -0.44), ("SeatR", 0.44)):
        seat = box((0, 0, 0), (0.86, 0.80, 0.24), "#f28c78", bevel=0.10, segments=4)
        for v in seat.data.vertices:
            v.co.z += 0.04 * (1 - (v.co.x / 0.43) ** 2) if v.co.z > 0 else 0
        made(name, [place(seat, (x, -0.08, 0.54))], (x, -0.08, 0.42), body)
    made("PillowL", pillow((-0.72, 0.24, 0.90), (0.50, 0.50, 0.22), "#5fae9f", (1.20, 0, 0.12), button="#4b9284"), (-0.72, 0.24, 0.66), body)
    bright = pillow((0, 0, 0), (0.48, 0.48, 0.22), GOLD)
    for o in bright:  # four colours
        layer = o.data.color_attributes["Color"]
        for p in o.data.polygons:
            pick = ("#f3b04c", "#5fb3a6") if p.center.z >= 0 else ("#e4746a", "#f3b04c")
            col = pick[0] if (p.center.x > 0) == (p.center.y > 0) else ("#e4746a" if p.center.x > 0 else "#6fb7ad")
            for k in p.loop_indices:
                layer.data[k].color = (*mix(np.array(layer.data[k].color[:3]) * 0 + np.array(linear(col)), "#ffffff", 0.05), 1)
        place(o, (0, 0, 0), (1.15, 0, 0.0))
        place(o, (-0.46, 0.06, 0.88), (0, 0.15, -0.15))
    made("PillowM", bright, (-0.46, 0.06, 0.66), body)
    made("PillowR", pillow((0.74, 0.20, 0.88), (0.48, 0.48, 0.22), "#f5a463", (1.15, 0.45, -0.25), button="#dd8742"), (0.74, 0.20, 0.66), body)
    sit((-0.42, -0.12, 0.66))
    sit((0.42, -0.12, 0.66))


def fridge():
    c = "#7fcfba"
    parts = [box((0, 0.06, 1.00), (1.06, 0.86, 1.80), c, "shine", 0.16, segments=5), box((0, 0.04, 1.0), (0.94, 0.90, 1.62), "#d9f2ec", bevel=0.05, segments=1)]
    for x in (-0.38, 0.38):
        for y in (-0.26, 0.36):
            parts.append(turned([(0.07, 0.0), (0.075, 0.12)], (x, y, 0.0), "#5d7f86", around=10))
    for z, col in ((0.42, "#ffffff"), (0.72, "#ffffff"), (1.02, "#ffffff")):  # shelves with food behind the door
        parts.append(box((0, -0.395, z), (0.86, 0.04, 0.03), "#b9dfe6", bevel=0.005, segments=1))
    parts += fish((-0.14, -0.40, 0.56), 0.40, "#f39a5c", "#e4746a")
    parts += fish((0.16, -0.40, 0.86), 0.36, "#8fc0ea", "#5b9bd0")
    parts += [turned([(0.07, 0.0), (0.075, 0.16), (0.04, 0.20), (0.04, 0.24)], (-0.28, -0.42, 0.74), "#fdfcfa", around=10), ball((0.26, -0.42, 0.51), 0.07, RED), ball((0.12, -0.42, 0.51), 0.065, "#f4c667")]
    body = made("Body", parts)

    def door(name, z0, z1, deco):
        d = [box((0, -0.45, (z0 + z1) / 2), (1.06, 0.17, z1 - z0), c, "shine", 0.075, segments=4)]
        z = z0 + 0.13 if name == "DoorUp" else z1 - 0.17
        d.append(rope([(-0.43, -0.53, z), (-0.40, -0.61, z), (-0.24, -0.615, z), (-0.21, -0.535, z)], 0.030, STEEL, "shine", 8, 3))
        made(name, d + deco, (0.52, -0.40, (z0 + z1) / 2), body)
    door("DoorUp", 1.27, 1.90, fish((0.16, -0.545, 1.62), 0.36, "#f28a50", "#54b3a3", stripes=16))
    flake = []
    for k in range(3):
        a = k * math.pi / 3 + math.pi / 6
        d = np.array((math.cos(a), 0, math.sin(a)))
        m = np.array((0.20, -0.545, 0.72))
        flake.append(stick(m - d * 0.14, m + d * 0.14, 0.013, WHITE, around=5))
        for s in (-1, 1):
            for b in (a + 0.8, a - 0.8):
                flake.append(stick(m + s * d * 0.085, m + s * (d * 0.085 + np.array((math.cos(b), 0, math.sin(b))) * 0.05), 0.011, WHITE, around=5))
    door("Door", 0.14, 1.24, flake)
    stand((-0.10, -1.35, 0), math.pi)


def bath():
    enamel, inside = "#fbfcfb", "#dfe9ee"
    form = ((0.70, 0.17), (0.86, 0.24), (0.95, 0.42), (1.00, 0.66), (1.02, 0.78), (1.10, 0.84), (1.11, 0.89), (1.05, 0.92), (0.96, 0.88), (0.90, 0.60), (0.80, 0.36), (0.0, 0.34))
    n = 30

    def oval(k, a):
        ca, sa = math.cos(a), math.sin(a)
        return 1.08 * k * math.copysign(abs(ca) ** 0.75, ca), (0.55 * k + (0.03 if k > 1 else 0)) * math.copysign(abs(sa) ** 0.85, sa)

    def point(u, v):
        k, z = form[min(int(round(v * (len(form) - 1))), len(form) - 1)]
        x, y = oval(k, 2 * math.pi * u)
        return x, y, z
    tub = sheet("tub", point, n, len(form) - 1, look(enamel, "shine"), closed=True)
    if tub.data.polygons[n * 2].normal.dot(tub.data.polygons[n * 2].center - Vector((0, 0, 0.5))) < 0:
        tub.data.flip_normals()
    dye(tub, lambda p, m, c: mix(mix(c, "#9fb6cc", 0.55 * max(0.0, 0.62 - p.z) if m.z < 0.3 else 0.0), inside, 0.5 if p.z < 0.6 and m.z > 0.3 else 0.0))
    parts = [tub, box((0, 0, 0.175), (1.4, 0.68, 0.03), enamel, "shine", 0.01, segments=1)]
    for x in (-0.68, 0.68):
        for y in (-0.33, 0.33):
            s, t = (1 if x > 0 else -1), (1 if y > 0 else -1)
            parts.append(rope([(x, y, 0.32), (x + 0.10 * s, y + 0.09 * t, 0.22), (x + 0.09 * s, y + 0.10 * t, 0.10), (x + 0.12 * s, y + 0.13 * t, 0.04)], [0.10, 0.075, 0.045, 0.065], BRASS, "shine", 9, 3))
            parts.append(ball((x + 0.13 * s, y + 0.14 * t, 0.045), (0.085, 0.085, 0.05), BRASS, "shine", 10, 6))
    tap = [rope([(-0.98, 0.0, 0.90), (-0.99, 0, 1.20), (-0.94, 0, 1.36), (-0.80, 0, 1.42), (-0.68, 0, 1.35), (-0.66, 0, 1.24)], 0.045, BRASS, "shine", 9, 3, up=(0, 1, 0))]
    for y in (-0.22, 0.22):
        tap.append(turned([(0.05, 0.0), (0.04, 0.05), (0.03, 0.14)], (-0.99, y, 0.90), BRASS, "shine", 10))
        for a in (0.4, 0.4 + math.pi / 2):
            tap.append(stick((-0.99 - 0.075 * math.cos(a), y - 0.075 * math.sin(a), 1.06), (-0.99 + 0.075 * math.cos(a), y + 0.075 * math.sin(a), 1.06), 0.02, BRASS, "shine", 7))
        tap.append(ball((-0.99, y, 1.07), 0.03, BRASS, "shine", 8, 6))
    body = made("Body", parts + tap)
    foam = [soft(turned([(0.98, 0.0), (0.0, 0.05)], (0, 0, 0.0), "#cfeaf6", around=26, deep=0.50))]
    for v in foam[0].data.vertices:
        v.co.x *= 1.0
        v.co.z += 0.70
    rnd = np.random.default_rng(3)
    for k in range(30):
        a, q = rnd.uniform(0, 2 * math.pi), math.sqrt(rnd.uniform(0.02, 0.86))
        r = rnd.uniform(0.09, 0.175)
        x, y = 0.90 * q * math.cos(a), 0.40 * q * math.sin(a)
        o = ball((x, y, 0.75 + 0.05 * (1 - q) + rnd.uniform(-0.02, 0.05)), (r, r, r * 0.85), "#ffffff", around=8, rings=5)
        foam.append(dye(o, lambda p, m, c: mix(c, "#b3d9ec", 0.55 * max(0.0, 0.45 - m.z))))
    made("Foam", foam, (0, 0, 0.72), body)
    water = turned([(0.045, 0.0), (0.035, 0.52)], (-0.66, 0, 0.74), "#c9efff", "glass", 8)
    made("Water", [water], (-0.66, 0, 1.26), body)
    yellow = "#fbd04a"
    duck = [ball((0, 0, 0.05), (0.15, 0.115, 0.095), yellow, around=14, rings=9), ball((-0.09, 0, 0.18), 0.082, yellow, around=12, rings=8), place(ball((0, 0, 0), (0.07, 0.04, 0.05), yellow), (0.14, 0, 0.10), (0, -0.6, 0)),
            ball((-0.175, 0, 0.17), (0.045, 0.04, 0.016), "#f28a35")]
    for y in (-1, 1):
        duck += [ball((-0.135, y * 0.055, 0.205), 0.015, COAL, around=7, rings=5), ball((0.03, y * 0.105, 0.075), (0.075, 0.03, 0.045), "#f7bf33")]
    for o in duck:
        soft(o)
        place(o, (0.62, -0.20, 0.80), (0, 0, 0.5))
    made("Duck", duck, (0.62, -0.20, 0.80), body)
    sit((-0.18, 0.0, 0.42), math.pi / 2 - math.pi / 2)
    sit((0.62, 0.05, 0.42), 0.0)


def coffeetable():
    parts = [wooden(turned([(0.58, 0.0), (0.63, 0.02), (0.63, 0.07), (0.60, 0.095), (0.0, 0.096)], (0, 0, 0.50), WOOD, around=28), "y", seed=1.0)]
    top = sheet("top", lambda u, v: (0.60 * (1 - v) * math.cos(2 * math.pi * u), 0.60 * (1 - v) * math.sin(2 * math.pi * u), 0.598), 28, 5, look(LIGHT), closed=True)
    if top.data.polygons[0].normal.z < 0:
        top.data.flip_normals()
    parts.append(wooden(top, "y", seed=2.0))
    parts += [leg((0.40 * math.cos(a), 0.40 * math.sin(a)), 0.52, 0.065, out=0.06) for a in (0.5, 2.6, 4.7)]
    body = made("Body", parts)
    mug = [turned([(0.10, 0.0), (0.115, 0.02), (0.118, 0.19), (0.108, 0.20), (0.098, 0.19), (0.095, 0.155), (0.0, 0.155)], (0.10, -0.05, 0.60), "#fdf6e8", around=18), turned([(0.096, 0.0), (0.0, 0.004)], (0.10, -0.05, 0.765), "#7a4a2c", around=16),
           rope([(0.205, -0.05, 0.75), (0.285, -0.05, 0.75), (0.29, -0.05, 0.66), (0.205, -0.05, 0.645)], 0.022, "#fdf6e8", around=7, steps=3, up=(0, 1, 0))]
    made("Mug", mug, (0.10, -0.05, 0.60), body)
    plate = [turned([(0.10, 0.0), (0.19, 0.025), (0.18, 0.03), (0.0, 0.012)], (-0.28, 0.12, 0.60), "#a9d8ea", around=18)] + [place(o, (0, 0, 0)) for o in fish((-0.28, 0.12, 0.655), 0.26, "#eeb467", "#d9924a", turn=(math.pi / 2, 0, 0.4))]
    made("Plate", plate, (-0.28, 0.12, 0.60), body)
    stand((0, -1.05, 0), math.pi)
    stand((1.05, 0.0, 0), -math.pi / 2 + math.pi * 2)


def rug():
    w, d = 1.90, 1.32
    rnd = np.random.default_rng(5)

    def edge(a, grow=0.0):
        """A square with round corners."""
        ca, sa = math.cos(a), math.sin(a)
        q = (abs(ca) ** 7 + abs(sa) ** 7) ** (-1 / 7)
        return (w + grow) * q * ca, (d + grow) * q * sa
    n = 72
    bumps = rnd.uniform(-0.028, 0.028, n)
    profile = ((0.0, 0.0), (0.03, 0.035), (-0.02, 0.07), (-0.20, 0.080), (-0.25, 0.066), (-0.29, 0.060))

    def point(u, v):
        k = int(round(u * n)) % n
        grow, z = profile[int(round(v * (len(profile) - 1)))]
        x, y = edge(2 * math.pi * k / n, grow + bumps[k])
        return x, y, z + 0.006 * math.sin(k * 2.4)
    o = sheet("rug", point, n, len(profile) - 1, look("#a9d3dc"), closed=True)
    if o.data.polygons[n * 3].normal.z < 0:
        o.data.flip_normals()
    dye(o, lambda p, m, c: mix(mix(c, "#8fc0cf", 0.35 + 0.35 * math.sin(37 * p.x + 11 * math.sin(23 * p.y))), "#6f9fb4", 0.5 if p.z < 0.02 else 0.0))

    def middle(u, v):  # a cream fleece with soft curls
        x, y = (2 * u - 1) * (w - 0.24), (2 * v - 1) * (d - 0.24)
        q = (abs(x / (w - 0.24)) ** 7 + abs(y / (d - 0.24)) ** 7) ** (1 / 7) / max(abs(2 * u - 1), abs(2 * v - 1), 1e-6) or 1.0
        rim = max(abs(2 * u - 1), abs(2 * v - 1))
        return x / q, y / q, 0.050 + (0.030 + 0.016 * math.sin(9.1 * x + 2.0 * math.sin(5 * y)) * math.sin(8.3 * y + 1.7 * math.sin(6 * x))) * min(1.0, 6 * (1 - rim))
    fleece = sheet("fleece", middle, 26, 20, look("#fbf1dd"))
    if fleece.data.polygons[0].normal.z < 0:
        fleece.data.flip_normals()
    dye(fleece, lambda p, m, c: mix(c, "#e3cda6", min(1.0, 0.75 * max(0.0, 0.082 - p.z) / 0.03)))
    tufts = []
    for k in range(58):  # tufts along the edge
        x, y = edge(2 * math.pi * (k + rnd.uniform(-0.3, 0.3)) / 58, -0.02)
        tufts.append(dye(ball((x, y, 0.045), (rnd.uniform(0.07, 0.10), rnd.uniform(0.07, 0.10), 0.05), "#b7dde4", around=7, rings=4), lambda p, m, c: mix(c, "#8abccb", 0.6 * max(0.0, 0.6 - m.z))))
    made("Body", [o, fleece] + tufts)
    lie((-0.80, 0.0, 0.07), math.pi)
    sit((0.85, 0.15, 0.09))


def coatrack():
    parts = [wooden(turned([(0.33, 0.0), (0.35, 0.03), (0.33, 0.07), (0.15, 0.11), (0.075, 0.15)], (0, 0, 0), WOOD, around=20), "x"), wooden(stick((0, 0, 0.1), (0, 0, 1.92), 0.062, WOOD, around=10, end=0.055), "z"), wooden(ball((0, 0, 1.94), 0.075, LIGHT), "z")]
    for a, z, long in ((0.15, 1.42, 0.40), (math.pi - 0.1, 1.42, 0.40), (0.3, 1.02, 0.30), (math.pi - 0.3, 1.02, 0.30), (math.pi / 2, 1.24, 0.30)):
        end = (long * math.cos(a), long * math.sin(a), z + 0.26)
        parts.append(wooden(stick((0, 0, z), end, 0.045, WOOD, around=8, end=0.04), "x"))
        parts.append(wooden(ball(end, 0.052, LIGHT, around=10, rings=7), "x"))
    body = made("Body", parts)
    reds = ("#e4685a", "#4fa891", "#f2a56b", "#4fa891")

    def scarf(points, wide, name, pivot):
        o = tube("scarf", points, 0.036, look(reds[0]), around=6, steps=5, wide=wide, up=(0, 1, 0.05))
        for c in reds[1:]:
            o.data.materials.append(look(c))
        for i, p in enumerate(o.data.polygons):
            if len(p.vertices) == 4:
                p.material_index = (i // 6 // 3) % 4
        things = [o]
        x, y, z = points[-1]
        for k in range(5):
            things.append(stick((x + (k - 2) * 0.045, y, z + 0.01), (x + (k - 2) * 0.05, y, z - 0.09), 0.013, reds[k % 2], around=5))
        made(name, things, pivot, body)
    scarf([(-0.02, -0.095, 1.30), (-0.13, -0.12, 1.17), (-0.15, -0.125, 0.94), (-0.17, -0.12, 0.62)], 3.0, "ScarfL", (-0.05, -0.08, 1.28))
    scarf([(0.0, -0.10, 1.31), (0.12, -0.12, 1.18), (0.14, -0.13, 0.94), (0.13, -0.12, 0.54)], 3.0, "ScarfR", (0.05, -0.08, 1.28))
    loop = tube("loop", [(0.13 * math.cos(a), 0.12 * math.sin(a), 1.29 + 0.07 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)], 0.075, look(reds[0]), around=7, steps=2, closed=True)
    for c in reds[1:]:
        loop.data.materials.append(look(c))
    for i, p in enumerate(loop.data.polygons):
        p.material_index = (i // 7 // 3) % 4
    made("Loop", [loop], (0, 0, 1.29), body)
    made("Hat", [turned([(0.15, 0.0), (0.155, 0.06), (0.14, 0.14), (0.08, 0.22), (0.0, 0.24)], (0.0, 0.0, 0.0), "#5b9bd0", around=14), ring((0, 0, 0.03), 0.15, 0.04, "#fbf0dc", count=14, around=6), ball((0, 0, 0.26), 0.06, "#fbf0dc")], (0, 0, 0), body).location = (0.41, 0.06, 1.62)
    stand((0.0, -0.95, 0), math.pi)


def plant():
    clay = "#c4714a"
    parts = [turned([(0.19, 0.0), (0.27, 0.34), (0.31, 0.35), (0.32, 0.46), (0.28, 0.47), (0.26, 0.40), (0.0, 0.41)], (0, 0, 0), clay, around=20)]
    dye(parts[0], lambda p, n, c: mix(mix(c, "#e59a6c", 0.35 * max(0.0, n.z) + 0.2 * max(0.0, -n.x)), "#5a3626", 0.9 if p.z > 0.37 and p.z < 0.42 and math.hypot(p.x, p.y) < 0.275 else 0.15 * max(0.0, 0.3 - p.z) / 0.3))
    pot = made("Body", parts)
    for k in range(6):
        a = 2 * math.pi * k / 5 + 0.35 if k < 5 else 0.0
        far, high = ((0.42, 0.62), (0.34, 0.78), (0.44, 0.60), (0.38, 0.72), (0.40, 0.66), (0.04, 0.98))[k]
        x, y = math.cos(a), math.sin(a)
        base = (0.07 * x, 0.07 * y, 0.38)
        pts = [np.array(p) for p in (base, (0.10 * x, 0.10 * y, 0.38 + high * 0.55), (far * x, far * y, 0.38 + high))]
        things = [rope([tuple(p) for p in pts], [0.024, 0.022, 0.014], "#7fb6b4", around=5, steps=3)]
        for i, t in enumerate((0.42, 0.66, 0.86, 1.0)):
            p = pts[0] * (1 - t) ** 2 + 2 * pts[1] * t * (1 - t) + pts[2] * t * t
            for s in ((-1, 1) if t < 1 else (0,)):
                leaf = ball((0, 0, 0.13), (0.052, 0.026, 0.14), "#9fd3d8", around=6, rings=5)
                dye(leaf, lambda q, n, c: mix(c, "#eafafa", min(1.0, 0.1 + 3.0 * q.z) * 0.8))
                place(leaf, (0, 0, 0), (0, s * 0.80, 0))  # fingers to both sides, seen from the front
                place(leaf, tuple(p), (0.25 * y, 0.35 * x, 0.5 * (k % 3 - 1)))
                things.append(leaf)
        made("Leaf%d" % k, things, base, pot)
    stand((0, -0.90, 0), math.pi)


def shelf():
    """Hangs on the wall: y = 0 is the wall, z = 0 the top of the board."""
    parts = [board((0, -0.17, -0.035), (1.30, 0.36, 0.07), WOOD, 0.02), board((0, -0.02, -0.12), (1.20, 0.04, 0.12), WOOD, 0.01)]
    for x in (-0.45, 0.45):
        parts.append(wooden(slab([(0.0, -0.07), (0.27, -0.07), (0.25, -0.12), (0.09, -0.19), (0.0, -0.34)], -0.035, 0.035, WOOD, bevel=0.012), "x"))
        place(parts[-1], (x, 0, 0), (0, 0, -math.pi / 2))
    body = made("Body", parts)

    def bowl(x, z, r, color, rim, name):
        o = turned([(r * 0.45, 0.0), (r * 0.55, 0.015), (r * 0.92, r * 0.55), (r * 1.0, r * 0.80), (r * 0.92, r * 0.82), (r * 0.80, r * 0.55), (0.0, r * 0.2)], (x, -0.17, z), color, around=18)
        dye(o, lambda p, n, c: mix(c, rim, 0.8 if p.z > z + r * 0.68 else 0.0))
        return o
    made("BowlL", [bowl(-0.30, 0.0, 0.20, "#7fc4b6", "#a5dccf", "a")], (-0.30, -0.17, 0), body)
    made("BowlR", [bowl(0.26, 0.0, 0.20, "#ee9a80", "#f6bb9f", "a")], (0.26, -0.17, 0), body)
    made("BowlTop", [bowl(0.26, 0.085, 0.19, "#e8a54e", "#f6cb7c", "a")], (0.26, -0.17, 0.085), body)


build((bed, bedside, sofa, fridge, bath, coffeetable, rug, coatrack, plant, shelf))
