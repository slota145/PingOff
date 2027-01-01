"""Figures for the bow of the player's ships, from the shipyard (docs/references/sea_new_looks.jpg): assets/models/sea/figure_<id>.glb.
Usage: tools/blender/build.sh "sea_figures.py [id ...]". Axes as in sea_hull.py: y up, the bow looks to +z. The origin is the place where a figure joins the bow
(spot "figure" in ships.json); about 1.7 m high."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sea_hull import FOLDER, TAU, A, Mesh, ball, lathe, lin, mix, node, reset, slab, sweep, torus, tube, unit  # noqa: E402,F401
from kart_soft import Heap  # noqa: E402

WHITE, INK = "#ffffff", "#2b2440"


class Figure:
    def __init__(self):
        self.parts = []

    def add(self, *meshes, at=(0, 0, 0), **turn):
        for m in meshes:
            self.parts.append(m.move(at, **turn) if at != (0, 0, 0) or turn else m)
        return self

    def both(self, make):
        for s in (-1, 1):
            for m in make(s):
                self.parts.append(m)

    def save(self, name, size=1.0):
        h = Heap()
        for m in self.parts:
            m = m.outwards()
            v, n = A(m.v) * size, None if m.n is None else A(m.n)
            h.faces(np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1), m.f, m.c, "paint", m.flat, None if n is None else np.stack([n[:, 0], -n[:, 2], n[:, 1]], 1))
        node("Figure", h, A((0.0, 0, 0)))
        for mat in bpy.data.materials:
            if mat.name.startswith("paint") and mat.use_nodes:
                mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.42
        print("model %s: %d triangles" % (name, h.count()))
        bpy.ops.export_scene.gltf(filepath=os.path.join(FOLDER, "figure_%s.glb" % name), export_format="GLB", export_apply=True, export_yup=True, export_attributes=False, export_colors=True, export_animations=False)


def side(outline, thick, color, edge=None):
    """A flat piece that stands along the ship: points (z, y)."""
    m = slab([(z, y) for z, y in outline], thick, lin(color), lin(edge or color))
    m.v = np.stack([m.v[:, 2], m.v[:, 1], m.v[:, 0]], 1)
    return m


def eye(s, at, r, look=(0.75, 0.1, 0.65), iris=INK):
    """White, dark and a little light; look: where it looks for s = 1."""
    d = unit(A((s * look[0], look[1], look[2])))
    p = A((s * at[0], at[1], at[2]))
    return [ball((r * 0.95, r * 1.15, r * 0.95), p, WHITE, 10, 7), ball((r * 0.66, r * 0.84, r * 0.66), p + d * r * 0.42, iris, 10, 6), ball(r * 0.26, p + d * r * 0.98 + A((0, r * 0.34, 0)), WHITE, 6, 4)]


def post(f, color, edge, low=-1.15):
    """The bit of bow that a figure stands on, with a curl in front."""
    f.add(tube([(0, low, -1.0), (0, low + 0.10, -0.45), (0, low + 0.28, 0.10), (0, low + 0.52, 0.50)], [0.30, 0.30, 0.26, 0.20], lin(color), 10))
    f.add(torus((0, low + 0.66, 0.56), 0.16, 0.10, lin(edge), (1, 0, 0), 12, 6), ball((0.12, 0.10, 0.10), (0, low + 0.66, 0.56), lin(edge), 8, 5))


def penguin():
    f, gold, light, dark = Figure(), lin("#f5b52c"), lin("#ffdf7a"), lin("#c97f14")
    post(f, "#c98a45", "#e3a75c", -1.05)
    lean = lambda p: A((p[0], p[1] * math.cos(0.20) - p[2] * math.sin(0.20), p[2] * math.cos(0.20) + p[1] * math.sin(0.20) + 0.05))  # noqa: E731
    g = []
    g.append(ball((0.50, 0.64, 0.46), (0, 0.0, 0), gold, 16, 11))
    g.append(ball((0.39, 0.50, 0.22), (0, -0.03, 0.28), light, 14, 9))
    g.append(ball((0.40, 0.38, 0.38), (0, 0.78, 0.05), gold, 16, 10))
    g.append(ball((0.27, 0.22, 0.14), (0, 0.74, 0.30), light, 12, 7))
    g.append(ball((0.15, 0.075, 0.19), (0, 0.70, 0.47), lin("#ffefb0"), 10, 6))
    g.append(ball((0.12, 0.05, 0.14), (0, 0.635, 0.45), dark, 9, 5))
    for s in (-1, 1):
        g.append(ball((0.065, 0.09, 0.05), (s * 0.165, 0.86, 0.375), lin("#6e4208"), 9, 6))
        g.append(ball(0.024, (s * 0.165 - 0.015, 0.895, 0.42), WHITE, 6, 4))
        wing = tube([(s * 0.40, 0.36, 0), (s * 0.68, 0.16, -0.06), (s * 0.94, -0.12, -0.16), (s * 1.04, -0.30, -0.22)], [0.14, 0.17, 0.13, 0.05], gold * 1.02, 9, True, 0.5)
        g.append(wing)
        g.append(ball((0.17, 0.09, 0.26), (s * 0.20, -0.62, 0.22), lin("#ffcf55"), 10, 6))
    g.append(side([(-0.30, -0.42), (-0.62, -0.52), (-0.36, -0.58)], 0.20, "#f5b52c", "#c97f14"))
    for m in g:
        m.v = A([lean(p) for p in m.v])
        m.n = None
        f.add(m)
    f.save("penguin", 0.95)


def dragon():
    f, red, belly, dark, horn = Figure(), lin("#c8512c"), lin("#f0b878"), lin("#8c2f1a"), lin("#f3dcae")
    neck = [(0, -1.15, -0.95), (0, -0.80, -0.35), (0, -0.35, -0.05), (0, 0.10, -0.02), (0, 0.48, 0.10)]
    f.add(tube(neck, [0.34, 0.42, 0.40, 0.34, 0.32], red, 14))
    for i in range(7):  # belly plates
        t = i / 6
        p = A((0, -0.86 + 1.16 * t, 0.02 + 0.28 * math.sin(t * 2.4)))
        f.add(ball((0.27 - 0.03 * t, 0.115, 0.15), p, belly * (1 if i % 2 else 0.92), 12, 6))
    f.add(ball((0.40, 0.36, 0.44), (0, 0.66, 0.18), red, 16, 10), ball((0.28, 0.20, 0.42), (0, 0.60, 0.62), red * 1.06, 14, 9))
    f.add(ball((0.235, 0.075, 0.36), (0, 0.44, 0.58), lin("#7d1f22"), 12, 6), ball((0.24, 0.09, 0.36), (0, 0.33, 0.54), red * 0.94, 12, 7), ball((0.12, 0.035, 0.22), (0, 0.425, 0.66), lin("#ff8a8a"), 8, 5))
    for i, a in enumerate((-0.19, -0.10, 0.10, 0.19)):  # teeth
        f.add(tube([(a, 0.50, 0.90 - abs(a) * 0.5), (a, 0.40, 0.91 - abs(a) * 0.5)], [0.035, 0.006], WHITE, 6))

    def pair(s):
        out = eye(s, (0.24, 0.80, 0.42), 0.125, (0.45, 0.05, 0.9), lin("#3a2410"))
        out.append(ball((0.16, 0.055, 0.14), (s * 0.235, 0.965, 0.36), dark, 9, 5))
        out.append(ball((0.07, 0.06, 0.07), (s * 0.12, 0.70, 0.97), red * 1.1, 8, 5))
        out.append(ball((0.03, 0.03, 0.03), (s * 0.13, 0.715, 1.03), dark * 0.6, 6, 4))
        out.append(tube([(s * 0.20, 0.92, 0.08), (s * 0.34, 1.22, -0.12), (s * 0.40, 1.50, -0.16), (s * 0.34, 1.72, -0.02)], [0.095, 0.075, 0.05, 0.012], horn, 9))
        out.append(tube([(s * 0.30, 1.13, -0.07), (s * 0.48, 1.24, -0.18), (s * 0.56, 1.38, -0.16)], [0.05, 0.04, 0.01], horn, 7))
        for k, (a, l) in enumerate(((0.55, 0.50), (0.05, 0.46), (-0.45, 0.38))):  # fins behind the cheek
            out.append(tube([(s * 0.34, 0.60, 0.05), (s * (0.40 + 0.5 * l), 0.60 + l * math.sin(a), -0.12 - l * 0.55)], [0.10, 0.02], mix("#e27a3c", "#8c2f1a", 0.2 * k), 7, True, 0.55))
        return out
    f.both(pair)
    for i, (y, z, r) in enumerate(((1.00, -0.02, 0.15), (0.72, -0.26, 0.16), (0.38, -0.34, 0.16), (0.02, -0.38, 0.17), (-0.36, -0.46, 0.17))):
        f.add(side([(z + 0.13, y - r), (z - 0.05 - r, y + r * 1.25), (z + 0.02, y + r)], 0.12, "#e9a04a", "#b5622a"))
    f.save("dragon", 0.95)


def unicorn():
    f, white, shade, gold = Figure(), lin("#fff6ea"), lin("#e9d3cf"), lin("#ffc02e")
    f.add(tube([(0, -1.15, -0.95), (0, -0.80, -0.38), (0, -0.35, -0.10), (0, 0.15, -0.04), (0, 0.55, 0.10)], [0.34, 0.44, 0.38, 0.29, 0.27], white, 14))
    f.add(ball((0.33, 0.33, 0.38), (0, 0.72, 0.16), white, 16, 10), tube([(0, 0.72, 0.25), (0, 0.55, 0.62), (0, 0.45, 0.86)], [0.29, 0.22, 0.20], white, 14), ball((0.215, 0.19, 0.17), (0, 0.43, 0.90), lin("#ffdcd6"), 12, 8))
    f.add(torus((0, -0.52, -0.16), 0.43, 0.07, gold, (0, 0.85, 0.5), 18, 6))
    f.add(lathe([(0.105, 0.0), (0.095, 0.10), (0.082, 0.12), (0.075, 0.24), (0.062, 0.26), (0.055, 0.38), (0.042, 0.40), (0.034, 0.52), (0.022, 0.54), (0.0, 0.70)], (0, 1.00, 0.30), gold, (0, 0.86, 0.5), 10))

    def pair(s):
        out = eye(s, (0.245, 0.70, 0.40), 0.115, (0.8, 0.05, 0.55), lin("#5a3aa0"))
        for k in range(3):
            out.append(tube([(s * 0.315, 0.80 - 0.02 * k, 0.33 + 0.07 * k), (s * 0.40, 0.88 - 0.02 * k, 0.28 + 0.09 * k)], [0.016, 0.005], INK, 4))
        out.append(tube([(s * 0.18, 0.98, 0.06), (s * 0.24, 1.14, 0.03), (s * 0.24, 1.30, 0.08)], [0.10, 0.10, 0.015], white, 8, True, 0.7))
        out.append(ball((0.04, 0.09, 0.035), (s * 0.245, 1.13, 0.095), lin("#ffb3c4"), 7, 5))
        out.append(ball((0.028, 0.036, 0.02), (s * 0.10, 0.45, 1.055), lin("#c98a92"), 6, 4))
        out.append(ball((0.07, 0.05, 0.03), (s * 0.21, 0.52, 0.74), lin("#ffb9c6"), 8, 5))
        return out
    f.both(pair)
    mane = ("#ff9ccb", "#b98cf0", "#7cc4ff")
    for k in range(3):  # thick locks down the neck
        for j in range(4):
            y = 1.00 - 0.38 * j - 0.10 * k
            x = (k - 1) * 0.16
            f.add(tube([(x * 0.7, y + 0.10, -0.10 - 0.04 * j), (x, y - 0.06, -0.36 - 0.05 * j), (x * 1.5, y - 0.34, -0.42 - 0.07 * j), (x * 1.7, y - 0.54, -0.30 - 0.10 * j)], [0.10, 0.15, 0.13, 0.02], lin(mane[(k + j) % 3]), 9))
    for x, c in ((-0.10, 0), (0.08, 1), (0.0, 2)):  # the fringe
        f.add(tube([(x * 0.6, 1.05, 0.02), (x * 1.3, 1.08, 0.24), (x * 2.6, 0.93, 0.40)], [0.09, 0.10, 0.02], lin(mane[c]), 9))
    f.save("unicorn", 0.95)


def shark():
    f, blue, white, dark = Figure(), lin("#4d8fc4"), lin("#f4faff"), lin("#2f6494")
    line = [(-1.35, 0.06), (-1.10, 0.20), (-0.70, 0.40), (-0.20, 0.53), (0.30, 0.54), (0.70, 0.45), (1.00, 0.31), (1.20, 0.15), (1.27, 0.0)]
    n = 18
    v, c, q = [], [], []
    for z, r in line:
        for k in range(n):
            a = TAU * k / n
            x, y = r * 0.92 * math.sin(a), r * (math.cos(a) * (0.98 if math.cos(a) > 0 else 0.86))
            v.append((x, y + 0.10 * max(z, 0), z))
            t = min(max((math.cos(a) + 0.18 + 0.10 * (z > 0.6)) * 4, 0), 1)
            c.append(white * (1 - t) + blue * (0.92 + 0.12 * math.cos(a)) * t)
    for i in range(len(line) - 1):
        for k in range(n):
            j = (k + 1) % n
            q.append((i * n + k, i * n + j, (i + 1) * n + j, (i + 1) * n + k))
    body = [Mesh(v, q, c)]
    # an open laughing mouth under the nose
    body.append(ball((0.35, 0.20, 0.30), (0, -0.19, 0.76), lin("#8c2338"), 14, 8))
    body.append(ball((0.19, 0.07, 0.20), (0, -0.27, 0.84), lin("#ff8f96"), 10, 6))
    for k in range(7):
        a = -1.05 + 2.1 * k / 6
        x, z = 0.33 * math.sin(a), 0.76 + 0.29 * math.cos(a)
        body.append(tube([(x, -0.07, z), (x * 0.98, -0.19, z + 0.005)], [0.052, 0.006], WHITE, 5))
        if k % 2:
            body.append(tube([(x * 0.95, -0.34, z - 0.02), (x * 0.95, -0.25, z)], [0.045, 0.006], WHITE, 5))
    body.append(tube([(0.34 * math.sin(a), -0.33 - 0.03 * math.cos(a), 0.74 + 0.31 * math.cos(a)) for a in np.linspace(-1.5, 1.5, 9)], 0.055, white, 7))
    for s in (-1, 1):
        body += eye(s, (0.37, 0.27, 0.66), 0.105, (0.55, 0.05, 0.85), lin("#22364a"))
        body.append(tube([(s * 0.34, 0.41, 0.60), (s * 0.40, 0.43, 0.70), (s * 0.34, 0.40, 0.80)], [0.02, 0.035, 0.02], dark, 6))
        body.append(tube([(s * 0.42, -0.12, 0.10), (s * 0.80, -0.36, -0.12), (s * 1.02, -0.62, -0.36)], [0.22, 0.16, 0.03], blue, 9, True, 0.42))
        for k in range(3):
            body.append(tube([(s * 0.475, 0.16, 0.24 - 0.12 * k), (s * 0.50, -0.06, 0.20 - 0.12 * k)], 0.018, dark, 5))
    body.append(side([(0.22, 0.42), (-0.22, 1.05), (-0.36, 1.06), (-0.34, 0.40)], 0.14, "#4d8fc4", "#2f6494"))
    for m in body:
        f.add(m.move((0, 0.05, 0.0), pitch=-0.30))
    f.add(tube([(0, -1.05, -0.95), (0, -0.70, -0.50), (0, -0.32, -0.12)], [0.30, 0.32, 0.22], lin("#a5672f"), 10), torus((0, -0.52, -0.30), 0.34, 0.06, lin("#d9a05a"), (0, 0.7, 0.7), 14, 5))
    f.save("shark", 0.95)


def catfish():
    f, mint, white, tail, pink = Figure(), lin("#7fd8c0"), lin("#fff8ee"), lin("#2fb39c"), lin("#ffa8b4")
    f.add(tube([(0, -1.15, -0.95), (0, -0.90, -0.50), (0, -0.78, -0.15)], [0.28, 0.28, 0.20], lin("#b87a3e"), 10))
    # the tail: round and round under her, the fin at the side
    way = [(0, -0.02, 0.02), (0.02, -0.34, 0.14), (0.0, -0.66, 0.16), (-0.18, -0.86, 0.02), (-0.46, -0.84, -0.14), (-0.70, -0.60, -0.22), (-0.78, -0.34, -0.22)]
    f.add(tube(way, [0.29, 0.37, 0.34, 0.27, 0.20, 0.13, 0.09], tail, 14))
    for i, p in enumerate(way[:5]):  # scales
        r = [0.29, 0.37, 0.34, 0.27, 0.20][i]
        for k in range(5):
            a = -1.1 + 0.55 * k + 0.27 * (i % 2)
            f.add(ball((0.085, 0.075, 0.04), (p[0] + r * 0.96 * math.sin(a), p[1], p[2] + r * 0.96 * math.cos(a)), mix("#58d2b6", "#1f8f80", 0.5 * (k % 2)), 7, 4))
    f.add(torus((0, 0.02, 0.02), 0.295, 0.05, lin("#8ff0d6"), (0, 1, 0), 16, 5))
    for s, c in ((-1, "#58d2b6"), (1, "#3fc4a8")):
        f.add(tube([(-0.78, -0.36, -0.22), (-0.80 + s * 0.20, -0.10, -0.24), (-0.80 + s * 0.38, 0.12, -0.26)], [0.07, 0.17, 0.02], lin(c), 9, True, 0.4))
    f.add(ball((0.255, 0.30, 0.21), (0, 0.20, 0.03), white, 14, 9))
    f.add(ball((0.47, 0.41, 0.40), (0, 0.80, 0.08), mint, 18, 12), ball((0.30, 0.23, 0.15), (0, 0.70, 0.37), white, 14, 8), ball((0.12, 0.25, 0.10), (0, 0.97, 0.40), white, 10, 7))

    def pair(s):
        out = eye(s, (0.215, 0.83, 0.405), 0.105, (0.25, 0.0, 1.0), lin("#2a3f4a"))
        out.append(tube([(s * 0.28, 1.08, 0.06), (s * 0.36, 1.27, 0.05), (s * 0.40, 1.42, 0.06)], [0.17, 0.11, 0.015], mint, 10, True, 0.7))
        out.append(ball((0.075, 0.13, 0.04), (s * 0.345, 1.22, 0.125), pink, 8, 5))
        out.append(ball((0.07, 0.045, 0.03), (s * 0.335, 0.675, 0.405), pink, 8, 5))
        out.append(ball((0.13, 0.11, 0.09), (s * 0.12, 0.25, 0.205), tail, 10, 6))
        arm = [(s * 0.22, 0.34, 0.04), (s * 0.48, 0.40, 0.12), (s * 0.70, 0.56, 0.20)]
        out.append(tube(arm, [0.10, 0.10, 0.11], white, 10))
        out.append(ball((0.125, 0.125, 0.10), (s * 0.73, 0.59, 0.21), white, 10, 7))
        out.append(ball((0.055, 0.045, 0.03), (s * 0.73, 0.57, 0.305), pink, 7, 4))
        for k in range(3):
            out.append(ball(0.024, (s * 0.73 + (k - 1) * 0.055, 0.655 - 0.012 * (k != 1), 0.30), pink, 5, 4))
        for k in range(2):
            out.append(tube([(s * 0.30, 0.72 - 0.07 * k, 0.44), (s * 0.62, 0.76 - 0.11 * k, 0.40)], [0.012, 0.006], WHITE, 4))
        return out
    f.both(pair)
    f.add(ball((0.045, 0.032, 0.03), (0, 0.765, 0.52), lin("#ff7f93"), 8, 5), ball((0.085, 0.07, 0.04), (0, 0.655, 0.50), lin("#9c3048"), 10, 6), ball((0.055, 0.03, 0.03), (0, 0.625, 0.525), lin("#ff9aa6"), 8, 4))
    f.save("catfish", 0.98)


ALL = {q.__name__: q for q in (penguin, dragon, unicorn, shark, catfish)}

if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for one in names or ALL:
        reset()
        ALL[one]()
