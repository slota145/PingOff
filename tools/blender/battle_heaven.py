"""What the angel, the imp and the knight bring to the snowball battle: a heart with wings, a hopping chili pepper, a kettle of hot soup,
a hobby horse and a lance of ice cream. Like battle_props.py: they look to -Y. tools/blender/build.sh "battle_heaven.py [names]"."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
from arena import TAU, WOOD, WOOD_DARK, WOOD_LIGHT, smooth  # noqa: E402
from furniture_kit import ball, dye, fish, look, made, mix, place, ring, rope, sheet, stick, turned  # noqa: E402

GOLD = "#ffc63a"


def heartwing():
    """A glowing heart that flies by itself: 0.95 m wide with its wings."""
    n = 26
    shape = [(0.0140 * 15.2 * math.copysign(abs(math.sin(t)) ** 2.3, math.sin(t)), 0.0140 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) + 0.03) for t in np.arange(n) * TAU / n]

    def point(u, v):
        x, z = shape[round(u * n) % n]
        k = math.sin(math.pi * v) ** 0.55 if 0 < v < 1 else 0.0
        return (x * k, -0.11 * math.cos(math.pi * v), z * k + 0.02 * (1 - k))
    heart = dye(sheet("heart", point, n, 8, look("#ff6fa3", "glow"), closed=True), lambda p, m, c: mix(mix(c, "#ffc2d8", 0.75 * smooth(0.02, 0.2, p.z - p.x * 0.4)), "#e23f7c", 0.7 * smooth(0.02, -0.2, p.z)))
    parts = [heart, place(ball((0, 0, 0), (0.040, 0.012, 0.062), "#ffffff", "glow", 9, 5), (-0.115, -0.092, 0.095), (0.25, -0.6, 0))]
    for side in (-1, 1):
        for i, (long, turn) in enumerate(((0.32, 0.75), (0.30, 0.40), (0.25, 0.05), (0.19, -0.35))):
            middle = np.array((side * (0.16 + math.cos(turn) * long * 0.62), 0.03 + 0.012 * i, 0.03 + math.sin(turn) * long * 0.62))
            feather = ball((0, 0, 0), (long * 0.55, 0.030, 0.066), "#ffffff", "glow", 10, 6)
            parts.append(place(dye(feather, lambda p, n_, c, s=side: mix(c, "#a9c4f2", 0.75 * smooth(0.02, -0.06, p.z))), middle, (0, -side * turn, 0)))
    made("Heartwing", parts)


def bigwings():
    """What grows behind the angel: golden wings 4.6 m wide and a halo; the origin between the wings."""
    parts = []
    for side in (-1, 1):
        for i, (long, turn, color) in enumerate(((2.05, 0.85, "#fff6d8"), (2.15, 0.55, "#ffffff"), (2.00, 0.27, "#fff6d8"), (1.70, 0.00, "#ffffff"), (1.35, -0.28, "#fff6d8"), (0.95, -0.60, "#ffffff"))):
            middle = np.array((side * (0.20 + math.cos(turn) * long * 0.52), 0.04 * i, math.sin(turn) * long * 0.52))
            feather = ball((0, 0, 0), (long * 0.52, 0.055, 0.235), color, "glow", 14, 7)
            parts.append(place(dye(feather, lambda p, n, c, s=side, r=long * 0.52: mix(mix(c, "#ffc844", 0.9 * smooth(0.15, 0.95, s * p.x / r)), "#f0a93a", 0.55 * smooth(0.02, -0.2, p.z))), middle, (0, -side * turn, 0)))
    parts.append(ring((0, 0.0, 1.62), 0.46, 0.085, "#ffd23c", "glow", 26, 8))
    made("Bigwings", parts)


def pepper():
    """A chili pepper standing on its tip, the origin in its middle."""
    line = [(0.115, 0.0, -0.335), (0.045, 0.0, -0.235), (0.0, 0.0, -0.100), (-0.010, 0.0, 0.050), (0.0, 0.0, 0.155), (0.0, 0.0, 0.200)]
    parts = [dye(rope(line, 0.1, "#ee2f26", "shine", around=12, steps=3), lambda p, n, c: mix(mix(c, "#ff7a50", 0.55 * max(0.0, n.z) + 0.5 * smooth(0.5, 1.0, -n.x)), "#a81420", 0.55 * max(0.0, n.x)))]
    from bmesh import new
    body = parts[0].data  # a thin tip, round shoulders
    mesh = new()
    mesh.from_mesh(body)
    rings = len(mesh.verts) // 12
    mesh.verts.ensure_lookup_table()
    for i in range(rings):
        t = i / (rings - 1)
        wide = 0.10 + 1.15 * math.sin(min(1.0, t / 0.72) * math.pi / 2) ** 1.1
        if t > 0.80:
            wide *= math.sqrt(max(0.0, 1 - ((t - 0.80) / 0.22) ** 2))
        ring_ = [mesh.verts[i * 12 + k] for k in range(12)]
        middle = sum((v.co for v in ring_[1:]), ring_[0].co.copy()) / 12
        for v in ring_:
            v.co = middle + (v.co - middle) * wide * 1.15
    mesh.to_mesh(body)
    mesh.free()
    cap = turned([(0.150, 0.0), (0.145, 0.030), (0.105, 0.065), (0.040, 0.085)], (0, 0, 0.150), "#4fae3c", "shine", 10)
    parts.append(dye(ball((0, 0, 0.070), (0.160, 0.158, 0.135), "#ee2f26", "shine", 12, 8), lambda p, n, c: mix(mix(c, "#ff7a50", 0.55 * max(0.0, n.z) + 0.5 * smooth(0.5, 1.0, -n.x)), "#a81420", 0.55 * max(0.0, n.x))))
    parts += [cap, rope([(0, 0, 0.215), (-0.010, 0, 0.285), (-0.055, 0, 0.330)], 0.026, "#3f8f30", "shine", around=6, steps=2)]
    for k in range(5):
        a = k * TAU / 5 + 0.3
        parts.append(ball((0.120 * math.cos(a), 0.120 * math.sin(a), 0.150), (0.045, 0.045, 0.035), "#4fae3c", "shine", 7, 5))
    for s in (-1, 1):  # quite pleased with itself
        parts += [ball((s * 0.052 - 0.006, -0.132, 0.045), (0.036, 0.022, 0.046), "#ffffff", "shine", 9, 6), ball((s * 0.048 - 0.006, -0.150, 0.040), (0.020, 0.012, 0.028), "#2a1418", "shine", 8, 5),
                  ball((s * 0.048 - 0.016, -0.160, 0.052), (0.007, 0.005, 0.008), "#ffffff", "glow", 5, 3)]
    parts.append(rope([(-0.055, -0.108, -0.040), (-0.010, -0.122, -0.068), (0.040, -0.104, -0.038)], 0.011, "#5e0e18", around=5, steps=3))
    return parts


def chili():
    made("Chili", pepper())


def kettle():
    """A round kettle full of red pepper soup, 1.5 m wide."""
    iron, dark = "#5a5570", "#37334a"
    prof = [(0.05, 0.10), (0.40, 0.12), (0.66, 0.30), (0.76, 0.55), (0.70, 0.80), (0.62, 0.90), (0.70, 0.95), (0.72, 1.01), (0.66, 1.03), (0.60, 0.98), (0.58, 0.90)]
    parts = [dye(turned(prof, (0, 0, 0), iron, "shine", 26, 40), lambda p, n, c: mix(mix(c, "#9a94b8", 0.6 * max(0.0, n.z) + 0.25 * max(0.0, -n.x)), dark, 0.6 * max(0.0, -n.z) + 0.3 * max(0.0, n.x)))]
    parts.append(turned([(0.61, 0.90), (0.40, 0.925), (0.02, 0.93)], (0, 0, 0), "#f4502a", "glow", 24, 80))
    for i, (r, a, size, color) in enumerate(((0.30, 0.4, 0.14, "#ff8a3c"), (0.38, 2.1, 0.11, "#ffb04a"), (0.18, 3.6, 0.17, "#ff7436"), (0.42, 4.9, 0.12, "#ff9a40"), (0.08, 5.6, 0.10, "#ffc25a"))):
        parts.append(ball((r * math.cos(a), r * math.sin(a), 0.93), (size, size, size * 0.8), color, "glow", 10, 6))
    for s in (-1, 1):
        parts.append(ring((s * 0.80, 0, 0.70), 0.13, 0.035, dark, "shine", 12, 6, flat="y"))
    for k in range(3):
        a = k * TAU / 3 + math.pi / 2
        parts.append(stick((0.42 * math.cos(a), 0.42 * math.sin(a), 0.20), (0.54 * math.cos(a), 0.54 * math.sin(a), 0.0), 0.09, dark, "shine", 8, 0.07))
    # a wooden spoon and a chili that takes a bath
    parts += [stick((0.15, 0.10, 0.80), (0.55, 0.30, 1.75), 0.045, WOOD_LIGHT, around=7), ball((0.58, 0.315, 1.82), (0.13, 0.08, 0.17), WOOD_LIGHT, around=9, rings=6, rot=(0, 0.4, 0))]
    parts += [place(o, (-0.22, -0.18, 1.12), (0, -0.25, 0)) for o in [dye(q) for q in pepper()]]
    # a red heart on the belly
    n = 22
    heart = [(0.0125 * 16 * math.sin(t) ** 3, 0.0125 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in np.arange(n) * TAU / n]

    def point(u, v):
        x, z = heart[round(u * n) % n]
        k = (1.0, 0.85, 0.0)[round(v * 2)]
        z = z * k + 0.52
        far = np.interp(z, [q[1] for q in prof[:5]], [q[0] for q in prof[:5]])
        return (x * k, -math.sqrt(far * far - (x * k) ** 2) - (0.0, 0.025, 0.030)[round(v * 2)], z)
    parts.append(sheet("heart", point, n, 2, look("#ff4a55", "shine"), closed=True))
    made("Kettle", parts)


def hobbyhorse():
    """A wooden horse on a stick: the rider stands at the origin, the stick goes between the legs; and an ice cream as long as a lance."""
    coat, mane, blue = "#fbf6ec", "#e9a63c", "#3f7fd0"
    parts = [stick((0, 0.72, 0.10), (0, -0.66, 0.70), 0.042, WOOD, around=8)]
    for s in (-1, 1):
        wheel = turned([(0.02, -0.03), (0.13, -0.03), (0.15, -0.015), (0.15, 0.015), (0.13, 0.03), (0.02, 0.03)], (0, 0, 0), "#e0503f", "shine", 14)
        parts += [place(wheel, (s * 0.10, 0.74, 0.15), (0, math.pi / 2, 0)), ball((s * 0.135, 0.74, 0.15), 0.035, GOLD, "shine", 8, 5)]
    parts.append(stick((-0.12, 0.74, 0.15), (0.12, 0.74, 0.15), 0.025, WOOD_DARK, around=6))
    # the head: a neck that comes up from the stick, a long round nose, ears
    neck = rope([(0, -0.56, 0.60), (0, -0.66, 0.80), (0, -0.72, 1.00), (0, -0.82, 1.12)], 0.150, coat, around=12, steps=3, wide=0.75)
    parts += [neck, ball((0, -0.86, 1.13), (0.135, 0.20, 0.165), coat, around=12, rings=8), ball((0, -1.06, 1.02), (0.110, 0.170, 0.120), "#f6dcc0", around=12, rings=8, rot=(0.45, 0, 0))]
    for s in (-1, 1):
        parts += [ball((s * 0.075, -0.76, 1.31), (0.035, 0.030, 0.085), coat, around=8, rings=5, rot=(-0.1, s * 0.25, 0)), ball((s * 0.125, -0.93, 1.17), (0.022, 0.040, 0.052), "#2b2430", "shine", 9, 6),
                  ball((s * 0.140, -0.945, 1.19), (0.008, 0.012, 0.014), "#ffffff", "glow", 6, 4), ball((s * 0.050, -1.20, 1.00), (0.018, 0.018, 0.024), "#b98a70", around=6, rings=4),
                  ball((s * 0.120, -0.88, 1.03), (0.020, 0.035, 0.030), "#ffb0a8", around=7, rings=5)]
        parts.append(rope([(s * 0.125, -1.04, 1.05), (s * 0.165, -0.82, 0.98), (s * 0.17, -0.55, 0.92), (s * 0.12, -0.40, 0.90)], 0.018, blue, around=6, steps=3))
    parts += [ring((0, -1.02, 1.04), 0.128, 0.020, blue, count=14, around=6, flat="y")]
    for i in range(7):  # curls
        t = i / 6
        parts.append(ball((0.035 * (-1) ** i, -0.80 + 0.235 * t ** 0.8, 1.30 - 0.52 * t), (0.075, 0.085, 0.080), mane if i % 2 else "#ffc25a", around=8, rings=6))
    parts.append(ball((0.0, -0.93, 1.31), (0.060, 0.075, 0.055), mane, around=8, rings=6))
    parts.append(ring((0, -0.60, 0.68), 0.115, 0.035, "#e0503f", count=12, around=6, flat="y"))
    made("Horse", parts)
    # the lance: a waffle and three scoops
    x = -0.50
    waffle = turned([(0.012, 0.0), (0.045, 0.16), (0.150, 1.02), (0.175, 1.04), (0.170, 1.12), (0.120, 1.12)], (0, 0, 0), "#e2a24e", "soft", 14, 60)
    dye(waffle, lambda p, n, c: mix(c, "#b06f2a", 0.55 if (math.sin(math.atan2(p.y, p.x) * 7 + p.z * 24) > 0.45 or math.sin(math.atan2(p.y, p.x) * 7 - p.z * 24) > 0.45) else 0.0))
    lance = [waffle, ball((0, 0, 1.20), (0.205, 0.205, 0.180), "#ff9cc2", around=13, rings=8), ball((0, 0, 1.40), (0.180, 0.180, 0.160), "#fff6df", around=13, rings=8), ball((0, 0, 1.57), (0.145, 0.145, 0.140), "#8fe0c0", around=12, rings=8)]
    for k in range(7):  # it has melted a little
        a = k * TAU / 7
        lance.append(ball((0.175 * math.cos(a), 0.175 * math.sin(a), 1.10 - 0.03 * (k % 2)), (0.050, 0.050, 0.075), "#ff9cc2", around=7, rings=5))
    lance.append(ball((0, 0, 1.72), 0.060, "#e8323c", "shine", 9, 6))
    for k, color in enumerate(("#4d9fe0", "#ffd23c", "#ff5a7a", "#7b5bd0", "#4d9fe0", "#ffd23c")):
        a = k * 2.4
        lance.append(ball((0.165 * math.cos(a), 0.165 * math.sin(a), 1.44 + 0.02 * (k % 3)), (0.018, 0.018, 0.034), color, around=5, rings=4))
    made("Lance", [place(dye(o), (x, 0.30, 0.66), (math.pi / 2 - 0.10, 0, 0)) for o in lance], (x, 0.0, 0.68))


def bigshield():
    """The shield of the knight while he stops the snow, 1.2 m high; the origin in its middle."""
    steel, light, blue = "#9fabbd", "#e8eef6", "#3f6fb8"
    parts = []
    wide, high, n = 0.54, 0.62, 30
    rows = ((0.0, 0.17, blue), (0.45, 0.14, blue), (0.80, 0.07, blue), (0.82, 0.10, light), (0.90, 0.115, light), (1.0, 0.07, steel), (1.03, 0.0, steel), (0.98, -0.05, steel), (0.6, -0.02, steel), (0.0, 0.02, steel))

    def point(u, v):
        k, out, _ = rows[round(v * 9)]
        k = max(k, 0.004)
        return (math.cos(TAU * u) * wide * k, -out, math.sin(TAU * u) * high * k)
    o = sheet("shield", point, n, 9, look(blue, "shine"), closed=True)

    def shade(p, m, c):
        k = math.hypot(p.x / wide, p.z / high)
        base = blue if k < 0.81 and p.y < -0.03 else light if k < 0.97 and p.y < -0.03 else steel
        return mix(mix(base, "#ffffff", 0.35 * max(0.0, m.z) + 0.25 * max(0.0, -m.x)), "#2c3550", 0.35 * max(0.0, -m.z))
    parts.append(dye(o, shade))
    for k in range(10):
        t = k * TAU / 10
        parts.append(ball((math.cos(t) * wide * 0.905, -0.115, math.sin(t) * high * 0.905), (0.034, 0.024, 0.034), GOLD, "shine", 8, 5))
    parts += fish((-0.06, -0.17, 0.0), 0.60, GOLD, "#e8923c", "shine")
    made("Bigshield", parts)


ALL = (heartwing, bigwings, chili, kettle, hobbyhorse, bigshield)

if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    os.makedirs(os.path.join(shapes.OUT, "battle"), exist_ok=True)
    for piece in ALL:
        if not names or piece.__name__ in names:
            shapes.reset()
            piece()
            shapes.export("battle/" + piece.__name__)
