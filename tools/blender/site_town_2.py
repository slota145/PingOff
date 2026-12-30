"""More new buildings of the penguin town (docs/references/site_town_2.jpg): assets/models/site/t_{fire,windmill,lighthouse,castle,rocket,cupcake}.glb.
A crane puts them together: nodes Part0 (the lowest) .. Part4, each with its origin in the middle of its bottom, standing where it belongs. The sails of the
windmill are SpinSails with the origin at the hub, turning round Blender's Y axis. The front is -Y, a door is 1.9 m high.
Usage: tools/blender/build.sh "site_town_2.py [id ...]" and then "site_break.py [id ...]" """
import math
import os
import sys

from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_clay import SNOW, SNOW_LOW, TAU, Clay, arch, build, made, mix, rect, smooth  # noqa: E402
from site_town import BACK, CREAM, CREAM_LIGHT, FRONT, GLASS, GLASS_LIGHT, GOLD, GOLD_DARK, GOLD_LIGHT, LEFT, RIGHT, WOOD, WOOD_DARK, WOOD_LIGHT, bunting, lay, pane, ring_frame, round_window, sun  # noqa: E402,F401

EXTRA = {}
UP = Vector((0, 0, 1))
RED, RED_DARK, RED_LIGHT = "#e95347", "#bd3834", "#f8796a"
YELLOW, YELLOW_DARK, YELLOW_LIGHT = "#f5bf4c", "#d2932c", "#ffdc85"
WALL, WALL_DARK, WALL_LIGHT = "#fbf3e2", "#e6d5b8", "#fffaf0"
ROCK, ROCK_DARK, ROCK_LIGHT = "#b9b2aa", "#8f877f", "#d6d0c8"
FLAGS = ("#ffc23c", "#3fb8a6", "#ff7f8f", "#5aa9e6")


class Parts:
    """Collects the parts of a building; heights go into things.json."""

    def __init__(self, id_, size=1.0):
        self.id, self.size, self.heights = id_, size, []

    def add(self, clay, z, x=0.0, y=0.0):
        k = self.size
        clay.faces = [([p * k for p in f[0]], *f[1:]) for f in clay.faces]
        x, y, z = x * k, y * k, z * k
        part = made("Part%d" % len(self.heights), [clay.part()], (x, y, z))
        self.heights.append(round(z, 3))
        EXTRA[self.id] = {"parts": self.heights}
        return part


# --- what all of them share ---

def on(c, turn, r, z=0.0, lean=0.0, mid=(0, 0)):
    """The next shapes stand on a round wall: x along it, -y out of it, z up."""
    return c.at((mid[0] + r * math.sin(turn), mid[1] - r * math.cos(turn), z), (-lean, 0, turn))


def drift(c, path, wide=0.22, thick=0.16, seed=0.0, drip=0.16, tilt=0.0, step=0.28, closed=False):
    """Snow lying along an edge: the path has its outer side at the right hand; tilt = how much the ground falls outwards."""
    pts, cut = [Vector(p) for p in path], [0.0]
    for a, b in zip(pts, pts[1:]):
        cut.append(cut[-1] + (b - a).length)
    n = max(4, round(cut[-1] / step))
    row = []
    for k in range(n + 1):
        s = cut[-1] * k / n
        i = max(j for j in range(len(pts) - 1) if cut[j] <= s + 1e-9)
        row.append(pts[i] + (pts[i + 1] - pts[i]) * ((s - cut[i]) / max(cut[i + 1] - cut[i], 1e-9)))
    grid = []
    for k, p in enumerate(row):
        d = row[min(k + 1, n)] - row[max(k - 1, 0)]
        side = Vector((d.y, -d.x, 0)).normalized()
        out, up = side * math.cos(tilt) - UP * math.sin(tilt), UP * math.cos(tilt) + side * math.sin(tilt)
        t = 2 * k / n - 1
        end = 1.0 if closed else max(0.12, (1 - abs(t) ** 5) ** 0.6)
        w = wide * end * (1 + 0.22 * math.sin(k * 1.35 + seed) + 0.12 * math.sin(k * 2.9 + seed * 2))
        h = thick * (0.35 + 0.65 * end) * (1 + 0.12 * math.sin(k * 1.9 + seed))
        low = drip * end * (0.55 + 0.45 * math.sin(k * 1.35 + seed))
        section = ((1.02, -low, 1, -0.3), (1.10, 0.35 * h - low * 0.35, 1, 0.35), (0.62, h, 0.4, 1), (-0.45, h * 0.95, -0.4, 1), (-1.0, 0.3 * h, -1, 0.5), (-1.02, -0.02, -1, 0))
        grid.append([(p + out * (w * u) + up * v, out * nu + up * nv) for u, v, nu, nv in section])
    cols = (SNOW_LOW, "#e3eefa", SNOW, SNOW, "#e9f2fb", SNOW_LOW)
    for a, b in zip(grid, grid[1:]):
        for i in range(5):
            c.face([a[i][0], a[i + 1][0], b[i + 1][0], b[i][0]], [cols[i], cols[i + 1], cols[i + 1], cols[i]], [a[i][1], a[i + 1][1], b[i + 1][1], b[i][1]])
    if not closed:
        for g, h in ((grid[0], grid[1]), (grid[-1], grid[-2])):
            c.face([q[0] for q in g], "#e3eefa", out=g[2][0] - h[2][0])


def arc(r, z, a0, a1, mid=(0, 0), n=16):
    """A path along a round edge from turn a0 to a1 (a0 < a1), the outer side at the right hand."""
    return [(mid[0] + r * math.sin(a0 + (a1 - a0) * k / n), mid[1] - r * math.cos(a0 + (a1 - a0) * k / n), z) for k in range(n + 1)]


def along(profile):
    """A line (r, z) as a function of 0..1, by length."""
    q = [Vector(p) for p in profile]
    cut = [0.0]
    for a, b in zip(q, q[1:]):
        cut.append(cut[-1] + (b - a).length)

    def at(t):
        s = min(max(t, 0.0), 1.0) * cut[-1]
        i = max(j for j in range(len(q) - 1) if cut[j] <= s + 1e-9)
        p = q[i] + (q[i + 1] - q[i]) * ((s - cut[i]) / (cut[i + 1] - cut[i]))
        u, v = at_raw(max(t - 0.03, 0.0)), at_raw(min(t + 0.03, 1.0))
        d = (v - u).normalized()
        return p, Vector((d.y, -d.x))

    def at_raw(t):
        s = min(max(t, 0.0), 1.0) * cut[-1]
        i = max(j for j in range(len(q) - 1) if cut[j] <= s + 1e-9)
        return q[i] + (q[i + 1] - q[i]) * ((s - cut[i]) / (cut[i + 1] - cut[i]))
    return at


def round_at(at, t, a, off=0.0, mid=(0, 0)):
    """A point and a normal of a round roof."""
    p, n = at(t)
    r, z = p.x + n.x * off, p.y + n.y * off
    return Vector((mid[0] + r * math.sin(a), mid[1] - r * math.cos(a), z)), Vector((n.x * math.sin(a), -n.x * math.cos(a), n.y))


def tiles(c, profile, rows, count, colors, dark, pale, mid=(0, 0), top=1.0, lip=0.07):
    """A round roof covered with tiles which have round ends; top = how far up they go."""
    at = along(profile)
    c.at((*mid, 0)).lathe([(max(at(t / 8)[0].x - 0.03, 0.0), at(t / 8)[0].y - 0.01) for t in range(9)], dark, count, caps=False, sharp=80)
    c.at()
    for r in range(rows):
        t0, t1 = top * r / rows, top * (r + 1) / rows
        dt = 0.22 * (t1 - t0)
        for k in range(count):
            a0, a1 = TAU * (k + 0.5 * (r % 2)) / count, TAU * (k + 1 + 0.5 * (r % 2)) / count
            f = (a1 - a0) * 0.26
            q = [round_at(at, t, a, off, mid) for t, a, off in ((t0 + dt, a0, lip), (t0, a0 + f, lip), (t0, a1 - f, lip), (t0 + dt, a1, lip), (t1 + dt, a1, 0.012), (t1 + dt, a0, 0.012))]
            col = colors[(k * 2 + r) % len(colors)]
            c.face([p for p, _ in q], [pale, pale, pale, pale, col, mix(col, dark, 0.25)], [n for _, n in q])
            for i in range(3):
                n = q[i][1]
                c.face([q[i][0], q[i + 1][0], q[i + 1][0] - q[i + 1][1] * lip, q[i][0] - n * lip], dark, out=Vector((n.x, n.y, -1.5)))


def hood(c, profile, low, wave, waves, seed, thick=0.13, around=22, mid=(0, 0)):
    """Snow on the top of a round roof with a wavy border at about low (0..1)."""
    at = along(profile)
    grid = []
    for k in range(around + 1):
        a = TAU * k / around
        t = low + wave * math.sin(waves * a + seed) + 0.4 * wave * math.sin((waves + 2) * a + seed * 2)
        grid.append([round_at(at, t, a, 0.0, mid), round_at(at, t - 0.01, a, thick * 0.75, mid), round_at(at, t + 0.10, a, thick, mid), round_at(at, (t + 1.1) / 2, a, thick, mid)])
    top = at(1.0)[0]
    tip = Vector((mid[0], mid[1], top.y + thick * 1.1))
    cols = (SNOW_LOW, "#e6f0fb", SNOW, SNOW)
    for a, b in zip(grid, grid[1:]):
        for i in range(3):
            low_ = [Vector((n.x, n.y, n.z - 0.8)) if i == 0 else n for _, n in (a[i], b[i])]
            c.face([a[i][0], b[i][0], b[i + 1][0], a[i + 1][0]], [cols[i], cols[i], cols[i + 1], cols[i + 1]], [low_[0], low_[1], b[i + 1][1], a[i + 1][1]])
        c.face([a[3][0], b[3][0], tip], SNOW, [a[3][1], b[3][1], UP])


def brick(c, x, z, wide, tall, y, color):
    c.face([(x - wide / 2, y - 0.007, z - tall / 2), (x + wide / 2, y - 0.007, z - tall / 2), (x + wide / 2, y - 0.007, z + tall / 2), (x - wide / 2, y - 0.007, z + tall / 2)], color, out=(0, -1, 0))


def round_brick(c, radius, a, z, wide, tall, color, mid=(0, 0)):
    """A brick painted on a round wall; radius = a function of the height."""
    r = radius(z) + 0.012
    for k in (-1, 0):
        u0, u1 = a + k * wide / 2 / r, a + (k + 1) * wide / 2 / r
        c.face([(mid[0] + (radius(h) + 0.012) * math.sin(u), mid[1] - (radius(h) + 0.012) * math.cos(u), h) for u, h in ((u0, z - tall / 2), (u1, z - tall / 2), (u1, z + tall / 2), (u0, z + tall / 2))],
               color, [(math.sin(u), -math.cos(u), 0) for u in (u0, u1, u1, u0)])


def stone_arch(c, x0, z0, x1, z1, y, thick, out, colors, joint, legs=3, n=9, inner=0.02):
    """A frame of stones round a gate with a round top."""
    r, mid = (x1 - x0) / 2, (x0 + x1) / 2
    zs = z1 - r
    q = [(x1, z0 + (zs - z0) * k / legs) for k in range(legs)] + [(mid + r * math.cos(math.pi * k / n), zs + r * math.sin(math.pi * k / n)) for k in range(n + 1)] + [(x0, zs - (zs - z0) * k / legs) for k in range(1, legs + 1)]
    ways = [Vector((1, 0))] * legs + [Vector((math.cos(math.pi * k / n), math.sin(math.pi * k / n))) for k in range(n + 1)] + [Vector((-1, 0))] * legs
    f = Vector((0, -1, 0))
    for i in range(len(q) - 1):
        a, b = Vector(q[i]), Vector(q[i + 1])
        p, s = a + ways[i] * thick, b + ways[i + 1] * thick
        col = colors[i % len(colors)]
        na, nb = Vector((ways[i].x, 0, ways[i].y)), Vector((ways[i + 1].x, 0, ways[i + 1].y))
        g = 0.04

        def at(u, v, yy):  # u along the stone, v across
            e = (a + (b - a) * u) * (1 - v) + (p + (s - p) * u) * v
            return (e.x, yy, e.y)
        c.face([at(0, 0, y - out + 0.012), at(1, 0, y - out + 0.012), at(1, 1, y - out + 0.012), at(0, 1, y - out + 0.012)], joint, out=f)
        c.face([at(g, 0.05, y - out), at(1 - g, 0.05, y - out), at(1 - g, 0.95, y - out), at(g, 0.95, y - out)], col, [f - na * 0.35, f - nb * 0.35, f + nb * 0.35, f + na * 0.35])
        c.face([at(0, 1, y - out + 0.012), at(1, 1, y - out + 0.012), at(1, 1, y), at(0, 1, y)], col, [na, nb, nb, na])
        c.face([at(0, 0, y - out + 0.012), at(1, 0, y - out + 0.012), at(1, 0, y + inner), at(0, 0, y + inner)], mix(col, "#5b4a60", 0.22), [-na, -nb, -nb, -na])


def arch_window(c, x, z0, wide, tall, y, frame, edge, glass=None, cross=True, sill=True, thick=0.09, out=0.09, n=6, bulge=0.0):
    """bulge = how far a round wall comes out in the middle of the window."""
    q = arch(x - wide / 2, z0, x + wide / 2, z0 + tall, n)
    if glass:
        c.face([(a, y - 0.012 - bulge, b) for a, b in q], glass, out=(0, -1, 0), kind="lit")
    else:
        pane(c, q, y - 0.012 - bulge)
    ring_frame(c, q, y, thick, out, frame, edge)
    if cross:
        c.box((x, y - 0.03, z0 + tall / 2), (0.05, 0.05, tall), frame, 0.0, skip=("+y", "+z", "-z"))
        c.box((x, y - 0.034, z0 + tall * 0.52), (wide, 0.05, 0.05), frame, 0.0, skip=("+y", "+x", "-x"))
    if sill:
        c.box((x, y - 0.09, z0 - 0.07), (wide + 0.32, 0.22, 0.13), edge, 0.03, skip=("+y",))


def door(c, wide, tall, y, frame, edge, leaf, leaf_edge, glass=True, thick=0.16, out=0.20):
    """A yellow door with a round top, a window and a knob; its foot at z = 0."""
    q = arch(-wide / 2, 0, wide / 2, tall, 8)
    c.plate(q, (), y - 0.02, leaf)
    ring_frame(c, q, y, thick, out, frame, edge, 1)
    for s in (-1, 1):
        c.face([(s * wide * 0.36, y - 0.026, 0.12), (s * wide * 0.36 + 0.02, y - 0.026, 0.12), (s * wide * 0.36 + 0.02, y - 0.026, tall * 0.42), (s * wide * 0.36, y - 0.026, tall * 0.42)], leaf_edge, out=(0, -1, 0))
    for z in (0.12, tall * 0.42):
        c.face([(-wide * 0.36, y - 0.026, z), (wide * 0.38, y - 0.026, z), (wide * 0.38, y - 0.026, z + 0.02), (-wide * 0.36, y - 0.026, z + 0.02)], leaf_edge, out=(0, -1, 0))
    if glass:
        w = arch(-wide * 0.30, tall * 0.55, wide * 0.30, tall * 0.88, 6)
        pane(c, w, y - 0.05)
        ring_frame(c, w, y - 0.02, 0.04, 0.05, edge, "#fff3c4")
    c.ball((wide * 0.34, y - 0.08, tall * 0.48), 0.06, YELLOW_LIGHT, 8, 5)


def flag(c, at, long, tall, colors, wave=0.10):
    """A pennant blowing to the right."""
    n = 6
    row = []
    for k in range(n + 1):
        t = k / n
        h = tall * (1 - 0.86 * t) / 2
        row.append((at[0] + long * t, at[1] + wave * math.sin(t * 5.0), at[2] - tall * 0.12 * math.sin(t * 4.4) - 0.10 * tall * t, h))
    for s in (-1, 1):
        for k in range(n):
            a, b = row[k], row[k + 1]
            n0, n1 = Vector((-math.cos(k / n * 5.0) * 0.8, 1, 0)) * s, Vector((-math.cos((k + 1) / n * 5.0) * 0.8, 1, 0)) * s
            col = colors[k * len(colors) // n]
            c.face([(a[0], a[1], a[2] - a[3]), (b[0], b[1], b[2] - b[3]), (b[0], b[1], b[2] + b[3]), (a[0], a[1], a[2] + a[3])], [mix(col, "#7a2f4a", 0.12), mix(col, "#7a2f4a", 0.12), col, col], [n0, n1, n1, n0])


def pole(c, at, tall, color=GOLD, pale=GOLD_LIGHT, kind="soft"):
    c.stick(at, (at[0], at[1], at[2] + tall), 0.055, color, 7, kind=kind)
    c.ball((at[0], at[1], at[2] + tall + 0.07), 0.12, pale, 9, 6, kind=kind)


def steps(c, count, wide, deep, tall, color, edge, cheeks=0.0, cheek="#c9c2ba"):
    """Steps up to a wall at y = 0, coming out to -y; cheeks = how thick the walls at the sides are."""
    for k in range(count):
        far = deep * (count - k) / count
        c.box((0, -far / 2 + 0.05, tall * (k + 0.5) / count), (wide, far + 0.1, tall / count), color, 0.03, edge, skip=("-z", "+y"))
    for s in (-1, 1) if cheeks else ():
        x = s * (wide + cheeks) / 2
        # a slanting wall
        q = [(x - cheeks / 2, x + cheeks / 2)]
        for x0, x1 in q:
            side = [(-deep - 0.12, 0), (0.05, 0), (0.05, tall + 0.10), (-0.10, tall + 0.10), (-deep + 0.02, tall * 0.42), (-deep - 0.12, tall * 0.42)]
            for xx, o in ((x0, -1), (x1, 1)):
                c.face([(xx, y, z) for y, z in side], mix(cheek, "#6f6878", 0.12), out=(o, 0, 0))
            for i in range(1, 6):
                (y0, z0), (y1, z1) = side[i], side[(i + 1) % 6]
                c.face([(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)], cheek if i < 5 else mix(cheek, "#6f6878", 0.06), out=(0, z1 - z0 if i == 5 else -0.3, 1) if i < 5 else (0, -1, 0))


# --- the fire station ---

def t_fire():
    """A garage of two storeys and a round tower with a bell."""
    parts = Parts("t_fire", 0.925)
    x0, x1, y0, y1, h = -3.45, 1.45, -2.95, 2.75, 3.75   # the lower storey
    mid, r = (1.95, -0.25), 1.12                            # the tower
    bx0, bx1, by0, by1 = 0.6, 3.40, 0.95, 2.75              # the wing behind the tower
    brick_a, brick_b = "#f47864", "#d2453d"
    c = Clay(sun)
    c.box(((x0 + x1) / 2, (y0 + y1) / 2, h / 2), (x1 - x0, y1 - y0, h), RED, 0.07, RED_LIGHT, skip=("-z", "+z"))
    c.box(((bx0 + bx1) / 2, (by0 + by1) / 2, h / 2), (bx1 - bx0, by1 - by0, h), RED, 0.07, RED_LIGHT, skip=("-z", "+z"))
    # the yellow foot, open at the gate
    gx, gw, gz = -1.05, 2.5, 2.55
    for a, b in ((x0 - 0.10, gx - gw / 2 - 0.36), (gx + gw / 2 + 0.36, x1 + 0.10)):
        c.box(((a + b) / 2, y0 - 0.02, 0.34), (b - a, 0.28, 0.68), YELLOW, 0.06, YELLOW_LIGHT, skip=("-z", "+y"))
    c.box((x1 - 0.02, (y0 + y1) / 2, 0.34), (0.28, y1 - y0 + 0.2, 0.68), YELLOW, 0.06, YELLOW_LIGHT, skip=("-z", "-x"))
    c.box((x0 + 0.02, (y0 + y1) / 2, 0.34), (0.28, y1 - y0 + 0.2, 0.68), YELLOW, 0.06, YELLOW_LIGHT, skip=("-z", "+x"))
    c.box(((x0 + bx1) / 2, y1 - 0.02, 0.34), (bx1 - x0 + 0.24, 0.28, 0.68), YELLOW, 0.06, YELLOW_LIGHT, skip=("-z", "-y"))
    c.box((bx1 - 0.02, (by0 + by1) / 2, 0.34), (0.28, by1 - by0 + 0.2, 0.68), YELLOW, 0.06, YELLOW_LIGHT, skip=("-z", "-x"))
    # the gate: red boards, a white one with three windows
    q = arch(gx - gw / 2, 0, gx + gw / 2, gz, 12)
    c.plate(q, (), y0 - 0.02, RED_DARK)
    for k, (z, tall, col) in enumerate(((0.14, 0.26, "#e9e2d8"), (0.44, 0.28, RED), (0.76, 0.28, RED_LIGHT), (1.17, 0.46, "#f1ebe2"), (1.58, 0.28, RED_LIGHT), (1.90, 0.28, RED), (2.20, 0.25, RED_LIGHT))):
        half = gw / 2 if z + tall / 2 < gz - gw / 2 else math.sqrt(max(0.0, (gw / 2) ** 2 - (z + tall / 2 - gz + gw / 2) ** 2))
        c.box((gx, y0 - 0.05, z), (2 * half - 0.02, 0.10, tall), col, 0.03, mix(col, "#ffffff", 0.35), skip=("+y",))
    for x in (-0.78, 0, 0.78):
        w = rect(gx + x - 0.29, 1.03, gx + x + 0.29, 1.31, 0.08)
        pane(c, w, y0 - 0.112, "#4f93c4", "#a9dcf5")
        ring_frame(c, w, y0 - 0.10, 0.035, 0.03, "#8f98a6", "#c3cbd6")
    c.box((gx, y0 - 0.13, 0.15), (0.42, 0.07, 0.09), "#6d7686", 0.02, "#a9b3c4", skip=("+y",))
    stone_arch(c, gx - gw / 2, 0.0, gx + gw / 2, gz, y0, 0.36, 0.22, ("#efe7db", "#e2d8c9", "#f7f1e8"), "#b8ab9b", 4, 11)
    c.block([(gx - 0.22, gz - 0.08), (gx + 0.22, gz - 0.08), (gx + 0.32, gz + 0.46), (gx - 0.32, gz + 0.46)], y0 - 0.32, y0, YELLOW, YELLOW_DARK, back=False, bevel=0.04, edge=YELLOW_LIGHT)
    for x in (gx - gw / 2 - 0.18, gx + gw / 2 + 0.18):
        c.box((x, y0 - 0.12, 0.32), (0.44, 0.34, 0.64), YELLOW, 0.05, YELLOW_LIGHT, skip=("-z", "+y"))
    # lanterns
    for x in (gx - gw / 2 - 0.72, gx + gw / 2 + 0.76):
        yy = y0 - 0.20
        c.box((x, y0 - 0.06, 1.86), (0.12, 0.14, 0.34), "#4a5262", 0.02, skip=("+y",))
        c.at((x, yy, 0)).lathe([(0.04, 1.50), (0.12, 1.58), (0.12, 1.66)], "#4a5262", 6)
        c.lathe([(0.10, 1.66), (0.15, 2.00)], ["#ffd45e"], 6, caps=False)
        c.lathe([(0.20, 2.00), (0.18, 2.06), (0.07, 2.18), (0.0, 2.24)], ["#3e4656", "#596275", "#596275"], 6)
        c.at()
    # the side: a window, bricks, small flags
    for turn, half, off in ((RIGHT, x1, 0), (LEFT, -x0, 0)):
        c.at(turn=(0, 0, turn))
        s = 1 if turn == RIGHT else -1
        arch_window(c, -2.05 * s if s > 0 else 2.0, 1.15, 0.56, 0.95, -half, "#e8e2da", "#ffffff")
        if s < 0:
            arch_window(c, -0.2, 1.15, 0.56, 0.95, -half, "#e8e2da", "#ffffff")
            arch_window(c, -1.9, 1.15, 0.56, 0.95, -half, "#e8e2da", "#ffffff")
            for x, z in ((1.1, 2.6), (0.8, 0.95), (-1.0, 2.2), (-1.1, 2.0)):
                brick(c, x, z, 0.42, 0.17, -half, brick_a)
        else:
            brick(c, -2.05, 0.92, 0.40, 0.16, -half, brick_a)
            brick(c, -1.55, 2.6, 0.40, 0.16, -half, brick_b)
    c.at()
    for x, z, col in ((-3.15, 2.9, brick_a), (-2.95, 0.92, brick_a), (1.15, 0.95, brick_a), (1.0, 1.15, brick_b), (0.95, 2.95, brick_a), (-3.05, 2.7, brick_b)):
        brick(c, x, z, 0.40, 0.16, y0, col)
    bunting(c, (x0 + 0.10, y0 - 0.10, h - 0.28), (gx - 0.55, y0 - 0.34, h - 0.36), 0.22, FLAGS, 5, 0.29)
    bunting(c, (gx + 0.55, y0 - 0.34, h - 0.36), (x1 - 0.05, y0 - 0.10, h - 0.28), 0.22, FLAGS[::-1], 5, 0.29)
    bunting(c, (x1 + 0.08, y0 + 0.08, h - 0.28), (x1 + 0.08, y0 + 1.55, h - 0.28), 0.20, FLAGS, 4, 0.27)
    c.at(turn=(0, 0, BACK))
    for x in (-2.1, 0.4, 2.0):
        arch_window(c, x, 1.2, 0.62, 1.0, -y1, "#e8e2da", "#ffffff", cross=False)
    # the yellow cornice
    c.at()
    c.box(((x0 + x1) / 2, (y0 + y1) / 2, h - 0.04), (x1 - x0 + 0.30, y1 - y0 + 0.30, 0.40), YELLOW, 0.06, YELLOW_LIGHT)
    c.box(((bx0 + bx1) / 2, (by0 + by1) / 2, h - 0.045), (bx1 - bx0 + 0.24, by1 - by0 + 0.30, 0.39), YELLOW, 0.06, YELLOW_LIGHT)
    # the lower tower
    c.at((*mid, 0)).lathe([(r + 0.12, 0), (r + 0.12, 0.60), (r + 0.06, 0.68), (r, 0.68)], [YELLOW, YELLOW_LIGHT, YELLOW_LIGHT], 20, caps=False)
    c.lathe([(r, 0.6), (r, h + 0.17)], RED, 20, caps=False)
    c.at()
    on(c, 1.05, r - 0.06, 0, mid=mid)
    door(c, 0.84, 2.02, 0.0, YELLOW, YELLOW_LIGHT, RED, RED_DARK, False, 0.17, 0.26)
    c.at()
    flat = lambda z: r  # noqa: E731
    for a, z, col in ((0.1, 2.55, brick_a), (0.35, 1.15, brick_b), (0.55, 2.9, brick_a), (0.75, 2.72, brick_b), (0.15, 1.7, brick_a), (1.5, 2.9, brick_a), (0.42, 1.95, brick_b)):
        round_brick(c, flat, a, z, 0.40, 0.17, col, mid)
    e = 0.10
    z = h + 0.15
    drift(c, [(x0 - e + 0.05, y0 + 2.2, z), (x0 - e + 0.05, y0 - e, z), (x0 + 1.55, y0 - e, z)], 0.26, 0.17, 0.4)
    drift(c, [(-0.55, y0 - e, z), (x1 + 0.02, y0 - e, z), (x1 + 0.02, y0 + 0.75, z)], 0.26, 0.17, 2.0)
    drift(c, [(bx1, by0 + 0.0, z), (bx1, by1, z), (bx1 - 1.4, by1, z)], 0.24, 0.17, 1.0)
    parts.add(c, 0.0)
    # the upper storey and the tower
    c = Clay(sun)
    z, tall = h + 0.16, 1.95
    ux0, ux1, uy0, uy1 = -2.95, 1.35, -1.85, 2.45
    c.box(((ux0 + ux1) / 2, (uy0 + uy1) / 2, z + tall / 2), (ux1 - ux0, uy1 - uy0, tall), RED, 0.07, RED_LIGHT, skip=("+z",))
    for x in (-2.20, -0.95, 0.30):
        round_window(c, x, z + 0.88, uy0, 0.37, CREAM)
    c.at(turn=(0, 0, LEFT))
    for x in (-1.2, 0.6):
        round_window(c, x, z + 0.88, ux0, 0.37, CREAM)
    c.at(turn=(0, 0, BACK))
    for x in (-0.2, 1.8):
        round_window(c, x, z + 0.88, -uy1, 0.37, CREAM, False)
    c.at(turn=(0, 0, RIGHT))
    for x, zz, col in ((-1.25, 1.25, brick_b), (-1.45, 1.05, brick_a), (-1.40, 0.62, brick_b)):
        brick(c, x, z + zz, 0.38, 0.16, -ux1, col)
    c.at()
    top = z + tall
    out = [(ux0 - 0.15, uy0 - 0.15), (ux1 + 0.15, uy0 - 0.15), (ux1 + 0.15, uy1 + 0.15), (ux0 - 0.15, uy1 + 0.15)]
    lay(c, out, top - 0.10, top + 0.42, YELLOW, 0.05, YELLOW_LIGHT, hole=[(ux0 + 0.22, uy0 + 0.22), (ux1 - 0.22, uy0 + 0.22), (ux1 - 0.22, uy1 - 0.22), (ux0 + 0.22, uy1 - 0.22)])
    c.face([(ux0 + 0.2, uy0 + 0.2, top + 0.12), (ux1 - 0.2, uy0 + 0.2, top + 0.12), (ux1 - 0.2, uy1 - 0.2, top + 0.12), (ux0 + 0.2, uy1 - 0.2, top + 0.12)], "#d9594a", out=UP)
    kx, ky = -1.6, 0.9  # the chimney
    c.box((kx, ky, top + 0.46), (0.80, 0.72, 0.70), "#d9775c", 0.04, "#e8927a", skip=("-z",))
    for turn, half in ((FRONT, 0.36), (RIGHT, 0.40), (LEFT, 0.40)):
        c.at((kx, ky, 0), (0, 0, turn))
        for k in range(3):
            for i in range(2):
                brick(c, (-0.18 if i else 0.18) + (0.06 if k % 2 else -0.05), top + 0.26 + 0.19 * k, 0.30, 0.13, -half, ("#e88a6d", "#cf6a50", "#f09a7e")[(k + i) % 3])
    c.at().box((kx, ky, top + 0.90), (1.02, 0.94, 0.24), "#e9e3dc", 0.06, "#ffffff")
    c.face([(kx - 0.28, ky - 0.24, top + 1.025), (kx + 0.28, ky - 0.24, top + 1.025), (kx + 0.28, ky + 0.24, top + 1.025), (kx - 0.28, ky + 0.24, top + 1.025)], "#4b3f49", out=UP)
    zz = top + 0.40
    drift(c, [(ux1 - 0.6, uy1 + 0.02, zz), (ux0 - 0.02, uy1 + 0.02, zz), (ux0 - 0.02, uy0 - 0.02, zz), (ux0 + 1.8, uy0 - 0.02, zz)], 0.26, 0.18, 0.9)
    drift(c, [(-0.1, uy0 - 0.02, zz), (ux1 - 0.05, uy0 - 0.02, zz)], 0.26, 0.18, 2.6)
    belfry = 6.55
    c.at((*mid, 0)).lathe([(r, z), (r, belfry - 0.12), (r + 0.17, belfry - 0.04), (r + 0.17, belfry + 0.20), (r + 0.10, belfry + 0.27), (0.6, belfry + 0.27)], [RED, YELLOW_DARK, YELLOW, YELLOW_LIGHT, YELLOW_LIGHT], 20, caps=False)
    c.at()
    for turn in (0.0, 1.15, -2.2):
        on(c, turn, r - 0.015, 0, mid=mid)
        arch_window(c, 0, z + 0.75, 0.44, 0.92, 0, RED_DARK, RED_LIGHT, "#6d2c33", False, False, 0.05, 0.08, bulge=0.035)
        c.box((0, -0.10, z + 0.68), (0.72, 0.26, 0.15), YELLOW, 0.04, YELLOW_LIGHT)
    c.at()
    for a, q, col in ((0.55, 1.9, brick_a), (0.62, 0.35, brick_b), (-0.45, 0.45, brick_a), (-0.5, 2.0, brick_b), (0.45, 0.2, brick_a)):
        round_brick(c, flat, a, z + q, 0.40, 0.17, col, mid)
    parts.add(c, z, 0, 0)
    # the bell under its arches
    c = Clay(sun)
    z = belfry + 0.27
    tall, count, wide = 1.60, 4, 0.52
    c.at((*mid, 0)).lathe([(0.0, z + 0.01), (r - 0.1, z + 0.01)], RED_DARK, 20, caps=False)

    def ring(a, rr, zz):
        return Vector((mid[0] + rr * math.sin(a), mid[1] - rr * math.cos(a), zz))
    c.at()
    m = 8
    for k in range(count):
        a = TAU * k / count + 0.05
        rows = [(-TAU / count / 2, None), (-wide, z)] + [(-wide * math.cos(math.pi * i / m), z + tall - 0.18 - 0.52 + 0.52 * math.sin(math.pi * i / m)) for i in range(m + 1)] + [(wide, z), (TAU / count / 2, None)]
        for rr, s, col in ((r, 1, RED), (r - 0.24, -1, RED_DARK)):
            for (u0, u1) in ((rows[0][0], -(wide + TAU / count / 2) / 2), (-(wide + TAU / count / 2) / 2, -wide), (wide, (wide + TAU / count / 2) / 2), ((wide + TAU / count / 2) / 2, rows[-1][0])):
                n0, n1 = ring(a + u0, s, 0) - ring(0, 0, 0), ring(a + u1, s, 0) - ring(0, 0, 0)
                c.face([ring(a + u0, rr, z), ring(a + u1, rr, z), ring(a + u1, rr, z + tall), ring(a + u0, rr, z + tall)], col, [n0, n1, n1, n0])
            for (u0, h0), (u1, h1) in zip(rows[2:-2], rows[3:-2]):
                n0, n1 = ring(a + u0, s, 0) - ring(0, 0, 0), ring(a + u1, s, 0) - ring(0, 0, 0)
                c.face([ring(a + u0, rr, h0), ring(a + u1, rr, h1), ring(a + u1, rr, z + tall), ring(a + u0, rr, z + tall)], col, [n0, n1, n1, n0])
        for (u0, h0), (u1, h1) in zip(rows[1:-1], rows[2:-1]):
            c.face([ring(a + u0, r, h0), ring(a + u1, r, h1), ring(a + u1, r - 0.24, h1), ring(a + u0, r - 0.24, h0)], "#c23b36", out=ring(a, r - 0.1, z + 0.8) - ring(a + (u0 + u1) / 2, r - 0.1, (h0 + h1) / 2))
    c.at((*mid, 0))
    c.box((0, 0, z + tall - 0.14), (0.14, 1.9, 0.14), WOOD, 0.02)
    c.stick((0, 0, z + 1.1), (0, 0, z + tall - 0.1), 0.05, WOOD_DARK, 6, caps=False)
    c.lathe([(0.43, z + 0.30), (0.45, z + 0.38), (0.33, z + 0.50), (0.27, z + 0.85), (0.20, z + 1.05), (0.07, z + 1.14), (0.0, z + 1.18)], [GOLD_LIGHT, GOLD_LIGHT, GOLD, GOLD, GOLD_LIGHT, GOLD_LIGHT], 16, sharp=70, kind="shine")
    c.ball((0, 0, z + 0.30), 0.10, GOLD_DARK, 8, 5, kind="shine")
    c.at()
    parts.add(c, z, *mid)
    # its roof
    c = Clay(sun)
    z += tall
    prof = [(1.36, z + 0.10), (1.16, z + 0.62), (0.86, z + 1.10), (0.50, z + 1.52), (0.10, z + 1.80)]
    c.at((*mid, 0)).lathe([(0.0, z), (1.33, z), (1.42, z + 0.06), (1.40, z + 0.16), (1.30, z + 0.20)], [RED_DARK, RED_DARK, RED, RED_LIGHT], 20, caps=False)
    c.at()
    c.at((*mid, 0)).lathe([(0.0, z + 0.03), (1.30, z + 0.08)], RED_DARK, 15, caps=False)  # closes the tiles from below: site_break.py must see that the air round the bell is no wall
    c.at()
    tiles(c, prof, 5, 15, (RED, "#dc473e", "#f06054"), RED_DARK, RED_LIGHT, mid, 0.80)
    hood(c, prof, 0.70, 0.07, 4, 0.8, 0.13, 20, mid)
    drift(c, arc(1.30, z + 0.24, -1.15, 0.12, mid), 0.24, 0.16, 1.0, 0.18, 1.0, 0.22)
    drift(c, arc(1.30, z + 0.24, 1.0, 2.1, mid), 0.24, 0.16, 2.2, 0.18, 1.0, 0.22)
    drift(c, arc(1.30, z + 0.24, 3.0, 4.2, mid), 0.24, 0.16, 0.2, 0.18, 1.0, 0.24)
    grey, pale = "#8b93a3", "#b7becb"
    t = z + 1.85
    c.stick((*mid, t), (*mid, t + 0.95), 0.05, grey, 7)
    c.ball((*mid, t + 1.0), 0.11, pale, 9, 6)
    zz = t + 0.62
    c.stick((mid[0] - 0.55, mid[1], zz), (mid[0] + 0.50, mid[1], zz), 0.035, grey, 6)
    c.block([(mid[0] - 0.80, zz), (mid[0] - 0.48, zz - 0.16), (mid[0] - 0.48, zz + 0.16)], mid[1] - 0.035, mid[1] + 0.035, pale, grey)
    c.block([(mid[0] + 0.40, zz - 0.05), (mid[0] + 0.50, zz - 0.17), (mid[0] + 0.82, zz - 0.17), (mid[0] + 0.70, zz), (mid[0] + 0.82, zz + 0.17), (mid[0] + 0.50, zz + 0.17), (mid[0] + 0.40, zz + 0.05)], mid[1] - 0.035, mid[1] + 0.035, pale, grey)
    parts.add(c, z, *mid)


# --- the windmill ---

def t_windmill():
    parts = Parts("t_windmill")
    cy = 0.32
    mid = (0, cy)
    z1, z2 = 2.85, 5.75

    def low(z):
        return 2.52 - 0.13 * (z - 0.5)

    def high(z):
        return 2.02 - 0.125 * (z - 3.1)
    pale, dark = "#efe0c6", "#e4d0b0"
    c = Clay(sun)
    c.at((*mid, 0)).lathe([(2.78, 0), (2.74, 0.42), (2.66, 0.50), (2.4, 0.50)], [ROCK, ROCK_LIGHT, ROCK_LIGHT], 30, caps=False)
    c.lathe([(low(0.5), 0.5), (low(z1), z1)], WALL, 30, caps=False)
    c.at()
    for k in range(20):
        a = TAU * k / 20
        c.face([(mid[0] + (2.787 - 0.095 * h_) * math.sin(u), mid[1] - (2.787 - 0.095 * h_) * math.cos(u), h_) for u, h_ in ((a, 0.02), (a + 0.012, 0.02), (a + 0.012, 0.42), (a, 0.42))], ROCK_DARK, out=(math.sin(a), -math.cos(a), 0))
    lean = math.atan(0.13)
    on(c, -0.20, low(0.5) - 0.02, 0.42, 0, mid)
    door(c, 0.98, 1.90, 0.0, YELLOW, YELLOW_LIGHT, "#f3b63c", YELLOW_DARK, True, 0.19, 0.24)
    on(c, -0.20, 2.60, 0, 0, mid)
    steps(c, 2, 1.45, 0.72, 0.42, "#c3bcb3", "#ddd7cf")
    for a in (0.62, 1.42, 2.4, 3.6, -2.0, -1.06):
        on(c, a, low(1.6), 1.62, lean, mid)
        round_window(c, 0, 0, 0.02, 0.36, "#a5673a")
    c.at()
    for a, z in ((0.22, 1.30), (0.26, 2.42), (0.30, 2.24), (1.0, 2.35), (1.05, 0.95), (0.95, 0.78), (0.30, 0.72), (1.75, 1.05), (1.9, 2.4), (-0.62, 2.35), (-0.72, 1.0), (-1.5, 2.3), (-1.55, 1.0), (2.8, 1.8), (3.0, 1.0), (4.3, 1.4), (2.0, 0.85)):
        round_brick(c, low, a, z, 0.40, 0.19, pale if (a * 10) % 2 < 1 else dark, mid)
    parts.add(c, 0.0)
    # the gallery and the upper drum
    c = Clay(sun)
    c.at((*mid, 0)).lathe([(2.1, z1), (2.50, z1), (2.58, z1 + 0.06), (2.58, z1 + 0.30), (2.50, z1 + 0.36), (1.9, z1 + 0.36)], ["#8a5630", WOOD, WOOD, WOOD_LIGHT, WOOD_LIGHT], 30, caps=False)
    c.lathe([(high(z1 + 0.3), z1 + 0.3), (high(z2), z2)], WALL, 28, caps=False)
    c.at()
    for k in range(14):
        a = TAU * k / 14 + 0.1
        c.face([(mid[0] + 2.588 * math.sin(u), mid[1] - 2.588 * math.cos(u), h_) for u, h_ in ((a, z1 + 0.06), (a + 0.013, z1 + 0.06), (a + 0.013, z1 + 0.30), (a, z1 + 0.30))], WOOD_DARK, out=(math.sin(a), -math.cos(a), 0))
    for a, b, s in ((-1.55, -0.55, 0.3), (-0.18, 0.62, 1.7), (0.98, 2.0, 2.8), (2.5, 3.4, 0.9), (3.8, 4.5, 2.1)):
        drift(c, arc(2.44, z1 + 0.34, a, b, mid), 0.24, 0.18, s, 0.20, 0.0, 0.26)
    lean = math.atan(0.125)
    for a in (0.0, 1.25, 2.6, -1.5):
        on(c, a, high(4.3), 4.30, lean, mid)
        arch_window(c, 0, -0.38, 0.58, 0.92, 0.01, "#a5673a", WOOD_LIGHT)
    c.at()
    for a, z in ((0.55, 3.75), (0.62, 3.95), (0.75, 3.72), (-0.45, 3.9), (-0.55, 4.1), (0.6, 4.6), (1.75, 3.9), (1.95, 4.4), (-0.95, 4.6), (2.2, 4.8), (3.4, 4.0), (3.6, 4.2), (-2.1, 4.1), (0.95, 5.0)):
        round_brick(c, high, a, z, 0.38, 0.18, pale if (a * 10) % 2 < 1 else dark, mid)
    for k in range(6):
        a0, a1 = TAU * k / 6 + 0.12, TAU * (k + 1) / 6 + 0.12
        r = high(5.4) + 0.10
        n = 2
        for i in range(n):
            u, v = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
            p, q = [(mid[0] + (r + 0.02) * math.sin(w), mid[1] - (r + 0.02) * math.cos(w), 5.60) for w in (u, v)]
            bunting(c, p, q, 0.10, (FLAGS[k % 4], FLAGS[(k + 1 + i) % 4], FLAGS[(k + 2) % 4]), 3, 0.30, 0.016)
    parts.add(c, z1, 0, cy)
    # the roof, the gable with the axle and the sails
    c = Clay(sun)
    prof = [(2.18, z2 + 0.02), (1.98, z2 + 0.52), (1.62, z2 + 1.10), (1.05, z2 + 1.72), (0.45, z2 + 2.08), (0.05, z2 + 2.18)]
    c.at((*mid, 0)).lathe([(1.4, z2 - 0.10), (2.10, z2 - 0.10), (2.20, z2 - 0.03), (2.14, z2 + 0.06)], ["#7d4a28", "#7d4a28", WOOD], 28, caps=False)
    c.at()
    tiles(c, prof, 3, 22, ("#b5733f", "#a5653a", "#c4834c"), "#7d4a28", "#d6a066", mid, 0.50, 0.08)
    hood(c, prof, 0.30, 0.075, 6, 0.5, 0.18, 30, mid)
    zh, ys = 6.45, -2.52
    gy = cy - 2.12
    c.block([(-0.80, z2 - 0.12), (0.80, z2 - 0.12), (0.62, zh + 0.10), (0.30, zh + 0.62), (-0.30, zh + 0.62), (-0.62, zh + 0.10)], gy, cy - 1.0, "#6f93b5", WOOD, back=False)
    for s in (-1, 1):
        c.tube([(s * 0.90, gy - 0.03, z2 - 0.14), (s * 0.70, gy - 0.03, zh + 0.12), (s * 0.36, gy - 0.03, zh + 0.66), (0, gy - 0.03, zh + 0.78)], 0.115, WOOD, 6, up=(0, 1, 0))
        q = [(s * 0.98, z2 - 0.10), (s * 0.80, zh + 0.14), (s * 0.42, zh + 0.74), (0, zh + 0.88)]
        for a, b in zip(q, q[1:]):
            c.face([(a[0], gy - 0.10, a[1]), (b[0], gy - 0.10, b[1]), (b[0], cy - 0.9, b[1]), (a[0], cy - 0.9, a[1])], [WOOD_LIGHT, WOOD_LIGHT, WOOD, WOOD], out=(s, 0, 0.6))
    drift(c, [(-0.75, gy + 0.05, zh + 0.40), (0, gy + 0.05, zh + 0.90), (0.75, gy + 0.05, zh + 0.40)], 0.22, 0.16, 0.6, 0.04, 0.0, 0.2)
    c.stick((0, cy - 1.2, zh), (0, ys + 0.05, zh), 0.17, WOOD_DARK, 10)
    c.at((0, gy - 0.02, zh), (math.pi / 2, 0, 0)).lathe([(0.34, 0), (0.34, 0.10), (0.28, 0.14), (0.17, 0.14)], [WOOD, WOOD_LIGHT, WOOD_LIGHT], 14, caps=False)
    c.at()
    roof = parts.add(c, z2, 0, cy)
    c = Clay(sun)
    long, wide = 3.42, 0.86
    for ang, (main, low_, light) in ((-45, ("#ee5a50", "#c13c3a", "#ff8a7c")), (45, ("#4f9bd9", "#2f74b0", "#86c2f0")), (135, ("#58b35c", "#37894a", "#8ed38a")), (225, ("#f9c63f", "#d59a24", "#ffe07e"))):
        c.at((0, ys, zh), (0, math.radians(ang), 0))
        c.box((0, -0.02, long / 2 + 0.1), (0.17, 0.17, long - 0.1), WOOD, 0.045, WOOD_LIGHT)
        z0, z1_ = 0.92, long - 0.06
        c.box((0.08 + wide / 2, 0.02, (z0 + z1_) / 2), (wide - 0.06, 0.09, z1_ - z0 - 0.05), low_, 0.03)
        for k in range(4):
            q = (z1_ - z0) / 4
            c.box((0.08 + wide / 2, 0.02, z0 + q * (k + 0.5)), (wide, 0.15, q - 0.035), main, 0.045, light)
    c.at((0, ys, zh), (math.pi / 2, 0, 0))
    c.lathe([(0.40, -0.12), (0.40, 0.16), (0.33, 0.22), (0.24, 0.22), (0.24, 0.30), (0.18, 0.34), (0.11, 0.34), (0.11, 0.38), (0.0, 0.40)], [WOOD, WOOD_LIGHT, WOOD_DARK, WOOD, WOOD_LIGHT, WOOD_LIGHT, WOOD_LIGHT, WOOD_LIGHT], 18)
    c.at()
    made("SpinSails", [c.part()], (0, ys, zh), roof)


# --- the lighthouse ---

def t_lighthouse():
    parts = Parts("t_lighthouse")
    cy = 0.25
    mid = (0, cy)
    foot, top = 0.75, 5.95
    red, red_dark, white = "#e3483e", "#c93a34", "#fbf5ea"

    def wall(z):
        return 1.98 - 0.105 * (z - foot)
    c = Clay(sun)
    c.at((*mid, 0)).lathe([(2.82, 0), (2.80, foot - 0.08), (2.72, foot), (0.0, foot)], [ROCK, ROCK_LIGHT, "#cdc6bd"], 32, caps=False)
    c.at()
    for r in range(2):  # joints of the stones
        for k in range(16):
            a = TAU * (k + 0.5 * r) / 16
            z0, z1 = ((0.02, 0.33), (0.35, 0.66))[r]
            c.face([(mid[0] + 2.822 * math.sin(u), mid[1] - 2.822 * math.cos(u), h) for u, h in ((a, z0), (a + 0.013, z0), (a + 0.013, z1), (a, z1))], ROCK_DARK, out=(math.sin(a), -math.cos(a), 0))
            if r == 0:
                b = a + TAU / 16
                h_ = a + TAU / 32
                for u, v in ((a, h_), (h_, b)):
                    c.face([(mid[0] + 2.822 * math.sin(w), mid[1] - 2.822 * math.cos(w), h) for w, h in ((u, 0.33), (v, 0.33), (v, 0.355), (u, 0.355))], ROCK_DARK, out=(math.sin(h_), -math.cos(h_), 0))
                c.face([(mid[0] + q * math.sin(w), mid[1] - q * math.cos(w), foot + 0.005) for w, q in ((a, 2.02), (a + 0.012, 2.02), (a + 0.012, 2.72), (a, 2.72))], "#a59d94", out=UP)
    for k in range(24):
        if k % 3:
            round_brick(c, lambda z: 2.81, TAU * k / 24 + 0.13, 0.18 + 0.33 * (k % 2), 0.55, 0.24, ("#c6bfb6", "#aca49b")[k % 2], mid)
    band = (top - foot) / 5
    split = foot + 2 * band
    c.at((*mid, 0)).lathe([(wall(foot), foot), (wall(foot + band), foot + band), (wall(split), split)], [red, white], 28, caps=False)
    turn = -0.12
    on(c, turn, wall(foot) - 0.05, foot, 0, mid)
    q = arch(-0.46, 0, 0.46, 1.78, 9)
    for k in range(5):
        a, b = -0.46 + 0.184 * k, -0.46 + 0.184 * (k + 1)

        def roof(x):
            return 1.32 + math.sqrt(max(0.0, 0.46 ** 2 - x * x))
        m = (a + b) / 2
        c.face([(a + 0.008, -0.06, 0), (b - 0.008, -0.06, 0), (b - 0.008, -0.06, roof(b)), (m, -0.06, roof(m)), (a + 0.008, -0.06, roof(a))], ("#f4b942", "#ffcd62", "#f7c04c")[k % 3], out=(0, -1, 0))
    c.plate(q, (), -0.045, "#b87a22")
    for x in (-0.12, 0.14):
        c.ball((x, -0.11, 0.80), 0.055, YELLOW_LIGHT, 8, 5)
    stone_arch(c, -0.46, 0, 0.46, 1.78, 0, 0.24, 0.30, ("#cbc4bb", "#bdb5ac", "#d6d0c7"), "#8f877f", 3, 7)
    on(c, turn, 2.74, 0, 0, mid)
    steps(c, 3, 1.05, 0.64, foot, "#c3bcb3", "#ddd7cf", 0.26)
    c.at((1.75, cy - 1.45, foot), (0, 0, 0.65)).snow((0, 0, 0), (0.62, 0.34, 0.26), 0.7, 12)
    c.at((-1.45, cy - 1.75, foot), (0, 0, -0.65)).snow((0, 0, 0), (0.42, 0.28, 0.24), 1.9, 12)
    c.at((0.6, cy + 2.3, foot)).snow((0, 0, 0), (0.7, 0.3, 0.2), 0.2, 12)
    c.at()
    parts.add(c, 0.0, 0, cy)

    def slit(c, turn, z):
        on(c, turn, wall(z), z, math.atan(0.105), mid)
        arch_window(c, 0, 0, 0.36, 0.66, 0.01, "#cfc7bc", "#efe9df", "#44506a", False, False, 0.075, 0.09, bulge=0.035)
        c.box((0, -0.05, -0.05), (0.50, 0.18, 0.10), "#e6dfd4", 0.03, skip=("+y",))
        c.at()
    c = Clay(sun)
    c.at((*mid, 0)).lathe([(wall(split), split), (wall(split + band), split + band), (wall(split + 2 * band), split + 2 * band), (wall(top), top)], [red, white, red], 28, caps=False)
    c.at()
    slit(c, -0.05, split + band + 0.18)
    slit(c, 0.95, split + 0.22)
    slit(c, 2.9, split + band + 0.2)
    slit(c, -2.0, split + 0.3)
    parts.add(c, split, 0, cy)
    # the gallery
    c = Clay(sun)
    blue, deep, light = "#4f8fbd", "#356d99", "#86b9dc"
    c.at((*mid, 0)).lathe([(1.40, top), (1.98, top + 0.02), (2.10, top + 0.10), (2.10, top + 0.30), (2.02, top + 0.38), (0.0, top + 0.38)], [deep, blue, blue, light, "#7fb0d2"], 30, caps=False)
    for k in range(10):
        a = TAU * k / 10 + 0.1
        on(c, a, wall(top - 0.4), 0, 0, mid)
        for x, o in ((-0.10, -1), (0.10, 1)):
            c.face([(x, 0.05, top - 0.55), (x, -0.13, top - 0.45), (x, -0.45, top - 0.10), (x, -0.45, top + 0.06), (x, 0.05, top + 0.06)], deep, out=(o, 0, 0))
        for (y0, z0), (y1, z1) in (((0.05, top - 0.55), (-0.13, top - 0.45)), ((-0.13, top - 0.45), (-0.45, top - 0.10)), ((-0.45, top - 0.10), (-0.45, top + 0.06))):
            c.face([(-0.10, y0, z0), (0.10, y0, z0), (0.10, y1, z1), (-0.10, y1, z1)], blue, out=(0, -1, -0.3))
    c.at()
    deck, rail = top + 0.38, 0.72
    ring = [(mid[0] + 1.96 * math.sin(TAU * k / 28), mid[1] - 1.96 * math.cos(TAU * k / 28), deck + rail) for k in range(28)]
    c.tube(ring, 0.075, light, 6, closed=True)
    for k in range(14):
        a = TAU * (k + 0.5) / 14
        x, y = mid[0] + 1.96 * math.sin(a), mid[1] - 1.96 * math.cos(a)
        c.stick((x, y, deck - 0.02), (x, y, deck + rail), 0.05, blue, 6, caps=False)
    c.at((*mid, 0)).lathe([(1.24, deck), (1.24, deck + 0.50)], red, 26, caps=False)
    c.at()
    drift(c, arc(1.62, deck, -2.4, -1.5, mid), 0.20, 0.14, 0.4, 0.0, 0.0, 0.24)
    drift(c, arc(1.62, deck, 0.6, 1.3, mid), 0.18, 0.13, 1.4, 0.0, 0.0, 0.24)
    parts.add(c, top - 0.02, 0, cy)
    # the lamp behind its glass
    c = Clay(sun)
    z = deck + 0.50
    h = 1.22
    c.at((*mid, 0)).lathe([(1.0, z), (1.34, z), (1.40, z + 0.06), (1.38, z + 0.20), (1.24, z + 0.26), (0.0, z + 0.27)], [GOLD_DARK, GOLD, GOLD, GOLD_LIGHT, "#b48a4a"], 26, caps=False)
    n = 8
    for k in range(n):  # the far panes, seen from the inside
        for i in range(3):
            a0, a1 = TAU * (k + i / 3) / n, TAU * (k + (i + 1) / 3) / n
            c.face([(1.16 * math.sin(a0), -1.16 * math.cos(a0), z + 0.25), (1.16 * math.sin(a1), -1.16 * math.cos(a1), z + 0.25), (1.16 * math.sin(a1), -1.16 * math.cos(a1), z + 0.25 + h), (1.16 * math.sin(a0), -1.16 * math.cos(a0), z + 0.25 + h)],
                   ["#fbeebc", "#fbeebc", "#a9dcf6", "#a9dcf6"] if i != 1 else ["#fff6d4", "#fff6d4", "#d6f1fd", "#d6f1fd"], [(-math.sin(a0), math.cos(a0), 0), (-math.sin(a1), math.cos(a1), 0)] * 1 + [(-math.sin(a1), math.cos(a1), 0), (-math.sin(a0), math.cos(a0), 0)])
    for k in range(n):
        a = TAU * k / n + TAU / n / 2
        x, y = 1.18 * math.sin(a), -1.18 * math.cos(a)
        c.stick((x, y, z + 0.2), (x, y, z + 0.27 + h), 0.07, GOLD, 7, caps=False)
    c.lathe([(0.36, z + 0.26), (0.36, z + 0.34), (0.26, z + 0.40), (0.0, z + 0.40)], ["#5f7468", "#8ba394", "#8ba394"], 14, caps=False)
    c.shade = None
    c.ball((0, 0, z + 0.80), 0.44, lambda i, k: ("#ffc94d", "#ffd96b", "#ffe88f", "#fff3b8", "#fffbe0", "#fffbe0", "#fff3b8")[min(i, 6)], 14, 7, kind="glow")
    c.shade = sun
    c.at()
    parts.add(c, z, 0, cy)
    # the golden dome
    c = Clay(sun)
    z += 0.25 + h
    c.at((*mid, 0)).lathe([(0.0, z + 0.02), (1.32, z)], "#9c6d1c", 26, caps=False)
    c.lathe([(1.28, z), (1.46, z + 0.04), (1.50, z + 0.12), (1.46, z + 0.22), (1.28, z + 0.26)], [GOLD_DARK, GOLD, GOLD_LIGHT, GOLD_LIGHT], 26, caps=False, kind="shine", sharp=60)
    dome = [(1.28 * math.cos(math.pi / 2 * k / 7) ** 0.9 if k < 7 else 0.0, z + 0.24 + 1.08 * math.sin(math.pi / 2 * k / 7)) for k in range(8)]
    c.lathe(dome, GOLD, 26, sharp=80, caps=False, kind="shine")
    for k in range(8):
        a = TAU * (k + 0.5) / 8
        c.tube([(q * math.sin(a), -q * math.cos(a), h_) for q, h_ in dome[:7]], 0.022, GOLD_DARK, 4, caps=False)
    zt = z + 1.28
    c.lathe([(0.30, zt - 0.02), (0.28, zt + 0.08), (0.13, zt + 0.16), (0.16, zt + 0.26), (0.10, zt + 0.36), (0.0, zt + 0.38)], [GOLD, GOLD_LIGHT, GOLD, GOLD_LIGHT, GOLD_LIGHT], 14, kind="shine", caps=False)
    c.at()
    pole(c, (*mid, zt + 0.30), 0.78, GOLD_DARK, kind="shine")
    flag(c, (0.04, cy, zt + 0.92), 0.95, 0.40, ("#4d9be0", "#ffd34d", "#f0584e"))
    drift(c, arc(0.92, z + 0.98, -1.5, 0.05, mid), 0.24, 0.13, 0.4, 0.08, 0.85, 0.2)
    drift(c, arc(0.92, z + 0.98, 1.1, 2.2, mid), 0.24, 0.13, 1.8, 0.08, 0.85, 0.2)
    drift(c, arc(0.95, z + 0.95, 3.2, 4.0, mid), 0.22, 0.13, 2.8, 0.08, 0.85, 0.2)
    parts.add(c, z, 0, cy)


# --- the castle ---

def merlons(c, a, b, z, color, edge, count, deep=0.34, tall=0.42, base=0.34):
    """A parapet with teeth from a to b (its middle line)."""
    a, b = Vector((*a, 0)), Vector((*b, 0))
    d = b - a
    turn = math.atan2(d.y, d.x)
    old = c.m.copy()
    m = (a + b) / 2
    c.at((m.x, m.y, 0), (0, 0, turn))
    long = d.length
    c.box((0, 0, z + base / 2), (long + deep, deep, base), color, 0.04, edge, skip=("-z",))
    w = (long + deep) / (2 * count - 1)
    for k in range(count):
        c.box((-(long + deep) / 2 + w * (2 * k + 0.5), 0, z + base + tall / 2 - 0.02), (w * 1.12 if 0 < k < count - 1 else w, deep, tall), color, 0.045, edge, skip=("-z",))
    c.m = old


def t_castle():
    parts = Parts("t_castle", 0.985)
    sand, dark, pale = "#e6d6bd", "#cdb999", "#f8eddb"
    brick_a, brick_b = "#d6c1a0", "#f2e4cc"
    foot, foot_l, foot_d = "#aaa199", "#c6beb5", "#857c76"
    w, yf, yb, h = 2.85, -1.95, 2.95, 3.05
    gate, gh, tx, ty, tr = 0.78, 2.15, 2.42, -2.10, 0.96
    c = Clay(sun)
    q = arch(-gate, 0, gate, gh, 10)
    for y, o, mark in ((yf, (0, -1, 0), 1), (yb, (0, 1, 0), -1)):
        c.plate([(-w, 0), (-gate, 0), *q[2:][::-1], (gate, 0), (w, 0), (w, h), (-w, h)], (), y, sand, o)
    c.wall(q, yf, (yf + yb) / 2, ("#cdbfa9", "#8d8078"), inside=True, sharp=60)
    c.wall(q, (yf + yb) / 2, yb, ("#8d8078", "#cdbfa9"), inside=True, sharp=60)
    for s in (-1, 1):
        c.face([(s * w, yf, 0), (s * w, yb, 0), (s * w, yb, h), (s * w, yf, h)], sand, out=(s, 0, 0))
        c.box((s * w, (yf + yb) / 2, 0.31), (0.24, yb - yf + 0.2, 0.62), foot, 0.05, foot_l, skip=("-z",))
        for y in (yf, yb):
            c.box((s * (gate + 0.3 + w + 0.1) / 2, y, 0.31), (w - gate - 0.2, 0.24, 0.62), foot, 0.05, foot_l, skip=("-z",))
    c.at(turn=(0, 0, FRONT))
    stone_arch(c, -gate, 0, gate, gh, yf, 0.34, 0.20, ("#b9b0a7", "#a89f96", "#c6beb5"), foot_d, 3, 9)
    c.at(turn=(0, 0, BACK))
    stone_arch(c, -gate, 0, gate, gh, -yb, 0.30, 0.16, ("#b9b0a7", "#a89f96", "#c6beb5"), foot_d, 2, 6)
    c.at()
    for x, z, col in ((-1.32, 1.75, brick_b), (-1.36, 1.98, brick_a), (-1.22, 2.55, brick_a), (1.24, 2.35, brick_b), (1.32, 2.12, brick_a), (1.30, 1.20, brick_a), (-1.32, 0.95, brick_b), (0.45, 2.78, brick_a), (-0.4, 2.82, brick_b)):
        brick(c, x, z, 0.38, 0.19, yf, col)
    for turn in (RIGHT, LEFT, BACK):
        c.at(turn=(0, 0, turn))
        half = yb if turn == BACK else w
        for x, z, col in ((-0.7, 2.35, brick_a), (-0.35, 2.12, brick_b), (0.05, 2.35, brick_b), (1.4, 1.35, brick_a), (1.75, 1.12, brick_b), (-0.2, 1.05, brick_a), (-0.65, 1.28, brick_b), (2.2, 2.3, brick_a), (0.9, 0.9, brick_b), (1.6, 2.55, brick_b)):
            if turn != BACK or abs(x) > 1.2:
                brick(c, x, z, 0.42, 0.20, -half, col)
    for s in (-1, 1):
        mid = (s * tx, ty)
        c.at((*mid, 0)).lathe([(tr + 0.14, 0), (tr + 0.14, 0.54), (tr + 0.06, 0.64), (tr, 0.64), (tr - 0.03, h + 0.1)], [foot, foot_l, foot_l, sand], 20, caps=False)
        c.at()
        for k in range(10):
            a = TAU * k / 10 + 0.2
            c.face([(mid[0] + (tr + 0.142) * math.sin(u), mid[1] - (tr + 0.142) * math.cos(u), z) for u, z in ((a, 0.02), (a + 0.022, 0.02), (a + 0.022, 0.54), (a, 0.54))], foot_d, out=(math.sin(a), -math.cos(a), 0))
        for a, z, col in ((0.35, 1.0, brick_a), (0.62, 1.22, brick_b), (0.95, 1.22, brick_a), (0.5, 2.9, brick_a), (-0.45, 1.6, brick_b), (-0.25, 1.35, brick_a), (0.1, 0.85, brick_b), (0.9, 2.2, brick_b), (-1.0, 2.4, brick_a), (-0.9, 0.95, brick_a), (0.75, 2.05, brick_a), (-0.7, 2.75, brick_b)):
            round_brick(c, lambda z: tr - 0.015, a, z, 0.36, 0.19, col, mid)
    parts.add(c, 0.0)
    # the deck with its teeth and the keep
    c = Clay(sun)
    c.box((0, (yf + yb) / 2, h + 0.06), (2 * w + 0.12, yb - yf + 0.12, 0.12), dark, 0.03, pale)
    c.face([(-w + 0.3, yf + 0.3, h + 0.125), (w - 0.3, yf + 0.3, h + 0.125), (w - 0.3, yb - 0.3, h + 0.125), (-w + 0.3, yb - 0.3, h + 0.125)], "#d9c6a6", out=UP)
    z = h + 0.10
    e = 0.14
    merlons(c, (-1.45, yf + e), (1.45, yf + e), z, sand, pale, 5)
    merlons(c, (w - e, -1.1), (w - e, yb - e), z, sand, pale, 6)
    merlons(c, (-w + e, yb - e), (-w + e, -1.1), z, sand, pale, 6)
    merlons(c, (w - e - 0.36, yb - e), (-w + e + 0.36, yb - e), z, sand, pale, 5)
    kx, ky, kw, kd, kh = -0.05, 0.95, 2.45, 2.25, 2.75
    c.box((kx, ky, z + kh / 2), (kw, kd, kh), sand, 0.05, pale, skip=("-z", "+z"))
    zt = z + kh
    a, b = Vector((kw / 2, kd / 2)), Vector((kw / 2 + 0.26, kd / 2 + 0.26))
    for turn, (hw, hd) in ((FRONT, (kw / 2, kd / 2)), (BACK, (kw / 2, kd / 2)), (RIGHT, (kd / 2, kw / 2)), (LEFT, (kd / 2, kw / 2))):
        c.at((kx, ky, 0), (0, 0, turn))
        n = 6
        for k in range(n):  # the slanting ledge under the crown
            u0, u1 = 2 * k / n - 1, 2 * (k + 1) / n - 1
            c.face([(u0 * hw, -hd, zt - 0.30), (u1 * hw, -hd, zt - 0.30), (u1 * (hw + 0.26), -hd - 0.26, zt), (u0 * (hw + 0.26), -hd - 0.26, zt)], ("#b9a58a", "#c9b698")[k % 2], out=(0, -1, -1))
        for x in (-0.48, 0.48):
            if turn in (FRONT, BACK) or x > 0:
                arch_window(c, x if turn in (FRONT, BACK) else 0.1, z + 1.35, 0.36, 0.66, -hd, "#d4c2a4", pale, "#4d4550", False, True, 0.075, 0.07)
        for x, q_ in ((-0.9, 1.1), (0.88, 2.2), (-0.86, 2.15), (0.1, 0.95), (0.75, 0.9)):
            brick(c, x, z + q_, 0.34, 0.17, -hd, brick_a)
    c.at((kx, ky, 0))
    c.box((0, 0, zt + 0.12), (kw + 0.52, kd + 0.52, 0.24), sand, 0.03, pale, under=dark)
    c.face([(-kw / 2 + 0.05, -kd / 2 + 0.05, zt + 0.245), (kw / 2 - 0.05, -kd / 2 + 0.05, zt + 0.245), (kw / 2 - 0.05, kd / 2 - 0.05, zt + 0.245), (-kw / 2 + 0.05, kd / 2 - 0.05, zt + 0.245)], "#cbb693", out=UP)
    c.at()
    hx, hy = kw / 2 + 0.10, kd / 2 + 0.10
    for p, q_, n in (((-hx, -hy), (hx, -hy), 4), ((hx, -hy + 0.32), (hx, hy - 0.32), 3), ((hx, hy), (-hx, hy), 4), ((-hx, hy - 0.32), (-hx, -hy + 0.32), 3)):
        merlons(c, (kx + p[0], ky + p[1]), (kx + q_[0], ky + q_[1]), zt + 0.22, sand, pale, n, 0.32, 0.40, 0.40)
    parts.add(c, h, 0, (yf + yb) / 2)
    # the two turrets
    blue, deep, light = "#3f86c6", "#2b629b", "#6fb0e4"
    for s, flags, lift in ((-1, ("#f26b4e", "#ff8a63", "#e2553f"), 0.0), (1, ("#3fae62", "#63c97c", "#319653"), 0.0)):
        c = Clay(sun)
        mid = (s * tx, ty)
        z = h + 0.10
        t = z + 1.25
        c.at((*mid, 0)).lathe([(tr - 0.03, z), (tr - 0.05, t), (tr + 0.08, t + 0.20), (tr + 0.08, t + 1.0)], [sand, "#b9a58a", sand], 20, caps=False)
        c.at()
        for a in (0.0, 1.35 * s if s > 0 else -1.35, 2.9):
            on(c, a, tr - 0.045, 0, 0, mid)
            arch_window(c, 0, z + 0.02, 0.30, 0.66, 0, "#d4c2a4", pale, "#4d4550", False, True, 0.085, 0.10, bulge=0.03)
        c.at()
        for k in range(8):  # small square windows under the roof
            on(c, TAU * k / 8, tr + 0.07, t + 0.68, 0, mid)
            c.face([(-0.12, -0.01, -0.13), (0.12, -0.01, -0.13), (0.12, -0.01, 0.22), (-0.12, -0.01, 0.22)], "#4d4550", out=(0, -1, 0))
            c.box((0, -0.02, -0.16), (0.32, 0.09, 0.06), pale, 0.0, skip=("+y",))
        c.at()
        for a, q_ in ((0.6, 0.35), (-0.55, 0.6), (0.75, 0.9), (-0.8, 0.2)):
            round_brick(c, lambda z: tr - 0.03, a, z + q_, 0.34, 0.18, brick_a, mid)
        zr = t + 0.98
        prof = [(1.16, zr + 0.04), (0.80, zr + 0.62), (0.44, zr + 1.35), (0.09, zr + 2.10)]
        c.at((*mid, 0)).lathe([(0.7, zr - 0.05), (1.13, zr - 0.05), (1.20, zr + 0.02), (1.14, zr + 0.10)], [deep, deep, blue], 20, caps=False)
        c.at()
        tiles(c, prof, 6, 12, (blue, "#387bb9", "#4a92d2"), deep, light, mid, 1.0, 0.045)
        c.at((*mid, 0)).lathe([(0.14, zr + 1.98), (0.10, zr + 2.14), (0.0, zr + 2.2)], light, 10, caps=False)
        c.at()
        for a, b, sd in ((-1.2, 0.0, 0.5), (0.7, 1.7, 1.9), (2.6, 3.8, 1.1)):
            drift(c, arc(1.06, zr + 0.20, a, b, mid), 0.22, 0.14, sd, 0.15, 0.98, 0.2)
        pole(c, (*mid, zr + 2.1), 1.05)
        flag(c, (mid[0] + 0.05, ty, zr + 2.90), 0.98, 0.46, flags)
        parts.add(c, z, *mid)


# --- the rocket ---

def t_rocket():
    parts = Parts("t_rocket")
    rx, ry, pad = -0.80, 0.0, 0.58
    mid = (rx, ry)
    grey, light, dark = "#a9adb8", "#cdd1da", "#80859a"
    # the pad: a disc with a tongue for the tower
    c = Clay(sun)
    r = 2.72
    tongue = 1.12
    ty = 0.45
    a0, a1 = math.asin((ty + tongue) / r), math.asin((ty - tongue) / r)
    q = [(rx + r * math.cos(a0 + (TAU + a1 - a0) * k / 34), ry + r * math.sin(a0 + (TAU + a1 - a0) * k / 34)) for k in range(35)] + [(3.42, ty - tongue), (3.42, ty + tongue)]
    lay(c, q, 0, pad, grey, 0.07, light)
    z = pad + 0.006

    def hoop(r0, r1, color, zz, n=30):
        for k in range(n):
            a, b = TAU * k / n, TAU * (k + 1) / n
            c.face([(rx + p * math.cos(u), ry + p * math.sin(u), zz) for p, u in ((r0, a), (r0, b), (r1, b), (r1, a))], color, out=UP)
    hoop(0.0001, 1.98, "#b9bdc8", z - 0.002, 30)
    hoop(1.98, 2.16, YELLOW, z)
    hoop(1.10, 1.16, "#dfe3ea", z, 24)
    for k in range(14):  # lights round the ring
        a = TAU * k / 14 + 0.12
        x, y = rx + 2.42 * math.cos(a), ry + 2.42 * math.sin(a)
        c.at((x, y, pad)).lathe([(0.10, 0.0), (0.085, 0.035), (0.0, 0.045)], ["#e09f2c", "#ffd766"], 8, caps=False)
    c.at()
    on(c, -0.25, r - 0.03, 0, 0, mid)
    steps(c, 3, 1.10, 0.62, pad, "#b9bdc8", light, 0.24, "#b1b5c1")
    c.at((2.35, ty - tongue + 0.02, 0))
    steps(c, 3, 0.85, 0.62, pad, "#b9bdc8", light, 0.22, "#b1b5c1")
    c.at()
    c.snow((3.0, ty - 0.98 + 0.25, pad), (0.36, 0.24, 0.12), 0.8, 12)
    c.snow((rx - 1.6, ry + 1.75, pad), (0.60, 0.30, 0.14), 1.8, 12)
    c.snow((2.1, ty + 0.9, pad), (0.7, 0.2, 0.12), 0.2, 12)
    parts.add(c, 0.0)
    # the tower with its arm
    c = Clay(sun)
    gx, gy, half = 2.62, 0.55, 0.60
    blue, white, red = "#3f86b8", "#f1ebe2", "#dc4a40"
    c.box((gx, gy, pad + 0.62), (1.50, 1.50, 1.24), red, 0.06, RED_LIGHT, skip=("-z",))
    for turn in (FRONT, RIGHT, LEFT, BACK):
        c.at((gx, gy, pad), (0, 0, turn))
        d = [(-0.34, 0.0), (0.34, 0.0), (0.34, 0.72), (0.24, 0.88), (-0.24, 0.88), (-0.34, 0.72)]
        c.plate(d, (), -0.76, "#4b8fc0")
        ring_frame(c, d, -0.75, 0.07, 0.05, "#c23b36", RED_LIGHT, 1)
        c.face([(-0.20, -0.765, 0.10), (-0.04, -0.765, 0.10), (0.18, -0.765, 0.78), (0.04, -0.765, 0.78)], "#7db8dd", out=(0, -1, 0))
    c.at()
    z = pad + 1.24
    tall = 1.28
    for k, (col, edge) in enumerate(((blue, "#6fb0dc"), (white, "#ffffff"), (red, RED_LIGHT))):
        z0 = z + k * tall
        for sx in (-1, 1):
            for sy in (-1, 1):
                c.box((gx + sx * half, gy + sy * half, z0 + tall / 2), (0.17, 0.17, tall), col, 0.03, edge, skip=("+z", "-z"))
        for turn in (FRONT, RIGHT, LEFT, BACK):
            c.at((gx, gy, 0), (0, 0, turn))
            c.box((0, -half, z0 + 0.07), (2 * half - 0.12, 0.12, 0.13), col, 0.0, skip=("-x", "+x"))
            c.box((0, -half, z0 + tall - 0.07), (2 * half - 0.12, 0.12, 0.13), YELLOW if k == 1 else col, 0.0, skip=("-x", "+x"))
            if turn == LEFT and k == 2:
                continue
            for s in (-1, 1):
                c.tube([(-s * (half - 0.05), -half + 0.02 * s, z0 + 0.12), (s * (half - 0.05), -half + 0.02 * s, z0 + tall - 0.12)], 0.052, edge if k == 1 else mix(col, "#ffffff", 0.12), 4, caps=False, up=(0, 1, 0))
        c.at().box((gx, gy, z0 + 0.05), (2 * half, 2 * half, 0.05), ("#b5453f", blue, "#b5453f")[k], 0.0)
    top = z + 3 * tall
    c.box((gx, gy, top + 0.11), (1.62, 1.62, 0.26), "#3f86b8", 0.07, "#7ab8e2")
    c.snow((gx, gy, top + 0.22), (0.80, 0.80, 0.17), 0.7, 16, drip=0.07)
    c.box((gx, gy, top + 0.46), (0.50, 0.50, 0.26), YELLOW, 0.05, YELLOW_LIGHT)
    c.stick((gx, gy, top + 0.55), (gx, gy, top + 1.42), 0.055, "#8b93a3", 7)
    c.ball((gx, gy, top + 1.50), 0.15, "#ee4740", 10, 7)
    az = z + 2 * tall + 0.52     # the arm, a beam of yellow bars to the hull
    reach, x1 = rx + 1.60, gx - 0.25
    ay = gy - 0.25
    c.box((gx - 0.18, ay, az), (0.62, 0.70, 0.62), "#2f6f9e", 0.05, "#5b9fd0")
    for y in (ay - 0.27, ay + 0.27):
        for zz in (az - 0.23, az + 0.23):
            c.box(((reach + x1) / 2, y, zz), (x1 - reach, 0.09, 0.09), YELLOW, 0.0, skip=("-x", "+x"))
        n = 6
        for k in range(n):
            u0, u1 = reach + (x1 - reach) * k / n, reach + (x1 - reach) * (k + 1) / n
            s = 1 if k % 2 else -1
            c.stick((u0, y, az - 0.2 * s), (u1, y, az + 0.2 * s), 0.034, YELLOW_LIGHT, 4, caps=False)
    for k in range(5):
        u = reach + (x1 - reach) * (k + 0.5) / 5
        for zz in (az - 0.23, az + 0.23):
            c.stick((u, ay - 0.27, zz), (u, ay + 0.27, zz), 0.03, YELLOW, 4, caps=False)
    c.box((reach - 0.02, ay, az), (0.26, 0.74, 0.70), "#7c8494", 0.05, "#a9b1c0")
    parts.add(c, pad, gx, gy)
    # the rocket stands on its own fins
    prof = [(0.98, 1.62), (1.18, 2.05), (1.38, 2.70), (1.50, 3.35), (1.56, 4.10), (1.555, 4.80), (1.48, 5.55), (1.34, 6.20), (1.13, 6.80), (0.90, 7.25), (0.68, 7.62), (0.42, 7.92), (0.20, 8.08), (0.0, 8.13)]

    def hull(z):
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
            if z <= z1:
                return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
        return 0.0
    white, white_l = "#e9f3f8", "#ffffff"

    def rivets(c, z, count, color, turn=0.0):
        for k in range(count):
            on(c, TAU * k / count + turn, hull(z) + 0.005, z, 0, mid)
            c.ball((0, 0, 0), 0.055, color, 5, 2, kind="shine", low=0.5, rot=(math.pi / 2, 0, 0))
        c.at()

    c = Clay(sun)
    c.at((*mid, 0)).lathe([(0.0, pad + 0.10), (0.42, pad + 0.10), (0.62, pad + 0.14), (0.62, pad + 0.30), (0.54, pad + 0.34), (0.54, pad + 0.42), (0.66, pad + 0.46), (0.66, pad + 0.62), (0.56, pad + 0.70), (0.56, 1.45)],
                           ["#4a4e5c", "#6d7386", "#8c92a4", "#6d7386", "#565b6b", "#6d7386", "#8c92a4", "#6d7386", "#565b6b"], 18, caps=False)
    c.lathe([(0.55, 1.38), (0.90, 1.38), (1.02, 1.50), (0.99, 1.68)], [GOLD_DARK, GOLD, GOLD_LIGHT], 24, caps=False)
    c.lathe([(hull(z), z) for z in (1.62, 2.05, 2.70, 3.30)], "#3f93c0", 26, kind="shine", caps=False)
    c.at()
    c.at((*mid, 0)).lathe([(hull(3.26) + 0.035, 3.26), (hull(3.34) + 0.035, 3.34)], "#2f6f9e", 26, caps=False)
    c.at()
    rivets(c, 3.08, 14, "#8fd0ee", 0.1)
    fin = [(1.30, 3.12), (1.62, 3.02), (1.92, 2.70), (2.14, 2.15), (2.24, 1.45), (2.20, pad), (1.86, pad), (1.78, 1.10), (1.58, 1.55), (1.10, 1.92)]
    for k in range(4):
        a = TAU * k / 4
        c.at((rx, ry, 0), (0, 0, a - math.pi / 2))
        c.block(fin, -0.17, 0.17, "#e4493f", "#c73b36", bevel=0.05, edge="#ff7d6c", sharp=45)
        # snow on its shoulder
        c.at((rx + 1.80 * math.sin(a), ry - 1.80 * math.cos(a), 2.93), (0.95, 0, a))
        c.snow((0, 0, -0.02), (0.20, 0.36, 0.13), 0.6 + k, 8, drip=0.10)
    c.at()
    parts.add(c, pad, *mid)
    c = Clay(sun)
    c.at((*mid, 0)).lathe([(hull(z), z) for z in (3.30, 3.70, 4.10, 4.80, 5.55, 5.95)], white, 26, kind="shine", caps=False)
    c.lathe([(hull(5.9) + 0.03, 5.90), (hull(5.98) + 0.03, 5.98)], "#b7c6d2", 26, caps=False)
    c.at()
    rivets(c, 3.50, 12, "#b9d3e2")
    on(c, 0.0, hull(4.65), 4.68, 0, mid)       # the porthole
    c.at((rx, ry - hull(4.65) + 0.10, 4.68), (math.pi / 2, 0, 0))
    c.lathe([(0.74, -0.15), (0.74, 0.14), (0.68, 0.19), (0.54, 0.19), (0.49, 0.13)], [GOLD_DARK, GOLD_LIGHT, GOLD, GOLD_DARK], 22, caps=False, sharp=30)
    c.lathe([(0.50, 0.12), (0.40, 0.19), (0.22, 0.24), (0.0, 0.26)], ["#4a86b4", "#5d9cc9", "#79b4db"], 20, caps=False, sharp=60, kind="lit")
    for k in range(8):
        a = TAU * k / 8 + 0.2
        c.ball((0.61 * math.cos(a), 0.61 * math.sin(a), 0.19), 0.045, GOLD_LIGHT, 6, 4)
    c.ball((-0.16, 0.20, 0.215), (0.12, 0.08, 0.02), "#e6f7ff", 8, 4, rot=(0, 0, 0.7))
    on(c, math.pi / 2, hull(4.5) - 0.06, 4.58, 0, mid)   # the hatch at the arm
    hatch = rect(-0.62, -0.75, 0.62, 0.75, 0.16)
    c.block(hatch, -0.10, 0.10, "#dceaf2", "#a9c0d0", back=False, bevel=0.035, edge=white_l)
    for x, y in ((-0.5, 0.6), (0.5, 0.6), (-0.5, -0.6), (0.5, -0.6)):
        c.ball((x, -0.10, y), 0.04, "#a9c0d0", 6, 4)
    for turn in (math.pi, -math.pi / 2):
        c.at((rx + (hull(4.65) - 0.10) * math.sin(turn), ry - (hull(4.65) - 0.10) * math.cos(turn), 4.68), (math.pi / 2, 0, turn))
        c.lathe([(0.52, -0.12), (0.52, 0.14), (0.46, 0.18), (0.36, 0.17), (0.33, 0.11)], [GOLD_DARK, GOLD_LIGHT, GOLD, GOLD_DARK], 16, caps=False)
        c.lathe([(0.34, 0.11), (0.2, 0.18), (0.0, 0.21)], ["#4a86b4", "#79b4db"], 14, caps=False, kind="lit", sharp=60)
    c.at()
    for a in (0.75, -0.85, 2.3):
        for z in (4.1, 4.65, 5.2):
            on(c, a, hull(z), z, 0, mid)
            c.ball((0, 0, 0), 0.05, "#b9d3e2", 5, 2, low=0.5, rot=(math.pi / 2, 0, 0))
    c.at()
    parts.add(c, 3.30, *mid)
    c = Clay(sun)
    c.at((*mid, 0)).lathe([(hull(z), z) for z in (5.95, 6.20, 6.50, 6.80, 7.05, 7.25)], RED, 26, kind="shine", caps=False)
    c.lathe([(hull(z), z) for z in (7.25, 7.45, 7.62, 7.80, 7.92, 8.03, 8.09, 8.13)], [GOLD, GOLD, GOLD, GOLD, GOLD_LIGHT, GOLD_LIGHT, GOLD_LIGHT], 24, kind="shine", sharp=60, caps=False)
    c.at()
    rivets(c, 6.12, 14, "#ff9c8c", 0.1)
    # a collar of snow round the golden tip
    n = 30
    grid = []
    for k in range(n + 1):
        a = TAU * k / n
        wave = 0.13 * math.sin(6 * a + 0.5) + 0.05 * math.sin(4 * a)
        row = []
        for z, off, up in ((7.02 + wave, 0.0, -0.8), (7.04 + wave, 0.12, 0.0), (7.25 + wave * 0.6, 0.16, 0.5), (7.48 + wave * 0.35, 0.09, 1.0), (7.56 + wave * 0.35, -0.01, 1.2)):
            rr = hull(z) + off
            row.append((Vector((rx + rr * math.sin(a), ry - rr * math.cos(a), z + off * 0.4)), Vector((math.sin(a), -math.cos(a), up))))
        grid.append(row)
    cols = (SNOW_LOW, "#e3eefa", SNOW, SNOW, "#eaf3fc")
    for a, b in zip(grid, grid[1:]):
        for i in range(4):
            c.face([a[i][0], b[i][0], b[i + 1][0], a[i + 1][0]], [cols[i], cols[i], cols[i + 1], cols[i + 1]], [a[i][1], b[i][1], b[i + 1][1], a[i + 1][1]])
    parts.add(c, 5.95, *mid)


# --- the bakery with the giant cupcake ---

def t_cupcake():
    parts = Parts("t_cupcake")
    w, yf, yb, h = 3.0, -2.35, 2.75, 3.0
    pink, dark, pale = "#f28fb0", "#d96f95", "#ffb9cf"
    wall, wall_d, wall_l = "#fbeac6", "#e8cf9e", "#fff7e4"
    c = Clay(sun)
    shops = [rect(-2.58, 0.80, -0.78, 2.24), rect(0.78, 0.80, 2.58, 2.24)]
    c.plate(rect(-w, 0, w, h), shops, yf, wall)
    for s in (-1, 1):
        c.face([(s * w, yf, 0), (s * w, yb, 0), (s * w, yb, h), (s * w, yf, h)], wall, out=(s, 0, 0))
    c.face([(-w, yb, 0), (w, yb, 0), (w, yb, h), (-w, yb, h)], wall, out=(0, 1, 0))
    deep = 0.50
    for q in shops:  # a box behind each of the two windows
        c.wall(q, yf, yf + deep, ("#e8cf9e", "#8fb9cc"), inside=True)
        m = (q[0][0] + q[1][0]) / 2
        c.face([(x, yf + deep, z) for x, z in q], ["#8cc3de", "#8cc3de", "#c3e6f4", "#c3e6f4"], out=(0, -1, 0))
        for t in (-0.45, 0.15):
            c.face([(m + t - 0.12, yf + deep - 0.01, 0.84), (m + t + 0.10, yf + deep - 0.01, 0.84), (m + t + 0.55, yf + deep - 0.01, 2.20), (m + t + 0.33, yf + deep - 0.01, 2.20)], "#dcf3fb", out=(0, -1, 0))
        ring_frame(c, q, yf, 0.11, 0.10, "#f3d9a4", wall_l)
        c.box((m, yf - 0.10, 0.70), (2.10, 0.26, 0.12), wall_l, 0.03, skip=("+y",))
    bread, crust = ("#c98a4b", "#a9683a", "#d9a05c"), "#f0c98a"
    c.box((-1.68, yf + 0.27, 1.50), (1.78, 0.40, 0.06), "#fff4dc", 0.0)
    for x, z, k in ((-2.10, 1.60, 0), (-1.28, 1.60, 2), (-2.08, 0.86, 1), (-1.30, 0.86, 0)):  # loaves
        c.ball((x, yf + 0.22, z + 0.07), (0.29, 0.17, 0.17), bread[k], 8, 5)
        for t in (-0.11, 0.0, 0.11):
            c.box((x + t, yf + 0.20, z + 0.215), (0.04, 0.16, 0.04), crust, 0.0, turn=(0, 0, 0.4), skip=("-z",))
    c.at((1.28, yf + 0.24, 0.81)).lathe([(0.20, 0), (0.05, 0.05), (0.05, 0.22), (0.27, 0.27), (0.27, 0.31), (0.0, 0.31)], "#ffffff", 14, caps=False)
    c.lathe([(0.15, 0.31), (0.21, 0.52)], [lambda i, k: ("#d9a05c", "#f0c98a")[k % 2]], 12, caps=False)
    c.lathe([(0.24, 0.50), (0.25, 0.60), (0.17, 0.68), (0.18, 0.76), (0.09, 0.86), (0.0, 0.93)], "#ff9fc0", 12, caps=False, sharp=80)
    c.ball((0, 0, 0.94), 0.06, "#e0304a", 7, 5)
    c.at((2.05, yf + 0.24, 0.81)).lathe([(0.20, 0), (0.29, 0.30), (0.31, 0.34), (0.20, 0.34)], [lambda i, k: ("#c98a4b", "#dda564")[k % 2], "#e8bb7c", "#a9683a"], 14, caps=False)
    for k in range(6):
        a = TAU * k / 6
        c.ball((0.16 * math.cos(a), 0.13 * math.sin(a), 0.38), 0.11, ("#fff0d0", "#ffe2b0")[k % 2], 6, 4)
    c.ball((0, 0, 0.47), 0.12, "#fff0d0", 7, 5)
    c.at()
    # the pink foot
    for a, b in ((-w - 0.10, -0.66), (0.66, w + 0.10)):
        c.box(((a + b) / 2, yf, 0.27), (b - a, 0.28, 0.54), pink, 0.06, pale, skip=("-z", "+y"))
    for turn, half, long, off in ((RIGHT, w, yb - yf, (yf + yb) / 2), (LEFT, w, yb - yf, -(yf + yb) / 2), (BACK, yb, 2 * w, 0)):
        c.at(turn=(0, 0, turn)).box((off, -half, 0.27), (long + 0.26, 0.28, 0.54), pink, 0.06, pale, skip=("-z", "+y"))
        for x in ((-1.35, 1.10) if turn != BACK else (-1.6, 1.6)):
            x += off
            q = arch(x - 0.52, 0.95, x + 0.52, 2.42, 6)
            pane(c, q, -half - 0.012)
            for t in (-0.22, 0.12):
                c.face([(x + t - 0.10, -half - 0.018, 1.0), (x + t, -half - 0.018, 1.0), (x + t + 0.26, -half - 0.018, 1.75), (x + t + 0.16, -half - 0.018, 1.75)], GLASS_LIGHT, out=(0, -1, 0), kind="lit")
            ring_frame(c, q, -half, 0.12, 0.11, "#f3d9a4", wall_l)
            c.box((x, -half - 0.035, 2.10), (0.06, 0.06, 0.64), pink, 0.0, skip=("+y", "+z", "-z"))
            c.box((x, -half - 0.04, 1.82), (1.04, 0.07, 0.07), pink, 0.0, skip=("+y", "+x", "-x"))
            c.box((x, -half - 0.09, 0.88), (1.36, 0.22, 0.12), wall_l, 0.03, skip=("+y",))
    # the door
    c.at((0, yf, 0.16))
    c.box((0, 0.0, 0.98), (1.24, 0.24, 2.06), "#e9a63a", 0.04, YELLOW_LIGHT, skip=("-z", "+y"))
    c.box((0, -0.10, 0.95), (0.96, 0.12, 1.88), "#f5b544", 0.04, "#ffd07a", skip=("-z", "+y"))
    q = rect(-0.33, 0.92, 0.33, 1.70, 0.12)
    pane(c, q, -0.172)
    ring_frame(c, q, -0.16, 0.05, 0.04, "#e09a30", "#ffe0a0")
    c.face([(-0.16, -0.178, 0.98), (-0.02, -0.178, 0.98), (0.20, -0.178, 1.60), (0.06, -0.178, 1.60)], GLASS_LIGHT, out=(0, -1, 0), kind="lit")
    c.box((0, -0.17, 0.48), (0.62, 0.04, 0.50), "#eba538", 0.015, "#ffd07a", skip=("+y",))
    c.ball((0.38, -0.21, 0.86), 0.065, YELLOW_LIGHT, 8, 5)
    c.at().box((0, yf - 0.36, 0.08), (1.50, 0.72, 0.16), "#c3bcb3", 0.04, "#ddd7cf", skip=("-z",))
    # the awning
    m, z0, z1, out = 11, h - 0.16, h - 0.72, 0.78
    for k in range(m):
        a, b = -3.05 + 6.1 * k / m, -3.05 + 6.1 * (k + 1) / m
        ta, tb = a * 0.95, b * 0.95
        col, low = (pink, dark) if k % 2 == 0 else ("#fff3da", "#e9d3ac")
        pts = [(yf - 0.02, z0), (yf - out * 0.55, z0 - 0.20), (yf - out, z1)]
        for i in range(2):
            (y0, e0), (y1, e1) = pts[i], pts[i + 1]
            u = [ta + (a - ta) * j / 2 for j in (i, i + 1)] + [tb + (b - tb) * j / 2 for j in (i, i + 1)]
            n0, n1 = Vector((0, -0.45 - 0.25 * i, 1)), Vector((0, -0.7 - 0.5 * i, 1))
            c.face([(u[0], y0, e0), (u[2], y0, e0), (u[3], y1, e1), (u[1], y1, e1)], [col, col, mix(col, "#ffffff", 0.18), mix(col, "#ffffff", 0.18)], [n0, n0, n1, n1])
        c.face([(ta, pts[0][0], z0 - 0.05), (tb, pts[0][0], z0 - 0.05), (b, pts[2][0], z1 - 0.04), (a, pts[2][0], z1 - 0.04)], low, out=(0, 0.6, -1))
        e = (b - a) / 2
        hang = [(a, z1)] + [(a + e - e * math.cos(math.pi * i / 5), z1 - 0.12 - 0.19 * math.sin(math.pi * i / 5)) for i in range(6)] + [(b, z1)]
        c.face([(x, pts[2][0], z) for x, z in hang], col, out=(0, -1, 0))
        c.face([(x, pts[2][0] + 0.02, z) for x, z in hang], low, out=(0, 1, 0))
    for s in (-1, 1):
        c.face([(s * 2.90, yf, z0), (s * 3.05, yf - out, z1), (s * 3.05, yf - out, z1 - 0.12), (s * 2.92, yf, z1 - 0.12)], pink, out=(s, 0, 0))
        c.face([(s * 2.89, yf, z0), (s * 3.04, yf - out, z1), (s * 3.04, yf - out, z1 - 0.12), (s * 2.91, yf, z1 - 0.12)], dark, out=(-s, 0, 0))
    parts.add(c, 0.0, 0, (yf + yb) / 2)
    # the parapet with the sign
    c = Clay(sun)
    my = (yf + yb) / 2
    c.box((0, my, h + 0.05), (2 * w + 0.26, yb - yf + 0.26, 0.26), pink, 0.07, pale, skip=("+z",))
    t = h + 1.0
    lay(c, [(-w, yf), (w, yf), (w, yb), (-w, yb)], h + 0.10, t, wall, 0.0, hole=[(-w + 0.28, yf + 0.28), (w - 0.28, yf + 0.28), (w - 0.28, yb - 0.28), (-w + 0.28, yb - 0.28)], bottom=False)
    c.face([(-w + 0.2, yf + 0.2, h + 0.36), (w - 0.2, yf + 0.2, h + 0.36), (w - 0.2, yb - 0.2, h + 0.36), (-w + 0.2, yb - 0.2, h + 0.36)], "#e2c08a", out=UP)
    lay(c, [(-w - 0.07, yf - 0.07), (w + 0.07, yf - 0.07), (w + 0.07, yb + 0.07), (-w - 0.07, yb + 0.07)], t - 0.10, t + 0.04, pale, 0.04, wall_l, hole=[(-w + 0.27, yf + 0.27), (w - 0.27, yf + 0.27), (w - 0.27, yb - 0.27), (-w + 0.27, yb - 0.27)])
    r = 0.92
    sign = [(-r, h + 0.18), (r, h + 0.18)] + [(r * math.cos(math.pi * k / 14), h + 0.72 + r * math.sin(math.pi * k / 14)) for k in range(15)]
    c.block(sign, yf - 0.14, yf + 0.26, wall, pink)
    edge = [(x, z) for x, z in sign[1:]] + [sign[0]]
    c.tube([(x * 1.03, yf - 0.05, z) for x, z in edge], 0.115, pink, 5, up=(0, 1, 0))
    c.tube([(x * 1.03, yf + 0.20, z) for x, z in edge], 0.105, pale, 4, up=(0, 1, 0))
    # the little cupcake on it
    c.at((0, yf - 0.14, h + 0.36), size=(1, 0.34, 1))
    c.lathe([(0.23, 0), (0.35, 0.40)], [lambda i, k: ("#e0a350", "#f5c877")[k % 2]], 16)
    c.lathe([(0.39, 0.38), (0.45, 0.46), (0.40, 0.58), (0.31, 0.62), (0.33, 0.70), (0.25, 0.80), (0.12, 0.88), (0.0, 0.92)], ["#ffd9e6", "#ff9fc0", "#fff0f5", "#ffc4d8", "#ff9fc0", "#fff0f5", "#fff0f5"], 16, sharp=80)
    c.ball((0, -0.05, 0.98), 0.13, "#e0304a", 9, 6)
    c.at()
    flags = ("#ffc23c", "#ff7f9f", "#3fb8a6")
    for a, b in ((-w + 0.05, -r - 0.10), (r + 0.10, w - 0.05)):
        bunting(c, (a, yf - 0.08, t - 0.16), (b, yf - 0.08, t - 0.16), 0.17, flags, 5, 0.26)
    for s in (-1, 1):
        for a, b in ((yf + 0.08, my), (my, yb - 0.08)):
            bunting(c, (s * (w + 0.08), a, t - 0.16), (s * (w + 0.08), b, t - 0.16), 0.18, flags, 5, 0.26)
    z = t + 0.02
    e = 0.12
    drift(c, [(-0.2, yb - e, z), (-w + e, yb - e, z), (-w + e, yf + e, z), (-r - 0.12, yf + e, z)], 0.25, 0.20, 0.5, 0.18, 0.0, 0.46)
    drift(c, [(r + 0.15, yf + e, z), (w - e, yf + e, z), (w - e, yb - e, z), (0.6, yb - e, z)], 0.25, 0.20, 1.4, 0.18, 0.0, 0.46)
    parts.add(c, h - 0.08, 0, my)
    # the giant cupcake: a pleated paper cup and the cake
    c = Clay(sun)
    mid = (0, my + 0.05)
    z0, z1 = h + 0.36, h + 2.40
    n = 28

    def cup(k, t, off=0.0):
        a = TAU * k / (2 * n)
        rr = 1.62 + 0.72 * t + (0.075 if k % 2 else -0.055) * (0.6 + 0.4 * t) + off
        return Vector((mid[0] + rr * math.sin(a), mid[1] - rr * math.cos(a), z0 + (z1 - z0) * t + (0.10 if k % 2 and t > 0.9 else 0.0)))
    for k in range(2 * n):
        lit = k % 2 == 0
        a = TAU * (k + 0.5) / (2 * n)
        col = ("#f07fa6", "#ffb3cb") if lit else ("#ffa9c5", "#ffd0df")
        c.face([cup(k, 0), cup(k + 1, 0), cup(k + 1, 1), cup(k, 1)], [col[0], col[0], col[1], col[1]], out=(math.sin(a), -math.cos(a), 0))
        c.face([cup(k, 1), cup(k + 1, 1), cup(k + 1, 0.85, -0.06), cup(k, 0.85, -0.06)], "#e58aa9", out=(-math.sin(a), math.cos(a), 0.3))
    c.at((*mid, 0)).lathe([(2.10, z1 - 0.42), (2.24, z1 - 0.10), (2.34, z1 + 0.12), (2.32, z1 + 0.34), (2.1, z1 + 0.50), (0.0, z1 + 0.62)], ["#d2944c", "#e0a458", "#efb96c", "#f7ca86", "#f7ca86"], 30, sharp=80, caps=False)
    c.at()
    parts.add(c, z0, *mid)
    # the icing: a swirl
    c = Clay(sun)
    zi = z1 + 0.48
    around, rows = 32, 23
    tall = 2.20

    def icing(k, i):
        """Three fat rolls winding up, closed at the top."""
        a, t = TAU * k / around, min(i / (rows - 2), 1.0)
        turn = 3.0 * t + a / TAU
        roll = math.sqrt(max(0.0, 1 - (2 * (turn % 1.0) - 1) ** 2))
        first = math.sqrt(max(0.0, 1 - (2 * min(3.4 * t + 0.16, 0.5) - 1) ** 2))   # the lowest one goes straight round
        k_ = smooth(0.10, 0.26, t)
        bulge = first * (1 - k_) + roll * k_
        bulge += (1 - bulge) * smooth(0.86, 0.97, t)
        rr = 2.54 - 1.34 * t - 0.40 * (1 - bulge)
        z = zi + tall * t - 0.07 * bulge
        if i <= 2:
            z += (0.11 * math.sin(6 * a) + 0.05 * math.sin(4 * a + 1)) * (1 - i * 0.4) - 0.14 * (1 - i / 3)
        if i > rows - 2:
            rr, z, bulge = (0.0, z + 0.14, 1.0) if i == rows else (rr * 0.62, z + 0.12, 1.0)
        return Vector((mid[0] + rr * math.sin(a), mid[1] - rr * math.cos(a), z)), bulge
    pts = [[icing(k, i) for i in range(rows + 1)] for k in range(around)]

    def norm(k, i):
        u = pts[(k + 1) % around][i][0] - pts[k - 1][i][0]
        v = pts[k][min(i + 1, rows)][0] - pts[k][max(i - 1, 0)][0]
        q = u.cross(v)
        return q if q.length > 1e-6 else UP
    ice_d, ice, ice_l = "#e98bb0", "#ffa9c8", "#ffcfe0"
    for k in range(around):
        for i in range(rows):
            quad = [(k, i), ((k + 1) % around, i), ((k + 1) % around, i + 1), (k, i + 1)]
            cols = [mix(ice_d, ice, min(1.0, pts[a][b][1] * 1.5)) if pts[a][b][1] < 0.66 else mix(ice, ice_l, (pts[a][b][1] - 0.66) * 2.4) for a, b in quad]
            c.face([pts[a][b][0] for a, b in quad], cols, [norm(a, b) for a, b in quad])
    # under the hem
    for k in range(around):
        a, b = pts[k][0][0], pts[(k + 1) % around][0][0]
        c.face([a, b, Vector((mid[0], mid[1], zi + 0.25)) + (b - Vector((mid[0], mid[1], b.z))) * 0.9, Vector((mid[0], mid[1], zi + 0.25)) + (a - Vector((mid[0], mid[1], a.z))) * 0.9], ice_d, out=(0, 0, -1))
    colors = ("#ffd54a", "#4fc4d8", "#f0465e", "#ffd54a", "#4fc4d8", "#f0465e", "#7bd38a")
    count = 0
    for i, m, shift in ((3, 11, 0), (8, 9, 0.4), (13, 7, 0.1), (18, 5, 0.3)):
        for j in range(m):
            k = int(around * (j + shift) / m + (j % 2)) % around
            row = max(range(i - 2, i + 3), key=lambda b: pts[k][b][1])
            p, q = pts[k][row][0], norm(k, row).normalized()
            side = Vector((q.y, -q.x, 0)).normalized()
            d = (side * math.cos(count * 1.9) + q.cross(side) * math.sin(count * 1.9)) * 0.15
            p = p + q * 0.03
            c.tube([p - d, p + d], 0.06, colors[count % 7], 5)
            count += 1
    zc = zi + tall + 0.30
    c.at((*mid, 0)).lathe([(0.0, zc - 0.62), (0.34, zc - 0.55), (0.56, zc - 0.30), (0.66, zc + 0.02), (0.60, zc + 0.34), (0.38, zc + 0.52), (0.18, zc + 0.50), (0.0, zc + 0.42)], "#dc2744", 18, sharp=100, kind="shine")
    c.at()
    c.ball((mid[0] - 0.30, mid[1] - 0.48, zc + 0.26), (0.13, 0.06, 0.10), "#ff9aa8", 8, 5, rot=(0.4, 0, -0.5))
    c.tube([(mid[0], mid[1], zc + 0.42), (mid[0] + 0.08, mid[1], zc + 0.80), (mid[0] + 0.30, mid[1], zc + 1.10), (mid[0] + 0.66, mid[1], zc + 1.28)], [0.05, 0.05, 0.055, 0.075], "#8a5230", 7, steps=3)
    parts.add(c, zi - 0.12, *mid)


TOWN = {f.__name__: f for f in (t_fire, t_windmill, t_lighthouse, t_castle, t_rocket, t_cupcake)}

if __name__ == "__main__":
    build(TOWN, EXTRA)
