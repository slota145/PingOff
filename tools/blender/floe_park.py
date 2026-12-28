"""The amusement park of "the last one on the floe" (docs/references/floe_park.jpg): the big wheel, the carousel, the tower with the chute, the bouncy
castle, stands and the gate. Usage: tools/blender/build.sh "floe_park.py [name ...]". Sizes: FloeLayout.KINDS and spiral(); front = -Y (game z = -y).
wheel, gondola and carousel_ring turn in the game; the gondola takes the colour of the thing (TINT)."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from floe_candy import done  # noqa: E402
from floe_kit import M, SNOW, TINT, build, put  # noqa: E402
from floe_north import BRICK, STONE, STONE2, TAU, arch, mark, snow_roof, soft, turned  # noqa: E402
from floe_port import look_to  # noqa: E402
from floe_toys import skin, spin  # noqa: E402
from shapes import _object, blob, sheet, tube  # noqa: E402
from slide_kit import box, log  # noqa: E402

RED = ("red", "#ea4f4c")
RED2 = ("red2", "#c93b40")
PINK = ("pink", "#f4788a")
CREAM = ("cream", "#ffe3b0")
YELLOW = ("yellow", "#ffc933")
ORANGE = ("orange", "#f98f35")
GOLD = ("gold", "#f0b23c")
GOLD2 = ("gold2", "#d6922c")
TEAL = ("teal", "#2fb3ad")
TEAL2 = ("teal2", "#1f8f90")
BLUE = ("blue", "#3f86d8")
SKY = ("sky", "#74bdf0")
GREEN = ("green", "#57bb4d")
LILAC = ("lilac", "#c08be0")
GREY = ("grey", "#aeb6c4")
MIRROR = ("mirror", "#cdeefb")
WHITE = ("white", "#ffffff")
BLACK = ("black", "#2b2a38")
INSIDE = ("inside", "#5a3f4c")
OAK = (("oak0", "#cf9458"), ("oak1", "#c08449"), ("oak2", "#dba468"))
BEAM = ("parkbeam", "#a9683a")
WAFFLE = (("waffle0", "#eeb45c"), ("waffle1", "#d99640"))
TINTED = ("tinted", "#ffffff")
BULB = ("glowbulb", "#ffe08a")
ARROW = ("glowarrow", "#ffd21f")
LIT = ("glowlit", "#ffb84d")


# --- tools ---

def shade(part, how):
    return mark(part, "shade", how)


def around(a, r, z=0.0):
    return (r * math.cos(a), r * math.sin(a), z)


def on_wall(parts, turn, far, z=0.0):
    """What was built in the plane y = 0 looking to -Y goes to a wall "far" from the middle; turn: 0 front, 90 right (+X), -90 left, 180 back."""
    return [put(put(p, (0, -far, z)), (0, 0, 0), math.radians(turn)) for p in parts]


def beam(a, b, wide, deep, what, r=0.06):
    """A soft beam from a to b: wide along x, deep along y."""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    return soft((wide, deep, np.linalg.norm(d)), tuple((a + b) / 2), what, r, roll=math.atan2(d[0], math.hypot(d[1], d[2])), tilt=math.atan2(-d[1], d[2]))


def bulb(at, out, r, what, n=6):
    """Half a ball that looks towards "out" (3 n triangles)."""
    out = np.array(out, float) / np.linalg.norm(out)
    a = np.cross(out, (0, 0, 1) if abs(out[2]) < 0.9 else (0, 1, 0))
    a /= np.linalg.norm(a)
    b = np.cross(out, a)
    verts = [tuple(np.array(at) + out * h * r + (a * math.cos(TAU * k / n) + b * math.sin(TAU * k / n)) * w * r) for w, h in ((1.0, -0.15), (0.78, 0.6)) for k in range(n)]
    verts.append(tuple(np.array(at) + out * r * 0.95))
    faces = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [(n + k, n + (k + 1) % n, 2 * n) for k in range(n)]
    return look_to(_object("bulb", verts, faces, M(what)), tuple(out))


def plate(points, what, way=(0, -1, 0)):
    """A flat face."""
    return look_to(_object("plate", points, [tuple(range(len(points)))], M(what)), way)


def patch(at, r, high=0.14, n=8, long_=1.0, turn=0.0):
    """Snow that lies on something, soft at its edge."""
    part = turned([(1.0, -0.6), (0.90, 0.35), (0.55, 0.9), (0.0, 1.0)], SNOW, n)
    for v in part.data.vertices:
        k = 1.0 + 0.12 * math.sin(math.atan2(v.co.y, v.co.x) * 3 + at[0] * 5 + at[1])
        v.co.x, v.co.y = v.co.x * k, v.co.y * k
    return put(part, at, turn, (r * long_, r, high))


def lump(size, at, rot=(0, 0, 0), n=6, rings=3):
    return blob("lump", size, at, M(SNOW), rot=rot, around=n, rings=rings)


def wedges(point, stripes, along, way):
    """Like floe_toys.skin(), but the stripes [(from u, to u, columns, colour)] do not share their edges: fewer triangles, hard folds between them."""
    parts = []
    for what in dict.fromkeys(q[3] for q in stripes):
        verts, faces = [], []
        for a, b, n, own in stripes:
            if own != what:
                continue
            at = len(verts)
            verts += [point(a + (b - a) * i / n, j / along) for j in range(along + 1) for i in range(n + 1)]
            faces += [(at + j * (n + 1) + i, at + j * (n + 1) + i + 1, at + (j + 1) * (n + 1) + i + 1, at + (j + 1) * (n + 1) + i) for j in range(along) for i in range(n)]
        parts.append(look_to(_object("wedges", verts, faces, M(what)), way))
    return parts


def striped(profile, colors, turn=0.0):
    """A solid of revolution round Z from (radius, z) points in upright stripes (roofs, plinths)."""
    n, k = len(profile) - 1, len(colors)

    def point(u, v):
        r, z = profile[round(v * n)]
        return around(TAU * u, r, z)
    return wedges(point, [(turn + i / k, turn + (i + 1) / k, 1, c) for i, c in enumerate(colors)], n, lambda c: (c.x, c.y, 0.3))


def dot(at, out, r, what, n=5):
    """A flat round spot that looks towards "out"."""
    out = np.array(out, float) / np.linalg.norm(out)
    a = np.cross(out, (0, 0, 1) if abs(out[2]) < 0.9 else (0, 1, 0))
    a /= np.linalg.norm(a)
    b = np.cross(out, a)
    return plate([tuple(np.array(at) + r * (a * math.cos(TAU * k / n) + b * math.sin(TAU * k / n))) for k in range(n)], what, tuple(out))


def pennant(at, long_, high, what):
    """A little flag that flies to +X from a pole."""
    x, y, z = at
    tri = [(x, y, z), (x, y, z - high), (x + long_, y, z - high * 0.45)]
    part = _object("flag", tri + tri, [(0, 1, 2), (5, 4, 3)], M(what))
    return mark(part, "alpha", lambda p: 0.45 if p.x > x + long_ * 0.5 else 0.0)


def round_top(wide, high, z=0.0, y=0.0, n=6):
    """The outline of an opening with a round top."""
    r = wide / 2
    return [(-r, y, z), (r, y, z)] + [(r * math.cos(math.pi * k / n), y, z + high - r + r * math.sin(math.pi * k / n)) for k in range(n + 1)]


def stairs_window(wide, high, snow=True):
    """A window with a round top, turquoise frame and stairs seen inside; z = 0 is its sill."""
    r = wide / 2
    parts = [plate(round_top(wide, high, 0, -0.03), INSIDE), arch(wide + 0.06, high + 0.03, -0.05, -0.05, 0.085, TEAL, 6)]
    for k in range(4):
        x, z = -r * 0.95 + k * wide * 0.20, 0.02 + k * high * 0.155
        parts.append(plate([(x, -0.04 - k * 0.004, z), (r, -0.04 - k * 0.004, z), (r, -0.04 - k * 0.004, z + high * 0.05), (x, -0.04 - k * 0.004, z + high * 0.05)], OAK[2]))
        parts.append(plate([(x + 0.03, -0.038 - k * 0.004, z + 0.0), (r, -0.038 - k * 0.004, z), (r, -0.038 - k * 0.004, z - high * 0.105), (x + 0.03, -0.038 - k * 0.004, max(0.0, z - high * 0.105))], BEAM) if k else
                     plate([(r * 0.2, -0.035, high * 0.62), (r * 0.9, -0.035, high * 0.62), (r * 0.6, -0.035, high * 0.85)], ("inside2", "#745362")))
    parts.append(soft((wide + 0.30, 0.20, 0.12), (0, -0.08, -0.04), TEAL2, 0.04))
    if snow:
        parts.append(lump((wide * 0.45, 0.10, 0.085), (-0.05, -0.11, 0.03), n=7))
    return parts


def arrow(wide, high, back=False):
    """A thick arrow pointing up, glowing, in the plane y = 0 on its orange board; z = 0 is its foot."""
    def shape(k, y):
        w, m = wide / 2, high / 2
        p = [(-w * 0.42, 0), (w * 0.42, 0), (w * 0.42, high * 0.46), (w, high * 0.46), (0, high), (-w, high * 0.46), (-w * 0.42, high * 0.46)]
        return [(x * k, y, m * 0.97 + (z - m * 0.97) * k) for x, z in p]
    big, small = shape(1.0, -0.10), shape(0.78, -0.13)
    parts = [plate(big, ORANGE), plate(small, ARROW)]
    foot = shape(1.0, 0.0)
    for i in range(7):
        j = (i + 1) % 7
        parts.append(plate([big[i], big[j], foot[j], foot[i]], RED2, ((big[j][2] - big[i][2]), 0, -(big[j][0] - big[i][0]))))
    if back:
        parts.append(plate(foot, ORANGE, (0, 1, 0)))
    return parts


# --- the big wheel ---

AXLE = 8.4


def wheel_base():
    slab = soft((8.8, 4.6, 0.86), (0, 0, -0.03), GREY, 0.09)
    parts = [shade(slab, lambda p: 0.0 if p.z > 0.35 else 0.14)]
    for x in (-1.5, 1.5):
        parts.append(plate([(x - 0.02, -2.2, 0.402), (x + 0.02, -2.2, 0.402), (x + 0.02, 2.2, 0.402), (x - 0.02, 2.2, 0.402)], STONE2, (0, 0, 1)))
    for y in (-1, 1):
        for x in (-1, 1):
            foot, top = np.array((3.1 * x, 1.62 * y, 0.35)), np.array((0.30 * x, 1.42 * y, AXLE - 0.1))
            parts.append(beam(foot, top, 0.62, 0.30, TEAL, 0.05))
            parts.append(box((1.0, 0.75, 0.16), (3.12 * x, 1.62 * y, 0.46), TEAL2))
            for k in range(7):
                at = foot + (top - foot) * (0.13 + k * 0.115)
                parts.append(bulb((at[0], at[1] + 0.155 * y, at[2]), (0, y, 0), 0.115, BULB, 5))
            parts.append(lump((0.62, 0.42, 0.24), (3.3 * x, (1.70 + 0.08 * x) * y, 0.44), n=9))
            parts.append(lump((0.36, 0.13, 0.13), (3.02 * x, 1.86 * y, 0.68), rot=(0, 0.2 * x, 0)))
        # the end of the axle, red, turquoise and golden
        cap = spin([(RED2, [(0.0, 0.0), (0.66, 0.0)]), (RED, [(0.70, 0.04), (0.70, 0.50), (0.62, 0.56), (0.50, 0.56)]), (GOLD, [(0.50, 0.57), (0.46, 0.60), (0.40, 0.60)]),
                    (SKY, [(0.40, 0.59), (0.27, 0.59)]), (GOLD, [(0.27, 0.62), (0.18, 0.67), (0.0, 0.69)])], 14)
        parts.append(put(cap, (0, 1.22 * y, AXLE), 0.0, 1.0, math.pi / 2 if y < 0 else -math.pi / 2))
    for at, r, long_ in (((-3.9, -2.35, 0.02), 0.55, 1.6), ((0.6, -2.45, 0.0), 0.42, 1.8), ((4.35, 0.6, 0.0), 0.5, 0.9), ((3.6, 2.35, 0.0), 0.5, 1.5), ((-2.2, 2.4, 0.0), 0.45, 1.6)):
        parts.append(patch(at, r, 0.20, 8, long_))
    parts.append(lump((0.75, 0.28, 0.12), (1.6, -2.15, 0.36), n=8))
    return done("wheel_base", parts, foot=0.10)


def wheel():
    """Turns round the axis of the game's z (here y). Eight places for gondolas, the first at angle 0."""
    parts = []

    def at(a, r, y):
        return (r * math.cos(a), y, r * math.sin(a))
    for y in (-0.75, 0.75):
        parts.append(tube("rim", [at(TAU * k / 40, 5.6, y) for k in range(40)], 0.125, M(RED), around=5, steps=1, closed=True, up=(0, 1, 0)))
        parts.append(tube("inner", [at(TAU * k / 24, 2.9, y) for k in range(24)], 0.09, M(TEAL), around=4, steps=1, closed=True, up=(0, 1, 0)))
        s = 1 if y > 0 else -1
        for k in range(8):
            a = TAU * k / 8
            parts.append(log(at(a, 0.4, y * 1.04), at(a, 5.55, y), 0.085, GOLD, 5))
            parts.append(bulb(at(a, 5.6, y + 0.09 * s), (0, s, 0), 0.16, YELLOW))
            parts.append(bulb(at(a + TAU / 16, 5.6, y + 0.09 * s), (0, s, 0), 0.10, BULB, 5))
    for k in range(8):
        a = TAU * k / 8
        parts.append(log(at(a, 5.6, -0.75), at(a, 5.6, 0.75), 0.07, GOLD2, 5))
    hub = spin([(GOLD, [(0.0, -1.14), (0.36, -1.14), (0.42, -1.10)]), (RED, [(0.42, -1.10), (0.42, -0.95), (0.78, -0.92), (0.82, -0.86), (0.82, -0.62), (0.60, -0.52), (0.60, 0.52), (0.82, 0.62), (0.82, 0.86), (0.78, 0.92), (0.42, 0.95), (0.42, 1.10)]),
                (GOLD, [(0.42, 1.10), (0.36, 1.14), (0.0, 1.14)])], 14)
    parts.append(put(hub, (0, 0, 0), 0.0, 1.0, math.pi / 2))
    return done("wheel", parts, foot=0.0)


def gondola():
    """Hangs from the origin. The bowl, the posts and the roof are white: they take the colour of the thing."""
    n = 11
    bowl = turned([(0.0, -1.70), (0.36, -1.67), (0.64, -1.47), (0.74, -1.12)], TINTED, n)
    rim = turned([(0.73, -1.14), (0.78, -1.08), (0.73, -1.02), (0.66, -1.05)], TINTED, n)
    roof = turned([(0.66, -0.40), (0.76, -0.37), (0.64, -0.16), (0.36, -0.03), (0.0, 0.0)], TINTED, n)
    own = [bowl, rim, roof] + [log(around(TAU * k / 4 + 0.4, 0.69, -1.08), around(TAU * k / 4 + 0.4, 0.66, -0.36), 0.04, TINTED, 3) for k in range(4)]
    shade(rim, -0.05)
    shade(bowl, lambda p: 0.22 if p.z < -1.6 else 0.10)
    for p in own:
        mark(p, "alpha", TINT)
    inside = look_to(turned([(0.0, -1.42), (0.52, -1.40), (0.67, -1.05)], OAK[1], n), lambda p: (-p.x, -p.y, 0.3))
    under = look_to(turned([(0.70, -0.39), (0.0, -0.30)], OAK[2], n), (0, 0, -1))
    seat = turned([(0.30, -1.42), (0.0, -1.22)], OAK[2], 6)
    cap = turned([(0.62, -0.20), (0.58, -0.07), (0.32, 0.05), (0.0, 0.09)], SNOW, n, 0.16, 4)
    return done("gondola", own + [shade(inside, 0.2), shade(under, 0.2), seat, cap], foot=0.0)


# --- the carousel ---

def carousel():
    parts = striped([(4.12, 0.02), (4.12, 0.30)], [RED, CREAM] * 18)
    parts.append(turned([(4.42, -0.40), (4.42, 0.02), (4.36, 0.09), (4.10, 0.09)], RED, 36))
    parts.append(turned([(4.14, 0.23), (4.18, 0.26), (4.14, 0.29), (3.9, 0.29)], GOLD2, 32))
    for a, r, long_ in ((-2.0, 0.34, 1.9), (-0.75, 0.42, 2.0), (0.5, 0.34, 1.8), (2.1, 0.45, 1.8), (3.4, 0.30, 2.0)):
        parts.append(patch(around(a, 4.36, 0.03), r, 0.17, 7, long_, a + math.pi / 2))
    return done("carousel", parts, foot=0.10)


def fish(what, fin, stripes=False, lean=True):
    """Looks to +Y, 1.35 m long, the middle at the origin."""
    body = blob("fish", (0.23, 0.56, 0.36), (0, 0.05, 0), M(what), taper=0.45, around=6 if lean else 7, rings=5)
    shade(body, lambda p: -0.35 if p.z < -0.12 else 0.32 if stripes and math.sin(p.y * 13) > 0.3 else 0.0)
    parts = [body]
    for shape in ([(0, -0.36, 0.06), (0, -0.74, 0.34), (0, -0.62, 0.0), (0, -0.74, -0.32), (0, -0.36, -0.06)], [(0, 0.30, 0.28), (0, 0.10, 0.52), (0, -0.28, 0.40), (0, -0.30, 0.12)]):
        for s in (-1, 1):
            parts.append(plate([(0.02 * s + x, y, z) for x, y, z in shape], fin, (s, 0, 0)))
    for s in (-1, 1):
        parts.append(bulb((0.150 * s, 0.40, 0.09), (s, 0.45, 0.1), 0.095, WHITE, 5))
        parts.append(dot((0.243 * s, 0.445, 0.10), (s, 0.5, 0.1), 0.055, BLACK))
    return parts


def seal(what, belly, n=7, big=1.0, fine=False):
    """Looks to +Y, sits on z = 0, about 1.1 m long and high; big: how big its head is, fine: more triangles (the plush seal)."""
    trunk = tube("trunk", [(0, -0.74, 0.17), (0, -0.40, 0.21), (0, 0.0, 0.31), (0, 0.18, 0.44), (0, 0.27, 0.62), (0, 0.30, 0.82)], [0.09, 0.22, 0.33, 0.33, 0.27, 0.19], M(what), around=n, steps=1, up=(1, 0, 0))
    parts = [shade(trunk, lambda p: -0.20 if p.y > 0.2 and p.z < 0.7 else 0.0)]
    h = np.array((0, 0.34, 0.94 + 0.10 * (big - 1)))
    r = 0.255 * big
    parts.append(blob("head", (r, r * 0.96, r * 0.94), h, M(what), around=n + 1, rings=6 if fine else 5))
    if not fine:
        parts.append(blob("muzzle", (r * 0.55, r * 0.40, r * 0.30), h + (0, 0.80 * r, -0.24 * r), M(belly), around=6, rings=4))
    for s in (-1, 1):
        if fine:
            parts.append(blob("cheek", (r * 0.34, r * 0.28, r * 0.25), h + (0.24 * r * s, 0.88 * r, -0.24 * r), M(belly), around=6, rings=4))
            parts.append(dot(h + (0.37 * r * s, 1.055 * r, 0.29 * r), (0.35 * s, 1, 0.3), r * 0.055, WHITE, 4))
        parts.append(bulb(h + (0.40 * r * s, 0.84 * r, 0.20 * r), (0.45 * s, 1, 0.15), r * 0.17, BLACK, 6 if fine else 5))
        parts.append(blob("flipper", (0.12, 0.25, 0.055), (0.34 * s, 0.20, 0.10), M(what), rot=(-0.2, 0.35 * s, -0.75 * s), around=6 if fine else 5, rings=3))
        parts.append(blob("tail", (0.10, 0.21, 0.05), (0.11 * s, -0.86, 0.24), M(what), rot=(-0.5, 0, 0.5 * s), around=6 if fine else 5, rings=3))
    parts.append(bulb(h + (0, 1.12 * r, -0.09 * r), (0, 1, 0.3), r * 0.15, BLACK, 5))
    return parts


def striped_pole(x, y, low, high, r=0.075, bands=8):
    """A thin pole in slanting red and white pieces."""
    sides, parts = 4, []
    for c, what in enumerate((RED, CREAM)):
        verts, faces = [], []
        for b in range(c, bands, 2):
            at = len(verts)
            verts += [(x + r * math.cos(TAU * k / sides), y + r * math.sin(TAU * k / sides), min(high, max(low, low + (high - low) * (b + q) / bands + 0.9 * r * math.sin(TAU * k / sides + 0.6)))) for q in (0, 1) for k in range(sides)]
            faces += [(at + k, at + (k + 1) % sides, at + sides + (k + 1) % sides, at + sides + k) for k in range(sides)]
        parts.append(look_to(_object("pole", verts, faces, M(what)), lambda c: (c.x - x, c.y - y, 0)))
    return parts


def carousel_ring():
    parts = []
    # the floor: two rings of boards, exactly flat; a golden rim
    for r0, r1, count, n in ((0.9, 2.55, 12, 2), (2.55, 4.02, 24, 1)):
        def flat(u, v, r0=r0, r1=r1):
            return around(TAU * u, r1 + (r0 - r1) * v, 0.5)
        parts += wedges(flat, [(k / count, (k + 1) / count, n, OAK[k * 2 % 3]) for k in range(count)], 1, (0, 0, 1))
    parts.append(turned([(4.18, 0.28), (4.22, 0.44), (4.17, 0.50), (3.97, 0.50)], GOLD, 32))
    # the column in the middle: red foot, golden ribs, turquoise fields and mirrors
    parts.append(turned([(1.0, 0.5), (1.0, 0.72), (0.78, 0.82)], RED, 12))
    wide = ((0.86, 0.78), (0.74, 1.3), (0.66, 2.1), (0.74, 3.0), (1.05, 3.95))

    def column(u, v):
        r, z = wide[round(v * 4)]
        return around(TAU * u - TAU / 4, r, z)
    fields = []
    for k in range(8):
        a = (k - 0.5) / 8
        fields += [(a, a + 0.03, 1, GOLD), (a + 0.03, a + 0.125, 1, TEAL if k % 2 else MIRROR)]
    parts += wedges(column, fields, 4, lambda c: (c.x, c.y, 0))
    for k in range(8):
        a = TAU * (k - 0.5 + 0.12) / 8 - TAU / 4
        for z in (1.3, 2.6):
            parts.append(bulb(around(a, float(np.interp(z, [p[1] for p in wide], [p[0] for p in wide])), z), around(a, 1), 0.08, BULB, 4))
    # striped poles and what one rides on
    animals = (("seal", ("seal0", "#8f8078"), ("seal1", "#cbbdb0")), (("fish0", "#4fb4e6"), ("fin0", "#2c86c4")), (("fish1", "#fb9238"), ("fin1", "#e06a1e")), (("fish2", "#7d9ee8"), ("fin2", "#4c68c0")),
               ("seal", ("seal2", "#a3adbd"), ("seal3", "#e2e8ef")), (("fish3", "#f47e9c"), ("fin3", "#d0527a")), (("fish4", "#ffd046"), ("fin4", "#ee9f26")), (("fish5", "#5cc58a"), ("fin5", "#2f9a68")))
    for k, what in enumerate(animals):
        a = TAU * (k + 0.5) / 8 - TAU / 4
        x, y, _ = around(a, 3.1)
        parts += striped_pole(x, y, 0.5, 3.88)
        body = seal(what[1], what[2]) if what[0] == "seal" else fish(what[0], what[1], k == 2)
        parts += [put(p, (x, y, 0.66 if what[0] == "seal" else 1.22 + 0.14 * (k % 2)), a, 1.12 if what[0] == "seal" else 1.28) for p in body]
    # the crown: fields in golden frames, high in the middle of each
    def hump(u):
        return 0.5 - 0.5 * math.cos(TAU * (u * 8 % 1.0))

    def crown(u, v):
        return around(TAU * u - TAU / 16, 4.20 + 0.10 * v, 3.80 + v * (0.62 + 0.20 * hump(u)))
    fields = []
    for k in range(8):
        fields += [((k - 0.07) / 8, (k + 0.07) / 8, 1, GOLD), ((k + 0.07) / 8, (k + 0.93) / 8, 3, (CREAM, TEAL)[k % 2])]
    parts += wedges(crown, fields, 1, lambda c: (c.x, c.y, 0))
    parts.append(tube("low", [around(TAU * k / 24, 4.27, 3.79) for k in range(24)], 0.10, M(GOLD), around=3, steps=1, closed=True))
    parts.append(tube("high", [crown(k / 28, 1.0) for k in range(28)], 0.10, M(GOLD), around=3, steps=1, closed=True))
    for k in range(8):
        a = TAU * k / 8 - TAU / 16
        parts.append(put(bulb((0, 0, 0), (1, 0, 0), 1.0, GOLD, 7), around(a, 4.28, 4.12), a, (0.10, 0.22, 0.36)))
        parts.append(put(dot((0, 0, 0), (1, 0, 0), 1.0, SKY if k % 2 else TEAL, 7), around(a, 4.385, 4.12), a, (1, 0.14, 0.25)))
        a += TAU / 16
        if k % 2 == 0:
            parts.append(put(dot((0, 0, 0), (1, 0, 0), 1.0, RED, 8), around(a, 4.305, 4.12), a, (1, 0.75, 0.17)))
        else:
            for t in (-1, 1):
                parts.append(put(dot((0, 0.5 * t, 0), (1, 0, 0), 0.5, YELLOW, 4), around(a, 4.305, 4.12), a, (1, 0.62, 0.12)))
        parts.append(lump((0.18, 0.62 if k % 3 else 0.42, 0.14), around(a + 0.03, 4.29, 4.66), rot=(0, 0, a)))
    # the tent, seen from below as well
    parts += striped([(4.26, 4.38), (2.9, 4.74), (1.6, 5.10), (0.50, 5.46)], [RED, CREAM] * 9, 0.01)
    parts.append(shade(look_to(turned([(4.2, 3.86), (0.8, 3.98)], CREAM, 18), (0, 0, -1)), 0.12))
    parts.append(spin([(GOLD, [(0.50, 5.38), (0.61, 5.46), (0.42, 5.58)]), (TEAL, [(0.40, 5.57), (0.10, 5.92)])], 9))
    parts.append(blob("ball", (0.23, 0.23, 0.23), (0, 0, 6.08), M(GOLD), around=7, rings=5))
    for a, r, z in ((-1.1, 3.3, 4.66), (2.6, 3.4, 4.63)):
        parts.append(lump((0.50, 0.42, 0.07), around(a, r, z), rot=(0, 0.28, a)))
    return done("carousel_ring", parts, foot=0.0)


# --- the tower with the chute ---

def on_chute(deg, r, more=0.0):
    """A point of the chute: deg = degrees from its top (0 to 540)."""
    a = math.radians(90.0 - deg)  # it begins at the back and goes on over +X
    return (r * math.cos(a), r * math.sin(a), 6.2 - 5.85 * deg / 540.0 + more)


def chute():
    parts = []
    look = (([(2.14, 0.24), (2.30, 0.24), (2.40, 0.0)], 0.12), ([(2.40, 0.0), (2.62, 0.0), (3.58, 0.0), (3.80, 0.0)], 0.0), ([(3.80, 0.0), (3.86, 0.30)], 0.12),
            ([(3.96, 0.30), (4.02, 0.02), (3.84, -0.26), (3.40, -0.36), (2.14, -0.36)], 0.05))
    for k in range(18):
        what = RED if k % 2 else YELLOW
        for line, dark in look:
            n = len(line)
            verts = [on_chute(k * 30 + j * 10, r, z) for j in range(4) for r, z in line]
            faces = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(3) for i in range(n - 1)]
            part = _object("chute", verts, faces, M(what))
            # inside: looks up and to the middle of the chute; outside: away from it
            p = part.data.polygons[0]
            deg = k * 30 + 5
            c = np.array(p.center) - np.array(on_chute(deg, 3.1, 0.25 if dark != 0.05 else 0.0))
            if p.normal.dot(c) * (1 if dark == 0.05 else -1) < 0:
                part.data.flip_normals()
            rs = (2.40, 3.80)
            parts.append(shade(part, lambda p, rs=rs, dark=dark: dark if dark else 0.16 if min(abs(math.hypot(p.x, p.y) - r) for r in rs) < 0.05 else 0.0))
    parts.append(tube("rim", [on_chute(k * 10, 3.91, 0.30) for k in range(55)], 0.08, M(ORANGE), around=4, steps=1))
    outline = [(2.14, 0.24), (2.30, 0.24), (2.40, 0.0), (3.80, 0.0), (3.86, 0.30), (3.96, 0.30), (4.02, 0.02), (3.84, -0.26), (3.40, -0.36), (2.14, -0.36)]
    for deg, way in ((0, -1), (540, -1)):
        parts.append(plate([on_chute(deg, r, z) for r, z in outline], ORANGE, (way, 0, 0)))
    return parts


def slide_tower():
    high = 8.0

    def wall(u, v):
        return around(TAU * u, 2.2 - 0.14 * v, -0.4 + (high + 0.4) * v)
    turns = 0.62  # orange bands wind round it
    fields = []
    for k in range(4):
        fields.append((lambda v, k=k: (k * 0.25 + v * turns), lambda v, k=k: ((k + 1) * 0.25 + v * turns), 5, CREAM if k % 2 else ORANGE))
    parts = [skin(wall, fields, 13)]
    parts.append(turned([(2.34, -0.4), (2.32, 0.12), (2.22, 0.20)], BEAM, 24))
    parts += chute()
    # the door that lifts one to the top, with its arrows
    door = [plate(round_top(1.3, 1.9, 0.0, 0.0, 8), INSIDE), arch(1.38, 1.94, -0.02, -0.02, 0.13, TEAL, 8)]
    door.append(plate(round_top(0.96, 1.62, 0.0, -0.02, 6), LIT))
    for k in range(3):  # light that rises
        z = 0.24 + k * 0.42
        door.append(plate([(-0.34, -0.04, z), (0.0, -0.04, z + 0.26), (0.0, -0.04, z + 0.46), (-0.34, -0.04, z + 0.20)], ("glowrise", "#fff0a8")))
        door.append(plate([(0.34, -0.04, z), (0.0, -0.04, z + 0.26), (0.0, -0.04, z + 0.46), (0.34, -0.04, z + 0.20)], ("glowrise", "#fff0a8")))
    parts += on_wall(door, -90, 2.23)
    parts += on_wall([put(p, (0, 0, 2.03)) for p in arrow(0.95, 0.85)], -90, 2.14)
    parts += on_wall([put(p, (0, 0, 2.85)) for p in arrow(1.50, 1.60, True)], -90, 4.02)
    # windows with stairs
    parts += on_wall(stairs_window(0.95, 1.45), 14, 2.07, 6.05)
    parts += on_wall(stairs_window(0.95, 1.45), 90, 2.07, 6.15)
    parts += on_wall(stairs_window(0.95, 1.40), 22, 2.13, 1.75)
    # the balcony with its door
    parts += on_wall([plate(round_top(1.0, 1.45, 0.0, -0.02), INSIDE), arch(1.06, 1.48, -0.03, -0.03, 0.085, TEAL, 6)], 200, 2.06, 6.2)
    floor = [(-1.5, 4.0), (0.0, 4.0), (0.0, 2.05), (-1.5, 1.4)]
    parts.append(plate([(x, y, 6.2) for x, y in floor], OAK[2], (0, 0, 1)))
    parts.append(plate([(x, y, 6.0) for x, y in floor], BEAM, (0, 0, -1)))
    for (x0, y0), (x1, y1), way in (((-1.5, 4.0), (0.0, 4.0), (0, 1, 0)), ((-1.5, 1.4), (-1.5, 4.0), (-1, 0, 0)), ((0.0, 2.1), (0.0, 4.0), (1, 0, 0))):
        parts.append(plate([(x0, y0, 6.0), (x1, y1, 6.0), (x1, y1, 6.2), (x0, y0, 6.2)], OAK[1], way))
    for x in (-1.12, -0.75, -0.38):
        parts.append(plate([(x - 0.015, 1.9, 6.203), (x + 0.015, 1.9, 6.203), (x + 0.015, 3.98, 6.203), (x - 0.015, 3.98, 6.203)], BEAM, (0, 0, 1)))
    rail = [(-1.46, 2.0), (-1.46, 2.65), (-1.46, 3.3), (-1.46, 3.96), (-0.97, 3.96), (-0.48, 3.96), (0.02, 3.96)]
    for i, (x, y) in enumerate(rail):
        thick = i in (3, 6)
        parts.append(log((x, y, 6.15), (x, y, 7.0 if thick else 6.88), 0.075 if thick else 0.045, OAK[1], 5))
        if thick:
            parts.append(bulb((x, y, 7.0), (0, 0, 1), 0.11, GOLD))
    for a, b in ((rail[0], rail[3]), (rail[3], rail[6])):
        parts.append(tube("rail", [(*a, 6.88), (*b, 6.88)], 0.07, M(OAK[0]), around=5, steps=1))
        parts.append(tube("snow", [(a[0] * 0.8 + b[0] * 0.2, a[1] * 0.8 + b[1] * 0.2, 6.95), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 6.96), (a[0] * 0.2 + b[0] * 0.8, a[1] * 0.2 + b[1] * 0.8, 6.95)], [0.03, 0.08, 0.03], M(SNOW), around=5, steps=2))
    for x in (-1.25, -0.25):
        parts.append(beam((x, math.sqrt(2.08 ** 2 - x * x) - 0.05, 5.0), (x, 3.6, 6.0), 0.14, 0.14, BEAM, 0.03))
    # the roof
    parts.append(turned([(2.02, 7.86), (2.52, 7.80), (2.62, 7.88), (2.56, 8.02), (2.40, 8.06)], RED2, 24))
    parts += striped([(2.54, 8.00), (1.95, 8.55), (1.25, 9.05), (0.55, 9.52)], [RED, YELLOW] * 8, 0.02)
    parts.append(turned([(1.22, 9.04), (1.18, 9.20), (0.70, 9.62), (0.28, 9.92), (0.0, 10.0)], SNOW, 20, 0.24, 5))
    for a, long_ in ((-2.2, 0.75), (-1.0, 0.55), (-0.1, 0.8), (1.2, 0.7), (2.6, 0.6)):
        parts.append(lump((0.24, long_, 0.20), around(a, 2.40, 8.08), rot=(0, 0, a), n=8))
    for a, r, long_ in ((-0.4, 0.6, 1.3), (0.9, 0.55, 1.5), (2.2, 0.6, 1.4), (-2.25, 0.45, 1.3)):
        parts.append(patch(around(a, 2.45, 0.0), r, 0.26, 8, long_, a + math.pi / 2))
    parts += [soft((1.5, 1.6, 0.20), (-0.95, -3.1, -0.02), OAK[0], 0.05), patch((-0.95, -3.1, 0.07), 0.80, 0.07, 9)]
    return done("slide_tower", parts, foot=0.12)


# --- the bouncy castle ---

def puffy(points, r, what, n=6):
    """A blown up roll along a line."""
    return tube("puff", points, r, M(what), around=n, steps=1)


def castle_wall(turn, half, window=True):
    """A soft wall in the plane y = -3.2, from -half to half, up to 2.3 with its green roll."""
    parts = [soft((2 * half, 0.62, 1.7), (0, -3.2, 1.20), PINK, 0.16), puffy([(-half, -3.2, 2.0), (0, -3.2, 2.02), (half, -3.2, 2.0)], 0.33, GREEN, 8),
             tube("snow", [(-half * 0.62, -3.2, 2.26), (-half * 0.25, -3.22, 2.30), (half * 0.15, -3.18, 2.30), (half * 0.6, -3.2, 2.26)], [0.10, 0.20, 0.18, 0.08], M(SNOW), around=6, steps=1, wide=1.2)]
    if window:
        for s in (-1, 1):
            y = -3.2 + 0.325 * s
            for w, h, d, what in ((2.9, 1.0, 0.0, RED2), (2.6, 0.76, 0.012, MIRROR)):
                parts.append(plate([(x, y + d * s, z) for x, z in ((-w / 2, 1.20 - h / 2), (w / 2, 1.20 - h / 2), (w / 2, 1.20 + h / 2), (-w / 2, 1.20 + h / 2))], what, (0, s, 0)))
            for x in (-0.55, 0.65):
                parts.append(plate([(x + a, y + 0.022 * s, z) for a, z in ((-0.32, 0.84), (-0.08, 0.84), (0.34, 1.56), (0.10, 1.56))], WHITE, (0, s, 0)))
    return [put(p, (0, 0, 0), turn) for p in parts]


def bouncy():
    parts = [soft((7.45, 7.45, 0.86), (0, 0, 0.02), BLUE, 0.22)]
    # the floor: puffed stripes, 0.5 at their edges
    tones = (GREEN, YELLOW, ORANGE)
    n = 9
    for k in range(n):
        y0, y1 = -3.62 + 6.7 * k / n, -3.62 + 6.7 * (k + 1) / n
        half = 1.42 if y0 < -2.95 else 2.95
        rows = [(y0, 0.46), (y0 + 0.09, 0.50), ((y0 + y1) / 2, 0.525), (y1 - 0.09, 0.50), (y1, 0.46)]
        parts.append(shade(look_to(_object("stripe", [(x, y, z) for y, z in rows for x in (-half, half)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(4)], M(tones[k % 3])), (0, 0, 1)), lambda p: 0.22 if p.z < 0.47 else 0.0))
    # walls: back, left, right, and the two beside the way in
    parts += castle_wall(math.pi, 2.8) + castle_wall(math.pi / 2, 2.8) + castle_wall(-math.pi / 2, 2.8)
    for s in (-1, 1):
        parts.append(soft((1.3, 0.62, 1.8), (2.32 * s, -3.2, 1.22), PINK, 0.16))
    # the arch over the way in
    line = [((1.42, 0.45), (2.05, 0.45)), ((1.42, 1.2), (2.05, 1.2)), ((1.42, 1.85), (2.10, 1.95)), ((1.24, 2.24), (1.86, 2.56)), ((0.78, 2.47), (1.12, 2.98)), ((0.0, 2.56), (0.0, 3.14))]
    line = line + [((-a[0], a[1]), (-b[0], b[1])) for a, b in line[-2::-1]]
    section = ((0.0, -0.22), (0.18, -0.40), (0.82, -0.40), (1.0, -0.22), (1.0, 0.22), (0.82, 0.40), (0.18, 0.40), (0.0, 0.22))

    def gate(u, v):
        a, b = line[round(v * (len(line) - 1))]
        t, y = section[round(u * 8) % 8]
        return (a[0] + (b[0] - a[0]) * t, -3.2 + y, a[1] + (b[1] - a[1]) * t)
    parts.append(shade(sheet("gate", gate, 8, len(line) - 1, M(PINK), closed=True), lambda p: 0.12 if abs(p.y + 3.2) < 0.3 and p.z < 2.6 and abs(p.x) < 1.45 else 0.0))
    parts.append(tube("snow", [(-1.50, -3.2, 2.78), (-1.05, -3.2, 3.05), (0.0, -3.2, 3.20), (0.80, -3.2, 3.11), (1.25, -3.2, 2.93)], [0.08, 0.17, 0.20, 0.18, 0.07], M(SNOW), around=6, steps=2, wide=1.5))
    # towers with onion tops
    for i, (x, y) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        top = (RED, RED, ORANGE, ORANGE)[i]
        tower = spin([(SKY, [(0.66, 0.30), (0.70, 0.55), (0.60, 0.74)]), (YELLOW, [(0.52, 0.72), (0.52, 2.72)]), (BLUE, [(0.52, 2.70), (0.70, 2.90), (0.72, 3.14), (0.68, 3.28)]),
                      (top, [(0.67, 3.26), (0.60, 3.60), (0.38, 3.98), (0.27, 4.12)]), (SNOW, [(0.33, 4.02), (0.30, 4.16), (0.0, 4.54)])], 10)
        tower = put(tower, (3.2 * x, 3.2 * y, 0))
        parts += [tower, log((3.2 * x, 3.2 * y, 4.4), (3.2 * x, 3.2 * y, 5.1), 0.04, GOLD, 4), blob("ball", (0.08, 0.08, 0.08), (3.2 * x, 3.2 * y, 5.14), M(GOLD), around=5, rings=4),
                  pennant((3.2 * x + 0.03, 3.2 * y, 5.05), 0.72, 0.40, (RED, YELLOW, SKY, PINK)[i]), lump((0.30, 0.24, 0.13), (3.2 * x + 0.25, 3.2 * y - 0.50, 3.30), rot=(-0.5, 0, 0.4))]
    # the soft step
    steps = (RED, PINK, RED, PINK, RED)
    for k, what in enumerate(steps):
        x0, x1 = -1.05 + k * 0.42, -0.63 + k * 0.42
        rows = [(-3.62, 0.47), (-3.95, 0.40), (-4.35, 0.18), (-4.72, 0.05), (-4.80, -0.3)]
        verts = [(x, y, z - (0.04 if j != 1 else 0)) for y, z in rows for j, x in enumerate((x0, (x0 + x1) / 2, x1))]
        parts.append(look_to(_object("step", verts, [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(4) for j in range(2)], M(what)), (0, -0.5, 1)))
    for s in (-1, 1):
        parts.append(puffy([(1.22 * s, -3.55, 0.42), (1.22 * s, -3.98, 0.38), (1.22 * s, -4.38, 0.17), (1.22 * s, -4.74, 0.04)], 0.20, YELLOW, 7))
    # snow round it
    for at, r, long_, turn in (((-2.6, -3.75, 0.1), 0.45, 1.8, 0), ((3.72, -0.8, 0.1), 0.45, 2.2, 1.57), ((-3.72, 1.0, 0.1), 0.45, 2.4, 1.57), ((1.0, 3.72, 0.1), 0.45, 2.6, 0)):
        parts.append(patch(at, r, 0.30, 7, long_, turn))
    return done("bouncy", parts, foot=0.08)


# --- stands ---

def cone_cream(at, size=1.0, small=False):
    """A cone with a swirl of ice cream, standing with its tip at the point."""
    n, m = (5, 2) if small else (9, 5)
    parts = []
    if small:
        parts.append(turned([(0.03, 0.0), (0.13, 0.30)], WAFFLE[0], n))
        parts += [turned([(0.13, 0.28), (0.17, 0.36), (0.10, 0.46), (0.0, 0.60)], ("cream0", "#ff9cbc"), 6)]
        return [put(p, at, 0, size) for p in parts]
    # waffle: diamonds in two tones
    r = lambda k: 0.10 + 0.40 * k / m  # noqa: E731
    for tone in (0, 1):
        verts, faces = [], []
        for j in range(-1, m):
            if (j + 1) % 2 != tone:
                continue
            for i in range(n):
                p = []
                for a, b in ((i, j), (i + 0.5, j + 1), (i, j + 2), (i - 0.5, j + 1)):
                    b = min(max(b, 0), m)
                    p.append(around(TAU * (a + 0.5 * (j % 2)) / n, r(b), 0.98 * b / m))
                faces.append([len(verts) + q for q in range(4)])
                verts += p
        parts.append(look_to(_object("waffle", verts, faces, M(WAFFLE[tone])), lambda c: (c.x, c.y, 0)))
    parts.append(turned([(0.50, 0.93), (0.58, 0.97), (0.58, 1.13), (0.50, 1.17)], WAFFLE[0], 12))
    pink, lemon, vanilla = ("cream0", "#ff94b8"), ("cream1", "#ffe06e"), ("cream2", "#fff4dc")
    parts += [blob("pink", (0.42, 0.44, 0.38), (-0.20, -0.06, 1.34), M(pink), around=8, rings=5), blob("lemon", (0.42, 0.44, 0.36), (0.24, -0.04, 1.32), M(lemon), around=8, rings=5)]
    for x, y, z, what in ((-0.34, -0.42, 1.06, pink), (-0.08, -0.50, 0.98, pink), (0.24, -0.50, 1.04, lemon), (0.46, -0.28, 0.98, lemon), (-0.52, -0.08, 1.04, pink)):
        parts.append(blob("drip", (0.095, 0.08, 0.20), (x, y, z), M(what), around=5, rings=3))
    parts.append(blob("swirl", (0.40, 0.39, 0.22), (0.02, 0, 1.68), M(vanilla), rot=(0, -0.15, 0), around=8, rings=4))
    parts.append(tube("swirl", [(-0.30, -0.22, 1.62), (0.02, -0.40, 1.68), (0.32, -0.20, 1.78), (0.24, 0.16, 1.84)], [0.03, 0.08, 0.08, 0.04], M(pink), around=4, steps=1))
    parts.append(tube("tip", [(0.0, 0, 1.78), (0.02, 0, 1.96), (0.06, 0, 2.12), (-0.03, 0, 2.30), (-0.10, 0, 2.36)], [0.25, 0.28, 0.17, 0.07, 0.015], M(pink), around=7, steps=1, up=(0, 1, 0)))
    return [put(p, at, 0.12, size, 0.0, 0.16) for p in parts]


def ice_stand():
    half, deep, high, peak = 1.78, 1.36, 2.12, 2.92
    parts = [box((2 * half - 0.1, 2 * deep - 0.1, 2.5), (0, 0, 0.85), CREAM)]
    # boards of the front (below the counter), the back and the gables
    for k in range(8):
        x = -half + 0.22 + k * (2 * half - 0.44) / 7
        parts.append(shade(plate([(x + a, -deep - (0.05 if abs(a) < 0.2 else 0.02), z) for a, z in ((-0.236, -0.4), (0.236, -0.4), (0.236, 0.9), (-0.236, 0.9))], OAK[k % 3]), 0.05))
        parts.append(plate([(x + a, -deep - 0.022, z) for a, z in ((0.216, -0.4), (0.236, -0.4), (0.236, 0.9), (0.216, 0.9))], BEAM))
    parts.append(plate([(x, -deep + 0.03, z) for x, z in ((-1.65, 0.85), (1.65, 0.85), (1.65, 2.05), (-1.65, 2.05))], INSIDE))
    parts.append(plate([(x, -deep + 0.02, z) for x, z in ((-0.4, 1.22), (1.65, 1.22), (1.65, 1.34), (-0.4, 1.34))], ("shelf", "#8d6660")))
    for s in (-1, 1):
        for y in (-1, 1):
            parts.append(soft((0.26, 0.26, high + 0.5), (s * half, y * deep, (high - 0.4) / 2 + 0.05), BEAM, 0.06))
        parts.append(look_to(_object("gable", [(s * (half + 0.0), -deep - 0.1, high - 0.05), (s * half, deep + 0.1, high - 0.05), (s * half, 0, peak)], [(0, 1, 2)], M(OAK[2])), (s, 0, 0)))
        for y in (-1, 1):
            parts.append(box((0.16, math.hypot(deep + 0.24, peak - high + 0.18) + 0.1, 0.22), (s * (half + 0.12), y * (deep + 0.24) / 2, (high + peak - 0.14) / 2), BEAM, tilt=-y * math.atan2(peak - high + 0.18, deep + 0.24)))
        parts.append(box((0.14, 2 * deep, 0.18), (s * (half + 0.02), 0, high - 0.02), BEAM))
        parts.append(box((0.12, 2 * deep, 0.90), (s * (half - 0.02), 0, 0.05), OAK[1]))
        # a window in the gable wall
        x = s * (half + 0.01)
        parts.append(box((0.10, 0.96, 1.02), (x, 0, 1.30), BEAM))
        parts.append(plate([(x + 0.056 * s, y, z) for y, z in ((-0.36, 0.92), (0.36, 0.92), (0.36, 1.68), (-0.36, 1.68))], INSIDE, (s, 0, 0)))
        parts.append(box((0.26, 1.06, 0.10), (x + 0.06 * s, 0, 0.82), OAK[0]))
        parts += [lump((0.13, 0.36, 0.08), (x + 0.09 * s, -0.08, 0.89)), lump((0.10, 0.44, 0.09), (x + 0.03 * s, 0.05, 1.83))]
    for k in range(4):
        parts.append(plate([(x, deep + 0.02, z) for x, z in ((-half, -0.4 + k * 0.64), (half, -0.4 + k * 0.64), (half, 0.22 + k * 0.64), (-half, 0.22 + k * 0.64))], OAK[k % 3], (0, 1, 0)))
    # the counter, what stands on it, the awning
    parts.append(soft((3.25, 0.46, 0.13), (0.05, -deep - 0.12, 0.91), OAK[2], 0.045))
    parts += cone_cream((-0.95, -deep - 0.18, 0.97), 0.95, True) + cone_cream((-0.60, -deep - 0.14, 0.97), 0.78, True)
    parts += [box((0.50, 0.32, 0.18), (0.75, -deep - 0.10, 1.06), STONE), box((0.42, 0.20, 0.20), (0.75, -deep - 0.05, 1.20), STONE2, tilt=-0.5)]
    wide, count = 3.5, 9
    for k in range(count):
        x0, x1 = -wide / 2 + wide * k / count, -wide / 2 + wide * (k + 1) / count
        m = (x0 + x1) / 2
        what = CREAM if k % 2 else RED
        top = [(x0, -deep - 0.02, 2.10), (x1, -deep - 0.02, 2.10), (x1, -deep - 0.60, 1.86), (x0, -deep - 0.60, 1.86)]
        low = [(x0, -deep - 0.60, 1.86), (x1, -deep - 0.60, 1.86), (x1, -deep - 0.62, 1.74), (x1 - 0.09, -deep - 0.62, 1.66), (x0 + 0.09, -deep - 0.62, 1.66), (x0, -deep - 0.62, 1.74)]
        parts += [plate(top, what, (0, -0.5, 1)), plate(low, what), shade(plate(top, what, (0, 0.5, -1)), 0.2)]
    # snow on the roof, chimney, the big ice cream
    parts.append(put(snow_roof(1.74, 2.12, high - 0.06, peak + 0.02, 0.36, 0.14, parts=3), (0, 0, 0), math.pi / 2))
    parts += [soft((0.50, 0.50, 0.95), (-1.15, 0.62, 2.90), BRICK, 0.05), soft((0.66, 0.66, 0.22), (-1.15, 0.62, 3.40), STONE, 0.05), plate([(-1.15 + a, 0.62 + b, 3.512) for a, b in ((-0.17, -0.17), (0.17, -0.17), (0.17, 0.17), (-0.17, 0.17))], BLACK, (0, 0, 1)),
              lump((0.38, 0.30, 0.14), (-1.15, 0.36, 2.94))]
    parts += cone_cream((0.30, -0.12, 2.62), 1.05)
    for at, r, long_ in (((-1.7, -1.45, 0), 0.42, 1.2), ((1.75, -1.35, 0), 0.40, 1.2), ((1.85, 0.9, 0), 0.38, 1.0), ((-1.6, 1.3, 0), 0.42, 1.2)):
        parts.append(patch(at, r, 0.20, 7, long_))
    return done("ice_stand", parts, foot=0.15)


def ticket():
    parts = [turned([(1.60, -0.40), (1.60, 0.10), (1.54, 0.16), (1.30, 0.16)], GREY, 18), soft((0.95, 0.40, 0.42), (0.75, -1.60, -0.13), STONE, 0.05)]
    parts += striped([(1.34, 0.12), (1.34, 0.82)], [RED, YELLOW] * 9)
    parts.append(turned([(1.34, 0.80), (1.41, 0.83), (1.41, 0.92), (1.33, 0.95)], BEAM, 18))
    parts.append(turned([(1.33, 0.93), (1.33, 2.10)], CREAM, 18))
    # left: the window with its counter; right: the door, its lower half shut
    parts += on_wall([plate(round_top(0.72, 1.0, 0.0, 0.0), INSIDE), arch(0.78, 1.03, -0.02, -0.02, 0.085, BEAM, 6), soft((1.10, 0.36, 0.10), (0, -0.10, -0.03), OAK[2], 0.04), lump((0.22, 0.13, 0.06), (-0.30, -0.14, 0.04))], -32, 1.34, 0.92)
    door = [plate(round_top(0.76, 1.70, 0.0, 0.0), INSIDE), arch(0.84, 1.74, -0.02, -0.02, 0.085, BEAM, 6)]
    door += [box((0.25, 0.10, 0.84), (-0.255 + 0.255 * k, -0.03, 0.44), OAK[k]) for k in range(3)] + [box((0.80, 0.16, 0.09), (0, -0.05, 0.88), OAK[2]), bulb((-0.24, -0.09, 0.66), (0, -1, 0), 0.055, YELLOW)]
    parts += on_wall(door, 34, 1.36, 0.16)
    # the bell between them
    bell = turned([(0.17, 0.0), (0.15, 0.05), (0.10, 0.14), (0.09, 0.24), (0.0, 0.30)], YELLOW, 7)
    parts += on_wall([put(bell, (0, -0.16, 1.18)), blob("clapper", (0.045, 0.045, 0.045), (0, -0.16, 1.16), M(GOLD2), around=5, rings=3), log((0, 0, 1.56), (0, -0.18, 1.52), 0.03, GOLD2, 4)], 0, 1.33)
    # scallops
    tones = (RED, YELLOW, TEAL)
    n = 18
    for k in range(n):
        a0, a1 = TAU * k / n, TAU * (k + 1) / n
        p = [around(a0 + (a1 - a0) * t, 1.56, z) for t, z in ((0, 2.20), (0, 1.98), (0.2, 1.88), (0.8, 1.88), (1, 1.98), (1, 2.20))]
        parts.append(plate(p, tones[k % 3], around((a0 + a1) / 2, 1)))
    parts.append(shade(look_to(turned([(1.62, 2.12), (1.30, 2.10)], CREAM, 18), (0, 0, -1)), 0.25))
    parts += striped([(1.66, 2.16), (1.05, 2.62), (0.45, 3.02)], [RED, YELLOW] * 8)
    parts.append(turned([(1.56, 2.14), (1.74, 2.20), (1.72, 2.32), (1.32, 2.45)], SNOW, 21, 0.07, 7))
    parts.append(turned([(0.72, 2.84), (0.68, 2.98), (0.34, 3.22), (0.0, 3.34)], SNOW, 12, 0.22, 4))
    parts.append(blob("ball", (0.15, 0.15, 0.15), (0, 0, 3.44), M(GOLD), around=7, rings=5))
    for a, long_ in ((-2.2, 1.6), (0.1, 1.5), (1.8, 1.8)):
        parts.append(patch(around(a, 1.55, 0.08), 0.26, 0.16, 7, long_, a + math.pi / 2))
    return done("ticket", parts, foot=0.10)


def park_gate():
    parts = []
    for s in (-1, 1):
        post = [soft((1.02, 1.02, 0.95), (0, 0, 0.07), TEAL, 0.12), box((1.10, 1.10, 0.14), (0, 0, 0.55), TEAL2), turned([(0.44, 0.60), (0.50, 0.68), (0.42, 0.78)], GOLD, 8)]
        post += striped([(0.37, 0.74), (0.46, 1.20), (0.46, 1.62), (0.35, 2.06)], [PINK, YELLOW] * 4)
        post.append(spin([(GOLD, [(0.36, 2.02), (0.47, 2.13), (0.42, 2.24)]), (TEAL, [(0.42, 2.24), (0.53, 2.38), (0.48, 2.52)]), (SNOW, [(0.49, 2.50), (0.38, 2.64)]),
                          (RED, [(0.38, 2.60), (0.38, 3.60), (0.38, 3.66)]), (GOLD, [(0.40, 3.66), (0.51, 3.78), (0.42, 3.90)]), (TEAL, [(0.44, 3.90), (0.44, 4.18)]),
                          (SNOW, [(0.50, 4.10), (0.49, 4.24), (0.32, 4.44), (0.0, 4.52)])], 8))
        tall = 5.6
        post += [log((0, 0, 4.4), (0, 0, tall), 0.055, OAK[1], 5), blob("ball", (0.13, 0.13, 0.13), (0, 0, tall + 0.08), M(GOLD), around=6, rings=3)]
        # a bit of wall outside, and snow
        post += [box((0.60, 0.66, 1.35), (0.60 * s, 0.0, 0.36), OAK[1]), box((0.70, 0.76, 0.12), (0.60 * s, 0, 1.06), OAK[2]), lump((0.42, 0.44, 0.18), (0.60 * s, 0, 1.12)),
                 patch((0.25 * s, -0.15, 0.0), 0.88, 0.20, 7)]
        parts += [put(p, (3.0 * s, 0, 0)) for p in post]
    parts.append(pennant((3.06, 0, 5.55), 0.80, 0.42, RED))
    # the arch with its coloured lamps
    n = 9

    def mid(u):
        x = -2.68 + 5.36 * u
        return x, 3.42 + 0.72 * (1 - (x / 2.68) ** 2)

    def bow(u, v):
        x, z = mid(v)
        up, y = ((0, -0.16), (0.66, -0.16), (0.66, 0.16), (0, 0.16))[round(u * 4) % 4]
        return (x, y, z + up)
    frame = sheet("bow", bow, 4, n, M(RED), closed=True)
    parts.append(frame)
    for s in (-1, 1):
        verts = [(mid(k / n)[0], 0.18 * s, mid(k / n)[1] + z) for k in range(n + 1) for z in (0.09, 0.57)]
        parts.append(look_to(_object("field", verts, [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(n)], M(CREAM)), (0, s, 0)))
        for k, what in enumerate((("glowgreen", "#4fe06a"), ("glowyellow", "#ffd23a"), ("glowred", "#ff5a50"), ("glowgreen", "#4fe06a"), ("glowblue", "#4cc3ff"))):
            x, z = mid(0.18 + 0.16 * k)
            parts.append(dot((x, 0.19 * s, z + 0.33), (0, s, 0), 0.195, GOLD, 7))
            parts.append(bulb((x, 0.22 * s, z + 0.33), (0, s, 0), 0.155, what, 6))
    parts.append(tube("snow", [(mid(t)[0], 0, mid(t)[1] + 0.68) for t in (0.09, 0.22, 0.4, 0.6, 0.78, 0.91)], [0.09, 0.16, 0.19, 0.17, 0.18, 0.09], M(SNOW), around=6, steps=1, wide=1.25))
    # the line of little flags between the poles
    def line(t):
        return (-3.0 + 6.0 * t, 0, 5.53 - 0.34 * 4 * t * (1 - t))
    parts.append(tube("line", [line(t) for t in np.linspace(0, 1, 5)], 0.022, M(BEAM), around=3, steps=1))
    for i in range(10):
        x, _, z = line((i + 0.5) / 10)
        k = (line((i + 0.6) / 10)[2] - line((i + 0.4) / 10)[2]) / (6.0 * 0.2 / 10)
        tri = [(x - 0.19, 0, z - 0.19 * k), (x + 0.19, 0, z + 0.19 * k), (x + 0.02, 0, z - 0.44)]
        parts.append(mark(_object("flag", tri + tri, [(0, 2, 1), (3, 4, 5)], M((RED, YELLOW, TEAL)[i % 3])), "alpha", lambda p, z=z: 0.45 if p.z < z - 0.3 else 0.0))
    return done("park_gate", parts, foot=0.10)


def star(at, r, what, axis):
    """A flat star of five on a side of a box; axis: where the side looks (x, y)."""
    x, y, z = at
    points = []
    for k in range(10):
        a, q = math.pi / 2 + TAU * k / 10, r if k % 2 == 0 else r * 0.45
        points.append((x + q * math.cos(a) * abs(axis[1]), y + q * math.cos(a) * abs(axis[0]), z + q * math.sin(a)))
    return plate(points, what, (*axis, 0))


def gift(at, size, what, ribbon, lid=0.24):
    """A box with a lid and a ribbon crosswise; at = the middle of its foot."""
    x, y, z = at
    w, d, h = size
    parts = [soft((w - 0.08, d - 0.08, h - lid + 0.06), (x, y, z + (h - lid) / 2), what, 0.04), soft((w, d, lid), (x, y, z + h - lid / 2), what, 0.05)]
    parts += [box((0.20, d + 0.03, h - 0.02), (x, y, z + h / 2 + 0.02), ribbon), box((w + 0.03, 0.20, h - 0.02), (x, y, z + h / 2 + 0.017), ribbon)]
    return parts


def bow(at, what, turn=0.0, size=1.0):
    parts = []
    for s in (-1, 1):
        parts.append(tube("loop", [(0.02 * s, 0, 0.05), (0.24 * s, -0.05, 0.27), (0.42 * s, -0.02, 0.20), (0.36 * s, 0.02, 0.05), (0.05 * s, 0, 0.03)], [0.05, 0.075, 0.08, 0.07, 0.05], M(what), around=5, steps=1, wide=1.7, up=(0, 1, 0)))
        parts.append(tube("end", [(0.03 * s, -0.05, 0.05), (0.20 * s, -0.16, 0.05), (0.32 * s, -0.26, 0.02)], [0.04, 0.05, 0.05], M(what), around=4, steps=1, wide=1.7))
    parts.append(blob("knot", (0.10, 0.09, 0.09), (0, -0.01, 0.07), M(what), around=6, rings=3))
    return [put(p, at, turn, size) for p in parts]


def prizes():
    blue, yellow = ("giftblue", "#3f8fdc"), ("giftyellow", "#ffcb4a")
    orange, dots = ("giftorange", "#f4692f"), ("dots", "#ffb13d")
    parts = gift((-0.76, -0.05, -0.02), (1.40, 1.56, 1.12), blue, GOLD) + gift((0.78, 0.0, -0.02), (1.36, 1.50, 1.12), yellow, RED) + gift((0.02, 0.02, 1.10), (1.52, 1.52, 1.0), orange, GOLD)
    for x, z in ((-1.24, 0.55), (-1.08, 0.18), (-0.30, 0.62), (-0.44, 0.22)):  # stars on the blue one
        parts.append(star((x, -0.798, z), 0.15, YELLOW, (0, -1)))
    for y, z in ((-0.52, 0.60), (-0.38, 0.20), (0.32, 0.58), (0.46, 0.22)):
        parts.append(star((-1.428, y, z), 0.15, YELLOW, (-1, 0)))
    for k in range(3):  # slanting stripes on the yellow one
        for x0 in (0.18, 0.92):
            z = 0.06 + k * 0.27
            parts.append(plate([(x0, -0.718, z), (x0 + 0.44, -0.718, z + 0.18), (x0 + 0.44, -0.718, z + 0.29), (x0, -0.718, z + 0.11)], ORANGE))
        for y0 in (-0.66, 0.16):
            parts.append(plate([(1.428, y0, z), (1.428, y0 + 0.50, z + 0.18), (1.428, y0 + 0.50, z + 0.29), (1.428, y0, z + 0.11)], ORANGE, (1, 0, 0)))
    for u, z in ((-0.52, 1.62), (-0.30, 1.32), (0.32, 1.66), (0.54, 1.34), (-0.56, 1.96), (0.50, 1.97)):  # dots on the orange one
        out = 0.765 if z > 1.86 else 0.725
        for turn in (0, 90, 180, 270):
            dot = plate([(u + 0.085 * math.cos(TAU * k / 6), 0, z + 0.085 * math.sin(TAU * k / 6)) for k in range(6)], dots)
            parts += [put(p, (0.02, 0.02, 0)) for p in on_wall([dot], turn, out)]
    parts += bow((-1.10, -0.42, 1.09), GOLD, 0.15, 0.95) + bow((1.12, -0.42, 1.09), RED, -0.15, 0.95)
    parts += [lump((0.24, 0.20, 0.07), (-0.92, -0.72, 1.10)), lump((0.18, 0.28, 0.07), (-1.32, 0.35, 1.10)), lump((0.24, 0.17, 0.07), (0.72, -0.70, 1.09)), lump((0.17, 0.30, 0.07), (1.32, 0.3, 1.09)),
              lump((0.27, 0.20, 0.08), (0.58, -0.56, 2.10)), lump((0.20, 0.30, 0.08), (-0.60, -0.35, 2.10)), lump((0.28, 0.22, 0.08), (0.50, 0.55, 2.10))]
    # the plush seal
    toy = seal(("plush", "#d3d9e2"), ("plush2", "#f4f6f9"), 8, 1.32, True)
    scarf = ("scarf", "#3f95dd")
    toy.append(tube("scarf", [(0.25 * math.cos(a), 0.31 + 0.24 * math.sin(a), 0.685 + 0.03 * math.sin(a)) for a in np.linspace(0, TAU, 9, endpoint=False)], 0.082, M(scarf), around=5, steps=1, closed=True))
    toy.append(tube("end", [(0.10, 0.54, 0.68), (0.13, 0.62, 0.52), (0.14, 0.62, 0.34)], [0.05, 0.06, 0.07], M(scarf), around=5, steps=1, wide=1.6, up=(0, 1, 0)))
    parts += [put(p, (0.02, 0.02, 2.09), math.pi - 0.12, 1.0) for p in toy]
    for at, r, long_ in (((-1.2, -0.75, 0), 0.32, 1.3), ((1.2, -0.7, 0), 0.32, 1.4)):
        parts.append(patch(at, r, 0.14, 7, long_))
    return done("prizes", parts, foot=0.12)


if __name__ == "__main__":
    build({"wheel_base": wheel_base, "wheel": wheel, "gondola": gondola, "carousel": carousel, "carousel_ring": carousel_ring, "slide_tower": slide_tower, "bouncy": bouncy,
           "ice_stand": ice_stand, "park_gate": park_gate, "ticket": ticket, "prizes": prizes})
