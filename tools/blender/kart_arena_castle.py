"""The arena in the courtyard of the castle (docs/references/kart_arena_castle.jpg): a huge cauldron that bubbles, with two ghosts in it, old books as ramps, a pumpkin to drive
through, a bridge of stone over water that shines, haystacks, walls with teeth, four towers and a moon that smiles. The plan: kart_arena_plan.py, the kit: kart_arena.py.
Usage: tools/blender/build.sh "kart_arena.py castle" """
import random

import kart_arena_plan as plan
import kart_ghosts as spook
from kart_arena import A, TAU, Arena, Heap, ball, block, bow, lathe, lin, lump, math, mix, np, polar, ring, rope, smooth, sweep, there, waves
from kart_soft import node, tuft

STONE, SHADE, PALE = "#b3a6bd", "#7d7096", "#d2c6d8"
GRASS, GRASS_DARK = "#86b65c", "#4c8a62"
WOOD, WOOD_DARK, WOOD_LIGHT = "#a06a40", "#62402c", "#d8a468"
RAMPS = (135, -135, 180)
COVERS = (("#a8344a", "#4a68b0"), ("#6a48b0", "#b03a52"), ("#2f8a86", "#c0762e"))
GOLD = "#ffcf5a"


def height(x, z):
    r = np.hypot(x, z)
    return plan.pond(x, z) + 0.5 * smooth(49.5, 57, r) * (1 + 0.6 * waves(x, z, 2, 5))


def lawn(x, z):
    """Where grass grows between the stones: 0 .. 1."""
    r = np.hypot(x, z)
    near = np.exp(-(plan.inwards(x, z) / 2.8) ** 2)
    return np.clip(smooth(0.30, 0.42, waves(x, z, 6, 7.5) * smooth(17, 26, r) + 0.42 * smooth(39, 45, r) + 0.65 * near) + smooth(48.5, 49.5, r), 0, 1)


def stones(x, z):
    """Rings of big flat stones: (which one, how near its edge 0..1)."""
    r, a = np.hypot(x, z), np.arctan2(x, z) / TAU + 0.5
    row = np.floor(r / 2.7)
    n = np.maximum(6, np.round(TAU * (row + 0.5) * 2.7 / 4.0))
    q = a * n + 0.37 * row
    k = np.floor(q)
    return (np.sin(row * 12.99 + (k % n) * 78.2) * 43758.5) % 1.0


def colour(x, z, y, n):
    c = mix("#a497b0", "#bdb0c2", 0.5 + 0.4 * waves(x, z, 1, 6))
    g = lawn(x, z)
    c = c * (1 - g[:, None]) + mix(GRASS_DARK, GRASS, 0.55 + 0.45 * waves(x, z, 9, 3)) * g[:, None]
    return plan.wet(c, x, z, (GRASS_DARK, "#5f4a52", "#2f8fa8", "#3fc8d8", "#6ff0ea"))


def paving(arena):
    """The flat stones as pictures on the ground."""
    h, rnd = Heap(), random.Random(2)
    for row in range(3, 17):
        r0, r1 = row * 2.7 + 0.14, row * 2.7 + 2.56
        n = max(6, round(TAU * (row + 0.5) * 2.7 / 4.0))
        for k in range(n):
            a0, a1 = 360 * (k + 0.37 * row) / n, 360 * (k + 1 + 0.37 * row) / n
            gap = math.degrees(0.13 / r0)
            line = [polar(a, r) for a, r in ((a0 + gap, r0 + 0.2), (a0 + gap * 2.4, r0), (a1 - gap * 2.4, r0), (a1 - gap, r0 + 0.2), (a1 - gap, r1 - 0.2), (a1 - gap * 2.4, r1), ((a0 + a1) / 2, r1), (a0 + gap * 2.4, r1), (a0 + gap, r1 - 0.2))]
            line = [(x + rnd.uniform(-0.05, 0.05), z + rnd.uniform(-0.05, 0.05)) for x, z in line]
            x, z = A(line).T
            if r1 > 46.3 or (lawn(x, z) > 0.45).any() or (plan.inwards(x, z) > -0.6).any() or (np.asarray(arena.clear(x, z)) < 0.05).any() \
                    or any((np.abs(u) < p[3] + 0.3).any() and ((np.abs(u) < p[3] + 0.3) & (np.abs(w) < p[4] + 0.3)).any() for p in arena.ramps + arena.bridges for u, w in [near(p, x, z)]):
                continue
            mx, mz = float(x.mean()), float(z.mean())
            tone = mix("#b6a9bb", ("#c9bcc8", "#a195b2", "#c4b2b4")[rnd.randrange(3)], rnd.uniform(0.2, 0.9)) * (1 - 0.5 * float(arena.shadow(mx, mz)))
            h.faces([(p, -q, 0.035) for p, q in line], [tuple(range(8, -1, -1))], [tone] * 9, "paint_both", normals=[(0, 0, 1)] * 9)
    arena.round(h)


def near(p, x, z):
    c, s = math.cos(p[2]), math.sin(p[2])
    return (x - p[0]) * c - (z - p[1]) * s, (x - p[0]) * s + (z - p[1]) * c


def cauldron(arena):
    low = Heap()
    for r, y0, y1, n, k in ((8.2, -0.2, 0.55, 22, 0), (6.4, 0.5, 1.1, 17, 1)):
        for i in range(n):
            a = 360 * (i + 0.5 * k) / n
            x, z = polar(a, r - 0.9)
            low.set(block((TAU * (r - 0.2) / n * 0.96, 1.9, y1 - y0), mix(STONE, (PALE, SHADE)[i % 2], 0.35 * ((i * 7) % 3) / 2), 0.14), (x, y0, z), math.radians(a))
    low.set(lathe([(5.8, 1.02), (0, 1.03)], ["#9a8ea8", "#a99cb6"], 20))
    arena.set(low, (0, 0, 0), part=4)
    arena.disc(0, 0, 8.4, 20.0, "cauldron", 0.5)
    pot = [(0.0, 1.9), (2.6, 2.0), (4.4, 2.8), (5.55, 4.4), (5.75, 6.0), (5.3, 7.5), (4.7, 8.4), (4.75, 8.7), (5.5, 8.85), (5.65, 9.2), (5.45, 9.55), (4.95, 9.55), (4.75, 9.2)]
    h = lathe(pot, lambda a, k: mix(["#2c2840", "#2c2840", "#36314e", "#403a5c", "#4a446a", "#454062", "#39344f", "#39344f", "#6a628c", "#7a72a0", "#8a82b0", "#6a628c", "#3a3452"][k], "#8f88c0", 0.30 * max(0, math.cos(a - 2.2)) ** 3), 40)
    h.set(lathe([(4.8, 9.05), (2.4, 9.2), (0, 9.25)], ["#5fd84a", "#a0f562", "#c8ff80"], 28, kind="glow"))
    for k in range(3):
        a = TAU * k / 3 + 0.5
        h.pieces(rope([(3.6 * math.cos(a), 3.6 * math.sin(a), 2.9), (4.3 * math.cos(a), 4.3 * math.sin(a), 1.7), (4.6 * math.cos(a), 4.6 * math.sin(a), 0.95)], [0.75, 0.55, 0.62], "#3a3452", 6, 9, (0.1, 0.1, 1)))
    for s in (-1, 1):
        h.pieces(rope([(s * (6.0 + 0.95 * math.sin(e)), 1.15 * math.cos(e) * 0.4, 7.0 + 1.35 * math.cos(e)) for e in np.linspace(0, TAU, 15)], [0.27] * 15, "#6a628c", 18, 7, (0.1, 1, 0)), ball((s * 5.6, 0, 8.2), (0.7, 0.6, 0.55), "#5a5278", None, 9, 6))
    for k, (a, down) in enumerate(((-0.9, 2.1), (-1.5, 1.2), (-2.2, 1.7), (0.4, 1.5), (1.6, 2.0), (2.7, 1.3))):  # soup that ran over the rim
        c, s = math.cos(a), math.sin(a)
        h.pieces(rope([(4.7 * c, 4.7 * s, 9.35), (5.5 * c, 5.5 * s, 9.62), (5.75 * c, 5.75 * s, 9.1), (5.60 * c, 5.60 * s, 9.2 - down)], [0.55, 0.62, 0.50, 0.42], "#86e858", 9, 7, (0, 0.1, 1)), kind="glow")
        h.pieces(ball((5.68 * c, 5.68 * s, 9.0 - down), (0.48, 0.48, 0.58), "#a4f56e", None, 8, 6), kind="glow")
    arena.set(h, (0, 0, 0), part=4)
    two = Heap()
    for k, (x, turn, r) in enumerate(((-1.75, -0.18, 1.45), (1.85, 0.22, 1.55))):
        two.set(spook.ghost(r, k + 1), (x, 0, 0.6), turn)
        two.set(spook.ghost(r, k + 2, tint="#e8f8ff"), (-x * 0.9, 0.2, -1.6), math.pi + turn)
    node("BobGhosts", two, (0, 9.0, 0))
    rnd = random.Random(6)
    for name, up, count, seed in (("SwayBubbles", 9.2, 16, 1), ("BobBubbles", 11.5, 13, 2)):
        b = Heap()
        for k in range(count):
            a, q = rnd.uniform(0, TAU), rnd.uniform(1.2, 4.2) if seed == 1 else rnd.uniform(0.5, 3.6)
            r = rnd.uniform(0.35, 0.85) if seed == 1 else rnd.uniform(0.22, 0.62)
            at = (q * math.cos(a), q * math.sin(a), rnd.uniform(-0.1, 0.25) if seed == 1 else rnd.uniform(0.8, 6.0))
            tone = "#b0f878" if k % 3 else "#d898ff"
            b.pieces(ball(at, (r,) * 3, tone, None, 9, 6), ball((at[0] - 0.35 * r, at[1] - 0.70 * r, at[2] + 0.55 * r), (0.2 * r,) * 3, "#ffffff", None, 5, 3), kind="glow")
        node(name, b, (0, up, 0))


def ramps(arena):
    for k, angle in enumerate(RAMPS):
        one, two = COVERS[k]
        x, z = polar(angle, 32.0)

        def surface(u, t, y, one=one, two=two):
            c = np.where((t < 0)[:, None], lin(one), lin(two))
            return np.where((np.abs(t) < 0.10)[:, None], c * 0.66, c * (1.0 + 0.05 * np.sin(u * 3 + t * 9))[:, None])

        def side(t, v, one=one, two=two):
            return lin(one if t < 0 else two) * 0.7 if v > 0.85 else lin("#fff0d4") * (0.70 + 0.28 * v)
        arena.ramp(x, z, math.radians(angle + 90), surface, side, levels=(0, 0.2, 0.4, 0.6, 0.849, 0.851, 1))
        for s in (-1, 1):
            for low in (0.18, 0.36, 0.54, 0.70):
                arena.ramp_line(k, low, low + 0.045, lambda t: "#c9ae88", -0.80, 0.80, "paint_both", s)
            t0, t1 = (0.14, 0.94) if s > 0 else (-0.94, -0.14)
            for u in (-3.75, 3.55):
                arena.ramp_line(k, u, u + 0.2, lambda t: GOLD, t0, t1, "paint_both", up=0.05)
            for t in (t0, t1 - 0.03):
                plan.patch(arena, k, -3.75, 3.75, t, t + 0.03, GOLD, 0.05)
            for u, t, a, b in ((-3.95, t0 - 0.02, 1, 1), (3.95, t0 - 0.02, -1, 1), (-3.95, t1 + 0.02, 1, -1), (3.95, t1 + 0.02, -1, -1)):
                arena.on_ramp(k, [(u, t), (u + a * 1.35, t), (u, t + b * 0.21)], "#e8ad38", 0.08)
            m = s * 0.54     # a star in a ring
            arena.on_ramp(k, [(1.75 * math.cos(q), m + 0.27 * math.sin(q)) for q in np.linspace(0, TAU, 21)[:-1]], GOLD, 0.05)
            arena.on_ramp(k, [(1.50 * math.cos(q), m + 0.23 * math.sin(q)) for q in np.linspace(0, TAU, 21)[:-1]], mix(one if s < 0 else two, "#1a1030", 0.18), 0.06)
            arena.on_ramp(k, [(1.25 * (1 if i % 2 == 0 else 0.45) * math.sin(TAU * i / 10), m + s * 0.195 * (1 if i % 2 == 0 else 0.45) * math.cos(TAU * i / 10)) for i in range(10)], "#ffe08a", 0.08)


def walls(arena):
    for k, angle in enumerate(plan.WALLS):
        x, z = polar(angle, 34.3)
        yaw, h, rnd = math.radians(angle), Heap(), random.Random(k)
        for row in range(3):
            n = 6 - (row == 1)
            for i in range(n):
                h.set(block((1.38, 1.5, 0.70), mix(STONE, (PALE, SHADE)[rnd.randrange(2)], rnd.uniform(0, 0.5)), 0.12), ((i - (n - 1) / 2) * 1.42, row * 0.70, 0))
            if row == 1:
                for s in (-1, 1):
                    h.set(block((0.68, 1.5, 0.70), STONE, 0.12), (s * 3.9, 0.70, 0))
        for i in range(4):
            h.set(block((1.25, 1.6, 0.95), PALE, 0.14), ((i - 1.5) * 2.35, 2.08, 0))
        for s in (-1, 1):
            h.set(light(), (1.4 * s, 0.75, s * 0.85), 0 if s > 0 else math.pi)
            h.set(spook.bush(0.9, k + s + 2), (s * 3.6, -0.1, s * 0.9))
        arena.set(h, (x, 0, z), yaw)
        arena.box(x, z, 4.35, 0.95, yaw, 2.9, 0.5, "wall%d" % k)
        x, z = polar(angle, plan.SMALL)
        hay = lathe([(1.75, -0.1), (1.85, 0.5), (1.55, 1.5), (0.9, 2.4), (0.25, 2.9), (0, 2.95)], lambda a, j: mix("#c98f34", "#ffdc7a", 0.25 + 0.12 * j + 0.35 * (0.5 + 0.5 * math.sin(a * 17 + j * 2.2))), 34, lambda a, j: 1 + 0.05 * math.sin(a * 17 + j * 2.2))
        hay.set(tuft(16, 1.0, "#d9a040", "#ffe898", k, 0.09, 1.3), (0, 2.5, 0)).set(tuft(20, 1.1, "#d9a040", "#ffe898", k + 4, 0.10, 2.0), (0, 0.5, 0))
        turn = math.radians(20 if k else -20)
        for u, v, r, which in ((1.45, 1.35, 0.85, 0), (-1.55, 1.15, 0.62, 1), (0.3, -1.75, 0.7, 2)):
            hay.set(spook.jack(r, which), (u, 0, v), math.pi if v < 0 else 0)
        arena.set(hay, (x, 0, z), turn)
        arena.disc(x, z, 2.2, 3.0, "hay%d" % k)


def light():
    """A lamp that hangs on a wall, front -Y."""
    h = lathe([(0.28, -0.35), (0.36, 0.25)], ["#ffd87a", "#fff2b4"], 6, kind="glow")
    return h.set(lathe([(0.46, 0.22), (0.2, 0.55), (0, 0.6)], ["#3a3350", "#4c4468", "#4c4468"], 6)).set(lathe([(0, -0.5), (0.34, -0.36), (0.30, -0.32)], ["#3a3350"] * 3, 6))


def pumpkin(arena):
    big, tall, mid = 8.0, 4.9, 4.65

    def outer(e, t):
        y = t * plan.REACH
        c, s = math.cos(e), math.sin(e)
        # where the line from the middle of the vault meets the pumpkin
        k = max(0.05, 1 - (y / big) ** 2)
        a_, b_, c_ = (c / big) ** 2 + (s / tall) ** 2, 2 * s * (plan.FOOT - mid) / tall ** 2, ((plan.FOOT - mid) / tall) ** 2 - k
        q = (-b_ + math.sqrt(max(0.0, b_ * b_ - 4 * a_ * c_))) / (2 * a_)
        turn = math.atan2(y, q * c)
        return max(plan.INNER + 0.25, q * (1 - 0.055 * abs(math.cos(5 * turn)) ** 6))

    def tone(e, t, p):
        rib = abs(math.cos(5 * math.atan2(p[1], p[0]))) ** 5
        return mix(mix("#f07a22", "#ffa63e", 0.15 + 0.10 * p[2]), "#bf4f18", 0.75 * rib)
    extra = Heap()
    top = mid + tall
    extra.pieces(rope([(0, 0, top - 0.5), (0.1, 0, top + 0.9), (0.9, 0.2, top + 2.0), (1.7, 0.3, top + 2.3)], [1.0, 0.62, 0.52, 0.60], "#5f8a3a", 9, 9, (0, 1, 0)))
    for s in (-1, 1):
        extra.set(spook.face(big * 1.005, 0, tall / big, "#ffc648"), (0, mid - 0.94 * tall, 0), s * math.pi / 2)
        extra.pieces(rope([(4.6, -s * 5.9, 0.1), (6.2, -s * 6.3, 0.5), (7.6, -s * 5.6, 0.15), (8.6, -s * 4.2, 0.45)], [0.16, 0.14, 0.12, 0.06], "#4c8a4a", 12, 5, (0, 0, 1)))
        extra.set(spook.bush(1.0, 3 + s), (-6.2, -0.1, s * 5.4))
    plan.tunnel(arena, outer, tone, lambda e, t: mix("#ffb040", "#ffe49a", 0.5 + 0.5 * math.sin(e)), "#ffcf7a", extra, around=40, rows=33, thick=1.6, solid=0.84)


def masonry(arena):
    def sides(level, out):
        h = plan.arch_side(level, out, 0.65, STONE, PALE, 1.5, 0.95)
        for s in (-1, 1):
            for t in (-0.95, 0.95):
                h.set(block((1.0, 1.0, level(t) + 2.1), mix(STONE, SHADE, 0.2), 0.12), (s * out, -0.4, t * plan.HALF)).set(block((1.25, 1.25, 0.3), PALE, 0.08), (s * out, level(t) + 1.65, t * plan.HALF))
                h.pieces(ball((s * out, -t * plan.HALF, level(t) + 2.35), (0.48,) * 3, PALE, None, 11, 7))
            for i in range(9):   # single stones on its cheeks
                t = -0.8 + 0.2 * i
                for d in (-0.34, 0.34):
                    h.set(block((0.05, 0.85, 0.36), (PALE, SHADE)[i % 2], 0.02), (s * out + d, level(t) + 0.05 + 0.4 * (i % 2), t * plan.HALF))
        return h
    plan.bridge(arena, lambda k, t: mix("#a79ab0", PALE, (0.25, 0.8, 0.5)[k % 3]), sides, boards=11)


def barrier(arena):
    """A low wall of stones, a fence with ropes on it, lamps on the thick posts."""
    n = 120
    for row in range(2):
        for i in range(n):
            a = 360 * (i + 0.5 * row) / n
            way = bow(46.05, a + 0.05, a + 360 / n - 0.05, 9)
            tone = mix(STONE, (PALE, SHADE)[(i * 7 + row) % 2], 0.12 + 0.35 * ((i * 13 + row * 5) % 7) / 6)
            y = row * 0.62
            arena.round(sweep(way, [(0, y - 0.05 * (row == 0)), (0, y + 0.5), (0.12, y + 0.6), (1.5, y + 0.6), (1.6, y + 0.3 - 0.4 * (row == 0))], lambda k, j, c=tone: c * (0.82, 1.05, 1.12, 0.8)[j], flat=True, ends=False))
    posts = 48
    for k in range(posts):
        a, thick = 360 * k / posts, k % 4 == 0
        x, z = polar(a, 46.9)
        r, tall = (0.78, 3.2) if thick else (0.32, 1.7)
        arena.set(lathe([(r * 1.05, 0), (r, tall), (r * 0.8, tall + 0.12), (0, tall + 0.12)], [WOOD_DARK, WOOD, WOOD_LIGHT, "#eac48a"], 11 if thick else 7), (x, 1.2, z))
        if thick:
            arena.set(lathe([(r * 1.12, 0), (r * 1.18, 0.25), (r * 1.12, 0.5)], ["#d8b078"] * 3, 11), (x, 3.0, z))
            h = Heap().pieces(rope([(0, -0.6, 0.7), (0, -1.25, 0.75), (0, -1.3, 0.45)], [0.09] * 3, "#3a3350", 4, 5, (1, 0, 0))).set(light(), (0, -0.1, 1.3))
            arena.set(h, (x, 3.0, z), math.radians(a) + math.pi)
        line = [(polar(a + 7.5 * t, 46.9)[0], -polar(a + 7.5 * t, 46.9)[1], 2.6 - 0.32 * 4 * t * (1 - t)) for t in np.linspace(0, 1, 5)]
        arena.round(Heap().pieces(rope(line, [0.13] * 5, "#d8b078", 6, 5, (0, 0, 1))))
    plan.shade_round(arena, 0.36)


TOWERS = (-128, -158, 158, 128)


def surroundings(arena):
    rnd = random.Random(3)

    def tone(x, z):
        near = float(smooth(54, 64, math.hypot(x, z)))
        return mix(mix(mix(GRASS_DARK, GRASS, 0.55 + 0.45 * float(waves(x, z, 9, 3))), mix("#3f7a60", "#6a9f58", 0.5 + 0.45 * float(waves(x, z, 9, 7))), near), "#4a4a8c", 0.65 * float(smooth(65, 150, math.hypot(x, z))))
    level = plan.land(arena, height, tone, hill=0.7)
    heads = []
    for k, a in enumerate(TOWERS):
        x, z = polar(a, 58 if k in (0, 3) else 60)
        tall = 17 if k in (0, 3) else 20
        t = spook.tower(4.2, tall, "roof", windows=2, seed=k, roof="#7a50c0")
        door = [(-1.2, 0), (1.2, 0), (1.2, 2.2), (0.75, 3.2), (0, 3.6), (-0.75, 3.2), (-1.2, 2.2)]
        for q, y, c in ((1.28, -4.52, PALE), (1.0, -4.60, "#8a5638")):
            t.faces([(u * q, y, w * (1 + (q - 1) * 0.4)) for u, w in door], [tuple(range(7))], [c] * 7, "paint_both", flat=True)
        for i in range(3):
            t.set(block((3.4 - 0.5 * i, 1.0, 0.45), PALE, 0.1), (0, 0.4 * i - 0.2, 5.8 - 0.7 * i))
        arena.set(t, (x, level(x, z) - 0.2, z), math.radians(a) + math.pi)
        heads.append(A((x, level(x, z) + tall - 2.5, z)))
    for a in (-118, -143, 143, 118):    # walls between them
        for off in (-6, 6):
            x, z = polar(a + off * 0.55, 60)
            arena.set(spook.wall(7.5, 5.0), (x, level(x, z), z), math.radians(a))
    for a, b in ((heads[0], heads[1]), (heads[2], heads[3])):   # strings of lamps
        cable, pts = Heap(), [a + (b - a) * t - A((0, 4.5 * 4 * t * (1 - t), 0)) for t in np.linspace(0, 1, 15)]
        cable.pieces(rope([(p[0], -p[2], p[1]) for p in pts], [0.07] * 15, "#3a3050", 15, 3, (0, 0, 1)), kind="glow")
        for p in pts[1:-1]:
            cable.pieces(ball((p[0], -p[2], p[1] - 0.55), (0.42, 0.42, 0.5), "#ffe08a", None, 7, 5), kind="glow")
        arena.round(cable)
    bushes = [spook.bush(1, k, colour=c, dark=d) for k, (c, d) in enumerate((("#5a9a62", "#2a5a54"), ("#4a8468", "#274f5a"), ("#74a85a", "#3a6a50")))]
    jacks = [spook.jack(1, k) for k in range(3)]
    for k in range(64):
        a = 360 * (k + rnd.uniform(-0.3, 0.3)) / 64
        if any(abs((a - t + 180) % 360 - 180) < 8 for t in TOWERS):
            continue
        r = rnd.uniform(52, 57) if k % 3 == 0 else rnd.uniform(62, 78)
        x, z = polar(a, r)
        if k % 6 == 0:
            arena.set(jacks[k // 6 % 3], (x, level(x, z) - 0.1, z), math.radians(a) + math.pi + rnd.uniform(-0.4, 0.4), rnd.uniform(1.2, 2.0))
        else:
            arena.set(bushes[k % 3], (x, level(x, z) - 0.3, z), k, rnd.uniform(1.4, 2.0) if r < 60 else rnd.uniform(3.4, 6.0))
    flowers = [spook.flower(1, c) for c in ("#ffb0e0", "#ffd86a", "#c8b0ff", "#ff9a7a")]
    done = 0
    for _ in range(4000):
        x, z = polar(rnd.uniform(0, 360), math.sqrt(rnd.uniform(14 ** 2, 56 ** 2)))
        if done >= 70:
            break
        if abs(math.hypot(x, z) - 47) < 1.6 or float(lawn(x, z)) < 0.9 or float(plan.inwards(x, z)) > -0.8 or (math.hypot(x, z) < 46 and float(arena.clear(x, z)) < 0.4) or any(math.hypot(x - p[0], z - p[1]) < 7.5 for p in arena.ramps + arena.bridges):
            continue
        arena.set(flowers[done % 4] if done % 3 == 0 else tuft(6, 0.8, "#5f9a4c", "#b8dc78", done, 0.09), (x, float(height(A([x]), A([z]))[0]), z), done, rnd.uniform(0.6, 0.9))
        done += 1
    for name, some in (("Left", ((-60, 56, 1.7), (-100, 55, 1.5), (-25, 56, 1.6))), ("Right", ((62, 56, 1.6), (98, 55, 1.6), (20, 57, 1.8)))):
        spook.ghosts(None, name, [(*polar(a, r)[:1], 1.6, polar(a, r)[1], math.radians(a) + math.pi, q) for a, r, q in some])
    sky = plan.Around()
    spook.horizon(sky, moon=(0.30, 0.90, 0.30))
    sky.into(arena)


def build():
    arena = Arena("castle")
    cauldron(arena)
    ramps(arena)
    walls(arena)
    pumpkin(arena)
    masonry(arena)
    barrier(arena)
    surroundings(arena)
    paving(arena)
    arena.ground(height, colour, lambda a: 55.0, [ring(46.0, 110)] + plan.shores(), 2.0, 1.4)
    arena.places(22.5, prizes=(0, 1))
    path = {"Ghost": {"points": [[round(q, 1) for q in (polar(-k * 30, 40)[0], 15 + 3 * math.sin(k * 1.4), polar(-k * 30, 40)[1])] for k in range(12)], "speed": 6.0, "gap": 7.0}}
    spook.flight("Ghost", [], 3, 1.5)
    arena.save({"sky": {"top": "#3a3490", "horizon": "#a45fc4", "ground": "#5a4a90"}, "sun": {"color": "#ffe6cc", "energy": 0.70, "yaw": 0.4, "pitch": -0.85},
                "ambient": {"color": "#d4c6f4", "energy": 0.76}, "fog": {"color": "#6a54b0", "density": 0.40, "begin": 85, "end": 400}, "paths": path, "dust": "#cbbcd0", "road": "stone"})
