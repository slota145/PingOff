"""What the three space worlds of the kart racing share (kart_space.py, kart_moon.py, kart_station.py): the belly of roads that float, the fork of a shortcut with its
big arrow, machines (rockets, dishes, masts, domes, rovers), stands for the fans, smiling faces, and the glowing things of the last lap.
Heaps as in kart_soft.py (Z up, front -Y), roads as in kart_road.py (track or track.cut = a lane)."""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kart_planets as planets  # noqa: E402
import kart_road as kit  # noqa: E402
import kart_valley as valley  # noqa: E402
from kart_soft import A, TAU, Heap, ball, lathe, lin, mix, node, rope, smooth, star  # noqa: E402

WHITE, SILVER, STEEL, ORANGE, CYAN, NAVY = "#f3f6ff", "#c4cde4", "#7f8bb0", "#ff9238", "#59e6ff", "#2c3563"
P = valley.P


# --- shapes ---

def block(wide, deep, high, color, top=None, low=None, at=(0, 0, 0), cham=0.18, bevel=0.14, kind="paint"):
    """A box with blunt corners that stands on at (Blender axes)."""
    color = lin(color)
    top, low = mix(color, "#ffffff", 0.3) if top is None else lin(top), color * 0.68 if low is None else lin(low)
    v, c, f = [], [], []

    def ring(w, d, q, z, tone):
        for x, y in ((w - q, -d), (w, -d + q), (w, d - q), (w - q, d), (-w + q, d), (-w, d - q), (-w, -d + q), (-w + q, -d)):
            v.append((x + at[0], y + at[1], z + at[2]))
            c.append(tone)
    w, d = wide / 2, deep / 2
    ring(w, d, cham, 0, low)
    ring(w, d, cham, high - bevel, color)
    ring(w, d, cham, high - bevel, top)
    ring(w - bevel, d - bevel, cham, high, top)
    for a in (0, 16):
        f += [(a + i, a + (i + 1) % 8, a + 8 + (i + 1) % 8, a + 8 + i) for i in range(8)]
    f.append(tuple(range(24, 32)))
    return Heap().faces(v, f, A(c), kind, flat=True, shade=0 if kind.startswith("glow") else 0.25)


def panel(points, color, kind="glow", rim=None, grow=1.22, back=0.03):
    """A flat piece through its points; rim: a bigger one of another colour behind it. The points run round it, seen from the front."""
    p = A(points)
    h = Heap().faces(p, [tuple(range(len(p)))], [color] * len(p), kind)
    if rim is not None:
        m = p.mean(0)
        n = np.cross(p[1] - p[0], p[2] - p[0])
        n /= np.linalg.norm(n)
        h.faces(m + (p - m) * grow - n * back, [tuple(range(len(p)))], [rim] * len(p), "paint_both")
    return h


def oval(at, wide, high, color, sides=12, kind="glow", rim=None):
    """A round window that looks to -Y."""
    return panel([(at[0] + wide * math.cos(TAU * i / sides), at[1], at[2] + high * math.sin(TAU * i / sides)) for i in range(sides)], color, kind, rim)


def hoop(radius, thick, colour, around=28, sides=5, kind="paint", start=0.0, end=TAU, flat=1.0):
    """An upright ring that one drives through along Y; colour: one or colour(angle)."""
    v, c, f = [], [], []
    closed = abs(end - start - TAU) < 1e-6
    n = around if closed else around + 1
    for i in range(n):
        a = start + (end - start) * i / around
        for j in range(sides):
            b = TAU * j / sides
            r = radius + thick * math.cos(b)
            v.append((r * math.cos(a), thick * flat * math.sin(b), r * math.sin(a)))
            c.append(lin(colour(a)) if callable(colour) else lin(colour))
    for i in range(around):
        for j in range(sides):
            k = (j + 1) % sides
            f.append((i * sides + j, i * sides + k, ((i + 1) % n) * sides + k, ((i + 1) % n) * sides + j))
    return Heap().faces(v, f, A(c), kind, shade=0 if kind.startswith("glow") else 0.4)


def bar(a, b, radius, color, sides=6, kind="paint"):
    d = A(b, float) - A(a, float)
    return Heap().pieces(rope([a, b], [radius, radius], color, 2, sides, (0, 0, 1) if abs(d[2]) < 0.8 * np.linalg.norm(d) else (0, 1, 0)), kind=kind)


# --- the road ---

def belly(world, section, colours, step=5.0, lanes=None):
    """What is below a road that floats. section(half) -> [(metres from the middle, height)] of the right side from its upper edge down to the middle (u = 0);
    colours(k, j, side, lane) -> colour of a piece. On the side where the shortcut begins or ends its edge hides below the road."""
    track, c = world.track, world.track.cut
    for lane in lanes or ([track] + ([c] if c else [])):
        n = round(lane.n / step)
        for k in range(n):
            v, f, col = [], [], []
            s = (lane.n * k / n, lane.n * (k + 1) / n)
            for side in (-1, 1):
                rows = []
                for q in s:
                    h = lane.half(q)
                    row = section(h)
                    hide = track.opened(q, side) if lane is track else side != c.side and not c.split_ < q < c.join_
                    if hide:
                        row = [(min(u, h - 0.8), min(y, -0.14)) for u, y in row]
                    rows.append(row)
                for j in range(len(rows[0]) - 1):
                    b = len(v)
                    for i, q in ((0, j), (1, j), (1, j + 1), (0, j + 1)):
                        u, y = rows[i][q]
                        v.append(P(lane, s[i], side * u, y))
                    f.append((b, b + 1, b + 2, b + 3) if side > 0 else (b + 3, b + 2, b + 1, b))
                    col.append(lin(colours(k, j, side, lane)))
            world.set(Heap().faces(v, f, A(col), "paint_both", flat=True), (0, 0, 0), s=lane.on(s[0]), hush=True)


def spans(lane, long, skip):
    """Like kit._spans, but a piece that only reaches into a gap is cut there instead of left out, so that walls end exactly where they should."""
    n = round(lane.n / long)
    n -= n % 2
    out = []
    for k in range(n):
        rest = [(lane.n * k / n, lane.n * (k + 1) / n)]
        for f, t in skip:
            rest = [q for a, b in rest for q in ((a, min(b, f)), (max(a, t), b)) if q[1] - q[0] > 0.02]
        out += [(a, b, k) for a, b in rest if b - a > 0.5]
    return out


def fork(world, sign_colors=("#8a5cf0", "#ffe45c"), cushions=("#ff7ac0", "#ffffff", "#59e6ff"), plate="#cfd6f0", level=None, room=2.8, size=1.0):
    """The tips between the two roads: a plate, soft rings behind the walls, and over the first one a big glowing arrow into the shortcut."""
    track, c = world.track, world.track.cut
    height = level or track.level
    if plate:
        for end in ("split", "join"):
            way = np.arange(c.split_ - 14, c.n / 2, 1.0) if end == "split" else np.arange(c.join_ + 14, c.n / 2, -1.0)
            row = []
            for m in way:
                x, y, z = c.at(m, -c.side * (c.half(m) + 0.2), -0.09)
                d = np.hypot(track.xz[:, 0] - x, track.xz[:, 1] - z) - track.half_
                i = int(d.argmin())
                a = track.at(i, c.side * (track.half(i) + 0.2), -0.09)
                row.append(((x, -z, y), (a[0], -a[2], a[1])))
                if d[i] > 5 and c.split_ < m < c.join_:
                    break
            v = [q for r in row for q in r]
            n = len(row)
            f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)]
            down = len(v)
            v += [(x, y, z - 0.8) for x, y, z in row[-1]]
            f.append((down - 2, down - 1, down + 1, down))
            world.set(Heap().faces(v, f, [plate] * (n - 1) + [mix(plate, "#4a4a90", 0.4)], "paint_both", flat=True), (0, 0, 0), s=c.split if end == "split" else c.join, hush=True)
    for end in ("split", "join"):
        x, z, m = valley.between(track, 2.4, end)
        h = Heap()
        for k, col in enumerate(cushions):
            h.pieces(ball((0, 0, 0.32 + 0.56 * k), (1.0 - 0.1 * k, 1.0 - 0.1 * k, 0.36), col, None, 10, 4))
        world.set(h, (x, height(x, z) - 0.1, z), s=c.on(m), hush=True)
    x, z, m = valley.between(track, room)
    h = Heap()
    for q in (-0.8, 0.8):
        h.set(bar((q, 0.1, -0.4), (q, 0.1, 4.2), 0.16, STEEL))
    outline = [(-2.6, 0.62), (0.2, 0.62), (0.2, 1.5), (2.5, 0), (0.2, -1.5), (0.2, -0.62), (-2.6, -0.62)]
    for big, col, front, kind in ((1.34, "#ffffff", 0.12, "glow_both"), (1.18, sign_colors[0], 0.0, "glow_both"), (0.86, sign_colors[1], -0.12, "glow_both")):
        h.faces([(a * big * c.side, front, 5.2 + b * big) for a, b in outline], [(0, 1, 5, 6), (2, 3, 4)], [col] * 7, kind)
    way = track.way(c.start + 8)
    world.set(Heap().set(h, size=size), (x, height(x, z) - 0.1, z), math.atan2(-way[0], -way[1]), s=c.on(m), hush=True)
    return x, z, m


def halo(lane, s, u, h, base, light, much=0.5):
    """The colour of a dark road next to its glowing edge; no glow where another road begins or ends."""
    if lane.closed:
        if lane.opened(s, 1 if u > 0 else -1):
            return lin(base)
    elif (u > 0) != (lane.side > 0) and not lane.split_ < s < lane.join_:
        return lin(base)
    return mix(base, light, much * float(smooth(0.72, 1.0, abs(u) / h)))


def neon(world, lane, off, wide, color, on=0.0, free=0.0, step=3.0, start=None, end=None, up=0.03, shine=True):
    """A line that glows on the road. off: metres right of the middle, or ("edge", metres inside of both edges); on, free: painted and free metres. None on ramps and where the shortcut opens. shine=False: plain paint."""
    a, b = (0.0 if start is None else start), (lane.n if end is None else end)
    long = on + free if on else step
    n = round((b - a) / long)
    sides = (-1, 1) if isinstance(off, tuple) else (1,)
    for side in sides:
        bags = [([], []) for _ in range(world.pieces)]
        for k in range(n):
            s0 = a + (b - a) * k / n
            s1 = s0 + (on or (b - a) / n)
            if lane.rise(s0) > 0.02 or lane.rise(s1) > 0.02 or lane.rise((s0 + s1) / 2) > 0.02:
                continue
            if isinstance(off, tuple):
                if lane.closed and (lane.opened(s0, side) or lane.opened(s1, side)) or not lane.closed and side != lane.side and not lane.split_ < s0 < lane.join_ - 2:
                    continue
            v, f = bags[world.piece(lane.on((s0 + s1) / 2))]
            m = len(v)
            for s in (s0, s1):
                u = side * (lane.half(s) - off[1]) if isinstance(off, tuple) else off
                v += [P(lane, s, u - wide / 2, up), P(lane, s, u + wide / 2, up)]
            f.append((m, m + 1, m + 3, m + 2))
        for k, (v, f) in enumerate(bags):
            if f and not shine:
                world.floor([(x, z, -y) for x, y, z in v], f, [color] * len(v))
            elif f:
                world.set(Heap().faces(v, f, [color] * len(v), "glow_both"), (0, 0, 0), s=(k + 0.5) * world.track.n / world.pieces, hush=True)


def striped_ramps(world, a="#f4503f", b="#ffffff"):
    """Red and white stripes across all ramps."""
    for lane in (world.track, world.track.cut):
        for r in lane.ramps:
            n, long = 8, lane.ramp[0]
            for i in range(1, n):
                s = [r - long * (1 - (i + q) / n) for q in (0, 1)]
                up = [lane.ramp[1] * ((i + q) / n) ** 1.6 + 0.045 for q in (0, 1)]
                v = [lane.at(s[q], u * (lane.half(s[q]) - 0.02), up[q] + lane.sink(s[q])) for q in (0, 1) for u in (-1, 0, 1)]
                world.floor(v, [(0, 1, 4, 3), (1, 2, 5, 4)], [a if i % 2 else b] * 6)


def light_gate(world, lane, s, color=CYAN, body=WHITE, radius=None):
    """A white half ring over the road with a glowing one inside."""
    r = radius or lane.half(s) + 2.2
    h = Heap()
    for k in range(8):
        a, b = math.pi * (k / 8 - 0.0), math.pi * (k + 1) / 8
        h.set(hoop(r, 0.55, ORANGE if k in (1, 6) else body, 4, 5, "paint", a, b, 1.3))
    h.set(hoop(r - 0.55, 0.14, color, 26, 4, "glow", 0, math.pi))
    low = hoop(r, 0.5, body, 12, 4, "paint", 0, math.pi)
    for side in (-1, 1):
        h.set(block(1.9, 2.4, 1.5, SILVER, WHITE, None, (side * r, 0, -0.5), 0.3))
    x, y, z = lane.at(s)
    world.set(h, (x, y - 0.1, z), lane.yaw(s) + math.pi, s=lane.on(s), hush=True, low=low)


# --- machines ---

def rocket(flame=False):
    """A standing rocket like a toy, 1 high up to its tip (scale it), white with a red nose, red fins and a round blue window; front -Y."""
    red, white = "#f2483c", "#f6f8ff"
    prof = [(0.10, 0.10), (0.150, 0.16), (0.195, 0.34), (0.20, 0.48), (0.178, 0.64), (0.172, 0.665), (0.12, 0.81), (0.055, 0.92), (0.0, 1.0)]
    h = Heap()
    h.set(lathe([(0.075, 0.05), (0.105, 0.10)], [STEEL, SILVER], 12)).set(lathe(prof[:5], [SILVER, "#e2e8fa", white, white, white], 14)).set(lathe([(0.183, 0.625), (0.188, 0.645), (0.176, 0.668)], ["#ffc83c"] * 3, 14))
    h.set(lathe(prof[5:], [red, red, "#ff6a5a", "#ff8a78"], 14))
    for k in range(4):
        a = TAU * k / 4 + TAU / 8
        x, y = math.cos(a), math.sin(a)
        side = A((-y, x, 0)) * 0.018
        pts = [A((x * 0.17, y * 0.17, 0.33)), A((x * 0.33, y * 0.33, 0.13)), A((x * 0.34, y * 0.34, 0.0)), A((x * 0.27, y * 0.27, 0.03)), A((x * 0.12, y * 0.12, 0.13))]
        v = [p + side for p in pts] + [p - side for p in pts]
        h.faces(v, [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (0, 5, 6, 1), (1, 6, 7, 2), (2, 7, 8, 3)], [red, red, "#ff6a5a", red, "#b8332c"], "paint_both", flat=True)
    for q, col, r in ((-0.012, SILVER, 0.085), (-0.030, "#2f86d8", 0.064), (-0.036, "#7fd4ff", 0.045)):
        h.pieces(ball((0, -0.176 + q * 0.4, 0.47), (r, 0.03 - q * 0.3, r), col, None, 12, 4))
    h.pieces(ball((-0.02, -0.215, 0.49), (0.014, 0.008, 0.014), "#ffffff", None, 6, 3))
    if flame:
        for r, long, col, end in ((0.10, 0.42, "#ff8a2c", "#ff5a4a"), (0.07, 0.28, "#ffe45c", "#ffb03c")):
            h.set(lathe([(0.0, 0.05 - long), (r, 0.05 - long * 0.35), (r * 0.8, 0.06)], [end, col, col], 9, kind="glow"))
    return h


def pad(radius=1.0, sides=12):
    """What a rocket stands on; radius 1, its top at 0."""
    h = lathe([(0.55, -0.55), (0.92, -0.32), (1.0, -0.22), (1.0, -0.06), (0.95, 0.0)], [STEEL, SILVER, ORANGE, ORANGE, WHITE], sides)
    ring = [(r * math.cos(TAU * i / sides), r * math.sin(TAU * i / sides), 0.0) for r in (0.95, 0.72, 0.60, 0.0001) for i in range(sides)]
    f, c = [], []
    for k, col in enumerate((WHITE, "#ff6a5a", "#dfe5f6")):
        for i in range(sides):
            j = (i + 1) % sides
            f.append((k * sides + i, k * sides + j, (k + 1) * sides + j, (k + 1) * sides + i))
            c.append(col)
    return h.faces(ring, f, c, flat=True).set(h, size=radius) if radius != 1.0 else h.faces(ring, f, c, flat=True)


def dish(foot=1.0, color=WHITE):
    """A radar dish about 2.6 high, looking up to -Y; radius of the bowl 1.2."""
    h = Heap()
    h.set(lathe([(0.62, -0.3), (0.62, 0.14), (0.42, 0.3), (0.30, 0.34), (0.20, 1.0 * foot), (0.24, 1.15 * foot)], [STEEL, SILVER, SILVER, STEEL, SILVER, WHITE], 10))
    bowl = lathe([(0.0, 0.0), (0.45, 0.07), (0.85, 0.26), (1.2, 0.58), (1.26, 0.58), (0.80, 0.10), (0.0, -0.14)],
                 ["#b9c6e6", "#cfd9f0", "#e6ecfa", color, "#ffffff", STEEL, STEEL], 14, kind="paint_both")
    for k in range(3):
        a = TAU * k / 3 + 0.5
        bowl.set(bar((0.75 * math.cos(a), 0.75 * math.sin(a), 0.22), (0, 0, 1.12), 0.028, STEEL, 4))
    bowl.pieces(ball((0, 0, 1.16), (0.15, 0.15, 0.15), "#ffb03c", None, 8, 5), kind="glow")
    return h.set(bowl, (0, 1.18 * foot + 0.12, 0), tilt=0.75)


def mast(high=9.0, waves=True, tip="#ffb03c"):
    """A radio mast of thin bars with a glowing ball on top."""
    h = Heap()
    legs = 3
    rows = 3
    at = lambda k, z: ((1 - z * 0.86) * high * 0.13 * math.cos(TAU * k / legs + 0.5), (1 - z * 0.86) * high * 0.13 * math.sin(TAU * k / legs + 0.5), z * high)  # noqa: E731
    for k in range(legs):
        h.set(bar(at(k, -0.05), at(k, 1.0), 0.09, "#9aa6c8", 4))
        for r in range(rows):
            h.set(bar(at(k, r / rows), at(k + 1, (r + 1) / rows), 0.05, SILVER, 3))
            h.set(bar(at(k, (r + 1) / rows), at(k + 1, (r + 1) / rows), 0.05, "#ff7a5a" if r % 2 else WHITE, 3))
    h.pieces(ball((0, 0, high + 0.35), (0.42, 0.42, 0.42), tip, None, 9, 6), kind="glow")
    if waves:
        for r in (1.0, 1.6):
            for m in (0, math.pi):
                h.set(hoop(r, 0.09, mix(tip, "#ffffff", 0.25), 6, 4, "glow", m - 0.65, m + 0.65), (0, high + 0.35, 0))
    return h


def dome_far():
    return lathe([(1.02, -0.2), (0.98, 0.42), (0.80, 0.50), (0.70, 0.86), (0.40, 1.12), (0.0, 1.21)], [SILVER, WHITE, "#e8fbff", "#e8fbff", "#e8fbff", "#e8fbff"], 9)


def dish_far(foot=1.0):
    h = lathe([(0.5, -0.3), (0.3, 0.34), (0.2, 1.1 * foot)], [SILVER, SILVER, WHITE], 5)
    return h.set(lathe([(0.0, -0.1), (0.7, 0.10), (1.24, 0.56)], [STEEL, "#e6ecfa", WHITE], 8, kind="paint_both"), (0, 1.18 * foot + 0.12, 0), tilt=0.75)


def rocket_far():
    red, white = "#f2483c", "#f6f8ff"
    h = lathe([(0.10, 0.08), (0.2, 0.42), (0.172, 0.66), (0.172, 0.66), (0.10, 0.85), (0.0, 1.0)], [SILVER, white, white, red, red, "#ff8a78"], 8)
    for k in range(4):
        a = TAU * k / 4 + TAU / 8
        x, y = math.cos(a), math.sin(a)
        h.faces([(x * 0.17, y * 0.17, 0.33), (x * 0.33, y * 0.33, 0.13), (x * 0.34, y * 0.34, 0.0), (x * 0.12, y * 0.12, 0.13)], [(0, 1, 2, 3)], [red] * 4, "paint_both")
    return h


def rover_far(color=ORANGE):
    h = block(1.35, 2.3, 0.6, WHITE, at=(0, 0, 0.5), cham=0.3).set(block(1.1, 1.0, 0.5, color, at=(0, 0.45, 1.05), cham=0.22))
    for x in (-1, 1):
        h.set(block(0.34, 2.7, 0.8, "#4a5272", at=(x * 0.92, 0, 0.02), cham=0.1, bevel=0.2))
    return h


def dome(open_=True):
    """A white base with a dome of blue glass, radius 1, its door at -Y, with an orange pipe."""
    h = lathe([(1.02, -0.2), (1.02, 0.10), (0.98, 0.42), (0.90, 0.50), (0.80, 0.52)], [STEEL, SILVER, WHITE, "#ffffff", SILVER], 20)
    v, c, f = [], [], []
    rows, n = 4, 15
    for k in range(rows + 1):
        b = math.pi / 2 * k / rows
        for i in range(n):
            a = TAU * (i + 0.5 * k) / n
            v.append((0.80 * math.cos(b) * math.cos(a), 0.80 * math.cos(b) * math.sin(a), 0.50 + 0.72 * math.sin(b)))
    for k in range(rows):
        for i in range(n):
            j = (i + 1) % n
            f += [(k * n + i, k * n + j, (k + 1) * n + i), (k * n + j, (k + 1) * n + j, (k + 1) * n + i)]
    for q, one in enumerate(f):
        p = A([v[i] for i in one])
        m = p.mean(0)
        light = 0.35 + 0.35 * math.sin(m[0] * 5 + m[2] * 6 + 1) + (0.15 if q % 5 == 0 else 0)
        h.faces(p * 1.0, [(0, 1, 2)], ["#e8fbff"] * 3, "paint", normals=(p - A((0, 0, 0.5))) / 0.8)
        h.faces(m + (p - m) * 0.84 + (m - A((0, 0, 0.5))) * 0.012, [(0, 1, 2)], [mix("#3fb4e8", "#b8f4ff", light + 0.25 * (i % 2)) for i in range(3)], "glow")
    if open_:
        h.pieces(ball((0, -0.98, 0.0), (0.34, 0.22, 0.50), WHITE, None, 14, 6))
        h.set(oval((0, -1.205, 0.13), 0.20, 0.24, "#ffe08a", 12, rim="#ff9238"))
    for a in (0.55, 1.05, 2.1, 2.6, 3.7, 4.2, 5.2, 5.7):
        w = oval((0, -1.005, 0.22), 0.10, 0.075, "#ffd87a" if int(a * 10) % 2 else "#8ff0ff", 8, rim=STEEL)
        if open_ and abs((a + math.pi) % TAU - math.pi) < 0.5:
            continue
        h.set(w, turn=a)
    h.pieces(rope([(0.75, -0.62, 0.40), (0.92, -0.74, 0.42), (1.02, -0.84, 0.30), (1.03, -0.86, -0.1)], [0.075, 0.075], ORANGE, 7, 7, (0, 0, 1)))
    return h


def rover(color=ORANGE):
    """A friendly little moon car, 2.6 long, drives to -Y; its eyes are two lamps."""
    h = Heap()
    for x in (-1, 1):
        for y in (-0.95, 0.0, 0.95):
            wheel = lathe([(0.12, -0.17), (0.40, -0.17), (0.44, 0.0), (0.40, 0.17), (0.12, 0.17)], [SILVER, "#4a5272", "#5a648a", "#4a5272", SILVER], 10)
            h.set(wheel, (x * 0.92, 0.42, -y), roll=math.pi / 2)
        h.set(bar((x * 0.72, -0.95, 0.5), (x * 0.72, 0.95, 0.5), 0.07, STEEL, 4))
    h.set(block(1.35, 2.3, 0.55, WHITE, at=(0, 0, 0.55), cham=0.3)).set(block(1.1, 1.0, 0.5, color, at=(0, 0.45, 1.05), cham=0.22))
    h.set(block(0.7, 0.5, 0.42, WHITE, at=(0, -0.62, 1.62), cham=0.14)).set(bar((0, -0.6, 1.05), (0, -0.6, 1.7), 0.09, STEEL, 5))
    for x in (-0.18, 0.18):
        h.pieces(ball((x, -0.86, 1.85), (0.17, 0.10, 0.17), NAVY, None, 8, 4)).pieces(ball((x, -0.93, 1.87), (0.10, 0.06, 0.10), "#9ff4ff", None, 7, 4), kind="glow")
    h.set(dish(0.6), (0.3, 1.5, -0.55), 0.6, 0.42)
    return h


def solar(cells=3, wide=3.2, high=2.3, way=1):
    """A wing of blue solar cells along +X (way 1) or -X (way -1), from its joint at the origin; it looks up to -Y."""
    h = bar((0, 0, 0), (way * (1.0 + (wide + 0.2) * cells), 0, 0), 0.10, SILVER, 4)
    for k in range(cells):
        x = 0.9 + (wide + 0.2) * k
        s = lambda a, b, d=0.0: (way * (x + wide * a), (high * (b - 0.5)) * 0.55 - 0.12 - d * 0.8, high * (b - 0.5) * 0.83 + 0.10 - d * 0.0)  # noqa: E731
        h.faces([s(-0.03, -0.04), s(1.03, -0.04), s(1.03, 1.04), s(-0.03, 1.04)], [(0, 1, 2, 3)], [WHITE] * 4, "paint_both")
        for i in range(3):
            for j in range(2):
                a0, a1, b0, b1 = (i + 0.06) / 3, (i + 0.94) / 3, (j + 0.05) / 2, (j + 0.95) / 2
                h.faces([s(a0, b0, 0.05), s(a1, b0, 0.05), s(a1, b1, 0.05), s(a0, b1, 0.05)], [(0, 1, 2, 3)], ["#2550b8", "#3a74e0", "#7fb8ff", "#3a74e0"], "paint_both")
    return h


def module(long=10.0, radius=2.4, bands=2, window="#8ff0ff"):
    """A white room of a station along X with orange rings and round windows on both sides."""
    e = long / 2
    prof = [(0.0, -e - 0.55), (radius * 0.45, -e - 0.5), (radius * 0.86, -e), (radius, -e + 0.6)]
    cols = [ORANGE, STEEL, SILVER, WHITE]
    for k in range(bands):
        z = -e + long * (k + 1) / (bands + 1)
        prof += [(radius, z - 0.45), (radius * 1.06, z - 0.40), (radius * 1.06, z + 0.40), (radius, z + 0.45)]
        cols += [WHITE, ORANGE, ORANGE, WHITE]
    prof += [(radius, e - 0.6), (radius * 0.86, e), (radius * 0.45, e + 0.5), (0.0, e + 0.55)]
    cols += [WHITE, SILVER, STEEL, ORANGE]
    h = Heap().set(lathe(prof, cols, 11), roll=math.pi / 2)
    for k in range(bands + 1):
        x = -e + long * (k + 0.5) / (bands + 1)
        for side in (0, math.pi):
            h.set(oval((x if not side else -x, -radius * 1.015, 0.1), radius * 0.30, radius * 0.30, window, 8, rim=STEEL), turn=side)
    return h


def flag(high=4.2, cloth="#38c6ea", fish="#ffb03c"):
    """A flag with a fish on it, both sides."""
    h = bar((0, 0, -0.3), (0, 0, high), 0.08, WHITE, 5)
    h.pieces(ball((0, 0, high + 0.08), (0.17, 0.17, 0.17), "#ffd257", None, 7, 4))
    n, wide, tall = 5, 2.3, 1.45
    wave = lambda x: 0.14 * math.sin(x * 2.9)  # noqa: E731
    v = [(wide * i / n + 0.06, wave(wide * i / n), high - 0.15 - tall * j) for i in range(n + 1) for j in (0, 1)]
    h.faces(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], [cloth] * len(v), "paint_both")
    pts = [(0.45, 0.0), (0.75, 0.28), (1.10, 0.34), (1.45, 0.16), (1.62, 0.04), (1.95, 0.30), (1.95, -0.30), (1.62, -0.04), (1.45, -0.16), (1.10, -0.34), (0.75, -0.28)]
    for side in (-1, 1):
        at = lambda x, z: (x + 0.06, wave(x) + side * 0.03, high - 0.15 - tall / 2 + z)  # noqa: E731
        h.faces([at(*p) for p in pts], [(0, 1, 10), (1, 2, 9, 10), (2, 3, 8, 9), (3, 4, 7, 8), (4, 5, 6, 7)], [fish] * 11, "paint_both")
        h.faces([(x, y + side * 0.012, z) for x, y, z in (at(0.70, 0.12), at(0.80, 0.12), at(0.80, 0.02), at(0.70, 0.02))], [(0, 1, 2, 3)], [NAVY] * 4, "paint_both")
    return h


def lamp(color="#ffe07a", high=3.6):
    h = bar((0, 0, -0.4), (0, 0, high), 0.10, STEEL, 5)
    h.set(lathe([(0.34, -0.1), (0.34, 0.18), (0.16, 0.34)], [NAVY, STEEL, STEEL], 6))
    h.pieces(ball((0, 0, high + 0.2), (0.36, 0.36, 0.36), color, None, 7, 4), kind="glow")
    return h


def hut(color=ORANGE):
    """A small house like a tin lying on its side: radius 1.6, 4 long, its door at -Y."""
    h = Heap().set(module(4.2, 1.7, 1), (0, 1.0, 0), math.pi / 2)
    return h


def stand(world, s, side, seats, wide=11.0, out=3.6, rows=3, colors=("#ff7ac0", "#ffd84a", "#59d8ff"), base=None, floating=True):
    """White steps for the fans, with a glowing arch of stars behind them; fills seats, returns the clear place."""
    track = world.track
    x, z = track.beside(s, side, out)
    turn = track.yaw(s, side)
    y = (track.at(s)[1] if base is None else base(x, z)) - 0.05
    h, low = Heap(), Heap()
    for r in range(rows):
        top, deep = 0.55 + 0.85 * r, 1.6 * r
        one = block(wide, 1.62, top + 0.45, WHITE, colors[r % len(colors)], SILVER, (0, deep, -0.45), 0.2, 0.12)
        h.set(one)
        low.set(one)
        n = int((wide - 0.8) / 1.35)
        for i in range(n):
            a = (i - (n - 1) / 2) * 1.35 + 0.3 * (r % 2)
            seats.append([round(x + a * math.cos(turn) + deep * -math.sin(turn), 2), round(y + top + 0.02, 2), round(z - a * math.sin(turn) - deep * math.cos(turn), 2), round(turn, 3)])
        for e in (-1, 1):
            h.set(oval((e * (wide / 2 - 0.6), deep - 0.83, top - 0.28), 0.2, 0.14, CYAN, 6))
    back = 1.6 * rows - 0.3
    for e in (-1, 1):
        h.set(bar((e * (wide / 2 + 0.2), back, -0.5), (e * (wide / 2 + 0.2), back, 4.6), 0.15, SILVER))
    arc = [((wide / 2 + 0.2) * math.cos(a), back, 4.6 + 1.8 * math.sin(a)) for a in np.linspace(math.pi, 0, 9)]
    h.pieces(rope(arc, [0.17, 0.17], "#ffe45c", 11, 5, (0, 1, 0)), kind="glow")
    for k, a in enumerate(np.linspace(math.pi, 0, 5)):
        h.set(star(0.75 if k != 2 else 1.1, ("#ffc42e", "#ff9fd8", "#ffe27a")[k % 3], "#fff6c8"), ((wide / 2 + 0.2) * math.cos(a), 4.6 + 1.8 * math.sin(a), -back + 0.15))
    if floating:
        d = 1.6 * (rows - 1) / 2
        h.set(lathe([(0.4, -2.6), (1.4, -2.0), (2.4, -0.9), (2.6, -0.44)], ["#ffb03c", STEEL, SILVER, WHITE], 10), (0, 0, -d))
        h.pieces(ball((0, d, -2.7), (0.9, 0.9, 0.5), "#ffd27a", None, 8, 5), kind="glow")
        for e in (-1, 1):
            h.set(bar((e * wide * 0.3, -0.7, -0.5), (e * wide * 0.3, -out - 0.3, -0.9), 0.28, STEEL, 6))
    world.set(h, (x, y, z), turn, s=s, low=low)
    mx, mz = track.beside(s, side, out + 2.2)
    return mx, mz, wide / 2 + 1.8


# --- faces ---

def smile(lon=0.0, lat=0.0, size=1.0, eyes="#2a1c50", cheeks="#ff8f8a", up=0.012):
    """A friendly face for a ball of radius 1; lon 0 = it looks to -Y. All of it glows."""
    d = A((math.sin(lon) * math.cos(lat), -math.cos(lon) * math.cos(lat), math.sin(lat)))
    right = A((math.cos(lon), math.sin(lon), 0))
    high = np.cross(right, d)
    high = high if high[2] > 0 else -high

    def at(a, b, more=0.0):
        p = d + right * a * size + high * b * size
        return p / np.linalg.norm(p) * (1 + up + more)
    h = Heap()

    def spot(x, y, rx, ry, color, more=0.0, sides=14):
        h.faces([at(x, y, more)] + [at(x + rx * math.cos(TAU * i / sides), y + ry * math.sin(TAU * i / sides), more) for i in range(sides)], [(0, 1 + i, 1 + (i + 1) % sides) for i in range(sides)], [color] * (sides + 1), "glow_both")
    for s in (-1, 1):
        spot(s * 0.33, 0.10, 0.115, 0.165, eyes)
        spot(s * 0.33 - 0.035, 0.165, 0.045, 0.055, "#ffffff", 0.006, 8)
        spot(s * 0.33 + 0.045, 0.04, 0.022, 0.028, "#cfc0ff", 0.006, 6)
        spot(s * 0.55, -0.12, 0.13, 0.085, cheeks)
    n, v = 10, []
    for i in range(n + 1):
        a = math.pi * (1.14 + 0.72 * i / n)
        w = 0.030 * (0.55 + 0.45 * math.sin(math.pi * i / n))
        for q in (-w, w):
            v.append(at((0.19 + q) * math.cos(a), -0.02 + (0.19 + q) * math.sin(a), 0.003))
    h.faces(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], [eyes] * len(v), "glow_both")
    return h


# --- the last lap ---

def late_comets(name, at, count=7, seed=2, size=2.6, turn=0.6, spread_=(46, 22, 30)):
    """A shower of glowing comets that hangs in the sky round at (Godot axes)."""
    rnd = random.Random(seed)
    h = Heap()
    for k in range(count):
        p = (rnd.uniform(-1, 1) * spread_[0], ((k + 0.5) / count * 2 - 1) * spread_[1], rnd.uniform(-1, 1) * spread_[2])
        q = size * rnd.uniform(0.7, 1.35)
        h.set(planets.comet(), p, turn, q, tilt=0.5)
        h.set(star(1.5, "#fff3a0", "#ffffff"), p, turn, q)
    return node(name, h, at)


def late_ring(name, lane, s, radius=11.5, count=11, size=1.35, up=0.0):
    """Big glowing stars in a half ring over the road."""
    h = Heap()
    colors = (("#ffc42e", "#fff6c0"), ("#ff8fd0", "#ffe6f6"), ("#59e0ff", "#e6fcff"), ("#9af08a", "#f0ffe6"))
    for k in range(count):
        a = math.pi * k / (count - 1)
        h.set(star(size * (1.35 if k == count // 2 else 1.0), *colors[k % 4]), (radius * math.cos(a), radius * math.sin(a) + 0.4, 0), roll=0.25 * math.cos(a))
        if k < count - 1:
            b = a + math.pi / (count - 1) / 2
            h.pieces(ball((radius * math.cos(b), 0, radius * math.sin(b) + 0.4), (0.34, 0.34, 0.34), "#ffffff", None, 6, 4), kind="glow")
    x, y, z = lane.at(s, 0, up)
    return node(name, h, (x, y, z), None, lane.yaw(s) + math.pi)


def burst(color, light, rays=14, size=8.0, seed=1):
    """One flower of a firework, all round."""
    rnd = random.Random(seed)
    h = Heap()
    for k in range(rays):
        z = 1 - 2 * (k + 0.5) / rays
        a = k * 2.39996
        d = A((math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z))
        r = size * rnd.uniform(0.85, 1.1)
        x = np.cross(d, (0.2, 0.3, 1))
        x /= np.linalg.norm(x)
        y = np.cross(d, x)
        w = size * 0.055
        v = [d * r * 0.22, d * r * 0.8 + x * w, d * r * 0.8 - x * w * 0.5 + y * w * 0.87, d * r * 0.8 - x * w * 0.5 - y * w * 0.87]
        h.faces(v, [(0, 1, 2), (0, 2, 3), (0, 3, 1)], [light, color, color, color], "glow_both")
        h.pieces(ball(d * r, (size * 0.095,) * 3, light if k % 2 else color, None, 6, 4), kind="glow")
    return h


def late_fireworks(name, at, places=((0, 0, 0, 17), (12, 14, -32, 14), (-8, 12, 32, 15), (4, 36, 6, 14)), seed=1):
    colors = (("#ff7ac0", "#ffe0f2"), ("#ffd84a", "#fffbe0"), ("#59e6ff", "#e8fdff"), ("#9af08a", "#f2ffe8"), ("#b98cff", "#f0e4ff"))
    h = Heap()
    for k, (x, y, z, r) in enumerate(places):
        h.set(burst(*colors[(k + seed) % 5], 14, r, seed + k), (x, y, z))
    return node(name, h, at)


def late_moon(name, at, size, look_at, color=("#fff0b8", "#fff8dc", "#ffe9a0", "#fff6cc")):
    """A round smiling moon that grows from its lower end."""
    h = Heap().set(planets.planet(planets.bands(list(color), 0.2, 2), 22, 14))
    h.paint(lambda v, n, c: c * mix("#ffcf9a", "#ffffff", smooth(-0.8, 0.5, n @ A((0.2, -0.6, 0.75)))))
    h.set(smile(size=1.05, eyes="#6a3a2a", cheeks="#ff9f7a", lat=0.05))
    for lon, lat, r in ((-0.95, 0.55, 0.15), (0.85, 0.72, 0.19), (0.15, 0.85, 0.11), (1.05, -0.35, 0.16), (-0.9, -0.5, 0.20), (0.25, -0.72, 0.15), (-1.3, 0.05, 0.11)):  # round holes
        d = A((math.sin(lon) * math.cos(lat), -math.cos(lon) * math.cos(lat), math.sin(lat)))
        x = np.cross(d, (0, 0, 1.0))
        x /= np.linalg.norm(x)
        y = np.cross(x, d)
        for q, col, up in ((1.0, "#f3d68a", 1.008), (0.74, "#e6bf74", 1.012)):
            p = [d + (x * math.cos(TAU * i / 12) + y * math.sin(TAU * i / 12)) * r * q for i in range(12)]
            p = [e / np.linalg.norm(e) * up for e in p]
            h.faces([d * up] + p, [(0, 1 + i, 1 + (i + 1) % 12) for i in range(12)], [col] * 13, "glow_both")
    for k in range(10):  # a ring of little stars round it
        a = TAU * k / 10
        h.set(star(0.10 if k % 2 else 0.14, *(("#ffc42e", "#fff6c0"), ("#8fe8ff", "#ffffff"))[k % 2]), (1.32 * math.cos(a), 1.32 * math.sin(a), 0))
    turn = math.atan2(look_at[0] - at[0], look_at[1] - at[2])
    return node(name, Heap().set(h, (0, size * 1.1, 0), size=size), at, None, turn)
