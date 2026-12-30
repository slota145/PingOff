"""The funny machines of the penguin building site (docs/references/site_machines_4.jpg and _5.jpg): robot, vacuum, snowball, firetruck, monster, magnet
and two loose things: snowball_ball (radius 1 m) and magnet_shoe (hangs from its origin). How they are made: site_machines.py.
Here no node is turned (only the pipes and rods of the rams), also not the wheels on the right side: all turn round the same way.
The glass of the vacuum is a ball seen from inside: its near wall is not drawn, so the rubble in it shows without any transparency.
tools/blender/build.sh "site_machines_3.py [id ...]"   (writes only these; machines.json keeps the rest)"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_machines import *  # noqa: E402,F401,F403
from site_clay import Clay  # noqa: E402
import site_machines  # noqa: E402

GOLD, MILK, IRON = "#f8b024", "#eceef1", "#9a9ea8"
GRASS, ICE, FIRE, VIOLET, TANGERINE, STAR = "#45ab3c", "#58a9de", "#df332d", "#8a49bd", "#f58a1f", "#efb548"
CREAM = "#f3e3b4"

MACHINES = {}


def machine(make):
    MACHINES[make.__name__] = make
    return make


# --- small helpers ---

def slab(outline, s, a, b, color, bevel=0.03, segments=1, narrow=None):
    """A plate on one side of the machine: from x = a to b, s = 1 left, -1 right."""
    return plate(outline, min(s * a, s * b), max(s * a, s * b), color, bevel, segments, narrow=narrow)


def drop(parts, test):
    """Takes the pieces away whose middle passes the test."""
    keep = []
    for o in parts:
        v = np.array([q.co for q in o.data.vertices])
        if test((v.min(axis=0) + v.max(axis=0)) / 2, v.max(axis=0) - v.min(axis=0)):
            bpy.data.objects.remove(o, do_unlink=True)
        else:
            keep.append(o)
    return keep


def hang_wheels(spots, make):
    """spots = {"F": (x, y, z), ...}: one wheel on the left and one on the right for each; make() = the parts of a wheel, its outside to +x."""
    for s, side in ((1, "L"), (-1, "R")):
        one = made("Wheel", [place(o, (0, 0, 0), (0, 0, 0 if s > 0 else math.pi)) for o in make()])
        for name, (x, y, z) in spots.items():
            o = bpy.data.objects.new("Wheel" + name + side, one.data)
            bpy.context.collection.objects.link(o)
            o.location = (s * x, y, z)
        bpy.data.objects.remove(one)


def measured(*far):
    """long, wide, high without the parts named (and what hangs on them)."""
    bpy.context.view_layer.update()

    def out(o):
        while o:
            if o.name in far or o.name.startswith(("Ram", "Rod")):
                return True
            o = o.parent
        return False
    v = np.array([o.matrix_world @ p.co for o in bpy.data.objects if o.type == "MESH" and not out(o) for p in o.data.vertices])
    lo, hi = v.min(axis=0), v.max(axis=0)
    return {"long": round(float(hi[1] - lo[1]), 2), "wide": round(float(hi[0] - lo[0]), 2), "high": round(float(hi[2]), 2)}


def snow(*lumps):
    """Snow lying on something: (at, size, seed, turn)."""
    c = Clay()
    for at, size, seed, turn in lumps:
        c.snow(at, size, seed, turn=turn)
    return c.part("snow")


def tail_pipe(x, y, z, r=0.07):
    """A short exhaust under the back; gives the parts and where the smoke comes out."""
    o = turned([(r * 0.8, -0.30), (r, -0.28), (r, 0.10), (r * 1.25, 0.11), (r * 1.25, 0.22), (r * 0.9, 0.225)], (0, 0, 0), GREY, around=10)
    hole = turned([(r * 0.9, 0.226), (0.01, 0.228)], (0, 0, 0), BLACK, around=10)
    return [place(q, (x, y, z), (-math.pi / 2, 0, 0)) for q in (o, hole)], (x, y + 0.26, z)


def grille(y, z0, z1, half, count, rim=GREY, inside=DARK, bars=IRON):
    """A round framed grille that looks to the front."""
    parts = [facing(middle_rect(half, z0, z1, 0.10), y - 0.05, y + 0.06, rim, 0.03)]
    parts.append(facing(middle_rect(half - 0.07, z0 + 0.07, z1 - 0.07, 0.06), y - 0.057, y, inside, 0.0))
    step = (z1 - z0 - 0.14) / count
    return parts + slats(0, y - 0.05, (z0 + z1) / 2, count, half * 2 - 0.13, step, bars, step * 0.5)


def star(s, x, y, z, r, turn=0.0, color=STAR):
    """A flat star on a side wall."""
    line = [((r if k % 2 == 0 else r * 0.46) * math.sin(TAU * k / 10 + turn) + y, (r if k % 2 == 0 else r * 0.46) * math.cos(TAU * k / 10 + turn) + z) for k in range(10)]
    return slab(line, s, x - 0.01, x + 0.010, color, 0.0)


def shield(point, wide, high, thick, color, nu=6, nv=4, corner=0.55):
    """A plate that lies on a round body: point(u, v) = (place, way out) on its skin; wide and high = half sizes in u and v."""
    v, f = [], []
    for q, h in ((1.0, -0.01), (1.0, thick * 0.6), (0.94, thick)):
        for i in range(nu + 1):
            for k in range(nv + 1):
                a, b = 2 * i / nu - 1, 2 * k / nv - 1
                p, n = point(a * wide * q * math.sqrt(1 - corner * b * b / 2), b * high * q * math.sqrt(1 - corner * a * a / 2))
                v.append(tuple(np.array(p) + np.array(n) * h))
    at = lambda r, i, k: r * (nu + 1) * (nv + 1) + i * (nv + 1) + k  # noqa: E731
    f += [[at(2, i, k), at(2, i + 1, k), at(2, i + 1, k + 1), at(2, i, k + 1)] for i in range(nu) for k in range(nv)]
    rim = [(i, 0) for i in range(nu)] + [(nu, k) for k in range(nv)] + [(i, nv) for i in range(nu, 0, -1)] + [(0, k) for k in range(nv, 0, -1)]
    for r in (0, 1):
        for a, b in zip(rim, rim[1:] + rim[:1]):
            f.append([at(r, *a), at(r, *b), at(r + 1, *b), at(r + 1, *a)])
    used = sorted({i for q in f for i in q})
    new = {i: k for k, i in enumerate(used)}
    o = mesh_of("shield", [v[i] for i in used], [[new[i] for i in q] for q in f], look(color))
    site_machines.fix_loop(o, 0, 0)
    middle = o.data.polygons[(nu // 2) * nv + nv // 2]
    if middle.normal.dot(Vector(point(0, 0)[1])) < 0:
        o.data.flip_normals()
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.use_auto_smooth, o.data.auto_smooth_angle = True, math.radians(50)
    return o


# --- the robot ---

EGG = {"z": 3.20, "high": 1.13, "r": 1.20, "deep": 0.96}


def egg_r(z, k=1.0):
    t = abs(z - EGG["z"]) / (EGG["high"] * k)
    return EGG["r"] * k * max(0.0, 1 - t ** 2.35) ** 0.47


def egg_hit(p, d):
    """Where a line from inside goes through the skin of the belly."""
    p, d = np.array(p, float), np.array(d, float)
    lo, hi = 0.0, 3.0
    for _ in range(40):
        t = (lo + hi) / 2
        q = p + d * t
        lo, hi = (t, hi) if math.hypot(q[0], q[1] / EGG["deep"]) < egg_r(q[2]) else (lo, t)
    return p + d * lo


def egg_shape(k=1.0, floor=None, around=32, rows=14, color=GOLD):
    prof = []
    for a in np.linspace(-math.pi / 2, math.pi / 2, rows + 1):
        z = EGG["z"] + EGG["high"] * k * math.sin(a)
        if floor is None or z > floor + 0.05:
            prof.append((max(egg_r(z, k), 0.03), z))
    if floor is not None:
        prof.insert(0, (egg_r(floor, k), floor))
    return turned(prof, (0, 0, 0), color, around=around, sharp=80, deep=EGG["deep"])


def disc(at, s, r, half, color, cap=GREY, around=13):
    """A round joint on one side: its outside, with a smaller cap, looks to s."""
    o = spun([(-half, r, color), (half * 0.7, r, color), (half, r * 0.88, color), (half, r * 0.68, cap), (half + 0.04, r * 0.60, cap)], around)
    return place(o, at, (0, 0, 0 if s > 0 else math.pi))


def limb(profile, at, lean, color, around=16, sharp=40):
    """Turned round a line that hangs down from at and leans to the front: profile = [(radius, metres down), ...]."""
    return place(turned([(r, -t) for r, t in profile][::-1], (0, 0, 0), color, around=around, sharp=sharp), at, (-lean, 0, 0))


@machine
def robot():
    main = GOLD
    dark, inside = deeper(main, 0.22), "#59616e"
    hips = 1.92
    # the belly: hollow, with a big window and a round hatch behind the head, so that the camera behind sees the penguin too
    wind = rounded([(-0.80, 2.74, 0.34), (0.80, 2.74, 0.34), (0.74, 3.90, 0.38), (-0.74, 3.90, 0.38)], n=6)
    aim, lean = np.array((0, 0.05, 3.42)), 0.78
    way = np.array((0, math.sin(lean), math.cos(lean)))
    hatch = place(turned([(0.54, 0.0), (0.54, 2.0)], (0, 0, 0), main, around=24), tuple(aim), (-lean, 0, 0))
    belly = carve(egg_shape(), [egg_shape(0.90, 2.34, 20, 9, inside), facing(wind, -2.5, 0.0, MILK, 0.0), hatch])
    parts = [belly]
    rim = [egg_hit((x, 0, z), (0, -1, 0)) + np.array((0, -0.01, 0)) for x, z in wind]
    parts.append(rope([tuple(p) for p in rim], 0.085, MILK, around=7, steps=1, closed=True, up=(0, 1, 0)))
    side = np.array((0, math.cos(lean), -math.sin(lean)))
    parts.append(rope([tuple(egg_hit(aim + 0.54 * (np.array((math.cos(a), 0, 0)) + side * math.sin(a)), way)) for a in np.linspace(0, TAU, 21)[:-1]], 0.06, MILK, around=5, steps=1, closed=True, up=tuple(way)))
    parts += chair(0, 0.62, 2.34, 0.82, 0.55)
    parts += steering(0, -0.62, 2.34, 0.52, 0.17)

    def front(u, v, z0):
        p = egg_hit((u, 0, z0 + v), (0, -1, 0))
        e = egg_hit((u + 0.01, 0, z0 + v), (0, -1, 0)), egg_hit((u, 0, z0 + v + 0.01), (0, -1, 0))
        n = np.cross(e[0] - p, e[1] - p)
        return p, n / np.linalg.norm(n)

    def top(u, v):
        p = egg_hit((u, v - 0.40, 3.4), (0, 0, 1))
        e = egg_hit((u + 0.01, v - 0.40, 3.4), (0, 0, 1)), egg_hit((u, v - 0.39, 3.4), (0, 0, 1))
        n = np.cross(e[0] - p, e[1] - p)
        return p, n / np.linalg.norm(n)
    parts.append(shield(lambda u, v: front(u, v, 2.50), 0.42, 0.115, 0.035, MILK, 6, 2))
    parts.append(shield(top, 0.33, 0.22, 0.035, MILK, 4, 4))
    for u, v in ((-0.27, 0.13), (0.27, 0.13), (-0.25, -0.14), (0.25, -0.14)):
        p, n = top(u, v)
        parts.append(bolt(tuple(p + n * 0.035), 0.026, IRON, (0, 0, 1)))
    for u in (-0.33, 0.33):
        p, n = front(u, 0.02, 2.50)
        parts.append(bolt(tuple(p + n * 0.035), 0.026, IRON, (0, 1, 0)))
    for s in (-1, 1):
        # the big eyes on top and the small lamps under the window
        at = (s * 0.56, -0.52, 4.24)
        parts.append(place(turned([(0.10, 0.40), (0.22, 0.34), (0.275, 0.20), (0.285, -0.06)][::-1], (0, 0, 0), main, around=14), at, (-math.pi / 2, 0, 0)))
        parts += lamp((at[0], at[1] - 0.06, at[2]), 0.225, GREY, 0.10)
        parts.append(slab(rounded([(-0.66, 3.92), (-0.30, 3.92), (-0.32, 4.16), (-0.62, 4.16)], 0.05, 2), s, 0.46, 0.66, main, 0.04))
        p, n = front(s * 0.70, 0, 2.57)
        parts += [place(o, tuple(p + n * 0.03), (0, 0, s * 0.62)) for o in lamp((0, 0, 0), 0.115, GREY, 0.08)]
        # what the shoulders turn in
        parts.append(place(spun([(0.09, 0.52, DARK), (0.13, 0.52, DARK), (0.17, 0.47, DARK), (0.17, 0.40, DARK), (0.21, 0.36, GREY), (0.30, 0.30, GREY)], 18), (s * 1.02, 0, 3.36), (0, 0, 0 if s > 0 else math.pi)))
        for k in range(6):
            a = TAU * (k + 0.5) / 6
            parts.append(bolt((s * 1.18, 0.455 * math.cos(a), 3.36 + 0.455 * math.sin(a)), 0.034, GREY))
        parts.append(disc((s * 0.36, 0, hips), s, 0.27, 0.10, DARK, DARK))
    # a line round the belly, up to the window
    line = [(egg_r(3.05) * math.cos(a), EGG["deep"] * egg_r(3.05) * math.sin(a), 3.05) for a in np.linspace(-0.80, math.pi + 0.80, 27)]
    parts.append(rope(line, 0.012, dark, around=3, steps=1))
    # neck and hips
    parts.append(turned([(0.40, 1.98), (0.50, 2.02), (0.50, 2.07), (0.44, 2.09), (0.56, 2.14), (0.62, 2.20)], (0, 0, 0), DARK, around=22))
    parts.append(plate(rounded([(-0.34, 2.02, 0.10), (0.34, 2.02, 0.10), (0.30, 1.70, 0.14), (0.14, 1.56, 0.12), (-0.14, 1.56, 0.12), (-0.30, 1.70, 0.14)], n=3), -0.34, 0.34, main, 0.08, 2))
    parts.append(facing(rounded([(-0.20, 1.90), (0.20, 1.90), (0.13, 1.72), (-0.13, 1.72)], 0.05, 2), -0.365, -0.30, main, 0.02))
    # the box on its back with the pipe
    parts.append(plate(rounded([(0.95, 2.62), (1.40, 2.66, 0.14), (1.40, 3.22, 0.14), (0.98, 3.26)], 0.05, 3), -0.58, 0.58, main, 0.09, 2))
    parts += [box((0, 1.40, 2.80 + k * 0.10), (0.56, 0.05, 0.05), BLACK, 0.012) for k in range(4)]
    for s in (-1, 1):
        parts.append(turned([(0.10, 2.36), (0.15, 2.38), (0.15, 2.60), (0.11, 2.66)], (s * 0.34, 1.16, 0), DARK, around=12))
    parts.append(turned([(0.19, 3.00), (0.22, 3.04), (0.22, 3.42), (0.18, 3.46), (0.12, 3.47)], (0.78, 0.98, 0), main, around=16))
    pipe, end = chimney((0.78, 0.98, 3.44), 0.94, 0.10, GREY)
    parts += pipe
    body = made("Body", parts, (0, 0, hips))
    marker("Seat", (0, 0.10, 2.38), 0.0, body)
    marker("Exhaust", end, 0.0, body)
    for s, name in ((1, "L"), (-1, "R")):
        # the arm: a round shoulder, a white bone, the elbow
        joint, elbow = np.array((s * 1.36, 0, 3.36)), np.array((s * 1.66, -0.14, 2.52))
        parts = [ball((s * 1.52, 0, 3.38), 0.45, main, around=18, rings=10)]
        parts.append(place(spun([(0.0, 0.25, GREY), (0.05, 0.24, GREY), (0.09, 0.16, GREY)], 16), (s * 1.90, 0, 3.38), (0, 0, 0 if s > 0 else math.pi)))
        a = np.array((s * 1.55, -0.02, 3.10))
        parts.append(stick(tuple(a), tuple(a + (elbow - a) * 0.22), 0.26, DARK, around=14))
        parts.append(stick(tuple(a + (elbow - a) * 0.16), tuple(a + (elbow - a) * 0.72), 0.215, MILK, around=14))
        parts.append(stick(tuple(a + (elbow - a) * 0.6), tuple(elbow), 0.15, DARK, around=10))
        parts.append(disc((elbow[0] - s * 0.02, elbow[1], elbow[2]), s, 0.24, 0.20, main))
        arm_ = made("Arm" + name, parts, tuple(joint), body)
        # the forearm with the huge fist
        tilt = 0.40
        parts = [limb([(0.17, 0.05), (0.21, 0.14), (0.21, 0.22), (0.17, 0.30)], (0, 0, 0), 0, DARK, 12)]
        parts.append(limb([(0.24, 0.20), (0.33, 0.23), (0.37, 0.32), (0.43, 0.86), (0.44, 0.90)], (0, 0, 0), 0, main, 18))
        parts.append(limb([(0.44, 0.885), (0.475, 0.90), (0.475, 1.05), (0.44, 1.075), (0.30, 1.08)], (0, 0, 0), 0, MILK, 18))
        parts.append(limb([(0.27, 1.05), (0.27, 1.18)], (0, 0, 0), 0, DARK, 14))
        slope = lambda t: float(np.interp(t, (0.32, 0.86), (0.37, 0.43)))  # noqa: E731
        for turn, w in ((-math.pi / 2, 0.42), (0.35 if s > 0 else math.pi - 0.35, 0.40)):
            def skin(u, v, turn=turn):
                r = slope(0.58 - v)
                c = np.array((math.cos(turn + u / r), math.sin(turn + u / r), 0))
                return c * r + np.array((0, 0, -(0.58 - v))), c
            parts.append(shield(skin, w * 0.62, 0.21, 0.03, main, 4, 2))
            for u, v in ((-0.19, 0.14), (0.19, 0.14), (-0.19, -0.14), (0.19, -0.14)):
                p, n = skin(u, v)
                parts.append(ball(tuple(p + n * 0.03), 0.02, dark, around=5, rings=3))
        # the hand is closed: its back looks away from the robot, the fingers curl under it
        parts.append(box((s * 0.03, 0, -1.40), (0.50, 0.70, 0.46), main, 0.12, segments=2))
        parts.append(box((-s * 0.04, 0, -1.58), (0.38, 0.62, 0.30), DARK, 0.05))
        parts.append(box((s * 0.27, 0, -1.36), (0.06, 0.46, 0.26), main, 0.03))
        for k in range(4):
            y, q = (k - 1.5) * 0.178, 1.0 - 0.05 * abs(k - 1.3)
            parts.append(ball((s * 0.17, y, -1.60), (0.115, 0.088, 0.11), main, around=7, rings=4))
            parts.append(box((s * 0.13, y, -1.70), (0.21 * q, 0.158, 0.26 * q), main, 0.05, (0, s * 0.18, 0)))
            parts.append(box((-s * 0.08, y, -1.80), (0.24 * q, 0.154, 0.18), main, 0.05, (0, s * 0.12, 0)))
            parts.append(box((-s * 0.24, y, -1.67), (0.17, 0.150, 0.24 * q), main, 0.05, (0, -s * 0.12, 0)))
        parts.append(box((-s * 0.08, -0.38, -1.42), (0.26, 0.20, 0.30), main, 0.06, (0.3, 0, 0)))
        parts.append(box((-s * 0.24, -0.38, -1.62), (0.22, 0.19, 0.24), main, 0.06, (0.15, s * 0.5, 0)))
        for o in parts:
            place(o, tuple(elbow), (-tilt, -s * 0.05, 0))
        made("Fist" + name, parts, tuple(elbow), arm_)
        # the leg: hip, white thigh, knee
        hip, knee = (s * 0.52, 0, hips), (s * 0.66, -0.06, 1.12)
        parts = [disc((s * 0.68, 0, hips), s, 0.29, 0.20, main)]
        parts.append(plate(rounded([(-0.20, 1.86), (0.20, 1.86), (0.15, 1.22), (-0.24, 1.18)], 0.08, 3), s * 0.68 - 0.17, s * 0.68 + 0.17, MILK, 0.06))
        parts.append(plate(rounded([(-0.30, 1.86, 0.1), (0.22, 1.86, 0.1), (0.19, 1.66, 0.06), (-0.29, 1.62, 0.06)], n=2), s * 0.68 - 0.20, s * 0.68 + 0.20, main, 0.05))
        parts.append(place(spun([(-0.24, 0.13, DARK), (0.24, 0.13, DARK)], 12), knee))
        leg = made("Leg" + name, parts, hip)
        # the shin with its boot
        x = knee[0]
        parts = [disc((x + s * 0.14, 0.03, 1.12), s, 0.17, 0.11, GREY), disc((x - s * 0.14, 0.03, 1.12), -s, 0.17, 0.11, GREY)]
        parts.append(plate(rounded([(-0.27, 1.06, 0.10), (0.25, 1.04, 0.10), (0.36, 0.42, 0.10), (0.20, 0.30, 0.08), (-0.24, 0.34, 0.08), (-0.36, 0.44, 0.08)], n=3), x - 0.32, x + 0.32, main, 0.10, 2, narrow=lambda y, z: 0.86 if z > 0.8 else 1.0))
        parts.append(ball((x, -0.27, 1.12), (0.23, 0.17, 0.26), main, around=12, rings=7, rot=(0.12, 0, 0)))
        parts.append(facing(rounded([(x - 0.12, 0.80), (x + 0.12, 0.80), (x + 0.09, 0.60), (x - 0.09, 0.60)], 0.03, 2), -0.375, -0.26, main, 0.02))
        parts.append(disc((x + s * 0.27, 0.17, 0.42), s, 0.16, 0.09, GREY, IRON))
        parts.append(ball((x, 0.0, 0.34), (0.22, 0.26, 0.16), DARK, around=12, rings=6))
        parts.append(turned([(0.30, 0.03), (0.315, 0.12), (0.29, 0.24), (0.23, 0.34), (0.15, 0.40), (0.05, 0.42)], (x, -0.16, 0), MILK, around=14, sharp=70, deep=1.25))
        parts.append(turned([(0.31, 0.0), (0.335, 0.03), (0.335, 0.12), (0.30, 0.20), (0.22, 0.265), (0.10, 0.295), (0.02, 0.30)], (x, -0.40, 0), main, around=16, sharp=70, deep=1.12))
        parts.append(plate(rounded([(-0.45, 0.0), (0.42, 0.0, 0.04), (0.46, 0.18, 0.10), (0.34, 0.33, 0.10), (0.12, 0.26), (0.06, 0.11), (-0.45, 0.10)], 0.04, 3), x - 0.31, x + 0.31, main, 0.06))
        made("Shin" + name, parts, knee, leg)
    return measured()


# --- the vacuum ---

@machine
def vacuum():
    main = GRASS
    dark = deeper(main, 0.20)
    r, fy, by, wx = 0.70, -1.38, 1.40, 1.00
    dy = -0.80
    parts = post_cabin(main, dy)
    # frame, bumpers, axles, the round tank between the wheels
    parts.append(box((0, 0.0, 0.92), (0.90, 4.2, 0.42), DARK, 0.06))
    parts.append(box((0, -2.14, 0.92), (1.30, 0.26, 0.36), GREY, 0.07, segments=2))
    parts.append(box((0, 2.16, 0.92), (1.50, 0.24, 0.34), GREY, 0.07, segments=2))
    parts.append(box((0, dy + 0.4, 1.20), (1.42, 1.44, 0.20), main, 0.05))
    for y in (fy, by):
        parts.append(stick((-wx, y, r), (wx, y, r), 0.13, DARK, around=10))
    for s in (-1, 1):
        o = turned([(0.22, -0.44), (0.28, -0.40), (0.28, -0.25), (0.26, -0.24), (0.26, 0.24), (0.28, 0.25), (0.28, 0.40), (0.22, 0.44)], (0, 0, 0), GREY, around=14)
        parts.append(place(o, (s * 0.80, 0.0, 0.88), (math.pi / 2, 0, 0)))
        parts.append(turned([(0.07, 1.10), (0.09, 1.12), (0.09, 1.19), (0.06, 1.21)], (s * 0.80, 0.0, 0), GREY, around=10))
        parts.append(rope([(s * 0.62, 0.30, 0.95), (s * 0.62, 0.46, 1.02), (s * 0.60, 0.50, 1.35), (s * 0.56, 0.62, 1.52)], 0.075, GREY, around=8, steps=2, up=(1, 0, 0)))
        parts.append(bolt((s * 0.655, -2.14, 0.92), 0.06, IRON))
        # wings with a flat top over the wheels
        for line in ([(-2.20, 1.26, 0.0), (-1.92, 1.58, 0.12), (-0.94, 1.58, 0.12), (-0.50, 1.10, 0.0), (-0.56, 1.04, 0.0), (-0.98, 1.46, 0.10), (-1.88, 1.46, 0.10), (-2.14, 1.18, 0.0)],
                     [(0.50, 1.12, 0.0), (0.90, 1.60, 0.12), (1.86, 1.60, 0.12), (2.28, 1.24, 0.0), (2.22, 1.17, 0.0), (1.82, 1.48, 0.10), (0.94, 1.48, 0.10), (0.57, 1.06, 0.0)]):
            parts.append(slab(rounded(line, n=2), s, 0.50, 1.33, main, 0.045))
        parts.append(slab(rounded([(-1.90, 0.95), (-0.95, 0.95), (-0.95, 1.50), (-1.90, 1.50)], 0.05, 2), s, 0.46, 0.60, dark, 0.02))
        # lamps beside the bonnet
        parts.append(stick((s * 0.50, -1.72, 1.96), (s * 0.72, -1.76, 2.08), 0.05, DARK, around=6))
        parts += lamp((s * 0.74, -1.84, 2.12), 0.18, GREY, 0.24)
        for k in range(5):
            y = -1.66 + k * 0.115
            parts.append(plate(rounded([(y, 1.62), (y + 0.05, 1.62), (y + 0.05, 1.94), (y, 1.94)], 0.024, 2), s * 0.575 - 0.012, s * 0.575 + 0.012, dark, 0.0))
        parts.append(box((s * 0.755, -0.34, 1.72), (0.05, 0.22, 0.06), GREY, 0.02))
        # lights behind
        parts.append(place(ball((0, 0, 0), (0.11, 0.07, 0.11), "#f6a02a", around=12, rings=8), (s * 0.92, 2.16, 1.36)))
        parts.append(place(turned([(0.08, 0), (0.13, 0.02), (0.13, 0.14), (0.10, 0.16)], (0, 0, 0), GREY, around=12), (s * 0.92, 2.00, 1.36), (-math.pi / 2, 0, 0)))
        parts.append(box((s * 0.60, 2.27, 0.94), (0.24, 0.06, 0.15), TAIL, 0.03))
    # the bonnet; the hose comes out of its nose
    parts.append(plate(rounded([(-2.02, 1.06, 0.06), (-2.06, 1.92, 0.22), (-1.80, 2.10, 0.25), (-0.95, 2.24, 0.02), (-0.95, 1.06, 0.02)], n=3), -0.58, 0.58, main, 0.13, 2))
    parts.append(facing(middle_rect(0.44, 1.18, 1.98, 0.16, 3), -2.085, -1.98, DARK, 0.03))
    root = (0, -2.06, 1.58)
    parts.append(place(turned([(0.30, 0.0), (0.38, 0.0), (0.40, 0.03), (0.40, 0.10), (0.36, 0.13), (0.30, 0.13)], (0, 0, 0), main, around=20), root, (math.pi / 2, 0, 0)))
    pipe, end = chimney((-0.44, -1.36, 2.10), 0.86, 0.085, GREY)
    parts += pipe
    # what carries the tank
    parts.append(plate(rounded([(0.42, 1.18), (2.10, 1.18), (2.10, 1.62), (0.42, 1.62)], 0.08, 3), -0.72, 0.72, main, 0.06, 2))
    ball_at, big = np.array((0, 1.36, 2.46)), 0.88
    parts.append(turned([(0.74, 1.58), (0.74, 1.72), (0.68, 1.76), (0.60, 1.76)], (0, ball_at[1], 0), main, around=26))
    for s in (-1, 1):
        line = rounded([(ball_at[1] - 0.20, 1.55, 0.03), (ball_at[1] + 0.20, 1.55, 0.03), (ball_at[1] + 0.18, 2.58, 0.17), (ball_at[1] - 0.18, 2.58, 0.17)], n=4)
        parts.append(slab(line, s, 0.89, 0.99, main, 0.03))
        parts.append(slab(rounded([(ball_at[1] - 0.20, 1.54), (ball_at[1] + 0.20, 1.54), (ball_at[1] + 0.20, 1.68), (ball_at[1] - 0.20, 1.68)], 0.04, 2), s, 0.62, 0.99, main, 0.03))
        parts.append(disc((s * 0.99, ball_at[1], 2.40), s, 0.115, 0.045, main, dark, 14))
    # the pipe from the lid down behind the cabin, on the right, so that it does not hide the penguin
    bend = [(0, 1.36, 3.34), (-0.01, 1.35, 3.52), (-0.14, 1.27, 3.68), (-0.34, 1.02, 3.70), (-0.50, 0.76, 3.66), (-0.57, 0.62, 3.50), (-0.58, 0.58, 3.24), (-0.58, 0.58, 1.60)]
    parts.append(rope(bend, 0.13, GREY, around=10, steps=2, up=(0.3, 1, 0)))
    parts.append(turned([(0.13, -0.07), (0.175, -0.05), (0.175, 0.05), (0.13, 0.07)], (-0.58, 0.58, 3.22), GREY, around=14))
    o = turned([(0.13, -0.05), (0.175, -0.035), (0.175, 0.035), (0.13, 0.05)], (0, 0, 0), GREY, around=14)
    parts.append(place(place(o, (0, 0, 0), (math.pi / 2, 0, 0)), (-0.30, 1.07, 3.70), (0, 0, -0.67)))
    body = made("Body", parts)
    marker("Seat", (0, dy + 0.36, 1.38), 0.0, body)
    marker("Exhaust", end, 0.0, body)
    # the hose: a bellows that bends down, with the funnel
    p0, p1, p2 = np.array((0, -2.12, 1.58)), np.array((0, -2.52, 1.56)), np.array((0, -2.98, 1.18))
    path = lambda t: p0 * (1 - t) ** 2 + 2 * p1 * t * (1 - t) + p2 * t * t  # noqa: E731
    ribs = 9
    pts, rad = [], []
    for k in range(ribs):
        for q, w in ((0.0, 0.265), (0.28, 0.325), (0.72, 0.325)):
            pts.append(tuple(path((k + q) / ribs)))
            rad.append(w * (1.0 + 0.06 * (k / ribs)))
    pts.append(tuple(p2))
    rad.append(0.27)
    parts = [rope(pts, rad, GREY, around=13, steps=1, up=(1, 0, 0))]
    dye(parts[0], lambda p, n, c: mix(c, "#4f535c", 0.75 * min(1.0, max(0.0, (0.315 - min(math.dist(tuple(p), tuple(path(t))) for t in np.linspace(0, 1, 25))) / 0.05))))
    tilt = 0.42
    ahead = np.array((0, -math.cos(tilt), -math.sin(tilt)))
    cone = [(0.24, -0.06), (0.33, -0.04), (0.35, 0.02), (0.35, 0.16), (0.40, 0.26), (0.50, 0.52), (0.60, 0.74), (0.67, 0.80), (0.70, 0.85), (0.69, 0.90), (0.64, 0.92), (0.585, 0.88), (0.56, 0.80), (0.46, 0.54), (0.32, 0.26), (0.25, 0.12)]
    bell = turned(cone, (0, 0, 0), main, around=24, sharp=60)
    dye(bell, lambda p, n, c: mix(c, "#123c14", 0.75 * min(1.0, max(0.0, (0.80 - p.z) / 0.55))) if n.z > 0.2 and p.z < 0.89 and math.hypot(p.x, p.y) < 0.59 else c)
    parts += [place(o, tuple(p2), (math.pi / 2 + tilt, 0, 0)) for o in (bell, turned([(0.26, 0.10), (0.02, 0.105)], (0, 0, 0), BLACK, around=20))]
    hose = made("Hose", parts, root, body)
    tip = p2 + ahead * 0.88
    marker("Tip", tuple(tip), 0.0, hose)
    # the glass ball, drawn from inside, with shining spots on its skin; lid, window and foot are of metal
    shell = ball(tuple(ball_at), big, "#d3ecec", around=26, rings=14)
    shell.data.flip_normals()
    dye(shell, lambda p, n, c: mix(mix("#a9d6d8", "#eefafa", 0.5 + 0.5 * (p.z - ball_at[2]) / big), "#ffffff", 0.35 * max(0.0, math.sin(3 * math.atan2(p.y - ball_at[1], p.x) + 1.0)) ** 3))
    parts = [shell]

    def on_ball(turn, rise):
        def point(u, v):
            a, b = turn + u, rise + v
            n = np.array((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)))
            return ball_at + n * (big + 0.003), n
        return point
    for turn, rise, w, h in ((-0.62, 0.66, 0.36, 0.055), (-0.06, 0.62, 0.05, 0.05), (math.pi + 0.62, 0.66, 0.36, 0.055), (0.80, 0.66, 0.36, 0.055), (0.24, 0.62, 0.05, 0.05)):
        parts.append(shield(on_ball(turn, rise), w, h, 0.004, "#ffffff", 5, 2, 1.0))
    lid = turned([(0.44, big * 0.86), (0.50, big * 0.87), (0.52, big * 0.90), (0.52, big * 0.98), (0.46, big * 1.01), (0.24, big * 1.03), (0.22, big * 1.09), (0.16, big * 1.10)], tuple(ball_at), main, around=20)
    parts.append(lid)
    for k in range(8):
        a = TAU * k / 8
        parts.append(bolt((0.38 * math.cos(a), ball_at[1] + 0.38 * math.sin(a), ball_at[2] + big * 1.02), 0.036, dark, (0, 0, 1)))
    port = turned([(0.40, 0.79), (0.48, 0.79), (0.50, 0.90), (0.45, 0.94), (0.35, 0.94), (0.32, 0.90)], (0, 0, 0), main, around=20)
    pane = turned([(0.33, 0.895), (0.20, 0.915), (0.02, 0.92)], (0, 0, 0), "#cfeaea", around=16, sharp=80)
    lean = -math.pi / 2 + 0.10
    parts += [place(o, tuple(ball_at), (lean, 0, 0)) for o in (port, pane)]
    for k in range(8):
        a = TAU * (k + 0.5) / 8
        parts.append(place(bolt((0.43 * math.cos(a), 0.43 * math.sin(a), 0.935), 0.034, dark, (0, 0, 1)), tuple(ball_at), (lean, 0, 0)))
    parts.append(turned([(0.56, -0.72), (0.70, -0.70), (0.71, -0.58), (0.67, -0.565)], tuple(ball_at), main, around=24))
    tank = made("Tank", parts, tuple(ball_at), body)
    # the rubble in it: a heap of coloured lumps on a round pile; it grows from its origin at the bottom of the ball
    low = ball_at - np.array((0, 0, big * 0.90))
    room = lambda z: math.sqrt(max(0.0, (big * 0.93) ** 2 - (z - big * 0.90) ** 2))  # noqa: E731
    heap = [(room(z), z) for z in (0.02, 0.14, 0.32, 0.56, 0.78, 0.86)] + [(0.62, 0.98), (0.34, 1.10), (0.05, 1.15)]
    pile = turned(heap, tuple(low), "#b39a86", around=18, sharp=20)
    dye(pile, lambda p, n, c: mix(c, "#8a7060", 0.35 + 0.35 * math.sin(p.x * 11 + 3) * math.sin(p.y * 12) * math.cos(p.z * 10)))
    parts = [pile]
    colors = ["#d9694a", "#e8b24c", "#8fa1b3", "#6fb0dc", "#c98b5e", "#f0e9dc", "#7c8794"]
    for k in range(40):
        spin, z = 2.4 * k, 0.24 + 0.86 * k / 40
        w = float(np.interp(z, [h[1] for h in heap], [h[0] for h in heap]))
        s = 0.17 + 0.05 * math.sin(k * 5.1)
        top = z > 0.86
        q = w if top else w - s * 0.45
        parts.append(box((low[0] + q * math.cos(spin), low[1] + q * math.sin(spin), low[2] + z), (s * 1.3, s, s * 0.8), colors[k * 3 % 7], 0.0, (0.5 * math.sin(k), 0.5 * math.cos(k * 1.7), spin + 1.57)))
    made("Load", parts, tuple(low), tank)
    hang_wheels({"F": (wx, fy, r), "B": (wx, by, r)}, lambda: tyre(r, 0.56, GREY, 13, 0.24, high=0.065))
    return {**measured("Hose"), "wheels": {"F": r, "B": r}}


# --- the snowball roller ---

@machine
def snowball():
    main = ICE
    dark = deeper(main, 0.20)
    steel = "#94a8bb"
    track = {"x": 0.98, "half": 1.32, "r": 0.47, "z": 0.56, "y": 0.0, "wide": 0.60}
    parts = crawler(track, steel, frame_color="#8597a9")
    dy = -0.34
    parts += post_cabin(main, dy)
    parts.append(plate(rounded([(-1.45, 0.45), (1.60, 0.45), (1.70, 1.30), (-1.60, 1.30)], 0.12, 3), -0.64, 0.64, dark, 0.05))
    # the nose with its grille, the lamps beside it
    parts.append(plate(rounded([(-1.66, 0.92, 0.10), (-1.72, 2.00, 0.24), (-1.46, 2.16, 0.25), (-0.46, 2.28, 0.02), (-0.46, 0.92, 0.02)], n=4), -0.56, 0.56, main, 0.14, 3))
    parts += grille(-1.70, 1.08, 1.94, 0.42, 6, GREY, DARK, IRON)
    parts.append(plate(rounded([(0.72, 1.26, 0.02), (0.72, 2.12, 0.02), (1.40, 2.12, 0.20), (1.78, 1.84, 0.25), (1.82, 1.26, 0.05)], n=4), -0.72, 0.72, main, 0.14, 3))
    for s in (-1, 1):
        parts.append(stick((s * 0.48, -1.46, 2.00), (s * 0.68, -1.50, 2.14), 0.05, DARK, around=6))
        parts += lamp((s * 0.72, -1.60, 2.20), 0.185, GREY, 0.10)
        parts.append(place(turned([(0.06, 0.26), (0.15, 0.21), (0.20, 0.10), (0.20, 0.0)][::-1], (0, 0, 0), main, around=14), (s * 0.72, -1.54, 2.20), (-math.pi / 2, 0, 0)))
        # the long wing over the track
        line = rounded([(-0.62, 1.24, 0.03), (-0.60, 1.42, 0.05), (1.62, 1.42, 0.14), (1.98, 1.06, 0.03), (1.90, 0.99, 0.03), (1.56, 1.31, 0.12), (-0.50, 1.31, 0.02), (-0.50, 1.24, 0.02)], n=3)
        parts.append(slab(line, s, 0.50, 1.32, main, 0.035, 2))
        parts.append(slab(rounded([(-0.40, 1.24), (1.50, 1.24), (1.40, 1.12), (-0.30, 1.12)], 0.04, 2), s, 0.50, 0.70, dark, 0.02))
        for k in range(4):
            parts.append(slab(rounded([(1.02, 1.64 + k * 0.10), (1.46, 1.64 + k * 0.10), (1.46, 1.69 + k * 0.10), (1.02, 1.69 + k * 0.10)], 0.024, 2), s, 0.71, 0.732, "#2f5f86", 0.0))
        parts.append(box((s * 0.755, 0.40 + dy + 0.36, 1.74), (0.05, 0.20, 0.06), GREY, 0.02))
        # what the arms turn in
        parts.append(slab(rounded([(-1.10, 1.28), (-0.50, 1.28), (-0.56, 1.72, 0.18), (-0.98, 1.72, 0.18)], 0.05, 4), s, 0.50, 0.74, main, 0.04, 2))
        parts.append(place(turned([(0.09, 0), (0.115, 0.02), (0.115, 0.08), (0.08, 0.10), (0.02, 0.11)], (0, 0, 0), TAIL, around=12), (s * 0.52, 1.80, 1.60), (-math.pi / 2, 0, 0)))
        parts.append(box((s * 0.86, 1.965, 1.03), (0.20, 0.05, 0.09), TAIL, 0.02))
    parts += [box((0, 1.80, 1.44 + k * 0.10), (0.60, 0.05, 0.05), "#2f5f86", 0.012) for k in range(4)]
    pipe, end = chimney((-0.40, 1.08, 2.08), 0.84, 0.10, GREY)
    parts += pipe
    parts.append(snow(((0.18, 1.16, 2.105), (0.46, 0.34, 0.12), 0.4, 0.2), ((1.02, 0.95, 1.415), (0.27, 0.62, 0.10), 1.7, 0.0), ((-1.00, 0.55, 1.415), (0.26, 0.55, 0.10), 3.1, 0.0), ((-1.04, 1.45, 1.415), (0.22, 0.20, 0.08), 2.2, 0.0),
                      ((-0.30, -0.12, 3.238), (0.36, 0.30, 0.10), 0.9, 0.4)))
    body = made("Body", parts)
    marker("Seat", (0, dy + 0.36, 1.38), 0.0, body)
    marker("Exhaust", end, 0.0, body)
    # the arms: they lie against the sides of the ball and hold it with claws
    root, bend, hand = (-0.78, 1.52), (-1.62, 1.36), (-2.22, 0.80)
    parts = [stick((-0.90, *root), (0.90, *root), 0.09, DARK, around=10)]
    for s in (-1, 1):
        x = 0.92
        line = rounded([(root[0] + 0.17, root[1] - 0.02, 0.16), (root[0] + 0.02, root[1] + 0.19, 0.16), (bend[0] - 0.02, bend[1] + 0.20, 0.24), (hand[0] - 0.13, hand[1] + 0.10, 0.12), (hand[0] - 0.02, hand[1] - 0.17, 0.13), (hand[0] + 0.15, hand[1] - 0.04, 0.1), (bend[0] + 0.12, bend[1] - 0.12, 0.2), (root[0], root[1] - 0.18, 0.16)], n=4)
        parts.append(slab(line, s, x - 0.09, x + 0.09, main, 0.04, 2))
        for q in ([(-0.98, 1.60), (-1.54, 1.49), (-1.56, 1.37), (-0.98, 1.44)], [(-1.70, 1.38), (-2.10, 0.98), (-2.03, 0.90), (-1.63, 1.27)]):
            parts.append(slab(rounded(q, 0.05, 2), s, x - 0.105, x + 0.105, dark, 0.012))
        parts += pin((s * x, *root), 0.15, 0.13, GREY, IRON, around=16)
        # a claw like a new moon that is open to the front
        claw = [(-0.10, 0.17), (-0.18, 0.40), (-0.42, 0.70), (-0.60, 0.76), (-0.56, 0.63), (-0.66, 0.56), (-0.50, 0.40), (-0.44, 0.12), (-0.52, -0.10), (-0.76, -0.24), (-0.98, -0.26), (-1.00, -0.36), (-0.86, -0.46), (-0.56, -0.48), (-0.24, -0.38), (0.02, -0.18), (0.14, 0.0)]
        o = plate(rounded([(a, b) for a, b in claw], 0.09, 2), -0.05, 0.05, main, 0.03, 2)
        parts.append(place(o, (s * (x + 0.06), hand[0] + 0.02, hand[1] + 0.04), (0, 0, s * 0.05)))
        parts += pin((s * (x + 0.03), hand[0] + 0.02, hand[1] + 0.02), 0.13, 0.15, GREY, IRON, around=16)
    arms = made("Arms", parts, (0, *root), body)
    marker("Ball", (0, -2.78, 0.90), 0.0, arms)
    return {**measured("Arms"), "tracks": track}


@machine
def snowball_ball():
    """The ball itself: radius 1 m, its middle is the origin. It turns, so the blue below is only a breath, and there is some in its dents."""
    o = ball((0, 0, 0), 1.0, "#fafdff", around=24, rings=14)
    ways = [np.array((math.cos(k * 2.4) * math.sqrt(1 - q * q), math.sin(k * 2.4) * math.sqrt(1 - q * q), q)) for k, q in ((k, 1 - 2 * (k + 0.5) / 70) for k in range(70))]
    dents = lambda n: sum((0.016 if k % 2 else -0.022) * max(0.0, (float(np.dot(n, w)) - 0.94) / 0.06) for k, w in enumerate(ways))  # noqa: E731
    for v in o.data.vertices:
        n = np.array(v.co.normalized())
        v.co = Vector(n * (0.988 + dents(n)))
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.use_auto_smooth, o.data.auto_smooth_angle = True, math.pi
    dye(o, lambda p, n, c: mix(c, "#b9d3ee", min(0.35, max(0.0, (0.992 - p.length) * 14)) + 0.45 * max(0.0, -n.z)))
    made("snowball_ball", [o])


# --- lorries: fire engine and magnet ---

def cab_of_lorry(main):
    """The lorry without its chimney and its round tanks."""
    parts, _end = lorry(main)

    def gone(at, size):
        return (at[1] > -0.75 and at[1] < 0.1 and abs(at[0]) > 0.78 and size[0] < 0.6 and (0.4 < at[2] < 1.3 and size[1] > 0.5 and size[1] < 0.7 or at[0] < -0.8 and size[0] < 0.25 and size[1] < 0.4 and at[2] > 1.0 and size[0] > 0.09 and abs(at[0] + 0.96) < 0.05))
    return drop(parts, gone)


def lorry_shoes():
    """Six wheels, a little plainer than those of the truck: these lorries carry more."""
    fine = site_machines.spun
    site_machines.spun = lambda profile, around: fine(profile, 14)
    hang_wheels({q: (x, y, ROUND) for q, (x, y) in LORRY.items()}, lambda: tyre(ROUND, 0.46, GREY, 11, bolts=5))
    site_machines.spun = fine
    return {"F": ROUND, "M": ROUND, "B": ROUND}


@machine
def firetruck():
    main = FIRE
    dark = deeper(main, 0.22)
    parts = cab_of_lorry(main)
    w, top = 1.17, 2.28
    # the long red box with two bows over the wheels
    bow = []
    for y in (1.66, 0.50):
        bow += [(y + 0.66 * math.cos(a), ROUND + 0.66 * math.sin(a), 0.0) for a in np.linspace(0.10 if y > 1 else 0.50, math.pi - (0.50 if y > 1 else 0.10), 8)]
    line = rounded([(-0.24, 0.62, 0.0), (-0.24, top, 0.10), (2.44, top, 0.14), (2.50, 0.62, 0.05)] + bow, n=3)
    parts.append(plate(line, -w, w, main, 0.07, 2))
    for s in (-1, 1):
        lip = arch(1.66, ROUND, 0.655, 0.76, 4, 142, 6)
        parts.append(slab(lip, s, w - 0.10, w + 0.06, main, 0.03))
        parts.append(slab(arch(0.50, ROUND, 0.655, 0.76, 38, 176, 6), s, w - 0.10, w + 0.06, main, 0.03))
        # between the wheels: the steel board with knobs and a step
        parts.append(slab(rounded([(-0.80, 0.50), (-0.18, 0.50), (-0.18, 1.32), (-0.80, 1.32)], 0.05, 2), s, 0.60, 1.10, main, 0.03))
        parts.append(slab(rounded([(-0.74, 0.62), (-0.26, 0.62), (-0.26, 1.27), (-0.74, 1.27)], 0.06, 3), s, 1.08, 1.135, GREY, 0.02))
        parts.append(slab(rounded([(-0.86, 0.44), (-0.16, 0.44), (-0.16, 0.54), (-0.86, 0.54)], 0.03, 2), s, 0.70, 1.22, IRON, 0.02))
        parts.append(place(spun([(0.0, 0.155, IRON), (0.035, 0.15, IRON), (0.04, 0.12, GREY), (0.03, 0.09, IRON), (0.06, 0.07, IRON)], 12), (s * 1.13, -0.50, 0.82), (0, 0, 0 if s > 0 else math.pi)))
        for y in (-0.61, -0.39):
            parts.append(place(spun([(0.0, 0.065, IRON), (0.04, 0.06, IRON), (0.05, 0.03, IRON)], 8), (s * 1.13, y, 1.12), (0, 0, 0 if s > 0 else math.pi)))
        # air slits, the ladder, the white line and small orange lamps
        parts.append(slab(rounded([(-0.17, 1.44), (0.21, 1.44), (0.21, 2.12), (-0.17, 2.12)], 0.05, 2), s, w - 0.02, w + 0.03, GREY, 0.02))
        for k in range(6):
            parts.append(box((s * (w + 0.035), 0.02, 1.53 + k * 0.10), (0.03, 0.29, 0.05), IRON, 0.0))
        for z in (1.62, 2.04):
            parts.append(box((s * (w + 0.09), 1.36, z), (0.07, 2.02, 0.075), CREAM, 0.02))
        for k in range(6):
            parts.append(box((s * (w + 0.085), 0.56 + k * 0.32, 1.83), (0.05, 0.06, 0.40), CREAM, 0.0))
        for y in (0.70, 2.0):
            parts.append(box((s * (w + 0.03), y, 1.83), (0.08, 0.08, 0.52), GREY, 0.02))
        parts.append(box((s * w, 1.35, 1.415), (0.03, 2.18, 0.085), "#f7f4ee", 0.0))
        parts.append(box((s * (w + 0.012), 2.20, 1.415), (0.04, 0.20, 0.10), "#f5a12c", 0.02))
        # handles on the roof, lights behind
        parts.append(rope([(s * 0.86, 1.92, top - 0.02), (s * 0.86, 1.92, top + 0.16), (s * 0.86, 2.02, top + 0.22), (s * 0.86, 2.18, top + 0.22), (s * 0.86, 2.28, top + 0.16), (s * 0.86, 2.28, top - 0.02)], 0.035, IRON, around=6, steps=1, up=(1, 0, 0)))
        parts.append(place(ball((0, 0, 0), (0.10, 0.06, 0.10), "#f6a02a", around=12, rings=6), (s * 0.92, 2.49, 1.96)))
        parts.append(box((s * 0.92, 2.50, 1.62), (0.18, 0.07, 0.30), TAIL, 0.04))
    # the back: a shutter and the bumper
    parts.append(facing(middle_rect(0.66, 1.02, 2.06, 0.08), 2.44, 2.50, GREY, 0.02))
    parts += [box((0, 2.505, 1.12 + k * 0.105), (1.20, 0.03, 0.07), IRON, 0.0) for k in range(9)]
    parts.append(box((0, 2.52, 0.72), (2.30, 0.22, 0.26), IRON, 0.07, segments=2))
    # the lamps of the roof
    parts.append(box((0, -1.14, 3.135), (1.44, 0.34, 0.08), GREY, 0.03))
    for s in (-1, 1):
        parts.append(box((s * 0.47, -1.14, 3.245), (0.42, 0.26, 0.17), "#ff3b30", 0.06, segments=2, kind="glow"))
        parts.append(box((s * 0.24, -1.14, 3.235), (0.06, 0.28, 0.17), IRON, 0.02))
    parts.append(box((0, -1.14, 3.235), (0.44, 0.25, 0.15), MILK, 0.05, segments=2))
    pipe, end = tail_pipe(-0.62, 2.50, 0.50)
    parts += pipe
    body = made("Body", parts)
    marker("Seat", (0, -0.98, 1.30), 0.0, body)
    marker("Exhaust", end, 0.0, body)
    # the turntable with the fork
    ty, metal = 0.80, "#b3b8c1"
    hinge = (0, ty, 3.36)
    parts = [turned([(0.72, 0.0), (0.72, 0.10), (0.66, 0.14), (0.44, 0.16), (0.40, 0.25)], (0, ty, top - 0.01), metal, around=24)]
    for s in (-1, 1):
        parts.append(slab(rounded([(ty - 0.38, top + 0.13), (ty + 0.38, top + 0.13), (ty + 0.17, hinge[2] + 0.06, 0.16), (ty - 0.17, hinge[2] + 0.06, 0.16)], 0.03, 4), s, 0.36, 0.48, metal, 0.025))
        parts.append(disc((s * 0.50, ty, hinge[2] - 0.04), s, 0.12, 0.04, GREY, IRON, 14))
    parts.append(box((0, ty, top + 0.24), (0.80, 0.42, 0.20), metal, 0.05))
    parts.append(rope([(0, ty + 0.74, 3.33), (0, ty + 0.92, 3.26), (0.05, ty + 0.98, 2.98), (0.12, ty + 0.88, 2.66), (0.20, ty + 0.74, 2.50), (0.26, ty + 0.60, 2.42)], 0.075, "#c9c3b6", around=7, steps=2, up=(1, 0, 0)))
    turret = made("Turret", parts, (0, ty, top), body)
    prof = [(0.09, -0.78), (0.13, -0.76), (0.13, -0.66), (0.22, -0.62), (0.29, -0.52), (0.32, -0.38), (0.32, -0.30), (0.355, -0.29), (0.355, -0.21), (0.31, 0.22), (0.345, 0.23), (0.345, 0.32), (0.29, 0.33), (0.225, 1.18), (0.265, 1.19), (0.265, 1.27), (0.215, 1.28), (0.205, 1.62), (0.25, 1.66), (0.275, 1.72), (0.275, 1.84), (0.25, 1.87), (0.19, 1.87), (0.165, 1.82), (0.16, 1.50)]
    gun = turned(prof, (0, 0, 0), metal, around=18, sharp=50)
    parts = [place(o, hinge, (math.pi / 2, 0, 0)) for o in (gun, turned([(0.165, 1.52), (0.01, 1.525)], (0, 0, 0), BLACK, around=16))]
    parts.append(place(spun([(-0.37, 0.15, metal), (0.37, 0.15, metal)], 14), hinge))
    parts.append(rope([(0, ty + 0.18, hinge[2] + 0.28), (0, ty + 0.18, hinge[2] + 0.40), (0, ty + 0.26, hinge[2] + 0.48), (0, ty + 0.62, hinge[2] + 0.50)], 0.045, GREY, around=8, steps=2, up=(1, 0, 0)))
    gun = made("Gun", parts, hinge, turret)
    marker("Tip", (0, ty - 1.87, hinge[2]), 0.0, gun)
    return {**measured("Gun"), "wheels": lorry_shoes()}


@machine
def magnet():
    main = TANGERINE
    dark = deeper(main, 0.18)
    parts = cab_of_lorry(main)
    for s in (-1, 1):
        o = turned([(0.20, -0.29), (0.25, -0.26), (0.25, -0.11), (0.27, -0.10), (0.27, 0.10), (0.25, 0.11), (0.25, 0.26), (0.20, 0.29)], (0, 0, 0), IRON, around=12)
        parts.append(place(o, (s * 0.90, -0.48, 0.72), (math.pi / 2, 0, 0)))
        parts.append(turned([(0.06, 0.94), (0.08, 0.96), (0.08, 1.02), (0.05, 1.04)], (s * 0.90, -0.48, 0), IRON, around=8))
        # the deck with a bent end, props between the wheels
        line = rounded([(-0.22, 1.14, 0.02), (-0.22, 1.32, 0.04), (2.44, 1.32, 0.04), (2.46, 1.14, 0.03), (2.30, 0.92, 0.02), (2.22, 0.96, 0.02), (2.32, 1.16, 0.03)], n=2)
        parts.append(slab(line, s, 0.60, 1.24, main, 0.03))
        parts.append(slab(rounded([(0.02, 1.16), (0.16, 1.16), (-0.08, 0.86), (-0.17, 0.90)], 0.02, 2), s, 0.80, 1.20, main, 0.02))
        parts.append(slab(arch(0.50, ROUND, 0.615, 0.67, 40, 100, 4), s, 0.76, 1.18, dark, 0.0))
        parts.append(slab(arch(1.66, ROUND, 0.615, 0.67, 60, 140, 4), s, 0.76, 1.18, dark, 0.0))
        parts.append(box((s * 0.92, 2.48, 1.02), (0.22, 0.06, 0.15), TAIL, 0.03))
        parts.append(box((s * 1.02, 2.40, 0.80), (0.24, 0.16, 0.24), IRON, 0.05))
    parts.append(box((0, 1.11, 1.23), (1.30, 2.66, 0.17), main, 0.02))
    parts.append(box((0, 1.10, 1.08), (1.1, 2.5, 0.14), DARK, 0.03))
    parts.append(plate(rounded([(-0.22, 1.26), (0.18, 1.26, 0.02), (0.08, 1.66, 0.06), (-0.20, 1.66, 0.06)], 0.02, 2), -1.10, 1.10, main, 0.05, 2))
    # knobs like on a steel floor
    for i in range(6):
        for k in range(3):
            for s in (-1, 1):
                parts.append(box((s * (0.80 + 0.15 * k), 0.36 + i * 0.37, 1.322), (0.085, 0.035, 0.012), dark, 0.0, (0, 0, 0.7 * (1 if (i + k) % 2 else -1))))
    pipe, end = tail_pipe(-0.60, 2.36, 0.62)
    parts += pipe
    ty, base = 1.06, 1.32
    parts.append(turned([(0.66, base - 0.03), (0.70, base), (0.70, base + 0.05), (0.60, base + 0.07), (0.60, base + 0.13)], (0, ty, 0), DARK, around=26))
    body = made("Body", parts)
    marker("Seat", (0, -0.98, 1.30), 0.0, body)
    marker("Exhaust", end, 0.0, body)
    # the turning part: a house of low boxes, the little cabin on the left
    z = base + 0.10
    foot, up = np.array((ty + 0.24, 2.56)), math.radians(32)
    parts = [plate(rounded([(ty - 0.78, z, 0.04), (ty - 0.80, z + 0.52, 0.10), (ty + 1.00, z + 0.60, 0.10), (ty + 1.10, z + 0.50, 0.1), (ty + 1.10, z, 0.05)], n=2), -0.86, 0.86, main, 0.07)]
    parts.append(plate(rounded([(ty + 0.46, z), (ty + 0.46, z + 0.70), (ty + 1.02, z + 0.68, 0.10), (ty + 1.22, z + 0.50, 0.15), (ty + 1.22, z, 0.06)], 0.04, 3), -0.90, 0.90, main, 0.09, 2))
    parts.append(plate(rounded([(ty + 0.62, z + 0.66), (ty + 0.64, z + 0.80), (ty + 0.94, z + 0.78), (ty + 0.98, z + 0.62)], 0.05, 2), -0.72, -0.30, main, 0.04, 2))
    for s in (-1, 1):
        for k in range(3):
            parts.append(slab(rounded([(ty + 0.66, z + 0.26 + k * 0.10), (ty + 1.02, z + 0.26 + k * 0.10), (ty + 1.02, z + 0.31 + k * 0.10), (ty + 0.66, z + 0.31 + k * 0.10)], 0.024, 2), s, 0.89, 0.912, deeper(main, 0.45), 0.0))
        parts.append(slab([(ty + 0.12, z + 0.05), (ty + 0.135, z + 0.05), (ty + 0.135, z + 0.52), (ty + 0.12, z + 0.52)], s, 0.85, 0.866, dark, 0.0))
        # the fork of the boom
        parts.append(slab(rounded([(ty - 0.34, z + 0.40, 0.03), (ty + 0.60, z + 0.40, 0.03), (foot[0] + 0.24, foot[1] + 0.02, 0.24), (foot[0] - 0.04, foot[1] + 0.25, 0.24), (foot[0] - 0.24, foot[1] + 0.04, 0.2)], n=4), s, 0.235, 0.345, main, 0.03))
    room = plate(rounded([(ty - 0.70, z + 0.50), (ty - 0.56, z + 1.02), (ty + 0.02, z + 1.02), (ty + 0.02, z + 0.50)], 0.03, 1), 0.46, 0.86, deeper(main, 0.45), 0.0)
    hut = plate(rounded([(ty - 0.84, z + 0.10, 0.04), (ty - 0.82, z + 0.52, 0.08), (ty - 0.66, z + 1.12, 0.12), (ty + 0.12, z + 1.12, 0.10), (ty + 0.12, z + 0.10, 0.03)], n=3), 0.38, 0.94, main, 0.06)
    pane = plate(rounded([(ty - 0.68, z + 0.56, 0.05), (ty - 0.56, z + 1.00, 0.06), (ty - 0.02, z + 1.00, 0.06), (ty - 0.02, z + 0.72, 0.06), (ty - 0.26, z + 0.50, 0.1)], n=2), 0.60, 1.5, main, 0.0)
    parts.append(carve(hut, [room, pane, facing(rounded([(0.46, z + 0.58), (0.86, z + 0.58), (0.86, z + 1.0), (0.46, z + 1.0)], 0.06, 2), ty - 1.4, ty - 0.5, main, 0.0)]))
    parts.append(box((0.96, ty + 0.04, z + 0.52), (0.04, 0.14, 0.05), GREY, 0.015))
    parts += pin((0, *foot), 0.14, 0.375, GREY, IRON, around=16)
    turret = made("Turret", parts, (0, ty, base), body)
    # the boom: an orange beam, a grey one slides in it, a head with two wheels. Built lying, then lifted
    long = 5.0
    parts = [plate(rounded([(0.22, 0.02, 0.22), (0.06, 0.24, 0.2), (-0.50, 0.23, 0.05), (-3.30, 0.19, 0.02), (-3.30, -0.19, 0.02), (-0.50, -0.25, 0.1), (0.06, -0.22, 0.2)], n=3), -0.215, 0.215, main, 0.05)]
    parts.append(plate(rounded([(-0.62, 0.13), (-3.02, 0.10), (-3.02, -0.10), (-0.62, -0.14)], 0.05, 2), -0.228, 0.228, dark, 0.012))
    parts.append(plate(rounded([(-3.06, 0.25), (-3.40, 0.25), (-3.40, -0.25), (-3.06, -0.25)], 0.05, 2), -0.275, 0.275, main, 0.04, 2))
    parts.append(box((0, -3.98, 0), (0.30, 1.40, 0.28), "#6a6d76", 0.03))
    parts.append(box((0, -3.95, 0), (0.315, 1.10, 0.16), "#595c65", 0.012))
    for s in (-1, 1):
        parts.append(slab(rounded([(-4.42, 0.21, 0.12), (-4.42, -0.18, 0.12), (-5.02, -0.26, 0.2), (-5.20, -0.02, 0.2), (-5.02, 0.21, 0.2)], n=5), s, 0.15, 0.235, main, 0.03))
        parts.append(slab(rounded([(-1.95, -0.10, 0.05), (-1.45, -0.10, 0.05), (-1.60, -0.42, 0.12), (-1.84, -0.42, 0.12)], n=4), s, 0.20, 0.285, main, 0.025))
        for y, h in ((-4.62, 0.02), (-4.96, -0.04)):
            parts.append(disc((s * 0.235, y, h), s, 0.085, 0.02, GREY, IRON, 10))
    parts.append(place(spun([(-0.13, 0.20, GREY), (-0.07, 0.20, GREY), (-0.05, 0.13, DARK), (0.05, 0.13, DARK), (0.07, 0.20, GREY), (0.13, 0.20, GREY)], 14), (0, -4.96, -0.04)))
    parts += pin((0, -1.72, -0.32), 0.085, 0.30, GREY, IRON, around=12)
    for o in parts:
        place(o, (0, *foot), (-up, 0, 0))
    turn = lambda y, h: (foot[0] + y * math.cos(up) + h * math.sin(up), foot[1] - y * math.sin(up) + h * math.cos(up))  # noqa: E731
    boom = made("Boom", parts, (0, *foot), turret)
    tip = turn(-5.0, -0.26)
    marker("Tip", (0, *tip), 0.0, boom)
    ram("Boom", (0, ty - 0.62, z + 0.44), (0, *turn(-1.72, -0.32)), turret, boom, main, 0.095)
    return {**measured("Boom"), "wheels": lorry_shoes(), "boom": round(math.dist(foot, tip), 3), "rams": ["Boom"]}


@machine
def magnet_shoe():
    """A red horseshoe with silver ends, 1.5 m wide; it hangs from its origin, the hole of its eye."""
    r1, r0, half = 0.75, 0.36, 0.20
    mid = -0.86   # the middle of the bow

    def shoe(a, b, color, end):
        """From the bow down to z = end; a, b = the radii."""
        out = [(b * math.cos(t), mid + b * math.sin(t)) for t in np.linspace(0, math.pi, 15)]
        inn = [(a * math.cos(t), mid + a * math.sin(t)) for t in np.linspace(math.pi, 0, 13)]
        return facing([(b, end)] + out + [(-b, end), (-a, end)] + inn + [(a, end)], -half, half, color, 0.055, 2)
    parts = [shoe(r0, r1, "#e0322f", -1.24)]
    for s in (-1, 1):
        parts.append(facing(rounded([(s * r0, -1.22), (s * r1, -1.22), (s * r1, -1.52), (s * r0, -1.52)], 0.03, 2), -half, half, "#d5dae1", 0.04, 2))
    parts.append(ring((0, 0, -0.05), 0.105, 0.040, "#5b5e67", count=14, around=6, flat="y"))
    parts.append(turned([(0.16, -0.17), (0.17, -0.13), (0.12, -0.10), (0.05, -0.09)], (0, 0, 0), "#5b5e67", around=14))
    made("magnet_shoe", parts)


# --- the monster truck ---

def spring(x, y, z0, z1, r=0.17, turns=6, thick=0.044):
    n = turns * 8
    line = [(x + r * math.cos(TAU * k / 8), y + r * math.sin(TAU * k / 8), z0 + (z1 - z0) * k / n) for k in range(n + 1)]
    return [rope(line, thick, "#e8892b", around=4, steps=1), stick((x, y, z0 - 0.08), (x, y, z1 + 0.05), 0.065, DARK, around=8)] + [turned([(r + 0.05, z - 0.03), (r + 0.05, z + 0.03)], (x, y, 0), DARK, around=12) for z in (z0 - 0.02, z1 + 0.02)]


@machine
def monster():
    main = VIOLET
    dark, inside = deeper(main, 0.22), deeper(main, 0.45)
    r, wx, fy, by = 1.05, 1.17, -1.62, 1.62
    low, w = 2.05, 0.98
    # the body with bows over the wheels
    bows = []
    for y in (by, fy):
        bows.append([(y + 0.72 * math.cos(a), low + 0.02 + 0.72 * math.sin(a), 0.0) for a in np.linspace(0.02, math.pi - 0.02, 11)])
    line = rounded([(-2.44, low + 0.10, 0.05), (-2.50, 2.86, 0.22), (-2.26, 3.14, 0.30), (-1.20, 3.30, 0.10), (2.44, 3.30, 0.06), (2.50, low + 0.10, 0.05)] + bows[0] + [(0.80, low, 0.05), (-0.80, low, 0.05)] + bows[1], n=3)
    lower = plate(line, -w, w, main, 0.11, 2)
    room = lambda: plate(rounded([(-1.00, 2.50), (-1.06, 3.22, 0.1), (-0.66, 4.18, 0.2), (-0.50, 4.28, 0.12), (-0.06, 4.28, 0.1), (0.24, 3.98, 0.1), (0.42, 3.24), (0.42, 2.50)], 0.03, 2), -w + 0.10, w - 0.10, inside, 0.0, narrow=lambda y, z: float(np.interp(z, (3.2, 4.3), (1.0, 0.89))))  # noqa: E731
    bed = plate(rounded([(0.66, 2.86), (0.66, 4.0), (2.32, 4.0), (2.32, 2.86)], 0.03, 1), -w + 0.13, w - 0.13, deeper(main, 0.14), 0.0)
    parts = [carve(lower, [room(), bed])]
    shape = rounded([(-1.24, 3.16, 0.03), (-1.22, 3.30, 0.08), (-0.80, 4.22, 0.28), (-0.58, 4.40, 0.25), (-0.02, 4.40, 0.20), (0.34, 4.08, 0.16), (0.55, 3.30, 0.06), (0.55, 3.16, 0.03)], n=3)
    taper = lambda y, z: float(np.interp(z, (3.25, 4.40), (1.0, 0.88)))  # noqa: E731
    shell = plate(shape, -w, w, main, 0.10, 2, narrow=taper)
    door = rounded([(-0.98, 3.22, 0.10), (-0.94, 3.44, 0.2), (-0.64, 4.08, 0.18), (-0.50, 4.20, 0.12), (-0.08, 4.20, 0.12), (0.14, 4.00, 0.12), (0.30, 3.40, 0.1), (0.26, 3.22, 0.08)], n=2)
    rear = plate(rounded([(-0.04, 5.0), (-0.04, 4.18, 0.02), (0.16, 3.98, 0.1), (0.34, 3.36, 0.06), (1.4, 3.36), (1.4, 5.0)], n=2), -w + 0.17, w - 0.17, main, 0.0)
    front = rounded([(-w + 0.13, 3.38), (w - 0.13, 3.38), (w - 0.22, 4.20), (-w + 0.22, 4.20)], 0.13, 3)
    parts.append(carve(shell, [room(), plate(door, -2, 2, main, 0.0), facing(front, -2.4, -0.55, main, 0.0), rear]))
    for s in (-1, 1):
        for y in (fy, by):
            parts.append(slab(arch(y, low + 0.02, 0.715, 0.86, -6, 186, 12), s, w - 0.14, w + 0.13, main, 0.05, 2))
        parts.append(slab(rounded([(-0.76, low - 0.02), (0.76, low - 0.02), (0.76, low + 0.12), (-0.76, low + 0.12)], 0.05, 2), s, w - 0.12, w + 0.05, main, 0.03, 2))
        for a, b in (((0.46, 2.22), (0.46, 3.24)), ((-0.72, 2.22), (0.46, 2.22)), ((-1.02, 3.0), (-1.02, 3.24))):
            parts.append(stick((s * (w + 0.001), *a), (s * (w + 0.001), *b), 0.012, dark, around=4))
        parts.append(box((s * (w + 0.015), 0.27, 3.06), (0.05, 0.22, 0.06), GREY, 0.02))
        # the golden stars
        for y, z, size, turn in ((-0.12, 2.68, 0.36, 0.0), (-0.66, 2.92, 0.155, 0.15), (-0.55, 2.42, 0.105, -0.2), (0.33, 2.44, 0.13, 0.2), (0.74, 2.70, 0.19, -0.12), (1.00, 2.98, 0.14, 0.2), (2.22, 2.96, 0.175, 0.1)):
            parts.append(star(s, w, y, z, size, turn))
        for y, z, size, turn in ((-2.14, 2.93, 0.13, 0.15), (-1.36, 3.06, 0.115, -0.1)):
            parts.append(star(s, w, y, z, size, turn))
        n = 8
        arc = [(1.24 + 0.74 * k / n, 3.00 + 0.10 * math.sin(math.pi * k / n * 0.9)) for k in range(n + 1)]
        parts.append(slab(arc + [(y, z + 0.055 * math.sin(math.pi * k / n)) for k, (y, z) in list(enumerate(arc))[-2:0:-1]], s, w - 0.01, w + 0.010, STAR, 0.0))
        parts += lamp((s * 0.72, -2.50, 2.74), 0.175, IRON, 0.10)
        parts.append(stick((s * (w - 0.05), -0.98, 3.34), (s * (w + 0.18), -1.06, 3.40), 0.028, DARK, around=5))
        parts.append(box((s * (w + 0.19), -1.07, 3.50), (0.16, 0.09, 0.32), DARK, 0.045))
        parts.append(box((s * 0.86, 2.50, 2.84), (0.18, 0.08, 0.34), TAIL, 0.04))
    for k in range(7):
        parts.append(box(((k - 3) * 0.22, 1.49, 2.87), (0.09, 1.64, 0.05), main, 0.018))
    parts += grille(-2.50, 2.50, 2.98, 0.48, 4, IRON, DARK, IRON)
    for y, a in ((-2.50, 1), (2.50, -1)):
        line = [(-1.10, y + a * 0.34, 0.05), (-1.10, y - a * 0.06, 0.15), (-0.8, y - a * 0.18, 0.2), (0.8, y - a * 0.18, 0.2), (1.10, y - a * 0.06, 0.15), (1.10, y + a * 0.34, 0.05), (0.95, y + a * 0.34), (0.9, y + a * 0.10, 0.1), (-0.9, y + a * 0.10, 0.1), (-0.95, y + a * 0.34)]
        parts.append(board(rounded(line, n=3), low + 0.02, low + 0.34, IRON, 0.06, 2))
    parts.append(facing(middle_rect(0.62, 2.52, 3.16, 0.08), 2.48, 2.515, main, 0.012))
    parts.append(box((0, 2.52, 3.02), (0.26, 0.05, 0.07), GREY, 0.02))
    parts += chair(0, 0.24, 2.50, 0.8, 0.62)
    parts += steering(0, -0.86, 2.50, 0.72)
    pipe, end = tail_pipe(0.55, 2.42, low - 0.05)
    parts += pipe
    body = made("Body", parts, (0, 0, low))
    marker("Seat", (0, -0.30, 2.54), 0.0, body)
    marker("Exhaust", end, 0.0, body)
    # under it: axles with round gears, long bars, springs
    parts = [plate(rounded([(-0.46, 1.98), (0.46, 1.98), (0.28, 1.22), (-0.28, 1.22)], 0.08, 2), -0.34, 0.34, GREY, 0.05)]
    parts.append(box((0, 0, 1.96), (0.80, 3.9, 0.16), DARK, 0.04))
    for s in (-1, 1):
        parts.append(slab(rounded([(-0.30, 1.92), (0.30, 1.92), (0.20, 1.30), (-0.20, 1.30)], 0.05, 2), s, 0.33, 0.38, "#7b7f88", 0.015))
        for y in (-0.14, 0.14):
            parts.append(bolt((s * 0.385, y, 1.36), 0.05, IRON))
    for y in (fy, by):
        a = 1 if y > 0 else -1
        parts.append(stick((-wx, y, r), (wx, y, r), 0.12, GREY, around=12))
        parts.append(ball((0, y, r), 0.30, GREY, around=16, rings=10))
        parts.append(place(turned([(0.31, -0.03), (0.33, -0.02), (0.33, 0.02), (0.31, 0.03)], (0, 0, 0), IRON, around=18), (0, y, r), (0, math.pi / 2, 0)))
        parts.append(stick((0, a * 0.2, 1.45), (0, y - a * 0.2, r), 0.075, DARK, around=8))
        for s in (-1, 1):
            parts.append(stick((s * 0.34, a * 0.16, 1.36), (s * 0.66, y, r), 0.05, DARK, around=6))
            parts.append(stick((s * 0.34, a * 0.30, 1.78), (s * 0.60, y - a * 0.02, r + 0.10), 0.05, DARK, around=6))
            parts.append(box((s * 0.68, y, r + 0.08), (0.24, 0.30, 0.30), GREY, 0.05))
            parts += spring(s * 0.68, y, 1.32, 2.52)
    made("Frame", parts)
    hang_wheels({"F": (wx, fy, r), "B": (wx, by, r)}, lambda: tyre(r, 0.76, GREY, 15, 0.26, high=0.095))
    return {**measured(), "wheels": {"F": r, "B": r}}


# --- files ---

site_machines.ORDER += [one for one in ("robot", "vacuum", "snowball", "firetruck", "monster", "magnet") if one not in site_machines.ORDER]
site_machines.SMALL += ("snowball_ball", "magnet_shoe")

if __name__ == "__main__":
    run(MACHINES, sys.argv)
