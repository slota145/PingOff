"""The "Kociorybka" of the last one on the floe, after docs/references/floe_catfish.jpg: half a ginger cat, half a fat fish, and the snow kitten it throws.
Usage: tools/blender/build.sh "floe_catfish.py [name ...]" """
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from floe_kit import build  # noqa: E402
from floe_toys import BLACK, BLUE, GOLD, NAVY, RED, WHITE, YELLOW, _normal, _object, fin, finish, skin  # noqa: E402
from shapes import blob, tube  # noqa: E402
from slide_kit import M  # noqa: E402

PI = math.pi
FUR, STRIPE, CREAM, BELLY, PINK = ("fur", "#ff9a30"), ("stripe", "#d2601a"), ("cream", "#ffedb8"), ("belly", "#ffe9a4"), ("pink", "#ff8fa0")
FINS, RIB, MOUTH, TONGUE, EAR = ("fins", "#ffb638"), ("rib", "#ee8a1c"), ("mouth", "#6e1f1c"), ("tongue", "#f07a70"), ("ear", "#ffa79c")
SNOW, SHADE, PATCH, SKY = ("snowcat", "#f4faff"), ("shade", "#cfe4f5"), ("patch", "#ffb98a"), ("sky", "#33607e")


class Body:
    """A fat fish lying along Y, the face at -Y: rows = [(y, half width, middle height)], tall = how much higher than wide."""

    def __init__(self, rows, tall=1.0):
        self.rows, self.tall = rows, tall

    def _row(self, y):
        rows = self.rows
        for k in range(len(rows) - 1):
            a, b = rows[k], rows[k + 1]
            if y <= b[0] or k == len(rows) - 2:
                t = min(1.0, max(0.0, (y - a[0]) / (b[0] - a[0])))
                return [a[i] + (b[i] - a[i]) * t for i in (1, 2)]

    def at(self, y, angle, out=0.0):
        """A place on the skin: angle 0 on the back, positive to +X, PI under the belly."""
        r, z = self._row(y)
        return (math.sin(angle) * (r + out), y, z + math.cos(angle) * (r * self.tall + out))

    def skin(self, back, belly=None, wide=None, along=16, around=(12, 7)):
        """The whole skin; the belly has another colour with a sharp border: wide(t) is half of its angle, t from 0 at the face to 1 at the tail."""
        first, last = self.rows[0][0], self.rows[-1][0]
        place = lambda v: first + (last - first) * (0.5 - 0.5 * math.cos(PI * v))  # noqa: E731  (closer rows at both round ends)
        point = lambda u, v: self.at(place(v), u)  # noqa: E731
        if not belly:
            return skin(point, [(0.0, 2 * PI, sum(around), back)], along)
        edge = lambda v: PI - wide((place(v) - first) / (last - first))  # noqa: E731
        return skin(point, [(lambda v: -edge(v), edge, around[0], back), (edge, lambda v: 2 * PI - edge(v), around[1], belly)], along)

    def mark(self, what, y, first, last, wide, lean=0.0, out=0.006):
        """A tabby stripe across the skin from one angle to the other, thick in the middle, pointed at the end."""
        n = 5
        grid = []
        for k in range(n + 1):
            t = k / n
            w = wide * (1.0 - t ** 2.2) + 0.002
            y_ = y + lean * t
            grid.append([self.at(y_ + w * s, first + (last - first) * t, out if s == 0 else 0.0015) for s in (-1, 0, 1)])
        return sheet("mark", grid, what)


def sheet(name, grid, what):
    n, m = len(grid), len(grid[0])
    verts = [p for row in grid for p in row]
    faces = [[j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i] for j in range(n - 1) for i in range(m - 1)]
    # outwards: away from the middle line of the body
    a, b, c = (verts[faces[len(faces) // 2][k]] for k in (0, 1, 2))
    u, w = [b[k] - a[k] for k in range(3)], [c[k] - a[k] for k in range(3)]
    normal = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
    middle = [sum(v[k] for v in verts) / len(verts) for k in range(3)]
    if normal[0] * a[0] + normal[2] * (a[2] - Z) < 0:
        faces = [f[::-1] for f in faces]
    return _object(name, verts, faces, M(what))


Z = 0.14  # the middle of the launcher


def ear(parts, s, foot, tall, wide, fur, inner, lean=0.35, thick=0.05):
    """A cat's ear: a rounded cone, with a pink hollow at the front."""
    x, y, z = foot
    for color, k, front in ((fur, 1.0, 0.0), (inner, 0.66, -thick * 0.62)):
        line = [(s * (x + lean * tall * t), y + front + 0.03 * t, z + tall * (t if k == 1.0 else 0.06 + t * 0.78)) for t in (-0.15, 0.25, 0.6, 0.9, 1.0)]
        parts.append(tube("ear", line, [wide * k * w for w in (1.0, 0.92, 0.64, 0.30, 0.08)], M(color), around=8, steps=1, up=(0, 1, 0)))
        ob = parts[-1]
        for v in ob.data.vertices:  # flat, not a horn
            v.co.y = y + front + (v.co.y - y - front) * (0.42 if k == 1.0 else 0.28)


def ribbed(parts, points, root, thick, fins=FINS, rib=RIB):
    """A fish's fin with ribs drawn from the root to the edge."""
    parts.append(fin(points, root, fins, thick))
    n = _normal(root[0], root[-1], points[len(points) // 2])
    for k in range(1, len(points) - 1):
        a, b = root[k], points[k]
        side = [points[k + 1][i] - points[k - 1][i] for i in range(3)]
        size = math.sqrt(sum(x * x for x in side))
        for s in (-1, 1):
            quad = []
            for t, w in ((0.12, 0.010), (0.86, 0.005)):
                out = (thick * (1 - t) + thick * 0.35 * t + 0.003) * s
                middle = [a[i] + (b[i] - a[i]) * t + n[i] * out for i in range(3)]
                quad += [tuple(middle[i] + side[i] / size * w * d for i in range(3)) for d in (-1, 1)]
            u, v = [quad[1][i] - quad[0][i] for i in range(3)], [quad[2][i] - quad[0][i] for i in range(3)]
            up = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
            face = [0, 1, 3, 2] if sum(up[i] * n[i] for i in range(3)) * s > 0 else [0, 2, 3, 1]
            parts.append(_object("rib", quad, [face], M(rib)))


def catfish():
    parts = []
    body = Body([(-0.660, 0.0, 0.10), (-0.650, 0.075, 0.10), (-0.615, 0.150, 0.105), (-0.545, 0.225, 0.12), (-0.44, 0.283, 0.137), (-0.30, 0.310, 0.145), (-0.14, 0.305, 0.145),
                 (0.02, 0.272, 0.142), (0.16, 0.218, 0.138), (0.28, 0.152, 0.135), (0.36, 0.105, 0.135), (0.40, 0.06, 0.135), (0.41, 0.0, 0.135)], 0.98)
    parts.append(body.skin(FUR, BELLY, lambda t: 1.62 * max(0.0, 1.0 - t / 0.92) ** 0.42, 18))
    # tabby stripes: on the back, on the cheeks and three on the forehead
    for s in (-1, 1):
        for y, long, wide in ((-0.10, 1.55, 0.034), (0.02, 1.75, 0.034), (0.135, 1.65, 0.030), (0.235, 1.5, 0.024)):
            parts.append(body.mark(STRIPE, y, 0.0, s * long, wide, 0.03))
        for k, angle in enumerate((1.12, 1.42, 1.72)):  # along the cheek, from the collar to the eye
            a = [body.at(-0.27 - 0.13 * t * (1.0 if k == 1 else 0.8), s * (angle + 0.05 * t), 0.004) for t in (0, 0.5, 1.0)]
            parts.append(tube("cheek", a, [0.026, 0.020, 0.004], M(STRIPE), around=5, steps=1, up=(s, 0, 0.2)))
    for x, long in ((0.0, 0.15), (-0.32, 0.11), (0.32, 0.11)):
        a = [body.at(-0.345 - long * t, x * (1 + 0.1 * t), 0.004) for t in (0, 0.5, 1.0)]
        parts.append(tube("brow", a, [0.024, 0.020, 0.004], M(STRIPE), around=5, steps=1, up=(0, 0, 1)))
    # the face
    for s in (-1, 1):
        ear(parts, s, (0.165, -0.345, 0.365), 0.225, 0.120, FUR, EAR)
        parts.append(blob("eye", (0.070, 0.036, 0.088), (0.128 * s, -0.572, 0.245), M(WHITE), rot=(-0.52, 0, 0.50 * s), around=12, rings=6))
        parts.append(blob("pupil", (0.046, 0.026, 0.062), (0.122 * s, -0.596, 0.240), M(BLACK), rot=(-0.52, 0, 0.44 * s), around=10, rings=6))
        parts.append(blob("shine", (0.017, 0.012, 0.020), (0.112 * s - 0.012, -0.618, 0.268), M(WHITE), around=8, rings=5))
        parts.append(tube("eyebrow", [body.at(-0.520, 0.40 * s, 0.004), body.at(-0.490, 0.52 * s, 0.006), body.at(-0.485, 0.70 * s, 0.004)], [0.006, 0.011, 0.006], M(STRIPE), around=5, steps=1))
        parts.append(blob("muzzle", (0.082, 0.062, 0.056), (0.062 * s, -0.648, 0.142), M(CREAM), rot=(0, 0.12 * s, 0.25 * s), around=10, rings=6))
        for k in range(3):
            z = 0.150 - 0.030 * k
            parts.append(tube("whisker", [(0.115 * s, -0.665, z), (0.23 * s, -0.665, z + 0.030 - 0.026 * k), (0.34 * s, -0.625, z + 0.030 - 0.050 * k)], [0.009, 0.008, 0.004], M(WHITE), around=4, steps=1, up=(0, 1, 0)))
    parts.append(blob("nose", (0.040, 0.026, 0.026), (0, -0.706, 0.190), M(PINK), around=10, rings=6))
    # a wide open, laughing mouth: here the kittens come out
    parts.append(blob("mouth", (0.122, 0.050, 0.105), (0, -0.628, 0.062), M(MOUTH), rot=(0.16, 0, 0), around=14, rings=6))
    parts.append(blob("tongue", (0.078, 0.034, 0.046), (0, -0.656, 0.008), M(TONGUE), rot=(0.16, 0, 0), around=10, rings=6))
    parts.append(tube("lip", [(math.sin(a) * 0.128, -0.622 + 0.05 * abs(math.sin(a)) ** 2 + 0.02 * max(0.0, -math.cos(a)), 0.066 + math.cos(a) * 0.112) for a in [PI * (0.48 + 1.04 * i / 10) for i in range(11)]], [0.008] + [0.018] * 9 + [0.008], M(CREAM), around=6, steps=1, up=(0, 1, 0)))
    # collar and bell
    parts.append(tube("collar", [body.at(-0.215, 2 * PI * i / 18, 0.004) for i in range(18)], 0.026, M(RED), around=6, steps=1, closed=True, up=(0, 1, 0)))
    parts.append(blob("bell", (0.058, 0.058, 0.058), (0, -0.235, -0.245), M(GOLD), around=10, rings=6))
    parts.append(tube("rim", [(math.sin(a) * 0.060, -0.235 + math.cos(a) * 0.060, -0.247) for a in [PI * i / 6 for i in range(12)]], 0.009, M(GOLD), around=5, steps=1, closed=True))
    parts.append(blob("slit", (0.014, 0.014, 0.024), (0, -0.288, -0.268), M(BLACK), around=8, rings=5))
    # fins of a fish
    ribbed(parts, [(0, 0.085, 0.395), (0, 0.055, 0.485), (0, 0.000, 0.570), (0, -0.085, 0.600), (0, -0.170, 0.555), (0, -0.225, 0.470)],
           [(0, 0.075, 0.345), (0, 0.030, 0.365), (0, -0.020, 0.385), (0, -0.075, 0.400), (0, -0.130, 0.410), (0, -0.190, 0.420)], 0.040)
    for s in (-1, 1):
        ribbed(parts, [(0.355 * s, 0.045, 0.165), (0.405 * s, 0.090, 0.110), (0.410 * s, 0.095, 0.040), (0.375 * s, 0.055, -0.035), (0.330 * s, -0.005, -0.070)],
               [(0.300 * s, -0.095, 0.130), (0.302 * s, -0.100, 0.100), (0.300 * s, -0.105, 0.065), (0.296 * s, -0.105, 0.030), (0.285 * s, -0.095, 0.000)], 0.026)
    ribbed(parts, [(0, 0.415, 0.120), (0, 0.470, 0.040), (0, 0.560, -0.030), (0, 0.560, -0.130), (0, 0.480, -0.155), (0, 0.370, -0.095)],
           [(0, 0.360, 0.150), (0, 0.365, 0.130), (0, 0.365, 0.110), (0, 0.360, 0.090), (0, 0.350, 0.075), (0, 0.330, 0.060)], 0.040)
    # and the fluffy tail of a cat, up where one sees it from behind
    line = [(0, 0.35, 0.150), (0, 0.445, 0.185), (0, 0.505, 0.290), (0, 0.500, 0.410), (0, 0.520, 0.500), (0, 0.600, 0.540)]
    parts.append(tube("tail", line, [0.075, 0.074, 0.076, 0.080, 0.088, 0.07], M(FUR), around=9, steps=2, up=(1, 0, 0)))
    parts.append(blob("tip", (0.092, 0.105, 0.090), (0, 0.625, 0.545), M(CREAM), rot=(0.3, 0, 0), around=10, rings=6))
    for a, b, r in (((0.445, 0.182), (0.480, 0.222), 0.079), ((0.503, 0.275), (0.508, 0.325), 0.082), ((0.502, 0.385), (0.503, 0.435), 0.087), ((0.520, 0.490), (0.555, 0.522), 0.094)):
        way = [b[0] - a[0], b[1] - a[1]]
        ends = [(0, a[0] + way[0] * t, a[1] + way[1] * t) for t in (0, 0.02, 0.98, 1.0)]
        parts.append(tube("band", ends, [r * 0.9, r, r, r * 0.9], M(STRIPE), around=10, steps=1, up=(1, 0, 0)))
    # the handle leans back, a yellow trigger behind the guard
    parts.append(tube("grip", [(0, 0.055, -0.08), (0, 0.075, -0.22), (0, 0.115, -0.385), (0, 0.120, -0.41), (0, 0.122, -0.425)], [0.082, 0.076, 0.092, 0.084, 0.05], M(BLUE), around=9, steps=1, wide=0.74))
    for s in (-1, 1):
        for y, z in ((0.068, -0.175), (0.108, -0.345)):
            parts.append(blob("screw", (0.014, 0.022, 0.022), (0.058 * s, y, z), M(NAVY), around=7, rings=4))
    parts.append(tube("guard", [(0, 0.02, -0.265), (0, -0.075, -0.285), (0, -0.145, -0.245), (0, -0.165, -0.14)], 0.024, M(BLUE), around=6, steps=3, up=(1, 0, 0)))
    parts.append(tube("trigger", [(0, -0.045, -0.13), (0, -0.040, -0.19), (0, -0.065, -0.235)], [0.032, 0.028, 0.014], M(YELLOW), around=6, steps=2, up=(1, 0, 0)))
    return finish("catfish", parts)


def shot_catfish():
    """A kitten of snow with pale ginger stripes, four stubby paws and the tail of a fish."""
    global Z
    kept, Z = Z, 0.0
    parts = []
    body = Body([(-0.225, 0.0, 0.0), (-0.215, 0.05, 0.0), (-0.175, 0.105, 0.0), (-0.105, 0.143, 0.0), (-0.02, 0.150, 0.0), (0.07, 0.125, 0.0), (0.14, 0.082, 0.0), (0.185, 0.045, 0.0), (0.195, 0.0, 0.0)], 0.95)
    parts.append(body.skin(SNOW, along=12, around=(9, 7)))
    for s in (-1, 1):
        for y, long, wide in ((0.0, 1.35, 0.018), (0.062, 1.35, 0.016), (0.118, 1.2, 0.013)):
            parts.append(body.mark(PATCH, y, 0.0, s * long, wide, 0.012, 0.004))
        ear(parts, s, (0.082, -0.085, 0.108), 0.105, 0.064, SNOW, PATCH, 0.35, 0.026)
        parts.append(blob("eye", (0.020, 0.012, 0.026), (0.062 * s, -0.198, 0.032), M(SKY), rot=(-0.2, 0, 0.5 * s), around=10, rings=6))
        parts.append(blob("shine", (0.007, 0.006, 0.008), (0.060 * s - 0.004, -0.210, 0.042), M(WHITE), around=6, rings=4))
        parts.append(tube("smile", [(0.0, -0.226, -0.018), (0.008 * s, -0.227, -0.028), (0.020 * s, -0.225, -0.033), (0.032 * s, -0.222, -0.029), (0.041 * s, -0.217, -0.018)], 0.0045, M(SKY), around=5, steps=1, up=(0, 1, 0)))
        for k in range(2):
            parts.append(tube("whisker", [(0.085 * s, -0.195, -0.004 - 0.022 * k), (0.175 * s, -0.185, 0.010 - 0.040 * k)], [0.006, 0.003], M(SKY), around=4, steps=1, up=(0, 1, 0)))
        for y in (-0.11, 0.055):
            parts.append(blob("paw", (0.036, 0.040, 0.042), (0.078 * s, y, -0.128), M(SHADE), around=8, rings=6))
        parts.append(fin([(0.195 * s, 0.055, 0.020), (0.205 * s, 0.055, -0.030), (0.170 * s, 0.020, -0.058)], [(0.142 * s, -0.030, 0.012), (0.142 * s, -0.030, -0.016), (0.136 * s, -0.030, -0.038)], SHADE, 0.014))
    parts.append(blob("nose", (0.015, 0.010, 0.010), (0, -0.228, 0.004), M(PINK), around=8, rings=5))
    parts.append(fin([(0, 0.275, 0.110), (0, 0.300, 0.060), (0, 0.245, 0.0), (0, 0.300, -0.060), (0, 0.275, -0.110)], [(0, 0.160, 0.040), (0, 0.170, 0.020), (0, 0.175, 0.0), (0, 0.170, -0.020), (0, 0.160, -0.040)], SHADE, 0.026))
    parts.append(fin([(0, 0.100, 0.155), (0, 0.055, 0.200), (0, -0.010, 0.190)], [(0, 0.075, 0.110), (0, 0.040, 0.125), (0, -0.005, 0.135)], SHADE, 0.022))
    Z = kept
    return finish("shot_catfish", parts)


if __name__ == "__main__":
    build({"catfish": catfish, "shot_catfish": shot_catfish})
