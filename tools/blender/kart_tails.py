"""What stands on the back of a kart (docs/references/kart_spoilers.jpg), built by kart_looks.py: assets/models/kart/tail_<id>.glb.
The origin is the middle of the bottom, where it is screwed on; the front of the kart is -Y, so tails go to +Y. At most 1.5 m wide and 0.85 m high, the balloons 1.3 m.
Nodes: Body, SwayTail, SwayWingL (+x), SwayWingR, SwayBalloons (all with the origin in their joint), SpinKey (turns round its height). One surface each."""
import math

import bpy
import numpy as np
from mathutils import Matrix

import shapes
from kart_cars import TAU, one_surface, smooth, spline
from kart_wheels import many
from furniture_kit import ball, box, dye, look, made, mesh_of, mix, place, rope, slab, stick, turned

TAILS = {}
STEEL, STEEL_LIGHT, STEEL_DARK = "#8c9bb0", "#ccd8e6", "#56647a"


def tail(make):
    TAILS[make.__name__.rstrip("_")] = make
    return make


def shaded(o, light="#ffffff", dark="#3b2c55", much=0.22, more=None):
    """Painted light from above."""
    def f(p, n, c):
        c = more(p, n, c) if more else c
        return mix(mix(c, light, much * 0.9 * max(0.0, n.z)), dark, much * max(0.0, 0.25 - n.z) + much * 0.6 * smooth(0.12, 0.0, p.z))
    return dye(o, f)


def side(outline, x0, x1, color, **more):
    """A board seen from the side: outline = (y, z)."""
    line = [(-y, z) for y, z in outline]
    if sum(line[k - 1][0] * line[k][1] - line[k][0] * line[k - 1][1] for k in range(len(line))) < 0:
        line = line[::-1]
    o = slab(line, -abs(x1 - x0) / 2, abs(x1 - x0) / 2, color, **more)
    return place(o, ((x0 + x1) / 2, 0, 0), (0, 0, -math.pi / 2))


def steel(o):
    return shaded(o, STEEL_LIGHT, STEEL_DARK, 0.5)


def bracket(wide, high, long=0.26, y=0.0, color=STEEL, thick=0.05, axle=True):
    """Two plates with a round bolt between them."""
    r = 0.055
    line = [(y - long * 0.42, 0.0), (y + long * 0.58, 0.0), (y + long * 0.58, 0.045), (y + 0.075, 0.08)] + [(y + r * math.cos(a), high + r * math.sin(a)) for a in np.linspace(0, math.pi, 6)] + [(y - 0.085, 0.09), (y - long * 0.42, 0.045)]
    parts = [steel(side(line, s * wide / 2 - thick / 2, s * wide / 2 + thick / 2, color)) for s in (-1, 1)]
    if axle:
        parts.append(steel(stick((-wide / 2 - thick, y, high), (wide / 2 + thick, y, high), 0.032, color, around=8)))
    return parts


# --- wing ---

@tail
def wing():
    red, dark, white = "#e2343c", "#a01c2c", "#fff8f0"
    parts = []
    for s in (-1, 1):  # stands
        parts.append(shaded(side([(-0.20, 0.0), (0.16, 0.0), (0.19, 0.03), (0.17, 0.065), (-0.17, 0.065), (-0.21, 0.035)], s * 0.27 - 0.085, s * 0.27 + 0.085, red, bevel=0.016), "#ff8f88", dark, 0.45))
        parts.append(shaded(side([(-0.10, 0.05), (0.09, 0.05), (0.07, 0.40), (-0.05, 0.40)], s * 0.27 - 0.05, s * 0.27 + 0.05, red, bevel=0.014), "#ff8f88", dark, 0.45))
        end = [(-0.31, 0.24), (-0.10, 0.215), (0.24, 0.44), (0.295, 0.52), (0.30, 0.76), (0.27, 0.80), (0.17, 0.815), (0.10, 0.79), (-0.28, 0.51), (-0.33, 0.44)]
        parts.append(shaded(side(end, s * 0.69 - 0.032, s * 0.69 + 0.032, red, bevel=0.018, segments=1), "#ff8f88", dark, 0.45))

    def plank(y, z, long, lean, stripes):
        """Through the whole width, thicker in front, with white stripes."""
        ring = [(-0.5, 0.0), (-0.42, 0.040), (-0.10, 0.052), (0.30, 0.030), (0.5, 0.0), (0.30, -0.018), (-0.10, -0.022), (-0.42, -0.018)]
        xs = [-0.67] + [q for m in stripes for q in (m - 0.085, m + 0.085)] + [0.67]
        c, s = math.cos(lean), math.sin(lean)
        v = [(x, y + a * long * c - b * s, z + a * long * s + b * c) for x in xs for a, b in ring]
        n = len(ring)
        f = [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(len(xs) - 1) for k in range(n)]
        colors = [white if i % 2 else red for i in range(len(xs) - 1) for k in range(n)]
        return shaded(many("plank", v, shapes._outwards(v, f), colors, 60), "#ff9a90", dark, 0.22)
    parts += [plank(-0.11, 0.405, 0.42, 0.20, (-0.25, 0.25)), plank(0.13, 0.665, 0.33, 0.34, (-0.25, 0.25))]
    made("Body", parts)


# --- wings ---

def feather(root, tip, wide, thick=0.016, y=0.0, hollow=0.0):
    """A round feather in the plane x-z with a ridge on both sides."""
    root, tip = np.array(root, float), np.array(tip, float)
    d = tip - root
    side_ = np.array((-d[1], d[0])) / np.linalg.norm(d)
    rows = ((0.0, 0.40), (0.55, 1.0), (0.87, 0.94), (1.0, 0.46))
    v = []
    for t, w in rows:
        m = root + d * t
        for q, h in ((-1, 0.0), (0, 1.0), (1, 0.0), (0, -1.0)):
            p = m + side_ * q * w * wide / 2
            v.append((p[0], y + h * thick * (1 - 0.55 * t), p[1]))
    f = [[i * 4 + k, i * 4 + (k + 1) % 4, i * 4 + 4 + (k + 1) % 4, i * 4 + 4 + k] for i in range(len(rows) - 1) for k in range(4)] + [[12, 13, 14, 15]]
    o = mesh_of("feather", v, shapes._outwards(v, f), look("#ffffff"))
    o.data.use_auto_smooth, o.data.auto_smooth_angle = True, math.radians(120)

    def silk(p, n, c):
        t = float(np.dot(np.array((p.x, p.z)) - root, d) / np.dot(d, d))
        edge = abs(float(np.dot(np.array((p.x, p.z)) - root - d * t, side_))) / (wide / 2)
        return mix(mix(c, "#9db2d2", 0.60 * smooth(0.60, 0.05, t)), "#9fb3d2", 0.50 * smooth(0.45, 1.0, edge))
    return dye(o, silk)


@tail
def wings():
    made("Body", bracket(0.17, 0.17))
    for name, s in (("SwayWingL", 1), ("SwayWingR", -1)):
        arm = [(0.0, 0.0), (0.055, 0.09), (0.085, 0.24), (0.15, 0.37), (0.30, 0.50), (0.45, 0.59)]
        parts = []
        long = [((0.18, 0.37), (0.625, 0.670), 0.140), ((0.17, 0.32), (0.655, 0.520), 0.145), ((0.16, 0.26), (0.635, 0.375), 0.142), ((0.13, 0.19), (0.570, 0.245), 0.135), ((0.10, 0.12), (0.470, 0.135), 0.125), ((0.05, 0.05), (0.350, 0.045), 0.110)]
        parts += [feather(a, b, w, 0.020, 0.006 * (k % 2)) for k, (a, b, w) in enumerate(long)]
        middle = [((0.17, 0.35), (0.450, 0.490), 0.125), ((0.15, 0.28), (0.455, 0.370), 0.125), ((0.12, 0.21), (0.415, 0.260), 0.118), ((0.09, 0.13), (0.345, 0.165), 0.108), ((0.05, 0.06), (0.250, 0.080), 0.095)]
        short = [((0.12, 0.30), (0.300, 0.365), 0.105), ((0.10, 0.22), (0.290, 0.260), 0.100), ((0.07, 0.13), (0.225, 0.165), 0.090)]
        for front in (-1, 1):
            parts += [feather(a, b, w, 0.018, front * 0.026) for a, b, w in middle] + [feather(a, b, w, 0.018, front * 0.050) for a, b, w in short]
        parts.append(dye(rope([(x, 0, z) for x, z in arm], [0.038, 0.050, 0.058, 0.056, 0.042, 0.014], "#ffffff", around=6, steps=2, up=(0, 1, 0)), lambda p, n, c: mix(c, "#9fb3d2", 0.45 * max(0.0, -n.z) + 0.5 * smooth(0.08, 0.0, p.z))))
        o = made(name, parts)
        for v in o.data.vertices:  # swept back a little, the left one is the mirror of the right one
            far = math.hypot(v.co.x, v.co.z)
            v.co.y += 0.30 * far * far
            v.co.x *= s
            v.co.z *= 0.97
        if s < 0:
            o.data.flip_normals()
        o.data.free_normals_split()
        o.data.use_auto_smooth, o.data.auto_smooth_angle = True, math.radians(80)
        o.location = (s * 0.085, 0, 0.17)


# --- fish ---

def fin(roots, tips, color, tip_color, thick=0.022, rays=9, sway=0.0, inner=0.45, dark="#d9660f"):
    """A fin standing in the plane y-z between two lines: rays run from the roots to the tips, light and dark ones in turn."""
    rows = (0.0, 0.40, 0.74, 1.0)
    v = []
    for face in (-1, 1):
        for i in range(rays * 2 + 1):
            t = i / (rays * 2)
            a, b = np.array(spline(roots, t * (len(roots) - 1))), np.array(spline(tips, t * (len(tips) - 1)))
            for q in rows:
                p = a + (b - a) * q
                h = thick * (1 - 0.75 * q) * (1.0 if i % 2 else 0.45) * (0 if i in (0, rays * 2) or q == 1.0 else 1)
                v.append((face * h + sway * q * q, p[0], p[1]))
    m, k0 = len(rows), len(rows) * (rays * 2 + 1)
    f, colors = [], []
    for face in (0, 1):
        for i in range(rays * 2):
            for j in range(m - 1):
                q = [k0 * face + i * m + j, k0 * face + (i + 1) * m + j, k0 * face + (i + 1) * m + j + 1, k0 * face + i * m + j + 1]
                f.append(q if face else q[::-1])
                colors.append(color)
    o = many("fin", v, f, colors, 180)
    if sum(p.normal.x * p.center.x * p.area for p in o.data.polygons) < 0:
        o.data.flip_normals()

    layer = [(i, q) for _ in (0, 1) for i in range(rays * 2 + 1) for q in rows]
    key = {}
    for p, l in zip(v, layer):
        key[tuple(round(c, 4) for c in p)] = l

    def ray(p, n, c):
        i, q = key.get(tuple(round(c_, 4) for c_ in p), (1, 0.5))
        c = mix(c, tip_color, 0.95 * smooth(inner, 0.95, q))
        return mix(c, dark, (0.55 if i % 2 == 0 else 0.0) * (1 - 0.6 * smooth(0.5, 1.0, q)))
    return dye(o, ray)


@tail
def fish():
    orange, stripe, cream = "#f9942c", "#dc6515", "#ffe0b0"
    keys = [(-0.36, 0.205, 0.375, 0.235), (-0.20, 0.235, 0.380, 0.265), (0.02, 0.225, 0.390, 0.255), (0.22, 0.155, 0.420, 0.180), (0.36, 0.090, 0.450, 0.115), (0.45, 0.062, 0.470, 0.095)]  # y, half width, middle, half height
    around = 20
    ys = [-0.36]
    for m in (-0.22, -0.09, 0.03, 0.15, 0.26):
        ys += [m - 0.028, m + 0.034]
    ys += [0.35, 0.47]
    spine = np.array(keys)

    def at(y):
        t = float(np.interp(y, spine[:, 0], range(len(keys))))
        return spline(keys, t)
    v, f, colors = [], [], []
    for j, y in enumerate(ys):
        for i in range(around):
            a = TAU * i / around  # 0 = the top
            down = min(1.0, (1 - math.cos(a)) / 1.35)
            q = y
            if 0 < j < len(ys) - 2:  # the stripes get thin on the sides and lean
                mid = (ys[j] + ys[j + 1]) / 2 if j % 2 else (ys[j] + ys[j - 1]) / 2
                q = mid + (y - mid) * (1 - 0.92 * down) + 0.03 * down
            _, w, z, h = at(q)
            v.append((w * math.sin(a), q, z + h * math.cos(a)))
    for j in range(len(ys) - 1):
        for i in range(around):
            f.append([j * around + i, j * around + (i + 1) % around, (j + 1) * around + (i + 1) % around, (j + 1) * around + i])
            colors.append(stripe if j % 2 and 0 < j < len(ys) - 2 and abs((i + 0.5) / around - 0.5) > 0.13 else orange)
    o = many("body", v, shapes._outwards(v, f), colors, 80)

    def skin(p, n, c):
        c = mix(c, cream, 0.85 * smooth(-0.35, -0.95, n.z))
        return mix(mix(c, "#ffc766", 0.6 * max(0.0, n.z) ** 2), "#c9560f", 0.25 * max(0.0, -n.z))
    parts = [dye(o, skin)]
    # the cut in front with a light edge
    cut = many("cut", [(q[0] * k, -0.360 - e, 0.375 + (q[2] - 0.375) * k) for k, e in ((1.0, 0.0), (0.93, 0.012)) for q in v[:around]], [[i, (i + 1) % around, around + (i + 1) % around, around + i] for i in range(around)] + [[around + i for i in range(around)]], ["#ffb65a"] * around + ["#ff9d48"], 20)
    if sum(p.normal.y * p.area for p in cut.data.polygons) > 0:
        cut.data.flip_normals()
    parts.append(dye(cut))
    parts.append(fin([(-0.24, 0.62), (-0.05, 0.63), (0.18, 0.57), (0.26, 0.54)], [(-0.10, 0.80), (0.04, 0.845), (0.20, 0.76), (0.37, 0.70)], "#fb9a34", "#f07c1c", 0.020, 6, inner=0.6))
    for s in (-1, 1):  # side fins
        o = fin([(0, 0.05), (0, 0.0), (0, -0.05)], [(0.22, 0.12), (0.30, 0.0), (0.20, -0.13)], "#fb9a34", cream, 0.016, 4)
        parts.append(place(o, (s * 0.195, -0.02, 0.30), (0, -s * 0.55, -s * 0.75)))
    # shiny scales
    for s in (-1, 1):
        for y, a in ((-0.29, 0.75), (-0.155, 0.95), (-0.03, 0.80), (0.09, 0.95)):
            _, w, z, h = at(y)
            n = np.array((s * math.sin(a), 0, math.cos(a)))
            c = np.array((w * n[0], y, z + h * n[2])) + n * 0.004
            along = np.array((s * math.cos(a), 0, -math.sin(a)))
            parts.append(dye(facing(many("glint", [tuple(c + along * p + np.array((0, q, 0))) for p, q in ((0.035, 0), (0, 0.016), (-0.035, 0), (0, -0.016))], [[0, 1, 2, 3]], ["#ffd98a"]), n)))
    parts += bracket(0.20, 0.17, 0.24, -0.40, STEEL_DARK)
    parts.append(steel(box((0, -0.16, 0.07), (0.16, 0.36, 0.14), STEEL_DARK, bevel=0.02, segments=1)))
    made("Body", parts)
    root = (0, 0.42, 0.468)
    t = [fin([(0.41, 0.555), (0.455, 0.505), (0.455, 0.43), (0.41, 0.385)], [(0.80, 0.85), (0.915, 0.815), (0.80, 0.60), (0.735, 0.445), (0.83, 0.30), (0.93, 0.155), (0.76, 0.115)], orange, "#ffeccb", 0.034, 10, inner=0.35),
         dye(stick((0, 0.40, 0.462), (0, 0.50, 0.475), 0.052, orange, around=8, end=0.03))]
    made("SwayTail", t, pivot=root)


def facing(o, n):
    if sum(np.dot(p.normal, n) * p.area for p in o.data.polygons) < 0:
        o.data.flip_normals()
    return o


# --- dino ---

@tail
def dino():
    green, light, dark, belly = "#57a843", "#8fd05e", "#2f7436", "#c3d97a"
    keys = [(-0.38, 0.225, 0.345, 0.245), (-0.18, 0.245, 0.350, 0.262), (0.05, 0.225, 0.375, 0.235), (0.28, 0.165, 0.440, 0.175), (0.48, 0.110, 0.535, 0.118), (0.66, 0.066, 0.640, 0.072), (0.82, 0.034, 0.715, 0.038), (0.93, 0.008, 0.735, 0.010)]
    around, steps = 18, 2
    n = (len(keys) - 1) * steps
    v, f, colors = [], [], []
    for j in range(n + 1):
        y, w, z, h = spline(keys, j / steps)
        for i in range(around):
            a = TAU * i / around
            v.append((w * math.sin(a), y + 0.25 * (h * math.cos(a)) * smooth(0.0, 0.5, y) * -1.0, z + h * math.cos(a)))
    for j in range(n):
        for i in range(around):
            f.append([j * around + i, j * around + (i + 1) % around, (j + 1) * around + (i + 1) % around, (j + 1) * around + i])
            colors.append((belly if j % 2 else "#a9c765") if abs((i + 0.5) / around - 0.5) < 0.16 else green)

    def hide(p, nn, c):
        c = mix(c, light, 0.55 * max(0.0, nn.z) * (0.6 + 0.4 * math.sin(p.y * 31) * math.sin(p.x * 34)))
        return mix(c, dark, 0.35 * max(0.0, 0.2 - nn.z))
    parts = [dye(many("tail", v, shapes._outwards(v, f), colors, 80), hide)]
    first = v[:around]
    cut = many("cut", [(q[0] * k, -0.380 - e, 0.345 + (q[2] - 0.345) * k) for k, e in ((1.0, 0.0), (0.92, 0.014)) for q in first], [[i, (i + 1) % around, around + (i + 1) % around, around + i] for i in range(around)] + [[around + i for i in range(around)]], [light] * around + ["#6cc256"], 20)
    parts.append(dye(facing(cut, np.array((0, -1, 0)))))

    def on(y, a):
        t = float(np.interp(y, [k[0] for k in keys], range(len(keys))))
        _, w, z, h = spline(keys, t)
        nn = np.array((math.sin(a) / w, 0, math.cos(a) / h))
        nn[1] = 0.0
        return np.array((w * math.sin(a), y, z + h * math.cos(a))), nn / np.linalg.norm(nn)
    for s in (-1, 1):  # scales: dark arcs with a light spot
        for y, a, r in ((-0.20, 0.95, 0.060), (-0.10, 0.70, 0.058), (-0.09, 1.20, 0.058), (0.01, 0.95, 0.054), (0.10, 0.70, 0.048), (0.11, 1.22, 0.048), (0.20, 0.95, 0.042)):
            p, nn = on(y, a)
            along = np.cross((0, 1, 0), nn)
            line = [(math.cos(b), math.sin(b)) for b in np.linspace(-math.pi / 2, math.pi / 2, 6)]
            pts = [tuple(p + nn * 0.008 + np.array((0, 1, 0)) * r * k * c_ + along * r * k * s_ + nn * (0.006 * (k < 1) - 0.010 * s_ * s_ * k)) for k in (1.0, 0.72) for c_, s_ in line]
            m = len(line)
            o = many("scale", pts, [[i, i + 1, m + i + 1, m + i] for i in range(m - 1)] + [[m + i for i in range(m)]], ["#3f8a37"] * (m - 1) + ["#6fbb50"], 180)
            parts.append(dye(facing(o, nn)))
    for y, r, high in ((-0.24, 0.088, 0.200), (0.01, 0.076, 0.175), (0.23, 0.060, 0.150), (0.42, 0.046, 0.115), (0.60, 0.033, 0.085)):  # spikes
        p, _ = on(y, 0.0)
        lean = 0.10 + 0.5 * smooth(0.0, 0.5, y)
        o = turned([(r * 1.0, -0.02), (r * 0.98, 0.02), (r * 0.70, high * 0.55), (r * 0.34, high * 0.90), (0.0, high)], (0, 0, 0), "#f3cb55", around=9, sharp=80)
        o = dye(o, lambda q, nn, c, high=high: mix(mix(c, "#fff0a8", 0.7 * max(0.0, nn.z * 0.6 - nn.x * 0.4)), "#bd8a24", 0.6 * smooth(high * 0.4, 0.0, q.z)))
        parts.append(place(o, tuple(p), (lean, 0, 0)))
    # the block under it: earth with moss
    earth = many("earth", [(x * k, y0 * m - 0.36, z) for z, k, m in ((0.0, 0.125, 1.15), (0.15, 0.110, 1.0), (0.225, 0.075, 0.8)) for x, y0 in ((-1, -0.13), (1, -0.13), (1, 0.30), (-1, 0.30))],
                 [[4 * j + i, 4 * j + (i + 1) % 4, 4 * j + 4 + (i + 1) % 4, 4 * j + 4 + i] for j in range(2) for i in range(4)] + [[8, 9, 10, 11]], ["#8a6238"] * 4 + ["#7eae42"] * 5, 25)
    body = [shaded(earth, "#d7ee8a", "#4a2f22", 0.35)]
    for x, h in ((-0.09, 0.05), (-0.04, 0.075), (0.02, 0.045), (0.075, 0.065)):  # moss hanging down
        body.append(dye(facing(many("moss", [(x - 0.032, -0.507, 0.155), (x + 0.032, -0.507, 0.155), (x + 0.016, -0.513, 0.155 - h * 0.7), (x, -0.514, 0.155 - h), (x - 0.016, -0.513, 0.155 - h * 0.7)], [[0, 1, 2, 3, 4]], ["#7eae42"]), np.array((0, -1, 0)))))
    made("Body", body)
    made("SwayTail", parts, pivot=(0, -0.38, 0.345))


# --- jets ---

JET = (0.31, 0.43, 0.405)  # x, the end of the nozzle, z

@tail
def jets():
    silver, orange, dark = "#c4cedb", "#f0822c", "#454f60"
    parts = []
    prof = ((-0.40, 0.095), (-0.40, 0.158), (-0.43, 0.170), (-0.425, 0.196), (-0.37, 0.212), (-0.365, 0.218), (-0.25, 0.236), (-0.245, 0.230), (-0.05, 0.234), (0.12, 0.215), (0.26, 0.175), (0.43, 0.150), (0.43, 0.120), (0.33, 0.10), (0.33, 0.0))
    colors = ["#2f3a4c", "#5a677b", "#e4ebf3", silver, silver, orange, orange, silver, silver, silver, dark, "#8590a2", "#2a303c", "#ffb35a"]

    def metal(p, n, c):
        a = math.atan2(p.x, p.z - JET[2])
        c = mix(c, "#ffffff", (0.75 * smooth(0.35, 0.0, abs(a - 0.35)) + 0.35 * max(0.0, n.z)) * (0.35 if c[0] > c[2] * 1.5 else 1.0))
        return mix(c, "#56637a", 0.55 * max(0.0, -n.z) + 0.25 * smooth(0.30, 0.0, abs(abs(a) - 1.5)))
    for s in (-1, 1):
        around = 16
        v = [(r * math.sin(TAU * k / around), y, JET[2] + r * math.cos(TAU * k / around)) for y, r in prof for k in range(around)]
        f = [[j * around + k, j * around + (k + 1) % around, (j + 1) * around + (k + 1) % around, (j + 1) * around + k] for j in range(len(prof) - 1) for k in range(around)]
        o = many("jet", v, shapes._outwards(v, f), [c for c in colors for _ in range(around)], 35)
        one = [dye(o, metal)]
        # the hub: shining blue, a golden nose
        one.append(dye(place(turned([(0.100, 0.0), (0.085, 0.012), (0.060, 0.018)], (0, 0, 0), "#38c9f5", around=12, sharp=80), (0, -0.395, JET[2]), (math.pi / 2, 0, 0)), lambda p, n, c: mix(c, "#d8fbff", 0.5 * smooth(0.10, 0.05, math.hypot(p.x, p.z - JET[2])))))
        one.append(dye(place(turned([(0.066, 0.0), (0.060, 0.030), (0.040, 0.075), (0.0, 0.115)], (0, 0, 0), "#f6c34a", around=10, sharp=80), (0, -0.40, JET[2]), (math.pi / 2, 0, 0)), lambda p, n, c: mix(mix(c, "#fff2b0", 0.7 * max(0.0, n.z)), "#b57a1c", 0.4 * max(0.0, -n.z))))
        for a in (0.7, 2.0, 5.5):  # rivets
            one.append(dye(ball((0.232 * math.sin(a), -0.305, JET[2] + 0.232 * math.cos(a)), 0.014, "#ffd9a8", around=5, rings=3)))
        blade = [(-0.12, 0.0), (0.18, 0.0), (0.24, 0.17), (0.20, 0.19), (0.06, 0.145)]
        tall = side([(y, JET[2] + 0.205 + z * 1.15) for y, z in blade], -0.018, 0.018, orange, bevel=0.010)
        one.append(shaded(tall, "#ffc07a", "#a8481a", 0.45))
        wide = side(blade, -0.018, 0.018, orange, bevel=0.010)
        one.append(shaded(place(wide, (s * 0.20, 0.02, JET[2] - 0.05), (0, s * 1.85, 0)), "#ffc07a", "#a8481a", 0.45))
        for o in one:
            parts.append(place(o, (s * JET[0], 0, 0)))
        # feet
        parts.append(steel(side([(-0.15, 0.0), (0.19, 0.0), (0.17, 0.05), (-0.13, 0.05)], s * 0.25 - 0.085, s * 0.25 + 0.085, STEEL, bevel=0.012)))
        parts.append(steel(side([(-0.09, 0.04), (0.12, 0.04), (0.10, 0.22), (-0.07, 0.22)], s * 0.25 - 0.045, s * 0.25 + 0.045, STEEL, bevel=0.010)))
    parts.append(steel(box((0, 0.02, 0.028), (0.50, 0.11, 0.045), STEEL, bevel=0.010, segments=1)))
    parts.append(steel(box((0, 0.0, JET[2] + 0.02), (0.30, 0.30, 0.075), "#aab6c6", bevel=0.02, segments=1)))
    made("Body", parts)


# --- key ---

@tail
def key():
    gold, light, dark = "#eeb230", "#ffe88c", "#a46a14"

    def shine(p, n, c):
        c = mix(c, light, 0.75 * max(0.0, n.z) ** 2 + 0.40 * max(0.0, -n.x * 0.6 - n.y * 0.5))
        return mix(c, dark, 0.45 * max(0.0, -n.z) + 0.40 * max(0.0, n.x * 0.7 + n.y * 0.3))
    parts = [turned([(0.200, 0.0), (0.212, 0.018), (0.212, 0.050), (0.195, 0.065), (0.128, 0.068), (0.128, 0.165), (0.112, 0.185), (0.075, 0.188)], (0, 0, 0), gold, around=18, sharp=40)]
    parts += [ball((0.168 * math.cos(a), 0.168 * math.sin(a), 0.064), (0.018, 0.018, 0.012), light, around=6, rings=4) for a in np.arange(8) * TAU / 8 + 0.35]
    for k in range(2):  # ears of the collar
        ear = slab([(-0.050, 0.0), (0.050, 0.0), (0.050, 0.055), (0.030, 0.090), (-0.030, 0.090), (-0.050, 0.055)], -0.175, -0.10, gold, bevel=0.008)
        parts.append(place(ear, (0, 0, 0.060), (0, 0, math.pi * k + 0.75)))
        parts.append(place(ball((0, -0.176, 0.050), (0.024, 0.010, 0.024), dark, around=7, rings=4), (0, 0, 0.060), (0, 0, math.pi * k + 0.75)))
    made("Body", [dye(o, shine) for o in parts])
    spin = [turned([(0.062, 0.17), (0.062, 0.33), (0.088, 0.335), (0.092, 0.35), (0.092, 0.50), (0.080, 0.515), (0.052, 0.520), (0.050, 0.62), (0.036, 0.635), (0.0, 0.637)], (0, 0, 0), gold, around=14, sharp=40)]
    # the two rings, a plate between them
    mid, big, small, thick = (0.205, 0.640), 0.195, 0.092, 0.050
    for s in (-1, 1):
        n = 18
        ring_ = ((small, -thick + 0.012), (small + 0.012, -thick), (big - 0.018, -thick), (big, -thick + 0.018), (big, thick - 0.018), (big - 0.018, thick), (small + 0.012, thick), (small, thick - 0.012))
        v = [(s * mid[0] + r * math.sin(TAU * k / n), y, mid[1] + r * math.cos(TAU * k / n)) for r, y in ring_ for k in range(n)]
        m = len(ring_)
        f = [[j * n + k, j * n + (k + 1) % n, ((j + 1) % m) * n + (k + 1) % n, ((j + 1) % m) * n + k] for j in range(m) for k in range(n)]
        spin.append(many("ring", v, shapes._outwards(v, f), [gold] * len(f), 40))
    spin.append(slab([(-0.115, 0.485), (-0.05, 0.445), (0.05, 0.445), (0.115, 0.485), (0.135, 0.56), (0.12, 0.70), (0.10, 0.805), (0.05, 0.765), (0.0, 0.752), (-0.05, 0.765), (-0.10, 0.805), (-0.12, 0.70), (-0.135, 0.56)], -thick + 0.002, thick - 0.002, gold, bevel=0.012))
    made("SpinKey", [dye(o, shine) for o in spin])


# --- rainbow ---

@tail
def rainbow():
    bands = ["#8a52c4", "#3f8fe0", "#4fb74c", "#ffd23f", "#f0413f"]
    n, z0, deep, r0, r1 = 20, 0.155, 0.105, 0.325, 0.685
    radii = np.linspace(r0, r1, 6)
    a = [math.pi * k / n for k in range(n + 1)]
    v, f, colors = [], [], []

    def strip(p, q, color, away):
        """A band along the arch between two edges, looking to away(angle)."""
        base = len(v)
        for w in a:
            for r, y in (p, q):
                v.append((r * math.cos(w), y, z0 + r * math.sin(w)))
        for k in range(n):
            quad = [base + 2 * k, base + 2 * k + 1, base + 2 * k + 3, base + 2 * k + 2]
            m = np.cross(np.array(v[quad[1]]) - v[quad[0]], np.array(v[quad[2]]) - v[quad[0]])
            f.append(quad if np.dot(m, away((a[k] + a[k + 1]) / 2)) > 0 else quad[::-1])
            colors.append(color)
    for k, c in enumerate(bands):
        for y in (-1, 1):
            strip((radii[k], y * deep), (radii[k + 1], y * deep), c, lambda w, y=y: np.array((0, y, 0)))
    e = 0.02
    strip((r1, -deep), (r1 + e, -deep + 0.03), "#ff7a70", lambda w: np.array((math.cos(w), -1, math.sin(w))))
    strip((r1 + e, -deep + 0.03), (r1 + e, deep - 0.03), "#e63a3c", lambda w: np.array((math.cos(w), 0, math.sin(w))))
    strip((r1 + e, deep - 0.03), (r1, deep), "#ff7a70", lambda w: np.array((math.cos(w), 1, math.sin(w))))
    strip((r0, -deep), (r0, deep), "#7440ad", lambda w: -np.array((math.cos(w), 0, math.sin(w))))
    o = many("arch", v, f, colors, 40)
    o.data.transform(Matrix.Diagonal((0.86, 1, 0.97, 1)))
    parts = [dye(o, lambda p, m, c: mix(mix(c, "#ffffff", 0.16 * smooth(0.45, 0.85, p.z) + 0.05), "#4a3a80", 0.18 * smooth(0.40, 0.15, p.z)))]
    for s in (-1, 1):
        puffs = [((0.435, 0, 0.225), 0.135), ((0.285, -0.045, 0.190), 0.105), ((0.590, -0.02, 0.190), 0.110), ((0.375, -0.120, 0.165), 0.105), ((0.505, -0.115, 0.170), 0.105), ((0.380, 0.120, 0.170), 0.108), ((0.510, 0.115, 0.175), 0.104)]
        for (x, y, z), r in puffs:
            o = ball((s * x, y, z), (r * 1.08, r, r * 0.95), "#ffffff", around=8, rings=6)
            parts.append(dye(o, lambda p, m, c: mix(mix(c, "#8fbbe6", 0.85 * max(0.0, -m.z) + 0.40 * smooth(0.22, 0.09, p.z)), "#cfe4f7", 0.35 * smooth(0.3, -0.2, m.z))))
        parts.append(steel(box((s * 0.435, 0, 0.045), (0.17, 0.22, 0.09), "#a9a9b2", bevel=0.018, segments=1)))
    made("Body", parts)


# --- balloons ---

@tail
def balloons():
    made("Body", bracket(0.20, 0.13, 0.28))
    parts = [dye(rope([(-0.055 + 0.022 * k, 0.040 * math.cos(k * 2.1), 0.13 + 0.040 * math.sin(k * 2.1)) for k in range(6)], 0.013, "#cdb795", around=4, steps=2))]
    string = "#d9c8ae"
    for color, dark, light, (x, y, z), r in (("#ef3f47", "#a81c33", "#ff9a94", (-0.265, 0.05, 0.830), 0.205), ("#2f8ee0", "#1b55a5", "#93d0ff", (0.265, 0.05, 0.810), 0.205), ("#ffcb2b", "#d98a10", "#fff09a", (0, -0.03, 1.035), 0.222)):
        lean = x * 0.75
        prof = [(0.0, -1.20), (0.20, -1.14), (0.52, -0.92), (0.80, -0.60), (0.96, -0.22), (1.0, 0.15), (0.92, 0.52), (0.72, 0.82), (0.40, 1.03), (0.0, 1.10)]
        o = turned([(r * a, r * b) for a, b in prof], (0, 0, 0), color, around=14, sharp=180)

        def rubber(p, n, c, dark=dark, light=light, r=r):
            c = mix(mix(c, dark, 0.60 * max(0.0, -n.z * 0.8 + n.x * 0.35)), light, 0.45 * max(0.0, n.z * 0.6 - n.x * 0.5))
            return c
        parts.append(place(dye(o, rubber), (x, y, z), (0, lean, 0)))
        for front in (-1, 1):  # a window shines in it, seen from both sides
            for a, b, w, h in ((-0.62, 0.55, 0.16, 0.24), (-0.70, 0.12, 0.07, 0.09)):
                c = np.array((math.sin(a) * math.cos(b), front * math.cos(a) * math.cos(b), math.sin(b)))
                u = np.cross((0, 0, 1), c)
                u /= np.linalg.norm(u)
                t = np.cross(c, u)
                pts = []
                for q in [c] + [c + (u * w * math.cos(TAU * k / 9) + t * h * math.sin(TAU * k / 9)) for k in range(9)]:
                    q = q / np.linalg.norm(q)
                    out = np.interp(q[2], [e[1] / 1.10 for e in prof[1:-1]], [math.hypot(*e) for e in prof[1:-1]])
                    pts.append(tuple(q * out * r * 1.022))
                o = many("shine", pts, [[0, 1 + k, 1 + (k + 1) % 9] for k in range(9)], [light] * 9, 180)
                parts.append(place(dye(facing(o, c), lambda p, n, c_: mix(c_, "#ffffff", 0.55)), (x, y, z), (0, lean, 0)))
        end = np.array((x - math.sin(lean) * r * 1.20, y, z - math.cos(lean) * r * 1.20))
        parts.append(place(dye(turned([(0.036, -0.045), (0.026, -0.030), (0.010, -0.008), (0.024, 0.016)], (0, 0, 0), color, around=7, sharp=80), lambda p, n, c, dark=dark: mix(c, dark, 0.35)), tuple(end), (0, lean, 0)))
        parts.append(dye(rope([tuple(end - (0, 0, 0.03)), (end[0] * 0.72, y * 0.7, 0.13 + (end[2] - 0.13) * 0.62), (end[0] * 0.20 + 0.008, 0, 0.30), (end[0] * 0.05, 0, 0.14)], 0.0085, string, around=4, steps=3), lambda p, n, c: mix(c, "#8d7455", 0.4 * max(0.0, -n.x))))
    made("SwayBalloons", parts, pivot=(0, 0, 0.13))


def build(which):
    TAILS[which]()
    lo, hi = np.full(3, 9.0), np.full(3, -9.0)
    bpy.context.view_layer.update()
    for o in [q for q in bpy.data.objects if q.type == "MESH"]:
        one_surface(o, "shine" if which in ("jets", "key", "balloons", "wing") else "soft")
        p = np.array([o.matrix_world @ v.co for v in o.data.vertices])
        lo, hi = np.minimum(lo, p.min(axis=0)), np.maximum(hi, p.max(axis=0))
    print("model size x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f" % tuple(np.stack([lo, hi], 1).ravel()))
