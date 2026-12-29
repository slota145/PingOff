"""The arena in the crater of the dinosaurs (docs/references/kart_arenas.jpg, below on the left): a small friendly volcano in the middle, skeletons one can drive through,
mounds of sand, walls of stones, logs and bones round it, palms and rocks with caves outside. The kit and the rules: kart_arena.py. Plants and bones: kart_beasts.py.
Usage: tools/blender/build.sh "kart_arena.py dino" """
import math
import random

import numpy as np

import kart_beasts as beasts
from kart_arena import A, TAU, Arena, Heap, ball, block, bow, hills, lathe, lin, lump, mix, polar, ring, rise, rope, sky, smooth, there, waves
from kart_soft import cone, ell, melt, node, skin

SAND, SAND_LIGHT, SAND_DARK = "#f0cd90", "#fbe3b2", "#cf9f60"
BARK, BARK_DARK, CUT = "#93643f", "#64412c", "#e6bd84"
GREEN, GREEN_DARK = "#86c64e", "#4f9a42"
STONE, STONE_DARK = "#b3a698", "#7c7168"
CLIFF, CLIFF_LIGHT, CLIFF_DARK = "#d6945c", "#efb87c", "#a5643f"
RIBS = (-36.5, 143.5)
RAMPS = (36, 103, 216, 283)
WALLS = (70, 250)
ROCKS = (2, 182)


def height(x, z):
    r = np.hypot(x, z)
    return 0.5 * smooth(48.5, 57, r) * (1 + 0.6 * waves(x, z, 2, 5))


def colour(x, z, y, n):
    r, a = np.hypot(x, z), np.arctan2(x, z)
    way = r + 1.6 * np.sin(a * 2 + 1) + 1.0 * np.sin(a * 5 + 2)
    tracks = smooth(0.35, 1.0, np.sin(way * 1.0))
    c = mix(SAND_LIGHT, SAND_DARK, 0.20 + 0.42 * tracks * smooth(14, 19, r) * (1 - smooth(42, 46, r)) + 0.12 * waves(x, z, 4, 4) + 0.25 * smooth(43, 46, r))
    foot = smooth(0.0, 0.3, 1 - np.abs(r - 11.5) / 1.6)
    c = c * (1 - 0.16 * foot)[:, None]
    green = smooth(-0.05, 0.25, smooth(46.5, 53, r) - 0.45 + 0.5 * waves(x, z, 7, 5)) * smooth(46.2, 47.5, r)
    return c * (1 - green[:, None]) + mix(GREEN_DARK, GREEN, 0.55 + 0.4 * waves(x, z, 9, 3)) * green[:, None]


# --- the volcano ---

def volcano(arena):
    waves_ = ((5, 0.3, 1.0), (9, 1.8, 0.5))
    prof = [(9.6, -0.2), (7.9, 1.6), (6.5, 4.2), (5.2, 7.4), (4.2, 10.2), (3.75, 11.9), (3.1, 11.9), (2.7, 10.9)]
    around = 30
    wob = lambda a, k: 1 + 0.07 * sum(w * math.sin(m * a + p + k * 0.15) for m, p, w in waves_) * (1.0 if k < 5 else 0.5)  # noqa: E731
    v, c, f = [], [], []
    for k, (r, z) in enumerate(prof):
        for i in range(around):
            a = TAU * i / around
            q = r * wob(a, k)
            v.append((q * math.cos(a), q * math.sin(a), z + (0.45 * math.sin(5 * a + 1) if 4 < k < 7 else 0)))
            col = mix("#7c5c52", "#a5806c", 0.45 + 4.5 * (wob(a, k) - 1) + 0.25 * math.cos(a + 2.2))
            col = mix(col, SAND_DARK, 0.75 * float(1 - smooth(0, 2.2, z)))
            col = mix(col, "#ff7a30", 0.85 * float(smooth(10.6, 11.7, z)))
            c.append(col)
    for k in range(len(prof) - 1):
        f += [(k * around + i, k * around + (i + 1) % around, (k + 1) * around + (i + 1) % around, (k + 1) * around + i) for i in range(around)]
    h = Heap().faces(v, f, A(c), "paint_both", shade=0.30)
    lake = [(0, 0, 11.35)] + [(2.95 * math.cos(TAU * i / 16), 2.95 * math.sin(TAU * i / 16), 11.15) for i in range(16)]
    h.faces(lake, [(0, 1 + i, 1 + (i + 1) % 16) for i in range(16)], ["#fff3a0"] + ["#ffb03a"] * 16, "glow")

    v, c, f = [], [], []        # the collar of lava round the top, its lower edge drips
    n = 40
    for i in range(n):
        a = TAU * i / n
        drip = 1.1 + 0.75 * math.sin(a * 7 + 1) * math.sin(a * 3)
        for z, out, tone in ((11.85 - drip, 0.10, "#f0561e"), (11.4 - drip * 0.4, 0.22, "#ff8a2a"), (11.95, 0.18, "#ffc040"), (11.9, -0.75, "#ffd850")):
            q = float(np.interp(z, [p[1] for p in prof[:6]], [p[0] * wob(a, k) for k, p in enumerate(prof[:6])])) + out
            v.append((q * math.cos(a), q * math.sin(a), z + 0.45 * math.sin(5 * a + 1)))
            c.append(lin(tone))
        m = (i + 1) % n
        f += [(i * 4 + j, m * 4 + j, m * 4 + j + 1, i * 4 + j + 1) for j in range(3)]
    h.faces(v, f, A(c), "glow")

    def on(a, z):
        return float(np.interp(z, [q[1] for q in prof[:6]], [q[0] * wob(a, k) for k, q in enumerate(prof[:6])]))
    for n, (a0, low, w) in enumerate(((-1.35, 1.6, 1.0), (-0.5, 5.4, 0.8), (0.45, 3.2, 0.9), (1.35, 5.8, 0.75), (2.3, 2.4, 1.0), (3.2, 5.0, 0.8), (4.05, 3.4, 0.85), (-2.0, 6.6, 0.7))):
        v, c, f = [], [], []
        rows = 10
        for i in range(rows):
            t = i / (rows - 1)
            z = 12.2 - (12.2 - low) * t
            a = a0 + 0.13 * math.sin(t * 6 + n * 2) * t
            half = 0.50 * w * (1.5 - 0.7 * t + 0.28 * math.sin(t * 9 + n)) * (1.0 if i < rows - 1 else 0.45)
            for q in (-1, -0.45, 0.45, 1):
                r = on(a, min(z, 11.8))
                b = a + q * half / r
                rr = on(b, min(z, 11.8)) + (0.20 if abs(q) < 0.9 else -0.10)
                v.append((rr * math.cos(b), rr * math.sin(b), z + (0.12 if abs(q) < 0.9 else 0)))
                c.append(mix("#ffd23c" if abs(q) < 0.9 else "#ff7a26", "#f2521e", t * 0.6))
            if i:
                f += [((i - 1) * 4 + q, (i - 1) * 4 + q + 1, i * 4 + q + 1, i * 4 + q) for q in range(3)]
        h.faces(v, f, A(c), "glow")
    # bushes and stones at its foot
    for k in range(13):
        a = TAU * k / 13 + 0.12
        x, z = 8.9 * math.sin(a), 8.9 * math.cos(a)
        if k % 3 == 1:
            h.set(lump((1.5, 1.2, 1.25), STONE, STONE_DARK, k, 8, 4, 0.12, flat=True), (x, -0.1, z), k)
        else:
            h.set(beasts.bush(k, "#7cc044", "#3a7d38"), (x, -0.15, z), k, 0.95 + 0.2 * math.sin(k * 3))
        if k % 3 == 0:
            h.set(beasts.fern(k, 1.9, 5, 3), (x * 1.02, 0, z * 1.02), k)
    arena.set(h, (0, 0, 0), part=4)
    arena.disc(0, 0, 10.0, 12.0, "volcano", 0.45)
    # smoke: soft balls that drift to the right
    puffs = Heap()
    for x, y, z, r in ((0, 0, 1.0, 1.5), (0.8, 0.3, 2.9, 1.9), (-0.5, -0.3, 3.8, 1.6), (1.7, 0, 5.4, 2.3), (0.5, 0.5, 6.3, 2.0), (3.6, 0, 7.7, 2.6), (2.0, 0.4, 8.9, 2.2), (6.0, 0, 9.7, 2.6), (4.7, 0.4, 11.2, 2.2), (8.6, 0, 11.4, 2.2), (10.8, 0, 12.6, 1.5)):
        b = ball((x, y, z), (r, r, r * 0.9), "#fbf3e4", None, 10, 6)
        k = smooth(-2, 7, b.v[:, 2])[:, None]
        b.shade = np.ones_like(b.v)
        b.soft = [((0.30 + 0.45 * (1 - k)) * (0.5 - 0.5 * b.n[:, 2:]), lin("#f0a868")), (0.35 * k * (0.5 - 0.5 * b.n[:, 2:]), lin("#c9b4b0"))]
        puffs.pieces(b, kind="glow")
    node("BobSmoke", puffs, (0, 12.0, 0))


# --- bones ---

def bone(a, b, r, knob=1.5):
    return beasts.bone(a, b, r, knob, 4, 6)


def skull():
    """The friendly head of the skeleton, 2.3 units long, front -Y: big round eyes, a smile with little teeth."""
    f = melt(0.14, ell((0, 0.12, 0.72), (0.46, 0.48, 0.46)), ell((0, -0.45, 0.60), (0.36, 0.62, 0.32)), ell((0, -0.88, 0.58), (0.32, 0.30, 0.28)), *[ell((s * 0.30, 0.00, 0.90), (0.17, 0.24, 0.16)) for s in (-1, 1)])
    h = Heap().pieces(skin(f, (-0.7, -1.4, 0.15), (0.7, 0.8, 1.25), 0.07, 400, beasts.BONE), field=f)
    jaw = melt(0.08, *[cone((s * 0.32, 0.22, 0.30), (s * 0.20, -0.92, 0.10), 0.12, 0.10) for s in (-1, 1)], ell((0, -0.94, 0.10), (0.24, 0.16, 0.11)))
    h.pieces(skin(jaw, (-0.5, -1.2, -0.1), (0.5, 0.5, 0.55), 0.07, 110, beasts.BONE), field=jaw)
    for s in (-1, 1):
        for at, size in (((s * 0.375, -0.20, 0.80), (0.13, 0.15, 0.17)), ((s * 0.13, -1.14, 0.68), (0.055, 0.05, 0.05)), ((s * 0.33, -0.62, 0.68), (0.06, 0.11, 0.06))):
            h.pieces(ball(at, size, "#5e463a", None, 8, 6))
        for i in range(4):
            h.pieces(ball((s * (0.20 + 0.03 * i), -1.0 + 0.22 * i, 0.32), (0.05, 0.05, 0.10), "#fffaf0", None, 4, 3))
    return h


def ribs(arena, angle, k):
    """A long rib cage: one drives through between the ribs, whose feet stand in banks of sand; the skull lies beside its entrance."""
    x, z = polar(angle, 30.4)
    yaw = math.radians(angle + 90)
    wide, high, half = 5.0, 6.7, 4.6
    h = Heap()
    for i in range(5):
        v = -half + 0.5 + (2 * half - 1.0) * i / 4
        q = 1.0 - 0.05 * abs(i - 1.5)
        for s in (-1, 1):
            pts = [(s * wide, -v, -0.3), (s * wide * 1.10, -v + 0.1, high * 0.34 * q), (s * wide * 0.92, -v + 0.2, high * 0.68 * q), (s * wide * 0.52, -v + 0.25, high * 0.92 * q), (0, -v + 0.25, high * q)]
            h.pieces(rope(pts, [0.40, 0.36, 0.34, 0.32, 0.36], beasts.BONE, 9, 7, (0, 1, 0)))
        h.pieces(ball((0, -v + 0.25, high * q + 0.15), (0.62, 0.62, 0.55), beasts.BONE, None, 8, 5))
        h.pieces(rope([(0, -v + 0.25, high * q + 0.4), (0, -v + 0.7, high * q + 1.15)], [0.26, 0.10], beasts.BONE, 2, 5, (1, 0, 0)))
    # the back, the tail and the neck that bends down to the skull
    back = [(0, half - 0.2, high * 0.93), (0, half * 0.4, high), (0, -half * 0.4, high), (0, -half - 0.1, high * 0.93)]
    h.pieces(rope([(-1.6, half + 2.6, high * 0.55), (-0.5, half + 1.3, high * 0.80)] + back + [(2.2, -half - 1.1, high * 0.86), (4.3, -half - 1.3, high * 0.62), (wide, -half - 1.4, high * 0.34), (wide, -half - 1.7, 1.7)],
                  [0.14, 0.24, 0.34, 0.38, 0.38, 0.36, 0.34, 0.32, 0.30, 0.28], beasts.BONE, 26, 6, (1, 0, 0.3)))
    for q, e, up in ((1.4, -half - 0.8, 0.90), (3.4, -half - 1.3, 0.76), (4.7, -half - 1.4, 0.50)):
        h.pieces(ball((q, e, high * up), (0.50, 0.50, 0.50), beasts.BONE, None, 7, 5))
    h.set(skull(), (wide, -0.05, half + 2.75), 0.0, 1.75)
    # banks of sand along the feet
    for s in (-1, 1):
        for i in range(4):
            v = -half + 1.0 + (2 * half - 2.0) * i / 3
            h.set(lump((1.05, 1.75, 0.95 + 0.2 * (i % 2)), SAND_LIGHT, SAND_DARK, i + 9 * k, 9, 4, 0.08), (s * wide, -0.1, v))
        arena.box(*there(x, z, yaw, s * wide, 0), 0.85, half, yaw, 7.0, 0.6, "ribs%d" % k, 0.35)
    arena.disc(*there(x, z, yaw, wide, half + 2.2), 1.75, 2.2, "ribs%d" % k, 0.4)
    h.set(lump((1.5, 1.1, 1.0), STONE, STONE_DARK, 3 + k, 8, 4, 0.12, flat=True), (-wide - 0.4, -0.1, -half + 0.4))
    arena.set(h, (x, 0, z), yaw)
    arena.passages.append([x, z, yaw, wide - 0.9, half])
    for v in (-2.5, 0, 2.5):
        arena.dark(*there(x, z, yaw, 0, v), 4.5, 0.22)


# --- ramps and walls ---

def ramps(arena):
    for k, angle in enumerate(RAMPS):
        x, z = polar(angle, 32.1)
        yaw = math.radians(angle + 90)
        rnd = random.Random(k)
        rough = {round(float(t), 2): rnd.uniform(0, 1) for t in np.linspace(-1, 1, 201)}

        def surface(u, t, y):
            return mix(SAND_LIGHT, "#c08c50", 0.20 + 0.30 * (0.5 + 0.5 * np.sin(u * 2.4 + np.sin(t * 5))) + 0.28 * smooth(0.55, 1, np.abs(u) / 4.2) + 0.16 * (np.abs(np.abs(t) - 0.5) < 0.2))

        def side(t, v):
            return mix("#8a5c36", "#d9a868", 0.15 + 0.55 * v + 0.45 * (rough[round(float(t), 2)] - 0.5) * (v < 0.99))
        arena.ramp(x, z, yaw, surface, side, edge=lambda t, q: (0.75 + 0.5 * rough[round(float(t), 2)]) * (1 - q) * (1 - abs(t)) ** 0.5)
        h = Heap()
        for i, (s, t, r) in enumerate(((1, -0.25, 1.0), (1, 0.12, 0.65), (-1, 0.35, 0.9), (-1, -0.55, 0.6))):
            h.set(lump((r, r * 0.75, r * 0.8), STONE, STONE_DARK, k * 4 + i, 7, 4, 0.12, flat=True), (s * (4.75 + 0.2 * r), -0.05, t * 6.4), i)
        for s, t in ((1, 0.75), (-1, -0.8)):
            h.set(beasts.tuft(6, 0.9, "#5f9a3c", "#b0d060", k + 3, 0.09), (s * 4.7, 0, t * 6.4))
        arena.set(h, (x, 0, z), yaw)


def wall(arena, angle, k):
    """Two rows of sandstone, a little bent."""
    x, z = polar(angle, 34.2)
    yaw = math.radians(angle)
    rnd = random.Random(k)
    h = Heap()
    for row, count in ((0, 6), (1, 4)):
        for i in range(count):
            u = (i - (count - 1) / 2) * 1.32
            tone = mix("#dc9a62", "#bd7748", rnd.random())
            h.set(block((1.28, 1.45, 0.98 if row == 0 else 0.88), tone, 0.14, 0.22), (u, row * 0.96, -0.045 * u * u + rnd.uniform(-0.06, 0.06)), 0.075 * u + rnd.uniform(-0.04, 0.04))
    for u, q in ((-4.0, 1.5), (3.6, 1.2)):
        h.set(beasts.fern(k + 2, q, 5, 3), (u, 0, 0.9))
    h.set(lump((0.7, 0.6, 0.5), STONE, STONE_DARK, k, 7, 3, 0.12, flat=True), (4.0, -0.05, 0.1))
    arena.set(h, (x, 0, z), yaw)
    arena.box(*polar(angle, 34.0), 4.1, 1.05, yaw, 1.85, 0.6, "wall%d" % k)


def rocks(arena, angle, k):
    x, z = polar(angle, 34.3)
    yaw = math.radians(angle)
    h = Heap()
    for i, (u, v, r, up) in enumerate(((-1.7, 0, 1.75, 1.7), (1.3, 0.1, 1.55, 1.9), (0, -0.5, 1.2, 1.2), (3.0, 0.1, 0.95, 0.9), (-3.2, 0.2, 0.8, 0.8))):
        one = lump((r, r * 0.9, up), "#c4a88a", "#80685a", i + 5 * k, 9, 5, 0.11, flat=True)
        one.paint(lambda p, n, c: np.where(n[:, 2:] > 0.80, mix(GREEN, "#a8d860", 0.5 + 0.5 * np.sin(p[:, 0] * 3)), c))
        h.set(one, (u, -0.1, v), i)
    h.set(beasts.fern(k + 7, 1.6, 6, 3), (-0.4, 0, 1.2))
    h.set(beasts.broad(k + 2, 1.5, 5), (2.3, 0, -1.0))
    arena.set(h, (x, 0, z), yaw)
    arena.box(x, z, 3.7, 1.55, yaw, 1.9, 1.4, "rocks%d" % k)


# --- round it ---

def barrier(arena):
    """Fat logs with moss, held together by bones."""
    n, r = 23, 1.0
    ALONG = (-0.935, -0.5, 0, 0.5, 0.935)  # noqa: N806
    rnd = random.Random(7)
    for k in range(n):
        a, step = 360 * (k + 0.5) / n, 180 / n
        big = r * rnd.uniform(0.98, 1.10)
        way = [polar(a + step * q, 46.02 + big) for q in ALONG]
        around = 10
        v, c, f = [], [], []
        for i, (x, z) in enumerate(way):
            t = math.radians(a + step * ALONG[i])
            for j in range(around):
                e = TAU * j / around
                q = big * (1 + 0.05 * math.sin(j * 2.6 + k + i * 1.3))
                v.append((x + q * math.cos(e) * math.sin(t), -(z + q * math.cos(e) * math.cos(t)), big * 0.94 + q * math.sin(e)))
                tone = mix(BARK_DARK, BARK, (1.25, 0.0, 0.9, 0.2, 1.2, 0.0, 1.0, 0.1, 1.1, 0.0)[(j + k) % 10])
                up = 0.5 + 0.5 * math.sin(e)
                mossy = k % 3 != 1 and up > 0.70 and i in (1, 2, 3 if k % 2 else 0)
                c.append(mix(GREEN_DARK, GREEN, 0.4 + 0.6 * up) if mossy else tone * (0.62 + 0.42 * up))
            if i:
                f += [((i - 1) * around + j, i * around + j, i * around + (j + 1) % around, (i - 1) * around + (j + 1) % around) for j in range(around)]
        h = Heap().faces(v, f, A(c), "paint_both")
        for i, turn_ in ((0, 1), (4, 0)):  # the cut ends with rings
            loop = [tuple(p) for p in v[i * around:(i + 1) * around]]
            mid = np.mean(loop, 0)
            for q, tone in ((1.0, "#b98550"), (0.80, CUT), (0.40, "#cc9860")):
                pts = [tuple(mid + (A(p) - mid) * q + A((0, 0, 0)) + (mid - A((*way[2][:1], -way[2][1], mid[2]))) * 0.0006 * (1.3 - q)) for p in loop]
                h.faces(pts, [tuple(range(around)) if turn_ else tuple(range(around - 1, -1, -1))], [tone] * around, "paint_both", flat=True)
        arena.round(h)
        x, z = polar(a - step, 47.05)
        yaw = math.radians(a - step)
        if k % 2 == 0:
            # a bent bone over the joint
            arena.set(Heap().pieces(rope([(0.75, 1.25, 0.2), (0.62, 1.1, 1.7), (0, 0.1, 2.45), (-0.62, -1.0, 1.75), (-0.75, -1.2, 0.35)], [0.30, 0.20, 0.20, 0.20, 0.30], beasts.BONE, 7, 5, (1, 0, 0)),
                                           *[ball((s * 0.78 + e, s * 1.28, 0.30), (0.30, 0.30, 0.30), beasts.BONE, None, 6, 4) for s in (-1, 1) for e in (-0.18, 0.2)]), (x, 0, z), yaw)
        else:
            arena.set(bone((-1.7, 0.25, 2.35), (1.6, -0.35, 2.15), 0.30), (x, 0, z), yaw + 0.25)
        if k % 4 == 1:
            arena.set(beasts.fern(k, 1.5, 5, 3), (*polar(a + rnd.uniform(-3, 3), 49.0)[:1], 0.1, polar(a, 49.0)[1]), k)
        if k % 3 == 0:
            x, z = polar(a + rnd.uniform(-4, 4), 45.95)
            arena.set(beasts.tuft(6, 0.8, "#5f9a3c", "#b0d060", k, 0.09), (x, 0, z))
    for t in range(0, 360, 5):
        arena.dark(*polar(t, 46.4), 2.0, 0.34)


def cave(arena, angle, r, turn, size, seed):
    """A block of red rock with green on its steps and the mouth of a cave."""
    x, z = polar(angle, r)
    rnd = random.Random(seed)
    h = Heap()

    def cliff(u, v, w, d, tall, k):
        """A pillar of layers with hard edges."""
        n = 9
        steps = [(1.14, 0.0), (1.06, 0.20), (1.10, 0.22), (1.0, 0.46), (1.05, 0.48), (0.93, 0.74), (0.98, 0.76), (0.90, 1.0)]
        pts, faces, cols = [], [], []
        shape = [1 + 0.12 * math.sin(3 * TAU * i / n + k) + rnd.uniform(-0.08, 0.08) for i in range(n)]
        at = lambda j, i: (w * steps[j][0] * shape[i % n] * math.cos(TAU * i / n), d * steps[j][0] * shape[i % n] * math.sin(TAU * i / n), tall * steps[j][1] - 2.0 * (j == 0))  # noqa: E731
        for j in range(len(steps) - 1):
            for i in range(n):
                b = len(pts)
                pts += [at(j, i), at(j, i + 1), at(j + 1, i + 1), at(j + 1, i)]
                ledge = j % 2 == 1
                tone = mix(CLIFF, CLIFF_LIGHT, rnd.uniform(0.0, 0.8)) if not ledge else mix(CLIFF_LIGHT, GREEN, 0.75 * (rnd.random() < 0.5))
                faces.append((b, b + 1, b + 2, b + 3))
                cols += [tone * 0.80, tone * 0.80, tone, tone]
        b = len(pts)
        pts += [at(len(steps) - 1, i) for i in range(n)]
        cols += [mix(GREEN, "#a4d45c", 0.5 + 0.5 * math.sin(i * 2)) for i in range(n)]
        faces.append(tuple(range(b, b + n)))
        h.set(Heap().faces(pts, faces, A(cols), "paint_both", flat=True, shade=0.30), (u, 0, v))
    cliff(-15, -7, 11, 10, 40, 1)
    cliff(2, -13, 13, 10, 52, 2)
    cliff(16, -8, 9.5, 9, 34, 3)
    cliff(-23, 3, 7, 7, 20, 4)
    cliff(23, 1, 6, 6, 15, 5)
    # the house of the cave in front: a lower rock with its dark mouth
    cliff(-9.5, 0.5, 4.6, 4.2, 14.0, 6)
    cliff(9.5, 0.5, 4.6, 4.2, 12.5, 7)
    h.set(block((17, 8, 5.5), CLIFF, 1.2, 0.12), (0, 10.2, -0.6))
    h.set(lump((9.5, 5, 1.6), GREEN, GREEN_DARK, seed, 12, 3, 0.10), (0, 15.4, -0.6))
    mouth = [(0, 3.5)] + [(5.6 * math.cos(e), max(-0.6, 4.6 + 6.0 * math.sin(e))) for e in np.linspace(-0.95, math.pi + 0.95, 15)]
    h.faces([(u, -1.9 if i else 0.4, w) for i, (u, w) in enumerate(mouth)], [(0, i, i + 1) for i in range(1, 15)], ["#33211e"] + ["#6a4030"] * 15, "paint_both", flat=True)
    for i in range(11):  # a rim of stones
        e = math.pi * i / 10
        u, w = 6.4 * math.cos(e), 1.2 + 9.6 * math.sin(e) ** 0.8
        h.set(block((2.6, 2.6, 2.9), mix(CLIFF_LIGHT, CLIFF, rnd.random()), 0.5, 0.15), (u, w - 1.2, 2.2 + rnd.uniform(-0.3, 0.3)), rnd.uniform(-0.2, 0.2), roll=rnd.uniform(-0.25, 0.25))
    arena.set(h, (x, 0.3, z), turn, size)


def surroundings(arena):
    # the land behind the logs: green hills that rise to the rocks
    radii = (56.5, 62, 70, 82, 98, 125, 170)
    n = 44
    v, c, f = [], [], []
    for j, r in enumerate(radii):
        for i in range(n):
            a = TAU * i / n
            x, z = r * math.sin(a), r * math.cos(a)
            y = float(height(A([x]), A([z]))[0]) - 0.05 if j == 0 else 0.6 + 0.9 * j * (0.6 + 0.5 * float(waves(x, z, 2, 14)))
            v.append((x, -z, y))
            sand = float(smooth(0.05, 0.5, waves(x, z, 5, 11)))
            c.append(mix(mix(GREEN_DARK, GREEN, 0.5 + 0.4 * float(waves(x, z, 9, 7))), SAND, 0.75 * sand))
    for j in range(len(radii) - 1):
        f += [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for i in range(n)]
    arena.round(Heap().faces(v, f, A(c), "paint_both"))
    cave(arena, -142, 80, math.radians(38), 1.0, 1)
    cave(arena, 142, 80, math.radians(-38), 1.0, 2)
    palms = [beasts.palm(1, 11.0, 8, 3), beasts.palm(2, 9.5, 8, 3), beasts.palm(4, 12.5, 8, 3)]
    fern, broad = beasts.fern(3, 3.2, 7, 4), beasts.broad(2, 3.4, 6)
    bush = [beasts.bush(k, tone, dark) for k, tone, dark in ((1, "#78bc48", "#2f7438"), (2, "#5fae48", "#246638"))]
    rnd = random.Random(9)
    for k, a in enumerate((-168, -112, -96, -72, -58, -24, 20, 54, 76, 99, 116, 166)):
        x, z = polar(a, rnd.uniform(53, 58))
        arena.set(palms[k % 3], (x, 0.3, z), k * 1.7)
        arena.dark(x, z, 2.4, 0.4)
    for k in range(54):
        a = 360 * k / 54 + rnd.uniform(-2, 2)
        r = rnd.uniform(51, 56) if k % 2 else rnd.uniform(58, 72)
        if r > 57 and abs(abs((a + 180) % 360 - 180) - 142) < 13:
            continue
        x, z = polar(a, r)
        y = 0.3 if k % 2 else 0.9
        one = (fern, bush[0], broad, bush[1], fern, bush[0])[rnd.randrange(6)] if k % 2 else bush[rnd.randrange(2)]
        arena.set(one, (x, y, z), k, rnd.uniform(0.9, 1.3) if k % 2 else rnd.uniform(2.6, 4.2))
        if k % 7 == 1:
            x, z = polar(a + 2.6, 53)
            arena.set(lump((2.0, 1.6, 1.5), STONE, STONE_DARK, k, 8, 4, 0.12, flat=True), (x, 0.1, z), k)
    # pebbles on the sand: flat, no obstacles
    for k in range(26):
        x, z = polar(rnd.uniform(0, 360), rnd.uniform(14, 44))
        if float(arena.clear(x, z)) > 0.8 and not any(abs(there(x, z, 0, 0, 0)[0] - p[0]) < 7 and abs(z - p[1]) < 7 for p in arena.ramps):
            q = rnd.uniform(0.16, 0.32)
            arena.set(lump((q * 1.3, q, q * 0.45), "#c9ad84", "#94765a", k, 6, 3, 0.12, flat=True), (x, -0.02, z), k)


def heaven(arena):
    def tone(a, e):
        c = mix("#fff1c6", "#ffe0a0", float(smooth(0.02, 0.25, e)))
        c = mix(c, "#bfe0e0", float(smooth(0.25, 0.6, e)))
        return mix(c, "#86c8e6", float(smooth(0.55, 1.2, e)))
    arena.shine.set(sky(tone, 420, 32))

    def table(a):
        q = a / TAU * 9
        k = q % 1
        return 26 + 40 * float(smooth(0.12, 0.30, k) * (1 - smooth(0.62, 0.85, k))) * (0.55 + 0.45 * math.sin(int(q) * 2.7 + 1)) + 4 * math.sin(a * 23)
    arena.shine.set(hills(360, lambda a: 58 + 16 * math.sin(a * 4 + 1) + 7 * math.sin(a * 13), lambda a, v: mix("#f6d6ac", "#e8bfa4", v), 72))
    arena.shine.set(hills(300, table, lambda a, v: mix("#eec090", "#c98a78", v), 144))
    arena.shine.set(hills(215, lambda a: 19 + 5 * math.sin(a * 6) + 3 * math.sin(a * 17) + 2 * math.sin(a * 41), lambda a, v: mix("#8fc070", "#a9cc84", v), 110))


def build():
    arena = Arena("dino")
    volcano(arena)
    ramps(arena)
    for k, a in enumerate(RIBS):
        ribs(arena, a, k)
    for k, a in enumerate(WALLS):
        wall(arena, a, k)
    for k, a in enumerate(ROCKS):
        rocks(arena, a, k)
    barrier(arena)
    surroundings(arena)
    arena.ground(height, colour, lambda a: 57.0, [ring(46.0, 110)], 2.0, 1.8)
    heaven(arena)
    arena.places(19, prizes=(0, 2))
    arena.save({"sky": {"top": "#86c8e6", "horizon": "#fff1c6", "ground": "#e0b878"}, "sun": {"color": "#fff0cc", "energy": 0.74, "yaw": -0.8, "pitch": -0.85},
                "ambient": {"color": "#f2ead8", "energy": 0.66}, "fog": {"color": "#fbe6c0", "density": 0.35, "begin": 80, "end": 420}, "dust": "#e8c890", "road": "sand"})
