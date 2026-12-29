"""The snow arena of the balloon battle (docs/references/kart_arenas.jpg, top left; its mood: kart_balloons.jpg): a giant snowman on an island in a hollow of blue ice,
two wooden bridges, ramps and heaps of snow, striped cushions round it, trees with lights, the sea at sunset. The kit and the rules: kart_arena.py.
Usage: tools/blender/build.sh "kart_arena.py snow" """
import math
import random

import numpy as np

from kart_arena import A, TAU, Arena, Heap, ball, bow, hills, lathe, lin, lump, mix, polar, ring, rise, rope, sky, smooth, sweep, there, waves
from kart_soft import node

SNOW, SNOW_LOW = "#fdfdff", "#a9c4ee"
WOOD, WOOD_DARK, WOOD_LIGHT = "#a9693f", "#74452b", "#c98a58"
RED, ORANGE, BLUE, GOLD = "#ee5a45", "#f6a93b", "#4f8fdc", "#ffce6b"
DEEP = 0.65                     # the hollow of ice
INNER, OUTER = 15.9, 23.4       # where its banks are half way down
SEA = -3.0
BRIDGES = (-45, -135)
RAMPS = (45, 135, 180, 0)
FENCES = (90, -90)
HEAPS = (-45, -135)
SUN = math.radians(205)         # where the sun sets


def shore(a):
    """The banks are not quite round, but they are where the bridges end."""
    a = np.asarray(a, float)
    calm = 1 - np.max([np.exp(-((np.degrees(a) - b + 180) % 360 - 180) ** 2 / 220) for b in BRIDGES], axis=0)
    return 0.6 * calm * (np.sin(a * 5 + 1) + 0.7 * np.sin(a * 9 + 2))


def inwards(x, z):
    """How far into the hollow: metres from the top of the nearest bank, below zero outside."""
    r, a = np.hypot(x, z), np.arctan2(x, z)
    w = shore(a)
    return np.minimum(r - 0.5 * w - INNER + 1.4, OUTER + 1.4 - r - w)


BANK = (0.0, 0.30, 1.35, 2.35, 2.62)        # lines along the shore: the lip of snow, the wall of ice, the frozen water
TONES = ("#fbfdff", "#7f9fc0", "#8fb6d6", "#a9dcf0", "#54b4d8")


def height(x, z):
    r = np.hypot(x, z)
    return -DEEP * smooth(0, 2.8, inwards(x, z)) + 0.55 * smooth(48.6, 52, r) * (0.6 + 0.4 * waves(x, z, 3, 3))


def shores():
    out = []
    for d in BANK:
        for side, r, k in ((1, INNER - 1.4, 0.5), (-1, OUTER + 1.4, -1.0)):
            out.append(ring(r + side * d, 84, lambda a, k=k: float(shore(a)) * k))
    return out


def colour(x, z, y, n):
    r, a = np.hypot(x, z), np.arctan2(x, z)
    way = r + 1.7 * np.sin(a * 3 + 1) + 0.9 * np.sin(a * 7)
    tracks = smooth(0.55, 1.0, np.sin(way * 1.15)) * (0.72 + 0.28 * np.sin(a * 4 + r * 0.35))      # where the wheels have run
    c = mix("#f1f6ff", "#a9cdf6", 0.04 + 0.66 * tracks * smooth(24, 28, r) * (1 - smooth(43, 46, r)) + 0.16 * waves(x, z, 1, 5) + 0.35 * smooth(43.5, 46, r) * (r < 46.5))
    d = inwards(x, z)
    wet = A([np.interp(np.clip(d, 0, 9), BANK, [lin(q)[k] for q in TONES]) for k in range(3)]).T
    water = mix("#3fa2cf", "#8fdcf2", 0.42 + 0.48 * waves(x, z, 5, 2.4))
    wet = wet * (1 - smooth(2.5, 3.2, d))[:, None] + water * smooth(2.5, 3.2, d)[:, None]
    return np.where(d[:, None] > 0.02, wet, c)


def cracks(arena):
    """Pale lines and gleams on the ice."""
    rnd = random.Random(4)
    h = Heap()
    for k in range(34):
        a = rnd.uniform(0, 360)
        if any(abs((a - b + 180) % 360 - 180) < 14 for b in BRIDGES):
            continue
        r = rnd.uniform(18.2, 21.2)
        x, z = polar(a, r)
        turn, long, wide = math.radians(a) + math.pi / 2 + rnd.uniform(-0.7, 0.7), rnd.uniform(0.7, 1.9), rnd.uniform(0.05, 0.13)
        pts = [there(x, z, turn, u * wide, v * long) for u, v in ((0, -1), (1, -0.2), (0, 1), (-1, 0.2))]
        h.faces([(p, -q, -DEEP + 0.025) for p, q in pts], [(3, 2, 1, 0)], ["#e4fbff"] * 4, "paint_both", normals=[(0, 0, 1)] * 4)
    arena.round(h)


# --- the snowman ---

def snowman():
    """20 m tall, looks to the front."""
    h = Heap()

    def snowball(z, r, squash=0.92):
        b = ball((0, 0, z), (r, r, r * squash), SNOW, None, 26, 15)
        n = b.n
        k = smooth(-0.9, 0.55, n[:, 2] * 0.8 - n[:, 1] * 0.25 - n[:, 0] * 0.35)[:, None]
        b.shade = lin("#a9c2ee") * (1 - k) + k
        b.soft = []
        h.pieces(b)
    snowball(4.3, 5.3)
    snowball(10.4, 4.15)
    snowball(15.6, 3.25, 0.95)
    # scarf
    n = 22
    ropes = []
    for q, (r, z, thick) in enumerate(((3.05, 13.15, 0.72), (2.85, 13.75, 0.55))):
        pts = [(r * math.cos(TAU * i / n), r * math.sin(TAU * i / n), z + 0.22 * math.sin(TAU * i / n * 3 + q)) for i in range(n + 1)]
        p = rope(pts, thick, "#e5483f" if q == 0 else "#f25d50", n + 1, 7, (0, 0, 1))
        h.pieces(p)
    v, f, c = [], [], []
    rows = [(1.3, -3.55, 13.0), (1.55, -4.25, 11.9), (1.65, -4.55, 10.6), (1.7, -4.5, 9.2)]
    for k, (x, y, z) in enumerate(rows):
        for u in (-0.95, -0.3, 0.3, 0.95):
            v.append((x + u, y - 0.28 * (1 - u * u), z))
            c.append(mix("#e5483f", "#c93632", 0.5 * (k % 2)))
    for k in range(3):
        f += [(k * 4 + j, (k + 1) * 4 + j, (k + 1) * 4 + j + 1, k * 4 + j + 1) for j in range(3)]
    h.faces(v, f, A(c), "paint_both")
    for i in range(6):
        x = 1.7 - 0.85 + i * 0.34
        h.faces([(x - 0.12, -4.62, 9.2), (x + 0.12, -4.62, 9.2), (x + 0.06, -4.66, 8.45), (x - 0.06, -4.66, 8.45)], [(3, 2, 1, 0)], ["#ff8a78"] * 4, "paint_both")
    # hat with ribs, its brim and the pompom
    def knit(a, k):
        return mix("#4f93d6", "#7db9ee", 0.5 + 0.5 * math.sin(a * 13)) * (0.86 + 0.05 * k)
    cap = Heap().set(lathe([(3.22, 0.9), (3.1, 1.9), (2.6, 3.0), (1.5, 3.95), (0.05, 4.3)], knit, 26))
    cap.set(lathe([(3.1, 0.0), (3.55, 0.15), (3.62, 0.75), (3.45, 1.15), (3.05, 1.2)], lambda a, k: mix("#3d7cc4", "#69a9e6", 0.5 + 0.5 * math.sin(a * 18)) * (0.8 + 0.08 * k), 36))
    h.set(cap, (0, 16.55, 0), tilt=-0.10)
    pom = lump((1.25, 1.25, 1.2), "#ffffff", "#a9c4ee", 3, 11, 7, 0.10, low=-1.4)
    h.set(pom, (0, 21.6, 0.40))
    # the face: coal eyes with a shine, the carrot, the smile
    coal = "#2b2f3d"

    def coal_on(z0, r, squash, a, e, size):
        """A piece of coal on a ball: angle a to the right of the front, e up."""
        p = (r * math.sin(a) * math.cos(e), -r * math.cos(a) * math.cos(e), z0 + r * squash * math.sin(e))
        h.pieces(ball(p, (size, size * 0.72, size), coal, None, 8, 6))
        return p
    for s in (-1, 1):
        x, y, z = coal_on(15.6, 3.18, 0.95, s * 0.40, 0.20, 0.44)
        h.pieces(ball((x - 0.13, y - 0.28, z + 0.16), (0.12, 0.08, 0.12), "#ffffff", None, 6, 4))
        h.pieces(ball((s * 1.75, -2.55, 14.95), (0.42, 0.16, 0.28), "#ffb9c0", None, 8, 5))
    for k in range(6):
        t = (k - 2.5) / 2.5
        coal_on(15.6, 3.2, 0.95, t * 0.42 + 0.03, -0.42 + 0.14 * t * t, 0.17)
    h.pieces(rope([(0, -2.9, 15.6), (-0.15, -4.2, 15.5), (-0.35, -5.5, 15.28)], [0.52, 0.36, 0.06], "#ff8f3a", 7, 9))
    for e in (0.42, 0.05):
        coal_on(10.4, 4.12, 0.92, 0.0, e, 0.42)
    for e in (0.40, 0.02):
        coal_on(4.3, 5.25, 0.92, 0.0, e, 0.46)
    # arms of branches
    for s in (-1, 1):
        base, hand = A((s * 3.4, -0.4, 11.6)), A((s * 7.4, -0.9, 13.9))
        h.pieces(rope([base, (base + hand) / 2 + (0, 0, -0.35), hand], [0.34, 0.26, 0.20], "#8a5a3c", 5, 6, (0, 1, 0)))
        for d in ((s * 1.5, -0.1, 1.3), (s * 1.9, -0.3, 0.1), (s * 0.35, 0.1, 1.7)):
            h.pieces(rope([hand - (s * 0.25, 0, 0.12), hand + A(d)], [0.19, 0.10], "#8a5a3c", 2, 5, (0, 1, 0)))
        mid = base * 0.45 + hand * 0.55
        h.pieces(rope([mid, mid + (s * 0.1, 0, 1.15)], [0.17, 0.08], "#8a5a3c", 2, 5, (0, 1, 0)))
    # the snow at its feet
    for k in range(8):
        a = TAU * k / 8 + 0.2
        q = 1.0 + 0.28 * math.sin(k * 2.4)
        h.set(lump((2.6 * q, 1.5, 1.35 * q), SNOW, SNOW_LOW, k, 10, 4, 0.08), (4.5 * math.sin(a), -0.1, 4.5 * math.cos(a)), a)
    return h


# --- wood ---

def beam(a, b, r, color=WOOD, sides=6):
    return Heap().pieces(rope([a, (A(a, float) + A(b)) / 2, b], r, color, 3, sides, (0.3, 0.2, 1) if abs(b[2] - a[2]) < abs(b[0] - a[0]) + abs(b[1] - a[1]) else (1, 0.1, 0)))


def cap(x, y, z, r):
    return Heap().set(lump((r, r, r * 0.75), "#ffffff", SNOW_LOW, 2, 7, 3, 0.05), (x, z, -y))


def bridge(arena, angle):
    """Planks over the ice from the bank to the island; its railings are solid."""
    a = math.radians(angle)
    r, wide, half, high = 19.75, 3.35, 5.5, 1.15
    x, z = polar(angle, r)
    k = len(arena.bridges)
    n = 22
    v, f, c = [], [], []
    rnd = random.Random(k)
    level = lambda t: 0.05 + high * float(rise(t, 0.32))  # noqa: E731
    for i in range(n):
        tone = mix(WOOD_LIGHT, WOOD, rnd.uniform(0.0, 0.9)) * 1.05
        base = len(v)
        for t, dim in (((i / n) * 2 - 1, 0.80), (((i + 0.86) / n) * 2 - 1, 1.0), (((i + 1) / n) * 2 - 1, 0.55)):
            for u in (-1, 0, 1):
                px, pz = there(x, z, a, u * wide, t * half)
                v.append((px, level(t), pz))
                c.append(tone * dim)
        f += [(base + q * 3 + j, base + q * 3 + j + 1, base + q * 3 + j + 4, base + q * 3 + j + 3) for q in range(2) for j in range(2)]
    arena.deck(v, f, A(c))
    h = Heap()
    for s in (-1, 1):
        side = lambda t, up, out=0.0: (s * (wide + 0.12 + out), -t * half, level(t) + up)  # noqa: E731
        # the beam that carries it, posts, two rails
        way = np.linspace(-1, 1, 11)
        verts, faces, cols = [], [], []
        for i, t in enumerate(way):
            for out, up in ((0.16, 0.10), (0.16, -0.42), (-0.2, -0.42)):
                verts.append(side(t, up, out))
                cols.append(mix(WOOD_DARK, WOOD, 0.6 if up > 0 else 0.1))
            if i:
                q = [((i - 1) * 3 + j, (i - 1) * 3 + j + 1, i * 3 + j + 1, i * 3 + j) for j in range(2)]
                faces += q
        h.faces(verts, faces, A(cols), "paint_both")
        posts = (-0.80, -0.27, 0.27, 0.80)
        for t in posts:
            p = side(t, 0)
            tall = 1.75 if abs(t) > 0.5 else 1.45
            h.set(beam((p[0], p[1], p[2] - 0.7), (p[0], p[1], p[2] + tall), 0.24, WOOD))
            h.set(cap(p[0], p[1], p[2] + tall - 0.05, 0.36))
        for up in (0.62, 1.18):
            h.pieces(rope([side(t, up) for t in np.linspace(-0.84, 0.84, 7)], 0.15, WOOD_LIGHT if up > 1 else WOOD, 9, 6, (1, 0, 0)))
        arena.box(*there(x, z, a, s * (wide + 0.12), 0), 0.26, 4.55, a, 2.4, 0.2, "bridge%d" % k, shade=0)
    arena.set(h, (x, 0, z), a)
    arena.bridges.append([x, z, a, wide - 0.2, half, high])
    for t in (-0.5, 0, 0.5):
        arena.dark(*there(x, z, a, 0, t * half), 3.4, 0.6)


def fence(arena, angle, k):
    """Two pieces of fence that lean on each other in a drift of snow."""
    r = 31.4
    x, z = polar(angle, r)
    yaw = math.radians(angle)
    h = Heap()
    h.set(lump((4.7, 1.75, 0.75), SNOW, SNOW_LOW, 5 + k, 14, 4, 0.06), (0, -0.05, 0))
    h.set(lump((1.7, 1.25, 1.15), SNOW, SNOW_LOW, 8 + k, 10, 4, 0.08), (0.2, -0.05, 0.35))
    h.set(lump((1.2, 1.0, 0.8), SNOW, SNOW_LOW, 9 + k, 9, 4, 0.08), (3.2, -0.05, 0.4))
    for s in (-1, 1):
        a, b = A((s * 0.55, 0.45, 0)), A((s * 4.0, -0.45, 0))
        for p in (a, b):
            h.set(beam(p + (0, 0, -0.2), p + (0, 0, 2.5), 0.30, WOOD))
            h.set(cap(p[0], p[1], 2.45, 0.46))
        for up in (1.05, 1.85):
            h.set(beam(a + (0, -0.1, up), b + (0, -0.1, up + 0.05 * s), 0.21, WOOD_LIGHT))
    arena.set(h, (x, 0, z), yaw)
    arena.box(x, z, 4.6, 1.55, yaw, 2.4, 1.4, "fence%d" % k)


def heap(arena, angle, k):
    """A bank of snow to hide behind."""
    r = 34.9
    x, z = polar(angle, r)
    yaw = math.radians(angle)
    h = Heap()
    for u, v, sx, sy, sz in ((0, 0, 2.5, 1.7, 1.85), (-2.0, 0.1, 1.9, 1.35, 1.35), (2.1, -0.1, 1.8, 1.4, 1.5), (0.7, -0.9, 1.3, 0.9, 0.8)):
        h.set(lump((sx, sy, sz), SNOW, "#86aee8", k * 7 + int(u * 3), 12, 5, 0.07), (u, -0.05, v))
    arena.set(h, (x, 0, z), yaw)
    arena.box(x, z, 3.8, 1.6, yaw, 1.75, 1.5, "heap%d" % k)


def ramps(arena):
    """Mounds of snow, cut off at the sides: there one sees the blue ice."""
    flags = []
    for k, angle in enumerate(RAMPS):
        x, z = polar(angle, 32.1)
        yaw = math.radians(angle + 90)
        sharp = random.Random(k)
        tone = {round(t, 2): sharp.uniform(0, 1) for t in np.linspace(-1, 1, 201)}

        def surface(u, t, y):
            lines = 0.5 + 0.5 * np.sin(u * 3.1 + 0.6 * np.sin(t * 3))
            c = mix("#ffffff", "#8fbdf2", 0.10 + 0.50 * lines * (np.abs(t) > 0.12) + 0.22 * (np.abs(np.abs(t) - 0.5) < 0.25))
            return c

        def side(t, v):
            if v > 0.99:
                return lin("#ffffff")
            return mix("#5f9fd8", "#b4e0fa", 0.20 + 0.55 * v + 0.35 * (tone[round(float(t), 2)] - 0.5))
        arena.ramp(x, z, yaw, surface, side, edge=lambda t, q: 0.55 * (1 - q) * (1 - abs(t)) ** 0.5)
        h = Heap()
        for s, t in ((-1, -0.92), (1, 0.95), (1, -0.9), (-1, 0.9)):  # snow at the corners
            h.set(lump((1.1, 0.9, 0.42), SNOW, SNOW_LOW, k, 8, 3, 0.1), (s * 4.3, -0.05, t * 6.0))
        arena.set(h, (x, 0, z), yaw)
        for s, t in ((-1, 0.0), (1, 0.42)):
            px, pz = there(x, z, yaw, s * 4.05, t * 6.4)
            y = 2.0 * float(rise(t))
            arena.set(beam((0, 0, -0.3), (0, 0, 2.7), 0.075, WOOD_DARK, 5), (px, y, pz))
            flags.append((px, y + 2.62, pz, k))
    # little flags: one mesh, drawn eight times
    import bpy
    v = [(0, 0, 0), (1.15, 0, -0.38), (0, 0, -0.8), (0.55, 0, -0.18), (0.55, 0, -0.60)]
    tint = ["#ff8a3a", "#ffc24a", "#ff8a3a", "#ff9a42", "#ff9a42"]
    first = None
    for i, (x, y, z, k) in enumerate(flags):
        if first is None:
            first = node("ClothFlag0", Heap().faces(v, [(0, 2, 4, 3), (3, 4, 1)], tint, "paint_both"), (x, y, z), None, 0.5)
            continue
        twin = bpy.data.objects.new("ClothFlag%d" % i, first.data)
        bpy.context.collection.objects.link(twin)
        twin.location = (x, -z, y)
        twin.rotation_euler = (0, 0, 0.5 + 0.35 * (i % 3))


# --- round it ---

def barrier(arena):
    """Striped cushions with snow on them; at the front and at the back a bank of snow closes the circle."""
    r = arena.radius
    colors = (RED, BLUE, ORANGE)
    out = [(0.0, -0.1), (0.0, 1.15), (0.28, 1.5), (1.45, 1.5), (1.75, 1.15), (1.75, -0.3)]
    rnd = random.Random(6)
    k = 0
    for start, end in ((9, 171), (189, 351)):
        n = 21
        for i in range(n):
            a, b = start + (end - start) * (i + 0.02) / n, start + (end - start) * (i + 0.98) / n
            way = bow(r, a, b, 0.95)
            c = lin(colors[k % 3])
            k += 1
            tones = (0.90, 1.0, 1.02, 0.86, 0.6)
            arena.round(sweep(way, out, lambda i, j: (c if i % 2 == 0 else lin("#fbf6f2")) * tones[j], flat=True))
            if rnd.random() < 0.62:  # its cap of snow
                w = b - a
                p, q = a + w * rnd.uniform(0.02, 0.3), b - w * rnd.uniform(0.02, 0.3)
                over = bow(r, p, q, 1.0)
                m = len(over) - 1
                lumpy = [0.12 + 0.34 * math.sin(math.pi * min(1, max(0, (j + 0.25) / (m + 0.5)))) ** 0.6 * rnd.uniform(0.8, 1.25) for j in range(m + 1)]
                shape = [(-0.10, 1.12), (0.06, 1.42), (0.45, 1.46), (1.35, 1.46), (1.80, 1.10)]
                h = Heap()
                v, f, c2 = [], [], []
                for j, (x, z, nx, nz) in enumerate(over):
                    for i2, (o, y) in enumerate(shape):
                        y += lumpy[j] * (0, 0.55, 1, 1, 0)[i2] - (0.12 * math.sin(j * 2.1 + k) if i2 in (0, 4) else 0)
                        v.append((x + nx * o, -(z + nz * o), y))
                        c2.append(mix(SNOW_LOW, "#ffffff", (0.25, 0.8, 1, 1, 0.4)[i2]))
                    if j:
                        f += [((j - 1) * 5 + q2, (j - 1) * 5 + q2 + 1, j * 5 + q2 + 1, j * 5 + q2) for q2 in range(4)]
                h.faces(v, [q2[::-1] for q2 in f], A(c2), "paint_both")
                arena.round(h)
    bank = [(0.0, -0.1), (0.05, 0.65), (0.5, 1.25), (1.3, 1.4), (2.3, 0.85), (3.2, 0.2)]
    for a in (0, 180):
        way = bow(r, a - 9.5, a + 9.5, 1.1)
        n = len(way) - 1
        arena.round(sweep(way, bank, lambda i, j: mix(SNOW_LOW, "#ffffff", (0.25, 0.75, 1, 1, 0.8, 0.6)[j]), lift=lambda i: 0.16 * math.sin(i * 1.7) - 0.25 * (i in (0, n)), ends=True))
    for t in np.linspace(0, 360, 72, endpoint=False):
        arena.dark(*polar(t, r + 0.3), 1.6, 0.30)
    # its snowy foot inside
    for t in range(4, 360, 9):
        x, z = polar(t + rnd.uniform(-2, 2), r + 0.12)
        q = rnd.uniform(0.6, 1.25)
        arena.set(lump((1.3 * q, 0.42, 0.26 * q), SNOW, SNOW_LOW, t, 7, 3, 0.1), (x, -0.05, z), math.radians(t))


def fir(seed, tiers=4):
    """A tree under heavy snow, 7.6 m tall."""
    rnd = random.Random(seed)
    h = lathe([(0.62, -0.6), (0.46, 0.4), (0.40, 1.5)], ["#6f4630", "#8a5a3c", "#7a4c33"], 7)
    n = 11
    for k in range(tiers):
        t = k / tiers
        r, z, tall = 2.65 * (1 - 0.72 * t), 1.25 + 5.0 * t, 2.4 - 0.35 * t
        phase = rnd.uniform(0, 6)

        def edge(i, amp, m=5):
            return 1 + amp * math.sin(TAU * i / n * m + phase)
        v, c, f = [], [], []
        rings = [(r * 0.30, z + 0.35, "#1f5a40", 0), (r * 1.0, z - 0.12, "#2f8052", 0.13), (r * 0.93, z + 0.22, "#4aa566", 0.13), (r * 0.95, z + 0.24, SNOW_LOW, 0.20), (r * 0.80, z + 0.62, "#ffffff", 0.10), (r * 0.40, z + tall * 0.68, "#ffffff", 0.0),
                 (0.06 if k == tiers - 1 else r * 0.16, z + tall + (0.55 if k == tiers - 1 else 0), "#ffffff", 0.0)]
        for q, y, tone, amp in rings:
            for i in range(n):
                a = TAU * i / n
                w = q * edge(i, amp)
                v.append((w * math.cos(a), w * math.sin(a), y - (0.22 * (edge(i, amp) - 1) / 0.13 if amp else 0)))
                side = 0.5 + 0.5 * math.cos(a + 2.2)
                c.append(lin(tone) * (0.84 + 0.16 * side) if tone != "#ffffff" else mix("#cfdff8", "#ffffff", 0.3 + 0.8 * side))
        for j in range(len(rings) - 1):
            f += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
        h.faces(v, f, A(c), "paint_both")
    return h


def surroundings(arena):
    trees = [fir(1), fir(2, 3), fir(3)]
    rnd = random.Random(12)
    spots = []
    for a in (24, 60, 66, 73, 104, 112, 150, 157, 204, 211, 246, 253, 284, 291, 299, 334):
        x, z = polar(a + rnd.uniform(-1, 1), rnd.uniform(49.6, 51.6))
        q = rnd.uniform(0.95, 1.35)
        arena.set(trees[a % 3], (x, float(height(A([x]), A([z]))[0]) - 0.15, z), a, q)
        arena.dark(x, z, 3.0, 0.4)
        spots.append(a)
    # poles with strings of lights
    poles = [14, 45, 87, 128, 166, 194, 228, 268, 316, 346]
    ends = []
    for a in poles:
        x, z = polar(a, 49.4)
        y = float(height(A([x]), A([z]))[0])
        h = beam((0, 0, -0.4), (0, 0, 7.4), 0.20, WOOD_DARK, 6)
        h.set(cap(0, 0, 7.35, 0.34))
        h.set(lump((0.9, 0.9, 0.4), SNOW, SNOW_LOW, a, 7, 3), (0, 0, 0))
        arena.set(h, (x, y, z))
        ends.append((a, A((x, y + 7.0, z))))
    for (a, p), (b, q) in zip(ends, ends[1:] + ends[:1]):
        span = (b - a) % 360
        n = max(4, round(span / 4.2))
        r = 49.4
        pts = []
        for i in range(n + 1):
            t = i / n
            x, z = polar(a + span * t, r)
            pts.append((x, -z, p[1] * (1 - t) + q[1] * t - 1.9 * 4 * t * (1 - t) * min(1, span / 35)))
        cable = Heap()
        for u, w in zip(pts, pts[1:]):
            d = A(w) - A(u)
            up = A((0, 0, 0.045))
            cable.faces([A(u) - up, A(w) - up, A(w) + up, A(u) + up], [(0, 1, 2, 3)], ["#6a4a4a"] * 4, "glow")
        for i in range(1, n):
            x, y, z = pts[i]
            v = [(x, y, z - 0.88), (x, y, z - 0.02)] + [(x + 0.33 * math.cos(TAU * j / 5), y + 0.33 * math.sin(TAU * j / 5), z - 0.52) for j in range(5)]
            cable.faces(v, [(0, 2 + (j + 1) % 5, 2 + j) for j in range(5)] + [(1, 2 + j, 2 + (j + 1) % 5) for j in range(5)], ["#fff6c4", "#8a6a4a"] + ["#ffd873"] * 5, "glow")
        arena.round(cable)


def rim(a):
    return 54.2 + 1.3 * math.sin(a * 5 + 0.6) + 0.9 * math.sin(a * 9 + 2) + 0.5 * math.sin(a * 17)


def island(arena):
    """The edge of the floe: snow that hangs over grey-blue ice."""
    n = 120
    rows = [(-0.6, 0.0, "#ffffff"), (0.35, -0.05, "#ffffff"), (0.75, -0.55, "#c6daf6"), (0.35, -0.95, "#8fb0dc"), (0.1, -1.0, "#5f7f9c"), (0.35, -2.1, "#7492ac"), (0.75, -2.7, "#a8dcea"), (1.0, SEA - 0.4, "#8fd0e4")]
    v, c, f = [], [], []
    for i in range(n):
        a = TAU * i / n
        r = rim(a)
        x0, z0 = r * math.sin(a), r * math.cos(a)
        top = float(height(A([x0]), A([z0]))[0])
        for j, (out, y, tone) in enumerate(rows):
            w = r + out + (0.25 * math.sin(i * 2.3 + j) if j in (3, 4, 5) else 0) + (0.35 * math.sin(i * 0.9) if j in (2, 3) else 0)
            v.append((w * math.sin(a), -w * math.cos(a), y + top * (1 - j / 8) if j < 4 else y))
            c.append(lin(tone) * (0.92 + 0.08 * math.sin(i * 1.7) if j > 3 else 1))
        for j in range(len(rows) - 1):
            m = (i + 1) % n
            f.append((i * len(rows) + j, i * len(rows) + j + 1, m * len(rows) + j + 1, m * len(rows) + j))
    arena.round(Heap().faces(v, f, A(c), "paint_both"))


def floe(r, seed, tall=1.1):
    """A flat piece of drifting ice."""
    rnd = random.Random(seed)
    n = 14
    w = [rnd.uniform(0.90, 1.10) for _ in range(n)]
    v, c, f = [], [], []
    for q, y, tone in ((1.02, -0.9, "#6fb4d2"), (1.06, tall * 0.35, "#9ccbe6"), (1.0, tall * 0.8, "#d5e9fb"), (0.88, tall, "#ffffff"), (0.4, tall * 1.08, "#ffffff")):
        for i in range(n):
            a = TAU * i / n
            v.append((r * w[i] * q * math.cos(a), r * w[i] * q * 0.8 * math.sin(a), y))
            c.append(lin(tone))
    for j in range(4):
        f += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    f.append(tuple(4 * n + i for i in range(n)))
    return Heap().faces(v, f, A(c), "paint_both")


def sea(arena):
    n = 48
    v, f = [], []
    for r in (40.0, 80.0, 160.0, 420.0):
        v += [(r * math.sin(TAU * i / n), -r * math.cos(TAU * i / n), 0) for i in range(n)]
    for j in range(3):
        f += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    # looking up
    node("Sea", Heap().faces(v, [q[::-1] for q in f], ["#4f8fc0"] * len(v), "paint", normals=[(0, 0, 1)] * len(v)), (0, SEA, 0))
    rnd = random.Random(3)
    for k, (a, r, size) in enumerate(((-28, 78, 13), (30, 80, 11), (75, 82, 9), (110, 88, 12), (152, 92, 10), (205, 95, 12), (248, 78, 9), (282, 84, 13), (318, 90, 8), (56, 104, 14), (180, 120, 16))):
        x, z = polar(a, r)
        arena.set(floe(size, k), (x, SEA, z), k)
    for k, (a, r, size) in enumerate(((-12, 66, 2.6), (14, 68, 3.4), (52, 67, 2.4), (95, 68, 3.0), (128, 70, 2.5), (170, 72, 3.2), (222, 70, 2.6), (262, 66, 3.0), (302, 68, 2.4))):
        x, z = polar(a, r)
        one = floe(size, 20 + k, 0.7)
        if k % 3 == 0:
            node("BobFloe%d" % (k // 3), one, (x, SEA + 0.05, z))
        else:
            arena.set(one, (x, SEA, z), k)


def evening(a, e):
    """Lilac above, pink below, gold where the sun goes down."""
    near = max(0.0, math.cos(a - SUN))
    c = mix("#ffc79a", "#f6a9c0", float(smooth(0.03, 0.16, e)))
    c = mix(c, "#c39fe0", float(smooth(0.12, 0.34, e)))
    c = mix(c, "#9a92de", float(smooth(0.30, 0.8, e)))
    gold = near ** 5 * float(1 - smooth(0.02, 0.36, e))
    c = mix(c, "#ffd06a", 0.95 * gold)
    return mix(c, "#fff4c4", near ** 40 * float(1 - smooth(0.02, 0.15, e)))


def heaven(arena):
    arena.shine.set(sky(evening, 400, 40, (-0.12, 0.0, 0.03, 0.07, 0.12, 0.18, 0.26, 0.38, 0.6, 1.0, 1.57)))
    # the way of the light on the water and far islands of ice
    arena.shine.set(hills(385, lambda a: 5 + 9 * max(0, math.sin(a * 3 + 1.0)) ** 2 + 4 * max(0, math.sin(a * 11)), lambda a, v: mix(mix("#d9b4dc", "#b9a6e4", v), "#ffcf9a", 0.7 * max(0, math.cos(a - SUN)) ** 5), 90, -8))
    rnd = random.Random(8)
    h = Heap()
    for k in range(13):
        a, e = TAU * (k + rnd.uniform(-0.3, 0.3)) / 13, rnd.uniform(0.11, 0.36)
        long, tall = rnd.uniform(0.18, 0.36), rnd.uniform(0.030, 0.050)
        warm = 0.5 + 0.5 * math.cos(a - SUN)
        n = 24
        v, c, f = [], [], []
        for i in range(n + 1):
            t = i / n
            swell = math.sin(math.pi * t) ** 0.6
            up = tall * swell * (0.62 + 0.26 * math.sin(t * 12 + k) + 0.22 * math.sin(t * 21 + 2 * k))
            for q, tone in ((-tall * 0.30 * swell, mix("#f2b0cc", "#ffd9a0", warm)), (up * 0.35, mix("#f6c3da", "#ffd9b8", warm)), (up, mix("#ecc4ee", "#ffe2cc", warm))):
                aa, ee = a + long * (t - 0.5), e + q
                v.append((380 * math.sin(aa) * math.cos(ee), -380 * math.cos(aa) * math.cos(ee), 380 * math.sin(ee)))
                c.append(tone)
        f = [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(n) for j in range(2)]
        h.faces(v, f, A(c), "glowfar")
    # the path of the sun on the sea
    x, z = math.sin(SUN), math.cos(SUN)
    for i in range(22):
        r = 190 + 9 * i
        w = 3 + 0.05 * r * rnd.uniform(0.5, 1.2)
        off = rnd.uniform(-1, 1) * r * 0.05
        p = [(x * (r + d) + z * (off + u * w), z * (r + d) - x * (off + u * w)) for u, d in ((-1, 0), (0, -1.6), (1, 0), (0, 1.6))]
        h.faces([(a, -b, SEA + 0.12) for a, b in p], [(0, 1, 2, 3)], ["#f0c4b4"] * 4, "glowfar")
    arena.shine.set(h)


def build():
    arena = Arena("snow")
    man = snowman()
    arena.set(man, (0, 0, 0), part=4)
    arena.disc(0, 0, 6.0, 20.0, "snowman", 0.5)
    for a in BRIDGES:
        bridge(arena, a)
    ramps(arena)
    for k, a in enumerate(FENCES):
        fence(arena, a, k)
    for k, a in enumerate(HEAPS):
        heap(arena, a, k)
    barrier(arena)
    surroundings(arena)
    arena.ground(height, colour, rim, [ring(46.0, 120)] + shores(), 2.0, 1.4)
    cracks(arena)
    island(arena)
    sea(arena)
    heaven(arena)
    arena.places(22.5, prizes=(0, 2))
    arena.save({"sky": {"top": "#9a92de", "horizon": "#f6b3b0", "ground": "#6f8fc4"}, "sun": {"color": "#fff0dc", "energy": 0.74, "yaw": -0.95, "pitch": -0.72},
                "ambient": {"color": "#dbe8ff", "energy": 0.74}, "fog": {"color": "#e6bcd8", "density": 0.35, "begin": 90, "end": 420},
                "sea": {"deep": "#3f86b8", "shallow": "#7cc4dc", "foam": "#cfeaf6"}, "dust": "#f6f9ff", "road": "snow"})
