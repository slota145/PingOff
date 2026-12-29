"""The changeable wheels of the karts (docs/references/kart_wheels.jpg), built by kart_looks.py: assets/models/kart/wheel_<id>.glb.
As the wheels in kart_cars.py: the axle is x, the decorated outer side looks to +x, the middle is the origin; radius exactly 1 (the game makes them
as big as the wheel they replace), 0.75 wide. One node Wheel with one surface of painted points; neon has a child Glow, which needs no light."""
import math

import numpy as np
from mathutils import Matrix, Vector, noise

import shapes
from kart_cars import TAU, one_surface, smooth
from furniture_kit import _hang, ball, dye, look, made, mesh_of, mix, rope

W = 0.375  # half of the width
WHEELS = {}


def style(make):
    """A wheel: make() returns its parts, or its parts and those of the node Glow."""
    WHEELS[make.__name__[6:]] = make
    return make


# --- shapes round the axle ---

def spin(rows, around, color, move=None, closed=False, sharp=45, caps=False, face=None):
    """Turned round the axle: rows = [(x, radius), ...] from the inner side over the tread to the outer side; color = one, a list for the bands between the rows, or
    a function (band, step); face = 1 or -1: an open shape looks to +x or -x; move(row, step, x, r) -> (x, r) makes waves; closed joins the last row with the first (a ring with a hole)."""
    n = len(rows)
    v = []
    for j, (x, r) in enumerate(rows):
        for k in range(around):
            a = TAU * k / around
            q, s = move(j, k, x, r) if move else (x, r)
            v.append((q, s * math.sin(a), s * math.cos(a)))
    f, colors = [], []
    for j in range(n if closed else n - 1):
        for k in range(around):
            m, i = (k + 1) % around, (j + 1) % n
            f.append([j * around + k, j * around + m, i * around + m, i * around + k])
            colors.append(color if isinstance(color, str) else color[j] if isinstance(color, (list, tuple)) else color(j, k))
    if caps:
        f += [list(range(around))[::-1], [(n - 1) * around + k for k in range(around)]]
        colors += [colors[0], colors[-1]]
    o = many("spin", v, shapes._outwards(v, f), colors, sharp)
    if face and sum(p.normal.x * p.area for p in o.data.polygons) * face < 0:
        o.data.flip_normals()
    return o


def many(name, v, f, colors, sharp=45, kind="soft"):
    """A mesh whose faces have their own colours."""
    o = mesh_of(name, v, f, look(colors[0], kind))
    o.data.materials.clear()
    slots = {}
    for p, c in zip(o.data.polygons, colors):
        if c not in slots:
            slots[c] = len(slots)
            o.data.materials.append(look(c, kind))
        p.material_index = slots[c]
    o.data.use_auto_smooth, o.data.auto_smooth_angle = True, math.radians(sharp)
    return o


def tile(outline, color, high=0.03, dome=0.0, inset=0.0, x=W, sharp=45, rim=None, bow=None, walls=None):
    """A flat shape on the outer side: outline = (right, up) against the clock for somebody who looks at it; dome = how much its middle is higher,
    rim = the colour of its edge; bow(y, z) -> x is the surface it lies on, walls = which edges have a side."""
    n = len(outline)
    q = np.array(outline, float)
    if sum(q[k - 1][0] * q[k][1] - q[k][0] * q[k - 1][1] for k in range(n)) < 0:
        q = q[::-1]
    mid = q.mean(axis=0)
    low = lambda p: bow(p[0], p[1]) if bow else x  # noqa: E731
    small = mid + (q - mid) * (1 - inset)
    v = [(low(p) - 0.01, *p) for p in q] + [(low(p) + high, *p) for p in small] + [(low(mid) + high + dome, *mid)]
    sides = range(n) if walls is None else walls
    f = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in sides] + [(n + k, n + (k + 1) % n, 2 * n) for k in range(n)]
    o = many("tile", v, [list(p) for p in f], [rim or color] * len(sides) + [color] * n, sharp)
    return o


def dome(outline, color, x=W, high=0.02, bow=None, sharp=80):
    """A flat spot, only its middle is higher: cheap."""
    q = np.array(outline, float)
    n = len(q)
    if sum(q[k - 1][0] * q[k][1] - q[k][0] * q[k - 1][1] for k in range(n)) < 0:
        q = q[::-1]
    low = lambda p: bow(p[0], p[1]) if bow else x  # noqa: E731
    mid = q.mean(axis=0)
    v = [(low(p) + 0.004, *p) for p in q] + [(low(mid) + high, *mid)]
    return many("dome", v, [[k, (k + 1) % n, n] for k in range(n)], [color] * n, sharp)


def star(r0, r1, turn=0.0, points=5):
    return [((r0 if k % 2 == 0 else r1) * math.sin(-TAU * k / (2 * points) + turn), (r0 if k % 2 == 0 else r1) * math.cos(TAU * k / (2 * points) - turn)) for k in range(2 * points)]


def oval(y, z, a, b, n=10, turn=0.0):
    c, s = math.cos(turn), math.sin(turn)
    return [(y + a * math.cos(TAU * k / n) * c - b * math.sin(TAU * k / n) * s, z + a * math.cos(TAU * k / n) * s + b * math.sin(TAU * k / n) * c) for k in range(n)]


def at_angle(a, r):
    """(right, up) at the angle a, 0 = the top, with the clock."""
    return r * math.sin(a), r * math.cos(a)


def stamp(o, at, normal, twist=0.0):
    """Puts a thing made at the origin with its top to +z on a surface."""
    n = Vector(normal).normalized()
    o.data.transform(Matrix.Translation(Vector(at)) @ n.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(twist, 4, "Z"))
    return o


def grid(point, across, along, color, closed=False, sharp=60):
    """A patch: point(u, v) -> place; looks where u x v looks."""
    n = across if closed else across + 1
    v = [tuple(point(i / across, j / along)) for j in range(along + 1) for i in range(n)]
    f = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(along) for i in range(across)]
    colors = [color(i, j) for j in range(along) for i in range(across)] if callable(color) else [color] * len(f)
    return many("grid", v, f, colors, sharp)


def lit(o, light="#ffffff", dark="#3a2a4e", much=0.16, more=None):
    """The painted light of a wheel: it turns, so only the outer side is lighter; more(point, normal, colour) first."""
    def f(p, n, c):
        c = more(p, n, c) if more else c
        return mix(mix(c, light, much * max(0.0, n.x)), dark, much * max(0.0, -n.x))
    return dye(o, f)


def angle(p):
    return math.atan2(p[1], p[2])


def far(p):
    return math.hypot(p[1], p[2])


def bumps(p, size=1.0, seed=0.0):
    return noise.noise(Vector(p) * size + Vector((seed, seed * 0.7, 0)))


def exactly_round(o, others=()):
    """The biggest radius becomes 1."""
    r = max(math.hypot(v.co.y, v.co.z) for v in o.data.vertices)
    for q in (o, *others):
        q.data.transform(Matrix.Diagonal((1, 1 / r, 1 / r, 1)))


# --- the eight wheels ---

DOUGH, DOUGH_LIGHT, DOUGH_DARK = "#e6a552", "#f8d9a0", "#bb7430"
PINK, PINK_LIGHT, PINK_DARK = "#f27aa6", "#ffc0d6", "#d64f82"


@style
def wheel_donut():
    # a round body cut by a plane, soft as dough
    shape = [(-0.375, 0.60), (-0.335, 0.86), (-0.215, 0.970), (-0.115, 0.955), (0.0, 0.99), (0.20, 0.950), (0.335, 0.84), (0.37, 0.62), (0.30, 0.42), (0.10, 0.335), (-0.15, 0.335), (-0.32, 0.42)]

    def baked(p, n, c):
        if far(p) > 0.8:  # the light belt which every doughnut has, with a crease beside it
            wave = 0.03 * math.sin(angle(p) * 5)
            c = mix(c, DOUGH_LIGHT, 0.85 * smooth(0.17, 0.05, abs(p.x - 0.02 + wave)))
            c = mix(c, DOUGH_DARK, 0.75 * smooth(0.10, 0.24, -p.x) + 0.55 * smooth(0.10, 0.20, p.x))
        c = mix(c, DOUGH_DARK, 0.6 * smooth(0.5, 0.33, far(p)))
        return mix(c, DOUGH_DARK, 0.35 * max(0.0, bumps(p, 5)))
    parts = [lit(spin(shape, 28, DOUGH, closed=True, sharp=80), more=baked)]

    def edge(a):
        return 0.075 * math.sin(a * 8) + 0.035 * math.sin(a * 3 + 1)

    def drip(w):  # the last points of the icing: up on the side or over the shoulder
        t = 0.5 + w / 0.22
        x, r = np.interp(t, (0, 0.4, 1), (0.375, 0.320, 0.150)), np.interp(t, (0, 0.4, 1), (0.865, 0.935, 0.995))
        return (x + 0.035 * (1 - 0.6 * t), r - 0.035 * (1 - t)), (x + 0.012 * (1 - t) - 0.01, r + 0.012), (0.29 - 0.17 * t, 0.80 + 0.11 * t)

    def icing(u, v):  # from the hole over the front to the drops on the tread
        a = TAU * u
        w = edge(a)
        rows = ((0.24, 0.355), (0.355, 0.385 + 0.3 * w), (0.435, 0.52), (0.445, 0.69), (0.405 - 0.25 * w, 0.835 + 0.35 * w), *drip(w))
        x, r = rows[round(v * 7)]
        return x, r * math.sin(a), r * math.cos(a)
    parts.append(lit(grid(icing, 40, 7, PINK, closed=True, sharp=80), much=0.0, more=lambda p, n, c: mix(mix(mix(c, PINK_LIGHT, 0.75 * smooth(0.10, 0.03, abs(far(p) - 0.70 - 0.05 * math.sin(angle(p) * 3))) * (0.45 + 0.55 * math.sin(angle(p) + 0.9))),
                                                                                                               PINK_DARK, 0.0), PINK_DARK, 0.55 * smooth(0.46, 0.36, far(p)))))
    colors = ("#f5414a", "#ffd23c", "#36a6ea", "#ffd23c", "#36a6ea", "#f5414a", "#2fb457", "#ffd23c")
    rng = np.random.default_rng(5)
    k = 0
    for r, x, count, tilt in ((0.50, 0.435, 7, -0.2), (0.665, 0.45, 9, 0.0), (0.805, 0.420, 12, 0.42)):
        for i in range(count):
            a = TAU * (i + rng.uniform(-0.18, 0.18)) / count + r * 5
            n = (math.cos(tilt), math.sin(tilt) * math.sin(a), math.sin(tilt) * math.cos(a))
            one = many("bean", *bean(0.074, 0.025, 0.030), [colors[k % 8]] * 14, 80)
            parts.append(stamp(lit(one, much=0.0, more=lambda p, n_, c: mix(c, "#ffffff", 0.35 * (p.z > 0.02 and abs(p.x) < 0.05))), (x, r * math.sin(a), r * math.cos(a)), n, rng.uniform(0, math.pi)))
            k += 1
    return parts


def bean(long, wide, high):
    """A short round stick lying on a surface: points and faces (14 triangles)."""
    v = [(-long, 0, 0), (-long * 0.7, -wide, 0), (long * 0.7, -wide, 0), (long, 0, 0), (long * 0.7, wide, 0), (-long * 0.7, wide, 0), (-long * 0.72, 0, high), (long * 0.72, 0, high)]
    return v, [[1, 2, 7, 6], [4, 5, 6, 7], [2, 3, 7], [3, 4, 7], [5, 0, 6], [0, 1, 6]]


@style
def wheel_melon():
    dark, green, pale = "#1f6b33", "#79b843", "#a9d35c"
    around = 34
    # belts round the tread with jagged borders
    xs = (-0.375, -0.345, -0.265, -0.205, -0.10, -0.045, 0.06, 0.12, 0.225, 0.335, 0.375)
    rad = (0.92, 0.97, 0.99, 1.0, 1.0, 1.0, 1.0, 0.995, 0.99, 0.975, 0.935)
    belts = [dark, dark, green, dark, green, dark, green, dark, green, green]

    def jag(j, k, x, r):
        return (x + (0.022 if (k + (j // 2)) % 2 else -0.012) * (0.5 + 0.5 * math.sin(k * 1.7 + j * 3) ** 2) + 0.014 * math.sin(k * 0.9 + (j // 2) * 2), r) if 2 <= j <= 8 else (x, r)
    parts = [lit(spin(list(zip(xs, rad)), around, belts, jag, sharp=70), much=0.10, more=lambda p, n, c: mix(c, "#123f24", 0.30 * max(0.0, bumps(p, 6, 2))))]
    # the cut: skin, white, pale red, red; and the hole
    face = [(0.375, 0.935), (0.378, 0.885), (0.378, 0.80), (0.378, 0.72), (0.372, 0.45), (0.366, 0.20)]
    parts.append(lit(spin(face, around, ["#3f9a3c", "#eef4c4", "#fbb9a0", "#f4494f", "#f4494f"], sharp=80), much=0.06, more=lambda p, n, c: mix(c, "#ff7a72", 0.6 * smooth(0.6, 0.75, far(p)) * (far(p) < 0.75) + 0.25 * max(0.0, bumps(p, 5)))))
    parts.append(lit(spin([(0.366, 0.20), (-0.375, 0.20)], 18, "#4d9a4a"), more=lambda p, n, c: mix(c, "#1f5b30", 0.7 * smooth(0.3, -0.2, p.x))))
    flip(parts[-1])
    parts.append(lit(spin([(-0.375, 0.20), (-0.378, 0.80), (-0.375, 0.92)], 34, ["#f4494f", "#dfeeb0"]), much=0.1))
    for r, count, turn, size in ((0.345, 8, 0.5, 0.8), (0.475, 12, 0.0, 0.9), (0.625, 14, 0.5, 1.0)):
        for i in range(count):
            a = TAU * (i + turn) / count
            c, s = math.cos(a), math.sin(a)
            drop = [(0, 0.062), (0.027, 0.030), (0.032, -0.012), (0, -0.045), (-0.032, -0.012), (-0.027, 0.030)]
            line = [((r - size * h) * s + size * w * c, (r - size * h) * c - size * w * s) for w, h in drop]
            parts.append(dye(dome(line, "#3b1f1c", 0.376, 0.022)))
    return parts


def flip(o):
    o.data.flip_normals()
    return o


def lugs(count, r, high, rows, color, thick=0.60, tail=0.78):
    """Curved blocks of a tread on both sides: rows = [(x, how far turned, in steps), ...] from the middle to the shoulder; the last end lies lower."""
    step = TAU / count
    v, f = [], []
    for k in range(count):
        for s in (-1, 1):
            n0, m = len(v), len(rows)
            for i, (x, turn) in enumerate(rows):
                a = (k + (0.25 if s > 0 else -0.25) + turn) * step
                fall = (i / (m - 1)) ** 3
                q = r * (1 - 0.10 * fall)
                w = thick * step * (0.62 + 0.38 * min(1.0, i / 1.0)) / 2
                for d, h in ((-w, -0.02), (-w * tail, high), (w * tail, high), (w, -0.02)):
                    v.append((s * x, (q + h) * math.sin(a + d), (q + h) * math.cos(a + d)))
            part = []
            for i in range(m - 1):
                part += [[n0 + 4 * i + q, n0 + 4 * i + q + 1, n0 + 4 * i + q + 5, n0 + 4 * i + q + 4] for q in range(3)]
            part += [[n0 + 3, n0 + 2, n0 + 1, n0], [n0 + 4 * m - 4, n0 + 4 * m - 3, n0 + 4 * m - 2, n0 + 4 * m - 1]]
            f += part if s < 0 else [q[::-1] for q in part]
    return many("lugs", v, f, [color] * len(f), 30)


TYRE, BLOCK, PIT = "#2f323b", "#454a56", "#1c1e25"


def rubber(p, n, c):
    out = Vector((0, p.y, p.z)).normalized().dot(n)
    return mix(mix(c, "#7d8595", 0.20 * max(0.0, out) ** 3 + 0.10 * max(0.0, n.x)), PIT, 0.35 * smooth(0.955, 0.90, far(p)) * (far(p) > 0.86))


@style
def wheel_star():
    gold, deep, bright = "#f3b62c", "#a8690f", "#ffe680"
    parts = [dye(spin([(-0.36, 0.55), (-0.375, 0.80), (-0.28, 0.92), (0.28, 0.92), (0.375, 0.80), (0.365, 0.66), (0.30, 0.61)], 20, TYRE, sharp=60, caps=False), rubber),
             dye(lugs(12, 0.925, 0.075, [(0.015, -0.30), (0.14, 0.02), (0.27, 0.16), (0.372, 0.22)], BLOCK, 0.62), rubber)]
    parts.append(lit(spin([(0.30, 0.61), (-0.30, 0.57)], 18, "#b9791a", sharp=60)))
    flip_inside(parts[-1])
    parts.append(lit(spin([(-0.36, 0.56), (-0.28, 0.0)], 16, PIT, face=-1)))  # from the front one looks through the wheel

    def shine(p, n, c):
        return mix(mix(c, bright, 0.8 * max(0.0, n.z * 0.7 + n.x * 0.35 - 0.1)), deep, 0.75 * max(0.0, -n.z * 0.8 - n.x * 0.1))
    parts.append(dye(spin([(0.32, 0.655), (0.385, 0.645), (0.405, 0.60), (0.37, 0.555), (0.28, 0.555)], 20, gold, sharp=70), shine))
    parts.append(dye(tile(star(0.66, 0.285), gold, 0.22, 0.075, 0.03, x=0.20, sharp=5, rim=deep), shine))
    # the shield in the middle with a small star
    parts.append(dye(spin([(0.36, 0.27), (0.462, 0.262), (0.470, 0.235), (0.448, 0.225), (0.448, 0.0)], 16, [gold, bright, deep, gold], sharp=30), shine))
    parts.append(dye(tile(star(0.215, 0.092), "#ffd447", 0.028, 0.045, 0.04, x=0.446, sharp=5, rim=deep), shine))
    for k in range(5):
        y, z = at_angle(TAU * k / 5, 0.665)
        parts.append(dye(ball((0.40, y, z), 0.070, gold, around=7, rings=5), shine))
    return parts


@style
def wheel_daisy():
    white, blue = "#ffffff", "#c3cfde"
    parts = [lit(spin([(-0.375, 0.0), (-0.37, 0.72), (-0.30, 0.90), (-0.12, 0.945), (0.12, 0.945), (0.28, 0.90), (0.34, 0.72)], 18, blue, sharp=80), much=0.1)]

    def petal(long, wide, high, curl=0.0, n=4, across=4):
        """A round petal from the origin along +y, the top to +z."""
        def f(u, v):
            i = v * n
            v = float(np.interp(i, range(n + 1), (0, 0.42, 0.84, 1.0) if n == 3 else (0, 0.35, 0.70, 0.92, 1.0)))
            w = wide * float(np.interp(v, (0, 0.35, 0.70, 0.84, 0.92, 1.0), (0.42, 0.80, 1.0, 0.92, 0.76, 0.36)))
            s = 2 * u - 1
            return s * w, long * v, high * (1 - s * s) * (0.35 + 0.65 * math.sin(math.pi * min(0.98, v * 0.93 + 0.05))) - curl * v * v
        return grid(f, across, n, white, sharp=80)

    def silk(long, wide):
        def f(p, n, c):
            line = smooth(0.16, 0.0, abs(p.x) / wide) * smooth(0.75, 0.2, p.y / long)
            return mix(mix(c, "#9fb0c8", 0.65 * smooth(0.72, 1.0, abs(p.x) / wide)), "#c9d3e0", 0.75 * line + 0.6 * smooth(0.25, 0.0, p.y / long))
        return f
    count = 14
    for k in range(count):  # the flower on the outer side
        a = TAU * k / count
        o = dye(petal(0.66, 0.158, 0.075, curl=0.075), silk(0.66, 0.16))
        y, z = at_angle(a, 0.31)
        o.data.transform(Matrix.Translation((0.355 + 0.022 * (k % 2), y, z)) @ Matrix.Rotation(-a, 4, "X") @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
        parts.append(o)
    rng = np.random.default_rng(3)
    for j, x in enumerate((-0.265, -0.035, 0.185)):  # small petals all round the tread, a little criss-cross
        for k in range(12):
            a = TAU * (k + 0.5 * (j % 2) + rng.uniform(-0.12, 0.12)) / 12
            o = dye(petal(0.40, 0.125, 0.050, n=3, across=2), silk(0.40, 0.125))
            o.data.transform(Matrix.Translation((0, -0.20, 0)))
            n = Vector((0.0, math.sin(a), math.cos(a)))
            along = Vector((0, math.cos(a), -math.sin(a)))
            way = (along * math.cos(rng.uniform(-0.75, 0.75)) + Vector((1, 0, 0)) * math.sin(rng.uniform(-0.75, 0.75))).normalized()
            side = way.cross(n)
            r = 0.950 + 0.006 * (k % 2)
            m = Matrix((side, way, n)).transposed().to_4x4()
            for v in o.data.vertices:  # bent round the wheel
                v.co.z -= v.co.y ** 2 * 0.5
            o.data.transform(Matrix.Translation(n * r + Vector((x, 0, 0))) @ m)
            parts.append(o)
    for a0 in (0.4, 3.4):  # green sprigs
        line = [(0.02 + 0.05 * math.sin(t * 3), 1.0 * math.sin(a0 + t), 1.0 * math.cos(a0 + t)) for t in (0, 0.22, 0.44)]
        parts.append(lit(rope(line, 0.020, "#3f9b36", around=4, steps=1), much=0))
        for t, s in ((0.20, 1), (0.42, -1)):
            a = a0 + t
            leaf = many("leaf", *bean(0.095, 0.048, 0.028), ["#5cc04a"] * 14, 80)
            for v in leaf.data.vertices:
                v.co.x += 0.09
            n = Vector((0, math.sin(a), math.cos(a)))
            way = (Vector((s * 0.8, 0, 0)) + Vector((0, math.cos(a), -math.sin(a))) * 0.6).normalized()
            leaf.data.transform(Matrix.Translation(n * 0.985 + Vector((0.03, 0, 0))) @ Matrix((way, n.cross(way), n)).transposed().to_4x4())
            parts.append(lit(leaf, much=0))
    # the happy face
    bow = lambda y, z: 0.40 + 0.085 * math.sqrt(max(0.0, 1 - (y * y + z * z) / 0.40 ** 2))  # noqa: E731
    face = spin([(0.33, 0.405), (0.40, 0.412), (0.442, 0.355), (0.470, 0.23), (0.486, 0.004)], 20, "#ffd02e", sharp=80)
    parts.append(dye(face, lambda p, n, c: mix(mix(c, "#e08a14", 0.8 * smooth(0.33, 0.40, far(p)) + 0.25 * max(0.0, -n.z)), "#fff0a0", 0.55 * smooth(0.25, 0.0, math.hypot(p.y + 0.10, p.z - 0.17)))))
    ink, plain = "#4a2413", dict(high=0.012, bow=bow)
    for s in (-1, 1):
        parts += [dye(tile(oval(s * 0.115, 0.055, 0.040, 0.062, 9), ink, **plain)), dye(dome(oval(s * 0.115 - 0.012, 0.083, 0.015, 0.018, 6), "#ffffff", bow=bow, high=0.026)),
                  dye(dome(oval(s * 0.215, -0.055, 0.052, 0.036, 8), "#ff9a6e", bow=bow, high=0.012)),
                  dye(tile([(s * 0.125 + q * 0.045, 0.170 + 0.020 * (1 - q * q) + h) for q, h in ((-1, -0.008), (0, -0.008), (1, -0.008), (1, 0.008), (0, 0.010), (-1, 0.008))], ink, 0.010, bow=bow))]
    mouth = [(-0.105, -0.075), (-0.085, -0.130), (-0.045, -0.170), (0.0, -0.183), (0.045, -0.170), (0.085, -0.130), (0.105, -0.075), (0.05, -0.090), (0, -0.094), (-0.05, -0.090)]
    parts += [dye(tile(mouth, "#7d2318", **plain)), dye(tile(oval(0, -0.150, 0.048, 0.024, 8), "#ff8577", 0.018, bow=bow))]
    return parts


@style
def wheel_snow():
    red, dark, light = "#e23a3f", "#ab2130", "#f7696a"
    shape = [(-0.375, 0.55), (-0.355, 0.80), (-0.24, 0.915), (0.0, 0.925), (0.24, 0.91), (0.365, 0.80), (0.385, 0.62), (0.33, 0.42), (0.20, 0.31), (-0.20, 0.31), (-0.33, 0.40)]

    def lumpy(j, k, x, r):
        a = TAU * k / 26
        b = bumps((x * 3, math.sin(a) * 2.8, math.cos(a) * 2.8), 1.3, 4)
        return x * (1 + 0.16 * b), r + (0.09 * b if j not in (2, 3, 4) else 0.02 * b - 0.02)
    parts = [dye(spin(shape, 26, "#ffffff", lumpy, closed=True, sharp=80), lambda p, n, c: mix(mix(c, "#8db4dc", 0.75 * smooth(0.46, 0.32, far(p)) + 1.1 * max(0.0, -bumps(p, 4, 1)) * (far(p) > 0.4)), "#b9d3ee", 0.45 * max(0.0, -n.x)))]
    # the scarf: stitches like a herringbone
    count, xs = 44, [-0.265 + 0.0675 * i for i in range(7)]

    def knit(u, v):
        i, k = round(u * 6), v * count
        a = TAU * (k + (0.55 if i % 2 else 0.0)) / count
        r = (0.86, 0.972, 0.978, 0.981, 0.978, 0.972, 0.86)[i] + (0.004 if i % 2 else 0)
        return xs[i], r * math.sin(a), r * math.cos(a)
    parts.append(dye(grid(knit, 6, count, lambda i, j: red if j % 2 else "#c02b36", sharp=30), lambda p, n, c: mix(c, light, 0.25 * max(0.0, bumps(p, 3)))))

    def wool(a0, a1, x0, x1, r, rows, cols=4, thin=0.0):
        """A piece of the scarf lying on the tread from the angle a0 to a1."""
        def f(u, v):
            i = round(u * (cols + 2))
            q = min(max(i - 1, 0), cols) / cols
            a = a0 + (a1 - a0) * (v + (0.5 / rows if (i % 2 == 0 and 0 < i < cols + 2) else 0.0))
            h = r + 0.010 * math.sin(math.pi * q) if 0 < i < cols + 2 else 0.93
            return x0 + (x1 - x0) * q, h * math.sin(a), h * math.cos(a)
        return dye(grid(f, cols + 2, rows, lambda i, j: red if j % 2 else "#c02b36", sharp=30))
    parts.append(wool(0.18, 0.86, -0.235, -0.005, 1.0, 10))
    for i in range(6):  # its fringe
        x = -0.222 + 0.041 * i
        line = [(x, r * math.sin(a), r * math.cos(a)) for a, r in ((0.84, 0.995), (0.99 + 0.02 * (i % 2), 0.985))]
        parts.append(dye(rope(line, 0.016, dark if i % 2 else red, around=4, steps=1)))
    # the knot: a fat loop across
    for x, w, a in ((-0.215, 0.085, 0.10), (-0.07, 0.115, 0.08), (0.095, 0.085, 0.10)):
        parts.append(dye(ball((x, 0.955 * math.sin(a), 0.955 * math.cos(a)), (w, 0.165 if w > 0.1 else 0.125, 0.058), red, around=7, rings=5), lambda p, n, c: mix(mix(c, dark, 0.55 * (math.sin(p.y * 70 + abs(p.x + 0.07) * 40) > 0)), light, 0.3 * max(0.0, n.z))))
    return parts


@style
def wheel_orange():
    skin, deep = "#ff9310", "#ee6d08"

    def peel(p, n, c):
        c = mix(c, deep, 0.75 * max(0.0, bumps(p, 3.2, 1)) + 0.45 * smooth(0.1, 0.37, -p.x))
        return mix(c, "#ffbe45", 0.55 * max(0.0, bumps(p, 5.5, 7)))
    rows = [(-0.375, 0.80), (-0.355, 0.88), (-0.26, 0.955), (-0.13, 0.99), (0.0, 1.0), (0.13, 0.995), (0.25, 0.975), (0.335, 0.945), (0.375, 0.905)]
    parts = [dye(spin(rows, 36, skin, sharp=80), peel)]
    rng = np.random.default_rng(1)
    for k in range(64):  # pores
        a, x = TAU * k * 0.618034, rng.uniform(-0.27, 0.27)
        n = Vector((0.25 * x, math.sin(a), math.cos(a))).normalized()
        r = float(np.interp(x, [q[0] for q in rows], [q[1] for q in rows])) + 0.001
        s = rng.uniform(0.013, 0.022)
        dot = many("pore", [(s, 0, 0), (0, s, 0), (-s, 0, 0), (0, -s, 0)], [[0, 1, 2, 3]], ["#e06405" if k % 4 else "#ffc864"])
        parts.append(dye(stamp(dot, (x, r * math.sin(a), r * math.cos(a)), n)))
    pith = "#fff3cd"
    parts.append(dye(spin([(0.375, 0.905), (0.385, 0.875), (0.380, 0.0)], 36, [skin, pith], sharp=80)))
    parts.append(dye(spin([(-0.375, 0.80), (-0.37, 0.0)], 36, "#f9b04a")))
    count = 10
    for k in range(count):  # the slices
        a = TAU * k / count
        half = math.pi / count
        line = [(0.0, 0.135), (0.62 * half, 0.40), (0.80 * half, 0.66), (0.74 * half, 0.765), (0.40 * half, 0.805), (-0.40 * half, 0.805), (-0.74 * half, 0.765), (-0.80 * half, 0.66), (-0.62 * half, 0.40)]
        o = tile([at_angle(a + b, r) for b, r in line][::-1], "#ff9f1a", 0.020, 0.018, 0.10, x=0.380, sharp=70, rim="#f07c0c")
        juice = lambda p, n, c, a=a: mix(mix(c, "#ffc443", 0.65 * (far(p) < 0.62) * (far(p) > 0.45)), "#f58410", 0.5 * smooth(0.45, 0.15, far(p)))  # noqa: E731
        parts.append(dye(o, juice))
        for b, r0, r1, w in ((-0.38, 0.52, 0.70, 0.011), (0.10, 0.38, 0.55, 0.010), (0.36, 0.56, 0.72, 0.010)):  # drops of juice inside
            q = [at_angle(a + b * half - w / r0, r0), at_angle(a + b * half, r0 - 0.03), at_angle(a + b * half + w / r1, r1), at_angle(a + b * half, r1 + 0.03)][::-1]
            v = [(0.428 - 0.016 * abs(math.hypot(*p) - 0.55) / 0.2, *p) for p in q]
            parts.append(dye(many("juice", v, [[0, 1, 2, 3]], ["#ffd970"])))
    return parts


@style
def wheel_neon():
    parts = [dye(spin([(-0.36, 0.55), (-0.375, 0.80), (-0.29, 0.950), (0.29, 0.950), (0.375, 0.80), (0.362, 0.655), (0.30, 0.60)], 20, "#262a34", sharp=60), rubber),
             dye(spin([(-0.052, 0.95), (-0.045, 0.996), (0.045, 0.996), (0.052, 0.95)], 22, "#4a505e", sharp=40), rubber),
             dye(lugs(12, 0.952, 0.045, [(0.080, -0.25), (0.21, 0.12), (0.372, 0.34)], BLOCK, 0.80, 0.90), rubber)]
    rim, light, deep = "#6cc0ec", "#c4f0ff", "#2f628f"
    parts.append(dye(spin([(0.30, 0.61), (0.06, 0.54), (0.05, 0.0)], 14, ["#3f86b5", "#16283f"], sharp=60, face=1)))
    parts.append(dye(spin([(-0.36, 0.56), (-0.28, 0.0)], 16, PIT, face=-1)))
    steel = lambda p, n, c: mix(mix(c, light, 0.55 * max(0.0, n.x - 0.3) * (0.6 + 0.4 * math.sin(p.z * 9 + p.y * 5))), deep, 0.6 * max(0.0, -n.x * 0.5 + 0.4 - n.x))  # noqa: E731
    for k in range(7):  # pairs of spokes
        for s in (-1, 1):
            a = TAU * k / 7 + s * 0.035
            b = TAU * k / 7 + s * 0.20
            q = [at_angle(a + s * 0.10, 0.16), at_angle(b + s * 0.055, 0.575), at_angle(b - s * 0.050, 0.575), at_angle(a - s * 0.02, 0.18)]
            parts.append(dye(tile(q if s < 0 else q[::-1], rim, 0.13, 0.0, 0.04, x=0.20, sharp=20, walls=(0, 2), rim="#3f8fc4"), steel))
    parts.append(dye(spin([(0.20, 0.24), (0.355, 0.225), (0.375, 0.19), (0.372, 0.0)], 12, ["#3f8fc4", light, rim], sharp=30), steel))
    for k in range(5):
        y, z = at_angle(TAU * (k + 0.5) / 5, 0.160)
        parts.append(dye(dome(oval(y, z, 0.028, 0.028, 6), light, 0.374, 0.03)))
    parts.append(dye(spin([(0.31, 0.60), (0.375, 0.592), (0.36, 0.555), (0.25, 0.55)], 20, [rim, light, "#3f8fc4"], sharp=30), steel))
    # what shines by itself
    glow = []

    def neon(r, x, wide, a0=0.0, a1=TAU, n=26, lean=0.0):
        """A glowing pipe, white-blue in the middle."""
        whole = a1 - a0 > TAU - 0.01
        rows = ((-1.0, -0.010, "#18a9e8"), (-0.45, 0.020, "#7df0ff"), (0.45, 0.020, "#18a9e8"), (1.0, -0.010, None))

        def f(u, v):
            q, h, _ = rows[round((1 - u) * 3)]
            a = a0 + (a1 - a0) * v
            s = r + q * wide / 2 * (1 if whole or 0 < v < 1 else 0.45)
            return x + h - lean * q * wide / 2, s * math.sin(a), s * math.cos(a)
        o = grid(f, 3, n, lambda i, j: ("#22b8f2", "#c4fbff", "#22b8f2")[i], sharp=80)
        if sum(p.normal.x for p in o.data.polygons) < 0:
            o.data.flip_normals()
        return dye(o)
    glow.append(neon(0.655, 0.368, 0.070))
    glow.append(neon(0.105, 0.374, 0.034, n=8))
    glow += [neon(0.835, 0.370, 0.050, TAU * (k / 4 - 0.082), TAU * (k / 4 + 0.082), 4, 0.62) for k in range(4)]
    return parts, glow


@style
def wheel_cookie():
    dough, light, dark = "#dba055", "#f1c67f", "#a86a2e"
    shape = [(-0.375, 0.50), (-0.35, 0.78), (-0.235, 0.92), (-0.08, 0.965), (0.08, 0.965), (0.235, 0.92), (0.355, 0.78), (0.40, 0.56), (0.375, 0.36), (0.33, 0.30), (-0.32, 0.30)]

    def lumpy(j, k, x, r):
        a = TAU * k / 32
        b = bumps((x * 3, math.sin(a) * 3, math.cos(a) * 3), 1.2, 9)
        return (x * (1 + 0.10 * b), r * (1 + 0.035 * b)) if j < 8 else (x, r)

    def crumbs(p, n, c):
        c = mix(c, light, 1.3 * max(0.0, bumps(p, 3.4, 3)) + 0.15 * max(0.0, n.x))
        crack = abs(bumps((p.x * 1.4, p.y, p.z), 3.6, 11))
        return mix(c, dark, 0.75 * smooth(0.10, 0.0, crack) + 0.30 * max(0.0, -n.x) + 0.6 * max(0.0, bumps(p, 5, 5)))
    parts = [dye(spin(shape, 32, dough, lumpy, closed=True, sharp=80), crumbs)]
    brown = "#5a2f1d"
    parts.append(dye(spin([(0.34, 0.355), (0.415, 0.345), (0.43, 0.305), (0.405, 0.265), (0.30, 0.25), (-0.33, 0.25)], 22, ["#6b3a24", "#7d4830", "#7d4830", brown, brown], sharp=70), lambda p, n, c: mix(mix(c, "#a86a48", 0.35 * max(0.0, n.x)), "#2f1710", 0.6 * smooth(0.3, -0.2, p.x))))
    flip_inside(parts[-1])
    rng = np.random.default_rng(12)
    spots = [(TAU * (i + 0.25 * (i % 2)) / 9 + 0.2, 0.62 + 0.05 * (-1) ** i, 0.41, 0.25) for i in range(9)]
    spots += [(TAU * (i + 0.5) / 7, 0.87, 0.315, 0.95) for i in range(7)]
    spots += [(TAU * i * 0.618034 + 0.4, 0.955, -0.27 + 0.46 * ((i * 4) % 15) / 14, 1.5) for i in range(15)]
    for a, r, x, tilt in spots:  # lumps of chocolate
        s = rng.uniform(0.075, 0.112)
        n = Vector((math.cos(tilt), math.sin(tilt) * math.sin(a), math.sin(tilt) * math.cos(a)))
        v = [(s * q * math.cos(TAU * i / 5 + w), s * q * math.sin(TAU * i / 5 + w), h) for q, h, w in ((1.0, -0.025, 0.0), (0.66, 0.026, 0.0)) for i in range(5)]
        f = [[i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i] for i in range(5)] + [[5, 6, 7, 8, 9]]
        o = many("chip", v, f, ["#4a2416", "#6e3b25", "#5a2d1b", "#432013", "#7a452d", "#6b3822"], 10)
        o.data.transform(Matrix.Diagonal((1.0, rng.uniform(0.75, 1.1), 1.0, 1.0)))
        parts.append(dye(stamp(o, (x, r * math.sin(a), r * math.cos(a)), n, rng.uniform(0, TAU))))
    return parts


def flip_inside(o):
    """A pipe: the faces beside the hole look to the axle."""
    o.data.update()
    me = o.data
    bad = sum((p.normal.y * p.center.y + p.normal.z * p.center.z) * p.area for p in me.polygons if p.center.x < 0.2)
    if bad > 0:
        me.flip_normals()


def build(which):
    got = WHEELS[which]()
    parts, glow = got if isinstance(got, tuple) else (got, [])
    for o in parts:
        dye(o)
    wheel = made("Wheel", parts)
    one_surface(wheel, "soft")
    if glow:
        shine = made("Glow", glow)
        one_surface(shine, "glow")
        exactly_round(wheel, [shine])
        _hang(shine, wheel)
    else:
        exactly_round(wheel)
    return wheel
