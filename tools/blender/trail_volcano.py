"""The land of the volcano on the trail (docs/references/trail_lands.jpg, lower left): lava that flows under stone bridges, steaming pools, dark rocks under
snow and the black gate with amber gems. Usage: tools/blender/build.sh "trail_volcano.py [land_volcano] [gate_volcano]". Axes and the empty strip: trail_kit.py."""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from floe_kit import M, SNOW, put  # noqa: E402
from floe_north import TAU, done, mark, soft, turned  # noqa: E402
from floe_park import plate  # noqa: E402
from floe_volcano import arc, pool, rough, run, stone  # noqa: E402
from shapes import _object, blob, tube  # noqa: E402
from trail_kit import Land, boulder, build, crag, gate_place, note, smooth, tuft, wave  # noqa: E402

DARK, DARK2, DARK3 = ("vrock0", "#7a564c"), ("vrock1", "#684840"), ("vrock2", "#8a6458")
RIM = (("vstone0", "#7b655f"), ("vstone1", "#8d756c"), ("vstone2", "#6c5752"), ("vstone3", "#9a8278"))
BRICKS = (("vbrick0", "#93807a"), ("vbrick1", "#837069"), ("vbrick2", "#a08d85"))
LAVA, LAVA2, LAVA3 = ("glowlava", "#ff8420"), ("glowlava2", "#ffc73e"), ("glowlava3", "#f4511a")
AMBER = (("glowamber0", "#ffc64a"), ("glowamber1", "#ff9f24"), ("glowamber2", "#ffe08c"), ("glowamber3", "#f08414"))
FLOW = ("*#ffb636", "*#ff8a20", "*#f25716", "#4a2a27", "#7a4634", "#96553a")


def volcano():
    """A steep cone with a glowing mouth; the lava runs over its front edge (to -Y)."""
    n, tall = 16, 4.3
    rnd = random.Random(3)
    wob = [rnd.uniform(0.92, 1.10) * (1.05 if i % 2 else 0.95) for i in range(n)]
    rows = ((4.9, -0.6), (4.2, 0.4), (3.2, 1.7), (2.5, 3.1), (2.05, tall), (1.68, tall - 0.02), (1.45, tall - 0.50))

    def at(i, r, z):
        a = TAU * i / n - math.pi / 2
        lip = -0.50 if i % n == 0 else 0.13 * math.sin(i * 2.3)
        return (r * wob[i % n] * math.cos(a), r * wob[i % n] * math.sin(a), z + (lip if 3.2 < z else 0))
    verts, faces, shade = [], [], []
    for i in range(n):
        for j in range(len(rows) - 1):
            b = len(verts)
            verts += [at(i, *rows[j]), at(i + 1, *rows[j]), at(i + 1, *rows[j + 1]), at(i, *rows[j + 1])]
            faces.append((b, b + 1, b + 2, b + 3))
            tone = 0.22 * ((i * 5) % 4) / 3 - (0.12 if j == 3 else 0)
            shade += [tone + 0.14 * (j < 1)] * 2 + [tone] * 2
    body = _object("volcano", verts, faces, M(DARK))
    body.data.attributes.new("shade", "FLOAT", "POINT").data.foreach_set("value", shade)
    parts = [body, turned([(1.75, tall - 0.42), (1.0, tall - 0.34), (0.0, tall - 0.30)], LAVA2, 14), mark(turned([(1.70, tall - 0.395), (1.25, tall - 0.33)], LAVA, 14), "shade", 0.0)]
    parts.append(run([(0, -1.0, tall - 0.30), (0, -1.95, tall - 0.30), (0.02, -2.40, 3.25), (0.16, -2.90, 2.2), (-0.05, -3.50, 1.25), (-0.1, -4.25, 0.38), (0.0, -4.9, -0.10), (0.0, -5.6, -0.45)], [1.1, 1.0, 0.95, 1.05, 1.15, 1.35, 1.6, 1.7], LAVA, 0.14))
    parts.append(run([(0, -1.2, tall - 0.20), (0, -2.0, tall - 0.17), (0.02, -2.53, 3.30), (0.16, -3.03, 2.25), (-0.05, -3.63, 1.3), (-0.1, -4.35, 0.46)], [0.45, 0.42, 0.40, 0.45, 0.50, 0.35], LAVA2, 0.09))
    for a, r0, z0, r1, z1, wide in ((-0.45, 2.15, 3.95, 3.35, 1.6, 0.36), (-2.75, 2.15, 3.95, 3.0, 2.2, 0.30)):
        way = [(r0 * math.cos(a - k * 0.05), r0 * math.sin(a), z0) if k == 0 else ((r0 + (r1 - r0) * k / 3 + 0.12) * math.cos(a + 0.08 * (-1) ** k), (r0 + (r1 - r0) * k / 3 + 0.12) * math.sin(a + 0.08 * (-1) ** k), z0 + (z1 - z0) * k / 3) for k in range(4)]
        parts.append(run(way, [wide * 1.3, wide, wide * 0.8, 0.06], LAVA, 0.07))
    # snow on the shoulders
    for a, r, z, s in ((-2.2, 3.75, 1.10, 0.9), (-0.95, 3.85, 1.0, 0.8), (3.1, 2.9, 2.5, 0.8), (0.1, 3.0, 2.2, 0.9)):
        parts.append(blob("snow", (s * 0.75, s * 0.95, 0.24), (r * math.cos(a), r * math.sin(a), z), M(SNOW), rot=(0, 0.75, a), around=9, rings=5))
    return done("volcano", parts, 0.15)


def hot_pool(r=2.0, snowy=True):
    """Turquoise water in a ring of dark stones."""
    parts, n = [], round(6.6 * r)
    rnd = random.Random(round(r * 10))
    for i in range(n):
        a = TAU * (i + 0.5) / n + rnd.uniform(-0.03, 0.03)
        parts.append(stone((0.27 + rnd.uniform(-0.03, 0.04), 0.47, 0.42 + 0.10 * rnd.random()), ((r + 0.14) * math.cos(a), (r + 0.14) * math.sin(a), 0), RIM[(i * 3 + i // 4) % 4], i + 20, a, 6, -0.3, rows=((0.94, None), (1.0, 0.45), (0.86, 0.86), (0.50, 1.0)), square=0.25))
    water, calm = pool(r, 0.26, "#a9f2dd", "#45bfb0", 18)
    water.data.materials[0] = M(("glowwater", "#45bfb0"))
    parts.append(water)
    for q, a, w, long_ in ((0.16, 0.4, 0.06, 3.0), (0.36, 3.2, 0.07, 2.2), (0.52, 0.2, 0.07, 1.4), (0.55, 2.6, 0.07, 1.2), (0.76, 4.1, 0.07, 1.0), (0.78, 1.2, 0.06, 0.9)):
        parts.append(arc(r * q, a, a + long_, w, 0.268, ("glowripple", "#dcfff2")))
    return done("hot_pool", parts, 0.1, tint=calm)


def vent():
    """A little mouth of the fire below: steam comes out of it."""
    parts = [turned([(0.95, -0.12), (0.75, 0.14), (0.42, 0.26), (0.30, 0.10)], DARK, 12), turned([(0.36, 0.13), (0.0, 0.17)], LAVA2, 10), turned([(0.41, 0.115), (0.34, 0.135)], LAVA3, 10)]
    for i in range(8):
        a = TAU * i / 8 + 0.2
        parts.append(stone((0.17, 0.22, 0.30 + 0.06 * (i % 2)), (0.55 * math.cos(a), 0.55 * math.sin(a), 0.02), RIM[(i * 3) % 4], i, a, 5, -0.1, rows=((1.0, None), (1.0, 0.5), (0.6, 1.0))))
    return done("vent", parts, 0.1)


def stone_bridge(long_=4.4, wide=2.0, rise=0.62, wall=0.42):
    """A humped bridge of stones with low walls, along X."""
    n = 9

    def top(x):
        return 0.08 + rise * (1 - (2 * x / long_) ** 2)
    parts = []
    for i in range(n):
        x = -long_ / 2 + long_ * (i + 0.5) / n
        slope = math.atan2(top(x + 0.1) - top(x - 0.1), 0.2)
        parts.append(soft((long_ / n + 0.02, wide, 0.24), (x, 0, top(x) - 0.03), BRICKS[(i * 2) % 3], 0.045, roll=-slope))
        for s in (-1, 1):
            parts.append(rough((long_ / n + 0.03, 0.30, wall + 0.42), (x, s * wide / 2, top(x) + wall / 2 - 0.12), BRICKS[(i + (s > 0)) % 3], i * 2 + (s > 0), 0.07, roll=-slope, much=0.05))
    for s in (-1, 1):
        for x in (-1, 1):
            parts.append(rough((0.48, 0.48, wall + 0.75), (x * (long_ / 2 + 0.10), s * wide / 2, wall / 2 + 0.10), BRICKS[1], x + s + 4, 0.09, much=0.05))
    return done("stone_bridge", parts, 0.12)


def swirls(land, line, wide, seed):
    """Light and dark bands that show the way of the lava, and crusts that swim on it."""
    rnd = random.Random(seed)
    parts, n = [], len(line)
    for k in range(n // 3):
        i = 1 + k * 3
        side = 0.52 * (-1) ** k
        way, count = [], min(4, n - i)
        if count < 3:
            break
        for j in range(count):
            d = line[min(i + j + 1, n - 1)] - line[max(i + j - 1, 0)]
            d = d / np.linalg.norm(d)
            p = line[i + j] + np.array((-d[1], d[0])) * wide[i + j] * (side + 0.12 * math.sin(j * 1.7 + k))
            way.append((p[0], -min(p[1], 11.95), land.height(*line[i + j]) - 0.37))
        parts.append(run(way, [0.03] + [0.17 + 0.08 * rnd.random()] * (count - 2) + [0.03], LAVA2 if k % 3 else LAVA3, 0.022))
        if k % 2 == 0:
            q = line[i + 1] - np.array((0.0, 0.0)) + (0.35 * side * wide[i], 0.1)
            r = 0.16 + 0.10 * rnd.random()
            parts.append(put(turned([(1.15, -0.2), (1.0, 0.18), (0.6, 0.35), (0.0, 0.40)], DARK2, 7), (q[0], -q[1], land.height(*line[i + 1]) - 0.38), k, (r * 1.3, r, r)))
    land.raw("swirls", parts)


def ember():
    return tuft(("glowember", "#ff9c30"), 5)


def land_volcano():
    def hills(x, z):
        return smooth((-z - 11.0) / 7.0) * (0.9 * math.sin(x * 0.29 + 1.0) + 0.3) + smooth((-z - 6.0) / 4.0) * 0.18 * wave(x, z, 6.0)
    land = Land({"snow": "#b0663f", "shade": "#84482f", "path": "#ecbb98", "edge": "#c08663", "lip": "#7d4632", "bank": "#a55d3c", "far": "#6d3d35"}, hills, 1.0, 5.0)
    # the big river from the volcano, a second one from the right and a lake in front
    rivers = [land.channel([(7.6, -9.6), (8.0, -8.4), (9.4, -7.4), (10.6, -6.4), (10.8, -5.9)], [1.0, 1.0, 1.1, 1.15, 1.0], FLOW),
              land.channel([(31.6, -18.6), (30.6, -15.5), (28.2, -12.6), (27.2, -9.6), (25.6, -7.0), (25.2, -4.6)], [0.7, 0.8, 1.0, 1.1, 1.25, 1.15], FLOW),
              land.channel([(15.0, 12.6), (14.6, 10.0), (15.4, 7.4), (15.0, 5.2), (14.8, 4.2)], [1.9, 1.8, 1.5, 1.3, 1.0], FLOW)]
    for k, (line, wide) in enumerate(rivers):
        swirls(land, line, wide, k)
    land.add(volcano(), 6.8, -13.6, 0.16, 1.0, 4.4, -0.2)
    bridge = stone_bridge()
    land.add(bridge, 9.6, -7.6, 0.45, 0.95, 1.5)
    land.add(stone_bridge(), 26.0, -7.7, 0.12, 1.0, 1.5)
    land.add(stone_bridge(4.4, 1.7, 0.22, 0.26), 15.1, 7.0, 0.08, 0.98, 1.4)
    pools = [(17.6, -9.6, 2.3), (33.2, -9.4, 1.8), (34.0, 5.0, 1.35)]
    steam = []
    for x, z, r in pools:
        land.add(hot_pool(r), x, z, x, 1.0, r * 1.35, -0.05 if z < 0 else -0.10)
        h = round(land.height(x, z) + 0.3, 2)
        steam += [[round(x - r * 0.4, 2), h, z], [round(x + r * 0.35, 2), h, round(z + r * 0.2, 2)]]
    for x, z in ((3.4, -5.6), (21.0, -6.4), (30.4, -6.6), (12.0, 5.2), (23.4, 7.8)):
        land.add(vent, x, z, x, 1.0, 0.9)
        steam.append([x, round(land.height(x, z) + 0.3, 2), z])
    steam.append([6.8, round(land.height(6.8, -13.6) + 4.1, 2), -13.6])
    note("steam/volcano", steam)
    rocks = ((1.5, -7.3, 1.15, 1.7), (3.0, -10.4, 1.5, 2.6), (0.9, -10.6, 1.3, 2.9), (0.9, -14.0, 1.9, 3.4), (12.4, -10.8, 1.1, 1.5), (13.6, -13.2, 1.6, 2.6), (15.9, -14.9, 1.9, 2.6), (19.2, -13.9, 1.7, 2.6), (21.9, -11.2, 1.45, 2.1), (22.9, -14.2, 2.0, 3.2), (23.0, -8.7, 0.85, 1.1), (25.4, -13.0, 1.3, 1.8),
             (34.6, -13.4, 2.0, 3.2), (30.8, -11.6, 1.05, 1.4), (37.6, -11.2, 1.7, 2.7), (36.8, -8.4, 1.05, 1.3), (38.6, -14.8, 1.9, 3.1), (3.4, -17.0, 1.9, 2.4), (11.4, -16.6, 2.0, 2.2), (28.4, -16.0, 1.8, 2.3), (20.6, -17.0, 1.9, 2.0), (36.2, -17.2, 1.8, 2.0), (13.0, -8.5, 0.7, 0.8), (31.2, -8.3, 0.6, 0.7), (38.9, -7.4, 0.9, 1.3), (24.2, -10.2, 0.8, 1.0))
    for i, (x, z, r, t) in enumerate(rocks):
        land.add(crag(r, t, (DARK, DARK2, DARK3)[i % 3], i + 1, crack=LAVA if i % 4 == 1 else None), x, z, 0, 1.0, r * 1.5, -0.15)
    for i, (x, z, r) in enumerate(((5.2, -5.2, 0.42), (13.0, -7.2, 0.35), (19.8, -8.0, 0.4), (22.4, -5.6, 0.5), (28.4, -6.4, 0.42), (35.2, -8.2, 0.5), (11.0, 7.6, 0.6), (18.0, 4.6, 0.55), (19.4, 7.4, 0.6), (27.0, 8.6, 0.7), (30.8, 6.6, 0.5), (36.8, 5.4, 0.55), (1.6, 8.4, 0.6), (6.2, 8.0, 0.5))):
        land.add(boulder(r, (DARK, DARK3)[i % 2], i, i % 3 != 1), x, z, i, 1.0, r * 1.5)
    for i, (x, z) in enumerate(((2.2, -5.0), (6.4, -6.4), (14.6, -8.6), (20.4, -7.6), (23.8, -5.0), (28.6, -8.2), (36.0, -7.6), (10.4, 5.6), (17.2, 5.8), (32.2, 6.4), (37.6, 4.4), (24.8, 8.4))):
        land.add(ember, x, z, i, 1.15)
    for i, points in enumerate((((13.8, -9.8), (14.4, -9.3), (14.2, -8.8), (14.9, -8.3)), ((20.2, -5.9), (19.4, -5.5), (18.9, -5.9)), ((35.6, -6.2), (34.9, -6.9), (34.2, -6.8)), ((20.4, 6.0), (21.2, 6.6), (21.0, 7.2), (21.9, 7.7)))):  # glowing cracks in the ground
        land.raw("crack", [run([(x, -z, land.height(x, z) + 0.01) for x, z in points], [0.03] + [0.13] * (len(points) - 2) + [0.03], LAVA, 0.025)])
    return land.finish()


def gem(at, out, size, tall=1.25, spin=0.0):
    """A cut amber: a flat face and slanting sides, every side with its own light."""
    out = np.array(out, float) / np.linalg.norm(out)
    a = np.cross((0, 0, 1.0), out)
    a = a / np.linalg.norm(a) if np.linalg.norm(a) > 0.1 else np.array((1.0, 0, 0))
    b = np.cross(out, a)
    c, s = math.cos(spin), math.sin(spin)
    a, b = a * c + b * s, b * c - a * s

    def ring(k, h, n=7):
        return [np.array(at) + (a * math.cos(TAU * i / n + 0.3) * k + b * math.sin(TAU * i / n + 0.3) * k * tall) * size + out * h * size for i in range(n)]
    low, mid, high = ring(1.0, -0.1), ring(0.98, 0.22), ring(0.55, 0.48)
    parts = [plate([tuple(p) for p in high], AMBER[2], tuple(out))]
    for i in range(7):
        j = (i + 1) % 7
        for x, y, k in ((mid, high, (i * 3) % 4), (low, mid, 3)):
            face = (tuple(x[i]), tuple(x[j]), tuple(y[j]), tuple(y[i]))
            way = np.mean(face, axis=0) - np.array(at) + out * 0.05
            parts.append(plate(face, AMBER[1 if k == 2 else k], tuple(way)))
    parts.append(plate([tuple(p + out * 0.02) for p in ring(1.22, 0.0)], ("socket", "#2f1f22"), tuple(out)))
    return parts


def gate_volcano():
    parts, half, foot = [], 2.6, 2.2
    dark = (("gblock0", "#5c4748"), ("gblock1", "#4d3a3d"), ("gblock2", "#6a5352"))
    for s in (-1, 1):
        for k, (w, d, z0, z1) in enumerate(((1.60, 1.45, -0.3, 0.80), (1.28, 1.22, 0.76, 1.55), (1.18, 1.15, 1.52, 2.30))):
            parts.append(rough((w, d, z1 - z0 + 0.03), (s * (half + 0.03 * k), 0, (z0 + z1) / 2), dark[(k + (s > 0)) % 3], k * 3 + (s > 0), 0.16, turn=0.06 * s * (k - 1), much=0.06))
        parts += gem((s * half, -0.66, 1.17), (0, -1, 0), 0.24 if s > 0 else 0.19, 1.2) + gem((s * half * 1.0, -0.62, 1.92), (0, -1, 0), 0.17 if s > 0 else 0.26, 1.3)
        parts += [stone((0.5, 0.42, 0.55), (s * (half + 0.95), -0.25, 0), dark[2], 4 + s, 0.4, 6, -0.3), blob("snow", (1.15, 0.80, 0.27), (s * (half + 0.30), -0.45, 0.0), M(SNOW), around=11, rings=5), blob("snow", (0.42, 0.34, 0.13), (s * (half + 0.95), -0.25, 0.55), M(SNOW), around=8, rings=4)]
    n = 7
    for k in range(n):
        a = math.pi * (k + 0.5) / n
        x, z = -half * math.cos(a), foot + 2.1 * math.sin(a)
        lean = math.atan2(2.1 * math.cos(a), half * math.sin(a))
        big = 1.18 if k == n // 2 else 1.0
        parts.append(rough((1.20 * big, 1.10 * big, 1.02 * big), (x, 0, z + (0.08 if big > 1 else 0)), dark[(k * 2) % 3], k + 12, 0.16, roll=-lean, much=0.05))
        size = (0.20, 0.32, 0.17, 0.44, 0.17, 0.32, 0.20)[k]
        parts += gem((x, -0.57 * big - 0.03, z + (0.05 if big > 1 else 0)), (0, -1, 0), size, 0.9 if big > 1 else 1.15, -lean)
    rows = np.linspace(0.27, 0.73, 7)
    snow = tube("snow", [(-(half + 0.44) * math.cos(math.pi * t), 0, foot + 0.12 + 2.52 * math.sin(math.pi * t)) for t in rows], [0.08, 0.26, 0.34, 0.38, 0.34, 0.26, 0.08], M(SNOW), around=9, steps=2, wide=1.75, up=(0, 1, 0))
    for v in snow.data.vertices:
        v.co.y *= 1.35 + 0.12 * math.sin(v.co.x * 4)
    parts.append(snow)
    return gate_place(done("gate_volcano", parts, 0.08))


if __name__ == "__main__":
    build({"land_volcano": land_volcano, "gate_volcano": gate_volcano})
