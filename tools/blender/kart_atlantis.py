"""The sunken city in the land under the sea -> assets/models/kart/world_atlantis.glb and .json (docs/references/kart_tracks_sea.jpg, on the right): up the terraces, through rings of water,
round the ruins and down past the whale; the shortcut runs through the gate of the castle of pearls. Shared: kart_deep.py. Usage: tools/blender/build.sh kart_atlantis.py"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kart_deep as deep  # noqa: E402
import kart_road as kit  # noqa: E402
import kart_sweets as sweet  # noqa: E402
import kart_valley as valley  # noqa: E402
from kart_movers import boxy  # noqa: E402
from kart_soft import A, TAU, Heap, ball, lathe, lin, mix, node, smooth  # noqa: E402
from shapes import reset  # noqa: E402

STANDS = [(8, 1), (22, 1), (1313, 1), (1299, 1), (14, -1)]
GATE = 86                      # metres of the shortcut: the gate of the castle
WALL, PALE, ROSE, SHADE = "#f3dfd8", "#fffaf4", "#f4c0c8", "#c79aa8"


def column(r, tall, broken=False, low=False, stone=PALE):
    """Grooved, with a round head; a broken one ends in a slope."""
    h = Heap().set(boxy((2.7 * r, 2.7 * r, 0.5 * r), (0, 0, 0.2 * r), mix(stone, SHADE, 0.25), 0.1 * r))
    n = 6 if low else 12
    p = [(1.05 * r, 0.4 * r), (0.98 * r, 0.8 * r), (0.92 * r, tall * 0.5), (0.85 * r, tall - 0.9 * r), (0.85 * r, tall)]
    h.set(lathe(p + [(0, tall)], lambda a, k: mix(stone, SHADE, 0.42 if round(a / TAU * n) % 2 else 0.04), n, lambda a, k: 1.0 if low else 1 - 0.07 * (round(a / TAU * n) % 2)))
    if broken:
        return h.set(boxy((1.5 * r, 1.4 * r, 0.7 * r), (0.1 * r, 0, tall + 0.1 * r), mix(stone, SHADE, 0.12), 0.25 * r))
    h.set(lathe([(0.9 * r, tall - 0.2 * r), (1.45 * r, tall + 0.25 * r), (1.45 * r, tall + 0.5 * r), (0, tall + 0.55 * r)], [mix(stone, SHADE, 0.3), stone, stone, stone], 7 if low else 10))
    return h


def tower(r, tall, low=False, windows=3, roof=1.7, tone=WALL):
    """Round, with a crown, a roof like a sea snail and a pearl on top."""
    n = 8 if low else 14
    h = lathe([(1.12 * r, -0.5), (1.02 * r, 0.12 * tall), (0.95 * r, 0.9 * tall), (1.18 * r, 0.95 * tall), (1.18 * r, tall), (0, tall)], [mix(tone, SHADE, 0.45), tone, mix(tone, PALE, 0.4), PALE, PALE, PALE], n)
    h.set(deep.spire(1.12 * r, roof * r * 1.25, ROSE, 3 if low else 6, n - 4), (0, tall, 0))
    h.pieces(ball((0, 0, tall + roof * r * 1.32), (0.26 * r,) * 3, "#fff8f0", None, 6, 4), kind="glow")
    if not low:
        for k in range(9):
            a = TAU * k / 9
            h.set(boxy((0.42 * r, 0.24 * r, 0.42 * r), (0, 0, 0.2 * r), PALE, 0), (1.1 * r * math.cos(a), tall, -1.1 * r * math.sin(a)), a + math.pi / 2)
        for k in range(windows * 3):
            a = TAU * k / (windows * 3) + 0.35 * (k // 3)
            up = tall * (0.32 + 0.22 * (k % windows))
            d = A((math.cos(a), math.sin(a), 0))
            h.pieces(ball(d * 0.955 * r + A((0, 0, up)), (0.24 * r, 0.24 * r, 0.42 * r), "#6fd8f0", None, 6, 4), kind="glow")
    return h


def wall(long, tall, low=False):
    """A piece of the wall, x along it, with battlements."""
    h = Heap().set(boxy((long, 1.8, tall + 0.5), (0, 0, tall / 2 - 0.25), WALL, 0.05)).set(boxy((long, 2.3, 0.5), (0, 0, tall), PALE, 0.1))
    if not low:
        n = round(long / 1.9)
        for k in range(n):
            h.set(boxy((1.0, 1.7, 1.0), ((k - (n - 1) / 2) * long / n, 0, tall + 0.7), PALE, 0))
    return h


def castle(world, level):
    """A gate over the shortcut and the castle beside it."""
    import kart_ways as base
    lane = world.track.cut
    on = base.Along(world, lane)
    h, low = Heap(), Heap()
    for a, b in ((GATE - 5.0, GATE), (GATE, GATE + 5.0)):
        for heap, fine in ((h, 16), (low, 6)):
            for i in range(fine):  # the arch
                base.arch(on, heap, a, b, 6.6, 7.6, math.pi * i / fine, math.pi * (i + 1) / fine, (PALE, ROSE)[i % 2] if heap is h else WALL, -0.2, 1.1)
            for i in range(fine):  # what stands on it
                x0, x1 = (-8.6 + 17.2 * q / fine for q in (i, i + 1))
                up = [7.3 * 1.1 * math.sqrt(max(0.0, 1 - (x / 7.4) ** 2)) - 0.2 if abs(x) < 7.4 else -0.6 for x in (x0, x1)]
                base.box(heap, [on.p(s, x, y) for s in (a, b) for x, y in ((x0, up[0]), (x1, up[1]), (x1, 11.0), (x0, 11.0))], WALL)
        base.beam(on, h, a - 0.3, b + 0.3, -9.0, 9.0, 10.7, 11.4, PALE)
    for s, way in ((GATE - 5.0, -1), (GATE + 5.0, 1)):
        for i in range(8):
            base.beam(on, h, s - 0.5, s + 0.5, -8.4 + 2.2 * i, -7.2 + 2.2 * i, 11.4, 12.6, PALE)
        x, y, z = lane.at(s + way * 0.4, 0, 8.4)
        h.set(deep.scallop(2.5, "#ff9ab0", 7, 0.24, "#ffe6e0"), (x, y, z), lane.yaw(s) + (0 if way > 0 else math.pi))
        a, b, c = on.p(s + way * 1.1, 0, 9.4)
        h.pieces(ball((a, b, c), (0.55,) * 3, "#fffbe8", None, 6, 4), kind="glow")
    world.set(h, (0, 0, 0), s=lane.on(GATE), hush=True, low=low)
    out = []
    big, small = (tower(3.0, 15.0), tower(3.0, 15.0, True)), (tower(2.3, 11.5), tower(2.3, 11.5, True))
    for s in (GATE - 5.0, GATE + 5.0):
        for side in (-1, 1):
            x, y, z = lane.at(s, side * 11.2)
            if world.track.gap(x, z) < 3.4:
                continue
            world.set(big[0], (x, level(x, z), z), 0.3, s=lane.on(s), hush=True, low=big[1])
            out.append((x, z, 5))

    def at(u, s):
        x, _, z = lane.at(s, u)
        return x, level(x, z), z
    turn = lane.yaw(GATE)
    middle = at(-33, GATE)
    out += [(at(u, GATE)[0], at(u, GATE)[2], 17) for u in (-24, -33, -42)]
    for s, u, along, long in ((GATE - 14, -33, 0, 24), (GATE + 14, -33, 0, 24), (GATE, -47, 1, 26), (GATE, -19, 1, 26)):  # four walls with towers at their corners
        world.set(wall(long, 6.0), at(u, s), turn + along * math.pi / 2, s=lane.on(s), low=wall(long, 6.0, True))
    for s in (GATE - 14, GATE + 14):
        for u in (-47, -19):
            world.set(small[0], at(u, s), 0.4, s=lane.on(s), low=small[1])
            world.set(column(0.95, 9.0), at(u + (3.6 if u > -30 else -3.6), s + (3.6 if s > GATE else -3.6)), low=column(0.95, 9.0, low=True))
    keep = Heap()
    for tight, heap in ((False, keep),):
        heap.set(lathe([(9.2, -0.5), (8.8, 8), (8.6, 10.6), (9.6, 11.2), (9.6, 12.2), (0, 12.2)], [mix(WALL, SHADE, 0.4), WALL, mix(WALL, PALE, 0.5), PALE, PALE, PALE], 28))
        heap.set(lathe([(6.6, 12.0), (6.4, 15.5), (7.2, 16.0), (0, 16.0)], [WALL, mix(WALL, PALE, 0.5), PALE, PALE], 22))
        heap.set(deep.spire(7.4, 14.5, ROSE, 7, 24), (0, 15.8, 0))
        heap.pieces(ball((0, 0, 31.0), (1.4,) * 3, "#fffaf0", None, 9, 6), kind="glow")
        for k in range(10):
            a = TAU * k / 10
            d = A((math.cos(a), math.sin(a), 0))
            heap.pieces(ball(d * 8.7 + A((0, 0, 7.4)), (0.95, 0.95, 1.7), "#6fd8f0", None, 6, 4), kind="glow")
            heap.pieces(ball(d * 6.45 + A((0, 0, 14.2)), (0.6, 0.6, 1.0), "#ffe9a0", None, 6, 4), kind="glow")
            heap.set(boxy((1.3, 0.8, 1.3), (0, 0, 0.6), PALE, 0), (9.0 * math.cos(a + 0.3), 12.2, -9.0 * math.sin(a + 0.3)), a + 0.3 + math.pi / 2)
    far = lathe([(9.2, -0.5), (8.8, 10.6), (9.6, 12.2), (6.6, 12.2), (6.6, 15.8), (7.4, 16), (5.0, 21.5), (3.0, 26), (0, 30.5)], [WALL, WALL, PALE, WALL, WALL, ROSE, PALE, ROSE, PALE], 10)
    world.set(keep, middle, turn, s=lane.on(GATE), low=far)
    for a, r, tall in ((0.9, 2.3, 17), (3.0, 2.0, 15), (5.1, 2.5, 19)):
        x, z = middle[0] + 10.2 * math.cos(a), middle[2] + 10.2 * math.sin(a)
        world.set(tower(r, tall), (x, middle[1], z), a, s=lane.on(GATE), low=tower(r, tall, True))
    return out


def snail_tower(low=False):
    """The tower like a sea snail: a way winds round it."""
    n, h = (10 if low else 26), Heap()
    rings, p, c = 4, [(8.6, -0.6)], [mix(WALL, SHADE, 0.5)]
    for k in range(rings):
        r, z = 8.4 - 1.55 * k, 5.6 * k
        p += [(r, z), (r * 0.93, z + 4.6), (r * 0.93, z + 5.6)]
        c += [mix(WALL, ROSE, 0.35 * (k % 2)), mix(WALL, PALE, 0.4), mix(ROSE, PALE, 0.4)]
    h.set(lathe(p + [(0, 22.6)], c + [lin(PALE)], n))
    h.set(deep.spire(4.6, 13.0, ROSE, 4 if low else 6, n - 6), (0, 22.0, 0))
    h.pieces(ball((0, 0, 35.8), (1.1,) * 3, "#fffaf0", None, 8, 5), kind="glow")
    m = 24 if low else 52  # the way
    v, f, col = [], [], []
    for i in range(m + 1):
        t = i / m
        a, z, r = TAU * 3.4 * t, 0.2 + 21.5 * t, 8.4 - 5.9 * t
        for q, up in ((r - 0.4, -0.7), (r + 3.0 - 1.3 * t, -0.35), (r + 3.1 - 1.3 * t, 0.35), (r + 2.5 - 1.2 * t, 0.30), (r - 0.4, 0.05)):
            v.append((q * math.cos(a), q * math.sin(a), z + up))
        col += [mix(WALL, SHADE, 0.5), mix(WALL, SHADE, 0.2), lin(PALE), lin(ROSE), mix(ROSE, WALL, 0.5)]
    for i in range(m):
        f += [(i * 5 + j, (i + 1) * 5 + j, (i + 1) * 5 + j + 1, i * 5 + j + 1) for j in range(4)]
    h.faces(v, f, A(col), "paint_both", shade=0.3)
    if not low:
        for k in range(14):
            a, z = k * 1.35, 2.8 + 1.35 * k
            r = 8.4 - 1.55 * (z / 5.6)
            h.pieces(ball((r * 0.96 * math.cos(a), r * 0.96 * math.sin(a), z), (0.6, 0.6, 1.0), "#6fd8f0" if k % 3 else "#ffe9a0", None, 6, 4), kind="glow")
    return h


def dome(r, low=False):
    """A ruined house with a round roof and a dark door."""
    stone = "#d8cdb4"
    h = lathe([(1.05 * r, -0.4), (1.0 * r, 0.55 * r), (1.1 * r, 0.6 * r), (0.95 * r, 0.75 * r), (0.62 * r, 1.12 * r), (0.2 * r, 1.28 * r), (0, 1.3 * r)], lambda a, k: mix(stone, SHADE, 0.3 * (round(a * 8 / TAU) % 2) + 0.08 * k), 8 if low else 18)
    h.pieces(ball((0, -0.96 * r, 0.12 * r), (0.30 * r, 0.12 * r, 0.42 * r), "#4a5670", None, 10, 6))
    if not low:
        for s in (-1, 1):
            h.set(column(0.11 * r, 0.62 * r), (s * 0.45 * r, 0, 1.02 * r))
    return h


def ruins(world, level):
    """The old houses inside of the upper loop, with the great snail shell."""
    out, rnd = [], random.Random(7)

    def put(heap, low, x, z, turn, r, size=1.0):
        world.set(heap, (x, level(x, z) - 0.3, z), turn, size, low=low)
        out.append((x, z, r))
    put(deep.nautilus(9.0), deep.nautilus(9.0, low=True), 6, -112, math.pi * 0.2, 12)
    put(dome(8.0), dome(8.0, True), 44, -114, 0.0, 11)
    put(tower(4.2, 15, tone="#a8d0bc"), tower(4.2, 15, True, tone="#a8d0bc"), 66, -124, 0.0, 7)
    put(tower(3.2, 11, tone="#e0d4ba"), tower(3.2, 11, True, tone="#e0d4ba"), 30, -130, 0.4, 6)
    put(tower(2.6, 17, tone="#dcc8c0"), tower(2.6, 17, True, tone="#dcc8c0"), 80, -104, 0.4, 6)
    put(dome(5.0), dome(5.0, True), 68, -98, 0.5, 8)
    for k, (x, z, tall) in enumerate(((22, -96, 8), (28, -94, 5), (34, -92.5, 9), (40, -92, 6.5), (54, -92, 3.6), (94, -120, 7), (92, -112, 4.5), (-60, -120, 8), (-72, -118, 5), (-84, -112, 9))):
        broken = k % 3 != 0
        if world.track.gap(x, z) > 3:
            put(column(1.05, tall, broken), column(1.05, tall, broken, True), x, z, rnd.uniform(-0.2, 0.2), 2.4)
    for x, z, a in ((48, -98, 0.6), (-66, -104, 1.2), (18, -128, 0.2)):  # fallen ones
        world.set(column(0.95, 7.0, True), (x, level(x, z) + 0.7, z), a, tilt=math.pi / 2 - 0.08, low=False)
        out.append((x, z, 4.5))
    return out


def avenue(world, level):
    """Columns with lamps of pearl along the road up."""
    track, out = world.track, []
    near, low = column(0.9, 7.6), column(0.9, 7.6, low=True)
    near.pieces(ball((0, 0, 8.9), (0.85,) * 3, "#fff6dc", None, 8, 5), kind="glow")
    for s in list(range(324, 420, 16)) + list(range(1064, 1140, 19)) + [1190, 1208, 1226, 1244]:
        for side in (-1, 1):
            x, z = track.beside(s, side, 3.4)
            if track.gap(x, z) < 2.2:
                continue
            world.set(near, (x, level(x, z) - 0.2, z), track.yaw(s), s=s, low=low)
            out.append((x, z, 2.0))
    return out


def main():
    reset()
    track = kit.Track("atlantis")
    world = valley.valley(track, pieces=11, floors=3)
    ground = sweet.island(track, 0.7, True)
    level = valley.ground_level(track, ground)
    seats = []

    def dry(x, z, r=0.0):
        return True
    clear = castle(world, level) + ruins(world, level) + avenue(world, level)
    x, z = track.beside(150, 1, 17.5)
    world.set(snail_tower(), (x, level(x, z) - 0.2, z), 0.6, low=snail_tower(True))
    clear.append((x, z, 13))
    for s in (478, 500, 522, 544, 566):
        deep.hoop(world, s)
    clear += [deep.stand(world, s, side, seats) for s, side in STANDS]
    clear += deep.coral_arch(world, 862, deep.VIOLET, 6) + deep.coral_arch(world, 1160, deep.PINK, 7)
    for k, (s, side, away, size) in enumerate(((620, 1, 12, 4.2), (840, 1, 12, 4.0), (1060, 1, 11, 3.6), (1180, 1, 11, 4.4), (340, 1, 12, 3.8), (1270, -1, 11, 3.6), (70, 1, 11, 3.4))):
        x, z = track.beside(s, side, away)
        shell, low = ((deep.scallop(1, "#ffb0c0", 8, 0.24, "#fff0ea"), deep.scallop(1, "#ffb0c0", 4)), (deep.clam(1, "#c49ae8"), deep.clam(1, "#c49ae8", True)), (deep.conch(1), deep.conch(1, low=True)))[k % 3]
        world.set(shell, (x, level(x, z) - 0.25, z), track.yaw(s, side) + side * 0.4, size, low=low)
        clear.append((x, z, size * 1.2))
    node("DriveWhale0", deep.whale(3.0))
    whale = [[-60, 14, 90], [0, 13, 80], [40, 19, 64], [10, 22, 40], [-40, 24, 40], [-90, 22, 20], [-112, 18, 50], [-96, 15, 84]]
    paths = {"Whale": {"points": whale, "speed": 5.0, "gap": 100.0}}
    paths.update(deep.shoals(world, [[[-40, 8, 40], [0, 9, 50], [30, 12, 44], [0, 13, 70], [-40, 10, 80], [-80, 8, 60]], [[150, 14, 90], [120, 16, 20], [60, 19, -20], [130, 24, -60], [130, 24, -130], [60, 26, -170], [-30, 24, -160], [-120, 20, -140], [-140, 16, -60], [-60, 22, -20], [60, 20, 30], [130, 14, 110]]]))
    late = [(track.at(s, u)[0], track.at(s)[1] + 9.5 + 1.5 * (k % 3), track.at(s, u)[2], 1.9 + 0.5 * (k % 2)) for k, (s, u) in enumerate(((50, 7), (120, -8), (320, 8), (440, -7), (610, 6), (820, -8), (1000, 7), (1110, 8), (1230, -6)))]
    deep.jellies_late("LateJellies", late)
    clear += [deep.corals_late(world, "LateCorals%d" % k, s, side, 9.0, level) for k, (s, side) in enumerate(((225, 1), (805, 1), (1255, 1)))]

    def cut(s, u, h):
        i, j = math.floor(s / 1.7), math.floor(u / 1.7 + 0.5 * (math.floor(s / 1.7) % 2))
        c = mix("#fff0ea", "#f2c8cc", 0.75 * ((i * 7 + j * 3) % 5 / 4))
        return mix(c, "#fffaf4", 0.6 * float(smooth(0.80, 0.96, abs(u / h))))
    light = [(30, 80), (60, -110), (-60, -40), (140, 40), (-120, 60), (40, 20), (-40, -160), (120, -140), (-150, -60), (0, 110), (-70, 30), (20, -30)]
    deep.finish(world, ground, level, deep.ground(), seats, clear, dry, (-185, 185, -215, 185),
                lambda x, z, gap: 4.4 if 10 < gap < 40 else min(16.0, max(4.4, 2.2 + 0.4 * gap)), paths, "atlantis", cut, stone=("#e8d0cc", "#fff4ea"), much=0.64, step=4.5, light=light, seed=60)


if __name__ == "__main__":
    main()
