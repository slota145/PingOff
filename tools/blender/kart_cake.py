"""The birthday cake in the land of sweets -> assets/models/kart/world_cake.glb and .json (docs/references/kart_tracks_candy.jpg, on the right): a road that climbs over the layers of an island
of cake, round the birthday cake with its burning candles and down through the sponge; the shortcut runs right through the cake. Shared with the other two: kart_sweets.py.
Usage: tools/blender/build.sh kart_cake.py"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kart_road as kit  # noqa: E402
import kart_sweets as sweet  # noqa: E402
import kart_valley as valley  # noqa: E402
from kart_soft import A, TAU, Heap, ball, lathe, lin, mix, node, rope, smooth  # noqa: E402
from shapes import reset  # noqa: E402

CAKE = (50.0, -84.0)
BIG = 26.0                      # its radius
ROOF, TOP = 8.2, 17.0           # metres over its plate: the ceiling of the tunnel, the icing on the top
LANE = 6.0                      # half of the tunnel
SPONGE = (938, 966)             # metres of the lap below the arch of sponge
STANDS = [(8, 1), (22, 1), (1086, 1), (1074, 1), (16, -1)]
LAYERS = ("#f6d79a", "#f3cd86", "#ff9ec4", "#f6d79a", "#f8dfa8", "#fff6ea", "#f3cd86")
BANDS = ("#f0c884", "#f5d69c", "#efc27a", "#f8dfb0")


def layers(up):
    """The colour of the cut cake at a height."""
    return lin(LAYERS[int(max(0, up) / 1.3) % len(LAYERS)])


def edge(track):
    """The two halves of the cake beside the tunnel: outlines (x, z), the tunnel first, then the round side."""
    lane = track.cut
    cx, cz = CAKE
    on = [i for i in range(lane.n) if math.hypot(lane.all[i][0] - cx, lane.all[i][2] - cz) < BIG + 8]
    out = []
    for side in (-1, 1):
        wall = []
        for m in np.arange(on[0], on[-1], 1.0):
            x, _, z = lane.at(m, side * LANE)
            if math.hypot(x - cx, z - cz) < BIG - 0.05:
                wall.append((x, z))
        a0, a1 = (math.atan2(p[1] - cz, p[0] - cx) for p in (wall[-1], wall[0]))
        # round the side that does not cross the tunnel
        best = None
        for turn in (1, -1):
            much = (a1 - a0) % TAU if turn > 0 else -((a0 - a1) % TAU)
            n = max(4, int(abs(much) * 9))
            arc = [(cx + BIG * math.cos(a0 + much * i / n), cz + BIG * math.sin(a0 + much * i / n)) for i in range(1, n)]
            free = min(min(math.hypot(x - q[0], z - q[2]) for q in lane.all) for x, z in arc)
            if best is None or free > best[0]:
                best = (free, arc)
        out.append((wall, best[1]))
    return out


def cake(world, foot):
    """The big one: two halves, a roof over the tunnel, icing that drips, cream, balls of sugar round its foot, candles."""
    track, lane = world.track, world.track.cut
    cx, cz = CAKE
    quiet = {"hush": True, "s": lane.on(lane.n / 2)}
    h, low = Heap(), Heap()
    steps = [k * 1.3 for k in range(int(ROOF / 1.3) + 1)] + [ROOF]
    for wall, arc in edge(track):
        line = wall + arc + [wall[0]]
        for k, (y0, y1) in enumerate(zip(steps, steps[1:])):
            v, f = [], []
            for i, (x, z) in enumerate(line):
                v += [(x, -z, foot + y0), (x, -z, foot + y1)]
                if i:
                    f.append((i * 2 - 2, i * 2, i * 2 + 1, i * 2 - 1))
            tone = layers(y0 + 0.1)
            c = [tone * (0.90 + 0.10 * (i % 2)) for i in range(len(f))]
            h.faces(v, f, A(c), "paint_both", flat=True, shade=0.2)
        v = [(x, -z, foot + y) for x, z in line[::3] + [line[-1]] for y in (0, ROOF)]
        low.faces(v, [(i, i + 2, i + 3, i + 1) for i in range(0, len(v) - 2, 2)], ["#f6cf98"] * len(v), "paint_both")
    # the ceiling, the upper layers, the top
    n = 44
    ring = [(cx + BIG * math.cos(TAU * i / n), -(cz + BIG * math.sin(TAU * i / n))) for i in range(n)]
    h.faces([(x, y, foot + ROOF) for x, y in ring], [tuple(range(n))], ["#ffe9c8"] * n, "paint_both")
    stack = [ROOF, 9.6, 10.6, 11.9, 13.2, 14.4, 15.4]
    for k, (y0, y1) in enumerate(zip(stack, stack[1:])):
        tone = lin(("#f6d79a", "#ff9ec4", "#f8dfa8", "#f3cd86", "#f8dfa8", "#f6d79a")[k])
        h.faces([(x, y, foot + q) for q in (y0, y1) for x, y in ring], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], [tone * (0.93 + 0.07 * (i % 2)) for i in range(n)], "paint_both", shade=0.2)
    dark, white = "#f0dcd8", "#fffaf4"
    drip = [1.4 + 1.3 * (0.5 + 0.5 * math.sin(i * 1.45)) + 0.8 * (0.5 + 0.5 * math.sin(i * 0.61 + 1)) for i in range(n * 2)]
    m = n * 2
    v, c = [], []
    for r, up in ((0.62, 0.0), (0.45, 0.45), (0.55, None), (0.10, None), (-1.2, 0.3), (-5.0, 0.12), (-BIG, 0.10)):
        for i in range(m):
            a = TAU * i / m
            y = TOP - drip[i] if up == 0.0 and r == 0.62 else TOP - drip[i] * 0.55 if up == 0.45 else TOP - 0.7 if r == 0.55 else TOP - 0.05 if r == 0.10 else TOP + up
            v.append((cx + (BIG + r) * math.cos(a), -(cz + (BIG + r) * math.sin(a)), foot + y))
            c.append(mix(dark, white, 0.4 if y < TOP - 1 else 1.0))
    h.faces(v, [(k * m + i, k * m + (i + 1) % m, (k + 1) * m + (i + 1) % m, (k + 1) * m + i) for k in range(6) for i in range(m)], A(c), "paint_both", shade=0.25)
    low.set(lathe([(BIG, ROOF), (BIG, TOP - 2.4), (BIG + 0.5, TOP - 2.3), (BIG, TOP), (0, TOP + 0.2)], ["#f6cf98", "#ffb8cc", white, white, white], 16), (cx, foot, cz))
    low.faces([(x, y, foot + ROOF) for x, y in ring], [tuple(range(n))], ["#ffe9c8"] * n, "paint_both")
    world.set(h, (0, 0, 0), low=low, **quiet)
    swirl = sweet.cream(1.9, around=9, cherry=True), sweet.cream(1.9, around=6)
    for i in range(18):
        a = TAU * i / 18
        world.set(swirl[0], (cx + (BIG - 2.2) * math.cos(a), foot + TOP + 0.05, cz + (BIG - 2.2) * math.sin(a)), low=swirl[1], **quiet)
    for i in range(48):  # the balls of sugar
        a = TAU * i / 48
        x, z = cx + (BIG + 0.7) * math.cos(a), cz + (BIG + 0.7) * math.sin(a)
        if min(math.hypot(x - q[0], z - q[2]) for q in lane.all) < LANE + 1.3 or track.gap(x, z) < 1.4:
            continue
        world.set(Heap().pieces(ball((0, 0, 0.9), (1.25,) * 3, sweet.SPRINKLES[i % 7], None, 8, 5)), (x, foot, z), low=Heap().pieces(ball((0, 0, 0.9), (1.25,) * 3, sweet.SPRINKLES[i % 7], None, 5, 3)), **quiet)
    colours = (sweet.PINK, sweet.BLUE, sweet.YELLOW, sweet.GREEN, sweet.VIOLET, sweet.RED, sweet.ORANGE)
    for i in range(10):
        a, r = TAU * i / 7, 14.5
        if i > 6:
            a, r = TAU * i / 3 + 0.3, 5.0
        world.set(sweet.candle(0.95, 8.5 + 1.2 * (i % 3), colours[i % 7]), (cx + r * math.cos(a), foot + TOP + 0.1, cz + r * math.sin(a)), low=sweet.cane(0.95, 8.5 + 1.2 * (i % 3), (colours[i % 7], "#ffffff"), 2.4, 5), **quiet)
    rnd = np.random.default_rng(3)
    dots = Heap()
    for i in range(90):  # sprinkles on its sides
        a, y = rnd.uniform(0, TAU), rnd.uniform(9.0, TOP - 3.2)
        x, z = cx + (BIG + 0.06) * math.cos(a), cz + (BIG + 0.06) * math.sin(a)
        e, q = A((-math.sin(a), -math.cos(a), 0)) * 0.5, rnd.uniform(-0.5, 0.5)
        dots.pieces(rope([A((x, -z, foot + y)) - e - A((0, 0, q)), A((x, -z, foot + y)) + e + A((0, 0, q))], [0.16, 0.16], sweet.SPRINKLES[i % 7], 2, 4, (math.cos(a), -math.sin(a), 0)))
    world.set(dots, (0, 0, 0), low=False, **quiet)
    # the mouths of the tunnel: an arch of cream and lamps inside
    inside_ = [m for m in range(lane.n) if math.hypot(lane.all[m][0] - cx, lane.all[m][2] - cz) < BIG - 0.5]
    a, b = inside_[0], inside_[-1]
    for s, way in ((a - 0.6, -1), (b + 0.6, 1)):
        for i in range(13):
            e = math.pi * i / 12
            x, y, z = lane.at(s, -math.cos(e) * 6.6, 7.7 * math.sin(e) ** 0.8 if 0 < i < 12 else 0.0)
            world.set(Heap().pieces(ball((0, 0, 0), (0.95,) * 3, (sweet.WHITE, sweet.PINK)[i % 2], None, 8, 6)), (x, y, z), **quiet)
    for m in range(a + 5, b - 3, 8):
        for side in (-1, 1):
            x, y, z = lane.at(m, side * (LANE - 0.3), 5.2)
            world.set(Heap().pieces(ball((0, 0, 0), (0.5,) * 3, "#fff0a0", None, 7, 5), kind="glow"), (x, y, z), **quiet)
    return [(cx, cz, BIG + 3)]


def sponge(world):
    """The arch of cake over the main road where it leaves the layers, with cream and macarons on it."""
    track = world.track
    a, b = SPONGE
    for p in np.arange(a, b, 7.0):
        def outside(s):
            h = track.half(s) + 1.6
            rows = [(h, -1.5), (h, 1.4), (h, 2.7), (h, 4.0), (h * 0.96, 5.3), (h * 0.80, 6.6), (h * 0.5, 7.6), (0, 7.9)]
            outer = [(h + 5.5, 9.4), (h + 5.8, 8.3), (h + 5.8, 7.0), (h + 5.8, 5.7), (h + 5.8, 4.2), (h + 6.0, 2.6), (h + 6.4, -2.0)]
            return [(-u, y) for u, y in rows[:-1]] + [(u, y) for u, y in rows[::-1]] + [(u, y) for u, y in outer] + [(0, -2.5)] + [(-u, y) for u, y in outer[::-1]] + [(0, 10.2), (outer[0][0], outer[0][1])]

        def tone(i, j, up):
            return lin("#fffaf4") if up > 9 else layers(up + 1.0) * (0.95 + 0.05 * (i % 2))
        h = Heap()
        for part in (lambda s: outside(s)[:15], lambda s: outside(s)[14:22][::1], lambda s: outside(s)[23:30], lambda s: outside(s)[29:32]):
            h.set(valley.sweep(track, p, min(b, p + 7.0), 3.5, part, tone))
        world.set(h, (0, 0, 0), s=p + 3.5, hush=True)
    for s, way in ((a, -1), (b, 1)):  # its cut sides: layers
        rows = outside(s)
        inner, h = rows[:15], Heap()
        steps = [-2.0, 0.3, 1.6, 2.9, 4.2, 5.5, 6.8, 8.1, 9.9]
        w = track.half(s) + 7.6
        for y0, y1 in zip(steps, steps[1:]):
            for side in (-1, 1):
                def hole(y):
                    ys, us = [q[1] for q in rows[:8]], [-q[0] for q in rows[:8]]
                    return float(np.interp(y, ys, us)) if y < ys[-1] else 0.0
                pts = [valley.P(track, s, side * u, y) for u, y in ((hole(y0), y0), (w, y0), (w, y1), (hole(y1), y1))]
                h.faces(pts, [(0, 1, 2, 3)], [lin("#fffaf4") if y1 > 9 else layers(y0 + 1.0)], "paint_both", flat=True)
        world.set(h, (0, 0, 0), s=s, hush=True)
        for i in range(9):
            x, y, z = track.at(s, (i - 4) * w / 4.4, 9.6)
            world.set(sweet.cream(1.0, (sweet.WHITE, "#ffd0e4")[i % 2], around=12), (x, y, z), s=s, hush=True, low=sweet.cream(1.0, around=6))
    out = []
    for k, (t, u) in enumerate(((0.3, -7), (0.7, -3), (0.35, 1), (0.7, 5), (0.3, 8))):
        x, y, z = track.at(a + (b - a) * t, u, 9.5)
        world.set(sweet.macaron(2.3, ("#f7a8c4", "#a8dcb0", "#f9dc8a", "#c4b0f0", "#f7bd94")[k]), (x, y, z), k, s=a, hush=True, low=sweet.macaron(2.3, ("#f7a8c4", "#a8dcb0", "#f9dc8a", "#c4b0f0", "#f7bd94")[k], 7), tilt=0.1)
    for s in range(a - 1, b + 2, 5):
        x, _, z = track.at(s)
        out.append((x, z, 17))
    return out


def slice_(world, level):
    """The rainbow cake in the lower bend, with a piece cut out."""
    x, z = 38.0, 84.0
    y, r, high, n = level(x, z) - 0.2, 12.0, 10.0, 34
    h, low = Heap(), Heap()
    a0, a1 = math.radians(35), math.radians(325)
    line = [(r * math.cos(a0 + (a1 - a0) * i / n), r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
    h.faces([(p, q, t) for t in (0, high) for p, q in line], [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], ["#fff6ea" if i % 2 else "#fbeee0" for i in range(n)], "paint_both", shade=0.25)
    h.faces([(0, 0, high)] + [(p, q, high) for p, q in line], [(0, i + 1, i + 2) for i in range(n)], ["#fffaf4"] * (n + 2), "paint_both")
    tones = ("#8f7be0", "#fff6ea", "#6fcf74", "#fff6ea", "#ffd35c", "#fff6ea", "#ff9a52", "#fff6ea", "#f56a94", "#fff6ea")
    ys = [0, 1.7, 2.0, 3.7, 4.0, 5.7, 6.0, 7.7, 8.0, 9.6, high]
    for end in (line[0], line[-1]):
        for k in range(10):
            h.faces([(0, 0, ys[k]), (end[0], end[1], ys[k]), (end[0], end[1], ys[k + 1]), (0, 0, ys[k + 1])], [(0, 1, 2, 3)], [tones[k]], "paint_both", flat=True)
    low.set(h)
    for i in range(12):
        a = a0 + 0.1 + (a1 - a0 - 0.2) * i / 11
        h.set(sweet.cream(1.3, around=12), (0.87 * r * math.cos(a), high, -0.87 * r * math.sin(a)))
    h.set(sweet.strawberry(1.7), (-3.0, high, 0))
    world.set(h, (x, y, z), -0.5, low=low)
    return [(x, z, r + 2)]


def sights(world, level):
    track, clear = world.track, []

    def place(s, side, out, r):
        x, z = track.beside(s, side, out)
        clear.append((x, z, r))
        return (x, level(x, z) - 0.1, z), track.yaw(s, side) + side * 0.5
    tones = ("#f7a8c4", "#f9dc8a", "#a8dcb0", "#c4b0f0", "#f7bd94", "#9fd4f0")
    ready = [(sweet.macaron(1, t), sweet.macaron(1, t, 7)) for t in tones]
    for k, (s, side, out, r, many) in enumerate(((272, 1, 8, 2.6, 3), (282, 1, 12, 2.4, 2), (300, 1, 8, 2.8, 2), (212, -1, 8, 2.4, 2), (690, 1, 9, 2.6, 3), (702, 1, 12, 2.2, 2), (1000, 1, 9, 2.6, 3), (1010, 1, 13, 2.4, 2), (470, 1, 8, 2.4, 2), (335, 1, 11, 2.8, 3), (30, -1, 9, 2.4, 2), (1040, -1, 8, 2.4, 3), (560, 1, 9, 2.6, 2), (890, 1, 24, 2.4, 2))):
        at, turn = place(s, side, out, r)
        for j in range(many):
            near, low = ready[(k + j) % 6]
            world.set(near, (at[0] + 0.15 * math.sin(j * 2 + k), at[1] + 1.04 * r * j, at[2]), j, r, low=low)
    berry = sweet.strawberry(1.0)
    for k, (s, side, out, r) in enumerate(((56, -1, 9, 2.6), (62, -1, 12, 2.0), (52, -1, 14, 2.3), (250, -1, 9, 2.0), (246, -1, 12, 2.6), (490, 1, 13, 2.8), (497, 1, 9, 2.2), (620, 1, 10, 2.8), (626, 1, 14, 2.2), (985, -1, 9, 2.4), (840, -1, 9, 2.4))):
        at, turn = place(s, side, out, r)
        world.set(berry, (at[0], at[1] + 0.1, at[2]), k, r, tilt=0.25 * math.sin(k * 2), low=lathe([(0.4, 0), (0.95, 0.9), (0.6, 1.5), (0, 1.6)], ["#d92844", "#ee3a50", "#f04a5c", "#5cbc50"], 6))
    for k, (s, side, out, r, tall, colour) in enumerate(((770, -1, 9, 0.8, 7.5, sweet.GREEN), (778, -1, 12, 0.8, 9, sweet.VIOLET), (650, 1, 9, 0.85, 8.5, sweet.BLUE), (640, 1, 12, 0.8, 7, sweet.PINK), (360, 1, 8, 0.8, 8, sweet.RED), (520, 1, 9, 0.85, 8.5, sweet.YELLOW), (545, 1, 11, 0.85, 7, sweet.GREEN), (590, 1, 9, 0.8, 9, sweet.RED))):
        at, turn = place(s, side, out, 1.6)
        world.set(sweet.candle(r, tall, colour), at, low=sweet.cane(r, tall, (colour, "#ffffff"), 2.0, 5))
        world.set(sweet.cream(1.7, around=12), (at[0], at[1] - 0.6, at[2]), low=False)
    for k, (s, side, out, r) in enumerate(((1060, 1, 13, 3.4), (90, -1, 14, 3.6), (440, 1, 12, 3.2), (730, 1, 11, 3.4), (330, -1, 9, 2.6))):
        at, turn = place(s, side, out, r)
        world.set(sweet.cupcake(r, (sweet.BLUE, sweet.PINK, sweet.GREEN, sweet.VIOLET, sweet.YELLOW)[k], ("#ffd0e4", "#fff6ea", "#d9c8ff", "#c8ecff", "#ffd0e4")[k]), at, turn, low=lathe([(0.66 * r, 0), (0.92 * r, 0.95 * r), (r, 1.3 * r), (0, 2.8 * r)], [sweet.BLUE, sweet.BLUE, sweet.WHITE, sweet.WHITE], 8))
    return clear


def main():
    reset()
    track = kit.Track("cake")
    world = valley.valley(track, pieces=9, floors=4)
    plain = sweet.island(track, 0.6, True)
    foot = float(track.cut.at(track.cut.n / 2)[1]) - 0.25

    def ground(x, z, gap, level):
        y = plain(x, z, gap, level)
        k = float(smooth(BIG + 6, BIG + 1, math.hypot(x - CAKE[0], z - CAKE[1]))) * float(smooth(0.5, 4.0, gap))
        return y * (1 - k) + foot * k
    level = valley.ground_level(track, ground)
    seats = []
    clear = cake(world, foot) + sponge(world) + slice_(world, level) + sights(world, level)
    clear += [sweet.stand(world, s, side, seats) for s, side in STANDS]
    tar = sweet.tar(track)

    def crumb(s, u, h):
        c = mix("#f3cf8e", "#e8bb74", 0.5 + 0.5 * math.sin(s * 0.8 + 2.2 * math.sin(u * 0.9)))
        k = u / h * 2.5
        c = mix(c, "#ff9ec4", 0.9 * float(smooth(0.34, 0.26, abs(abs(k) - 1.4))))
        return mix(c, "#fff8ec", 0.9 * float(smooth(0.80, 0.90, abs(u / h) + 0.04 * math.sin(s * 0.9))))
    lane = track.cut
    kit.road(world, tar, sweet.MARKS, columns=6, step=3.0, shoulder="#e6cfc0", sides=("#ff6fa8", "#fff2c0", "#7fd0f0"), lip="#ffffff", arrows="#ffffff", cut_colour=valley.cut_paint(track, crumb, lambda s, u, h, edge=1.0: tar(s, u, h)), cut_marks=[], wedge="#fbeadb")
    sweet.cane_barrier(world, ((sweet.PINK, sweet.WHITE), (sweet.RED, sweet.WHITE), (sweet.YELLOW, sweet.WHITE, sweet.BLUE, sweet.WHITE)), posts="#a9683a")
    valley.chevrons(world, "#ffffff", "#f0568a")
    valley.fork(world, level)
    kit.land(world, ground, sweet.icing("#fff3e2", "#fbe3cf", bands=BANDS), (-185, 180, -210, 190), spacing=lambda x, z, gap: 3.6 if 22 < gap < 42 or (gap < 24 and gap > 7) else min(16.0, max(3.6, 2.4 + 0.42 * gap)), step=3.5)
    sweet.sea(world)
    clear += [sweet.lollies_late(world, "LateLollies0", 420, 1, 7.0, level), sweet.lollies_late(world, "LateLollies1", 674, 1, 7.0, level), sweet.lollies_late(world, "LateLollies2", 1062, 1, 7.5, level)]
    x, z = CAKE
    sweet.balloons_late(world, "LateBalloons", [(x + 33 * math.cos(k * 0.79), foot + 24 + 5 * (k % 3), z + 33 * math.sin(k * 0.79), 2.6 + 0.6 * (k % 2)) for k in range(8)])
    trees = [(sweet.cotton(1, c, k), sweet.cotton(1, c, k, True)) for k, c in enumerate(("#ff9fcf", "#9fd8ff", "#cdb0ff"))]
    sweet.scatter(world, clear, level, [q[0] for q in trees], 44, 7, 20, (1.9, 3.1), 22, apart=1.15, low=[q[1] for q in trees])
    puffs = [(sweet.cream(1, around=12), sweet.cream(1, around=6)), (sweet.cream(1, "#ffd0e4", "#eb9cc0", 12), sweet.cream(1, "#ffd0e4", "#eb9cc0", 6)), (sweet.cream(1, "#ffeaa8", "#e8c46c", 12), sweet.cream(1, "#ffeaa8", "#e8c46c", 6))]
    sweet.scatter(world, clear, level, [q[0] for q in puffs], 70, 2.2, 18, (0.7, 1.6), 24, low=[q[1] for q in puffs])
    drops = [(sweet.gumdrop(1, c), sweet.gumdrop(1, c, 6)) for c in (sweet.RED, sweet.GREEN, sweet.ORANGE, sweet.BLUE, sweet.VIOLET)]
    sweet.scatter(world, clear, level, [q[0] for q in drops], 50, 2.2, 14, (0.6, 1.3), 21, low=[q[1] for q in drops])
    sweet.sprinkles(world, level, 1000)
    paths = sweet.airship(world, [[90, 32, 60], [60, 27, 110], [0, 27, 140], [-80, 27, 125], [-135, 28, 60], [-140, 32, -30], [-100, 38, -130], [0, 42, -165], [90, 42, -150], [135, 40, -90], [100, 36, -10]])
    sweet.horizon(world, ("#ffd9b8", "#ffcfae"), "#fff4e6")
    world.save(sweet.numbers(seats, "#fff0dc", paths=paths, sky={"top": "#6cc6f0", "horizon": "#fff4e6", "ground": "#ffe2c8"}))


if __name__ == "__main__":
    main()
