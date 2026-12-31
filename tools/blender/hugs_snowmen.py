"""The crowd of loving snowmen (docs/references/hug_snowmen.jpg): assets/models/hugs/snowman_<id>.glb, for hundreds of them drawn as MultiMeshes.
Every snowman is one mesh with one material; what each point belongs to stands in its UVs as in tiny.py: UV.x = part, UV.y = height of its joint, UV2 = x and z of
the joint. Parts: 0 body, 1 and 2 feet, 3 and 4 arms, 5 head, 6 and 7 wings, 8 a coil spring, 9 and 10 skis (left = -x first); 20 more = it stands on the
spring. assets/shaders/hugs.gdshader moves them. Godot axes, metres, the front looks to +z.
Usage: tools/blender/build.sh "hugs_snowmen.py [id ...]" """
import json
import math
import os
import struct
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from factory_parts import A, NONE, OUT, TAU, Heap, aim, bake, ball, lin, mix, pin, place, put, rbox, rope, rot, slab, spun  # noqa: E402

SNOW, SNOW_LOW = "#f8fbff", "#86b4e4"
COAL, TWIG, TWIG_DARK = "#26324a", "#8a5232", "#5f351f"
CARROT, CARROT_LIGHT, BLUSH = "#fa6410", "#ff8a28", "#ff8f98"
MOUTH, TONGUE = "#8e2436", "#ff8088"
STEEL, STEEL_DARK, STEEL_LIGHT = "#a4adb9", "#6b7584", "#dfe6ee"


class Man:
    """Heaps by part and their joints."""

    def __init__(self):
        self.parts, self.joints = {}, {}

    def __call__(self, part, joint=None):
        if joint is not None:
            self.joints[part] = joint
        self.joints.setdefault(part, (0, 0, 0))
        return self.parts.setdefault(part, Heap())


class Egg:
    """A round body of snow: things can be stuck to its skin. a = to the side, e = up (radians from its middle)."""

    def __init__(self, at, size):
        self.at, self.size = A(at, float), A(size, float)

    def on(self, a, e, up=0.0):
        d = A((math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)))
        n = d / self.size
        n /= np.linalg.norm(n)
        return self.at + d * self.size + n * up, n

    def snow(self, h, around=11, rings=6, cut=-0.8, top=1.0):
        """top < 1: open above (something covers it)."""
        a0, a1 = math.asin(cut), math.asin(top)
        p = []
        for k in range(rings + 1):
            b = a0 + (a1 - a0) * k / rings
            t = 0.5 + 0.5 * math.sin(b)
            p.append((max(math.cos(b), 0) if k < rings or top < 1 else 0, math.sin(b), mix(SNOW_LOW, SNOW, min(1.0, t * 1.35) ** 0.8)))
        place(h, spun(p, around, hard=80), self.at, NONE, self.size)
        return self

    def spot(self, h, a, e, w, tall, color, n=6, up=0.012, sharp=0.0, turn=0.0, under=1.0, over=1.0, center=None):
        """A flat round spot on the skin, w and tall in radians. under, over: how much of its lower and upper half."""
        v, m = [], []
        for i in range(n):
            q = TAU * (i + 0.5) / n + turn
            x, y = math.sin(q) * w, math.cos(q) * tall
            p, k = self.on(a + x, e + y * (over if y > 0 else under), up)
            v.append(p)
            m.append(k)
        put(h, v, [list(range(n))], A([lin(color)] * n), normals=m, shade=0.1)

    def line(self, h, points, thick, color, up=0.014):
        """A drawn line of (a, e)."""
        v, m, f = [], [], []
        for i, (a, e) in enumerate(points):
            t = thick * (0.45 if i in (0, len(points) - 1) else 1.0)
            for s in (-1, 1):
                p, k = self.on(a, e + s * t, up)
                v.append(p)
                m.append(k)
        for i in range(len(points) - 1):
            f.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
        put(h, v, f, A([lin(color)] * len(v)), normals=m, shade=0.1)

    def face(self, h, mouth="smile", eyes="open", nose=1.0, big=1.0, lift=0.15, ice=False):
        for s in (-1, 1):
            if eyes == "open":
                self.spot(h, s * 0.40, 0.20 + lift, 0.115 * big, 0.155 * big, COAL if not ice else "#1f5f93", 7, 0.012)
                self.spot(h, s * 0.40 - 0.035, 0.27 + lift, 0.042 * big, 0.05 * big, "#ffffff", 4, 0.020)
            else:  # laughing or asleep
                k = 1 if eyes == "happy" else -1
                self.line(h, [(s * 0.40 + x * 0.17, 0.19 + lift + k * (0.10 - 0.11 * x * x)) for x in (-1, -0.4, 0.4, 1)], 0.040, COAL)
            self.spot(h, s * 0.62, -0.05 + lift, 0.15, 0.10, BLUSH if not ice else "#8fd0f0", 6, 0.008)
        p, n = self.on(0, 0.04 + lift, -0.02)
        r = self.size[0] * 0.17
        if nose > 0.5:
            tip = p + A((0.10, 0.06, 1.0)) * self.size[0] * 0.80 * nose
            spun([(r, 0, CARROT), (r * 0.62, 0.5, CARROT_LIGHT), (0, 1, CARROT)], 5, p, aim(p, tip) * A((1, np.linalg.norm(tip - p), 1)), h)
        else:
            ball(p, r * 1.05, CARROT_LIGHT, CARROT, 6, 3, h=h)
        if mouth == "smile":
            self.line(h, [(x * 0.30, -0.30 + lift + 0.11 * x * x) for x in (-1, -0.45, 0.45, 1)], 0.035, COAL)
        elif mouth == "coals":
            for x in (-1, -0.36, 0.36, 1):
                self.spot(h, x * 0.34, -0.33 + lift + 0.15 * x * x, 0.055, 0.06, COAL if not ice else "#1f5f93", 4)
        else:
            top = -0.17 + lift
            v = [(-0.30, top + 0.05), (0, top), (0.30, top + 0.05), (0.20, top - 0.21), (0, top - 0.29), (-0.20, top - 0.21)]
            q = [self.on(a, e, 0.013) for a, e in v]
            put(h, [w[0] for w in q], [(0, 1, 5), (1, 2, 3), (1, 3, 4), (1, 4, 5)], A([lin(MOUTH)] * 6), normals=[w[1] for w in q], shade=0.1)
            self.spot(h, 0, top - 0.20, 0.13, 0.065, TONGUE, 5, 0.018)

    def buttons(self, h, at=(0.62, 0.32, 0.02), color=COAL, w=0.10):
        for e in at:
            self.spot(h, 0, e, w, w, color, 6, 0.018)


def twig(h, a, b, r=0.034, hand=True, color=TWIG):
    """An arm of wood from a to b with three fingers."""
    a, b = A(a, float), A(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    m = (a + b) / 2 - A((0, 0.025, 0))
    rope([a - d * 0.04, m, b], r, color, 4, h, sizes=[r * 1.15, r, r * 0.9])
    if hand:
        side = np.cross(d, (0, 0, 1.0))
        side /= np.linalg.norm(side)
        for k in (-1, 0, 1):
            tip = b + (d * (1.0 if k else 1.25) + side * k * 0.75) * 0.115
            spun([(r * 1.0, 0, color), (0, 1, TWIG_DARK if color == TWIG else color)], 3, b - d * 0.02, aim(b, tip) * A((1, np.linalg.norm(tip - b), 1)), h)


def arms(man, at, reach=0.36, up=0.26, r=0.034, hands=(True, True), color=TWIG, parts=(3, 4)):
    """at = (x, y, z) of the right shoulder; the arms are held out, up to hug."""
    for s, part, hand in ((-1, parts[0], hands[0]), (1, parts[1], hands[1])):
        a = (s * at[0], at[1], at[2])
        twig(man(part, a), a, (a[0] + s * reach, a[1] + up, a[2] + 0.06), r, hand, color)


def scarf(h, y, r, thick, colors, end=0.30, side=0.42, wide=0.13, deep=1.0, around=12, front=0.0, tail=True, away=0.0):
    """Round the neck; colors go round in stripes; its end hangs in front."""
    prof = [(r + thick * 0.35, -thick * 0.85), (r + thick * 0.62, thick * 0.40), (r * 0.80, thick * 1.0)]
    ring = Heap()
    v, n, f, c = [], [], [], []
    for i in range(around):
        for j in range(2):  # sharp stripes: every stripe has its own corners
            t = TAU * (i + j) / around
            for k, (q, w) in enumerate(prof):
                v.append((q * math.sin(t), y + w, q * math.cos(t) * deep))
                m = A((math.sin(t), (-0.5, 0.30, 0.95)[k], math.cos(t)))
                n.append(m / np.linalg.norm(m))
                c.append(lin(colors[i % len(colors)]) * (0.80, 1.0, 1.0)[k])
        b = i * 6
        f += [(b + k, b + 3 + k, b + 4 + k, b + 1 + k) for k in range(2)]
    put(ring, v, f, A(c), normals=n, shade=0.25)
    place(h, ring, (0, 0, front))
    if tail:
        a = side
        p = A(((r + thick * 0.6) * math.sin(a), y, (r + thick * 0.75) * math.cos(a) * deep + front))
        rows = 4 if len(colors) > 1 else 2
        for k in range(rows):  # the hanging end
            q0, q1 = k / rows, (k + 1) / rows
            b0, b1 = (p + A((0.01, -end * q, 0.11 * math.sin(q * 2.2) + away * min(1, q * 2))) for q in (q0, q1))
            s = A((math.cos(a), 0, -math.sin(a))) * wide / 2
            o = A((math.sin(a), 0.25, math.cos(a)))
            put(h, [b0 - s, b0 + s, b1 + s * 1.06, b1 - s * 1.06], [(0, 3, 2, 1)], A([lin(colors[k % len(colors)])] * 4), normals=[o] * 4, shade=0.1)
        for k in range(3):  # fringe
            q = b1 + s * (k - 1) * 0.72
            put(h, [q - s * 0.28, q + s * 0.28, q + A((0, -0.05, 0.0))], [(0, 2, 1)], A([lin(colors[(rows - 1) % len(colors)]) * 0.8] * 3), normals=[o] * 3, shade=0.1)


def beanie(h, egg, color, dark, light, pom, y=0.30, tall=0.95, tilt=-0.18, wide=1.09, around=9):
    """A knitted hat with a rolled edge; y: where its edge lies on the head (-1..1)."""
    r = egg.size[0]
    w = math.sqrt(1 - y * y) * wide
    one = spun([(w * 0.98, 0.0, dark), (w * 1.10, 0.05, dark), (w * 1.10, 0.30, color), (w * 0.99, 0.32, dark), (w * 0.94, 0.60, color), (w * 0.62, tall * 0.92, light), (0, tall, light)], around, hard=60)
    m = rot(0, tilt, 0)
    place(h, one, egg.at + A((0, y * r, -0.02)), m, r)
    top = egg.at + m @ A((0, tall * r, 0)) + A((0, y * r + 0.05, -0.02))
    ball(top, r * 0.30, pom, mix(pom, "#a9b8cc", 0.5), 6, 3, h=h)


def foot(man, s, x, z, size, y=None):
    h = man(1 if s < 0 else 2, (s * x, size[1] * 1.6, z - size[2] * 0.4))
    ball((s * x, size[1] * 0.85, z), 1.0, SNOW, SNOW_LOW, 6, 3, size, h, cut=-0.7)


# --- the twelve ---

def plain():
    m = Man()
    belly = Egg((0, 0.37, 0), (0.42, 0.39, 0.40)).snow(m(0))
    belly.buttons(m(0), (0.62, 0.30, 0.0))
    head = Egg((0, 0.90, 0.02), (0.295, 0.285, 0.285)).snow(m(5, (0, 0.68, 0)), 11, 6)
    head.face(m(5))
    scarf(m(0), 0.685, 0.245, 0.075, ("#e4333c", "#ffffff"))
    arms(m, (0.34, 0.56, 0.02))
    return m


def baby():
    m = Man()
    belly = Egg((0, 0.22, 0), (0.24, 0.215, 0.225)).snow(m(0), 10, 5)
    belly.buttons(m(0), (0.50, 0.05), w=0.13)
    head = Egg((0, 0.50, 0.02), (0.225, 0.20, 0.21)).snow(m(5, (0, 0.36, 0)), 10, 4, top=0.6)
    head.face(m(5), nose=0.3, big=1.35, lift=-0.08)
    beanie(m(5), head, "#3d86d6", "#2a66b3", "#64a7ec", "#fff6e8", 0.24, 0.95, -0.16, 1.12)
    for s in (-1, 1):
        foot(m, s, 0.115, 0.10, (0.085, 0.06, 0.10))
    arms(m, (0.20, 0.32, 0.03), 0.19, 0.12, 0.024)
    return m


def hat():
    m = Man()
    Egg((0, 0.31, 0), (0.36, 0.33, 0.345)).snow(m(0), 10, 4).buttons(m(0), (0.50, 0.12), w=0.11)
    Egg((0, 0.76, 0), (0.27, 0.24, 0.26)).snow(m(0), 9, 4, -0.7).buttons(m(0), (0.40, -0.05), w=0.13)
    head = Egg((0, 1.14, 0.02), (0.235, 0.23, 0.23)).snow(m(5, (0, 0.95, 0)), 10, 4, top=0.7)
    head.face(m(5), "coals")
    scarf(m(0), 0.96, 0.195, 0.065, ("#3fa53a", "#2f8a2f"), 0.27, wide=0.12)
    top = spun([(0.18, -0.012, "#1d2230"), (0.335, 0.0, "#1d2230"), (0.335, 0.035, "#4a5468"), (0.20, 0.035, "#2b3346"), (0.198, 0.035, "#e23b40"), (0.198, 0.12, "#e23b40"), (0.198, 0.12, "#333c50"),
                (0.225, 0.37, "#3b455b"), (0, 0.385, "#5a6680")], 9, hard=40)
    place(m(5), top, (0, 1.30, 0.0), rot(0, -0.10, -0.10))
    arms(m, (0.24, 0.80, 0.02), 0.40, 0.22, 0.030)
    return m


def fat():
    m = Man()
    belly = Egg((0, 0.50, 0), (0.71, 0.50, 0.66)).snow(m(0), 12, 4, -0.9, 0.7)
    chest = Egg((0, 0.90, 0), (0.55, 0.36, 0.51)).snow(m(0), 12, 3, -0.4, 0.9)
    chest.buttons(m(0), (0.42, 0.08), w=0.075)
    head = Egg((0, 1.29, 0.04), (0.375, 0.32, 0.35)).snow(m(5, (0, 1.06, 0)), 11, 5)
    head.face(m(5), big=0.85, nose=0.7)
    scarf(m(0), 1.10, 0.335, 0.105, ("#2f7fc4", "#2f7fc4", "#f3bb45"), 0.40, 0.45, 0.19, around=12, away=0.10)
    for s in (-1, 1):
        foot(m, s, 0.40, 0.44, (0.19, 0.12, 0.17))
    arms(m, (0.50, 0.98, 0.04), 0.42, 0.26, 0.046)
    return m


def ski():
    m = Man()
    Egg((0, 0.46, 0), (0.33, 0.32, 0.32)).snow(m(0), 10, 4).buttons(m(0), (0.55, 0.2), w=0.12)
    head = Egg((0, 0.93, 0.02), (0.275, 0.26, 0.265)).snow(m(5, (0, 0.74, 0)), 10, 4, top=0.6)
    head.face(m(5), lift=-0.02)
    beanie(m(5), head, "#ffb52e", "#e48e15", "#ffd060", "#fff6e8", 0.32, 0.92, -0.16)
    for s, part in ((-1, 9), (1, 10)):
        h = m(part, (s * 0.17, 0, 0))
        w = 0.075
        x = s * 0.17
        side = [(-0.55, 0.05), (0.50, 0.05), (0.68, 0.17), (0.74, 0.20)]
        v = [(x + q * w * (0.6 if i in (0, 3) else 1), y + u, z) for i, (z, y) in enumerate(side) for q, u in ((-1, 0), (1, 0), (1, 0.035), (-1, 0.035))]
        f = [(4 * i + k, 4 * i + (k + 1) % 4, 4 * i + 4 + (k + 1) % 4, 4 * i + 4 + k) for i in range(3) for k in (0, 1, 2, 3)]
        put(h, v, f, A([lin("#e8323c") * (0.7 if i % 4 < 2 else 1.0) for i in range(len(v))]), shade=0.3)
        ball((x, 0.12, 0.05), 1.0, "#55607a", "#333c50", 6, 3, (0.085, 0.09, 0.14), h, cut=-0.3)
    for s, part in ((-1, 3), (1, 4)):
        a = (s * 0.27, 0.60, 0.05)
        h = m(part, a)
        b = A((s * 0.52, 0.72, 0.18))
        twig(h, a, b, 0.032, False)
        ball(b, 0.055, "#3a4459", "#262d3d", 6, 3, h=h)
        pin(b + A((0, 0.10, 0.02)), b + A((s * 0.10, -0.64, -0.24)), 0.016, "#7d8798", 4, h=h)
        pin(b + A((0, 0.13, 0.02)), b + A((0, 0.0, 0.0)), 0.030, "#e8323c", 5, h=h, both=False)
        t = b + A((s * 0.09, -0.57, -0.21))
        spun([(0, 0, "#4d576b"), (0.065, 0, "#4d576b"), (0, 0.035, "#8d97a8")], 6, t, h=h)
    return m


def spring():
    m = Man()
    top = 0.42
    coil, turns = [], 3.5
    steps = 26
    for i in range(steps + 1):
        q = i / steps
        a = q * turns * TAU
        coil.append((0.185 * math.sin(a), 0.045 + (top - 0.06) * q, 0.185 * math.cos(a)))
    rope(coil, 0.036, lambda q: mix("#78828f", "#e2e8ef", 0.35 + 0.35 * math.sin(q * turns * TAU + 0.6)), 3, m(8, (0, top, 0)))
    belly = Egg((0, 0.62, 0), (0.305, 0.27, 0.29)).snow(m(20), 10, 5, -0.85)
    belly.buttons(m(20), (0.42, 0.02), w=0.13)
    head = Egg((0, 1.03, 0.02), (0.27, 0.26, 0.26)).snow(m(25, (0, 0.84, 0)), 11, 5)
    head.face(m(25), "laugh", "happy")
    arms(m, (0.26, 0.76, 0.02), 0.34, 0.24, 0.032, parts=(23, 24))
    return m


def flowers():
    m = Man()
    belly = Egg((0, 0.37, 0), (0.40, 0.38, 0.38)).snow(m(0), 10, 5)
    belly.buttons(m(0), (0.55, 0.25), w=0.10)
    head = Egg((0, 0.90, 0.02), (0.29, 0.28, 0.28)).snow(m(5, (0, 0.68, 0)), 11, 5)
    head.face(m(5), "laugh")
    scarf(m(0), 0.685, 0.24, 0.075, ("#8f5bd0", "#b684ea"), 0.30)
    a = (-0.32, 0.56, 0.06)
    h = m(3, a)
    b = A((-0.50, 0.60, 0.26))
    twig(h, a, b, 0.034, False)
    ball(b, 0.06, TWIG, TWIG_DARK, 5, 3, h=h)
    spun([(0.03, 0, "#3f9a46"), (0.13, 0.28, "#5fbf57"), (0.0, 0.30, "#3f9a46")], 6, b - A((0, 0.12, 0)), rot(0, 0.15, 0.12), h)
    spun([(0.055, 0.0, "#ff8fb8"), (0.085, 0.10, "#ffb3d0")], 6, b - A((0, 0.02, 0)), rot(0, 0.15, 0.12), h)
    top = b + A((-0.05, 0.30, 0.05))
    for x, y, z, r, c in ((0.0, 0.10, 0.06, 0.115, "#f5414c"), (-0.15, 0.03, 0.05, 0.095, "#3f9bf0"), (0.13, 0.0, 0.10, 0.095, "#ffd02e"), (-0.05, -0.05, 0.13, 0.10, "#ff7fb4"), (0.04, 0.09, -0.10, 0.09, "#b06be8")):
        n = A((x * 1.6, 0.75, z * 2.0 + 0.35))
        n /= np.linalg.norm(n)
        flower(h, top + A((x, y, z)), n, r, c, "#ffe27a" if c != "#ffd02e" else "#ff9a2e")
    a = (0.32, 0.56, 0.02)
    twig(m(4, a), a, (0.68, 0.80, 0.08))
    return m


def flower(h, at, n, r, color, heart):
    """Five petals as one star with a raised middle, looking along n."""
    m = aim((0, 0, 0), n, (0.1, 0.2, 1))
    v, c = [at + n * r * 0.22], [lin(color) * 0.8]
    for i in range(10):
        a = TAU * i / 10
        q = r * (1.0 if i % 2 == 0 else 0.62)
        v.append(at + m @ A((q * math.sin(a), 0, q * math.cos(a))))
        c.append(lin(color) * (1.0 if i % 2 == 0 else 0.72))
    put(h, v, [(0, 1 + i, 1 + (i + 1) % 10) for i in range(10)], A(c), normals=[n] * 11, shade=0.15)
    k = at + n * r * 0.30
    put(h, [k + m @ A((r * 0.34 * math.sin(TAU * i / 5), 0, r * 0.34 * math.cos(TAU * i / 5))) for i in range(5)], [(0, 1, 2, 3, 4)], A([lin(heart)] * 5), normals=[n] * 5, shade=0.0)


def box():
    m = Man()
    h = m(0)
    w, tall = 0.44, 0.50
    r = rot(0.0)
    card, dark, light = "#d9a05e", "#a8703a", "#efc48b"
    for k in range(4):  # walls, inside and outside
        t = rot(k * math.pi / 2)
        for z, c, s in ((w, card if k % 2 == 0 else "#c98f4e", 1), (w - 0.02, dark, -1)):
            v = [t @ A(q) for q in ((-w, 0, z), (w, 0, z), (w, tall, z), (-w, tall, z))]
            put(h, v, [(0, 1, 2, 3)], A([lin(c) * (0.8 if i < 2 and s > 0 else 1.0) for i in range(4)]), normals=[t @ A((0, 0, s))] * 4, shade=0.15)
        q0, q1 = A((0, 0, w)), A((0, 0.05 if k % 2 == 0 else 0.12, w + 0.23))
        v = [t @ (A((x, tall, 0)) + q) for x, q in ((-w, q0), (w, q0), (w - 0.05, q1), (-w + 0.05, q1))]
        for s, c in ((1, light), (-1, dark)):  # an open flap
            put(h, [p + A((0, 0.004 * s, 0)) for p in v], [(0, 1, 2, 3)], A([lin(c)] * 4), normals=[(0, s, 0)] * 4, shade=0.1)
    put(h, [(-0.07, 0.30, w + 0.004), (0.07, 0.30, w + 0.004), (0.07, tall, w + 0.004), (-0.07, tall, w + 0.004)], [(0, 1, 2, 3)], A([lin("#f6dcae")] * 4), normals=[(0, 0, 1)] * 4, shade=0.1)
    belly = Egg((0, 0.50, 0), (0.33, 0.30, 0.32)).snow(m(0), 10, 4, -0.2)
    belly.buttons(m(0), (0.45, ), w=0.11)
    head = Egg((0, 0.96, 0.03), (0.285, 0.275, 0.275)).snow(m(5, (0, 0.76, 0)), 11, 6)
    head.face(m(5), "laugh")
    arms(m, (0.27, 0.68, 0.06), 0.38, 0.25)
    return m


def pot():
    m = Man()
    belly = Egg((0, 0.37, 0), (0.40, 0.38, 0.38)).snow(m(0), 10, 5)
    belly.buttons(m(0), (0.55, 0.25), w=0.10)
    head = Egg((0, 0.89, 0.02), (0.285, 0.275, 0.275)).snow(m(5, (0, 0.68, 0)), 11, 4, top=0.55)
    head.face(m(5), "laugh", lift=-0.02)
    scarf(m(0), 0.685, 0.24, 0.075, ("#e4333c", "#c4242e"), 0.30, around=10)
    p = spun([(0.27, 0.0, STEEL_DARK), (0.315, 0.0, STEEL_LIGHT), (0.315, 0.04, STEEL_LIGHT), (0.29, 0.05, STEEL_DARK), (0.285, 0.24, STEEL), (0.25, 0.29, STEEL_LIGHT), (0, 0.30, "#c3ccd7")], 10, hard=40)
    t = rot(0, -0.16, 0.10)
    at = head.at + A((0, 0.115, -0.02))
    place(m(5), p, at, t)
    for s in (-1, 1):
        rope([at + t @ A(q) for q in ((s * 0.29, 0.10, 0.07), (s * 0.385, 0.10, 0.05), (s * 0.385, 0.10, -0.05), (s * 0.29, 0.10, -0.07))], 0.022, STEEL_DARK, 3, m(5))
    a = (-0.32, 0.56, 0.02)
    twig(m(3, a), a, (-0.68, 0.80, 0.08))
    a = (0.32, 0.56, 0.04)
    h = m(4, a)
    b = A((0.56, 0.66, 0.22))
    twig(h, a, b, 0.034, False)
    n = A((0.35, 0.25, 0.9))
    lid = spun([(0.21, 0.0, "#8a5428"), (0.225, 0.02, "#8a5428"), (0.21, 0.045, "#d08f4b"), (0.13, 0.05, "#e0a35c"), (0.13, 0.05, "#c07f3e"), (0, 0.055, "#d08f4b")], 9, hard=30)
    k = aim((0, 0, 0), n, (0, 1, 0.1))
    place(h, lid, b + A((0.03, 0.04, 0.02)), k)
    ball(b + A((0.03, 0.04, 0.02)) + n * 0.075, 0.045, "#8a5428", "#643a18", 6, 3, h=h)
    return m


def sleepy():
    m = Man()
    belly = Egg((0, 0.37, 0), (0.40, 0.38, 0.38)).snow(m(0), 10, 5)
    belly.buttons(m(0), (0.62, 0.30, -0.02), w=0.09)
    head = Egg((0, 0.90, 0.02), (0.29, 0.28, 0.28)).snow(m(5, (0, 0.68, 0)), 11, 5, top=0.7)
    head.face(m(5), "laugh", "asleep", lift=0.0)
    h = m(5)
    # a night cap: white fur, a long tip falling to the side
    w = 0.285
    t = rot(0, -0.12, 0.10)
    at = head.at + A((0, 0.10, -0.01))
    place(h, spun([(w * 0.95, -0.02, "#c9d8ea"), (w * 1.12, 0.03, "#ffffff"), (w * 1.05, 0.10, "#ffffff"), (w * 0.9, 0.11, "#dce7f3")], 10, hard=70), at, t)
    line = [(0, 0.09, 0), (-0.02, 0.21, -0.02), (-0.14, 0.30, -0.02), (-0.31, 0.22, 0.02), (-0.38, 0.05, 0.06), (-0.385, -0.06, 0.08)]
    rope([at + t @ A(q) for q in line], 0, lambda q: mix("#2f7ad0", "#5aa0ee", min(1, 0.2 + q)), 8, h, sizes=[w * 0.97, w * 0.80, 0.155, 0.09, 0.05, 0.03])
    ball(at + t @ A((-0.385, -0.10, 0.085)), 0.075, "#ffffff", "#c9d8ea", 6, 4, h=h)
    a = (-0.32, 0.55, 0.06)
    h = m(3, a)  # the pillow
    pil, q = [], rot(0.45, -0.10, 0.28)
    n = 12
    c0 = A((-0.36, 0.40, 0.36))
    ring = []
    for i in range(n):
        g = TAU * (i + 0.5) / n
        k = 1.0 / max(abs(math.sin(g)), abs(math.cos(g))) ** 0.8
        ring.append(A((math.sin(g) * 0.215 * k, math.cos(g) * 0.165 * k, 0)))
    v = [c0 + q @ p for p in ring] + [c0 + q @ A((0, 0, s * 0.10)) + q @ (p * 0.55) for s in (1, -1) for p in ring[::3]] 
    nn = [q @ (p / np.linalg.norm(p) + A((0, 0, 0.5))) for p in ring] + [q @ A((0, 0, s)) for s in (1, -1) for _ in range(4)]
    f = []
    for s in (0, 1):
        base = n + 4 * s
        f.append([base + i for i in range(4)])
        for i in range(4):
            for j in range(3):
                f.append((3 * i + j, (3 * i + j + 1) % n, base + (i if j < 2 else (i + 1) % 4)))
            f.append(((3 * i + 2) % n, base + (i + 1) % 4, base + i))
    nn = A(nn)
    put(h, v, f, A([lin("#a9b8f0")] * n + [lin("#ffffff")] * 8), normals=nn / np.linalg.norm(nn, axis=1, keepdims=True), shade=0.3)
    twig(h, a, (-0.42, 0.44, 0.50), 0.036, True)
    a = (0.32, 0.56, 0.02)
    twig(m(4, a), a, (0.66, 0.82, 0.08))
    return m


def wings():
    m = Man()
    y = 0.10
    belly = Egg((0, 0.37 + y, 0), (0.34, 0.33, 0.33)).snow(m(0), 10, 4, -0.9)
    belly.buttons(m(0), (0.55, 0.22), w=0.11)
    head = Egg((0, 0.86 + y, 0.02), (0.285, 0.275, 0.275)).snow(m(5, (0, 0.66 + y, 0)), 11, 5)
    head.face(m(5), "laugh")
    for s, part in ((-1, 6), (1, 7)):
        joint = A((s * 0.10, 0.56 + y, -0.28))
        h = m(part, tuple(joint))
        for line, mid, colors in (([(0.02, 0.06), (0.22, 0.42), (0.46, 0.52), (0.60, 0.40), (0.54, 0.14), (0.30, 0.0)], (0.36, 0.26), ("#f0569c", "#ff9cc9", "#ffe27a")),
                                  ([(0.02, 0.0), (0.30, -0.02), (0.46, -0.14), (0.40, -0.34), (0.22, -0.36), (0.06, -0.18)], (0.26, -0.17), ("#f0569c", "#a5dcf5", "#ffe27a"))):
            for side in (1, -1):
                def at(p, k=1.0):
                    q = A(mid) + (A(p) - A(mid)) * k
                    return joint + A((s * q[0], q[1] * 0.96, -0.10 * q[0] - 0.24 * max(q[1], 0) + side * 0.006))
                v = [at(p) for p in line] + [at(p, 0.80) for p in line] + [at(p, 0.80) + A((0, 0, side * 0.003)) for p in line] + [at(p, 0.33) for p in line]
                k = len(line)
                f = [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)] + [(2 * k + i, 2 * k + (i + 1) % k, 3 * k + (i + 1) % k, 3 * k + i) for i in range(k)] + [tuple(range(3 * k, 4 * k))]
                c = [lin(colors[0])] * (2 * k) + [lin(colors[1])] * k + [lin(colors[2])] * k
                put(h, v, f, A(c), normals=[(0, 0.45, 0.9 * side)] * len(v), shade=0.1)
    for s in (-1, 1):
        foot(m, s, 0.14, 0.06, (0.085, 0.085, 0.09))
    arms(m, (0.27, 0.54 + y, 0.06), 0.33, 0.22)
    return m


def ice():
    m = Man()
    deep, mid, light = "#6cbbe8", "#abe0f7", "#eafaff"

    def cube(h, size, at, turn, taper=0.94):
        rbox(size, at, mid, 0.07, rot(turn), light, taper, h, False, low=deep)
        x, y, z = (q / 2 for q in size)
        r = rot(turn)
        for k in range(4):  # shine across a corner of every wall
            t = rot(turn + k * math.pi / 2)
            half = x if k % 2 else z
            wide = z if k % 2 else x
            v = [A(at) + t @ A((a * wide, b * y, half * (1 - 0.03 * (b + 1)) + 0.006)) for a, b in ((-0.72, 0.15), (-0.72, 0.62), (-0.25, 0.70), (-0.50, 0.40))]
            put(h, v, [(0, 1, 2, 3)], A([lin("#f4fdff")] * 4), normals=[t @ A((0, 0.2, 1))] * 4, shade=0)
        return A(at)
    patch = spun([(0.52, 0.0, "#8ccbee"), (0.47, 0.035, "#c9ecfb"), (0, 0.04, "#c9ecfb")], 11, wobble=lambda a, y: 1 + 0.10 * math.sin(3 * a) + 0.06 * math.sin(5 * a + 1))
    cube(m(0), (0.72, 0.52, 0.66), (0, 0.28, 0), 0.10)
    cube(m(0), (0.56, 0.46, 0.54), (0, 0.76, 0), -0.12)
    head = m(5, (0, 0.98, 0))
    s = 0.46
    cube(head, (s, 0.44, s), (0, 1.22, 0.02), 0.06, 0.96)
    front = 0.02 + s / 2 + 0.012

    def tile(h, x, y, z, w, tall, color, n=6):
        put(h, [(x + w * math.sin(TAU * (i + 0.5) / n), y + tall * math.cos(TAU * (i + 0.5) / n), z) for i in range(n)], [tuple(range(n))[::-1]], A([lin(color)] * n), normals=[(0, 0, 1)] * n, shade=0)
    for q in (-1, 1):
        tile(head, q * 0.10, 1.29, front, 0.040, 0.052, "#17527f")
        tile(head, q * 0.10 - 0.012, 1.31, front + 0.008, 0.015, 0.018, "#ffffff", 4)
    for x in (-1, -0.36, 0.36, 1):
        tile(head, x * 0.10, 1.11 + 0.035 * x * x, front, 0.018, 0.018, "#17527f", 5)
    p = A((0, 1.21, front - 0.02))
    tip = p + A((0.03, 0.02, 0.22))
    spun([(0.05, 0, CARROT), (0.03, 0.5, CARROT_LIGHT), (0, 1, CARROT)], 6, p, aim(p, tip) * A((1, 0.22, 1)), head)
    for y in (0.66, 0.78, 0.88):
        tile(m(0), 0.02, y, 0.292, 0.032, 0.032, "#17527f")
    place(m(0), patch)
    arms(m, (0.27, 0.84, 0.03), 0.38, 0.24, 0.034, color="#5d6b80")
    return m


BOOK = {f.__name__: f for f in (plain, baby, hat, fat, ski, spring, flowers, box, pot, sleepy, wings, ice)}


# --- writing ---

def to_srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def write(name, man):
    solids = [(Heap().set(h), (0, 0, 0)) for h in man.parts.values()]
    for h in man.parts.values():
        bake(h, solids, 0.50, 0.28, 32)((0, 0, 0))
    points, index = {}, []
    for part, h in man.parts.items():
        joint = man.joints[part]
        for parts in h.parts.values():
            for v, t, n, c in parts:
                p = v[t]
                flat = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
                keep = np.linalg.norm(flat, axis=1) > 1e-9
                bad = np.sum(flat * n.sum(1), 1) < 0
                p, n, c = p.copy(), n.copy(), to_srgb(c)
                p[bad], n[bad], c[bad] = p[bad][:, ::-1], n[bad][:, ::-1], c[bad][:, ::-1]
                for a, b, q in zip(p[keep].reshape(-1, 3), n[keep].reshape(-1, 3), c[keep].reshape(-1, 3)):
                    b = b / max(np.linalg.norm(b), 1e-9)
                    key = (*np.round((a[0], a[2], -a[1]), 4), *np.round((b[0], b[2], -b[1]), 2), *np.round(q * 255).astype(int), part, *np.round(joint, 4))
                    index.append(points.setdefault(key, len(points)))
    k = A(list(points), float)
    normal = k[:, 3:6] / np.maximum(np.linalg.norm(k[:, 3:6], axis=1, keepdims=True), 1e-9)
    color = np.hstack([k[:, 6:9], np.full((len(k), 1), 82)]).astype(np.uint8)  # alpha: roughness, see the shader
    data, views, accessors = bytearray(), [], []

    def store(array, kind, wide, goal, **more):
        while len(data) % 4:
            data.append(0)
        views.append({"buffer": 0, "byteOffset": len(data), "byteLength": array.nbytes, "target": goal})
        data.extend(np.ascontiguousarray(array).tobytes())
        accessors.append({"bufferView": len(views) - 1, "componentType": kind, "count": len(array), "type": wide, **more})
        return len(accessors) - 1
    at = k[:, :3].astype(np.float32)
    use = {"POSITION": store(at, 5126, "VEC3", 34962, min=at.min(0).tolist(), max=at.max(0).tolist()), "NORMAL": store(normal.astype(np.float32), 5126, "VEC3", 34962),
           "COLOR_0": store(color, 5121, "VEC4", 34962, normalized=True), "TEXCOORD_0": store(k[:, [9, 11]].astype(np.float32), 5126, "VEC2", 34962),
           "TEXCOORD_1": store(k[:, [10, 12]].astype(np.float32), 5126, "VEC2", 34962)}
    index = store(A(index, np.uint16), 5123, "SCALAR", 34963)
    while len(data) % 4:
        data.append(0)
    info = {"asset": {"version": "2.0", "generator": "tools/blender/hugs_snowmen.py"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"name": "Snowman", "mesh": 0}],
            "meshes": [{"name": "Snowman", "primitives": [{"attributes": use, "indices": index, "material": 0}]}], "materials": [{"name": "tiny"}],
            "accessors": accessors, "bufferViews": views, "buffers": [{"byteLength": len(data)}]}
    text = json.dumps(info, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    os.makedirs(os.path.join(OUT, "hugs"), exist_ok=True)
    with open(os.path.join(OUT, "hugs", "snowman_%s.glb" % name), "wb") as file:
        file.write(struct.pack("<4sII", b"glTF", 2, 28 + len(text) + len(data)))
        file.write(struct.pack("<I4s", len(text), b"JSON") + text)
        file.write(struct.pack("<I4s", len(data), b"BIN\0") + data)
    body = A([p[:3] for p, q in zip(k, k[:, 9]) if q % 20 in (0, 1, 2, 5, 8)])
    print("model snowman %s: %d triangles, %d points, %.2f m tall, radius %.2f, with arms %.2f" % (name, accessors[index]["count"] // 3, len(k), at[:, 1].max(), np.percentile(np.hypot(body[:, 0], body[:, 2]), 97), np.abs(at[:, 0]).max()), flush=True)


if __name__ == "__main__":
    for one in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []) or BOOK:
        write(one, BOOK[one]())
