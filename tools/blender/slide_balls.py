"""The giant balls that chase the penguin on the belly slide (assets/models/slide_balls.glb; docs/references/slide_moments.jpg, bottom left): every
climate but the cave has its own, radius 1, the face looks at -Y and once more at +Y, because they roll. Also Ledge (where the ball waits, its top at 3.2)
and Bump (a small drift that slows down). scripts/world/slide/moments/chase.gd. Usage: tools/blender/build.sh slide_balls.py"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
from site_clay import SNOW, TAU, Clay, made, reset, smooth  # noqa: E402


def mix(a, b, t):
    pa, pb = ([int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in (a, b))
    return "#" + "".join("%02x" % round(p + (q - p) * t) for p, q in zip(pa, pb))


def near(d, spots):
    """The nearest spot and how deep inside of it: spots = [(x, y, z, size)], directions."""
    best, deep = 0, -9.0
    for i, (x, y, z, r) in enumerate(spots):
        far = math.sqrt(x * x + y * y + z * z)
        away = math.acos(max(-1.0, min(1.0, (d[0] * x + d[1] * y + d[2] * z) / far)))
        if 1 - away / r > deep:
            best, deep = i, 1 - away / r
    return best, deep


def even(many, size, shift=0.0):
    """Spots all over a ball."""
    all_ = []
    for i in range(many):
        z = 1 - 2 * (i + 0.5) / many
        a = i * 2.39996 + shift
        r = math.sqrt(1 - z * z)
        all_.append((r * math.cos(a), r * math.sin(a), z, size * (0.75 + 0.5 * ((i * 7) % 5) / 4)))
    return all_


def skin(c, color, bump=lambda d: 1.0, around=32, rings=18, kind="soft", glow=None):
    """color(direction) and bump(direction) = how far out."""
    def at(i, k):
        t, a = math.pi * i / rings, TAU * (k % around) / around
        d = (math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), -math.cos(t))
        return d, bump(d)

    def normal(i, k):
        d, _ = at(i, k)
        if i in (0, rings):
            return d
        (e, r), (f, s) = at(i, k - 1), at(i, k + 1)
        (g, u), (h, v) = at(i - 1, k), at(i + 1, k)
        p = [f[j] * s - e[j] * r for j in range(3)]
        q = [h[j] * v - g[j] * u for j in range(3)]
        return (p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0])

    for i in range(rings):
        for k in range(around):
            corners = [(i, k), (i, k + 1), (i + 1, k + 1), (i + 1, k)]
            if i == 0:
                corners = corners[1:]
            if i == rings - 1:
                corners = [corners[0], corners[1], corners[2]] if i else corners
            points, colors, normals = [], [], []
            for j in corners:
                d, r = at(*j)
                points.append([x * r for x in d])
                colors.append(color(d))
                normals.append(normal(*j))
            middle = [sum(p[j] for p in points) for j in range(3)]
            c.face(points, colors, normals=normals, out=middle, kind=glow(middle) if glow else kind)


def dot(c, d, size, color, out=1.005, wild=0.0):
    """A round spot that lies on the ball; size = its angle."""
    far = math.sqrt(sum(x * x for x in d))
    d = [x / far for x in d]
    a = (-d[1], d[0], 0.0) if abs(d[2]) < 0.95 else (1.0, 0.0, 0.0)
    far = math.sqrt(sum(x * x for x in a))
    a = [x / far for x in a]
    b = (d[1] * a[2] - d[2] * a[1], d[2] * a[0] - d[0] * a[2], d[0] * a[1] - d[1] * a[0])
    n = 14
    for ring in range(2):
        for k in range(n):
            points = []
            for r, j in ((ring / 2, k), (ring / 2, k + 1), ((ring + 1) / 2, k + 1), ((ring + 1) / 2, k)):
                t = TAU * (j % n) / n
                w = r * size * (1 + wild * math.sin(3 * t + d[0] * 9))
                points.append([(d[i] * math.cos(w) + (a[i] * math.cos(t) + b[i] * math.sin(t)) * math.sin(w)) * out for i in range(3)])
            points = points if ring else [points[0], points[2], points[3]]
            c.face(points, color, normals=points, out=d)


def stripes(c, color, twist, around=40, rings=18):
    """A ball with its poles at the sides; color(ring, stripe) of a whole face, twist = how far the stripes wind round it."""
    def at(i, k):
        t = math.pi * i / rings
        a = TAU * k / around + twist * i / rings
        return (-math.cos(t), math.sin(t) * math.cos(a), math.sin(t) * math.sin(a))
    for i in range(rings):
        for k in range(around):
            points = [at(i, k), at(i, k + 1), at(i + 1, k + 1), at(i + 1, k)]
            points = points[1:] if i == 0 else points[:3] if i == rings - 1 else points
            c.face(points, color(i, k), normals=points, out=[sum(q[j] for q in points) for j in range(3)])


def face(c, white="#ffffff", dark="#22304a", brow="#5f86b8", cheek="#ffb3b8", mouth="#3a2a4c", tongue="#ff8f94", far=1.0, brows=True, mean=0.0):
    """Two eyes, brows, cheeks and a laughing mouth, at both sides of the ball."""
    for turn in (0.0, math.pi):
        def p(x, z, out=1.0):
            y = -math.sqrt(max(0.02, 1 - x * x - z * z)) * out * far
            x, z = x * far * out, z * far * out
            return (x * math.cos(turn) - y * math.sin(turn), x * math.sin(turn) + y * math.cos(turn), z)
        for s in (-1, 1):
            c.ball(p(0.30 * s, 0.26, 0.955), (0.17, 0.10 if turn == 0 else 0.10, 0.225), white, around=12, rings=8, rot=(0.25 if turn == 0 else -0.25, 0, 0.32 * s if turn == 0 else 0.32 * s))
            c.ball(p(0.275 * s, 0.25, 1.03), (0.095, 0.05, 0.13), dark, around=10, rings=6, rot=(0, 0, 0.3 * s))
            c.ball(p(0.245 * s + 0.03, 0.315, 1.075), (0.033, 0.02, 0.04), "#ffffff", around=6, rings=4)
            if brows:
                c.tube([p(0.17 * s, 0.53 - mean, 1.02), p(0.30 * s, 0.59, 1.02), p(0.43 * s, 0.53 + mean, 1.02)], [0.02, 0.036, 0.02], brow, around=6)
            c.ball(p(0.55 * s, 0.02, 0.985), (0.11, 0.04, 0.07), cheek, around=8, rings=4, rot=(0, 0, 0.6 * s))
        n = 12
        low, high = [], []
        for k in range(n + 1):
            x = -0.34 + 0.68 * k / n
            t = 1 - (x / 0.34) ** 2
            high.append((x, -0.10 - 0.05 * t))
            low.append((x, -0.10 - 0.36 * math.sqrt(max(t, 0))))
        for k in range(n):
            red = [(low[j][0], low[j][1] * 0.55 + high[j][1] * 0.45) for j in (k, k + 1)]
            c.face([p(*high[k], 1.012), p(*high[k + 1], 1.012), p(*red[1], 1.012), p(*red[0], 1.012)], mouth, out=p(0, -0.2))
            c.face([p(*red[0], 1.012), p(*red[1], 1.012), p(*low[k + 1], 1.012), p(*low[k], 1.012)], tongue, out=p(0, -0.2))


def snow():
    c = Clay()
    lumps = even(26, 0.42)
    skin(c, lambda d: mix("#cfe4f7", "#ffffff", smooth(-0.3, 0.6, near(d, lumps)[1])), lambda d: 0.97 + 0.05 * smooth(-0.2, 0.9, near(d, lumps)[1]))
    face(c, far=1.02)
    made("Ball", [c.part()])


def egg():
    c = Clay()
    skin(c, lambda d: mix("#f3dcae", "#fff6df", smooth(-0.8, 0.3, d[2])))
    greens = ["#6cc86a", "#46b0a6", "#f2a14a"]
    for i, (x, y, z, r) in enumerate(even(17, 0.24, 0.6)):
        dot(c, (x, y, z), r, greens[i % 3], 1.004 + 0.001 * (i % 3), 0.16)
    face(c, brow="#a98755", far=1.01)
    made("BallDino", [c.part()])


def moon():
    c = Clay()
    skin(c, lambda d: mix("#efbd3c", "#ffe67c", smooth(-0.9, 0.5, d[2])))
    for i, (x, y, z, r) in enumerate(even(17, 0.21, 1.3)):
        dot(c, (x, y, z), r, "#fff3b0", 1.004)
        dot(c, (x, y, z + 0.02), r * 0.78, "#dda62c", 1.010)
    face(c, brow="#c08a20", cheek="#ff9d6b", far=1.01)
    made("BallSpace", [c.part()])


def iron():
    c = Clay()
    skin(c, lambda d: "#ffc83a" if abs(d[0]) < 0.0 else mix("#33384d", "#5d6785", smooth(-0.8, 0.9, d[2])))
    for s in (-1, 1):  # golden bands with rivets
        ring = [(0.66 * s, 0.765 * math.cos(TAU * k / 24), 0.765 * math.sin(TAU * k / 24)) for k in range(24)]
        c.tube(ring, 0.055, "#ffc83a", around=6, closed=True)
        for k in range(8):
            a = TAU * k / 8 + 0.2
            c.ball((0.66 * s, 0.81 * math.cos(a), 0.81 * math.sin(a)), 0.075, "#fff0a8", around=8, rings=5)
    face(c, brow="#ffc83a", dark="#1c2030", cheek="#ff8a7a")
    made("BallPirate", [c.part()])


def puffer():
    c = Clay()
    spots = even(12, 0.26, 0.3)

    def color(d):
        base = mix("#fff1cf", "#ffb63f", smooth(-0.35, 0.15, d[2]))
        return "#f08a2c" if near(d, spots)[1] > 0.1 and d[2] > 0.1 else base
    skin(c, color)
    for x, y, z, _ in even(44, 1.0, 0.9):
        if abs(x) < 0.62 and -0.5 < z < 0.68:
            continue  # the face
        c.stick((x * 0.96, y * 0.96, z * 0.96), (x * 1.20, y * 1.20, z * 1.20), 0.075, "#ffe08a", around=5, end=0.006)
    for s in (-1, 1):
        c.ball((1.05 * s, 0, 0.05), (0.26, 0.05, 0.22), "#ff8f3a", around=8, rings=6)
    face(c, brow="#d0702a")
    made("BallReef", [c.part()])


def night():
    """Dark blue ice with stars that glow inside."""
    c = Clay()
    lumps = even(22, 0.42, 0.4)
    skin(c, lambda d: mix("#3b62c9", "#a7f0e4", smooth(-0.2, 0.9, near(d, lumps)[1] * 0.6 + 0.4 * d[2])), lambda d: 0.98 + 0.03 * smooth(-0.2, 0.9, near(d, lumps)[1]))
    for i, (x, y, z, _) in enumerate(even(30, 1.0, 2.0)):
        if abs(x) < 0.55 and -0.5 < z < 0.66:
            continue
        c.ball((x * 0.99, y * 0.99, z * 0.99), 0.055 + 0.03 * (i % 3), ["#fff6b0", "#8dffcf", "#e6a8ff"][i % 3], around=6, rings=4, kind="glow")
    face(c, brow="#e8fbff", cheek="#ff9fd0")
    made("BallAurora", [c.part()])


def beach():
    c = Clay()
    colors = ["#ff5a4d", "#ffffff", "#3fa8ff", "#ffffff", "#ffd23c", "#ffffff", "#57cf6b", "#ffffff"]
    # the stripes meet at the sides (the axle), so that they turn like a wheel
    stripes(c, lambda i, k: "#ffffff" if i in (0, 17) else colors[((k + 2) // 5) % 8], 0.0)
    face(c)
    made("BallToys", [c.part()])


def sweet():
    c = Clay()
    colors = ["#ff5f9e", "#ffffff", "#ffb3d4", "#ffffff"]
    stripes(c, lambda i, k: colors[(k // 4) % 4], 2.6)
    face(c, brow="#c2387a", cheek="#ff8a5c")
    made("BallCandy", [c.part()])


def pumpkin():
    c = Clay()

    def rib(d):
        return abs(math.sin(5 * math.atan2(d[1], d[0])))
    flat = lambda d: 1 - abs(d[2]) ** 3
    skin(c, lambda d: mix("#d8641c", "#ffa53a", rib(d) * flat(d) + 0.3 * (1 - flat(d))), lambda d: (0.93 + 0.09 * rib(d) * flat(d)) * (1 - 0.10 * abs(d[2]) ** 4), around=60, rings=16)
    c.tube([(0, 0, 0.86), (0.03, 0.02, 1.02), (0.12, 0.05, 1.14)], [0.15, 0.11, 0.09], "#5d8a3a", around=7)
    for k in range(3):
        a = TAU * k / 3 + 0.5
        c.ball((0.30 * math.cos(a), 0.30 * math.sin(a), 0.90), (0.24, 0.13, 0.05), "#6fae48", around=8, rings=4, rot=(0, 0.25, a))
    for turn in (0.0, math.pi):
        def p(x, z, out=1.03):
            y = -math.sqrt(max(0.02, 1 - x * x - z * z)) * out
            return (x * out * math.cos(turn) - y * math.sin(turn), x * out * math.sin(turn) + y * math.cos(turn), z * out)
        glow = "#fff08a"
        for s in (-1, 1):  # laughing eyes: bows
            top = [(s * 0.33 + 0.17 * math.cos(t), 0.20 + 0.24 * math.sin(t)) for t in [math.pi * k / 8 for k in range(9)]]
            low = [(s * 0.33 + 0.17 * math.cos(t), 0.20 + 0.05 * math.sin(t)) for t in [math.pi * k / 8 for k in range(9)]]
            for k in range(8):
                c.face([p(*top[k]), p(*top[k + 1]), p(*low[k + 1]), p(*low[k])], glow, out=p(s * 0.3, 0.2), kind="glow")
        c.face([p(-0.07, 0.02), p(0.07, 0.02), p(0, 0.15)], glow, out=p(0, 0.1), kind="glow")
        n = 14
        for k in range(n):
            def edge(j, lower):
                x = -0.52 + 1.04 * j / n
                t = 1 - (x / 0.52) ** 2
                if lower:
                    return (x, -0.08 - 0.42 * max(t, 0) ** 0.6)
                tooth = 0.11 if j in (4, 5, 9, 10) else 0.0
                return (x, -0.08 - 0.16 * t - tooth * t)
            c.face([p(*edge(k, False)), p(*edge(k + 1, False)), p(*edge(k + 1, True)), p(*edge(k, True))], glow, out=p(0, -0.2), kind="glow")
    made("BallGhosts", [c.part()])


def ledge():
    """A mound with a hollow for the ball on top; white, the game paints it."""
    c = Clay()
    rows = [(-1.0, 4.3, "#a9c4de"), (0.0, 3.9, "#bcd4ea"), (1.2, 3.2, "#cfe2f3"), (2.3, 2.6, "#e2eefa"), (3.1, 2.2, "#ffffff"), (3.45, 1.85, "#ffffff"), (3.35, 1.3, "#dfeaf6"), (3.2, 0.0, "#cfe0f0")]
    n = 16
    ring = [[(r * (1 + (0.09 * math.sin(k * 2.4 + i * 1.7) if 0 < i < 5 else 0.0)) * math.cos(TAU * k / n), r * (1 + (0.09 * math.sin(k * 2.4 + i * 1.7) if 0 < i < 5 else 0.0)) * math.sin(TAU * k / n), z) for k in range(n)] for i, (z, r, _) in enumerate(rows)]
    for i in range(len(rows) - 1):
        for k in range(n):
            j = (k + 1) % n
            points = [ring[i][k], ring[i][j], ring[i + 1][j], ring[i + 1][k]]
            colors = [rows[i][2], rows[i][2], rows[i + 1][2], rows[i + 1][2]]
            if i == len(rows) - 2:
                points, colors = points[:3], colors[:3]
            a = TAU * (k + 0.5) / n
            c.face(points, colors, out=(math.cos(a), math.sin(a), 0.6) if i < 5 else (0, 0, 1))
    made("Ledge", [c.part()])


def bump():
    c = Clay()
    for x, y, r, h in ((0, 0, 0.78, 0.62), (-0.78, 0.1, 0.62, 0.48), (0.80, -0.05, 0.66, 0.50), (0.35, -0.45, 0.5, 0.36), (-0.4, -0.42, 0.5, 0.34)):
        c.ball((x, y, 0.0), (r, r * 0.9, h), lambda i, k: ["#8fb6dc", "#b9d4ee", "#e4f0fb", "#ffffff", "#ffffff"][min(i, 4)], around=12, rings=5, low=0.45)
    made("Bump", [c.part()])


reset()
for one in (snow, egg, moon, iron, puffer, night, beach, sweet, pumpkin, ledge, bump):
    one()
shapes.export("slide_balls")
