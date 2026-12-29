"""The karts of the champions of the second map (docs/references/kart_champions_2.jpg): cake on biscuits, shell with coral and a pipe that bubbles, pumpkin with a lantern.
How they are made: kart_cars.py. tools/blender/build.sh "kart_cars_4.py [id ...]"
The pumpkin has one more node: Glow (its face and the lantern, the game gives them a paint that needs no light); SwayLantern hangs from its twig."""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kart_cars import *  # noqa: E402,F401,F403
from kart_cars import both, body_shade, one_surface, smooth, tree  # noqa: E402,F401

THREE = {}


def kart(make):
    THREE[make.__name__] = make
    return make


def drum(at, rx, ry, rows, color, around=30, wave=None, full=2.0):
    """A thing turned round z, any oval: rows = (k of the size, height)."""
    n = len(rows) - 1

    def point(u, v):
        a, j = TAU * u, round(v * n)
        k, z = rows[j]
        c, s = math.cos(a), math.sin(a)
        dk, dz = wave(a, j) if wave else (0.0, 0.0)
        return at[0] + rx * (k + dk) * math.copysign(abs(c) ** (2 / full), c), at[1] + ry * (k + dk) * math.copysign(abs(s) ** (2 / full), s), at[2] + z + dz
    o = sheet("drum", point, around, n, look(color), closed=True, caps=True)
    for f in o.data.polygons:
        f.use_smooth = True
    o.data.use_auto_smooth, o.data.auto_smooth_angle = True, math.radians(50)
    return o


# --- cake ---

SPONGE, CRUST, ICING, ICING_DEEP, JAM, CREAM_, BISCUIT, BISCUIT_DARK, CHIP = "#ffdc92", "#eebb66", "#ffc3da", "#f294b8", "#f0588c", "#fff4e0", "#d09048", "#9c5f28", "#5a3018"


def baked(p, n, c):
    s = math.sin(p.x * 31 + 3 * math.sin(p.z * 17)) * math.sin(p.y * 29 + 2 * math.sin(p.z * 23))
    return mix(mix(c, CRUST, 0.55 * max(0.0, s)), "#c98a3c", 0.4 * max(0.0, -n.z))


def iced(p, n, c):
    return mix(mix(c, "#fff0f6", 0.7 * max(0.0, n.z) ** 2), ICING_DEEP, 0.55 * max(0.0, -n.z) + 0.10 * max(0.0, 0.4 - n.z))


def icing_on(at, rx, ry, top, seed, full=2.0, drip=0.17):
    """A thick coat that runs down at its edge."""
    n = 8

    def wave(a, j):
        d = 0.55 + 0.45 * math.sin(a * n + seed + 0.8 * math.sin(a * 3))
        return 0.0, -drip * d ** 1.6 * (j <= 2)
    rows = [(0.985, -0.03), (1.045, -0.045), (1.065, 0.0), (1.055, 0.045), (1.0, 0.078), (0.90, 0.090), (0.02, 0.092)]
    return dye(drum((at[0], at[1], top), rx, ry, rows, ICING, 48, wave, full), iced)


def dollop(at, r, color=CREAM_):
    return dye(drum(at, r, r, [(0.80, 0.0), (1.0, r * 0.35), (0.80, r * 0.80), (0.86, r * 0.95), (0.55, r * 1.35), (0.58, r * 1.45), (0.03, r * 2.1)], color, 9, lambda a, j: (0.06 * math.sin(a * 5 + j), 0.0)), lambda p, n, c: mix(c, "#d9a37a", 0.4 * max(0.0, -n.z)))


def berry(at, r):
    return dye(ball(at, (r, r, r * 1.05), "#ec3a62", around=10, rings=7), lambda p, n, c: mix(mix(c, "#ff9db4", 0.8 * max(0.0, n.z * 0.7 - n.y * 0.5) ** 4), "#a01840", 0.5 * max(0.0, -n.z)))


def birthday_candle(at, high, r):
    """White and red, its flame is painted."""
    x, y, z = at
    n = 10
    pole = dye(drum(at, r, r, [(1.0, 0.0)] + [(1.0, high * k / n) for k in range(1, n + 1)] + [(0.6, high + r * 0.4)], "#ffffff", 12), lambda p, nn, c: mix(c, "#f04a5c", math.sin(math.atan2(p.y - y, p.x - x) + (p.z - z) / r * 1.5) > 0.15))
    fire = dye(drum((x, y, z + high + r * 0.5), r * 0.75, r * 0.75, [(0.10, 0.0), (0.75, r * 0.55), (1.0, r * 1.3), (0.62, r * 2.4), (0.03, r * 3.8)], "#ffb21f", 9), lambda p, nn, c: mix("#fff2a0", "#ff8a1c", smooth(0.0, r * 3.6, p.z - z - high)))
    return [pole, fire, stick((x, y, z + high), (x, y, z + high + r * 0.9), r * 0.13, "#4a3a34", around=4)]


def biscuit_wheel(r, wide):
    """Two biscuits with cream between them."""
    w = wide / 2
    rnd = random.Random(3)
    jag = [rnd.uniform(0.975, 1.015) for _ in range(24)]
    prof = [(-w * 0.98, r * 0.55, BISCUIT), (-w, r * 0.86, BISCUIT), (-w * 0.80, r * 0.985, BISCUIT), (-w * 0.42, r * 0.985, BISCUIT), (-w * 0.36, r * 0.93, CREAM_), (-w * 0.30, r * 0.965, CREAM_), (w * 0.30, r * 0.965, CREAM_), (w * 0.36, r * 0.93, BISCUIT),
            (w * 0.42, r * 0.985, BISCUIT), (w * 0.80, r * 0.985, BISCUIT), (w, r * 0.86, BISCUIT), (w * 1.04, r * 0.55, BISCUIT), (w * 1.06, r * 0.12, BISCUIT)]
    o = dye(spun(prof, 24, sharp=50, wave=lambda k: jag[k]), lambda p, n, c: mix(mix(c, BISCUIT_DARK, 0.30 * max(0.0, math.sin(p.y * 47 + 2 * math.sin(p.z * 31)) * math.sin(p.z * 43)) + 0.30 * smooth(r * 0.82, r, math.hypot(p.y, p.z)) * (abs(p.x) > w * 0.4)), "#f2c07a", 0.25 * max(0.0, n.x)))
    parts = [o]
    for k, (q, a, big) in enumerate(((0.02, 0.0, 0.066), (0.42, 0.5, 0.062), (0.45, 1.9, 0.055), (0.40, 3.1, 0.066), (0.46, 4.3, 0.058), (0.42, 5.4, 0.050), (0.74, 1.15, 0.052), (0.74, 2.5, 0.046), (0.75, 3.7, 0.052), (0.73, 4.9, 0.046), (0.75, 6.1, 0.050))):
        parts.append(dye(ball((w * (1.05 if q < 0.6 else 1.01), r * q * math.cos(a), r * q * math.sin(a)), (0.022, big * r / 0.40, big * 0.85 * r / 0.40), CHIP, around=7, rings=5), lambda p, n, c: mix(c, "#9a5c34", 0.5 * max(0.0, n.z))))
    return parts


@kart
def cake():
    keys = [(-0.86, 0.60, 0.20, 0.52), (-0.6, 0.68, 0.17, 0.62), (0.0, 0.72, 0.16, 0.64), (0.6, 0.72, 0.17, 0.66), (1.0, 0.66, 0.19, 0.66), (1.24, 0.56, 0.24, 0.60)]
    inside = "#8a5230"
    o = hull(keys, SPONGE, around=26, full=4.5)
    on = tree(o)
    cut(o, 0.30, inside)
    dark = np.array(shapes.linear(inside))
    parts = [dye(o, lambda p, n, c: c if np.abs(np.array(c) - dark).max() < 1e-4 else mix(baked(p, n, c), JAM, 0.9 * (abs(p.z - 0.40) < 0.028)))]
    # icing on the long sides, with the hole left free: ropes that run down
    for s in (-1, 1):
        for y, long in ((-0.42, 0.10), (-0.20, 0.17), (0.02, 0.11), (0.24, 0.19), (0.46, 0.12), (0.68, 0.18), (0.90, 0.11)):
            hit = on.ray_cast(Vector((s * 3, y, 0.55)), Vector((-s, 0, 0)))[0]
            parts.append(dye(ball((hit.x, y, 0.58 - long * 0.5), (0.035, 0.105, 0.05 + long * 0.62), ICING, around=9, rings=6), iced))
    parts.append(dye(lip(on, 0.075, ICING, count=28), iced))
    parts += [dye(rope([(s * 0.655, y, 0.625 + 0.012 * math.sin(y * 9)) for y in np.linspace(-0.55, 1.10, 9)], 0.085, ICING, around=8, steps=2), iced) for s in (-1, 1)]
    # the round cake in front
    at, rx, ry = (0, -0.98, 0.17), 0.60, 0.50
    parts.append(dye(drum(at, rx, ry, [(0.92, 0.0), (0.985, 0.03), (1.0, 0.10), (1.0, 0.22), (0.975, 0.235), (1.03, 0.255), (1.03, 0.295), (0.975, 0.315), (1.0, 0.33), (1.0, 0.48), (0.97, 0.52)], SPONGE, 34, lambda a, j: (0.012 * math.sin(a * 7) * (4 < j < 8), 0.0)), lambda p, n, c: mix(c, JAM, 0.95) if 0.408 < p.z < 0.482 else baked(p, n, c)))
    parts.append(icing_on(at, rx, ry, 0.70, 0.4))
    n = 11
    for k in range(n):
        a = TAU * (k + 0.5) / n
        q = (at[0] + rx * 0.84 * math.cos(a), at[1] + ry * 0.84 * math.sin(a), 0.785)
        if q[1] > -0.70 and abs(q[0]) < 0.35:
            continue
        parts.append(dollop(q, 0.066) if k % 2 else berry((q[0], q[1], q[2] + 0.045), 0.062))
    parts += birthday_candle((-0.26, -1.06, 0.78), 0.20, 0.034)
    # a big biscuit in front of the wheel
    lid = place(turned([(0.150, 0.0), (0.172, 0.018), (0.165, 0.045), (0.0, 0.052)], (0, 0, 0), BISCUIT, around=16), (0.10, -0.84, 0.80), (0.42, 0, 0))
    parts.append(dye(lid, lambda p, n, c: mix(c, BISCUIT_DARK, 0.35 * max(0.0, math.sin(p.x * 41) * math.sin(p.y * 37)))))
    parts += [place(ball((x, y, 0.050), (0.021, 0.021, 0.012), CHIP, around=6, rings=4), (0.10, -0.84, 0.80), (0.42, 0, 0)) for x, y in ((0, 0), (0.08, 0.05), (-0.07, 0.07), (-0.09, -0.04), (0.03, -0.09), (0.10, -0.05), (-0.01, 0.11))]
    # the piece behind: two layers, higher than the seat
    at, rx, ry = (0, 1.10, 0.52), 0.60, 0.29
    parts.append(dye(drum(at, rx, ry, [(0.97, 0.0), (1.0, 0.04), (1.0, 0.20), (0.97, 0.215), (1.035, 0.235), (1.035, 0.280), (0.97, 0.30), (1.0, 0.315), (1.0, 0.46), (0.97, 0.50)], SPONGE, 34, None, 3.4), lambda p, n, c: mix(c, JAM, 0.95) if 0.738 < p.z < 0.816 else baked(p, n, c)))
    parts.append(icing_on(at, rx, ry, 1.02, 2.1, 3.4))
    for x, y, kind in ((-0.46, 0.98, 0), (-0.46, 1.22, 1), (-0.23, 1.26, 0), (0.0, 1.27, 1), (0.23, 1.26, 0), (0.46, 1.22, 1), (0.46, 0.98, 0)):
        parts.append(dollop((x, y, 1.105), 0.066) if not kind else berry((x, y, 1.15), 0.062))
    parts += birthday_candle((0.24, 1.08, 1.10), 0.27, 0.046) + birthday_candle((-0.24, 1.08, 1.10), 0.21, 0.040)
    # the bumper: a stick of sugar
    def sugar(p, n, c):
        return mix(c, "#ee3a4c", math.sin(p.x * 26 + math.atan2(p.z - 0.29, p.y + 1.53)) > 0)
    parts.append(dye(rope([(-0.66, -1.36, 0.30), (-0.52, -1.50, 0.29), (-0.2, -1.56, 0.29), (0.2, -1.56, 0.29), (0.52, -1.50, 0.29), (0.66, -1.36, 0.30)], 0.078, "#ffffff", around=10, steps=6), sugar))
    parts += backrest(0.74, 0.98, "#7a4628", 0.56, 0.30)
    steer((0, -0.42, 1.10), color="#a4672f", metal=BISCUIT_DARK, body=parts)
    return finish(parts, "soft", wheels=biscuit_wheel(0.41, 0.27), front=(0.80, -0.88, 0.38), back=(0.84, 0.90, 0.41), exhaust=((0.26, 1.42, 0.36), (-0.26, 1.42, 0.36)), axles=BISCUIT_DARK, springy=1.2)


# --- shell ---

PEARL, PEACH, ROSE, CORAL, CORAL_LIGHT, SEA_GREEN, TYRE = "#ffe3cb", "#ffbd98", "#ee8f98", "#f4683f", "#ff9a6a", "#3fa8a6", "#dcbfa8"


def branch(points, r, color=CORAL, knob=1.25):
    r = list(np.linspace(r, r * 0.72, len(points)))
    shade = lambda p, n, c: mix(mix(c, CORAL_LIGHT, 0.6 * max(0.0, n.z) + 0.25 * max(0.0, math.sin(p.x * 53) * math.sin(p.z * 47 + p.y * 31))), "#a83a2a", 0.45 * max(0.0, -n.z))  # noqa: E731
    return [dye(rope(points, r, color, around=7, steps=3), shade), dye(ball(points[-1], r[-1] * knob, color, around=8, rings=6), shade)]


def shell_wheel(r, wide):
    w = wide / 2
    parts = wheel_plain("road", r, wide, tyre=TYRE, rim="#efd9c8", hub="#efd9c8", tread="#b99a84")[:1]
    parts += [dye(lugs(r - 0.02, wide * 0.96, 11, "#e8cdb8", 0.022, 0.24, 0.5))]
    # a scallop on the hub: ribs that open like a fan
    n = 9
    v, f, cs = [(w * 1.02, 0, -r * 0.46)], [], []
    for i in range(2 * n + 1):
        a = -1.25 + 2.5 * i / (2 * n)
        k = (1.0 if i % 2 else 0.93) * (1 - 0.10 * abs(a))
        for q, out in ((0.55, 0.055), (1.0, 0.020)):
            v.append((w * 1.0 + out + (0.022 if i % 2 else 0.0), r * 0.98 * k * q * math.sin(a), -r * 0.46 + r * 0.98 * k * q * math.cos(a)))
    for i in range(2 * n):
        f += [(0, 1 + 2 * i, 3 + 2 * i), (1 + 2 * i, 2 + 2 * i, 4 + 2 * i, 3 + 2 * i)]
    o = mesh_of("fan", v, f, look(PEARL))
    for p in o.data.polygons:
        if p.normal.x < 0:
            p.flip()
        p.use_smooth = False
    parts.append(dye(o, lambda p, nn, c: mix(c, ROSE, 0.75 * smooth(0.75, 1.0, math.hypot(p.y, p.z + r * 0.46) / (r * 0.9)) + 0.30 * (nn.y > 0.2))))
    parts.append(dye(ball((w * 1.02, 0, -r * 0.46), (0.03, 0.075, 0.045), PEARL, around=8, rings=5)))
    return parts


@kart
def shell():
    keys = [(-1.02, 0.36, 0.26, 0.60), (-0.8, 0.58, 0.21, 0.72), (-0.4, 0.70, 0.18, 0.80), (0.1, 0.75, 0.17, 0.80), (0.6, 0.73, 0.18, 0.86), (1.0, 0.60, 0.22, 0.98), (1.28, 0.40, 0.32, 1.00), (1.42, 0.16, 0.48, 0.92)]
    inside = "#8d5a4a"
    o = hull(keys, PEARL, around=28, full=2.4)
    on = tree(o)

    def ribs(p, n, c):
        k = 0.5 + 0.5 * math.sin(p.y * 24 + 1.2 * p.z * 6)
        return mix(mix(c, PEACH, 0.75 * k), ROSE, 0.55 * smooth(0.55, 1.0, k) + 0.5 * smooth(0.40, 0.18, p.z))
    cut(o, 0.30, inside)
    dark = np.array(shapes.linear(inside))
    parts = [dye(o, lambda p, n, c: c if np.abs(np.array(c) - dark).max() < 1e-4 else ribs(p, n, c)), dye(lip(on, 0.058, "#ffe2cc"), lambda p, n, c: mix(c, ROSE, 0.4 * max(0.0, -n.z)))]
    # below it a frame of old green metal
    parts.append(dye(rope([(s * x, y, 0.22) for s, x, y in ((1, 0.30, -1.20), (1, 0.62, -0.90), (1, 0.74, -0.2), (1, 0.74, 0.7), (1, 0.45, 1.25), (-1, 0.45, 1.25), (-1, 0.74, 0.7), (-1, 0.74, -0.2), (-1, 0.62, -0.90), (-1, 0.30, -1.20))], 0.055, SEA_GREEN, around=6, steps=2, closed=True)))
    # the snail's shell over the bonnet: every whorl is half as big as the next one, the point looks forwards
    turns, big_, wide_, deep_ = 3.3, 0.330, 0.255, 0.50
    n, m = 92, 14
    axis = np.array((-0.42, 0.74, 0.02))
    axis /= np.linalg.norm(axis)
    tip = np.array((0.17, -1.40, 0.66))
    e1 = np.cross(axis, (0, 0, 1.0))
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(e1, axis)

    def skin_(u, v):
        a = -TAU * turns * (1 - v) + 2.6
        q, t = 2.0 ** (-turns * (1 - v)), TAU * u
        out = e1 * math.cos(a) + e2 * math.sin(a)
        ridge = 1 + 0.045 * math.sin(a * 11)
        return tip + axis * deep_ * q + out * big_ * q + (out * math.cos(t) + axis * math.sin(t) * (1.95 if math.sin(t) > 0 else 1.15)) * wide_ * q * ridge
    snail = sheet("snail", skin_, m, n, look(PEARL), closed=True, caps=True)
    for q in snail.data.polygons:
        q.use_smooth = True

    def banded(p, nn, c):
        d = np.array(p) - tip
        d = d - axis * float(d @ axis)
        a = math.atan2(float(d @ e2), float(d @ e1))
        far = max(1e-4, float(np.linalg.norm(d)))
        crest = float(np.array(nn) @ (d / far * 0.75 - axis * 0.65))
        c = mix(c, "#ff9f84", 0.80 * (0.5 + 0.5 * math.sin(a * 11)))
        c = mix(c, "#d4606c", 0.95 * smooth(0.80, 0.25, crest))
        return mix(c, "#fffaf2", 0.45 * smooth(0.85, 1.0, crest))
    parts.append(dye(snail, banded))
    # coral as a bumper, a piece on every side
    parts += branch([(0, -1.52, 0.30), (0.26, -1.52, 0.29), (0.50, -1.45, 0.30), (0.70, -1.30, 0.33)], 0.066) + branch([(0, -1.52, 0.30), (-0.26, -1.52, 0.29), (-0.50, -1.45, 0.30), (-0.70, -1.30, 0.33)], 0.066)
    parts += branch([(0.42, -1.48, 0.30), (0.47, -1.55, 0.44), (0.44, -1.56, 0.58)], 0.050) + branch([(0.46, -1.54, 0.42), (0.57, -1.55, 0.52)], 0.040) + branch([(-0.46, -1.47, 0.30), (-0.53, -1.54, 0.46), (-0.50, -1.55, 0.66)], 0.052) + branch([(-0.51, -1.53, 0.46), (-0.63, -1.52, 0.56), (-0.64, -1.52, 0.64)], 0.040)
    for s in (-1, 1):
        parts += branch([(s * 0.52, 1.16, 0.72), (s * 0.66, 1.24, 0.92), (s * 0.68, 1.26, 1.14)], 0.050) + branch([(s * 0.64, 1.23, 0.90), (s * 0.80, 1.22, 1.00)], 0.040) + branch([(s * 0.67, 1.25, 1.02), (s * 0.57, 1.27, 1.16)], 0.034)
    # the back of the seat: a big scallop
    v, f = [(0, 0.90, 0.72)], []
    nn_ = 9
    for i in range(2 * nn_ + 1):
        a = -1.30 + 2.6 * i / (2 * nn_)
        for q, y in ((0.35, 0.94), (0.72, 1.02), (1.0, 1.16)):
            r = 0.62 * q * (1.0 if i % 2 else 0.955) * (1 - 0.06 * abs(a))
            v.append((r * math.sin(a) * 0.95, y - (0.030 if i % 2 else 0.0), 0.72 + r * math.cos(a)))
    for i in range(2 * nn_):
        b = 1 + 3 * i
        f += [(0, b, b + 3), (b, b + 1, b + 4, b + 3), (b + 1, b + 2, b + 5, b + 4)]
    count = len(v)
    f = [tuple(q) for q in f] + [tuple(count + k for k in reversed(q)) for q in f]
    v = v + [(x, y + 0.055, z) for x, y, z in v]
    edge = [3 + 3 * i for i in range(2 * nn_ + 1)]
    f += [(a, b, count + b, count + a) for a, b in zip([0] + edge, edge + [0])]
    fan = mesh_of("fan", v, shapes._outwards(v, [list(q) for q in f]), look(PEARL))
    for q in fan.data.polygons:
        q.use_smooth = False
    parts.append(dye(fan, lambda p, n, c: mix(mix(c, ROSE, 0.80 * smooth(0.30, 0.62, math.hypot(p.x, p.z - 0.72))), PEACH, 0.5 * (abs(math.sin(math.atan2(p.x, p.z - 0.72) * 11)) > 0.7))))
    # the pipe on its left, bubbles come out of it
    pipe = "#8fa0b2"
    steel = lambda p, n, c: mix(mix(c, "#dce8f4", 0.7 * max(0.0, n.z)), "#56657a", 0.5 * max(0.0, -n.z))  # noqa: E731
    parts.append(dye(rope([(0.60, 0.80, 0.70), (0.72, 0.90, 0.88), (0.74, 0.98, 1.08), (0.76, 1.10, 1.20), (0.78, 1.26, 1.24)], 0.070, pipe, around=9, steps=3), steel))
    parts.append(dye(rope([(0.781, 1.24, 1.237), (0.784, 1.30, 1.248)], 0.092, pipe, around=10, steps=1), steel))
    parts.append(dye(rope([(0.720, 0.90, 0.87), (0.728, 0.93, 0.93)], 0.086, pipe, around=9, steps=1), steel))
    foam = [((0.79, 1.36, 1.27), 0.060), ((0.84, 1.40, 1.35), 0.045), ((0.75, 1.42, 1.36), 0.036), ((0.80, 1.48, 1.44), 0.055)]
    parts += [dye(ball(at, r, "#d8f4ff", around=9, rings=7), lambda p, n, c: mix(c, "#ffffff", max(0.0, n.z) ** 2)) for at, r in foam]
    parts += backrest(0.74, 0.96, "#7a4a3a", 0.56, 0.26)
    steer((0, -0.42, 1.10), color="#9a6236", metal="#7a4a2c", body=parts)
    return finish(parts, "soft", wheels=shell_wheel(0.40, 0.29), front=(0.78, -0.88, 0.37), back=(0.82, 0.92, 0.40), exhaust=((0.28, 1.44, 0.42), (-0.28, 1.44, 0.42)), axles=SEA_GREEN, springy=1.1)


# --- pumpkin ---

ORANGE, ORANGE_DARK, ORANGE_LIGHT, VINE, VINE_LIGHT, TWIG, SHINE = "#f58a1c", "#b8520e", "#ffb347", "#5f8f34", "#93c04e", "#6d4a30", "#ffd84a"


def pumpkin_wheel(r, wide):
    return wheel_plain("tractor", r, wide, tyre="#4a4142", rim="#f0902a", hub="#c8661a", tread="#5a4f4e")


@kart
def pumpkin():
    keys = [(-1.0, 0.40, 0.24, 0.62), (-0.7, 0.62, 0.20, 0.74), (-0.2, 0.72, 0.18, 0.80), (0.3, 0.74, 0.18, 0.82), (0.8, 0.68, 0.20, 0.98), (1.15, 0.50, 0.28, 1.02), (1.38, 0.22, 0.42, 0.90)]
    inside = "#5a3526"
    o = hull(keys, ORANGE, around=32, steps=2, full=2.3)
    rib = lambda a: 1 - 0.085 * abs(math.cos(a)) ** 5  # noqa: E731
    for q in o.data.vertices:  # furrows run along it, too
        z0 = 0.56
        a = math.atan2(q.co.z - z0, q.co.x)
        k = rib(a * 5)
        q.co.x *= k
        q.co.z = z0 + (q.co.z - z0) * k
    o.data.update()
    on = tree(o)

    def peel(p, n, c):
        a = math.atan2(p.z - 0.56, p.x)
        return mix(mix(mix(c, ORANGE_LIGHT, 0.6 * max(0.0, n.z)), ORANGE_DARK, 0.75 * abs(math.cos(a * 5)) ** 7), ORANGE_DARK, 0.5 * smooth(0.40, 0.18, p.z))
    cut(o, 0.30, inside)
    dark = np.array(shapes.linear(inside))
    parts = [dye(o, lambda p, n, c: c if np.abs(np.array(c) - dark).max() < 1e-4 else peel(p, n, c))]
    wood = lambda p, n, c: mix(mix(c, "#a67a50", 0.5 * max(0.0, n.z)), "#3d2618", 0.4 * max(0.0, -n.z) + 0.2 * max(0.0, math.sin(p.x * 31 + p.y * 23 + p.z * 41)))  # noqa: E731
    parts.append(dye(lip(on, 0.052, TWIG), wood))
    # the big pumpkin in front
    middle, r, tall = np.array((0, -0.98, 0.66)), 0.60, 0.50

    def face_at(x, z, out):
        q = max(0.03, 1 - (x / r) ** 2 - ((z - middle[2]) / tall) ** 2)
        a = math.atan2(-math.sqrt(q), x / r)
        k = rib(a * 5 + math.pi / 2 * 0)
        return x, middle[1] - math.sqrt(q) * r * k * 0.93 - out, z

    def point(u, v):
        a, e = TAU * u, math.pi * (0.03 + 0.94 * v)
        k = rib(a * 5)
        return middle[0] + r * math.sin(e) * k * math.cos(a), middle[1] + r * 0.93 * math.sin(e) * k * math.sin(a), middle[2] - tall * math.cos(e) * (1.0 - 0.10 * math.exp(-(math.sin(e) / 0.35) ** 2))
    big = sheet("pumpkin", point, 60, 14, look(ORANGE), closed=True, caps=True)
    for q in big.data.polygons:
        q.use_smooth = True

    def ribbed(p, n, c):
        a = math.atan2((p.y - middle[1]) / 0.93, p.x)
        return mix(mix(mix(c, ORANGE_LIGHT, 0.65 * smooth(0.2, 1.0, n.z)), ORANGE_DARK, 0.80 * abs(math.cos(a * 5)) ** 7), ORANGE_DARK, 0.5 * smooth(0.45, 0.18, p.z))
    parts.append(dye(big, ribbed))
    glow = []

    def carve(points, m=None):
        m = np.array(m if m is not None else np.mean(np.array(points), axis=0), float)
        for grow, out, tone, to in ((1.22, 0.014, "#8a3c0c", parts), (1.0, 0.026, SHINE, glow)):
            pts = m + (np.array(points, float) - m) * grow
            k = len(pts)
            v = [face_at(*m, out)] + [face_at(*(m + (q - m) * e), out) for e in (0.5, 1.0) for q in pts]
            f = [(0, 1 + i, 1 + (i + 1) % k) for i in range(k)] + [(1 + i, 1 + k + i, 1 + k + (i + 1) % k, 1 + (i + 1) % k) for i in range(k)]
            q = mesh_of("face", v, f, look(tone))
            if sum(g.normal.y * g.area for g in q.data.polygons) > 0:
                q.data.flip_normals()
            to.append(dye(q, (lambda p, n, c: mix(c, "#fff6c0", smooth(0.20, 0.0, math.hypot(p.x - m[0], p.z - m[1])))) if to is glow else None))
    for s in (-1, 1):
        carve([(s * 0.10, 0.70), (s * 0.34, 0.72), (s * 0.29, 0.82), (s * 0.20, 0.90)])
    carve([(-0.045, 0.62), (0.045, 0.62), (0, 0.70)])
    # the mouth in pieces: a wide smile with teeth
    up, down = [], []
    for i in range(17):
        x = -0.40 + 0.80 * i / 16
        z = 0.52 + 0.13 * (x / 0.40) ** 2
        up.append((x, z - (0.055 if i in (4, 5, 11, 12) else 0.0)))
        down.append((x, z - 0.185 * math.sqrt(max(0.0, 1 - (x / 0.41) ** 2)) + (0.050 if i in (7, 8, 9) else 0.0)))
    for more, out, tone, to in ((0.030, 0.014, "#8a3c0c", parts), (0.0, 0.026, SHINE, glow)):
        v = [face_at(x * (1 + more), z, out) for (x, a), (_, b) in zip(up, down) for z in (a + more, (a + b) / 2, b - more)]
        q = mesh_of("mouth", v, [(3 * i + j, 3 * i + j + 1, 3 * i + j + 4, 3 * i + j + 3) for i in range(16) for j in range(2)], look(tone))
        if sum(g.normal.y * g.area for g in q.data.polygons) > 0:
            q.data.flip_normals()
        to.append(dye(q, (lambda p, n, c: mix(c, "#fff6c0", 0.8 * smooth(0.36, 0.0, abs(p.x)))) if to is glow else None))
    leaf = lambda p, n, c: mix(mix(c, VINE_LIGHT, 0.6 * max(0.0, n.z)), "#3c5c22", 0.4 * max(0.0, -n.z))  # noqa: E731
    parts.append(dye(rope([(0, -0.98, 1.08), (0.0, -0.97, 1.20), (0.05, -0.95, 1.30), (0.13, -0.94, 1.36)], [0.105, 0.066, 0.056, 0.068], VINE, around=8, steps=3), leaf))
    parts.append(dye(rope([(-0.04, -0.97, 1.14), (-0.16, -1.0, 1.24), (-0.28, -1.02, 1.22), (-0.32, -1.02, 1.13), (-0.25, -1.03, 1.09), (-0.21, -1.02, 1.15), (-0.26, -1.02, 1.18)], [0.026, 0.022, 0.019, 0.017, 0.015, 0.013, 0.008], VINE, around=5, steps=3), leaf))
    # vines along the sides
    for s in (-1, 1):
        line = []
        for y in np.linspace(-0.45, 1.05, 11):
            hit = on.ray_cast(Vector((s * 3, y, 0.50 + 0.12 * math.sin(y * 5.5))), Vector((-s, 0, 0)))[0]
            line.append((hit.x + s * 0.012, y, hit.z))
        parts.append(dye(rope(line, 0.026, VINE, around=5, steps=2), leaf))
        for y, side in ((-0.18, 1), (0.36, -1), (0.80, 1)):
            z = 0.50 + 0.12 * math.sin(y * 5.5)
            hit = on.ray_cast(Vector((s * 3, y, z)), Vector((-s, 0, 0)))[0]
            curl = [(hit.x + s * 0.02, y + 0.17 * t * math.cos(t * 6.5), z + side * (0.04 + 0.13 * t) + 0.055 * math.sin(t * 6.5)) for t in np.linspace(0, 1, 8)]
            parts.append(dye(rope(curl, [0.018] * 7 + [0.008], VINE, around=5, steps=2), leaf))
            one = ball((hit.x + s * 0.03, y + 0.07, z - side * 0.06), (0.016, 0.085, 0.058), VINE_LIGHT, around=8, rings=5, rot=(0.5 * side, 0, 0))
            parts.append(dye(one, leaf))
    # the twig that carries the lantern, on its left behind
    parts.append(dye(rope([(0.56, 0.55, 0.72), (0.64, 0.86, 0.86), (0.62, 1.10, 1.10), (0.64, 1.18, 1.42), (0.74, 1.20, 1.60), (0.90, 1.21, 1.62), (0.98, 1.21, 1.55)], [0.062, 0.062, 0.056, 0.048, 0.040, 0.032, 0.020], TWIG, around=8, steps=3), wood))
    parts.append(dye(rope([(0.63, 1.17, 1.38), (0.54, 1.18, 1.52), (0.44, 1.18, 1.54), (0.42, 1.18, 1.46), (0.48, 1.18, 1.44)], [0.034, 0.026, 0.020, 0.016, 0.010], TWIG, around=6, steps=3), wood))
    parts.append(dye(rope([(-0.56, 0.55, 0.72), (-0.64, 0.86, 0.86), (-0.56, 1.10, 1.06), (-0.30, 1.22, 1.10), (0.0, 1.25, 1.10), (0.30, 1.22, 1.10), (0.60, 1.08, 1.06)], 0.052, TWIG, around=8, steps=3), wood))
    parts.append(dye(ball((0.70, 1.19, 1.66), (0.045, 0.016, 0.075), VINE_LIGHT, around=8, rings=5, rot=(0, 0.4, 0)), leaf))
    x, y, z = 0.98, 1.21, 1.54
    iron = "#4a3a34"
    lamp = [stick((x, y, z), (x, y, z - 0.07), 0.012, iron, around=5), dye(drum((x, y, z - 0.17), 0.115, 0.115, [(1.0, 0.0), (0.95, 0.022), (0.45, 0.085), (0.12, 0.105)], iron, 6)), dye(drum((x, y, z - 0.415), 0.105, 0.105, [(0.85, 0.0), (1.0, 0.012), (1.0, 0.038), (0.85, 0.042)], iron, 6))]
    lamp += [stick((x + 0.088 * math.cos(TAU * k / 6), y + 0.088 * math.sin(TAU * k / 6), z - 0.38), (x + 0.098 * math.cos(TAU * k / 6), y + 0.098 * math.sin(TAU * k / 6), z - 0.165), 0.010, iron, around=4) for k in range(6)]
    lamp.append(dye(drum((x, y, z - 0.38), 0.080, 0.080, [(0.95, 0.0), (1.05, 0.215)], "#ffd35a", 6), lambda p, n, c: mix("#fff7c8", "#ffb52e", smooth(0.02, 0.10, abs(p.z - z + 0.28)))))
    for q in lamp:
        dye(q)
    made("SwayLantern", lamp, pivot=(x, y, z))
    for q in glow:
        dye(q)
    made("Glow", glow)
    parts += backrest(0.76, 1.02, "#4a3a44", 0.58, 0.30)
    steer((0, -0.42, 1.12), color="#6b4a34", metal=TWIG, body=parts)
    return finish(parts, "soft", wheels=pumpkin_wheel(0.42, 0.31), front=(0.78, -0.86, 0.38), back=(0.82, 0.92, 0.42), exhaust=((0.24, 1.42, 0.40), (-0.24, 1.42, 0.40)), axles=TWIG, springy=1.3)


if __name__ == "__main__":
    run(THREE, sys.argv)
