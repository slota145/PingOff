"""What the three worlds of the valley of the dinosaurs share (kart_dino.py, kart_falls.py, kart_bones.py): mossy walls, plants, stands made of logs, stone gates, arrows
for the shortcuts, rocks along a road, and the glowing things of the last lap. Heaps as in kart_soft.py, roads as in kart_road.py (track or track.cut = a lane)."""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kart_beasts as beasts  # noqa: E402
import kart_road as kit  # noqa: E402
from kart_soft import A, TAU, Heap, ball, empty, lin, lump, mix, node, rope, smooth, tuft, wild  # noqa: E402,F401

WOOD, WOOD_DARK = "#c08a52", "#8a5a34"


def P(lane, s, u=0.0, up=0.0):
    """A place of a road in Blender axes."""
    x, y, z = lane.at(s, u, up)
    return x, -z, y


def valley(track, **options):
    """wild() with a quieter check: heaps put down with quiet=True may hang over the road (tunnels, arches), the others are told once for every 10 metres."""
    world = wild(track, **options)
    quiet = set()
    plain = world.set

    def set_(heap, *args, hush=False, **more):
        before = [{k: len(v) for k, v in h.parts.items()} for h in world.heaps + [world.shine]]
        plain(heap, *args, **more)
        who = sys._getframe(1).f_code.co_name
        for end in ("", " low"):
            world.tally[who + end] = world.tally.get(who + end, 0) + world.tally.pop("set_" + end, 0)
        if hush:
            for h, b in zip(world.heaps + [world.shine], before):
                for kind, parts in h.parts.items():
                    quiet.update(id(p[0]) for p in parts[b.get(kind, 0):])

    def check():
        kit.World.check(world)
        said = set()
        lanes = [track] + ([track.cut] if track.cut else [])
        for heap in world.heaps + [world.shine]:
            for v, *_ in sum(heap.parts.values(), []):
                if id(v) in quiet:
                    continue
                for q, lane in enumerate(lanes):
                    d = np.hypot(v[:, None, 0] - lane.xz[None, :, 0], -v[:, None, 1] - lane.xz[None, :, 1]) - lane.half_[None]
                    near = d.argmin(1)
                    bad = (d.min(1) < -0.03) & (v[:, 2] < lane.y[near] + 6.0) & (v[:, 2] > lane.y[near] + 0.05)
                    if bad.any():
                        i = int(np.argmax(bad))
                        key = (q, int(near[i]) // 10)
                        if key not in said:
                            said.add(key)
                            print("model   ERROR? %s %d at (%.1f, %.1f, %.1f), gap %.1f" % (("road", "cut")[q], near[i], v[i][0], v[i][2], -v[i][1], d.min(1)[i]))
    world.set, world.check = set_, check
    return world


def ground_level(track, ground):
    """level(x, z): the height of the land anywhere."""
    def level(x, z):
        gap, _, lv = (q[0] for q in track.gaps([(x, z)]))
        return ground(x, z, max(gap - kit.EDGE, 0), lv)
    return level


# --- the road ---

def sand(s, u, h, edge=1.0):
    """The sandy road with its soft ruts; edge: how dark it gets at its edges."""
    k = u / h
    rut = sum(math.exp(-((u - q - 0.7 * math.sin(s * 0.035 + p)) / 0.42) ** 2) for q, p in ((-3.0, 0.3), (-1.2, 0.0), (1.6, 0.8), (3.5, 0.5)))
    c = mix("#ecc98c", "#d9ab68", 0.38 * min(1, rut) + 0.10 * math.sin(s * 0.31 + u * 0.8))
    c = mix(c, "#f7deae", 0.35 * max(0, math.sin(s * 0.09 + u * 0.35)))
    return mix(c, "#c3904f", 0.6 * edge * float(smooth(0.80, 1.0, abs(k))))


def main_paint(track, ramp="#ff9a3d", ground=sand):
    """The main road; the ramps glow in a warm colour so that they are seen from afar, and there is no edge where the shortcut begins or ends."""
    def f(s, u, h):
        c = ground(s, u, h, 0.0 if track.opened(s, 1 if u > 0 else -1) else 1.0)
        up = track.rise(s)
        return mix(c, ramp, 0.85 * float(smooth(0.0, 0.5, up))) if up > 0 else c
    return f


def cut_paint(track, own, ground=sand, soft=14):
    """The shortcut: sand where it is still the main road, then own(s, u, half) with its own metres."""
    c = track.cut

    def f(s, u, h):
        k = float(smooth(c.split_ - soft, c.split_ + 2, s) * (1 - smooth(c.join_ - 2, c.join_ + soft, s)))
        apart = c.split_ < s < c.join_ or (u > 0) == (c.side > 0)
        return mix(ground(c.on(s), u * 1.5, h * 1.5, 1.0 if apart else 0.0), own(s, u, h), k)
    return f


def mossy_barrier(world, long=2.6, out=0.06, skip=(), skip_cut=()):
    """Low walls of brown stones under thick cushions of moss."""
    rnd = random.Random(8)
    for track, side, gone in kit._walls(world, skip, skip_cut):
        for a, b, k in kit._spans(track, long, gone):
            stone = mix("#b98654", "#94653f", rnd.random())
            moss = mix("#8fd043", "#6dbb3a", rnd.random())
            dark = mix(moss, "#3a8a34", 0.65)
            tall = 0.86 + 0.14 * rnd.random()
            v, c, f = [], [], []

            def at(s, q, y):
                return P(track, s, side * (track.half(s) + out + q), y)
            # the stone: front and back
            e = 0.05
            for i, s in enumerate((a + e, b - e)):
                v += [at(s, 0.03, -0.08), at(s, 0.03, tall * 0.66)]
                c += [stone * (0.5 + 0.1 * i), stone * (0.85 + 0.2 * i)]
            for s in (a + e, b - e):
                v += [at(s, 0.80, -0.35), at(s, 0.80, tall * 0.7)]
                c += [stone * 0.5, stone * 0.8]
            f += [(0, 2, 3, 1), (6, 4, 5, 7)]
            # the cushion
            j = len(v)
            for i in range(3):
                s = a + (b - a) * i / 2
                full = (0.80, 1.0, 0.80)[i]
                drip = 0.10 * math.sin(k * 3.1 + i * 2.3)
                v += [at(s, 0.06 - 0.09 * full, tall * (0.46 if i == 1 else 0.60) + drip), at(s, 0.06, tall * 0.92 * full), at(s, 0.55, tall * full * 1.04), at(s, 0.90, tall * 0.55)]
                c += [mix(dark, moss, 0.2), mix(moss, "#c8ec6a", 0.55 * full), moss, dark]
            for i in range(2):
                for q in range(3):
                    f.append((j + i * 4 + q, j + i * 4 + 4 + q, j + i * 4 + 5 + q, j + i * 4 + 1 + q))
            if side < 0:
                f = [q[::-1] for q in f]
            v2 = [at(q, d, y) for q in (a, b) for d, y in ((0.0, -0.05), (0.0, 0.55), (0.0, 0.55), (0.3, 0.92), (0.3, 0.92), (0.9, 0.3))]
            simple = Heap().faces(v2, [q if side > 0 else q[::-1] for q in ((0, 6, 7, 1), (2, 8, 9, 3), (4, 10, 11, 5))], [stone * 0.75] * 2 + [dark] + [moss] * 2 + [dark] + [stone * 0.8] * 2 + [dark] + [moss] * 2 + [dark])
            world.set(Heap().faces(v, f, A(c)), (0, 0, 0), s=track.on((a + b) / 2), low=simple)


def patch(world, lane, points, colour, up=0.045):
    """A flat painted piece on the road: points = [(s, u)] round it."""
    world.floor([lane.at(s, u, up + lane.sink(s)) for s, u in points], [tuple(range(len(points)))], [colour] * len(points))


def spot(world, lane, s, u, r, colour, sides=10, up=0.045):
    points = [(s + r * math.cos(TAU * i / sides), u + r * math.sin(TAU * i / sides)) for i in range(sides)]
    patch(world, lane, points, colour, up)


def chevrons(world, colour="#fff3a0", rim="#ff9a3d", first=None, count=4, apart=5.0):
    """Big painted arrows on the shortcut, from before the split into it."""
    c = world.track.cut
    first = c.split_ - 8 if first is None else first
    for k in range(count):
        s = first + k * apart
        for w, paint_, up in ((1.35, rim, 0.04), (0.95, colour, 0.055)):
            for side in (-1, 1):
                d = (1.35 - w) / 2
                patch(world, c, [(s + 1.5 + d, 0), (s + 1.5 + d + w, 0), (s + d + w - 0.2, side * (2.3 - d)), (s + d - 0.2, side * (2.3 - d))], paint_, up)


def between(track, room=1.0, end="split"):
    """The first place behind the split (or the last one before the join) with so much room between the walls of the two roads: x, z, metre of the shortcut."""
    c = track.cut
    way = np.arange(c.split_, c.n / 2, 0.5) if end == "split" else np.arange(c.join_, c.n / 2, -0.5)
    for m in way:
        x, y, z = c.at(m)
        d = np.hypot(track.xz[:, 0] - x, track.xz[:, 1] - z)
        i = int(d.argmin())
        free = d[i] - track.half_[i] - c.half(m)
        if free >= room:
            t = (c.half(m) + free / 2) / d[i]
            return x + (track.xz[i, 0] - x) * t, z + (track.xz[i, 1] - z) * t, float(m)
    raise ValueError


def fork(world, level, sign=True):
    """Soft cushions behind the tips of the walls between the roads, and a big glowing arrow over the first one that shows the way into the shortcut."""
    track, c = world.track, world.track.cut
    for end in ("split", "join"):
        x, z, m = between(track, 1.5, end)
        h = Heap()
        for k, (r, y, col) in enumerate(((1.0, 0.0, "#ff8f5a"), (0.9, 0.62, "#fff2d0"), (0.75, 1.2, "#ffc83c"))):  # a pile of soft rings
            h.pieces(ball((0, 0, y + 0.3), (r, r, 0.36), col, None, 10, 4))
        world.set(h, (x, level(x, z), z), s=c.on(m), hush=True)
    if sign:
        x, z, m = between(track, 2.8)
        s = c.on(m)
        y = level(x, z)
        h = Heap()
        for q in (-0.7, 0.7):
            h.pieces(rope([(q, 0, -0.4), (q * 0.9, 0, 5.0)], [0.17, 0.13], WOOD_DARK, 3, 5, (0, 1, 0)))
        way = track.way(track.cut.start)
        for size, col, front in ((1.18, "#ff7a2e", 0.0), (0.95, "#ffe45c", 0.16)):
            p = [(-2.6, 0.55), (0.3, 0.55), (0.3, 1.35), (2.4, 0), (0.3, -1.35), (0.3, -0.55), (-2.6, -0.55)]
            p = [(a * size * c.side, b * size) for a, b in p]
            h.faces([(a, -0.30 - front, 4.9 + b) for a, b in p], [(0, 1, 5, 6), (2, 3, 4)], [col] * 7, "glow_both")
        h.faces([(a * 1.2 * c.side, -0.22, 4.9 + b * 1.2) for a, b in [(-2.6, 0.55), (0.3, 0.55), (0.3, 1.35), (2.4, 0), (0.3, -1.35), (0.3, -0.55), (-2.6, -0.55)]], [(0, 1, 5, 6), (2, 3, 4)], [WOOD] * 7, "paint_both")
        world.set(h, (x, y, z), math.atan2(-way[0], -way[1]), s=s, hush=True)


def sweep(lane, a, b, step, section, colour, flat=True):
    """Rocks along a road: section(s) -> [(u, height over the road)], always equally many; colour(i, j, up) -> colour of a point (or of a face, if flat)."""
    n = max(1, round((b - a) / step))
    v, f, c = [], [], []
    rows = [section(a + (b - a) * i / n) for i in range(n + 1)]
    w = len(rows[0])
    for i, row in enumerate(rows):
        for j, (u, up) in enumerate(row):
            v.append(P(lane, a + (b - a) * i / n, u, up))
            if not flat:
                c.append(lin(colour(i, j, up)))
    for i in range(n):
        for j in range(w - 1):
            f.append((i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j))
            if flat:
                c.append(lin(colour(i, j, (rows[i][j][1] + rows[i][j + 1][1]) / 2)))
    h = Heap()
    c = A(c)
    if flat:
        many, tri, cols = [], [], []
        for q, face in enumerate(f):
            tri.append(tuple(range(len(many), len(many) + 4)))
            many += [v[p] for p in face]
            cols += [c[q]] * 4
        h.faces(many, tri, A(cols), "paint_both", flat=True, shade=0.30)
    else:
        h.faces(v, f, c, "paint_both", shade=0.35)
    return h


def grown(h, green="#7cc84a", dark="#5fae40", least=0.72, both=True):
    """Grass on everything that looks up. both: the sides of its faces are not known."""
    return h.paint(lambda v, n, c: np.where((np.abs(n[:, 2:]) if both else n[:, 2:]) > least, mix(green, dark, 0.5 + 0.5 * np.sin(v[:, 0] * 0.7 + v[:, 1])), c))


def stone_gate(world, lane, s, wide=6.0, high=6.6, size=1.15, back=0.0, colour="#bdb2a8", dark="#857a74", moss=True, seed=1, crystals=None):
    """A gate of big stones over a road: a mouth of a cave, an arch. wide: from the middle to the middle of its legs, high: up to the lower side of the arch."""
    rnd = random.Random(seed)
    n = 11
    for k in range(n):
        a = math.pi * k / (n - 1)
        u = -math.cos(a) * wide * (1.0 + 0.05 * math.sin(a * 2) ** 2)
        up = max(0.2, math.sin(a) ** 0.75 * (high + size * 0.8))
        r = size * rnd.uniform(0.92, 1.2) * (1.22 if k in (0, 1, n - 2, n - 1) else 1.0)
        one = lump((r, r * 0.95, r * 2.0), colour, dark, seed * 31 + k, 7, 5, 0.10, flat=True, low=-1.5)
        if moss and 2 < k < n - 3:
            grown(one, "#8fd050", "#68b03c", 0.6, False)
        x, y, z = lane.at(s + back, u, up - r * 0.9 * (1 if 0 < k < n - 1 else 0.6))
        turn_, roll_ = lane.yaw(s), rnd.uniform(-0.2, 0.2)
        world.set(one, (x, y, z), turn_, (1.0, 1.0, 0.72), s=lane.on(s), roll=roll_, hush=True, low=lump((r, r, r * 1.6), colour, dark, k, 5, 3, 0.08, low=-1.4))
    if crystals:
        for side in (-1, 1):
            x, y, z = lane.at(s - 1.6, side * (wide + size + 1.0))
            world.set(crystal(crystals, seed + side), (x, y - 0.4, z), side * 0.5, 1.0, s=lane.on(s), hush=True)


def crystal(color="#b06cf0", seed=1, count=5, tall=3.2, kind="glow"):
    """A bunch of pointed crystals."""
    rnd = random.Random(seed)
    h = Heap()
    light, dark = mix(color, "#ffffff", 0.65), mix(color, "#3a1a70", 0.35)
    for k in range(count):
        a = TAU * k / (count - 1) if k else 0
        lean = 0.0 if k == 0 else 0.45
        r = tall * (0.17 if k == 0 else rnd.uniform(0.09, 0.13))
        long = tall * (1.0 if k == 0 else rnd.uniform(0.5, 0.75))
        d = A((math.cos(a) * lean, math.sin(a) * lean, 1.0))
        d /= np.linalg.norm(d)
        p = A((math.cos(a), math.sin(a), 0)) * (0 if k == 0 else r * 1.6)
        x = np.cross(d, (0.3, 1, 0.1))
        x /= np.linalg.norm(x)
        y = np.cross(d, x)
        v, c, f = [], [], []
        for i in range(5):
            e = [x * math.cos(TAU * q / 5) * r + y * math.sin(TAU * q / 5) * r for q in (i, i + 1)]
            base = len(v)
            v += [p + e[0] * 0.8, p + e[1] * 0.8, p + e[1] + d * long * 0.7, p + e[0] + d * long * 0.7, p + d * long]
            tone = [lin(color), light, dark, mix(color, "#ffffff", 0.3), mix(color, dark, 0.5)][i]
            c += [mix(tone, dark, 0.35)] * 2 + [tone] * 2 + [mix(tone, "#ffffff", 0.5)]
            f += [(base, base + 1, base + 2, base + 3), (base + 3, base + 2, base + 4)]
        h.faces(v, f, A(c), kind)
    return h


def rails(world, lane, a, b, sides=(-1, 1), out=0.5, step=3.0, broken=0.0, seed=1):
    """A wooden railing: posts with two poles. broken: how crooked it is (0..1)."""
    rnd = random.Random(seed)
    n = max(1, round((b - a) / step))
    for side in sides:
        h, low = Heap(), Heap()
        tops = []
        for i in range(n + 1):
            s = a + (b - a) * i / n
            u = side * (lane.half(s) + out)
            r = broken * rnd.uniform(-0.5, 0.5)
            foot, top = P(lane, s, u, -0.7), P(lane, s + r, u + side * abs(r), 1.25)
            h.pieces(rope([foot, top], [0.17, 0.15], WOOD_DARK, 2, 6, (0.3, 0.2, 1)), ball(top, (0.21, 0.21, 0.14), "#e0b070", None, 6, 3))
            tops.append((A(foot), A(top)))
        for i in range(n):
            for t in (0.62, 0.92):
                if rnd.random() < broken * 0.6:
                    continue
                p, q = (e[0] + (e[1] - e[0]) * t for e in (tops[i], tops[i + 1]))
                h.pieces(rope([p, q], [0.10, 0.10], WOOD, 2, 5, (0, 0, 1)))
        for t in (0.92,):
            low.pieces(rope([tops[0][0] * (1 - t) + tops[0][1] * t, tops[-1][0] * (1 - t) + tops[-1][1] * t], [0.12, 0.12], WOOD, 2, 3, (0, 0, 1)))
        world.set(h, (0, 0, 0), s=lane.on((a + b) / 2), hush=True, low=low)


def planks(world, lane, a, b, wide=1.15, seed=2, more=0.35, up=0.02):
    """Boards across the road."""
    rnd = random.Random(seed)
    n = round((b - a) / wide)
    for i in range(n):
        s0, s1 = a + (b - a) * i / n + 0.05, a + (b - a) * (i + 1) / n - 0.05
        tone = mix("#d9a562", "#b57c42", rnd.random())
        v, c = [], []
        for s in (s0, s1):
            for u in (-1, 0, 1):
                v.append(lane.at(s, u * (lane.half(s) + more), up + lane.rise(s)))
                c.append(tone * (0.92 if u else 1.06))
        world.floor(v, [(0, 1, 4, 3), (1, 2, 5, 4)], c)


def beams(world, lane, a, b, thick=0.8, more=0.36, step=3.0):
    """The wooden sides of a bridge below its boards."""
    for side in (-1, 1):
        h = sweep(lane, a, b, step, lambda s: [(side * (lane.half(s) + more), 0.03), (side * (lane.half(s) + more), -thick), (side * (lane.half(s) - 0.8), -thick)], lambda i, j, up: mix(WOOD, WOOD_DARK, 0.45 * (i % 2) + 0.3 * j))
        world.set(h, (0, 0, 0), s=lane.on((a + b) / 2), hush=True)


# --- people and plants ---

def stand(world, s, side, seats, wide=9.0, out=3.4, rows=3, level=None):
    """Benches of tree trunks, one higher than the other, with a roof of leaves behind. Fills seats, returns the clear place."""
    track = world.track
    x, z = track.beside(s, side, out)
    turn = track.yaw(s, side)
    y = track.at(s)[1] - 0.1
    h, low = Heap(), Heap()
    for r in range(rows):
        top = 0.75 + 0.8 * r
        depth = 1.55 * r
        h.pieces(rope([(-wide / 2, depth, top - 0.30), (wide / 2, depth, top - 0.30)], [0.42, 0.42], (WOOD, "#cc9858")[r % 2], 2, 7, (0, 1, 0)))
        for e in (-1, 1):
            h.pieces(ball((e * wide / 2, depth, top - 0.30), (0.10, 0.42, 0.42), "#f0cf98", None, 6, 4))
            h.pieces(rope([(e * wide * 0.36, depth + 0.3, -0.6), (e * wide * 0.36, depth + 0.3, top - 0.4)], [0.28, 0.28], WOOD_DARK, 2, 5, (0, 1, 0)))
        low.pieces(rope([(-wide / 2, depth, top - 0.4), (wide / 2, depth, top - 0.4)], [0.5, 0.5], WOOD, 2, 4, (0, 1, 0)))
        n = int((wide - 0.6) / 1.25)
        for i in range(n):
            a = (i - (n - 1) / 2) * 1.25 + 0.3 * (r % 2)
            px, pz = x + a * math.cos(turn) - depth * math.sin(turn), z - a * math.sin(turn) - depth * math.cos(turn)
            seats.append([round(px, 2), round(y + top + 0.08, 2), round(pz, 2), round(turn, 3)])
    back = 1.55 * rows + 0.2
    colors = ("#ff6f6f", "#ffd24a", "#58c8e8", "#ff9a4a", "#9ad64a")
    for e in (-1, 1):
        h.pieces(rope([(e * (wide / 2 + 0.5), back, -0.6), (e * (wide / 2 + 0.5), back, 5.4)], [0.2, 0.16], WOOD_DARK, 3, 6, (0, 1, 0)), ball((e * (wide / 2 + 0.5), back, 5.5), (0.42, 0.36, 0.34), beasts.BONE, None, 6, 4))
    v, c, f = [], [], []
    for i in range(9):  # little flags
        a0, a1 = (-wide / 2 - 0.4 + (wide + 0.8) * q / 9 for q in (i + 0.1, i + 0.9))
        hang = [5.1 - 0.8 * (1 - (q / (wide / 2 + 0.4)) ** 2) for q in (a0, a1)]
        v += [(a0, back, hang[0]), (a1, back, hang[1]), ((a0 + a1) / 2, back, sum(hang) / 2 - 1.0)]
        c += [lin(colors[i % 5])] * 3
        f.append((i * 3, i * 3 + 1, i * 3 + 2))
    h.faces(v, f, A(c), "paint_both")
    world.set(h, (x, y, z), turn, s=s, low=low)
    mx, mz = track.beside(s, side, out + 2.5)
    return (mx, mz, wide / 2 + 1.6)


CROWNS = (("#5cb846", "#1d6b3a"), ("#45a34a", "#17603c"), ("#7cc850", "#2c7f3c"))
GREENS = (("#6cc446", "#23793a"), ("#4fb04a", "#1a6640"), ("#93d452", "#3a8f3a"))


def spread(world, clear, level, dry, much=1.0, forest=((74, 20, 52, (5.0, 9.0), (1,)), (20, 16, 26, (3.0, 4.2), (-1,))), seed=0, crowns=CROWNS, grass=("#3f9a3c", "#9fe052")):
    """All the plants, never on a road, nor where it is wet (dry(x, z, metres) -> bool) or clear [(x, z, radius)]. forest: rows of round trees: how many, near, far, size, sides."""
    rnd = random.Random(12 + seed)
    palms = [beasts.palm(k, 9.5 + k % 3, 8 - k % 2) for k in range(4)]
    small = [beasts.palm(k + 10, 9.0, 7, 3, True) for k in range(3)]
    ferns = [beasts.fern(k, 1.7) for k in range(3)] + [beasts.fern(9, 1.6, 7, 5, "#1f7a4a", "#5fd07a")]
    broads = [beasts.broad(k, 2.0) for k in range(2)]
    bushes = [beasts.bush(k, col, dark) for k, (col, dark) in enumerate(GREENS)]
    woods = [lump((1, 1, 0.95), col, dark, 60 + k, 6, 3, 0.12) for k, (col, dark) in enumerate(crowns)]
    crown = [lump((1, 1, 0.95), col, dark, 60 + k, 8, 4, 0.16) for k, (col, dark) in enumerate(crowns)]
    taken = list(clear)

    def scatter(what, count, near, far, size, seed_, sides=(-1, 1), apart=1.2, sink=0.05, low=False):
        for x, z, r in kit.places(world, round(count * much), near, far, size, seed_ + seed, sides, clear=taken, apart=apart):
            if not dry(x, z, 1.0 + r):
                continue
            which = rnd.randrange(len(what))
            world.set(what[which], (x, level(x, z) - sink, z), rnd.uniform(0, TAU), r if what is not palms and what is not small else rnd.uniform(0.85, 1.12), tint=(rnd.uniform(0.9, 1.08), rnd.uniform(0.92, 1.05), rnd.uniform(0.85, 1.1)), low=low and low[which % len(low)])
            taken.append((x, z, r * 0.7))
    scatter(palms, 27, 3.6, 8.0, (1.9, 2.2), 21, (-1, 1, 1), 3.2, low=[beasts.palm(k, 9.5 + k % 3, 6, 3, True) for k in range(4)])
    scatter(small, 40, 14, 34, (2.2, 2.6), 22, apart=1.7, low=[beasts.palm(k + 10, 9.0, 5, 2, True) for k in range(3)])
    scatter(ferns, 46, 2.2, 6.0, (1.0, 1.5), 23, apart=1.8)
    scatter(broads, 22, 2.4, 7.0, (0.9, 1.3), 24, apart=1.8)
    scatter(bushes, 40, 5.5, 15.0, (1.2, 2.4), 25, (-1, 1, 1), 1.4, low=[lump((1.7, 0.95, 1), col, dark, 3, 6, 3) for col, dark in GREENS])
    for k, (count, near, far, size, sides) in enumerate(forest):
        scatter(crown, count, near, far, size, 26 + k, sides, 0.75 if k == 0 else 1.0, 0.6, low=woods)
    scatter([beasts.rock(k) for k in range(4)], 26, 2.2, 9.0, (0.8, 1.5), 28, apart=2.0)
    blossoms = [beasts.flower(1, "#ff8fc0"), beasts.flower(2, "#ffd84a"), beasts.flower(3, "#ffffff"), beasts.flower(4, "#c79bff")]
    blades = [tuft(6, 0.95, *grass, 50 + k, 0.09) for k in range(3)]
    scatter([beasts.mushroom(1), beasts.mushroom(2, "#f58a3c")], 16, 1.8, 4.5, (1.0, 1.9), 29, apart=1.5)
    scatter(blossoms, 80, 1.5, 5.5, (0.9, 1.4), 30, apart=1.0)
    scatter(blades, 260, 1.35, 6.0, (0.8, 1.5), 31, apart=0.6)
    return level


# --- the last lap ---

def bloom(petals="#ff6fc4", tall=5.0, seed=1):
    """A giant glowing flower."""
    rnd = random.Random(seed)
    h = Heap()
    lean = rnd.uniform(-0.5, 0.5)
    h.pieces(rope([(0, 0, -0.3), (lean * 0.3, 0, tall * 0.5), (lean, -0.2, tall)], [0.24, 0.18, 0.16], "#4fd070", 5, 5, (0, 1, 0)), kind="glow")
    for s in (-1, 1):
        h.faces([(lean * 0.2, 0, tall * 0.25), (s * 1.0, -0.3, tall * 0.48), (s * 2.1, -0.2, tall * 0.42), (s * 1.0, 0.3, tall * 0.33)], [(0, 1, 2, 3)], ["#2fae58", "#8ff08a", "#c8ffa0", "#4fd070"], "glow_both")
    n = 7
    for ring, (r, tilt, light) in enumerate(((2.3, 0.35, 0.0), (1.6, 0.8, 0.45))):
        for k in range(n):
            a = TAU * (k + 0.5 * ring) / n
            x, y = math.cos(a), math.sin(a)

            def at(q, side, up):  # round the axis that looks forward and a little up
                e = A((x * q - y * side, 0, y * q + x * side))
                return A((lean, -0.25 - up, tall)) + A((e[0], -0.35 * e[2], e[2] * 0.94))
            c = [mix(petals, "#ffffff", 0.5 + light * 0.5), mix(petals, "#ffffff", light), mix(petals, "#ffffff", light), mix(petals, "#ffffff", 0.35 + light)]
            h.faces([at(0.2, 0, 0.1), at(r * 0.6, -r * 0.30, tilt * 0.6), at(r * 0.6, r * 0.30, tilt * 0.6), at(r, 0, tilt)], [(0, 1, 3, 2)], c, "glow_both")
    h.pieces(ball((lean, -0.75, tall + 0.1), (0.62, 0.45, 0.62), "#fff27a", None, 8, 5), kind="glow")
    return h


def butterfly(color="#7ad8ff", light="#ffffff", size=1.0):
    h = Heap()
    for s in (-1, 1):
        up = 0.35
        v = [(0, 0, 0), (s * 0.55, -0.75, up * 0.9), (s * 1.15, -0.70, up * 1.5), (s * 1.05, -0.05, up * 1.3), (s * 0.35, 0.05, up * 0.4), (s * 0.85, 0.35, up * 0.9), (s * 0.60, 0.80, up * 0.6), (s * 0.12, 0.45, 0.05)]
        h.faces(v, [(0, 1, 2, 3, 4), (0, 4, 5, 6, 7)], [light, color, mix(color, "#ffffff", 0.35), color, light, color, mix(color, "#ffffff", 0.35), light], "glow_both")
    h.pieces(rope([(0, -0.55, 0.05), (0, 0.45, 0.0)], [0.09, 0.06], "#5a3a80", 3, 4), kind="glow")
    return Heap().set(h, size=size)


def flowers_late(world, name, s, side, out, level, colors=("#ff6fc4", "#ffb03c", "#9a7bff"), size=1.0):
    """Three giant flowers that open beside the road on the last lap."""
    track = world.track
    x, z = track.beside(s, side, out)
    h = Heap()
    for k, (dx, dz, q) in enumerate(((0, 0, 1.25), (3.4, 1.2, 0.9), (-3.2, 0.8, 1.0))):
        h.set(bloom(colors[k % len(colors)], 5.0 + k % 2, k), (dx, 0, -dz), 0.25 * (k - 1), q)
    turn = track.yaw(s, side) + side * 0.85  # towards those who come
    node(name, Heap().set(h, size=size), (x, level(x, z) - 0.1, z), None, turn)
    return (x, z, 6.0 * size)


def butterflies_late(world, name, places, colors=("#7ad8ff", "#ffd24a", "#ff8fd0", "#9af08a")):
    """Big glowing butterflies: places = [(x, y, z, turn, size)]; two groups that float up and down."""
    x, y, z = places[0][:3]
    home = empty(name, (x, y, z))
    for g in range(2):
        h = Heap()
        for k, (a, b, c, turn, size) in enumerate(places):
            if k % 2 == g:
                h.set(butterfly(colors[k % len(colors)]), (a - x, b - y, c - z), turn, size, tilt=0.25 * math.sin(k * 2.2), roll=0.3 * math.cos(k * 1.7))
        if h.parts:
            node("Bob%s%d" % (name, g), h, (0, 0, 0), home)


def fountain(high=34.0, seed=3, sparks=26):
    """What comes out of a volcano: arcs of lava and sparks, round (0, 0, 0) = the lake on its top."""
    rnd = random.Random(seed)
    h = Heap()
    for k in range(9):
        a = TAU * k / 9 + rnd.uniform(-0.2, 0.2)
        top, far = high * rnd.uniform(0.55, 0.95), rnd.uniform(9, 17)
        pts, m = [], 6
        for i in range(m):
            t = i / (m - 1) * 1.35
            pts.append((math.cos(a) * far * t, math.sin(a) * far * t, 4 * top * t / 1.6 * (1 - t / 1.6) - 1))
        r = rnd.uniform(0.9, 1.4)
        b = rope(pts, [r * 1.6, r * 1.3, r, r * 0.8, r * 0.2], "#ff8a2a", 7, 4)
        t = np.clip(np.hypot(b.v[:, 0], b.v[:, 1]) / (far * 1.2), 0, 1)
        h.pieces(b, kind="glow")
        v, tr, nn, c = h.parts["glow"][-1]
        h.parts["glow"][-1] = (v, tr, nn, mix("#fff08a", "#ff5a1e", t)[tr])
    h.pieces(rope([(0, 0, -2), (0, 0, high * 0.45), (0, 0, high * 0.9)], [4.0, 2.4, 0.4], "#fff3a0", 6, 7, (0, 1, 0)), kind="glow")
    for k in range(sparks):
        a, r, y = rnd.uniform(0, TAU), rnd.uniform(4, 24), rnd.uniform(0.15, 1.15) * high
        q = rnd.uniform(0.5, 1.2)
        h.pieces(ball((r * math.cos(a), r * math.sin(a), y), (q, q, q), ("#ffe45c", "#ff9a2e", "#ff6a3a")[k % 3], None, 4, 2), kind="glow")
    return h


def rainbow(radius=58.0, wide=9.0, around=36):
    """Half a ring that stands on the ground, seen from the front (-Y) and from behind."""
    h = Heap()
    colors = ("#b48cff", "#6cc8ff", "#7ff09a", "#fff07a", "#ffb35c", "#ff7f8a")
    for k, col in enumerate(colors):
        r0, r1 = (radius + wide * q / len(colors) for q in (k, k + 1))
        v = [(r * math.cos(math.pi * i / around), 0, r * math.sin(math.pi * i / around)) for r in (r0, r1) for i in range(around + 1)]
        h.faces(v, [(i, i + 1, around + 2 + i, around + 1 + i) for i in range(around)], [mix(col, "#ffffff", 0.12)] * len(v), "glow_both")
    return h
