"""The arena at the bottom of the sea (docs/references/kart_arena_sea.jpg): a friendly whale on a rock with a fountain of bubbles, shells as ramps, a sea snail to drive through,
the bridge of an old ship, walls of coral, a chest of gold, posts with ropes round it. The plan: kart_arena_plan.py, the kit: kart_arena.py.
Usage: tools/blender/build.sh "kart_arena.py sea" """
import random

import kart_arena_plan as plan
import kart_deep as deep
from kart_arena import A, TAU, Arena, Heap, ball, lathe, lin, lump, math, mix, np, polar, ring, rope, smooth, there, waves
from kart_soft import node

SAND, SAND_LIGHT, SAND_DARK = "#f3dca6", "#fdeec6", "#d9b272"
WOOD, WOOD_DARK, WOOD_LIGHT = "#a8733f", "#6f4526", "#c99a62"
STONE, STONE_DARK = "#a9b4b8", "#6f7f8a"
RAMPS = (135, -135, 180)
CORAL, PINK, VIOLET, YELLOW, ORANGE, BLUE = deep.CORAL, deep.PINK, deep.VIOLET, deep.YELLOW, deep.ORANGE, deep.BLUE


def height(x, z):
    r = np.hypot(x, z)
    return plan.pond(x, z) + 0.45 * smooth(48.5, 56, r) * (1 + 0.5 * waves(x, z, 2, 5))


def colour(x, z, y, n):
    r, a = np.hypot(x, z), np.arctan2(x, z)
    way = r + 1.8 * np.sin(a * 3 + 1) + 0.8 * np.sin(a * 7 + 2)
    lines = smooth(0.35, 1.0, np.sin(way * 0.95))
    c = mix(SAND_LIGHT, SAND_DARK, 0.14 + 0.36 * lines * smooth(11, 15, r) + 0.12 * waves(x, z, 4, 5) + 0.18 * smooth(43, 46, r) * (r < 47))
    light = smooth(0.55, 0.95, np.sin(x * 0.55 + 1.7 * np.sin(z * 0.31)) * np.sin(z * 0.5 + 1.5 * np.sin(x * 0.27 + 1)))   # light that dances through the waves
    c = c * (1 + 0.10 * light)[:, None]
    return plan.wet(c, x, z, (SAND, "#b98f5c", "#5aa0b4", "#3fc0d8", "#2f9fd0"))


def whale(arena):
    prof = [(8.0, -0.2), (7.9, 0.9), (7.2, 1.9), (6.4, 2.35), (0, 2.5)]
    h = lathe(prof, lambda a, k: mix(["#9a8a70", "#b8a684", "#d2c096", "#e2d2a4", "#ead9ac"][k], "#8a7a66", 0.35 * (math.sin(a * 11) > 0.75) + 0.12 * math.sin(a * 5 + k)), 44,
              lambda a, k: 1 + (0.035 * math.sin(11 * a) + 0.03 * math.sin(4 * a + 1)) * (k < 4))
    for k in range(9):
        a = TAU * k / 9 + 0.3
        x, z = 8.2 * math.sin(a), 8.2 * math.cos(a)
        if k % 3 == 0:
            h.set(lump((1.3, 1.1, 1.0), "#c4b48e", "#8d7d62", k, 9, 5), (x, -0.1, z), k)
        elif k % 3 == 1:
            h.set(deep.scallop(0.9, "#f6b8a4"), (x, -0.05, z), a)
        else:
            h.set(deep.weeds(1.0, k), (x, -0.05, z), k)
    arena.set(h, (0, 0, 0), part=4)
    arena.disc(0, 0, 8.4, 20.0, "whale", 0.5)
    # it looks to the front and a little to the left, as in the picture; it breathes (Sway)
    one = deep.whale(1.0)
    pts = np.vstack([v for parts in one.parts.values() for v, *_ in parts])
    lo, hi = pts.min(0), pts.max(0)
    size = 15.5 / (hi[1] - lo[1])
    print("model   whale", lo, hi, size)
    mid = (lo + hi) / 2
    turn = -0.62
    body = Heap().set(one, (-mid[0], -lo[2], mid[1]))
    node("SwayWhale", Heap().set(body, (0, 0, 0), turn, size), (0, 2.2, 0))
    top = (hi[2] - lo[2]) * size
    hx, hz = there(0, 0, turn, 0, 0.22 * 15.5)
    # the fountain: bows of water, big bubbles above it
    up = Heap()
    for k in range(8):
        a = TAU * k / 8
        r = 1.5 if k % 2 else 2.3
        up.pieces(rope([(0.12 * math.cos(a), 0.12 * math.sin(a), -0.6), (0.30 * r * math.cos(a), 0.30 * r * math.sin(a), 2.3), (0.75 * r * math.cos(a), 0.75 * r * math.sin(a), 3.2 + 0.3 * (k % 2)), (r * math.cos(a), r * math.sin(a), 2.2)], [0.42, 0.34, 0.26, 0.14],
                       "#c8f6ff" if k % 2 else "#8fe0fa", 8, 6, (0, 0, 1)), kind="glow")
    node("BobFountain", up, (hx, 2.2 + 0.80 * top, hz))
    rnd = random.Random(3)
    drops = Heap()
    for k in range(13):
        r = rnd.uniform(0.25, 0.95)
        at = (rnd.uniform(-2.6, 2.6), rnd.uniform(-2.0, 2.0), 3.2 + k * 0.62)
        drops.pieces(ball(at, (r,) * 3, "#a4ecfa", None, 9, 6), ball((at[0] - 0.35 * r, at[1] - 0.72 * r, at[2] + 0.5 * r), (0.20 * r,) * 3, "#ffffff", None, 5, 3), kind="glow")
    node("BobDrops", drops, (hx, 2.2 + 0.80 * top, hz))


def ramps(arena):
    for k, angle in enumerate(RAMPS):
        x, z = polar(angle, 32.0)
        tone = ("#f49a86", "#f28fa8", "#f4a868")[k]

        def surface(u, t, y, tone=tone):
            s = np.where(t < 0, -1.0, 1.0)      # a fan of ribs on both sides, both hinges on top
            a = np.arctan2(u, (1.18 - np.abs(t)) * -5.0 - 2.4) * s
            rib = 0.5 + 0.5 * np.cos(np.arctan2(u, np.abs(t) * 6.4 + 1.9) * 13)
            c = mix(tone, "#fff2e2", 0.16 + 0.74 * rib) + 0 * a[:, None]
            bands = smooth(0.80, 1.0, np.sin(np.abs(t) * 17 + 0.4))
            return c * (1 - 0.13 * bands)[:, None]
        arena.ramp(x, z, math.radians(angle + 90), surface, lambda t, v, tone=tone: mix(WOOD_DARK, "#ffe6d2", 0.95 if v > 0.7 else 0.35 + 0.5 * v), columns=22, levels=(0, 0.70, 0.74, 1))
        for s in (-1, 1):       # the hinge of the shell and a starfish beside it
            hx, hz = there(x, z, math.radians(angle + 90), s * 4.7, -s * 2.6)
            arena.set(deep.starfish(0.75, (ORANGE, CORAL, YELLOW)[k]), (hx, 0.02, hz), k)


def walls(arena):
    tones = (CORAL, ORANGE, "#ff8a5a", PINK, YELLOW, "#f06a8a")
    for k, angle in enumerate(plan.WALLS):
        x, z = polar(angle, 34.3)
        yaw, h, rnd = math.radians(angle), Heap(), random.Random(k)
        for row in range(3):
            n = 6 - (row == 1)
            for i in range(n):
                c = tones[(i * 2 + row + k) % 6]
                b = ball(((i - (n - 1) / 2) * 1.45, rnd.uniform(-0.1, 0.1), 0.45 + row * 0.85), (0.86, 0.95, 0.60), c, None, 11, 7)
                h.pieces(b)
                if row == 2 and i in (1, 2, 3, 4) and i % 2:  # holes of sponges
                    h.set(lathe([(0.50, 0.0), (0.56, 0.22), (0.34, 0.26), (0.22, 0.05)], [c, mix(c, "#ffffff", 0.4), mix(c, "#ffffff", 0.3), mix(c, "#5a2030", 0.6)], 10), ((i - (n - 1) / 2) * 1.45, 2.55, 0))
        for i, tone in ((0, PINK), (2, VIOLET), (4, YELLOW), (5, ORANGE)):
            h.set(deep.anemone(0.72, tone), ((i - 2.5) * 1.45, 2.55, 0), i)
        for s, q in ((-1, 0), (1, 1)):
            h.set(deep.weeds(0.9, q + k, "#3fae9c", "#8ff0d8"), (s * 2.6, 0, 1.0), q)
        arena.set(h, (x, 0, z), yaw)
        arena.box(x, z, 4.4, 1.0, yaw, 2.8, 0.8, "wall%d" % k)
    x, z = polar(plan.WALLS[0], plan.SMALL)
    arena.set(deep.chest(1.75), (x, 0, z), math.radians(-25))
    arena.disc(x, z, 1.9, 3.0, "chest")
    for k in range(6):
        a = k * 1.15 - 1.0
        arena.set(lathe([(0.34, 0), (0.34, 0.10), (0, 0.11)], ["#d99a24", "#ffd84a", "#fff0a0"], 10), (x + 2.5 * math.sin(a), 0.02 + 0.03 * k, z + 2.4 * math.cos(a)))
    x, z = polar(plan.WALLS[1], plan.SMALL)
    arena.set(deep.clam(1.75), (x, 0, z), math.radians(25))
    arena.disc(x, z, 1.9, 2.4, "clam")


def snail(arena):
    def outer(e, t):
        q = (t + 1) / 2                         # 0 = its thin end behind, 1 = the mouth
        ribs = 4.2
        w = (q * ribs + 0.10 * e) % 1.0             # the rings wind round it
        big = 5.05 + 1.25 * q + 0.50 * math.sin(math.pi * w) ** 0.7
        lip = float(smooth(0.86, 1.0, q))
        return (big + 1.15 * lip * (0.75 + 0.25 * math.sin(e * 3))) * (1 + 0.012 * math.sin(e * 6 + q * 9))

    def tone(e, t, p):
        q = (t + 1) / 2
        w = (q * 4.2 + 0.10 * e) % 1.0
        c = mix("#e8a083", "#ffe8d2", float(smooth(0.0, 0.55, math.sin(math.pi * w))))
        spots = math.sin(e * 9 + q * 30) * math.sin(q * 40 - e * 5)
        return mix(c, "#d98468", 0.45 * float(smooth(0.55, 0.9, spots)))
    extra = Heap()
    for k, q in enumerate((0.12, 0.36, 0.60, 0.83)):    # knobs along its back
        for e in (0.55, 1.05, 1.57, 2.09, 2.6):
            r = outer(e, q * 2 - 1) - 0.12
            big = 0.62 + 0.34 * q
            at = A((r * math.cos(e), -(q * 2 - 1) * plan.REACH, plan.FOOT + r * math.sin(e)))
            extra.set(lathe([(0.72 * big, -0.3), (0.42 * big, 0.5 * big), (0.10, 1.2 * big), (0, 1.25 * big)], ["#f2b99e", "#ffdcc4", "#fff4e6", "#fff4e6"], 9), (at[0], at[2], -at[1]), roll=e - math.pi / 2)
    for t in (-1, 1):       # round lips instead of a hard edge
        line = [(math.pi, 0.0), (math.pi, 0.5)] + [(math.pi - math.pi * i / 22, None) for i in range(23)] + [(0.0, 0.5), (0.0, 0.0)]
        pts, thick = [], []
        for e, foot in line:
            r0, r1 = plan.INNER - 0.05, outer(e, t) + 0.15
            r, q = (r0 + r1) / 2, (r1 - r0) / 2
            pts.append((r * math.cos(e), -t * (plan.REACH - 0.1), plan.FOOT * foot if foot is not None else plan.FOOT + r * math.sin(e)))
            thick.append(q)
        lip = rope(pts, thick, "#ffd9cb" if t > 0 else "#fff0e2", 40, 9, (0, 1, 0))
        extra.pieces(lip)
    # its point winds away over the thin end
    extra.set(deep.spire(3.5, 7.0, "#f0b094", 6, 18), (0, 4.9, -4.2), 0.0, 1.0, None, -1.05, 0.0)
    x, z, yaw = plan.tunnel(arena, outer, tone, lambda e, t: mix("#f08a94", "#ffd0c4", 0.5 + 0.5 * t), "#ffe0d4", extra, around=26, rows=31, thick=1.5)


def planks(arena):
    def rails(level, out):
        h = Heap()
        for s in (-1, 1):
            side = lambda t, up, s=s: (s * out, -t * plan.HALF, level(t) + up)  # noqa: E731
            for t in (-0.93, -0.45, 0, 0.45, 0.93):
                p, big = side(t, 0), abs(t) > 0.9
                h.pieces(rope([(p[0], p[1], -0.7 if big else p[2] - 0.3), (p[0], p[1], p[2] + (1.7 if big else 1.15))], [0.32 if big else 0.18] * 2, WOOD_DARK if big else WOOD, 2, 8, (1, 0, 0)))
                if big:
                    h.pieces(ball((p[0], p[1], p[2] + 1.75), (0.40, 0.40, 0.26), WOOD_LIGHT, None, 9, 5))
            h.pieces(rope([side(t, 1.18) for t in np.linspace(-0.93, 0.93, 11)], [0.17] * 11, WOOD_LIGHT, 14, 7, (1, 0, 0)), rope([side(t, 0.10) for t in np.linspace(-0.95, 0.95, 11)], [0.24] * 11, WOOD, 14, 6, (1, 0, 0)))
        return h
    plan.bridge(arena, lambda k, t: mix(WOOD, WOOD_LIGHT, (0.2, 0.75, 0.45)[k % 3]), rails)


def barrier(arena):
    """Posts with a rope that hangs between them, a low wall of round stones, corals here and there."""
    rnd = random.Random(5)
    posts = 20
    post = lathe([(1.0, -0.3), (0.86, 0.3), (0.80, 2.5), (0.98, 2.62), (0.98, 3.0), (0.86, 3.12), (0.5, 3.12), (0, 3.12)], [WOOD_DARK, WOOD, WOOD_LIGHT, WOOD_DARK, WOOD, "#e6c08a", "#c99a62", "#e6c08a"], 11)
    for z in (1.95, 2.2, 2.45):
        post.pieces(rope([(0.92 * math.cos(a), 0.92 * math.sin(a), z) for a in np.linspace(0, TAU, 11)], [0.17] * 11, "#e0be86", 11, 5, (0, 0, 1)))
    stones = [lump((1.45, 0.95, 1.15), *tone, k, 9, 5, 0.10) for k, tone in enumerate(((STONE, STONE_DARK), ("#c9b896", "#8f7d60"), ("#8fa6b4", "#5c7284"), ("#d8cbb0", "#9a8a70")))]
    for k in range(posts):
        a, step = 360 * k / posts, 360 / posts
        x, z = polar(a, 47.2)
        arena.set(post, (x, 0, z), k)
        line = []
        for i in range(11):
            t = i / 10
            px, pz = polar(a + step * t, 47.2)
            line.append((px, -pz, 2.2 - 0.75 * 4 * t * (1 - t)))
        arena.round(Heap().pieces(rope(line, [0.24] * 11, "#d9b47c", 13, 7, (0, 0, 1))))
        for i in range(5):
            q = a + step * (i + 1) / 6 + rnd.uniform(-0.3, 0.3)
            px, pz = polar(q, 47.15)
            arena.set(stones[rnd.randrange(4)], (px, -0.1, pz), math.radians(q) + rnd.uniform(-0.15, 0.15), rnd.uniform(0.9, 1.12))
        q = a + step * rnd.uniform(0.25, 0.75)
        px, pz = polar(q, 49.0)
        c = (CORAL, PINK, YELLOW, VIOLET, ORANGE)[k % 5]
        arena.set((deep.branches(1.25, c, k), deep.sponges(1.4, c, k), deep.branches(1.4, c, k + 3))[k % 3], (px, 0, pz), math.radians(q))
    plan.shade_round(arena)


def surroundings(arena):
    rnd = random.Random(8)

    def tone(x, z):
        green = float(smooth(-0.1, 0.5, waves(x, z, 5, 11)))
        far = float(smooth(60, 150, math.hypot(x, z)))
        return mix(mix(SAND, deep.TEAL, 0.80 * green * float(smooth(55, 68, math.hypot(x, z)))), "#3f9ab0", 0.6 * far)
    level = plan.land(arena, height, tone)
    rocks = [deep.rock(1, k) for k in range(3)]
    grown = [deep.branches(1, CORAL, 1), deep.sponges(1, YELLOW, 2), deep.branches(1, VIOLET, 3), deep.brain(1, PINK), deep.anemone(1.3, "#ff8ac0"), deep.sponges(1, VIOLET, 5), deep.fan(1.2, ORANGE), deep.branches(1, YELLOW, 6)]
    plants = [deep.kelp(t, k) for k, t in enumerate((9.0, 12.0, 7.5))]
    for k in range(26):  # a reef all round
        a = 360 * (k + rnd.uniform(-0.25, 0.25)) / 26
        r = rnd.uniform(57, 66)
        x, z = polar(a, r)
        q = rnd.uniform(2.4, 4.6)
        arena.set(rocks[k % 3], (x, level(x, z) - 0.3, z), k, q)
        for j in range(3):
            e = TAU * j / 3 + k
            px, pz = x + 0.72 * q * math.cos(e), z + 0.72 * q * math.sin(e)
            arena.set(grown[(k + j * 3) % 8], (px, level(px, pz) + 0.32 * q, pz), e, rnd.uniform(1.0, 1.7))
        if k % 2:
            for j in range(3):
                px, pz = polar(a + rnd.uniform(-4, 4), r + rnd.uniform(-3, 5))
                arena.set(plants[(k + j) % 3], (px, level(px, pz), pz), j)
    for k, a in enumerate((25, 78, 130, 165, 205, 250, 292, 335)):
        x, z = polar(a, 92)
        arena.set(deep.pillar(26 + 5 * (k % 3), k + 1, True), (x, level(x, z) - 1, z), k)
    done = 0        # shells, starfish and pebbles on the sand: flat
    while done < 60:
        x, z = polar(rnd.uniform(0, 360), math.sqrt(rnd.uniform(12 ** 2, 44 ** 2)))
        if float(arena.clear(x, z)) < 1.0 or float(plan.inwards(x, z)) > -1.0 or any(math.hypot(x - p[0], z - p[1]) < 8.0 for p in arena.ramps + arena.bridges):
            continue
        q = rnd.uniform(0.18, 0.34)
        if done % 5 == 0:
            arena.set(deep.starfish(rnd.uniform(0.55, 0.8), (ORANGE, CORAL, PINK)[done % 3]), (x, 0.0, z), done)
        elif done % 5 == 1:
            arena.set(deep.scallop(0.5, ("#f6a8b8", "#8fd8e0", "#fff0d8")[done % 3]), (x, 0.05, z), done, 1.0, tilt=-1.25)
        else:
            arena.set(lump((q * 1.3, q, q * 0.4), "#d8c49a", "#a08a68", done, 6, 3), (x, -0.02, z), done)
        done += 1
    sky = plan.Around()
    deep.horizon(sky)
    deep.bubbles(sky, [(*polar(a, 53)[:1], 1.0, polar(a, 53)[1]) for a in range(10, 370, 45)])
    sky.into(arena)
    deep.shafts(None, [polar(a, r) for a, r in ((150, 60), (200, 66), (20, 70), (95, 72), (275, 64))])
    loops = []
    for r, y, turn in ((58, 13, 1), (30, 17, -1)):
        loops.append([[round(q, 1) for q in (polar(turn * k * 30, r)[0], y + 2.5 * math.sin(k * 1.1), polar(turn * k * 30, r)[1])] for k in range(12)])
    return deep.shoals(sky, loops, 5.0)


def build():
    arena = Arena("sea")
    whale(arena)
    ramps(arena)
    walls(arena)
    snail(arena)
    planks(arena)
    barrier(arena)
    paths = surroundings(arena)
    arena.ground(height, colour, lambda a: 55.0, [ring(46.0, 110)] + plan.shores(), 2.0, 1.5)
    arena.places(22.5, prizes=(0, 1))
    arena.save({"sky": {"top": "#c8f6fa", "horizon": "#3fb4d2", "ground": "#8fc4b4"}, "sun": {"color": "#fff1dc", "energy": 0.78, "yaw": -0.5, "pitch": -1.0},
                "ambient": {"color": "#d6e8f4", "energy": 0.66}, "fog": {"color": "#46b4d0", "density": 0.5, "begin": 65, "end": 360}, "bubbles": 1, "paths": paths,
                "dust": "#f6e4b8", "road": "sand"})
