"""The stadium under the aurora: assets/models/football/stadium_aurora.glb and .json (docs/references/football_stadiums.jpg, the last picture). The night is
painted: the ice of the pitch is bright, everything around it is dark, so the sun of the game may light the players as by day. The aurora itself:
assets/shaders/football_aurora.gdshader. The kit and the axes: stadium_snow.py. Usage: tools/blender/build.sh stadium_aurora.py"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import football_things as things  # noqa: E402
from stadium_snow import (CORNER, DEEP, LONG, M, MOUTH, POST, TALL, TAU, WALL, WIDE, C, Shade, again, blob, box, count, floor, goal_frame, goal_net, ground, group,  # noqa: E402
                          linear, lines, log, lump, mix, move, outside, outward, paint, put, raw, reset, save, sheet, skates, smooth, stand, turn_at, turned, wall_path, write)

ICE, ICE_LIGHT, ICE_DARK, VIOLET = "#54b4dc", "#c9f3ff", "#2a5cab", "#a071ee"
SNOW, SNOW_DARK, NIGHT = "#4a68b8", "#22387c", "#182858"
CYAN, LILAC, MINT = "#2fd4f2", "#b04dff", "#2fe8a8"
STONE, STONE_DARK, RIM = "#5788c4", "#3f69a8", "#9ad8f4"
STANDS = [(-8.25, -7.75, 0.0, 7.0), (0.0, -7.75, 0.0, 7.0), (8.25, -7.75, 0.0, 7.0), (-14.0, -2.0, 1.32, 8.0), (14.0, -2.0, -1.32, 8.0)]
CANNONS = [(-12.6, -6.7, 0.95), (12.6, -6.7, -0.95), (-12.4, 6.4, 2.2), (12.4, 6.4, -2.2)]
CORNERS = [(s * (LONG - CORNER + 3.62 * 0.707), t * (WIDE - CORNER + 3.62 * 0.707)) for t in (-1, 1) for s in (-1, 1)]
TORCHES = [(-12.3, -8.5), (-4.12, -10.9), (4.12, -10.9), (12.3, -8.5), (-16.0, 3.4), (16.0, 3.4), (-14.0, 7.6), (14.0, 7.6)]


def gem(x, z, tall, wide, color, lean=(0.0, 0.0), y=0.0, seed=1):
    """A shining crystal, every side with a brightness of its own."""
    rnd = random.Random(seed)
    turn = rnd.uniform(0, 1)
    ring = []
    for h, w in ((0.0, 0.72), (0.66, 1.0), (1.0, 0.0)):
        ring.append([(x + lean[0] * h * tall + wide * w * math.cos(turn + TAU * i / 6), y + h * tall, z + lean[1] * h * tall + wide * w * math.sin(turn + TAU * i / 6)) for i in range(6)])
    verts, faces, colors = [], [], []
    for i in range(6):
        j = (i + 1) % 6
        k = 0.5 + 0.5 * math.sin(turn + TAU * (i + 0.5) / 6 + 0.6)
        face = mix(mix(color, "#241a78", 0.50), mix(color, "#ffffff", 0.10), k)
        b = len(verts)
        verts += [ring[0][i], ring[0][j], ring[1][j], ring[1][i], ring[1][i], ring[1][j], ring[2][0]]
        colors += [face * 0.45, face * 0.45, face, face, mix(face, "#ffffff", 0.05), mix(face, "#ffffff", 0.05), mix(face, "#ffffff", 0.30)]
        faces += [(b, b + 1, b + 2, b + 3), (b + 4, b + 5, b + 6)]
    return outward_each(raw(verts, faces, colors, "glow", soft=False), (x, -z))


def outward_each(part, middle):
    for p in part.data.polygons:
        if p.normal.x * (p.center.x - middle[0]) + p.normal.y * (p.center.y - middle[1]) < 0:
            p.flip()
    part.data.update()
    return part


def gems(x, z, size, colors, seed, y=0.0, many=5):
    rnd = random.Random(seed)
    parts = []
    for i in range(many):
        a = TAU * i / max(1, many - 1) + rnd.uniform(-0.3, 0.3)
        q = 0.0 if i == 0 else rnd.uniform(0.32, 0.5) * size
        tall = size * (1.25 if i == 0 else rnd.uniform(0.45, 0.85))
        parts.append(gem(x + q * math.cos(a), z + q * math.sin(a), tall, tall * 0.21, colors[i % len(colors)], (0.45 * q / size * math.cos(a), 0.45 * q / size * math.sin(a)), y - 0.05, seed * 9 + i))
    return parts


def block_wall(front, seed):
    """A wall of big blocks of ice with light edges and violet veins; its inner side stands exactly on the edge of the pitch."""
    way = wall_path(front, 0.5)
    total = way[-1][4]
    n = round(total / 1.75)
    s_all = [w[4] for w in way]

    def at(s):
        x, z, nx, nz = (np.interp(s, s_all, [w[k] for w in way]) for k in range(4))
        k = math.hypot(nx, nz)
        return x, z, nx / k, nz / k
    rnd = random.Random(seed)
    parts, edge = [], []
    wide = 0.62
    for b in range(n):
        a, e = total * b / n + (0.012 if b else 0), total * (b + 1) / n - (0.012 if b < n - 1 else 0)
        inside = [s for s in s_all if a + 0.12 < s < e - 0.12]
        cuts = [a, a + 0.07] + inside + [e - 0.07, e]
        high = WALL + 0.04 + rnd.uniform(-0.03, 0.04)
        tone = rnd.uniform(0, 1)
        verts, faces, colors = [], [], []
        prof = [(0.0, 0.0), (0.0, 0.10), (0.0, high * 0.5), (0.0, high - 0.05), (0.05, high), (wide - 0.05, high), (wide, high - 0.05), (wide, 0.0)]
        for i, s in enumerate(cuts):
            x, z, nx, nz = at(s)
            rim = i in (0, 1, len(cuts) - 2, len(cuts) - 1)
            for j, (d, y) in enumerate(prof):
                verts.append((x + nx * d, y, z + nz * d))
                vein = max(0.0, math.sin(s * 2.1 + y * 3.4 + seed) * math.sin(s * 0.8 - d * 5 + tone * 4))
                c = mix(mix(ICE, "#8fd2f0", tone * 0.5), VIOLET, 0.75 * vein)
                c = mix(c, ICE_DARK, 0.55 * (1 - smooth(0.0, 0.45, y)))
                if j in (3, 4, 5, 6) or rim:
                    c = mix(c, "#e2fbff", 0.95 if j in (3, 6) else 0.55 if j in (4, 5) and not rim else 0.85)
                colors.append(c)
        m = len(prof)
        faces = [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(len(cuts) - 1) for j in range(m - 1)]
        if b in (0, n - 1):
            faces.append(tuple(range(m)) if b == 0 else tuple((len(cuts) - 1) * m + j for j in range(m)))
        part = outward(raw(verts, faces, colors, "ice"))
        parts.append(part)
    # a thread of light at the foot of the wall: the ball never gets lost at the edge
    for x, z, nx, nz, s in way:
        edge.append((x - nx * 0.07, z - nz * 0.07))
    from stadium_snow import stroke
    parts.append(stroke(edge, "#8df3ff", 0.07, 0.010, "glow"))
    return parts


def torch(x, z, high=2.3, y=0.0):
    iron = "#4a5a86"
    parts = [paint(log((x, -z, y - 0.1), (x, -z, y + high), 0.075, C(iron), 6)), paint(blob("snow", (0.34, 0.32, 0.13), (x, -z, y), M(C(SNOW)), around=8, rings=4)),
             paint(put(turned([(0.07, 0.0), (0.21, 0.24), (0.24, 0.26), (0.0, 0.22)], C("#7f92c4"), 8), (x, -z, y + high - 0.02)))]

    def flame(r, tall, low, color, tip, turn):
        prof = [(0.55, 0.0), (1.0, 0.22), (0.72, 0.52), (0.30, 0.80), (0.0, 1.0)]
        return paint(sheet("flame", lambda u, v: (x + r * prof[round(v * 4)][0] * math.cos(TAU * u) + 0.08 * v * v * math.sin(turn), -z + r * prof[round(v * 4)][0] * math.sin(TAU * u), y + high + low + tall * prof[round(v * 4)][1] * (1 + 0.10 * math.cos(TAU * u * 2 + turn) * (v < 0.9))),
                           8, 4, M(C(color)), closed=True), "glow", lambda p, n, c: mix(color, tip, smooth(0.15, 1.0, (p.z - y - high - low) / tall)))
    parts += [flame(0.23, 0.72, 0.15, "#ffd257", "#ff6a1f", x), flame(0.13, 0.42, 0.28, "#fffbd0", "#ffd860", x + 1)]
    return parts


def side_slabs(x, z, turn, width, rows=3, first=0.75, rise=0.52, deep=1.05):
    """The thick sides and the back of a stand of ice."""
    parts = []
    back, top = deep * rows, first + (rows - 1) * rise + 0.75
    for s in (-1, 1):
        a, b = s * width / 2, s * (width / 2 + 0.34)
        side = [(-0.14, 0.0), (-0.14, first + 0.32), (0.10, first + 0.42), (back - 0.2, top), (back + 0.18, top), (back + 0.18, 0.0)]
        verts = [(q, -v, h) for q in (a, b) for v, h in side]
        verts = [(q, h, v) for q, v, h in verts]
        loose, faces = [], []
        for f in [tuple(range(6)), tuple(range(6, 12))] + [(i, i + 1, i + 7, i + 6) for i in range(5)]:
            faces.append(tuple(range(len(loose), len(loose) + len(f))))
            loose += [verts[i] for i in f]
        colors = [mix(mix(STONE_DARK, RIM, 0.85 * (h > 0.9)), NIGHT, 0.55 * (1 - smooth(0, 0.9, h))) for _, h, _ in loose]
        part = raw(loose, faces, colors, "ice", soft=False)
        middle = ((a + b) / 2, back / 2, 0.8)
        for p in part.data.polygons:
            if sum(p.normal[k] * (p.center[k] - middle[k]) for k in range(3)) < 0:
                p.flip()
        parts.append(part)
    wall = paint(box((width, 0.3, top), (0, back + 0.03, top / 2), C(STONE)), "ice", lambda p, n, c: mix(c, RIM if p.z > 1 else NIGHT, 0.7 if p.z > 1 else 0.5))
    return move(parts + [wall], x, z, turn)


def cold(p, n, c):
    return mix(c, NIGHT, 0.45 * (1 - smooth(0.0, 0.9, p.z)))


def rock(x, z, size, seed, y=0.0):
    """Dark ice cliffs with snow on their heads."""
    rnd = random.Random(seed)
    w = [rnd.uniform(0, 6) for _ in range(3)]

    def point(u, v):
        a = TAU * u
        r = (1 + 0.16 * math.sin(3 * a + w[0]) + 0.10 * math.sin(5 * a + w[1])) * (1.12, 1.0, 0.90, 0.70, 0.36, 0.0)[round(v * 5)]
        return (x + size[0] * r * math.cos(a), -z + size[1] * r * math.sin(a), y + size[2] * (0.0, 0.40, 0.70, 0.94, 1.08, 1.12)[round(v * 5)] * (1 + 0.18 * math.sin(2 * a + w[2]) * (v > 0.3)))
    return paint(sheet("rock", point, 12, 5, M(C(SNOW)), closed=True), "paint", lambda p, n, c: mix(mix("#1d3270", "#34599f", 0.5 + 0.5 * math.sin(math.atan2(p.y + z, p.x - x) * 9)), "#6284cc", smooth(0.60, 0.78, (p.z - y) / size[2])))


def shine(x, z):
    """Lighter in the middle, with a violet and a green breath (the moving light comes from the shader)."""
    return 0.22 * math.exp(-(x * x / 34 + z * z / 12)) - 0.06 + 0.05 * math.sin(x * 0.55 + z * 0.9) * math.sin(x * 0.21 - z * 0.37 + 1)


def hills(x, z, d):
    if d < 8:
        return 0.05 * smooth(1.5, 5, d) * lump(x * 0.5 + z * 0.4, 1.0) - 0.025 * (1 - smooth(1.5, 3, d))
    a = math.atan2(z, x)
    return (d - 8) ** 1.05 * 0.16 * (1 + 0.6 * math.sin(a * 5 + 2) * math.sin(a * 3 + 1.4)) + 0.1


def main():
    reset()
    things.DETAIL[0] = 0.62
    seats, shade, parts = [], Shade(), []
    parts.append(floor("#8ce4ee", "#5cc3e4", "#3a80d8", shine))
    parts += lines("#eafdff", "glow") + skates("#c8f3ff")
    for front, seed in ((True, 1), (False, 4)):
        parts += block_wall(front, seed)
    for side in (-1, 1):
        parts += goal_frame("#8edcf8", side, tint=lambda p, n, c: mix(c, "#f2fdff", 0.6 * max(0.0, n.z) + 0.35 * (math.sin(p.z * 5 + p.y * 4) > 0.4)))
    for i, (x, z, turn, width) in enumerate(STANDS):
        parts += stand(x, z, turn, width - 0.5, STONE, STONE_DARK, RIM, seats=seats, shade=shade, rail=False, kind="ice", seed=i + 20, gap=0.84)
        parts += side_slabs(x, z, turn, width - 0.5)
        for k, s in enumerate((-1, 1)):
            px, pz = turn_at(x, z, turn, s * (width / 2 - 0.06), 0.12)
            parts += gems(px, pz, 0.62, (LILAC, CYAN) if (i + k) % 2 else (CYAN, MINT), i * 2 + k, many=3)
    warm = Shade()
    for x, z in TORCHES:
        parts += torch(x, z)
        warm.add(x, z, 1.7, 0.5)
    colours = ((LILAC, "#e65cff", CYAN), (CYAN, MINT, LILAC), (MINT, CYAN, CYAN))
    for k, (x, z, size) in enumerate(((-12.9, -11.0, 1.7), (12.9, -11.2, 1.8), (-15.9, -8.4, 1.3), (16.3, -8.2, 1.4), (-13.4, 3.6, 1.2), (13.5, 3.5, 1.25), (-12.2, 8.7, 1.1), (12.4, 8.8, 1.1), (-18.6, 1.6, 1.9), (18.8, 1.4, 2.0), (-19.6, -7.0, 2.2), (19.8, -6.6, 2.3))):
        parts += gems(x, z, size, colours[k % 3], 40 + k)
    for k, (x, z) in enumerate(((-6.3, -6.95), (2.6, -6.95), (6.9, -6.95), (-3.4, 6.95), (4.6, 6.95))):  # small ones growing out of the walls
        parts += gems(x, z, 0.5, colours[k % 3], 70 + k, 0.3 if z < 0 else 0.0, 3)
    for k, (x, z, size) in enumerate(((-19.5, -12.0, (3.6, 2.6, 3.0)), (20.0, -12.4, (3.8, 2.6, 3.4)), (-8.5, -15.4, (4.0, 2.0, 1.9)), (1.0, -16.2, (4.6, 2.0, 1.7)), (9.5, -15.6, (3.8, 2.0, 2.1)), (-22.5, 4.5, (3.2, 3.4, 3.2)), (22.8, 4.2, (3.2, 3.4, 3.0)))):
        parts.append(rock(x, z, size, k, hills(x, z, outside(x, z)) - 0.3))
    first = None
    for k, (x, z) in enumerate(CORNERS):
        parts += move(things.flag_pole("#8fb6e6", "#d9a8ff", SNOW), x, z)
        shade.add(x, z, 0.5, 0.3)
        if first is None:
            first = group("ClothCorner1", things.fish_flag("#8a5fe0", "#c79bff"), (0, 0, 0))
            first.location = (x, -z, 1.36)
        else:
            again(first, "ClothCorner%d" % (k + 1), (x, 1.36, z))
    for x, z, turn in CANNONS:
        parts += move(things.cannon_parts(), x, z, turn, 0.95)
        shade.add(x, z, 0.8, 0.5)
    for x, z, turn in ((-14.4, -9.6, 0.6), (14.4, -9.6, -0.6)):
        parts += move(things.lamp_parts("#7fb4e6", "#9db8ec"), x, z, turn, 1.1)
        shade.add(x, z, 0.9, 0.5)
    parts += move(things.drum_parts(), -4.12, -8.4, 0.3, 1.1)
    shade.add(-4.12, -8.4, 0.7, 0.5)

    def snow(x, z, d):
        c = mix(SNOW, SNOW_DARK, 0.15 + 0.6 * shade.at(x, z) + 0.6 * max(0.0, lump(x * 0.55 + z, 2.0) * lump(x * 0.35 - z * 0.5, 0.7)))
        c = mix(c, "#7fd4ee", 0.45 * (1 - smooth(0.7, 2.2, d)))         # the pitch shines on the snow
        c = c * (1 + 0.6 * warm.at(x, z)) + np.array(linear("#ff8a30")) * 0.75 * warm.at(x, z) ** 1.5
        return mix(c, "#1b2c6a", 0.85 * smooth(9, 34, d))
    parts.append(ground(hills, snow))
    tally = {}
    for o in parts:
        key = o.name.split(".")[0]
        tally[key] = tally.get(key, 0) + count([o])
    print("model   ", sorted(tally.items(), key=lambda q: -q[1]))
    group("Stadium", parts)
    for side, name in ((-1, "NetLeft"), (1, "NetRight")):
        goal_net(name, side, "#d9f0ff")
    save("stadium_aurora")
    write("stadium_aurora", {"seats": seats, "cannons": [[x, 0.9, z, turn] for x, z, turn in CANNONS],
                             "sky": {"top": "#0a1238", "horizon": "#24397f", "ground": "#1b2c6a"},
                             "sun": {"color": "#e6eeff", "energy": 0.62, "yaw": 0.6, "pitch": -0.95}, "ambient": {"color": "#b9cdfa", "energy": 0.62},
                             "aurora": True, "fans": 0.22})
    print("model   seats: %d" % len(seats))


if __name__ == "__main__":
    main()
