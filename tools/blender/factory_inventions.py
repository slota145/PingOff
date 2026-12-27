"""The inventions of the factory (docs/references/factory_inventions.jpg): silly launchers which shoot towards -z, assets/models/factory/{blower,fisher,bubbler,
catapult,tickler,trumpet,glove,rainbow}.glb, and mini_<id> for the belts. Origin on the ground between the wheels, Aim.rotation.x > 0 lifts the muzzle.
The first part of the file is the kit of all my scripts (factory_halls.py, factory_range.py, factory_dock.py). Godot axes.
Usage: tools/blender/build.sh "factory_inventions.py [name ...]" """
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kart_soft import empty  # noqa: E402,F401
from sea_land import (A, SKIN, SNOW, SNOW_DARK, TAU, Heap, aim, disc, export, frond, lathe, lin, lump, mix, one_kind, out, place, post, put, reset, rope, rot, smooth,  # noqa: E402,F401
                      solid)

OAK, OAK_DARK, OAK_LIGHT = "#bd7a40", "#8a5229", "#dda565"
GOLD, GOLD_DARK, GOLD_LIGHT = "#f4b62c", "#b9760f", "#ffe48a"
TEAL, TEAL_DARK, TEAL_LIGHT = "#4fb8a6", "#2b7f78", "#93e0cd"
IRON, IRON_DARK, IRON_LIGHT = "#98a3b3", "#5c6675", "#d3dbe6"
RED, YELLOW, BLUE, GREEN, PINK, PURPLE = "#e8453f", "#ffc93a", "#3f9fe0", "#58b84f", "#f06aa8", "#9a62cf"
WHITE = "#fffaf0"


# --- the kit ---

def rbox(size, at, color, b=0.03, turn=0.0, tilt=0.0, roll=0.0, h=None, top=None, shade=0.5):
    """A box with round edges, 44 triangles (b = 0: hard edges, 12). top: another colour of its upper side."""
    h = h or Heap()
    if not b:
        r, (x, y, z) = rot(turn, tilt, roll), A(size, float) / 2
        v = [r @ A((sx * x, sy * y, sz * z)) + A(at) for sy in (-1, 1) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        f = [(0, 1, 2, 3), (4, 5, 6, 7)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)]
        return solid(h, v, f, [lin(color), lin(top if top is not None else color)] + [lin(color)] * 4, flat=True, shade=shade)
    s = A(size, float) / 2
    b = min(b, *(s * 0.9))
    r = rot(turn, tilt, roll)
    v, n, c, number = [], [], [], {}
    for x in (-1, 1):
        for y in (-1, 1):
            for z in (-1, 1):
                for k in range(3):
                    p = A((x, y, z)) * (s - b)
                    p[k] += (x, y, z)[k] * b
                    e = A((x, y, z), float) * 0.18
                    e[k] = (x, y, z)[k]
                    number[x, y, z, k] = len(v)
                    v.append(r @ p + A(at))
                    n.append(r @ e / np.linalg.norm(e))
                    c.append(lin(top if top is not None and k == 1 and y > 0 else color))
    f = []
    for k in range(3):
        i, j = (k + 1) % 3, (k + 2) % 3

        def key(a, bb, c_, which):
            q = [0, 0, 0]
            q[k], q[i], q[j] = a, bb, c_
            return number[(*q, which)]
        for a in (-1, 1):
            f.append((key(a, -1, -1, k), key(a, 1, -1, k), key(a, 1, 1, k), key(a, -1, 1, k)))
            for e in (-1, 1):  # the edge along axis j between the sides k and i
                f.append((key(a, e, -1, k), key(a, e, 1, k), key(a, e, 1, i), key(a, e, -1, i)))
    f += [tuple(number[x, y, z, k] for k in range(3)) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    return solid(h, v, f, A(c), normals=n, shade=shade)


def axis(d):
    """A matrix whose y looks along d, whatever d is."""
    return aim(d, (0.0, 0.0, 1.0) if abs(d[2]) < 0.8 * np.linalg.norm(d) else (1.0, 0.0, 0.0))


def turned(profile, color, at=(0, 0, 0), d=(0, 1, 0), around=12, h=None, shade=0.5, wobble=None):
    """Turned round an axis d: profile = [(radius, along, colour)], colour None = color; the same point twice makes a hard edge."""
    h = h or Heap()
    cs = [color if len(p) < 3 or p[2] is None else p[2] for p in profile]
    return place(h, lathe([p[:2] for p in profile], (lambda a, k: cs[k](a) if callable(cs[k]) else cs[k]), around, wobble, SKIN, shade), at, axis(d))


def orb(r, color, at=(0, 0, 0), around=10, rings=6, h=None, dark=None, size=(1, 1, 1), shade=0.5, d=(0, 1, 0)):
    """A ball; dark = its colour below."""
    pr = []
    for k in range(rings + 1):
        a = math.pi * k / rings
        pr.append((r * math.sin(a), -r * math.cos(a), color if dark is None else mix(dark, color, 0.15 + 1.1 * k / rings)))
    one = turned(pr, color, d=d, around=around, shade=shade)
    return (h or Heap()).set(one, at, 0, (size[0], size[2], size[1]))


def coil(a, b, big, thin, turns, color=IRON, around=5, steps=9, h=None, big2=None, ends=True):
    """A spring from a to b."""
    a, b = A(a, float), A(b, float)
    m = axis(b - a)
    n = round(turns * steps)
    long = np.linalg.norm(b - a)
    pts = []
    for i in range(n + 1):
        t = i / n
        r = big + ((big2 or big) - big) * t
        q = TAU * turns * t
        y = t
        if ends:
            y = min(max((t - 0.5 / turns) / (1 - 1.0 / turns), 0), 1)
        pts.append(a + m @ A((r * math.cos(q), thin + y * (long - 2 * thin), r * math.sin(q))))
    return rope(pts, thin, color, around, h)


def prism(outline, z0, z1, color, bevel=0.03, side=None, h=None, at=(0, 0, 0), turn=0.0, tilt=0.0, roll=0.0, back=False, middle=None, shade=0.45):
    """A flat shape (x, y) with thickness from z0 to z1 (its face looks to z1); it must be a star seen from its middle."""
    h = h or Heap()
    p = A(outline, float)
    nxt, pre = np.roll(p, -1, 0), np.roll(p, 1, 0)
    if np.sum(p[:, 0] * nxt[:, 1] - nxt[:, 0] * p[:, 1]) < 0:
        p = p[::-1]
        nxt, pre = np.roll(p, -1, 0), np.roll(p, 1, 0)
    e1, e2 = p - pre, nxt - p
    n = np.stack([e1[:, 1], -e1[:, 0]], 1) / np.linalg.norm(e1, axis=1, keepdims=True) + np.stack([e2[:, 1], -e2[:, 0]], 1) / np.linalg.norm(e2, axis=1, keepdims=True)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 0.5)
    m = len(p)
    mid = A(middle) if middle else p.mean(0)
    side = side or color
    r = rot(turn, tilt, roll)
    s = 1 if z1 > z0 else -1
    rows = [(p, z0, n, 0.0, side), (p, z1 - s * bevel, n, 0.0, side), (p, z1 - s * bevel, n, 0.8, color), (p - n * bevel, z1, n * 0.4, 1.0, color)]
    v, nn, c, f = [], [], [], []
    for q, z, e, up, col in rows:
        for i in range(m):
            v.append((*q[i], z))
            nn.append((*e[i], s * up))
            c.append(lin(col))
    for k in (0, 2):
        f += [(k * m + i, k * m + (i + 1) % m, (k + 1) * m + (i + 1) % m, (k + 1) * m + i) for i in range(m)]
    v.append((*mid, z1))
    nn.append((0, 0, s))
    c.append(lin(color))
    f += [(3 * m + i, 3 * m + (i + 1) % m, 4 * m) for i in range(m)]
    if back:
        k = len(v)
        v += [(*q, z0) for q in p] + [(*mid, z0)]
        nn += [(0, 0, -s)] * (m + 1)
        c += [lin(side)] * (m + 1)
        f += [(k + (i + 1) % m, k + i, k + m) for i in range(m)]
    nn = A(nn) / np.linalg.norm(nn, axis=1, keepdims=True)
    return put(h, A(v) @ r.T + A(at, float), f, A(c), normals=nn @ r.T, shade=shade)


def wheel(r, wide, at, side=1, rim=OAK, face=OAK_LIGHT, hub=IRON, around=12, h=None, d=None):
    """A wheel of wood, its outer face looks to side * x."""
    w = wide / 2
    pr = [(r * 0.55, -w, OAK_DARK), (r * 0.9, -w, OAK_DARK), (r, -w * 0.6, rim), (r, w * 0.5, rim), (r * 0.93, w, face), (r * 0.93, w, OAK), (r * 0.80, w * 1.0, OAK), (r * 0.80, w, face), (r * 0.34, w, face), (r * 0.34, w, hub),
          (r * 0.30, w * 1.5, hub), (0, w * 1.6, mix(hub, "#ffffff", 0.35))]
    return turned(pr, rim, at, d or (side, 0, 0), around, h, 0.35)


def snow_strip(points, wide, thick, h=None, side=(0, 0, 1), drip=0.12, seed=1, taper=True):
    """Soft snow that lies on a beam or an edge of a roof along points."""
    h = h or Heap()
    rnd = random.Random(seed)
    side = A(side, float)
    p = A(points, float)
    n = len(p)
    v, c = [], []
    w0 = rnd.uniform(0, 6)
    for i in range(n):
        t = i / (n - 1)
        e = max(0.02, math.sin(math.pi * t)) ** 0.35 if taper else 1.0
        a = 1 + 0.13 * math.sin(i * 1.9 + w0)
        q = wide / 2 * e * a
        k = thick * e * (1 + 0.16 * math.sin(i * 1.3 + 2 * w0))
        for u, y, dark in ((-1.0, -drip * (1.0 + 0.7 * math.sin(i * 2.3 + w0)) * e, 0.9), (-1.08, 0.35 * k, 0.3), (-0.45, k, 0), (0.45, k, 0), (1.08, 0.35 * k, 0.3), (1.0, -drip * (1.0 + 0.7 * math.sin(i * 2.9 + 1 + w0)) * e, 0.9)):
            v.append(p[i] + side * u * q + (0, y, 0))
            c.append(mix(SNOW, SNOW_DARK, dark))
    f = [(i * 6 + k, i * 6 + k + 1, i * 6 + k + 7, i * 6 + k + 6) for i in range(n - 1) for k in range(5)]
    d = p[1] - p[0]
    if np.cross(side, d)[1] < 0:
        f = [q[::-1] for q in f]
    f += [(0, 1, 2, 3, 4, 5), tuple((n - 1) * 6 + k for k in range(6))]
    return put(h, v, f, A(c), shade=0.3)


def star_shape(r, inner=0.5, blunt=0.12, turn=0.0):
    """The outline of a chubby five-pointed star."""
    pts = []
    for i in range(5):
        a = TAU * i / 5 + turn
        for k in (-blunt, blunt):
            pts.append((r * 0.96 * math.sin(a + k), r * 0.96 * math.cos(a + k)))
        a += TAU / 10
        pts.append((r * inner * math.sin(a), r * inner * math.cos(a)))
    return pts


def save(name, parts, poses=None):
    """parts = [(node name, heap or None, origin, parent name or None)]; no heap = an empty node; its triangles stand round the origin."""
    made = {}
    total = 0
    for key, heap, at, parent in parts:
        up = made.get(parent)
        if heap is None:
            made[key] = empty(key, at, up)
        else:
            made[key] = out(key, one_kind(heap, "glow_both" if key.startswith("Lamp") else SKIN), at, up)
            total += len(made[key].data.polygons)
    for key, pose in (poses or {}).items():  # Godot axes: rotation.x and scale.z
        for what, much in pose:
            if what == "rotation":
                made[key].rotation_euler.x = much
            else:
                made[key].scale.y = much
    print("model %s: %d" % (name, total))
    export("factory/" + name)


def run(all_, name_of=None):
    """Builds the models that are asked for."""
    wish = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for name, build in all_.items():
        if not wish or name in wish:
            reset()
            build()


# --- parts of the inventions ---

def cart(wide, long, y, r=0.17, color=OAK, top=OAK_LIGHT, rim=OAK, face=OAK_LIGHT, hub=IRON, boards=4, thick=0.10, reach=0.3):
    """A little cart with four wheels; y = the top of its board."""
    h = Heap()
    if boards:
        for k in range(boards):
            u = -long / 2 + long * (k + 0.5) / boards
            rbox((wide, thick, long / boards - 0.012), (0, y - thick / 2, u), mix(color, top, 0.25 + 0.3 * (k % 2)), 0.02, h=h, top=mix(top, color, 0.3 * (k % 2)))
    else:
        rbox((wide, thick, long), (0, y - thick / 2, 0), color, 0.035, h=h, top=top)
    for z in (-long * reach * 1.15, long * reach * 1.15):
        post((-wide / 2 - 0.05, r, z), (wide / 2 + 0.05, r, z), 0.035, IRON_DARK, 5, h=h)
        for s in (-1, 1):
            wheel(r, 0.11, (s * (wide / 2 + 0.07), r, z), s, rim, face, hub, 12, h)
    return h


def flat_dot(h, at, n, r, color, sides=7, near=None):
    """A round spot on a surface."""
    m = axis(n)
    v = [A(at, float)] + [A(at) + m @ A((r * math.cos(TAU * i / sides), 0, r * math.sin(TAU * i / sides))) for i in range(sides)]
    return put(h, v, [(0, 1 + i, 1 + (i + 1) % sides) for i in range(sides)], [lin(color)] * (sides + 1), normals=[A(n) / np.linalg.norm(n)] * (sides + 1), shade=0.35)


def dots_on(h, profile, at, d, spots, colors, r=0.045, up=0.006):
    """Spots on a turned shape: spots = [(along, angle)]."""
    m = axis(d)
    for k, (t, a) in enumerate(spots):
        q = np.interp(t, [p[1] for p in profile], [p[0] for p in profile])
        g = (np.interp(t + 0.02, [p[1] for p in profile], [p[0] for p in profile]) - np.interp(t - 0.02, [p[1] for p in profile], [p[0] for p in profile])) / 0.04
        n = A((math.cos(a), -g, math.sin(a)))
        n /= np.linalg.norm(n)
        sides = 7
        x = A((-math.sin(a), 0, math.cos(a)))
        y = np.cross(n, x)
        v = []
        for i in range(-1, sides):
            p = A((q * math.cos(a), t, q * math.sin(a))) + (0 if i < 0 else r * (x * math.cos(TAU * i / sides) + y * math.sin(TAU * i / sides)))
            rr = np.interp(p[1], [p_[1] for p_ in profile], [p_[0] for p_ in profile]) + up + 0.004
            b = math.atan2(p[2], p[0])
            v.append(m @ A((rr * math.cos(b), p[1], rr * math.sin(b))) + A(at))
        put(h, v, [(0, 1 + i, 1 + (i + 1) % sides) for i in range(sides)], [lin(colors[k % len(colors)])] * (sides + 1), normals=[m @ n] * (sides + 1), shade=0.4)
    return h


def eye(h, at, r, look=(1, 0, 0)):
    d = A(look, float) / np.linalg.norm(look)
    orb(r, "#fffdf6", at, 10, 6, h)
    p = A(at) + d * r * 0.62
    orb(r * 0.62, "#3a2418", p, 8, 5, h)
    orb(r * 0.2, "#ffffff", p + d * r * 0.5 + A((0, r * 0.28, -r * 0.18)), 5, 4, h)


def fish(h, long, tall, wide, back, belly, at=(0, 0, 0), eyes=True):
    """A little fish that swims towards -z."""
    pr = [(0.02, -0.40), (0.16, -0.30), (0.40, -0.08), (0.50, 0.14), (0.42, 0.34), (0.22, 0.47), (0.0, 0.5)]
    one = turned([(r, t) for r, t in pr], back, d=(0, 0, -1), around=10)
    one.paint(lambda p, n, c: c * mix(mix(belly, back, 0.0) / np.maximum(lin(back), 1e-3), (1, 1, 1), smooth(-0.22, 0.05, p[:, 2])))
    h.set(one, at, 0, (wide, long, tall))
    fin = [(-0.05, 0.0), (0.10, 0.34), (0.26, 0.42), (0.20, 0.0), (0.26, -0.42), (0.10, -0.34)]
    prism([(x * long, y * tall) for x, y in fin], -0.02, 0.02, back, 0.012, at=A(at) + (0, 0, long * 0.40), turn=-math.pi / 2, h=h, back=True)
    prism([(x * long, y * tall) for x, y in ((-0.16, 0.42), (0.0, 0.72), (0.14, 0.62), (0.16, 0.40))], -0.015, 0.015, mix(back, "#1c3a55", 0.25), 0.01, at=at, turn=-math.pi / 2, h=h, back=True)
    if eyes:
        for s in (-1, 1):
            orb(tall * 0.12, "#fffdf6", A(at) + (s * wide * 0.37, tall * 0.12, -long * 0.30), 7, 4, h)
            orb(tall * 0.07, "#20252e", A(at) + (s * wide * 0.44, tall * 0.12, -long * 0.315), 6, 4, h)


# --- the inventions ---

def blower():
    """Snowballs roll down the funnel, the crank blows them out."""
    body = cart(0.52, 0.86, 0.27, 0.17, TEAL_DARK, TEAL, hub=TEAL_LIGHT, boards=0)
    y = 0.58
    for s in (-1, 1):
        for z in (-0.18, 0.24):
            prism([(-0.10, 0), (0.10, 0), (0.07, 0.24), (-0.07, 0.24)], -0.04, 0.04, TEAL, 0.02, h=body, at=(s * 0.19, 0.26, z), turn=s * math.pi / 2, side=TEAL_DARK)
    a = Heap()
    pr = [(0.0, -0.50, TEAL_DARK), (0.17, -0.49, TEAL_DARK), (0.27, -0.41), (0.33, -0.26), (0.35, -0.06), (0.34, 0.12), (0.28, 0.27), (0.20, 0.33), (0.20, 0.33, GOLD_DARK), (0.225, 0.34, GOLD), (0.225, 0.42, GOLD_LIGHT), (0.20, 0.43, GOLD_DARK), (0.17, 0.43),
          (0.18, 0.60), (0.215, 0.74, TEAL_LIGHT), (0.27, 0.77, TEAL_LIGHT), (0.29, 0.82, TEAL_LIGHT), (0.27, 0.87, TEAL_LIGHT), (0.21, 0.88, TEAL_LIGHT), (0.18, 0.84, TEAL_DARK), (0.16, 0.70, "#17474b"), (0.0, 0.60, "#0f3338")]
    turned(pr, TEAL, d=(0, 0, -1), around=14, h=a)
    for t, r in ((-0.26, 0.335), (0.12, 0.345)):
        turned([(r - 0.02, t - 0.05, GOLD_DARK), (r + 0.025, t - 0.045), (r + 0.03, t, GOLD_LIGHT), (r + 0.02, t + 0.045), (r - 0.03, t + 0.055, GOLD_DARK)], GOLD, d=(0, 0, -1), around=14, h=a)
        for k in range(6):
            q = TAU * k / 6 + 0.2
            orb(0.02, GOLD_LIGHT, ((r + 0.03) * math.cos(q), (r + 0.03) * math.sin(q), -t), 5, 3, a, GOLD_DARK)
    # the funnel
    turned([(0.20, 0.28, GOLD_DARK), (0.21, 0.30), (0.20, 0.38, GOLD_LIGHT), (0.17, 0.39, GOLD_DARK), (0.15, 0.39, TEAL_DARK), (0.165, 0.42), (0.35, 0.68), (0.35, 0.68, GOLD_DARK), (0.40, 0.68, GOLD), (0.415, 0.73, GOLD_LIGHT), (0.39, 0.765, GOLD_LIGHT),
            (0.35, 0.75, GOLD), (0.33, 0.70, GOLD_DARK), (0, 0.66, SNOW_DARK)], TEAL, (0, 0, 0.06), around=16, h=a)
    for k in range(6):
        q = TAU * k / 6
        orb(0.017, GOLD_LIGHT, (0.21 * math.cos(q), 0.34, 0.06 + 0.21 * math.sin(q)), 5, 3, a, GOLD_DARK)
    for ring, r, yy in ((6, 0.215, 0.73), (3, 0.12, 0.83), (1, 0, 0.92)):
        for k in range(ring):
            q = TAU * k / ring + 0.4 * ring
            orb(0.125, "#ffffff", (r * math.cos(q), yy, 0.06 + r * math.sin(q)), 8, 5, a, "#bcd3ea", shade=0.3)
    # the white hose behind
    line = [(-0.24, 0.52, 0.12), (-0.38, 0.55, 0.20), (-0.44, 0.40, 0.30), (-0.42, 0.18, 0.40), (-0.28, 0.05, 0.42), (-0.14, 0.0, 0.42)]
    t = np.linspace(0, 1, 23)
    p = A(line)
    s = np.linspace(0, 1, len(line))
    pts = np.stack([np.interp(t, s, np.convolve(np.pad(p[:, k], 1, "edge"), (0.0, 1, 0.0), "valid")) for k in range(3)], 1)
    for _ in range(3):
        pts[1:-1] = (pts[:-2] + 2 * pts[1:-1] + pts[2:]) / 4
    rope(pts, 0.07, lambda q: "#fff8ea" if round(q * 22) % 2 else "#cfc6b8", 6, a, sizes=[0.082 if i % 2 else 0.062 for i in range(23)])
    crank = Heap()
    turned([(0.15, 0, GOLD_DARK), (0.15, 0.03, GOLD), (0.10, 0.05, GOLD_LIGHT), (0.10, 0.05, TEAL_DARK), (0.07, 0.06, TEAL), (0, 0.06, TEAL)], GOLD, d=(1, 0, 0), around=12, h=crank)
    turned([(0.045, 0.04), (0.045, 0.11), (0.03, 0.12, IRON_LIGHT), (0, 0.12, IRON_LIGHT)], IRON, d=(1, 0, 0), around=8, h=crank)
    rbox((0.035, 0.24, 0.055), (0.10, 0.10, 0), IRON, 0.015, h=crank)
    turned([(0.03, 0.09, OAK_DARK), (0.042, 0.11, OAK), (0.05, 0.22, OAK_LIGHT), (0.035, 0.25, OAK_LIGHT), (0, 0.25, OAK_LIGHT)], OAK, (0, 0.20, 0), (1, 0, 0), 8, crank)
    save("blower", [("Body", body, (0, 0, 0), None), ("Aim", a, (0, y, 0.02), None), ("SpinX_crank", crank, (0.335, 0, 0.07), "Aim"), ("Muzzle", None, (0, 0, -0.90), "Aim")])


def fisher():
    """A fish that spits fish."""
    body = cart(0.54, 0.86, 0.25, 0.15)
    for s in (-1, 1):
        prism([(-0.17, 0), (0.17, 0), (0.09, 0.30), (0.05, 0.36), (-0.05, 0.36), (-0.09, 0.30)], -0.045, 0.045, OAK_LIGHT, 0.025, OAK, body, (s * 0.19, 0.24, 0.10), s * math.pi / 2)
    post((-0.25, 0.52, 0.10), (0.27, 0.52, 0.10), 0.032, IRON, 7, h=body)
    turned([(0.05, 0), (0.05, 0.03), (0, 0.035, IRON_LIGHT)], IRON, (0.25, 0.52, 0.10), (1, 0, 0), 8, body)
    rbox((0.03, 0.05, 0.24), (0.30, 0.58, 0.19), IRON, 0.012, tilt=-0.6, h=body)
    turned([(0.03, 0, OAK_DARK), (0.045, 0.02), (0.05, 0.13, OAK_LIGHT), (0, 0.15, OAK_LIGHT)], OAK, (0.31, 0.65, 0.29), (1, 0, 0), 8, body)
    a = Heap()
    cy = 0.32
    rbox((0.10, 0.14, 0.14), (0, 0.03, 0), IRON, 0.02, h=a)
    orange, deep, cream = "#f5872c", "#d95f1e", "#ffe3b8"
    big = turned([(0.05, -0.56), (0.13, -0.46), (0.25, -0.30), (0.34, -0.08), (0.365, 0.10), (0.335, 0.27), (0.30, 0.36), (0.30, 0.36, "#ffa24a"), (0.345, 0.38, "#ffa24a"), (0.365, 0.43, "#ffb163"), (0.34, 0.48, "#ffa24a"), (0.29, 0.49, "#f07c28"), (0.25, 0.45, "#b83a34"), (0.24, 0.30, "#8a2430"), (0.14, 0.05, "#5a1424"), (0, 0.0, "#4a101e")],
                 orange, d=(0, 0, -1), around=16)

    def coat(p, n, c):
        x, z, y = p[:, 0], -p[:, 1], p[:, 2]
        out_ = (z > -0.365)
        low = smooth(-0.05, -0.26, y) if False else 1 - smooth(-0.27, -0.10, y)
        c = np.where(out_[:, None], c + (lin(cream) - c) * (low * 0.95)[:, None], c)
        return np.where(out_[:, None], c + (lin(deep) - c) * (0.55 * smooth(0.16, 0.38, y))[:, None], c)
    big.paint(coat)
    a.set(big, (0, cy, 0), 0, (0.84, 1.0, 1.0))
    # scales: little darker arcs
    for s in (-1, 1):
        for i, (z, yy) in enumerate(((0.16, 0.12), (0.16, -0.02), (0.27, 0.05), (0.05, 0.18), (0.27, 0.16), (0.36, 0.09))):
            r = np.interp(-z, [-0.56, -0.46, -0.30, -0.08, 0.10, 0.27], [0.05, 0.13, 0.25, 0.34, 0.365, 0.335])
            x = 0.84 * math.sqrt(max(r * r - yy * yy, 0.001)) + 0.004
            rope([(s * (x - 0.012), cy + yy + 0.05, z - 0.02), (s * (x + 0.006), cy + yy, z + 0.035), (s * (x - 0.002), cy + yy - 0.05, z - 0.02)], 0.009, deep, 3, a)
        eye(a, (s * 0.245, cy + 0.15, -0.16), 0.098, (s, 0.12, -0.35))
        prism([(0, 0), (0.08, 0.09), (0.22, 0.10), (0.26, 0.02), (0.20, -0.08), (0.08, -0.08)], -0.02, 0.02, "#ff9b3e", 0.015, deep, a, (s * 0.31, cy - 0.10, 0.0), -math.pi / 2 + s * 0.45, back=True)
    fin = [(-0.20, 0), (-0.14, 0.13), (0.02, 0.21), (0.10, 0.18), (0.13, 0.11), (0.21, 0.10), (0.24, -0.02), (0.0, -0.06)]
    prism(fin, -0.028, 0.028, "#ff9b3e", 0.02, deep, a, (0, cy + 0.31, 0.06), -math.pi / 2, back=True)
    tail = [(-0.06, 0.06), (0.10, 0.22), (0.24, 0.29), (0.27, 0.22), (0.20, 0.0), (0.27, -0.22), (0.24, -0.29), (0.10, -0.22), (-0.06, -0.06)]
    prism(tail, -0.03, 0.03, "#ff9b3e", 0.02, deep, a, (0, cy, 0.56), -math.pi / 2, back=True, middle=(0.08, 0))
    prism([(-0.08, 0.05), (0.10, 0.03), (0.13, -0.10), (0.02, -0.09)], -0.02, 0.02, "#ff9b3e", 0.012, deep, a, (0, cy - 0.31, 0.14), -math.pi / 2, back=True)
    shot = Heap()
    coil((0, 0, 0.52), (0, 0, 0.03), 0.085, 0.017, 6, IRON, 4, 9, shot)
    turned([(0, -0.03, OAK_DARK), (0.13, -0.02, OAK), (0.15, 0.0, OAK), (0.185, 0.18, OAK_LIGHT), (0.185, 0.20, "#f0c78c"), (0.155, 0.20, "#f0c78c"), (0.14, 0.12, OAK_DARK), (0, 0.06, "#4f2d18")], OAK, d=(0, 0, -1), around=14, h=shot)
    fish(shot, 0.40, 0.22, 0.17, "#5fa9d6", "#e2f2fa", (0, 0, -0.24))
    save("fisher", [("Body", body, (0, 0, 0), None), ("Aim", a, (0, 0.54, 0.10), None), ("Shot", shot, (0, cy - 0.01, -0.44), "Aim"), ("Muzzle", None, (0, cy - 0.01, -0.90), "Aim")])


def bubbler():
    """A pot of soap: the fan blows through the ring."""
    lilac, lilac_dark, sky, sky_dark = "#b98be4", "#8a5cc4", "#6fbdf0", "#3f8fd4"
    body = cart(0.52, 0.80, 0.25, 0.15, sky_dark, "#64aeea", hub="#7fc4f4", boards=0, thick=0.12)
    turned([(0.27, 0.24, lilac_dark), (0.27, 0.28), (0.20, 0.33), (0.17, 0.37), (0.17, 0.42)], lilac, around=16, h=body)
    a = Heap()
    turned([(0.10, -0.10, sky_dark), (0.22, -0.07, sky_dark), (0.32, 0.04), (0.355, 0.18, "#8accf6"), (0.33, 0.32), (0.29, 0.39), (0.29, 0.39, lilac_dark), (0.335, 0.40, lilac), (0.355, 0.44, "#cfa8f2"), (0.33, 0.48, "#cfa8f2"), (0.28, 0.47, lilac), (0.265, 0.42, lilac_dark), (0.265, 0.42, "#a9e2fa"), (0, 0.44, "#d6f4ff")],
           sky, around=18, h=a)
    rnd = random.Random(2)
    for k in range(9):  # foam and bubbles
        q, r = TAU * k / 9, 0.06 + 0.035 * (k % 3)
        d = 0.17 if k % 2 else 0.09
        orb(r, "#f4fdff" if k % 3 else "#ffe6fb", (d * math.cos(q), 0.45 + 0.02 * (k % 2), d * math.sin(q)), 7, 4, a, "#9fdcf8", shade=0.2)
    for x, y, z, r in ((0.10, 0.62, 0.02, 0.075), (-0.13, 0.68, 0.06, 0.05), (-0.02, 0.76, -0.05, 0.035)):
        orb(r, "#f2fcff", (x, y, z), 8, 5, a, "#a6dcff", shade=0.15)
        orb(r * 0.3, "#ffffff", (x + r * 0.45, y + r * 0.6, z + r * 0.55), 5, 3, a)
        orb(r * 0.55, "#ffc9f0", (x - r * 0.35, y - r * 0.2, z + r * 0.55), 6, 4, a)
    for x, y, z, r in ((0.30, 0.14, 0.17, 0.035), (0.33, 0.24, 0.09, 0.025), (0.25, 0.06, 0.20, 0.022), (-0.28, 0.20, 0.20, 0.032), (-0.31, 0.10, 0.12, 0.022)):
        orb(r, "#e8f9ff", (x, y, z), 5, 3, a)
    for s in (-1, 1):  # round bolts on the sides
        turned([(0.12, -0.05, lilac_dark), (0.12, 0.02), (0.09, 0.04, "#cfa8f2"), (0.05, 0.04, lilac_dark), (0.05, 0.07, "#cfa8f2"), (0, 0.075, "#cfa8f2")], lilac, (s * 0.34, 0.17, 0), (s, 0, 0), 12, a)
    # the motor behind with yellow hoses
    turned([(0.07, -0.16, sky_dark), (0.07, 0.10), (0.085, 0.10, lilac), (0.085, 0.16, lilac), (0.05, 0.19, "#cfa8f2"), (0, 0.19, "#cfa8f2")], sky, (0, 0.60, 0.34), (0, 0.0, 1), 10, a)
    rope([(0, 0.44, 0.30), (0, 0.52, 0.34), (0, 0.60, 0.33)], 0.05, sky_dark, 6, a)
    for s in (-1, 1):
        pts = [(s * 0.38, 0.17, 0.02), (s * 0.45, 0.22, 0.14), (s * 0.42, 0.42, 0.30), (s * 0.24, 0.57, 0.38), (s * 0.06, 0.60, 0.38)]
        rope([tuple(A(pts[i]) + (A(pts[i + 1]) - A(pts[i])) * t) for i in range(4) for t in (0, 0.33, 0.67)] + [pts[-1]], 0.03, lambda q: GOLD if round(q * 12) % 2 else "#d89a24", 5, a, sizes=[0.036 if i % 2 else 0.027 for i in range(13)])
    fan = Heap()
    for k in range(3):
        q = TAU * k / 3
        blade = [(-0.02, 0.0), (-0.075, 0.12), (-0.07, 0.22), (0.0, 0.26), (0.06, 0.21), (0.05, 0.10), (0.02, 0.0)]
        prism(blade, -0.012, 0.012, "#c3cedd", 0.01, IRON, fan, turn=0.0, roll=q, back=True)
    turned([(0.05, -0.04, lilac_dark), (0.05, 0.03), (0.03, 0.06, "#cfa8f2"), (0, 0.065, "#cfa8f2")], lilac, d=(0, 0, 1), around=8, h=fan)
    ring = Heap()
    orb(0.085, lilac, (0, 0, 0), 10, 6, ring, lilac_dark)
    turned([(0.05, 0.06, lilac_dark), (0.05, 0.13, "#cfa8f2"), (0.028, 0.14, sky_dark), (0.028, 0.44, sky), (0.045, 0.44, sky_dark), (0.045, 0.52, sky), (0, 0.53, sky)], lilac, around=8, h=ring)
    n = 32
    rope([(0.155 * math.sin(TAU * i / n), 0.73 - 0.215 * math.cos(TAU * i / n), 0) for i in range(n)], 0.035, "#8fd2f8", 5, ring, True, sizes=[0.040 if i % 2 else 0.029 for i in range(n)])
    rope([(0, -0.02, 0.14), (0, 0, 0.0)], 0.05, sky, 7, ring)
    save("bubbler", [("Body", body, (0, 0, 0), None), ("Aim", a, (0, 0.45, 0.04), None), ("Ring", ring, (0, 0.12, -0.44), "Aim"), ("SpinZ_fan", fan, (0, 0.60, 0.56), "Aim"), ("Muzzle", None, (0, 0.85, -0.48), "Aim")])


def pie(h, r, at=(0, 0, 0), m=None):
    """A cream pie with a cherry, standing on its origin."""
    one = Heap()
    n = 20
    turned([(0, 0, "#c98a45"), (0.62 * r, 0.0, "#c98a45"), (0.86 * r, 0.36 * r, "#dca055"), (1.0 * r, 0.42 * r, "#f0c078"), (1.04 * r, 0.52 * r, "#f7d08c"), (0.92 * r, 0.56 * r, "#f7d08c")], "#d99a4e", around=n, h=one, wobble=lambda a, k: 1 + (0.05 if k > 2 else 0.02) * math.cos(a * 10))
    turned([(0.92 * r, 0.54 * r, "#efe0cc"), (0.86 * r, 0.68 * r), (0.70 * r, 0.80 * r, "#fffdf6"), (0.60 * r, 0.80 * r, "#f0e4d4"), (0.52 * r, 0.96 * r), (0.34 * r, 1.04 * r, "#fffdf6"), (0.26 * r, 1.02 * r, "#f0e4d4"), (0.18 * r, 1.12 * r), (0, 1.16 * r, "#fffdf6")], "#fff6e8", around=n, h=one, wobble=lambda a, k: 1 + 0.045 * math.cos(a * 5 + k * 0.9), shade=0.4)
    orb(0.24 * r, "#e0243c", (0, 1.30 * r, 0), 9, 6, one, "#8f1026")
    orb(0.06 * r, "#ffd9dc", (0.08 * r, 1.42 * r, 0.12 * r), 5, 3, one)
    rope([(0, 1.5 * r, 0), (0.05 * r, 1.72 * r, 0), (0.2 * r, 1.9 * r, 0)], 0.035 * r, "#6b3a22", 4, one)
    place(h, one, at, np.eye(3) if m is None else m)
    return h


def catapult():
    """A big wooden spoon throws a cream pie; Spoon.rotation.x from 0 to about -1.9."""
    body = Heap()
    for s in (-1, 1):
        rbox((0.11, 0.13, 1.06), (s * 0.24, 0.24, 0.05), OAK, 0.025, h=body, top=OAK_LIGHT)
        prism([(-0.20, 0), (0.20, 0), (0.09, 0.32), (0.05, 0.39), (-0.05, 0.39), (-0.09, 0.32)], -0.045, 0.045, OAK_LIGHT, 0.025, OAK, body, (s * 0.17, 0.28, -0.16), s * math.pi / 2)
        turned([(0.05, 0), (0.05, 0.025), (0.03, 0.04, IRON_LIGHT), (0, 0.04, IRON_LIGHT)], IRON, (s * 0.21, 0.58, -0.16), (s, 0, 0), 8, body)
    for z in (-0.40, -0.05, 0.50):
        rbox((0.42, 0.11, 0.13 if z > -0.1 else 0.22), (0, 0.25, z), OAK_LIGHT, 0.025, h=body)
    for z in (-0.34, 0.42):
        post((-0.34, 0.19, z), (0.34, 0.19, z), 0.035, IRON_DARK, 5, h=body)
        for s in (-1, 1):
            wheel(0.19, 0.12, (s * 0.36, 0.19, z), s, h=body, around=14)
    turned([(0.10, 0.30, IRON_DARK), (0.10, 0.33, IRON), (0, 0.33, IRON)], IRON, (0, 0, 0.44), around=10, h=body)
    coil((0, 0.32, 0.44), (0, 0.90, 0.28), 0.075, 0.018, 6, GOLD, 5, 9, body)
    aim_ = Heap()
    post((-0.21, 0, 0), (0.21, 0, 0), 0.04, IRON, 8, h=aim_)
    # the arm looks up and back
    arm = Heap()
    lean = 0.88  # from upright towards the player
    d = A((0, math.cos(lean), math.sin(lean)))
    m = rot(0, lean)
    rbox((0.12, 1.00, 0.085), d * 0.28, OAK_LIGHT, 0.025, tilt=lean, h=arm)
    for s in (-1, 1):
        turned([(0.04, 0), (0.04, 0.02), (0, 0.03, IRON_LIGHT)], IRON, d * 0.42 + (s * 0.06, 0, 0), (s, 0, 0), 8, arm)
    up = A((0, math.cos(0.22), math.sin(0.22)))  # where the open side of the spoon looks: a little to the player
    bowl = d * 0.93
    b = axis(up)
    turned([(0, -0.15, OAK_DARK), (0.12, -0.13, OAK), (0.21, -0.05, OAK), (0.26, 0.06, OAK_LIGHT), (0.265, 0.09, "#efc48a"), (0.235, 0.09, "#efc48a"), (0.19, 0.0, OAK_DARK), (0, -0.05, OAK_DARK)], OAK, bowl, up, 16, arm)
    shot = Heap()
    pie(shot, 0.225, (0, 0, 0), b)
    where = bowl - up * 0.02
    save("catapult", [("Body", body, (0, 0, 0), None), ("Aim", aim_, (0, 0.58, -0.16), None), ("Spoon", arm, (0, 0, 0), "Aim"), ("Shot", shot, where, "Spoon"), ("Muzzle", None, where + up * 0.15, "Spoon")])


def feather(long, wide, color, light, bend=0.25, seed=1):
    """A feather that stands on its origin, its flat side looks to +z, its tip bends to -z."""
    h = Heap()
    n = 7
    rnd = random.Random(seed)
    v, c, f, nn = [], [], [], []
    for i in range(n + 1):
        t = i / n
        y, z = long * (0.10 + 0.90 * t), -bend * long * t * t
        w = wide * (math.sin(math.pi * min(1, 0.14 + 0.86 * t) ** 0.85) ** 0.8) if i < n else 0.0
        for s in (-1, 0, 1):
            jag = 0.8 if i % 2 else 1.06
            v.append((s * w * jag, y + (0.06 * long if s else 0) * (1 if i < n else 0), z - abs(s) * 0.12 * w))
            nn.append((s * 0.35, 0.25, 1))
            c.append(mix(color, light, 0.75 if s == 0 else 0.28 + 0.25 * (i % 2)))
    for i in range(n):
        for k in (0, 1):
            f.append((3 * i + k, 3 * i + k + 1, 3 * i + k + 4, 3 * i + k + 3))
    nn = A(nn) / np.linalg.norm(nn, axis=1, keepdims=True)
    put(h, v, f, A(c), normals=nn, shade=0.25)
    rope([(0, long * t, -bend * long * max(0, (t - 0.1) / 0.9) ** 2 + 0.008) for t in (0, 0.25, 0.5, 0.8)], 0.012, mix(light, "#ffffff", 0.6), 3, h, sizes=[0.018, 0.015, 0.011, 0.004])
    return h


def tickler():
    """Feathers on springs that turn and tickle."""
    body = Heap()
    for k in range(4):
        q = TAU * k / 4 + math.pi / 4
        x, z = 0.29 * math.sin(q), 0.29 * math.cos(q)
        turned([(0.045, 0.10), (0.045, 0.16), (0, 0.16)], IRON_DARK, (x, 0, z), around=7, h=body)
        turned([(0.035, -0.035, "#2f343e"), (0.065, -0.03, "#3d434f"), (0.065, 0.03, "#3d434f"), (0.035, 0.035, IRON), (0, 0.035, IRON_LIGHT)], IRON_DARK, (x, 0.065, z), (1, 0, 0), 10, body)
    turned([(0.33, 0.15, OAK_DARK), (0.38, 0.16, OAK), (0.39, 0.21, OAK), (0.37, 0.245, OAK_LIGHT), (0.18, 0.25, OAK_LIGHT), (0, 0.25, OAK_LIGHT)], OAK, around=20, h=body)
    turned([(0.17, 0.25, GOLD_DARK), (0.17, 0.28, GOLD), (0.11, 0.31, GOLD_LIGHT), (0.09, 0.31, IRON_DARK), (0.085, 0.36, IRON), (0.085, 0.50, IRON), (0, 0.50, IRON)], GOLD, around=12, h=body)
    a = Heap()
    turned([(0.10, -0.03, GOLD_DARK), (0.12, 0.0), (0.12, 0.03, GOLD_LIGHT), (0, 0.03, GOLD_LIGHT)], GOLD, around=12, h=a)
    # gear and crank on the right, on an arm of their own
    rope([(0.10, 0.0, 0.06), (0.36, -0.02, 0.16), (0.44, 0.10, 0.18), (0.44, 0.22, 0.18)], 0.035, IRON_DARK, 6, a)
    gear = [(r * math.cos(TAU * (i + o) / 10), r * math.sin(TAU * (i + o) / 10)) for i in range(10) for r, o in ((0.115, 0.0), (0.15, 0.12), (0.15, 0.38), (0.115, 0.5))]
    prism(gear, -0.03, 0.03, IRON, 0.012, IRON_DARK, a, (0.46, 0.22, 0.18), math.pi / 2, back=True)
    turned([(0.07, 0.03, GOLD_DARK), (0.065, 0.05, GOLD_LIGHT), (0.03, 0.05, IRON), (0.03, 0.09, IRON_LIGHT), (0, 0.09, IRON_LIGHT)], GOLD, (0.46, 0.22, 0.18), (1, 0, 0), 10, a)
    rbox((0.03, 0.25, 0.05), (0.54, 0.32, 0.22), IRON, 0.012, tilt=0.4, h=a)
    turned([(0.03, 0.0, OAK_DARK), (0.045, 0.02), (0.05, 0.13, OAK_LIGHT), (0, 0.15, OAK_LIGHT)], OAK, (0.55, 0.43, 0.265), (1, 0, 0), 8, a)
    f = Heap()
    turned([(0.30, 0.03, OAK_DARK), (0.35, 0.04, OAK), (0.36, 0.09, OAK), (0.34, 0.125, OAK_LIGHT), (0, 0.13, OAK_LIGHT)], OAK, around=20, h=f)
    turned([(0.075, 0.13, OAK_DARK), (0.075, 0.21, OAK), (0.05, 0.23, OAK_LIGHT), (0, 0.23, OAK_LIGHT)], OAK, around=10, h=f)
    rope([(0, 0.2, 0), (0, 0.42, 0)], 0.018, "#8a5a34", 5, f)
    f.set(feather(0.52, 0.115, "#f4b42c", "#ffe27a", 0.10), (0, 0.38, 0), 0.5)
    looks = (("#e23c3c", "#ff8a7a"), ("#3f8fdc", "#92c8fa"), ("#ee5fae", "#ffb0dc"), ("#f0a526", "#ffd980"), ("#4cb35a", "#a6e48c"), ("#3f8fdc", "#92c8fa"))
    for k, (c, l) in enumerate(looks):
        q = TAU * k / 6 + 0.3
        o = A((math.sin(q), 0, math.cos(q)))
        foot = o * 0.225 + (0, 0.13, 0)
        d = A((o[0] * 0.42, 1, o[2] * 0.42))
        d /= np.linalg.norm(d)
        long = 0.24 + 0.07 * (k % 2)
        turned([(0.055, 0, GOLD_DARK), (0.05, 0.025, GOLD_LIGHT), (0, 0.025, GOLD_LIGHT)], GOLD, foot, (0, 1, 0), 8, f)
        coil(foot + (0, 0.015, 0), foot + d * long, 0.036, 0.010, 6, IRON, 3, 7, f, 0.030)
        x = np.cross((0, 1, 0), o)  # the flat side looks outside, the tip bends outside
        place(f, feather(0.50, 0.112, c, l, 0.30, k), foot + d * (long - 0.02), np.stack([-x, d, np.cross(-x, d)], 1))
    save("tickler", [("Body", body, (0, 0, 0), None), ("Aim", a, (0, 0.50, 0), None), ("SpinY_feathers", f, (0, 0, 0), "Aim"), ("Muzzle", None, (0, 0.55, -0.45), "Aim")])


CONFETTI = ("#ef4f9a", "#3fb4e8", "#5cc65a", "#ffd23c", "#ff7b3c", "#9a6be0")


def trumpet():
    """The confetti trumpet."""
    red, red_dark = "#e64344", "#b52a36"
    body = cart(0.42, 0.80, 0.24, 0.16)
    side = [(-0.24, 0), (0.24, 0), (0.24, 0.07), (0.10, 0.16), (0.08, 0.40), (0.045, 0.47), (-0.045, 0.47), (-0.08, 0.40), (-0.10, 0.18), (-0.24, 0.07)]
    for s in (-1, 1):
        prism(side, -0.035, 0.035, red, 0.02, red_dark, body, (s * 0.175, 0.23, 0.08), s * math.pi / 2, back=True, middle=(0, 0.2))
        turned([(0.05, 0, GOLD_DARK), (0.05, 0.02), (0, 0.04, GOLD_LIGHT)], GOLD, (s * 0.21, 0.64, 0.08), (s, 0, 0), 8, body)
        for k, (u, y) in enumerate(((-0.13, 0.08), (0.13, 0.08), (0.0, 0.12), (0.03, 0.25), (-0.04, 0.34))):
            flat_dot(body, (s * 0.2115, 0.23 + y, 0.08 - s * 0 + u), (s, 0, 0), 0.032, (GREEN, YELLOW, YELLOW, "#ffb13c", YELLOW)[k])
    a = Heap()
    pr = [(0.0, -0.36, red_dark), (0.11, -0.35, red_dark), (0.145, -0.31, red), (0.15, 0.02, red), (0.15, 0.02, GOLD_DARK), (0.165, 0.03, GOLD), (0.165, 0.07, GOLD_LIGHT), (0.145, 0.08, GOLD_DARK), (0.15, 0.10, YELLOW), (0.18, 0.22, YELLOW), (0.25, 0.36, YELLOW), (0.36, 0.48, GOLD), (0.42, 0.52, GOLD), (0.43, 0.55, GOLD_LIGHT), (0.405, 0.575, GOLD_LIGHT),
          (0.37, 0.55, "#eda52a"), (0.24, 0.38, "#d28a1c"), (0.15, 0.22, "#a5650f"), (0, 0.15, "#6d3f0a")]
    turned(pr, red, d=(0, 0, -1), around=20, h=a)
    dots_on(a, pr[1:4], (0, 0, 0), (0, 0, -1), [(-0.26 + 0.11 * (k % 3), TAU * k / 11) for k in range(11)], (YELLOW,), 0.032)
    dots_on(a, pr[8:13], (0, 0, 0), (0, 0, -1), [(0.17 + 0.12 * (k % 3), TAU * k / 13) for k in range(13)], ("#f05a50", "#4fb6e6", "#ff9a3c"), 0.034)
    turned([(0.09, 0.34, IRON_DARK), (0.10, 0.36, IRON), (0.09, 0.44, IRON_LIGHT), (0.05, 0.45, IRON)], IRON, d=(0, 0, 1), around=12, h=a)
    orb(0.175, "#ffd24a", (0, 0, 0.58), 14, 9, a, "#c98a14")
    for k, (z, c) in enumerate(((-0.02, RED), (0.10, YELLOW), (0.22, BLUE))):
        turned([(0.035, 0.12, GOLD_DARK), (0.035, 0.18, GOLD), (0.018, 0.18, IRON), (0.018, 0.235, IRON), (0.045, 0.235, mix(c, "#202030", 0.25)), (0.05, 0.26, c), (0.035, 0.275, mix(c, "#ffffff", 0.35)), (0, 0.28, mix(c, "#ffffff", 0.35))], GOLD, (0, 0, z), around=9, h=a)
    loop_ = [(0, -0.12, 0.22), (0, -0.20, 0.24), (0, -0.265, 0.17), (0, -0.27, 0.0), (0, -0.265, -0.16), (0, -0.21, -0.25), (0, -0.14, -0.24)]
    rope(loop_, 0.032, GOLD, 7, a)
    rnd = random.Random(4)
    for k in range(16):  # confetti in its mouth
        q, r = TAU * k / 16 + rnd.uniform(-0.2, 0.2), rnd.uniform(0.10, 0.33)
        z = -np.interp(r, [0.0, 0.15, 0.24, 0.37], [0.16, 0.22, 0.38, 0.55]) - 0.03 - rnd.uniform(0, 0.10)
        s = 0.034
        m = rot(rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), rnd.uniform(0, 3))
        put(a, [m @ p + (r * math.cos(q), r * math.sin(q), z) for p in A([(-s, -s * 0.7, 0), (s, -s * 0.7, 0), (s, s * 0.7, 0), (-s, s * 0.7, 0)])], [(0, 1, 2, 3)], [lin(CONFETTI[k % 6])] * 4, normals=[m @ (0, 0, -1)] * 4, shade=0.2)
    for k, c in enumerate(("#ef4f9a", "#3fb4e8", "#ffd23c")):  # paper streamers
        q = TAU * k / 3 + 0.8
        w = A((math.cos(q), math.sin(q), 0))
        mid = [w * (0.16 + 0.26 * t + 0.03 * math.sin(t * 9)) + (0, 0.05 * math.sin(t * 7 + k), -0.36 - 0.42 * t) for t in np.linspace(0, 1, 8)]
        e = A((-w[1], w[0], 0)) * 0.022
        put(a, [p + e * s_ for p in mid for s_ in (-1, 1)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(7)], [mix(c, "#ffffff", 0.25 * (i % 2)) for i in range(8) for _ in (0, 1)], normals=[w] * 16, shade=0.2)
    save("trumpet", [("Body", body, (0, 0, 0), None), ("Aim", a, (0, 0.64, 0.08), None), ("Muzzle", None, (0, 0, -0.62), "Aim")])


def glove_shape(r=0.27):
    """A boxing glove that hits towards -z; its cuff ends at the origin."""
    h = Heap()
    red, deep, light = "#e53a35", "#a91f2a", "#ff7a66"
    k = r / 0.27
    turned([(0.105, 0.0, deep), (0.125, -0.01 + 0.02, red), (0.13, 0.10, red), (0.115, 0.125, deep), (0.125, 0.15, red), (0.15, 0.22, red)], red, d=(0, 0, -1), around=14, h=h)
    turned([(0, -0.005, "#5a1420"), (0.105, 0.0, "#7d1a26")], deep, d=(0, 0, -1), around=14, h=h)
    fist = turned([(0.14, 0.17), (0.185, 0.24), (0.235, 0.34), (0.255, 0.45), (0.235, 0.56), (0.17, 0.645), (0.08, 0.685), (0, 0.69)], red, d=(0, 0, -1), around=16)
    fist.paint(lambda p, n, c: c * (lin(light) / lin(red) * 0.34 + 0.66) ** (np.clip(p[:, 2] / 0.25, 0, 1) ** 2)[:, None])
    h.set(fist, (0, 0.02, 0), 0, (0.92, 1.0, 1.0))
    thumb = [(-0.12, 0.07, -0.20), (-0.20, 0.10, -0.29), (-0.225, 0.11, -0.39), (-0.19, 0.10, -0.47), (-0.17, 0.10, -0.495)]
    rope(thumb, 0.1, red, 9, h, sizes=[0.06, 0.095, 0.10, 0.075, 0.01])
    rbox((0.012, 0.09, 0.09), (0.125, 0.0, -0.06), "#ffe9b8", 0.006, h=h)
    rbox((0.09, 0.012, 0.075), (0.0, 0.127, -0.06), "#ffe9b8", 0.006, h=h)
    return Heap().set(h, (0, 0, 0), 0, k)


def gift_side(h, w, color, colors, at, turn=0.0, tilt=0.0, seed=1, ribbon=True):
    """A side of the gift box with spots: a square w wide round at, its face to +z before the turn."""
    r = rot(turn, tilt)
    at = A(at, float)
    n = r @ (0, 0, 1)
    q = w / 2
    rnd = random.Random(seed)
    spots = [(-0.31, 0.30), (-0.30, -0.05), (-0.33, -0.36), (0.31, 0.12), (0.30, -0.24), (0.33, 0.40), (-0.18, 0.12), (0.17, -0.42), (-0.17, -0.24), (0.17, 0.30)]
    for i, (x, y) in enumerate(spots):
        flat_dot(h, r @ A((x * w, y * w, 0.004)) + at, n, 0.042 * w / 0.56, colors[(i + seed) % len(colors)], 7)
    if ribbon:
        v = [r @ A((x * w, y * q * 1.0, 0.008)) + at for x, y in ((-0.10, -1), (0.10, -1), (0.10, 1), (-0.10, 1))]
        put(h, v, [(0, 1, 2, 3)], [lin(GOLD), lin(GOLD), lin("#ffd45c"), lin("#ffd45c")], normals=[n] * 4, shade=0.3)


def glove():
    """A boxing glove in a gift box. Coil.scale.z = the length of the spring; Shot stands at its end."""
    pink, blue = "#e85a82", "#4aa3d8"
    body = cart(0.50, 0.72, 0.21, 0.16, boards=3, thick=0.09)
    y = 0.62
    for s in (-1, 1):
        prism([(-0.13, 0), (0.13, 0), (0.05, 0.42), (-0.05, 0.42)], -0.025, 0.025, OAK_LIGHT, 0.015, OAK, body, (s * 0.325, 0.2, 0.06), s * math.pi / 2)
        rbox((0.09, 0.08, 0.26), (s * 0.29, 0.20, 0.06), OAK, 0.02, h=body)
    a = Heap()
    w, t = 0.56, 0.035
    q = w / 2
    # five sides, open to -z
    rbox((w, w, t), (0, 0, q - t / 2), pink, 0.012, h=a)
    for s in (-1, 1):
        rbox((t, w, w), (s * (q - t / 2), 0, 0), blue if s < 0 else pink, 0.012, h=a)
        rbox((w - 0.02, t, w), (0, s * (q - t / 2), 0), pink if s > 0 else blue, 0.012, h=a)
    e = q - t - 0.003
    for s, ax in ((-1, 0), (1, 0), (-1, 1), (1, 1)):  # inside
        v = [(s * e, x, z) if ax == 0 else (x, s * e, z) for x, z in ((-e, -q + 0.02), (e, -q + 0.02), (e, e), (-e, e))]
        put(a, v, [(0, 1, 2, 3)], [lin("#e9b45c"), lin("#e9b45c"), lin("#8f5c2a"), lin("#8f5c2a")], normals=[(-s, 0, 0) if ax == 0 else (0, -s, 0)] * 4, shade=0.2)
    put(a, [(-e, -e, e), (e, -e, e), (e, e, e), (-e, e, e)], [(0, 1, 2, 3)], [lin("#8f5c2a")] * 4, normals=[(0, 0, -1)] * 4, shade=0)
    mixd = (YELLOW, "#58b86a", "#4fb6e6", "#ffb13c")
    gift_side(a, w, pink, mixd, (0, 0, q), 0, 0, 1)
    gift_side(a, w, pink, mixd, (q, 0, 0), math.pi / 2, 0, 2)
    gift_side(a, w, blue, (YELLOW, "#ff8fb0", "#ffb13c"), (-q, 0, 0), -math.pi / 2, 0, 3)
    gift_side(a, w, pink, mixd, (0, q, 0), 0, -math.pi / 2, 4)
    # the key at the right side
    post((q, 0.0, 0.16), (q + 0.12, 0.0, 0.16), 0.025, GOLD, 7, h=a)
    for s in (-1, 1):
        rope([(q + 0.12, 0.075 * s + 0.055 * math.cos(TAU * i / 9), 0.16 + 0.055 * math.sin(TAU * i / 9)) for i in range(9)], 0.022, GOLD, 5, a, True)
    lid = Heap()  # its hinge is the upper front edge of the box; closed it hangs down (rotation.x = 0), it is saved open
    rbox((w + 0.05, w + 0.05, 0.07), (0, -q, -0.045), pink, 0.02, h=lid)
    put(lid, [(-0.2, -q - 0.2, -0.008), (0.2, -q - 0.2, -0.008), (0.2, -q + 0.2, -0.008), (-0.2, -q + 0.2, -0.008)], [(0, 1, 2, 3)], [lin("#ffd98a")] * 4, normals=[(0, 0, 1)] * 4, shade=0.2)
    gift_side(lid, w, pink, mixd, (0, -q, -0.081), math.pi, 0, 5)
    spring = Heap()
    coil((0, 0, 0), (0, 0, -1), 0.10, 0.021, 6, IRON, 5, 9, spring, ends=False)
    save("glove", [("Body", body, (0, 0, 0), None), ("Aim", a, (0, y, 0.06), None), ("Lid", lid, (0, q, -q), "Aim"), ("Coil", spring, (0, 0, 0.20), "Aim"), ("Shot", glove_shape(0.28), (0, 0, -0.30), "Aim"), ("Muzzle", None, (0, 0, -1.05), "Aim")],
         {"Lid": (("rotation", 3.55),), "Coil": (("scale", 0.5),)})


STRIPES = ("#e8453f", "#ff9a2e", "#ffd93c", "#5cc65a", "#3f9fe0", "#8f5fd0")


def rocket(h, k=1.0):
    """A toy rocket that flies to -z."""
    navy, deep = "#3f7fc8", "#2a5a9c"
    turned([(0.0, -0.25, IRON_DARK), (0.07, -0.25, IRON), (0.075, -0.22, IRON), (0.075, -0.22, navy), (0.10, -0.12, navy), (0.10, -0.12, GOLD), (0.107, -0.08, GOLD_LIGHT), (0.107, -0.08, navy), (0.115, 0.04, navy), (0.115, 0.04, GOLD), (0.115, 0.09, GOLD_LIGHT), (0.115, 0.09, RED), (0.105, 0.17, "#f05a48"), (0.07, 0.27, "#f05a48"), (0.0, 0.36, "#ff8a70")],
           navy, d=(0, 0, -1), around=12, h=h)
    for i in range(3):
        q = TAU * i / 3 + math.pi / 2
        m = rot(0, 0, q) @ rot(math.pi / 2)
        fin = Heap()
        prism([(-0.02, 0.06), (0.10, 0.09), (0.24, 0.20), (0.27, 0.19), (0.20, 0.05)], -0.014, 0.014, RED, 0.01, "#b52a36", fin, back=True)
        # x of the fin -> +z, y -> outwards
        out_ = A((math.cos(q), math.sin(q), 0))
        z = A((0, 0, 1.0))
        place(h, fin, (0, 0, 0), np.stack([z, out_, np.cross(z, out_)], 1))
    turned([(0.05, 0.22, "#ff8a2e"), (0.075, 0.30, "#ffb13c"), (0.05, 0.40, "#ffd95c"), (0.0, 0.52, "#fff0a0")], "#ffb13c", d=(0, 0, 1), around=8, h=h, shade=0, wobble=lambda a, i: 1 + 0.2 * math.cos(3 * a))
    for s in (-1, 1):
        turned([(0.04, 0.095, GOLD), (0.034, 0.115, GOLD_LIGHT), (0.026, 0.115, "#bfe6fa"), (0, 0.117, "#dff5ff")], GOLD, (0, 0, 0.02), (s, 0, 0), 9, h)
    return h


def rainbow_arch(h, big, thin, deep, at=(0, 0, 0), n=12, foot=0.0, colors=STRIPES):
    """A rainbow standing across x."""
    w = (big - thin) / len(colors)
    for k, c in enumerate(colors):
        r1, r0 = big - w * k, big - w * (k + 1)
        line = [(math.cos(math.pi * i / n), math.sin(math.pi * i / n)) for i in range(n + 1)]
        for s in (-1, 1):
            v = [(at[0] + r * x, at[1] + r * y, at[2] + s * (deep / 2 - (0.012 if (k == 0 and r == r1) or (k == len(colors) - 1 and r == r0) else 0))) for x, y in line for r in (r1, r0)]
            put(h, v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], [lin(c)] * len(v), normals=[(0, 0, s)] * len(v), shade=0.2)
        if k in (0, len(colors) - 1):
            r, s = (r1, 1) if k == 0 else (r0, -1)
            v = [(at[0] + r * x, at[1] + r * y, at[2] + z) for x, y in line for z in (-deep / 2 + 0.012, deep / 2 - 0.012)]
            put(h, v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], [mix(c, "#ffffff", 0.12 if k == 0 else 0)] * len(v), normals=[(s * x, s * y, 0) for x, y in line for _ in (0, 1)], shade=0.3)


def rainbow():
    """The golden rainbow cannon with its rocket."""
    body = cart(0.50, 0.90, 0.26, 0.18, GOLD, GOLD_LIGHT, GOLD_DARK, GOLD, GOLD_LIGHT, 0, 0.12)
    for s in (-1, 1):  # rainbow stripes along the cart
        for k in range(10):
            u0, u1 = -0.42 + 0.084 * k, -0.42 + 0.084 * (k + 1)
            put(body, [(s * 0.254, 0.165, u) for u in (u0 - 0.02, u1 - 0.02)] + [(s * 0.254, 0.24, u) for u in (u1 + 0.02, u0 + 0.02)], [(0, 1, 2, 3)], [lin(STRIPES[k % 6])] * 4, normals=[(s, 0, 0)] * 4, shade=0.2)
        shield = [(-0.30, 0), (0.30, 0)] + [(0.30 * math.cos(math.pi * i / 8), 0.14 + 0.30 * math.sin(math.pi * i / 8)) for i in range(9)]
        prism(shield, -0.03, 0.03, GOLD, 0.02, GOLD_DARK, body, (s * 0.265, 0.25, 0.10), s * math.pi / 2, back=True, middle=(0, 0.2))
        for i in range(7):
            q = math.pi * i / 6
            orb(0.018, GOLD_LIGHT, (s * 0.298, 0.25 + 0.14 + 0.25 * math.sin(q), 0.10 + 0.25 * math.cos(q)), 5, 3, body, GOLD_DARK)
        turned([(0.11, 0, GOLD_DARK), (0.11, 0.02, GOLD), (0.07, 0.035, GOLD_LIGHT), (0.07, 0.035, GOLD_DARK), (0.05, 0.07, GOLD), (0, 0.08, GOLD_LIGHT)], GOLD, (s * 0.295, 0.42, 0.10), (s, 0, 0), 12, body)
    a = Heap()
    pr = [(0, -0.46, GOLD_DARK), (0.13, -0.44, GOLD_DARK), (0.215, -0.34, GOLD), (0.235, -0.20, GOLD), (0.235, 0.04, GOLD), (0.235, 0.04, GOLD_DARK), (0.255, 0.05, GOLD), (0.255, 0.10, GOLD_LIGHT), (0.235, 0.11, GOLD_DARK), (0.19, 0.12, GOLD), (0.18, 0.40, GOLD), (0.18, 0.40, STRIPES[0]), (0.182, 0.425, STRIPES[0]), (0.182, 0.425, STRIPES[1]), (0.182, 0.45, STRIPES[1]), (0.182, 0.45, STRIPES[2]),
          (0.182, 0.475, STRIPES[2]), (0.182, 0.475, STRIPES[3]), (0.182, 0.50, STRIPES[3]), (0.182, 0.50, STRIPES[4]), (0.182, 0.525, STRIPES[4]), (0.182, 0.525, GOLD), (0.19, 0.55, GOLD), (0.235, 0.57, GOLD), (0.25, 0.62, GOLD_LIGHT), (0.235, 0.67, GOLD_LIGHT), (0.18, 0.67, GOLD), (0.155, 0.63, GOLD_DARK), (0.145, 0.45, "#6b4208"), (0, 0.40, "#4a2c06")]
    turned(pr, GOLD, d=(0, 0, -1), around=16, h=a)
    for k in range(8):
        q = TAU * k / 8
        orb(0.018, GOLD_LIGHT, (0.257 * math.cos(q), 0.257 * math.sin(q), -0.075), 5, 3, a, GOLD_DARK)
    rainbow_arch(a, 0.33, 0.17, 0.13, (0, 0.17, 0.05), 12)
    for s in (-1, 1):
        turned([(0.12, 0.0, GOLD_DARK), (0.12, 0.05, GOLD), (0.09, 0.07, GOLD_LIGHT), (0, 0.07, GOLD_LIGHT)], GOLD, (s * 0.25, 0.13, 0.05), around=10, h=a, )
        rope([(s * 0.30, 0.15, 0.13), (s * 0.40, 0.32, 0.16), (s * 0.43, 0.42, 0.16)], 0.014, GOLD, 4, a)
        prism(star_shape(0.085), -0.025, 0.025, "#ffd84a", 0.015, GOLD, a, (s * 0.44, 0.50, 0.16), roll=-s * 0.2, back=True)
    rbox((0.05, 0.12, 0.07), (0, 0.53, 0.05), "#e6c890", 0.015, h=a)
    # crank with a golden ball
    rope([(0.30, 0.0, 0.0), (0.36, 0.0, 0.0), (0.38, 0.16, 0.12)], 0.026, GOLD, 6, a)
    orb(0.075, "#ffd24a", (0.385, 0.21, 0.155), 10, 7, a, GOLD_DARK)
    shot = rocket(Heap())
    save("rainbow", [("Body", body, (0, 0, 0), None), ("Aim", a, (0, 0.55, 0.10), None), ("Shot", shot, (0, 0.68, 0.02), "Aim"), ("Muzzle", None, (0, 0.68, -0.36), "Aim")])


# --- the same for the belts: one node, few triangles ---

def mini_cart(wide=0.5, long=0.8, y=0.27, r=0.19, color=OAK, rim=OAK, face=OAK_LIGHT):
    h = Heap()
    v = [(x * wide / 2, yy, z * long / 2) for yy in (y - 0.12, y) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    solid(h, v, [(0, 1, 2, 3), (4, 5, 6, 7)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(0, 1, 2)], [lin(color), mix(color, "#ffffff", 0.2)] + [lin(color)] * 5, flat=True)
    for z in (-long * 0.36, long * 0.36):
        for s in (-1, 1):
            post((s * (wide / 2 - 0.02), r, z), (s * (wide / 2 + 0.12), r, z), r, rim, 6, face, h=h)
    return h


def mini(name, h, turn):
    """Turned to the player and made as big as half a tile."""
    one = Heap().set(h, (0, 0, 0), turn)
    p = np.concatenate([v[t].reshape(-1, 3) for v, t, *_ in one.parts[SKIN]])
    lo, hi = p.min(0), p.max(0)
    k = min(0.52 / (hi[2] - lo[2]), 0.60 / max(hi[0] - lo[0], hi[1] - lo[1]))
    m = (lo + hi) / 2 * k
    w = min(1.2, max(1.0, 0.50 / (max(hi[0] - lo[0], hi[1] - lo[1]) * k)))  # the slim ones are a little wider
    save("mini_" + name, [("Body", Heap().set(one, (-m[0] * w, -lo[2] * k, m[1] * w), 0, (k * w, k * w, k)), (0, 0, 0), None)])


RIGHT, LEFT = math.pi + 0.75, math.pi - 0.75


def mini_blower():
    h = mini_cart(color=TEAL_DARK)
    y = 0.60
    turned([(0, -0.46, TEAL_DARK), (0.30, -0.32), (0.36, -0.04), (0.30, 0.22), (0.24, 0.30, GOLD), (0.24, 0.40, GOLD_LIGHT), (0.19, 0.42), (0.32, 0.82, TEAL_LIGHT), (0.20, 0.84, TEAL_LIGHT), (0, 0.66, "#0f3338")], TEAL, (0, y, 0), (0, 0, -1), 8, h)
    turned([(0.20, 0.28, GOLD), (0.18, 0.40), (0.40, 0.70), (0.46, 0.72, GOLD), (0.43, 0.82, GOLD_LIGHT), (0.3, 0.78, GOLD)], TEAL, (0, y, 0.06), around=8, h=h)
    for x, yy, z in ((0.19, 0.80, 0.06), (-0.19, 0.80, 0.06), (0, 0.80, 0.26), (0, 0.80, -0.14), (0, 0.98, 0.06)):
        orb(0.19, "#ffffff", (x, y + yy, z), 6, 3, h, "#c4d8ee", shade=0.2)
    mini("blower", h, RIGHT)


def mini_fisher():
    h = mini_cart()
    y = 0.80
    big = turned([(0, -0.52), (0.28, -0.26), (0.40, 0.08), (0.34, 0.36), (0.42, 0.44, "#ffb163"), (0.28, 0.48, "#f07c28"), (0.0, 0.10, "#5a1424")], "#f5872c", d=(0, 0, -1), around=9)
    big.paint(lambda p, n, c: np.where((p[:, 1] < 0.34)[:, None], c + (lin("#ffe3b8") - c) * (1 - smooth(-0.32, -0.08, p[:, 2]))[:, None], c))
    h.set(big, (0, y, 0))
    prism([(-0.02, 0.0), (0.28, 0.32), (0.22, 0.0), (0.28, -0.32)], -0.04, 0.04, "#ff9b3e", 0.02, "#d95f1e", h, (0, y, 0.42), -math.pi / 2, middle=(0.12, 0), back=True)
    prism([(-0.18, 0), (0.05, 0.24), (0.22, 0.12), (0.2, 0)], -0.04, 0.04, "#ff9b3e", 0.02, "#d95f1e", h, (0, y + 0.32, 0.06), -math.pi / 2, back=True)
    for s in (-1, 1):
        orb(0.13, "#fffdf6", (s * 0.30, y + 0.17, -0.18), 6, 3, h)
        orb(0.075, "#2a2020", (s * 0.385, y + 0.18, -0.23), 5, 2, h)
    turned([(0.10, 0.10, OAK_DARK), (0.20, 0.54, OAK_LIGHT), (0.15, 0.55, "#f0c78c"), (0.0, 0.4, OAK_DARK)], OAK, (0, y, 0), (0, 0, -1), 7, h)
    turned([(0.10, 0.45), (0.14, 0.62), (0.07, 0.78), (0, 0.80)], "#5fa9d6", (0, y, 0), (0, 0, -1), 6, h)
    rbox((0.16, 0.24, 0.2), (0, 0.36, 0), OAK_LIGHT, 0.02, h=h)
    mini("fisher", h, LEFT)


def mini_bubbler():
    h = mini_cart(color="#3f8fd4", rim=OAK)
    lilac = "#b98be4"
    turned([(0.27, 0.27, lilac), (0.22, 0.38, lilac), (0.38, 0.56), (0.38, 0.72), (0.31, 0.85), (0.40, 0.87, lilac), (0.38, 0.97, "#cfa8f2"), (0.29, 0.95, lilac), (0, 1.0, "#e8faff")], "#6fbdf0", around=9, h=h)
    for x, yy, z, r in ((0.12, 1.02, 0.08, 0.13), (-0.12, 1.02, 0.05, 0.11), (0.02, 1.2, -0.02, 0.09)):
        orb(r, "#ffffff", (x, yy, z), 5, 3, h, "#ffd6f4", shade=0.1)
    n = 9
    rope([(0.22 * math.sin(TAU * i / n), 1.40 - 0.28 * math.cos(TAU * i / n), -0.44) for i in range(n)], 0.055, "#7cc8f6", 4, h, True)
    post((0, 0.62, -0.44), (0, 1.14, -0.44), 0.05, "#6fbdf0", 5, h=h)
    orb(0.11, lilac, (0, 0.62, -0.44), 6, 3, h)
    for k in range(3):
        q = TAU * k / 3
        m = rot(0, 0, q)
        put(h, [m @ p + (0, 1.05, 0.50) for p in A([(-0.03, 0, 0), (-0.09, 0.26, 0.02), (0.09, 0.26, -0.02), (0.03, 0, 0)])], [(0, 1, 2, 3)], [lin("#c3cedd")] * 4, normals=[(0, 0, 1)] * 4, shade=0)
    post((0, 1.05, 0.28), (0, 1.05, 0.53), 0.06, lilac, 5, h=h)
    mini("bubbler", h, LEFT)


def mini_catapult():
    h = mini_cart(0.46, 0.95, 0.30, 0.20)
    for s in (-1, 1):
        prism([(-0.20, 0), (0.20, 0), (0.06, 0.38), (-0.06, 0.38)], -0.045, 0.045, OAK_LIGHT, 0.02, OAK, h, (s * 0.17, 0.29, -0.16), s * math.pi / 2)
    rbox((0.13, 0.95, 0.11), (0, 0.80, 0.02), OAK_LIGHT, 0.02, tilt=0.55, h=h)
    c = A((0, 1.22, 0.30))
    up = A((0, 0.94, -0.34))
    turned([(0, -0.20, OAK_DARK), (0.24, -0.08, OAK), (0.33, 0.10, OAK_LIGHT), (0.26, 0.10, OAK_LIGHT)], OAK, c, up, 9, h)
    turned([(0.22, 0.04, "#dca055"), (0.31, 0.16, "#f7d08c"), (0.26, 0.20, "#fff6e8"), (0.18, 0.32, "#fffdf6"), (0, 0.38, "#fffdf6")], "#fff6e8", c, up, 9, h)
    orb(0.09, "#e0243c", c + up * 0.43, 6, 3, h, "#8f1026")
    coil((0, 0.30, 0.38), (0, 0.98, 0.24), 0.09, 0.028, 3, GOLD, 3, 6, h)
    mini("catapult", h, LEFT)


def mini_tickler():
    h = Heap()
    for k in range(3):
        q = TAU * k / 3 + 0.5
        orb(0.09, "#3d434f", (0.32 * math.sin(q), 0.08, 0.32 * math.cos(q)), 5, 2, h)
    turned([(0.38, 0.14, OAK_DARK), (0.44, 0.20), (0.40, 0.28, OAK_LIGHT), (0.12, 0.29, IRON), (0.10, 0.48, IRON), (0.38, 0.49, OAK_DARK), (0.42, 0.55), (0.38, 0.63, OAK_LIGHT), (0, 0.64, OAK_LIGHT)], OAK, around=9, h=h)
    looks = ("#e23c3c", "#3f8fdc", "#ee5fae", "#ffbe30", "#3f8fdc")
    for k, c in enumerate(looks):
        a = (k - 2) * 0.48
        r = 0.26 if k != 2 else 0.05
        x = 0.30 * math.sin(a * 1.4)
        d = A((math.sin(a), math.cos(a), 0.0))
        foot = A((x, 0.62, 0.12 * math.cos(a * 2) - 0.05 * (k % 2)))
        post(foot, foot + d * 0.32, 0.045, IRON, 4, h=h)
        s = A((d[1], -d[0], 0))
        b = foot + d * 0.26
        v = [b, b + d * 0.16 - s * 0.12, b + d * 0.40 - s * 0.14, b + d * 0.62, b + d * 0.40 + s * 0.14, b + d * 0.16 + s * 0.12, b + d * 0.3 + (0, 0, 0.03)]
        put(h, v, [(6, i, (i + 1) % 6) for i in range(6)], [lin(c)] * 6 + [mix(c, "#ffffff", 0.45)], normals=[(0, 0.2, 1)] * 7, shade=0)
    gear = [(0.15 * math.cos(TAU * i / 8), 0.15 * math.sin(TAU * i / 8)) for i in range(8)]
    prism(gear, -0.03, 0.03, IRON, 0.01, IRON_DARK, h, (0.34, 0.68, 0.24))
    rbox((0.05, 0.28, 0.04), (0.42, 0.80, 0.30), IRON_LIGHT, 0.01, roll=-0.6, h=h)
    orb(0.07, OAK_LIGHT, (0.50, 0.92, 0.34), 5, 3, h)
    mini("tickler", h, 0.0)


def mini_trumpet():
    h = mini_cart()
    y = 0.80
    red = "#e64344"
    for s in (-1, 1):
        prism([(-0.22, 0), (0.22, 0), (0.07, 0.52), (-0.07, 0.52)], -0.04, 0.04, red, 0.02, "#b52a36", h, (s * 0.17, 0.26, 0.06), s * math.pi / 2)
        for u, v in ((-0.07, 0.12), (0.05, 0.27)):
            flat_dot(h, (s * 0.218, 0.26 + v, 0.06 + u), (s, 0, 0), 0.05, YELLOW, 5)
    turned([(0, -0.30, red), (0.17, -0.28, red), (0.17, 0.02, red), (0.17, 0.02, YELLOW), (0.22, 0.24, YELLOW), (0.44, 0.48, GOLD), (0.47, 0.54, GOLD_LIGHT), (0.38, 0.54, "#eda52a"), (0.17, 0.24, "#a5650f"), (0, 0.2, "#6d3f0a")], red, (0, y, 0), (0, 0, -1), 10, h)
    orb(0.21, "#ffd24a", (0, y, 0.48), 8, 5, h, "#c98a14")
    for k, c in enumerate((RED, YELLOW, BLUE)):
        orb(0.065, c, (0, y + 0.24, -0.02 + 0.12 * k), 4, 3, h)
    for k in range(6):
        q = TAU * k / 6
        flat_dot(h, (0.24 * math.cos(q), y + 0.24 * math.sin(q), -0.50 - 0.05 * (k % 2)), (0, 0, -1), 0.06, CONFETTI[k], 4)
    mini("trumpet", h, LEFT)


def mini_glove():
    pink, blue = "#e85a82", "#4aa3d8"
    h = mini_cart(0.52, 0.62, 0.20, 0.17)
    a = Heap()
    w = 0.60
    rbox((w, w, w), (0, 0, 0), pink, 0.03, h=a)
    q = w / 2
    for turn, tilt in ((0, 0), (math.pi / 2, 0), (-math.pi / 2, 0)):
        r = rot(turn, tilt)
        n = r @ (0, 0, 1.0)
        put(a, [r @ A((x, y, q + 0.006)) for x, y in ((-0.07, -q), (0.07, -q), (0.07, q), (-0.07, q))], [(0, 1, 2, 3)], [lin(GOLD)] * 4, normals=[n] * 4, shade=0.2)
        for i, (x, y) in enumerate(((-0.18, 0.14), (0.18, 0.02), (-0.17, -0.17), (0.18, -0.21))):
            flat_dot(a, r @ A((x, y, q + 0.006)), n, 0.06, (YELLOW, "#58b86a", "#4fb6e6")[(i + (turn > 0)) % 3], 5)
    put(a, [(x, q + 0.004, z) for x, z in ((-0.24, -0.24), (0.24, -0.24), (0.24, 0.24), (-0.24, 0.24))], [(0, 1, 2, 3)], [lin("#8f5c2a")] * 4, up=True, shade=0)
    rbox((w + 0.04, w, 0.07), (0.0, q + 0.24, -q - 0.10), pink, 0.02, tilt=-0.35, h=a)
    put(a, [rot(0, -0.35) @ A((x, y, 0.04)) + (0, q + 0.24, -q - 0.10) for x, y in ((-0.2, -0.2), (0.2, -0.2), (0.2, 0.2), (-0.2, 0.2))], [(0, 1, 2, 3)], [lin("#ffd98a")] * 4, normals=[(0, 0.3, 1)] * 4, shade=0.2)
    coil((0, q, 0), (0, q + 0.26, 0.05), 0.11, 0.03, 2, IRON, 3, 6, a, ends=False)
    turned([(0.14, 0.0, "#a91f2a"), (0.15, 0.14), (0.24, 0.24), (0.30, 0.42), (0.24, 0.60), (0, 0.68, "#ff7a66")], "#e53a35", (0, q + 0.22, 0.04), (-0.25, 1, 0.3), 8, a)
    orb(0.13, "#f04a42", (0.20, q + 0.58, 0.20), 6, 3, a)
    h.set(a, (0, 0.20 + q, 0))
    mini("glove", h, 0.55)


def mini_rainbow():
    h = mini_cart(0.46, 0.85, 0.28, 0.20, GOLD, GOLD, GOLD_LIGHT)
    y = 0.62
    turned([(0, -0.46, GOLD_DARK), (0.24, -0.34), (0.27, 0.02), (0.20, 0.14), (0.20, 0.40, STRIPES[0]), (0.20, 0.47, STRIPES[3]), (0.20, 0.54, STRIPES[4]), (0.27, 0.58), (0.27, 0.70, GOLD_LIGHT), (0.17, 0.70), (0, 0.45, "#4a2c06")], GOLD, (0, y, 0), (0, 0, -1), 9, h)
    n = 5
    for k in range(4):  # an arch of four colours along the barrel
        r1, r0 = 0.40 - 0.055 * k, 0.40 - 0.055 * (k + 1)
        line = [(math.cos(math.pi * i / n), math.sin(math.pi * i / n)) for i in range(n + 1)]
        for s in (-1, 1):
            v = [(s * 0.06, y + 0.16 + r * yy, 0.0 + r * x) for x, yy in line for r in (r1, r0)]
            put(h, v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], [lin((STRIPES[0], STRIPES[2], STRIPES[3], STRIPES[4])[k])] * len(v), normals=[(s, 0, 0)] * len(v), shade=0.1)
        if k == 0:
            v = [(x_, y + 0.16 + r1 * yy, r1 * x) for x, yy in line for x_ in (-0.06, 0.06)]
            put(h, v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], [lin(STRIPES[0])] * len(v), normals=[(0, yy, x) for x, yy in line for _ in (0, 1)], shade=0.1)
    turned([(0.09, -0.28, "#ffb13c"), (0.09, -0.16, "#3f7fc8"), (0.13, 0.08, "#3f7fc8"), (0.13, 0.08, RED), (0, 0.36, "#ff8a70")], RED, (0, y + 0.70, 0), (0, 0, -1), 7, h)
    for s in (-1, 1):
        put(h, [(s * 0.10, y + 0.70, -0.02), (s * 0.27, y + 0.66, 0.24), (s * 0.08, y + 0.70, 0.18)], [(0, 1, 2)], [lin(RED)] * 3, normals=[(0, 1, 0)] * 3, shade=0)
    put(h, [(0, y + 0.80, -0.02), (0, y + 0.96, 0.24), (0, y + 0.78, 0.18)], [(0, 1, 2)], [lin(RED)] * 3, normals=[(1, 0.2, 0)] * 3, shade=0)
    mini("rainbow", h, LEFT)


ALL = {"blower": blower, "fisher": fisher, "bubbler": bubbler, "catapult": catapult, "tickler": tickler, "trumpet": trumpet, "glove": glove, "rainbow": rainbow}
ALL.update({k.__name__: k for k in (mini_blower, mini_fisher, mini_bubbler, mini_catapult, mini_tickler, mini_trumpet, mini_glove, mini_rainbow)})

if __name__ == "__main__":
    run(ALL)
