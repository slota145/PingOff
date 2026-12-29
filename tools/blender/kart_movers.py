"""The big things that move on the roads of the kart race (docs/references/kart_movers.jpg): assets/models/kart/mover_<kind>.glb, moved by scripts/world/kart/kart_mover_actor.gd.
Metres, Z up, the front is -Y (in the game +Z). The origin is on the road; parts called Ball*, Wheel*, Leg*, Arm*, Key*, Beam*, Puff* move and have their pivots in their joints.
Usage: tools/blender/build.sh "kart_movers.py [kind ...]" """
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kart_beasts import body_, eyes, smile, smooth_, spots, way  # noqa: E402
from kart_soft import A, TAU, Heap, ball, cone, curve, cut, ell, lathe, lin, melt, mix, node, rope, skin, star  # noqa: E402
from shapes import reset  # noqa: E402
from stadium_snow import OUT  # noqa: E402

INK, RED, GOLD, BLUE = "#26344f", "#e8483f", "#ffc23c", "#3f8fe0"


def boxy(size, at, color, soft=0.12, taper=1.0, kind="paint", front=None):
    """A box with broken edges (Blender axes); taper: how wide its top is; front: another colour of the side that looks at -Y."""
    x, y, z = (q / 2 for q in size)
    b = min(soft, x * 0.9, y * 0.9, z * 0.9)
    v, f = [], []
    ids = {}
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                k = taper if sz > 0 else 1.0
                for axis in range(3):
                    p = [sx * (x - b), sy * (y - b), sz * (z - b)]
                    p[axis] += (sx, sy, sz)[axis] * b
                    ids[sx, sy, sz, axis] = len(v)
                    v.append((p[0] * k + at[0], p[1] * k + at[1], p[2] + at[2]))
    for axis in range(3):
        o = [q for q in range(3) if q != axis]
        for s in (-1, 1):
            quad = []
            for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                key = [0, 0, 0]
                key[axis], key[o[0]], key[o[1]] = s, a, c
                quad.append(ids[(*key, axis)])
            f.append(quad)
        for a in (-1, 1):  # the edges along this axis
            for c in (-1, 1):
                quad = []
                for s, w in ((-1, o[0]), (1, o[0]), (1, o[1]), (-1, o[1])):
                    key = [0, 0, 0]
                    key[axis], key[o[0]], key[o[1]] = s, a, c
                    quad.append(ids[(*key, w)])
                f.append(quad)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                f.append([ids[sx, sy, sz, k] for k in range(3)])
    pts, middle = A(v), A(at, float)
    for i, q in enumerate(f):  # all look out
        n = sum((lambda a, b_, c: np.cross(pts[b_] - pts[a], pts[c] - pts[a]))(q[0], q[k], q[k + 1]) for k in range(1, len(q) - 1))
        if n @ (pts[q].mean(0) - middle) < 0:
            f[i] = q[::-1]
    colors = [front if front and len(q) == 4 and pts[q][:, 1].max() < at[1] - y * 0.9 * min(1, taper) + 0.01 else color for q in f]
    return Heap().faces(pts, f, colors, kind, flat=True, shade=0.0 if kind == "glow" else 0.75)


def drum(profile, colors, at, axis="z", around=14, kind="paint"):
    """Something turned: axis z up, x to +x, y to the front (-y). at in Blender axes."""
    h = lathe(profile, colors, around, kind=kind)
    return Heap().set(h, (at[0], at[2], -at[1]), tilt=math.pi / 2 if axis == "y" else 0.0, roll=math.pi / 2 if axis == "x" else 0.0)


def wheel(r, wide, tyre, rim, hub):
    """Round X, its middle in the origin."""
    w = wide / 2
    return drum([(0.0, -w * 1.08), (r * 0.22, -w * 1.08), (r * 0.24, -w * 0.8), (r * 0.62, -w * 0.72), (r * 0.66, -w), (r * 0.92, -w), (r, -w * 0.6), (r, w * 0.6), (r * 0.92, w), (r * 0.66, w), (r * 0.62, w * 0.72), (r * 0.24, w * 0.8), (r * 0.22, w * 1.08), (0.0, w * 1.08)],
                [hub, hub, rim, rim, tyre, tyre, tyre, tyre, tyre, tyre, rim, rim, hub, hub], (0, 0, 0), "x", 14)


def lamp(at, r, color="#fff3a8"):
    return Heap().pieces(ball(at, (r, r * 0.5, r), color, None, 10, 5), kind="glow")


def happy(heap, y, z, wide, size, open_=True, ink=INK):
    """A laughing face looking at -Y: closed eyes like bows, a wide open mouth, blush. y: how far in front (a function of x, z)."""
    for s in (-1, 1):
        pts = [(s * wide + size * 0.5 * math.cos(a), 0, z + size * 0.42 * math.sin(a)) for a in (0.15, 0.9, 1.57, 2.24, 2.99)]
        heap.pieces(rope([(x, y(x, q), q) for x, _, q in pts], [size * 0.09, size * 0.13, size * 0.13, size * 0.13, size * 0.09], ink, 8, 5, (0, 1, 0)))
        heap.pieces(ball((s * wide * 1.55, y(s * wide * 1.55, z - size * 0.75) + 0.02, z - size * 0.75), (size * 0.42, size * 0.07, size * 0.26), "#ffb0ae", None, 10, 5))
    if open_:
        w, h = size * 0.75, size * 0.8
        v = [(0, 0, -h * 0.4)] + [(w * math.cos(a), 0, (h * math.sin(a) if a > math.pi else h * 0.10 * math.sin(a))) for a in [TAU * k / 16 for k in range(16)]]
        for color, k, out in ((ink, 1.0, 0.03), ("#b8384a", 0.84, 0.045)):
            pts = [(x * k, y(x * k, z - size * 0.65 + q * k) - out, z - size * 0.65 + (q + h * 0.4) * k - h * 0.4) for x, _, q in v]
            heap.faces(pts, [(0, 1 + i, 1 + (i + 1) % 16) for i in range(16)], [color] * len(pts), "paint_both")
        heap.pieces(ball((0, y(0, z - size * 1.15) - 0.05, z - size * 1.17), (w * 0.5, 0.03, h * 0.24), "#ff8f98", None, 8, 4))


def round_eyes(heap, y, z, wide, r, mouth=True, ink=INK):
    for s in (-1, 1):
        at = (s * wide, y(s * wide, z), z)
        heap.pieces(ball(at, (r, r * 0.45, r * 1.35), ink, None, 10, 6), ball((at[0] - r * 0.25, at[1] - r * 0.42, z + r * 0.5), (r * 0.36, r * 0.15, r * 0.42), "#ffffff", None, 6, 4))
        heap.pieces(ball((s * wide * 1.7, y(s * wide * 1.7, z - r * 2.0) + 0.02, z - r * 2.0), (r * 1.1, r * 0.2, r * 0.7), "#ffa99a", None, 8, 4))
    if mouth:
        pts = [(wide * 0.62 * x, z - r * 1.7 - r * 1.1 * (1 - x * x)) for x in (-1, -0.5, 0, 0.5, 1)]
        heap.pieces(rope([(x, y(x, q), q) for x, q in pts], [r * 0.16, r * 0.24, r * 0.24, r * 0.24, r * 0.16], ink, 9, 5, (0, 1, 0)))


def joint(name, heap, at):
    """A part that was built in its place; at = its joint (Godot axes)."""
    return node(name, Heap().set(heap, (-at[0], -at[1], -at[2])), at)


# --- one after the other ---

def snowball():
    """1.65 m high in the middle. Ball rolls, the face and the cap stay."""
    r = 1.6
    lumps = [(math.sin(k * 2.4) * math.sin(0.4 + k * 0.32), math.cos(k * 2.4) * math.sin(0.4 + k * 0.32), math.cos(0.4 + k * 0.32)) for k in range(9)]
    f = melt(0.25, ell((0, 0, 0), (r * 0.97,) * 3), *[ell(tuple(q * r * 0.60 for q in p), (r * 0.40,) * 3) for p in lumps])
    skin_ = Heap().pieces(skin(f, (-1.8,) * 3, (1.8,) * 3, 0.14, 900, "#f3f9ff"), field=f)
    skin_.set(spots(f, [(p[1] * r, p[2] * r, p[0] * r, 0.13 + 0.05 * (k % 3)) for k, p in enumerate(lumps)], "#c3dcf5", 0.02, 9))
    skin_.set(spots(f, [(p[2] * r, -p[0] * r, p[1] * r, 0.10 + 0.05 * (k % 2)) for k, p in enumerate(lumps)], "#d3e6f9", 0.02, 9))
    node("Ball", skin_, (0, r, 0))
    face = Heap()
    happy(face, lambda x, z: -math.sqrt(max(0.05, (r * 1.03) ** 2 - x * x - (z - r) ** 2)) - 0.02, 1.95, 0.52, 0.62)
    cap = Heap()  # tilted to one side
    for k in range(1):
        cap.set(lathe([(0.98, 0.92), (1.12, 0.98), (1.14, 1.18), (1.0, 1.26)], ["#e0912c", GOLD, GOLD, "#e0912c"], 18))
    cap.set(lathe([(1.0, 1.24), (0.94, 1.62), (0.70, 2.0), (0.34, 2.22), (0.0, 2.28)], ["#d23a3f", "#e8483f", "#e8483f", "#ee5a4d", "#ee5a4d"], 18))
    zig = [(0.985 * math.cos(TAU * i / 18), 0.985 * math.sin(TAU * i / 18), 1.46 + (0.09 if i % 2 else -0.09)) for i in range(19)]
    cap.pieces(rope(zig, [0.04, 0.04], GOLD, 37, 4, (0, 0, 1)))
    cap.pieces(ball((0, 0, 2.45), (0.34, 0.34, 0.32), "#ffd35c", None, 10, 7))
    face.set(cap, (-0.30, r + 0.12, 0), 0.0, 0.98, tilt=0.06, roll=-0.40)
    node("Face", face)


def plow():
    """5 m long, 3.3 m wide, 3.2 m high."""
    h = Heap()
    h.set(boxy((1.5, 4.4, 0.35), (0, 0.25, 0.95), "#55627c", 0.08))
    h.set(boxy((2.2, 1.35, 1.75), (0, -0.55, 1.95), BLUE, 0.2, 0.86))                                # the cabin
    h.set(boxy((2.05, 1.1, 0.85), (0, -1.55, 1.45), "#4b9bea", 0.2, 0.92))                           # the bonnet
    h.set(boxy((1.62, 0.1, 0.72), (0, -1.20, 2.22), "#d9f1ff", 0.04, 0.9))                           # the windscreen with eyes
    round_eyes(h, lambda x, z: -1.27, 2.28, 0.36, 0.14, False)
    for s in (-1, 1):
        h.set(boxy((0.06, 0.8, 0.62), (s * 1.06, -0.55, 2.2), "#d9f1ff", 0.03, 0.96))
        h.set(boxy((0.16, 0.12, 0.42), (s * 1.28, -1.1, 2.2), "#7b879e", 0.04))
        h.set(lamp((s * 0.74, -2.12, 1.5), 0.22))
        h.set(lamp((s * 0.6, -0.95, 2.95), 0.16, "#ffc95c"))
        for y in (-1.5, 1.45):                                                                       # the mudguards
            arc = [(y - 0.92 * math.cos(math.pi * k / 7), 0.78 + 0.92 * math.sin(math.pi * k / 7)) for k in range(8)]
            v = [(s * 1.18 + d, a, b) for d in (-0.36, 0.36) for a, b in arc]
            h.faces(v, [(k, k + 1, 9 + k, 8 + k) for k in range(7)], [BLUE] * 16, "paint_both", shade=0.4)
            h.pieces(ball((s * 1.2, y, 1.72), (0.36, 0.52, 0.12), "#ffffff", None, 10, 5))
    h.set(boxy((0.95, 0.08, 0.46), (0, -2.10, 1.42), "#6b7690", 0.03))
    for k in range(4):
        h.set(boxy((0.8, 0.05, 0.05), (0, -2.16, 1.27 + 0.1 * k), "#cfd8e8", 0.01))
    h.set(boxy((2.6, 2.7, 0.2), (0, 1.25, 1.55), "#d98518", 0.06))                                   # the box
    box = Heap().set(boxy((2.35, 2.45, 1.05), (0, 1.25, 2.12), "#ffab2e", 0.10, 1.13, front="#f29a1f"))
    h.set(box)
    for s in (-1, 1):
        for k in range(4):
            h.set(boxy((0.12, 0.14, 0.9), (s * 1.27, 0.4 + 0.58 * k, 2.12), "#e88f1c", 0.04))
    for k in range(3):
        h.set(boxy((0.14, 0.12, 0.9), (-0.7 + 0.7 * k, 2.58, 2.12), "#e88f1c", 0.04))
    h.set(boxy((2.9, 3.0, 0.16), (0, 1.25, 2.72), "#ffbd4a", 0.06))
    f = melt(0.5, ell((0, 1.25, 2.75), (1.22, 1.3, 0.42)), ell((-0.4, 1.6, 3.0), (0.7, 0.7, 0.45)), ell((0.45, 0.8, 2.95), (0.65, 0.6, 0.42)))
    h.pieces(skin(f, (-1.5, -0.2, 2.2), (1.5, 2.8, 3.6), 0.13, 360, "#ffffff"), field=f)
    n, wide = 8, 1.72                                                                                # the blade
    v, c, q = [], [], []
    for back in (0, 0.14):
        for k in range(n + 1):
            t = k / n
            for x in (-wide, wide):
                v.append((x, -2.75 + 0.42 * math.sin(math.pi * t) + back - 0.25 * t, 0.10 + 1.35 * t))
                c.append(lin("#aeb9cc") if t < 0.13 else mix("#f07c1e", "#ffb347", math.sin(math.pi * t)) if not back else lin("#d06a14"))
    for k in range(n):
        q += [(k * 2, k * 2 + 1, k * 2 + 3, k * 2 + 2), tuple(2 * (n + 1) + i for i in (k * 2 + 1, k * 2, k * 2 + 2, k * 2 + 3))]
    h.faces(v, q, A(c), "paint_both", shade=0.3)
    h.pieces(rope([(-wide, -2.93, 1.47), (0, -2.93, 1.47), (wide, -2.93, 1.47)], [0.09, 0.09], "#ffd27a", 4, 6, (0, 1, 0)))
    for s in (-1, 1):
        h.set(boxy((0.18, 0.9, 0.18), (s * 0.6, -2.25, 0.75), "#55627c", 0.04))
    for k, (x, z, r) in enumerate(((-1.3, 0.12, 0.34), (-0.6, 0.1, 0.42), (0.1, 0.12, 0.36), (0.8, 0.1, 0.44), (1.4, 0.1, 0.32))):
        h.pieces(ball((x, -3.05 + 0.1 * (k % 2), z), (r * 1.2, r, r * 0.8), "#ffffff", None, 9, 6))
    node("Body", h)
    for i, (x, y) in enumerate(((-1.18, -1.5), (1.18, -1.5), (-1.18, 1.45), (1.18, 1.45))):
        node("Wheel%d" % i, wheel(0.74, 0.62, "#39435a", "#ffab2e", "#ffd27a"), (x, 0.74, -y))


def train():
    """6.6 m long, goes along -Y; 3.6 m high."""
    h = Heap()
    h.set(boxy((1.7, 5.4, 0.35), (0, 0.2, 1.05), "#55627c", 0.08))
    h.set(boxy((2.1, 5.2, 0.16), (0, 0.3, 1.3), GOLD, 0.05))
    h.set(drum([(0.0, -1.0), (0.92, -1.0), (0.92, -0.55), (0.98, -0.55), (0.98, -0.38), (0.92, -0.38), (0.92, 0.35), (0.98, 0.35), (0.98, 0.52), (0.92, 0.52), (0.92, 1.35), (1.06, 1.35), (1.06, 1.62), (0.94, 1.68), (0.94, 1.70), (0.0, 1.74)],
               [RED, RED, RED, GOLD, GOLD, BLUE, BLUE, GOLD, GOLD, RED, RED, GOLD, GOLD, "#ffd75e", "#ffe27a", "#ffe27a"], (0, -0.75, 2.2), "y", 18))
    round_eyes(h, lambda x, z: -2.50, 2.42, 0.32, 0.13, False)
    happy_mouth = Heap()
    happy(happy_mouth, lambda x, z: -2.50, 2.50, 30, 0.62)                                            # only the mouth: the rest far away is thrown out
    for kind, parts in happy_mouth.parts.items():
        h.parts.setdefault(kind, []).extend(p for p in parts if abs(p[0][:, 0].mean()) < 5)
    h.set(drum([(0.30, 0.0), (0.26, 0.7), (0.42, 0.95), (0.55, 1.2), (0.50, 1.28), (0.34, 1.28)], [BLUE, BLUE, BLUE, GOLD, GOLD, INK], (0, -1.85, 3.0), "z", 12))
    h.pieces(ball((0, -0.65, 3.12), (0.36, 0.36, 0.42), GOLD, None, 12, 7))
    h.set(lamp((0, -2.35, 3.18), 0.24))
    h.set(boxy((0.4, 0.35, 0.2), (0, -2.2, 3.05), GOLD, 0.05))
    h.set(boxy((2.1, 1.75, 1.0), (0, 1.75, 1.85), RED, 0.12))                                        # the cabin
    for x in (-0.93, 0.93):
        for y in (0.98, 2.52):
            h.set(boxy((0.2, 0.2, 1.15), (x, y, 2.85), RED, 0.05))
    h.set(boxy((1.9, 0.08, 1.0), (0, 2.5, 2.85), "#cfeaff", 0.02))
    h.set(boxy((1.8, 0.08, 1.0), (0, 0.98, 2.85), "#cfeaff", 0.02))
    roof = [(1.42 * math.cos(a), 3.35 + 0.42 * math.sin(a)) for a in [math.pi * k / 8 for k in range(9)]]
    v = [(x, y, z) for y in (0.6, 2.9) for x, z in roof]
    q = [(k + 1, k, 9 + k, 10 + k) for k in range(8)] + [tuple(range(9)), tuple(range(17, 8, -1)), (0, 8, 17, 9)]
    h.faces(v, q, ["#ffce4d"] * 8 + ["#e8a22c"] * 3, "paint_both", flat=True, shade=0.4)
    for s in (-1, 1):  # the driver looks out on both sides: a little penguin with a cap
        x = s * 0.72
        h.pieces(ball((x, 1.72, 2.62), (0.42, 0.42, 0.52), "#2b3350", None, 10, 7), ball((x + s * 0.12, 1.66, 2.55), (0.34, 0.34, 0.42), "#ffffff", None, 9, 6), ball((x, 1.72, 3.05), (0.36, 0.36, 0.30), "#2b3350", None, 10, 6),
                 ball((x + s * 0.12, 1.66, 3.0), (0.28, 0.27, 0.21), "#ffffff", None, 8, 5), ball((x + s * 0.40, 1.62, 2.98), (0.14, 0.10, 0.06), "#ffa02e", None, 6, 4))
        for d in (-0.13, 0.11):
            h.pieces(ball((x + s * 0.37, 1.62 + d, 3.08), (0.04, 0.05, 0.065), INK, None, 6, 4))
        h.set(drum([(0.36, 0.0), (0.40, 0.14), (0.0, 0.2)], ["#2f6fc0", "#3f8fe0", "#3f8fe0"], (x, 1.72, 3.2), "z", 10))
        h.pieces(rope([(x + s * 0.3, 1.35, 2.7), (x + s * 0.62, 1.1, 2.85), (x + s * 0.72, 0.95, 3.1)], [0.12, 0.11, 0.05], "#2b3350", 5, 6, (0, 1, 0)))
        h.set(drum([(0.0, -0.75), (0.3, -0.75), (0.3, 0.55), (0.0, 0.6)], [BLUE, BLUE, GOLD, GOLD], (s * 0.95, -1.55, 1.62), "y", 10))
        h.set(lamp((s * 0.95, -2.17, 1.62), 0.2))
    v = [(-1.15, -2.5, 1.0), (1.15, -2.5, 1.0), (1.35, -3.35, 0.14), (-1.35, -3.35, 0.14), (-1.35, -2.5, 0.14), (1.35, -2.5, 0.14)]     # the grate in front
    h.faces(v, [(0, 3, 2, 1), (0, 4, 3), (1, 2, 5), (0, 1, 5, 4)], [RED] * 6, "paint_both", flat=True, shade=0.5)
    for k in range(5):
        x = -0.92 + 0.46 * k
        h.pieces(rope([(x * 0.85, -2.52, 1.02), (x * 1.13, -3.4, 0.18)], [0.08, 0.08], "#ff8d7a", 2, 5))
    node("Body", h)
    for i, (y, r) in enumerate(((-1.75, 0.55), (-0.35, 0.55), (1.65, 0.85))):
        for s in (-1, 1):
            w = wheel(r, 0.26, BLUE, RED, GOLD)
            for k in range(5):
                a = TAU * k / 5
                w.pieces(rope([(s * 0.12, 0.2 * r * math.cos(a), 0.2 * r * math.sin(a)), (s * 0.12, 0.7 * r * math.cos(a), 0.7 * r * math.sin(a))], [0.06 * (1 + r)] * 2, GOLD, 2, 4, (1, 0, 0)))
            node("Wheel%d%s" % (i, "LR"[s > 0]), w, (s * 1.02, r, -y))
    puff = Heap()
    for x, y, z, r in ((0, 0, 0, 0.42), (0.25, 0.4, 0.4, 0.5), (-0.15, 0.95, 0.75, 0.6), (0.2, 1.5, 0.95, 0.45)):
        puff.pieces(ball((x, y, z), (r, r, r * 0.9), "#ffffff", None, 10, 7))
    node("Puff", puff, (0, 4.6, 1.85))


def robot():
    """3.5 m high, wound up with a key in its back."""
    teal, dark = "#6fd0c4", "#4fb3a8"
    h = Heap()
    h.set(boxy((1.5, 1.05, 1.4), (0, 0, 1.75), teal, 0.12))
    h.set(boxy((1.3, 0.9, 0.3), (0, 0, 0.98), RED, 0.08))
    h.set(boxy((1.02, 0.08, 0.6), (0, -0.55, 1.98), GOLD, 0.03))
    h.set(boxy((0.86, 0.06, 0.44), (0, -0.6, 1.98), "#fff0c9", 0.02))
    h.faces([(0.0, -0.645, 1.80)] + [(0.34 * math.cos(a), -0.645, 1.80 + 0.32 * math.sin(a)) for a in [math.pi * k / 6 for k in range(7)]], [(0, 1 + k, 2 + k) for k in range(6)], ["#6fd38a", "#6fd38a", "#ffd35c", "#ffd35c", "#ff8a5c", "#ff8a5c"], "paint_both")
    h.pieces(rope([(0, -0.66, 1.8), (0.16, -0.66, 2.08)], [0.03, 0.02], INK, 2, 4, (0, 1, 0)))
    for k, c in enumerate((RED, GOLD, "#ff9a3c", BLUE)):
        h.pieces(ball((-0.42 + 0.28 * k, -0.55, 1.38), (0.09, 0.07, 0.09), c, None, 8, 5))
    h.set(drum([(0.3, 0), (0.3, 0.2)], [RED, RED], (0, 0, 2.42), "z", 10))
    head = Heap().set(boxy((1.32, 1.0, 0.95), (0, 0, 3.02), teal, 0.12))
    for s in (-1, 1):
        head.set(drum([(0.0, 0.0), (0.25, 0.0), (0.25, 0.12), (0.19, 0.13), (0.0, 0.13)], [GOLD, GOLD, GOLD, "#ffffff", "#ffffff"], (s * 0.32, -0.48, 3.14), "y", 14))
        head.pieces(ball((s * 0.31, -0.62, 3.14), (0.13, 0.04, 0.14), "#3a87a8", None, 9, 4), ball((s * 0.31, -0.65, 3.14), (0.08, 0.04, 0.09), INK, None, 8, 4), ball((s * 0.31 - 0.04, -0.69, 3.19), (0.035, 0.02, 0.035), "#ffffff", None, 6, 3))
        head.set(drum([(0.0, 0.0), (0.28, 0.0), (0.24, 0.12), (0.14, 0.14), (0.12, 0.22), (0.0, 0.24)], [RED, RED, RED, GOLD, GOLD, GOLD], (s * 0.66, 0, 3.05), "x", 12) if s > 0 else Heap().set(drum([(0.0, 0.0), (0.28, 0.0), (0.24, 0.12), (0.14, 0.14), (0.12, 0.22), (0.0, 0.24)], [RED, RED, RED, GOLD, GOLD, GOLD], (0.66, 0, 3.05), "x", 12), (0, 0, 0), math.pi))
    head.set(boxy((0.66, 0.06, 0.2), (0, -0.51, 2.74), "#ffffff", 0.06))
    for k in range(4):
        head.set(boxy((0.02, 0.02, 0.2), (-0.21 + 0.14 * k, -0.55, 2.74), "#8fa3b8", 0.005))
    head.pieces(rope([(-0.33, -0.56, 2.84), (0, -0.57, 2.62), (0.33, -0.56, 2.84)], [0.025, 0.03, 0.025], INK, 7, 4, (0, 1, 0)))
    head.set(drum([(0.3, 0.0), (0.24, 0.14), (0.0, 0.18)], [RED, RED, RED], (0, 0, 3.48), "z", 12))
    head.pieces(rope([(0, 0, 3.6), (0, 0, 3.9)], [0.04, 0.04], GOLD, 2, 5))
    head.pieces(ball((0, 0, 3.98), (0.12, 0.12, 0.12), "#ffd23c", None, 8, 6), kind="glow")
    node("Body", h)
    joint("Head", head, (0, 2.5, 0))
    for s, name in ((-1, "L"), (1, "R")):
        leg = Heap().set(boxy((0.38, 0.4, 0.75), (s * 0.4, 0, 0.62), dark, 0.07))
        leg.set(drum([(0.0, -0.24), (0.16, -0.24), (0.16, 0.24), (0.0, 0.24)], [GOLD] * 4, (s * 0.4, 0, 0.62), "x", 10))
        leg.set(boxy((0.56, 0.95, 0.3), (s * 0.4, -0.16, 0.22), RED, 0.1, 0.84)).set(boxy((0.6, 1.0, 0.08), (s * 0.4, -0.16, 0.05), GOLD, 0.02))
        joint("Leg" + name, leg, (s * 0.4, 0.95, 0))
        arm = Heap().pieces(ball((s * 0.9, 0, 2.18), (0.24, 0.24, 0.24), RED, None, 10, 7))
        arm.pieces(rope([(s * 0.92, 0, 2.15), (s * 1.08, -0.05, 1.68)], [0.13, 0.13], teal, 2, 8, (0, 1, 0)), rope([(s * 1.08, -0.05, 1.68), (s * 1.08, -0.5, 1.5)], [0.13, 0.12], teal, 2, 8, (1, 0, 0)))
        arm.pieces(ball((s * 1.08, -0.05, 1.67), (0.18, 0.16, 0.16), GOLD, None, 8, 6))
        claw = [(s * 1.08 + 0.2 * math.cos(a), -0.72 - 0.2 * math.sin(a), 1.44) for a in [-1.1 + (math.pi + 2.2 - 0.9 * 2) * k / 7 + 0.0 for k in range(8)]]
        arm.pieces(rope([(x, y, z) for x, y, z in claw], [0.09, 0.11, 0.11, 0.08], RED, 10, 6, (0, 0, 1)))
        joint("Arm" + name, arm, (s * 0.9, 2.18, 0))
    key = Heap().pieces(rope([(0, 0.4, 0), (0, 1.0, 0)], [0.09, 0.09], GOLD, 2, 7))
    for s in (-1, 1):
        ring = [(s * 0.36 + 0.27 * math.cos(TAU * k / 12), 1.12, 0.32 * math.sin(TAU * k / 12)) for k in range(13)]
        key.pieces(rope(ring, [0.10, 0.10], GOLD, 17, 6, (0, 1, 0)))
    node("Key", key, (0, 1.85, 0))


def tricera():
    """A green little triceratops, 4 m long, 2.6 m high."""
    body, belly, frill, k = "#7cc84a", "#f0e6a8", "#a9de62", 1.45
    tail = way([(0, 0.6, 0.66), (0, 1.0, 0.52), (-0.10, 1.38, 0.62)], [0.26, 0.15, 0.04])
    f = melt(0.16, ell((0, 0.10, 0.72), (0.43, 0.64, 0.40)), tail, ell((0, -0.5, 0.84), (0.26, 0.26, 0.24)))
    under = lambda p: p[:, 2] - 0.55 + 1.2 * np.maximum(np.abs(p[:, 0]) - 0.2, 0) + 0.5 * np.maximum(p[:, 1] - 0.5, 0)  # noqa: E731
    back = [(0.30, 0.0, 1.0, 0.10), (-0.30, 0.16, 1.0, 0.11), (0.24, 0.36, 1.02, 0.09), (0.0, 0.1, 1.14, 0.09), (-0.2, 0.46, 1.02, 0.07), (0.40, 0.2, 0.8, 0.08), (-0.41, 0.0, 0.82, 0.08), (0.40, -0.12, 0.72, 0.06), (0.0, 0.62, 0.9, 0.07)]
    one = Heap().pieces(body_(f, (-0.6, -0.85, 0.2), (0.6, 1.5, 1.25), 0.05, 560, body, [(under, belly)]), field=f).set(spots(f, back, "#4e9c34"))
    whole = Heap().set(one, (0, 0, 0), 0.0, k)
    node("Body", whole)
    g = melt(0.12, ell((0, -0.86, 0.98), (0.31, 0.32, 0.30)), ell((0, -1.16, 0.84), (0.21, 0.22, 0.18)), ell((0, -1.33, 0.80), (0.11, 0.10, 0.11)))
    chin = lambda p: p[:, 2] - 0.78 + 0.6 * np.maximum(-p[:, 1] - 1.2, 0)  # noqa: E731
    head = Heap().pieces(skin(g, (-0.5, -1.55, 0.5), (0.5, -0.4, 1.4), 0.045, 420, body, [(chin, belly)]), field=g, soft=[((s * 0.25, -1.06, 0.86), (0.08, 0.10, 0.06), "#ffa08a") for s in (-1, 1)])
    v, c, fs = [], [], []
    n, middle = 12, 1.02
    for s, y in ((1, -0.72), (-1, -0.60)):
        q = len(v)
        v.append((0, y, middle))
        c.append(lin(body))
        for i in range(n + 1):
            a = -0.62 + (math.pi + 1.24) * i / n
            v += [(0.42 * math.cos(a), y + 0.02, middle + 0.42 * math.sin(a)), (0.62 * math.cos(a), y + 0.12, middle + 0.62 * math.sin(a))]
            c += [lin("#c8e87a" if i % 2 and s > 0 else body), lin(frill)]
        for i in range(n):
            a, b, p, r = q + 1 + i * 2, q + 2 + i * 2, q + 3 + i * 2, q + 4 + i * 2
            fs += [(q, a, p), (a, b, r, p)] if s > 0 else [(q, p, a), (a, p, r, b)]
    head.faces(v, fs, A(c), "paint_both", shade=0.35)
    for i in range(9):
        a = -0.50 + (math.pi + 1.0) * i / 8
        head.pieces(rope([(0.57 * math.cos(a), -0.54, middle + 0.57 * math.sin(a)), (0.75 * math.cos(a), -0.50, middle + 0.75 * math.sin(a))], [0.075, 0.015], "#fff0cc", 2, 6, (0, 1, 0)))
    for at, tip, r in (((0.15, -0.98, 1.22), (0.24, -1.32, 1.58), 0.075), ((-0.15, -0.98, 1.22), (-0.24, -1.32, 1.58), 0.075), ((0, -1.27, 0.98), (0, -1.45, 1.22), 0.065)):
        head.pieces(rope([at, tip], [r, 0.015], "#fff0cc", 2, 7, (0, 1, 0)))
    eyes(g, 0.245, -1.02, 1.05, 0.105, head, "#8a5a2c")
    smile(g, [(0.0, -1.42, 0.74), (0.10, -1.34, 0.72), (0.19, -1.18, 0.74), (0.24, -1.05, 0.82)], head)
    joint("Head", Heap().set(head, (0, 0, 0), 0.0, k), (0, 0.9 * k, 0.55 * k))
    for i, (s, y) in enumerate(((-1, -0.30), (1, -0.30), (-1, 0.46), (1, 0.46))):
        leg = Heap()
        fl = melt(0.1, cone((s * 0.28, y, 0.60), (s * 0.29, y, 0.13), 0.19, 0.145), ell((s * 0.29, y - 0.05, 0.08), (0.17, 0.20, 0.09)))
        fl = cut(0.03, fl, lambda p: -p[:, 2])
        leg.pieces(skin(fl, (s * 0.28 - 0.3, y - 0.35, -0.05), (s * 0.28 + 0.3, y + 0.3, 0.9), 0.05, 130, "#72bd42"), field=fl)
        for t in (-1, 0, 1):
            leg.pieces(ball((s * 0.29 + t * 0.09, y - 0.235, 0.05), (0.04, 0.045, 0.045), "#fff0cc", None, 6, 4))
        joint("Leg%d" % i, Heap().set(leg, (0, 0, 0), 0.0, k), (s * 0.28 * k, 0.6 * k, -y * k))


def egg():
    """A spotted egg on two legs that ran away, 3.2 m high."""
    f = lambda p: np.linalg.norm(p * A((1 / 0.99, 1 / 0.99, 1.0)) / A((1, 1, 1.28)) - A((0, 0, 1.92 / 1.28)), axis=1) - 1.0  # noqa: E731
    g = lambda p: (np.linalg.norm(np.stack([p[:, 0] / (1.0 - 0.16 * (p[:, 2] - 1.9)), p[:, 1] / (1.0 - 0.16 * (p[:, 2] - 1.9)), (p[:, 2] - 1.9) / 1.28], 1), axis=1) - 1.0) * 0.8  # noqa: E731
    h = Heap().pieces(skin(g, (-1.4, -1.4, 0.4), (1.4, 1.4, 3.4), 0.10, 620, "#fff2d2"), field=g)
    places = [(-0.7, -0.75, 2.5, 0.30), (0.62, -0.8, 1.55, 0.34), (0.5, -0.65, 2.75, 0.24), (-0.55, -0.9, 1.3, 0.20), (0.05, -0.95, 2.3, 0.13),
              (0.7, 0.75, 2.5, 0.32), (-0.62, 0.8, 1.55, 0.34), (-0.5, 0.65, 2.75, 0.24), (0.55, 0.9, 1.3, 0.22), (0.0, 0.95, 2.15, 0.14), (1.0, 0.0, 1.9, 0.26), (-1.0, 0.05, 2.0, 0.24)]
    h.set(spots(g, places[::2], "#8ccf52", 0.02, 11)).set(spots(g, places[1::2], "#ff9c5a", 0.02, 11))
    zig, n = [], 22
    for i in range(n + 1):
        a = TAU * i / n
        z = 1.88 + (0.13 if i % 2 else -0.13)
        r = (1.0 - 0.16 * (z - 1.9)) * 1.0
        zig.append((r * math.cos(a), r * math.sin(a), z))
    h.pieces(rope(zig, [0.035, 0.035], "#8a6238", 2 * n + 1, 4, (0, 0, 1)))
    for a in (-1.2, 0.4, 2.0, 3.6):
        h.pieces(rope([(1.0 * math.cos(a + d), 1.0 * math.sin(a + d), 1.8 - z) for d, z in ((0, 0), (0.1, 0.2), (0.02, 0.35), (0.12, 0.55))], [0.03, 0.02, 0.008], "#8a6238", 7, 4, (0, 0, 1)))
    node("Body", h)
    for s, name in ((-1, "L"), (1, "R")):
        fl = melt(0.12, cone((s * 0.48, 0.05, 0.85), (s * 0.55, 0.05, 0.28), 0.30, 0.20), ell((s * 0.55, -0.14, 0.16), (0.27, 0.40, 0.17)))
        fl = cut(0.03, fl, lambda p: -p[:, 2])
        leg = Heap().pieces(skin(fl, (s * 0.5 - 0.5, -0.7, -0.05), (s * 0.5 + 0.5, 0.5, 1.3), 0.07, 220, "#c99a5e"), field=fl)
        for t in (-1, 0, 1):
            leg.pieces(ball((s * 0.55 + t * 0.16, -0.50, 0.10), (0.07, 0.10, 0.08), "#fff0cc", None, 7, 5))
        joint("Leg" + name, leg, (s * 0.5, 0.95, 0))


def saucer():
    """Hovers: its origin is 2.6 m over the road; the light below throws karts forward."""
    h = lathe([(0.55, -0.55), (1.0, -0.42), (1.85, -0.10), (2.05, 0.05), (1.95, 0.20), (1.30, 0.42), (1.18, 0.50), (0.95, 0.50), (0.9, 0.35), (0.0, 0.35)],
              ["#7f8fb0", "#93a3c4", "#aebcd8", "#dfe7f5", "#f2f6ff", "#d3dcee", "#a9b6d2", "#7f8fb0", "#6b7a9c", "#6b7a9c"], 24)
    for k in range(12):
        a = TAU * k / 12
        h.pieces(ball((1.98 * math.cos(a), 1.98 * math.sin(a), 0.04), (0.12, 0.12, 0.11), ("#ff8f7a", "#ffe05a", "#7af0b0", "#7fd0ff")[k % 4], None, 7, 5), kind="glow")
        if k % 2:
            h.pieces(ball((1.62 * math.cos(a), 1.62 * math.sin(a), 0.33), (0.17, 0.17, 0.11), ("#ff6f6a", "#6fe08a", "#ffd23c")[k // 2 % 3], None, 8, 5), kind="glow")
    f = melt(0.2, ell((0, 0, 1.0), (0.62, 0.55, 0.58)), ell((0, 0, 0.45), (0.38, 0.34, 0.35)))
    h.pieces(skin(f, (-0.8,) * 2 + (0.1,), (0.8,) * 2 + (1.8,), 0.09, 330, "#8fe05a"), field=f, soft=[((s * 0.38, -0.45, 0.82), (0.12, 0.12, 0.08), "#ffb08a") for s in (-1, 1)])
    h.pieces(ball((0, -0.46, 1.10), (0.29, 0.16, 0.29), "#ffffff", None, 12, 7), ball((0, -0.59, 1.10), (0.18, 0.07, 0.18), "#3f9c8a", None, 10, 5), ball((0, -0.64, 1.10), (0.11, 0.05, 0.12), INK, None, 8, 5), ball((0.06, -0.69, 1.17), (0.04, 0.02, 0.04), "#ffffff", None, 6, 3))
    h.pieces(rope([(-0.18, -0.54, 0.76), (0, -0.56, 0.68), (0.18, -0.54, 0.76)], [0.03, 0.045, 0.03], INK, 7, 5, (0, 1, 0)))
    for s in (-1, 1):
        h.pieces(rope([(s * 0.25, 0, 1.45), (s * 0.40, -0.03, 1.80)], [0.05, 0.04], "#7fd04a", 3, 6, (0, 1, 0)), ball((s * 0.42, -0.03, 1.86), (0.12, 0.12, 0.12), "#a8ee6a", None, 8, 6))
    node("Body", h)
    dome = lathe([(1.16, 0.48), (1.20, 0.9), (1.05, 1.45), (0.70, 1.88), (0.30, 2.06), (0.0, 2.10)], ["#c8efff"] * 5 + ["#ffffff"], 18, kind="glass")
    node("Glass", dome)
    beam = lathe([(1.75, -2.55), (0.75, -0.5)], ["#c9ff9a", "#fff9c0"], 18, kind="glowbeam")
    node("Beam", beam)


def asteroid():
    """A stone with a smile, 1.5 m; its origin is 1.9 m over the road. Ball turns, the face stays."""
    r = 1.45
    dirs = [A((math.sin(k * 2.4) * math.sin(b), math.cos(k * 2.4) * math.sin(b), math.cos(b))) for k, b in enumerate([0.25 + 0.21 * i for i in range(14)])]
    f = melt(0.3, ell((0, 0, 0), (r * 0.95,) * 3), *[ell(tuple(d * r * 0.62), (r * 0.42,) * 3) for d in dirs[::3]])
    paints = []
    for k, d in enumerate(dirs):
        at, big = d * r * 1.12, 0.30 + 0.07 * (k % 3)
        f = cut(0.08, f, lambda p, at=at, big=big: big - np.linalg.norm(p - at, axis=1))
        paints.append((lambda p, at=at, big=big: np.linalg.norm(p - at, axis=1) - big * 1.03, "#6f6890"))
    node("Ball", Heap().pieces(skin(f, (-1.75,) * 3, (1.75,) * 3, 0.11, 1100, "#a59cc4", paints), field=f))
    face = Heap()
    round_eyes(face, lambda x, z: -math.sqrt(max(0.05, (r * 1.08) ** 2 - x * x - z * z)) + 0.02, 0.22, 0.46, 0.17)
    node("Face", face)
    sparks = Heap()
    for k in range(6):
        a = TAU * k / 6
        sparks.set(star(0.20 + 0.06 * (k % 2), "#ffd23c", "#fffbe0"), (2.05 * math.sin(a), 0.9 * math.sin(k * 2.2), 2.05 * math.cos(a)), a)
    node("Sparks", sparks)


def donut():
    """A doughnut that rolls from side to side: Ball (the ring) turns, its Face stays on top. Both sides of it are the same."""
    from kart_sweets import doughnut
    big, thick = 1.22, 0.66
    node("Ball", doughnut(big, thick, "#ff8fc4", 32, 48, 5), (0, big + thick, 0))
    f = Heap()
    z, y = big, -0.60  # round the middle of the ring
    for s in (-1, 1):
        f.pieces(ball((s * 0.36, y, z + 0.14), (0.16, 0.10, 0.23), "#3a1f22", None, 12, 8), ball((s * 0.36 - 0.05, y - 0.09, z + 0.23), (0.06, 0.04, 0.07), "#ffffff", None, 6, 4))
        f.pieces(ball((s * 0.68, y + 0.06, z - 0.12), (0.17, 0.06, 0.10), "#ff6fa0", None, 8, 4))
        f.pieces(rope([(s * 0.24, y + 0.04, z + 0.46), (s * 0.38, y + 0.05, z + 0.51), (s * 0.52, y + 0.07, z + 0.43)], [0.04] * 3, "#7a2f3c", 5, 5, (0, 1, 0)))
    v = [(0.25 * math.cos(a), y - 0.05, z - 0.02 + 0.28 * math.sin(a)) for a in np.linspace(math.pi, TAU, 11)]
    f.faces(v, [tuple(range(11))], ["#7a1f2c"] * 11, "paint_both")
    f.pieces(ball((0, y - 0.06, z - 0.20), (0.14, 0.03, 0.07), "#ff7f92", None, 8, 4))
    node("Face", f, (0, big + thick, 0))


def ginger():
    """The gingerbread man: Body, Head, ArmL, ArmR, LegL, LegR."""
    dough, crust, ice = "#cf8d48", "#9a5a28", "#fff8f0"

    def slab(outline, thick=0.30, y=0.0, colour=dough):
        """A flat biscuit from an outline (x, z) with a soft edge."""
        n = len(outline)
        p = A(outline, float)
        mid = p.mean(0)
        v, c = [], []
        for k, (q, d) in enumerate(((0.0, -thick), (0.80, -thick), (0.96, -thick * 0.72), (1.0, 0.0), (0.96, thick * 0.72), (0.80, thick), (0.0, thick))):
            for a in p:
                e = mid + (a - mid) * q
                v.append((e[0], y + d, e[1]))
                c.append(mix(crust, colour, (1, 1, 0.75, 0.1, 0.75, 1, 1)[k]))
        f = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(6) for i in range(n)]
        return Heap().faces(v, f, A(c), "paint_both", shade=0.18)

    def blob(cx, cz, rx, rz, n=18, bump=0.0):
        return [(cx + rx * math.cos(TAU * i / n), cz + rz * math.sin(TAU * i / n) * (1 + bump * math.cos(TAU * i / n))) for i in range(n)]

    def limb(x0, z0, x1, z1, r0, r1, n=8):
        d = A((x1 - x0, z1 - z0))
        a = math.atan2(d[1], d[0])
        return [(x1 + r1 * math.cos(a + t), z1 + r1 * math.sin(a + t)) for t in np.linspace(-math.pi / 2, math.pi / 2, n)] + [(x0 + r0 * math.cos(a + t), z0 + r0 * math.sin(a + t)) for t in np.linspace(math.pi / 2, 3 * math.pi / 2, n)]

    def wave(x0, z0, x1, z1, y):
        p = [(x0 + (x1 - x0) * t, y, z0 + (z1 - z0) * t + 0.055 * math.sin(t * 16)) for t in np.linspace(0, 1, 9)]
        return rope(p, [0.055] * 9, ice, 16, 5, (0, 1, 0))
    torso = [(0.62, 1.05), (0.70, 1.5), (0.62, 1.95), (0.50, 2.30), (0.0, 2.42), (-0.50, 2.30), (-0.62, 1.95), (-0.70, 1.5), (-0.62, 1.05), (0.0, 0.95)]
    body = slab(torso, 0.32)
    for z, colour in ((2.12, "#3fb558"), (1.72, "#ff9a2e"), (1.32, "#f0508a")):
        body.pieces(ball((0, -0.34, z), (0.14, 0.10, 0.14), colour, None, 10, 6), ball((-0.04, -0.43, z + 0.05), (0.04, 0.03, 0.04), "#ffffff", None, 5, 3))
    node("Body", body)
    head = slab(blob(0, 0.72, 0.86, 0.84, 22), 0.34)
    for s in (-1, 1):
        head.pieces(ball((s * 0.31, -0.36, 0.84), (0.13, 0.08, 0.15), "#ffffff", None, 10, 6), ball((s * 0.55, -0.33, 0.58), (0.13, 0.05, 0.10), "#f58a7c", None, 8, 4))
        head.pieces(rope([(s * 0.18, -0.36, 1.12), (s * 0.32, -0.36, 1.18), (s * 0.44, -0.35, 1.10)], [0.05] * 3, ice, 6, 5, (0, 1, 0)))
        head.pieces(ball((s * 0.30, -0.43, 0.84), (0.055, 0.03, 0.075), "#5a3018", None, 7, 4))
    arc = [(0.36 * math.cos(a), -0.37, 0.52 + 0.26 * math.sin(a)) for a in np.linspace(math.pi, TAU, 9)]
    head.faces(arc, [tuple(range(9))], ["#7a3a24"] * 9, "paint_both")
    head.pieces(rope(arc + [arc[0]], [0.05] * 10, ice, 20, 5, (0, 1, 0)))
    node("Head", head, (0, 2.28, 0))
    for s, name in ((1, "ArmL"), (-1, "ArmR")):
        arm = slab(limb(0, 0, s * 0.92, 0.18, 0.30, 0.33), 0.27)
        arm.pieces(wave(s * 0.70, 0.45, s * 0.62, -0.18, -0.29))
        node(name, arm, (s * 0.52, 1.98, 0))
        leg = slab(limb(0, 0, s * 0.20, -0.86, 0.34, 0.36), 0.29)
        leg.pieces(wave(s * 0.17 - 0.34, -0.58, s * 0.17 + 0.34, -0.58, -0.31))
        node("Leg" + name[3], leg, (s * 0.34, 1.22, 0))


def jelly():
    """A red cube of jelly that wobbles: Body (all of it), Face on it."""
    red, light, dark = "#f0384c", "#ff9aa4", "#b81a38"
    n, half, h = 6, 1.28, Heap()
    v, f, c, ids = [], [], [], {}

    def corner(p):
        key = tuple(round(q, 4) for q in p)
        if key not in ids:
            q = A(p, float)
            r = q * (1.13 - 0.13 * np.linalg.norm(q) / math.sqrt(3) * 1.35)  # round edges
            k = 1.12 - 0.15 * (r[2] * 0.5 + 0.5)
            ids[key] = len(v)
            v.append((r[0] * half * k, r[1] * half * k, (r[2] + 1) * half * 0.98 + 0.06))
            edge = sorted(abs(e) for e in p)[1]
            c.append(mix(mix(dark, red, 0.35 + 0.65 * (r[2] * 0.5 + 0.5)), light, 0.75 * max(0.0, (edge - 0.72) / 0.28)))
        return ids[key]
    for axis in range(3):
        for s in (-1, 1):
            for i in range(n):
                for j in range(n):
                    quad = []
                    for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                        p = [0, 0, 0]
                        p[axis], p[(axis + 1) % 3], p[(axis + 2) % 3] = s, -1 + 2 * a / n, -1 + 2 * b / n
                        quad.append(corner(p))
                    f.append(quad if s > 0 else quad[::-1])
    h.faces(v, f, A(c), "paint", shade=0.22)
    for x, y, z, r in ((-0.85, -1.18, 2.05, 0.16), (-0.98, -1.12, 1.78, 0.09), (0.7, -0.4, 2.62, 0.22), (1.22, 0.5, 1.9, 0.16)):  # shining spots
        h.pieces(ball((x, y, z), (r * 1.3, r * 0.6, r), "#ffe2e4", None, 8, 5))
    node("Body", h)
    g, y = Heap(), -1.36
    for s in (-1, 1):
        g.pieces(ball((s * 0.42, y, 1.62), (0.30, 0.14, 0.36), "#ffffff", None, 14, 9), ball((s * 0.38, y - 0.11, 1.60), (0.17, 0.07, 0.22), "#4a1420", None, 10, 7), ball((s * 0.38 - 0.06, y - 0.17, 1.70), (0.06, 0.03, 0.07), "#ffffff", None, 6, 4))
        g.pieces(ball((s * 0.88, y + 0.06, 1.22), (0.17, 0.06, 0.10), "#ff8f98", None, 8, 4))
        g.pieces(rope([(s * 0.26, y, 2.10), (s * 0.44, y, 2.18), (s * 0.60, y + 0.04, 2.08)], [0.045] * 3, "#8a1428", 6, 5, (0, 1, 0)))
    v = [(0.36 * math.cos(a), y - 0.06, 1.18 + 0.40 * math.sin(a)) for a in np.linspace(math.pi, TAU, 13)]
    g.faces(v, [tuple(range(13))], ["#6a1020"] * 13, "paint_both")
    g.pieces(ball((0, y - 0.07, 0.92), (0.20, 0.04, 0.11), "#ff7f8c", None, 9, 4))
    node("Face", g)


def _gaze(heap, at, r, wide=1.0):
    """A big friendly eye that looks to the front; at = its middle."""
    x, y, z = at
    heap.pieces(ball((x, y, z), (r * wide, 0.62 * r, r * 1.12), "#ffffff", None, 14, 10), ball((x * 0.97, y - 0.42 * r, z), (0.60 * r, 0.34 * r, 0.72 * r), "#2a2036", None, 12, 8),
                ball((x * 0.97 - 0.18 * r, y - 0.72 * r, z + 0.30 * r), (0.20 * r, 0.10 * r, 0.22 * r), "#ffffff", None, 7, 4))


def _laugh(heap, y, z, wide, deep, curve_=0.0, dark="#7a2233", tongue="#ff8a94"):
    """An open laughing mouth: a half moon, its middle at (0, y, z), curve_: how far its corners lie further back."""
    v = [(-wide, y + curve_, z)] + [(wide * q, y + curve_ * q * q, z) for q in (-0.5, 0, 0.5)] + [(wide * math.cos(a), y + curve_ * math.cos(a) ** 2, z - deep * math.sin(a)) for a in np.linspace(0, math.pi, 13)[:-1]]
    heap.faces(v, [tuple(range(len(v)))], [dark] * len(v), "paint_both")
    heap.pieces(ball((0, y - 0.02, z - 0.66 * deep), (0.52 * wide, 0.05, 0.27 * deep), tongue, None, 9, 5))


def crab():
    """The orange crab, 2.6 m wide: Body, EyeL, EyeR, ArmL, ArmR (from the shoulder to the claw), ClawL, ClawR (the small fingers, they snap), Leg0..5 (left ones are even)."""
    main, dark, light = "#f2702c", "#c94a1e", "#ffd2a0"
    h = Heap().pieces(ball((0, 0, 1.12), (1.28, 0.86, 0.80), main, None, 26, 16, [(lambda p: np.hypot(p[:, 0] / 0.72, (p[:, 2] + 0.72) / 0.42) - 1 + 3.0 * (p[:, 1] > 0), light), (lambda p: 0.52 - p[:, 2] + 0.05 * np.sin(p[:, 0] * 5), "#ff8a3c")]))
    _laugh(h, -0.95, 1.18, 0.44, 0.40, 0.06)
    for x, z, r in ((-0.75, 1.62, 0.09), (-0.55, 1.74, 0.07), (0.8, 1.58, 0.09), (0.62, 1.72, 0.06), (0.95, 1.36, 0.07), (-0.95, 1.38, 0.07)):
        h.pieces(ball((x, -0.86 * math.sqrt(max(0.05, 1 - (x / 1.28) ** 2 - ((z - 1.12) / 0.80) ** 2)) * 0.98, z), (r, 0.05, r), "#ffb070", None, 8, 4))
    for s in (-1, 1):
        h.pieces(ball((s * 0.80, -0.68, 1.02), (0.17, 0.08, 0.11), "#ff9a86", None, 8, 4))
    node("Body", h)
    for s, name in ((1, "L"), (-1, "R")):
        e = Heap().pieces(rope([(0, 0, -0.1), (0, 0, 0.52)], [0.13, 0.10], main, 3, 8, (0, 1, 0)), ball((0, 0, 0.72), (0.33, 0.27, 0.34), main, None, 14, 9))
        _gaze(e, (0, -0.15, 0.72), 0.25)
        node("Eye" + name, e, (s * 0.44, 1.80, 0.22))
        a = Heap().pieces(rope([(0, 0, 0), (s * 0.55, -0.06, 0.18), (s * 0.72, -0.08, 0.72)], [0.22, 0.25, 0.20], main, 9, 9, (0, 1, 0)))
        a.pieces(ball((s * 0.78, -0.08, 1.12), (0.50, 0.32, 0.52), main, None, 16, 10))
        a.pieces(rope([(s * 0.98, -0.08, 1.20), (s * 1.18, -0.08, 1.62), (s * 0.98, -0.08, 2.06), (s * 0.72, -0.08, 2.16)], [0.30, 0.29, 0.19, 0.03], main, 12, 9, (0, 1, 0)))
        for k in range(3):
            a.pieces(ball((s * (0.90 - 0.02 * k), -0.20, 1.60 + 0.17 * k), (0.07, 0.06, 0.07), light, None, 6, 4))
        a.pieces(ball((s * 0.98, -0.38, 1.16), (0.12, 0.04, 0.16), "#ffa860", None, 8, 4))
        node("Arm" + name, a, (s * 1.05, 1.12, 0.10))
        c = Heap().pieces(rope([(0, 0, 0), (-s * 0.12, 0, 0.36), (s * 0.02, 0, 0.72)], [0.19, 0.17, 0.03], main, 9, 8, (0, 1, 0)))
        node("Claw" + name, c, (s * 1.53, 2.46, 0.18))
    for k in range(6):
        s, j = (1 if k % 2 == 0 else -1), k // 2
        y = -0.42 + 0.40 * j
        g = Heap().pieces(rope([(0, 0, 0), (s * 0.50, 0, 0.26), (s * 0.80, 0, -0.18), (s * 0.90, 0, -0.80)], [0.14, 0.17, 0.12, 0.03], mix(main, dark, 0.25 + 0.15 * j), 12, 8, (0, 1, 0)))
        node("Leg%d" % k, g, (s * 0.88, 0.80, -y))


def puffer():
    """The puffer fish, 2.3 m thick, its middle at 0: Body (it swells), FinL, FinR, Tail."""
    top, low, yellow = "#6cc4d0", "#fbeec4", "#f8d666"
    r = 1.12
    h = Heap().pieces(ball((0, 0, 0), (r, r, r * 0.97), top, None, 30, 20, [(lambda p: p[:, 2] + 0.16 + 0.10 * np.cos(p[:, 0] * 1.6), low), (lambda p: 0.66 - p[:, 2], "#8ad8de")]))
    k = 0
    for z in (-0.86, -0.58, -0.26, 0.10, 0.44, 0.74, 0.97):
        n = max(1, round(11 * math.sqrt(1 - z * z)))
        for i in range(n):
            a = TAU * (i + 0.5 * (k % 2)) / n
            d = A((math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z))
            if d[1] < -0.45 and -0.45 < z < 0.5 and abs(d[0]) < 0.75:
                continue  # its face
            side = np.cross(d, (0.3, 0.2, 1.0))
            side /= np.linalg.norm(side)
            other = np.cross(d, side)
            tone = "#4fa6b8" if z > -0.2 else "#dcb870"
            foot = [d * r * 0.95 + (side * math.cos(TAU * q / 6) + other * math.sin(TAU * q / 6)) * 0.13 for q in range(6)]
            h.faces(foot + [d * r * 1.24], [(q, (q + 1) % 6, 6) for q in range(6)], [mix(tone, top if z > -0.2 else low, 0.5)] * 6 + [tone], "paint_both", shade=0.25)
        k += 1
    for s in (-1, 1):
        _gaze(h, (s * 0.44, -0.93, 0.24), 0.25)
        h.pieces(ball((s * 0.66, -0.88, -0.06), (0.17, 0.07, 0.11), "#ff9c8c", None, 9, 5))
        h.pieces(rope([(s * 0.30, -0.94, 0.60), (s * 0.43, -0.92, 0.66), (s * 0.55, -0.86, 0.61)], [0.035] * 3, "#2f7486", 5, 5, (0, 1, 0)))
    lips = [(0.25 * math.cos(a), -1.14, -0.14 + 0.19 * math.sin(a)) for a in np.linspace(0, TAU, 13)[:-1]]
    h.faces(lips, [tuple(range(12))], ["#8a2c38"] * 12, "paint_both").pieces(rope(lips + lips[:1], [0.085], yellow, 26, 7, (0, 1, 0)), ball((0, -1.16, -0.23), (0.12, 0.03, 0.06), "#ff8a94", None, 7, 4))
    node("Body", h)

    def fan_(points, colour):
        p = A(points, float)
        n = len(p)
        v = [p[0]] + [q for q in p[1:]]
        return Heap().faces(v, [(0, i, i + 1) for i in range(1, n - 1)], [mix(colour, "#d99a34", 0.45)] + [mix(colour, "#ffffff", 0.45 if i % 2 else 0.0) for i in range(n - 1)], "paint_both")
    for s, name in ((1, "L"), (-1, "R")):
        node("Fin" + name, fan_([(0, 0, 0)] + [(s * 0.72 * math.cos(a) * (1.05 if i % 2 else 0.95), 0.10 + 0.05 * (i % 2), 0.62 * math.sin(a)) for i, a in enumerate(np.linspace(-1.0, 1.1, 8))], yellow), (s * 1.02, -0.05, 0.16))
    node("Tail", fan_([(0, 0, 0)] + [(0.05 * (i % 2), 0.95 * math.cos(a) * (1.05 if i % 2 else 0.93), 0.78 * math.sin(a)) for i, a in enumerate(np.linspace(-1.05, 1.05, 9))], yellow), (0, 0.02, -1.0))


def octo():
    """The violet octopus, 2.9 m tall: Body, Arm0..Arm7 from the front left all round; each is modelled as if it pointed to +X and turned at its place."""
    main, dark, light = "#a77ae0", "#7a4fc0", "#f6a8b8"
    f = melt(0.28, ell((0, 0.10, 2.02), (0.98, 0.90, 0.94)), cone((0, 0, 1.3), (0, 0, 0.62), 0.74, 0.92))
    h = Heap().pieces(body_(f, (-1.4, -1.4, 0.2), (1.4, 1.4, 3.3), 0.13, 900, main, [(lambda p: 2.72 - p[:, 2] + 0.4 * np.abs(p[:, 0]), "#c39cf0")]), field=f)
    y = -0.80
    for s in (-1, 1):
        _gaze(h, (s * 0.36, y + 0.02, 1.62), 0.25)
        h.pieces(ball((s * 0.66, y + 0.10, 1.32), (0.17, 0.08, 0.11), "#ff9ab4", None, 9, 5))
        h.pieces(rope([(s * 0.22, y + 0.02, 1.98), (s * 0.35, y + 0.01, 2.05), (s * 0.48, y + 0.06, 1.99)], [0.035] * 3, dark, 5, 5, (0, 1, 0)))
    _laugh(h, y - 0.07, 1.34, 0.25, 0.27, 0.05)
    for x, z, r in ((0.62, 2.45, 0.13), (0.78, 2.18, 0.10), (0.70, 1.95, 0.07)):
        h.pieces(ball((x, -0.52, z), (r, 0.10, r * 1.2), dark, None, 9, 5))
    h.pieces(ball((-0.42, -0.62, 2.52), (0.20, 0.10, 0.13), "#ead6ff", None, 9, 5))
    node("Body", h)
    up = [(0, 0, 0), (0.55, 0, -0.22), (1.05, 0, -0.02), (1.22, 0, 0.55), (1.12, 0, 1.0), (1.36, 0, 1.24)]
    down = [(0, 0, 0), (0.55, 0, -0.36), (1.10, 0, -0.48), (1.62, 0, -0.38), (1.90, 0, -0.02), (1.72, 0, 0.22)]
    for k in range(8):
        a = TAU * (k + 0.5) / 8 - math.pi / 2
        pts, r = up if k in (1, 3, 4, 6) else down, [0.34, 0.30, 0.25, 0.19, 0.12, 0.05]
        g = Heap().pieces(rope(pts, r, main if k % 2 else mix(main, dark, 0.22), 20, 9, (0, 1, 0)))
        c = curve(pts, 20)
        q = np.interp(np.linspace(0, 1, 20), np.linspace(0, 1, 6), r)
        t = np.gradient(c, axis=0)
        for i in range(5, 18, 2):  # suckers on its lower and outer side
            n = A((t[i][2], 0, -t[i][0]))
            n /= np.linalg.norm(n)
            for side in (-0.5, 0.5):
                g.pieces(ball(c[i] + n * q[i] * 0.86 + A((0, side * q[i], 0)), (0.42 * q[i],) * 3, light, None, 7, 4))
        node("Arm%d" % k, Heap().set(g, turn=a), (0.62 * math.cos(a), 0.62, -0.62 * math.sin(a)))


def spook():
    """The friendly ghost with its bow tie, 2.9 m tall, its hem hangs at 0: Body, Face, Tail (sways behind it), ArmL, ArmR, Bow."""
    white, edge = "#f6fbff", "#a8cdec"
    rows = [(1.10, 0.0), (1.00, 0.30), (0.96, 0.75), (0.98, 1.25), (0.98, 1.75), (0.86, 2.25), (0.58, 2.66), (0.26, 2.86), (0.0, 2.90)]
    h = lathe(rows, lambda a, k: mix(edge, white, min(1.0, 0.15 + 0.24 * k)), 30, lambda a, k: 1 + (0.09, 0.05, 0.02)[min(k, 2)] * math.sin(6 * a + 0.5) * (k < 3), "paint", 0.45)
    v, f, c = [(0, 0, 0.35)], [], [lin(edge)]  # closed below
    for i in range(20):
        a = TAU * i / 20
        v.append((1.0 * math.cos(a), 1.0 * math.sin(a), 0.12))
        c.append(mix(edge, "#5f8fc4", 0.4))
    h.faces(v, [(0, 1 + (i + 1) % 20, 1 + i) for i in range(20)], A(c), "paint_both")
    node("Body", h)
    g, y = Heap(), -0.98
    for s in (-1, 1):
        g.pieces(ball((s * 0.34, y + 0.06, 1.98), (0.155, 0.08, 0.23), "#22344c", None, 14, 9), ball((s * 0.34 - 0.05, y - 0.02, 2.07), (0.055, 0.03, 0.075), "#ffffff", None, 7, 4))
        g.pieces(ball((s * 0.62, y + 0.20, 1.68), (0.19, 0.08, 0.11), "#ffb3b8", None, 10, 5))
        g.pieces(rope([(s * 0.24, y + 0.09, 2.34), (s * 0.36, y + 0.10, 2.40), (s * 0.47, y + 0.16, 2.35)], [0.028] * 3, "#5f87ad", 5, 5, (0, 1, 0)))
    _laugh(g, y - 0.02, 1.74, 0.24, 0.27, 0.05, "#33475f", "#8fa4bd")
    node("Face", g)
    t = Heap().pieces(rope([(0, 0.0, 0.0), (0.10, 0.55, -0.05), (0.02, 1.05, 0.12), (0.12, 1.45, 0.42)], [0.62, 0.44, 0.24, 0.05], mix(white, edge, 0.35), 14, 14, (1, 0, 0)))
    node("Tail", t, (0, 0.55, -0.62))
    for s, name in ((1, "L"), (-1, "R")):
        node("Arm" + name, Heap().pieces(rope([(-s * 0.15, 0.05, -0.1), (s * 0.35, -0.05, 0.10), (s * 0.80, -0.10, 0.48)], [0.32, 0.29, 0.20], white, 10, 12, (0, 1, 0))), (s * 0.86, 1.42, 0.05))
    b = Heap()
    for s in (-1, 1):
        shape = [(0.06, 0.13), (0.62, 0.34), (0.72, 0.10), (0.66, -0.12), (0.72, -0.30), (0.60, -0.36), (0.06, -0.13)]
        v = [(s * x, -0.10 + 0.05 * (i % 2), z) for i, (x, z) in enumerate(shape)]
        back = [(x, q + 0.16, z) for x, q, z in v]
        n = len(shape)
        b.faces(v + back + [(s * 0.42, -0.24, 0.0)], [(i, (i + 1) % n, 2 * n) for i in range(n)] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], [mix(RED, "#a81c2c", 0.35 * (i == 0 or i == n - 1)) for i in range(n)] + ["#a81c2c"] * n + ["#f4685c"], "paint_both", shade=0.25)
        for x, z in ((0.28, 0.02), (0.44, 0.16), (0.46, -0.14), (0.61, 0.04), (0.60, 0.24), (0.61, -0.26)):
            b.pieces(ball((s * x, -0.10 - 0.13 * (1 - abs(x - 0.42) / 0.45), z), (0.055, 0.035, 0.055), "#ffffff", None, 7, 4))
    b.pieces(ball((0, -0.16, 0), (0.17, 0.14, 0.17), RED, None, 12, 8), ball((0.0, -0.30, 0.02), (0.05, 0.02, 0.05), "#ffffff", None, 6, 3))
    node("Bow", b, (0, 1.20, 0.98))


def jack():
    """The pumpkin that runs, 2.9 m tall: Body (with its face), LegL, LegR."""
    r, mid, tall = 1.32, 1.72, 1.08
    main, groove, light = "#f7902e", "#c85c16", "#ffb44c"
    flat = tall / r

    def rib(a):
        return 1 - 0.12 * abs(math.cos(5 * a)) ** 5
    p = [(r * math.sin(a), mid - tall * math.cos(a) * (1.0 if math.cos(a) > 0 else 0.93)) for a in np.linspace(0.12, math.pi - 0.12, 15)]
    h = lathe([(0, p[0][1] + 0.05)] + p + [(0, p[-1][1] - 0.10)], lambda a, k: mix(mix(main, light, 0.6 * max(0.0, (k - 6) / 10)), groove, 0.85 * abs(math.cos(5 * a)) ** 7), 60, lambda a, k: rib(a), "paint", 0.4)

    def on(x, z, out=0.02):
        """A place on its front."""
        q = max(0.03, 1 - (x / r) ** 2 - ((z - mid) / tall) ** 2)
        a = math.atan2(-math.sqrt(q), x / r)
        return x, -math.sqrt(q) * r * rib(a) - out, z

    def cut_(points, deep="#5a2312", rim="#d9701c"):
        m = A(points, float).mean(0)
        for q, out, tone in ((1.16, 0.015, rim), (1.0, 0.035, deep)):
            pts = m + (A(points, float) - m) * q
            k = len(pts)
            v, c = [on(*m, out)], [lin(tone)]
            for e in (0.5, 1.0):
                v += [on(*(m + (w - m) * e), out) for w in pts]
                c += [lin(tone)] * k
            f = [(0, 1 + i, 1 + (i + 1) % k) for i in range(k)] + [(1 + i, 1 + k + i, 1 + k + (i + 1) % k, 1 + (i + 1) % k) for i in range(k)]
            h.faces(v, f, A(c), "paint_both")
    for s in (-1, 1):  # eyes like bows that laugh
        up = [(s * 0.52 + 0.27 * math.cos(a), mid + 0.10 + 0.42 * math.sin(a)) for a in np.linspace(0, math.pi, 9)]
        cut_(up + [(s * 0.52 + 0.16 * math.cos(a), mid + 0.12 + 0.15 * math.sin(a)) for a in np.linspace(math.pi, 0, 5)])
    cut_([(-0.11, mid + 0.02), (0.11, mid + 0.02), (0, mid + 0.22)])
    up, down = [], []
    for i in range(17):
        x = -0.76 + 1.52 * i / 16
        z = mid - 0.20 + 0.16 * (x / 0.76) ** 2
        up.append((x, z - (0.15 if i in (4, 5, 11, 12) else 0)))
        down.append((x, z - 0.56 * math.sqrt(max(0.0, 1 - (x / 0.78) ** 2)) + (0.14 if i in (6, 7, 10, 11) else 0)))
    for q, tone, out in ((0.05, "#d9701c", 0.015), (0.0, "#5a2312", 0.035)):
        v = []
        for (x, a), (_, b) in zip(up, down):
            v += [on(x * (1 + q), a + q, out), on(x * (1 + q), (a + b) / 2, out), on(x * (1 + q), b - q, out)]
        f = [(3 * i + j, 3 * i + j + 1, 3 * i + j + 4, 3 * i + j + 3) for i in range(16) for j in range(2)]
        h.faces(v, f, [tone] * len(v), "paint_both")
    tongue = [(0.34 * math.cos(a), mid - 0.60 + 0.12 * math.sin(a)) for a in np.linspace(0, TAU, 13)[:-1]]
    h.faces([on(x, z, 0.055) for x, z in tongue], [tuple(range(12))], ["#d9663a"] * 12, "paint_both")
    top = mid + tall * 0.9
    h.pieces(rope([(0, 0, top - 0.12), (0.02, 0, top + 0.18), (0.16, 0, top + 0.44), (0.42, 0, top + 0.62)], [0.30, 0.20, 0.17, 0.20], "#6a9a3c", 9, 10, (0, 1, 0)))
    curl = [(0.35 + 0.5 * t + 0.16 * math.sin(t * 9), -0.1, top + 0.22 + 0.16 * math.cos(t * 9) + 0.12 * t) for t in np.linspace(0, 1, 12)]
    h.pieces(rope(curl, [0.045] * 11 + [0.02], "#7fb04a", 24, 5, (0, 1, 0)))
    node("Body", h, (0, 0, 0))
    for s, name in ((1, "L"), (-1, "R")):
        g = Heap().pieces(rope([(0, 0, 0.12), (s * 0.05, 0.02, -0.30), (s * 0.05, 0.0, -0.58)], [0.27, 0.22, 0.22], main, 8, 11, (0, 1, 0)))
        g.pieces(ball((s * 0.06, -0.20, -0.66), (0.30, 0.46, 0.24), light, None, 16, 9), ball((s * 0.06, -0.16, -0.80), (0.29, 0.44, 0.10), groove, None, 14, 5))
        node("Leg" + name, g, (s * 0.56, 0.90, 0.0))


def knight():
    """The penguin in its armour, 3.2 m tall: Body, Head, ArmL, ArmR, LegL, LegR, Scarf."""
    tin, dark, light, gold, blue = "#aab6cc", "#6d7a98", "#dbe4f4", "#e8b03c", "#4a98dc"
    h = lathe([(0.0, 0.78), (0.60, 0.80), (0.80, 1.02), (0.86, 1.38), (0.80, 1.74), (0.60, 1.98), (0.0, 2.02)], [dark, dark, tin, light, light, tin, tin], 24)
    for x in (0.0,):  # the ridge of the breast plate
        h.pieces(rope([(x, -0.80, 1.06), (x, -0.90, 1.40), (x, -0.80, 1.76)], [0.035] * 3, dark, 7, 5))
    h.set(lathe([(0.83, 0.99), (0.90, 1.02), (0.90, 1.12), (0.84, 1.14)], [gold] * 4, 24))
    for i in range(8):  # its skirt of plates
        a = TAU * (i + 0.5) / 8
        w = 0.36
        d, e = A((math.cos(a), math.sin(a), 0)), A((-math.sin(a), math.cos(a), 0))
        v = [d * q + e * w * k * m + A((0, 0, z)) for q, z, m in ((0.86, 1.00, 0.95), (1.02, 0.74, 1.1), (1.05, 0.60, 1.12), (1.05, 0.54, 1.12)) for k in (-1, 1)]
        h.faces(v, [(0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 7, 6)], [light, light, tin, tin, gold, gold, gold, gold], "paint_both", shade=0.3)
    for s in (-1, 1):
        h.pieces(ball((s * 0.62, -0.60, 1.62), (0.05, 0.04, 0.05), dark, None, 6, 4))
    node("Body", h)
    g = Heap().pieces(ball((0, 0, 0.52), (0.72, 0.66, 0.66), "#252c40", None, 22, 14))
    for s in (-1, 1):  # the face of the penguin
        g.pieces(ball((s * 0.23, -0.47, 0.50), (0.27, 0.22, 0.32), "#ffffff", None, 14, 10))
        g.pieces(rope([(s * 0.13, -0.70, 0.55), (s * 0.23, -0.71, 0.64), (s * 0.33, -0.68, 0.55)], [0.032] * 3, "#252c40", 7, 6, (0, 1, 0)))
        g.pieces(ball((s * 0.36, -0.62, 0.38), (0.10, 0.05, 0.06), "#ffa8ae", None, 8, 5))
    g.pieces(ball((0, -0.52, 0.30), (0.34, 0.20, 0.16), "#ffffff", None, 12, 7))
    g.pieces(ball((0, -0.76, 0.46), (0.15, 0.20, 0.08), "#ffa02c", None, 10, 7), ball((0, -0.70, 0.36), (0.12, 0.13, 0.08), "#d9402c", None, 10, 6), ball((0, -0.72, 0.30), (0.12, 0.14, 0.045), "#f08a20", None, 10, 5))
    v, f, c = [], [], []  # the helmet, open in front
    n, m = 30, 9
    for k in range(m + 1):
        e = -0.62 + (math.pi / 2 + 0.62) * k / m
        for i in range(n + 1):
            gap = 0.98 if k < 5 else 0.0
            a = -math.pi / 2 + gap + (TAU - 2 * gap) * i / n
            v.append((0.86 * math.cos(e) * math.cos(a), 0.80 * math.cos(e) * math.sin(a), 0.56 + 0.84 * math.sin(e)))
            c.append(mix(dark, light, 0.25 + 0.08 * k))
    for k in range(m):
        f += [(k * (n + 1) + i, k * (n + 1) + i + 1, (k + 1) * (n + 1) + i + 1, (k + 1) * (n + 1) + i) for i in range(n)]
    g.faces(v, f, A(c), "paint_both", shade=0.25)
    chin = [(0.80 * math.cos(a), 0.80 * math.sin(a), 0.10 + 0.05 * math.cos(2 * a)) for a in np.linspace(-math.pi + 0.35, -0.35, 9)]
    g.pieces(rope(chin, [0.13] * 9, tin, 16, 8, (0, 0, 1)))
    vis, f, c = [], [], []  # the visor that is pushed up, with its slits
    n = 16
    for i in range(n + 1):
        a = -math.pi + 0.10 + (math.pi - 0.20) * i / n
        for q, z in ((0.92, 0.80), (0.98, 0.92), (0.93, 1.16), (0.76, 1.32)):
            vis.append((q * math.cos(a), (q + 0.10 * math.sin(-a) ** 6) * math.sin(a), 0.86 + (z - 0.86) * (0.25 + 0.75 * math.sin(-a) ** 0.6)))
        c += [lin(dark), lin(light), lin(light), lin(tin)]
    g.faces(vis, [(4 * i + j, 4 * i + 4 + j, 4 * i + 5 + j, 4 * i + 1 + j) for i in range(n) for j in range(3)], A(c), "paint_both", shade=0.25)
    for k in range(7):
        a = -math.pi / 2 + (k - 3) * 0.24
        q = 0.985 + 0.10 * math.sin(-a) ** 6
        g.pieces(rope([(q * math.cos(a), q * math.sin(a), 0.95), (0.955 * q * math.cos(a), 0.955 * q * math.sin(a), 1.13)], [0.04, 0.04], "#2c344c", 2, 6, (1, 0, 0)))
    for s in (-1, 1):
        g.pieces(ball((s * 0.90, -0.04, 0.84), (0.09, 0.17, 0.17), light, None, 10, 6))
    g.pieces(rope([(0, -0.55, 1.26), (0, -0.20, 1.50), (0, 0.25, 1.48), (0, 0.66, 1.12)], [0.07, 0.12, 0.12, 0.05], light, 12, 8))
    node("Head", g, (0, 1.98, 0))
    k_ = Heap()
    ring = [(0.62 * math.cos(a), 0.58 * math.sin(a), 0.03 * math.sin(3 * a)) for a in np.linspace(0, TAU, 17)]
    k_.pieces(rope(ring, [0.17] * 17, blue, 30, 8, (0, 0, 1)))
    k_.set(boxy((0.34, 0.12, 0.62), (0.40, -0.80, -0.36), blue, 0.05))
    for i in range(4):
        k_.set(boxy((0.06, 0.07, 0.14), (0.28 + 0.08 * i, -0.80, -0.73), mix(blue, "#ffffff", 0.3), 0))
    node("Scarf", k_, (0, 1.98, 0))
    for s, name in ((1, "L"), (-1, "R")):
        a = Heap().pieces(ball((s * 0.10, 0, 0.02), (0.36, 0.38, 0.34), light, None, 14, 9), rope([(s * 0.10, 0, -0.05), (s * 0.32, -0.04, -0.42), (s * 0.40, -0.20, -0.78)], [0.17, 0.18, 0.20], tin, 8, 9, (0, 1, 0)))
        a.pieces(rope([(s * 0.10 + 0.35 * math.cos(t), 0.37 * math.sin(t), -0.14) for t in np.linspace(0, TAU, 13)], [0.05] * 13, gold, 18, 5, (0, 0, 1)))
        a.pieces(rope([(s * 0.36 + 0.21 * math.cos(t), -0.10 + 0.21 * math.sin(t), -0.55) for t in np.linspace(0, TAU, 11)], [0.045] * 11, gold, 14, 5, (0, 0, 1)))
        a.pieces(ball((s * 0.42, -0.27, -0.94), (0.21, 0.23, 0.21), light, None, 12, 8))
        node("Arm" + name, a, (s * 0.84, 1.72, 0))
        g = Heap().pieces(rope([(0, 0, 0.05), (0, -0.02, -0.38), (0, 0, -0.62)], [0.27, 0.25, 0.25], tin, 7, 11, (0, 1, 0)), ball((0, -0.20, -0.30), (0.20, 0.13, 0.20), light, None, 11, 7))
        g.pieces(ball((0, -0.16, -0.68), (0.28, 0.46, 0.17), light, None, 14, 8)).set(boxy((0.52, 0.80, 0.08), (0, -0.14, -0.80), dark, 0.03))
        node("Leg" + name, g, (s * 0.36, 0.84, 0))


def crossing():
    """The post beside a railway; LampA and LampB burn in turn. The racers see its back (+Y)."""
    h = Heap()
    for k in range(7):
        h.set(drum([(0.13, 0.48 * k), (0.13, 0.48 * (k + 1))], [RED if k % 2 else "#ffffff"] * 2, (0, 0, 0), "z", 8))
    for s in (-1, 1):  # the cross
        for k in range(5):
            t = -1 + 0.5 * k
            h.set(boxy((0.52, 0.10, 0.28), (0, 0, 0), "#ffffff" if k % 2 else RED, 0.04), (s * t * 0.62, 3.45 + t * 0.42, -0.1 - 0.03 * s), roll=-s * 0.6)
    h.set(boxy((1.7, 0.18, 0.5), (0, 0.05, 2.35), "#3b4860", 0.10))
    for s in (-1, 1):
        h.pieces(ball((s * 0.52, 0.16, 2.35), (0.23, 0.08, 0.23), "#7a2f38", None, 12, 5))
    h.set(drum([(0.0, 0.0), (0.34, 0.0), (0.30, 0.22), (0.16, 0.36), (0.0, 0.40)], [GOLD] * 5, (0, 0, 3.95), "z", 12))
    node("Post", h)
    for s, name in ((-1, "LampA"), (1, "LampB")):
        node(name, Heap().pieces(ball((s * 0.52, 0.22, 2.35), (0.30, 0.12, 0.30), "#ff5a4a", None, 14, 6), ball((s * 0.52, 0.30, 2.40), (0.14, 0.06, 0.14), "#ffd9c8", None, 8, 4), kind="glow"))


def rails():
    """31 m long along X, lying across the road."""
    h = Heap()
    for k in range(26):
        h.set(boxy((0.5, 2.5, 0.05), (-15.0 + 1.2 * k, 0, 0.0), "#c98a4e" if k % 2 else "#d99c5c", 0.02))
    for s in (-1, 1):
        h.set(boxy((31.0, 0.16, 0.10), (0, s * 0.85, 0.04), "#aeb9cc", 0.03))
    node("Rails", h)


def tunnel():
    """A toy tunnel of blocks; its mouth looks at -Y, inside it is dark. 4.6 m wide."""
    h = Heap()
    colors = (RED, GOLD, BLUE, "#6fc85a")
    for s in (-1, 1):
        for k in range(3):
            h.set(boxy((0.95, 3.2, 1.25), (s * 2.05, 0, 0.62 + 1.25 * k), colors[(k + (s > 0)) % 4], 0.12))
    for k in range(5):
        a = math.pi * (k + 0.5) / 5
        h.set(boxy((1.45, 3.2, 0.95), (0, 0, 0), colors[k % 4], 0.12), (2.05 * math.cos(a), 3.75 + 1.25 * math.sin(a), 0), roll=math.pi / 2 - a)
    dark = [(1.62 * math.cos(math.pi * k / 10), 0.0, 3.7 + 0.95 * math.sin(math.pi * k / 10)) for k in range(11)] + [(-1.62, 0, 0), (1.62, 0, 0)]
    h.faces(dark, [tuple(range(13))], ["#2b2f4a"], "paint_both")
    node("Tunnel", h)


KINDS = {f.__name__: f for f in (snowball, plow, train, robot, tricera, egg, saucer, asteroid, donut, ginger, jelly, crab, puffer, octo, spook, jack, knight, crossing, rails, tunnel)}

if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for one in names or KINDS:
        reset()
        KINDS[one]()
        name_ = one if one in ("crossing", "rails", "tunnel") else "mover_" + one
        bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "kart", name_ + ".glb"), export_format="GLB", export_yup=True, export_apply=False, export_animations=False)
        print("model kart/%s: %d triangles" % (name_, sum(len(p.vertices) - 2 for o in bpy.data.objects if o.type == "MESH" for p in o.data.polygons)))
