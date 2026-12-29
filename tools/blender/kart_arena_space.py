"""The arena in space (docs/references/kart_arenas.jpg, below on the right): a violet plate of moon stone between the stars, a glowing crystal on a round platform in
the middle, soft craters, walls and ramps of metal with lines of light, a dish. The kit and the rules: kart_arena.py.
Usage: tools/blender/build.sh "kart_arena.py space" """
import math
import random

import numpy as np

from kart_arena import A, TAU, Arena, Heap, ball, block, bow, lathe, lin, lump, mix, polar, ring, rise, rope, sky, smooth, sweep, there, waves
from kart_planets import bands, lit, planet
from kart_soft import node, ringed

MOON, MOON_LIGHT, MOON_DARK = "#bdb0de", "#d9cff0", "#8d7fbd"
METAL, METAL_LIGHT, METAL_DARK = "#8f97b6", "#c2c9e0", "#4d5576"
NAVY, NAVY_DARK = "#4a5378", "#2f3558"
CYAN, PINK, VIOLET = "#5cf6ee", "#ff8df0", "#b58cff"
RAMPS = (50, 123, 230, 303)
WALLS = (-20, 13.6, 86.6, 160, 193.6, 266.6)
CRATERS = ((-60, 20.5, 4.4), (5, 20.5, 3.6), (52, 18.8, 4.6), (108, 21.0, 3.7), (165, 19.5, 4.5), (222, 19.5, 3.6), (268, 20.5, 4.6))
DEEP = 0.55


def height(x, z):
    out = 0.0 * np.asarray(x, float)
    for a, r, big in CRATERS:
        cx, cz = polar(a, r)
        d = np.hypot(x - cx, z - cz) / big
        out = out - DEEP * (1 - smooth(0.28, 0.98, d)) + 0.16 * smooth(0.72, 1.0, d) * (1 - smooth(1.0, 1.42, d))
    r = np.hypot(x, z)
    return out + 0.35 * smooth(48.5, 52, r) * waves(x, z, 2, 4)


SPOTS = []                      # little craters that are only painted: (x, z, radius)


def colour(x, z, y, n):
    r, a = np.hypot(x, z), np.arctan2(x, z)
    c = mix(MOON_LIGHT, MOON_DARK, 0.30 + 0.22 * waves(x, z, 3, 7) + 0.10 * waves(x, z, 8, 2.5))
    way = smooth(0.4, 1.0, np.sin((r + 1.5 * np.sin(a * 3 + 1)) * 0.95)) * smooth(24, 28, r) * (1 - smooth(43, 46, r))
    c = c * (1 - 0.13 * way)[:, None]
    for q, cr, big in CRATERS:
        cx, cz = polar(q, cr)
        d = np.hypot(x - cx, z - cz) / big
        c = c * (1 - 0.36 * (1 - smooth(0.55, 0.92, d)))[:, None]
        c = c + ((lin("#efe8ff") - c) * (0.8 * smooth(0.90, 1.0, d) * (1 - smooth(1.05, 1.35, d)))[:, None])
    for cx, cz, big in SPOTS:
        d = np.hypot(x - cx, z - cz) / big
        c = c * (1 - 0.24 * (1 - smooth(0.7, 1.1, d)))[:, None]
    shine = (1 - smooth(8.5, 15.5, r))[:, None]
    c = c + (lin("#8feef8") - c) * 0.42 * shine
    edge = smooth(43.5, 46, r) * (r < 46.6)
    neon = mix(CYAN, PINK, 0.5 + 0.5 * np.sin(a * 6))
    return c + (neon - c) * (0.24 * edge)[:, None]


# --- the crystal ---

def crystal(tall, wide, seed=0, sides=6, cyan=0.5):
    """A pointed crystal whose facets have pale edges; it shines by itself."""
    rnd = random.Random(seed)
    v, f, c = [], [], []
    tones = ("#58e4ee", "#8ff4f4", "#b69cff", "#74d4ff", "#dca6ff", "#a4f6f2")
    rows = ((0.72, 0.0), (1.0, tall * 0.70), (0.0, tall))
    for i in range(sides):
        a, b = TAU * i / sides + 0.26, TAU * (i + 1) / sides + 0.26
        tone = tones[(i + seed) % 6]
        for (r0, z0), (r1, z1) in zip(rows, rows[1:]):
            q = [A((wide * r * math.cos(e), wide * r * math.sin(e), z)) for r, z, e in ((r0, z0, a), (r0, z0, b), (r1, z1, b), (r1, z1, a))]
            if r1 == 0:
                q = q[:3]
            mid = sum(q) / len(q)
            inner = [p + (mid - p) / np.linalg.norm(mid - p) * min(0.16 * wide + 0.03, np.linalg.norm(mid - p) * 0.35) for p in q]
            up = lambda p: p[2] / tall  # noqa: E731
            m = len(q)
            for j in range(m):
                k = (j + 1) % m
                base = len(v)
                v += [q[j], q[k], inner[k], inner[j]]
                c += [mix(tone, "#ffffff", 0.72)] * 4
                f.append((base, base + 1, base + 2, base + 3))
            base = len(v)
            v += inner
            low = mix("#7a5cf0", "#c070ff", rnd.random())
            c += [mix(mix(tone, low, 0.55 * (1 - up(p)) ** 1.2), "#ffffff", 0.22 * up(p) * (i % 2)) for p in inner]
            f.append(tuple(range(base, base + m)))
    return Heap().faces(v, f, A(c), "glow", flat=True)


def cluster(arena):
    """The platform with four flights of steps and the great crystal."""
    h = Heap()
    h.set(lathe([(8.3, -0.2), (8.1, 0.55), (7.5, 0.75), (7.5, 1.15), (7.75, 1.35), (7.55, 1.65), (6.3, 1.72), (0.02, 1.72)],
                [NAVY_DARK, METAL_DARK, METAL, METAL_DARK, METAL_LIGHT, METAL_LIGHT, "#8ad8e8", "#b8f8f8"], 40))
    for z0, r0, z1, r1, tone in ((0.80, 7.53, 1.02, 7.53, CYAN), (1.75, 6.15, 1.75, 6.45, CYAN)):
        h.set(lathe([(r0, z0), (r1, z1)] if z0 != z1 else [(r1, z0), (r0, z0)], [tone, tone], 40, kind="glow"))
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        own = Heap()
        for i in range(3):
            own.set(block((2.6, 0.75, 1.25 - 0.40 * i), METAL_LIGHT, 0.08), (0, 0, 7.75 + 0.55 * i))
            z = 7.75 + 0.55 * i + 0.385
            own.faces([(-1.0, -z, 1.02 - 0.40 * i), (1.0, -z, 1.02 - 0.40 * i), (1.0, -z, 1.14 - 0.40 * i), (-1.0, -z, 1.14 - 0.40 * i)], [(0, 1, 2, 3)], [PINK if i % 2 else CYAN] * 4, "glow")
        for s in (-1, 1):
            own.set(block((0.5, 2.2, 1.5), METAL_DARK, 0.12), (s * 1.55, 0, 8.05))
        h.set(own, (0, 0, 0), a)
    # crystals: the great one, four that lean outwards, a wreath of small ones
    h.set(crystal(17.5, 2.75, 0), (0, 1.5, 0), 0.1)
    for k, (a, tall, wide, lean, out) in enumerate(((-0.9, 11.5, 1.65, 0.36, 2.2), (0.95, 10.8, 1.6, 0.38, 2.2), (2.5, 11.8, 1.7, 0.34, 2.2), (-2.5, 10.4, 1.5, 0.38, 2.2),
                                                   (0.0, 6.4, 1.05, 0.30, 3.3), (1.75, 6.0, 0.95, 0.50, 3.3), (3.14, 6.6, 1.05, 0.34, 3.3), (-1.75, 5.8, 0.95, 0.50, 3.3))):
        h.set(crystal(tall, wide, k + 1, 6 if k < 4 else 5), (out * math.sin(a), 1.4, out * math.cos(a)), a, tilt=lean)
    for k in range(10):
        a = TAU * k / 10 + 0.2
        h.set(crystal(2.0 + 1.1 * (k % 3), 0.55 + 0.1 * (k % 2), k + 2, 5), (4.7 * math.sin(a), 1.6, 4.7 * math.cos(a)), a, tilt=0.35)
    arena.set(h, (0, 0, 0), part=4)
    arena.disc(0, 0, 9.4, 19.0, "crystal", 0.25)


# --- walls and ramps ---

def lines(points, wide, color, kind="glow"):
    """A line of light on something that looks to -Y: points = [(x, z)] in front of y = 0."""
    h = Heap()
    for (a, b), (c, d) in zip(points, points[1:]):
        n = math.hypot(c - a, d - b)
        u, w = (c - a) / n * wide * 0.45, (d - b) / n * wide * 0.45
        q = [(a - u + w, b - w - u), (c + u + w, d + w - u), (c + u - w, d + w + u), (a - u - w, b - w + u)]
        h.faces([(x, 0, z) for x, z in q], [(0, 1, 2, 3)], [color] * 4, kind)
    return h


def wall(arena, angle, k):
    """Two low plates of metal, leaning towards each other."""
    x, z = polar(angle, 34.3)
    yaw = math.radians(angle)
    h = Heap()
    for s in (-1, 1):
        own = block((3.65, 0.9, 1.9), METAL_LIGHT, 0.20, 0.45)
        own.set(block((3.95, 1.35, 0.45), METAL_DARK, 0.12))
        own.set(block((1.3, 1.5, 0.55), METAL, 0.12), (0.4 * s, 0, 0))
        tone, other = (CYAN, PINK) if (k + s) % 4 < 2 else (PINK, CYAN)
        for f in (0, math.pi):
            face = Heap()
            face.set(block((2.9, 0.1, 1.0), METAL, 0.04), (0, 0.72, 0.0))
            face.set(lines([(-1.2, 1.5), (-0.3, 1.5), (0.0, 1.2), (1.2, 1.2)], 0.13, tone), (0, 0, 0.07))
            face.set(lines([(0.55, 0.95), (1.2, 0.95)], 0.11, other), (0, 0, 0.07))
            own.set(Heap().set(face, (0, 0, 0.44)), (0, 0, 0), f)
        h.set(own, (s * 1.95, 0, -0.18), s * -0.12)
    if k % 3 == 1:               # a boulder leans on it
        h.set(boulder(1.25, k), (2.7, -0.1, -1.1), k)
        h.set(boulder(0.7, k + 9), (1.2, -0.1, -1.15), k)
        arena.disc(*there(x, z, yaw, 2.7, -1.1), 1.2, 1.0, "wall%d" % k)
    arena.set(h, (x, 0, z), yaw)
    arena.box(x, z, 3.95, 0.85, yaw, 1.9, 0.3, "wall%d" % k)


def ramps(arena):
    for k, angle in enumerate(RAMPS):
        x, z = polar(angle, 32.1)

        def surface(u, t, y):
            c = mix("#5a648c", NAVY, 0.5 + 0.5 * np.sin(np.abs(t) * 14))
            return c * (0.92 + 0.10 * (np.abs(u) < 2.2))[:, None]

        def side(t, v):
            return mix(NAVY_DARK, METAL, 0.25 + 0.55 * v)
        arena.ramp(x, z, math.radians(angle + 90), surface, side, columns=4)
        for s in (-1, 1):
            arena.ramp_line(k, *sorted((s * 3.75, s * 4.0)), lambda t: mix(CYAN, PINK, 0.5 + 0.5 * math.sin(t * 3 + 1.5 * s)))
            arena.ramp_line(k, 0.55, 0.72, lambda t: CYAN if s > 0 else PINK, -0.72, 0.72, side=s)
            for t0 in (0.30, 0.52, 0.74):  # arrows up to the top from both sides
                pts = []
                for u, t in ((-1.3, t0 + 0.10), (0, t0), (1.3, t0 + 0.10), (1.3, t0 + 0.17), (0, t0 + 0.07), (-1.3, t0 + 0.17)):
                    pts.append((u, s * t))
                for a, b, c, d in ((0, 1, 4, 5), (1, 2, 3, 4)):
                    arena.on_ramp(k, [pts[a], pts[b], pts[c], pts[d]], mix(CYAN, "#5a648c", 0.35), 0.045)


# --- round it ---

def neon(arena, r, points, wide, color):
    """A line of light on the inner side of the barrier: points = [(degrees, height)]."""
    h = Heap()
    for (a, p), (b, q) in zip(points, points[1:]):
        n = max(1, round(abs(b - a) / 4))
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            v = []
            steep = abs(q - p) / max(1e-6, math.radians(abs(b - a)) * r)
            w = wide / 2 * math.hypot(1, steep)
            for t, s in ((t0, -1), (t1, -1), (t1, 1), (t0, 1)):
                x, z = polar(a + (b - a) * t, r)
                v.append((x, -z, p + (q - p) * t + s * w))
            h.faces(v, [(0, 1, 2, 3)], [color] * 4, "glow")
    arena.round(h)


def barrier(arena):
    """Twelve bent walls of dark metal with a shining upper edge; between them stand low posts."""
    r = arena.radius
    n = 12
    shape = [(0.0, -0.1), (0.0, 1.30), (0.42, 1.80), (1.25, 1.92), (1.9, 1.45), (2.1, -0.4)]
    for k in range(n):
        a, b = 360 * k / n + 1.7, 360 * (k + 1) / n - 1.7
        way = bow(r, a, b, 2.4)
        m = len(way) - 1
        tones = (NAVY, None, METAL_LIGHT, METAL, NAVY_DARK)
        arena.round(sweep(way, shape, lambda i, j: mix(NAVY, METAL, 0.35 * (i % 3 == 0)) if j == 0 else tones[j] or NAVY, flat=True, shade=0.12))
        flip = k % 2
        glow = [(-0.02, 1.32), (0.40, 1.83), (0.62, 1.87)]
        arena.round(sweep(way, glow, lambda i, j: mix(CYAN, PINK, float(smooth(0.35, 0.9, (i / m) if flip else 1 - i / m))), ends=False, kind="glow"))
        # lines in its three plates
        w = (b - a) / 3
        for q in range(3):
            p = a + w * q
            c = PINK if (q == 0 and not flip) or (q == 2 and flip) else CYAN
            if q == 1:
                neon(arena, r - 0.03, [(p + w * 0.15, 0.72), (p + w * 0.85, 0.72)], 0.15, c)
            else:
                e = 1 if q == 0 else -1
                line = [(p + w * (0.5 - e * 0.35), 0.95), (p + w * (0.5 - e * 0.02), 0.95), (p + w * (0.5 + e * 0.14), 0.55), (p + w * (0.5 + e * 0.38), 0.55)]
                neon(arena, r - 0.03, line if e > 0 else line[::-1], 0.15, c)
        x, z = polar(360 * k / n, r + 0.72)
        post = block((2.3, 1.4, 1.0), METAL, 0.22, 0.4)
        post.set(lines([(-0.7, 0.62), (0.7, 0.62)], 0.16, PINK if k % 2 else CYAN), (0, 0, 0.73))
        post.set(crystal(2.3, 0.42, k, 5), (0, 0.7, -0.1))
        arena.set(post, (x, 0, z), math.radians(360 * k / n) + math.pi)
    for t in range(0, 360, 5):
        arena.dark(*polar(t, r + 0.4), 1.7, 0.25)


def boulder(r, seed, up=0.8):
    return lump((r, r * 0.9, r * up), "#b3a6d2", "#6f639a", seed, 9, 5, 0.12, flat=True)


def dish():
    """The dish on its foot, 7 m tall, looks to the front and up."""
    h = lathe([(1.7, -0.2), (1.6, 0.7), (1.1, 1.0), (0.75, 2.6), (1.0, 3.2), (0.4, 3.6)], [METAL_DARK, METAL, METAL_LIGHT, METAL_LIGHT, METAL, METAL_DARK], 10)
    h.set(lathe([(0.72, 1.75), (0.72, 1.95)], [CYAN, CYAN], 10, kind="glow"))
    bowl = lathe([(0.3, 0.0), (1.8, 0.35), (3.0, 1.15), (3.6, 2.1)], [METAL, METAL, METAL_LIGHT, METAL_LIGHT], 20)
    bowl.set(lathe([(3.6, 2.1), (3.42, 2.12), (2.85, 1.32), (1.7, 0.58), (0.05, 0.36)], ["#ffffff", "#f1f3ff", "#dfe3f6", "#bfc6e2", "#a4acd0"], 20))
    for i in range(3):
        a = TAU * i / 3
        bowl.pieces(rope([(2.7 * math.cos(a), 2.7 * math.sin(a), 1.35), (0, 0, 3.5)], 0.09, METAL_DARK, 2, 4, (0.2, 0.3, 1)))
    bowl.pieces(ball((0, 0, 3.55), (0.36, 0.36, 0.36), PINK, None, 8, 6), kind="glow")
    return h.set(bowl, (0, 3.6, 0), tilt=0.85)


def rim(a):
    return 53.5 + 1.6 * math.sin(a * 4 + 0.5) + 1.1 * math.sin(a * 7 + 2) + 0.5 * math.sin(a * 15)


def plate(arena):
    """The stone below: its broken edge and its long root."""
    n = 96
    rows = [(1.0, 0.0, 0.0, MOON_LIGHT), (1.0, 0.7, -0.35, MOON_LIGHT), (1.0, 0.9, -1.4, MOON), (1.0, 0.3, -2.6, "#a294cf"), (0.99, 0.0, -6.5, "#8375b4"), (0.94, 0, -13, "#685b98"), (0.72, 0, -22, "#4e4280"), (0.35, 0, -32, "#3a3066"), (0.0, 0, -38, "#2f2656")]
    v, c, f = [], [], []
    for j, (q, out, y, tone) in enumerate(rows):
        for i in range(n):
            a = TAU * i / n
            rough = 1 + (0.035 * math.sin(i * 1.9 + j * 1.3) + 0.045 * math.sin(i * 0.7 + j * 2.1)) * (j > 2)
            r = (rim(a) * q + out) * rough
            x, z = r * math.sin(a), r * math.cos(a)
            top = float(height(A([x]), A([z]))[0]) if j == 0 else 0
            v.append((x, -z, y + top + (1.2 * math.sin(i * 1.3 + j) if j > 3 else 0)))
            c.append(lin(tone) * (1 + 0.10 * math.sin(i * 1.9 + j)))
        if j:
            f += [((j - 1) * n + i, j * n + i, j * n + (i + 1) % n, (j - 1) * n + (i + 1) % n) for i in range(n)]
    arena.round(Heap().faces(v, f, A(c), "paint_both"))


def surroundings(arena):
    x, z = polar(112, 51.2)
    y = float(height(A([x]), A([z]))[0])
    arena.set(dish(), (x, y, z), math.radians(-40))
    arena.dark(x, z, 3.4, 0.4)
    rnd = random.Random(5)
    for k, (a, r, q) in enumerate(((-48, 50.6, 2.3), (-44, 51.8, 1.2), (28, 51, 1.6), (70, 51.2, 2.4), (74, 50.0, 1.1), (100, 50.4, 1.2), (150, 51, 2.0), (200, 51.3, 1.7), (245, 51, 2.3), (250, 50, 1.2), (285, 51, 1.8), (332, 51.3, 1.4))):
        x, z = polar(a, r)
        arena.set(boulder(q, k), (x, -0.2, z), k)
        arena.dark(x, z, q * 1.3, 0.4)
    for k, (a, size) in enumerate(((-6, 1.25), (38, 1.0), (90, 1.1), (135, 1.0), (172, 1.5), (218, 1.1), (270, 1.2), (310, 1.0))):
        x, z = polar(a, 51.0)
        h = crystal(3.6, 0.72, k, 5)
        for i, b in enumerate((0.6, 2.7, 4.6)):
            h.set(crystal(1.9 + 0.3 * i, 0.46, k + i + 1, 5), (0.85 * math.sin(b), 0, 0.85 * math.cos(b)), b, tilt=0.35)
        arena.set(h, (x, -0.1, z), k, size)
    # pebbles inside, flat
    for k in range(24):
        x, z = polar(rnd.uniform(0, 360), rnd.uniform(13, 44))
        if float(arena.clear(x, z)) > 0.8 and not any(math.hypot(x - p[0], z - p[1]) < 8 for p in arena.ramps) and abs(float(height(A([x]), A([z]))[0])) < 0.02:
            q = rnd.uniform(0.18, 0.34)
            arena.set(lump((q * 1.3, q, q * 0.5), "#a99dcb", "#7b6fa8", k, 6, 3, 0.12, flat=True), (x, -0.02, z), k)


def heaven(arena):
    """Night with clouds of violet and blue, stars, a big planet with a ring and a moon."""
    def tone(a, e):
        c = mix("#120d33", "#1d1650", float(smooth(-0.6, 0.6, math.sin(a * 2 + 1) * math.cos(e))))
        cloud = 0.5 + 0.5 * math.sin(a * 2.3 + 1.7 * math.sin(e * 3 + a) + 0.6)
        band = math.exp(-((e - 0.32 - 0.30 * math.sin(a + 0.6)) / 0.26) ** 2)
        c = mix(c, mix("#6a2f9c", "#2c4bb0", 0.5 + 0.5 * math.sin(a * 3 + 2)), 0.62 * band * cloud)
        return mix(c, "#c65cc0", 0.30 * band * cloud ** 4)
    arena.shine.set(sky(tone, 430, 48, (-1.57, -0.9, -0.5, -0.25, -0.08, 0.06, 0.18, 0.30, 0.42, 0.56, 0.75, 1.0, 1.57)))
    rnd = random.Random(3)
    h = Heap()

    def at(a, e, r):
        out = A((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        side = A((math.cos(a), math.sin(a), 0))
        return out * r, side, np.cross(out, side)
    for k in range(230):
        a, e, q = rnd.uniform(0, TAU), rnd.uniform(-0.35, 1.2), rnd.uniform(0.55, 1.3)
        p, s, u = at(a, e, 410)
        c = rnd.choice(("#ffffff", "#ffffff", "#ffe9b0", "#b8f0ff", "#f0c8ff"))
        h.faces([p - s * q, p - u * q, p + s * q, p + u * q], [(0, 1, 2, 3)], [c] * 4, "glowfar")
    for k in range(18):  # big ones with four rays
        a, e, q = TAU * k / 18 + rnd.uniform(-0.12, 0.12), rnd.uniform(0.08, 0.75), rnd.uniform(4.5, 8.5)
        p, s, u = at(a, e, 405)
        c = ("#ffe6a0", "#c8f4ff", "#ffffff", "#ffd0f4")[k % 4]
        pts = [p] + [p + (s * math.cos(TAU * i / 8) + u * math.sin(TAU * i / 8)) * q * (1.0 if i % 2 == 0 else 0.17) for i in range(8)]
        h.faces(pts, [(0, 1 + i, 1 + (i + 1) % 8) for i in range(8)], ["#ffffff"] + [c] * 8, "glowfar")
    arena.shine.set(h)

    def moon(v):
        c = mix("#8f86b4", "#a79ecb", 0.5 + 0.5 * np.sin(v[:, 0] * 5 + v[:, 2] * 4))
        for k in range(16):
            n = A([math.sin(k * 2.4) * math.cos(k * 1.1), math.cos(k * 2.4) * math.cos(k * 1.1), math.sin(k * 1.1)])
            c = c * (1 - 0.22 * (np.linalg.norm(v - n, axis=1) < 0.16 + 0.04 * (k % 4)))[:, None]
        return c
    x, z = polar(-146, 330)
    arena.shine.set(Heap().set(lit(planet(moon, 24, 16)), (x, 100, z), 0.3, 27))
    big = planet(bands(["#6d58c8", "#9a7ff0", "#e0a8f4", "#a98af5", "#f0c4ff", "#7f68dc", "#b99cff"]), 24, 16)
    big.set(ringed(1.35, 2.05, ["#8f7ff0", "#ff9fe4", "#8fe4ff"], 40, kind="glow"))
    x, z = polar(118, 340)
    arena.shine.set(lit(Heap().set(big, (x, 92, z), math.radians(118) + math.pi, 30, tilt=0.62, roll=0.3)))
    x, z = polar(35, 330)
    arena.shine.set(Heap().set(lit(planet(bands(["#e8703c", "#ffb05a", "#ffd890", "#f08a4a", "#ffc070"]), 18, 12)), (x, 80, z), 0, 15))
    # stones that float beside the plate
    for k, (a, r, y, q) in enumerate(((-30, 78, 4, 5.0), (62, 84, 9, 6.0), (150, 88, 7, 5.5), (-105, 80, 10, 5.0), (-160, 96, 16, 4.0), (20, 92, -6, 7.0))):
        x, z = polar(a, r)
        b = lump((q, q * 0.85, q * 0.75), "#a497cc", "#5b4f8c", k + 30, 9, 7, 0.14, flat=True, low=-1.4)
        for i in range(2):
            b.set(crystal(q * (0.8 - 0.2 * i), q * 0.15, k + i, 5), (q * 0.35 * (1 - 2 * i), q * 0.5, 0), k + i * 2, tilt=0.3)
        node("BobStone%d" % k, b, (x, y, z))


def build():
    arena = Arena("space")
    SPOTS.clear()
    rnd = random.Random(8)
    for _ in range(26):
        SPOTS.append((*polar(rnd.uniform(0, 360), rnd.uniform(15, 51)), rnd.uniform(0.9, 2.0)))
    cluster(arena)
    ramps(arena)
    for k, a in enumerate(WALLS):
        wall(arena, a, k)
    barrier(arena)
    surroundings(arena)
    rings = []
    for a, r, big in CRATERS:
        x, z = polar(a, r)
        rings += [[(x + p, z + q) for p, q in ring(big * part, 20)] for part in (0.5, 0.78, 1.0)]
    arena.ground(height, colour, rim, [ring(46.0, 110)] + rings, 1.9, 1.3)
    plate(arena)
    heaven(arena)
    arena.places(26, prizes=(0, 2))
    arena.save({"sky": {"top": "#17113f", "horizon": "#3a2a80", "ground": "#17113f"}, "sun": {"color": "#f4eeff", "energy": 0.58, "yaw": -0.7, "pitch": -0.8},
                "ambient": {"color": "#dcd6ff", "energy": 0.80}, "dust": "#d6ccf0", "road": "moon"})
