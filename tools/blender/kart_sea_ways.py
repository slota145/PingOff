"""The second roads of the land under the sea, six more kinds for kart_ways.py: kelp (a forest of kelp that bends over the road), aquarium (a tube of glass with fish round it),
jellies (a dark cave full of glowing jellyfish), gold (a jump between hills of gold), current (rings of glowing water), pearls (a bridge that lies on giant shells)."""
import math

import kart_deep as deep
import kart_ways as base
from kart_soft import A, TAU, Heap, ball, lathe, mix, smooth
from kart_sweet_ways import edging, stick

RIMS = {"kelp": ("#3f9a3c", "#f4ffb0"), "aquarium": ("#2f8fe0", "#e8ffff"), "jellies": ("#a04fe0", "#ffd0ff"), "gold": ("#d98a1c", "#fff2a0"), "current": ("#1fa8d8", "#e0ffff"), "pearls": ("#e0708f", "#fff8f0")}


def paint(c, s, u, h):
    k, wave = abs(u) / h, 0.5 + 0.5 * math.sin(s * 0.5 + u * 0.7)
    if c.kind == "kelp":
        return mix(mix("#dfe0a0", "#c2d088", wave), "#7fae5c", 0.6 * float(smooth(0.6, 1.0, k + 0.08 * math.sin(s * 0.9))))
    if c.kind == "aquarium":
        return mix(mix("#bdeef6", "#93d8ea", wave), "#f2ffff", 0.6 * float(smooth(0.75, 0.95, k)))
    if c.kind == "jellies":
        spot = max(0.0, math.sin(s * 0.55) * math.sin(u * 0.9 + s * 0.2))
        return mix(mix("#6a6ab8", "#5858a4", wave), "#c79cf4", 0.65 * float(smooth(0.35, 0.8, spot)))
    if c.kind == "gold":
        return mix(mix("#f8d878", "#eec04c", wave), "#fff4b8", 0.7 * float(smooth(0.8, 1.0, math.sin(s * 2.1 + u) * math.sin(u * 2.3 - s))))
    if c.kind == "current":
        flow = 0.5 + 0.5 * math.sin(s * 0.45 - 1.4 * k + 0.6 * math.sin(u))
        return mix("#58c8e4", "#b4f4fa", float(smooth(0.55, 0.95, flow)))
    a, b = base.reach(c)
    n = max(1, round((b - a) / 11.0))
    m = (s - a) / (b - a) * n
    rib = 0.5 + 0.5 * math.cos(math.atan2(u, 3.0 + ((m % 1.0) * 11.0)) * 14)
    return mix(mix("#ffe4dc", "#f8c4c4", rib), "#ffffff", 0.3 * wave)


def bent(tall, reach_, seed, low=False, colour="#4fb04a", light="#b8ea68"):
    """A plant that bends over to the front (-Y): reach_ metres at its top."""
    h = deep.kelp(tall, seed, low, colour, light, 1.25)
    for parts in h.parts.values():
        for v, *_ in parts:
            t = v[:, 2].clip(0) / tall
            v[:, 1] -= reach_ * t ** 2.2
            v[:, 2] -= 0.10 * tall * t ** 4
    return h


def kelp(on):
    c = on.c
    greens = (("#4fb04a", "#b8ea68"), ("#3f9f5c", "#90e08a"), ("#6fae3c", "#d8ee70"))
    ready = [(bent(q, r, k, False, *greens[k % 3]), bent(q, r, k, True, *greens[k % 3])) for k, (q, r) in enumerate(((11.5, 5.6), (10.0, 4.4), (12.5, 6.4), (9.0, 3.6)))]
    n = round((on.b - on.a) / 3.6)
    for k in range(n):
        s = on.a + (on.b - on.a) * (k + 0.5) / n
        for side in (-1, 1):
            near, low = ready[(k + (side > 0) * 2) % 4]
            stick(on, s + 0.9 * side, side, 7.0 + 1.1 * (k % 3), near, low, -side * math.pi / 2)
    tufts = [(deep.weeds(0.8, k), deep.weeds(0.8, k, blades=3)) for k in range(3)]
    edging(on, tufts, 2.6, out=1.5)


def aquarium(on):
    """The tube stands on the ground; hoops of white and blue, fish swim round it."""
    c = on.c
    r, tall = 6.7, 1.0
    n = max(3, round((on.b - on.a) / 9.0))
    for k in range(n + 1):
        s = on.a + (on.b - on.a) * k / n
        h, low = Heap(), Heap()
        thick, tone = (0.62, "#3f9fe8") if k in (0, n) else (0.42, "#f4fdff")
        for hh, fine in ((h, 16), (low, 7)):
            for i in range(fine):
                base.arch(on, hh, s - thick, s + thick, r, r + 0.62, math.pi * i / fine, math.pi * (i + 1) / fine, tone, -0.1, tall)
        if k in (0, n):
            for i in range(9):
                e = math.pi * (i + 0.5) / 9
                h.pieces(ball(base.round_(on, s + (0.6 if k else -0.6), e, r + 0.32, -0.1, tall), (0.24,) * 3, "#fff6c0", None, 5, 3), kind="glow")
        on.put(h, s, low)
        if k == n:
            break
        e = on.a + (on.b - on.a) * (k + 1) / n
        h = Heap()
        for i in (0.22, 0.5, 0.78):
            for j in range(2):
                s0, s1 = s + (e - s) * j / 2, s + (e - s) * (j + 1) / 2
                base.arch(on, h, s0, s1, r + 0.05, r + 0.22, math.pi * i - 0.018, math.pi * i + 0.018, "#e4faff", -0.1, tall)
        for j in range(4):  # fish outside, close to the glass
            a = math.pi * (0.16 + 0.68 * on.rnd.random())
            m = s + (e - s) * (j + 0.5) / 4
            x, y, z = base.round_(on, m, a, r + 1.7 + 1.1 * on.rnd.random(), 0, tall)
            colour, stripe = deep.FISH[(k + j) % 5]
            yaw = c.yaw(m) + (math.pi if (k + j) % 2 else 0) + on.rnd.uniform(-0.3, 0.3)
            h.set(deep.fish(1.0, colour, stripe), (x, z, -y), yaw, 0.7 + 0.45 * on.rnd.random())
        on.put(h, (s + e) / 2)
    v, f, col = [], [], []
    m, w = round((on.b - on.a) / 3.5), 13
    for i in range(m + 1):
        for j in range(w):
            a = math.pi * j / (w - 1)
            v.append(base.round_(on, on.a + (on.b - on.a) * i / m, a, r + 0.1, -0.1, tall))
            shine = max(0.0, math.cos(a - math.pi * 0.36)) ** 8
            col.append(mix("#a8e8f8", "#ffffff", 0.2 + 0.8 * shine))
    for i in range(m):
        for j in range(w - 1):
            q = (i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j)
            f += [q, q[::-1]]
    from stadium_snow import raw
    part = raw([(x, z, -y) for x, y, z in v], f, col, "glow")
    part.name = part.data.name = "Glass%d" % int(c.start)


def jellies(on):
    """A cave of dark blue rock, open here and there; jellyfish shine under its roof."""
    c = on.c
    middle, long = (on.a + on.b) / 2, min(52.0, (on.b - on.a) * 0.86)
    a, rows, n = middle - long / 2, max(4, round(long / 3.4)), 14
    r0 = 6.6

    def out(k, i):  # its bumpy back
        return 9.0 + 0.9 * math.sin(k * 1.3 + i * 0.9) + 0.6 * math.sin(k * 0.7 - i * 1.9)
    for first in range(0, rows, 4):
        last = min(rows, first + 4)
        h, low = Heap(), Heap()
        for r, side in ((None, 1), (r0, -1)):
            v, f, col = [], [], []
            for k in range(first, last + 1):
                for i in range(n + 1):
                    e = math.pi * (-0.04 + 1.08 * i / n)
                    q = out(k, i) if r is None else r0 + 0.35 * math.sin(k * 1.7 + i * 1.3)
                    v.append(base.round_(on, a + long * k / rows, e, q, -0.4, 1.12))
                    if r is None:
                        up = math.sin(max(0.0, min(math.pi, e)))
                        col.append(mix(mix("#3f6f80", "#6fa8b0", up), "#6fd0a0", 0.7 * float(smooth(0.55, 0.95, up + 0.2 * math.sin(k * 2.1 + i)))))
                    else:
                        col.append(mix("#2c2f6a", "#5a4aa8", 0.5 + 0.5 * math.sin(k * 1.1 + i * 0.8)))
            for k in range(last - first):
                for i in range(n):
                    p = k * (n + 1) + i
                    q = (p, p + 1, p + n + 2, p + n + 1)
                    f.append(q if side > 0 else q[::-1])
            h.faces(v, f, A(col), "paint_both", shade=0.3)
        s0, s1 = a + long * first / rows, a + long * last / rows
        for i in range(5):
            base.arch(on, low, s0, s1, r0, 9.0, math.pi * i / 5, math.pi * (i + 1) / 5, "#5f97a4" if i in (1, 2, 3) else "#46788a", -0.4, 1.12)
        for j in range(3):  # crystals and mushrooms of light at the walls
            s = s0 + (s1 - s0) * (j + 0.5) / 3
            for side in (-1, 1):
                x, y, z = on.p(s, side * 5.75, 0.0)
                glow = ("#7af0ff", "#ff8af0", "#c49aff")[(first + j + (side > 0)) % 3]
                h.set(lathe([(0.34, -0.1), (0.42, 0.5), (0.0, 1.3)], [mix(glow, "#3a2a90", 0.4), glow, "#ffffff"], 5, kind="glow_both"), (x, z, -y), j, 0.8 + 0.4 * on.rnd.random())
        on.put(h, (s0 + s1) / 2, low)
    for s, k, way in ((a, 0, -1), (a + long, rows, 1)):  # the two mouths
        h = Heap()
        v = [base.round_(on, s, math.pi * (-0.04 + 1.08 * i / n), q, -0.4, 1.12) for q_ in (0, 1) for i in range(n + 1) for q in (out(k, i) if q_ else r0 + 0.35 * math.sin(k * 1.7 + i * 1.3),)]
        h.faces(v, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], [mix("#4f8494", "#79b4b8", (i % 3) / 2) for i in range(len(v))], "paint_both")
        for q, tone in ((0.22, deep.ORANGE), (0.63, deep.PINK), (0.8, deep.ORANGE)):
            x, y, z = base.round_(on, s + way * 0.12, math.pi * q, 7.9, -0.4, 1.12)
            h.set(deep.starfish(0.85, tone), (x, z, -y), c.yaw(s) + (math.pi if way < 0 else 0), tilt=math.pi / 2)
        on.put(h, s, False)
        for side in (-1, 1):
            near, simple = deep.branches(1.7, (deep.VIOLET, deep.CORAL)[side > 0], k), deep.branches(1.7, (deep.VIOLET, deep.CORAL)[side > 0], k, True)
            stick(on, s + way * 2.0, side, 9.6, near, simple)
    m = max(4, round(long / 5.2))
    tones = ("#ff7af0", "#6fe4ff", "#c49aff", "#ff9ad8")
    for k in range(m):  # over the heads of the drivers
        s = a + long * (k + 0.5) / m
        x, y, z = on.p(s, (-2.6, 2.4, 0.0)[k % 3], 5.7)
        on.put(Heap().set(deep.jellyfish(0.95, tones[k % 4]), (x, z, -y), k), s, Heap().set(deep.jellyfish(0.95, tones[k % 4], True), (x, z, -y), k))
    for s, way in ((a, -1), (a + long, 1)):  # and big ones before the mouths
        for side in (-1, 1):
            x, y, z = c.at(s + way * 4.5, side * 8.2)
            tone = tones[(1 + side + (way > 0)) % 4]
            on.put(Heap().set(deep.jellyfish(1.7, tone), (x, y + 6.4, z)), s, Heap().set(deep.jellyfish(1.7, tone, True), (x, y + 6.4, z)))


def gold(on):
    c = on.c
    ready = [(deep.coins(1, 0.7, k), deep.coins(1, 0.7, k, True)) for k in range(3)]
    n = round((on.b - on.a) / 7.5)
    for k in range(n):
        s = on.a + (on.b - on.a) * (k + 0.5) / n
        for side in (-1, 1):
            r = 2.4 + 0.7 * ((k + (side > 0)) % 3)
            near, low = ready[(k + (side > 0)) % 3]
            stick(on, s, side, 7.0 + r, Heap().set(near, size=r), Heap().set(low, size=r))
    for q, side in ((0.06, 1), (0.40, -1), (0.70, 1), (0.95, -1)):
        stick(on, on.a + (on.b - on.a) * q, side, 9.4, deep.chest(2.1), deep.chest(2.1, True), side * 0.9)
    s = c.ramps[0] + 9 if c.ramps else (on.a + on.b) / 2
    for q in (0.0, 9.0):  # hoops of coins over the jump
        h, low = Heap(), Heap()
        for i in range(17):
            e = math.pi * i / 16
            x, y, z = base.round_(on, s + q, e, 7.6, -0.3, 1.05)
            one = Heap().set(lathe([(0, -0.14), (0.78, -0.14), (0.86, 0), (0.78, 0.14), (0, 0.14)], ["#ffe27a", "#ffd84a", "#d99a24", "#ffd84a", "#ffe27a"], 12), tilt=math.pi / 2)
            h.set(deep.glowing(one), (x, z, -y), c.yaw(s + q))
        for i in range(5):
            base.arch(on, low, s + q - 0.2, s + q + 0.2, 7.0, 8.2, math.pi * i / 5, math.pi * (i + 1) / 5, "#ffd84a", -0.3, 1.05)
        on.put(h, s + q, low)


def current(on):
    """Rings of water that shine, and drops that dance round them."""
    n = max(4, round((on.b - on.a) / 8.0))
    for k in range(n + 1):
        s = on.a + (on.b - on.a) * k / n
        h = Heap()
        base.ring(on, h, s, 7.3, 0.34, "#5fe0ff", 2.7, 22, 4)
        base.ring(on, h, s + 0.5, 7.85, 0.13, "#d8ffff", 2.7, 16, 3)
        for i in range(9):
            e = TAU * i / 9 + k * 0.5
            x = on.p(s + on.rnd.uniform(-1.6, 1.6), -math.cos(e) * 8.5, 2.7 + math.sin(e) * 8.5)
            if math.sin(e) > -0.3:
                q = on.rnd.uniform(0.14, 0.36)
                h.pieces(ball(x, (q,) * 3, "#e8ffff" if i % 2 else "#8fecff", None, 5, 3), kind="glow")
        on.put(h, s, base.ring(on, Heap(), s, 7.3, 0.40, "#7fe8ff", 2.7, 12, 3))


def pearls(on):
    """The road lies on the open lids of giant shells; pearls along its edges."""
    c = on.c
    base.slab(on, ("#ffeae2", "#f8cfc8"), on.a - 2, on.b + 2, 0.5, 0.6)
    n = max(1, round((on.b - on.a) / 11.0))
    tones = (deep.SHELL, "#e8c4f0", "#ffd8a8", "#bfe4e8")
    for k in range(n):
        s = on.a + (on.b - on.a) * (k + 0.5) / n
        x, y, z = c.at(s)
        down = max(3.0, y - on.ground(x, z) + 1.2)
        h, low, tone = Heap(), Heap(), tones[k % 4]
        for heap, around in ((h, 28), (low, 10)):
            def ribs(e, j):
                return 1 + (0.05 if round(e / TAU * around) % 2 else -0.03) * (j > 0)
            heap.set(lathe([(0.8, -down), (1.4, -down * 0.45), (3.6, -1.7), (6.6, -0.72), (6.9, -0.52), (5.0, -0.5)], lambda e, j, t=tone: mix(mix(t, "#a8606c", 0.45 - 0.09 * j), "#ffffff", 0.45 * (round(e / TAU * around) % 2)), around, ribs), (x, y, z), c.yaw(s))
        for side in (-1, 1):  # half a shell stands behind every one
            q = c.at(s, side * 6.6)
            if on.track.gap(q[0], q[2]) > 1.2:
                yaw = c.yaw(s, side)
                h.set(deep.scallop(2.9, tone, 7), (q[0], q[1] - 0.5, q[2]), yaw)
                low.set(deep.scallop(2.9, tone, 3), (q[0], q[1] - 0.5, q[2]), yaw)
        on.put(h, s, low)
    m = max(2, round((on.b - on.a) / 1.5))
    for first in range(0, m, 8):
        h, low = Heap(), Heap()
        for k in range(first, min(m, first + 8)):
            s = on.a + (on.b - on.a) * (k + 0.5) / m
            for side in (-1, 1):
                x, y, z = on.p(s, side * (c.half(s) + 0.62), 0.42)
                tone = ("#fff6ee", "#ffdfe8", "#e4f4ff")[k % 3]
                h.pieces(ball((x, y, z), (0.60,) * 3, tone, None, 10, 6), ball((x - 0.2, y - 0.2, z + 0.42), (0.14, 0.14, 0.12), "#ffffff", None, 5, 3))
                low.pieces(ball((x, y, z), (0.60,) * 3, tone, None, 5, 3))
        on.put(h, on.a + (on.b - on.a) * (first + 4) / m, low)
