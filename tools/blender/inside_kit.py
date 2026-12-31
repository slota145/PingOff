"""Common parts of the places behind the forks of the belly slide (slide_inside.py, slide_inside_2.py). A hall is made of pieces 12 m long along +Y
that the game bends along the way: X is to the right, 0 = the middle of the ice, Z = 0 the ice. The penguin comes along +Y. Free space: |x| < 5.5, z < 6.5."""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from site_clay import SNOW, TAU, Clay, arch, disc, made, mix, reset, smooth  # noqa: E402,F401

LONG = 12.0
PLAN = os.path.join(shapes.OUT, "slide", "inside.json")


def lot(*n):
    """The same chance for the same numbers, 0..1."""
    v = 0.0
    for i, k in enumerate(n):
        v += (k + 1.7) * (12.9898, 78.233, 37.719, 9.131)[i]
    return (math.sin(v) * 43758.5453) % 1.0


class Room(Clay):
    """Clay with lamps: what is near one gets its colour; what glows stays as it is."""
    def __init__(self, lamps=(), dark=0.0, floor=-2.8):
        super().__init__()
        self.lamps, self.dark, self.floor = [(at, mix(c, c, 0), r) for at, c, r in lamps], dark, floor
        self.inside = True
        self.bends = False  # only the pieces of a hall
        self.still, self.whole = [], None  # whole = the Y of something that is not bent

    def at(self, *a, **k):
        self.whole = None
        return super().at(*a, **k)

    def face(self, points, color, normals=None, out=None, kind="soft"):
        self.shade = self._shade if kind != "glow" and self.inside else None
        count = len(self.faces)
        long = max((self.m @ Vector(p)).y for p in points) - min((self.m @ Vector(p)).y for p in points)
        if self.whole is None and long > 3.0 and len(points) == 4 and self.bends:  # long things bend with the way
            p = [Vector(q) for q in points]
            c = [mix(q, q, 0) for q in (color if isinstance(color, (list, tuple)) and len(color) == 4 and not isinstance(color[0], float) else [color] * 4)]
            n = None if normals is None else [Vector(q) for q in normals]
            if abs((self.m.to_3x3() @ (p[1] - p[0])).y) < abs((self.m.to_3x3() @ (p[2] - p[1])).y):  # the first side has to go along
                p, c, n = p[1:] + p[:1], c[1:] + c[:1], n and n[1:] + n[:1]
            many = math.ceil(long / 2.4)
            for k in range(many):
                a, b = k / many, (k + 1) / many
                cut = [(0, 1, a), (0, 1, b), (3, 2, b), (3, 2, a)]
                super().face([p[i].lerp(p[j], t) for i, j, t in cut], [c[i] * (1 - t) + c[j] * t for i, j, t in cut], n and [n[i].lerp(n[j], t) for i, j, t in cut], out, kind)
        else:
            super().face(points, color, normals, out, kind)
        self.still += [0.0 if self.whole is None else (self.whole + 1) / 32] * (len(self.faces) - count)
        return self

    def _shade(self, q, n, c):
        c = c * (1 - self.dark * (1 - smooth(self.floor - 0.5, self.floor + 3.5, q.z)))
        for at, light, r in self.lamps:
            for shift in (-LONG, 0, LONG):  # the pieces stand one behind the other
                d = math.dist(q, (at[0], at[1] + shift, at[2]))
                if d < r:
                    t = (1 - d / r) ** 2
                    c = c * (1 + 0.9 * t) + light * c.max() * 0.65 * t
        return c

    def on_wall(self, side, x, y, z, lean=0.0):
        """Now local -Y looks away from the wall (side -1 = left), Z is up, X along the wall."""
        self.whole = y
        self.m = Matrix.Translation((side * x, y, z)) @ Matrix.Rotation(-side * math.pi / 2, 4, "Z") @ Matrix.Rotation(lean, 4, "X")
        return self


def bow(w, h, foot, n=14, a=0.62, b=0.80):
    """A profile from the foot of the left wall over the top to the right one."""
    out = [(-w, foot)]
    for i in range(n + 1):
        t = math.pi * i / n
        out.append((-w * math.copysign(abs(math.cos(t)) ** a, math.cos(t)), foot + 0.6 + (h - foot - 0.6) * max(math.sin(t), 0.0) ** b))
    return out + [(w, foot)]


def shell(c, prof, paint, rows=6, lump=0.0, flat=False, seed=1, kind="soft"):
    """The walls seen from inside; paint(i, j) -> colour; lump = how uneven, the same at both ends of every piece."""
    def point(i, j):
        x, z = prof[i]
        k = j % rows
        d = lump * (lot(i, k, seed if k else 1) - 0.4)
        far = math.hypot(x, z - 2) or 1
        shift = 0 if k == 0 or not lump else (lot(i, k, seed + 9) - 0.5) * LONG / rows * 0.6
        return (x + d * x / far, LONG * j / rows + shift, z + d * (z - 2) / far)
    for i in range(len(prof) - 1):
        for j in range(rows):
            q = [point(i, j), point(i + 1, j), point(i + 1, j + 1), point(i, j + 1)]
            mid = [sum(p[k] for p in q) / 4 for k in range(3)]
            out = (-mid[0], 0, 2.0 - mid[2])
            if flat:
                turn = lot(i, j, seed) < 0.5
                for t in ((0, 1, 2), (0, 2, 3)) if turn else ((1, 2, 3), (1, 3, 0)):
                    c.face([q[k] for k in t], paint(i, j + 0.5 * (t[0] == 0)), out=out, kind=kind)
            else:
                c.face(q, paint(i, j), out=out, kind=kind)


def skin(c, prof, color, by=0.6, foot=-9.0, bottom=True):
    """What one sees from outside."""
    c.inside = False
    c.bends = True
    n = [(x * (1 + by / 8), z + (by if z > 0 else 0)) for x, z in prof]
    n = [(n[0][0], foot)] + n[1:-1] + [(n[-1][0], foot)]
    for i in range(len(n) - 1):
        (x0, z0), (x1, z1) = n[i], n[i + 1]
        for j in range(4):
            a, b = LONG * j / 4, LONG * (j + 1) / 4
            c.face([(x0, a, z0), (x1, a, z1), (x1, b, z1), (x0, b, z0)], color if isinstance(color, str) else color(i, j), out=(x0 + x1, 0, z0 + z1 - 2))
    if bottom:
        for j in range(2):
            c.face([(n[0][0], j * 6, foot), (n[-1][0], j * 6, foot), (n[-1][0], j * 6 + 6, foot), (n[0][0], j * 6 + 6, foot)], color if isinstance(color, str) else color(0, 0), out=(0, 0, -1))
    c.inside = True


def ground(c, w, z, paint, nx=6, ny=6, lump=0.0, kind="soft", seed=1):
    def point(i, j):
        k = j % ny
        return (-w + 2 * w * i / nx, LONG * j / ny, z + lump * lot(i, k, seed if k else 1))
    for i in range(nx):
        for j in range(ny):
            c.face([point(i, j), point(i + 1, j), point(i + 1, j + 1), point(i, j + 1)], paint(i, j), out=(0, 0, 1), kind=kind)


def ribs(c, prof, ys, deep, wide, color, edge=None, kind="soft"):
    """Hoops that stand out of the wall by "deep"."""
    inner = [(x * (1 - deep / 8), z - (deep if z > 1 else 0)) for x, z in prof]
    for y in ys:
        for i in range(len(prof) - 1):
            a, b, p, q = inner[i], inner[i + 1], prof[i], prof[i + 1]
            out = (-(a[0] + b[0]), 0, 4 - a[1] - b[1])
            c.face([(a[0], y, a[1]), (b[0], y, b[1]), (b[0], y + wide, b[1]), (a[0], y + wide, a[1])], color, out=out, kind=kind)
            for yy, s in ((y, -1), (y + wide, 1)):
                c.face([(a[0], yy, a[1]), (b[0], yy, b[1]), (q[0], yy, q[1]), (p[0], yy, p[1])], edge or color, out=(0, s, 0))


def lantern(c, at, size=1.0, light="#ffd45c", metal="#4a4038"):
    old = c.m
    c.m = c.m @ Matrix.Translation(at) @ Matrix.Diagonal((size, size, size, 1))
    c.lathe([(0.0, -0.36), (0.30, -0.34), (0.30, -0.24), (0.22, -0.22)], metal, 8)
    c.lathe([(0.21, -0.24), (0.25, 0.0), (0.21, 0.22)], light, 8, kind="glow", caps=False)
    c.lathe([(0.32, 0.20), (0.30, 0.27), (0.08, 0.44), (0.0, 0.46)], metal, 8)
    for k in range(4):
        a = TAU * (k + 0.5) / 4
        c.stick((0.24 * math.cos(a), 0.24 * math.sin(a), -0.3), (0.24 * math.cos(a), 0.24 * math.sin(a), 0.26), 0.03, metal, 4, caps=False)
    c.m = old


def gem(c, at, size, color, light="#ffffff", lean=(0, 0), turn=0.0):
    old = c.m
    c.m = c.m @ Matrix.Translation(at) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Rotation(lean[0], 4, "X") @ Matrix.Rotation(lean[1], 4, "Y") @ Matrix.Diagonal((size, size, size, 1))
    r = [(0.24, 0), (0.30, 0.75), (0.0, 1.25)]
    for k in range(6):
        a, b = TAU * k / 6, TAU * (k + 1) / 6
        tone = mix(color, light, (0.05, 0.42, 0.16, 0.0, 0.30, 0.10)[k])
        for i in range(2):
            q = [(r[i][0] * math.cos(a), r[i][0] * math.sin(a), r[i][1]), (r[i][0] * math.cos(b), r[i][0] * math.sin(b), r[i][1]), (r[i + 1][0] * math.cos(b), r[i + 1][0] * math.sin(b), r[i + 1][1])]
            if r[i + 1][0]:
                q.append((r[i + 1][0] * math.cos(a), r[i + 1][0] * math.sin(a), r[i + 1][1]))
            c.face(q, tone if i == 0 else mix(tone, light, 0.35), out=(math.cos((a + b) / 2), math.sin((a + b) / 2), 0.3 * i), kind="glow")
    c.m = old


def rock(c, at, size, color, seed=1, around=7):
    """A stone with flat faces."""
    size = (size,) * 3 if isinstance(size, (int, float)) else size
    ring = [(0.95, 0.0), (1.0, 0.35), (0.62, 0.85)]
    p = [[(at[0] + size[0] * r * (0.8 + 0.35 * lot(k, i, seed)) * math.cos(TAU * k / around), at[1] + size[1] * r * (0.8 + 0.35 * lot(k, i, seed)) * math.sin(TAU * k / around), at[2] + size[2] * z * (0.85 + 0.3 * lot(k, i, seed + 5) if i else 1)) for k in range(around)] for i, (r, z) in enumerate(ring)]
    top = (at[0], at[1], at[2] + size[2])
    for k in range(around):
        m = (k + 1) % around
        out = (math.cos(TAU * (k + 0.5) / around), math.sin(TAU * (k + 0.5) / around), 0.4)
        for i in range(2):
            c.face([p[i][k], p[i][m], p[i + 1][m], p[i + 1][k]], mix(color, "#ffffff", 0.16 * lot(k, i, seed + 3)), out=out)
        c.face([p[2][k], p[2][m], top], mix(color, "#ffffff", 0.1 + 0.16 * lot(k, seed)), out=(out[0], out[1], 2))


def plank(c, a, b, wide, thick, color, up=(0, 0, 1)):
    """A squared beam between two points."""
    c.tube([a, b], [wide / 1.414] * 2, color, 4, wide=thick / wide, up=up)


def star(x, z, r, turn=0.0, points=5, inner=0.45):
    return [(x + (r if k % 2 == 0 else r * inner) * math.sin(turn + math.pi * k / points), z + (r if k % 2 == 0 else r * inner) * math.cos(turn + math.pi * k / points)) for k in range(points * 2)]


def door(w=6.3, low=-1.6, high=7.4, n=14, pointed=False):
    """The opening of a gate: (x, z), counter-clockwise."""
    spring = high - w * (1.0 if pointed else 0.72)
    out = [(-w, low), (w, low)]
    for k in range(n + 1):
        t = math.pi * k / n
        x = w * math.cos(t)
        z = spring + (high - spring) * ((1 - abs(math.cos(t)) ** 1.6) if pointed else math.sin(t))
        out.append((x, z))
    return out


def plan(place, rows):
    """Where the things stand: [model, share of the hall, right, up, turned, how it moves, size]."""
    old = json.load(open(PLAN)) if os.path.exists(PLAN) else {}
    old[place] = [[r[0]] + [round(v, 3) if isinstance(v, (int, float)) else v for v in r[1:]] for r in rows]
    with open(PLAN, "w") as f:
        json.dump(dict(sorted(old.items())), f, indent=None, separators=(",", ":"))
        f.write("\n")


def run(places):
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for name in names or places:
        reset()
        models, rows = places[name]()
        count = {k: c.count() for k, c in models.items()}
        for k, c in models.items():
            made(k, [c.part(k)])
        plan(name, rows)
        shapes.export("slide/inside_" + name)
        print("model", name, count)
