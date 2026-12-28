"""What waldek, tofina and the pug bring to the snowball battle: a dumbbell, a block of ice and its pieces, a tennis ball with a paw, a swirl of
water, a sneeze. Like battle_props.py: they look to -Y. tools/blender/build.sh "battle_buddies.py [names]"."""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
from arena import TAU, smooth  # noqa: E402
from furniture_kit import ball, dye, fish, look, made, mix, place, rope, sheet, stick, turned  # noqa: E402

IRON, IRON_DARK, IRON_LIGHT = "#4c5468", "#333a4b", "#8f9bb3"


def dumbbell():
    """1.1 m long, lies across the way and rolls round its own x; radius 0.36."""
    parts = [stick((-0.30, 0, 0), (0.30, 0, 0), 0.050, "#aab4c6", "shine", 10)]
    for x in (-0.06, 0.0, 0.06):  # the grip
        parts.append(stick((x - 0.012, 0, 0), (x + 0.012, 0, 0), 0.060, IRON_DARK, "shine", 10))
    for s in (-1, 1):
        for x, wide, r, color in ((0.200, 0.055, 0.225, IRON_LIGHT), (0.285, 0.095, 0.360, IRON), (0.395, 0.095, 0.300, IRON_DARK), (0.485, 0.070, 0.225, IRON)):
            plate = turned([(r * 0.90, -wide / 2), (r, -wide * 0.30), (r, wide * 0.30), (r * 0.90, wide / 2)], (0, 0, 0), color, "shine", 18)
            dye(plate, lambda p, n, c: mix(c, IRON_LIGHT, 0.75 * smooth(0.25, 0.9, abs(math.hypot(n.x, n.y))) * (1 - abs(n.z))))
            parts.append(place(plate, (s * x, 0, 0), (0, math.pi / 2, 0)))
        parts.append(stick((s * 0.50, 0, 0), (s * 0.560, 0, 0), 0.060, "#aab4c6", "shine", 10))
        for k in range(5):  # snow sticks to it, and one sees it turn
            a = k * TAU / 5 + 0.3 * s
            parts.append(ball((s * 0.285, 0.335 * math.cos(a), 0.335 * math.sin(a)), (0.052, 0.075, 0.045), "#f7fbff", around=7, rings=5, rot=(a + math.pi / 2, 0, 0)))
            parts.append(ball((s * 0.338, 0.250 * math.cos(a + 0.6), 0.250 * math.sin(a + 0.6)), (0.010, 0.032, 0.032), "#f0b53a", "shine", 7, 5))
    made("Dumbbell", parts)


def _ice(p, c, size):
    """Lighter at the edges, deeper blue in the middle of a side."""
    q = sorted(abs(v) / size for v in p)
    return mix(mix(c, "#eafaff", 0.9 * smooth(0.72, 0.98, q[1])), "#6cbde8", 0.55 * smooth(0.55, 0.0, q[1]))


def waldek_block():
    """A cube of ice 1.3 m wide with a fish asleep in it; the origin in its middle."""
    def point(u, v):
        a, b = u * TAU, (v - 0.5) * math.pi
        d = np.array((math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b)))
        q = np.abs(d) ** 7
        return tuple(d / q.sum() ** (1 / 7) * 0.62)
    parts = [dye(sheet("ice", point, 40, 22, look("#a4dcf6", "shine"), closed=True), lambda p, n, c: _ice(p, c, 0.62))]
    parts += fish((-0.02, -0.635, -0.02), 0.66, "#f2a04a", "#d97a30", "shine")
    for at, long, turn in (((-0.34, 0.36), 0.20, 0.7), ((-0.24, 0.44), 0.11, 0.7), ((0.36, -0.38), 0.15, 0.7)):
        for q, spin in ((lambda x, z: (x, -0.625, z), (0, turn, 0)), (lambda x, z: (0.625, x, z), (turn, 0, 0)), (lambda x, z: (-0.625, x, z), (turn, 0, 0))):
            parts.append(ball(q(*at), (0.022, 0.012, long) if spin[1] else (0.012, 0.022, long), "#ffffff", "glow", 6, 4, spin))
    for x, y in ((-0.26, 0.10), (0.18, -0.24), (0.28, 0.26), (-0.10, 0.34)):  # snow on top
        parts.append(ball((x, y, 0.615), (0.20, 0.17, 0.065), "#f7fbff", around=10, rings=5))
    made("Block", parts)


def waldek_shard():
    """A broken piece of the block, 0.3 m."""
    dice = random.Random(4)
    parts = []
    for at, r in (((0, 0, 0), 0.24), ((0.12, 0.02, 0.10), 0.12)):
        far = [dice.uniform(0.75, 1.15) for _ in range(64)]

        def point(u, v, r=r, at=at, far=far):
            a, b = u * TAU, (v - 0.5) * math.pi
            k = far[round(u * 6) % 6 + 7 * round(v * 4)] * r
            return at[0] + k * math.cos(b) * math.cos(a), at[1] + k * math.cos(b) * math.sin(a) * 0.8, at[2] + k * math.sin(b)
        piece = sheet("piece", point, 6, 4, look("#a4dcf6", "shine"), closed=True)
        for face in piece.data.polygons:
            face.use_smooth = False
        parts.append(dye(piece, lambda p, n, c: mix(mix(c, "#f2fcff", 0.85 * max(0.0, n.z)), "#5fb2e2", 0.7 * max(0.0, -n.z))))
    made("Shard", parts)


def tennis_ball():
    """Radius 0.2, the white seam goes round it, a paw on the front and on the back."""
    r = 0.200
    line = []
    for t in np.linspace(0, TAU, 33)[:-1]:
        z = 0.74 * math.sin(2 * t)
        q = math.sqrt(1 - z * z)
        line.append(tuple(np.array((q * math.cos(t), q * math.sin(t), z)) * r * 0.985))
    parts = [dye(ball((0, 0, 0), r, "#b4e035", around=20, rings=14), lambda p, n, c: mix(mix(c, "#d8f56a", 0.6 * max(0.0, n.z)), "#86b51e", 0.55 * max(0.0, -n.z))),
             rope(line, 0.013, "#fdfff2", around=5, steps=1, closed=True)]
    for s in (-1, 1):
        for x, z, size in ((0.0, -0.18, 0.30), (-0.38, 0.12, 0.13), (-0.14, 0.34, 0.145), (0.14, 0.34, 0.145), (0.38, 0.12, 0.13)):
            deep = math.sqrt(1 - x * x - z * z)
            parts.append(ball((x * r, s * deep * r, z * r), (size * r, 0.055 * r, size * r * (0.8 if z < 0 else 1.2)), "#4d6b10", around=9, rings=5, rot=(s * z * 1.1, 0, -s * x * 1.1)))
    made("Ball", parts)


def tofina_swirl():
    """Water flung off a wet spaniel: three arms winding outwards, radius 1, 0.5 m high, with drops at their ends. Turns round the vertical axis."""
    parts = []
    for k in range(3):
        start = k * TAU / 3
        spine = [(start + 2.3 * t, 0.42 + 0.56 * t, 0.16 + 0.30 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 15)]

        def point(u, v, spine=spine):
            a, r, z = spine[round(u * 14)]
            wide = 0.115 * math.sin(math.pi * min(1.0, 0.06 + u * 0.93)) ** 0.7
            f = v * TAU
            r += wide * 0.42 * math.cos(f)
            return r * math.cos(a), r * math.sin(a), z + wide * math.sin(f)
        parts.append(dye(sheet("arm", point, 14, 8, look("#7fd0f7", "shine"), both=True), lambda p, n, c: mix(mix(c, "#f3fcff", 0.85 * smooth(0.35, 0.9, n.z)), "#3f9be0", 0.6 * smooth(0.1, -0.8, n.z))))
        for i in range(6):
            a, r, z = start + 2.3 + 0.10 + 0.16 * i, 0.98 + 0.03 * (i % 2), 0.20 + 0.10 * ((i * 2) % 5) - 0.02 * i
            size = 0.050 - 0.005 * i
            parts.append(ball((r * math.cos(a), r * math.sin(a), z), (size, size, size * 1.15), "#a9e2fb", "shine", 8, 6))
    made("Swirl", parts)


def sneeze_cloud():
    """A round cloud of snow, radius 0.5, with a curl of wind in it and flakes around."""
    dice = random.Random(11)
    parts = [ball((0, 0, 0), 0.36, "#f4faff", around=14, rings=10)]
    for i in range(16):  # puffs all over
        z = 1 - 2 * (i + 0.5) / 16
        a = i * 2.39996
        q = math.sqrt(1 - z * z)
        r = dice.uniform(0.15, 0.20)
        parts.append(ball((0.32 * q * math.cos(a), 0.32 * q * math.sin(a), 0.32 * z), r, "#f8fcff", around=10, rings=7))
    for o in parts:
        dye(o, lambda p, n, c: mix(mix(c, "#a8d2f2", 0.75 * smooth(0.25, -0.45, p.z)), "#8fc3ec", 0.45 * smooth(0.46, 0.30, p.length)))
    for s in (-1, 1):  # the wind
        curl = [(0.24 * (1 - t * 0.75) * math.cos(4.6 * t + 0.6), s * (0.47 + 0.02 * t), 0.24 * (1 - t * 0.75) * math.sin(4.6 * t + 0.6)) for t in np.linspace(0, 1, 9)]
        parts.append(rope(curl, 0.020, "#6fb4e6", around=6, steps=2))
    for i in range(9):
        a, z = i * 2.39996, dice.uniform(-0.38, 0.40)
        q = 0.56 * math.sqrt(1 - (z / 0.6) ** 2)
        parts.append(ball((q * math.cos(a), q * math.sin(a), z), dice.uniform(0.022, 0.040), "#ffffff", "glow", 6, 4))
    made("Cloud", parts)


if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for piece in (dumbbell, waldek_block, waldek_shard, tennis_ball, tofina_swirl, sneeze_cloud):
        if not names or piece.__name__ in names:
            shapes.reset()
            piece()
            shapes.export("battle/" + piece.__name__)
