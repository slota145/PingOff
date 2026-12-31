"""The places behind the gates of the forks on the belly slide, second half: an ice palace, a cardboard box, an old mine, a chocolate factory and the hall
of a castle (docs/references/slide_inside_2.jpg, slide_gates.jpg). See slide_inside.py. Usage: tools/blender/build.sh "slide_inside_2.py candy" """
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inside_kit import *  # noqa: E402,F401,F403


def gothic(w, h, foot, wall, n=6):
    """A profile with straight walls and a pointed roof."""
    left = [(-w, foot), (-w, (foot + wall) / 2), (-w, wall)]
    for k in range(1, n + 1):
        t = k / n
        left.append((-w * (1 - t) ** 0.95 * (1 + 0.32 * t * (1 - t) * 2), wall + (h - wall) * math.sin(t * math.pi / 2) ** 0.92))
    return left + [(-x, z) for x, z in left[-2::-1]]


def pointed(w, low, high, n=6):
    """A window or door with a pointed top."""
    spring = high - w * 1.5
    side = [(w * math.cos(t * math.pi / 2) ** 1.0 if t < 1 else 0.0, spring + (high - spring) * math.sin(t * math.pi / 2) ** 0.85 if t else spring) for t in [k / n for k in range(n + 1)]]
    return [(-w, low), (w, low)] + side + [(-x, z) for x, z in side[-2::-1]]


# --- aurora: a palace of ice ---

def aurora_glass(c, w, low, high, y, seed):
    """A window: the night with green and violet light."""
    n = 6
    for i in range(n):
        for j in range(8):
            x0, x1 = -w + 2 * w * i / n, -w + 2 * w * (i + 1) / n
            z0, z1 = low + (high - low) * j / 8, low + (high - low) * (j + 1) / 8

            def top(x):
                return low + (high - low) * (1 - 0.34 * (abs(x) / w) ** 1.6)

            def tone(x, z):
                t = (z - low) / (high - low)
                wave = 0.42 + 0.16 * math.sin(3 * x + seed) + 0.1 * math.sin(7 * x + 2 * seed)
                c_ = mix("#1a2a6a", "#3a2f8c", t)
                c_ = mix(c_, "#4af0a8", max(0, 1 - abs(t - wave) / 0.22))
                return mix(c_, "#c45af0", 0.9 * max(0, 1 - abs(t - wave - 0.26) / 0.2))
            q = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
            if z0 >= max(top(x0), top(x1)):
                continue
            q = [(x, min(z, top(x))) for x, z in q]
            c.face([(x, y, z) for x, z in q], [tone(x, z) for x, z in q], out=(0, -1, 0), kind="glow")


def palace_hall(b):
    lamps = [((0, 6, 6.6), "#ffe9b0", 6.5)] if not b else [((0, 6, 9), "#b0a0ff", 4.0)]
    c = Room(lamps, 0.12)
    prof = gothic(8.4, 10.6, -3.0, 4.6)
    shell(c, prof, lambda i, j: ("#8fd0f4", "#7cc0ec", "#a4dcf8")[(i + 2 * j) % 3], 4)
    skin(c, prof, lambda i, j: ("#c4ecff", "#a8dcf8")[(i + j) % 2], 0.6, -7.0)
    ribs(c, prof, (-0.0, 6.0), 0.7, 0.9, "#d8f4ff", "#7cbce6")
    for i in range(8):  # a floor like a mirror
        for j in range(6):
            x0, y0 = -8.4 + i * 2.1, j * 2
            t = lot(i, j, 5 + b)
            col = [mix("#4aa0dc", "#8fe4f4", (0.2 + 0.6 * t + 0.25 * math.sin(i + j))), mix("#3f8fd0", "#a4f0f0", t)]
            c.face([(x0, y0, -2.9), (x0 + 2.1, y0, -2.9), (x0 + 2.1, y0 + 2, -2.9), (x0, y0 + 2, -2.9)], [col[0], col[1], col[0], col[1]], out=(0, 0, 1))
    for s in (-1, 1):
        for y in (0.45, 6.45):  # columns
            c.m = Matrix.Translation((s * 7.3, y, 0))
            c.lathe([(0.95, -3), (0.95, -2.5), (0.70, -2.2), (0.58, -1.8), (0.52, 3.4), (0.62, 3.9), (0.95, 4.3), (0.95, 4.8)], ["#c8eeff", "#e4f8ff", "#a4dcf8", "#b4e4fb", "#c8eeff", "#e4f8ff", "#c8eeff"], 8, sharp=20)
            c.at()
        c.on_wall(s, 8.25, 3.45, 0)
        aurora_glass(c, 1.7, -1.2, 4.3, -0.02, 1.0 + s + b)
        outline = pointed(1.95, -1.4, 4.75)
        c.block(outline, -0.35, 0.1, "#e4f8ff", "#9ad4f4", back=False, holes=[pointed(1.62, -1.15, 4.25)])
        c.box((0, -0.12, 1.2), (0.12, 0.16, 5.6), "#e4f8ff", 0)
        c.box((0, -0.12, 1.3), (3.2, 0.16, 0.12), "#e4f8ff", 0)
        c.on_wall(s, 8.25, 9.45, 0)
        aurora_glass(c, 1.7, -1.2, 4.3, -0.02, 2.6 + s + b)
        c.block(outline, -0.35, 0.1, "#e4f8ff", "#9ad4f4", back=False, holes=[pointed(1.62, -1.15, 4.25)])
        c.box((0, -0.12, 1.2), (0.12, 0.16, 5.6), "#e4f8ff", 0)
        c.box((0, -0.12, 1.3), (3.2, 0.16, 0.12), "#e4f8ff", 0)
        c.at()
        x = s * (5.7 if b else 6.2)
        for k, (dx, dy, z) in enumerate(((0, 0, 1.7), (0.6 * s, 0.5, 1.2), (-0.3, -0.6, 1.0))):
            gem(c, (x + dx, 3.4 + dy + 4 * b * (s + 1) / 2, -2.95), z, ("#6ad4ff", "#a08cff", "#7af0e0")[(k + b) % 3], lean=(0.2 * (k - 1), 0.25 * s * (k != 0)))
        c.snow((s * 6.6, 9.0, -2.9), (1.5, 1.2, 0.5), s + b)
    c.lathe([(0.9, -3), (0.6, -2.5), (0.55, -0.8)], "#b4e4fb", 8, sharp=20)
    c.faces[-24 - 0:] = c.faces[-24:]
    return c


def chandelier():
    """Hangs from 0 downwards."""
    c = Room()
    c.tube([(0, 0, 1.9), (0, 0, 0)], 0.05, "#c8eeff", 5)
    c.lathe([(0.0, -2.3), (0.18, -2.0), (0.10, -1.7), (0.42, -1.3), (0.30, -0.9), (0.12, -0.5), (0.22, -0.2), (0.0, 0.05)], ["#e8fbff", "#a4e4ff", "#d8f6ff", "#b4ecff", "#e8fbff", "#c0f0ff", "#ffffff"], 8, sharp=10, kind="glow")
    for r, z, n in ((1.55, -1.25, 10), (0.95, -0.6, 7)):
        c.tube([(r * math.cos(TAU * k / 20), r * math.sin(TAU * k / 20), z) for k in range(20)], 0.07, "#a4dcf8", 5, closed=True)
        for k in range(n):
            a = TAU * k / n
            x, y = r * math.cos(a), r * math.sin(a)
            c.stick((x, y, z), (x, y, z + 0.34), 0.07, "#ffffff", 6)
            c.ball((x, y, z + 0.48), (0.08, 0.08, 0.16), "#ffe08a", 6, 5, kind="glow")
            c.lathe([(0, -0.5), (0.09, -0.3), (0, -0.05)], ("#c8f4ff", "#e0c8ff")[k % 2], 4, kind="glow", sharp=10)
            fix = Matrix.Translation((x, y, z))
            c.faces[-8:] = [([fix @ p for p in f[0]],) + f[1:] for f in c.faces[-8:]]
            c.tube([(x, y, z), (x * 0.5, y * 0.5, z + 0.15), (0, 0, z + 0.75)], 0.03, "#d8f6ff", 4, caps=False)
    return c


def spire(c, x, y, z0, z1, r, tip, col="#b4e4fb"):
    c.at((x, y, 0))
    c.lathe([(r * 1.2, z0), (r * 1.2, z0 + 0.8), (r, z0 + 1.1), (r * 0.95, z1 - 0.9), (r * 1.25, z1 - 0.5), (r * 1.25, z1), (r * 1.05, z1), (0.0, z1 + tip)], ["#d8f4ff", "#e8faff", col, "#c8eeff", "#e8faff", "#d8f4ff", "#7cc8f4"], 8, sharp=15)
    c.at()


def palace_gate():
    c = Room()
    c.inside = False
    hole = door(6.2, -1.8, 7.6, 14, True)
    c.block([(-10.2, -8), (10.2, -8), (10.2, 5.4), (8.4, 6.4), (0, 12.6), (-8.4, 6.4), (-10.2, 5.4)], 0, 1.2, "#a8dcf8", "#7cbce6", holes=[hole])
    pts = hole[2:]
    for ring, (r0, r1, out, col) in enumerate(((1.0, 1.10, 0.9, "#e8faff"), (1.11, 1.22, 0.5, "#8fd0f4"))):
        for k in range(len(pts) - 1):
            q = [(p[0] * r, 1 + (p[1] - 1) * r) for p, r in ((pts[k], r0), (pts[k + 1], r0), (pts[k + 1], r1), (pts[k], r1))]
            c.block(q, -out, 0.1, col, "#7cbce6", back=False, bevel=0.06)
    for s in (-1, 1):
        c.box((s * 6.75, -0.4, 0.2), (0.95, 0.9, 4.4), "#e8faff", 0.12)
        spire(c, s * 8.3, -0.7, -8, 8.6, 1.25, 4.2)
        spire(c, s * 11.0, 0.2, -8, 4.4, 1.0, 3.2, "#a4dcf8")
        spire(c, s * 4.6, 0.4, 7.4, 10.8, 0.55, 2.2, "#a4dcf8")
        for z in (2.0, 5.2):
            c.m = Matrix.Translation((s * 8.3, -1.95, z))
            c.plate(pointed(0.36, -0.8, 0.9, 4), y=0, color="#8c7cff" if z > 3 else "#5af0c0", kind="glow")
            c.at()
        c.tube([(s * 8.0, -0.3, 7.2), (0, -0.3, 13.2)], 0.38, "#e8faff", 6)
        c.snow((s * 8.6, -1.6, -3.2), (3.0, 1.8, 0.9), s, 12)
        for k in range(3):
            gem(c, (s * (6.9 + k * 1.1), -2.4 - 0.3 * k, -3.0), 1.6 - 0.35 * k, ("#6ad4ff", "#a08cff", "#7af0e0")[k], lean=(-0.2, 0.2 * s * (k - 1)))
    spire(c, 0, 0.2, 11.6, 13.4, 0.8, 3.4)
    c.m = Matrix.Translation((0, -0.12, 9.9))
    c.block(star(0, 0, 1.0, 0, 6, 0.4), -0.35, 0.0, "#ffffff", "#8fd0f4", back=False, bevel=0.05)
    c.at()
    return c


def aurora():
    return {"Hall": palace_hall(False), "HallB": palace_hall(True), "Gate": palace_gate(), "Chandelier": chandelier()}, [
        ["Chandelier", (k + 0.5) / 6, 0, 8.7, 0, "swing", 1.0] for k in range(6)]


# --- toys: a cardboard box ---

CARD, CARD_LOW, CARD_EDGE = "#cf9a62", "#b8824c", "#e6bd8a"
CRAYON = ["#e2574c", "#3f8fe0", "#ffce3a", "#58b85a", "#9a5ad0", "#ff8ac0"]


def doodle(c, y, kind, x, z, r, col, turn=0.0):
    """A drawing in crayon on a plate at y that looks at -Y: only lines."""
    w = r * 0.09 + 0.03
    if kind == "star":
        pts = [(x + r * math.sin(turn + TAU * 2 * k / 5), z + r * math.cos(turn + TAU * 2 * k / 5)) for k in range(6)]
    elif kind == "moon":
        pts = [(x + r * math.cos(t), z + r * math.sin(t)) for t in [0.9 + 4.4 * k / 12 for k in range(13)]] + [(x + r * 0.55 * math.cos(t) + r * 0.42, z + r * 0.72 * math.sin(t)) for t in [5.0 - 3.7 * k / 9 for k in range(10)]]
    elif kind == "cloud":
        pts = [(x + r * (1.1 + 0.22 * abs(math.sin(2.5 * t))) * math.cos(t), z + r * (0.55 + 0.2 * abs(math.sin(2.5 * t))) * math.sin(t)) for t in [TAU * k / 30 for k in range(31)]]
    elif kind == "sun":
        pts = [(x + r * 0.55 * math.cos(t), z + r * 0.55 * math.sin(t)) for t in [TAU * k / 14 for k in range(15)]]
        for k in range(8):
            a = TAU * k / 8
            doodle(c, y, "line", x + 0.7 * r * math.cos(a), z + 0.7 * r * math.sin(a), r * 0.35, col, a)
    elif kind == "line":
        pts = [(x, z), (x + r * math.cos(turn), z + r * math.sin(turn))]
        w = 0.05
    elif kind == "swirl":
        pts = [(x + r * t * math.cos(14 * t), z + r * t * math.sin(14 * t)) for t in [k / 26 for k in range(27)]]
    elif kind == "fish":
        pts = [(x + r * math.cos(t) * 0.8, z + r * 0.45 * math.sin(t)) for t in [0.35 + 5.6 * k / 14 for k in range(15)]] + [(x + r * 1.3, z + r * 0.4), (x + r * 1.3, z - r * 0.4), (x + r * 0.75, z + r * 0.15)]
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        d = math.hypot(x1 - x0, z1 - z0) or 1
        nx, nz = -(z1 - z0) / d * w, (x1 - x0) / d * w
        c.face([(x0 + nx, y, z0 + nz), (x0 - nx, y, z0 - nz), (x1 - nx, y, z1 - nz), (x1 + nx, y, z1 + nz)], col, out=(0, -1, 0))


def box_hall(b):
    c = Room([((-5.6, 3, 5.5), "#fff0b0", 5.0), ((5.6, 9, 5.5), "#fff0b0", 5.0)], 0.20)
    prof = [(-8.4, -3), (-8.4, 0), (-8.4, 3), (-8.4, 6.2), (-5.6, 7.6), (-2.8, 8.4), (0, 9.0), (2.8, 8.4), (5.6, 7.6), (8.4, 6.2), (8.4, 3), (8.4, 0), (8.4, -3)]
    shell(c, prof, lambda i, j: (CARD, "#c99258")[(j // 3 + (i > 5)) % 2], 6)
    skin(c, prof, lambda i, j: CARD if i % 2 else "#c89058", 0.5, -5.0)
    ground(c, 8.5, -2.95, lambda i, j: ("#c48c54", "#cc9660")[(i // 2 + j // 3) % 2], 6, 6)
    for s in (-1, 1):  # wavy edges where the pieces of cardboard meet, and tape
        for y in (0.0, 6.0):
            c.box((s * 8.3, y + 0.14, 1.6), (0.22, 0.28, 9.2), CARD_EDGE, 0)
        for k in range(8):
            c.box((s * 8.2, 0.14, -2.4 + k * 1.15), (0.1, 0.24, 0.16), CARD_LOW, 0)
        c.on_wall(s, 8.36, 3.2, 0)
        for i, kind in enumerate((("star", "moon", "fish", "swirl"), ("sun", "cloud", "star", "star"))[(b + (s > 0)) % 2]):
            x, z, r = ((-2.0, 4.4, 0.7), (1.7, 3.6, 0.8), (-1.0, 1.6, 0.8), (1.8, 0.7, 0.6))[i]
            doodle(c, -0.02, kind, x, z, r, CRAYON[(i * 2 + b + (s > 0)) % 6], 0.3 * i)
        c.on_wall(s, 8.36, 9.2, 0)
        for i, kind in enumerate((("cloud", "star", "sun", "fish"), ("moon", "swirl", "star", "cloud"))[(b + (s > 0)) % 2]):
            x, z, r = ((-1.6, 4.0, 0.8), (2.0, 4.6, 0.6), (1.4, 1.6, 0.8), (-1.9, 1.0, 0.7))[i]
            doodle(c, -0.02, kind, x, z, r, CRAYON[(i + 3 + 2 * b + (s > 0)) % 6], 0.2 * i)
        c.at()
        # round holes: daylight comes in
        c.on_wall(s, 8.36, 6.2 + 1.5 * s, 3.4)
        c.plate(disc(0, 0, 0.85, 16), y=-0.06, color="#fffbe6", kind="glow")
        c.wall(disc(0, 0, 0.98, 16), -0.05, 0, CARD_EDGE)
        ring = disc(0, 0, 0.98, 16)
        c.plate(ring, [disc(0, 0, 0.84, 16)], -0.05, CARD_EDGE)
        c.at()
        c.whole = 6 - 3 * s
        c.m = Matrix.Translation((s * 4.2, 6 - 3 * s, 7.92)) @ Matrix.Rotation(s * 0.38, 4, "Y") @ Matrix.Rotation(-math.pi / 2, 4, "X")
        c.plate(disc(0, 0, 0.75, 14), y=0.02, color="#fffbe6", out=(0, 1, 0), kind="glow")
        c.plate(disc(0, 0, 0.75, 14), y=-0.02, color="#fffbe6", kind="glow")
        c.at()
    c.box((0, 6, 8.88), (1.6, 12, 0.05), "#ecd9a8", 0)  # tape
    blocks = ["#e2574c", "#3f8fe0", "#ffce3a", "#58b85a"]
    for k in range(3):  # building blocks carry the ice
        c.box((0.05 * (k - 1), 6, -2.6 + k * 0.72), (1.3 - 0.1 * k, 0.9, 0.68), blocks[(k + b) % 4], 0.05)
    s = 1 if b else -1
    for x, y, z, w, col in ((s * 5.6, 1.6, 0, 1.0, 0), (s * 6.8, 1.7, 0, 1.0, 1), (s * 6.2, 1.65, 1, 1.0, 2), (-s * 6.6, 9.8, 0, 1.2, 3), (-s * 5.5, 10.3, 0, 0.9, 0)):
        c.box((x, y, -2.45 + z), (w, w, w), blocks[col], 0.07)
        c.at((x, y - w / 2 - 0.012, -2.45 + z))
        c.plate(star(0, 0, w * 0.3), y=0, color="#fff6de")
        c.at()
    c.at((s * 6.7, 10.0, -2.9), (0, 0, 0.3 * s))  # a brick with studs
    c.box((0, 0, 0.45), (2.0, 1.2, 0.9), blocks[1 + b], 0.05)
    for i in range(3):
        for j in range(2):
            c.lathe([(0.2, 0.9), (0.2, 1.08), (0.0, 1.08)], blocks[1 + b], 8)
            fix = c.m @ Matrix.Translation((-0.62 + i * 0.62, -0.28 + j * 0.56, 0)) @ c.m.inverted()
            c.faces[-16:] = [([fix @ p for p in f[0]],) + f[1:] for f in c.faces[-16:]]
    c.at()
    return c


def card_castle():
    c = Room()
    for x in (-1.5, 1.5):
        for y in (-1.1, 1.1):
            c.box((x, y, 1.6), (0.9, 0.9, 3.2), CARD, 0.02, CARD_EDGE)
            c.at((x, y, 0))
            c.lathe([(0.78, 3.2), (0.0, 4.6)], "#b8824c", 4, sharp=5)
            c.at()
    c.box((0, 0, 1.1), (3.0, 2.2, 2.2), "#d8a56c", 0.02, CARD_EDGE)
    c.box((0, 0.2, 2.7), (1.2, 1.2, 3.0), CARD, 0.02, CARD_EDGE)
    c.at((0, 0.2, 0))
    c.lathe([(1.0, 4.2), (0.0, 5.8)], "#b8824c", 4, sharp=5)
    c.at()
    c.stick((0, 0.2, 5.6), (0, 0.2, 6.6), 0.04, "#8a5c34", 5)
    for o in (-1, 1):
        c.face([(0, 0.2, 6.6), (0.75, 0.2, 6.35), (0, 0.2, 6.1)], "#e2574c", out=(0, o, 0))
    for k in range(4):
        c.box((-0.75 + k * 0.5, -1.05, 2.33), (0.28, 0.18, 0.3), CARD_EDGE, 0)
    c.plate(arch(-0.55, 0, 0.55, 1.4, 6), y=-1.115, color="#6a4424")
    for x in (-1.5, 1.5):
        c.plate(arch(x - 0.16, 1.7, x + 0.16, 2.4, 4), y=-1.565, color="#6a4424")
    c.plate(arch(-0.2, 2.8, 0.2, 3.6, 4), y=-0.42, color="#6a4424")
    c.at((0, -1.12, 0))
    doodle(c, 0, "star", 1.0, 1.4, 0.3, "#3f8fe0")
    c.at()
    return c


def bear():
    c = Room()
    fur, light = "#c08a52", "#ead0a4"
    c.ball((0, 0, 0.9), (0.85, 0.72, 0.95), fur, 12, 8)
    c.ball((0, -0.38, 0.85), (0.52, 0.42, 0.62), light, 10, 7)
    c.ball((0, -0.08, 2.2), (0.78, 0.68, 0.70), fur, 12, 8)
    c.ball((0, -0.62, 2.02), (0.34, 0.26, 0.26), light, 9, 6)
    c.ball((0, -0.87, 2.12), (0.12, 0.08, 0.09), "#3a2418", 7, 5)
    for s in (-1, 1):
        c.ball((s * 0.58, 0, 2.78), (0.28, 0.16, 0.28), fur, 9, 6)
        c.ball((s * 0.58, -0.09, 2.78), (0.17, 0.12, 0.17), light, 8, 5)
        c.ball((s * 0.27, -0.66, 2.34), 0.08, "#2a1a12", 7, 5)
        c.ball((s * 0.62, -0.75, 0.32), (0.34, 0.62, 0.34), fur, 9, 6)
        c.ball((s * 0.62, -1.33, 0.34), (0.22, 0.08, 0.22), light, 8, 5)
        c.ball((s * 0.92, -0.25, 1.35), (0.26, 0.32, 0.56), fur, 9, 6, rot=(-0.5, s * -0.4, 0))
    c.box((0, -0.62, 1.60), (0.5, 0.12, 0.22), "#e2574c", 0.05)
    return c


def toy_train():
    """Along Y."""
    c = Room()
    for k, (col, l) in enumerate((("#3f8fe0", 1.3), ("#e2574c", 1.1), ("#58b85a", 1.1))):
        y = k * 1.65
        c.box((0, y, 0.42), (0.9, l, 0.25), "#a8713f", 0.04)
        if k == 0:
            c.tube([(0, y - 0.65, 0.85), (0, y + 0.2, 0.85)], 0.34, col, 12)
            c.box((0, y + 0.4, 1.05), (0.8, 0.5, 0.95), "#ffce3a", 0.05)
            c.box((0, y + 0.4, 1.6), (0.95, 0.65, 0.12), "#e2574c", 0.03)
            c.at((0, y - 0.4, 0))
            c.lathe([(0.12, 1.1), (0.12, 1.45), (0.2, 1.6), (0.2, 1.7)], "#e2574c", 8)
            c.at()
        else:
            c.box((0, y, 0.75), (0.85, l * 0.95, 0.5), col, 0.05)
            for i in range(3):
                c.ball((0.2 * (i - 1), y - 0.3 + 0.3 * i, 1.05), 0.26, CRAYON[(i + k) % 6], 8, 6)
        for sy in (-1, 1):
            for sx in (-1, 1):
                c.tube([(sx * 0.46, y + sy * l * 0.32, 0.3), (sx * 0.58, y + sy * l * 0.32, 0.3)], 0.28, "#ffce3a", 10)
    return c


def box_gate():
    c = Room()
    c.inside = False
    hole = [(-6.6, -1.8), (6.6, -1.8), (6.6, 7.3), (-6.6, 7.3)]
    c.block([(-9.4, -6), (9.4, -6), (9.4, 9.0), (-9.4, 9.0)], 0, 0.6, CARD, CARD_EDGE, holes=[hole])
    for s in (-1, 1):  # flaps
        c.m = Matrix.Translation((s * 9.3, 0, 1.4)) @ Matrix.Rotation(-s * 0.6, 4, "Z") @ Matrix.Translation((s * 1.4, 0, 0))
        c.box((0, 0, 0), (2.8, 0.22, 14.4), "#d8a56c", 0.0, CARD_EDGE)
        for y, o in ((-0.125, 1),):
            for i in range(4):
                doodle(c, y, ("star", "moon", "star", "swirl")[i], (-0.3, 0.3, -0.2, 0.3)[i], 5.0 - i * 2.4, 0.75, CRAYON[(i + (s > 0) * 3) % 6], i * 0.3)
        for k in range(11):
            c.box((s * 1.41, 0, -6.6 + k * 1.3), (0.04, 0.16, 0.6), CARD_LOW, 0)
        c.at()
        doodle(c, -0.02, "star", s * 8.0, 5.6, 0.8, CRAYON[0 if s < 0 else 1])
        doodle(c, -0.02, "moon" if s < 0 else "sun", s * 8.0, 2.8, 0.85, CRAYON[2 if s < 0 else 2])
        doodle(c, -0.02, "swirl" if s < 0 else "fish", s * 8.0, 0.0, 0.75, CRAYON[4 if s < 0 else 5])
        doodle(c, -0.02, "star", s * 8.0, -2.6, 0.7, CRAYON[3 if s < 0 else 0], 0.4)
    c.m = Matrix.Translation((0, 0, 9.0)) @ Matrix.Rotation(-0.85, 4, "X") @ Matrix.Translation((0, 0, 1.9))
    c.box((0, 0, 0), (18.6, 0.22, 3.8), "#d8a56c", 0, CARD_EDGE)
    for i in range(5):
        doodle(c, -0.125, ("star", "cloud", "sun", "star", "moon")[i], -7.2 + i * 3.6, 0, 1.0, CRAYON[(i * 2) % 6 if i != 2 else 2], i * 0.3)
    c.at()
    c.box((0, -0.06, 8.3), (2.2, 0.06, 1.4), "#ecd9a8", 0)
    return c


def toys():
    return {"Hall": box_hall(False), "HallB": box_hall(True), "Gate": box_gate(), "Castle": card_castle(), "Bear": bear(), "Train": toy_train()}, [
        ["Castle", 0.20, 6.0, -2.95, -0.5, "", 1.0], ["Bear", 0.09, -6.3, -2.95, 0.6, "", 1.1], ["Train", 0.36, -6.0, -2.95, 0, "roll", 1.1], ["Bear", 0.42, 6.4, -2.95, -0.6, "", 1.2],
        ["Castle", 0.58, -6.0, -2.95, 0.5, "", 1.05], ["Train", 0.71, 6.1, -2.95, 0, "roll", 1.1], ["Bear", 0.78, -6.4, -2.95, 0.6, "", 1.25], ["Bear", 0.94, 6.3, -2.95, -0.6, "", 1.1]]


# --- cave: an old mine ---

STONE = ["#6a5f5e", "#5a5152", "#776a66", "#645a58", "#706260"]
TIMBER = ["#9a6a3c", "#8a5c32", "#a87646"]
GEMS = ["#4ac0ff", "#ff5ac0", "#6af08a", "#ffb43a", "#a87aff", "#ff6a5a"]


def cart_body(c, seed=0):
    """A cart full of gems, along Y, wheels on 0."""
    for a, b, col in ((0.75, 1.0, "#7a5230"),):
        lo, hi = 0.45, 1.35
        p = [(-0.62, -0.85), (0.62, -0.85), (0.62, 0.85), (-0.62, 0.85)]
        q = [(-0.9, -1.15), (0.9, -1.15), (0.9, 1.15), (-0.9, 1.15)]
        for k in range(4):
            m = (k + 1) % 4
            for t in range(3):
                f = lambda u, k: (p[k][0] + (q[k][0] - p[k][0]) * u, p[k][1] + (q[k][1] - p[k][1]) * u, lo + (hi - lo) * u)
                c.face([f(t / 3, k), f(t / 3, m), f((t + 1) / 3, m), f((t + 1) / 3, k)], TIMBER[t], out=(p[k][0] + p[m][0], p[k][1] + p[m][1], 0))
            c.tube([(q[k][0], q[k][1], hi), (q[m][0], q[m][1], hi)], 0.08, "#5a5e66", 5)
            c.tube([(p[k][0], p[k][1], lo), (q[k][0], q[k][1], hi)], 0.08, "#5a5e66", 5)
        c.face([(-0.88, -1.1, 1.22), (0.88, -1.1, 1.22), (0.88, 1.1, 1.22), (-0.88, 1.1, 1.22)], "#4a3828", out=(0, 0, 1))
    c.box((0, 0, 0.42), (1.0, 1.9, 0.14), "#5a5e66", 0.02)
    for x in (-1, 1):
        for y in (-1, 1):
            c.tube([(x * 0.52, y * 0.6, 0.28), (x * 0.66, y * 0.6, 0.28)], 0.28, "#3e4248", 10)
            c.ball((x * 0.67, y * 0.6, 0.28), 0.09, "#9aa0aa", 6, 4)
    for k in range(9):
        gem(c, (-0.5 + 0.5 * (k % 3), -0.7 + 0.7 * (k // 3), 1.15), 0.55 + 0.15 * lot(k, seed), GEMS[(k * 5 + seed) % 6], lean=(0.5 * (lot(k, 3) - 0.5), 0.7 * (lot(k, 7) - 0.5)), turn=k)


def mine_hall(b):
    s = 1 if b else -1
    lamps = [((-6.2, 0.6, 3.4), "#ffb040", 6.0), ((6.2, 6.6, 3.4), "#ffb040", 6.0), ((s * 6.8, 4.2, -2.2), GEMS[b], 3.4)]
    c = Room(lamps, 0.22)
    prof = [(-8.0, -3.4), (-8.6, -1.6), (-8.5, 0.3), (-8.2, 2.3), (-8.3, 4.2), (-7.6, 5.9), (-6.2, 7.1), (-3, 7.9), (0, 8.1), (3, 7.9), (6.2, 7.1), (7.6, 5.9), (8.3, 4.2), (8.2, 2.3), (8.5, 0.3), (8.6, -1.6), (8.0, -3.4)]
    shell(c, prof, lambda i, j: STONE[int(lot(i, int(j * 2), 9 + b) * 5)], 7, 1.1, True, 14 + b)
    skin(c, prof, lambda i, j: STONE[(i * 2 + j) % 5], 0.9, -5.0)
    ground(c, 8.8, -3.1, lambda i, j: ("#7a6048", "#866a50", "#725a44")[int(lot(i, j, 3 + b) * 3)], 9, 7, 0.3)
    for y in (0.6, 6.6):  # timber
        for x in (-1, 1):
            c.box((x * 7.0, y, 1.5), (0.7, 0.7, 9.4), TIMBER[0], 0.08, "#b98552")
            plank(c, (x * 6.9, y, 4.0), (x * 4.6, y, 6.4), 0.5, 0.5, TIMBER[1])
            c.box((x * 7.0, y, -2.9), (1.1, 1.1, 0.6), "#8a8580", 0.08)
        c.box((0, y, 6.6), (15.4, 0.75, 0.75), TIMBER[2], 0.09, "#b98552")
    for i in range(6):  # a ceiling of planks
        c.box((-5.25 + i * 2.1, 6, 7.15), (2.0, 12, 0.18), TIMBER[(i + b) % 3], 0)
    for x, y in ((-1, 0.6), (1, 6.6)):
        c.stick((x * 6.7, y, 4.4), (x * 5.9, y, 4.4), 0.06, "#4a4540", 5)
        c.stick((x * 5.95, y, 4.4), (x * 5.95, y, 3.95), 0.04, "#4a4540", 5)
        lantern(c, (x * 5.95, y, 3.5), 1.25)
    for x in (5.2, 6.4):  # rails
        c.tube([(s * -x, 0, -2.68), (s * -x, 12, -2.68)], 0.08, "#9aa0aa", 4, caps=False)
    for k in range(8):
        c.box((s * -5.8, 0.75 + k * 1.5, -2.86), (2.0, 0.42, 0.2), TIMBER[k % 3], 0)
    for k, (dx, dy, z, l) in enumerate(((0, 0, 2.2, 0.0), (-0.7, 0.3, 1.5, 0.4), (0.7, -0.4, 1.4, -0.4), (0.1, -0.9, 1.1, 0.1))):
        gem(c, (s * 6.7 + dx, 4.2 + dy, -3.0), z, GEMS[(b * 3 + k) % 6], lean=(0.25 * (dy < 0), -l))
        gem(c, (s * 7.0 + dx * 0.8, 9.8 + dy, -3.0), z * 0.8, GEMS[(b * 3 + k + 2) % 6], lean=(0.25 * (dy < 0), -l))
    for x, y, r, k in ((s * 5.6, 2.2, 0.8, 1), (s * 5.7, 7.6, 1.0, 2), (-s * 7.6, 4.0, 1.0, 3), (-s * 7.7, 9.0, 1.2, 4)):
        rock(c, (x, y, -3.1), (r, r, r * 0.8), "#6a5f5e", k + 5 * b)
    for k in range(7):  # gems in the walls
        q = prof[2 + int(lot(k, b, 5) * 4)]
        x = (-1 if k % 2 else 1)
        gem(c, (x * abs(q[0]) * 0.96, 1.5 + k * 1.5, q[1]), 0.6, GEMS[(k + b) % 6], lean=(0, -x * 1.2))
    c.box((0, 6.6, -2.0), (0.8, 0.8, 2.4), TIMBER[1], 0.06)
    return c


def pick():
    """A pickaxe that leans on the wall."""
    c = Room()
    c.at((0, 0, 0), (0, 0.35, 0))
    c.stick((0, 0, 0), (0, 0, 2.6), 0.09, "#a87646", 7)
    c.tube([(-1.0, 0, 2.1), (-0.5, 0, 2.45), (0, 0, 2.55), (0.5, 0, 2.45), (1.0, 0, 2.1)], [0.03, 0.10, 0.14, 0.10, 0.03], "#8a929c", 6, steps=2)
    c.at()
    return c


def mine_cart():
    c = Room()
    cart_body(c, 2)
    return c


def mine_gate():
    c = Room()
    c.inside = False
    hole = [(-6.3, -2.0), (6.3, -2.0), (6.3, 6.9), (-6.3, 6.9)]
    c.block([(-11, -8), (11, -8), (11.4, -2), (10.6, 4), (8.6, 8.0), (5.0, 10.0), (0, 10.8), (-5.0, 10.0), (-8.6, 8.0), (-10.6, 4), (-11.4, -2)], 0, 1.2, "#6a5f5e", holes=[hole])
    for k in range(30):  # rocks round it
        t = -0.35 + 3.85 * k / 29
        r = 9.2 + 1.0 * (k % 2)
        x, z = r * math.cos(t), 1.4 + 0.92 * r * math.sin(t)
        c.m = Matrix.Translation((x, -0.2, z)) @ Matrix.Rotation(1.3, 4, "X") @ Matrix.Rotation(k, 4, "Z")
        rock(c, (0, 0, -0.3), (1.7, 1.7, 1.5 + 0.6 * lot(k, 2)), STONE[k % 5], k, 7)
    c.at()
    for s in (-1, 1):
        c.box((s * 6.9, -1.3, 1.6), (1.25, 1.2, 11.6), TIMBER[0], 0.14, "#b98552")
        c.box((s * 6.9, -1.3, -3.2), (1.8, 1.7, 1.8), "#8a8580", 0.15)
        plank(c, (s * 6.7, -1.2, 4.2), (s * 4.2, -1.2, 7.0), 0.75, 0.7, TIMBER[1])
        rock(c, (s * 9.4, -2.2, -4.2), (2.2, 1.8, 2.4), STONE[2], 40 + s)
        for k, (dx, z, l) in enumerate(((0, 2.6, 0), (0.9, 1.8, 0.35), (-0.9, 1.7, -0.35))):
            gem(c, (s * 9.2 + dx, -3.2, -2.9), z, GEMS[(k + (3 if s > 0 else 0)) % 6], lean=(-0.25, l))
    c.box((0, -1.3, 7.6), (17.4, 1.35, 1.35), TIMBER[2], 0.16, "#b98552")
    for x in (-0.35, 0, 0.35):
        c.tube([(x, -2.02, 6.9), (x, -2.02, 8.3), (x, -0.5, 8.32)], 0.14, "#cda66a", 6)
    c.stick((7.4, -1.9, 6.4), (8.9, -2.3, 6.4), 0.10, "#4a4540", 6)
    lantern(c, (8.9, -2.3, 5.6), 1.7)
    return c


def cave():
    return {"Hall": mine_hall(False), "HallB": mine_hall(True), "Gate": mine_gate(), "Cart": mine_cart(), "Pick": pick()}, [
        ["Cart", 0.085, 5.8, -2.62, 0, "roll", 1.0], ["Cart", 0.25, -5.8, -2.62, 0, "roll", 1.0], ["Cart", 0.42, 5.8, -2.62, 0, "roll", 1.0], ["Cart", 0.58, -5.8, -2.62, 0, "roll", 1.0], ["Cart", 0.75, 5.8, -2.62, 0, "roll", 1.0],
        ["Cart", 0.92, -5.8, -2.62, 0, "roll", 1.0], ["Pick", 0.16, -7.4, -2.9, 0.5, "", 1.0], ["Pick", 0.66, -7.4, -2.9, 0.5, "", 1.0]]


# --- candy: a chocolate factory ---

BROWN = ["#8a4a30", "#7c4028", "#965438", "#824530"]


def striped(c, pts, r, cols, long=0.7, around=9):
    """A pipe like a sugar cane: rings of two colours."""
    import mathutils
    out = [mathutils.Vector(pts[0])]
    for a, b in zip(pts, pts[1:]):
        a, b = mathutils.Vector(a), mathutils.Vector(b)
        n = max(1, round((b - a).length / long))
        out += [a + (b - a) * (k + 1) / n for k in range(n)]
    c.tube(out, r, [cols[k % len(cols)] for k in range(len(out) - 1)], around, caps=False)


def sweet(c, at, r, col, turn=0.0):
    """A wrapped sweet."""
    old = c.m
    c.m = c.m @ Matrix.Translation(at) @ Matrix.Rotation(turn, 4, "Z")
    c.ball((0, 0, 0), (r, r * 0.8, r * 0.8), col, 9, 6)
    for s in (-1, 1):
        c.m = old @ Matrix.Translation(at) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Translation((s * r * 0.85, 0, 0)) @ Matrix.Rotation(s * math.pi / 2, 4, "Y")
        c.lathe([(r * 0.2, 0), (r * 0.6, r * 0.8)], mix(col, "#ffffff", 0.35), 8, caps=True)
    c.m = old


def cupcake(c, at, s, col="#ff9ac4"):
    old = c.m
    c.m = c.m @ Matrix.Translation(at) @ Matrix.Diagonal((s, s, s, 1))
    c.lathe([(0.34, 0), (0.48, 0.42)], lambda i, k: ("#e8b46a", "#c8873c")[k % 2], 12)
    c.lathe([(0.52, 0.40), (0.50, 0.58), (0.38, 0.72), (0.36, 0.82), (0.2, 0.96), (0.0, 1.06)], [col, mix(col, "#ffffff", 0.4), col, mix(col, "#ffffff", 0.4), col], 12)
    c.ball((0, 0, 1.12), 0.13, "#e2303c", 8, 6)
    c.m = old


def choco_hall(b):
    s = 1 if b else -1
    lamps = [((-s * 6, 3, 3), "#ffb060", 5.0), ((0, 9, 7), "#ffd8a0", 6.0)]
    c = Room(lamps, 0.20)
    prof = bow(8.4, 8.8, -3.0, 14, 0.5, 0.75)
    shell(c, prof, lambda i, j: BROWN[int(lot(i, j, 11) * 4)], 6)
    skin(c, prof, lambda i, j: ("#6e3a24", "#7c4430")[(i // 2 + j) % 2], 0.6, -5.0)
    ribs(c, prof, (0.0, 6.0), 0.5, 0.6, "#a8623e", "#6a3620")
    ground(c, 8.5, -2.95, lambda i, j: ("#6a3a26", "#74422c")[(i + j) % 2], 8, 6)
    red, yellow, pink = ("#e8404a", "#fff4ea"), ("#ffc23a", "#fff4ea"), ("#ff8ab8", "#fff4ea")
    for x, z, r, cols in ((-5.2, 6.1, 0.42, red), (-3.6, 7.2, 0.28, yellow), (3.4, 7.3, 0.30, pink), (5.0, 6.3, 0.42, yellow), (6.4, 5.2, 0.26, red)):
        striped(c, [(x, 0, z), (x, 12, z)], r, cols, 0.75)
    striped(c, [(s * 7.4, 1.4, -2.9), (s * 7.4, 1.4, 2.0), (s * 7.0, 1.6, 2.8), (s * 6.8, 3.2, 3.2), (s * 7.0, 4.8, 2.8), (s * 7.4, 5.0, 2.0), (s * 7.4, 5.0, -2.9)], 0.36, pink if b else red, 0.6)
    # a copper pot with chocolate pouring into it
    x, y = -s * 5.9, 3.0
    c.at((x, y, -2.9))
    c.lathe([(0.55, 0.15), (1.15, 0.5), (1.35, 1.1), (1.2, 1.75), (1.05, 1.95), (1.25, 2.1), (1.25, 2.2), (1.02, 2.2)], ["#b8602c", "#d07838", "#e08a48", "#c86e34", "#d88040", "#f0a868", "#f0a868"], 16)
    c.lathe([(1.02, 2.12), (0.0, 2.16)], "#5a2814", 16, caps=False)
    for k in range(3):
        a = TAU * k / 3 + 0.5
        c.stick((0.9 * math.cos(a), 0.9 * math.sin(a), 0.5), (1.1 * math.cos(a), 1.1 * math.sin(a), 0), 0.13, "#a8562a", 6)
    c.tube([(-s * 1.3, 0, 6.2), (-s * 0.6, 0, 6.1), (0, 0, 5.3)], [0.55, 0.55, 0.62], "#d07838", 10, steps=3)
    c.tube([(0, 0, 5.4), (0.03, 0, 4.0), (0, 0, 2.1)], [0.42, 0.30, 0.38], ["#6a3018", "#7c3c20"], 9, steps=3, caps=False)
    c.tube([(-0.1, -0.2, 5.3), (-0.1, -0.24, 3.8), (-0.1, -0.24, 2.2)], [0.10, 0.07, 0.09], "#a86a44", 5, caps=False)
    for k in range(5):
        c.ball((0.6 * math.cos(k * 1.9), 0.6 * math.sin(k * 1.9), 2.15), 0.13 + 0.05 * (k % 2), "#7c3c20", 7, 5)
    c.at()
    # a belt with sweets on the other side
    x = s * 5.7
    c.box((x, 6, -1.75), (1.5, 12, 0.22), "#4a3a38", 0)
    for sx in (-1, 1):
        c.box((x + sx * 0.8, 6, -1.72), (0.14, 12, 0.36), "#e8a23c", 0)
    for k in range(4):
        c.stick((x, 1.5 + 3 * k, -2.95), (x, 1.5 + 3 * k, -1.85), 0.14, "#a8623e", 6)
    for k in range(6):
        y = 1.0 + 2 * k
        if k % 2 == b:
            cupcake(c, (x, y, -1.64), 1.0, ("#ff9ac4", "#fff0dc", "#9ae0c8")[k // 2])
        else:
            sweet(c, (x, y, -1.3), 0.34, ("#e8404a", "#7ac84a", "#a86ae0")[k // 2], 0.5)
    c.at((-s * 6.6, 9.2, -2.95))  # a giant cupcake
    cupcake(c, (0, 0, 0), 2.4, "#ff9ac4" if b else "#fff0dc")
    c.at()
    c.box((0, 6.3, -1.9), (0.9, 0.7, 2.2), "#a8623e", 0.08)
    return c


def gear(r=1.0, col="#e8a23c", teeth=10):
    c = Room()
    pts = []
    for k in range(teeth):
        for d, q in ((-0.30, 0.80), (-0.18, 1.0), (0.18, 1.0), (0.30, 0.80)):
            a = TAU * (k + d) / teeth
            pts.append((r * q * math.cos(a), r * q * math.sin(a)))
    c.block(pts, -0.15, 0.15, col, mix(col, "#7a4010", 0.5), holes=[disc(0, 0, r * 0.42, 14)], bevel=0.0)
    for k in range(4):
        a = TAU * k / 4
        c.box((r * 0.22 * math.cos(a), 0, r * 0.22 * math.sin(a)), (r * 0.46, 0.2, r * 0.13), col, 0, turn=(0, -a, 0))
    c.tube([(0, -0.22, 0), (0, 0.22, 0)], r * 0.14, "#ffd48a", 9)
    return c


def choco_gate():
    c = Room()
    c.inside = False
    hole = door(6.3, -1.8, 7.2)
    c.block([(-10.4, -8), (10.4, -8), (10.4, 5.6), (8.4, 7.0), (5.6, 9.2), (3.0, 10.6), (0, 11.0), (-3.0, 10.6), (-5.6, 9.2), (-8.4, 7.0), (-10.4, 5.6)], 0, 1.2, "#8a4a30", holes=[hole])
    for i in range(11):  # bricks of chocolate
        z = -6.0 + i * 1.15
        for s in (-1, 1):
            for k in range(3):
                x = 7.2 + k * 1.3 + 0.5 * (i % 2) - 0.3
                if x < 10.0 and z < 5.4:
                    c.box((s * x, -0.12, z), (1.2, 0.4, 1.05), BROWN[int(lot(i, k, s + 2) * 4)], 0.08, "#a8623e")
    pts = hole[2:]
    for k in range(len(pts) - 1):
        q = [(p[0] * r, 1 + (p[1] - 1) * r) for p, r in ((pts[k], 1.0), (pts[k + 1], 1.0), (pts[k + 1], 1.17), (pts[k], 1.17))]
        c.block(q, -0.9, 0.1, ("#e8404a", "#fff4ea")[k % 2], ("#b8303a", "#e8d4c4")[k % 2], back=False, bevel=0.12)
    for s in (-1, 1):
        for i in range(3):
            c.box((s * 6.8, -0.4, 1.8 - i * 1.9), (1.05, 1.0, 1.85), ("#fff4ea", "#e8404a")[i % 2], 0.12)
    roof = [(-11.4, 5.2), (-8.8, 7.2), (-5.9, 9.6), (-3.2, 11.1), (0, 11.6), (3.2, 11.1), (5.9, 9.6), (8.8, 7.2), (11.4, 5.2)]
    for (x0, z0), (x1, z1) in zip(roof, roof[1:]):  # icing that drips
        c.tube([(x0, -0.3, z0), (x1, -0.3, z1)], 0.72, "#fff0f4", 8)
        c.ball((x1, -0.3, z1), 0.72, "#fff0f4", 8, 6)
        for t in (0.25, 0.7):
            x, z = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t
            c.tube([(x, -0.85, z), (x, -0.9, z - 1.1 - 0.7 * lot(x0 + 20, t))], 0.26, "#fff0f4", 7)
            c.ball((x, -0.9, z - 1.1 - 0.7 * lot(x0 + 20, t)), 0.27, "#fff0f4", 7, 5)
    for k, x in enumerate((-6.6, -4.2, 4.2, 6.6)):
        sweet(c, (x, -0.75, 8.2 - 0.32 * (abs(x) - 4.2) * 3.2 - 0.6), 0.52, ("#7ac84a", "#ffc23a", "#a86ae0", "#ff6aa8")[k], 0)
    c.at((0, -0.7, 9.6))  # a big round sweet
    for k in range(10):
        a, b_ = TAU * k / 10, TAU * (k + 1) / 10
        q = [(0, 0)] + [(1.35 * r * math.cos(a + (b_ - a) * t + 0.5 * r), 1.35 * r * math.sin(a + (b_ - a) * t + 0.5 * r)) for r, t in ((0.5, 0), (1, 0), (1, 1), (0.5, 1))]
        c.block(q, -0.3, 0.0, ("#e8404a", "#fff4ea")[k % 2], back=False)
    c.at()
    for s, cols in ((-1, ("#e8404a", "#fff4ea")), (1, ("#ffc23a", "#fff4ea"))):
        striped(c, [(s * 8.7, 0.8, 5.5), (s * 8.7, 0.8, 11.6)], 1.0, cols, 0.8, 12)
        c.at((s * 8.7, 0.8, 0))
        c.lathe([(1.0, 11.5), (1.3, 11.6), (1.3, 12.2), (0.8, 12.2), (0.8, 11.9), (0, 11.9)], "#8a4a30", 12)
        c.at()
        for k, (r, x, z) in enumerate(((0.8, 0, 13.0), (1.1, 0.7, 14.2), (0.7, 1.7, 15.0))):
            c.ball((s * 8.7 + x, 0.8, z), (r * 1.2, r, r), "#fffaf4", 10, 6)
        striped(c, [(s * 10.6, -0.6, -6), (s * 11.4, -0.8, -3.5), (s * 11.4, -0.8, 0.5), (s * 10.4, -0.6, 1.4)], 0.42, cols, 0.7)
    return c


def big_cog():
    return gear(1.0)


def candy():
    return {"Hall": choco_hall(False), "HallB": choco_hall(True), "Gate": choco_gate(), "Gear": gear(1.0), "GearB": gear(1.0, "#9ab0b8", 8)}, [
        row for k in range(6) for s in [1 if k % 2 else -1] for row in (
            ["Gear", (k + 0.62) / 6, -s * 6.7, 2.4, -s * -0.6, "spin", 1.5], ["GearB", (k + 0.62) / 6, -s * 6.0, 4.6, -s * -0.6, "back", 1.0])]


# --- ghosts: the hall of a castle ---

WALLS = ["#8a80a0", "#7c7294", "#988eac", "#82789a", "#9086a6"]


def flame(c, at, s=1.0, cols=("#ff8a2a", "#ffc83a", "#fff2b0")):
    old = c.m
    c.m = c.m @ Matrix.Translation(at) @ Matrix.Diagonal((s, s, s, 1))
    for k, r in enumerate((0.30, 0.21, 0.12)):
        c.lathe([(0.0, -0.1), (r, 0.12), (r * 0.85, 0.36), (r * 0.35, 0.72 - 0.14 * k), (0.0, 1.0 - 0.22 * k)], cols[k], 7, kind="glow")
        c.m = c.m @ Matrix.Translation((0, -0.12, 0.03))
    c.m = old


def castle_hall(b):
    s = 1 if b else -1
    lamps = [((0, 6, 6.2), "#ffb858", 6.0), ((s * 7, 3.2, -1.6), "#ff8a30", 5.5), ((-7.4, 0.5, 2.4), "#ffb040", 3.5), ((7.4, 6.5, 2.4), "#ffb040", 3.5)]
    c = Room(lamps, 0.22)
    prof = gothic(8.4, 10.4, -3.0, 4.4)
    shell(c, prof, lambda i, j: "#6a6084", 6)
    for s2 in (-1, 1):  # stones in the walls
        for i in range(6):
            z = -2.9 + i * 1.25
            for k in range(7):
                a, d = max(0, k * 2 - (i % 2)), min(LONG, k * 2 + 2 - (i % 2))
                if d - a > 0.2:
                    c.box((s2 * 8.42, (a + d) / 2, z + 0.6), (0.36, d - a - 0.08, 1.16), WALLS[int(lot(i, k % 6, s2 + 3) * 5)], 0.06, skip=("+x" if s2 > 0 else "-x",))
    skin(c, prof, lambda i, j: WALLS[(i + j * 2) % 5], 0.6, -7.0)
    ribs(c, prof, (0.0, 6.0), 0.6, 0.8, "#aaa0bc", "#6e6488")
    for i in range(8):
        for j in range(6):
            t = lot(i, j % 6, 21)
            c.box((-7.35 + i * 2.1, 1 + j * 2, -3.0), (2.04, 1.94, 0.22), WALLS[int(t * 5)] if abs(i - 3.5) > 1 else "#7a4aa8", 0.04)
    for s2 in (-1, 1):
        for y in (0.4, 6.4):  # half columns
            c.at((s2 * 7.7, y, 0))
            c.lathe([(0.8, -3), (0.8, -2.4), (0.5, -2.1), (0.45, 3.6), (0.75, 4.1), (0.75, 4.5)], ["#b4aac4", "#9a90ae", "#a49ab6", "#b4aac4", "#c0b6ce"], 8, sharp=25)
            c.at()
    for s2, y in ((-1, 0.4), (1, 6.4)):  # torches
        c.stick((s2 * 7.1, y, 1.6), (s2 * 6.7, y, 2.3), 0.10, "#4a4048", 6)
        c.at((s2 * 6.7, y, 2.3))
        c.lathe([(0.12, 0), (0.3, 0.3), (0.3, 0.38)], "#4a4048", 8)
        flame(c, (0, 0, 0.35), 0.9)
        c.at()
    # a fireplace
    c.on_wall(s, 7.6, 3.2, -2.9)
    c.block([(-1.9, 0), (1.9, 0), (1.9, 3.2), (1.2, 4.2), (1.0, 6.0), (-1.0, 6.0), (-1.2, 4.2), (-1.9, 3.2)], -0.9, 0.8, "#a49ab6", "#8a80a0", back=False, holes=[arch(-1.15, 0.1, 1.15, 2.3, 7)])
    c.box((0, -1.0, 3.1), (4.3, 0.7, 0.34), "#8a5c34", 0.06, "#a8713f")
    c.plate(arch(-1.16, 0, 1.16, 2.32, 7), y=0.1, color="#5a2414")
    for k in range(3):
        c.stick((-0.8 + 0.5 * k, -0.4, 0.25), (0.0 + 0.4 * k, -0.2, 0.5), 0.14, "#6a4024", 6)
    for x, z in ((-0.5, 1.5), (0.1, 1.9), (0.6, 1.4)):
        flame(c, (x, -0.3, 0.45), z)
    c.at()
    for s2, y, k in ((-s, 3.2, 0), (-1, 9.4, 1), (1, 9.4, 2)):
        c.on_wall(s2, 8.16, y, 0)
        if (k + b) % 3 == 0:  # a funny portrait, not quite straight
            c.m = c.m @ Matrix.Translation((0, 0, 2.4)) @ Matrix.Rotation(0.12, 4, "Y")
            c.block([(-1.1, -1.4), (1.1, -1.4), (1.1, 1.4), (-1.1, 1.4)], -0.25, 0, "#e8b23a", "#a87a1e", back=False, bevel=0.08)
            c.plate([(-0.85, -1.15), (0.85, -1.15), (0.85, 1.15), (-0.85, 1.15)], y=-0.26, color="#4a7a6a")
            c.plate([(-0.62, -1.15), (0.62, -1.15), (0.5, -0.35), (-0.5, -0.35)], y=-0.27, color="#7a4aa8")
            c.plate(disc(0, 0.1, 0.58, 16), y=-0.28, color="#2a2838")
            c.plate(disc(0, 0.02, 0.44, 14), y=-0.29, color="#fff8ec")
            for x in (-0.17, 0.17):
                c.plate(disc(x, 0.18, 0.12, 8), y=-0.30, color="#1a1820")
                c.plate(disc(x + 0.04, 0.22, 0.04, 6), y=-0.31, color="#ffffff")
            c.plate([(-0.14, 0.0), (0, -0.18), (0.14, 0.0)], y=-0.30, color="#ff9a2a")
            c.plate([(-0.34, 0.62), (0.34, 0.62), (0.42, 1.0), (0.18, 0.8), (0, 1.05), (-0.18, 0.8), (-0.42, 1.0)], y=-0.30, color="#ffd23c")
        elif (k + b) % 3 == 1:  # a banner
            c.stick((-1.1, -0.2, 4.0), (1.1, -0.2, 4.0), 0.07, "#e8b23a", 6)
            c.plate([(-0.9, 0.2), (0, -0.7), (0.9, 0.2), (0.9, 4.0), (-0.9, 4.0)], y=-0.2, color="#7a3fb0")
            for x in (-0.8, 0.8):
                c.box((x, -0.22, 2.1), (0.08, 0.02, 3.8), "#ffd23c", 0)
            c.plate(star(0, 2.4, 0.55), y=-0.23, color="#ffd23c")
        else:  # a window with moonlight
            c.block(pointed(0.95, 0.4, 4.0, 5), -0.2, 0, "#b4aac4", back=False)
            c.plate(pointed(0.7, 0.6, 3.6, 5), y=-0.21, color="#a8d4ff", kind="glow")
            for x in (-0.25, 0.25):
                c.box((x, -0.22, 1.9), (0.05, 0.03, 2.6), "#6e6488", 0)
            for z in (1.0, 1.7, 2.4):
                c.box((0, -0.22, z), (1.36, 0.03, 0.05), "#6e6488", 0)
        c.at()
    c.box((0, 6.4, -1.9), (0.95, 0.8, 2.2), "#9a90ae", 0.06)
    return c


def armour():
    c = Room()
    steel, dark = "#b4bccc", "#7c869a"
    c.box((0, 0, 0.12), (1.3, 1.0, 0.24), "#6e6488", 0.04)
    for s in (-1, 1):
        c.box((s * 0.24, -0.1, 0.34), (0.3, 0.62, 0.22), dark, 0.05)
        c.stick((s * 0.24, 0, 0.4), (s * 0.24, 0, 1.4), 0.17, steel, 8, 0.2)
        c.ball((s * 0.24, -0.1, 0.92), 0.18, "#d8deea", 7, 5)
        c.ball((s * 0.62, 0, 2.35), (0.28, 0.30, 0.24), "#d8deea", 9, 6)
        c.stick((s * 0.66, 0, 2.3), (s * 0.68, -0.2, 1.5), 0.13, steel, 7)
        c.ball((s * 0.68, -0.25, 1.42), 0.17, dark, 7, 5)
    c.lathe([(0.34, 1.3), (0.38, 1.5), (0.34, 1.7), (0.52, 2.2), (0.42, 2.55), (0.16, 2.62)], [dark, "#c8a03a", steel, "#c8d0de", steel], 12)
    c.lathe([(0.30, 2.6), (0.36, 2.8), (0.36, 3.05), (0.22, 3.3), (0.0, 3.38)], [steel, "#d8deea", steel, dark], 12)
    c.box((0, -0.33, 2.93), (0.46, 0.12, 0.09), "#1a1820", 0)
    for s in (-1, 1):
        c.ball((s * 0.11, -0.40, 2.93), 0.045, "#ffe08a", 6, 4, kind="glow")
    c.tube([(0, 0.1, 3.35), (0, 0.15, 3.75), (0, 0.45, 3.9), (0, 0.7, 3.6)], [0.05, 0.14, 0.15, 0.05], "#e2404a", 7, steps=3)
    c.stick((0.72, -0.32, 0.25), (0.72, -0.32, 3.6), 0.05, "#a8713f", 6)
    c.at((0.72, -0.32, 0))
    c.lathe([(0.12, 3.55), (0.16, 3.7), (0.0, 4.15)], "#d8deea", 6, sharp=20)
    c.at()
    for o in (-1, 1):
        c.face([(0.76, -0.32, 3.4), (1.5, -0.32, 3.2), (0.76, -0.32, 2.9)], "#7a3fb0", out=(0, o, 0))
    return c


def candle_ring():
    c = Room()
    c.tube([(0, 0, 2.0), (0, 0, 0.1)], 0.05, "#4a4048", 5)
    c.tube([(1.5 * math.cos(TAU * k / 20), 1.5 * math.sin(TAU * k / 20), -1.1) for k in range(20)], 0.13, "#5a4a44", 6, closed=True)
    c.tube([(0.7 * math.cos(TAU * k / 14), 0.7 * math.sin(TAU * k / 14), -1.35) for k in range(14)], 0.09, "#5a4a44", 6, closed=True)
    for k in range(8):
        a = TAU * k / 8
        x, y = 1.5 * math.cos(a), 1.5 * math.sin(a)
        c.stick((x, y, -1.0), (x, y, -0.45), 0.12, "#fff4dc", 7)
        flame(c, (x, y, -0.4), 0.5)
        if k % 2 == 0:
            c.tube([(x, y, -1.05), (0, 0, 0.15)], 0.045, "#4a4048", 5)
            c.tube([(x, y, -1.1), (x * 0.47, y * 0.47, -1.35)], 0.05, "#5a4a44", 5)
    return c


def castle_gate():
    c = Room()
    c.inside = False
    hole = door(6.3, -1.8, 7.2)
    c.block([(-9, -8), (9, -8), (9, 9.4), (-9, 9.4)], 0, 1.4, "#6e6488", holes=[hole])
    for i in range(13):  # stones
        z = -5.4 + i * 1.15
        for k in range(16):
            x = -9 + k * 1.2 + 0.6 * (i % 2)
            r = math.hypot(x, (z - 2.7) * 1.4 if z > 2.7 else 0)
            if r > 7.6 and abs(x) < 7.4 or z > 8.2 and abs(x) < 7.4:
                c.box((x, -0.10, z), (1.12, 0.36, 1.07), WALLS[int(lot(i, k) * 5)], 0.07)
    pts = hole[2:]
    for k in range(len(pts) - 1):
        q = [(p[0] * r, 1 + (p[1] - 1) * r) for p, r in ((pts[k], 1.0), (pts[k + 1], 1.0), (pts[k + 1], 1.17), (pts[k], 1.17))]
        c.block(q, -0.75, 0.1, ("#b4aac4", "#a49ab6")[k % 2], "#7c7294", back=False, bevel=0.12)
    for k in range(6):  # teeth of the wall
        c.box((-6.25 + k * 2.5, 0.2, 10.1), (1.5, 1.6, 1.6), WALLS[k % 5], 0.10)
    for s in (-1, 1):
        for i in range(14):  # towers
            z = -7.4 + i * 1.35
            for k in range(3):
                c.box((s * 9.1 + (k - 1) * 1.45 + (0.25 if i % 2 else -0.25) * 0, -1.35, z), (1.40, 0.7, 1.29), WALLS[int(lot(i, k, s + 4) * 5)], 0.08)
            c.box((s * 9.1, 0.1, z), (4.2, 2.4, 1.29), WALLS[(i * 2) % 5], 0.08)
        c.box((s * 9.1, -0.4, 11.4), (5.0, 3.6, 0.8), "#a49ab6", 0.12)
        for k in range(3):
            for y in (-1.8, 1.0):
                c.box((s * 9.1 + (k - 1) * 1.85, y, 12.5), (1.15, 0.8, 1.5), WALLS[(k + 1) % 5], 0.08)
        c.box((s * 6.8, -0.35, 0.2), (1.0, 0.8, 4.2), "#b4aac4", 0.10)
        c.stick((s * 8.6, -1.7, 1.2), (s * 8.4, -2.4, 2.2), 0.16, "#3a3240", 7)
        c.at((s * 8.4, -2.4, 2.2))
        c.lathe([(0.18, 0), (0.5, 0.5), (0.5, 0.65)], "#3a3240", 9)
        flame(c, (0, 0, 0.6), 2.0, ("#9a3cf0", "#d07aff", "#fbe4ff"))
        c.at()
        c.m = Matrix.Translation((s * 9.1, -1.72, 6.6))
        c.plate(pointed(0.5, -1.0, 1.2, 5), y=0, color="#ffc85a", kind="glow")
        c.box((0, -0.02, 0), (0.1, 0.05, 2.0), "#3a3240", 0)
        c.at()
    for k in range(9):  # the raised grating
        x = -4.8 + k * 1.2
        top = 2.67 + 4.53 * math.sqrt(max(0, 1 - (x / 6.3) ** 2))
        c.m = Matrix.Translation((x, -0.05, 0))
        c.lathe([(0.0, top - 1.35), (0.13, top - 0.95), (0.13, top + 0.2)], "#6a4a34", 5)
        c.at()
    for y in (6.55,):
        c.box((0, -0.05, y), (5.0, 0.16, 0.2), "#6a4a34", 0)
    return c


def ghosts():
    rows = [["Candles", (k + 0.5) / 6, 0, 8.4, 0, "swing", 1.0] for k in range(6)]
    for k, (t, s) in enumerate(((0.16, -1), (0.17, 1), (0.33, 1), (0.49, -1), (0.50, 1), (0.66, -1), (0.83, 1), (0.84, -1))):
        rows.append(["Armour", t, s * 6.3, -2.9, -s * 0.9, "", 1.15])
    return {"Hall": castle_hall(False), "HallB": castle_hall(True), "Gate": castle_gate(), "Armour": armour(), "Candles": candle_ring()}, rows


run({"aurora": aurora, "toys": toys, "cave": cave, "candy": candy, "ghosts": ghosts})
