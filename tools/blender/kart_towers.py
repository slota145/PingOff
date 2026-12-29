"""The towers and walls of the merry castle -> assets/models/kart/world_towers.glb and .json (docs/references/kart_tracks_castle.jpg, on the right): along the top of the walls from tower to
tower, round the big clock and the tower with the winding stairs; the shortcut runs over the drawbridge. Shared: kart_ghosts.py. Usage: tools/blender/build.sh kart_towers.py"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kart_deep as deep  # noqa: E402
import kart_ghosts as spooky  # noqa: E402
import kart_road as kit  # noqa: E402
import kart_valley as valley  # noqa: E402
from kart_movers import boxy  # noqa: E402
from kart_soft import A, TAU, Heap, lathe, lin, mix, node, rope, smooth  # noqa: E402
from shapes import reset  # noqa: E402

MOAT = [[(58, 88, 13), (84, 82, 15), (110, 82, 17)]]
BRIDGE = (50, 90)              # metres of the shortcut
GATE = 96
STANDS = [(10, 1), (24, 1), (1351, 1), (1337, 1), (16, -1)]


def clock(low=False):
    """The clock tower: wood and stone, four faces, gears that look out."""
    beam, plank = "#8a5a3a", "#b07c4e"
    h = Heap().set(boxy((17, 17, 3), (0, 0, 1.0), spooky.STONE, 0)).set(boxy((13, 13, 25), (0, 0, 14), plank, 0)).set(boxy((15.4, 15.4, 1.2), (0, 0, 26.6), spooky.GOLD, 0)).set(boxy((10.5, 10.5, 9), (0, 0, 31), plank, 0)).set(boxy((12.6, 12.6, 1.0), (0, 0, 35.8), spooky.GOLD, 0))
    h.set(lathe([(9.6, 36.2), (6.2, 40), (2.6, 46), (0, 52)], [mix(spooky.ROOF, "#241a50", 0.3), spooky.ROOF, "#8268c0", "#a890dc"], 4), turn=math.pi / 4)
    for k in range(4):
        a = k * math.pi / 2
        c, s = math.cos(a), math.sin(a)
        put = lambda heap, x, y, up, **more: h.set(heap, (x * c + y * s, up, -x * s + y * c), a, **more)
        put(spooky.dial(4.9, low), 0, 6.7, 20.0)
        put(spooky.window(2.6, 4.6, (0, 0, 0)), -2.4, 5.5, 29.0)
        put(spooky.window(2.6, 4.6, (0, 0, 0)), 2.4, 5.5, 29.0)
        h.set(boxy((1.6, 1.6, 25), (0, 0, 14), beam, 0), (6.4 * c + 6.4 * s, 0, 6.4 * c - 6.4 * s))
        h.set(lathe([(1.5, 26.8), (1.1, 30), (0, 34.5)], [spooky.ROOF, "#8268c0", "#b8a0e8"], 4 if low else 8), (7.0 * c + 7.0 * s, 0, 7.0 * c - 7.0 * s))
        if not low:
            put(boxy((13.4, 0.8, 1.2), (0, 0, 0), beam, 0), 0, 6.5, 13.4)
            for x, y, r, tone in ((-2.4, 8.3, 3.0, 0), (2.5, 6.6, 2.4, 1), (3.0, 10.9, 1.7, 2)):
                put(spooky.gear(r, 0.7, 12 if r > 2.2 else 9, (spooky.GOLD, "#d88a4a", "#e8d08a")[tone]), x, 6.9, y, tilt=math.pi / 2)
    return h


def spiral_tower(low=False):
    """The tower with the way that winds round it."""
    n, h = (10 if low else 24), Heap()

    def brick(a, k):
        i = round(a / TAU * n)
        return mix(mix(spooky.STONE, spooky.SHADE, 0.35 - 0.05 * k), spooky.PALE, 0.35 * ((i * 7 + k * 5) % 4 == 0))
    h.set(lathe([(9.4, -1), (8.6, 4), (8.2, 9), (7.8, 14), (7.4, 19), (7.0, 24), (6.8, 29), (8.4, 30.5), (8.4, 32.5), (0, 32.5)], brick, n))
    h.set(lathe([(9.8, 32.2), (6.6, 37), (3.0, 44), (0, 52)], [mix(spooky.ROOF, "#241a50", 0.35), spooky.ROOF, "#8268c0", "#a890dc"], n))
    m = 26 if low else 60
    v, f, col = [], [], []
    for i in range(m + 1):
        t = i / m
        a, z, r = TAU * 2.6 * t, 1.0 + 24.0 * t, 8.6 - 1.4 * t
        for q, up in ((r - 0.6, -1.0), (r + 3.2, -0.7), (r + 3.3, 1.3 if i % 2 == 0 or low else 0.8), (r + 2.6, 1.3 if i % 2 == 0 or low else 0.8), (r + 2.6, 0.1), (r - 0.6, 0.1)):
            v.append((q * math.cos(a), q * math.sin(a), z + up))
        col += [lin(spooky.SHADE), lin(spooky.STONE), lin(spooky.PALE), lin(spooky.PALE), lin("#c8b8b4"), lin("#b4a4b0")]
    for i in range(m):
        f += [(i * 6 + j, (i + 1) * 6 + j, (i + 1) * 6 + j + 1, i * 6 + j + 1) for j in range(5)]
    h.faces(v, f, A(col), "paint_both", shade=0.3)
    if low:
        return h
    for k in range(12):
        a, z = k * 1.25 + 0.5, 4.5 + 2.0 * k
        t = (z - 1) / 24
        r = 8.6 - 1.5 * min(1, t)
        if abs(math.remainder(a - TAU * 2.6 * t, TAU)) > 0.9:
            h.set(spooky.window(1.9, 3.2, (0, 0, 0)), ((r + 0.15) * math.sin(a + math.pi / 2), z, (r + 0.15) * math.cos(a + math.pi / 2)), a + math.pi / 2)
    h.pieces(rope([(0, 0, 51), (0, 0, 58)], [0.2, 0.14], spooky.DARK, 2, 5, (0, 1, 0)))
    return h.faces([(0, 0, 57.6), (0, 0, 53.8), (6.5, 0.4, 55.4)], [(0, 1, 2)], [spooky.RED, spooky.RED, "#ff7a6a"], "paint_both")


def drawbridge(world, level):
    """The bridge with its chains and the gate behind it."""
    lane = world.track.cut
    spooky.deck(world, lane, *BRIDGE, deep=6.0, ropes=False)
    out = spooky.gate(world, GATE, lane, 6.9, 8.6, True, 1.8, level=level)
    on = spooky.Of(world, lane)
    h, low = Heap(), Heap()
    for side in (-1, 1):
        a, b = A(on.p(GATE - 1.6, side * 6.6, 11.0)), A(on.p(BRIDGE[0] + 14, side * (lane.half(70) + 0.9), 0.4))
        n = 15
        for k in range(n):
            p = a + (b - a) * (k + 0.5) / n
            d = (b - a) / n * 0.62
            e = A((0, 0, 0.30)) if k % 2 else A((-d[1], d[0], 0)) / max(1e-6, math.hypot(d[0], d[1])) * 0.30
            q = [p - d, p + e, p + d, p - e, p - d]
            h.pieces(rope(q, [0.13], "#5a5478", 9, 4, (0.3, 0.2, 1)))
        low.pieces(rope([a, b], [0.18, 0.18], "#5a5478", 2, 3, (0.1, 0.1, 1)))
    world.set(h, (0, 0, 0), s=lane.on(GATE - 14), hush=True, low=low)
    return out


def corners(world, level):
    """Round towers behind the bends, little flags from one to the next."""
    track, out = world.track, []
    row = ((104, 12, 4.4, 20), (150, 13, 4.0, 17), (206, 12, 4.6, 22), (442, 12, 4.4, 20), (492, 12, 3.8, 16), (622, 12, 4.2, 19), (668, 14, 5.0, 25), (880, 13, 4.4, 20), (906, 13, 4.0, 17), (1106, 12, 4.4, 20), (1166, 12, 3.8, 16), (1212, 13, 4.8, 23), (1262, 12, 4.2, 18), (1310, 13, 3.8, 16))
    last = None
    for k, (s, away, r, tall) in enumerate(row):
        for q in range(12):
            x, z = track.beside(s, 1, away + q * 1.5)
            if track.gap(x, z) > r * 1.2 + 1.5:
                break
        else:
            last = None
            continue
        y = max(level(x, z), track.at(s)[1] - 4) - 0.6
        top = "roof" if k % 3 == 2 else "crown"
        world.set(spooky.tower(r, tall, top, seed=k), (x, y, z), k, low=spooky.tower(r, tall, top, True))
        out.append((x, z, r * 1.5))
        here = (x, y + tall * 0.95, z, s)
        if last and here[3] - last[3] < 80:
            spooky.pennants(world, "Flags", last[:3], here[:3], 3.0, 16)
        last = here
    return out


def middle(world, level):
    """The clock in the lower bay, the winding tower in the upper one, gears that lie in the grass."""
    out = []

    def put(near, low, x, z, turn, r, up=0.0):
        world.set(near, (x, level(x, z) - 0.4 + up, z), turn, low=low)
        out.append((x, z, r))
    put(clock(), clock(True), -8, 84, 0.0, 13)
    tones = (spooky.GOLD, "#d88a4a", "#e8d08a")
    for k, (x, z, r) in enumerate(((-28, 92, 7.0), (12, 98, 6.4), (-6, 106, 5.4), (24, 88, 4.6), (-36, 78, 4.4))):
        if k % 2:
            put(spooky.gear(r, 1.6, 14, tones[k % 3]), spooky.gear(r, 1.6, 10, tones[k % 3], True), x, z, k * 0.7, r, 1.0)
        else:  # these turn slowly
            node("SpinGearA%d" % k, spooky.gear(r, 1.6, 14, tones[k % 3]), (x, level(x, z) + 0.9, z))
            out.append((x, z, r))
    put(spiral_tower(), spiral_tower(True), -22, -112, 0.4, 14)
    for k, (x, z, r, tall) in enumerate(((22, -118, 4.6, 20), (-62, -104, 4.2, 18), (-108, -30, 4.4, 20), (-100, 14, 5.0, 24), (-96, 62, 4.2, 18))):
        if world.track.gap(x, z) > r + 4:
            top = ("roof", "crown")[k % 2]
            put(spooky.tower(r, tall, top, seed=k), spooky.tower(r, tall, top, True), x, z, k, r * 1.6)
    for (ax, az), (bx, bz) in (((-22, -112), (22, -118)), ((-22, -112), (-62, -104)), ((-108, -30), (-100, 14)), ((-100, 14), (-96, 62))):  # walls between them
        n = max(1, round(math.hypot(bx - ax, bz - az) / 12))
        turn = math.atan2(-(bz - az), bx - ax)
        w = math.hypot(bx - ax, bz - az) / n
        for k in range(n):
            x, z = ax + (bx - ax) * (k + 0.5) / n, az + (bz - az) * (k + 0.5) / n
            if world.track.gap(x, z) > 7:
                world.set(spooky.wall(w, 9, windows=1, foot=5), (x, level(x, z) - 0.4, z), turn, low=spooky.wall(w, 9, True, foot=5))
                out.append((x, z, w / 2))
    return out


def main():
    reset()
    track = kit.Track("towers")
    track.cut.lift(BRIDGE[0] + 3, BRIDGE[1] + 1)
    world = valley.valley(track, pieces=11, floors=3)
    pool = deep.basin(MOAT)
    plain, way = deep.sunk(track, pool, 0.6, True), track.cut.all[BRIDGE[0]:BRIDGE[1] + 1]

    def ground(x, z, gap, level):
        """The land never looks through the planks of the bridge."""
        q = way[np.argmin(np.hypot(way[:, 0] - x, way[:, 2] - z))]
        under = float(smooth(9.5, 7.0, math.hypot(q[0] - x, q[2] - z)))
        y = plain(x, z, gap, level)
        return y + (min(y, q[1] - 1.6) - y) * under
    level = valley.ground_level(track, ground)
    seats = []

    def dry(x, z, r=0.0):
        return pool(x, z) > r + 1.0
    clear = drawbridge(world, level) + middle(world, level) + corners(world, level)
    clear += [spooky.stand(world, s, side, seats) for s, side in STANDS]
    clear += spooky.gate(world, 366, level=level) + spooky.gate(world, 890, level=level) + spooky.gate(world, 1100, level=level, towers=False)
    spooky.water(world, MOAT[0], "#6ad8f0", "#2f7fc0")
    bushes = [(spooky.bush(1, k, colour=c), spooky.bush(1, k, True, c)) for k, c in enumerate(("#6fae5a", "#549468", "#86b858"))]
    spooky.fill(world, clear, level, [bushes[0], (spooky.jack(1, 0), spooky.pumpkin(1, True)), bushes[1], (spooky.jack(1, 2), spooky.pumpkin(1, True)), bushes[2]], 46, (1.4, 3.2), 6, dry, (-140, 130, -160, 125))
    spots = [(66, 1, 5), (240, 1, 5), (330, 1, 5), (420, 1, 5), (560, -1, 5), (650, -1, 5), (790, -1, 5), (900, -1, 5), (1010, -1, 5), (1140, -1, 5), (1230, -1, 5), (1300, 1, 5)]
    for k in range(0, len(spots), 4):
        spooky.ghosts(world, "Ghosts%d" % k, [spooky.beside(world, level, s, side, out, 1.0, 1.6) for s, side, out in spots[k:k + 4]])
    paths = spooky.flight("Fly", [[50, 26, 40], [0, 30, 60], [-50, 34, 70], [-60, 30, 10], [-20, 32, -40], [60, 34, -110], [0, 38, -80], [-50, 34, -90], [-40, 28, 0]], 4, 1.8)
    spooky.ghosts_late("LateGhosts", spooky.over(world, ((60, 7), (150, -8), (270, 8), (450, -7), (600, 8), (680, -7), (900, 8), (1060, 7), (1170, 8), (1290, -7))))
    for k, (s, side) in enumerate(((330, -1), (830, -1), (1250, -1))):
        x, z = track.beside(s, side, 9)
        spooky.chimneys(world, "LateCandles%d" % k, [(x + 4.4 * dx, level(x, z) - 0.3, z + 3 * dz) for dx, dz in ((0, 0), (1, 0.6), (-1, 0.5))])
        clear.append((x, z, 6.5))

    def boards(s, u, h):
        if BRIDGE[0] - 1 < s < BRIDGE[1] + 1:
            return lin("#7a5034")
        i, j = math.floor(s / 2.0), math.floor(u / 2.0 + 0.5 * (math.floor(s / 2.0) % 2))
        return mix("#c8a888", "#a8846c", ((i * 7 + j * 3) % 5) / 4)
    spooky.finish(world, ground, level, spooky.meadow("#74b060", "#478a6c", (spooky.STONE, spooky.SHADE)), seats, clear, dry, (-215, 195, -225, 195),
                  lambda x, z, gap: 4.2 if abs(pool(x, z)) < 5 or 20 < gap < 40 else min(14.0, max(4.2, 2.4 + 0.42 * gap)), paths, boards, spooky.ramparts, 0.8, seed=60, arrows="#c8344a", step=4.0)


if __name__ == "__main__":
    main()
