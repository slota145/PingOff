"""What stands where the belly slide forks (assets/models/slide_fork.glb; docs/references/slide_gates.jpg, the two signs): SignLeft (calm slide), SignRight
(ramp and coins), Nose (the snow between the two ways: it begins at 0 and gets wider along +Y) and ForkRamp (5 m along +Y, rises by 1.25 like
LIFT in scripts/world/slide/moments/fork.gd). Usage: tools/blender/build.sh slide_fork.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inside_kit import *  # noqa: E402,F401,F403

ROAD, RAMP, LIFT = 3.7, 5.0, 1.25


def arrow(pts, wide, head):
    """A bent arrow along the points (x, z)."""
    left, right = [], []
    n = len(pts)
    for i, (x, z) in enumerate(pts[:-1]):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, n - 1)]
        dx, dz = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dz)
        w = wide * (0.6 + 0.4 * i / (n - 2))
        left.append((x - dz / d * w, z + dx / d * w))
        right.append((x + dz / d * w, z - dx / d * w))
    (x, z), (a, b) = pts[-2], pts[-1]
    d = math.hypot(a - x, b - z)
    nx, nz = -(b - z) / d * head, (a - x) / d * head
    return left + [(x + nx, z + nz), (a, b), (x - nx, z - nz)] + right[::-1]


def sign(side):
    c = Room()
    c.inside = False
    c.tube([(0, 0.12, -4.5), (0, 0.12, 4.9)], 0.24, "#8a5a34", 9)
    c.lathe([(0.26, 4.85), (0.30, 4.95), (0.30, 5.1), (0.0, 5.2)], "#a8713f", 9)
    c.at((0, 0, 3.0))
    c.block(disc(0, 0, 1.75, 28), -0.16, 0.16, "#b07a48", "#8a5a34", bevel=0.07)
    c.plate(disc(0, 0, 1.50, 28), y=-0.17, color="#fff6de", kind="glow")
    for k in range(3):
        c.box((0, -0.172, -0.75 + k * 0.75), (2.5 - 0.5 * (k != 1), 0.006, 0.03), "#ecdcb8", 0, kind="glow")
    for z in (-1.62, 1.62):
        c.ball((0, -0.17, z), (0.09, 0.05, 0.09), "#7a7f88", 7, 4)
    y = -0.19
    if side < 0:
        # a calm slide in a bend, and a green arrow
        mid = [(0.55 + 0.45 * math.sin(2.4 * (t - 0.2)) - 0.35 * t, 1.12 - 2.05 * t) for t in [k / 12 for k in range(13)]]
        for w, col, d in ((0.60, "#3f8fc4", 0), (0.50, "#bfe8fb", 0.01), (0.30, "#7cc8ee", 0.02), (0.10, "#e4f7ff", 0.03)):
            for (x0, z0), (x1, z1) in zip(mid, mid[1:]):
                c.face([(x0 - w, y - d, z0), (x0 + w, y - d, z0), (x1 + w, y - d, z1), (x1 - w, y - d, z1)], col, out=(0, -1, 0), kind="glow")
        path = [(-0.35, -0.55), (-0.42, -0.2), (-0.62, 0.08), (-0.86, 0.22), (-1.32, 0.30)]
        cols = ("#1f7a34", "#4fc85a")
    else:
        c.plate([(-1.15, -0.62), (0.05, -0.62), (0.05, 0.08)], y=y, color="#8a5426", kind="glow")
        c.plate([(-1.05, -0.57), (-0.02, -0.57), (-0.02, 0.0)], y=y - 0.01, color="#f0a850", kind="glow")
        for k, (x, z) in enumerate(((-0.95, 0.15), (-0.62, 0.55), (-0.15, 0.85), (0.38, 0.95))):
            c.plate(disc(x, z, 0.25, 14), y=y - 0.02, color="#b87812", kind="glow")
            c.plate(disc(x, z, 0.21, 14), y=y - 0.03, color="#ffd23c", kind="glow")
            c.plate(disc(x, z, 0.12, 10), y=y - 0.04, color="#fff0a0", kind="glow")
        path = [(0.35, -0.75), (0.40, -0.35), (0.56, -0.02), (0.82, 0.20), (1.30, 0.32)]
        cols = ("#a83c0c", "#ff8a2a")
    big = arrow(path, 0.27, 0.50)
    c.plate(big, y=y - 0.05, color=cols[0], kind="glow")
    small = arrow([(x * 0.99, z) for x, z in path[:-1]] + [(path[-1][0] * 0.93, path[-1][1] - 0.01)], 0.19, 0.36)
    c.plate(small, y=y - 0.06, color=cols[1], kind="glow")
    c.snow((0, 0, 1.68), (0.95, 0.28, 0.24), side, 10)
    c.at()
    return c


def nose():
    """Snow between the ways, with a board of arrows to both sides."""
    c = Room()
    c.inside = False
    rows = []
    for k in range(9):
        y = k * 1.1
        w = 0.10 + 0.012 * y ** 2.15
        h = 0.62 + 0.40 * smooth(0, 6, y)
        rows.append([(-w - 0.55, y, -0.9), (-w - 0.42, y, 0.30), (-w * 0.6, y, h), (w * 0.6, y, h), (w + 0.42, y, 0.30), (w + 0.55, y, -0.9)])
    for a, b in zip(rows, rows[1:]):
        for i in range(5):
            c.face([a[i], a[i + 1], b[i + 1], b[i]], (SNOW, "#e6f1fc", SNOW, "#e6f1fc", SNOW)[i], out=(i - 2, 0, 1))
    for r, s in ((rows[0], -1), (rows[-1], 1)):
        c.face(r, "#d8e8f8", out=(0, s, 0))
    for x in (-0.55, 0.55):
        c.stick((x, 5.6, 0.2), (x, 5.6, 2.1), 0.09, "#8a5a34", 6)
    c.box((0, 5.55, 1.75), (2.3, 0.14, 1.0), "#ffffff", 0.05, "#d8402c")
    for s, col in ((-1, "#3fb850"), (1, "#ff8a2a")):
        for k in range(2):
            x = s * (0.28 + k * 0.42)
            c.plate([(x - s * 0.12, 1.37), (x + s * 0.10, 1.37), (x + s * 0.36, 1.75), (x + s * 0.10, 2.13), (x - s * 0.12, 2.13), (x + s * 0.12, 1.75)], y=5.47, color=col, kind="glow")
    return c


def ramp():
    c = Room()
    c.inside = False
    n = 10

    def z(y, x):
        return LIFT * (y / RAMP) ** 1.5 + 0.10 + 0.304 * (x / ROAD) ** 2 * (1 - 0.6 * y / RAMP)
    w = 2.9
    for k in range(n):
        y0, y1 = RAMP * k / n, RAMP * (k + 1) / n
        for i in range(4):
            x0, x1 = -w + 2 * w * i / 4, -w + 2 * w * (i + 1) / 4
            c.face([(x0, y0, z(y0, x0)), (x1, y0, z(y0, x1)), (x1, y1, z(y1, x1)), (x0, y1, z(y1, x0))], "#ff9a3c" if k % 2 else "#ffb04e", out=(0, 0, 1))
        for s in (-1, 1):
            c.face([(s * w, y0, -0.4), (s * w, y1, -0.4), (s * w, y1, z(y1, w)), (s * w, y0, z(y0, w))], ("#fff6e6", "#e2574c")[k % 2], out=(s, 0, 0))
            c.tube([(s * w, y0, z(y0, w) + 0.06), (s * w, y1, z(y1, w) + 0.06)], 0.13, ("#fff6e6", "#e2574c")[k % 2], 6, caps=False)
    for i in range(6):
        x0, x1 = -w + 2 * w * i / 6, -w + 2 * w * (i + 1) / 6
        c.face([(x0, RAMP, -0.4), (x1, RAMP, -0.4), (x1, RAMP, z(RAMP, x1)), (x0, RAMP, z(RAMP, x0))], ("#fff6e6", "#e2574c")[i % 2], out=(0, 1, 0))
        c.face([(x0, 0, -0.1), (x1, 0, -0.1), (x1, 0, z(0, x1)), (x0, 0, z(0, x0))], "#e8862c", out=(0, -1, 0))
    for k in range(3):  # arrows on it
        y = 0.7 + k * 1.35
        for s in (-1, 1):
            q = [(0, y + 0.9), (s * 1.5, y), (s * 1.5, y + 0.45), (0, y + 1.35)]
            c.face([(x, yy, z(yy, x) + 0.03) for x, yy in q], "#fffbe0", out=(0, 0, 1), kind="glow")
    return c


reset()
for name, c in (("SignLeft", sign(-1)), ("SignRight", sign(1)), ("Nose", nose()), ("ForkRamp", ramp())):
    print("model", name, c.count())
    made(name, [c.part(name)])
shapes.export("slide_fork")
