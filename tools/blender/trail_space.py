"""The snowy moon of the trail (docs/references/trail_lands.jpg, lower right): a rocket, domes of triangles, a dish, crystals, craters, planets in the sky and the gate with a ring of
light. Usage: tools/blender/build.sh "trail_space.py [land_space] [gate_space]". Axes and the empty strip: trail_kit.py."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from floe_kit import M, SNOW, put  # noqa: E402
from floe_north import TAU, done, mark, soft, turned  # noqa: E402
from floe_park import plate  # noqa: E402
from floe_space import cut, dish, geodesic, line, look_to, rocket  # noqa: E402
from shapes import _object, blob, crystal, linear  # noqa: E402
from slide_kit import log  # noqa: E402
from trail_kit import Land, boulder, build, gate_place, mix, smooth, wave  # noqa: E402

MOON, PIT = ("moon", "#dcdff9"), ("pit", "#8683c4")
WHITE, SEAM, GREY, GREY2 = ("dwhite", "#f0f2fc"), ("dseam", "#a9afd0"), ("mgrey", "#a6abc4"), ("mgrey2", "#7f84a6")
CYAN, CYAN2, LILAC = ("glowcyan", "#6fe6ff"), ("glowcyan2", "#c8f8ff"), ("glowlilac", "#d9a6ff")
GEMS = (("gem0", "#6fc8f5"), ("gem1", "#8fdcfb"), ("gem2", "#c79af2"), ("gem3", "#7fb0f5"), ("gem4", "#e3a4f0"))


def crater(r, deep=0.34):
    """A ring of snow with a pit; the ground under it is taken away by the land."""
    n = 20
    rows = ((0.0, -deep * 1.1), (0.40, -deep * 1.08), (0.66, -deep * 0.92), (0.80, -deep * 0.35), (0.90, 0.10), (0.98, 0.15 + 0.05 * r), (1.10, 0.11 + 0.03 * r), (1.26, 0.03), (1.48, -0.03))
    verts = [(q * r * k * math.cos(a), q * r * k * math.sin(a), z) for q, z in rows for a, k in ((TAU * i / n, 1 + 0.03 * math.sin(3 * TAU * i / n + r * 5) + 0.02 * math.sin(7 * TAU * i / n)) for i in range(n))]
    faces = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(len(rows) - 1) for i in range(n)]
    bowl = look_to(_object("crater", verts, faces, M(MOON)), (0, 0, 1))

    def paint(p, c):
        q = math.hypot(p.x, p.y) / r
        return mix(c, np.array(linear(PIT[1])) * (0.92 + 0.16 * (p.y > 0)), 1 - smooth((q - 0.74) / 0.2))
    return done("crater", [bowl], 0.0, tint=paint)


def dome():
    """Half a ball of triangles, 2 m to every side, with a round way in to -Y."""
    r = 2.0
    points, faces, _ = geodesic(4)
    shell = look_to(_object("shell", [tuple(p / np.linalg.norm(p) * r) for i, f in enumerate(faces) for p in (points[k] for k in f)], [(i * 3, i * 3 + 1, i * 3 + 2) for i in range(len(faces))], M(WHITE)), lambda c: c)
    tone = [0.11 * ((i * 7) % 5) / 4 for i in range(len(faces)) for _ in range(3)]
    shell.data.attributes.new("shade", "FLOAT", "POINT").data.foreach_set("value", tone)
    parts = [cut(shell, -0.05)]
    points, _, edges = geodesic(4)
    for a, b in sorted(edges):
        p, q = (points[k] / np.linalg.norm(points[k]) for k in (a, b))
        if max(p[2], q[2]) < 0.05:
            continue
        parts.append(cut(line([tuple(p * r), tuple(q * r)], [p, q], 0.045, SEAM, 0.012), -0.03))
    # the way in
    n = 8
    half, high = 0.62, 1.15

    def arch(w, h):
        return [(-w, 0.0)] + [(-w * math.cos(math.pi * i / n), h - w + w * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(w, 0.0)]
    big, small = arch(half + 0.17, high + 0.15), arch(half - 0.10, high - 0.12)
    m = len(big)
    front, back = -r - 0.42, -r * 0.72

    def ribbon(a, ya, b, yb, what, way):
        return look_to(_object("ribbon", [(x, ya, z) for x, z in a] + [(x, yb, z) for x, z in b], [(i, i + 1, m + i + 1, m + i) for i in range(m - 1)], M(what)), way)
    parts += [ribbon(big, front, big, back, WHITE, lambda c: (c.x, 0, c.z - 0.5)), ribbon(big, front, small, front, GREY, (0, -1, 0)), ribbon(small, front, small, front + 0.35, GREY2, lambda c: (-c.x, 0, 0.5 - c.z)),
              plate([(x, front + 0.30, z) for x, z in small], ("doordark", "#5f6aa8"), (0, -1, 0)), plate([(x * 0.62, front + 0.29, z * 0.86) for x, z in small], ("glowdoor", "#8fc6ff"), (0, -1, 0))]
    for t in np.linspace(-0.95, 4.1, 8):
        parts.append(blob("drift", (0.72, 0.30, 0.20), (r * 1.02 * math.cos(t), r * 1.02 * math.sin(t), -0.02), M(MOON), rot=(0, 0, t + math.pi / 2), around=8, rings=4))
    return done("dome", parts, 0.06)


def red_rocket():
    """The rocket of the island with a red tip."""
    obj = rocket()
    layer = obj.data.color_attributes["Color"]
    for v in obj.data.vertices:
        if v.co.z > 8.15:
            layer.data[v.index].color = (*(np.array(linear("#e5473f")) * (0.85 + 0.15 * max(0.0, v.normal.z))), 0.0)
    return obj


def rocket_place():
    """A low rock with a cap of snow and steps for the rocket."""
    parts = [turned([(3.0, -0.4), (2.95, 0.10), (2.75, 0.36)], ("padrock", "#7d74a4"), 11), turned([(2.72, 0.26), (2.92, 0.22), (2.95, 0.40), (2.66, 0.58), (1.6, 0.64), (0.0, 0.65)], SNOW, 22, 0.05, 6)]
    for k in range(3):
        parts.append(soft((1.0, 0.34, 0.14), (1.55, -2.62 - 0.30 * k, 0.50 - 0.17 * k), (GREY, GREY2)[k % 2], 0.04))
    for s in (-1, 1):
        parts.append(log((1.55 + s * 0.52, -2.45, 0.55), (1.55 + s * 0.52, -3.35, 0.05), 0.05, GREY2, 5))
    return done("rocket_place", parts, 0.2)


def crystals(seed=0, big=1.0):
    """Tall gems, blue and violet, that grow out of the snow."""
    rnd = np.random.default_rng(seed)
    parts = []
    spots = ((0.0, 0.0, 1.0, 0.27), (-0.38, -0.10, 0.62, 0.19), (0.40, -0.06, 0.70, 0.20), (0.16, -0.34, 0.42, 0.14), (-0.20, 0.28, 0.55, 0.17), (-0.62, -0.28, 0.32, 0.11))
    for i, (x, y, h, w) in enumerate(spots):
        what = GEMS[(i + seed) % 5]
        gem = crystal("gem", (x, y, -0.08), (x * 0.45 + rnd.uniform(-0.06, 0.06), y * 0.3, 1.0), h * 1.75, w, M(what), 6)
        form = [(i2, v.co.copy()) for i2, v in enumerate(gem.data.vertices)]
        verts, faces, shade = [], [], []
        for k, p in enumerate(gem.data.polygons):  # every side with its own tone
            at = len(verts)
            verts += [tuple(form[v][1]) for v in p.vertices]
            faces.append(tuple(range(at, len(verts))))
            shade += [(-0.10, 0.18, 0.02, 0.26, -0.04, 0.12)[k % 6] - (0.12 if k >= 6 else 0.0)] * len(p.vertices)
        cut_ = _object("gem", verts, faces, M(what))
        cut_.data.attributes.new("shade", "FLOAT", "POINT").data.foreach_set("value", shade)
        import bpy
        bpy.data.objects.remove(gem)
        parts.append(cut_)
    parts.append(turned([(0.98, -0.06), (0.70, 0.10), (0.3, 0.18)], MOON, 10))
    for p in parts:
        put(p, (0, 0, 0), 0, big)
    return done("crystals", parts, 0.05)


def gems_b():
    return crystals(1)


def gems_c():
    return crystals(3)


def planet(r, colors, ring, tilt=0.35):
    """A round planet in soft stripes with a ring; it floats far away behind the hills."""
    n = 9
    part = blob("planet", (r, r, r), (0, 0, 0), M(colors[0]), around=18, rings=n)
    parts = [part]
    for k, (z, w) in enumerate(((0.42, 0.13), (0.05, 0.18), (-0.45, 0.12))):
        z0, z1 = z - w, z + w
        parts.append(turned([(r * 1.012 * math.sqrt(1 - z0 * z0), r * z0), (r * 1.02 * math.sqrt(1 - z * z), r * z), (r * 1.012 * math.sqrt(1 - z1 * z1), r * z1)], colors[1 + k % 2], 18))
    parts.append(turned([(r * 1.35, 0.0), (r * 1.60, 0.02), (r * 1.85, 0.0)], ring, 26, both=True))
    return [put(p, (0, 0, 0), 0.3, 1.0, 0.60, tilt) for p in parts]


def sky_star(at, r, what):
    x, y, z = at
    pts = [(x + (r if k % 2 == 0 else r * 0.48) * math.cos(math.pi / 2 + TAU * k / 10), y, z + (r if k % 2 == 0 else r * 0.48) * math.sin(math.pi / 2 + TAU * k / 10)) for k in range(10)]
    return plate(pts, what, (0, -1, 0))


def land_space():
    def hills(x, z):
        return smooth((-z - 11.0) / 7.0) * (0.7 * math.sin(x * 0.45 + 1.0) + 0.45 * math.sin(x * 0.95) - 0.5) + smooth((-z - 6.0) / 4.0) * 0.16 * wave(x, z, 8.0)
    land = Land({"snow": "#d9dbf6", "shade": "#b7b9e4", "path": "#5f5a9c", "edge": "#433e78", "lip": "#7f7dbd", "bank": "#e6e8ff", "far": "#8f89d2"}, hills, 1.0, 7.0)
    pits = ((9.6, -9.6, 1.0), (17.6, -8.6, 0.85), (20.6, -11.4, 1.3), (29.4, -9.6, 1.1), (34.6, -9.4, 0.9), (2.2, -11.6, 1.1), (37.2, -12.4, 1.2), (12.4, 4.9, 0.8), (16.2, 5.4, 1.35), (19.2, 7.8, 0.8), (6.2, 8.8, 1.1), (25.2, 9.2, 1.4), (33.4, 4.7, 1.2), (36.4, 6.2, 0.8), (30.4, 8.2, 0.9), (26.6, -11.8, 0.8))
    for x, z, r in pits:
        land.add(crater(r), x, z, x, 1.0, 0, 0.0)
        land.dip([(x, z)], r * 0.95 - 0.42, 0.95)
    land.add(rocket_place(), 5.4, -7.6, 0.25, 0.92, 3.2)
    land.add(red_rocket(), 5.4, -7.6, 0.25, 0.66, 0, 0.57)
    land.add(dome(), 24.2, -7.0, -0.25, 1.25, 2.9)
    land.add(dome(), 14.0, -10.4, 0.30, 1.25, 2.9)
    land.add(dish(), 31.8, -8.4, 0.35, 0.50, 1.2)
    for x, z, k, s in ((1.8, -5.6, crystals(0), 1.35), (9.4, -6.2, gems_b(), 1.15), (18.8, -7.4, gems_c(), 1.25), (27.8, -5.9, crystals(2), 1.05), (35.4, -7.8, gems_b(), 1.45), (10.6, -12.6, gems_c(), 1.4), (30.6, -12.6, crystals(4), 1.5), (22.6, -13.4, gems_b(), 1.3)):
        land.add(k, x, z, x, s, 0.9 * s)
    for x, z, k, s in ((10.4, 6.2, crystals(0), 0.55), (14.2, 3.9, gems_b(), 0.52), (31.2, 5.9, gems_c(), 0.55), (36.0, 4.0, crystals(2), 0.52), (22.4, 7.6, gems_b(), 0.5), (3.0, 7.9, gems_c(), 0.55)):
        land.add(k, x, z, x, s, 0.9 * s)
    for i, (x, z, r) in enumerate(((8.0, -4.8, 0.32), (12.0, -7.4, 0.4), (21.0, -6.8, 0.35), (33.8, -7.2, 0.4), (17.8, 4.2, 0.4), (28.0, 7.8, 0.5), (8.6, 7.4, 0.45), (0.9, -9.4, 0.7), (38.6, -8.8, 0.8), (38.0, 7.0, 0.45))):
        land.add(boulder(r, ("moonrock", "#8f8cc0"), i), x, z, i, 1.0, r * 1.5)
    # far away: two planets with rings and some stars
    for x, z, y, r, colors, ring in ((11.4, -17.6, 6.0, 0.62, (("pl0", "#4fa3a8"), ("pl1", "#7cc7bb"), ("pl2", "#3f8596")), ("ringa", "#b99fe8")), (28.6, -17.6, 6.3, 0.95, (("pl3", "#a57be0"), ("pl4", "#e3a6d8"), ("pl5", "#8a5fcc")), ("ringb", "#f0b58a"))):
        obj = done("planet", planet(r, colors, ring), 0.0)
        put(obj, (x, -z, y))
        land.parts.append(obj)
    land.raw("stars", [sky_star((x, 17.8, z), r, ("glowstar", "#ffd35a")) for x, z, r in ((3.0, 6.9, 0.28), (17.6, 6.6, 0.22), (22.2, 6.9, 0.20), (35.0, 6.8, 0.28))])
    return land.finish()


def gate_space():
    """A ring of light in a frame of grey plates, standing in the snow."""
    parts, r, mid = [], 2.45, 1.92
    a0 = -0.86  # the ring goes into the ground here
    n = 34
    angles = np.linspace(a0, math.pi - a0, n)

    def at(a, q, y=0.0):
        return (q * math.cos(a), y, mid + q * math.sin(a))

    def hoop(profile, what, dark=0.0):
        """profile: (radius, y) going round the cross-section."""
        m = len(profile)
        verts = [at(a, q, y) for a in angles for q, y in profile]
        faces = [(j * m + k, j * m + (k + 1) % m, (j + 1) * m + (k + 1) % m, (j + 1) * m + k) for j in range(n - 1) for k in range(m)]
        part = _object("hoop", verts, faces, M(what))
        f = part.data.polygons[0]
        c = np.array(at((angles[0] + angles[1]) / 2, sum(q for q, _ in profile) / m))
        if np.dot(np.array(f.normal), np.array(f.center) - c) < 0:
            part.data.flip_normals()
        return mark(part, "shade", dark)

    parts.append(hoop([(r, -0.30), (r + 0.42, -0.30), (r + 0.56, -0.14), (r + 0.56, 0.14), (r + 0.42, 0.30), (r, 0.30)], ("frame", "#c3c7de")))
    parts.append(hoop([(r - 0.02, -0.17), (r - 0.13, -0.10), (r - 0.13, 0.10), (r - 0.02, 0.17)], CYAN))
    for s in (-1, 1):  # stripes of light on both faces
        for q, what in ((r + 0.10, CYAN2), (r + 0.34, LILAC)):
            parts.append(hoop([(q - 0.035, s * 0.29), (q - 0.035, s * 0.325), (q + 0.035, s * 0.325), (q + 0.035, s * 0.29)], what))
    # plates over the ring: a big one on top, boxes with lamps on the sides
    for a, w, h, d in ((math.pi / 2, 1.55, 0.80, 0.92), (0.12, 0.78, 0.72, 0.90), (math.pi - 0.12, 0.78, 0.72, 0.90), (0.92, 0.42, 0.68, 0.80), (math.pi - 0.92, 0.42, 0.68, 0.80)):
        c = at(a, r + 0.30)
        turn = math.pi / 2 - a
        parts.append(soft((w, d, h), c, ("plate", "#b3b8d2") if w > 0.5 else GREY2, 0.10, roll=turn))
        if w > 0.5:
            for s in (-1, 1):
                parts.append(soft((w * 0.52, 0.08, h * 0.38), (c[0], s * (d / 2), c[2]), CYAN if w > 1 else CYAN2, 0.05, roll=turn))
    parts.append(blob("snow", (0.92, 0.50, 0.22), (0, 0, mid + r + 0.72), M(SNOW), around=11, rings=5))
    # inside: thin arcs of light, so that one sees that it is a way to somewhere (the game may add a shining film)
    for q, a1, long_, w in ((2.12, 0.5, 1.3, 0.05), (1.92, 1.9, 1.5, 0.04), (2.16, 2.6, 0.9, 0.05), (1.75, 0.2, 0.8, 0.03)):
        m = 8
        verts = []
        for i in range(m + 1):
            k = w * math.sin(math.pi * i / m) + 0.004
            a = a1 + long_ * i / m
            verts += [at(a, q - k), at(a, q + k)]
        faces = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(m)]
        parts.append(_object("arc", verts + verts, faces + [tuple(2 * (m + 1) + v for v in f[::-1]) for f in faces], M(CYAN2)))
    for s in (-1, 1):  # rocks and snow at the feet
        parts += [soft((1.05, 1.05, 1.2), (s * 2.55, 0.05, 0.15), ("footrock", "#8d8bb8"), 0.25, turn=0.3 * s), blob("cap", (0.66, 0.62, 0.26), (s * 2.60, 0.05, 0.74), M(SNOW), around=10, rings=5), blob("foot", (1.15, 0.85, 0.28), (s * 2.70, -0.15, 0.0), M(SNOW), around=11, rings=5)]
    return gate_place(done("gate_space", parts, 0.05))


if __name__ == "__main__":
    build({"land_space": land_space, "gate_space": gate_space})
