"""The second roads of the kart tracks (KartShape.WAYS, they take as long as the main road): what they lead through. Eight kinds as in docs/references/kart_ways.jpg:
cave (blocks of ice and crystals), jump (striped walls and little flags), marbles (a glass tube with a marble run), xylophone, trunk (hollow, with mushrooms), bridge (planks on
ropes), spiral (neon rings), glass (floating plates); the land of sweets has its own six in kart_sweet_ways.py, the land under the sea in kart_sea_ways.py, the castle of the ghosts in kart_castle_ways.py. Used by kart_road.py for every world: prepare(track) before anything is built, surface(lane, colour) for the paint of
the road, build(world) when the world is saved. Everything is built along the lane with its own metres s, u to the right, up."""
import colorsys
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kart_soft import A, TAU, Heap, ball, lathe, lin, lump, mix, rope, smooth  # noqa: E402

RED, YELLOW, BLUE, GREEN, ORANGE, VIOLET = "#f0503c", "#ffcf3a", "#3f8ff0", "#4cc25a", "#ff9238", "#a57be0"
KEYS = ("#f0503c", "#ff9238", "#ffd23a", "#5fcb58", "#3fa8f0", "#7a6ce8", "#c46fe0")
EDGE = 0.3
FLOATING = ("space", "station")  # worlds without any land


def reach(c, near=7.0):
    """Where the piece stands: from a little behind the split to a little before the join."""
    return c.split_ + near, c.join_ - near


def prepare(track):
    """Bridges do not touch the land; some pieces have walls of their own."""
    for c in track.ways:
        a, b = reach(c)
        if c.kind in ("bridge", "marbles", "macarons", "pearls", "ghosts"):
            c.lifted.append((a + 3, b - 3))
        if c.kind in ("bridge", "marbles", "jump", "macarons", "cream", "pearls", "banquet", "ghosts"):
            c.bare = [(a, b)]


def surface(c, colour):
    """The paint of the road: like the main road in the mouths, then its own."""
    a, b = c.split_ - 6, c.join_ + 6

    def own(s, u, h):
        if c.kind not in KINDS:
            return other(c.kind).paint(c, s, u, h)
        k = abs(u) / h
        wave = 0.5 + 0.5 * math.sin(s * 0.5 + u * 0.7)
        if c.kind == "cave":
            return mix(mix("#a9dcff", "#7fc0f5", wave), "#e8f8ff", 0.5 * float(smooth(0.5, 1.0, k)))
        if c.kind == "jump":
            return mix(mix("#f4faff", "#cfe4fb", 0.6 * wave), "#8fb8ee", 0.35 * float(smooth(0.6, 1.0, k)))
        if c.kind == "marbles":
            return mix("#bfe8f7", "#94cdea", wave)
        if c.kind == "xylophone":
            return lin("#8a5a34")
        if c.kind == "trunk":
            return mix(mix("#b98450", "#8f5f36", wave), "#6f4526", 0.7 * float(smooth(0.6, 1.0, k)))
        if c.kind == "bridge":
            return lin("#6b4526")
        if c.kind == "spiral":
            return mix(mix("#2b2f72", "#3a2f86", wave), "#6a4fd0", 0.5 * float(smooth(0.7, 1.0, k)))
        return lin("#d8ffff")

    def f(s, u, h):
        k = float(smooth(a - 6, a + 6, s) * (1 - smooth(b - 6, b + 6, s)))
        under = lin(colour(c.on(s), u * 1.4, h * 1.4)) if k < 1 else A((0, 0, 0))
        return under if k <= 0 else mix(under, own(s, u, h), k)
    return f


# --- building ---

class Along:
    """Builds along a lane; everything lands in pieces of the world, so that far away ones are not drawn."""

    def __init__(self, world, c):
        self.world, self.c, self.track = world, c, world.track
        self.rnd = random.Random(int(c.start) + 3)
        self.wild = hasattr(world, "heaps")
        self.a, self.b = reach(c)

    def p(self, s, u, up=0.0):
        """In Blender axes."""
        x, y, z = self.c.at(s, u, up)
        return x, -z, y

    def ground(self, x, z):
        """Of the land beside it (never higher than the lane)."""
        own = {"room": lambda: 0.0, "desk": lambda: 0.0}.get(self.track.id)
        return own() if own else self.track.level(x, z)

    def put(self, heap, s, low=None):
        """A heap that is already at its place. low: the simple one (None = the same, False = nothing)."""
        if self.wild:
            self.world.set(heap, (0, 0, 0), s=self.c.on(s), hush=True, low=low)
            return
        far = [] if low is False else solid(low or heap, self.world.gloss)
        self.world.add(solid(heap, self.world.gloss), self.c.on(s) % self.track.n, "way", coarse=[q for q in far if not q.data.materials[0].name.startswith("glow")])


def solid(heap, gloss):
    """The heap as parts of the plain worlds."""
    from stadium_snow import raw
    out = []
    for kind, parts in heap.parts.items():
        rows = np.hstack([np.vstack([v[t].reshape(-1, 3) for v, t, _, _ in parts]), np.vstack([c.reshape(-1, 3) for *_, c in parts]), np.vstack([n.reshape(-1, 3) for _, _, n, _ in parts])])
        _, first, back = np.unique(np.round(rows, 3), axis=0, return_index=True, return_inverse=True)
        faces = [tuple(int(q) for q in f) for f in back.reshape(-1, 3) if len(set(f)) == 3]
        part = raw([(x, z, -y) for x, y, z in rows[first, :3]], faces, rows[first, 3:6], "glow" if kind.startswith("glow") else gloss)
        part.name = "allowedway"
        out.append(part)
    return out


def box(h, corners, colour, kind="paint", light=0.35, skip=()):
    """Eight corners (Blender axes): four of one end, then the same four of the other one. Every face looks outwards."""
    q = A(corners, float)
    middle = q.mean(0)
    v, f, c = [], [], []
    for i, face in enumerate(((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))):
        if i in skip:
            continue
        pts = q[list(face)]
        n = np.cross(pts[1] - pts[0], pts[2] - pts[0])
        if n @ (pts.mean(0) - middle) < 0:
            pts, n = pts[::-1], -n
        n = n / max(np.linalg.norm(n), 1e-9)
        b = len(v)
        v += list(pts)
        f.append((b, b + 1, b + 2, b + 3))
        tone = lin(colour) * (1.0 if kind.startswith("glow") else 1 - light + light * (0.62 + 0.5 * max(n[2], -0.2) + 0.12 * n[0]) / 0.75)
        c += [tone] * 4
    return h.faces(v, f, A(c), kind, flat=True)


def beam(on, h, s0, s1, u0, u1, y0, y1, colour, kind="paint", light=0.35):
    """A box along the lane: from s0 to s1, u0 to u1, y0 to y1."""
    return box(h, [on.p(s, u, y) for s in (s0, s1) for u, y in ((u0, y0), (u1, y0), (u1, y1), (u0, y1))], colour, kind, light)


def round_(on, s, angle, r, base=0.0, tall=1.0):
    """A place on an arch over the road: angle 0 = left edge, pi = right edge."""
    return on.p(s, -math.cos(angle) * r, base + math.sin(angle) * r * tall)


def arch(on, h, s0, s1, r0, r1, a0, a1, colour, base=0.0, tall=1.0, kind="paint", light=0.35):
    box(h, [round_(on, s, a, r, base, tall) for s in (s0, s1) for a, r in ((a0, r0), (a1, r0), (a1, r1), (a0, r1))], colour, kind, light)


def spike(h, points, tip, colour, dark, kind="paint"):
    """A thing with a point, like an icicle."""
    n = len(points)
    v = [A(q, float) for q in points] + [A(tip, float)]
    return h.faces(v, [(i, (i + 1) % n, n) for i in range(n)] + [((i + 1) % n, i, n) for i in range(n)], [dark] * n + [colour], kind)


def ring(on, h, s, r, thick, colour, base, sides=22, around=5, kind="glow", part=TAU, first=0.0):
    """A hoop round the road."""
    v, f = [], []
    n = sides + (0 if part >= TAU - 0.01 else 1)
    for i in range(n):
        a = first + part * i / sides
        for j in range(around):
            b = TAU * j / around
            q = r + thick * math.cos(b)
            v.append(on.p(s + thick * math.sin(b), -math.cos(a) * q, base + math.sin(a) * q))
    for i in range(sides):
        k = (i + 1) % n
        for j in range(around):
            m = (j + 1) % around
            f.append((i * around + j, i * around + m, k * around + m, k * around + j))
    tint = A([mix(colour, "#ffffff", 0.55 * max(0.0, math.cos(TAU * j / around + 2.6))) for _ in range(n) for j in range(around)])
    return h.faces(v, f, tint, kind, shade=0.0 if kind.startswith("glow") else 0.3)


def mushroom(size, cap="#f0503c", dots=True):
    h = Heap().pieces(rope([(0, 0, -0.3), (0.05, 0, 0.9)], [0.30, 0.22], "#fff1d8", 3, 7, (0, 1, 0)))
    h.set(lathe([(0.10, 0.75), (0.85, 0.72), (0.98, 0.92), (0.72, 1.35), (0.30, 1.58), (0.0, 1.62)], ["#ffe6c8", "#ffe6c8", cap, cap, mix(cap, "#ffffff", 0.2), mix(cap, "#ffffff", 0.25)], 10))
    if dots:
        for i in range(5):
            a = TAU * i / 5 + 0.4
            h.pieces(ball((0.74 * math.cos(a), 0.74 * math.sin(a), 1.22), (0.15, 0.15, 0.08), "#fff8ea", None, 6, 3))
    return Heap().set(h, size=size)


def mouth(on):
    """Big arrows on the ground that lead into it, soft balls behind the tips of the walls."""
    c, track, world = on.c, on.track, on.world
    rim, light = {"cave": ("#3f8ff0", "#ffffff"), "jump": ("#f0503c", "#ffffff"), "spiral": ("#8a3fe0", "#8ff4ff"), "glass": ("#3f6fe0", "#c8fff6"), **({} if c.kind in KINDS else other(c.kind).RIMS)}.get(c.kind, ("#2f9fd8", "#ffffff"))
    for k in range(4):
        s = c.split_ - 13 + 5.0 * k
        for w, colour, up in ((1.5, rim, 0.05), (1.0, light, 0.065)):
            for side in (-1, 1):
                d = (1.5 - w) / 2
                pts = [(s + 1.7 + d, 0), (s + 1.7 + d + w, 0), (s + d + w - 0.4, side * (2.7 - d)), (s + d - 0.4, side * (2.7 - d))]
                world.floor([c.at(q, u, up + c.sink(q) + c.rise(q)) for q, u in pts], [(0, 1, 2, 3)], [colour] * 4)
    for start, step in ((c.split_, 0.5), (c.join_, -0.5)):
        s = start
        while c.split_ - 1 < s < c.join_ + 1:
            s += step
            x, y, z = c.at(s)
            d = np.hypot(track.xz[:, 0] - x, track.xz[:, 1] - z)
            i = int(d.argmin())
            free = d[i] - track.half_[i] - c.half(s)
            if free > 2.4:
                t = (c.half(s) + free / 2) / d[i]
                h = Heap()
                for r, up, colour in ((1.05, 0.5, rim), (0.95, 1.25, light), (0.78, 1.9, rim)):
                    h.pieces(ball((x + (track.xz[i, 0] - x) * t, -(z + (track.xz[i, 1] - z) * t), y + up - 0.3), (r, r, 0.5), colour, None, 12, 5))
                on.put(h, s)
                break


def slab(on, colours, a=None, b=None, more=0.62, deep=0.75, step=4.0):
    """What is below a road in the air: its sides and its belly."""
    c = on.c
    a, b = 2.0 if a is None else a, c.n - 2.0 if b is None else b
    n = max(1, round((b - a) / step))
    for k in range(n):
        s0, s1 = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
        apart = [c.split_ < s < c.join_ for s in (s0, s1)]
        rows = []
        for s, free in zip((s0, s1), apart):
            h = c.half(s)
            left, right = -h - more, h + more
            if not free:
                if c.side > 0:
                    left = -h + 0.8
                else:
                    right = h - 0.8
            rows.append((s, left, right))
        h = Heap()
        box(h, [on.p(s, u, y) for s, l, r in rows for u, y in ((l, -deep), (r, -deep), (r, -0.07), (l, -0.07))], colours[k % len(colours)], light=0.45)
        on.put(h, (s0 + s1) / 2)


# --- the eight kinds ---

def cave(on):
    """A tunnel of blocks of ice under a cap of snow, icicles in its mouths, big crystals around it."""
    import kart_valley as valley
    c = on.c
    middle, long, n = (on.a + on.b) / 2, min(36.0, (on.b - on.a) * 0.62), 9
    a, rows = middle - long / 2, round(long / 3.0)
    for k in range(rows):
        s0, s1 = a + long * k / rows, a + long * (k + 1) / rows
        h, low = Heap(), Heap()
        shift = 0.5 * (k % 2)
        for i in range(n + (k % 2)):
            a0, a1 = (max(0.0, min(1.0, (i + q - shift) / n)) * math.pi for q in (0, 1))
            if a1 - a0 < 0.05:
                continue
            tone = mix("#8fcdf7", "#d3f0ff", on.rnd.random())
            arch(on, h, s0 + 0.06, s1 - 0.06, 6.55, 7.75 + 0.35 * on.rnd.random(), a0 + 0.012, a1 - 0.012, tone, -0.1, 1.06)
        for i in range(5):
            arch(on, low, s0, s1, 6.55, 7.9, math.pi * i / 5, math.pi * (i + 1) / 5, mix("#9fd6fa", "#ffffff", 0.5 if i == 2 else 0.1), -0.1, 1.06)
        for i in range(5):  # the snow on it
            a0 = math.pi * (0.24 + 0.104 * i)
            arch(on, h, s0 - 0.02, s1 + 0.02, 7.7, 8.5 + 0.3 * math.sin(k * 1.7 + i * 2.1) - 0.5 * abs(i - 2) / 2, a0, a0 + math.pi * 0.104, "#f8fcff", -0.1, 1.06, light=0.2)
        for side in (-1, 1):
            if k % 3 == 1:
                x, y, z = on.p(s0, side * 6.25, 3.4)
                h.pieces(ball((x, y, z), (0.34, 0.34, 0.44), "#fff2b0", None, 7, 5), kind="glow")
        on.put(h, (s0 + s1) / 2, low)
    for s, way in ((a, -1), (a + long, 1)):
        h = Heap()
        for i in range(9):  # icicles
            q = math.pi * (0.16 + 0.68 * i / 8)
            top = A(round_(on, s - way * 0.3, q, 6.7, -0.1, 1.06))
            deep = 0.7 + 1.0 * on.rnd.random()
            t = A(c.way(s))
            along, across = A((t[0], -t[1], 0)) * 0.22, A((t[1], t[0], 0)) * 0.26
            spike(h, [top + along, top + across, top - along, top - across], top - A((0, 0, deep)), "#ffffff", "#8fd0f8")
        on.put(h, s, False)
        for side in (-1, 1):
            for k, (out, tall, colour) in enumerate(((9.3, 5.6, "#b48cf5"), (11.4, 3.8, "#7fe6dc"))):
                x, y, z = c.at(s + way * (0.5 - 2.5 * k), side * out, -0.5)
                if on.track.gap(x, z) > 0.9:
                    on.put(Heap().set(valley.crystal(colour, k + 2 * side, 5, tall), (x, y, z), side * 0.5), s)


def jump(on):
    """The hill of the ski jump: striped walls, poles with strings of little flags."""
    c = on.c
    stripes = (RED, "#ffffff", BLUE, "#ffffff", YELLOW, "#ffffff")
    n = round((on.b - on.a) / 1.7)
    for first in range(0, n, 6):
        h, low = Heap(), Heap()
        for k in range(first, min(n, first + 6)):
            s0, s1 = (on.a + (on.b - on.a) * q / n for q in (k, k + 1))
            for side in (-1, 1):
                e = c.half(s0) + 0.08
                up = c.rise(s0) if s1 <= c.ramps[0] + 0.01 else 0.0 if c.ramps else 0.0
                beam(on, h, s0, s1, side * e, side * (e + 0.42), -0.5, 1.02 + 0.6 * up, stripes[k % 6])
                beam(on, h, s0, s1, side * (e - 0.05), side * (e + 0.5), 1.0 + 0.6 * up, 1.16 + 0.6 * up, "#f4f9ff", light=0.2)
                beam(on, h, s0, s1, side * (e + 0.45), side * (e + 0.75), 0.25, 0.6, "#a8683a")
        for side in (-1, 1):
            s0, s1 = (on.a + (on.b - on.a) * q / n for q in (first, min(n, first + 6)))
            beam(on, low, s0, s1, side * (c.half(s0) + 0.08), side * (c.half(s0) + 0.6), -0.4, 1.12, mix(stripes[first % 5], "#ffffff", 0.45))
        on.put(h, on.a + (on.b - on.a) * (first + 3) / n, low)
    gap = 9.5
    m = round((on.b - on.a) / gap)
    for side in (-1, 1):
        for k in range(m + 1):
            s = on.a + (on.b - on.a) * k / m
            h = Heap()
            foot, top = on.p(s, side * 6.35, -1.5), on.p(s, side * 6.35, 4.6)
            h.pieces(rope([foot, top], [0.17, 0.14], "#a8683a", 2, 6, (1, 0.3, 0)), ball(top, (0.26, 0.26, 0.26), YELLOW, None, 8, 5))
            on.put(h, s, Heap().pieces(rope([foot, top], [0.18, 0.18], "#a8683a", 2, 3, (1, 0.3, 0))))
            if k == m:
                break
            e = on.a + (on.b - on.a) * (k + 1) / m
            h = Heap()
            for i in range(9):
                q = [(s + (e - s) * (i + j) / 9, 4.45 - 0.9 * math.sin(math.pi * (i + j) / 9)) for j in (0, 0.5, 1)]
                pts = [on.p(q[0][0], side * 6.35, q[0][1]), on.p(q[2][0], side * 6.35, q[2][1]), on.p(q[1][0], side * 6.35, q[1][1] - 0.85)]
                h.faces(pts * 2, [(0, 1, 2), (5, 4, 3)], [(RED, YELLOW, BLUE, GREEN)[(i + k) % 4]] * 6)
            on.put(h, (s + e) / 2)
    for q in (0.30, 0.78):  # and across the road
        s = on.a + (on.b - on.a) * q
        h = Heap()
        for side in (-1, 1):
            h.pieces(rope([on.p(s, side * 6.9, -1.5), on.p(s, side * 6.9, 7.6)], [0.24, 0.2], "#a8683a", 2, 7, (1, 0.3, 0)))
        for i in range(13):
            x = [(-6.9 + 13.8 * (i + j) / 13) for j in (0, 0.5, 1)]
            y = [7.5 - 0.9 * math.sin(math.pi * (i + j) / 13) for j in (0, 0.5, 1)]
            pts = [on.p(s, x[0], y[0]), on.p(s, x[2], y[2]), on.p(s, x[1], y[1] - 1.05)]
            h.faces(pts * 2, [(0, 1, 2), (5, 4, 3)], [(RED, "#ffffff", BLUE, YELLOW)[i % 4]] * 6)
        on.put(h, s)


def marbles(on):
    """A tube of glass on a tower of toy bars; marbles roll over its top. The glass itself is a node of its own (Glass*, see kart_world.gd)."""
    c = on.c
    r, base = 6.95, 3.3
    colours = (RED, BLUE, YELLOW, GREEN)
    slab(on, ("#a8d8ec",), on.a - 2, on.b + 2, 0.5, 0.5)
    m = round((on.b - on.a) / 3.0)
    for k in range(m):
        s0, s1 = (on.a + (on.b - on.a) * q / m for q in (k, k + 1))
        h = Heap()
        for side in (-1, 1):
            beam(on, h, s0 + 0.05, s1 - 0.05, side * 5.46, side * 5.95, -0.3, 0.62, colours[(k + (side > 0) * 2) % 4])
        on.put(h, (s0 + s1) / 2)
    n = max(3, round((on.b - on.a) / 11.0))
    for k in range(n + 1):
        s = on.a + (on.b - on.a) * k / n
        h, low = Heap(), Heap()
        colour = colours[k % 4]
        for i in range(18):
            a0, a1 = TAU * i / 18, TAU * (i + 1) / 18
            arch(on, h, s - 0.6, s + 0.6, r, r + 0.62, a0, a1, colour, base)
        for i in range(8):
            arch(on, low, s - 0.6, s + 0.6, r, r + 0.62, TAU * i / 8, TAU * (i + 1) / 8, colour, base)
        for side in (-1, 1):  # the tower
            x, y, z = c.at(s, side * 7.0)
            down = y - on.ground(x, z)
            if on.track.gap(x, z) < 0.8 or down < 0.5:
                continue
            for q in (-1.5, 1.5):
                beam(on, h, s + q - 0.33, s + q + 0.33, side * 6.7, side * 7.36, -down - 0.6, base - 0.3, colours[(k + 1 + int(q > 0)) % 4])
                beam(on, low, s + q - 0.33, s + q + 0.33, side * 6.7, side * 7.36, -down - 0.6, base - 0.3, colours[(k + 1 + int(q > 0)) % 4])
            beam(on, h, s - 1.5, s + 1.5, side * 6.85, side * 7.2, -0.9, -0.4, colours[(k + 3) % 4])
        on.put(h, s, low)
        if k == n:
            break
        e = on.a + (on.b - on.a) * (k + 1) / n
        h = Heap()
        for u in (-0.75, 0.75):
            for j in range(2):
                s0, s1 = s + (e - s) * j / 2, s + (e - s) * (j + 1) / 2
                beam(on, h, s0, s1, u - 0.16, u + 0.16, base + r + 0.55, base + r + 0.85, "#ffffff")
        for j in range(3):
            x = on.p(s + (e - s) * (j + 0.35 + 0.3 * on.rnd.random()) / 3, 0, base + r + 1.75)
            tone = (RED, YELLOW, BLUE, GREEN, ORANGE, VIOLET)[(k * 3 + j) % 6]
            h.pieces(ball(x, (1.15,) * 3, tone, None, 12, 8), ball(A(x) + A((-0.45, 0.45, 0.72)), (0.26, 0.26, 0.2), "#ffffff", None, 6, 4))
        on.put(h, (s + e) / 2)
    v, f, col = [], [], []
    m = round((on.b - on.a) / 3.5)
    for i in range(m + 1):
        for j in range(16):
            v.append(round_(on, on.a + (on.b - on.a) * i / m, TAU * j / 16, r - 0.05, base))
            shine = max(0.0, math.cos(TAU * j / 16 - math.pi * 0.36)) ** 6
            col.append(mix("#9fdcf5", "#ffffff", 0.25 + 0.75 * shine))
    for i in range(m):
        for j in range(16):
            q = (i * 16 + j, i * 16 + (j + 1) % 16, (i + 1) * 16 + (j + 1) % 16, (i + 1) * 16 + j)
            f += [q, q[::-1]]
    from stadium_snow import raw
    part = raw([(x, z, -y) for x, y, z in v], f, col, "glow")
    part.name = part.data.name = "Glass%d" % int(c.start)


def xylophone(on):
    """Bars in all colours across the road, big wooden rails under them, two mallets beside it."""
    c, world = on.c, on.world
    n = round((on.b - on.a) / 3.1)
    world.bars.append([on.track.sides.index(c) + 1, round(on.a, 1), round(on.b, 1), n])
    for k in range(n):
        s0, s1 = on.a + (on.b - on.a) * k / n + 0.16, on.a + (on.b - on.a) * (k + 1) / n - 0.16
        colour, e = KEYS[k % 7], c.half(s0) - 0.05
        verts, cols = [], []
        for s, t in ((s0, -0.1), (s0 + 0.22, 0.42), (s1 - 0.22, 0.16), (s1, -0.12)):
            for u in (-e, 0.0, e):
                verts.append(c.at(s, u, 0.045 + c.rise(s)))
                cols.append(mix(colour, "#ffffff", t) if t > 0 else lin(colour) * (1 + 2 * t))
        world.floor(verts, [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(3) for j in range(2)], cols)
        for side in (-1, 1):
            m = (s0 + s1) / 2
            for r, tone, up in ((0.62, lin(colour) * 0.6, 0.06), (0.46, lin("#fff3d8"), 0.075)):
                pts = [(m + r * math.cos(TAU * i / 8), side * (e - 1.0) + r * math.sin(TAU * i / 8)) for i in range(8)]
                world.floor([c.at(s, u, up + c.rise(s)) for s, u in pts], [tuple(range(8))], [tone] * 8)
        h = Heap()
        for side in (-1, 1):  # they stick out behind the walls
            x, _, z = c.at((s0 + s1) / 2, side * (c.half(s0) + 2.1))
            if on.track.gap(x, z) > 0.4:
                beam(on, h, s0, s1, side * (c.half(s0) + 1.05), side * (c.half(s0) + 2.7), 0.35, 0.85, colour)
                beam(on, h, s0 - 0.16, s1 + 0.16, side * (c.half(s0) + 1.3), side * (c.half(s0) + 2.2), -0.7, 0.33, "#c98a4e")
        if h.parts:
            on.put(h, (s0 + s1) / 2)
    for q, turn in ((0.3, 0.35), (0.72, -0.3)):
        s = on.a + (on.b - on.a) * q
        h = Heap()
        a, b = (on.p(s + 7 * k * math.cos(turn), c.side * (11.5 + 7 * k * math.sin(turn)), 0) for k in (-1, 1))
        a, b = ((x, y, on.ground(x, -y) + 1.5) for x, y, _ in (a, b))
        if min(on.track.gap(p[0], -p[1]) for p in (a, b)) > 2.4:
            h.pieces(rope([a, b], [0.42, 0.36], "#d9a05c", 4, 8, (0, 0, 1)), ball(b, (1.75,) * 3, RED if q < 0.5 else BLUE, None, 14, 10))
            on.put(h, s)


def hoop(on, h, s0, s1, r, q0, q1, colour):
    """A piece of the inner side of a tunnel, that shines a little."""
    v = [round_(on, s, q, r, -0.2, 1.05) for s, q in ((s0, q0), (s1, q0), (s1, q1), (s0, q1))]
    a, b, d = (A(v[k], float) - A(v[0], float) for k in (1, 3, 2))
    into = A(on.p((s0 + s1) / 2, 0, 1.0), float) - A(v[0], float) - d / 2
    h.faces(v, [(0, 1, 2, 3) if np.dot(np.cross(a, b), into) > 0 else (3, 2, 1, 0)], [colour] * 4, "glow", flat=True)


def trunk(on):
    """A hollow tree over the road: bark, pale edges, moss and mushrooms, warm lamps in it."""
    c = on.c
    middle, long, n = (on.a + on.b) / 2, min(38.0, (on.b - on.a) * 0.64), 12
    a, rows = middle - long / 2, round(long / 4.0)
    thick = [7.7 + 0.75 * on.rnd.random() for _ in range(n)]
    tones = [mix("#8a5a34", "#b07a48", on.rnd.random()) for _ in range(n)]
    for k in range(rows):
        s0, s1 = a + long * k / rows, a + long * (k + 1) / rows
        h, low = Heap(), Heap()
        for i in range(n):
            r = thick[i] + 0.25 * math.sin(k * 1.9 + i * 2.3)
            arch(on, h, s0, s1, 6.6, r, math.pi * i / n - 0.02, math.pi * (i + 1) / n + 0.02, tones[i], -0.2, 1.05)
        for i in range(n):  # inside the wood is pale and lights up, so that nobody drives into the dark
            hoop(on, h, s0 - 0.02, s1 + 0.02, 6.55, math.pi * i / n - 0.02, math.pi * (i + 1) / n + 0.02, ("#dea365", "#d3985a", "#d99e60")[(i + k * 2) % 3])
        for i in range(5):
            arch(on, low, s0, s1, 6.6, 8.0, math.pi * i / 5, math.pi * (i + 1) / 5, "#9a6a3e", -0.2, 1.05)
        for i in range(3):  # moss
            q = math.pi * (0.22 + 0.24 * i + 0.1 * on.rnd.random())
            x = round_(on, (s0 + s1) / 2 + on.rnd.uniform(-1, 1), q, 8.05, -0.2, 1.05)
            h.set(lump((2.0, 1.5, 0.75), "#9fdc52", "#5fa838", k * 5 + i, 8, 4, 0.12), (x[0], x[2] - 0.35, -x[1]), c.yaw(s0))
        if k % 2:
            for side in (-1, 1):
                h.pieces(ball(on.p(s0, side * 5.0, 4.1), (0.62, 0.62, 0.42), "#ffd23c" if side > 0 else "#7fe6ff", None, 8, 5), kind="glow")   # shining mushrooms
                h.pieces(ball(on.p(s0, side * 5.1, 3.6), (0.24, 0.24, 0.5), "#fff6d8", None, 6, 4), kind="glow")
            h.pieces(ball(on.p(s0, 0, 6.55), (0.5, 0.5, 0.3), "#ffd23c", None, 8, 4), kind="glow")
        if k % 3 == 1:
            q = math.pi * (0.34 + 0.3 * (k % 2))
            x = round_(on, s0, q, 8.1, -0.2, 1.05)
            h.set(mushroom(1.5, "#f0503c" if k % 2 else "#ff9238"), (x[0], x[2] - 0.2, -x[1]))
        on.put(h, (s0 + s1) / 2, low)
    for s, way in ((a, -1), (a + long, 1)):
        h = Heap()
        for i in range(n):  # the cut edge of the wood
            r = thick[i] + 0.1
            arch(on, h, s, s + way * 0.35, 6.5, r, math.pi * i / n, math.pi * (i + 1) / n, "#e6bd84", -0.2, 1.05)
            arch(on, h, s + way * 0.3, s + way * 0.42, 7.0, 7.25, math.pi * i / n, math.pi * (i + 1) / n, "#b98450", -0.2, 1.05)
        for side in (-1, 1):
            if on.track.gap(*[c.at(s + way * 1.5, side * 9.6)[i] for i in (0, 2)]) < 1.2:
                continue
            h.pieces(rope([on.p(s, side * 7.6, 3.0), on.p(s + way * 0.8, side * 8.6, 1.0), on.p(s + way * 2.2, side * 10.4, -0.6)], [1.0, 0.75, 0.25], "#8a5a34", 6, 7, (0, 0, 1)))
            for d, out, size, cap in ((2.6, 8.9, 2.3, "#f0503c"), (4.4, 8.2, 1.3, "#ff9238"), (1.2, 11.6, 1.6, "#ff9238")):
                x, y, z = c.at(s + way * d, side * out, -0.2)
                if on.track.gap(x, z) > 0.4 + size:
                    h.set(mushroom(size, cap), (x, y, z), d)
        on.put(h, s)


def bridge(on):
    """Planks on ropes high over the plants."""
    c, world = on.c, on.world
    n = round((on.b - on.a) / 1.55)
    for first in range(0, n, 8):
        h, low = Heap(), Heap()
        for k in range(first, min(n, first + 8)):
            s0, s1 = on.a + (on.b - on.a) * k / n + 0.05, on.a + (on.b - on.a) * (k + 1) / n - 0.05
            tone, e = mix("#c98f52", "#a56c38", on.rnd.random()), c.half(s0) + 0.55 + 0.25 * on.rnd.random()
            beam(on, h, s0, s1, -e, e, -0.34, -0.03, tone)
            verts = [c.at(s, u, 0.045) for s in (s0, s1) for u in (-c.half(s0), 0, c.half(s0))]
            world.floor(verts, [(0, 1, 4, 3), (1, 2, 5, 4)], [tone, lin(tone) * 1.1, tone] * 2)
        s0, s1 = (on.a + (on.b - on.a) * q / n for q in (first, min(n, first + 8)))
        beam(on, low, s0, s1, -6.0, 6.0, -0.34, -0.05, "#a87240")
        on.put(h, (s0 + s1) / 2, low)
    m = max(2, round((on.b - on.a) / 14.0))
    for side in (-1, 1):
        u = side * 6.05
        for k in range(m + 1):
            s, big = on.a + (on.b - on.a) * k / m, k in (0, m)
            x, y, z = c.at(s, u)
            down = max(1.0, y - on.ground(x, z) + 1.0)
            h = Heap().pieces(rope([on.p(s, u, -down), on.p(s, u, 4.6 if big else 3.2)], [0.55, 0.42] if big else [0.34, 0.28], "#8a5a34", 3, 8, (1, 0.3, 0)))
            top = on.p(s, u, 4.6 if big else 3.2)
            h.pieces(ball(top, (0.6 if big else 0.4,) * 2 + (0.2,), "#c98f52", None, 8, 4))
            for q in (0.35, 0.6, 0.85) if big else (0.3,):
                h.pieces(ball(A(top) - A((0, 0, q)), (0.58 if big else 0.42,) * 2 + (0.13,), "#e8c487", None, 8, 4))
            on.put(h, s)
            if k == m:
                break
            e = on.a + (on.b - on.a) * (k + 1) / m
            h, low = Heap(), Heap()
            t = np.linspace(0, 1, 9)
            high = 2.9 - 1.35 * np.sin(math.pi * t)
            tops = [on.p(s + (e - s) * q, u, y) for q, y in zip(t, high)]
            h.pieces(rope(tops, [0.15], "#e8c487", 10, 5, (0, 0, 1)))
            h.pieces(rope([on.p(s + (e - s) * q, u, 0.55) for q in t], [0.12], "#e8c487", 8, 5, (0, 0, 1)))
            for q, y in list(zip(t, high))[1:-1]:
                h.pieces(rope([on.p(s + (e - s) * q, u, -0.1), on.p(s + (e - s) * q, u, y)], [0.08], "#d8b074", 2, 4, (1, 0.2, 0)))
            low.pieces(rope([tops[0], tops[4], tops[-1]], [0.18], "#e8c487", 5, 3, (0, 0, 1)))
            on.put(h, (s + e) / 2, low)


def spiral(on):
    """A road between the stars through a long row of neon rings."""
    c, world = on.c, on.world
    if on.track.id in FLOATING:
        slab(on, ("#4a3fb0", "#3a3494"))
    n = max(4, round((on.b - on.a) / 7.0))
    for k in range(n + 1):
        s = on.a + (on.b - on.a) * k / n
        h = Heap()
        ring(on, h, s, 7.5 + 0.55 * math.sin(k * 1.05), 0.30, ("#45e0ff", "#ff6fe0")[k % 2], 2.9)
        on.put(h, s)
    for u, colour, wide in ((-4.75, "#ff8f7a", 0.2), (4.75, "#ff8f7a", 0.2)):
        verts, faces = [], []
        m = round((c.join_ - c.split_) / 3)
        for i in range(m + 1):
            s = c.split_ + (c.join_ - c.split_) * i / m
            verts += [c.at(s, u - wide / 2, 0.05 + c.rise(s)), c.at(s, u + wide / 2, 0.05 + c.rise(s))]
            faces += [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2)] if i < m else []
        world.floor(verts, faces, [colour] * len(verts))
    for i in range(round((on.b - on.a) / 7.0)):
        s = on.a + 7.0 * i + 1
        world.floor([c.at(q, u, 0.05 + c.rise(q)) for q, u in ((s, -0.2), (s + 3.2, -0.2), (s + 3.2, 0.2), (s, 0.2))], [(0, 1, 2, 3)], ["#9ff2ff"] * 4)


def glass(on):
    """Plates of glass side by side, more of them float around; little stars look on."""
    c, world = on.c, on.world
    floating = on.track.id in FLOATING
    slab(on, ("#7fdcf0", "#a8a4f5"), *((None, None) if floating else (on.a - 4, on.b + 4)))
    n = round((on.b - on.a) / 3.6)
    for k in range(n):
        s0, s1 = on.a + (on.b - on.a) * k / n + 0.12, on.a + (on.b - on.a) * (k + 1) / n - 0.12
        for j in range(3):
            e = c.half(s0)
            u0, u1 = -e + 2 * e * j / 3 + 0.12, -e + 2 * e * (j + 1) / 3 - 0.12
            tone = lin(colorsys.hsv_to_rgb(0.50 + 0.24 * ((k * 0.37 + j * 0.61) % 1.0), 0.42, 0.93))
            base = [c.at(s, u, 0.05 + c.rise(s)) for s, u in ((s0, u0), (s1, u0), (s1, u1), (s0, u1))]
            world.floor(base, [(0, 1, 2, 3)], [tone * 0.9, tone, mix(tone, "#ffffff", 0.65), tone])
            inner = [c.at(s, u, 0.062 + c.rise(s)) for s, u in ((s0 + 0.4, u0 + 0.5), (s0 + 1.0, u0 + 0.5), (s1 - 0.3, u1 - 0.9), (s1 - 0.3, u1 - 0.4))]
            world.floor(inner, [(0, 1, 2, 3)], [mix(tone, "#ffffff", 0.6)] * 4)
    for k in range(round((on.b - on.a) / 5.0)):
        s = on.a + 5.0 * k + on.rnd.uniform(0, 3)
        for side in (-1, 1):
            out, up = on.rnd.uniform(8.6, 15.0), on.rnd.uniform(0.2, 4.5)
            x, y, z = c.at(s, side * out, up)
            size = on.rnd.uniform(1.0, 2.2)
            if on.track.gap(x, z) < size + 1.2:
                continue
            h = Heap()
            tone = lin(colorsys.hsv_to_rgb(on.rnd.uniform(0.48, 0.76), 0.45, 0.95))
            if k % 3 == 2:
                from kart_soft import star
                h.set(star(size * 0.75, "#ffcf3a", "#fff3a0"), (x, y + 1, z), c.yaw(s) + math.pi)
            else:
                box(h, [(px, py, pz) for pz in (-0.2, 0.2) for px, py in ((-size, -size), (size, -size), (size, size), (-size, size))], tone)
                box(h, [(px * 1.04, py * 1.04, pz) for pz in (-0.06, 0.06) for px, py in ((-size, -size), (size, -size), (size, size), (-size, size))], "#e8ffff", "glow")
                h = Heap().set(h, (x, y, z), on.rnd.uniform(0, 1.5), tilt=on.rnd.uniform(-0.25, 0.25), roll=on.rnd.uniform(-0.25, 0.25))
            on.put(h, s, None)


def stack(on):
    """What carries a road that lies higher than the floor of the room: pages of books."""
    c, h = on.c, {}
    n = round(c.n / 2.6)
    for k in range(n):
        s0, s1 = c.n * k / n, c.n * (k + 1) / n
        if any(a < s1 and s0 < b for a, b in c.lifted):
            continue
        for side in (-1, 1):
            ends = [c.at(s, side * (c.half(s) + 0.4)) for s in (s0, s1)]
            if all(on.track.gap(x, z) < 0.25 for x, _, z in ends) or max(y for _, y, _ in ends) < 0.15:
                continue
            v, f, col = [], [], []
            for j in range(6):
                for (x, y, z), t in ((ends[0], j), (ends[1], j), (ends[1], j + 1), (ends[0], j + 1)):
                    v.append((x, -z, max(0.0, y - 0.03 - (0.12 if on.track.gap(x, z) < 0.25 else 0.0)) * t / 6))
                f.append(tuple(range(j * 4, j * 4 + 4))[::side])
                col += [mix("#fff6e2", "#e3cfa6", 0.75 * (j % 2) + 0.2 * (k % 2)) * (0.72 + 0.28 * t / 6) for t in (j, j, j + 1, j + 1)]
            heap = h.setdefault(int(s0 // 24), Heap())
            heap.faces(v, f, A(col))
    for k, heap in h.items():
        on.put(heap, k * 24 + 12)


KINDS = {"cave": cave, "jump": jump, "marbles": marbles, "xylophone": xylophone, "trunk": trunk, "bridge": bridge, "spiral": spiral, "glass": glass}


def other(kind):
    """The file with the pieces of a newer land: every kind has a function, the colours of its arrows (RIMS) and a paint()."""
    import kart_castle_ways
    import kart_sea_ways
    import kart_sweet_ways
    return next(q for q in (kart_castle_ways, kart_sea_ways, kart_sweet_ways) if kind in q.RIMS)


def build(world):
    for c in world.track.ways:
        on = Along(world, c)
        if c.kind in KINDS:
            KINDS[c.kind](on)
        else:
            getattr(other(c.kind), c.kind)(on)
        mouth(on)
        if world.track.id in ("room", "desk"):
            stack(on)
        print("model   second road %s: %.0f to %.0f of %d" % (c.kind, on.a, on.b, c.n))
