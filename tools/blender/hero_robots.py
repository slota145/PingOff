"""The robots of the heroes (docs/references/robot_*.jpg). Each is one machine with two shapes: all its parts are here in the shape of the vehicle, and
scripts/world/hero/robots/<id>.gd folds them into the animal. Here F(x, up, ahead): ahead is the front of the game (+z).

    tools/blender/build.sh "hero_robots.py"            # all
    tools/blender/build.sh "hero_robots.py bot_spider"  # one"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from city_kit import TAU, Mason, build, mix  # noqa: E402

DARK, GREY, LIGHT, BLACK = "#707a8b", "#939eaf", "#c3ccd8", "#3c434f"
BLUE, BLUE_LOW, ORANGE, ORANGE_LOW, CYAN = "#55a4ff", "#3c7fdc", "#ffa63e", "#f0862a", "#4ff5ea"

THINGS = {}


def thing(f):
    THINGS[f.__name__] = f
    return f


def F(x, up, ahead):
    return (x, -ahead, up)


def hull(c, rows, color, mirror=True, caps=True, kind="soft"):
    """Flat armour through cross-sections: rows = [(ahead, [(x, up), ...]), ...]; with mirror the half from the bottom to the top. color = one or color(row, side)."""
    full = []
    for ahead, half in rows:
        ring = list(half)
        if mirror:
            ring += [(-x, u) for x, u in reversed(half) if x > 0.001]
        full.append([F(x, u, ahead) for x, u in ring])
    n = len(full[0])
    half_n = len(rows[0][1])
    middle = [tuple(sum(p[i] for p in ring) / n for i in range(3)) for ring in full]
    for i in range(len(full) - 1):
        for k in range(n):
            m = (k + 1) % n
            side = k if k < half_n - 1 or not mirror else n - 1 - k
            col = color(i, side) if callable(color) else color
            q = [full[i][k], full[i][m], full[i + 1][m], full[i + 1][k]]
            mid = [sum(p[j] for p in q) / 4 - (middle[i][j] + middle[i + 1][j]) / 2 for j in range(3)]
            # two triangles: a bent side would otherwise shade oddly
            for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                c.face(list(t), col, out=mid, kind=kind)
    if caps:
        for i, way in ((0, 1), (-1, -1)):
            a, b = rows[0][0], rows[-1][0]
            col = caps if isinstance(caps, str) else color(0 if i == 0 else len(rows) - 2, 0) if callable(color) else color
            c.face(full[i], col, out=F(0, 0, way if a > b else -way), kind=kind)


def panel(c, points, thick, color, edge=None, kind="soft", under=None):
    """A flat plate through the points (x, up, ahead), as thick as said, towards its normal and back."""
    from mathutils import Vector
    p = [Vector(F(*q)) for q in points]
    n = sum(((p[i] - p[0]).cross(p[i + 1] - p[0]) for i in range(1, len(p) - 1)), Vector()).normalized()
    if n.z < 0:
        n = -n
    top, low = [q + n * thick / 2 for q in p], [q - n * thick / 2 for q in p]
    c.face([tuple(q) for q in top], color, out=tuple(n), kind=kind)
    c.face([tuple(q) for q in low], under or color, out=tuple(-n), kind=kind)
    mid = sum(p, Vector()) / len(p)
    for i in range(len(p)):
        k = (i + 1) % len(p)
        c.face([tuple(q) for q in (top[i], top[k], low[k], low[i])], edge or color, out=tuple((p[i] + p[k]) / 2 - mid), kind=kind)


def bar(c, a, b, wide, color, kind="soft", tall=None):
    """A straight strip between two points (x, up, ahead)."""
    from mathutils import Vector
    p, q = Vector(F(*a)), Vector(F(*b))
    d = (q - p).normalized()
    s = d.cross(Vector((0, 0, 1)))
    s = s.normalized() if s.length > 0.05 else Vector((1, 0, 0))
    u = s.cross(d)
    w, t = s * wide / 2, u * (tall or wide) / 2
    ring = [w + t, -w + t, -w - t, w - t]
    for i in range(4):
        k = (i + 1) % 4
        c.face([tuple(v) for v in (p + ring[i], p + ring[k], q + ring[k], q + ring[i])], color, out=tuple(ring[i] + ring[k]), kind=kind)
    c.face([tuple(p + r) for r in ring], color, out=tuple(-d), kind=kind)
    c.face([tuple(q + r) for r in ring], color, out=tuple(d), kind=kind)


def box(c, at, size, color, bevel=0.03, turn=None, kind="soft", edge=None):
    """size = (wide, tall, long)."""
    c.box(F(*at), (size[0], size[2], size[1]), color, bevel, edge=edge, turn=turn, kind=kind)


def joint(c, at, r, wide, color=DARK, rim=LIGHT):
    """A round hinge whose axle runs across (along x)."""
    old = c.m
    from mathutils import Matrix
    c.m = c.m @ Matrix.Translation(F(*at)) @ Matrix.Rotation(math.pi / 2, 4, "Y")
    c.lathe([(r * 0.86, -wide / 2), (r, -wide / 2 + 0.03), (r, wide / 2 - 0.03), (r * 0.86, wide / 2)], color, 12)
    for s in (-1, 1):
        c.lathe([(r * 0.5, s * (wide / 2 + 0.025)), (r * 0.5, s * (wide / 2 - 0.02))][::s], rim, 8)
    c.m = old


def both(make, name, pivot):
    """The same part on the left and on the right; make(clay, s)."""
    out = []
    for s, letter in ((-1, "L"), (1, "R")):
        c = Mason()
        make(c, s)
        out.append((name + letter, c, F(s * pivot[0], pivot[1], pivot[2])))
    return out


@thing
def bot_spider():
    """The fighter plane, 8 m long and 8.6 m wide; its heart is at 0."""
    parts = []
    # --- the body that stays in the middle ---
    c = Mason()

    def skin(i, k):
        return [BLACK, DARK, BLUE if i in (1, 4) else GREY, GREY, DARK][k]
    half = lambda w, h, low=0.45: [(0, -low), (0.5 * w, -low), (0.86 * w, -0.12), (0.84 * w, 0.16), (0.46 * w, 0.50 * h), (0, 0.56 * h)]  # noqa: E731
    hull(c, [(1.34, half(0.80, 0.9, 0.38)), (1.10, half(0.94, 1.0)), (0.35, half(1.0, 1.06)), (0.28, half(0.95, 1.0)), (-0.60, half(0.95, 1.1)), (-1.40, half(0.85, 1.05)), (-2.45, half(0.62, 0.8, 0.30)), (-3.0, half(0.30, 0.5, 0.16))], skin)
    for a in (-0.15, -0.62, -1.09, -1.56):  # the spine
        box(c, (0, 0.60, a), (0.46, 0.18, 0.38), LIGHT if a > -0.3 else GREY, 0.05)
        box(c, (0, 0.70, a), (0.18, 0.05, 0.24), BLUE, 0.02)
    for s in (-1, 1):
        bar(c, (s * 0.90, 0.03, 1.0), (s * 0.97, 0.03, 0.42), 0.05, CYAN, "glow")
        for k in range(4):  # where the legs are fixed
            box(c, (s * 0.72, -0.34, 0.95 - 0.52 * k), (0.42, 0.30, 0.36), BLACK, 0.06)
        for k in range(5):
            bar(c, (s * 0.35, -0.47, 0.7 - k * 0.5), (s * 0.12, -0.49, 0.5 - k * 0.5), 0.07, LIGHT)
        bar(c, (s * 0.52, 0.40, -0.8), (s * 0.40, 0.30, -2.2), 0.09, ORANGE)
    parts.append(("Core", c, (0, 0, 0)))

    # --- the nose slides out in three pieces, one out of the other ---
    c = Mason()
    hull(c, [(2.55, [(0, -0.34), (0.26, -0.34), (0.50, -0.06), (0.46, 0.16), (0.34, 0.26), (0, 0.28)]), (1.9, [(0, -0.37), (0.34, -0.37), (0.63, -0.06), (0.58, 0.18), (0.42, 0.30), (0, 0.32)]),
             (1.05, [(0, -0.37), (0.38, -0.37), (0.70, -0.06), (0.65, 0.20), (0.44, 0.42), (0, 0.46)])], lambda i, k: [BLACK, DARK, BLUE if i == 1 else GREY, GREY, DARK][k])
    for s in (-1, 1):
        bar(c, (s * 0.575, 0.05, 2.35), (s * 0.645, 0.05, 1.75), 0.05, CYAN, "glow")
        bar(c, (s * 0.44, 0.30, 2.42), (s * 0.50, 0.38, 1.2), 0.09, LIGHT)
    parts.append(("Nose0", c, F(0, 0, 1.05)))
    c = Mason()
    hull(c, [(3.45, [(0, -0.26), (0.16, -0.26), (0.30, -0.07), (0.27, 0.06), (0.18, 0.13), (0, 0.15)]), (2.45, [(0, -0.33), (0.24, -0.33), (0.47, -0.06), (0.43, 0.14), (0.31, 0.24), (0, 0.26)])],
         lambda i, k: [DARK, GREY, LIGHT, GREY, GREY][k])
    for s in (-1, 1):
        panel(c, [(s * 0.20, 0.215, 3.2), (s * 0.08, 0.215, 3.2), (s * 0.10, 0.275, 2.6), (s * 0.27, 0.262, 2.6)], 0.03, ORANGE)
    parts.append(("Nose1", c, F(0, 0, 2.45)))
    c = Mason()
    hull(c, [(4.55, [(0, -0.12), (0.01, -0.12), (0.02, -0.11), (0.02, -0.10), (0.01, -0.09), (0, -0.09)]), (4.1, [(0, -0.19), (0.06, -0.19), (0.13, -0.09), (0.12, -0.03), (0.08, 0.01), (0, 0.02)]),
             (3.38, [(0, -0.26), (0.15, -0.26), (0.29, -0.07), (0.26, 0.05), (0.17, 0.12), (0, 0.14)])], lambda i, k: [DARK, DARK, GREY, GREY, GREY][k])
    c.stick(F(0, -0.10, 4.5), F(0, -0.10, 4.95), 0.022, LIGHT, 6, 0.008)
    parts.append(("Nose2", c, F(0, 0, 3.38)))
    # the glass over the pilot, and its frame
    c = Mason()
    arch = lambda w, h, low: [(0, low), (w, low), (w * 0.94, low + h * 0.45), (w * 0.62, low + h * 0.86), (0, low + h)]  # noqa: E731
    shape = [(2.72, arch(0.10, 0.05, 0.25)), (2.3, arch(0.34, 0.38, 0.26)), (1.85, arch(0.42, 0.60, 0.28)), (1.4, arch(0.43, 0.62, 0.32)), (0.85, arch(0.34, 0.36, 0.40))]
    hull(c, shape, lambda i, k: ["#3fb9cc", "#58d3e0", "#8beef2", "#b9fbf8"][k], caps=False)
    parts.append(("Canopy", c, F(0, 0.3, 0.9)))
    c = Mason()
    for a, w, h, low in ((1.85, 0.43, 0.62, 0.28), (1.36, 0.44, 0.64, 0.33)):
        pts = arch(w, h, low)
        ring = pts[1:] + [(-x, u) for x, u in reversed(pts[1:-1])]
        for p, q in zip(ring, ring[1:]):
            bar(c, (p[0], p[1], a), (q[0], q[1], a), 0.05, DARK)
    parts.append(("Frame", c, F(0, 0.3, 0.9)))

    # --- the head of the spider, and its jaws ---
    c = Mason()
    hull(c, [(1.15, [(0, -0.30), (0.30, -0.30), (0.52, -0.05), (0.50, 0.14), (0.30, 0.34), (0, 0.38)]), (1.60, [(0, -0.33), (0.34, -0.33), (0.60, -0.06), (0.56, 0.16), (0.32, 0.36), (0, 0.42)]),
             (2.10, [(0, -0.33), (0.26, -0.33), (0.46, -0.10), (0.44, 0.05), (0.25, 0.20), (0, 0.24)]), (2.38, [(0, -0.30), (0.14, -0.30), (0.26, -0.15), (0.25, -0.08), (0.14, -0.02), (0, 0.00)])],
         lambda i, k: [BLACK, DARK, BLUE if i else GREY, GREY if i != 1 else DARK, BLUE if i == 1 else GREY][k])
    for s in (-1, 1):
        # a glowing visor of two slanting eyes and two small ones over them
        panel(c, [(s * 0.17, -0.045, 2.375), (s * 0.30, 0.055, 2.28), (s * 0.475, 0.075, 2.02), (s * 0.475, -0.035, 2.04), (s * 0.30, -0.085, 2.28)], 0.05, CYAN, kind="glow")
        panel(c, [(s * 0.13, 0.125, 2.24), (s * 0.24, 0.135, 2.20), (s * 0.31, 0.215, 1.98), (s * 0.20, 0.24, 1.98)], 0.05, CYAN, kind="glow")
        panel(c, [(s * 0.36, 0.30, 1.98), (s * 0.60, 0.12, 1.80), (s * 0.66, 0.34, 1.12), (s * 0.40, 0.50, 1.20)], 0.07, BLUE, BLUE_LOW)
        box(c, (s * 0.58, -0.10, 1.5), (0.14, 0.22, 0.4), LIGHT, 0.05)
    parts.append(("Head", c, F(0, -0.1, 1.1)))

    def jaw(c, s):
        joint(c, (s * 0.22, -0.30, 2.12), 0.12, 0.2)
        hull(c, [(2.10, [(s * 0.14, -0.40), (s * 0.30, -0.40), (s * 0.30, -0.24), (s * 0.14, -0.24)]), (2.46, [(s * 0.20, -0.56), (s * 0.36, -0.56), (s * 0.36, -0.40), (s * 0.20, -0.40)])], BLUE, mirror=False)
        hull(c, [(2.44, [(s * 0.21, -0.57), (s * 0.35, -0.57), (s * 0.35, -0.42), (s * 0.21, -0.42)]), (2.56, [(s * 0.12, -0.86), (s * 0.24, -0.86), (s * 0.24, -0.74), (s * 0.12, -0.74)]), (2.50, [(s * 0.05, -1.04), (s * 0.08, -1.04), (s * 0.08, -1.0), (s * 0.05, -1.0)])], LIGHT, mirror=False)
    parts += both(jaw, "Jaw", (0.22, -0.30, 2.12))

    # --- blue armour on the back, opens while it changes ---
    def plate(c, s):
        panel(c, [(s * 0.06, 0.66, 1.22), (s * 0.44, 0.56, 1.26), (s * 0.88, 0.20, 1.10), (s * 0.98, 0.22, 0.42), (s * 0.52, 0.64, 0.25), (s * 0.06, 0.72, 0.30)], 0.09, GREY, DARK)
        panel(c, [(s * 0.47, 0.60, 1.20), (s * 0.86, 0.26, 1.05), (s * 0.95, 0.28, 0.50), (s * 0.55, 0.66, 0.36)], 0.10, BLUE, BLUE_LOW)
        panel(c, [(s * 0.10, 0.72, 1.10), (s * 0.26, 0.69, 1.12), (s * 0.30, 0.74, 0.50), (s * 0.10, 0.765, 0.50)], 0.08, LIGHT, GREY)
    parts += both(plate, "Plate", (0.5, 0.62, 0.3))

    # --- the two engines with what hangs on them ---
    def pod(c, s):
        x = lambda v: s * v  # noqa: E731
        ring = lambda w0, w1, low, top, cut: [(x(w0 + cut), low), (x(w1 - cut), low), (x(w1), low + cut), (x(w1), top - cut), (x(w1 - cut), top), (x(w0 + cut), top), (x(w0), top - cut), (x(w0), low + cut)]  # noqa: E731
        side = lambda i, k: [BLACK, DARK, GREY, LIGHT if i == 2 else GREY, GREY, GREY, DARK, DARK][k]  # noqa: E731
        hull(c, [(0.30, ring(0.56, 1.26, -0.20, 0.66, 0.12)), (-0.55, ring(0.50, 1.30, -0.24, 0.76, 0.16)), (-1.7, ring(0.54, 1.26, -0.22, 0.74, 0.18)), (-2.6, ring(0.60, 1.18, -0.12, 0.62, 0.20))], side, mirror=False, caps=False)
        # the orange mouth that breathes in
        mouth, throat = ring(0.50, 1.32, -0.26, 0.72, 0.14), ring(0.62, 1.20, -0.14, 0.60, 0.10)
        hull(c, [(0.30, mouth), (0.62, [(px, pu - 0.05) for px, pu in mouth])], ORANGE, mirror=False, caps=False)
        for k in range(8):
            m = (k + 1) % 8
            c.face([F(*mouth[k][:1], mouth[k][1] - 0.05, 0.62), F(mouth[m][0], mouth[m][1] - 0.05, 0.62), F(throat[m][0], throat[m][1], 0.60), F(throat[k][0], throat[k][1], 0.60)], ORANGE, out=F(0, 0, 1))
            q = [F(throat[k][0], throat[k][1], 0.60), F(throat[m][0], throat[m][1], 0.60), F(throat[m][0], throat[m][1], 0.12), F(throat[k][0], throat[k][1], 0.12)]
            mid = [sum(p[j] for p in q) / 4 for j in range(3)]
            c.face(q, [ORANGE_LOW, ORANGE_LOW, BLACK, BLACK], out=tuple(a - b for a, b in zip(F(x(0.91), 0.23, 0.36), mid)))
        c.face([F(px, pu, 0.12) for px, pu in throat], "#15181d", out=F(0, 0, 1))
        for k in range(3):
            bar(c, (x(0.66), 0.04 + 0.19 * k, 0.56), (x(1.16), 0.04 + 0.19 * k, 0.56), 0.055, GREY)
        panel(c, [(x(0.64), 0.80, -0.45), (x(1.14), 0.80, -0.45), (x(1.10), 0.79, -1.55), (x(0.68), 0.79, -1.55)], 0.07, BLUE, BLUE_LOW)
        panel(c, [(x(0.72), 0.835, -0.62), (x(0.84), 0.835, -0.62), (x(0.84), 0.83, -1.3), (x(0.72), 0.83, -1.3)], 0.05, ORANGE)
        bar(c, (x(1.30), 0.30, -0.75), (x(1.28), 0.30, -1.35), 0.05, CYAN, "glow")
        for k in range(3):
            bar(c, (x(1.26), 0.02 + 0.15 * k, -1.95), (x(1.19), 0.05 + 0.13 * k, -2.4), 0.05, BLACK)
    parts += both(pod, "Pod", (0.91, 0.1, 0.3))

    def spin(c, s):
        c.at(F(s * 0.91, 0.23, 0.30), (math.pi / 2, 0, 0))
        c.lathe([(0.10, -0.06), (0.09, 0.05), (0.0, 0.16)], LIGHT, 8)
        for k in range(7):
            a = TAU * k / 7
            r, t = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
            c.face([(r[0] * 0.08 + t[0] * 0.03, r[1] * 0.08 + t[1] * 0.03, 0.04), (r[0] * 0.27 + t[0] * 0.10, r[1] * 0.27 + t[1] * 0.10, 0.05), (r[0] * 0.28 - t[0] * 0.05, r[1] * 0.28 - t[1] * 0.05, -0.04), (r[0] * 0.08 - t[0] * 0.03, r[1] * 0.08 - t[1] * 0.03, -0.04)], LIGHT, out=(0, 0, 1))
        c.at()
    parts += both(spin, "Spin", (0.91, 0.23, 0.30))

    def nozzle(c, s):
        c.at(F(s * 0.89, 0.25, -2.5), (math.pi / 2, 0, 0))  # its z runs ahead
        c.lathe([(0.33, -0.95), (0.40, -0.55), (0.42, -0.30), (0.42, 0.0), (0.36, 0.1)], [LIGHT, GREY, ORANGE, DARK], 12, caps=False)
        c.lathe([(0.34, -0.45), (0.29, -0.95), (0.33, -0.95)], [BLACK, LIGHT], 12, caps=False)
        c.lathe([(0.34, -0.46), (0.0, -0.46)], "#8ff6ff", 12, kind="glow", caps=False)
        for k in range(12):
            a = TAU * (k + 0.5) / 12
            c.stick((0.43 * math.cos(a), 0.43 * math.sin(a), -0.28), (0.36 * math.cos(a), 0.36 * math.sin(a), -0.93), 0.02, BLACK, 4)
        c.at()
    parts += both(nozzle, "Nozzle", (0.89, 0.25, -2.5))

    # --- wings in three pieces: they fold round the engines ---
    def leaf(x0, x1, lead0, lead1, back0, back1, tip=False):
        def make(c, s):
            at = lambda t, k: (s * (x0 + (x1 - x0) * t), 0.02, (lead0 + (lead1 - lead0) * t) * (1 - k) + (back0 + (back1 - back0) * t) * k)  # noqa: E731
            panel(c, [at(0, 0), at(1, 0), at(1, 1), at(0, 1)], 0.10, GREY, DARK, under=DARK)
            for a, b, col, thick in ((0.0, 0.12, BLUE, 0.15), (0.15, 0.19, ORANGE, 0.125), (0.76, 1.0, BLUE, 0.13)):
                panel(c, [at(0.03, a), at(0.97, a), at(0.97, b), at(0.03, b)], thick, col, BLUE_LOW if col == BLUE else ORANGE_LOW)
            panel(c, [at(0.15, 0.30), at(0.85, 0.30), at(0.85, 0.64), at(0.15, 0.64)], 0.13, LIGHT if tip else "#68717f", GREY)
            for k in (0.25, 0.70):  # hinges
                q = at(0, k)
                bar(c, (q[0], q[1], q[2] + 0.14), (q[0], q[1], q[2] - 0.14), 0.15, BLACK)
            if tip:
                e = at(1, 0)
                hull(c, [(e[2] + 0.55, [(e[0] - 0.01, 0.02), (e[0] + 0.01, 0.02), (e[0] + 0.01, 0.03), (e[0] - 0.01, 0.03)]), (e[2] + 0.1, [(e[0] - 0.09, -0.07), (e[0] + 0.09, -0.07), (e[0] + 0.09, 0.11), (e[0] - 0.09, 0.11)]), (back1 - 0.15, [(e[0] - 0.07, -0.05), (e[0] + 0.07, -0.05), (e[0] + 0.07, 0.09), (e[0] - 0.07, 0.09)])], ORANGE, mirror=False)
        return make
    parts += both(leaf(1.30, 2.35, 0.25, -0.20, -1.95, -1.90), "WingA", (1.30, 0.02, 0))
    parts += both(leaf(2.35, 3.35, -0.20, -0.66, -1.90, -1.84), "WingB", (2.35, 0.02, 0))
    parts += both(leaf(3.35, 4.25, -0.66, -1.08, -1.84, -1.78, True), "WingC", (3.35, 0.02, 0))

    def fin(c, s):
        rows = [(-1.45, -2.50, 0.0, 0.70), (-2.00, -2.72, 0.30, 1.62), (-2.20, -2.80, 0.40, 1.98)]  # lead, back, out, up
        for (a, b), col, edge in zip(zip(rows, rows[1:]), (GREY, ORANGE), (DARK, ORANGE_LOW)):
            pts = [(s * (0.98 + a[2]), a[3], a[0]), (s * (0.98 + b[2]), b[3], b[0]), (s * (0.98 + b[2]), b[3], b[1]), (s * (0.98 + a[2]), a[3], a[1])]
            panel(c, pts, 0.10, col, edge)
        a, b = rows[0], rows[1]
        for k0, k1, col in ((0.0, 0.16, BLUE), (0.62, 1.0, BLUE)):
            q = lambda r, k: (s * (0.98 + r[2]), r[3], r[0] + (r[1] - r[0]) * k)  # noqa: E731
            panel(c, [q(a, k0), q(b, k0), q(b, k1), q(a, k1)], 0.13, col, BLUE_LOW)
    parts += both(fin, "Fin", (0.98, 0.70, -1.7))

    def stab(c, s):
        p = [(s * 0.85, -0.02, -2.2), (s * 2.25, -0.02, -3.05), (s * 2.25, -0.02, -3.5), (s * 0.85, -0.02, -3.15)]
        panel(c, p, 0.09, GREY, DARK, under=DARK)
        panel(c, [p[0], p[1], (s * 2.25, -0.02, -3.17), (s * 0.85, -0.02, -2.38)], 0.12, BLUE, BLUE_LOW)
        panel(c, [(s * 0.9, -0.02, -2.9), (s * 2.2, -0.02, -3.33), p[2], p[3]], 0.11, BLUE, BLUE_LOW)
    parts += both(stab, "Stab", (0.85, -0.02, -2.5))

    # --- a launcher that comes up out of the back ---
    c = Mason()
    box(c, (0, 0.52, -0.95), (0.62, 0.42, 1.0), DARK, 0.06)
    for x in (-0.17, 0.17):
        for u in (0.43, 0.63):
            c.at(F(x, u, -0.43), (math.pi / 2, 0, 0))
            c.lathe([(0.085, -0.02), (0.085, 0.03), (0.06, 0.03), (0.06, -0.01)], ORANGE, 8, caps=False)
            c.lathe([(0.06, 0.0), (0.0, 0.05)], "#e84a3a", 8, caps=False)
            c.at()
    parts.append(("Box", c, F(0, 0.3, -0.95)))
    return parts


@thing
def bot_leg():
    """The three pieces of a leg of the robot spider; each runs ahead from its joint at 0, up is outside."""
    a = Mason()
    joint(a, (0, 0, 0), 0.24, 0.34)
    hull(a, [(0.10, [(0, -0.13), (0.14, -0.13), (0.17, 0.0), (0.12, 0.13), (0, 0.15)]), (0.55, [(0, -0.15), (0.17, -0.15), (0.22, 0.0), (0.15, 0.16), (0, 0.19)]), (1.12, [(0, -0.09), (0.11, -0.09), (0.13, 0.0), (0.10, 0.10), (0, 0.12)])],
         lambda i, k: [BLACK, DARK, GREY, GREY][k])
    for s in (-1, 1):
        bar(a, (s * 0.215, -0.03, 0.28), (s * 0.17, -0.03, 0.95), 0.05, ORANGE)
    a.stick(F(0, -0.20, 0.25), F(0, -0.17, 0.75), 0.06, BLACK, 7)
    a.stick(F(0, -0.17, 0.7), F(0, -0.13, 1.15), 0.035, LIGHT, 6)
    b = Mason()
    joint(b, (0, 0, 0), 0.22, 0.36)
    hull(b, [(0.05, [(0, -0.10), (0.12, -0.10), (0.15, 0.02), (0.10, 0.12), (0, 0.13)]), (1.30, [(0, -0.08), (0.10, -0.08), (0.12, 0.0), (0.09, 0.09), (0, 0.10)])], lambda i, k: [BLACK, DARK, GREY, GREY][k])
    hull(b, [(-0.30, [(0, 0.26), (0.05, 0.26), (0.08, 0.30), (0.05, 0.34), (0, 0.36)]), (0.0, [(0, 0.14), (0.20, 0.12), (0.25, 0.20), (0.15, 0.34), (0, 0.37)]), (0.45, [(0, 0.10), (0.20, 0.04), (0.25, 0.10), (0.15, 0.24), (0, 0.28)]), (0.92, [(0, 0.08), (0.12, 0.05), (0.15, 0.09), (0.09, 0.15), (0, 0.17)])],
         lambda i, k: [DARK, BLUE_LOW, BLUE, BLUE][k])
    bar(b, (0, 0.335, 0.05), (0, 0.27, 0.42), 0.09, CYAN, "glow")
    for s in (-1, 1):
        bar(b, (s * 0.145, 0.0, 0.78), (s * 0.125, 0.0, 1.16), 0.05, ORANGE)
    c = Mason()
    joint(c, (0, 0, 0), 0.20, 0.32)
    hull(c, [(0.05, [(0, -0.10), (0.11, -0.10), (0.14, 0.0), (0.10, 0.11), (0, 0.13)]), (0.50, [(0, -0.13), (0.13, -0.12), (0.17, 0.02), (0.11, 0.15), (0, 0.19)]), (0.95, [(0, -0.09), (0.09, -0.08), (0.11, 0.01), (0.08, 0.10), (0, 0.12)]), (1.52, [(0, -0.02), (0.01, -0.02), (0.015, -0.01), (0.01, 0.0), (0, 0.0)])],
         lambda i, k: [BLACK, DARK, GREY if i < 2 else LIGHT, GREY if i < 2 else LIGHT][k])
    bar(c, (0, 0.17, 0.25), (0, 0.19, 0.48), 0.08, ORANGE)
    return [("A", a, (0, 0, 0)), ("B", b, (0, 0, 0)), ("C", c, (0, 0, 0))]


@thing
def bot_rocket():
    """A small rocket, 0.9 m long, flies ahead."""
    c = Mason()
    c.at((0, 0, 0), (math.pi / 2, 0, 0))
    c.lathe([(0.10, -0.42), (0.13, -0.36), (0.13, 0.16), (0.09, 0.34), (0.0, 0.48)], [ORANGE, "#f2f5f8", "#e84a3a", "#e84a3a"], 9)
    c.at()
    for k in range(3):
        a = TAU * k / 3 + math.pi / 2
        x, u = math.cos(a), math.sin(a)
        panel(c, [(x * 0.12, u * 0.12, -0.12), (x * 0.30, u * 0.30, -0.34), (x * 0.30, u * 0.30, -0.48), (x * 0.12, u * 0.12, -0.36)], 0.03, "#e84a3a")
    return c


@thing
def crystal():
    """A crystal of energy, 2 m tall, its middle at 0."""
    c = Mason()
    n = 6
    rows = [(0.0, -1.0), (0.42, -0.45), (0.46, 0.42), (0.0, 1.05)]
    cols = [["#7a5cf0", "#4aa8f5"], ["#56dff5", "#8d7bf7"], ["#b8fbff", "#7ff0fa"]]
    for i in range(3):
        for k in range(n):
            a, b = TAU * k / n, TAU * (k + 1) / n
            (r0, z0), (r1, z1) = rows[i], rows[i + 1]
            q = [(r0 * math.cos(a), r0 * math.sin(a), z0), (r0 * math.cos(b), r0 * math.sin(b), z0), (r1 * math.cos(b), r1 * math.sin(b), z1), (r1 * math.cos(a), r1 * math.sin(a), z1)]
            q = [p for j, p in enumerate(q) if j == 0 or p != q[j - 1]]
            if q[0] == q[-1]:
                q.pop()
            m = (a + b) / 2
            c.face(q, cols[i][k % 2], out=(math.cos(m), math.sin(m), 0.3 * (i - 1)), kind="glow")
    return c


# --- the gorilla and the truck: everything counts from its heart, the street is at -1.8 ---

RED, RED_LOW, RED_HIGH, LAMP = "#ef4a44", "#b93434", "#ff7466", "#ffc545"
GLASS_DARK = "#2f5a78"


@thing
def bot_gorilla():
    """The truck, 7.4 m long, 3 m wide; the limbs of the gorilla are in bot_brute."""
    parts = []
    # --- the bonnet in two halves: the chest ---
    def chest(c, s):
        x = lambda v: s * v  # noqa: E731
        ring = lambda w, low, top, cut: [(x(0.02), low), (x(w), low), (x(w), top - cut), (x(w - cut * 1.2), top), (x(0.02), top)]  # noqa: E731
        hull(c, [(3.28, ring(0.96, -0.45, 0.10, 0.16)), (3.10, ring(1.04, -0.50, 0.24, 0.20)), (2.2, ring(1.08, -0.50, 0.42, 0.22)), (1.58, ring(1.10, -0.50, 0.52, 0.22))],
             lambda i, k: [DARK, RED_LOW if i < 2 else RED, RED_HIGH, RED, DARK][k], mirror=False)
        panel(c, [(x(0.06), 0.33, 2.95), (x(0.52), 0.33, 2.95), (x(0.62), 0.57, 1.66), (x(0.06), 0.57, 1.66)], 0.10, RED, RED_LOW)
        panel(c, [(x(0.14), 0.56, 2.25), (x(0.44), 0.56, 2.25), (x(0.48), 0.66, 1.80), (x(0.14), 0.66, 1.80)], 0.10, GREY, DARK)
        for k in range(3):
            bar(c, (x(1.10), 0.02, 2.05 - k * 0.14), (x(1.10), 0.24, 2.01 - k * 0.14), 0.05, BLACK)
        box(c, (x(0.74), -0.10, 3.27), (0.44, 0.34, 0.14), BLACK, 0.03)  # the lamp
        box(c, (x(0.74), -0.10, 3.34), (0.34, 0.24, 0.06), "#fff0b0", 0.02, kind="glow")
        box(c, (x(0.80), 0.50, 1.70), (0.30, 0.16, 0.16), LAMP, 0.02, kind="glow")
    parts += both(chest, "Chest", (0.55, 0.0, 2.35))

    # --- the grille with the bumper: the belly ---
    c = Mason()
    hull(c, [(3.42, [(0, -0.55), (0.50, -0.55), (0.50, 0.14), (0.42, 0.22), (0, 0.22)]), (3.20, [(0, -0.55), (0.56, -0.55), (0.56, 0.16), (0.46, 0.27), (0, 0.27)])], GREY)
    for k in range(5):
        bar(c, (-0.42, -0.38 + 0.125 * k, 3.45), (0.42, -0.38 + 0.125 * k, 3.45), 0.07, BLACK if k % 2 else LIGHT)
    hull(c, [(3.74, [(0, -0.98), (0.92, -0.98), (0.92, -0.60), (0, -0.60)]), (3.40, [(0, -1.02), (1.10, -1.02), (1.10, -0.56), (0, -0.56)])], lambda i, k: [DARK, GREY, LIGHT][k])
    for s in (-1, 1):
        hull(c, [(3.52, [(s * 0.94, -0.95), (s * 1.42, -0.90), (s * 1.42, -0.62), (s * 0.94, -0.60)]), (3.0, [(s * 0.98, -0.98), (s * 1.50, -0.92), (s * 1.50, -0.60), (s * 0.98, -0.56)])], GREY, mirror=False)
        box(c, (s * 1.20, -0.76, 3.50), (0.24, 0.15, 0.08), LAMP, 0.02, kind="glow")
        bar(c, (s * 0.40, -0.78, 3.78), (s * 0.40, 0.20, 3.66), 0.13, LIGHT)
        bar(c, (s * 0.40, 0.20, 3.66), (s * 0.40, 0.30, 3.35), 0.12, LIGHT)
        c.ball(F(s * 0.20, -0.80, 3.76), 0.07, LIGHT, 6, 4) if hasattr(c, "ball") else box(c, (s * 0.20, -0.80, 3.77), (0.13, 0.13, 0.08), LIGHT, 0.03)
    parts.append(("Grille", c, F(0, -0.35, 3.3)))

    # --- the cab in two halves: the shoulders ---
    def cab(c, s):
        x = lambda v: s * v  # noqa: E731
        low = -0.50
        outer = [(1.62, 1.08, 0.50), (1.20, 1.10, 1.38), (0.10, 1.10, 1.44)]  # ahead, half width, top: windscreen foot, roof front, roof back
        # door side below the window, the posts, the roof
        q = lambda p, out=None, col=RED: c.face([F(x(a), u, z) for a, u, z in p], col, out=F(s, 0, 0) if out is None else out)  # noqa: E731
        q([(1.10, low, 1.60), (1.13, 0.50, 1.60), (1.13, 0.50, 0.05), (1.10, low, 0.05)])
        q([(1.13, 0.50, 1.60), (1.13, 0.62, 1.52), (1.13, 0.62, 0.05), (1.13, 0.50, 0.05)], col=RED_LOW)
        q([(1.13, 0.62, 0.36), (1.06, 1.38, 0.36), (1.06, 1.38, 0.05), (1.13, 0.62, 0.05)])
        q([(1.13, 0.55, 1.60), (1.06, 1.38, 1.18), (1.06, 1.38, 1.02), (1.13, 0.55, 1.42)])
        q([(1.06, 1.30, 1.20), (1.02, 1.50, 1.14), (1.02, 1.50, 0.05), (1.06, 1.30, 0.05)], col=RED_HIGH)
        q([(1.02, 1.50, 1.14), (0.80, 1.58, 1.10), (0.80, 1.58, 0.05), (1.02, 1.50, 0.05)], F(s, 1, 0), RED_HIGH)
        q([(0.02, 1.58, 1.10), (0.80, 1.58, 1.10), (0.80, 1.58, 0.05), (0.02, 1.58, 0.05)], F(0, 1, 0))
        q([(0.02, low, 0.05), (1.10, low, 0.05), (1.13, 0.55, 0.05), (1.02, 1.50, 0.05), (0.80, 1.58, 0.05), (0.02, 1.58, 0.05)], F(0, 0, -1), GREY)
        q([(0.02, low, 1.58), (1.10, low, 1.58), (1.13, 0.52, 1.58), (0.02, 0.52, 1.58)], F(0, 0, 1), DARK)
        q([(0.02, low, 1.58), (1.10, low, 1.58), (1.10, low, 0.05), (0.02, low, 0.05)], F(0, -1, 0), BLACK)
        q([(0.02, low, 1.58), (0.02, 0.52, 1.58), (0.02, 1.58, 1.10), (0.02, 1.58, 0.05), (0.02, low, 0.05)], F(-s, 0, 0), DARK)
        q([(0.02, 0.50, 1.60), (1.10, 0.50, 1.60), (1.06, 0.58, 1.56), (0.02, 0.58, 1.56)], F(0, 0.3, 1), DARK)  # under the windscreen
        q([(0.02, 1.42, 1.19), (1.04, 1.38, 1.19), (1.02, 1.50, 1.14), (0.80, 1.58, 1.10), (0.02, 1.58, 1.10)], F(0, 0.3, 1), DARK)
        bar(c, (x(0.05), 0.55, 1.60), (x(0.05), 1.44, 1.19), 0.10, DARK)
        bar(c, (x(1.07), 0.55, 1.60), (x(1.02), 1.44, 1.19), 0.10, RED)
        # the visor with its two lamps, a hatch, steps, a mirror
        panel(c, [(x(0.04), 1.52, 1.46), (x(1.06), 1.46, 1.42), (x(1.06), 1.60, 1.05), (x(0.04), 1.64, 1.05)], 0.09, DARK, BLACK)
        box(c, (x(0.66), 1.70, 1.18), (0.46, 0.15, 0.24), DARK, 0.03)
        box(c, (x(0.66), 1.70, 1.31), (0.38, 0.10, 0.05), LAMP, 0.01, kind="glow")
        panel(c, [(x(0.10), 1.62, 0.92), (x(0.74), 1.62, 0.92), (x(0.74), 1.62, 0.22), (x(0.10), 1.62, 0.22)], 0.08, RED_HIGH, RED_LOW)
        panel(c, [(x(1.145), 0.42, 1.44), (x(1.13), -0.38, 1.44), (x(1.13), -0.38, 0.30), (x(1.145), 0.42, 0.30)], 0.05, RED_HIGH, RED_LOW)
        bar(c, (x(1.20), 0.22, 0.62), (x(1.20), 0.22, 0.40), 0.06, BLACK)
        box(c, (x(1.16), -0.66, 0.85), (0.34, 0.22, 1.30), DARK, 0.04)
        bar(c, (x(1.12), 0.72, 1.50), (x(1.42), 0.80, 1.52), 0.05, BLACK)
        box(c, (x(1.44), 0.92, 1.52), (0.10, 0.46, 0.26), GREY, 0.03)
    parts += both(cab, "Cab", (0.6, 0.6, 0.75))

    def glass(c, s):
        x = lambda v: s * v  # noqa: E731
        c.face([F(x(0.09), 0.59, 1.57), F(x(1.04), 0.59, 1.57), F(x(1.00), 1.42, 1.19), F(x(0.09), 1.42, 1.19)], [GLASS_DARK, GLASS_DARK, "#7fc4e0", "#7fc4e0"], out=F(0, 0.4, 1))
        c.face([F(x(1.125), 0.63, 1.36), F(x(1.06), 1.34, 1.02), F(x(1.06), 1.34, 0.36), F(x(1.125), 0.63, 0.36)], [GLASS_DARK, "#7fc4e0", "#7fc4e0", GLASS_DARK], out=F(s, 0, 0))
    parts += both(glass, "Glass", (0.6, 0.6, 0.75))

    # --- arches over the wheels ---
    def arch(ahead, long, name, thick=0.5):
        def make(c, s):
            pts = [(ahead + long, -0.78), (ahead + long * 0.72, -0.30), (ahead + long * 0.40, -0.10), (ahead - long * 0.40, -0.10), (ahead - long * 0.72, -0.30), (ahead - long, -0.78)]
            for i, (a, b) in enumerate(zip(pts, pts[1:])):
                panel(c, [(s * 0.98, a[1], a[0]), (s * 1.56, a[1] - 0.03, a[0]), (s * 1.56, b[1] - 0.03, b[0]), (s * 0.98, b[1], b[0])], 0.09, RED if 0 < i < 4 else RED_LOW, DARK, under=BLACK)
                bar(c, (s * 1.57, a[1] - 0.05, a[0]), (s * 1.57, b[1] - 0.05, b[0]), 0.10, DARK)
        return both(make, name, (1.2, -0.3, ahead))
    parts += arch(2.3, 0.98, "ArchA")
    parts += arch(-2.2, 1.66, "ArchB")

    # --- two chimneys with a tank ---
    def stack(c, s):
        x = s * 1.05
        c.stick(F(x, -0.1, -0.22), F(x, 1.75, -0.22), 0.10, LIGHT, 9)
        c.stick(F(x, 0.35, -0.22), F(x, 1.25, -0.22), 0.16, GREY, 9)
        c.stick(F(x, 1.72, -0.22), F(x * 1.08, 2.05, -0.36), 0.10, LIGHT, 9)
        for k in range(4):
            for m in (-1, 1):
                box(c, (x + s * 0.155, 0.48 + 0.2 * k, -0.22 + 0.06 * m), (0.04, 0.10, 0.05), BLACK, 0.0)
    parts += both(stack, "Stack", (1.05, 0.3, -0.22))

    # --- the frame under it all: the belly of the gorilla ---
    c = Mason()
    for s in (-1, 1):
        bar(c, (s * 0.42, -0.72, 3.2), (s * 0.42, -0.72, -3.3), 0.16, BLACK, tall=0.28)
        c.stick(F(s * 1.05, -0.72, 0.15), F(s * 1.05, -0.72, -0.75), 0.27, GREY, 10)
        for a in (0.02, -0.62):
            c.stick(F(s * 1.05, -0.72, a), F(s * 1.05, -0.72, a - 0.09), 0.295, DARK, 10)
    for a in (2.3, 0.6, -1.45, -2.95):
        bar(c, (-0.95, -1.05, a), (0.95, -1.05, a), 0.16, DARK)
    c.stick(F(0, -0.95, 2.2), F(0, -0.95, -2.9), 0.09, LIGHT, 7)
    parts.append(("Frame", c, F(0, -0.7, 0)))

    # --- the engine and the spine: what holds the gorilla together ---
    c = Mason()
    hull(c, [(3.0, [(0, -0.42), (0.40, -0.42), (0.62, -0.18), (0.62, 0.02), (0.42, 0.12), (0, 0.12)]), (2.1, [(0, -0.48), (0.50, -0.48), (0.84, -0.20), (0.84, 0.10), (0.56, 0.26), (0, 0.28)]),
             (1.0, [(0, -0.48), (0.56, -0.48), (0.90, -0.20), (0.88, 0.16), (0.56, 0.32), (0, 0.34)]), (0.5, [(0, -0.40), (0.40, -0.40), (0.62, -0.16), (0.60, 0.10), (0.40, 0.22), (0, 0.24)])],
         lambda i, k: [BLACK, DARK, GREY, DARK, BLACK][k])
    for k in range(4):
        box(c, (0, 0.34, 2.5 - 0.5 * k), (0.34, 0.16, 0.34), GREY, 0.04)
        for s in (-1, 1):
            c.stick(F(s * 0.46, 0.28, 2.45 - 0.5 * k), F(s * 0.80, 0.02, 2.45 - 0.5 * k), 0.07, LIGHT, 6)
    for s in (-1, 1):
        bar(c, (s * 0.88, 0.0, 1.95), (s * 0.91, 0.0, 1.15), 0.07, LAMP, "glow")
    parts.append(("Torso", c, F(0, -0.05, 1.7)))

    # --- the load bed: floor, sides in two pieces, the wall behind the cab, the gate ---
    c = Mason()
    panel(c, [(-1.05, -0.34, -0.5), (1.05, -0.34, -0.5), (1.05, -0.34, -3.5), (-1.05, -0.34, -3.5)], 0.14, GREY, DARK, under=DARK)
    for k in range(5):
        bar(c, (-1.0, -0.25, -0.8 - 0.6 * k), (1.0, -0.25, -0.8 - 0.6 * k), 0.10, DARK if k % 2 else LIGHT)
    for s in (-1, 1):
        bar(c, (s * 0.62, -0.24, -0.6), (s * 0.62, -0.24, -3.4), 0.16, RED)
    bar(c, (0, -0.24, -0.9), (0, -0.24, -3.1), 0.14, LAMP, "glow")
    parts.append(("Floor", c, F(0, -0.34, -0.55)))

    def side(a0, a1, name, last):
        def make(c, s):
            prof = [(1.06, -0.36), (1.36, 0.16), (1.36, 0.92), (1.28, 1.20)]
            for i, (a, b) in enumerate(zip(prof, prof[1:])):
                panel(c, [(s * a[0], a[1], a0), (s * b[0], b[1], a0), (s * b[0], b[1], a1), (s * a[0], a[1], a1)], 0.14, [RED_LOW, GREY, RED][i], DARK, under=DARK)
            n = 3
            for k in range(n):  # ribs and plates
                z = a0 + (a1 - a0) * (k + 0.5) / n
                if k != 1:
                    bar(c, (s * 1.20, -0.16, z), (s * 1.44, 0.18, z), 0.16, RED)
                    bar(c, (s * 1.44, 0.12, z), (s * 1.44, 0.96, z), 0.16, RED)
                    bar(c, (s * 1.44, 0.92, z), (s * 1.32, 1.26, z), 0.16, RED_HIGH)
                else:
                    panel(c, [(s * 1.45, 0.26, z + 0.15), (s * 1.45, 0.84, z + 0.15), (s * 1.45, 0.84, z - 0.15), (s * 1.45, 0.26, z - 0.15)], 0.06, DARK if last else LIGHT, BLACK)
                    bar(c, (s * 1.47, 0.36, z), (s * 1.47, 0.74, z), 0.07, LAMP, "glow")
            bar(c, (s * 1.27, 1.25, a0), (s * 1.27, 1.25, a1), 0.20, RED_HIGH if not last else RED, tall=0.14)
        return both(make, name, (1.3, 0.3, (a0 + a1) / 2))
    parts += side(-0.5, -1.98, "BedA", False)
    parts += side(-2.02, -3.5, "BedB", True)
    c = Mason()
    panel(c, [(-1.05, -0.34, -0.46), (1.05, -0.34, -0.46), (1.34, 0.2, -0.46), (1.34, 0.95, -0.46), (1.05, 1.38, -0.46), (-1.05, 1.38, -0.46), (-1.34, 0.95, -0.46), (-1.34, 0.2, -0.46)], 0.12, GREY, DARK)
    for s in (-1, 1):
        panel(c, [(s * 0.16, 0.25, -0.40), (s * 0.95, 0.25, -0.40), (s * 0.95, 1.15, -0.40), (s * 0.16, 1.15, -0.40)], 0.10, RED, RED_LOW)
        panel(c, [(s * 0.16, 0.25, -0.53), (s * 0.95, 0.25, -0.53), (s * 0.95, 1.15, -0.53), (s * 0.16, 1.15, -0.53)], 0.08, RED, RED_LOW)
    bar(c, (-1.02, 1.42, -0.46), (1.02, 1.42, -0.46), 0.20, DARK)
    parts.append(("Board", c, F(0, 0.5, -0.46)))
    c = Mason()
    panel(c, [(-1.05, -0.34, -3.52), (1.05, -0.34, -3.52), (1.34, 0.2, -3.56), (1.30, 1.0, -3.60), (-1.30, 1.0, -3.60), (-1.34, 0.2, -3.56)], 0.12, GREY, DARK)
    panel(c, [(-0.80, -0.20, -3.60), (0.80, -0.20, -3.60), (0.98, 0.25, -3.63), (0.96, 0.82, -3.66), (-0.96, 0.82, -3.66), (-0.98, 0.25, -3.63)], 0.10, RED, RED_LOW)
    for s in (-1, 1):
        box(c, (s * 1.12, 0.10, -3.64), (0.16, 0.34, 0.08), "#ff5a3a", 0.02, kind="glow")
        bar(c, (s * 0.45, 0.0, -3.66), (s * 0.55, 0.72, -3.72), 0.10, LIGHT)
    parts.append(("Gate", c, F(0, 0.3, -3.55)))

    # --- the hips ---
    c = Mason()
    hull(c, [(-1.9, [(0, -0.20), (0.42, -0.20), (0.62, 0.05), (0.58, 0.35), (0.34, 0.50), (0, 0.52)]), (-2.4, [(0, -0.28), (0.52, -0.28), (0.78, 0.05), (0.72, 0.42), (0.40, 0.60), (0, 0.62)]), (-2.9, [(0, -0.20), (0.36, -0.20), (0.54, 0.05), (0.50, 0.34), (0.30, 0.46), (0, 0.48)])],
         lambda i, k: [BLACK, DARK, GREY, RED, RED_HIGH][k])
    for s in (-1, 1):
        joint(c, (s * 0.80, 0.02, -2.4), 0.27, 0.22)
    parts.append(("Hips", c, F(0, 0.1, -2.4)))

    # --- the head: red helmet, grey face, burning eyes, a jaw that opens ---
    c = Mason()
    z = -1.0
    hull(c, [(z + 0.30, [(0, -0.05), (0.26, -0.05), (0.36, 0.12), (0.37, 0.36), (0.26, 0.56), (0, 0.66)]), (z + 0.02, [(0, -0.20), (0.34, -0.20), (0.45, 0.10), (0.46, 0.44), (0.34, 0.74), (0, 0.84)]),
             (z - 0.34, [(0, -0.16), (0.32, -0.16), (0.44, 0.10), (0.45, 0.44), (0.32, 0.80), (0, 0.90)]), (z - 0.66, [(0, 0.0), (0.18, 0.0), (0.26, 0.14), (0.25, 0.36), (0.16, 0.52), (0, 0.58)])],
         lambda i, k: [BLACK, DARK, RED, RED, RED_HIGH if i == 1 else RED][k])
    hull(c, [(z + 0.44, [(0, 0.44), (0.24, 0.43), (0.36, 0.36), (0.33, 0.50), (0.22, 0.56), (0, 0.58)]), (z + 0.20, [(0, 0.40), (0.30, 0.40), (0.42, 0.34), (0.41, 0.52), (0.27, 0.62), (0, 0.66)])], lambda i, k: [BLACK, BLACK, GREY, GREY, GREY][k])  # the brow
    hull(c, [(z + 0.64, [(0, 0.02), (0.14, 0.02), (0.20, 0.10), (0.15, 0.20), (0, 0.24)]), (z + 0.42, [(0, -0.03), (0.22, -0.03), (0.29, 0.10), (0.20, 0.28), (0, 0.34)]), (z + 0.22, [(0, -0.06), (0.26, -0.06), (0.34, 0.10), (0.30, 0.32), (0, 0.40)])], lambda i, k: [BLACK, DARK, GREY, LIGHT][k])  # the muzzle
    bar(c, (0, 0.60, z + 0.36), (0, 0.85, z + 0.02), 0.20, RED_HIGH, tall=0.08)
    bar(c, (0, 0.855, z + 0.02), (0, 0.92, z - 0.36), 0.20, RED_HIGH, tall=0.08)
    for s in (-1, 1):
        panel(c, [(s * 0.07, 0.34, z + 0.41), (s * 0.29, 0.42, z + 0.34), (s * 0.31, 0.35, z + 0.33), (s * 0.11, 0.285, z + 0.42)], 0.08, "#ffb02e", kind="glow")
        box(c, (s * 0.075, 0.185, z + 0.585), (0.08, 0.07, 0.08), BLACK, 0.01)
        joint(c, (s * 0.46, 0.22, z - 0.10), 0.18, 0.14, DARK, GREY)
        bar(c, (s * 0.30, 0.66, z + 0.14), (s * 0.34, 0.60, z - 0.36), 0.10, RED_LOW)
    parts.append(("Head", c, F(0, 0.1, z - 0.2)))
    c = Mason()
    hull(c, [(z + 0.60, [(0, -0.20), (0.12, -0.20), (0.20, -0.10), (0.18, 0.0), (0, 0.01)]), (z + 0.36, [(0, -0.26), (0.22, -0.26), (0.30, -0.12), (0.26, -0.02), (0, -0.02)]), (z + 0.0, [(0, -0.20), (0.24, -0.20), (0.32, -0.08), (0.30, 0.02), (0, 0.02)])], lambda i, k: [DARK, GREY, GREY, BLACK][k])
    for k in (-1.5, -0.5, 0.5, 1.5):
        box(c, (k * 0.075, 0.02, z + 0.565), (0.055, 0.07, 0.05), "#eef3f8", 0.01)
    parts.append(("Jaw", c, F(0, 0.0, z - 0.02)))
    return parts


@thing
def bot_brute():
    """The limbs of the gorilla; each piece runs ahead from its joint at 0, up is outside (for an arm: its front), and a wheel of the truck (axle along x)."""
    out = []

    def piece(name):
        c = Mason()
        out.append((name, c, (0, 0, 0)))
        return c
    a = piece("ArmA")  # the upper arm 1.3
    joint(a, (0, 0, 0), 0.34, 0.62)
    hull(a, [(0.08, [(0, -0.24), (0.22, -0.24), (0.30, 0), (0.22, 0.24), (0, 0.26)]), (0.42, [(0, -0.30), (0.26, -0.30), (0.37, 0), (0.26, 0.30), (0, 0.33)]), (0.98, [(0, -0.28), (0.24, -0.28), (0.34, 0), (0.24, 0.28), (0, 0.30)]), (1.16, [(0, -0.16), (0.16, -0.16), (0.22, 0), (0.16, 0.16), (0, 0.18)])], lambda i, k: [BLACK, DARK, GREY, LIGHT if i == 1 else GREY][k])
    for s in (-1, 1):
        a.stick(F(s * 0.33, -0.16, 0.3), F(s * 0.33, -0.14, 0.95), 0.08, BLACK, 7)
        a.stick(F(s * 0.33, -0.14, 0.9), F(s * 0.33, -0.10, 1.25), 0.05, LIGHT, 6)
    b = piece("ArmB")  # the mighty lower arm 1.35
    joint(b, (0, 0, 0), 0.31, 0.74)
    hull(b, [(0.06, [(0, -0.22), (0.24, -0.22), (0.30, 0), (0.24, 0.24), (0, 0.27)]), (0.34, [(0, -0.36), (0.32, -0.34), (0.46, 0.02), (0.34, 0.36), (0, 0.42)]), (0.80, [(0, -0.38), (0.34, -0.36), (0.49, 0.02), (0.36, 0.38), (0, 0.44)]), (1.14, [(0, -0.28), (0.27, -0.27), (0.38, 0.0), (0.28, 0.28), (0, 0.33)]), (1.30, [(0, -0.18), (0.18, -0.18), (0.25, 0.0), (0.18, 0.18), (0, 0.20)])],
         lambda i, k: [DARK, RED_LOW, RED, RED_HIGH if i in (1, 2) else RED][k])
    panel(b, [(-0.17, 0.40, 0.34), (0.17, 0.40, 0.34), (0.20, 0.47, 0.72), (0.13, 0.40, 1.08), (-0.13, 0.40, 1.08), (-0.20, 0.47, 0.72)], 0.10, GREY, DARK)
    for s in (-1, 1):
        bar(b, (s * 0.47, 0.04, 0.42), (s * 0.48, 0.04, 0.88), 0.09, LAMP, "glow")
        bar(b, (s * 0.41, 0.24, 0.30), (s * 0.38, 0.22, 1.05), 0.08, RED_LOW)
    for s, letter in ((-1, "L"), (1, "R")):  # s = the side of the robot; its thumb is inside
        f = piece("Fist" + letter)  # the palm runs 0.42, the knuckles carry it
        joint(f, (0, 0, 0), 0.20, 0.52)
        hull(f, [(0.06, [(0, -0.20), (0.26, -0.20), (0.34, 0), (0.26, 0.20), (0, 0.22)]), (0.22, [(0, -0.26), (0.36, -0.26), (0.44, 0), (0.36, 0.26), (0, 0.29)]), (0.50, [(0, -0.24), (0.38, -0.24), (0.44, 0), (0.37, 0.24), (0, 0.26)])], lambda i, k: [BLACK, RED_LOW, RED, RED][k])
        for k in (-1.5, -0.5, 0.5, 1.5):
            box(f, (k * 0.205, 0.10, 0.56), (0.185, 0.24, 0.20), LIGHT, 0.05)
        hull(f, [(0.20, [(-s * 0.38, -0.10), (-s * 0.54, -0.08), (-s * 0.54, 0.08), (-s * 0.38, 0.10)]), (0.62, [(-s * 0.34, -0.20), (-s * 0.47, -0.19), (-s * 0.47, -0.05), (-s * 0.34, -0.04)])], GREY, mirror=False)
    g = piece("Fingers")  # curled under the knuckles; the joint at 0
    for k in (-1.5, -0.5, 0.5, 1.5):
        x = k * 0.205
        box(g, (x, -0.06, 0.06), (0.175, 0.26, 0.17), DARK, 0.04)
        box(g, (x, -0.26, -0.02), (0.165, 0.20, 0.16), GREY, 0.04)
        box(g, (x, -0.30, -0.16), (0.15, 0.13, 0.20), DARK, 0.04)
    la = piece("LegA")  # the thigh 0.95
    joint(la, (0, 0, 0), 0.30, 0.60)
    hull(la, [(0.02, [(0, -0.26), (0.24, -0.26), (0.34, 0), (0.24, 0.28), (0, 0.32)]), (0.36, [(0, -0.34), (0.30, -0.34), (0.43, 0), (0.30, 0.36), (0, 0.42)]), (0.72, [(0, -0.26), (0.24, -0.26), (0.34, 0), (0.24, 0.28), (0, 0.33)]), (0.88, [(0, -0.16), (0.16, -0.16), (0.22, 0), (0.16, 0.18), (0, 0.20)])], lambda i, k: [DARK, RED_LOW, RED, RED_HIGH if i == 1 else RED][k])
    lb = piece("LegB")  # the shin 0.85
    joint(lb, (0, 0, 0), 0.25, 0.58)
    hull(lb, [(0.05, [(0, -0.18), (0.18, -0.18), (0.24, 0), (0.18, 0.20), (0, 0.24)]), (0.32, [(0, -0.26), (0.24, -0.26), (0.34, 0), (0.25, 0.30), (0, 0.36)]), (0.64, [(0, -0.22), (0.20, -0.22), (0.28, 0), (0.20, 0.24), (0, 0.28)]), (0.80, [(0, -0.14), (0.14, -0.14), (0.19, 0), (0.14, 0.14), (0, 0.16)])], lambda i, k: [GREY, DARK, RED, RED][k])
    panel(lb, [(-0.14, 0.33, 0.16), (0.14, 0.33, 0.16), (0.16, 0.38, 0.42), (-0.16, 0.38, 0.42)], 0.10, GREY, DARK)
    t = piece("Foot")  # the ankle at 0, the sole 0.24 below; it runs ahead
    joint(t, (0, 0, 0), 0.19, 0.46)
    hull(t, [(0.34, [(0, -0.24), (0.30, -0.24), (0.34, -0.14), (0.26, -0.02), (0, 0.0)]), (0.0, [(0, -0.24), (0.26, -0.24), (0.30, -0.10), (0.20, 0.12), (0, 0.14)]), (-0.30, [(0, -0.24), (0.20, -0.24), (0.24, -0.14), (0.16, -0.02), (0, 0.0)])], lambda i, k: [BLACK, DARK, RED, RED][k])
    for k in (-1.5, -0.5, 0.5, 1.5):
        box(t, (k * 0.165, -0.15, 0.46), (0.145, 0.17, 0.32), DARK if int(k + 2) % 2 else GREY, 0.04)
    for s, letter in ((-1, "L"), (1, "R")):  # the great pad over a shoulder, its joint at 0
        p = piece("Pad" + letter)
        half = lambda w, h, low, cut=0.22: [(-s * 0.34, low + 0.34), (-s * 0.34, h - 0.10), (-s * 0.14, h), (s * (w - cut), h - 0.04), (s * w, h - 0.34), (s * (w + 0.04), low + 0.12), (s * (w - 0.10), low), (s * (w - 0.16), low + 0.3)]  # noqa: E731
        tone = lambda i, k: [RED_LOW, RED_LOW, RED_HIGH if i == 1 else RED, RED_HIGH if i == 1 else RED, RED, RED if i == 1 else RED_LOW, DARK, RED_LOW][k]  # noqa: E731
        hull(p, [(0.60, half(0.44, 0.40, -0.16, 0.2)), (0.40, half(0.58, 0.60, -0.38)), (-0.36, half(0.60, 0.64, -0.40)), (-0.60, half(0.42, 0.44, -0.14, 0.2))], tone, mirror=False, caps=RED)
        for a in (0.62, -0.62):
            panel(p, [(s * -0.10, 0.02, a), (s * 0.26, 0.02, a), (s * 0.22, 0.26, a), (s * -0.06, 0.26, a)], 0.06, GREY, DARK)
        panel(p, [(s * 0.02, 0.64, 0.24), (s * 0.30, 0.62, 0.24), (s * 0.30, 0.655, -0.24), (s * 0.02, 0.675, -0.24)], 0.08, GREY, DARK)
        bar(p, (s * 0.655, -0.06, 0.20), (s * 0.665, -0.06, -0.20), 0.10, LAMP, "glow")
        bar(p, (s * 0.60, 0.33, 0.36), (s * 0.62, 0.36, -0.34), 0.09, GREY)
        for a in (0.27, -0.26):
            c_ = (s * 0.64, -0.26, a)
            box(p, c_, (0.06, 0.09, 0.09), LIGHT, 0.02)
    w = piece("Wheel")
    from mathutils import Matrix
    w.m = Matrix.Rotation(math.pi / 2, 4, "Y")
    rubber, tread = "#3a3f49", "#2c3038"
    w.lathe([(0.40, -0.24), (0.60, -0.27), (0.70, -0.21), (0.70, 0.21), (0.60, 0.27), (0.40, 0.24)], [rubber, rubber, tread, rubber, rubber], 18, caps=False)
    for s in (-1, 1):
        w.lathe([(0.42, s * 0.22), (0.36, s * 0.24), (0.30, s * 0.12), (0.14, s * 0.10), (0.12, s * 0.24), (0.0, s * 0.25)][::s], [RED, RED_HIGH, RED_LOW, RED, LIGHT][::s], 12, caps=False)
    for k in range(15):
        an = TAU * k / 15
        for s in (-1, 1):
            w.m = Matrix.Rotation(an + (0.11 if s > 0 else -0.10), 4, "X") @ Matrix.Translation((0, 0, 0.70))
            w.box((s * 0.14, 0, 0), (0.24, 0.13, 0.10), tread, 0.0, skip=("-z",))
    w.m = Matrix.Identity(4)
    s = piece("Snow")  # a great snowball, r 0.62
    import random
    luck = random.Random(4)
    n, m = 10, 6
    rows = [[(0, 0, -0.62)]] + [[(math.sin(math.pi * i / m) * math.cos(TAU * k / n) * (r := 0.62 * (0.93 + 0.12 * luck.random())), math.sin(math.pi * i / m) * math.sin(TAU * k / n) * r, -math.cos(math.pi * i / m) * r) for k in range(n)] for i in range(1, m)] + [[(0, 0, 0.62)]]
    for i in range(m):
        for k in range(n):
            q = [rows[i][k % len(rows[i])], rows[i][(k + 1) % len(rows[i])], rows[i + 1][(k + 1) % len(rows[i + 1])], rows[i + 1][k % len(rows[i + 1])]]
            q = [p for j, p in enumerate(q) if p != q[j - 1]]
            s.face(q, ["#ffffff", "#eaf4ff", "#f6fbff"][(i * 2 + k) % 3], out=tuple(sum(p[j] for p in q) for j in range(3)))
    return out


# --- the rhino and the tank with a drill: the street is at -1.55 ---

GREEN, GREEN_LOW, GREEN_HIGH, STEEL, STEEL_LOW = "#98b56a", "#6c8650", "#bcd68c", "#b4bdca", "#8791a1"


@thing
def bot_rhino():
    """The tank, 7 m long with its drill and 3.6 m wide; the head of the rhino waits inside. Legs, tracks and wheels are in bot_hoof."""
    parts = []
    # --- the belly between the tracks ---
    c = Mason()
    hull(c, [(1.55, [(0, -0.98), (0.80, -0.98), (1.0, -0.70), (1.0, 0.0), (0, 0.06)]), (0.6, [(0, -1.05), (0.84, -1.05), (1.02, -0.75), (1.02, 0.10), (0, 0.16)]), (-1.6, [(0, -1.05), (0.84, -1.05), (1.02, -0.75), (1.02, 0.10), (0, 0.16)]),
             (-2.35, [(0, -0.80), (0.72, -0.80), (0.94, -0.55), (0.94, 0.04), (0, 0.08)])], lambda i, k: [BLACK, DARK, GREY, DARK][k])
    for k in range(5):
        bar(c, (-0.8, -1.06, 1.1 - 0.6 * k), (0.8, -1.06, 1.1 - 0.6 * k), 0.10, GREY)
    parts.append(("Hull", c, F(0, -0.45, -0.3)))

    # --- the plate behind: what one sees of it most of the time ---
    c = Mason()
    hull(c, [(-2.28, [(0, -0.86), (0.66, -0.86), (0.94, -0.56), (0.94, -0.10), (0.74, 0.12), (0, 0.16)]), (-2.50, [(0, -0.80), (0.58, -0.80), (0.80, -0.54), (0.80, -0.14), (0.62, 0.04), (0, 0.06)])], lambda i, k: [DARK, GREEN_LOW, GREEN, GREEN_HIGH, GREEN_HIGH][k], caps=GREEN)
    panel(c, [(-0.42, -0.10, -2.50), (0.42, -0.10, -2.50), (0.34, -0.42, -2.50), (-0.34, -0.42, -2.50)], 0.07, GREEN_HIGH, GREEN_LOW)
    for k in range(3):
        bar(c, (-0.24, -0.19 - 0.08 * k, -2.58), (0.24, -0.19 - 0.08 * k, -2.58), 0.045, BLACK)
    for s in (-1, 1):
        box(c, (s * 0.62, -0.26, -2.51), (0.18, 0.20, 0.06), "#ff5a3c", 0.02, kind="glow")
        c.at(F(s * 0.44, -0.62, -2.48), (math.pi / 2, 0, 0))
        c.lathe([(0.15, -0.10), (0.15, 0.12), (0.10, 0.12), (0.10, -0.06)][::-1], [BLACK, LIGHT, GREY], 10, caps=False)
        c.at()
    parts.append(("Rear", c, F(0, -0.35, -2.35)))

    # --- the slope in front with the collar of the drill: the chest ---
    c = Mason()
    hull(c, [(2.15, [(0, -1.08), (0.62, -1.08), (0.84, -0.82), (0.84, -0.20), (0.60, -0.02), (0, 0.0)]), (1.5, [(0, -1.10), (0.78, -1.10), (1.0, -0.80), (1.0, 0.0), (0.76, 0.22), (0, 0.24)]), (0.72, [(0, -0.9), (0.78, -0.9), (1.0, -0.70), (1.02, 0.20), (0.80, 0.42), (0, 0.44)])],
         lambda i, k: [DARK, GREEN_LOW, GREEN, GREEN_HIGH, GREEN][k])
    for s in (-1, 1):
        panel(c, [(s * 0.16, 0.08, 1.98), (s * 0.60, 0.05, 1.98), (s * 0.74, 0.43, 0.86), (s * 0.16, 0.46, 0.86)], 0.09, GREEN_HIGH, GREEN_LOW)
        box(c, (s * 0.38, 0.38, 1.25), (0.20, 0.08, 0.34), DARK, 0.02, turn=None)
    c.at(F(0, -0.54, 2.10), (math.pi / 2, 0, 0))
    c.lathe([(0.80, -0.20), (0.84, 0.14), (0.74, 0.22), (0.64, 0.10)], [DARK, STEEL_LOW, BLACK], 16, caps=False)
    c.at()
    for k in range(8):
        a = TAU * (k + 0.5) / 8
        box(c, (0.78 * math.cos(a), -0.54 + 0.78 * math.sin(a), 2.28), (0.10, 0.10, 0.08), LIGHT, 0.02)
    parts.append(("Glacis", c, F(0, -0.35, 1.45)))

    # --- the drill: the horn ---
    c = Mason()
    c.at(F(0, -0.54, 2.25), (math.pi / 2, 0, 0))
    n, long, r0 = 8, 2.15, 0.70
    rows, cols = [(0.30, -0.25), (0.52, -0.02)], [BLACK]
    for k in range(n):
        t, u = k / n, (k + 1) / n
        r, q = r0 * (1 - t) ** 0.9, r0 * (1 - u) ** 0.9
        rows += [(r, long * t + 0.02), (max(0.03, q * 0.86), long * (t * 0.25 + u * 0.75))]
        cols += [STEEL_LOW, STEEL if k % 2 else LIGHT]
    rows.append((0.0, long + 0.12))
    cols.append(LIGHT)
    c.lathe(rows, cols[:len(rows) - 1], 14, caps=False)
    c.at()
    for k in range(26):  # teeth along a screw show that it turns
        t = k / 27
        a, r = k * 0.72, r0 * (1 - t) ** 0.9 * 1.0
        x, u, z = r * math.cos(a), -0.54 + r * math.sin(a), 2.25 + long * t + 0.06
        w = 0.07 + 0.09 * (1 - t)
        tip = (x * 1.0 + math.cos(a) * w * 1.3, u + math.sin(a) * w * 1.3, z + w * 1.1)
        side = (-math.sin(a) * w * 0.8, math.cos(a) * w * 0.8)
        base = [(x + side[0], u + side[1], z), (x - side[0], u - side[1], z), (x * 0.9, u - (u + 0.54) * 0.1, z + w * 2.0)]
        mid = [(x + base[2][0]) / 2, (u + base[2][1]) / 2, z]
        for i in range(3):
            p, q = base[i], base[(i + 1) % 3]
            m = [(p[j] + q[j] + tip[j]) / 3 - mid[j] for j in range(3)]
            c.face([F(*p), F(*q), F(*tip)], STEEL_LOW if i else LIGHT, out=F(*m))
    parts.append(("Drill", c, F(0, -0.54, 2.25)))

    # --- three boxes over each track: shoulder, back, thigh ---
    def skirt(front, back, name, kind):
        def make(c, s):
            ring = lambda cut, low: [(s * 1.02, -0.34), (s * 1.02, 0.14), (s * (1.44 - cut * 0.5), 0.10 - cut * 0.3), (s * (1.80 - cut), -0.20 - cut * 0.5), (s * (1.80 - cut), low + 0.16), (s * (1.70 - cut), low), (s * (1.64 - cut), -0.34)]  # noqa: E731
            tone = lambda i, k: [DARK, GREEN, GREEN_HIGH, GREEN, GREEN_LOW, BLACK, DARK][k]  # noqa: E731
            if kind == "front":
                hull(c, [(front, ring(0.22, -0.62)), (front - 0.45, ring(0.0, -0.92)), (back, ring(0.0, -1.0))], tone, mirror=False, caps=GREEN)
                box(c, (s * 1.36, -0.24, front + 0.02), (0.52, 0.24, 0.16), DARK, 0.04)
                for k in (-1, 1):
                    box(c, (s * 1.36 + k * 0.12, -0.24, front + 0.10), (0.18, 0.15, 0.05), CYAN, 0.02, kind="glow")
            elif kind == "back":
                hull(c, [(front, ring(0.0, -1.0)), (back + 0.5, ring(0.0, -0.95)), (back, ring(0.20, -0.58))], tone, mirror=False, caps=GREEN_LOW)
            else:
                hull(c, [(front, ring(-0.04, -1.04)), (back, ring(-0.04, -1.04))], tone, mirror=False, caps=GREEN_LOW)
            m = (front + back) / 2
            panel(c, [(s * 1.84, -0.28, m + 0.42), (s * 1.84, -0.74, m + 0.34), (s * 1.84, -0.74, m - 0.34), (s * 1.84, -0.28, m - 0.42)], 0.08, GREEN_HIGH if kind == "mid" else GREEN, GREEN_LOW)
            panel(c, [(s * 1.10, 0.16, m + 0.34), (s * 1.38, 0.13, m + 0.34), (s * 1.38, 0.13, m - 0.34), (s * 1.10, 0.16, m - 0.34)], 0.06, GREY, DARK)
            for a in (m + 0.5, m - 0.5):
                box(c, (s * 1.81, -0.30, a), (0.05, 0.10, 0.10), LIGHT, 0.02)
            if kind == "mid":
                bar(c, (s * 1.89, -0.50, m + 0.22), (s * 1.89, -0.50, m - 0.22), 0.08, CYAN, "glow")
        return both(make, name, (1.4, -0.3, (front + back) / 2))
    parts += skirt(2.35, 0.86, "SkirtA", "front")
    parts += skirt(0.80, -0.74, "SkirtB", "mid")
    parts += skirt(-0.80, -2.50, "SkirtC", "back")

    # --- the deck behind in two halves, with a can on each: the back of the rhino ---
    def deck(c, s):
        x = lambda v: s * v  # noqa: E731
        hull(c, [(0.70, [(x(0.02), 0.10), (x(1.04), 0.10), (x(1.04), 0.24), (x(0.80), 0.44), (x(0.02), 0.46)]), (-1.5, [(x(0.02), 0.10), (x(1.06), 0.10), (x(1.06), 0.26), (x(0.82), 0.44), (x(0.02), 0.46)]), (-2.45, [(x(0.02), 0.0), (x(0.92), 0.0), (x(0.92), 0.14), (x(0.72), 0.26), (x(0.02), 0.28)])],
             lambda i, k: [DARK, GREEN_LOW, GREEN_HIGH, GREEN, DARK][k], mirror=False, caps=GREEN_LOW)
        for k in range(4):  # a grid over the engine
            bar(c, (x(0.16), 0.47 - 0.035 * k, -1.30 - 0.20 * k), (x(0.68), 0.46 - 0.035 * k, -1.30 - 0.20 * k), 0.08, BLACK)
        panel(c, [(x(0.14), 0.48, 0.5), (x(0.66), 0.48, 0.5), (x(0.66), 0.48, -0.2), (x(0.14), 0.48, -0.2)], 0.06, GREEN_HIGH, GREEN_LOW)
    parts += both(deck, "Deck", (0.5, 0.25, -0.9))

    def can(c, s):
        x = s * 1.22
        c.stick(F(x, 0.36, -1.02), F(x, 0.36, -2.10), 0.22, STEEL_LOW, 10)
        for a in (-1.12, -1.56, -2.0):
            c.stick(F(x, 0.36, a + 0.05), F(x, 0.36, a - 0.05), 0.25, STEEL if a == -1.56 else DARK, 10)
    parts += both(can, "Can", (1.22, 0.36, -1.56))

    # --- the turret: the hump over the shoulders ---
    c = Mason()
    c.at(F(0, 0.42, -0.35))
    c.lathe([(0.98, -0.06), (0.98, 0.14)], DARK, 16, caps=False)
    c.at()
    hull(c, [(0.95, [(0, 0.54), (0.44, 0.54), (0.60, 0.70), (0.46, 1.04), (0, 1.06)]), (0.35, [(0, 0.50), (0.94, 0.50), (1.16, 0.70), (0.82, 1.24), (0, 1.30)]), (-0.95, [(0, 0.50), (0.94, 0.50), (1.18, 0.72), (0.84, 1.26), (0, 1.32)]), (-1.60, [(0, 0.56), (0.60, 0.56), (0.80, 0.74), (0.58, 1.10), (0, 1.14)])],
         lambda i, k: [DARK, GREEN_LOW, GREEN, GREEN_HIGH if i == 1 else GREEN][k], caps=GREEN_LOW)
    box(c, (0, 0.80, 0.98), (0.70, 0.46, 0.36), DARK, 0.08)
    for s in (-1, 1):
        panel(c, [(s * 1.12, 0.80, 0.12), (s * 0.93, 1.12, 0.10), (s * 0.94, 1.13, -0.72), (s * 1.14, 0.81, -0.74)], 0.10, GREEN_HIGH, GREEN_LOW)
        panel(c, [(s * 0.36, 1.10, 0.80), (s * 0.10, 1.12, 0.80), (s * 0.10, 1.32, 0.36), (s * 0.56, 1.29, 0.36)], 0.06, GREEN_HIGH, GREEN_LOW)
        box(c, (s * 0.50, 1.33, -0.95), (0.30, 0.10, 0.30), GREY, 0.04)
    parts.append(("Turret", c, F(0, 0.5, -0.35)))
    c = Mason()
    c.stick(F(0.62, 1.2, -1.2), F(0.62, 2.35, -1.28), 0.022, BLACK, 5, 0.010)
    c.stick(F(0.62, 1.1, -1.2), F(0.62, 1.42, -1.22), 0.05, DARK, 7)
    parts.append(("Aerial", c, F(0.62, 1.15, -1.2)))
    c = Mason()
    c.stick(F(0, 0.82, 1.0), F(0, 0.82, 2.20), 0.15, STEEL_LOW, 10, 0.13)
    c.stick(F(0, 0.82, 1.05), F(0, 0.82, 1.62), 0.20, GREY, 10)
    c.at(F(0, 0.82, 2.10), (math.pi / 2, 0, 0))
    c.lathe([(0.15, -0.08), (0.21, -0.02), (0.21, 0.30), (0.13, 0.30), (0.12, 0.05)], [STEEL, STEEL, LIGHT, BLACK], 10, caps=False)
    c.at()
    parts.append(("Barrel", c, F(0, 0.82, 1.0)))
    c = Mason()
    c.at(F(0, 1.28, -0.35))
    c.lathe([(0.52, -0.05), (0.52, 0.10), (0.46, 0.26), (0.26, 0.34), (0.0, 0.35)], [GREEN_LOW, DARK, GREEN, GREEN_HIGH], 12, caps=False)
    c.at()
    for k in range(8):
        a = TAU * k / 8
        bar(c, (0.50 * math.cos(a - 0.2), 1.46, -0.35 + 0.50 * math.sin(a - 0.2)), (0.50 * math.cos(a + 0.2), 1.46, -0.35 + 0.50 * math.sin(a + 0.2)), 0.08, CYAN, "glow")
    parts.append(("Dome", c, F(0, 1.28, -0.35)))

    # --- what only the rhino shows: ribs, neck, head, ears, tail ---
    c = Mason()
    hull(c, [(1.2, [(0, -0.55), (0.45, -0.52), (0.74, -0.10), (0.70, 0.36), (0.42, 0.62), (0, 0.68)]), (0.2, [(0, -0.72), (0.56, -0.66), (0.92, -0.10), (0.86, 0.40), (0.50, 0.68), (0, 0.74)]), (-0.9, [(0, -0.64), (0.54, -0.60), (0.88, -0.10), (0.84, 0.40), (0.50, 0.66), (0, 0.72)]),
             (-1.7, [(0, -0.36), (0.40, -0.34), (0.66, 0.0), (0.62, 0.36), (0.36, 0.56), (0, 0.60)])], lambda i, k: [BLACK, GREY, DARK, GREY, GREEN][k])
    for s in (-1, 1):
        for k in range(5):
            a = 0.75 - 0.40 * k
            bar(c, (s * 0.60, -0.62, a), (s * 0.95, -0.10, a), 0.13, STEEL_LOW)
            bar(c, (s * 0.95, -0.12, a), (s * 0.90, 0.40, a), 0.13, STEEL_LOW if k != 2 else CYAN, "soft" if k != 2 else "glow")
    parts.append(("Ribs", c, F(0, 0, -0.2)))
    c = Mason()
    z = 0.0  # the neck runs ahead from 0
    hull(c, [(z + 0.85, [(0, -0.34), (0.30, -0.34), (0.44, -0.05), (0.40, 0.26), (0, 0.38)]), (z, [(0, -0.46), (0.42, -0.44), (0.62, -0.05), (0.56, 0.36), (0, 0.50)])], lambda i, k: [BLACK, DARK, GREY, DARK][k])
    for s in (-1, 1):
        c.stick(F(s * 0.56, -0.20, 0.0), F(s * 0.42, -0.24, 0.95), 0.07, STEEL, 7)
        c.stick(F(s * 0.52, 0.22, 0.0), F(s * 0.38, 0.20, 0.95), 0.07, STEEL, 7)
    panel(c, [(-0.34, 0.42, 0.78), (0.34, 0.42, 0.78), (0.50, 0.52, 0.05), (-0.50, 0.52, 0.05)], 0.12, GREEN, GREEN_LOW)
    parts.append(("Neck", c, (0, 0, 0)))
    c = Mason()  # the head runs ahead from 0, where the neck ends
    hull(c, [(1.62, [(0, -0.44), (0.20, -0.44), (0.32, -0.30), (0.28, -0.10), (0, -0.02)]), (1.35, [(0, -0.50), (0.30, -0.50), (0.43, -0.30), (0.38, -0.02), (0.18, 0.08), (0, 0.10)][:4] + [(0, 0.10)]),
             (0.85, [(0, -0.46), (0.30, -0.46), (0.42, -0.22), (0.38, 0.08), (0, 0.20)]), (0.45, [(0, -0.46), (0.36, -0.46), (0.52, -0.14), (0.46, 0.28), (0, 0.40)]), (-0.05, [(0, -0.40), (0.38, -0.40), (0.54, -0.05), (0.46, 0.38), (0, 0.50)]), (-0.30, [(0, -0.30), (0.30, -0.30), (0.42, 0.0), (0.36, 0.30), (0, 0.38)])],
         lambda i, k: [DARK, GREEN_LOW, GREEN, GREEN_HIGH if i in (1, 3) else GREEN][k], caps=GREEN_LOW)
    for s in (-1, 1):
        panel(c, [(s * 0.455, 0.02, 0.78), (s * 0.535, 0.10, 0.40), (s * 0.54, 0.0, 0.42), (s * 0.475, -0.05, 0.70)], 0.06, CYAN, kind="glow")  # an angry eye
        panel(c, [(s * 0.42, 0.10, 0.84), (s * 0.52, 0.19, 0.38), (s * 0.44, 0.33, 0.34), (s * 0.34, 0.20, 0.80)], 0.10, GREEN_LOW, DARK)  # its brow
        panel(c, [(s * 0.46, -0.16, 0.50), (s * 0.55, -0.10, 0.05), (s * 0.48, -0.36, 0.0), (s * 0.42, -0.40, 0.50)], 0.10, GREEN_HIGH, GREEN_LOW)
        box(c, (s * 0.25, -0.17, 1.58), (0.13, 0.13, 0.12), BLACK, 0.03)
    c.at(F(0, 0.24, 0.72), (0.5, 0, 0))
    c.lathe([(0.17, -0.08), (0.15, 0.06), (0.07, 0.30), (0.0, 0.50)], [STEEL_LOW, STEEL, LIGHT], 9, caps=False)
    c.at()
    c.at(F(0, 0.02, 1.22), (0.85, 0, 0))
    c.lathe([(0.34, -0.10), (0.36, 0.06), (0.28, 0.12)], [DARK, GREY], 12, caps=False)
    c.at()
    parts.append(("Head", c, (0, 0, 0)))
    c = Mason()
    hull(c, [(1.50, [(0, -0.60), (0.14, -0.60), (0.24, -0.50), (0.22, -0.42), (0, -0.42)]), (0.7, [(0, -0.70), (0.24, -0.70), (0.36, -0.54), (0.32, -0.42), (0, -0.42)]), (0.05, [(0, -0.60), (0.26, -0.60), (0.38, -0.46), (0.34, -0.34), (0, -0.34)])], lambda i, k: [DARK, GREY, GREEN_LOW, BLACK][k])
    parts.append(("Jaw", c, F(0, -0.40, 0.05)))

    def ear(c, s):
        hull(c, [(0.06, [(s * 0.30, 0.34), (s * 0.48, 0.34), (s * 0.66, 0.66), (s * 0.52, 0.92), (s * 0.34, 0.66)]), (-0.08, [(s * 0.30, 0.34), (s * 0.48, 0.34), (s * 0.66, 0.66), (s * 0.52, 0.92), (s * 0.34, 0.66)])], GREEN, mirror=False)
        panel(c, [(s * 0.37, 0.44, 0.10), (s * 0.46, 0.44, 0.10), (s * 0.58, 0.66, 0.09), (s * 0.51, 0.80, 0.09), (s * 0.41, 0.66, 0.10)], 0.04, DARK)
    parts += both(ear, "Ear", (0.40, 0.34, 0))
    c = Mason()
    c.stick(F(0, 0, 0), F(0, -0.50, -0.16), 0.07, DARK, 6, 0.05)
    c.stick(F(0, -0.48, -0.15), F(0, -0.85, -0.20), 0.05, GREEN, 6, 0.11)
    parts.append(("Tail", c, (0, 0, 0)))
    return parts


@thing
def bot_hoof():
    """The legs of the rhino (each piece runs ahead from its joint at 0, up is its front), a link of the track, a wheel under it, and the heap the tank pushes when it digs."""
    out = []

    def piece(name):
        c = Mason()
        out.append((name, c, (0, 0, 0)))
        return c
    a = piece("LegA")  # 0.85
    joint(a, (0, 0, 0), 0.28, 0.56)
    hull(a, [(0.02, [(0, -0.26), (0.24, -0.26), (0.34, 0), (0.24, 0.26), (0, 0.30)]), (0.40, [(0, -0.30), (0.28, -0.30), (0.40, 0), (0.28, 0.32), (0, 0.36)]), (0.72, [(0, -0.22), (0.20, -0.22), (0.29, 0), (0.20, 0.22), (0, 0.25)])], lambda i, k: [DARK, GREY, GREY, STEEL_LOW][k])
    for s in (-1, 1):
        a.stick(F(s * 0.33, 0.05, 0.25), F(s * 0.29, 0.03, 0.85), 0.06, LIGHT, 6)
    b = piece("LegB")  # 0.80
    joint(b, (0, 0, 0), 0.25, 0.62)
    hull(b, [(0.08, [(0, -0.20), (0.20, -0.20), (0.28, 0), (0.20, 0.22), (0, 0.26)]), (0.30, [(0, -0.27), (0.26, -0.27), (0.37, 0), (0.27, 0.30), (0, 0.36)]), (0.62, [(0, -0.22), (0.22, -0.22), (0.30, 0), (0.22, 0.24), (0, 0.28)]), (0.76, [(0, -0.14), (0.14, -0.14), (0.20, 0), (0.14, 0.14), (0, 0.16)])], lambda i, k: [GREEN_LOW, GREEN, GREEN, GREEN_HIGH if i == 1 else GREEN][k])
    panel(b, [(-0.13, 0.34, 0.18), (0.13, 0.34, 0.18), (0.14, 0.36, 0.42), (-0.14, 0.36, 0.42)], 0.09, GREEN_LOW, DARK)
    h = piece("Hoof")  # the ankle at 0, the ground at 0.34 ahead
    joint(h, (0, 0, 0), 0.19, 0.50)
    hull(h, [(0.0, [(0, -0.18), (0.18, -0.18), (0.26, 0), (0.18, 0.18), (0, 0.20)]), (0.18, [(0, -0.26), (0.26, -0.26), (0.36, 0), (0.28, 0.28), (0, 0.32)]), (0.34, [(0, -0.28), (0.28, -0.28), (0.38, 0), (0.30, 0.32), (0, 0.36)])], lambda i, k: [DARK, GREEN_LOW, GREEN, GREEN_HIGH][k])
    for k in (-1, 0, 1):
        box(h, (k * 0.21, 0.27 - 0.05 * abs(k), 0.25), (0.19, 0.22, 0.19), STEEL if k else LIGHT, 0.05)
    t = piece("Link")  # lies flat, runs ahead, outside is up
    box(t, (0, 0, 0), (0.58, 0.09, 0.27), DARK, 0.0)
    box(t, (0, 0.06, 0), (0.60, 0.07, 0.10), GREY, 0.0)
    for s in (-1, 1):
        box(t, (s * 0.24, 0.03, 0.14), (0.08, 0.10, 0.10), STEEL_LOW, 0.0)
    w = piece("Roller")
    from mathutils import Matrix
    w.m = Matrix.Rotation(math.pi / 2, 4, "Y")
    w.lathe([(0.0, -0.22), (0.14, -0.22), (0.18, -0.14), (0.36, -0.18), (0.42, -0.14), (0.42, 0.14), (0.36, 0.18), (0.18, 0.14), (0.14, 0.22), (0.0, 0.22)], [LIGHT, GREY, STEEL_LOW, DARK, BLACK, DARK, STEEL_LOW, GREY, LIGHT], 12, caps=False)
    w.m = Matrix.Identity(4)
    for k in range(5):
        an = TAU * k / 5
        for s in (-1, 1):
            box(w, (s * 0.17, 0.26 * math.cos(an), 0.26 * math.sin(an)), (0.05, 0.10, 0.10), BLACK, 0.0)
    m = piece("Mound")  # broken street and snow, 2.6 m round and 0.9 high
    import random
    luck = random.Random(7)
    n = 13
    ring = lambda r, h, j: [(r * (0.86 + 0.28 * luck.random()) * math.cos(TAU * (k + j) / n), r * 1.15 * (0.86 + 0.28 * luck.random()) * math.sin(TAU * (k + j) / n), h * (0.75 + 0.5 * luck.random())) for k in range(n)]  # noqa: E731
    rows = [ring(2.7, -0.10, 0), ring(2.0, 0.42, 0.5), ring(1.35, 0.85, 0), ring(0.9, 0.62, 0.5)]
    for i in range(3):
        for k in range(n):
            k2 = (k + 1) % n
            q = (rows[i][k], rows[i][k2], rows[i + 1][k2], rows[i + 1][k])
            for tri in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                col = luck.choice(["#f4f9ff", "#e6effa", "#ffffff"] if i != 1 else ["#9aa6bd", "#8792ab", "#e9f1fb", "#b59a80"])
                m.face(list(tri), col, out=(tri[0][0], tri[0][1], 2.0))
    for k in range(9):
        an, r = TAU * k / 9 + 0.2, 1.5 + 0.8 * luck.random()
        m.box((r * math.cos(an), r * 1.1 * math.sin(an), 0.55), (0.5, 0.42, 0.26), luck.choice(["#8792ab", "#a3aec4", "#b59a80"]), 0.03, turn=(luck.random() * 1.2 - 0.6, luck.random() * 1.2 - 0.6, an))
    return out


# --- the shark and the hovercraft: the ground is at -1.05 ---

TEAL, TEAL_LOW, TEAL_HIGH, WHITE, WHITE_LOW = "#4fd6d3", "#2fa5ab", "#9df2ea", "#ffffff", "#dfe7ef"
RUBBER, RUBBER_HIGH, RED_IN = "#5d6678", "#7a8498", "#c2505c"


def skirt_path(s):
    """Half of the way round the cushion, from the middle in front to the middle behind."""
    wide, long, r = 1.85, 3.15, 1.15
    p = [(0.0, long), (s * (wide - r) * 0.5, long)]
    p += [(s * (wide - r + r * math.sin(a)), long - r + r * math.cos(a)) for a in [math.pi / 2 * k / 5 for k in range(6)]]
    p += [(s * wide, z) for z in (1.2, 0.4, -0.4, -1.2)]
    p += [(s * (wide - r + r * math.cos(a)), -long + r - r * math.sin(a)) for a in [math.pi / 2 * k / 5 for k in range(6)]]
    p += [(s * (wide - r) * 0.5, -long), (0.0, -long)]
    return p


@thing
def bot_shark():
    """The hovercraft, 7.1 m long and 4.5 m wide. The pieces of the shark itself are in bot_fin."""
    parts = []
    # --- the black cushion in six pieces, each in fat rolls ---
    for s in (-1, 1):
        path = skirt_path(s)
        for name, a, b in (("SkirtA", 0, 7), ("SkirtB", 7, 12), ("SkirtC", 12, 19)):
            c = Mason()
            some = path[a:b + 1] if b + 1 <= len(path) else path[a:]
            pts, rad = [], []
            for i in range(len(some) - 1):
                (x0, z0), (x1, z1) = some[i], some[i + 1]
                for t, r in ((0.0, 0.29), (0.14, 0.43), (0.86, 0.43)):
                    pts.append(F(x0 + (x1 - x0) * t, -0.64, z0 + (z1 - z0) * t))
                    rad.append(r)
            pts.append(F(some[-1][0], -0.64, some[-1][1]))
            rad.append(0.29)
            c.tube(pts, rad, RUBBER, 9, caps=True)
            mid = some[len(some) // 2]
            parts.append((name + ("L" if s < 0 else "R"), c, F(mid[0], -0.64, mid[1])))

    # --- the hull: a flat dark floor with a teal line round it ---
    c = Mason()
    outline = [(0.9, 2.95), (1.55, 2.35), (1.78, 1.5), (1.78, -2.2), (1.35, -2.95)]
    ring = outline + [(-x, z) for x, z in reversed(outline)]
    for lo, hi, col, k in ((-0.62, -0.28, DARK, 1.0), (-0.28, -0.14, TEAL, 1.035)):
        for i in range(len(ring)):
            a, b = ring[i], ring[(i + 1) % len(ring)]
            c.face([F(a[0] * k, lo, a[1] * k), F(b[0] * k, lo, b[1] * k), F(b[0] * k, hi, b[1] * k), F(a[0] * k, hi, a[1] * k)], col, out=F(a[0] + b[0], 0, a[1] + b[1]))
        c.face([F(x * k, hi, z * k) for x, z in ring], DARK if k == 1.0 else TEAL_LOW, out=F(0, 1, 0))
    parts.append(("Hull", c, F(0, -0.4, 0)))

    # --- three white decks on each side: cheeks, flanks and thighs of the shark ---
    def deck_a(c, s):
        x = lambda v: s * v  # noqa: E731
        hull(c, [(2.90, [(x(0.34), -0.20), (x(1.00), -0.20), (x(0.98), -0.10), (x(0.40), -0.06)]), (2.30, [(x(0.40), -0.20), (x(1.56), -0.20), (x(1.50), 0.02), (x(0.52), 0.14)]), (1.00, [(x(0.50), -0.20), (x(1.76), -0.20), (x(1.66), 0.12), (x(0.62), 0.32)])],
             lambda i, k: [DARK, WHITE_LOW, WHITE, WHITE_LOW][k], mirror=False, caps=WHITE_LOW)
        panel(c, [(x(0.78), 0.15, 2.10), (x(1.34), 0.09, 2.10), (x(1.48), 0.21, 1.30), (x(0.84), 0.33, 1.30)], 0.06, GREY, DARK)
        bar(c, (x(0.62), -0.10, 2.90), (x(1.06), -0.13, 2.76), 0.10, CYAN, "glow", 0.12)
        bar(c, (x(1.10), -0.11, 2.72), (x(1.42), -0.08, 2.40), 0.10, CYAN, "glow", 0.12)
        for a, b in ((1.95, 1.45),):
            c.stick(F(x(1.52), 0.06, a), F(x(1.54), 0.26, a - 0.08), 0.03, DARK, 5)
            c.stick(F(x(1.56), 0.10, b), F(x(1.56), 0.28, b + 0.08), 0.03, DARK, 5)
            c.stick(F(x(1.54), 0.26, a - 0.08), F(x(1.56), 0.28, b + 0.08), 0.03, DARK, 5)
    parts += both(deck_a, "DeckA", (1.1, 0.0, 1.9))

    def deck_b(c, s):
        x = lambda v: s * v  # noqa: E731
        hull(c, [(0.94, [(x(0.50), -0.20), (x(1.76), -0.20), (x(1.66), 0.12), (x(0.62), 0.30)]), (-0.94, [(x(0.50), -0.20), (x(1.76), -0.20), (x(1.66), 0.12), (x(0.62), 0.30)])], lambda i, k: [DARK, WHITE_LOW, WHITE, WHITE_LOW][k], mirror=False, caps=WHITE_LOW)
        for a in (0.42, -0.42):
            box(c, (x(1.70), -0.04, a), (0.08, 0.14, 0.30), TEAL if a > 0 else DARK, 0.02)
    parts += both(deck_b, "DeckB", (1.1, 0.0, 0.0))

    def deck_c(c, s):
        x = lambda v: s * v  # noqa: E731
        hull(c, [(-1.00, [(x(0.50), -0.20), (x(1.76), -0.20), (x(1.66), 0.12), (x(0.62), 0.30)]), (-2.30, [(x(0.40), -0.20), (x(1.72), -0.20), (x(1.60), 0.10), (x(0.50), 0.24)]), (-2.88, [(x(0.10), -0.20), (x(1.34), -0.20), (x(1.26), 0.02), (x(0.10), 0.10)])],
             lambda i, k: [DARK, WHITE_LOW, WHITE, WHITE_LOW][k], mirror=False, caps=WHITE)
        bar(c, (x(0.72), -0.05, -2.90), (x(1.16), -0.07, -2.90), 0.10, CYAN, "glow", 0.12)
        for k in range(3):
            bar(c, (x(0.16), 0.02 - 0.08 * k, -2.91), (x(0.54), 0.02 - 0.08 * k, -2.91), 0.05, BLACK)
        box(c, (x(1.71), -0.04, -1.5), (0.08, 0.14, 0.5), CYAN, 0.02, kind="glow")
        # the foot of the fan
        box(c, (x(0.98), 0.24, -2.10), (0.52, 0.14, 0.60), DARK, 0.04)
    parts += both(deck_c, "DeckC", (1.0, 0.0, -1.9))

    def mast(c, s):
        x = lambda v: s * v  # noqa: E731
        for k in (-1, 1):
            c.stick(F(x(0.98) + k * 0.18, 0.25, -1.95), F(x(0.98) + k * 0.10, 0.72, -2.10), 0.07, GREY, 6)
            c.stick(F(x(0.98) + k * 0.18, 0.25, -2.30), F(x(0.98) + k * 0.10, 0.72, -2.15), 0.06, DARK, 6)
    parts += both(mast, "Mast", (0.98, 0.25, -2.1))

    # --- the fans: on the shark the turbines at its sides ---
    def fan(c, s):
        x = s * 0.98
        c.at(F(x, 1.34, -2.12), (math.pi / 2, 0, 0))
        c.lathe([(0.74, 0.22), (0.80, 0.30), (0.92, 0.26), (0.95, 0.10), (0.93, -0.18), (0.86, -0.26), (0.78, -0.20), (0.76, 0.0), (0.74, 0.22)][::-1], [WHITE, TEAL, TEAL, WHITE, LIGHT, GREY, GREY, GREY], 18, caps=False)
        c.at()
        for k in range(3):
            a = math.pi * (0.5 + 2 * k / 3) if k else math.pi / 2
            px, pu = x + 0.95 * math.cos(a), 1.34 + 0.95 * math.sin(a)
            box(c, (px, pu, -2.12), (0.26, 0.26, 0.36), TEAL_LOW, 0.05, turn=None)
            box(c, (px + 0.10 * math.cos(a), pu + 0.10 * math.sin(a), -2.12), (0.14, 0.14, 0.20), CYAN if k else ORANGE, 0.02, kind="glow" if k else "soft")
        for a in (0.9, 2.2):
            c.stick(F(x + 0.96 * math.cos(a), 1.34 + 0.96 * math.sin(a), -1.92), F(x + 0.96 * math.cos(a), 1.34 + 0.96 * math.sin(a), -2.34), 0.05, ORANGE, 6)
        for k in range(3):  # what holds the hub, behind
            a = TAU * k / 3 + 0.5
            bar(c, (x + 0.1 * math.cos(a), 1.34 + 0.1 * math.sin(a), -2.34), (x + 0.80 * math.cos(a), 1.34 + 0.80 * math.sin(a), -2.34), 0.07, GREY)
    parts += both(fan, "Fan", (0.98, 1.34, -2.12))

    # --- the cabin ---
    c = Mason()
    hull(c, [(1.95, [(0, -0.10), (0.44, -0.10), (0.40, 0.10), (0, 0.14)]), (0.95, [(0, -0.10), (0.62, -0.10), (0.58, 0.26), (0, 0.34)]), (0.90, [(0, -0.10), (0.66, -0.10), (0.60, 0.30), (0, 0.38)]), (-0.30, [(0, -0.10), (0.70, -0.10), (0.62, 0.60), (0, 0.76)]), (-1.20, [(0, -0.10), (0.66, -0.10), (0.58, 0.52), (0, 0.66)]), (-1.75, [(0, -0.10), (0.52, -0.10), (0.44, 0.26), (0, 0.32)])],
         lambda i, k: [DARK, WHITE_LOW, WHITE if i != 4 else TEAL][k], caps=WHITE)
    for k in (-1, 1):
        box(c, (k * 0.22, 0.10, 1.86), (0.24, 0.16, 0.16), TEAL_LOW, 0.03)
        box(c, (k * 0.67, 0.22, -0.66), (0.16, 0.26, 0.46), GREY, 0.05)
        bar(c, (k * 0.76, 0.22, -0.46), (k * 0.76, 0.22, -0.86), 0.16, BLACK)
    panel(c, [(-0.30, 0.79, -0.42), (0.30, 0.79, -0.42), (0.28, 0.73, -0.95), (-0.28, 0.73, -0.95)], 0.07, WHITE, WHITE_LOW)
    parts.append(("Cabin", c, F(0, 0.2, 0.0)))
    c = Mason()  # a teal frame with dark glass
    hull(c, [(1.60, [(0, 0.16), (0.36, 0.14), (0.30, 0.20), (0, 0.24)]), (0.85, [(0, 0.30), (0.58, 0.26), (0.44, 0.62), (0, 0.70)]), (-0.15, [(0, 0.60), (0.64, 0.50), (0.48, 0.84), (0, 0.90)])], lambda i, k: [TEAL_LOW, TEAL, TEAL][k], caps=TEAL)
    for k in (-1, 1):
        panel(c, [(k * 0.05, 0.28, 1.50), (k * 0.27, 0.25, 1.50), (k * 0.40, 0.66, 0.84), (k * 0.05, 0.73, 0.84)], 0.05, "#3d5566")
        panel(c, [(k * 0.05, 0.75, 0.76), (k * 0.40, 0.68, 0.76), (k * 0.43, 0.88, 0.0), (k * 0.05, 0.93, 0.0)], 0.05, "#4b687c")
        panel(c, [(k * 0.38, 0.28, 1.28), (k * 0.56, 0.34, 0.80), (k * 0.47, 0.60, 0.80), (k * 0.37, 0.36, 1.28)], 0.05, "#3d5566")
        panel(c, [(k * 0.60, 0.36, 0.72), (k * 0.66, 0.56, 0.0), (k * 0.51, 0.80, 0.0), (k * 0.48, 0.60, 0.72)], 0.05, "#3d5566")
    parts.append(("Glass", c, F(0, 0.45, 0.6)))

    # --- the saddle of the back: two teal plates on the decks ---
    def saddle(c, s):
        x = lambda v: s * v  # noqa: E731
        panel(c, [(x(0.76), 0.32, 0.74), (x(1.56), 0.18, 0.74), (x(1.56), 0.18, -0.74), (x(0.76), 0.32, -0.74)], 0.10, TEAL_HIGH, TEAL_LOW)
        panel(c, [(x(0.90), 0.36, 0.56), (x(1.42), 0.27, 0.56), (x(1.42), 0.27, -0.56), (x(0.90), 0.36, -0.56)], 0.06, TEAL, TEAL_LOW)
        for a in (0.60, -0.60):
            bar(c, (x(0.95), 0.40, a), (x(1.38), 0.32, a), 0.05, DARK)
    parts += both(saddle, "Saddle", (1.16, 0.26, 0.0))

    # --- the fins: lying on the decks they are spoilers ---
    c = Mason()  # the one on the back, laid behind the glass
    hull(c, [(0.75, [(-0.03, 0.0), (0.03, 0.0), (0.03, 0.02), (-0.03, 0.02)]), (0.15, [(-0.10, 0.0), (0.10, 0.0), (0.06, 0.62), (-0.06, 0.62)]), (-0.45, [(-0.10, 0.0), (0.10, 0.0), (0.04, 1.20), (-0.04, 1.20)]), (-0.72, [(-0.05, 0.0), (0.05, 0.0), (0.02, 1.34), (-0.02, 1.34)])],
         lambda i, k: [DARK, TEAL, TEAL_HIGH, TEAL][k], mirror=False, caps=TEAL_LOW)
    hull(c, [(-0.28, [(-0.065, 0.96), (0.065, 0.96), (0.055, 1.04), (-0.055, 1.04)]), (-0.45, [(-0.065, 0.96), (0.065, 0.96), (0.050, 1.22), (-0.050, 1.22)]), (-0.74, [(-0.05, 0.96), (0.05, 0.96), (0.03, 1.36), (-0.03, 1.36)])], WHITE, mirror=False)
    parts.append(("Dorsal", c, (0, 0, 0)))

    def pectoral(c, s):
        x = lambda v: s * v  # noqa: E731
        panel(c, [(x(0.0), 0, 0.55), (x(0.75), -0.02, 0.28), (x(1.30), -0.04, -0.22), (x(1.30), -0.04, -0.50), (x(0.0), 0, -0.45)], 0.13, TEAL, TEAL_LOW, under=WHITE_LOW)
        panel(c, [(x(1.24), -0.04, -0.15), (x(1.80), -0.06, -0.72), (x(1.76), -0.06, -0.84), (x(1.24), -0.04, -0.54)], 0.11, WHITE, WHITE_LOW)
        bar(c, (x(0.12), 0.09, 0.10), (x(1.16), 0.05, -0.26), 0.07, TEAL_HIGH)
        c.stick(F(x(-0.08), 0, 0.30), F(x(-0.08), 0, -0.30), 0.14, DARK, 8)
    parts += both(pectoral, "Pec", (0, 0, 0))
    return parts


def tooth(c, x, u, z, size, down, tilt=0.0):
    tip = (x + tilt, u + (-size if down else size), z + size * 0.15)
    w = size * 0.42
    base = [(x - w * 0.5, u, z - w), (x + w * 0.5, u, z - w), (x + w * 0.5, u, z + w), (x - w * 0.5, u, z + w)]
    for i in range(4):
        p, q = base[i], base[(i + 1) % 4]
        out = [(p[j] + q[j]) / 2 - (x, u, z)[j] for j in range(3)]
        c.face([F(*p), F(*q), F(*tip)], "#ffffff", out=F(*out))


@thing
def bot_fin():
    """The shark in pieces, each from its joint at 0 (the head runs ahead, the rest behind), the blades of a fan, and the wave the hovercraft sends out."""
    out = []

    def piece(name):
        c = Mason()
        out.append((name, c, (0, 0, 0)))
        return c
    skin = lambda i, k: [WHITE, WHITE, WHITE_LOW, TEAL, TEAL, TEAL_HIGH][k]  # noqa: E731
    h = piece("Skull")
    row = lambda z, w, lo, hi: (z, [(0, lo), (w * 0.72, lo), (w, lo + (hi - lo) * 0.22), (w * 0.97, lo + (hi - lo) * 0.46), (w * 0.62, lo + (hi - lo) * 0.86), (0, hi)])  # noqa: E731
    hull(h, [row(2.62, 0.10, -0.06, 0.06), row(2.40, 0.34, -0.14, 0.18), row(1.85, 0.60, -0.20, 0.38), row(1.10, 0.78, -0.24, 0.60), row(0.45, 0.86, -0.26, 0.76), row(-0.05, 0.86, -0.26, 0.82)],
         lambda i, k: [RED_IN, WHITE, WHITE, TEAL, TEAL, TEAL_HIGH if i != 3 else TEAL][k], caps=TEAL_LOW)
    hull(h, [(0.66, [(0, -0.66), (0.50, -0.62), (0.80, -0.26), (0, -0.24)]), (-0.05, [(0, -0.84), (0.52, -0.78), (0.86, -0.26), (0, -0.24)])], lambda i, k: [WHITE_LOW, WHITE, RED_IN][k], caps=RED_IN)
    for s in (-1, 1):
        panel(h, [(s * 0.66, 0.16, 1.62), (s * 0.80, 0.25, 1.02), (s * 0.82, 0.13, 1.06), (s * 0.71, 0.08, 1.48)], 0.07, CYAN, kind="glow")
        panel(h, [(s * 0.58, 0.24, 1.72), (s * 0.77, 0.36, 0.92), (s * 0.66, 0.46, 0.90), (s * 0.50, 0.30, 1.66)], 0.11, TEAL_LOW, DARK)
        for k in range(4):  # gills
            z = 0.50 - 0.17 * k
            bar(h, (s * 0.86, 0.22, z + 0.05), (s * 0.90, -0.24, z - 0.07), 0.07, BLACK)
        box(h, (s * 0.30, -0.02, 2.36), (0.09, 0.07, 0.12), BLACK, 0.02)
        for k in range(9):
            z = 2.30 - 0.17 * k
            w = [0.34, 0.42, 0.47, 0.53, 0.58, 0.62, 0.65, 0.68, 0.70][k] * 0.86
            tooth(h, s * w, -0.15 - 0.012 * k, z, 0.19 if k % 2 else 0.24, True)
        panel(h, [(s * 0.12, 0.44, 1.66), (s * 0.40, 0.35, 1.66), (s * 0.52, 0.66, 0.66), (s * 0.12, 0.76, 0.66)], 0.05, TEAL_HIGH, TEAL_LOW)
    j = piece("Jaw")  # from its hinge ahead
    hull(j, [(1.52, [(0, -0.20), (0.20, -0.20), (0.30, -0.06), (0, -0.05)]), (1.10, [(0, -0.28), (0.34, -0.26), (0.50, -0.03), (0, -0.05)]), (0.45, [(0, -0.36), (0.44, -0.33), (0.66, -0.01), (0, -0.06)]), (-0.08, [(0, -0.38), (0.48, -0.35), (0.74, 0.02), (0, -0.06)])], lambda i, k: [WHITE_LOW, WHITE, RED_IN][k], caps=WHITE)
    for s in (-1, 1):
        joint(j, (s * 0.72, -0.04, 0.0), 0.12, 0.12)
        for k in range(7):
            tooth(j, s * [0.20, 0.30, 0.38, 0.44, 0.50, 0.55, 0.58][k], -0.05, 1.42 - 0.18 * k, 0.17 if k % 2 else 0.21, False)
    b = piece("Body")  # the middle: from 1.0 ahead to 0.9 behind
    ring = lambda z, w, lo, hi: (z, [(0, lo), (w * 0.60, lo + 0.07), (w * 0.98, lo * 0.35), (w, 0.10), (w * 0.68, hi * 0.74), (0, hi)])  # noqa: E731
    hull(b, [ring(1.02, 0.84, -0.84, 0.82), ring(0.4, 0.92, -0.90, 0.90), ring(-0.35, 0.90, -0.86, 0.88), ring(-0.95, 0.80, -0.76, 0.78)], skin, caps=DARK)
    for z in (0.98, -0.90):
        hull(b, [ring(z + 0.05, 0.90, -0.88, 0.87), ring(z - 0.05, 0.90, -0.88, 0.87)], DARK)
    for s in (-1, 1):
        for k in range(3):
            bar(b, (s * 0.93, -0.06, 0.55 - 0.42 * k), (s * 0.93, -0.06, 0.25 - 0.42 * k), 0.07, CYAN if k == 1 else DARK, "glow" if k == 1 else "soft")
    for z in (0.30, -0.45):  # lights along the back
        for s in (-1, 1):
            bar(b, (s * 0.16, 0.90, z + 0.16), (s * 0.16, 0.90, z - 0.16), 0.08, CYAN, "glow")
    r = piece("Rear")  # from 0 to 1.6 behind
    hull(r, [ring(0.05, 0.79, -0.74, 0.76), ring(-0.75, 0.62, -0.55, 0.60), ring(-1.55, 0.40, -0.34, 0.40)], skin, caps=DARK)
    hull(r, [ring(-0.72, 0.67, -0.59, 0.64), ring(-0.80, 0.66, -0.58, 0.63)], DARK)
    for s in (-1, 1):
        panel(r, [(s * 0.45, -0.38, -0.55), (s * 0.95, -0.66, -1.02), (s * 0.90, -0.66, -1.20), (s * 0.36, -0.34, -1.05)], 0.09, TEAL, TEAL_LOW)
    panel(r, [(0.0, 0.50, -0.85), (0.0, 0.92, -1.25), (0.0, 0.88, -1.40), (0.0, 0.40, -1.35)], 0.09, TEAL, TEAL_LOW)
    for s in (-1, 1):
        bar(r, (s * 0.40, 0.44, -0.12), (s * 0.31, 0.34, -0.62), 0.08, CYAN, "glow")
        bar(r, (s * 0.28, 0.32, -0.90), (s * 0.20, 0.25, -1.40), 0.07, CYAN, "glow")
    t = piece("Stem")  # from 0 to 1.1 behind
    hull(t, [ring(0.05, 0.39, -0.33, 0.39), ring(-0.55, 0.24, -0.22, 0.28), ring(-1.10, 0.13, -0.15, 0.20)], skin, caps=DARK)
    joint(t, (0, 0.02, 0.0), 0.20, 0.72)
    f = piece("Tail")  # a great sickle
    joint(f, (0, 0, 0), 0.15, 0.30)
    for up in (1, -1):
        k = 1.0 if up > 0 else 0.68
        hull(f, [(0.20, [(-0.07, 0.0), (0.07, 0.0), (0.05, up * 0.12), (-0.05, up * 0.12)]), (-0.15, [(-0.10, 0.0), (0.10, 0.0), (0.07, up * 0.75 * k), (-0.07, up * 0.75 * k)]), (-0.52, [(-0.09, up * 0.18), (0.09, up * 0.18), (0.05, up * 1.35 * k), (-0.05, up * 1.35 * k)]), (-0.86, [(-0.03, up * 1.18 * k), (0.03, up * 1.18 * k), (0.02, up * 1.78 * k), (-0.02, up * 1.78 * k)])],
             lambda i, q: [TEAL_LOW, TEAL, TEAL_HIGH, TEAL][q], mirror=False, caps=TEAL)
        bar(f, (0.0, up * 0.30 * k, -0.50), (0.0, up * 1.20 * k, -0.84), 0.07, CYAN, "glow", 0.16)
    w = piece("Blades")  # turned about the way ahead
    w.at((0, 0, 0), (math.pi / 2, 0, 0))
    w.lathe([(0.0, 0.34), (0.10, 0.28), (0.20, 0.10), (0.22, -0.12), (0.12, -0.22), (0.0, -0.24)][::-1], [DARK, GREY, LIGHT, WHITE, WHITE], 10, caps=False)
    w.at()
    for k in range(7):
        a = TAU * k / 7
        co, si = math.cos(a), math.sin(a)
        p = lambda r_, side, z: (r_ * co - side * si, r_ * si + side * co, z)  # noqa: E731
        for flip in (1, -1):
            w.face([F(*p(0.16, -0.06, 0.10)), F(*p(0.16, 0.06, -0.10)), F(*p(0.73, 0.15, -0.08)), F(*p(0.73, -0.12, 0.10))], LIGHT if k % 2 else GREY, out=F(0.0 * co, 0, flip))
    m = piece("Crest")  # a breaking wave 8 m wide and 2.4 m high that runs ahead
    prof = [(-2.6, 0.0), (-1.5, 0.75), (-0.6, 1.65), (0.15, 2.25), (0.85, 2.35), (1.25, 1.95), (1.05, 1.60), (0.55, 1.35), (0.30, 0.80), (0.75, 0.0)]
    cols = ["#3fa9f0", "#4fb6f5", "#74cdfa", "#d8f4ff", "#ffffff", "#ffffff", "#8fdcff", "#3aa2ec", "#2b8be0"]
    n = 12
    rows = []
    for i in range(n + 1):
        u = i / n * 2 - 1
        k = max(0.10, (1 - u * u) ** 0.55) * (1 + 0.07 * math.sin(i * 2.3))
        rows.append([(4.0 * u, y * k, z * (0.55 + 0.45 * k) - 1.1 * u * u) for z, y in prof])
    for i in range(n):
        for q in range(len(prof) - 1):
            quad = [rows[i][q], rows[i + 1][q], rows[i + 1][q + 1], rows[i][q + 1]]
            dz, dy = prof[q + 1][0] - prof[q][0], prof[q + 1][1] - prof[q][1]
            m.face([F(*v) for v in quad], cols[q], out=F(0, dz, -dy))
    for i in range(1, n):  # foam on the edge
        x, y, z = rows[i][4]
        m.ball(F(x, y + 0.05, z + 0.15), 0.26 + 0.08 * math.sin(i * 1.9), "#ffffff", 6, 4)
    return out


# --- the tiger and the motorcycle: the ground is at -1.25 ---

INK, INK_LOW, INK_HIGH = "#5a6377", "#434a5b", "#7f8aa1"
AMBER, AMBER_HOT, AMBER_LOW = "#ff8f2e", "#ffb347", "#e06a1c"
AXLE_F, AXLE_B = (0, -0.43, 1.80), (0, -0.43, -1.62)


def blade(c, root, tip, wide, thick=0.07):
    """A blade of light from the root to the tip (x, up, ahead); it is as wide as said in the plane of up and ahead."""
    from mathutils import Vector
    a, b = Vector(root), Vector(tip)
    d = (b - a).normalized()
    n = Vector((-1, 0, 0)) if abs(d.x) < 0.9 else Vector((0, 1, 0))
    u = d.cross(n).normalized() * wide / 2
    pts = [a - u, a + u, a + (b - a) * 0.80 + u, b + u * 0.2, a + (b - a) * 0.66 - u]
    panel(c, [tuple(p) for p in pts], thick, AMBER_HOT, AMBER, kind="glow", under=AMBER_HOT)


@thing
def bot_tiger():
    """The motorcycle, 5.1 m long. Its wheels are made of two halves each: on the tiger they are the round joints of the shoulders and hips."""
    parts = []
    from mathutils import Matrix

    def wheel(at):
        def make(c, s):
            old = c.m
            c.m = c.m @ Matrix.Translation(F(s * 0.01, at[1], at[2])) @ Matrix.Rotation(math.pi / 2, 4, "Y")
            shape = [(0.0, 0.0), (0.80, 0.0), (0.82, 0.06), (0.78, 0.17), (0.66, 0.235), (0.60, 0.22), (0.57, 0.14), (0.22, 0.15), (0.20, 0.27), (0.0, 0.28)]
            cols = [INK_LOW, "#4a5160", "#4a5160", "#565e70", INK_HIGH, INK_LOW, INK_LOW, INK_HIGH, AMBER]
            prof = [(r, s * z) for r, z in shape]
            c.lathe(prof if s > 0 else prof[::-1], cols if s > 0 else cols[::-1], 20, caps=False)
            ring = [(0.66, s * 0.245), (0.55, s * 0.20)]
            c.lathe(ring if s > 0 else ring[::-1], AMBER_HOT, 20, caps=False, kind="glow")
            c.m = old
            for k in range(5):
                a = TAU * k / 5
                bar(c, (s * 0.18, at[1] + 0.16 * math.sin(a), at[2] + 0.16 * math.cos(a)), (s * 0.18, at[1] + 0.56 * math.sin(a + 0.25), at[2] + 0.56 * math.cos(a + 0.25)), 0.11, INK_HIGH, tall=0.08)
            for k in range(10):  # the tread
                a = TAU * k / 10
                bar(c, (s * 0.02, at[1] + 0.825 * math.sin(a), at[2] + 0.825 * math.cos(a)), (s * 0.15, at[1] + 0.80 * math.sin(a + 0.12), at[2] + 0.80 * math.cos(a + 0.12)), 0.05, INK)
        return make
    parts += both(wheel(AXLE_F), "WheelF", AXLE_F)
    parts += both(wheel(AXLE_B), "WheelB", AXLE_B)

    def fork(c, s):
        x = s * 0.34
        c.stick(F(x, 0.62, 1.16), F(x, 0.05, 1.55), 0.085, AMBER_LOW, 8)
        c.stick(F(x, 0.10, 1.51), F(x, -0.43, 1.80), 0.11, INK_HIGH, 8)
        joint(c, (x, -0.43, 1.80), 0.15, 0.12, INK, AMBER)
        box(c, (x, -0.28, 1.70), (0.10, 0.22, 0.34), INK_LOW, 0.03)
    parts += both(fork, "Fork", (0.34, 0.3, 1.4))

    def arm(c, s):
        x = s * 0.36
        hull(c, [(-0.55, [(x - 0.07, -0.42), (x + 0.07, -0.42), (x + 0.07, -0.08), (x - 0.07, -0.08)]), (-1.30, [(x - 0.06, -0.50), (x + 0.06, -0.50), (x + 0.06, -0.22), (x - 0.06, -0.22)]), (-1.80, [(x - 0.05, -0.54), (x + 0.05, -0.54), (x + 0.05, -0.34), (x - 0.05, -0.34)])], INK_HIGH, mirror=False)
        joint(c, (x, -0.43, -1.62), 0.16, 0.14, INK, AMBER)
        joint(c, (x, -0.24, -0.58), 0.17, 0.16, INK_LOW, LIGHT)
        c.stick(F(x, -0.10, -0.75), F(s * 0.22, 0.42, -0.55), 0.06, AMBER, 6)
    parts += both(arm, "Arm", (0.36, -0.3, -1.0))

    # --- the engine: the belly of the tiger ---
    c = Mason()
    hull(c, [(0.95, [(0, -0.55), (0.22, -0.55), (0.30, -0.30), (0.26, 0.20), (0, 0.26)]), (0.45, [(0, -0.84), (0.30, -0.80), (0.40, -0.40), (0.34, 0.26), (0, 0.32)]), (-0.45, [(0, -0.86), (0.30, -0.82), (0.40, -0.40), (0.34, 0.22), (0, 0.28)]), (-0.95, [(0, -0.50), (0.20, -0.48), (0.28, -0.28), (0.24, 0.14), (0, 0.20)])], lambda i, k: [INK_LOW, INK, INK_LOW, INK][k])
    for s in (-1, 1):
        for k in range(4):
            bar(c, (s * 0.41, -0.10 - 0.11 * k, 0.44), (s * 0.41, -0.10 - 0.11 * k, 0.02), 0.06, INK_HIGH, tall=0.05)
        joint(c, (s * 0.38, -0.42, -0.30), 0.22, 0.14, INK, AMBER)
        c.tube([F(s * 0.30, -0.30, 0.80), F(s * 0.36, -0.66, 0.66), F(s * 0.34, -0.82, 0.20), F(s * 0.34, -0.80, -0.5)], 0.075, LIGHT, 7)
    parts.append(("Engine", c, F(0, -0.25, 0)))

    # --- the flanks: three plates a side with stripes of light ---
    def flank(c, s):
        x = lambda v: s * v  # noqa: E731
        panel(c, [(x(0.40), 0.42, 1.42), (x(0.58), 0.30, 0.86), (x(0.62), -0.14, 0.62), (x(0.50), -0.30, 0.98), (x(0.42), 0.02, 1.48)], 0.10, INK, INK_LOW)
        panel(c, [(x(0.58), 0.30, 0.84), (x(0.54), 0.36, 0.20), (x(0.58), 0.02, 0.10), (x(0.62), -0.14, 0.60)], 0.10, INK_HIGH, INK_LOW)
        bar(c, (x(0.60), 0.22, 0.84), (x(0.66), -0.10, 0.66), 0.07, AMBER_HOT, "glow")
        bar(c, (x(0.60), 0.24, 0.58), (x(0.65), -0.04, 0.44), 0.07, AMBER_HOT, "glow")
        bar(c, (x(0.58), 0.26, 0.34), (x(0.63), 0.04, 0.22), 0.06, AMBER_HOT, "glow")
    parts += both(flank, "Flank", (0.55, 0.05, 0.8))

    def keel(c, s):
        x = lambda v: s * v  # noqa: E731
        panel(c, [(x(0.50), -0.34, 0.98), (x(0.60), -0.20, 0.50), (x(0.56), -0.44, -0.62), (x(0.40), -0.92, -0.50), (x(0.40), -0.92, 0.48)], 0.10, INK, INK_LOW)
        bar(c, (x(0.60), -0.42, 0.46), (x(0.56), -0.50, -0.40), 0.07, AMBER_HOT, "glow")
        bar(c, (x(0.53), -0.66, 0.42), (x(0.50), -0.72, -0.20), 0.06, AMBER, "glow")
    parts += both(keel, "Keel", (0.50, -0.5, 0.1))

    # --- what one sits on ---
    c = Mason()  # the tank: the shoulders of the tiger
    hull(c, [(1.05, [(0, 0.30), (0.30, 0.34), (0.28, 0.62), (0, 0.70)]), (0.70, [(0, 0.26), (0.44, 0.34), (0.40, 0.82), (0, 0.96)]), (0.10, [(0, 0.26), (0.42, 0.32), (0.36, 0.80), (0, 0.92)]), (-0.30, [(0, 0.26), (0.26, 0.30), (0.22, 0.56), (0, 0.62)])], lambda i, k: [INK_LOW, INK, INK_HIGH if i == 1 else INK][k])
    for s in (-1, 1):
        for k in range(3):
            bar(c, (s * 0.10, 0.96 - 0.02 * k, 0.56 - 0.19 * k), (s * 0.39, 0.74 - 0.02 * k, 0.44 - 0.19 * k), 0.06, AMBER_HOT, "glow")
    joint(c, (0, 0.92, 0.66), 0.10, 0.20, INK_LOW, LIGHT)
    parts.append(("Tank", c, F(0, 0.55, 0.4)))
    c = Mason()
    hull(c, [(-0.22, [(0, 0.34), (0.26, 0.38), (0.24, 0.56), (0, 0.60)]), (-0.70, [(0, 0.30), (0.34, 0.36), (0.32, 0.52), (0, 0.54)]), (-1.18, [(0, 0.40), (0.28, 0.44), (0.26, 0.68), (0, 0.70)])], lambda i, k: [INK_LOW, INK_LOW, "#4a5160"][k])
    box(c, (0, 0.56, -0.62), (0.36, 0.06, 0.06), AMBER, 0.01)
    parts.append(("Seat", c, F(0, 0.5, -0.7)))
    c = Mason()  # the tail: the rump
    hull(c, [(-1.05, [(0, 0.36), (0.32, 0.40), (0.34, 0.66), (0, 0.76)]), (-1.50, [(0, 0.52), (0.32, 0.56), (0.30, 0.86), (0, 0.94)]), (-2.15, [(0, 0.84), (0.14, 0.86), (0.13, 1.00), (0, 1.04)])], lambda i, k: [INK_LOW, INK, INK_HIGH][k])
    for s in (-1, 1):
        bar(c, (s * 0.34, 0.60, -1.12), (s * 0.20, 0.88, -1.96), 0.07, AMBER_HOT, "glow")
    box(c, (0, 0.92, -2.15), (0.20, 0.09, 0.05), "#ff5a4a", 0.02, kind="glow")
    parts.append(("Tail", c, F(0, 0.65, -1.5)))

    def pipe(c, s):
        x = s * 0.42
        c.stick(F(x, 0.10, -0.90), F(x + s * 0.06, 0.42, -1.95), 0.13, INK_HIGH, 9)
        c.stick(F(x + s * 0.05, 0.37, -1.78), F(x + s * 0.065, 0.45, -2.06), 0.16, INK_LOW, 9)
        c.stick(F(x + s * 0.066, 0.45, -2.05), F(x + s * 0.067, 0.455, -2.09), 0.11, AMBER_HOT, 9, kind="glow")
    parts += both(pipe, "Pipe", (0.44, 0.28, -1.4))

    def handle(c, s):
        c.stick(F(s * 0.16, 0.86, 1.06), F(s * 0.66, 0.80, 0.84), 0.055, INK_HIGH, 7)
        c.stick(F(s * 0.44, 0.83, 0.94), F(s * 0.74, 0.79, 0.80), 0.085, INK_LOW, 7)
        bar(c, (s * 0.42, 0.84, 1.06), (s * 0.70, 0.80, 0.94), 0.04, LIGHT)
    parts += both(handle, "Handle", (0.2, 0.85, 1.05))

    # --- the glass and the mudguard ---
    c = Mason()
    hull(c, [(1.72, [(0.0, 0.62), (0.24, 0.58), (0.20, 0.64), (0.0, 0.70)]), (1.30, [(0.0, 0.84), (0.34, 0.74), (0.29, 0.90), (0.0, 1.02)]), (0.98, [(0.0, 1.06), (0.28, 0.98), (0.24, 1.08), (0.0, 1.22)])], lambda i, k: [AMBER_LOW, AMBER, AMBER_HOT][k], caps=AMBER_LOW)
    parts.append(("Screen", c, F(0, 0.8, 1.3)))
    c = Mason()
    for k in range(4):
        a, b = 0.35 + 0.48 * k, 0.35 + 0.48 * (k + 1)
        for s in (-1, 1):
            p = lambda an, r, w: (s * w, AXLE_F[1] + r * math.sin(an), AXLE_F[2] + r * math.cos(an))  # noqa: E731
            panel(c, [p(a, 0.98, 0.0), p(a, 0.90, 0.30), p(b, 0.90, 0.30), p(b, 0.98, 0.0)], 0.06, INK if k != 1 else INK_HIGH, INK_LOW)
    parts.append(("Guard", c, F(0, 0.4, 1.7)))

    # --- the four blades of light: on the tiger on its shoulders and its back ---
    def blade_a(c, s):
        box(c, (s * 0.36, 0.72, -1.42), (0.14, 0.22, 0.34), INK_LOW, 0.03)
        blade(c, (s * 0.38, 0.80, -1.46), (s * 0.44, 1.42, -2.44), 0.24)
    parts += both(blade_a, "BladeA", (0.36, 0.72, -1.42))

    def blade_b(c, s):
        box(c, (s * 0.46, 0.20, -1.06), (0.12, 0.20, 0.30), INK_LOW, 0.03)
        blade(c, (s * 0.50, 0.24, -1.12), (s * 0.64, 0.68, -2.06), 0.20)
    parts += both(blade_b, "BladeB", (0.46, 0.20, -1.06))
    return parts


@thing
def bot_paw():
    """The tiger in pieces, each from its joint at 0 (legs, neck and head run ahead, the rest behind), and the lights it throws."""
    out = []

    def piece(name):
        c = Mason()
        out.append((name, c, (0, 0, 0)))
        return c
    b = piece("Chest")  # from 0.85 ahead to 0.75 behind
    hull(b, [(0.85, [(0, -0.42), (0.28, -0.38), (0.44, 0.00), (0.34, 0.36), (0, 0.46)]), (0.35, [(0, -0.64), (0.36, -0.56), (0.58, -0.02), (0.44, 0.46), (0, 0.58)]), (-0.30, [(0, -0.58), (0.34, -0.50), (0.54, -0.02), (0.40, 0.42), (0, 0.52)]), (-0.78, [(0, -0.40), (0.26, -0.36), (0.42, 0.00), (0.32, 0.34), (0, 0.42)])], lambda i, k: [INK_LOW, INK_LOW, INK, INK_HIGH][k], caps=INK_LOW)
    for s in (-1, 1):
        for k in range(3):  # ribs with light between them
            z = 0.02 - 0.27 * k
            panel(b, [(s * 0.50, 0.34, z + 0.08), (s * 0.62, 0.00, z - 0.02), (s * 0.44, -0.44, z + 0.10), (s * 0.44, -0.44, z - 0.06), (s * 0.60, 0.00, z - 0.17), (s * 0.48, 0.34, z - 0.07)], 0.09, INK_HIGH, INK_LOW)
            bar(b, (s * 0.52, 0.28, z - 0.11), (s * 0.60, 0.00, z - 0.21), 0.07, AMBER_HOT, "glow")
            bar(b, (s * 0.60, 0.00, z - 0.21), (s * 0.48, -0.30, z - 0.12), 0.07, AMBER_HOT, "glow")
        bar(b, (s * 0.12, -0.50, 0.80), (s * 0.34, -0.24, 0.84), 0.07, AMBER_HOT, "glow")
    for k in range(4):
        box(b, (0, 0.55 - 0.02 * k, 0.48 - 0.33 * k), (0.28, 0.16, 0.26), INK_LOW, 0.04)
    r = piece("Rump")  # from 0.2 ahead to 1.15 behind
    hull(r, [(0.22, [(0, -0.36), (0.24, -0.32), (0.38, 0.00), (0.30, 0.34), (0, 0.42)]), (-0.45, [(0, -0.40), (0.28, -0.36), (0.50, 0.02), (0.38, 0.42), (0, 0.52)]), (-0.92, [(0, -0.30), (0.24, -0.26), (0.44, 0.04), (0.34, 0.40), (0, 0.50)]), (-1.22, [(0, -0.06), (0.14, -0.04), (0.22, 0.12), (0.16, 0.32), (0, 0.38)])], lambda i, k: [INK_LOW, INK_LOW, INK, INK_HIGH][k], caps=INK_LOW)
    for k in range(3):
        box(r, (0, 0.48 + 0.03 * (k == 1), 0.02 - 0.33 * k), (0.28, 0.16, 0.26), INK_LOW, 0.04)
    for s in (-1, 1):
        for k in range(2):
            bar(r, (s * 0.24, 0.50, -0.20 - 0.34 * k), (s * 0.49, 0.10, -0.32 - 0.34 * k), 0.07, AMBER_HOT, "glow")
    joint(r, (0, 0, 0.16), 0.30, 0.70, INK_LOW, AMBER)
    n = piece("Neck")  # 0.6
    hull(n, [(-0.10, [(0, -0.34), (0.26, -0.28), (0.38, 0.02), (0.28, 0.34), (0, 0.42)]), (0.62, [(0, -0.26), (0.20, -0.22), (0.30, 0.02), (0.22, 0.28), (0, 0.34)])], lambda i, k: [INK_LOW, INK_LOW, INK, INK_HIGH][k])
    for s in (-1, 1):
        for k in range(2):
            bar(n, (s * 0.20, 0.36 - 0.03 * k, 0.12 + 0.26 * k), (s * 0.36, 0.04, 0.06 + 0.26 * k), 0.06, AMBER_HOT, "glow")
    h = piece("Head")
    hull(h, [(1.16, [(0, -0.16), (0.16, -0.16), (0.21, -0.04), (0.15, 0.08), (0, 0.10)]), (0.86, [(0, -0.18), (0.24, -0.18), (0.29, -0.02), (0.20, 0.14), (0, 0.19)]), (0.66, [(0, -0.20), (0.32, -0.20), (0.40, 0.02), (0.27, 0.26), (0, 0.31)]), (0.34, [(0, -0.24), (0.38, -0.24), (0.50, 0.04), (0.36, 0.42), (0, 0.47)]), (-0.10, [(0, -0.28), (0.34, -0.26), (0.46, 0.04), (0.34, 0.40), (0, 0.46)])],
         lambda i, k: [RED_IN if i < 2 else INK_LOW, LIGHT if i < 1 else INK, INK, INK_HIGH if i in (1, 3) else INK][k], caps=INK_LOW)
    box(h, (0, 0.07, 1.16), (0.20, 0.11, 0.09), AMBER, 0.03)
    for s in (-1, 1):
        panel(h, [(s * 0.14, 0.16, 0.82), (s * 0.35, 0.25, 0.54), (s * 0.40, 0.14, 0.52), (s * 0.25, 0.07, 0.76)], 0.09, "#fff0c0", AMBER_HOT, kind="glow")
        panel(h, [(s * 0.08, 0.28, 0.80), (s * 0.34, 0.37, 0.42), (s * 0.43, 0.28, 0.42), (s * 0.20, 0.19, 0.84)], 0.11, INK_LOW, INK_LOW)  # a grim brow
        panel(h, [(s * 0.40, 0.14, 0.44), (s * 0.66, 0.10, 0.04), (s * 0.60, -0.14, 0.02), (s * 0.66, -0.30, 0.10), (s * 0.46, -0.36, 0.34), (s * 0.34, -0.20, 0.62)], 0.09, LIGHT, GREY)  # the beard of the cheeks
        bar(h, (s * 0.44, 0.06, 0.40), (s * 0.60, 0.00, 0.12), 0.06, AMBER, "glow")
        bar(h, (s * 0.42, -0.10, 0.44), (s * 0.57, -0.20, 0.18), 0.06, AMBER, "glow")
        for k in range(3):
            bar(h, (s * 0.04, 0.37 + 0.06 * k, 0.60 - 0.15 * k), (s * (0.20 + 0.03 * k), 0.34 + 0.06 * k, 0.52 - 0.15 * k), 0.06, AMBER_HOT, "glow")
        # the ear
        hull(h, [(0.16, [(s * 0.20, 0.38), (s * 0.44, 0.30), (s * 0.43, 0.72), (s * 0.37, 0.76)]), (0.02, [(s * 0.20, 0.38), (s * 0.44, 0.30), (s * 0.43, 0.70), (s * 0.37, 0.74)])], INK, mirror=False)
        panel(h, [(s * 0.27, 0.42, 0.18), (s * 0.40, 0.38, 0.18), (s * 0.40, 0.64, 0.18)], 0.03, AMBER_HOT, AMBER, kind="glow")
        tooth(h, s * 0.17, -0.15, 1.02, 0.26, True)
        for k in range(3):
            tooth(h, s * (0.20 + 0.025 * k), -0.17, 0.88 - 0.12 * k, 0.12, True)
    j = piece("Jaw")  # from its hinge ahead
    hull(j, [(0.78, [(0, -0.14), (0.11, -0.14), (0.15, -0.02), (0, -0.01)]), (0.35, [(0, -0.20), (0.20, -0.18), (0.25, 0.0), (0, -0.02)]), (-0.05, [(0, -0.18), (0.24, -0.16), (0.30, 0.02), (0, -0.02)])], lambda i, k: [GREY, LIGHT, RED_IN][k], caps=LIGHT)
    for s in (-1, 1):
        tooth(j, s * 0.12, -0.02, 0.68, 0.20, False)
        joint(j, (s * 0.29, 0.0, 0.0), 0.08, 0.06)
    a = piece("LegA")  # 0.80
    joint(a, (0, 0, 0), 0.22, 0.40, INK_LOW, AMBER)
    hull(a, [(0.0, [(0, -0.26), (0.16, -0.26), (0.24, 0), (0.16, 0.26), (0, 0.30)]), (0.36, [(0, -0.27), (0.18, -0.26), (0.27, 0), (0.18, 0.27), (0, 0.32)]), (0.72, [(0, -0.15), (0.13, -0.15), (0.18, 0), (0.13, 0.16), (0, 0.19)])], lambda i, k: [INK_LOW, INK, INK, INK_HIGH][k])
    for s in (-1, 1):
        bar(a, (s * 0.25, 0.12, 0.14), (s * 0.28, -0.04, 0.44), 0.06, AMBER_HOT, "glow")
    l = piece("LegB")  # 0.75
    joint(l, (0, 0, 0), 0.19, 0.42, INK, AMBER)
    hull(l, [(0.08, [(0, -0.13), (0.11, -0.13), (0.16, 0), (0.11, 0.15), (0, 0.18)]), (0.28, [(0, -0.18), (0.15, -0.18), (0.21, 0), (0.15, 0.20), (0, 0.24)]), (0.70, [(0, -0.11), (0.10, -0.11), (0.14, 0), (0.10, 0.12), (0, 0.14)])], lambda i, k: [INK_LOW, INK, INK, INK_HIGH][k])
    for s in (-1, 1):
        l.stick(F(s * 0.19, -0.10, 0.10), F(s * 0.15, -0.10, 0.66), 0.035, LIGHT, 5)
    box(l, (0, 0.24, 0.30), (0.12, 0.05, 0.22), AMBER_HOT, 0.01, kind="glow")
    p = piece("Paw")  # the ankle at 0, the ground at 0.28 ahead; the claws point up (= forward when it stands)
    joint(p, (0, 0, 0), 0.15, 0.36, INK_LOW, AMBER)
    hull(p, [(0.04, [(0, -0.16), (0.14, -0.16), (0.20, 0.02), (0.14, 0.18), (0, 0.20)]), (0.20, [(0, -0.20), (0.20, -0.20), (0.27, 0.08), (0.22, 0.36), (0, 0.38)]), (0.28, [(0, -0.20), (0.21, -0.20), (0.28, 0.08), (0.24, 0.40), (0, 0.42)])], lambda i, k: [INK_LOW, INK, INK, INK_HIGH][k])
    for k in (-1, 0, 1):
        x = k * 0.17
        box(p, (x, 0.42 - 0.04 * abs(k), 0.20), (0.14, 0.18, 0.15), INK, 0.03)
        tip = (x * 1.15, 0.72 - 0.05 * abs(k), 0.27)
        base = [(x - 0.05, 0.48, 0.14), (x + 0.05, 0.48, 0.14), (x + 0.05, 0.48, 0.25), (x - 0.05, 0.48, 0.25)]
        for i in range(4):
            q, r_ = base[i], base[(i + 1) % 4]
            p.face([F(*q), F(*r_), F(*tip)], AMBER_HOT, out=F((q[0] + r_[0]) / 2 - x, 0, (q[2] + r_[2]) / 2 - 0.195), kind="glow")
    g = piece("Seg")  # one of the tail, 0.34 behind
    joint(g, (0, 0, 0), 0.10, 0.20, INK_LOW, GREY)
    hull(g, [(-0.02, [(0, -0.11), (0.09, -0.10), (0.13, 0), (0.09, 0.11), (0, 0.13)]), (-0.34, [(0, -0.09), (0.07, -0.08), (0.10, 0), (0.07, 0.09), (0, 0.10)])], lambda i, k: [INK_LOW, INK, INK, INK_HIGH][k])
    e = piece("End")
    hull(e, [(0.0, [(0, -0.10), (0.08, -0.09), (0.12, 0), (0.08, 0.10), (0, 0.11)]), (-0.26, [(0, -0.12), (0.10, -0.10), (0.14, 0), (0.10, 0.11), (0, 0.13)]), (-0.58, [(0, -0.03), (0.03, -0.02), (0.04, 0), (0.03, 0.02), (0, 0.03)])], AMBER_HOT, kind="glow")
    k_ = piece("Edge")  # a flying blade: 1.5 m, turns about up
    for s in (1, -1):
        pts = [(s * 0.02, 0, s * 0.10), (s * 0.26, 0, s * 0.18), (s * 0.34, 0, s * 0.70), (s * 0.12, 0, s * 1.35), (s * 0.02, 0, s * 0.62), (s * -0.12, 0, s * 0.10)]
        panel(k_, pts, 0.08, "#fff0c0", AMBER, kind="glow")
    w = piece("Slash")  # a wide crescent of light, 7 m, that flies ahead
    m = 14
    for i in range(m):
        a0, a1 = (-1.25 + 2.5 * i / m), (-1.25 + 2.5 * (i + 1) / m)
        fat = lambda a: 1.15 * max(0.0, math.cos(a * 1.25)) ** 0.8  # noqa: E731
        P = lambda a, d: (3.6 * math.sin(a), 0.0, 3.0 * math.cos(a) - 2.0 - d * fat(a))  # noqa: E731
        for lo, hi, col in ((0.0, 0.35, "#ffffff"), (0.35, 1.0, AMBER_HOT)):
            quad = [P(a0, lo), P(a1, lo), P(a1, hi), P(a0, hi)]
            for side in (1, -1):
                for tri in ((0, 1, 2), (0, 2, 3)):
                    q = [F(quad[t][0], side * 0.03, quad[t][2]) for t in tri]
                    u, v = [[q[j][t] - q[0][t] for t in range(3)] for j in (1, 2)]
                    if abs(u[0] * v[1] - u[1] * v[0]) > 1e-5:
                        w.face(q, col, out=F(0, side, 0), kind="glow")
    return out


if __name__ == "__main__":
    build(THINGS, "robots")
