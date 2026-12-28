"""Small things of the snowy trail (docs/references/trail_scene.jpg, trail_dances.jpg): the stones of the path, the mound for a prize, coins, a gift, the chest and its lid,
the round stage. Usage: tools/blender/build.sh "trail_things.py [name ...]". The stone takes the colour of the game (TINT)."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from floe_kit import M, SNOW, TINT, put  # noqa: E402
from floe_north import TAU, done, mark, soft, turned  # noqa: E402
from floe_park import plate  # noqa: E402
from shapes import _object, blob, tube  # noqa: E402
from slide_kit import box  # noqa: E402
from trail_forest import FLAGS  # noqa: E402
from trail_kit import ICE0, ICE1, ICE2, build, little_flag, note  # noqa: E402

GOLD, GOLD2, GOLD3 = ("tgold", "#ffc93a"), ("tgold2", "#ffdd66"), ("tgold3", "#d9922a")
WOOD0, WOOD1, INSIDE = ("chestwood0", "#a9683c"), ("chestwood1", "#8f5531"), ("chestin", "#6b3f28")


def rounded(a, half=0.725, deep=0.60, power=3.2):
    c, s = math.cos(a), math.sin(a)
    q = (abs(c / half) ** power + abs(s / deep) ** power) ** (-1 / power)
    return q * (1 + 0.025 * math.sin(3 * a + 1))


def plain_stone(steps=False):
    n = 20
    rows = ((0.96, -0.05, 0.42), (1.0, 0.10, 0.52), (0.985, 0.19, 0.64), (0.90, 0.245, 0.92), (0.80, 0.25, 0.74))
    verts = [(rounded(TAU * i / n) * k * math.cos(TAU * i / n), rounded(TAU * i / n) * k * math.sin(TAU * i / n), z) for k, z, _ in rows for i in range(n)] + [(0, 0, 0.25)]
    m = len(rows)
    faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)] + [((m - 1) * n + i, (m - 1) * n + (i + 1) % n, m * n) for i in range(n)]
    slab = _object("stone", verts, faces, M(("tinted", "#ffffff")))
    parts = [slab]
    tones = [t for _, _, t in rows for _ in range(n)] + [0.70]
    slab.data.attributes.new("shade", "FLOAT", "POINT").data.foreach_set("value", [1 - t for t in tones])
    if steps:  # the marks of the feet that have been here
        for s in (-1, 1):
            for toe in (-0.8, 0.0, 0.8):
                parts.append(mark(plate([(0.27 * s + x, y, 0.253) for x, y in ((-0.055, -0.13), (0.055, -0.13), (0.13 * math.sin(toe) + 0.05, 0.13 * math.cos(toe)), (0.17 * math.sin(toe), 0.05 + 0.13 * math.cos(toe)), (0.13 * math.sin(toe) - 0.05, 0.13 * math.cos(toe)))],
                                        ("tinted", "#ffffff"), (0, 0, 1)), "shade", 0.46))
    else:  # gleams of the ice
        for x, y, long_ in ((-0.30, 0.16, 0.36), (-0.18, 0.02, 0.24), (0.26, -0.20, 0.30)):
            parts.append(mark(plate([(x, y, 0.253), (x + 0.05, y - 0.01, 0.253), (x + 0.05 + long_ * 0.6, y + long_ * 0.6, 0.253), (x + long_ * 0.6, y + long_ * 0.62, 0.253)], ("tinted", "#ffffff"), (0, 0, 1)), "shade", -0.15))
    for p in parts:
        mark(p, "alpha", TINT)
    return done("stone", parts, 0.0)


def icy_ring(r, low, high, n=22):
    """The side of a floe: upright facets of ice in three blues."""
    parts = []
    for c, what in enumerate((ICE1, ICE0, ICE2)):
        verts, faces = [], []
        for i in range(n):
            if (i * 7 % 11) % 3 != c:
                continue
            a, b, k = TAU * i / n, TAU * (i + 1) / n, len(verts)
            verts += [(r * 1.0 * math.cos(a), r * math.sin(a), low), (r * math.cos(b), r * math.sin(b), low), (r * 0.965 * math.cos(b), r * 0.965 * math.sin(b), high), (r * 0.965 * math.cos(a), r * 0.965 * math.sin(a), high)]
            faces.append((k, k + 1, k + 2, k + 3))
        parts.append(mark(_object("ice", verts, faces, M(what)), "shade", lambda p: 0.16 if p.z < (low + high) / 2 else -0.06))
    return parts


def snow_top(r, z, high, n=28, lobes=7, hang=0.13, flat=0.0):
    """Snow over a floe that drips down its side in lobes. flat: icy middle of the stage."""
    verts = []
    rows = [(0.985, 0), (1.03, 1), (1.02, 2), (0.90, 3), (0.62, 4)]
    for k, j in rows:
        for i in range(n):
            a = TAU * i / n
            lobe = 0.5 + 0.5 * math.sin(lobes * a + 0.8 * math.sin(2 * a))
            down = hang * (0.35 + 0.65 * lobe)
            h = (z - down, z - down * 0.75, z + high * 0.45, z + high * 0.92, z + high)[j]
            verts.append((r * k * math.cos(a), r * k * math.sin(a), h))
    verts.append((0, 0, z + high))
    m = len(rows)
    faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)] + [((m - 1) * n + i, (m - 1) * n + (i + 1) % n, m * n) for i in range(n)]
    return mark(_object("top", verts, faces, M(SNOW)), "shade", lambda p: 0.10 if p.z < z - 0.02 else flat if math.hypot(p.x, p.y) < r * 0.7 else 0.0)


def mound():
    parts = icy_ring(0.92, -0.06, 0.34) + [snow_top(0.92, 0.33, 0.12, 26, 6, 0.10)]
    for a0, a1 in ((-2.15, -1.0), (0.9, 2.0)):  # flags at the front and at the back
        p, q = ((0.97 * math.cos(a), 0.97 * math.sin(a), 0.30) for a in (a0, a1))
        mid = (a0 + a1) / 2
        parts.append(tube("line", [(0.965 * math.cos(a), 0.965 * math.sin(a), 0.30 - 0.05 * math.sin(math.pi * k / 4)) for k, a in enumerate(np.linspace(a0, a1, 5))], 0.012, M(("rope", "#d2a66c")), around=3, steps=1))
        for i, a in enumerate(np.linspace(a0 + 0.14, a1 - 0.14, 4)):
            t = np.array((-math.sin(a), math.cos(a), 0))
            parts += little_flag(t, 0.085, 0.17)(np.array((0.985 * math.cos(a), 0.985 * math.sin(a), 0.275)), FLAGS[i % 4])
    return done("mound", parts, 0.05)


def fish_on(at, r, turn, tilt=0.0, roll=0.0):
    """A flat fish on the face of a coin that looks up."""
    body = [(r * (0.42 * math.cos(a) - 0.10), r * 0.27 * math.sin(a), 0.012) for a in np.linspace(0, TAU, 10, endpoint=False)]
    tail = [(r * 0.22, 0, 0.012), (r * 0.58, -r * 0.26, 0.012), (r * 0.48, 0, 0.012), (r * 0.58, r * 0.26, 0.012)]
    parts = [plate(body, GOLD3, (0, 0, 1)), plate(tail, GOLD3, (0, 0, 1)), plate([(-r * 0.30 + r * 0.05 * math.cos(a), r * 0.07 + r * 0.05 * math.sin(a), 0.018) for a in np.linspace(0, TAU, 5, endpoint=False)], GOLD2, (0, 0, 1))]
    return [put(put(p, (0, 0, 0), turn), at, 0, 1, tilt, roll) for p in parts]


def coin_pile(count, r=0.21, thick=0.085, n=12):
    """A stack in one piece: grooves between the coins, a rim on the top one."""
    parts, rows = [], []
    for k in range(count):
        z = k * thick
        rows += [(r * 0.93, z), (r, z + thick * 0.28), (r, z + thick * 0.74)]
    top = count * thick
    rows += [(r * 0.94, top), (r * 0.80, top), (r * 0.78, top - 0.012), (0.0, top - 0.012)]
    parts.append(mark(turned(rows, GOLD, n), "shade", lambda p: 0.30 if math.hypot(p.x, p.y) < r * 0.945 and p.z < top - 0.02 else 0.0 if math.hypot(p.x, p.y) > r * 0.79 else 0.10))
    return parts, top


def coins():
    parts = []
    for x, y, count, turn in ((-0.27, 0.02, 4, 0.3), (0.10, 0.17, 6, -0.2), (0.38, 0.20, 2, 0.5)):
        pile, top = coin_pile(count)
        for i, p in enumerate(pile):
            parts.append(put(p, (x, y, 0)))
        parts += fish_on((x, y, top - 0.010), 0.24, turn)
    for x, y, turn, tilt in ((0.02, -0.24, 0.0, 1.12), (0.42, -0.10, 0.45, 1.05)):  # two lean on the stacks
        pile, top = coin_pile(1, 0.225, 0.07, 16)
        own = pile + fish_on((0, 0, top - 0.010), 0.26, 0.15)
        parts += [put(put(p, (0, 0, 0), 0, 1, tilt), (x, y, 0.215), turn) for p in own]
    return done("coins", parts, 0.05)


def gift():
    violet, colors = ("giftviolet", "#c05fc4"), (("giftpink", "#f285b4"), ("giftteal", "#4fc4b4"), ("giftlilac", "#8d6fd8"))
    w, h, lid = 0.74, 0.62, 0.17
    parts = [soft((w, w, h - lid + 0.04), (0, 0, (h - lid) / 2), violet, 0.03)]
    for turn in range(4):  # slanting stripes on the four sides
        for i in range(4):
            x = -0.46 + i * 0.22
            points = []
            for u, z in ((x, 0.02), (x + 0.09, 0.02), (x + 0.09 + 0.28, 0.43), (x + 0.28, 0.43)):
                points.append([u, z])
            if points[2][0] > 0.35:
                over = [min(p[0], 0.35) for p in points]
                points = [[points[0][0], 0.02], [min(points[1][0], 0.35), 0.02], [0.35, 0.02 + (0.35 - points[1][0]) / 0.28 * 0.41], [0.35, min(0.43, 0.02 + (0.35 - points[0][0]) / 0.28 * 0.41)]]
                if over[3] < 0.35:
                    points.append([over[3], 0.43])
            points = [(max(u, -0.35), max(z, 0.02 + (-0.35 - points[0][0]) / 0.28 * 0.41 if u < -0.35 else z)) for u, z in points]
            parts.append(put(plate([(u, -w / 2 - 0.004, z) for u, z in points], colors[i % 3]), (0, 0, 0), turn * math.pi / 2))
    parts.append(soft((w + 0.09, w + 0.09, lid), (0, 0, h - lid / 2), ("giftlid", "#d472cc"), 0.04))
    for i in range(3):
        for turn in range(4):
            x = -0.34 + i * 0.27
            parts.append(put(plate([(x, -w / 2 - 0.049, h - lid + 0.03), (x + 0.08, -w / 2 - 0.049, h - lid + 0.03), (x + 0.16, -w / 2 - 0.049, h - 0.03), (x + 0.08, -w / 2 - 0.049, h - 0.03)], colors[(i + 1) % 3]), (0, 0, 0), turn * math.pi / 2))
    parts += [box((0.15, w + 0.012, h - lid), (0, 0, (h - lid) / 2), GOLD), box((w + 0.012, 0.15, h - lid), (0, 0, (h - lid) / 2), GOLD), box((0.16, w + 0.11, lid + 0.02), (0, 0, h - lid / 2 + 0.002), GOLD), box((w + 0.11, 0.16, lid + 0.02), (0, 0, h - lid / 2 + 0.004), GOLD)]
    for s in (-1, 1):  # the bow
        parts.append(tube("loop", [(0.02 * s, 0, h + 0.03), (0.16 * s, 0, h + 0.23), (0.35 * s, 0, h + 0.27), (0.37 * s, 0, h + 0.10), (0.03 * s, 0, h + 0.03)], [0.04, 0.05, 0.05, 0.05, 0.04], M(GOLD2), around=6, steps=2, wide=1.9, up=(0, 0, 1)))
        parts.append(tube("end", [(0.03 * s, -0.04, h + 0.05), (0.17 * s, -0.20, h + 0.05), (0.24 * s, -0.36, h + 0.02)], [0.03, 0.045, 0.05], M(GOLD), around=5, steps=1, wide=1.7))
    parts.append(blob("knot", (0.10, 0.09, 0.09), (0, -0.01, h + 0.07), M(GOLD), around=8, rings=5))
    return done("gift", parts, 0.10)


CHEST = (1.25, 0.86, 0.56)  # width, depth and height of the box; the hinge of the lid is at its upper back edge


def band(points, wide=0.07, thick=0.045, what=GOLD, up=(1, 0, 0)):
    return tube("band", points, thick, M(what), around=5, steps=1, wide=wide / thick, up=up)


def rivet(at, r=0.030):
    return blob("rivet", (r, r, r), at, M(GOLD2), around=5, rings=3)


def chest():
    w, d, h = CHEST
    parts = []
    for i in range(4):  # planks
        z = h * (i + 0.5) / 4
        for s in (-1, 1):
            parts.append(mark(plate([(-w / 2, s * d / 2, z - h / 8 + 0.008), (w / 2, s * d / 2, z - h / 8 + 0.008), (w / 2, s * d / 2, z + h / 8), (-w / 2, s * d / 2, z + h / 8)], (WOOD0, WOOD1)[i % 2], (0, s, 0)), "shade", lambda p, z=z: 0.2 if p.z < z else 0.0))
            parts.append(mark(plate([(s * w / 2, -d / 2, z - h / 8 + 0.008), (s * w / 2, d / 2, z - h / 8 + 0.008), (s * w / 2, d / 2, z + h / 8), (s * w / 2, -d / 2, z + h / 8)], (WOOD0, WOOD1)[i % 2], (s, 0, 0)), "shade", lambda p, z=z: 0.2 if p.z < z else 0.0))
    for s in (-1, 1):
        parts += [box((w - 0.1, 0.02, 0.3), (0, s * (d / 2 - 0.05), h - 0.15), INSIDE), box((0.02, d - 0.1, 0.3), (s * (w / 2 - 0.05), 0, h - 0.15), INSIDE)]
        for y in (-1, 1):
            parts.append(soft((0.15, 0.15, h), (s * (w / 2 - 0.03), y * (d / 2 - 0.03), h / 2), GOLD, 0.03))
            parts.append(soft((0.21, 0.21, 0.15), (s * (w / 2 - 0.03), y * (d / 2 - 0.03), 0.06), GOLD3, 0.04))
            parts.append(rivet((s * (w / 2 - 0.03), y * (d / 2 + 0.05), h - 0.10)))
        for z in (0.04, h - 0.03):
            parts += [box((w - 0.08, 0.07, 0.09), (0, s * d / 2, z), GOLD), box((0.07, d - 0.08, 0.09), (s * w / 2, 0, z), GOLD)]
        parts.append(tube("handle", [(s * (w / 2 + 0.02), -0.13, 0.36), (s * (w / 2 + 0.10), -0.11, 0.26), (s * (w / 2 + 0.10), 0.11, 0.26), (s * (w / 2 + 0.02), 0.13, 0.36)], 0.028, M(GOLD), around=5, steps=1, up=(1, 0, 0)))
    parts += [soft((0.25, 0.07, 0.27), (0, -d / 2 - 0.05, h - 0.17), GOLD2, 0.04), blob("hole", (0.036, 0.02, 0.036), (0, -d / 2 - 0.088, h - 0.14), M(INSIDE), around=7, rings=4), box((0.032, 0.012, 0.09), (0, -d / 2 - 0.088, h - 0.20), INSIDE)]
    # light and coins inside
    heap = [(x, y, 0.40 + 0.13 * math.cos(x * 2.4) * math.cos(y * 3.4)) for y in np.linspace(-d / 2 + 0.06, d / 2 - 0.06, 5) for x in np.linspace(-w / 2 + 0.06, w / 2 - 0.06, 7)]
    parts.append(plate([(0, 0, 0.3), (0.1, 0, 0.3), (0, 0.1, 0.3)], ("glowheap", "#ffcf4a"), (0, 0, 1)))
    parts.append(_object("heap", heap, [(j * 7 + i, j * 7 + i + 1, (j + 1) * 7 + i + 1, (j + 1) * 7 + i) for j in range(4) for i in range(6)], M(("glowheap", "#ffc43a"))))
    rnd = np.random.default_rng(2)
    for i in range(12):
        x, y = rnd.uniform(-0.48, 0.48), rnd.uniform(-0.28, 0.28)
        parts.append(put(turned([(0.085, -0.012), (0.085, 0.012), (0.06, 0.018), (0.0, 0.014)], (("glowcoin0", "#fff0a0"), ("glowcoin1", "#ffb52a"))[i % 2], 8), (x, y, 0.43 + 0.13 * math.cos(x * 2.4) * math.cos(y * 3.4)), rnd.uniform(0, 6), 1.0, rnd.uniform(-0.4, 0.4)))
    return done("chest", parts, 0.10)


def chest_lid():
    """Closed; the hinge is the origin, the lid reaches to -Y. The game turns it back round X."""
    w, d, _ = CHEST
    n, high = 8, 0.40
    parts = []

    def arc(grow=0.0, k=1.0):
        return [(-d / 2 + (d / 2 * k + grow) * math.cos(math.pi * i / n), 0.03 + (high * k + grow) * math.sin(math.pi * i / n)) for i in range(n + 1)]
    outer, inner = arc(), arc(0.0, 0.90)
    for i in range(n):
        for line, what, way_ in ((outer, (WOOD0, WOOD1)[i % 2], 1), (inner, INSIDE, -1)):
            (y0, z0), (y1, z1) = line[i], line[i + 1]
            parts.append(plate([(-w / 2, y0, z0), (w / 2, y0, z0), (w / 2, y1, z1), (-w / 2, y1, z1)], what, (0, way_ * ((y0 + y1) / 2 + d / 2), way_ * (z0 + z1) / 2)))
    for s in (-1, 1):
        parts += [plate([(s * w / 2, y, z) for y, z in outer], WOOD1, (s, 0, 0)), plate([(s * (w / 2 - 0.05), y, z) for y, z in inner], INSIDE, (-s, 0, 0))]
        parts.append(band([(s * (w / 2 - 0.03), y, z) for y, z in arc(0.02)], 0.10, 0.045))
        parts.append(band([(s * 0.30, y, z) for y, z in arc(0.008)], 0.055, 0.03))
        parts += [rivet((s * (w / 2 - 0.03), *arc(0.065)[i])) for i in (1, 3, 5, 7)]
        parts.append(box((0.08, d - 0.05, 0.09), (s * w / 2, -d / 2, 0.045), GOLD))
        parts.append(soft((0.17, 0.15, 0.15), (s * (w / 2 - 0.03), -d + 0.02, 0.06), GOLD3, 0.04))
    parts += [box((w - 0.08, 0.075, 0.09), (0, -d, 0.045), GOLD), box((w - 0.08, 0.06, 0.09), (0, 0, 0.045), GOLD), soft((0.20, 0.07, 0.22), (0, -d - 0.05, 0.03), GOLD2, 0.04)]
    obj = done("chest_lid", parts, 0.0)
    note("chest", {"hinge": [0, CHEST[2], -CHEST[1] / 2], "open": -1.25})
    return obj


def podium():
    r = 1.04
    parts = icy_ring(r, -0.05, 0.24, 30) + [snow_top(r, 0.20, 0.10, 40, 11, 0.10, 0.09)]
    parts += [put(turned([(r * 0.60, 0.0), (r * 0.3, 0.001), (0.0, 0.001)], ("stage", "#d3e9f8"), 26), (0, 0, 0.303))]
    return done("podium", parts, 0.04)


if __name__ == "__main__":
    build({"stone": plain_stone, "stone_steps": lambda: plain_stone(True), "mound": mound, "coins": coins, "gift": gift, "chest": chest, "chest_lid": chest_lid, "podium": podium})
