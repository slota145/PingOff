"""The coral reef in the land under the sea -> assets/models/kart/world_reef.glb and .json (docs/references/kart_tracks_sea.jpg, on the left): round a deep lagoon with clams on its
shore, through the kelp, below arches of coral and a manta ray; the shortcut runs between giant clams and shells. Shared: kart_deep.py. Usage: tools/blender/build.sh kart_reef.py"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kart_deep as deep  # noqa: E402
import kart_road as kit  # noqa: E402
import kart_sweets as sweet  # noqa: E402
import kart_valley as valley  # noqa: E402
from kart_soft import Heap, mix, node, smooth  # noqa: E402
from shapes import reset  # noqa: E402

LAGOON = [[(-22, -84, 30), (-8, -24, 50), (-14, 38, 34)]]
STANDS = [(8, 1), (22, 1), (922, 1), (908, 1), (14, -1)]


def clams(world, level):
    """The row of clams along the lagoon, and those beside the shortcut."""
    out, near, far = [], {}, {}
    for k, tone in enumerate(("#b48ae0", "#8fa4ee", "#e08ac4")):
        near[k], far[k] = deep.clam(1, tone), deep.clam(1, tone, True)

    def put(lane, s, side, away, size, k):
        x, _, z = lane.at(s, side * (lane.half(s) + away))
        if world.track.gap(x, z) < size * 1.1:
            return
        world.set(near[k % 3], (x, level(x, z) - 0.15, z), lane.yaw(s, side) + side * 0.25, size, low=far[k % 3])
        out.append((x, z, size * 1.3))
    for k in range(9):
        put(world.track, 648 + 17 * k, -1, 6.2, 3.7, 0 if k % 4 else 2)
    c = world.track.cut
    for k in range(5):
        s = c.split_ + 12 + (c.join_ - c.split_ - 24) * k / 4
        put(c, s, -1, 5.2, 3.3, k)
        put(c, s + 5, 1, 4.6, 2.9, k + 1)
    return out


def heart(world, level):
    """The garden in the lower loop: a big shell, a snail, sponges, corals and anemones on a hill of stones."""
    out = []
    x0, z0 = 40, 78
    for heap, low, dx, dz, up, turn, size in (
            (deep.rock(1, 1), deep.rock(1, 1, True), 0, -3, 0, 0.0, (11, 7, 5)),
            (deep.scallop(1, "#ff9a8c", 9, 0.24, "#ffe0d4"), deep.scallop(1, "#ff9a8c", 4), 0, 5, 0.6, 0.0, 6.8),
            (deep.conch(1), deep.conch(1, low=True), 10, 7, 0.2, 0.5, 4.4),
            (deep.brain(1, deep.YELLOW), deep.brain(1, deep.YELLOW, low=True), -7, 1, 3.0, 0.0, 3.6),
            (deep.sponges(1, deep.ORANGE), deep.sponges(1, deep.ORANGE, low=True), -9, 8, 0, 0.0, 3.6),
            (deep.anemone(1, "#ff8a7a"), deep.anemone(1, "#ff8a7a", True), -4, 10, 0, 0.0, 2.6),
            (deep.branches(1, deep.CORAL, 2), deep.branches(1, deep.CORAL, 2, True), 1, -5, 3.0, 0.0, 6.0),
            (deep.branches(1, deep.VIOLET, 5), deep.branches(1, deep.VIOLET, 5, True), 10, -3, 1.0, 0.0, 5.0),
            (deep.branches(1, deep.PINK, 4), deep.branches(1, deep.PINK, 4, True), -11, -4, 1.0, 0.0, 4.6)):
        x, z = x0 + dx, z0 + dz
        world.set(heap, (x, level(x, z) - 0.2 + up, z), turn, size, low=low)
    return out + [(x0, z0, 14)]


def main():
    reset()
    track = kit.Track("reef")
    world = valley.valley(track, pieces=9, floors=3)
    pool = deep.basin(LAGOON)
    ground = deep.sunk(track, pool)
    level = valley.ground_level(track, ground)
    seats = []

    def dry(x, z, r=0.0):
        return pool(x, z) > r + 1.0
    clear = clams(world, level) + heart(world, level)
    clear += deep.coral_arch(world, 228, deep.PINK, 1) + deep.coral_arch(world, 700, deep.ORANGE, 2) + deep.coral_arch(world, 852, deep.VIOLET, 3)
    clear += [deep.stand(world, s, side, seats) for s, side in STANDS]
    tall = [(deep.kelp(q, k), deep.kelp(q, k, True)) for k, q in enumerate((9, 12, 14, 10, 16))]  # the forest on the right and at the top
    for a, b, count in ((270, 420, 60), (420, 520, 26), (590, 640, 12)):
        for k, (x, z, r) in enumerate(kit.places(world, count, 3.6, 22, (1.0, 1.35), a, (-1, 1) if a != 590 else (1,), a, b, clear=clear, apart=1.5)):
            if dry(x, z, 1):
                world.set(tall[k % 5][0], (x, level(x, z) - 0.2, z), k, r, low=tall[k % 5][1])
    for k, (s, side, out, size) in enumerate(((60, 1, 12, 3.6), (210, 1, 9, 3.4), (480, 1, 12, 4.4), (760, 1, 11, 4.2), (826, 1, 10, 3.6), (250, -1, 8, 3.6))):  # big single shells
        x, z = track.beside(s, side, out)
        shell, low = ((deep.nautilus(1), deep.nautilus(1, low=True)), (deep.conch(1), deep.conch(1, low=True)), (deep.scallop(1, "#ffb0a0", 8, 0.24, "#ffe8dc"), deep.scallop(1, "#ffb0a0", 4)))[k % 3]
        world.set(shell, (x, level(x, z) - 0.25, z), track.yaw(s, side) + side * 0.4, size, low=low)
        clear.append((x, z, size * 1.2))
    node("DriveManta0", deep.ray(4.6))
    node("DriveManta1", deep.ray(3.2))
    manta = [[74, 13, -10], [96, 15, 20], [60, 14, 52], [0, 13, 40], [-60, 14, 20], [-104, 16, -10], [-60, 14, -50], [0, 13, -40]]
    paths = {"Manta": {"points": manta, "speed": 6.0, "gap": 0.5 * sum(math.dist(a, b) for a, b in zip(manta, manta[1:] + manta[:1]))}}
    paths.update(deep.shoals(world, [[[-40, 0, -80], [10, 1, -84], [36, 0, -30], [24, 1, 20], [-10, 0, 52], [-44, 1, 20], [-48, 0, -30]], [[110, 9, 60], [120, 12, 0], [112, 9, -70], [96, 12, -120], [60, 9, -130], [70, 11, -60], [60, 9, 0], [90, 11, 50]]]))
    late = [(track.at(s, u)[0], track.at(s)[1] + 9.5 + 1.5 * (k % 3), track.at(s, u)[2], 1.9 + 0.5 * (k % 2)) for k, (s, u) in enumerate(((60, 7), (110, -8), (250, 8), (400, -7), (520, 6), (690, -8), (790, 7), (880, -6)))]
    deep.jellies_late("LateJellies", late)
    clear += [deep.corals_late(world, "LateCorals%d" % k, s, side, 9.0, level) for k, (s, side) in enumerate(((195, -1), (545, -1), (870, -1)))]

    def cut(s, u, h):
        c = mix("#fbe8d0", "#f4c8c0", 0.5 + 0.5 * math.sin(s * 0.5 + 1.5 * math.sin(u * 0.7)))
        return mix(c, "#fffaf2", 0.6 * float(smooth(0.74, 0.96, abs(u / h))))
    light = [(-30, -20), (30, -60), (-10, 60), (110, -40), (-110, 60), (60, 100), (-70, -150), (20, -170), (-130, -60), (130, 60), (0, 20), (70, -20)]
    deep.finish(world, ground, level, deep.ground(), seats, clear, dry, (-165, 160, -205, 175),
                lambda x, z, gap: 3.8 if abs(pool(x, z)) < 6 or 22 < gap < 40 else min(16.0, max(3.8, 2.4 + 0.42 * gap)), paths, "reef", cut, light=light)


if __name__ == "__main__":
    main()
