"""The moon of the kart racing -> assets/models/kart/world_moon.glb and .json (docs/references/kart_tracks_space.jpg, on the left): a dark road with glowing edges between
the craters, a base with a dome of glass, dishes, a mast, rockets, crystals and little moon cars. The shortcut jumps over a crater on a red and white ramp and lands
on a bridge of light. Roads: kart_road.py, things: kart_orbit.py. Usage: tools/blender/build.sh kart_moon.py"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kart_orbit as orbit  # noqa: E402
import kart_planets as planets  # noqa: E402
import kart_road as kit  # noqa: E402
import kart_space as space  # noqa: E402
import kart_valley as valley  # noqa: E402
from kart_orbit import CYAN, ORANGE, P, SILVER, STEEL, WHITE  # noqa: E402
from kart_soft import A, TAU, Heap, ball, lathe, lin, lump, mix, node, ringed, smooth  # noqa: E402
from shapes import reset  # noqa: E402

ASPHALT, LIGHT, CREAM = "#464d68", "#ffd84a", "#fff3b0"
NIGHT, DEEP, BLUE, TEAL = "#070c24", "#101c48", "#24489a", "#2a7fae"
LEAP = (88.5, 119.0)            # metres of the shortcut over the crater
# x, z, radius, depth, height of the rim
CRATERS = [[0, 0, 18.0, 11.0, 1.2], [18, 28, 27.0, 9.0, 6.0], [-46, 28, 14.0, 3.6, 1.8], [62, -14, 13.0, 3.4, 1.6], [70, 48, 9.0, 2.4, 1.2], [-42, 64, 7.5, 2.0, 1.0], [-2, -14, 9.0, 2.4, 1.2], [-62, -16, 10.0, 2.6, 1.3],
           [48, -44, 8.0, 2.0, 1.0], [-90, -30, 9.0, 2.4, 1.1], [30, -125, 22.0, 5.0, 3.0], [-60, -105, 20.0, 5.0, 2.6], [160, 20, 20.0, 5.0, 2.8], [-165, 10, 22.0, 5.0, 3.0], [-128, 92, 18.0, 4.0, 2.4],
           [30, 138, 24.0, 5.0, 3.0], [-60, 130, 15.0, 4.0, 2.0], [150, -40, 11.0, 3.0, 1.6], [112, 118, 14.0, 4.0, 2.0], [-160, -110, 26.0, 6.0, 4.0], [170, -120, 26.0, 6.0, 4.0]]


class Ground:
    def __init__(self, track):
        self.track = track
        x, _, z = track.cut.at((LEAP[0] + LEAP[1]) / 2)
        wx, wz = track.cut.way((LEAP[0] + LEAP[1]) / 2)
        CRATERS[0][:2] = [x - wz * 4.5, z + wx * 4.5]  # it lies a little to the right of the bridge
        self.craters = [tuple(q) for q in CRATERS]

    def crater(self, x, z):
        """How deep or high a crater makes this place, and how dark (-1 in its middle .. 1 on its rim)."""
        up = tone = 0.0
        for cx, cz, r, deep, rim in self.craters:
            d = math.hypot(x - cx, z - cz) / r
            if d > 1.9:
                continue
            if d < 1:
                up += -deep + (deep + rim) * float(smooth(0.45, 1.0, d))
                tone += (-1.15 if r == self.craters[0][2] else -1) + 2 * float(smooth(0.78, 1.0, d))
            else:
                k = 1 - float(smooth(1.0, 1.9, d))
                up += rim * k
                tone += k ** 2
        return up, tone

    def __call__(self, x, z, gap, level):
        soft = float(smooth(0.6, 6.0, gap))
        waves = 0.45 * math.sin(x * 0.11 + 1) * math.cos(z * 0.09) + 0.30 * math.sin(x * 0.05 - z * 0.07) + 0.5
        return level + (self.crater(x, z)[0] + waves) * soft - 26 * float(smooth(45, 230, gap)) + 0.10 * soft


def colours(ground):
    def f(x, z, gap, y, normal):
        tone = ground.crater(x, z)[1] * float(smooth(0.5, 5, gap))
        noise = 0.5 + 0.5 * math.sin(x * 0.23 + 2 * math.sin(z * 0.17)) * math.cos(z * 0.21 + 1)
        c = mix("#8da3c6", "#adc0de", noise)
        c = mix(c, "#3c5088", 0.92 * max(0, -tone))
        c = mix(c, "#e6f0fc", 0.8 * max(0, tone))
        c = mix(c, "#6d84ae", 0.5 * float(smooth(60, 200, gap)))
        return c * (0.72 + 0.28 * float(smooth(0.45, 1.0, normal[1]))) * (0.80 + 0.20 * float(smooth(0, 3.0, gap)))
    return f


def asphalt(lane, light=LIGHT):
    return lambda s, u, h: orbit.halo(lane, s, u, h, mix(ASPHALT, "#58607e", 0.5 + 0.5 * math.sin(s * 0.13 + u * 0.7)), light, 0.34)


def cut_paint(track):
    """Asphalt with an orange glow; over the crater a bridge of light."""
    plain = asphalt(track.cut, "#ff9a3c")
    c = track.cut

    def f(s, u, h):
        k = float(smooth(LEAP[0] - 1, LEAP[0] + 1, s) * (1 - smooth(LEAP[1] - 1, LEAP[1] + 2, s)))
        warm = float(smooth(c.split_ - 14, c.split_ + 2, s) * (1 - smooth(c.join_ - 2, c.join_ + 12, s)))
        glow = mix("#1f8fd0", "#8ff4ff", 0.25 + 0.55 * abs(u / h) ** 2 + 0.2 * math.sin(s * 1.05))
        return mix(mix(plain(s, u, h), "#a8485c", 0.55 * warm), glow, k)
    return f


def leap(world, ground):
    """The bridge of light over the crater: a thin plate on slim legs, glowing rails, a warning frame at the ramp."""
    c = world.track.cut
    a, b = LEAP
    n = 14
    for side in (-1, 1):
        h = Heap()
        for i in range(n):
            s0, s1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            h.set(orbit.bar(P(c, s0, side * (c.half(s0) + 0.35), 0.95), P(c, s1, side * (c.half(s1) + 0.35), 0.95), 0.13, "#8ff4ff", 5, "glow"))
            h.set(orbit.bar(P(c, s0, side * (c.half(s0) + 0.35), 0.1), P(c, s1, side * (c.half(s1) + 0.35), 0.1), 0.17, WHITE, 5))
            if i % 2 == 0:
                h.set(orbit.bar(P(c, s0, side * (c.half(s0) + 0.35), -0.3), P(c, s0, side * (c.half(s0) + 0.35), 1.05), 0.14, WHITE, 5))
        world.set(h, (0, 0, 0), s=c.on((a + b) / 2), hush=True)
    v, f = [], []
    for i in range(n + 1):
        s = a + (b - a) * i / n
        v += [P(c, s, -c.half(s) - 0.4, -0.12), P(c, s, -c.half(s) * 0.6, -0.7), P(c, s, c.half(s) * 0.6, -0.7), P(c, s, c.half(s) + 0.4, -0.12)]
        if i:
            f += [(4 * i - 4 + j, 4 * i - 3 + j, 4 * i + 1 + j, 4 * i + j) for j in range(3)]
    h = Heap().faces(v, f, [SILVER, "#59c8f0", SILVER] * n, "paint_both", flat=True)
    for s in (a + 6, (a + b) / 2, b - 6):
        x, y, z = c.at(s)
        foot = ground.track.level(x, z) + ground.crater(x, z)[0]
        for side in (-1, 1):
            top = P(c, s, side * 2.4, -0.6)
            h.set(orbit.bar((top[0], top[1], foot - 0.5), top, 0.32, WHITE, 7))
            h.set(lathe([(1.0, -0.4), (0.9, 0.25), (0.4, 0.5)], [STEEL, ORANGE, ORANGE], 8), (top[0], foot, -top[1]))
    # crystals on the floor of the crater
    for k, (dx, dz, tall) in enumerate(((-6.5, -3.5, 4.2), (5.5, 5.5, 3.6), (-2.5, 8.0, 2.8), (3.5, -8.0, 3.2))):
        x, z = ground.craters[0][0] + dx, ground.craters[0][1] + dz
        h.set(valley.crystal(("#38d8f4", "#b88cff")[k % 2], k, 5, tall), (x, ground.track.level(x, z) + ground.crater(x, z)[0] - 0.2, z), k)
    world.set(h, (0, 0, 0), s=c.on((a + b) / 2), hush=True)
    # two posts with arrows up at the ramp
    r = c.ramps[0]
    for side in (-1, 1):
        h = orbit.bar((0, 0, -0.5), (0, 0, 5.2), 0.2, WHITE)
        for k in range(3):
            z = 2.0 + 1.25 * k
            h.faces([(-0.8, -0.3, z - 0.55), (0, -0.3, z + 0.25), (0.8, -0.3, z - 0.55), (0.8, -0.3, z), (0, -0.3, z + 0.8), (-0.8, -0.3, z)], [(0, 1, 4, 5), (1, 2, 3, 4)], [("#ff5a48", "#ff9a3c", "#ffe45c")[k]] * 6, "glow_both")
        x, y, z = c.at(r - 7, side * (c.half(r) + 1.9))
        world.set(h, (x, y, z), c.yaw(r) + math.pi, s=c.on(r), hush=True)


def barrier(world):
    """Rounded blocks: six metres red and white, then blue, then orange."""
    colors = ("#ef4b43", "#3f82ea", "#ff9a33")

    def pick(k, side):
        return colors[(k // 4 + (1 if side > 0 else 0)) % 3] if k % 2 else "#f7f8ff"
    kit._spans = orbit.spans
    kit.block_barrier(world, pick, long=2.5, high=0.88, thick=0.66, gap=0.05, bevel=0.09, skip_cut=[LEAP])


def base(world, level):
    """All the houses and machines; returns the clear places."""
    track = world.track
    clear = []

    def put(heap, x, z, turn=0.0, size=1.0, r=1.0, s=None, low=None, up=0.0):
        world.set(heap, (x, level(x, z) + up, z), turn, size, s=s, low=low)
        clear.append((x, z, r))
    face = lambda x, z: math.atan2(track.at(track.near(x, z)[0])[0] - x, track.at(track.near(x, z)[0])[2] - z)  # noqa: E731
    # the great dome with its rooms
    big = orbit.dome()
    put(big, 118, -86, face(118, -86) + 0.4, 11.0, 14, low=orbit.dome_far())
    put(Heap().set(orbit.module(12, 2.6), (0, 2.0, 0)), 99, -101, 0.35, 1.0, 8)
    put(orbit.dome(), 84, -109, 0.3, 5.5, 7, low=orbit.dome_far())
    put(orbit.mast(15), 134, -66, 0.0, 1.0, 3)
    for x, z, r in ((60, 113, 6.5), (-122, 40, 6.0), (-24, 58, 6.0), (72, -38, 5.0), (-160, -52, 6.5)):
        put(orbit.dome(), x, z, face(x, z), r, r + 2, low=orbit.dome_far())
    # rockets
    for x, z, tall, turn in ((141, 80, 24.0, 0.6), (-150, -84, 19.0, 0.8), (-68, 52, 14.0, 2.4)):
        size = tall * 0.44
        world.set(orbit.pad(1.0), (x, level(x, z) + size * 0.22, z), 0.0, size)
        world.set(orbit.rocket(), (x, level(x, z) + size * 0.22, z), face(x, z), tall, low=orbit.rocket_far())
        for k in range(3):  # lights round it
            a = TAU * k / 3 + turn
            world.set(orbit.lamp(CYAN, 2.4), (x + math.sin(a) * size * 1.15, level(x, z), z + math.cos(a) * size * 1.15))
        clear.append((x, z, size * 1.4))
    # ears for the sky
    for x, z, size, turn in ((0, -100, 3.6, 0.5), (-152, -22, 3.4, 1.2), (92, 112, 3.0, 2.4), (126, 6, 3.0, -0.9), (-20, 4, 2.6, 0.4)):
        put(orbit.dish(), x, z, turn, size, size * 1.6, low=orbit.dish_far())
    for x, z, tall in ((-58, 2, 15), (150, 46, 13), (-108, -100, 14), (26, -52, 11)):
        put(orbit.mast(tall, True, "#ffb03c" if tall != 13 else CYAN), x, z, 0.3, 1.0, 3)
    # moon cars that stand about
    for s, side, out, turn in ((66, -1, 6, 0.8), (214, 1, 6, -0.6), (384, -1, 7, 1.0), (520, 1, 7, 2.2), (606, -1, 6, 0.4), (735, 1, 7, -0.5)):
        x, z = track.beside(s, side, out)
        color = ("#ff9238", "#59c8f0", "#ff7ac0")[s % 3]
        put(orbit.rover(color), x, z, track.yaw(s) + turn, 1.35, 3.4, low=orbit.rover_far(color))
    for s, side, out in ((205, -1, 7), (560, 1, 7), (330, -1, 6), (655, 1, 7)):  # sun wings
        x, z = track.beside(s, side, out)
        h = Heap()
        for way in (-1, 1):
            h.set(orbit.solar(2, 2.2, 2.4, way), (0, 2.6, 0))
        h.set(orbit.bar((0, 0, -0.4), (0, 0, 2.7), 0.2, STEEL)).set(lathe([(0.9, -0.3), (0.8, 0.3), (0.3, 0.45)], [STEEL, WHITE, SILVER], 9))
        put(h, x, z, track.yaw(s, side), 1.15, 4.6)
    return clear


def crystals(world, level, clear):
    """Bunches of cyan crystals close to the road."""
    track = world.track
    kinds = [valley.crystal("#2fd0ee", k, 6, 4.2) for k in range(3)] + [valley.crystal("#a98cff", 7, 5, 3.4)]
    for k, (s, side, out, size) in enumerate(((86, 1, 4.4, 1.6), (112, -1, 4.0, 1.2), (140, -1, 4.6, 1.7), (164, 1, 4.6, 1.2), (236, 1, 4.2, 1.5), (268, -1, 4.6, 1.3), (345, -1, 5.0, 1.6), (398, -1, 4.6, 1.4), (418, -1, 5.4, 1.9), (478, 1, 5.0, 1.3), (500, 1, 4.6, 1.8),
                                              (545, -1, 4.6, 1.2), (584, 1, 4.6, 1.5), (630, 1, 4.4, 1.8), (664, -1, 4.8, 1.3), (684, 1, 4.6, 1.6), (712, -1, 5.0, 1.8))):
        x, z = track.beside(s, side, out)
        if any(math.hypot(x - q[0], z - q[1]) < q[2] + 1.5 for q in clear):
            continue
        world.set(kinds[k % 4], (x, level(x, z) - 0.2, z), k * 1.3, size, s=s)
        clear.append((x, z, 2.2 * size))
    c = track.cut
    for k, (m, side, size) in enumerate(((52, 1, 1.5), (66, -1, 1.2), (80, 1, 1.3), (126, 1, 1.6))):
        x, z = c.beside(m, side, 4.2)
        world.set(kinds[k % 4], (x, level(x, z) - 0.2, z), k, size, s=c.on(m))
        clear.append((x, z, 2.2 * size))


def dressing(world, level, clear):
    """Lamps, flags, stones and small round holes."""
    track, rnd = world.track, random.Random(4)
    lanes = [(track, s, (-1, 1)[i % 2]) for i, s in enumerate(range(12, track.n - 8, 24))] + [(track.cut, m, 1) for m in (44, 72)]
    lamps = (orbit.lamp(), orbit.lamp(CYAN))
    for i, (lane, s, side) in enumerate(lanes):
        x, z = lane.beside(s, side, 1.7)
        if track.gap(x, z) > 1.3 and not any(math.hypot(x - q[0], z - q[1]) < q[2] for q in clear):
            world.set(lamps[i // 2 % 2], (x, level(x, z), z), 0.0, 1.15, s=lane.on(s), low=orbit.bar((0, 0, 0), (0, 0, 3.8), 0.14, STEEL, 4))
    cloth = [orbit.flag(4.6, *q) for q in (("#38c6ea", "#ffb03c"), ("#ff7ac0", "#ffffff"), ("#ffd23f", "#2f7fe0"))]
    for i, (s, side) in enumerate(((6, 1), (6, -1), (100, 1), (128, 1), (152, 1), (186, -1), (250, 1), (262, 1), (322, -1), (372, -1), (404, -1), (510, 1), (530, 1), (596, 1), (640, -1), (674, 1), (700, -1), (764, 1))):
        x, z = track.beside(s, side, 2.6)
        if not any(math.hypot(x - q[0], z - q[1]) < q[2] for q in clear):
            world.set(cloth[i % 3], (x, level(x, z), z), track.yaw(s) + (math.pi if side > 0 else 0), 1.25, s=s, low=False)
            clear.append((x, z, 1.5))
    cone = lathe([(0.55, 0.0), (0.55, 0.08), (0.36, 0.10), (0.25, 0.45), (0.17, 0.75), (0.07, 1.05)], [ORANGE, ORANGE, "#ff8a30", WHITE, "#ff8a30", "#ffb060"], 9)
    for s, side in ((88, 1), (90, 1), (92, 1), (276, 1), (278, 1), (280, 1), (488, 1), (490, 1), (616, -1), (618, -1)):
        x, z = track.beside(s, side, 1.8)
        world.set(cone, (x, level(x, z) - 0.05, z), 0.0, 1.1, s=s, low=False)
    stones = [lump((1, 0.9, 0.75), "#b4c6e2", "#6a80a8", 30 + k, 7, 4, 0.16) for k in range(4)]
    plain = [lump((1, 0.9, 0.75), "#a8bad8", "#6a80a8", 30 + k, 5, 2, 0.12) for k in range(4)]
    for near, far, count, size in ((2.4, 9, 46, (0.6, 1.5)), (9, 40, 44, (1.4, 3.6))):
        for x, z, r in kit.places(world, count, near, far, size, int(near * 10), clear=clear, apart=1.5):
            k = rnd.randrange(4)
            world.set(stones[k], (x, level(x, z) - 0.15 * r, z), rnd.uniform(0, TAU), r, low=plain[k])
    # flat little craters: a light ring and a dark middle on the ground
    hole = Heap()
    n = 10
    rows = ((1.45, 0.02, "#a4b7d6"), (1.05, 0.20, "#dbe8f8"), (0.80, 0.10, "#7288b2"), (0.0, 0.05, "#5f769f"))
    v = [(r * math.cos(TAU * i / n), r * math.sin(TAU * i / n), z) for r, z, _ in rows[:3] for i in range(n)] + [(0, 0, 0.05)]
    hole.faces(v, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(2) for i in range(n)] + [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)], [lin(rows[j][2]) for j in range(3) for _ in range(n)] + [lin(rows[3][2])], normals=[(0, 0, 1)] * len(v))
    for x, z, r in kit.places(world, 60, 3.4, 25, (0.7, 2.2), 77, clear=clear + [(q[0], q[1], q[2] * 1.2) for q in CRATERS], apart=1.6):
        world.set(hole, (x, level(x, z) + 0.05, z), rnd.uniform(0, TAU), (r, r, 1.0), low=False)


def sky(a, up):
    """Nearly black above, a blue glow over the hills, one cloud of stars."""
    x, y, z = math.sin(a) * math.cos(up), math.sin(up), math.cos(a) * math.cos(up)
    n = 0.5 + 0.5 * math.sin(x * 2.2 + 1.5 * math.sin(y * 3 + 2) + z * 2.4)
    q = 0.5 + 0.5 * math.sin(x * 6 + z * 5 + 3 * math.sin(y * 4 + x * 2))
    band = math.exp(-((y - 0.42 - 0.30 * math.sin(a + 2.2)) / 0.20) ** 2)
    c = mix(NIGHT, DEEP, 0.6 * n + 0.3 * band)
    c = mix(c, BLUE, 0.75 * math.exp(-max(0, up) / 0.16))
    c = mix(c, TEAL, 0.38 * math.exp(-max(0, up) / 0.06))
    return mix(c, "#4a4ab8", 0.5 * band * float(smooth(0.35, 1.0, n * (0.5 + 0.5 * q))))


def heaven(world):
    pl = planets
    space.heaven(world, 430.0, sky, 21, 0.03, (520, 70))
    home = pl.planet(pl.islands("#3f9af2", "#74dc86", 4), 40, 26)
    ring = lambda *c: pl.planet(pl.bands(list(c)), 24, 14)  # noqa: E731
    pink = ring("#f08fd0", "#ffc4ea", "#e07ac8", "#ffd8f2", "#f08fd0").set(ringed(1.35, 1.95, ["#ffe6a8", "#ffc86b", "#fff0c8"], 40, "glow"))
    gold = ring("#f0a04a", "#ffd07a", "#ffe6a8", "#f5b45a", "#ffd890")
    for one, at, size, tilt, roll in ((home, (300, 84, 20), 46, 0.3, 0.35), (pink, (-120, 120, -300), 26, 0.4, 0.3), (gold, (-300, 96, 60), 20, 0.2, 0.2), (home, (0, -400, 0), 0.1, 0, 0)):
        if size > 1:
            world.distance(pl.lit(Heap().set(one, at, 0.0, size, tilt=tilt, roll=roll)))
    soft = lambda top, foot: (lambda a, v: mix(foot, top, v))  # noqa: E731
    world.far += [kit.ridge(330, lambda a: 26 + 13 * math.sin(a * 5 + 1) + 9 * math.sin(a * 13), soft("#5f78b0", "#3f5a94"), 1, count_=80, low=-60),
                  kit.ridge(255, lambda a: 7 + 9 * math.sin(a * 7 + 2) + 6 * math.sin(a * 17 + 1), soft("#8ba2cc", "#7088b4"), 2, count_=90, low=-60)]


def main():
    reset()
    track = kit.Track("moon")
    track.cut.lift(*LEAP)
    world = valley.valley(track, pieces=9, floors=4)
    ground = Ground(track)
    level = valley.ground_level(track, ground)
    c = track.cut
    kit.road(world, asphalt(track), marks=[], columns=8, step=3.0, shoulder="#6f82a8", checks=("#ffffff", "#262c44"),
             sides=("#f4503f", "#ffffff", "#f4503f"), lip="#ffffff", arrows=LIGHT, cut_colour=cut_paint(track), cut_marks=[])
    orbit.neon(world, track, ("edge", 0.36), 0.26, "#ffe05a")
    orbit.neon(world, track, 0.0, 0.34, CYAN, 4.4, 4.6)
    orbit.neon(world, c, ("edge", 0.30), 0.22, "#ffa63c", step=2.5)
    orbit.striped_ramps(world)
    leap(world, ground)
    barrier(world)
    valley.chevrons(world, CREAM, "#ff6a3c", c.split_ - 9, 3, 5.5)
    valley.chevrons(world, CREAM, "#ff6a3c", c.split_ + 14, 5, 5.5)
    sx, sz, m = orbit.fork(world, ("#ff5a48", "#ffe45c"), ("#ff5a48", "#ffffff", "#ffb03c"), None, level, size=1.15)
    orbit.light_gate(world, c, m + 6, "#ffb347", radius=6.9)
    seats = []
    clear = [orbit.stand(world, s, side, seats, base=level, floating=False, out=4.0, colors=("#59d8ff", "#ffd84a", "#ff8a5a")) for s, side in ((26, 1), (44, -1), (752, 1), (738, -1))]
    clear += base(world, level) + [(sx, sz, 5)] + [(q[0], q[1], q[2] * (0.95 if q[2] > 8 else 1.2)) for q in CRATERS[:1]]
    for s, color in ((146, CYAN), (232, "#ffe07a"), (374, CYAN), (516, "#ffe07a"), (690, CYAN)):
        orbit.light_gate(world, track, s, color)
        for side in (-1, 1):
            clear.append((*track.beside(s, side, 2.2), 2.5))
    crystals(world, level, clear)
    dressing(world, level, clear)
    edges = [kit.ring([(q[0] + q[2] * k * math.cos(TAU * i / 14), q[1] + q[2] * k * math.sin(TAU * i / 14)) for i in range(14)], q[2] * 0.45) for q in CRATERS[:3] for k in ((0.78, 1.0) if q is CRATERS[0] else (1.0,))]

    def spacing(x, z, gap):
        near = min(math.hypot(x - q[0], z - q[1]) / q[2] for q in CRATERS)
        return min(24.0, max(3.8, 2.6 + 0.45 * gap), 5.5 if near < 1.25 and gap < 60 else 24.0)
    kit.land(world, ground, colours(ground), (-285, 280, -275, 265), lines=edges, spacing=spacing, step=3.5)
    heaven(world)
    # a moon car drives round the big crater, another one along the base
    paths = {}
    cx, cz, r = 18, 28, 37.0
    ring = [(cx + r * math.cos(TAU * i / 18), cz + (r - 1.5) * math.sin(TAU * i / 18)) for i in range(18)]
    node("DriveRover0", Heap().set(orbit.rover(), (0, 0, 0), 0.0, 1.7), (cx + r, 2, cz))
    node("DriveRover1", Heap().set(orbit.rover("#59c8f0"), (0, 0, 0), 0.0, 1.5), (cx + r, 2, cz))
    paths["Rover"] = {"points": [[round(x, 1), round(level(x, z) + 0.05, 2), round(z, 1)] for x, z in ring], "speed": 7.0, "gap": 95.0}
    node("DriveSaucer0", Heap().set(planets.saucer(), size=4.4), (0, 40, 0))
    paths["Saucer"] = {"points": [[110, 30, 110], [150, 34, 20], [120, 36, -90], [30, 32, -70], [-60, 30, -120], [-140, 34, -60], [-130, 32, 60], [-40, 30, 40]], "speed": 17.0}
    orbit.late_ring("LateStars", track, 70, 12.5)
    orbit.late_ring("LateStars2", track, 640, 12.5)
    orbit.late_comets("LateComets", (40, 56, -190), 8, 5, 3.6, 0.9)
    orbit.late_fireworks("LateFireworks", (195, 46, 100))
    world.save({"seats": seats, "fans": 0.14, "fan_size": 1.3, "sky": {"top": NIGHT, "horizon": BLUE, "ground": "#6d84ae"}, "sun": {"color": "#fff8ea", "energy": 0.72, "yaw": -0.8, "pitch": -0.72},
                "ambient": {"color": "#c9d6ff", "energy": 0.66}, "dust": "#cfdcf0", "paths": paths})


if __name__ == "__main__":
    main()
