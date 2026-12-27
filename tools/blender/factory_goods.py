"""Goods that ride on the belts of the factory (docs/references/factory_goods.jpg): assets/models/factory/good_{snow,fish,ore,snowball,board,pipe,spring,can,cream,
feathers,bubbles}.glb. One node Body each, about 0.42 m, standing on y = 0, painted to be known from above when they are small.
Usage: tools/blender/build.sh "factory_goods.py [name ...]" """
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from factory_parts import (A, NONE, SHADE, SKIN, SNOW, SNOW_DARK, STEEL, STEEL_DARK, STEEL_LIGHT, TAU, TEAL, TEAL_LIGHT, Heap, aim, ball, lin, lump, main, mix, pin, place, put, rbox,  # noqa: E402
                           rope, rot, round_end, save, slab, spun)
from kart_soft import smooth  # noqa: E402


def basis(y, z):
    """A rotation: +y goes to y, +z as near as it can to z."""
    y, z = A(y, float), A(z, float)
    y /= np.linalg.norm(y)
    z = z - y * (z @ y)
    z /= np.linalg.norm(z)
    return np.stack([np.cross(y, z), y, z], 1)


def paint(h, f):
    """f(x, y, z (Godot axes), colours) -> colours."""
    return h.paint(lambda p, n, c: f(p[:, 0], p[:, 2], -p[:, 1], c))


def lay(name, h, long=0.42, power=0.7):
    """In the middle, on the floor, long m in its longest direction."""
    p = np.concatenate([q[0] for parts in h.parts.values() for q in parts])
    lo, hi = p.min(0), p.max(0)
    k = min(long / (hi - lo).max(), 0.40 / (hi - lo)[2])
    m = (lo + hi) / 2
    save("good_" + name, {"Body": place(Heap(), h, (-m[0] * k, -lo[2] * k, m[1] * k), size=k)}, power)


# --- small pictures that the machines use too ---

def fish_shape(around=8, rows=((0.0, -0.17), (0.045, -0.13), (0.115, -0.03), (0.135, 0.06), (0.105, 0.15), (0.048, 0.205), (0.0, 0.215)), back="#4f8fc4", belly="#e9f4fb"):
    """A chubby fish: its nose at +y, its back at +x, its flank looks to +z; about 0.45 long."""
    h = Heap()
    spun([(r, y, "#ffffff") for r, y in rows], around, hard=80, h=h)
    h = place(Heap(), h, size=(1.0, 1.0, 0.62))
    slab([(0.012, -0.13), (0.03, -0.17), (0.115, -0.27), (0.05, -0.235), (0.0, -0.225), (-0.05, -0.235), (-0.115, -0.27), (-0.03, -0.17), (-0.012, -0.13)], 0.022, (0, 0, 0), "#ffffff", 0, h=h)
    slab([(0.10, 0.11), (0.185, 0.03), (0.165, -0.06), (0.08, -0.07)], 0.022, (0, 0, 0), "#ffffff", 0, h=h)

    def f(x, y, z, c):
        k = smooth(-0.055, 0.045, x)
        c = mix(belly, back, k)
        return np.where(((np.abs(x) > 0.136) | (y < -0.131))[:, None], mix(back, "#2f6ba6", 0.4 + 0.5 * smooth(-0.15, -0.26, y)), c)
    paint(h, f)
    return h


def eye(h, at, r, n=(0, 0, 1)):
    """An eye that looks to n: white, black and a spark."""
    q = basis((0.02, 1, 0.01), n)
    for k, (s, col, o) in enumerate(((1.0, "#ffffff", (0, 0)), (0.66, "#20242e", (0, 0)))):
        v = [A(at) + q @ (o[0] + s * r * math.cos(TAU * i / 6), o[1] + s * r * math.sin(TAU * i / 6), 0.004 * k) for i in range(6)]
        put(h, v, [tuple(range(6))], [lin(col)] * 6, normals=[n] * 6, shade=0)


def fish_picture(h, place_at, size=1.0, color="#ffa64d", dark="#e07a24"):
    """A flat orange fish; place_at(x, y) -> (point, normal)."""
    p = [(-0.10, 0.0), (-0.06, 0.042), (0.0, 0.055), (0.055, 0.02), (0.10, 0.05), (0.10, -0.05), (0.055, -0.02), (0.0, -0.05), (-0.06, -0.038)]
    q = [place_at(x * size, y * size) for x, y in p]
    put(h, [a for a, _ in q], [(0, 1, 8), (1, 2, 7, 8), (2, 3, 6, 7), (3, 4, 5, 6)], [mix(color, dark, 0.7 * (i in (4, 5, 6, 7))) for i in range(9)], normals=[b for _, b in q], shade=0)
    e = [place_at((-0.058 + x) * size, (0.012 + y) * size) for x, y in ((-0.012, 0), (0, 0.013), (0.012, 0), (0, -0.013))]
    put(h, [A(a) + A(b) * 0.003 for a, b in e], [(0, 1, 2, 3)], [lin("#3a2a20")] * 4, normals=[b for _, b in e], shade=0)


def feather(length, wide, low, high):
    """Stands at (0, 0, 0) and goes up along +y, its face to +z: a leaf with a notch on both sides, a light rib and a bent back tip."""
    side = ((0.16, 0.22), (0.36, 0.95), (0.42, 0.70), (0.62, 1.0), (0.80, 0.86), (0.92, 0.50))
    rib = [(0.16, 0), (0.36, 0), (0.42, 0), (0.62, 0), (0.80, 0), (0.92, 0)]
    v, n, c = [], [], []
    for s in (0, -1, 1):
        for k, (t, w) in enumerate(side):
            v.append((s * w * wide, t * length, -0.25 * wide * abs(s) * w - 0.10 * length * t * t))
            n.append((s * 0.45, 0.1, 1))
            c.append(mix(low, high, 0.75 + 0.25 * t) if s == 0 else mix(low, high, 0.05 + 0.65 * t))
    v.append((0, length, -0.10 * length))
    n.append((0, 0.1, 1))
    c.append(lin(high))
    m = len(rib)
    f = []
    for s in (1, 2):
        f += [(k, k + 1, m * s + k + 1, m * s + k) for k in range(m - 1)] + [(m - 1, 3 * m, m * s + m - 1)]
    n = A(n) / np.linalg.norm(n, axis=1, keepdims=True)
    return put(Heap(), v, f, A(c), normals=n, shade=0.2)


# --- the goods ---

def snow():
    h = Heap()
    for x, z, a, b, c, s, n, m in ((0, -0.02, 0.19, 0.16, 0.26, 3, 9, 4), (0.11, 0.05, 0.13, 0.12, 0.15, 5, 7, 3), (-0.11, 0.05, 0.14, 0.12, 0.14, 8, 7, 3), (0.19, 0.15, 0.045, 0.04, 0.05, 2, 5, 2)):
        h.set(lump((a, b, c), SNOW, "#9fc6ea", s, n, m, 0.09, kind=SKIN, low=0.0), (x, 0, z))
    lay("snow", h, 0.44)


def fish():
    h = fish_shape()
    eye(h, (0.03, 0.135, 0.074), 0.033)
    fin = [(-0.01, 0.05), (0.012, -0.045), (-0.035, -0.05)]
    put(h, [(x, y, 0.092) for x, y in fin], [(0, 1, 2)], [lin("#2f6ba6"), lin("#3f7fb8"), lin("#3f7fb8")], normals=[(0, 0, 1)] * 3, shade=0)
    lay("fish", place(Heap(), h, r=basis((-1, 0.0, 0.42), (0.15, 0.9, 0.75))), 0.47)


def ore():
    """A blue crystal stone with bright edges."""
    rnd = random.Random(5)
    v = []
    for r, y, n, s in ((0.15, 0.0, 6, 0.2), (0.205, 0.12, 6, 0.0), (0.12, 0.27, 6, 0.5)):
        for i in range(n):
            a = TAU * (i + s) / n
            q = r * rnd.uniform(0.88, 1.1)
            v.append((q * math.sin(a) * 1.08, y + (rnd.uniform(-0.03, 0.03) if y else 0), q * math.cos(a)))
    v = A(v)
    f = []
    for k in (0, 6):
        for i in range(6):
            j = (i + 1) % 6
            f += [(k + i, k + j, k + 6 + i), (k + j, k + 6 + j, k + 6 + i)]
    f += [(12, 13, 14, 15), (12, 15, 16, 17)]
    h = Heap()
    tones = ("#2c4fb8", "#3b78dc", "#6fc0f2", "#3158c4", "#4c93e8", "#a5e4fb")
    mid = A((0, 0.12, 0))
    for i, t in enumerate(f):
        p = v[list(t)]
        n = np.cross(p[1] - p[0], p[2] - p[0])
        n = n / np.linalg.norm(n)
        n = n if n @ (p.mean(0) - mid) > 0 else -n
        c = mix(tones[(i * 5 + i // 7) % 6], "#d6f5ff", 0.45 * max(0, n[1]) ** 2)
        c = c if n[1] > -0.1 else c * 0.6
        g = p.mean(0)
        put(h, p, [tuple(range(len(t)))], [mix(c, "#1d2f86", 0.22), c, mix(c, "#e8fbff", 0.35), c][:len(t)], normals=[n] * len(t), shade=0.15)
        if i in (3, 14, 17, 24):  # a spark
            e = p[1] - g
            e = e / np.linalg.norm(e)
            w = np.cross(n, e)
            s = 0.055
            put(h, [g + n * 0.012 + (e * math.cos(TAU * k / 8) + w * math.sin(TAU * k / 8)) * s * (1 if k % 2 == 0 else 0.22) for k in range(8)], [tuple(range(8))], [lin("#ffffff")] * 8, normals=[n] * 8, shade=0)
    lay("ore", h, 0.42, 0.4)


def snowball():
    h = ball((0, 0.18, 0), 0.185, SNOW, "#a3c8ec", 11, 8, wobble=lambda a, y: 1 + 0.025 * math.sin(3 * a + 22 * y) + 0.015 * math.sin(5 * a - 30 * y))
    lay("snowball", h, 0.38)


def board():
    h = rbox((0.26, 0.10, 0.44), (0, 0.05, 0), "#c98647", 0.022, top="#eab774", low="#a5672f")
    for x, z0, z1, w in ((-0.07, -0.17, 0.05, 0.012), (0.01, -0.06, 0.18, 0.013), (0.075, -0.18, 0.02, 0.011), (0.07, 0.08, 0.17, 0.010), (-0.055, 0.10, 0.18, 0.010)):  # grain
        m = (z0 + z1) / 2
        put(h, [(x, 0.102, z0), (x + w, 0.102, m), (x + 0.004, 0.102, z1), (x - w * 0.6, 0.102, m)], [(0, 1, 2, 3)], [lin("#c4854a")] * 4, normals=[(0, 1, 0)] * 4, shade=0)
    for x in (-0.05, 0.045):  # and on the front end
        put(h, [(x, 0.02, 0.222), (x + 0.012, 0.02, 0.222), (x + 0.008, 0.08, 0.222), (x, 0.08, 0.222)], [(0, 1, 2, 3)], [lin("#8f5526")] * 4, normals=[(0, 0, 1)] * 4, shade=0)
    lay("board", place(Heap(), h, r=rot(-0.6)), 0.46)


def pipe():
    dark = "#3b4254"
    p = [(0.075, -0.20, dark), (0.075, -0.215, STEEL_LIGHT), (0.115, -0.215, STEEL_LIGHT), (0.12, -0.205, STEEL), (0.12, -0.13, STEEL), (0.09, -0.125, STEEL_DARK), (0.09, -0.125, STEEL), (0.09, 0.125, STEEL),
         (0.12, 0.13, STEEL), (0.12, 0.205, STEEL), (0.115, 0.215, STEEL_LIGHT), (0.075, 0.215, STEEL_LIGHT)]
    h = spun([p[0], *p[1:3], *p[4:5], (0.09, -0.13, STEEL_DARK), (0.09, -0.13, STEEL), (0.09, 0.13, STEEL), (0.12, 0.13, STEEL), (0.12, 0.215, STEEL_LIGHT), (0.075, 0.215, STEEL_LIGHT)], 9,
             tone=lambda a, y: 1 + 0.16 * math.cos(2 * a))
    for y, s in ((-0.2, -1), (0.2, 1)):
        put(h, [(0.077 * math.sin(TAU * i / 9), y, 0.077 * math.cos(TAU * i / 9)) for i in range(9)], [tuple(range(9))], [mix(dark, "#6b748a", 0.5 + 0.5 * math.cos(TAU * i / 9)) for i in range(9)], normals=[(0, s, 0)] * 9, shade=0)
    lay("pipe", place(Heap(), h, r=basis((-0.62, 0, 0.8), (0, 1, 0.1))), 0.44)


def spring():
    h = Heap()
    n, turns = 30, 3
    pts = []
    for i in range(n + 1):
        t = i / n
        a = TAU * turns * t + 0.6
        y = 0.035 + 0.27 * min(max((t - 0.16) / 0.68, 0), 1)
        pts.append((0.135 * math.sin(a), y, 0.135 * math.cos(a)))
    rope(pts, 0.036, lambda t: mix("#e23a35", "#ff6a5c", 0.3 + 0.5 * t), 3, h)
    lay("spring", h, 0.345, 0.5)


def can():
    h = spun([(0.17, 0, STEEL), (0.17, 0.035, STEEL_LIGHT), (0.155, 0.04, "#2f86d6"), (0.155, 0.215, "#54b4f0"), (0.17, 0.215, STEEL), (0.17, 0.25, STEEL_LIGHT), (0.145, 0.255, "#f1f5fa"),
              (0.145, 0.255, STEEL), (0.0, 0.25, "#dfe5ee")], 12)
    for s in (0, math.pi):
        def on(x, y, s=s):
            a = s + x / 0.158
            d = A((math.sin(a), 0, math.cos(a)))
            return d * 0.159 + (0, 0.128 + y, 0), d
        fish_picture(h, on, 1.12)
    v = [(0.045 * math.sin(TAU * i / 8), 0.256, 0.05 + 0.055 * math.cos(TAU * i / 8)) for i in range(8)]
    put(h, v, [tuple(range(8))], [lin("#f4f7fb")] * 8, normals=[(0, 1, 0)] * 8, shade=0)
    v = [(0.020 * math.sin(TAU * i / 6), 0.260, 0.065 + 0.022 * math.cos(TAU * i / 6)) for i in range(6)]
    put(h, v, [tuple(range(6))], [lin(STEEL_DARK)] * 6, normals=[(0, 1, 0)] * 6, shade=0)
    lay("can", h, 0.36)


def swirl(h, at, r, around=9, colors=("#fffdf6", "#ecd9b8"), rows=3, high=1.35):
    """Whipped cream: twisted steps that get smaller, with a crooked tip."""
    p = []
    for k in range(rows):
        q = r * (1 - 0.27 * k * 3 / rows)
        y = r * high * k / (rows + 0.4)
        p += [(q * 0.84, y, colors[1]), (q, y + r * 0.24 * 3 / rows, colors[0])]
    p += [(r * 0.20, r * high * 0.98, colors[0]), (0, r * high * 1.22, colors[0])]
    one = spun(p, around, hard=80, wobble=lambda a, y: 1 + 0.085 * math.sin(3 * a + y / r * 3.4))
    return place(h, one, at)


def cream():
    h = spun([(0.075, 0, "#e0ae48"), (0.135, 0.06, "#fbd368"), (0.155, 0.175, "#ffe494")], 8)
    swirl(h, (0, 0.15, 0), 0.148, 8)
    ball((0.065, 0.315, 0.055), 0.045, "#ec2f45", "#a8152c", 5, 3, h=h)
    rope([(0.14, 0.15, 0), (0.20, 0.155, 0.0), (0.225, 0.11, 0.0), (0.20, 0.065, 0.0), (0.12, 0.05, 0)], 0.022, "#fbd368", 3, h)
    lay("cream", place(Heap(), h, r=rot(-0.45)), 0.40)


def feathers():
    h = Heap()
    face = A((0.1, 0.8, 0.9))
    for k, (x, low, high, long, lift) in enumerate(((-0.62, "#c9202c", "#ff6a5c", 0.36, 0.0), (0.62, "#1f7fd0", "#6cc6fa", 0.37, 0.0), (0.0, "#f0a020", "#ffe27a", 0.42, 0.02))):
        d = A((math.sin(x), 0.62 * math.cos(x), -0.62 * math.cos(x)))
        r = basis(d, face)
        place(h, feather(long, 0.085, low, high), r[:, 2] * lift, r)
        d /= np.linalg.norm(d)
        rope([-d * 0.10 + r[:, 2] * lift, d * 0.05 + r[:, 2] * lift], 0.012, "#fff3d8", 3, h)
    q = basis((0, 0.62, -0.62), face)
    spun([(0.036, -0.02, "#7c4524"), (0.044, 0.0, "#b8713a"), (0.036, 0.022, "#7c4524")], 6, (0, 0, 0), q, h)
    lay("feathers", h, 0.44, 0.3)


def bubbles():
    h = spun([(0.10, 0, "#3fb4c4"), (0.14, 0.03, "#55cfd8"), (0.145, 0.14, "#86e6ea"), (0.105, 0.20, "#c9f8f8"), (0.122, 0.20, TEAL), (0.122, 0.25, TEAL_LIGHT), (0.09, 0.255, TEAL_LIGHT), (0.09, 0.255, "#7fdfe8"), (0, 0.24, "#d8ffff")], 8)
    r = basis((0.35, 1, 0.0), (0, 0.4, 1))
    a = A((0.0, 0.22, 0))
    rope([a, a + r @ (0, 0.10, 0)], 0.013, "#9a7fe0", 3, h)
    rope([a + r @ (0.05 * math.sin(TAU * i / 6), 0.15 + 0.056 * math.cos(TAU * i / 6), 0) for i in range(6)], 0.016, "#a78cf0", 3, h, True)
    for x, y, z, s in ((-0.055, 0.29, 0.03, 0.05), (0.02, 0.265, 0.075, 0.032)):
        ball((x, y, z), s, "#ffffff", "#c9a8f5", 5, 3, h=h)
    put(h, [(-0.085, 0.05, 0.127), (-0.055, 0.045, 0.142), (-0.055, 0.14, 0.142), (-0.085, 0.14, 0.127)], [(0, 1, 2, 3)], [lin("#e8ffff")] * 4, normals=[(-0.4, 0, 0.9)] * 4, shade=0)
    lay("bubbles", h, 0.40)


ALL = {"good_" + f.__name__: f for f in (snow, fish, ore, snowball, board, pipe, spring, can, cream, feathers, bubbles)}

if __name__ == "__main__":
    main(ALL)
