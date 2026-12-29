"""The rooms of the merry castle -> assets/models/kart/world_hall.glb and .json (docs/references/kart_tracks_castle.jpg, in the middle): round the reading room, up into the great hall with
the banquet, past the kitchen; the shortcut is the red carpet with its torches. The castle has no roof. Shared: kart_ghosts.py. Usage: tools/blender/build.sh kart_hall.py"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kart_ghosts as spooky  # noqa: E402
import kart_road as kit  # noqa: E402
import kart_sweets as sweet  # noqa: E402
import kart_valley as valley  # noqa: E402
from kart_movers import boxy  # noqa: E402
from kart_soft import A, Heap, ball, lathe, lin, mix, node, rope, smooth  # noqa: E402
from shapes import reset  # noqa: E402

STANDS = [(10, 1), (24, 1), (1123, 1), (1109, 1), (16, -1)]
HALL = (300, 812)              # the upper floor


def rug(world, level, x, z, wide, deep, colour, rim, turn=0.0, up=0.10):
    c, s = math.cos(turn), math.sin(turn)
    y = max(level(x + a * wide / 2 * c, z + b * deep / 2) for a in (-1, 0, 1) for b in (-1, 0, 1)) + up
    for q, tone, more in ((1.0, rim, 0.0), (0.86, colour, 0.04)):
        world.floor([(x + a * q * wide / 2 * c + b * q * deep / 2 * s, y + more, z - a * q * wide / 2 * s + b * q * deep / 2 * c) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], [tone] * 4)
    return y


def room(world, level, x, z, wide, deep, turn, tall=9.0, open_=(), windows=2, light=spooky.WARM):
    """Walls round a place; the sides 0 front, 1 right, 2 back, 3 left; open_ ones are missing."""
    out, c, s = [], math.cos(turn), math.sin(turn)
    at = lambda a, b: (x + a * c + b * s, z - a * s + b * c)
    y = level(x, z) - 0.3
    for k, (a, b, long, way) in enumerate(((0, deep / 2, wide, 0), (wide / 2, 0, deep, math.pi / 2), (0, -deep / 2, wide, 0), (-wide / 2, 0, deep, math.pi / 2))):
        if k in open_:
            continue
        px, pz = at(a, b)
        world.set(spooky.wall(long, tall, windows=windows, light=light, foot=7), (px, y, pz), turn + way, low=spooky.wall(long, tall, True, foot=7))
        n = max(2, round(long / 5))
        for q in range(n + 1):
            t = (q / n - 0.5) * long
            out.append((*at(a + (t if way == 0 else 0), b + (t if way else 0)), 2.0))
    return out


def library(world, level):
    """Inside of the lower loop: shelves, a big carpet, giant books that lie about, one that is open."""
    out, x0, z0 = [], -14, 74
    out += room(world, level, x0, z0, 78, 50, 0.0, 10.0, (0, 1), 4)
    y = rug(world, level, x0 + 4, z0 + 2, 58, 34, "#b0445a", "#f2c86a")
    near, low = [spooky.shelf(6.4, 8.4, k) for k in range(4)], [spooky.shelf(6.4, 8.4, k, True) for k in range(4)]
    for k in range(10):
        world.set(near[k % 4], (x0 - 32 + 7.2 * k, y - 0.5, z0 - 22.6), 0, low=low[k % 4])
    for k in range(5):
        world.set(near[(k + 1) % 4], (x0 - 36.6, y - 0.5, z0 - 15 + 7.4 * k), math.pi / 2, low=low[(k + 1) % 4])
    rnd = random.Random(4)
    for k, (x, z, size, pile) in enumerate(((-36, 72, 3.0, 3), (-20, 60, 2.6, 1), (-26, 88, 2.4, 2), (4, 64, 3.2, 1), (16, 86, 2.8, 3), (30, 68, 2.4, 2), (-6, 92, 2.4, 1), (24, 96, 2.0, 1))):
        for q in range(pile):
            world.set(spooky.book(1, seed=k + 3 * q), (x, y + 0.5 * size * q, z), k * 0.9 + 0.5 * q, size)
        out.append((x, z, size * 1.2))
    world.set(spooky.book(4.6, "#5a4fd0", True), (-4, y + 0.3, 76), 0.3)
    out += [(-4, 76, 7), (x0, z0, 24)]
    for x, z in ((-42, 94), (36, 56)):
        world.set(spooky.candelabra(3.2), (x, y, z), low=spooky.candelabra(3.2, True))
    for k in range(3):  # books that fly in circles over it
        node("DriveBook%d" % k, spooky.book(2.0, open_=True, seed=2 * k + 1))
    return out


def armour(low=False):
    """A knight made of tin on its stone."""
    tin, dark = "#8a96bc", "#55608c"
    n = 6 if low else 12
    h = Heap().set(boxy((2.6, 2.6, 1.0), (0, 0, 0.5), spooky.STONE, 0)).set(lathe([(0.7, 1.0), (0.9, 1.7), (1.0, 2.7), (1.15, 3.3), (0.45, 3.8), (0, 3.85)], [dark, tin, "#dfe6f6", tin, dark, dark], n))
    h.set(lathe([(0.6, 3.7), (0.78, 4.2), (0.7, 4.8), (0.3, 5.15), (0, 5.2)], [dark, tin, "#e8eefc", tin, tin], n))
    if low:
        return h
    h.pieces(rope([(0, 0, 5.1), (0, 0.4, 5.9), (0, 1.0, 5.6)], [0.16, 0.3, 0.1], spooky.RED, 5, 6)).set(boxy((1.1, 0.3, 0.34), (0, -0.62, 4.42), "#262a48", 0)).set(boxy((0.9, 0.7, 0.5), (0, -0.62, 4.0), "#a8b4d8", 0.1))
    for s in (-1, 1):
        h.pieces(ball((s * 1.05, 0, 3.2), (0.42,) * 3, "#dfe6f6", None, 8, 5), rope([(s * 1.1, 0, 3.0), (s * 1.3, -0.2, 2.3), (s * 0.95, -0.75, 1.9)], [0.24, 0.22, 0.24], tin, 5, 6, (0, 1, 0)))
        h.pieces(ball((s * 0.25, -0.80, 4.42), (0.13, 0.05, 0.13), "#ffe07a", None, 5, 3), kind="glow")
    h.pieces(rope([(1.0, -0.9, 0.9), (1.0, -0.9, 6.0)], [0.09, 0.09], spooky.DARK, 2, 5, (0, 1, 0))).set(lathe([(0.3, 6.0), (0, 7.0)], ["#dfe6f6", "#ffffff"], 4), (1.0, 0, 0.9))
    return h


def hall(world, level):
    """The great hall: the table in the middle, fire places, chests, tin knights, candles as tall as trees."""
    out = []
    y = rug(world, level, 0, -128, 96, 44, "#a8465e", "#f2c86a")
    world.set(spooky.table(long=38), (0, y - 0.1, -128), 0.0, 1.45, low=spooky.table(True, 38))
    out.append((0, -128, 30))
    for x in (-40, 40):
        out.append((x, -128, 9))
        world.set(spooky.candelabra(4.6), (x, y, -128), low=spooky.candelabra(4.6, True))
    for k, (x, z) in enumerate(((-56, -152), (-22, -156), (18, -156), (56, -150), (-58, -104), (60, -106))):
        if world.track.gap(x, z) > 5:
            world.set(armour(), (x, level(x, z) - 0.2, z), 0.0 if z < -130 else math.pi, 1.7, low=armour(True))
            out.append((x, z, 4))
    for x, z, turn in ((-30, -90, 0.3), (32, -88, -0.4)):
        world.set(chest(), (x, level(x, z) - 0.1, z), turn, 1.0, low=chest(True))
        out.append((x, z, 5))
    return out


def chest(low=False):
    import kart_deep as deep
    return deep.chest(3.2, low)


def fireplace(low=False):
    h = Heap().set(spooky.wall(11, 9.0, low, crown=False)).set(boxy((8.4, 1.6, 6.4), (0, -1.2, 3.0), "#8a7c9c", 0)).set(boxy((9.2, 2.2, 0.8), (0, -1.3, 6.4), spooky.PALE, 0))
    h.faces([(-2.8, -2.05, 0.3), (2.8, -2.05, 0.3), (2.8, -2.05, 3.6), (1.6, -2.05, 4.8), (-1.6, -2.05, 4.8), (-2.8, -2.05, 3.6)], [(0, 1, 2, 3, 4, 5)], ["#ff9a3a", "#ff9a3a", "#c8482e", "#8a2f3a", "#8a2f3a", "#c8482e"], "glow_both")
    if not low:
        for k, (x, r) in enumerate(((-1.3, 0.8), (0, 1.05), (1.3, 0.75))):
            h.set(spooky.flame((x, -2.3, 0.4), r, ("#ffb03a", "#ffd24a", "#ff8a3a")[k]))
        h.pieces(rope([(-2.4, -2.5, 0.4), (2.4, -2.5, 0.6)], [0.4, 0.4], spooky.DARK, 2, 7, (0, 1, 0)))
    return h


def kitchen(world, level):
    """On the right side of the waist: the pot with its green soup, shelves, jars."""
    out = []
    x, z = world.track.beside(262, 1, 22)
    turn = world.track.yaw(262, 1)
    y = level(x, z)
    c, s = math.cos(turn), math.sin(turn)
    at = lambda a, b: (x + a * c + b * s, z - a * s + b * c)
    out += room(world, level, x, z, 30, 24, turn, 10, (0, 1, 3), 3, "#ffd890")
    world.set(spooky.cauldron(4.4), (x, y - 0.1, z), low=spooky.cauldron(4.4, True))
    node("SwaySmoke", spooky.smoke(2.2), (x, y + 11.0, z))
    for a in (-10, 10):
        px, pz = at(a, -9.5)
        world.set(jars(), (px, y - 0.1, pz), turn, low=jars(True))
    for a, b, k in ((-10.5, 4, 0), (10.5, 5, 1), (8, 8.5, 2)):
        px, pz = at(a, b)
        world.set(spooky.jack(1.9, k), (px, y - 0.2, pz), turn, low=spooky.pumpkin(1.9, True))
    return out + [(x, z, 14)]


def jars(low=False):
    h = Heap().set(boxy((8, 2.2, 3.0), (0, 0, 1.5), spooky.WOOD, 0)).set(boxy((8.6, 2.6, 0.4), (0, 0, 3.1), "#c08a58", 0)).set(boxy((8, 1.4, 0.35), (0, 0.4, 6.0), spooky.WOOD, 0))
    if low:
        return h
    for k in range(6):
        x = -3.3 + 1.32 * k
        tone = ("#7af08a", "#ff9ad0", "#ffd05a", "#8ad0ff", "#c49aff", "#ff9a5a")[k]
        for z in (3.3, 6.2):
            h.set(lathe([(0.42, z), (0.5, z + 0.7), (0.34, z + 1.0), (0.4, z + 1.2), (0, z + 1.25)], [mix(tone, "#40306a", 0.3), tone, tone, "#c08a58", "#e0b080"], 7), (x + (0.3 if z > 5 else 0), 0, 0))
    return h


def fountain(world, level):
    """On the left of the waist: a small court with coloured windows and a fountain of candles."""
    s_ = 852
    x, z = world.track.beside(s_, 1, 20)
    turn = world.track.yaw(s_, 1)
    out = room(world, level, x, z, 28, 22, turn, 10, (0, 1, 3), 3, "#ffb0e0")
    y = level(x, z)
    h = lathe([(4.6, 0), (4.8, 1.2), (4.1, 1.3), (4.0, 0.9), (1.0, 0.9), (0.8, 3.0), (2.6, 3.8), (2.4, 4.0), (0.6, 3.9), (0.5, 5.6), (1.4, 6.1), (0, 6.0)], [spooky.SHADE, spooky.PALE, spooky.PALE, "#7ae8e0", "#7ae8e0", spooky.STONE, spooky.PALE, "#7ae8e0", "#b0fff0", spooky.STONE, spooky.PALE, "#b0fff0"], 18)
    low = lathe([(4.6, 0), (4.8, 1.2), (1.0, 1.2), (0.8, 3.0), (2.6, 3.8), (0.5, 4.0), (1.4, 6.1), (0, 6.0)], [spooky.SHADE, spooky.PALE, "#7ae8e0", spooky.STONE, spooky.PALE, spooky.STONE, spooky.PALE, "#b0fff0"], 8)
    world.set(h, (x, y - 0.1, z), low=low)
    c, s = math.cos(turn), math.sin(turn)
    for a in (-10, 10):
        px, pz = x + a * c - 7 * s, z - a * s - 7 * c
        world.set(spooky.candelabra(2.8), (px, y - 0.1, pz), turn, low=spooky.candelabra(2.8, True))
    return out + [(x, z, 13)]


def torches(world):
    """Along the red carpet."""
    c = world.track.cut
    post = lathe([(0.9, -0.6), (0.7, 0.4), (0.5, 0.7), (0.45, 3.4), (0.85, 3.8), (0.8, 4.1), (0, 4.1)], [spooky.SHADE, spooky.STONE, spooky.PALE, spooky.STONE, spooky.PALE, spooky.GOLD, spooky.GOLD], 8)
    small = lathe([(0.8, -0.6), (0.6, 4.1), (0, 4.2)], [spooky.STONE, spooky.PALE, spooky.GOLD], 4)
    n = round((c.join_ - c.split_ - 16) / 11)
    for k in range(n + 1):
        s = c.split_ + 8 + (c.join_ - c.split_ - 16) * k / n
        for side in (-1, 1):
            x, y, z = c.at(s, side * (c.half(s) + 1.9))
            if world.track.gap(x, z) > 0.9:
                world.set(Heap().set(post).set(spooky.flame((0, 0, 4.0), 0.55)), (x, y, z), s=c.on(s), low=small)


def main():
    reset()
    track = kit.Track("hall")
    world = valley.valley(track, pieces=10, floors=3)
    ground = sweet.island(track, 0.15, True)
    level = valley.ground_level(track, ground)
    seats = []

    def dry(x, z, r=0.0):
        return True
    clear = library(world, level) + hall(world, level) + kitchen(world, level) + fountain(world, level)
    torches(world)
    clear += [spooky.stand(world, s, side, seats) for s, side in STANDS]
    clear += spooky.gate(world, 296, level=level) + spooky.gate(world, 818, level=level)
    clear += spooky.enclose(world, level, 316, 806, 9.0, 13.0, 11.0, towers=(0, 6, 12, 18, 25, 31, 37), holes=(9, 15, 19, 22, 28), free=8.0)
    clear += spooky.enclose(world, level, 372, 740, 7.0, 13.0, 3.4, side=-1, windows=0, free=6.5, holes=(2, 5, 6, 9, 12, 15, 16, 19, 22, 25))  # low walls inside
    for k, s in enumerate((520, 618)):  # the fire places
        x, z = track.beside(s, 1, 9.0)
        world.set(fireplace(), (x, level(x, z) - 0.5, z), track.yaw(s, 1), low=fireplace(True))
        clear.append((x, z, 6))
    spots = [(70, 1, 5), (150, 1, 5), (215, 1, 5), (330, -1, 5), (540, 1, 5.5), (600, -1, 5), (815, -1, 5), (930, 1, 5), (985, 1, 5), (1080, -1, 5)]
    for k in range(0, len(spots), 5):
        spooky.ghosts(world, "Ghosts%d" % k, [spooky.beside(world, level, s, side, out, 1.0, 1.6) for s, side, out in spots[k:k + 5]])
    spooky.ghosts(world, "Guests", [(-22, 9.4, -114, math.pi, 1.9), (6, 9.8, -143, 0.0, 2.1), (24, 9.2, -113, math.pi, 1.7)])
    paths = spooky.flight("Fly", [[40, 20, -90], [-10, 22, -100], [-60, 20, -120], [-60, 18, -40], [0, 16, 10], [50, 16, 60], [60, 17, 0]], 3, 1.6)
    paths["Book"] = {"points": [[-50, 13, 60], [-10, 15, 52], [34, 13, 66], [30, 14, 96], [-20, 15, 100], [-52, 13, 88]], "speed": 5.0, "gap": 60.0}
    spooky.ghosts_late("LateGhosts", spooky.over(world, ((60, 7), (140, -8), (240, 8), (360, -7), (520, 8), (610, -7), (790, 8), (920, -7), (1040, 7))))
    for k, (s, side) in enumerate(((190, 1), (560, -1), (960, 1))):
        x, z = track.beside(s, side, 9)
        spooky.chimneys(world, "LateCandles%d" % k, [(x + 4.4 * dx, level(x, z) - 0.3, z + 3 * dz) for dx, dz in ((0, 0), (1, 0.6), (-1, 0.5))])
        clear.append((x, z, 6.5))

    def carpet(s, u, h):
        k = abs(u) / h
        c = mix("#c8344a", "#a8243e", 0.5 + 0.5 * math.sin(s * 1.9))  # its steps
        return mix(c, "#f2c04a", float(smooth(0.72, 0.76, k) * (1 - smooth(0.86, 0.90, k))))

    def boards(x, z, gap, c):  # the floor of the upper hall and of the rooms
        inside = (z < -34) or (-52 < x < 24 and 48 < z < 100)
        if not inside:
            return c
        k, j = math.floor(x / 7.0), math.floor((z + 8 * (math.floor(x / 7.0) % 2)) / 16)
        return mix("#a8744e", "#855638", ((k * 7 + j * 5) % 6) / 5)
    spooky.finish(world, ground, level, spooky.meadow("#5fa878", "#3f8478", (spooky.STONE, spooky.SHADE), boards), seats, clear, dry, (-185, 190, -240, 185),
                  lambda x, z, gap: 4.0 if 18 < gap < 40 else min(12.0, max(4.0, 2.4 + 0.42 * gap)), paths, carpet, spooky.ramparts, 0.55, pumpkins=0.8, seed=40, arrows="#f2b63c", step=4.0)


if __name__ == "__main__":
    main()
