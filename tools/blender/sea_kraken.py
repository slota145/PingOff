"""The Kraken (docs/references/sea_new_kraken.jpg), a huge friendly octopus: assets/models/sea/{kraken,kraken_arm,kraken_wave,figure_kraken}.glb.
Metres, the front is -Y (in the game +Z), z = 0 is the calm water. The arm stands straight up from (0, 0, 0), its inner side with the suckers looks to -Y;
the game bends it (assets/shaders/sea_arm.gdshader, sea_kraken_actor.gd). Usage: tools/blender/build.sh "sea_kraken.py [name ...]" """
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sea_crew as C  # noqa: E402
from football_keepers import grow, onto  # noqa: E402
from kart_soft import A, TAU, Heap, ball, cone, dots, ell, lathe, lin, melt, mix, rope, slope, star  # noqa: E402
from sea_creatures import eye_at, grin  # noqa: E402
from sea_crew import GOLD, body, nodes, save  # noqa: E402
from shapes import reset  # noqa: E402

PURPLE, LIGHT, DARK, LINE = "#cf92e6", "#ecc4f8", "#ad6fd0", "#4a2678"
PINK, SUCK, HOLE = "#f7a3ad", "#ee7f92", "#c9566f"
LONG = 17.0


def front(f, xs, zs):
    return onto(f, xs, zs, -2.4)


def head():
    """About 2.9 units over the water without the hat; the game has it 4.2 times as big."""
    f = melt(0.42, ell((0, 0.10, 1.98), (1.06, 0.98, 1.02)), cone((0, 0.02, 1.15), (0, 0, 0.45), 0.74, 0.80), cone((0, 0, 0.30), (0, 0, -0.4), 0.98, 1.25),
             *[cone((0.7 * math.cos(a), 0.7 * math.sin(a), 0.30), (1.45 * math.cos(a), 1.45 * math.sin(a), -0.12), 0.34, 0.30) for a in (TAU * (k + 0.5) / 8 for k in range(8))])
    one = Heap()
    soft = [((s * 0.66, -0.66, 1.42), (0.20, 0.25, 0.13), "#ff8fa0") for s in (-1, 1)] + [((-0.35, -0.6, 2.62), (0.55, 0.6, 0.42), LIGHT), ((0, 0.9, 1.6), (0.9, 0.6, 1.2), "#bb7fda")]
    one.pieces(body(f, (-2.1, -2.1, -0.75), (2.1, 2.1, 3.2), 0.135, 1500, PURPLE, []), field=f, soft=soft)
    one.set(dots(f, [(-0.50, -0.62, 2.62, 0.17), (-0.24, -0.72, 2.76, 0.08), (-0.72, -0.55, 2.36, 0.07)], "#e9d3ff", 0.014, 10))
    one.set(dots(f, [(0.80, -0.25, 2.55, 0.15), (0.95, -0.28, 2.27, 0.09), (0.78, 0.15, 2.75, 0.08), (-0.9, 0.3, 2.4, 0.13), (-0.98, 0.15, 2.1, 0.08), (0.9, 0.55, 2.2, 0.13), (-0.4, 0.95, 2.5, 0.15), (0.3, 1.0, 2.3, 0.1)], DARK, 0.012, 10))
    parts = {"Body": (one, (0, 0, 0))}

    def eyes(what):
        h = Heap()
        for s in (-1, 1):
            at = front(f, [s * 0.44], [1.80])[0]
            n = slope(f, at[None])[0] * 0.6 + A((0, -0.4, 0))
            if what != "Dizzy":
                h.pieces(eye_at(at, n, 0.225, 1.28, "#5a3a86", True))
            else:    # a spiral
                turns = np.linspace(0.25, 1, 26) * 2.6 * TAU
                r = turns / turns[-1] * 0.25
                h.pieces(rope(front(f, s * 0.44 + r * np.cos(turns) * s, 1.80 + r * np.sin(turns)), [0.022] * 26, LINE, 26, 4, (0, -1, 0)))
            rows = {"Open": ((0.24, 2.18), (0.42, 2.27), (0.58, 2.22)), "Mad": ((0.17, 1.99), (0.36, 2.10), (0.62, 2.28)), "Dizzy": ((0.24, 2.27), (0.42, 2.22), (0.60, 2.10))}[what]
            h.pieces(rope(front(f, [s * a for a, _ in rows], [b for _, b in rows]), [0.016, 0.045 if what == "Mad" else 0.032, 0.014], LINE, 8, 5, (0, 0, 1)))
        return h
    for what in ("Open", "Mad", "Dizzy"):
        parts["Eyes" + what] = (eyes(what), (0, 0, 0))
    small, big, tongue = Heap(), Heap(), Heap()
    grin(f, small, 0, 1.34, 0.25, 0.20, 0.22, 0.06, "#6a1838", "#ff7f8f", 0.014)
    grin(f, big, 0, 1.40, 0.38, 0.36, 0.22, 0.07, "#6a1838", "#ff7f8f", 0.014)
    tongue.pieces(rope(front(f, np.linspace(-0.28, 0.28, 7), 1.32 - 0.10 * np.cos(np.linspace(-1.2, 1.2, 7)) + 0.03 * np.sin(np.linspace(0, 9, 7))), [0.01, 0.026, 0.03, 0.03, 0.03, 0.026, 0.01], LINE, 12, 4, (0, 0, 1)))
    at = front(f, [0.12], [1.14])[0]
    tongue.pieces(ball(at + A((0, -0.03, 0)), (0.10, 0.07, 0.17), "#f2506a", None, 10, 7))
    for what, h in (("Smile", small), ("Laugh", big), ("Tongue", tongue)):
        parts["Mouth" + what] = (h, (0, 0, 0))
    # the hat sits on one side, with a feather
    hat = Heap().set(C.hat(0.56, "#33456e", "#f2b63c", 1.0, "none"), (0, 0, 0))
    hat.pieces(rope([(0.34, 0.1, 0.20), (0.66, 0.16, 0.62), (1.05, 0.2, 0.86)], [0.02, 0.015, 0.01], "#b59a78", 6, 4, (0, 1, 0)))
    n = 9
    t = np.linspace(0, 1, n)
    mid = A([(0.50 + 0.62 * k, 0.14 + 0.07 * k, 0.40 + 0.58 * k ** 0.8) for k in t])
    wide = 0.17 * np.sin(np.pi * np.clip(t * 0.85 + 0.12, 0, 1)) ** 0.7
    up, v, face = A((-0.66, 0.0, 0.75)), [], []
    for m, w in zip(mid, wide):
        v += [m + up * w, m + A((0, -0.02, 0)), m - up * w]
    for i in range(n - 1):
        for j in range(2):
            face.append((3 * i + j, 3 * i + j + 1, 3 * i + 4 + j, 3 * i + 3 + j))
    hat.faces(v, face, A([lin("#f3e6cf") if i % 3 != 1 else lin("#d8c19c") for i in range(3 * n)]), "paint_both", shade=0.3)
    parts["Hat"] = (Heap().set(hat, (0.30, 2.80, -0.02), 0, 0.82, None, 0.05, 0.26), (0.30, 0.02, 2.80))
    # a thick cap of snow with drips
    top = melt(0.2, grow(f, 0.10), ell((0, 0.1, 2.75), (0.85, 0.80, 0.42)))

    def edge(p):
        a = np.arctan2(p[:, 0], -p[:, 1])
        return 2.36 - 0.20 * np.maximum(0, np.cos(a * 7 + 0.6)) ** 2 - 0.16 * np.maximum(0, np.cos(a * 4 + 2.0)) ** 3 - p[:, 2]
    cap = Heap().pieces(body(lambda p: np.maximum(top(p), edge(p) * 0.8), (-1.5, -1.5, 1.7), (1.5, 1.6, 3.5), 0.10, 900, "#f6fbff", [(lambda p: -edge(p) - 0.07, "#cfe6fa")]), field=top)
    parts["Snow"] = (cap, (0, 0.1, 2.3))
    ring = Heap()
    for k in range(5):
        a = TAU * k / 5
        ring.set(star(0.20 if k % 2 == 0 else 0.15, "#ffc928", "#fff0a0", "paint"), (1.45 * math.cos(a), 0.07 * math.sin(3 * a), -1.45 * math.sin(a)), a + math.pi / 2)
    parts["Stars"] = (moved_up(ring, 3.35), (0, 0, 3.35))
    return parts, 4.2


def moved_up(h, z):
    return C.moved(h, (0, 0, z))


def width(t):
    """How thick the arm is at t = 0..1 of its length."""
    return np.interp(t, [0, 0.25, 0.5, 0.75, 0.92, 1.0], [1.45, 1.18, 0.90, 0.60, 0.38, 0.30])


def arm():
    h = Heap()
    rows, around = 24, 12
    v, c = [], []
    for k in range(rows):
        t = k / (rows - 1)
        r = width(t)
        for i in range(around):
            a = TAU * i / around           # 0 = the inner side
            flat = 0.84 if abs(math.sin(a / 2)) < 0.5 else 1.0
            v.append((r * math.sin(a), -r * math.cos(a) * flat, t * (LONG - 0.3)))
            c.append(lin(PINK) if i in (0, 1, around - 1) else mix(PURPLE, DARK, 0.35 * (i in (6, 7, 8))))
    f = [(k * around + i, k * around + (i + 1) % around, (k + 1) * around + (i + 1) % around, (k + 1) * around + i) for k in range(rows - 1) for i in range(around)]
    # the pink ends with a hard edge: two skins
    pink = [q for q in f if (q[0] % around) in (0, 1, around - 1, around - 2)]
    rest = [q for q in f if q not in pink]
    v = A(v)
    n = np.stack([v[:, 0], v[:, 1] * 1.1, np.full(len(v), 0.06)], 1)
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    h.faces(v, pink, A([lin(PINK)] * len(v)), normals=n, shade=0.3)
    h.faces(v, rest, A([mix(PURPLE, LIGHT, 0.25 * max(0.0, 1 - abs(i % around - 4) / 2.0) + 0.0) if True else 0 for i in range(len(v))]), normals=n, shade=0.3)
    h.pieces(ball((0, 0, LONG - 0.32), (0.30, 0.28, 0.32), PURPLE, None, 12, 7))
    z, k = 0.9, 0
    while z < LONG - 1.0:                  # suckers in two rows
        r = float(width(z / LONG))
        q = r * 0.37
        for s in (-1, 1):
            at = A((s * r * 0.42, -r * 0.80, z + 0.3 * q * s))
            turned = C_turn(s * 0.42)
            h.pieces(ball(at, (q, q * 0.45, q), SUCK, turned, 8, 4))
            h.pieces(ball(at + turned @ A((0, -q * 0.30, 0)), (q * 0.52, q * 0.24, q * 0.58), HOLE, turned, 7, 3))
        z += q * 2.9
        k += 1
    return {"Arm": (h, (0, 0, 0))}, 1.0


def C_turn(rz):
    from football_keepers import turn
    return turn(rz=rz)


def wave():
    """A wall of water round the middle: radius 1, about 0.1 thick; the game makes it bigger."""
    profile = [(0.86, -0.3), (0.90, 0.30), (0.95, 0.78), (1.02, 1.0), (1.045, 0.86), (1.01, 0.62), (1.03, 0.2), (1.06, -0.3)]
    colors = ["#2f9fc4", "#4fc3d8", "#a8ecf2", "#ffffff", "#ffffff", "#d3f6fa", "#57c5da", "#2f9fc4"]
    h = Heap().set(lathe(profile, colors, 64, lambda a, k: 1.0 + 0.012 * math.sin(a * 9) * (k in (2, 3, 4)), "paint_both", 0.4))
    return {"Wave": (h, (0, 0, 0))}, 1.0


def figure():
    """The same in wood and paint for the bow of a ship: a present after the first high five."""
    parts, _ = head()
    h = Heap()
    for name in ("Body", "EyesOpen", "MouthLaugh", "Hat"):
        h.set(parts[name][0], (0, -0.55, 0))
    for s in (-1, 1):
        h.pieces(rope([(s * 0.9, -0.7, -0.45), (s * 1.55, -1.2, -0.35), (s * 1.75, -1.35, 0.35), (s * 1.45, -1.45, 0.75), (s * 1.2, -1.35, 0.62)], [0.34, 0.28, 0.20, 0.13, 0.06], PURPLE, 14, 8, (0, 1, 0)))
    return {"Figure": (Heap().set(h, size=0.52), (0, 0, 0))}, 1.0


MAKERS = {"kraken": head, "kraken_arm": arm, "kraken_wave": wave, "figure_kraken": figure}

if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for one in names or MAKERS:
        reset()
        parts, size = MAKERS[one]()
        nodes(parts, size)
        save(one)
