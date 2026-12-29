"""The garden of pumpkins in the land of the merry castle -> assets/models/kart/world_pumpkins.glb and .json (docs/references/kart_tracks_castle.jpg, on the left): round the old tree
that laughs, past round hills, through a giant pumpkin or a maze; the shortcut is a wooden bridge over the pond. Shared: kart_ghosts.py. Usage: tools/blender/build.sh kart_pumpkins.py"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kart_deep as deep  # noqa: E402
import kart_ghosts as spooky  # noqa: E402
import kart_road as kit  # noqa: E402
import kart_valley as valley  # noqa: E402
from kart_soft import Heap, lathe, lump, mix, smooth  # noqa: E402
from shapes import reset  # noqa: E402

POND = [[(48, 26, 13), (74, 46, 17), (100, 52, 20)]]
BRIDGE = (62, 112)             # metres of the shortcut
STANDS = [(10, 1), (24, 1), (1012, 1), (998, 1), (16, -1)]


def middle(world, level):
    """The laughing tree, the little maze and the round hills inside of the lap."""
    out = []

    def put(near, low, x, z, turn, r, size=1.0, sink=0.3):
        world.set(near, (x, level(x, z) - sink, z), turn, size, low=low)
        out.append((x, z, r))
    put(spooky.friend_tree(38), spooky.friend_tree(38, True), 22, -8, 0.55, 14)
    for k, (x, z, r) in enumerate(((68, -96, 14), (72, -58, 11), (50, -72, 12), (56, -124, 11), (56, -40, 9))):
        colour, dark = (("#7fb85c", "#4a8a5a"), ("#94c463", "#5a9458"), ("#6fae62", "#43845c"))[k % 3]
        put(lump((r, r, r * 0.72), colour, dark, k + 1, 22, 8, 0.03, low=-0.2), lump((r, r, r * 0.72), colour, dark, k + 1, 9, 4, 0.03, low=-0.2), x, z, 0, r + 1)
        put(spooky.jack(2.0, k), spooky.pumpkin(2.0, True), x - r * 0.9, z + r * 0.75, -0.4, 2.5)
    cell = 8.0
    plan = ("########.", "#......#.", "#.####.#.", "#.#..#...", "#.##.####", "#........", "####.####")
    x0, z0 = -72, -122
    hedge = lambda long, low: Heap().set(spooky.boxy((long, 2.6, 4.4), (0, 0, 1.9), "#4f9254", 0 if low else 0.35)).set(spooky.boxy((long - 0.4, 2.2, 0.4), (0, 0, 4.1), "#86c268", 0))
    for j, row in enumerate(plan):
        for i, q in enumerate(row):
            if q != "#":
                continue
            x, z = x0 + i * cell, z0 + j * cell
            if world.track.gap(x, z) < 5:
                continue
            right, down = row[i + 1:i + 2] == "#", j + 1 < len(plan) and plan[j + 1][i] == "#"
            if right:
                world.set(hedge(cell + 2.4, False), (x + cell / 2, level(x + cell / 2, z), z), low=hedge(cell + 2.4, True))
            if down:
                world.set(hedge(cell + 2.4, False), (x, level(x, z + cell / 2), z + cell / 2), math.pi / 2, low=hedge(cell + 2.4, True))
            if (i * 3 + j) % 4 == 0:
                world.set(spooky.jack(1.5, i), (x, level(x, z) + 4.2, z), i * 0.8, low=spooky.pumpkin(1.5, True))
            out.append((x, z, 6))
    for k, (x, z) in enumerate(((-54, -104), (-40, -90), (-24, -84), (-62, -86))):
        put(spooky.jack(2.4, k), spooky.pumpkin(2.4, True), x, z, 0.4 * k, 3)
    return out


def giants(world, level):
    """The big pumpkins with their tendrils, mostly outside of the bends."""
    track, out = world.track, []
    for k, (s, side, away, r) in enumerate(((66, 1, 11, 5.2), (128, 1, 12, 6.4), (178, 1, 10, 4.6), (322, 1, 11, 5.4), (356, 1, 14, 6.6), (600, 1, 12, 6.2), (820, 1, 12, 5.6), (862, 1, 13, 6.8), (930, 1, 11, 5.2), (262, 1, 12, 4.8), (960, -1, 10, 4.4), (560, -1, 11, 5.0))):
        x, z = track.beside(s, side, away)
        if track.gap(x, z) < r + 1.5:
            continue
        y, turn = level(x, z), track.yaw(s, side) + side * 0.5
        near = spooky.jack(r, k)
        curl = [(0.2 * r, 0.3 * r, 1.5 * r), (0.9 * r, 0.1 * r, 1.65 * r), (1.5 * r, 0.1 * r, 1.1 * r), (1.9 * r, 0, 0.4 * r), (2.4 * r, 0.2 * r, 0.7 * r), (2.6 * r, 0.1 * r, 0.3 * r)]
        near.set(spooky.vine(curl, 0.045 * r, k))
        near.set(spooky.jack(0.42 * r, k + 1), (-1.35 * r, 0, 0.55 * r), 0.3).set(spooky.pumpkin(0.3 * r), (1.3 * r, 0, 0.8 * r))
        world.set(near, (x, y - 0.3, z), turn, low=spooky.pumpkin(r, True))
        out.append((x, z, r * 1.5))
    return out


def main():
    reset()
    track = kit.Track("pumpkins")
    track.cut.lift(BRIDGE[0] + 2, BRIDGE[1] - 2)
    world = valley.valley(track, pieces=9, floors=3)
    pool = deep.basin(POND)
    ground = deep.sunk(track, pool, 1.1)
    level = valley.ground_level(track, ground)
    seats = []

    def dry(x, z, r=0.0):
        return pool(x, z) > r + 1.0
    spooky.deck(world, track.cut, *BRIDGE)
    clear = middle(world, level) + giants(world, level)
    clear += [spooky.stand(world, s, side, seats) for s, side in STANDS]
    clear += spooky.gate(world, 340, level=level, towers=False)
    spooky.water(world, POND[0])
    jacks = [(spooky.jack(1, k), spooky.pumpkin(1, True)) for k in range(3)]
    spooky.fill(world, clear, level, jacks, 34, (1.6, 3.4), 5, dry)
    spooky.fill(world, clear, level, [(spooky.bush(1, k, colour=c), spooky.bush(1, k, True, c)) for k, c in enumerate(("#6fae5a", "#549468", "#86b858"))], 36, (1.8, 4.0), 6, dry)
    spots = [(70, 1, 5), (150, -1, 4.5), (240, -1, 5), (330, -1, 5), (480, -1, 5), (560, 1, 5), (720, -1, 5), (800, 1, 4.5), (880, -1, 5), (985, -1, 5)]
    for k in range(0, len(spots), 5):
        spooky.ghosts(world, "Ghosts%d" % k, [spooky.beside(world, level, s, side, out, 0.9, 1.5) for s, side, out in spots[k:k + 5]])
    spooky.ghosts(world, "Pond", [(62, spooky.SEA + 4.2, 40, 0.9, 1.7), (24, level(24, 10) + 1, 12, 0.3, 1.7)])
    path = [[60, 13, 60], [20, 15, 40], [-50, 14, 50], [-70, 16, 0], [-50, 18, -60], [10, 16, -60], [60, 20, -80], [80, 16, 0]]
    paths = spooky.flight("Fly", path, 3, 1.5)
    spooky.ghosts_late("LateGhosts", spooky.over(world, ((70, 7), (140, -8), (230, 8), (372, -7), (590, 7), (700, 8), (830, -8), (950, 7))))
    for k, (s, side) in enumerate(((190, -1), (584, -1), (905, -1))):
        x, z = track.beside(s, side, 9)
        spooky.chimneys(world, "LateCandles%d" % k, [(x + 4.4 * dx, level(x, z) - 0.3, z + 3 * dz) for dx, dz in ((0, 0), (1, 0.6), (-1, 0.5))])
        clear.append((x, z, 6.5))

    def wood(s, u, h):
        return mix(mix("#c0905c", "#a87848", 0.5 + 0.5 * math.sin(s * 1.9)), "#8ab068", 0.4 * float(smooth(0.80, 1.0, abs(u / h))) * (1 if not BRIDGE[0] < s < BRIDGE[1] else 0))
    spooky.finish(world, ground, level, spooky.meadow(), seats, clear, dry, (-175, 180, -205, 175),
                  lambda x, z, gap: 3.8 if abs(pool(x, z)) < 5 or 22 < gap < 40 else min(16.0, max(3.8, 2.4 + 0.42 * gap)), paths, wood, spooky.fence, 1.0, skip=())


if __name__ == "__main__":
    main()
