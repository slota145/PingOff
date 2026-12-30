"""Pieces of the six old houses of the building site (docs/references/site_houses.jpg): assets/models/site/b_*.glb and rubble.glb.
Every piece is one mesh "Block" with one surface, fills a cube of 1.6 m and has its origin in the middle of it; the front is -Y. The game draws them as
instances (150 at once: at most 260 triangles each). Colours are painted; only the box of b_balcony and the rubble are white, for the game's colour.
b_leg, b_tank and b_cone are quarters: as they are they stand in the front right cell of four, their round side looks to +X -Y.
Usage: tools/blender/build.sh "site_blocks.py [id ...]" """
import math
import os
import random
import sys

from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_clay import SNOW, Clay, arch, build, made, mix, rect, shrink, smooth  # noqa: E402

H, B = 0.79, 0.09
FRONT, BACK, RIGHT, LEFT = 0.0, math.pi, math.pi / 2, -math.pi / 2
SIDES = (FRONT, BACK, RIGHT, LEFT)
HOLE, HOLE_DEEP = "#4a3a3c", "#2d2530"
WOODS = ("#c0843f", "#d29a52", "#b2743a", "#c98f4a")
WOOD_DARK, WOOD_GAP, WOOD_LIGHT = "#8a5a31", "#5f3b22", "#d6a266"
TEAL, TEAL_DARK = "#5a9ea3", "#3f7f86"
BRICKS = ("#ec8055", "#e26d44", "#f19264", "#da6642", "#ee8a5b")
WORKS = ("#d65f48", "#c9523f", "#df6d50", "#e07a58", "#cf5843")
JOINT, WORKS_JOINT = "#b04f33", "#96392e"
CREAM, CREAM_DARK, CREAM_LIGHT = "#ecd9ae", "#cdb585", "#f8ecca"
GREY, GREY_LIGHT, GREY_DARK, CRACK = "#b3b4b7", "#cbccce", "#8d8f95", "#7d7f87"
TILES = ("#e0483c", "#d23d34", "#e9574a", "#da4238")
TILE_LOW = "#a32a28"
BOLT = "#6f747e"


def light(p, n, c):
    """A little darker towards the bottom of the cell and lighter on top, so that a wall is not flat."""
    return mix(mix(c, "#4a2f4a", 0.14 * smooth(0.4, -0.9, p.z)), "#fff4dc", 0.10 * max(0.0, n.z))


def grain(p, n, c):
    """Wood: soft stripes along the boards in every way."""
    s = math.sin(p.x * 5.1 + p.y * 4.3 + p.z * 31.0)
    return light(p, n, mix(c, WOOD_LIGHT if s > 0 else WOOD_DARK, 0.16 * abs(s)))


def core(c, half=H, color=GREY, edge=None, bevel=B, holes=None, skip=(), under=None):
    """The rounded cube. holes = {turn of a side: outline of the hole in it}."""
    holes = holes or {}
    c.at().box((0, 0, 0), (2 * half,) * 3, color, bevel, edge, skip=skip, under=under)
    c.faces = [f for f in c.faces if not any(_on_side(f, turn, half) for turn in holes)]
    for turn, hole in holes.items():
        c.at(turn=(0, 0, turn)).plate(rect(-half + bevel, -half + bevel, half - bevel, half - bevel), [hole], -half, color)
    return c.at()


def _on_side(f, turn, half):
    way = Vector((math.sin(turn), -math.cos(turn), 0))
    return all(abs(p.dot(way) - half) < 1e-4 for p in f[0]) and all(n.dot(way) > 0.999 for n in f[1])


def hollow(c, hole, y=-H, deep=0.32, side="#7d6660", end=HOLE_DEEP):
    """The inside of a hole in the side the clay is turned to."""
    c.wall(hole, y, y + deep, (side, HOLE), inside=True, sharp=60)
    c.plate(hole, (), y + deep, end)


def plank(c, at, long, high, turn=0.0, color="#cf9558", thick=0.05, bolts=True):
    """A board nailed on."""
    c.box(at, (long, thick, high), color, 0.0, skip=("+y",), turn=(0, turn, 0))
    if bolts:
        for s in (-1, 1):
            x, z = at[0] + s * (long / 2 - 0.09) * math.cos(turn), at[2] - s * (long / 2 - 0.09) * math.sin(turn)
            spot(c, x, at[1] - thick / 2, z)


def spot(c, x, y, z, r=0.032, color=BOLT):
    """The head of a nail: a small rhomb."""
    c.face([(x - r, y - 0.004, z), (x, y - 0.004, z - r), (x + r, y - 0.004, z), (x, y - 0.004, z + r)], color, out=(0, -1, 0))


def slabs(c, quads, colors, y, lift=0.02, side=None):
    """Flat boards or bricks on a side: (x0, z0, x1, z1[, colour]); with an upper and a lower edge when side is given."""
    for i, q in enumerate(quads):
        x0, z0, x1, z1 = q[:4]
        col = q[4] if len(q) > 4 else colors[i % len(colors)]
        e = lift * 0.8
        c.face([(x0, y - lift, z0 + e), (x1, y - lift, z0 + e), (x1, y - lift, z1 - e), (x0, y - lift, z1 - e)], col, out=(0, -1, 0))
        if side is not None:
            for z, s in ((z0, 1), (z1, -1)):
                c.face([(x0, y, z), (x1, y, z), (x1, y - lift, z + e * s), (x0, y - lift, z + e * s)], side if s > 0 else mix(col, "#ffffff", 0.18), out=(0, -0.7, -s))


def done(c):
    made("Block", [c.part()])


# --- bricks ---

IN = H - 0.02  # the block behind the bricks, which stand out by 2 cm
G = 0.02       # half of a joint


def rows(count=3, w=H - 0.055, shift=0, cuts=((0.05,), (-0.36, 0.36))):
    """The bricks of one side."""
    out = []
    high = 2 * w / count
    for r in range(count):
        line = (-w, *cuts[(r + shift) % 2], w)
        z = -w + high * r
        out += [(line[k] + (G if k else 0), z + G, line[k + 1] - (G if k < len(line) - 2 else 0), z + high - G) for k in range(len(line) - 1)]
    return out


def around(c, hole, w=H - 0.055, count=3):
    """The bricks of a side with a hole (x0, z0, x1, z1) in it."""
    x0, z0, x1, z1 = hole
    out = []
    if z0 > -w + 0.1:
        out += [(-w, -w, -0.10 - G, z0 - 0.01), (-0.10 + G, -w, w, z0 - 0.01)]
    low, top = max(z0, -w), z1
    high = (top - low) / count
    for k in range(count):
        a, b = low + high * k + (G if k else 0.0), low + high * (k + 1) - (G if k < count - 1 else 0.0)
        out += [(-w, a, x0 - 0.01, b), (x1 + 0.01, a, w, b)]
    if z1 < w - 0.1:
        out += [(-w, z1 + 0.02, 0.18 - G, w), (0.18 + G, z1 + 0.02, w, w)]
    return out


def bricks_on(c, turns, colors=BRICKS, joint=JOINT, thick=True, special=None):
    for i, turn in enumerate(turns):
        c.at(turn=(0, 0, turn))
        q = rows(shift=0 if turn in (FRONT, BACK) else 1)
        if special:
            q = [(*b, special[1]) if k == special[0] + i else b for k, b in enumerate(q)]
        slabs(c, q, colors[i:] + colors[:i], -IN, side=joint if thick else None)
    c.at()


def brick_core(c, joint=JOINT, holes=None):
    return core(c, IN, joint, mix(joint, "#e0714e", 0.55), 0.075, holes)


def b_brick():
    c = brick_core(Clay(light))
    bricks_on(c, SIDES)
    done(c)


def b_brickedge():
    c = brick_core(Clay(light))
    w, high = H - 0.055, 2 * (H - 0.055) / 3
    q = []
    long, short = 0.46, 0.27
    for r in range(3):
        a = long if r % 2 == 0 else short
        z = -w + high * r
        if r % 2 == 0:
            q.append((-w + a + G, z + G, w - a - G, z + high - G))
        else:
            q += [(-w + a + G, z + G, -G, z + high - G), (G, z + G, w - a - G, z + high - G)]
        for s in (-1, 1):  # a stone round the corner: front, edge, side
            y, e, b = -H, 0.055, short if r % 2 == 0 else long
            z0, z1 = z + G * 0.6, z + high - G * 0.6
            col = (CREAM, CREAM_LIGHT, "#e4cf9f")[(r + (s > 0)) % 3]
            f, d = (0, -1, 0), (s, 0, 0)
            c.at().face([(s * (w - a), y, z0), (s * (H - e), y, z0), (s * (H - e), y, z1), (s * (w - a), y, z1)], col, out=f)
            c.face([(s * (H - e), y, z0), (s * H, y + e, z0), (s * H, y + e, z1), (s * (H - e), y, z1)], CREAM_LIGHT, [f, d, d, f])
            c.face([(s * H, y + e, z0), (s * H, -w + b, z0), (s * H, -w + b, z1), (s * H, y + e, z1)], col, out=d)
            for zz, up in ((z0, -1), (z1, 1)):
                c.face([(s * (w - a), y, zz), (s * (H - e), y, zz), (s * H, y + e, zz), (s * H, -w + b, zz), (s * (IN - 0.05), -w + b, zz), (s * (w - a), -IN + 0.05, zz)], CREAM_DARK, out=(0, 0, up))
    slabs(c, q, BRICKS, -IN, side=JOINT)
    bricks_on(c, (BACK,), thick=False)
    for turn, s in ((RIGHT, -1), (LEFT, 1)):  # the front edge is at the left of the right side
        c.at(turn=(0, 0, turn))
        q = []
        for r in range(3):
            b = short if r % 2 == 0 else long
            z = -w + high * r
            x0, x1 = sorted((s * (w - b - G), -s * w))
            mid = (x0 + x1) / 2 + 0.12 * (-1) ** r
            q += [(x0, z + G, mid - G, z + high - G), (mid + G, z + G, x1, z + high - G)]
        slabs(c, q, BRICKS, -IN)
    done(c)


def frame(c, x0, z0, x1, z1, t=0.12, y=-H, color=CREAM, low=True, out=0.05):
    """A frame of four (or three) beams round a hole."""
    c.box(((x0 + x1) / 2, y - out / 2, z1 + t / 2), (x1 - x0 + 2 * t + 0.10, out + 0.03, t), CREAM_LIGHT if color == CREAM else color, 0.0, skip=("+y",))
    for x in (x0 - t / 2, x1 + t / 2):
        c.box((x, y - out / 2, (z0 + z1) / 2), (t, out, z1 - z0), color, 0.0, skip=("+y", "-z", "+z"))
    if low:
        c.box(((x0 + x1) / 2, y - out / 2 - 0.02, z0 - t / 2), (x1 - x0 + 2 * t + 0.10, out + 0.06, t), CREAM_LIGHT if color == CREAM else color, 0.0, skip=("+y",))


def b_brickwindow():
    hole = (-0.30, -0.28, 0.30, 0.36)
    c = brick_core(Clay(light), holes={FRONT: rect(*hole), BACK: rect(*hole)})
    for turn in (FRONT, BACK):
        c.at(turn=(0, 0, turn))
        hollow(c, rect(*hole), -IN)
        c.box((0, -IN + 0.05, 0.04), (0.06, 0.04, 0.64), CREAM_DARK, 0.0, skip=("+y", "-z", "+z"))
        slabs(c, around(c, (-0.42, -0.40, 0.42, 0.48)), BRICKS, -IN)
        frame(c, *hole, y=-IN, out=0.06)
        plank(c, (0, -H - 0.05, 0.02), 1.0, 0.16, -0.55 if turn == FRONT else 0.5, bolts=turn == FRONT)
    bricks_on(c, (RIGHT, LEFT), thick=False)
    done(c)


def b_brickdoor():
    z1 = 0.46
    hole = rect(-0.36, -IN + 0.075, 0.36, z1)
    c = brick_core(Clay(light), holes={FRONT: hole})
    c.at()
    c.wall(hole, -IN, -IN + 0.13, (CREAM_DARK, "#7a5230"), inside=True)
    for k in range(4):
        x0 = -0.36 + 0.18 * k
        c.face([(x0 + 0.008, -IN + 0.13, -H + 0.09), (x0 + 0.172, -IN + 0.13, -H + 0.09), (x0 + 0.172, -IN + 0.13, z1), (x0 + 0.008, -IN + 0.13, z1)], WOODS[k], out=(0, -1, 0))
    c.plate(hole, (), -IN + 0.135, WOOD_GAP)
    for z in (-0.46, 0.22):
        c.box((0, -IN + 0.11, z), (0.70, 0.05, 0.12), WOOD_DARK, 0.0, skip=("+y", "-x", "+x"))
    c.ball((0.25, -IN + 0.06, -0.14), 0.062, "#f2b83c", 6, 4)
    slabs(c, around(c, (-0.50, -H, 0.50, 0.60)), BRICKS, -IN, side=JOINT)
    frame(c, -0.36, -H + 0.06, 0.36, z1, 0.13, -IN, low=False, out=0.08)
    c.box((0, -H - 0.12, -H + 0.055), (1.12, 0.26, 0.11), GREY, 0.0, skip=("+y",))
    c.box((0, -H - 0.06, -H + 0.15), (0.94, 0.16, 0.09), GREY_LIGHT, 0.0, skip=("+y", "-z"))
    bricks_on(c, (BACK, RIGHT, LEFT), thick=False)
    done(c)


def b_chimney():
    c = Clay(light)
    r, z1 = 0.42, 0.42
    c.box((0, 0, (z1 - H) / 2), (2 * r - 0.03, 2 * r - 0.03, z1 + H), JOINT, 0.04, "#d0684a", skip=("+z",))
    for i, turn in enumerate(SIDES):
        c.at(turn=(0, 0, turn))
        q, n = [], 4
        for k in range(n):
            z, high, w = -H + 0.02 + (z1 + H - 0.02) * k / n, (z1 + H - 0.02) / n, r - 0.05
            m = 0.12 if (k + i) % 2 else -0.12
            q += [(-w, z + G, m - G, z + high - G), (m + G, z + G, w, z + high - G)]
        slabs(c, q, BRICKS[i:] + BRICKS[:i], -r + 0.015, 0.018)
    c.at().box((0, 0, 0.58), (1.12, 1.12, 0.34), "#e8805a", 0.06, "#f09a72", skip=("+z",))
    for turn in SIDES:  # the top with its hole
        c.at(turn=(0, 0, turn))
        c.face([(-0.50, -0.50, 0.75), (0.50, -0.50, 0.75), (0.27, -0.27, 0.75), (-0.27, -0.27, 0.75)], "#f09a72", out=(0, 0, 1))
        c.face([(-0.27, 0.27, 0.75), (0.27, 0.27, 0.75), (0.27, 0.27, 0.45), (-0.27, 0.27, 0.45)], ["#a9503a", "#a9503a", HOLE_DEEP, HOLE_DEEP], out=(0, -1, 0))
        c.face([(-0.50, -0.50, 0.75), (0.50, -0.50, 0.75), (0.56, -0.56, 0.69), (-0.56, -0.56, 0.69)], "#f3a57e", [(0, 0, 1), (0, 0, 1), (0, -1, 0), (0, -1, 0)])
    c.at().face([(-0.27, -0.27, 0.45), (0.27, -0.27, 0.45), (0.27, 0.27, 0.45), (-0.27, 0.27, 0.45)], HOLE_DEEP, out=(0, 0, 1))
    done(c)


# --- roofs ---

def tiles(c, count_rows, y0, z0, y1, z1, count=3, seed=0, over=0.0):
    """Steps of tiles with round ends from (y0, z0) at the bottom up to (y1, z1); over = how far the lowest row hangs over."""
    d = Vector((0, y1 - y0, z1 - z0)) / count_rows
    n = Vector((0, -d.z, d.y)).normalized()
    lift = 0.095
    for r in range(count_rows):
        a = Vector((0, y0, z0)) + d * r
        low, high = a - d * (0.10 if r or not over else over) + n * lift, a + d + n * 0.012
        for k in range(count):
            x0, x1 = -H + 2 * H * k / count, -H + 2 * H * (k + 1) / count
            e = (x1 - x0) * 0.22
            color = TILES[(k + r * 2 + seed) % 4]
            up = d * 0.17
            pts = [(x0, *(low + up).yz), (x0 + e, *low.yz), (x1 - e, *low.yz), (x1, *(low + up).yz)]
            pale = mix(color, "#ff9c86", 0.45)
            c.face([*pts, (x1, *high.yz), (x0, *high.yz)], [color, pale, pale, color, color, color], out=n)
            for i in range(3):
                p, q = pts[i], pts[i + 1]
                c.face([p, q, (q[0], q[1] - n.y * lift, q[2] - n.z * lift), (p[0], p[1] - n.y * lift, p[2] - n.z * lift)], TILE_LOW, out=-d + n * 0.2)


def gable(c, s, line, joint, colors, across=True, back=H):
    """The side of a roof wedge: line(y) = the height of the roof there. Bricks lying (across) or boards standing."""
    x = H * s
    n = 24
    pts = [(x - 0.018 * s, -H, -H), (x - 0.018 * s, back, -H)] + [(x - 0.018 * s, y, line(y)) for y in ((back, 0.0, -H) if abs(line(0.0) - (line(-H) + line(back)) / 2) > 0.01 else (back, -H))]
    c.face(pts, joint, out=(s, 0, 0))
    if across:
        high, k = 2 * H / 4, 0
        for r in range(4):
            z0, z1 = -H + high * r + G, -H + high * (r + 1) - G
            ys = [-H + 2 * H * i / n for i in range(n + 1)]
            ok = [y for y in ys if line(y) > z0 + 0.10]
            if not ok:
                break
            a, b = min(ok), min(max(ok), back)
            if b - a < 0.15:
                break
            top = [y for y in ys if line(y) >= z1]
            ta, tb = (min(top), min(max(top), back)) if top else ((a + b) / 2 - 0.02, (a + b) / 2 + 0.02)
            zt = z1 if top else line((a + b) / 2) - 0.03
            m = (max(a, ta) + min(b, tb)) / 2 + (0.16 if r % 2 else -0.12) if b - a > 0.6 else None
            for (p0, p1, q0, q1) in ([(a, m - G, ta, m - G), (m + G, b, m + G, tb)] if m is not None else [(a, b, ta, tb)]):
                c.face([(x, p0, z0), (x, p1, z0), (x, q1, zt), (x, q0, zt)], colors[k % len(colors)], out=(s, 0, 0))
                k += 1
    else:
        m = 5
        for k in range(m):
            a, b = -H + (H + back) * k / m + 0.012, -H + (H + back) * (k + 1) / m - 0.012
            c.face([(x, a, -H), (x, b, -H), (x, b, line(b)), (x, a, line(a))], colors[k % len(colors)], out=(s, 0, 0))


def b_slope():
    c = Clay(light)
    for s in (-1, 1):
        gable(c, s, lambda y: y - 0.02 if y > -H + 0.05 else -H + 0.03, JOINT, BRICKS)
    c.face([(-H, H, -H), (H, H, -H), (H, H, H - 0.06), (-H, H, H - 0.06)], JOINT, out=(0, 1, 0))
    c.at(turn=(0, 0, BACK))
    slabs(c, rows(), BRICKS, -H + 0.018, 0.018)
    c.at().face([(-H, -H, -H), (H, -H, -H), (H, H, -H), (-H, H, -H)], "#b5714a", out=(0, 0, -1))
    tiles(c, 3, -H, -H + 0.02, H - 0.02, H - 0.06, over=0.24)
    done(c)


def b_ridge():
    c = Clay(light)
    z = 0.0
    for s in (-1, 1):
        gable(c, s, lambda y: z - abs(y), JOINT, BRICKS)
        c.at(turn=(0, 0, FRONT if s < 0 else BACK))
        tiles(c, 2, -H, -H + 0.02, 0, z, seed=1 if s > 0 else 0, over=0.3)
        c.at()
    c.face([(-H, -H, -H), (H, -H, -H), (H, H, -H), (-H, H, -H)], "#b5714a", out=(0, 0, -1))
    ridge = [(-0.19, z - 0.06), (0.19, z - 0.06), (0.17, z + 0.10), (0.0, z + 0.19), (-0.17, z + 0.10)]
    c.at(turn=(0, 0, math.pi / 2))
    for k in range(2):  # round tiles on the top
        r = 1.0 if k else 0.93
        q = [(x * r, (zz - z) * r + z) for x, zz in ridge]
        c.block(q, -H + H * k, H * k, TILES[2 - k], TILES[2 - k], sharp=75)
    done(c)


def b_woodslope():
    c = Clay(grain)
    for s in (-1, 1):
        gable(c, s, lambda y: max(y - 0.03, -H + 0.02), WOOD_GAP, WOODS, across=False)
    c.face([(-H, H, -H), (H, H, -H), (H, H, H - 0.05), (-H, H, H - 0.05)], WOOD_DARK, out=(0, 1, 0))
    c.face([(-H, -H, -H), (H, -H, -H), (H, H, -H), (-H, H, -H)], WOOD_DARK, out=(0, 0, -1))
    c.face([(-H, -H, -H + 0.02), (H, -H, -H + 0.02), (H, H, H - 0.03), (-H, H, H - 0.03)], WOOD_GAP, out=(0, -1, 1))
    n = 5
    for k in range(n):
        x = -H + 2 * H * (k + 0.5) / n
        over, thick, top = (0.20, 0.13, 0.17, 0.10, 0.22)[k], (0.10, 0.13, 0.09, 0.12, 0.10)[k], (0.02, 0.05, 0.0, 0.03, 0.01)[k]
        a, b = Vector((0, -H - over, -H - over)), Vector((0, H - 0.05 + top, H - 0.05 + top))
        m = (a + b) / 2 + Vector((0, -1, 1)).normalized() * (thick / 2 - 0.01)
        c.box((x, m.y, m.z), (2 * H / n - 0.018, (b - a).length, thick), WOODS[k % 4] if k != 2 else "#b4714a", 0.02, WOOD_LIGHT, turn=(math.pi / 4, 0, (0.0, 0.012, -0.012, 0.0, 0.01)[k]))
    done(c)


# --- the wooden shed ---

def boards(c, colors, holes=None, bolts=True):
    """A cube of four boards lying one on another."""
    high = 2 * H / 4
    for k in range(4):
        z = -H + high * (k + 0.5)
        off = (0.0, 0.012, 0.004, 0.014)[k]
        c.box((0, 0, z), (2 * (H - off), 2 * (H - off), high - 0.01), colors[k], 0.045, mix(colors[k], WOOD_LIGHT, 0.45) if colors[k] != TEAL else "#7dbabd")
    c.faces = [f for f in c.faces if not (all(abs(n.z) > 0.999 for n in f[1]) and abs(f[0][0].z) < H - 0.05)]
    for turn in SIDES:  # the dark behind the gaps
        c.at(turn=(0, 0, turn)).face([(-0.72, -0.72, -0.7), (0.72, -0.72, -0.7), (0.72, -0.72, 0.7), (-0.72, -0.72, 0.7)], WOOD_GAP, out=(0, -1, 0))
    if bolts:
        for turn in SIDES:
            c.at(turn=(0, 0, turn))
            for k in range(4):
                for s in (-1, 1):
                    spot(c, s * (H - 0.13), -H, -H + high * (k + 0.5), 0.034)
        c.at()


def b_plank():
    c = Clay(grain)
    boards(c, WOODS)
    done(c)


def b_plankteal():
    c = Clay(grain)
    boards(c, (WOODS[0], TEAL, WOODS[3], WOODS[1]))
    done(c)


def lying(hole, y=-IN, w=H - 0.05):
    """Boards round a hole: strips for slabs()."""
    x0, z0, x1, z1 = hole
    high, out = 2 * H / 4, []
    for k in range(4):
        a, b = max(-H + high * k + 0.01, -w), min(-H + high * (k + 1) - 0.01, w)
        if b <= z0 + 0.02 or a >= z1 - 0.02:
            out.append((-w, a, w, b, WOODS[k]))
        else:
            out += [(-w, a, x0, b, WOODS[k]), (x1, a, w, b, WOODS[(k + 1) % 4])]
    return out


def b_plankwindow():
    hole = (-0.36, -0.26, 0.36, 0.40)
    c = core(Clay(grain), IN, WOOD_GAP, WOODS[1], 0.07, {FRONT: rect(*hole), BACK: rect(*hole)})
    for turn in (FRONT, BACK):
        c.at(turn=(0, 0, turn))
        hollow(c, rect(*hole), -IN, side=WOOD_DARK)
        slabs(c, lying(hole), WOODS, -IN)
        for z in (hole[1] - 0.05, hole[3] + 0.05):
            c.box((0, -H - 0.02, z), (1.0, 0.08, 0.12), WOODS[1], 0.0, skip=("+y",))
        for x in (-0.41, 0.41):
            c.box((x, -H - 0.015, 0.07), (0.11, 0.06, 0.66), WOODS[3], 0.0, skip=("+y", "-z", "+z"))
        plank(c, (0, -H - 0.07, 0.10), 1.06, 0.17, 0.42 if turn == FRONT else -0.3)
        if turn == FRONT:
            plank(c, (0.02, -H - 0.055, -0.08), 0.98, 0.15, -0.12, "#b98149")
    for turn in (RIGHT, LEFT):
        c.at(turn=(0, 0, turn))
        slabs(c, lying((9, 9, 9, 9)), WOODS, -IN)
    done(c)


def b_plankdoor():
    x1, z1 = 0.40, 0.44
    hole = rect(-x1, -IN + 0.07, x1, z1)
    c = core(Clay(grain), IN, WOOD_GAP, WOODS[1], 0.07, {FRONT: hole})
    c.at()
    hollow(c, hole, -IN, 0.40, side=WOOD_DARK)
    slabs(c, lying((-x1, -H, x1, z1)), WOODS, -IN)
    for s in (-1, 1):
        c.box((s * (x1 + 0.07), -H - 0.02, (z1 - H) / 2), (0.14, 0.10, z1 + H), WOODS[1], 0.0, skip=("+y", "+z"))
    c.box((0, -H - 0.03, z1 + 0.075), (1.12, 0.13, 0.15), WOODS[3], 0.03, skip=("+y",))
    # the door, half open: three planks and two bars, its hinges on the left
    c.at((-x1 + 0.02, -H - 0.02, 0), (0, 0.03, -0.62))
    for k in range(3):
        c.box((0.115 + 0.225 * k, 0, -0.18 + 0.012 * k), (0.215, 0.07, 1.16 - 0.04 * (k == 1)), WOODS[(k * 2 + 1) % 4], 0.0)
    for z in (-0.55, 0.20):
        c.box((0.34, -0.05, z), (0.66, 0.05, 0.13), "#d19a5d", 0.0, skip=("+y",))
        for x in (0.09, 0.59):
            spot(c, x, -0.076, z)
    c.tube([(0.57, -0.04, -0.28), (0.57, -0.12, -0.24), (0.57, -0.12, -0.12), (0.57, -0.04, -0.08)], 0.022, "#6d7f96", 4, caps=False)
    for turn in (BACK, RIGHT, LEFT):
        c.at(turn=(0, 0, turn))
        slabs(c, lying((9, 9, 9, 9)), WOODS, -IN)
    done(c)


# --- the grey flats ---

def crack(c, points, w=0.016, y=-H - 0.003, color=CRACK):
    """A thin dark line with a pointed end."""
    n = len(points) - 1
    for i in range(n):
        (x0, z0), (x1, z1) = points[i], points[i + 1]
        d = Vector((x1 - x0, z1 - z0)).normalized()
        a, b = w * (1 - i / n), w * (1 - (i + 1) / n)
        c.face([(x0 - d.y * a, y, z0 + d.x * a), (x0 + d.y * a, y, z0 - d.x * a), (x1 + d.y * b, y, z1 - d.x * b), (x1 - d.y * b, y, z1 + d.x * b)], color, out=(0, -1, 0))


def patch(c, x, z, rx, rz, color, y=-H - 0.002, n=6, turn=0.3):
    c.face([(x + rx * (1 + 0.25 * (k % 2)) * math.cos(2 * math.pi * k / n + turn), y, z + rz * math.sin(2 * math.pi * k / n + turn)) for k in range(n)], color, out=(0, -1, 0))


SMALL = rect(-0.25, -0.24, 0.25, 0.36)


def grey_window(c, boarded):
    hollow(c, SMALL, -H, 0.26, side=GREY_DARK, end="#33343f")
    c.box((0, -H - 0.04, -0.30), (0.70, 0.12, 0.11), GREY_LIGHT, 0.03, "#dcdde0", skip=("+y",))
    if boarded:
        plank(c, (0, -H - 0.02, 0.05), 0.90, 0.16, 0.62, "#c58a50")
        plank(c, (0, -H - 0.055, 0.02), 0.92, 0.17, -0.30, "#d29a5e")


def b_plain():
    c = core(Clay(light), H, GREY, GREY_LIGHT)
    lines = (((-0.70, 0.52), (-0.46, 0.36), (-0.40, 0.14), (-0.20, 0.02)), ((0.70, -0.30), (0.50, -0.40), (0.42, -0.62)), ((0.10, 0.70), (0.16, 0.44), (0.36, 0.30)), ((-0.30, -0.70), (-0.24, -0.44), (-0.02, -0.34), (0.06, -0.12)))
    for i, turn in enumerate(SIDES):
        c.at(turn=(0, 0, turn))
        crack(c, lines[i])
        crack(c, lines[(i + 1) % 4][:3], 0.012)
        patch(c, (0.30, -0.36, 0.10, -0.2)[i], (-0.10, -0.30, -0.42, 0.40)[i], 0.20, 0.11, "#a6a8ac")
        patch(c, (-0.42, 0.40, 0.44, 0.34)[i], (-0.44, 0.44, 0.18, -0.36)[i], 0.12, 0.08, "#c2c3c6", n=5)
    done(c)


def b_window(boarded=False):
    c = core(Clay(light), H, GREY, GREY_LIGHT, holes={FRONT: SMALL, BACK: SMALL})
    for i, turn in enumerate((FRONT, BACK)):
        c.at(turn=(0, 0, turn))
        grey_window(c, boarded)
        crack(c, ((-0.70, -0.30 + 0.7 * i), (-0.52, -0.42 + 0.7 * i), (-0.46, -0.62 + 0.8 * i)))
        patch(c, 0.48, 0.52, 0.13, 0.08, "#a6a8ac")
    for i, turn in enumerate((RIGHT, LEFT)):
        c.at(turn=(0, 0, turn))
        crack(c, ((0.70, 0.40), (0.44, 0.24), (0.38, 0.0), (0.16, -0.12)) if i else ((-0.60, -0.70), (-0.40, -0.40), (-0.10, -0.30)))
        patch(c, 0.2 - 0.5 * i, 0.30 - 0.5 * i, 0.20, 0.12, "#a6a8ac")
    done(c)


def b_boarded():
    b_window(True)


def b_door():
    hole = rect(-0.36, -H + B, 0.36, 0.46)
    c = core(Clay(light), H, GREY, GREY_LIGHT, holes={FRONT: hole})
    c.at()
    c.wall(hole, -H, -H + 0.50, (GREY_LIGHT, "#4b4c57"), inside=True)
    c.plate(hole, (), -H + 0.50, "#2b2c36")
    c.box((0, -H - 0.03, 0.53), (1.0, 0.16, 0.14), GREY_LIGHT, 0.04, "#dcdde0", skip=("+y",))
    for s in (-1, 1):
        c.box((s * 0.43, -H - 0.01, -0.12), (0.14, 0.06, 1.16), GREY_LIGHT, 0.0, skip=("+y", "+z"))
    c.box((0, -H - 0.13, -H + 0.06), (1.10, 0.28, 0.12), GREY_LIGHT, 0.03, "#dcdde0", skip=("+y",))
    c.box((0, -H - 0.06, -H + 0.16), (0.90, 0.16, 0.10), GREY_LIGHT, 0.0, skip=("+y", "-z"))
    crack(c, ((0.70, 0.66), (0.62, 0.40), (0.68, 0.10)))
    for i, turn in enumerate((BACK, RIGHT, LEFT)):
        c.at(turn=(0, 0, turn))
        crack(c, ((-0.70, 0.5 - 0.4 * i), (-0.40, 0.30 - 0.3 * i), (-0.30, 0.0), (0.0, -0.14)))
        patch(c, 0.3, 0.3 - 0.3 * i, 0.20, 0.12, "#a6a8ac")
    done(c)


def b_balcony(box=None):
    """box = its colour; without it everything is pale and the balcony white, for the tint of the game."""
    hole = rect(-0.34, -0.52, 0.34, 0.48)
    wall, pale = (GREY, GREY_LIGHT) if box else ("#cfd0d2", "#e2e2e3")
    c = core(Clay(light), H, wall, pale, holes={FRONT: hole})
    c.at()
    c.wall(hole, -H, -H + 0.22, ("#b3b4b7", "#5b5c68"), inside=True)
    c.plate(hole, (), -H + 0.22, "#5d7f8f")
    for k, (x0, x1) in enumerate(((-0.34, -0.02), (0.02, 0.34))):  # panes with a little sky in them
        c.face([(x0 + 0.05, -H + 0.21, -0.5), (x1 - 0.05, -H + 0.21, -0.5), (x1 - 0.05, -H + 0.21, 0.42), (x0 + 0.05, -H + 0.21, 0.42)], ["#3f5563", "#3f5563", "#8fc0cf", "#b5dbe4"] if k else ["#4a3f44", "#4a3f44", "#7c6a62", "#a08a78"], out=(0, -1, 0))
    c.box((0, -H + 0.19, 0), (0.07, 0.05, 1.0), "#eceae6", 0.0, skip=("+y", "-z", "+z"))
    white, dim = (box, mix(box, "#5a3a5a", 0.16)) if box else ("#ffffff", "#e6e6e8")
    y1, t = -H - 0.44, 0.09
    c.box((0, y1 + t / 2, -0.38), (1.36, t, 0.46), white, 0.03)
    for s in (-1, 1):
        c.box((s * (0.68 - t / 2), (y1 + t - H) / 2 - 0.02, -0.38), (t - 0.012, -H - y1 - t + 0.04, 0.44), white, 0.0, skip=("-y", "+y"))
    c.box((0, (y1 + t - H) / 2, -0.55), (1.20, -H - y1 - t, 0.12), dim, 0.0, skip=("-y", "+y", "-x", "+x"))
    patch(c, 0.30, -0.42, 0.13, 0.05, dim, y1 - 0.003)
    for i, turn in enumerate((BACK, RIGHT, LEFT)):
        c.at(turn=(0, 0, turn))
        crack(c, ((-0.70, 0.5 - 0.4 * i), (-0.40, 0.30 - 0.3 * i), (-0.30, 0.0), (0.0, -0.14)), color="#a2a3a8")
    done(c)


def b_balcony0():
    b_balcony("#ffcb45")


def b_balcony1():
    b_balcony("#45c4b2")


def b_balcony2():
    b_balcony("#f4695a")


def b_balcony3():
    b_balcony("#4f8fe6")


def b_flat(rims=SIDES):
    """A piece of the flat roof with a rim on the given sides."""
    c = Clay(light)
    c.box((0, 0, -0.14), (2 * H, 2 * H, 1.30), GREY, 0.06, GREY_LIGHT)
    t, z0 = 0.24, 0.30
    n = len(rims)
    for i, turn in enumerate(rims):  # big stones make the rim
        c.at(turn=(0, 0, turn))
        full = n == 1
        c.box((0 if full else -t / 2, -H + t / 2, (H + z0) / 2), (2 * H if full else 2 * H - t - 0.012, t, H - z0), GREY_LIGHT if i % 2 else "#c3c4c7", 0.05, "#dcdde0", skip=() if n < 4 else ("-z",))
        if n == 2 and i == 1:  # the stone in the open end of a corner
            c.box((H - t / 2, -H + t / 2, (H + z0) / 2), (t, t, H - z0), GREY_LIGHT, 0.05, "#dcdde0", skip=("-z",))
        crack(c, ((0.30, 0.70), (0.26, 0.52), (0.34, 0.40)))
    for turn in SIDES:
        c.at(turn=(0, 0, turn))
        crack(c, ((-0.60, 0.20), (-0.44, -0.10), (-0.20, -0.20), (-0.14, -0.44)))
    done(c)


def b_flatside():
    b_flat((FRONT,))


def b_flatcorner():
    b_flat((FRONT, RIGHT))


def b_flatmid():
    b_flat(())


def b_hut():
    c = Clay(light)
    r, top = 0.52, 0.36
    hole = rect(-0.22, -H + 0.02, 0.22, 0.12)
    c.box((0, 0, (top - H) / 2), (2 * r, 2 * r, top + H), GREY, 0.05, GREY_LIGHT, skip=("-y", "+z"))
    c.plate(rect(-r, -H, r, top), [hole], -r, GREY)
    c.wall(hole, -r, -r + 0.40, (GREY_LIGHT, "#4b4c57"), inside=True)
    c.plate(hole, (), -r + 0.40, "#2b2c36")
    c.box((0, 0, 0.50), (1.32, 1.32, 0.30), GREY_LIGHT, 0.06, "#dcdde0")
    crack(c, ((0.50, 0.20), (0.36, 0.06), (0.40, -0.20)), y=-r - 0.003)
    for turn in (RIGHT, LEFT, BACK):
        c.at(turn=(0, 0, turn))
        crack(c, ((-0.50, 0.2), (-0.20, 0.0), (-0.16, -0.26)), y=-r - 0.003)
        patch(c, 0.16, -0.40, 0.16, 0.10, "#a6a8ac", -r - 0.002)
    done(c)


# --- the factory ---

def b_brickgate():
    c = brick_core(Clay(light), WORKS_JOINT)
    c.at()
    z1 = 0.40
    n = 6
    for k in range(n):
        x0, x1 = -H + 2 * H * k / n, -H + 2 * H * (k + 1) / n
        c.box(((x0 + x1) / 2, -H + 0.005, (z1 - H) / 2), (x1 - x0 - 0.014, 0.05, z1 + H), WOODS[(k * 3) % 4], 0.0, skip=("+y", "+z"))
    for z in (-0.56, 0.20):
        c.box((0, -H - 0.035, z), (2 * H, 0.05, 0.14), "#c88f55", 0.0, skip=("+y",))
        for x in (-0.66, -0.13, 0.13, 0.66):
            spot(c, x, -H - 0.06, z, 0.03)
    c.box((0, -H - 0.01, z1 + 0.10), (2 * H, 0.16, 0.20), CREAM, 0.04, CREAM_LIGHT)
    slabs(c, [(-0.73, 0.63, -0.02, 0.76), (0.02, 0.63, 0.73, 0.76)], WORKS, -IN)
    bricks_on(c, (BACK, RIGHT, LEFT), WORKS, WORKS_JOINT, thick=False, special=(3, CREAM))
    done(c)


def b_bars():
    hole = (-0.34, -0.34, 0.34, 0.46)
    c = brick_core(Clay(light), WORKS_JOINT, holes={FRONT: rect(*hole)})
    c.at()
    hollow(c, rect(*hole), -IN, 0.24, side="#8a4336", end="#474c58")
    for x in (-0.17, 0.0, 0.17):
        c.tube([(x, -IN + 0.03, -0.34), (x, -IN + 0.03, 0.46)], 0.026, "#a9b2bf", 4, caps=False, up=(0, 1, 0))
    for z in (-0.14, 0.06, 0.26):
        c.tube([(-0.34, -IN + 0.05, z), (0.34, -IN + 0.05, z)], 0.026, "#8f99a8", 4, caps=False)
    slabs(c, around(c, (hole[0], -0.44, hole[2], 0.46)), WORKS, -IN, side=WORKS_JOINT)
    c.box((0, -H - 0.02, -0.39), (0.86, 0.12, 0.11), CREAM, 0.03, CREAM_LIGHT, skip=("+y",))
    bricks_on(c, (BACK, RIGHT, LEFT), WORKS, WORKS_JOINT, thick=False, special=(2, CREAM))
    done(c)


def b_saw():
    c = Clay(light)
    low, top = -0.22, H - 0.16

    def line(y):
        return low + (top - low) * (y + H) / (2 * H)
    k = 0
    for s in (-1, 1):  # brick walls at both sides of the glass, a little higher than it
        x = s * H
        w = 0.17
        ys = (-H, H)
        a, b = (x, x - s * w) if s > 0 else (x, x + w)
        c.face([(a - 0.016 * s, ys[0], -H), (a - 0.016 * s, ys[1], -H), (a - 0.016 * s, ys[1], H - 0.04), (a - 0.016 * s, ys[0], low + 0.12)], WORKS_JOINT, out=(s, 0, 0))
        c.face([(b, ys[0], line(-H) - 0.06), (b, ys[1], line(H) - 0.06), (b, ys[1], H - 0.02), (b, ys[0], low + 0.14)], WORKS[3], out=(-s, 0, 0))
        m = 3
        for i in range(m):  # stones on the top edge
            p, q = (-H + 2 * H * j / m for j in (i, i + 1))
            d = 0.0
            zp, zq = (low + 0.14 + (H - 0.02 - low - 0.14) * (yy + H) / (2 * H) for yy in (p + d, q - d))
            c.face([(a, p + d, zp), (b, p + d, zp), (b, q - d, zq), (a, q - d, zq)], ("#ea8a66", "#e27a5a", "#ee9672")[i], out=(0, -0.4, 1))
            c.face([(a, p + d, zp - 0.24), (a, q - d, zq - 0.24), (a, q - d, zq), (a, p + d, zp)], WORKS[(i + k) % 5], out=(s, 0, 0))
            k += 1
        for r, (z0, z1) in enumerate(((-H, -0.42), (-0.38, -0.14))):
            y0 = -H if r == 0 else -0.42
            mid = 0.1 + 0.2 * r
            c.face([(a, y0, z0 + G), (a, mid - G, z0 + G), (a, mid - G, z1), (a, y0, z1)], CREAM if r == 0 and s > 0 else WORKS[k % 5], out=(s, 0, 0))
            c.face([(a, mid + G, z0 + G), (a, H, z0 + G), (a, H, z1), (a, mid + G, z1)], WORKS[(k + 2) % 5], out=(s, 0, 0))
            k += 1
        c.face([(a, 0.22, -0.10), (a, H, -0.10), (a, H, 0.22), (a, 0.62, 0.22)], WORKS[(k + 1) % 5], out=(s, 0, 0))
        c.face([(a, -H, -H), (b, -H, -H), (b, -H, low + 0.14), (a, -H, low + 0.14)], WORKS[2], out=(0, -1, 0))
        c.face([(a, H, line(H) - 0.1), (b, H, line(H) - 0.1), (b, H, H - 0.02), (a, H, H - 0.02)], WORKS[1], out=(0, 1, 0))
    c.face([(-H, -H + 0.018, -H), (H, -H + 0.018, -H), (H, -H + 0.018, low), (-H, -H + 0.018, low)], WORKS_JOINT, out=(0, -1, 0))
    slabs(c, [(-H + 0.01, -0.76, 0.1 - G, -0.52), (0.1 + G, -0.76, H - 0.01, -0.52), (-0.60, -0.48, -0.2 - G, low - 0.02), (-0.2 + G, -0.48, 0.60, low - 0.02)], WORKS, -H + 0.018, 0.018)
    c.face([(-H, H, -H), (H, H, -H), (H, H, line(H)), (-H, H, line(H))], WORKS_JOINT, out=(0, 1, 0))
    c.at(turn=(0, 0, BACK))
    slabs(c, rows(), WORKS, -H, 0.012)
    c.at().face([(-H, -H, -H), (H, -H, -H), (H, H, -H), (-H, H, -H)], WORKS_JOINT, out=(0, 0, -1))
    d = Vector((0, 2 * H, top - low))
    n = Vector((0, -d.z, d.y)).normalized()
    g = 0.62
    c.face([(-g, -H, low), (g, -H, low), (g, H, top), (-g, H, top)], "#777d88", out=n)
    for i in range(2):
        for j in range(3):  # panes of grey glass
            p, q = Vector((0, -H, low)) + d * (j / 3 + 0.025) + n * 0.012, Vector((0, -H, low)) + d * ((j + 1) / 3 - 0.025) + n * 0.012
            x0, x1 = -g + g * i + 0.035, -g + g * (i + 1) - 0.035
            a, b = ("#a9b4c0", "#dfe8ee") if (i + j) % 2 else ("#98a4b1", "#c4d0da")
            c.face([(x0, *p.yz), (x1, *p.yz), (x1, *q.yz), (x0, *q.yz)], [a, a, b, b], out=n)
    done(c)


STACK = 0.66


def b_stackred(main="#e0553f", pale="#ef7a5e", top=False):
    c = Clay(light)
    r, n = STACK, 14
    if not top:
        c.lathe([(r - 0.05, -H), (r, -H + 0.05), (r, H - 0.05), (r - 0.05, H)], [mix(main, "#7a2a30", 0.35), main, pale], n, sharp=50)
    else:
        dark = mix(main, "#7a2a30", 0.35)
        c.lathe([(r - 0.05, -H), (r, -H + 0.05), (r, 0.42), (r + 0.09, 0.50), (r + 0.09, 0.70), (r + 0.03, 0.77), (r - 0.18, 0.77)], [dark, main, dark, pale, pale, "#f59a80"], n, caps=False, sharp=40)
        c.lathe([(r - 0.18, 0.77), (r - 0.24, 0.30), (0.0, 0.30)], ["#8f3a30", HOLE_DEEP], n, caps=False)
        c.lathe([(0.0, -H), (r - 0.05, -H)], dark, n, caps=False)
    for k in range(5):  # worn spots
        a = 1.3 * k + 0.4
        c.at(turn=(0, 0, a))
        z, w = (-0.45, 0.20, -0.05, 0.28, -0.35)[k], (0.16, 0.12, 0.09, 0.14, 0.10)[k]
        y = -math.sqrt(r * r - w * w * 0.2) - 0.004
        patch(c, 0, z, w * 0.75, w * 0.42, mix(main, "#7a4a40" if k % 2 else "#ffffff", 0.16), y, 5)
    done(c)


def b_stackcream():
    b_stackred("#efdcb2", "#fbf0d2")


def b_stacktop():
    b_stackred(top=True)


# --- the water tower ---

def b_leg():
    """A quarter: the post stands at the outer corner (+X, -Y); the crosses of four such pieces meet in the middle between the posts."""
    c = Clay(grain)
    p = 0.55
    c.box((p, -p, 0), (0.44, 0.44, 2 * H), WOODS[0], 0.05, WOODS[1])
    mid = 0.8
    for side in range(2):
        # along the front, then along the right side (the same turned by a quarter and moved)
        if side == 0:
            c.at()
        else:  # the mirror brings the post back to its corner
            c.at((0, 0, 0), (0, 0, math.pi / 2), (-1, 1, 1))
        for s, y, col in ((-1, -p - 0.10, "#c78e55"), (1, -p + 0.00, WOODS[3])):
            a, b = Vector((p, y, s * (H - 0.16))), Vector((-mid + 0.005, y, 0.0))
            d = b - a
            c.box(tuple((a + b) / 2), (d.length, 0.09, 0.19), col, 0.0, skip=("+x",), turn=(0, -math.atan2(d.z, d.x), 0))
        c.box(((p - mid) / 2, -p + 0.11, -H + 0.16), (p + mid - 0.01, 0.12, 0.20), WOODS[2], 0.0, skip=("+x", "-x"))
        for z in (-H + 0.17, H - 0.17):
            c.ball((p + 0.02, -p - 0.235, z), (0.062, 0.03, 0.062), BOLT, 6, 3)
        spot(c, -mid + 0.10, -p - 0.15, 0.0, 0.05)
    done(c)


def b_deck():
    c = Clay(grain)
    n = 4
    for k in range(n):
        w = 2 * H / n
        c.box((-H + w * (k + 0.5), 0, 0.55), (w - 0.012, 2 * H, 0.46), WOODS[(k * 3 + 1) % 4], 0.045, "#d3a06a", skip=("-z",))
    c.face([(-H, -H + 0.03, 0.33), (H, -H + 0.03, 0.33), (H, H - 0.03, 0.33), (-H, H - 0.03, 0.33)], WOOD_DARK, out=(0, 0, -1))
    for s in (-1, 1):  # beams: two along, two across
        c.box((0, s * 0.52, 0.12), (2 * H - 0.02, 0.30, 0.42), WOODS[0], 0.0, skip=("+z",))
        c.box((s * 0.52, 0, -0.42), (0.40, 2 * H - 0.06, 0.70), WOODS[2], 0.05, WOODS[1])
        for x in (-0.52, 0.52):
            for t in (0, 1):
                c.at(turn=(0, 0, math.pi * t))
                spot(c, x, -0.67, 0.12, 0.05)
            c.at()
    done(c)


TANK = 1.55
AXIS = (-0.795, 0.795)  # the middle of the tank seen from the middle of the cell


def quarter(c, profile, colors, n=6, inner="#5d6f86", sharp=40):
    c.at((AXIS[0], AXIS[1], 0))
    a0, a1 = -math.pi / 2, 0.0
    c.lathe(profile, colors, n, a0, a1, sharp=sharp)
    for a in (a0, a1):
        pts = [(0.0, profile[0][1])] + [q for q in profile if q[0] > 1e-6] + [(0.0, profile[-1][1])]
        c.face([(q * math.cos(a), q * math.sin(a), z) for q, z in pts], inner, out=(-1, 0, 0) if a == a0 else (0, 1, 0))
    for (r, z), up in ((profile[0], -1), (profile[-1], 1)):
        if r > 0.01:
            c.face([(0, 0, z)] + [(r * math.cos(a0 + (a1 - a0) * k / n), r * math.sin(a0 + (a1 - a0) * k / n), z) for k in range(n + 1)], inner, out=(0, 0, up))


def b_tank():
    c = Clay(light)
    t, gap = TANK, "#2f6fa5"
    blues = ("#4a97cf", "#58a5da", "#4390c8")

    def plates(shift):
        return lambda i, k: blues[((k + shift) // 3 + shift) % 3]
    quarter(c, [(t - 0.035, -H), (t, -H + 0.05), (t, -0.05), (t - 0.03, -0.01), (t - 0.03, 0.01), (t, 0.05), (t, H - 0.05), (t - 0.035, H)],
            [gap, plates(0), "#8cc6ea", gap, "#3b83ba", plates(2), "#8cc6ea"], 6, sharp=30)
    for z0, z1, angles in ((-H + 0.03, -0.03, (45.0, 1.0)), (0.03, H - 0.03, (15.0, 75.0))):  # upright joints
        for a in angles:
            c.at((AXIS[0], AXIS[1], 0), (0, 0, math.radians(a)))
            y = -t * (math.cos(math.radians(7.5)) if a % 15 else 1.0) - 0.004
            c.face([(-0.016, y, z0), (0.016, y, z0), (0.016, y, z1), (-0.016, y, z1)], gap, out=(0, -1, 0))
            c.face([(0.016, y, z0 + 0.03), (0.036, y, z0 + 0.03), (0.036, y, z1 - 0.03), (0.016, y, z1 - 0.03)], "#8cc6ea", out=(0, -1, 0))
    done(c)


def b_cone():
    c = Clay(light)
    t = 1.585
    reds = ("#e0564a", "#d64a40", "#e8665a")

    def plates(shift):
        return lambda i, k: reds[((k + shift) // 2 + shift) % 3]
    quarter(c, [(t - 0.05, -H), (t, -H + 0.04), (t, -H + 0.16), (1.06, -0.24), (1.02, -0.27), (0.52, 0.17), (0.48, 0.14), (0.0, H - 0.04)],
            ["#b03a36", "#c9433b", plates(0), "#a83531", plates(1), "#a83531", plates(0)], 6, "#a8504a", sharp=25)
    done(c)


# --- the ice castle ---

ICE, ICE_LIGHT, ICE_EDGE, ICE_DEEP, ICE_GAP = "#b4e0f3", "#dcf4fc", "#f0fbff", "#7cc3e4", "#6db4da"


def frost(p, n, c):
    k = 0.5 + 0.5 * math.sin(p.x * 3.1 + p.z * 2.4 + p.y * 2.7 + 0.8)
    return mix(mix(c, "#e9fafe", 0.40 * k), "#5fb2de", 0.22 * smooth(0.3, -0.9, p.z) + 0.10 * max(0.0, -n.z))


def streak(c, x, z, w, long, y=-H - 0.004):
    d = long / 2
    c.face([(x - d - w, y, z - d), (x - d + w, y, z - d), (x + d + w, y, z + d), (x + d - w, y, z + d)], "#ffffff", out=(0, -1, 0))


def b_ice():
    """Four stones in two rows."""
    c = Clay(frost)
    g = 0.012
    for z, cut, along in ((-H / 2, 0.22, 0), (H / 2, -0.28, 0)):
        for a, b in ((-H, cut - g), (cut + g, H)):
            c.box(((a + b) / 2, 0, z), (b - a, 2 * H, H - g), (ICE, ICE_LIGHT, "#a6d9f0")[(int(z > 0) + int(a > -H)) % 3], 0.075, ICE_EDGE)
    c.faces = [f for f in c.faces if not (all(abs(n.z) > 0.999 for n in f[1]) and abs(f[0][0].z) < H - 0.05)]
    for turn in SIDES:
        c.at(turn=(0, 0, turn))
        streak(c, -0.50, 0.40, 0.05, 0.26)
        streak(c, 0.30, 0.40, 0.07, 0.34)
        streak(c, -0.30, -0.40, 0.06, 0.32)
        streak(c, 0.55, -0.42, 0.035, 0.22)
        if turn in (RIGHT, LEFT):
            c.face([(-0.70, -H - 0.003, -0.02), (0.70, -H - 0.003, -0.02), (0.70, -H - 0.003, 0.02), (-0.70, -H - 0.003, 0.02)], ICE_GAP, out=(0, -1, 0))
    done(c)


def stones(c, hole, color=ICE_LIGHT, t=0.17, y=-H, out=0.05, skip=1, joint=0.10):
    """A frame of ice stones round an arch (its first two points are the floor)."""
    big = shrink(hole, -t)
    ring = hole[skip:] + hole[:1]
    wide = big[skip:] + big[:1]
    for i in range(len(ring) - 1):
        a, b, p, q = ring[i], ring[i + 1], wide[i], wide[i + 1]

        def move(u, v, k):
            return (u[0] + (v[0] - u[0]) * k, u[1] + (v[1] - u[1]) * k)
        k = joint / 2
        a, b, p, q = move(a, b, k), move(a, b, 1 - k), move(p, q, k), move(p, q, 1 - k)
        c.face([(a[0], y - out, a[1]), (p[0], y - out, p[1]), (q[0], y - out, q[1]), (b[0], y - out, b[1])], color if i % 2 else ICE_EDGE, out=(0, -1, 0))
        c.face([(p[0], y - out, p[1]), (p[0], y + 0.01, p[1]), (q[0], y + 0.01, q[1]), (q[0], y - out, q[1])], ICE_DEEP, out=(p[0] + q[0], 0, p[1] + q[1] - 0.2))
        c.face([(a[0], y - out, a[1]), (a[0], y + 0.01, a[1]), (b[0], y + 0.01, b[1]), (b[0], y - out, b[1])], ICE_DEEP, out=(-a[0] - b[0], 0, 0.2 - a[1] - b[1]))


def ice_joints(c, lines, y=-H - 0.003):
    for x0, z0, x1, z1 in lines:
        w = 0.018
        a, b = (0, w) if abs(x1 - x0) > abs(z1 - z0) else (w, 0)
        c.face([(x0 - a, y, z0 - b), (x1 + a, y, z0 - b) if a == 0 else (x0 + a, y, z0), (x1 + a, y, z1 + b), (x0 - a, y, z1 + b) if a == 0 else (x1 - a, y, z1)], ICE_GAP, out=(0, -1, 0))


def ice_sides(c, turns):
    for turn in turns:
        c.at(turn=(0, 0, turn))
        ice_joints(c, ((-0.70, 0.0, 0.70, 0.0), (-0.25, 0.02, -0.25, 0.70), (0.22, -0.70, 0.22, -0.02)))
        streak(c, 0.30, 0.40, 0.07, 0.34)
        streak(c, -0.30, -0.40, 0.06, 0.32)


def b_icewindow():
    hole = arch(-0.22, -0.30, 0.22, 0.36, 5)
    c = core(Clay(frost), H, ICE, ICE_EDGE, 0.10, {FRONT: hole})
    c.at()
    hollow(c, hole, -H, 0.30, side=ICE_DEEP, end="#24456c")
    stones(c, hole, t=0.15)
    c.box((0, -H - 0.05, -0.38), (0.86, 0.14, 0.16), ICE_LIGHT, 0.04, ICE_EDGE, skip=("+y",))
    plank(c, (0, -H - 0.08, -0.02), 0.80, 0.16, -0.22, "#c98d50")
    ice_joints(c, ((-0.70, 0.10, -0.42, 0.10), (0.42, 0.10, 0.70, 0.10), (0.10, -0.70, 0.10, -0.46)))
    streak(c, -0.54, 0.45, 0.05, 0.22)
    streak(c, 0.50, -0.42, 0.05, 0.26)
    ice_sides(c, (BACK, RIGHT, LEFT))
    done(c)


def b_icedoor():
    hole = arch(-0.36, -H + 0.10, 0.36, 0.44, 6)
    c = core(Clay(frost), H, ICE, ICE_EDGE, 0.10, {FRONT: hole})
    c.at()
    c.wall(hole, -H, -H + 0.12, (ICE_DEEP, "#4a86ad"), inside=True)
    c.plate(hole, (), -H + 0.12, WOODS[1])
    for x in (-0.18, 0.0, 0.18):
        z = 0.44 - 0.36 + math.sqrt(0.36 ** 2 - x * x)
        c.face([(x - 0.011, -H + 0.115, -H + 0.10), (x + 0.011, -H + 0.115, -H + 0.10), (x + 0.011, -H + 0.115, z), (x - 0.011, -H + 0.115, z)], WOOD_GAP, out=(0, -1, 0))
    for z in (-0.46, 0.04):
        c.box((0, -H + 0.10, z), (0.71, 0.04, 0.11), WOODS[2], 0.0, skip=("+y", "-x", "+x"))
    c.ball((0.24, -H + 0.07, -0.20), (0.065, 0.045, 0.065), "#5b6472", 6, 4)
    stones(c, hole, t=0.16)
    c.box((0, -H - 0.13, -H + 0.06), (1.0, 0.28, 0.12), ICE_LIGHT, 0.04, ICE_EDGE, skip=("+y",))
    streak(c, -0.62, 0.52, 0.04, 0.18)
    ice_sides(c, (BACK, RIGHT, LEFT))
    done(c)


def b_icetop():
    c = Clay(frost)
    c.box((0, 0, -0.42), (2 * H, 2 * H, 0.74), ICE, 0.09, ICE_EDGE)
    for x in (-1, 1):
        for y in (-1, 1):
            c.box((x * 0.52, y * 0.52, 0.22), (0.50, 0.50, 0.62), ICE_LIGHT if x * y > 0 else ICE, 0.06, ICE_EDGE, skip=("-z", "+z"))
            c.box((x * 0.52, y * 0.52, 0.62), (0.56, 0.56, 0.24), SNOW, 0.09, "#ffffff", skip=("-z",))
    done(c)


def b_flag():
    c = Clay()
    c.lathe([(0.20, -H), (0.20, -H + 0.08), (0.09, -H + 0.16), (0.05, -H + 0.16)], ["#d6eef9", SNOW, SNOW], 8, caps=False)
    c.stick((0, 0, -H + 0.1), (0, 0, 0.66), 0.045, "#a86f42", 6)
    c.ball((0, 0, 0.71), 0.08, "#cfeafa", 8, 5)
    n = 6
    rowsz = []
    for i in range(n + 1):
        x = 0.04 + 0.74 * i / n
        rowsz.append((x, 0.07 * math.sin(i * 1.25), 0.58 + 0.03 * math.sin(i * 1.1), 0.02 + 0.03 * math.sin(i * 1.1)))
    for i in range(n):
        a, b = rowsz[i], rowsz[i + 1]
        color = "#5fa3ee" if i < 3 else "#fbfdff"
        cut = 0.14 if i == n - 1 else 0.0
        for s in (-1, 1):
            if cut:
                mid = (b[0] - cut, b[1], (b[2] + b[3]) / 2)
                am = (a[0], a[1], (a[2] + a[3]) / 2)
                c.face([(a[0], a[1], a[2]), am, mid, (b[0], b[1], b[2])], color, out=(0, s, 0))
                c.face([am, (a[0], a[1], a[3]), (b[0], b[1], b[3]), mid], color, out=(0, s, 0))
            else:
                c.face([(a[0], a[1], a[3]), (b[0], b[1], b[3]), (b[0], b[1], b[2]), (a[0], a[1], a[2])], color if (i + s) % 2 else mix(color, "#2f5fa0", 0.12), out=(0, s, 0))
    done(c)


def b_stuff():
    """The very middle of a new house: a pile of bricks (white, for the game's colour)."""
    c = Clay(light)
    core(c, H, "#ffffff", "#f1ebe6", 0.05)
    for turn in SIDES:
        c.at(turn=(0, 0, turn))
        for row in range(4):
            z = -H + 0.06 + row * 0.385
            for k in range(3):
                x0 = -H + 0.06 + k * 0.52 - (0.26 if row % 2 else 0)
                a, b = max(x0, -H + 0.06), min(x0 + 0.47, H - 0.06)
                if b - a > 0.1:
                    c.face([(a, -H - 0.012, z), (b, -H - 0.012, z), (b, -H - 0.012, z + 0.335), (a, -H - 0.012, z + 0.335)], ("#fffaf4", "#eadfd6", "#f6ece2")[(row * 2 + k) % 3], out=(0, -1, 0))
    c.at()
    c.faces = [(f[0], f[1], [q * 0.80 if len(f[0]) == 4 and max(abs(p.x) for p in f[0]) <= H + 1e-6 and max(abs(p.y) for p in f[0]) <= H + 1e-6 and abs(f[1][0].z) < 0.5 else q for q in f[2]], f[3]) for f in c.faces]
    done(c)


# --- rubble ---

def rubble():
    import bmesh
    rng = random.Random(7)
    for k, size in enumerate(((0.45, 0.36, 0.30), (0.34, 0.32, 0.30), (0.38, 0.26, 0.20), (0.28, 0.28, 0.24), (0.42, 0.24, 0.22))):
        bm = bmesh.new()
        for x in (-1, 1):
            for y in (-1, 1):
                for z in (-1, 1):
                    q = Vector((x * size[0], y * size[1], z * size[2])) / 2
                    if rng.random() < 0.55:  # a corner knocked off
                        for a in range(3):
                            p = q.copy()
                            p[a] *= rng.uniform(0.25, 0.65)
                            bm.verts.new(p)
                    else:
                        bm.verts.new(q * rng.uniform(0.86, 1.0))
        bmesh.ops.convex_hull(bm, input=bm.verts)
        bmesh.ops.dissolve_limit(bm, angle_limit=0.05, verts=bm.verts, edges=bm.edges)
        c = Clay()
        for i, f in enumerate(bm.faces):
            n = f.normal
            broken = max(abs(n.x), abs(n.y), abs(n.z)) < 0.93
            v = [p.co for p in f.verts]
            mid = sum(v, Vector()) / len(v)
            c.face(v, "#d8ccc0" if broken else ("#ffffff", "#f4ece2", "#ece2d6")[i % 3], out=mid)
        bm.free()
        made("Chunk%d" % k, [c.part()])


BLOCKS = {f.__name__: f for f in (b_plank, b_plankteal, b_plankdoor, b_plankwindow, b_woodslope, b_brick, b_brickedge, b_brickdoor, b_brickwindow, b_slope, b_ridge, b_chimney,
                                  b_plain, b_window, b_boarded, b_door, b_balcony, b_balcony0, b_balcony1, b_balcony2, b_balcony3, b_flat, b_flatside, b_flatcorner, b_flatmid, b_hut, b_brickgate, b_bars, b_saw, b_stackred, b_stackcream, b_stacktop,
                                  b_leg, b_deck, b_tank, b_cone, b_ice, b_icewindow, b_icedoor, b_icetop, b_flag, b_stuff, rubble)}

if __name__ == "__main__":
    build(BLOCKS)
