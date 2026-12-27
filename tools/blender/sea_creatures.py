"""The creatures and the funny little enemies of the sea (docs/references/sea_creatures.jpg): assets/models/sea/{whale,dolphin,turtle,serpent,gull_fly,gull_boat,
walrus_raft,crab_barrel,octopus}.glb and creatures.json. Metres, the front is -Y (in the game +Z), z = 0 is the calm water. Big animals are modelled about 2 units
tall and made bigger at the end. L is +X, the animal's own left. Usage: tools/blender/build.sh "sea_creatures.py [name ...]" """
import json
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sea_crew as C  # noqa: E402
from football_keepers import OUT, grow, halve, onto, sticker  # noqa: E402,F401
from kart_beasts import palm, way  # noqa: E402
from kart_soft import A, TAU, Heap, ball, cone, curve, cut, dots, ell, frond, lathe, lin, melt, mix, rope, skin, slope, turn  # noqa: E402,F401
from sea_crew import GOLD, INK, RED, ROPE, WOOD, WOOD_DARK, body, eyes, joined, knot, lines, mirrored, moved, nodes, save  # noqa: E402,F401
from shapes import reset  # noqa: E402

FILE = os.path.join(OUT, "sea", "creatures.json")


def grin(f, heap, x, z, wide, deep, up=0.35, step=0.05, dark="#8e2030", tongue="#ff8d92", lift=0.008):
    """A laughing open mouth on the skin, seen from the front: middle of its upper edge at (x, z)."""
    shape = lambda u, w: np.maximum(np.hypot((u - x) / wide, (w - z) / deep) - 1, (w - z - up * (u - x) ** 2 / wide) / wide)  # noqa: E731
    heap.pieces(sticker(f, shape, (x - wide * 1.15, x + wide * 1.15, z - deep * 1.15, z + deep), step, [(None, dark), (lambda u, w: np.hypot((u - x) / (0.62 * wide), (w - z + deep) / (0.55 * deep)) - 1, tongue)], lift))


def fin(outline, thick, color, heap, middle=None, low=None):
    """A soft flat fin: a closed outline of points in a plane; its middle is thicker by `thick` on both sides."""
    p = A(outline, float)
    m = p.mean(0) if middle is None else A(middle, float)
    n = sum(np.cross(p[i] - m, p[(i + 1) % len(p)] - m) for i in range(len(p)))
    n /= np.linalg.norm(n)
    k = len(p)
    v = np.concatenate([p, [m + n * thick, m - n * thick]])
    out = (p - m) / np.linalg.norm(p - m, axis=1)[:, None]
    f = [(k, i, (i + 1) % k) for i in range(k)] + [(k + 1, (i + 1) % k, i) for i in range(k)]
    v = np.concatenate([v[:k], v[:k], v[k:]])
    f = [(2 * k, i, (i + 1) % k) for i in range(k)] + [(2 * k + 1, k + (i + 1) % k, k + i) for i in range(k)]
    normals = np.concatenate([n + out * 0.6, -n + out * 0.6, [n, -n]])
    normals /= np.linalg.norm(normals, axis=1)[:, None]
    heap.faces(v, f, A([lin(color)] * k + [lin(low or color)] * k + [lin(color), lin(low or color)]), normals=normals, shade=0.35)


# --- friends ---

def whale():
    """12 m long, about 2.7 m of it above the water."""
    blue, dark, white = "#3f7fc9", "#2c5c9c", "#e9f2fb"
    f = melt(0.5, ell((0, -1.05, 0.05), (1.22, 1.55, 1.10)), ell((0, -1.45, 0.20), (1.08, 1.05, 0.98)), cone((0, 0.1, 0.08), (0, 1.95, 0.34), 0.90, 0.22))
    line = lambda p: p[:, 2] - 0.02 + 0.10 * np.clip(-p[:, 1] - 1.0, -1, 2) - 0.10 * np.maximum(p[:, 1] + 0.3, 0) * -1 + 0.0  # noqa: E731
    mouth = lambda p: p[:, 2] - (0.24 - 0.12 * np.clip(-p[:, 1] - 0.9, 0, 3) ** 1.0) + 0.55 * np.maximum(p[:, 1] + 0.75, 0)  # noqa: E731
    one = Heap()
    one.pieces(body(f, (-1.5, -2.9, -1.3), (1.5, 2.4, 1.5), 0.13, 860, blue, [(mouth, white)]), field=f,
               soft=[((s * 1.02, -1.55, 0.35), (0.20, 0.24, 0.13), "#f39ab8") for s in (-1, 1)] + [((0, -0.6, 1.2), (0.9, 1.4, 0.25), "#5a97dc")])
    one.set(dots(f, [(0.42, -0.35, 1.0, 0.09), (0.58, -0.10, 0.9, 0.07), (0.30, -0.08, 1.0, 0.06), (-0.45, -0.4, 1.0, 0.09), (-0.6, -0.15, 0.9, 0.07), (-0.3, -0.12, 1.0, 0.06), (0.55, -0.62, 1.0, 0.05), (-0.62, -0.66, 0.98, 0.05)], "#74aae6", 0.01, 7))
    one.set(dots(f, [(0, -1.05, 1.2, 0.15)], dark, 0.008, 9)).set(dots(f, [(0, -1.05, 1.2, 0.09)], "#17304f", 0.02, 9))
    ring = [A((0.15 * math.cos(a), -1.05 + 0.15 * math.sin(a), 1.175)) for a in np.linspace(0, TAU, 11)[:-1]]
    one.pieces(rope(ring + ring[:2], 0.03, "#5a97dc", 12, 4, (0, 0.05, 1)))
    for k in range(-4, 5):   # folds of the throat
        a = k * 0.27
        q = pull(f, [(1.3 * math.sin(a * t), -1.35 - 1.5 * math.cos(a * t) * t ** 0.3, -0.10 - 0.95 * (1 - t) ** 1.3) for t in np.linspace(1.0, 0.15, 6)])
        one.pieces(rope(q, [0.004, 0.017, 0.017, 0.004], "#a9c1de", 7, 3, (0.9, 0, 0.1)))
    # smile and eyes on the sides
    for s in (-1, 1):
        pts = A([(s * a, b, c) for a, b, c in ((1.3, -1.95, 0.12), (1.3, -1.45, 0.17), (1.3, -1.05, 0.22), (1.35, -0.86, 0.36))])
        for _ in range(60):
            pts = pts - slope(f, pts) * np.clip(f(pts), -0.05, 0.05)[:, None]
        one.pieces(rope(pts, [0.012, 0.028, 0.03, 0.012], dark, 8, 4, (0, 0, 1)))
        at = A([[s * 1.4, -1.50, 0.58]])
        for _ in range(60):
            at = at - slope(f, at) * np.clip(f(at), -0.05, 0.05)[:, None]
        n = slope(f, at)[0]
        one.pieces(eye_at(at[0], n, 0.135, tall=1.3))
        brow = A([(s * 1.35, -1.68 + 0.17 * k, 0.86 + 0.035 * (1 - (k - 1) ** 2)) for k in range(3)])
        for _ in range(60):
            brow = brow - slope(f, brow) * np.clip(f(brow), -0.05, 0.05)[:, None]
        one.pieces(rope(brow, [0.008, 0.02, 0.008], dark, 5, 4, (0, 0, 1)))
    tail_at = (0, 1.55, 0.30)
    t = melt(0.12, way([(0, 1.45, 0.28), (0, 1.95, 0.40), (0, 2.35, 0.74), (0, 2.55, 1.10)], [0.42, 0.26, 0.17, 0.14]), *[ell((s * 0.38, 2.72, 1.30), (0.50, 0.22, 0.085), turn(rx=0.75, rz=0.50 * s, ry=-0.32 * s)) for s in (-1, 1)])
    two = Heap().pieces(body(t, (-1.1, 1.0, -0.2), (1.1, 3.3, 1.9), 0.085, 480, blue, []), field=t)
    fin_at = (1.0, -0.62, -0.08)
    w = melt(0.10, ell((1.42, -0.42, -0.16), (0.56, 0.27, 0.085), turn(ry=0.22, rz=0.50)), cone((0.95, -0.65, -0.05), (1.3, -0.5, -0.12), 0.17, 0.12))
    fin = Heap().pieces(body(w, (0.6, -1.1, -0.6), (2.2, 0.3, 0.3), 0.07, 220, blue, []), field=w)
    return {"Body": (one, (0, 0, 0)), "Tail": (two, tail_at), "FinL": (fin, fin_at), "FinR": (mirrored(fin), (-fin_at[0], *fin_at[1:]))}, 2.35, {"spout": [0, 2.75, 2.45], "over": 2.6}


def eye_at(at, n, r, tall=1.15, iris=None, white=False):
    """One shiny eye anywhere on a skin, looking along n (mostly level)."""
    n = A((n[0], n[1], n[2] * 0.4))
    n /= np.linalg.norm(n)
    yaw, lift = math.atan2(n[0], -n[1]), math.asin(n[2])

    def disc(cx, cz, k):
        return lambda p: np.where(p[:, 1] < 0, np.hypot(p[:, 0] - cx * r, (p[:, 2] - cz * r) / tall) - k * r, 1.0)
    paints = [(disc(-0.28, 0.40, 0.30), "#ffffff"), (disc(0.25, -0.45, 0.14), "#cfe0f5")]
    if white:
        paints = ([(disc(0, 0, 0.76), iris)] if iris else []) + [(disc(0, 0, 0.56 if iris else 0.68), INK), (disc(-0.22, 0.32, 0.23), "#ffffff")]
    b = ball((0, 0, 0), (r, r * 0.5, r * tall), "#ffffff" if white else INK, None, 12, 6, paints)
    keep = b.v[b.t].mean(1)[:, 1] < 0.05 * r
    b.t, b.c = b.t[keep], b.c[keep]
    return b.moved(at + n * 0.02 * r - n * 0.1 * r, turn(-lift, 0, yaw))


def pull(f, p):
    p = np.atleast_2d(A(p, float))
    for _ in range(60):
        p = p - slope(f, p) * np.clip(f(p), -0.05, 0.05)[:, None]
    return p


def dolphin():
    """3.2 m long; its origin is the middle of its body."""
    blue, light, white = "#4f9be0", "#7ab8ee", "#eef6fd"
    f = melt(0.16, way([(0, -0.62, 0.02), (0, -0.2, 0.12), (0, 0.3, 0.08), (0, 0.85, -0.14)], [0.34, 0.375, 0.30, 0.15]), ell((0, -0.72, 0.06), (0.33, 0.36, 0.33)))
    beak = melt(0.05, ell((0, -1.12, -0.02), (0.13, 0.30, 0.075)), ell((0, -0.85, 0.0), (0.2, 0.2, 0.13)))
    jaw = ell((0, -1.02, -0.155), (0.11, 0.28, 0.05), turn(rx=0.22))
    g = melt(0.07, f, beak)
    g = melt(0.03, g, jaw)
    low = lambda p: p[:, 2] + 0.10 + 0.25 * np.abs(p[:, 0]) + np.where(p[:, 1] < -0.45, 0.03 + 0.10 * (p[:, 1] + 0.45), 0.20 * (p[:, 1] + 0.45))  # noqa: E731
    one = Heap().pieces(body(g, (-0.6, -1.6, -0.6), (0.6, 1.2, 0.95), 0.055, 780, blue, [(low, white)]), field=g, soft=[((s * 0.30, -0.80, -0.02), (0.08, 0.10, 0.05), "#f5a3bd") for s in (-1, 1)])
    one.pieces(ball((0, -0.93, -0.105), (0.115, 0.27, 0.035), "#d8505c", turn(rx=0.12), 9, 4))
    for s in (-1, 1):
        at = pull(g, (s * 0.4, -0.80, 0.13))
        one.pieces(eye_at(at[0], slope(g, at)[0], 0.062, 1.25))
    # the red neckerchief
    ring = [(0, -0.36, 0.10) + 0.365 * (A((1, 0, 0)) * math.sin(a) + A((0, 0.12, 1)) * math.cos(a)) for a in np.linspace(0, TAU, 15)[:-1]]
    one.pieces(rope(ring + ring[:2], 0.055, RED, 16, 5, (0, 1, 0.05)))
    for k in range(7):
        one.pieces(ball(ring[2 * k] + (ring[2 * k] - A((0, -0.36, 0.10))) * 0.13 + (0, -0.02, 0), (0.026,) * 3, "#ffffff", None, 5, 3))
    knot((0, -0.42, -0.30), RED, one, 0.16, (0, -0.1, -1), 1.1)
    tail_at = (0, 0.72, -0.08)
    t = melt(0.05, way([(0, 0.70, -0.08), (0, 1.0, -0.20), (0, 1.30, -0.42)], [0.19, 0.115, 0.06]))
    two = Heap().pieces(body(t, (-0.6, 0.4, -0.9), (0.6, 1.8, 0.2), 0.045, 260, blue, [(lambda p: p[:, 2] + 0.13 + 0.20 * (p[:, 1] - 0.72) * 3 + 0.25 * np.abs(p[:, 0]) + np.where(p[:, 1] > 1.2, 1, 0), white)]), field=t)
    fin([(0, -0.02, 0.40), (0, 0.10, 0.60), (0, 0.28, 0.78), (0, 0.46, 0.84), (0, 0.42, 0.70), (0, 0.42, 0.52), (0, 0.48, 0.32)], 0.06, blue, one, (0, 0.22, 0.48))
    for s in (-1, 1):
        o = A((s * 0.27, -0.28, -0.12))
        fin([o + A(q) * (s, 1, 1) for q in ((0, -0.13, 0.02), (0.14, -0.10, -0.12), (0.30, 0.02, -0.28), (0.40, 0.22, -0.40), (0.30, 0.24, -0.34), (0.14, 0.17, -0.19), (0, 0.15, 0))], 0.05, blue, one)
    for s in (-1, 1):
        o, back, down = A((0, 1.24, -0.38)), A((0, 0.72, -0.60)), A((1.0, 0, 0))
        fin([o + down * s * x + back * y for x, y in ((0, -0.08), (0.16, 0.10), (0.36, 0.34), (0.47, 0.60), (0.30, 0.52), (0.12, 0.44), (0, 0.36))], 0.045, blue, two)
    return {"Body": (one, (0, 0, 0)), "Tail": (two, tail_at)}, 1.12, {"water": "the origin is the middle of the body"}


def turtle():
    """7 m long, a small island on its back."""
    green, light, dark, sand = "#7cc152", "#a4d86a", "#4c8f3a", "#f2d9a0"
    dome = ell((0, 0.15, 0.0), (1.02, 1.20, 0.98))
    # plates: middle ones, a ring round them
    rnd = [(0, 0.10, 1.1)] + [(0.62 * math.cos(a), 0.15 + 0.74 * math.sin(a), 0.72) for a in np.linspace(0.52, 0.52 + TAU, 7)[:-1]] + [(0.98 * math.cos(a), 0.15 + 1.14 * math.sin(a), 0.30) for a in np.linspace(0, TAU, 13)[:-1]]
    places = A(rnd)

    def seam(p):
        d = np.sort(np.linalg.norm(p[:, None] - places[None], axis=2), axis=1)
        return d[:, 1] - d[:, 0]
    puffy = lambda p: dome(p) - 0.055 * np.clip(seam(p) / 0.22, 0, 1) ** 0.6  # noqa: E731
    shell = cut(0.05, puffy, lambda p: 0.10 - p[:, 2])
    one = Heap()
    b = body(shell, (-1.3, -1.3, 0.0), (1.3, 1.6, 1.25), 0.066, 640, "#6b9a3a")
    one.pieces(b, field=shell)
    one.paint(lambda v, n, c: c * (0.50 + 0.62 * np.clip(seam(v) / 0.20, 0, 1) ** 0.8)[:, None] + lin("#c6d65a") * (0.20 * np.clip(seam(v) / 0.5 - 0.4, 0, 1) * (n[:, 2] > 0.2))[:, None])
    # the rim and the pale belly
    rim = [(1.10 * math.sin(a), 0.15 - 1.28 * math.cos(a), 0.10) for a in np.linspace(0, TAU, 19)[:-1]]
    one.pieces(rope(rim + rim[:2], 0.115, "#8bb84a", 20, 5, (0, 0.05, 1)))
    under = cut(0.05, ell((0, 0.15, 0.05), (1.05, 1.22, 0.50)), lambda p: p[:, 2] - 0.08)
    one.pieces(body(under, (-1.2, -1.2, -0.6), (1.2, 1.5, 0.2), 0.13, 70, "#efd79a"), field=None)
    one.pieces(rope([(0, 1.3, 0.05), (0, 1.62, 0.02), (0, 1.80, 0.12)], [0.12, 0.07, 0.015], green, 4, 5))
    # sand, palm, flower
    top = lambda a, k: sand if k else "#e2c07c"  # noqa: E731
    one.set(lathe([(0.60, 0.84), (0.50, 0.99), (0.30, 1.075), (0.0, 1.10)], top, 14, lambda a, k: 1 + 0.07 * math.sin(3 * a + 1) + 0.05 * math.sin(5 * a)), (0, 0, -0.12))
    trunk = rope([(0.12, 0.30, 1.0), (0.16, 0.32, 1.35), (0.08, 0.34, 1.75), (-0.06, 0.34, 2.10)], [0.095, 0.075, 0.062, 0.058], "#b98a55", 9, 6, (0, 1, 0))
    for j in range(6):
        for i in range(0, 8, 2):
            trunk.c[j * 18 + i * 2:j * 18 + i * 2 + 2] = lin("#96683c")
    one.pieces(trunk)
    for k in range(3):
        one.pieces(ball((-0.06 + 0.09 * math.cos(k * 2.1), 0.34 + 0.09 * math.sin(k * 2.1), 2.04), (0.075,) * 3, "#8a5a34", None, 5, 4))
    for k in range(8):
        one.set(frond(0.82 * (1.0 if k % 2 else 0.9), 0.70 if k % 2 else 0.35, 0.95 if k % 2 else 0.85, 0.19, 4, "#2a8a3c", "#86d44a" if k % 2 else "#6cc646"), (-0.06, 2.10, -0.34), TAU * k / 8 + 0.2)
    for x, y, a in ((-0.30, 0.02, 0), (0.34, 0.12, 1)):
        for k in range(4):
            one.set(frond(0.20, 1.0, 0.4, 0.05, 2, "#3f9a3c", "#8ed64c"), (x, 1.0, -y), TAU * k / 4 + a)
    one.pieces(rope([(-0.30, 0.02, 0.98), (-0.33, -0.02, 1.32)], 0.016, "#4fa03e", 2, 4))
    for k in range(5):
        a = TAU * k / 5
        one.pieces(ball((-0.33 + 0.07 * math.cos(a), -0.055, 1.36 + 0.07 * math.sin(a)), (0.05, 0.02, 0.05), "#ff9aa8", None, 6, 3))
    one.pieces(ball((-0.33, -0.075, 1.36), (0.035, 0.025, 0.035), "#ffd84a", None, 6, 3))
    head_at = (0, -0.95, 0.18)
    g = melt(0.14, cone((0, -0.80, 0.10), (0, -1.30, 0.38), 0.27, 0.27), ell((0, -1.50, 0.56), (0.42, 0.42, 0.38)), ell((0, -1.70, 0.44), (0.33, 0.27, 0.23)))
    two = Heap().pieces(body(g, (-0.7, -2.2, -0.4), (0.7, -0.4, 1.2), 0.07, 330, light), field=g, soft=[((s * 0.34, -1.70, 0.44), (0.09, 0.1, 0.06), "#ff9d8f") for s in (-1, 1)])
    grin(g, two, 0, 0.40, 0.21, 0.13, 0.35, 0.06)
    for s in (-1, 1):
        at = onto(g, [s * 0.205], [0.66], -2.3)[0]
        n = slope(g, at[None])[0] * 0.55 + A((0, -0.45, 0))
        two.pieces(eye_at(at, n, 0.125, 1.15, "#6b4a26", True))
        two.pieces(ball(onto(g, [s * 0.05], [0.56], -2.3)[0], (0.017, 0.012, 0.017), dark, None, 5, 3))
        two.set(dots(g, [(s * 0.40, -1.35, 0.72, 0.05), (s * 0.30, -1.25, 0.85, 0.06), (s * 0.43, -1.28, 0.55, 0.045), (s * 0.14, -1.42, 0.94, 0.05)], "#6fb046", 0.008, 6))
    parts = {"Body": (one, (0, 0, 0)), "Head": (two, head_at)}
    for name, at, tip, r in (("FlipL", (0.80, -0.62, 0.0), (1.62, -0.98, -0.16), 0.24), ("FlipBL", (0.72, 1.00, 0.0), (1.22, 1.52, -0.12), 0.18)):
        at, tip = A(at), A(tip)
        d = tip - at
        w = melt(0.06, cone(at, at + d * 0.5, 0.15, 0.11), ell(at + d * 0.62, (np.linalg.norm(d) * 0.52, r, 0.065), turn(ry=0.16, rz=math.atan2(d[1], d[0]) + 0.25 * (1 if "B" not in name else -1))))
        fin = Heap().pieces(body(w, np.minimum(at, tip) - 0.4, np.maximum(at, tip) + 0.4, 0.06, 120, green), field=w)
        fin.set(dots(w, [(*(at + d * k + A((0.03 * i, 0.09 * (-1) ** i, 0.12))), 0.06 - 0.008 * i) for i, k in enumerate((0.42, 0.58, 0.72, 0.88))], "#a8dc78", 0.008, 6))
        parts[name] = (fin, tuple(at))
        parts[name[:-1] + "R"] = (mirrored(fin), (-at[0], at[1], at[2]))
    return parts, 1.95, {"seat": [0.0, 2.16, 0.55], "over": 4.8}


def serpent():
    """14 m from the nose to the tip of its tail: four nodes with their origins in the water."""
    green, pale, dark = "#4fbf6a", "#d9eea0", "#1f8a68"

    def spikes(heap, path, sizes, f):
        """A comb along the back; path (y, z) points on it, seen from the side."""
        for i in range(len(path) - 1):
            a, b = A(path[i], float), A(path[i + 1], float)
            d = b - a
            up = A((0, -d[2], d[1])) if d[1] > 0 else A((0, d[2], -d[1]))
            up /= np.linalg.norm(up)
            tip = (a + b) / 2 + up * sizes[i] + d * 0.35
            w = A((0.05, 0, 0))
            heap.faces([a - w - up * 0.05, a + w - up * 0.05, b + w - up * 0.05, b - w - up * 0.05, tip], [(0, 4, 1), (1, 4, 2), (2, 4, 3), (3, 4, 0)], [dark] * 4 + ["#35ab7c"], "paint_both")
    spots = lambda f, places: dots(f, places, "#2f9d5c", 0.008, 6)  # noqa: E731
    # head and neck, round the place where the neck leaves the water: (0, -2.0, 0)
    y0 = -2.0
    f = way([(0, y0 + 0.12, -0.75), (0, y0 + 0.06, 0.1), (0, y0 - 0.04, 0.75), (0, y0 - 0.02, 1.30), (0, y0 - 0.12, 1.62)], [0.42, 0.40, 0.31, 0.26, 0.26])
    head = melt(0.14, ell((0, y0 - 0.20, 1.80), (0.36, 0.38, 0.35)), ell((0, y0 - 0.58, 1.66), (0.27, 0.30, 0.20)))
    g = melt(0.12, f, head)
    jaw = ell((0, y0 - 0.50, 1.44), (0.20, 0.30, 0.075), turn(rx=0.22))
    g2 = melt(0.03, g, jaw)
    front = lambda p: np.maximum(np.maximum(p[:, 1] - (y0 - 0.12) + 0.10 * (p[:, 2] - 0.7), np.abs(p[:, 0]) - 0.24), p[:, 2] - 1.45)  # noqa: E731
    front2 = lambda p: np.maximum(p[:, 1] - (y0 - 0.10) + 1.1 * np.abs(p[:, 0]) + 0.0 * p[:, 2], p[:, 2] - 1.36)  # noqa: E731
    one = Heap().pieces(body(g2, (-0.7, y0 - 1.1, -0.8), (0.7, y0 + 0.8, 2.4), 0.075, 720, green, [(front2, pale)]), field=g2, soft=[((s * 0.30, y0 - 0.44, 1.64), (0.09, 0.12, 0.07), "#ff9d9d") for s in (-1, 1)])
    one.pieces(ball((0, y0 - 0.55, 1.505), (0.205, 0.27, 0.06), "#b8343f", turn(rx=0.10), 12, 5, [(lambda p: p[:, 2] + 0.012, "#ff8a92")]))
    for k in range(6):
        z = 0.05 + 0.21 * k
        arc = onto(g, np.linspace(-0.20, 0.20, 5) * (1 - 0.03 * k), z - 0.05 * np.cos(np.linspace(-1.2, 1.2, 5)), y0 - 1.0)
        one.pieces(rope(arc, 0.010, "#a8c878", 5, 3, (0, 0, 1)))
    for s in (-1, 1):
        at = pull(g, (s * 0.24, y0 - 0.55, 1.95))[0]
        n = slope(g, at[None])[0] * 0.6 + A((0, -0.4, 0))
        one.pieces(eye_at(at, n, 0.115, 1.2, None, True))
        one.pieces(ball(pull(g, (s * 0.11, y0 - 0.90, 1.76))[0], (0.03, 0.025, 0.035), "#2f9d5c", None, 6, 4))
    one.set(spots(g, [(0.25, y0 + 0.02, 1.95, 0.05), (-0.25, y0 + 0.02, 1.95, 0.05), (0.30, y0 + 0.25, 0.55, 0.07), (-0.30, y0 + 0.25, 0.55, 0.07), (0.28, y0 + 0.2, 0.9, 0.05), (-0.28, y0 + 0.2, 0.9, 0.05), (0.33, y0 + 0.2, 0.2, 0.06), (-0.33, y0 + 0.2, 0.2, 0.06)]))
    back = [pull(g, (0, y, z))[0] for y, z in ((y0 - 0.38, 2.3), (y0 - 0.08, 2.3), (y0 + 0.25, 2.1), (y0 + 0.5, 1.75), (y0 + 0.5, 1.35), (y0 + 0.5, 0.95), (y0 + 0.6, 0.55), (y0 + 0.7, 0.12))]
    spikes(one, back, [0.28, 0.32, 0.26, 0.22, 0.2, 0.2, 0.2], g)
    # its humps
    parts = {"Head": (one, (0, y0, 0))}
    for name, y, r, thick in (("Hump0", -0.15, 0.72, 0.36), ("Hump1", 1.62, 0.60, 0.29)):
        path = [(0, y - r * math.cos(a), r * math.sin(a) * 1.25 - 0.0) for a in np.linspace(0, math.pi, 7)]
        path = [(0, y - r * 0.95, -0.6)] + path + [(0, y + r * 0.95, -0.6)]
        h = way(path, [thick, thick, thick * 1.02, thick, thick * 0.9])
        inner = lambda p, y=y, r=r: np.hypot(p[:, 1] - y, p[:, 2] / 1.25) - r + 0.15 - 0.0 * p[:, 0] + 0.6 * np.maximum(np.abs(p[:, 0]) - 0.16, 0)  # noqa: E731
        hump = Heap().pieces(body(h, (-0.6, y - r - 0.6, -0.65), (0.6, y + r + 0.6, 1.7), 0.09, 340, green, [(inner, pale)]), field=h)
        crest = [pull(h, (0, y - (r + 0.4) * math.cos(a), (r + 0.4) * 1.25 * math.sin(a)))[0] for a in np.linspace(0.45, 2.75, 7)]
        spikes(hump, crest, [0.15, 0.20, 0.24, 0.24, 0.20, 0.15], h)
        hump.set(spots(h, [(s * 0.5, y + q * r, z, 0.055 + 0.01 * (k % 2)) for s in (-1, 1) for k, (q, z) in enumerate(((-0.9, 0.35), (-0.6, 0.75), (-0.1, 0.95), (0.4, 0.85), (0.85, 0.5)))]))
        parts[name] = (hump, (0, y, 0))
    y = 2.95
    t = way([(0, y - 0.1, -0.7), (0, y, 0.0), (0, y + 0.10, 0.45), (0, y + 0.32, 0.85), (0, y + 0.62, 1.05)], [0.24, 0.22, 0.17, 0.10, 0.02])
    tail = Heap().pieces(body(t, (-0.4, y - 0.5, -0.75), (0.4, y + 0.9, 1.3), 0.06, 190, green, [(lambda p: p[:, 1] - y - 0.02 - 0.5 * np.maximum(p[:, 2] - 0.2, 0) + 0.9 * np.abs(p[:, 0]) + 0.05, "#7fd68a")]), field=t)
    spikes(tail, [pull(t, (0, y + 0.45 + 0.05 * k, 0.05 + 0.2 * k))[0] for k in range(5)], [0.13, 0.14, 0.12, 0.09], t)
    parts["Tail"] = (tail, (0, y, 0))
    return parts, 2.15, {"apart": True}


def gull_fly():
    """The gull that shows the way: 3.2 m from tip to tip."""
    parts = C.gull(1.0, RED, False)
    white, grey, tip = "#fbfbfd", "#a9b4c4", "#454d5c"
    f = melt(0.10, ell((0, 0.05, 0), (0.24, 0.50, 0.23)), cone((0, -0.3, 0.05), (0, -0.52, 0.16), 0.18, 0.15), ell((0, 0.62, 0.02), (0.20, 0.26, 0.055)))
    one = Heap().pieces(body(f, (-0.4, -0.8, -0.4), (0.4, 1.0, 0.5), 0.055, 300, white, [(lambda p: 0.10 - p[:, 2] + 0.5 * np.maximum(-p[:, 1] - 0.15, 0), grey), (lambda p: 0.72 - p[:, 1], tip)]), field=f)
    one.set(moved(parts["Head"][0], (0, 0.06, -0.90)), (0, 0.17, 0.55), 0, 1.12)
    for s in (-1, 1):
        one.pieces(rope([(s * 0.10, 0.25, -0.16), (s * 0.11, 0.55, -0.14), (s * 0.12, 0.72, -0.12)], [0.03, 0.026, 0.045], "#ffb021", 3, 4))
    left = Heap()
    z = lambda x: 0.05 + 0.10 * math.sin(min(x, 1.3) * 1.5)  # noqa: E731
    flat = lambda *q: [(x, y, z(x)) for x, y in q]  # noqa: E731
    fin(flat((0.05, -0.20), (0.35, -0.31), (0.75, -0.32), (1.10, -0.20), (1.16, 0.02), (1.02, 0.20), (0.78, 0.20), (0.55, 0.27), (0.30, 0.25), (0.05, 0.26)), 0.06, grey, left, low=white)
    for a, b, long in ((-0.12, -0.02, 0.52), (-0.02, 0.10, 0.50), (0.08, 0.24, 0.42)):     # dark feathers at the tip
        o, d = A((1.02, a, z(1.02))), A((1.0, b * 1.6, 0.05))
        d /= np.linalg.norm(d)
        w = A((-d[1], d[0], 0)) * 0.085
        fin([o - w, o + d * long * 0.6 - w, o + d * long - w * 0.3, o + d * long + w * 0.5, o + d * long * 0.6 + w, o + w], 0.03, tip, left)
    at = (0.17, 0.0, 0.08)
    return {"Body": (one, (0, 0, 0)), "WingL": (left, at), "WingR": (mirrored(left), (-at[0], *at[1:]))}, 1.0, {"water": "it flies: the origin is the middle of the body"}


# --- the funny little enemies ---

def planks(v, n, c):
    """Boards along a hull: darker seams by height, for points of a dense mesh."""
    return c


def shell_boat(sections, rows, colors, inside, heap, thick=0.09):
    """An open boat: sections = [(y, half width at the rail, z of the rail, z of the keel)], boards = rows of quads with hard edges; outer and inner skin."""
    m = len(sections)
    for s in (-1, 1):
        for side in (0, 1):       # outside, inside
            for k in range(rows):
                v, c = [], []
                for y, w, top, keel in sections:
                    for q in (k / rows, (k + 1) / rows):
                        a = q * math.pi / 2
                        x = max(w - thick * side * min(1, w * 3), 0.0) * math.sin(a) ** 0.75
                        z = keel + thick * side + (top - keel - thick * side) * (1 - math.cos(a)) ** 0.8
                        v.append((s * (x + 0.012 * (1 - 2 * side) * (q == k / rows and k > 0)), y, z))
                        c.append(lin(colors[k % len(colors)] if not side else inside) * (0.72 if q == k / rows else 1.0))
                f = [(i * 2, i * 2 + 2, i * 2 + 3, i * 2 + 1) for i in range(m - 1)]
                if (s > 0) == bool(side):
                    f = [q[::-1] for q in f]
                heap.faces(v, f, A(c), shade=0.35)
        rail = [(s * (w - thick * 0.4 * (w > 0.05)), y, top + 0.02) for y, w, top, _ in sections]
        heap.pieces(rope(rail, thick * 0.85, WOOD, m + 3, 4, (1, 0, 0.1)))


def pennant(at, long, tall, colors, heap, waves=0.06):
    """A flag that flies back (+Y) from its pole at (x, y, z), pointed; colors: from the pole to the tip."""
    n = 6
    v, c, f = [], [], []
    for i in range(n + 1):
        t = i / n
        for s in (-1, 1):
            v.append((at[0] + waves * math.sin(t * 5.0) * t ** 0.5, at[1] + long * t, at[2] + s * tall / 2 * (1 - t) ** 0.85 - 0.05 * t))
            c.append(lin(colors[min(int(t * len(colors)), len(colors) - 1)]))
        if i:
            f.append((2 * i - 2, 2 * i, 2 * i + 1, 2 * i - 1))
    for i, q in enumerate(f):      # hard stripes
        k = lin(colors[min(int((i + 0.5) / n * len(colors)), len(colors) - 1)])
        heap.faces([v[j] for j in q], [(0, 1, 2, 3)], [k] * 4, "paint_both")
    return heap


def gull_boat():
    """A rowing boat 4.4 m long with four gulls."""
    one = Heap()
    out = [(-2.15, 0.02, 0.98, -0.10), (-1.75, 0.52, 0.86, -0.42), (-1.1, 0.96, 0.74, -0.60), (-0.2, 1.16, 0.68, -0.66), (0.7, 1.12, 0.70, -0.64), (1.4, 0.92, 0.78, -0.54), (1.95, 0.62, 0.88, -0.36)]
    shell_boat(out, 4, ["#a9683a", "#b97843"], "#8a5530", one)
    y, w, top, keel = out[-1]     # the flat back
    fan = [(w * math.sin(a) ** 0.75 * s, y, keel + (top - keel) * (1 - math.cos(a)) ** 0.8) for s in (-1, 1) for a in (np.linspace(1, 0, 5) if s < 0 else np.linspace(0.25, 1, 4)) * math.pi / 2]
    one.faces(fan, [tuple(range(9))[::-1]], ["#a9683a"] * 9, "paint_both", flat=True, shade=0.3)
    one.pieces(rope([(0, -1.70, -0.62), (0, -2.05, -0.30), (0, -2.26, 0.35), (0, -2.30, 1.10)], 0.10, WOOD_DARK, 7, 5))
    floor = [(s * 0.86 * w, y, 0.10) for s in (-1, 1) for y, w, *_ in out]
    one.faces(floor, [(i, i + 1, 8 + i, 7 + i) for i in range(6)], ["#c98d53"] * 14, "paint_both", normals=[(0, 0, 1)] * 14)
    for y in (-0.75, 0.75):
        one.pieces(C_box((2.0, 0.34, 0.09), (0, y, 0.42), WOOD))
    one.pieces(rope([(0, 0.05, 0.0), (0, 0.05, 3.25)], [0.085, 0.065], "#9b6236", 2, 7), rope([(-0.62, 0.02, 2.22), (0.62, 0.02, 2.22)], 0.055, "#b97843", 2, 6, (0, 0, 1)))
    for s in (-1, 1):
        one.pieces(rope([(s * 0.35, 0.02, 2.22), (s * 0.95, 0.05, 0.75)], 0.018, ROPE, 2, 3, (0, 1, 0)))
    pennant((0, 0.10, 2.92), 1.05, 0.56, ["#3bb2d8", "#ffd23c", "#ee4f6c"], one)
    crew = Heap()
    up = turn(rx=-2.3)
    wave = turn(ry=-1.75)
    for (x, y, z, yaw), cloth, dotted, patch, poses in (((0.48, -1.10, 0.12, 0.35), "#2f8fd8", False, True, {}), ((-0.48, -1.10, 0.12, -0.35), RED, False, False, {"ArmR": turn(ry=1.9)}),
                                                       ((0.52, 0.42, 0.42, 0.7), RED, True, False, {"ArmL": wave}), ((-0.52, 0.42, 0.42, -0.6), "#ffc22e", False, True, {"ArmR": up @ turn(ry=0.4)})):
        crew.set(joined(C.gull(0.3, cloth, dotted, patch), poses), (x, z, -y), yaw, 1.0)
    oars = {}
    for s in (1, -1):
        h = Heap().pieces(rope([(s * 0.45, 0.35, 1.02), (s * 1.12, 0.15, 0.80), (s * 2.0, -0.12, 0.08)], [0.05, 0.05, 0.045], "#c98d53", 3, 5, (0, 1, 0)))
        d, w = unit_((s * 0.88, -0.27, -0.72)), A((0, 1.0, -0.375)) / 1.07
        o = A((s * 1.95, -0.10, 0.12))
        fin([o + d * x + w * y for x, y in ((0, -0.05), (0.15, -0.17), (0.75, -0.20), (0.82, 0), (0.75, 0.20), (0.15, 0.17), (0, 0.05))], 0.05, "#d09a5e", h)
        oars["OarL" if s > 0 else "OarR"] = (h, (s * 1.12, 0.15, 0.80))
    return {"Body": (one, (0, 0, 0)), **oars, "Crew": (crew, (0, 0, 0.1))}, 1.0, {}


def unit_(a):
    return A(a, float) / np.linalg.norm(a)


def C_box(size, at, color, rot=None):
    """A plain box as a piece."""
    x, y, z = A(size) / 2
    v = A([(sx * x, sy * y, sz * z) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)])
    quads = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    from football_keepers import Piece, paint_soft
    pts, t, n = [], [], []
    for q in quads:
        k = len(pts)
        nn = np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]])
        nn /= np.linalg.norm(nn)
        pts += [v[i] for i in q]
        n += [nn] * 4
        t += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
    return paint_soft(Piece(A(pts), A(t), A(n), color).moved(at, rot), None)


def ringed_log(a, b, r, heap, around=9, bark="#b0713c", cut_="#e6bd84"):
    """A log with its year rings at both ends."""
    a, b = A(a, float), A(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    s = np.cross(d, (0, 0, 1.0))
    s /= np.linalg.norm(s)
    u = np.cross(s, d)
    ring = [s * math.cos(t) + u * math.sin(t) for t in np.linspace(0, TAU, around + 1)[:-1]]
    v = [e + q * r for e in (a, (a + b) / 2, b) for q in ring]
    f = [(k * around + i, k * around + (i + 1) % around, (k + 1) * around + (i + 1) % around, (k + 1) * around + i) for k in range(2) for i in range(around)]
    if np.dot(np.cross(v[f[0][1]] - v[f[0][0]], v[f[0][2]] - v[f[0][0]]), ring[0]) < 0:
        f = [q[::-1] for q in f]
    heap.faces(v, f, A([lin(bark) * (1.0 if k % 2 else 0.86) for _ in range(3) for k in range(around)]), normals=ring * 3, shade=0.45)
    for end, way_ in ((a, -d), (b, d)):
        for q, color in ((0.98, cut_), (0.62, "#cf9a5e"), (0.42, cut_)):
            pts = [end + way_ * 0.012 * (3 - 2.5 * q) + r * q * (s * math.cos(t) + u * math.sin(t)) for t in np.linspace(0, TAU, around + 1)[:-1]]
            heap.faces(pts, [tuple(range(around))], [color] * around, "paint_both", normals=[way_] * around)


def walrus_raft():
    """A raft 4.6 m long with the walrus captain at his wheel."""
    one = Heap()
    for k in range(5):
        x = (k - 2) * 0.62
        ringed_log((x, -2.2 - 0.10 * (k % 2), 0.08), (x, 2.2 + 0.12 * ((k + 1) % 2), 0.08), 0.31, one, 8)
    for y in (-1.6, 1.6):
        for k in (-1, 1):
            path = [(-1.62, y + 0.06 * k, 0.05)] + [(x, y + 0.06 * k, 0.08 + (0.36 if i % 2 else 0.31)) for i, x in enumerate(np.linspace(-1.35, 1.35, 9))] + [(1.62, y + 0.06 * k, 0.05)]
            one.pieces(rope(path, 0.05, ROPE, 11, 4, (0, 1, 0)))
    one.pieces(C_box((0.30, 0.26, 1.15), (0, -1.30, 0.80), WOOD), C_box((0.42, 0.40, 0.12), (0, -1.30, 0.40), WOOD_DARK))
    c = A((0, -1.12, 1.30))
    ring = [c + 0.46 * A((math.cos(a), 0, math.sin(a))) for a in np.linspace(0, TAU, 15)[:-1]]
    one.pieces(rope(ring + ring[:2], 0.05, "#a9683a", 16, 5, (0, 1, 0)), ball(c, (0.12, 0.10, 0.12), WOOD_DARK, None, 8, 4))
    for k in range(4):
        d = A((math.cos(k * math.pi / 4 + 0.2), 0, math.sin(k * math.pi / 4 + 0.2)))
        one.pieces(rope([c - d * 0.66, c + d * 0.66], 0.034, "#c98d53", 2, 4, (0, 1, 0)))
    man = C.walrus(0.7, RED, True)
    heap = joined(man, {"ArmL": turn(rx=-1.25, rz=-0.35), "ArmR": turn(rx=-1.25, rz=0.35)})
    big = Heap().set(heap, (0, 0.36, -0.30), 0, 1.28)
    return {"Body": (one, (0, 0, 0)), "Captain": (big, (0, 0.30, 0.36))}, 1.0, {}


def crab_barrel():
    """A lying barrel 2.8 m long with a crab in its hatch."""
    one = Heap()
    r = lambda t: 0.80 + 0.26 * math.cos(t * 1.15)  # noqa: E731
    n = 16
    ts = (-1.42, -1.0, -0.45, 0, 0.45, 1.0, 1.42)
    for j in range(n):
        a0, a1 = TAU * j / n, TAU * (j + 1) / n
        v, c = [], []
        for t in ts:
            for a in (a0, a1):
                v.append((r(t) * math.sin(a), t, 0.32 + r(t) * math.cos(a)))
                c.append(lin("#b9763e" if j % 2 else "#a9672f") * (0.86 if a == a0 else 1.05))
        one.faces(v, [(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2) for i in range(6)], A(c), shade=0.35)
    for t, w in ((-1.25, 0.10), (-0.52, 0.09), (0.52, 0.09), (1.25, 0.10)):
        v = [((r(t + q) + 0.035) * math.sin(a), t + q, 0.32 + (r(t + q) + 0.035) * math.cos(a)) for q in (-w, w) for a in np.linspace(0, TAU, n + 1)]
        one.faces(v, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], ["#8a96a8"] * len(v), "paint_both", shade=0.45)
    for s in (-1, 1):
        y = s * 1.36
        rim = r(1.42)
        for k in range(6):       # boards of the lids
            x0, x1 = (-1 + k / 3) * rim * 0.93, (-1 + (k + 1) / 3) * rim * 0.93
            q = [(x, y, 0.32 + h * math.sqrt(max(0, (rim * 0.94) ** 2 - x * x))) for x, h in ((x0, -1), (x1, -1), ((x0 + x1) / 2, -1), (x1, 1), ((x0 + x1) / 2, 1), (x0, 1))]
            q = [q[0], q[2], q[1], q[3], q[4], q[5]]
            one.faces(q, [tuple(range(6))], ["#c98b4e" if k % 2 else "#bb7c41"] * 6, "paint_both", normals=[(0, s, 0)] * 6)
        ring = [(rim * 0.97 * math.sin(a), s * 1.42, 0.32 + rim * 0.97 * math.cos(a)) for a in np.linspace(0, TAU, n + 1)[:-1]]
        one.pieces(rope(ring + ring[:2], 0.065, "#a9672f", n + 2, 4, (0, 1, 0)))
    one.pieces(ball((0, -1.42, 0.05), (0.10, 0.07, 0.10), "#8a96a8", None, 8, 4))
    top = 0.32 + r(0)
    one.pieces(C_box((1.0, 0.95, 0.10), (0, -0.05, top - 0.045), WOOD_DARK), C_box((0.80, 0.75, 0.10), (0, -0.05, top - 0.03), "#3a2418"))
    one.pieces(rope([(0.05, 0.62, top - 0.1), (0.05, 0.86, top + 1.75)], [0.055, 0.045], "#9b6236", 2, 6))
    flag = Heap()
    pennant((0.05, 0.86, top + 1.42), 1.15, 0.62, ["#f58a2c"], flag, 0.05)
    for s in (-1, 1):             # a fish bone on both sides
        x = 0.085 + 0.022 * s
        flag.pieces(rope([(x, 1.08, top + 1.41), (x, 1.55, top + 1.38)], 0.014, "#ffffff", 2, 3))
        for y, h in ((1.24, 0.10), (1.34, 0.085), (1.44, 0.065)):
            flag.pieces(rope([(x, y, top + 1.40 - h), (x, y, top + 1.40 + h)], 0.012, "#ffffff", 2, 3))
        flag.faces([(x, 1.10, top + 1.50), (x, 1.10, top + 1.32), (x, 1.0, top + 1.41)], [(0, 1, 2)], ["#ffffff"] * 3, "paint_both")
        flag.faces([(x, 1.52, top + 1.38), (x, 1.66, top + 1.47), (x, 1.66, top + 1.29)], [(0, 1, 2)], ["#ffffff"] * 3, "paint_both")
    one_crab = C.crab(0.75)
    heap = joined(one_crab, {"ArmL": turn(rx=-2.5, rz=-0.1), "ArmR": turn(rx=-0.5)})
    big = Heap().set(heap, (0, top - 0.32, 0.05), 0, 1.12)
    return {"Body": (one, (0, 0, 0)), "Crab": (big, (0, -0.05, top)), "Flag0": (flag, (0.05, 0.86, top + 1.42))}, 1.0, {}


PINK, PINK_LIGHT, PINK_DARK = "#ee6d92", "#ffb9c8", "#c94a74"


def tentacle(points, radii, count=12, around=7, suck=True, first=0.35, inner=(0, 0, 1)):
    """An arm through points, with a pale inner side and suckers. inner: roughly where that side looks."""
    h = Heap()
    path = curve(points, count)
    side = np.cross(path[-1] - path[0], inner)
    if np.linalg.norm(side) < 1e-6:
        side = A((1.0, 0, 0))
    h.pieces(rope(points, radii, PINK, count, around, side, (PINK_LIGHT, 5, 7) if around == 7 else None))
    return h


def octopus_head(q=1.0, big_hat=True):
    """Head of the great octopus, 2 units tall over the water, with its hat."""
    f = melt(0.30, ell((0, 0.05, 1.18), (0.66, 0.60, 0.66)), cone((0, 0, 0.75), (0, 0, 0.15), 0.52, 0.60))
    one = Heap().pieces(body(f, (-1.0, -1.0, -0.7), (1.0, 1.0, 2.1), 0.10, 480, PINK, [], q), field=f, soft=[((s * 0.45, -0.44, 0.88), (0.12, 0.14, 0.08), "#ff93a6") for s in (-1, 1)] + [((-0.2, -0.45, 1.55), (0.3, 0.3, 0.2), "#ff9db4")])
    for s in (-1, 1):
        at = onto(f, [s * 0.255], [1.06], -1.4)[0]
        one.pieces(eye_at(at, slope(f, at[None])[0] * 0.5 + A((0, -0.5, 0)), 0.115, 1.4))
        one.pieces(rope(onto(f, [s * a for a in (0.17, 0.26, 0.35)], [1.32, 1.36, 1.32], -1.4), [0.008, 0.02, 0.008], PINK_DARK, 4, 4, (0, 0, 1)))
    grin(f, one, 0, 0.84, 0.23, 0.22, 0.25, 0.07, "#7a1c38", "#ff7f94", 0.012)
    one.set(dots(f, [(0.52, 0.1, 1.55, 0.07), (0.60, -0.05, 1.38, 0.05), (0.45, 0.3, 1.6, 0.05), (-0.52, 0.12, 1.5, 0.06), (-0.58, -0.08, 1.35, 0.045)], PINK_DARK, 0.008, 7))
    if big_hat:
        one.set(C.hat(0.60, "#7a4a2a", GOLD, 1.0, "buckle"), (0, 1.60, -0.05), 0, (1, 1, 1), None, 0.06)
    return one, f


def octopus():
    """6 m high with its hat."""
    one, f = octopus_head()
    # short thick roots of its arms round it, in the water
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2 + (0.35 if k in (0, 2) else -0.35)
        d = A((math.cos(a), math.sin(a), 0))
        one.pieces(rope([d * 0.35 + A((0, 0, 0.35)), d * 0.75 + A((0, 0, 0.12)), d * 1.0 + A((0, 0, -0.35))], [0.30, 0.24, 0.17], PINK, 5, 7, (-d[1], d[0], 0)))
    parts = {"Body": (one, (0, 0, 0))}
    for k, (s, front) in enumerate(((1, True), (-1, True), (1, False), (-1, False))):
        y = -0.42 if front else 0.38
        p = [(s * 0.42, y * 0.6, 0.22), (s * 0.85, y * 1.3, 0.05), (s * 1.25, y * 1.7, 0.20), (s * 1.48, y * 1.8, 0.62), (s * 1.62, y * 1.8, 0.95), (s * 1.86, y * 1.9, 1.02)] if front else \
            [(s * 0.40, y * 0.6, 0.30), (s * 0.80, y * 1.5, 0.15), (s * 1.12, y * 1.9, 0.52), (s * 1.18, y * 1.9, 1.02), (s * 1.06, y * 1.9, 1.38), (s * 1.24, y * 1.9, 1.62)]
        pts, r = curve(p, 14), np.interp(np.linspace(0, 1, 14), np.linspace(0, 1, 6), [0.27, 0.235, 0.185, 0.145, 0.10, 0.03])
        h = Heap().pieces(rope(pts, r, PINK, 14, 7, (0, 1, 0)))
        d = np.gradient(pts, axis=0)
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        for i in range(5, 13):    # suckers, on the side towards the front
            inn = A((-s * 0.25, -1.0, 0.0)) if front else A((s * 0.5, -1.0, 0))
            u = inn - d[i] * (inn @ d[i])
            u /= np.linalg.norm(u)
            w = np.cross(d[i], u)
            at = pts[i] + (u * 0.93 + w * 0.25 * (-1) ** i) * r[i]
            h.pieces(ball(at, (r[i] * 0.42, r[i] * 0.42, r[i] * 0.42), PINK_LIGHT, None, 6, 4))
        parts["Arm%d" % k] = (h, (s * 0.42, y * 0.6, 0.15))
    return parts, 2.42, {}


MAKERS = {f.__name__: f for f in (whale, dolphin, turtle, serpent, gull_fly, gull_boat, walrus_raft, crab_barrel, octopus)}


def measure(parts, size):
    v = np.concatenate([p[0] for heap, _ in parts.values() for ps in heap.parts.values() for p in ps]) * size
    return v.min(0), v.max(0)


if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    data = json.load(open(FILE)) if os.path.exists(FILE) else {}
    for one in names or MAKERS:
        reset()
        parts, size, more = MAKERS[one]()
        more = dict(more)
        nodes(parts, size, not more.pop("apart", False))
        save(one)
        low, high = measure(parts, size)
        data[one] = {"length": round(high[1] - low[1], 2), "width": round(high[0] - low[0], 2), "height": round(high[2], 2), "deep": round(-low[2], 2), **more}
        print("model   ", data[one])
    json.dump({k: data[k] for k in MAKERS if k in data}, open(FILE, "w"), indent="\t")
