"""The gliders one buys for "the last one on the floe" (picture: docs/references/floe_gliders.jpg). (0, 0, 0) is between the raised wings of the
penguin, its head reaches up to about 0.8, so everything big hangs higher. What moves (alpha 0..0.5) flaps up and down: scripts/world/floe/floe_glider.gd.
Usage: tools/blender/build.sh "floe_gliders.py [name ...]" """
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from floe_kit import build  # noqa: E402
from floe_toys import BLACK, BLUE, GOLD, ORANGE, RED, TAU, WHITE, YELLOW, ahead, ball, fin, finish, ring, skin, spin  # noqa: E402
from shapes import blob, sheet, tube  # noqa: E402
from slide_kit import M, ROPE, SNOW, put  # noqa: E402

WOODEN = ("handle", "#a06a3c")
PINK, LEAF, SKY, AQUA, PURPLE = ("pink", "#ff7fb0"), ("leaf", "#55c24f"), ("sky", "#45b0ee"), ("aqua", "#3fc9c0"), ("purple", "#8a5be0")


def handles(top, x=0.50, y=0.0, wide=None):
    """Two ropes with a wooden grip each, from what flies down to the wings of the penguin."""
    parts = []
    for s in (-1, 1):
        x0 = (wide if wide is not None else x) * s
        parts.append(tube("rope", [(x0, y, top), ((x0 + x * s) / 2 + 0.02 * s, y, top * 0.6), (x * s, y, 0.22)], 0.020, M(ROPE), around=5, steps=2, up=(0, 1, 0)))
        parts.append(ball(0.038, (x * s, y, 0.22), ROPE, 7, 4))
        parts.append(tube("loop", [(x * s, y, 0.22), (x * s, y - 0.10, 0.02), (x * s, y + 0.10, 0.02)], 0.017, M(ROPE), around=5, steps=1, closed=True, up=(1, 0, 0)))
        parts.append(tube("grip", [(x * s, y - 0.13, 0.01), (x * s, y + 0.13, 0.01)], 0.036, M(WOODEN), around=7, steps=1, up=(1, 0, 0)))
    return parts


def eyes(x, y, z, r, turn=0.35, iris=None):
    parts = []
    for s in (-1, 1):
        parts.append(blob("white", (r * 0.80, r * 0.40, r), (x * s, y, z), M(WHITE), rot=(0, 0, turn * s), around=12, rings=8))
        dx, dy = math.sin(turn) * s, -math.cos(turn)
        parts.append(blob("dark", (r * 0.58, r * 0.28, r * 0.74), (x * s + dx * r * 0.22, y + dy * r * 0.22, z - r * 0.04), M(iris or BLACK), rot=(0, 0, turn * s), around=11, rings=7))
        if iris:
            parts.append(blob("dark", (r * 0.40, r * 0.24, r * 0.52), (x * s + dx * r * 0.32, y + dy * r * 0.32, z - r * 0.04), M(BLACK), rot=(0, 0, turn * s), around=9, rings=6))
        parts.append(ball(r * 0.20, (x * s + dx * r * 0.50 - r * 0.18, y + dy * r * 0.50, z + r * 0.30), ("glowshine", "#ffffff"), 6, 4))
    return parts


def dragon():
    green, dark, cream, horn = ("dragon", "#4fb548"), ("dragondark", "#34913a"), ("cream", "#f6dc93"), ("horn", "#e6d2a4")
    z = 1.42
    parts = [blob("body", (0.37, 0.60, 0.35), (0, 0.10, z), M(green), rot=(0.12, 0, 0), around=18, rings=11),
             blob("belly", (0.29, 0.52, 0.27), (0, 0.02, z - 0.115), M(cream), rot=(0.12, 0, 0), around=16, rings=9),
             tube("neck", [(0, -0.28, z + 0.06), (0, -0.44, z + 0.20), (0, -0.52, z + 0.36)], [0.26, 0.24, 0.22], M(green), around=12, steps=2),
             blob("head", (0.335, 0.32, 0.31), (0, -0.60, z + 0.46), M(green), around=18, rings=11),
             blob("snout", (0.25, 0.23, 0.17), (0, -0.86, z + 0.36), M(green), around=16, rings=9),
             blob("jaw", (0.20, 0.19, 0.085), (0, -0.83, z + 0.225), M(cream), around=12, rings=6),
             blob("mouth", (0.185, 0.18, 0.06), (0, -0.875, z + 0.262), M(("mouth", "#b8323e")), around=12, rings=5)]
    parts += eyes(0.165, -0.845, z + 0.575, 0.105)
    for s in (-1, 1):
        parts.append(blob("nostril", (0.026, 0.02, 0.032), (0.085 * s, -1.065, z + 0.43), M(dark), around=6, rings=4))
        parts.append(blob("cheek", (0.055, 0.03, 0.036), (0.255 * s, -0.835, z + 0.40), M(("cheek", "#ff9d8a")), rot=(0, 0, 0.8 * s), around=8, rings=5))
        parts.append(tube("horn", [(0.14 * s, -0.50, z + 0.70), (0.185 * s, -0.45, z + 0.86), (0.165 * s, -0.40, z + 1.00)], [0.062, 0.045, 0.012], M(horn), around=8, steps=2))
        parts.append(fin([(0.50 * s, -0.42, z + 0.66), (0.56 * s, -0.36, z + 0.50), (0.45 * s, -0.36, z + 0.38)], [(0.29 * s, -0.52, z + 0.58), (0.31 * s, -0.50, z + 0.49), (0.29 * s, -0.50, z + 0.40)], cream, 0.02))
        for y, r, low in ((-0.22, 0.095, 0.30), (0.42, 0.13, 0.34)):  # paws
            parts.append(tube("leg", [(0.25 * s, y, z - 0.10), (0.33 * s, y - 0.06, z - low * 0.75), (0.32 * s, y - 0.12, z - low - 0.04)], [r * 1.15, r, r * 0.78], M(green), around=9, steps=2, up=(0, 1, 0)))
            for k in (-1, 0, 1):
                parts.append(ball(0.027, (0.32 * s + 0.05 * k, y - 0.12 - r * 0.72, z - low - 0.06), horn, 5, 3))
        # wings: a cream skin between green bones
        shoulder, wrist = (0.24 * s, 0.02, z + 0.24), (0.66 * s, -0.10, z + 0.62)
        tips = [(1.56 * s, 0.02, z + 0.66), (1.22 * s, 0.42, z + 0.36), (0.80 * s, 0.58, z + 0.22), (0.30 * s, 0.46, z + 0.18)]
        edge = []
        for a, b in zip(tips, tips[1:]):
            middle = tuple((p + q) / 2 + (w - (p + q) / 2) * 0.20 for p, q, w in zip(a, b, wrist))
            edge += [a, middle]
        edge.append(tips[-1])
        root = [tuple(w + (h - w) * (i / (len(edge) - 1)) for w, h in zip(wrist, shoulder)) for i in range(len(edge))]
        parts.append(fin(edge, root, cream, 0.014, 0.8))
        parts.append(tube("bone", [shoulder, (0.44 * s, -0.10, z + 0.46), wrist], [0.075, 0.058, 0.05], M(green), around=8, steps=2, up=(0, 1, 0)))
        for tip in tips[:3]:
            parts.append(tube("bone", [wrist, tuple((w + t) / 2 + (0, 0, 0.05)[i] for i, (w, t) in enumerate(zip(wrist, tip))), tip], [0.045, 0.032, 0.012], M(green), around=6, steps=2, up=(0, 1, 0)))
        parts.append(put(spin([(horn, [(0.035, 0.0), (0.0, 0.13)])], 6), wrist))
    tail = [(0, 0.55, z + 0.02), (0, 0.90, z - 0.02), (0.06, 1.18, z + 0.10), (0.02, 1.40, z + 0.32)]
    parts.append(tube("tail", tail, [0.24, 0.15, 0.085, 0.04], M(green), around=10, steps=3))
    parts.append(fin([(0.17, 1.42, z + 0.34), (0.02, 1.60, z + 0.62), (-0.14, 1.42, z + 0.34)], [(0.05, 1.38, z + 0.30), (0.02, 1.39, z + 0.32), (-0.02, 1.38, z + 0.30)], GOLD, 0.035))
    for y, h, r in ((-0.62, 0.77, 0.075), (-0.42, 0.68, 0.08), (-0.24, 0.42, 0.08), (-0.02, 0.37, 0.09), (0.22, 0.36, 0.09), (0.46, 0.29, 0.08), (0.70, 0.17, 0.07), (0.94, 0.10, 0.055)):
        parts.append(put(spin([(GOLD, [(r, -0.05), (r * 0.62, 0.05), (0.0, 0.15)])], 7), (0, y, z + h), 0, (0.55, 1, 1), -0.2))
    parts += handles(z - 0.18, 0.50, 0.0, 0.33)
    return finish("glider_dragon", parts, moves=lambda p: min(0.98, max(0.0, abs(p.x) - 0.42) ** 1.2) if p.z > z + 0.1 else 0.0)


def pizza():
    crust, bread, cheese, tomato = ("crust", "#d98a3a"), ("bread", "#f0c886"), ("cheese", "#ffd04a"), ("sauce", "#d8402e")
    salami, spot, pepper = ("salami", "#c9382f"), ("salamidark", "#e8705a"), ("pepper", "#5aa83a")
    tip, back, half = -1.12, 0.78, 0.92

    def plate(low, high, grow, what):
        """A slice from the pointed front to the round back."""
        rows = 10

        def edge(v):
            y = tip - grow + (back + grow - tip) * v
            return y, max(0.02, (half + grow) * (v ** 0.94))

        def point(u, v):
            y, w = edge(v)
            a = u * TAU
            x = max(-1.0, min(1.0, math.cos(a) * 1.35)) * w
            side = max(-1.0, min(1.0, math.sin(a) * 1.35))
            bow = 0.16 * (1 - (x / half) ** 2) * v
            return x, y + bow, (high if side > 0 else low) + (abs(side) - 1) * (high - low) * 0.5 * (1 if side > 0 else -1)
        return sheet("slice", point, 16, rows, M(what), closed=True, caps=True)
    parts = [plate(0.0, 0.075, 0.0, bread), plate(0.055, 0.10, -0.05, tomato), plate(0.075, 0.135, -0.015, cheese)]
    parts.append(tube("crust", [(-half * 1.02, back - 0.06, 0.07), (-0.55, back + 0.08, 0.11), (0, back + 0.15, 0.13), (0.55, back + 0.08, 0.11), (half * 1.02, back - 0.06, 0.07)], [0.11, 0.135, 0.13, 0.14, 0.11], M(crust), around=12, steps=3))
    for s in (-1, 1):
        parts.append(ball(0.105, (half * 1.02 * s, back - 0.06, 0.07), bread, 10, 6))
    for x, y, r in ((0.0, -0.62, 0.165), (0.27, -0.18, 0.175), (-0.26, -0.10, 0.18), (0.05, 0.27, 0.18), (0.52, 0.40, 0.17), (-0.48, 0.42, 0.175)):
        parts.append(put(spin([(salami, [(r, 0.0), (r, 0.03), (r * 0.88, 0.045)]), (("salamiin", "#d8503f"), [(r * 0.88, 0.040), (r * 0.5, 0.034), (0.0, 0.034)])], 16), (x, y, 0.128)))
        for k in range(4):
            a = k * 1.7 + x * 5
            parts.append(blob("fat", (0.026, 0.022, 0.012), (x + r * 0.5 * math.cos(a), y + r * 0.5 * math.sin(a), 0.168), M(spot), around=6, rings=4))
    for x, y, t in ((0.20, 0.06, 0.5), (-0.10, -0.36, 1.4), (-0.24, 0.24, 2.3), (0.33, 0.60, 0.2), (-0.16, 0.62, 1.1), (0.08, -0.86, 0.3)):
        parts.append(tube("pepper", [(x - 0.06 * math.cos(t), y - 0.06 * math.sin(t), 0.142), (x, y + 0.02, 0.155), (x + 0.06 * math.cos(t), y + 0.06 * math.sin(t), 0.142)], 0.020, M(pepper), around=5, steps=2))
    for x, y, d in ((0.0, tip - 0.01, 0.30), (0.24, -0.66, 0.20), (-0.29, -0.55, 0.27), (0.49, -0.12, 0.30), (-0.56, 0.02, 0.18), (0.71, 0.34, 0.22), (-0.76, 0.42, 0.29)):  # melted cheese
        parts.append(tube("drop", [(x * 0.94, y + 0.02, 0.10), (x * 1.03, y, 0.04), (x * 1.03, y, 0.06 - d * 0.6), (x * 1.03, y, 0.06 - d)], [0.075, 0.062, 0.036, 0.052], M(cheese), around=8, steps=2, up=(0, 1, 0)))
        parts.append(ball(0.055, (x * 1.03, y, 0.05 - d), cheese, 8, 5))
    for part in parts:
        put(part, (0, 0, 1.30), 0, 1, -0.24)  # one sees it from behind: the top looks that way
    parts += handles(1.32, 0.50, 0.0, 0.40)
    return finish("glider_pizza", parts)


def carpet():
    gold, blue, deep = ("gilt", "#eab540"), ("carpet", "#4c7fe6"), ("carpetdark", "#2f54b4")
    wide, long_ = 0.86, 1.18

    def at(x, y, up=0.0):
        """The wavy cloth."""
        return x, y, 1.24 + 0.13 * math.sin(y * 3.1 + 0.6) + 0.05 * (x / wide) ** 2 + 0.06 * y + up

    def cloth(w, d, up, what, across=8, along=20):
        return sheet("cloth", lambda u, v: at((u * 2 - 1) * w, (v * 2 - 1) * d, up), across, along, M(what))
    parts = [cloth(wide, long_, 0.0, gold), cloth(wide - 0.065, long_ - 0.065, 0.012, deep), cloth(wide - 0.20, long_ - 0.20, 0.022, gold), cloth(wide - 0.23, long_ - 0.23, 0.032, blue)]
    under = cloth(wide, long_, -0.03, ("lining", "#c98a35"))
    under.data.flip_normals()
    parts.append(under)
    rim = [(-wide, -long_), (0, -long_), (wide, -long_)] + [(wide, -long_ + long_ * 2 * i / 8) for i in range(1, 9)] + [(0, long_), (-wide, long_)] + [(-wide, long_ - long_ * 2 * i / 8) for i in range(1, 8)]
    parts.append(tube("rim", [at(x, y, -0.01) for x, y in rim], 0.034, M(gold), around=5, steps=1, closed=True))
    for sx in (-1, 1):
        for sy in (-1, 1):  # tassels and curls in the corners
            x, y, z = at(wide * sx, long_ * sy)
            parts.append(ball(0.06, (x + 0.05 * sx, y + 0.05 * sy, z), gold, 8, 5))
            parts.append(tube("tassel", [(x + 0.07 * sx, y + 0.07 * sy, z), (x + 0.15 * sx, y + 0.15 * sy, z - 0.02), (x + 0.23 * sx, y + 0.24 * sy, z - 0.10)], [0.028, 0.062, 0.085], M(gold), around=7, steps=2))
            curl = [(0.05, 0.36)] + [(0.18 + 0.16 * (1 - t / 13) * math.cos(3.6 - t * 0.6), 0.44 + 0.17 * (1 - t / 13) * math.sin(3.6 - t * 0.6)) for t in range(12)]
            parts.append(tube("curl", [at(cx * sx * 1.35, cy * sy * 1.18, 0.042) for cx, cy in curl], 0.017, M(gold), around=4, steps=1))
            parts.append(put(spin([(gold, [(0.075, 0.0), (0.0, 0.02)])], 4), at(0.50 * sx, 0.80 * sy, 0.036)))
    star = [(0.19 * (1.0 if i % 2 == 0 else 0.5) * math.cos(TAU * i / 16), 0.25 * (1.0 if i % 2 == 0 else 0.5) * math.sin(TAU * i / 16)) for i in range(16)]
    parts.append(sheet("star", lambda u, v: at(star[round(u * 16) % 16][0] * v, star[round(u * 16) % 16][1] * v, 0.044), 16, 1, M(gold), closed=True))
    for k in range(9):  # little squares in the dark edge
        y = -1.0 + 0.25 * k
        for s in (-1, 1):
            parts.append(put(spin([(YELLOW, [(0.040, 0.0), (0.0, 0.012)])], 4), at((wide - 0.13) * s, y, 0.020)))
    parts += handles(1.24, 0.50, 0.0, 0.42)
    return finish("glider_carpet", parts, moves=lambda p: 0.18 + 0.4 * abs(p.y) if p.z > 0.95 else 0.0)


def lolly():
    pink, pale, deep = ("candypink", "#f25f8e"), ("candywhite", "#fff3f4"), ("candydeep", "#d83f72")
    n, top = 8, 1.72

    def dome(inner):
        def point(u, v):
            v = max(v, 0.02)
            r = 1.12 * math.sin(v * 1.40) / math.sin(1.40)
            z = 0.58 * (math.cos(v * 1.40) - math.cos(1.40)) / (1 - math.cos(1.40))
            k = abs(math.sin(math.pi * u * n))
            r *= 1 - 0.07 * k * v * v
            return r * math.cos(TAU * u), r * math.sin(TAU * u), z + 0.08 * k * v ** 3 - (0.025 if inner else 0.0)
        return point
    stripes = []
    for i in range(10):
        swirl = lambda v, k=i: k / 10 + 0.42 * v  # noqa: E731
        after = lambda v, k=i: (k + 1) / 10 + 0.42 * v  # noqa: E731
        stripes.append((swirl, after, 4, pink if i % 2 else pale))
    parts = [skin(dome(False), stripes, 11)]
    under = skin(dome(True), [(i / 8, (i + 1) / 8, 2, deep if i % 2 else pink) for i in range(8)], 4)
    under.data.flip_normals()
    parts.append(under)
    for i in range(n):
        a = TAU * i / n
        parts.append(tube("rib", [(1.13 * math.sin(t * 1.40) / math.sin(1.40) * math.cos(a), 1.13 * math.sin(t * 1.40) / math.sin(1.40) * math.sin(a), 0.585 * (math.cos(t * 1.40) - math.cos(1.40)) / (1 - math.cos(1.40)) + 0.004) for t in (0.04, 0.35, 0.68, 1.0)],
                          0.012, M(deep), around=4, steps=2))
        parts.append(ball(0.042, (1.13 * math.cos(a), 1.13 * math.sin(a), -0.01), pale, 7, 5))
    parts.append(put(spin([(pale, [(0.075, 0.0), (0.07, 0.05), (0.045, 0.15), (0.025, 0.21), (0.0, 0.225)])], 10), (0, 0, 0.55)))
    parts = [put(p, (0, 0, top - 0.58)) for p in parts]

    def stick(a, b, r, turns):
        """A stick of candy with a red and white screw."""
        long_ = math.dist(a, b)
        part = skin(lambda u, v: (r * math.cos(TAU * u), r * math.sin(TAU * u), long_ * v), [(lambda v, k=k: k / 4 + turns * v, lambda v, k=k: (k + 1) / 4 + turns * v, 2, pink if k % 2 else pale) for k in range(4)], 10)
        across, down = b[0] - a[0], b[2] - a[2]
        return put(part, a, 0, 1, 0, math.atan2(across, down))
    parts.append(stick((0, 0, 0.92), (0, 0, top - 0.08), 0.046, 1.6))
    parts.append(stick((-0.56, 0, 0.92), (0.56, 0, 0.92), 0.046, 2.0))
    parts.append(ball(0.085, (0, 0, 0.92), pale, 10, 6))
    for s in (-1, 1):
        parts.append(ball(0.072, (0.56 * s, 0, 0.92), pale, 9, 6))
    parts += handles(0.90, 0.50, 0.0, 0.50)
    return finish("glider_lolly", parts, moves=lambda p: 0.10 * math.hypot(p.x, p.y) if p.z > 1.0 else 0.0)


def goldfish():
    body, light, deep, edge = ("goldfish", "#ffc02e"), ("goldlight", "#ffe07a"), ("golddeep", "#ee9a1c"), ("goldedge", "#f7ab22")
    z = 1.50

    def point(u, v):
        t = math.pi * v
        y = -0.74 * math.cos(t) - 0.06
        r = 0.47 * math.sin(t) ** 0.72 * (1.0 - 0.30 * max(0.0, -math.cos(t)) ** 2 * 0 - 0.34 * max(0.0, v - 0.5) * 2 * v)
        return r * math.cos(TAU * u) * 0.92, y, z + r * math.sin(TAU * u)

    def scales(p, c):
        # rows of scales on the back half
        if -0.25 < p.y < 0.62 and z - 0.25 < p.z < z + 0.48 and abs(p.x) < 0.44:
            k = 0.5 + 0.5 * math.sin(p.y * 34) * math.sin(math.atan2(p.z - z, p.x) * 9)
            return c[0] * (0.88 + 0.16 * k), c[1] * (0.60 + 0.50 * k), c[2] * (0.6 + 0.4 * k)
        return c
    shell = sheet("fish", point, 36, 24, M(body), closed=True)
    shell.data.flip_normals()
    shell.data.update()
    if sum(p.normal.dot(p.center - shell.data.polygons[0].center.lerp(p.center, 0.0) * 0) * 0 + p.normal.x * p.center.x for p in shell.data.polygons) < 0:
        shell.data.flip_normals()
    parts = [shell, blob("belly", (0.33, 0.50, 0.25), (0, -0.18, z - 0.235), M(light), around=16, rings=8),
             blob("lips", (0.155, 0.10, 0.055), (0, -0.80, z - 0.02), M(edge), around=12, rings=6), blob("lip", (0.12, 0.09, 0.05), (0, -0.755, z - 0.155), M(edge), around=12, rings=6),
             blob("mouth", (0.115, 0.07, 0.065), (0, -0.775, z - 0.09), M(("mouth", "#a83a2c")), around=12, rings=6)]
    parts += eyes(0.225, -0.655, z + 0.125, 0.135, 0.55, ("iris", "#8a4a16"))
    for s in (-1, 1):
        parts.append(blob("cheek", (0.06, 0.03, 0.04), (0.315 * s, -0.60, z - 0.07), M(("cheek", "#ff9d6a")), rot=(0, 0, 0.9 * s), around=8, rings=5))
        # side fins like wings
        edge_ = [(1.06 * s, -0.42, z + 0.30), (1.42 * s, -0.12, z + 0.28), (1.34 * s, 0.10, z + 0.20), (1.16 * s, 0.20, z + 0.14), (0.92 * s, 0.30, z + 0.06), (0.62 * s, 0.32, z)]
        root = [(0.40 * s, -0.30 + 0.09 * i, z + 0.02 - 0.01 * i) for i in range(6)]
        parts.append(fin(edge_, root, body, 0.035, 0.4))
        for a, b in list(zip(root, edge_))[:-1]:
            parts.append(tube("ray", [(a[0], a[1], a[2] + 0.02), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2 + 0.028), (b[0], b[1], b[2] + 0.006)], [0.024, 0.020, 0.010], M(deep), around=5, steps=1))
        parts.append(fin([(0.42 * s, 0.10, z - 0.62), (0.46 * s, 0.30, z - 0.58), (0.34 * s, 0.38, z - 0.44)], [(0.20 * s, 0.02, z - 0.36), (0.20 * s, 0.12, z - 0.34), (0.18 * s, 0.22, z - 0.30)], edge, 0.025))
        # the forked tail
        tail = [(0.02 * s, 0.98, z + 0.06 * s), (0.12 * s, 1.20, z + 0.24 * s), (0.10 * s, 1.34, z + 0.52 * s), (0.04 * s, 1.14, z + 0.50 * s), (0.02 * s, 0.86, z + 0.28 * s)]
        parts.append(fin(tail, [(0, 0.60 + 0.02 * i, z + 0.02 * i * s) for i in range(5)], body, 0.045, 0.35))
    fan = [(0, -0.22, z + 0.86), (0, -0.02, z + 0.92), (0, 0.16, z + 0.80), (0, 0.30, z + 0.72), (0, 0.46, z + 0.52)]
    root = [(0, -0.36 + 0.17 * i, z + (0.41, 0.45, 0.45, 0.41, 0.34)[i]) for i in range(5)]
    parts.append(fin(fan, root, body, 0.04, 0.4))
    for a, b in zip(root, fan):
        parts.append(tube("ray", [a, b], [0.045, 0.018], M(deep), around=5, steps=1, up=(1, 0, 0)))
    parts += handles(z - 0.22, 0.50, 0.0, 0.36)
    return finish("glider_goldfish", parts, moves=lambda p: max(0.0, abs(p.x) - 0.40) * 0.9 if p.z > 1.0 else 0.0, tint=scales)


def stars():
    colors = [RED, YELLOW, PINK, AQUA, SKY, YELLOW, LEAF, ORANGE, ORANGE, LEAF, PINK, BLUE]
    spots = [(0.0, 0.05, 2.62), (-0.46, 0.10, 2.42), (0.48, 0.10, 2.40), (-0.78, 0.02, 2.02), (-0.42, -0.26, 2.06), (0.02, -0.34, 2.18), (0.45, -0.24, 2.02), (0.80, 0.04, 1.98), (-0.60, 0.10, 1.62), (-0.18, -0.30, 1.64), (0.27, -0.28, 1.60), (0.64, 0.10, 1.56)]
    parts = []

    def star(size, what):
        def point(u, v):
            a = TAU * u + math.pi / 2
            k = 0.5 + 0.5 * math.cos(5 * TAU * u)
            r = size * (0.56 + 0.44 * k ** 1.6) * math.sin(math.pi * min(max(v, 0.0), 1.0)) ** 0.62
            return r * math.cos(a), -math.cos(math.pi * v) * size * 0.40, r * math.sin(a)
        part = sheet("star", point, 20, 6, M(what), closed=True)
        total = sum(p.normal.dot(p.center) for p in part.data.polygons)
        if total < 0:
            part.data.flip_normals()
        return part
    for i, ((x, y, z), what) in enumerate(zip(spots, colors)):
        lean = -x * 0.35
        parts.append(put(star(0.33, what), (x, y, z), x * 0.4, 1, -y * 0.3, -lean))
        parts.append(blob("shine", (0.028, 0.015, 0.062), (x - 0.10, y - 0.135, z + 0.10), M(("glowshine", "#ffffff")), rot=(0, 0.5, 0), around=6, rings=4))
        for back in (0.18,):  # and seen from behind
            parts.append(tube("string", [(x * 1.02, y, z - back), (x * 0.45, y * 0.5, (z + 1.0) / 2 - 0.16), (0, 0, 1.02)], 0.008, M(("string", "#7d8596")), around=3, steps=2))
    parts.append(put(spin([(ROPE, [(0.0, -0.05), (0.045, -0.04), (0.05, 0.0), (0.045, 0.05), (0.0, 0.06)])], 8), (0, 0, 1.02)))
    parts += handles(1.00, 0.50, 0.0, 0.02)
    return finish("glider_stars", parts, moves=lambda p: 0.22 * max(0.0, p.z - 1.2) * (0.7 + 0.3 * math.sin(p.x * 7)))


def rainbow():
    colors = [("glowred", "#f2514a"), ("gloworange", "#ff9a3a"), ("glowyellow", "#ffd93b"), ("glowgreen", "#58c95a"), ("glowblue", "#45a6f2"), ("glowviolet", "#8f62e6")]
    colors = [(name[4:] + "bow", code) for name, code in colors]
    z = 1.30
    parts = []
    for i, what in enumerate(colors):
        r = 1.02 - 0.098 * i
        parts.append(tube("bow", [(r * math.cos(math.pi * k / 18), 0.04, z + r * math.sin(math.pi * k / 18)) for k in range(19)], 0.058, M(what), around=6, steps=1, up=(0, 1, 0), wide=1.5))
    for x, y, h, r in ((0, -0.05, 0.02, 0.36), (-0.36, -0.10, -0.04, 0.30), (0.38, -0.08, -0.03, 0.31), (-0.72, 0.0, 0.02, 0.27), (0.74, 0.0, 0.02, 0.27), (-1.02, 0.02, -0.02, 0.19), (1.04, 0.02, -0.02, 0.19),
                       (-0.18, -0.02, 0.24, 0.26), (0.18, -0.04, 0.20, 0.24), (0.0, 0.30, 0.02, 0.30), (-0.45, 0.28, 0.0, 0.27), (0.46, 0.27, 0.0, 0.27), (0.12, -0.30, -0.04, 0.22), (-0.22, -0.30, -0.02, 0.21), (-0.70, 0.2, -0.05, 0.2), (0.72, 0.2, -0.05, 0.2)):
        parts.append(blob("cloud", (r, r * 0.92, r * 0.80), (x, y, z + h), M(SNOW), around=13, rings=8))
    parts += handles(z - 0.12, 0.50, 0.0, 0.42)
    return finish("glider_rainbow", parts, moves=lambda p: 0.05 if p.z > 1.0 else 0.0)


def plane():
    red, gold, pale, engine = ("planered", "#e2423c"), ("trim", "#f3b93a"), ("nose", "#f7f3ea"), ("engine", "#6b7484")
    z = 1.42
    hull = spin([(engine, [(0.0, -0.86), (0.13, -0.88), (0.17, -0.86), (0.175, -0.70)]), (red, [(0.22, -0.70), (0.31, -0.40), (0.36, -0.05), (0.355, 0.34)]), (gold, [(0.37, 0.34), (0.37, 0.42)]),
                 (pale, [(0.345, 0.42), (0.315, 0.60), (0.24, 0.80), (0.145, 0.97), (0.06, 1.06), (0.0, 1.08)])], 20)
    parts = [ahead(hull, (0, 0, z))]
    for k in range(8):  # rivets on the golden ring
        a = TAU * k / 8
        parts.append(ball(0.018, (0.375 * math.cos(a), -0.38, z + 0.375 * math.sin(a)), pale, 5, 3))
    parts.append(put(ring(0.235, 0.042, gold, 16, 6), (0, 0.04, z + 0.315), 0, (0.86, 1.35, 1)))
    parts.append(blob("seat", (0.19, 0.29, 0.06), (0, 0.04, z + 0.315), M(("seat", "#7a4630")), around=12, rings=5))
    parts.append(blob("seatback", (0.15, 0.06, 0.13), (0, 0.24, z + 0.38), M(("seat2", "#94583c")), around=10, rings=6))
    parts.append(blob("window", (0.185, 0.13, 0.19), (0, -0.20, z + 0.34), M(("glowglass", "#a9dcf5")), rot=(-0.35, 0, 0), around=14, rings=8))
    for s in (-1, 1):
        wing = [(1.30 * s, -0.20, z + 0.10), (1.40 * s, -0.08, z + 0.11), (1.40 * s, 0.10, z + 0.11), (1.26 * s, 0.26, z + 0.09)]
        parts.append(fin(wing, [(0.30 * s, -0.36, z - 0.04), (0.30 * s, -0.16, z - 0.04), (0.30 * s, 0.06, z - 0.04), (0.30 * s, 0.28, z - 0.04)], red, 0.055, 0.55))
        parts.append(tube("edge", [(0.34 * s, -0.37, z - 0.03), (0.82 * s, -0.285, z + 0.035), (1.30 * s, -0.20, z + 0.10), (1.41 * s, -0.05, z + 0.11), (1.40 * s, 0.12, z + 0.11), (1.26 * s, 0.27, z + 0.09)], 0.026, M(gold), around=5, steps=1))
        parts.append(fin([(0.62 * s, 0.62, z + 0.10), (0.66 * s, 0.74, z + 0.10), (0.56 * s, 0.84, z + 0.10)], [(0.20 * s, 0.50, z + 0.06), (0.19 * s, 0.62, z + 0.06), (0.17 * s, 0.76, z + 0.06)], gold, 0.03, 0.5))
        for y, x in ((-0.10, 0.355), (0.14, 0.345), (0.36, 0.315)):
            parts.append(put(ring(0.062, 0.018, gold, 10, 5), (x * s, y, z + 0.09), 0, 1, 0, math.pi / 2))
            parts.append(blob("porthole", (0.02, 0.056, 0.056), (x * s, y, z + 0.09), M(("glowport", "#8fd0ff")), around=9, rings=5))
    parts.append(fin([(0, 0.62, z + 0.76), (0, 0.80, z + 0.80), (0, 0.84, z + 0.68)], [(0, 0.30, z + 0.26), (0, 0.54, z + 0.22), (0, 0.78, z + 0.16)], red, 0.05, 0.6))
    for s in (-1, 1):
        parts.append(fin([(0.052 * s, 0.68, z + 0.66), (0.052 * s, 0.76, z + 0.66)], [(0.056 * s, 0.62, z + 0.40), (0.056 * s, 0.76, z + 0.40)], gold, 0.006, 1.0))
    for k in range(5):
        parts.append(put(ring(0.178, 0.014, ("engine2", "#4a5262"), 12, 4), (0, 0.715 + 0.034 * k, z), 0, 1, math.pi / 2))
    parts += handles(z - 0.10, 0.50, 0.0, 0.33)
    return finish("glider_plane", parts)


if __name__ == "__main__":
    build({"glider_dragon": dragon, "glider_pizza": pizza, "glider_carpet": carpet, "glider_lolly": lolly, "glider_goldfish": goldfish, "glider_stars": stars, "glider_rainbow": rainbow, "glider_plane": plane})
