"""The ball of the football game (docs/references/football_things.jpg: ice panels and orange fish) and its bodies for the super shots
(football_shots.jpg) -> assets/models/football/ball.glb and ball_<comet, ice, snow, fish, ghost>.glb. Radius 0.33 round (0, 0, 0), vertex colours, one
material. ball_ice is only the shell of crystal round the usual ball (Shell: clear, Edges: solid). ball_fish looks to the front and has a Tail to wag.
Everything else: scripts/world/football/football_ball.gd. Usage: tools/blender/build.sh "football_ball.py [ball comet ice snow fish ghost]" """
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from football_keepers import A, Piece, ball, cone, ell, grow, make, melt, onto, paint_soft, rope, skin, slope, sticker, turn  # noqa: E402
from shapes import OUT, export, linear, reset  # noqa: E402

R = 0.33
GOLD = (1 + 5 ** 0.5) / 2


def unit(p):
    p = A(p, float)
    return p / np.linalg.norm(p, axis=-1, keepdims=True)


# a corner of the icosahedron looks to the front
POINTS = unit([(0, a, b * GOLD) for a in (-1, 1) for b in (-1, 1)] + [(a, b * GOLD, 0) for a in (-1, 1) for b in (-1, 1)] + [(b * GOLD, 0, a) for a in (-1, 1) for b in (-1, 1)])
NEAR = np.argsort(-(POINTS @ POINTS.T), axis=1)[:, 1:6]
SIDES = sorted({tuple(sorted((i, j, k))) for i in range(12) for j in NEAR[i] for k in NEAR[i] if j != k and k in NEAR[j]})


def flat(v, t, c):
    """Triangles with soft colours: v on or near a ball; c per corner."""
    v, t, c = A(v, float), A(t), A(c, float)
    n = unit(v)
    facing = np.einsum("ij,ij->i", np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]), n[t].mean(1))
    t[facing < 0] = t[facing < 0][:, ::-1]
    p = Piece(v, t, n, np.ones((len(t), 3)))
    p.soft = []
    p.shade = c
    return p


def panel(corners, middle, edge, groove):
    """A panel of the ball between corners on the sphere: light in the middle, with a dark groove round it."""
    k = len(corners)
    c = unit(corners.mean(0))
    ring = np.concatenate([[corners[i], unit(corners[i] + corners[(i + 1) % k])] for i in range(k)])
    inset = 0.017 / np.linalg.norm(corners[0] - c) / R
    v = [c * R] + [unit(c * 0.55 + p * 0.45) * R for p in corners] + [unit(p * (1 - inset) + c * inset) * R for p in ring] + [unit(p) * R * 0.975 for p in ring]
    c0, c1, c2 = (A(linear(x)) for x in (middle, edge, groove))
    color = [c0] + [c0 * 0.7 + c1 * 0.3] * k + [c1] * 2 * k
    t, tc = [], []
    for i in range(k):
        j = (i + 1) % k
        a, b, d = 1 + k + 2 * i, 1 + k + 2 * i + 1, 1 + k + (2 * i + 2) % (2 * k)
        t += [(0, 1 + i, 1 + j), (1 + i, a, b), (1 + i, b, 1 + j), (1 + j, b, d)]
    out = [flat(v[:1 + 3 * k], t, color)]
    gv, gt = v[1 + k:], []
    for i in range(2 * k):
        j = (i + 1) % (2 * k)
        gt += [(i, j, 2 * k + j), (i, 2 * k + j, 2 * k + i)]
    out.append(flat(gv, gt, [c2] * len(gv)))
    return out


def fish_on(at, spin, size, color="#ff8a12"):
    """A flat little fish laid on the ball."""
    at = unit(at)
    x = unit(np.cross(at, (0.2, 0.3, 1.0)))
    y = np.cross(at, x)
    x, y = x * math.cos(spin) + y * math.sin(spin), y * math.cos(spin) - x * math.sin(spin)
    a = np.linspace(0, 2 * np.pi, 10, endpoint=False)
    body = [(0.12 + 0.62 * math.cos(q), 0.40 * math.sin(q) * (1 + 0.25 * math.cos(q))) for q in a]
    pts = [(0.12, 0.0), *body, (-0.38, 0.0), (-0.98, 0.44), (-0.80, 0.0), (-0.98, -0.44)]
    t = [(0, 1 + i, 1 + (i + 1) % 10) for i in range(10)] + [(11, 12, 13), (11, 13, 14)]
    v = [unit(at * R + (x * p + y * q) * size) * (R + 0.003) for p, q in pts]
    eye = [(0.44 + 0.085 * math.cos(q), 0.10 + 0.085 * math.sin(q)) for q in a[::2]]
    v2 = [unit(at * R + (x * p + y * q) * size) * (R + 0.006) for p, q in eye]
    c = A(linear(color))
    return [flat(v, t, [c * 1.0] * 11 + [c * A((0.9, 0.62, 0.5))] * 4), flat(v2, [(0, i, i + 1) for i in range(1, 4)], [linear("#3a1a08")] * 5)]


def football(white=("#ffffff", "#dcebfa"), blue=("#5cc0fb", "#1c7fe0"), groove="#1a5cb0", fish="#ff8a12"):
    parts = []
    for i in range(12):
        around = [unit(POINTS[i] * 2 + POINTS[j]) for j in NEAR[i]]
        ax = unit(around[0] - POINTS[i] * (around[0] @ POINTS[i]))
        ay = np.cross(POINTS[i], ax)
        around.sort(key=lambda q: math.atan2(q @ ay, q @ ax))
        parts += panel(A(around), *blue, groove)
    for n, (i, j, k) in enumerate(SIDES):
        a, b, c = POINTS[i], POINTS[j], POINTS[k]
        parts += panel(unit(A([2 * a + b, a + 2 * b, 2 * b + c, b + 2 * c, 2 * c + a, c + 2 * a])), *white, groove)
        if fish:
            parts += fish_on(a + b + c, n * 1.9, 0.090, fish)
    return parts


def cute_face(f, ink, mouth, tongue, blush, size=1.0, up=0.03):
    """Two eyes and a laughing mouth on the front of a ball."""
    parts = []
    for s in (-1, 1):
        at = onto(f, [0.105 * s * size], [up + 0.045])[0]
        n = slope(f, at[None])[0]
        rot = turn(rz=math.atan2(n[0], -n[1])) @ turn(rx=-math.asin(n[2]))
        shine = lambda p: np.where(p[:, 1] < 0, np.hypot((p[:, 0] + 0.010) / 0.015, (p[:, 2] - 0.024) / 0.018) - 1, 1.0) * 0.015  # noqa: E731
        parts.append(paint_soft(ball(at, (0.040 * size, 0.018, 0.058 * size), ink, rot, 12, 8, [(shine, "#ffffff")]), None))
        parts.append(paint_soft(sticker(f, lambda x, z, s=s: (np.hypot((x - 0.185 * s * size) / 0.045, (z - up + 0.035) / 0.026) - 1) * 0.03,
                                        (0.185 * s * size - 0.05, 0.185 * s * size + 0.05, up - 0.065, up - 0.005), 0.025, [(None, blush)], 0.004), None))
    parts.append(paint_soft(sticker(f, lambda x, z: np.maximum(np.hypot(x / 0.075, (z - up + 0.025) / 0.082) - 1, (z - up + 0.028 - 2.0 * x * x) / 0.08) * 0.08,
                                    (-0.09, 0.09, up - 0.12, up + 0.01), 0.022, [(None, mouth), (lambda x, z: (np.hypot(x / 0.05, (z - up + 0.105) / 0.035) - 1) * 0.03, tongue)], 0.006), None))
    return parts


def build_ball():
    make("Ball", football(), rot=(0, 0, 0))


def comet():
    round_ = ell((0, 0, 0), (R, R, R))
    turned = [p.moved((0, 0, 0), turn(rx=-0.52)) for p in football(("#fff8dc", "#ffe29a"), ("#ffa53a", "#e0641a"), "#e07a1e", None)]
    make("Ball", turned + cute_face(round_, "#3a1206", "#7a1c10", "#ff7a5c", "#ff8a4a", 1.25), rot=(0, 0, 0))


def ice():
    rng = np.random.default_rng(4)
    v = POINTS @ turn(0.3, 0.2, 0.1).T * 0.475 * rng.uniform(0.93, 1.07, (12, 1))
    tris = A(SIDES)
    points, colors, t = [], [], []
    for n, one in enumerate(tris):
        k = 0.5 + 0.5 * unit(v[one].mean(0))[2]
        color = A(linear("#58b8f2")) * (1 - k) + A(linear("#d8f6ff")) * k
        t.append((len(points), len(points) + 1, len(points) + 2))
        points += list(v[one])
        colors += [color * (0.86 + 0.14 * ((n * 7) % 3))] * 3
    shell = flat(points, t, colors)
    for one in shell.t:
        shell.n[one] = unit(np.cross(shell.v[one[1]] - shell.v[one[0]], shell.v[one[2]] - shell.v[one[0]]))
    make("Shell", [shell], rot=(0, 0, 0))
    edges = sorted({tuple(sorted((i, j))) for i, j, k in SIDES} | {tuple(sorted((j, k))) for i, j, k in SIDES} | {tuple(sorted((i, k))) for i, j, k in SIDES})
    parts = [paint_soft(rope([v[a], v[b]], 0.0150, "#2f98e6", 2, 4, unit(np.cross(v[a], v[b]))), None) for a, b in edges]
    make("Edges", parts, rot=(0, 0, 0))


def snow():
    rng = np.random.default_rng(7)
    lumps = [ell(unit(q) * R * 0.96, (k, k, k)) for q, k in zip(POINTS @ turn(0.4, 0.9, 0).T + rng.normal(size=(12, 3)) * 0.12, rng.uniform(0.10, 0.145, 12))]
    f = melt(0.09, ell((0, 0, 0), (R, R, R)), *lumps)
    spots = lambda p: 0.930 - (unit(p) @ POINTS.T).max(1)  # noqa: E731
    parts = [skin(f, (-0.5,) * 3, (0.5,) * 3, 0.030, 1500, "#ffffff", [(spots, "#6fa6dc")])]
    make("Ball", [paint_soft(p, f) for p in parts], rot=(0, 0, 0))


def fish():
    body = melt(0.12, ell((0, 0, 0), (0.30, R + 0.03, 0.325)), cone((0, 0.2, 0), (0, 0.40, 0), 0.17, 0.07))
    line = lambda p: p[:, 1] + 0.035 + 1.2 * p[:, 2] ** 2 - 0.02  # noqa: E731
    spots = lambda p: 0.885 - (unit(p) @ (POINTS @ turn(0.5, 0.0, 0.0).T).T).max(1)  # noqa: E731
    parts = [skin(body, (-0.5, -0.5, -0.5), (0.5, 0.6, 0.5), 0.034, 900, "#ffffff", [
        (spots, "#2f8fe8"), (line, "#ff8f1c"), (lambda p: 0.37 - p[:, 1], "#ff8f1c")])]
    parts[0] = paint_soft(parts[0], body, [((0, -0.1, -0.30), (0.25, 0.25, 0.12), "#ffd28a")])
    for s in (-1, 1):
        at = onto(body, [0.125 * s], [0.085])[0]
        n = slope(body, at[None])[0]
        rot = turn(rz=math.atan2(n[0], -n[1])) @ turn(rx=-math.asin(n[2]))

        def disc(cx, cz, r):
            return lambda p: np.where(p[:, 1] < 0, np.hypot(p[:, 0] - cx, p[:, 2] - cz) - r, 1.0)
        parts.append(paint_soft(ball(at, (0.070, 0.030, 0.082), "#ffffff", rot, 14, 9, [(disc(-0.008 * s, 0, 0.044), "#1c1010"), (disc(-0.022 * s, 0.022, 0.016), "#ffffff")]), None))
    parts.append(paint_soft(sticker(body, lambda x, z: np.maximum(np.hypot(x / 0.150, (z + 0.030) / 0.150) - 1, (z + 0.035 - 1.6 * x * x) / 0.15) * 0.15, (-0.16, 0.16, -0.19, 0.03), 0.030,
                                    [(None, "#7a1420"), (lambda x, z: (np.hypot(x / 0.09, (z + 0.165) / 0.06) - 1) * 0.06, "#ff7a78")], 0.007), None))

    def fin(at, size, rot, target=130):
        """A flat fin with a darker, wavy edge; at = where it grows out, it reaches along its own +Z."""
        n = 3

        def lobed(p):
            a = np.arctan2(p[:, 1], p[:, 2] + 0.3 * size[2])
            return p / (1 + 0.10 * np.cos(a * 4 * n))[:, None]
        g = ell((0, 0, size[2] * 0.75), (size[0], size[1], size[2]))
        f = lambda p: g(lobed(p)) * 0.8  # noqa: E731
        inner = lambda p: 0.72 - np.hypot(p[:, 1] / size[1], (p[:, 2] - size[2] * 0.6) / size[2])  # noqa: E731
        box = A((size[0] + 0.05, size[1] * 1.3 + 0.03, 0))
        return paint_soft(skin(f, -box - A((0, 0, size[2] * 0.6)), box + A((0, 0, size[2] * 2.1)), 0.018, target, "#ffb03a", [(lambda p: 0.1 * inner(p), "#e8620c")]).moved(at, rot), None)
    parts.append(fin((0, 0.06, 0.24), (0.030, 0.17, 0.15), turn(rx=-0.35)))
    for s in (-1, 1):
        parts.append(fin((0.24 * s, 0.04, -0.07), (0.028, 0.11, 0.13), turn(ry=1.75 * s) @ turn(rx=-0.6)))
        parts.append(fin((0.12 * s, 0.06, -0.24), (0.026, 0.09, 0.09), turn(ry=2.75 * s) @ turn(rx=-0.5)))
    make("Ball", parts, rot=(0, 0, 0))
    tail = [fin((0, 0.36, 0.0), (0.030, 0.12, 0.20), turn(rx=-0.95), 170), fin((0, 0.36, 0.0), (0.030, 0.11, 0.18), turn(rx=-2.25), 170)]
    make("Tail", tail, (0, 0.38, 0))


def ghost():
    body = melt(0.05, ell((0, 0, 0), (R, R, R)), *[cone((0.28 * s, -0.04, -0.02), (0.47 * s, -0.08, 0.10), 0.085, 0.062) for s in (-1, 1)])
    spots = lambda p: 0.915 - (unit(p) @ (POINTS @ turn(-0.52, 0.0, 0.0).T).T).max(1) + 10.0 * (np.abs(p[:, 0]) > 0.31)  # noqa: E731
    parts = [paint_soft(skin(body, (-0.6, -0.5, -0.5), (0.6, 0.5, 0.5), 0.034, 1000, "#f2ffff", [(spots, "#9be4ea")]), None)]
    make("Ball", parts + cute_face(body, "#0f4d66", "#17647c", "#7fe0e6", "#6fd3e4", 1.3), rot=(0, 0, 0))


if __name__ == "__main__":
    os.makedirs(os.path.join(OUT, "football"), exist_ok=True)
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for name in names or ("ball", "comet", "ice", "snow", "fish", "ghost"):
        reset()
        {"ball": build_ball, "comet": comet, "ice": ice, "snow": snow, "fish": fish, "ghost": ghost}[name]()
        export("football/ball" + ("" if name == "ball" else "_" + name))
