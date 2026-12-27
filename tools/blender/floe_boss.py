"""The snowman king, the boss of "the last one on the floe", and his things (docs/references/floe_boss*.jpg). The king comes in parts, each with its
origin where it turns; scripts/world/floe/floe_king.gd puts them together (PLACES there). Metres for the biggest king, front = -Y.
Usage: tools/blender/build.sh "floe_boss.py [name ...]" """
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from floe_kit import build  # noqa: E402
from floe_toys import BLACK, BLUE, GOLD, ORANGE, RED, TAU, WHITE, YELLOW, ahead, ball, brick, fin, finish, ring, skin, spin  # noqa: E402
from shapes import _object, blob, sheet, tube  # noqa: E402
from slide_kit import M, SNOW, put  # noqa: E402

KING = ("kingsnow", "#f2f8fd")
WOOD, WOOD2 = ("twig", "#7a4c30"), ("twig2", "#8f5e3c")
MITTEN, CUFF = ("mitten", "#e0343c"), ("cuff", "#c9272f")
CROWN, CROWN2 = ("crown", "#f5b92e"), ("crownlight", "#ffd86a")
CARROT, CARROT2 = ("carrot", "#f5812a"), ("carrotdark", "#d9651b")
FUR, SPOT = ("fur", "#f3efe6"), ("furspot", "#b9ad9c")
CLOAK, CLOAK2 = ("cloak", "#d8313a"), ("cloakdark", "#b3222c")
ICE, ICE2, RIM = ("plate", "#9fdcf5"), ("plate2", "#c5eefb"), ("platerim", "#5fb0dc")
R = 3.3  # the belly


def belly(z):
    """How far the belly reaches at this height (its middle is at 3.5)."""
    return R * math.sqrt(max(0.0, 1.0 - ((z - 3.5) / 3.38) ** 2))


def lumpy(part, much=0.02, k=1.0):
    for v in part.data.vertices:
        p = v.co * k
        v.co *= 1.0 + much * (math.sin(p.x * 2.1 + 1.0) * math.sin(p.y * 1.9 + 0.5) + 0.6 * math.sin(p.z * 2.7 + p.x * 1.3))
    return part


# --- the king ---

def king_body():
    parts = [put(lumpy(blob("belly", (R, R * 0.97, 3.38), (0, 0, 0), M(KING), around=36, rings=22)), (0, 0, 3.5))]
    for a, z in ((0.9, 2.2), (-1.0, 4.6), (2.3, 3.0), (-2.2, 2.0), (0.7, 5.0), (3.0, 4.9)):  # dents and lumps of snow
        parts.append(blob("lump", (0.42, 0.42, 0.34), (belly(z) * 0.93 * math.sin(a), -belly(z) * 0.90 * math.cos(a), z), M(KING), around=12, rings=7))
    for s in (-1, 1):
        parts.append(blob("foot", (1.12, 1.35, 0.62), (1.75 * s, -0.55, 0.50), M(KING), around=18, rings=10))
    return finish("king_body", parts)


def king_head():
    parts = [lumpy(blob("head", (2.22, 2.18, 2.12), (0, 0, 0), M(KING), around=32, rings=20), 0.012)]
    for s in (-1, 1):  # sockets, so that the eyes sit well
        parts.append(blob("cheek", (0.62, 0.34, 0.46), (1.18 * s, -1.72, -0.62), M(KING), around=14, rings=8))
    return finish("king_head", parts)


def king_eye():
    """Only the white; (0, 0, 0) is its middle, it looks to the front."""
    return finish("king_eye", [blob("rim", (0.47, 0.18, 0.51), (0, 0.05, 0), M(("eyerim", "#8fb4d0")), around=20, rings=10), blob("white", (0.43, 0.22, 0.47), (0, 0, 0), M(WHITE), around=20, rings=10)])


def king_pupil():
    return finish("king_pupil", [blob("dark", (0.20, 0.10, 0.24), (0, 0, 0), M(BLACK), around=14, rings=8), blob("shine", (0.065, 0.04, 0.075), (-0.07, -0.085, 0.09), M(("glowshine", "#ffffff")), around=8, rings=5)])


def brow(s):
    pts = [(-0.62, 0.0, 0.0), (-0.25, -0.05, 0.07), (0.20, -0.05, 0.06), (0.62, 0.0, -0.04)]
    parts = [tube("brow", [(x * s, y, z) for x, y, z in pts], [0.10, 0.17, 0.19, 0.12], M(BLACK), around=9, steps=3, up=(0, 1, 0))]
    for x, z in ((-0.60, 0.10), (-0.66, -0.05), (-0.42, 0.18)):
        parts.append(tube("hair", [((x + 0.18) * s, 0, z * 0.4), ((x - 0.12) * s, 0, z)], [0.08, 0.015], M(BLACK), around=6, steps=1, up=(0, 1, 0)))
    return finish("king_brow_%s" % ("l" if s < 0 else "r"), parts)


def king_nose():
    line = [(0.50, 0.10), (0.50, -0.05), (0.46, -0.45), (0.42, -0.50), (0.42, -0.62), (0.35, -1.05), (0.30, -1.10), (0.30, -1.22), (0.17, -1.80), (0.0, -2.12)]
    parts = [put(spin([(CARROT, [(0.0, -0.25), (0.42, -0.2)] + [(r, -z) for r, z in line])], 16), (0, 0, 0), 0, 1, math.pi / 2)]
    for z, r in ((0.47, 0.455), (1.08, 0.335)):
        parts.append(put(ring(r, 0.022, CARROT2, 14, 4), (0, -z, 0), 0, 1, math.pi / 2))
    return finish("king_nose", parts)


def mouth(kind):
    dark, tongue = ("mouthline", "#33495e"), ("tongue", "#ef6a72")
    if kind == "grump":
        parts = [tube("line", [(0.95 * math.sin(t), -0.10 * math.cos(t) + 0.12, 0.40 * math.cos(t) - 0.40) for t in (-1.15, -0.75, -0.35, 0, 0.35, 0.75, 1.15)], [0.05, 0.085, 0.085, 0.085, 0.085, 0.085, 0.05], M(dark), around=7, steps=2, up=(0, 1, 0))]
        parts.append(tube("chin", [(-0.28, 0.0, -0.42), (0, -0.03, -0.36), (0.28, 0.0, -0.42)], [0.02, 0.045, 0.02], M(("dent", "#b9d2e6")), around=5, steps=2, up=(0, 1, 0)))
    elif kind == "oh":
        parts = [blob("lip", (0.36, 0.12, 0.46), (0, 0.03, 0), M(("dent", "#b9d2e6")), around=16, rings=8), blob("hole", (0.29, 0.13, 0.39), (0, -0.01, 0), M(dark), around=16, rings=8), blob("tongue", (0.19, 0.08, 0.13), (0, -0.085, -0.20), M(tongue), around=12, rings=6)]
    else:
        parts = [blob("hole", (0.80, 0.14, 0.44), (0, 0, 0), M(dark), around=20, rings=9), blob("tongue", (0.44, 0.10, 0.20), (0, -0.07, -0.18), M(tongue), around=14, rings=7), brick((0.80, 0.10, 0.15), (0, -0.08, 0.27), WHITE, 0.03)]
    return finish("king_mouth_%s" % kind, parts)


def crown_parts():
    """Stands on (0, 0, 0)."""
    n, r = 5, 1.18
    parts = []

    def wall(out, what):
        def point(u, v):
            a = TAU * u
            k = abs(((u * n) % 1.0) * 2 - 1)  # 1 at a point, 0 between two
            high = 0.62 + 1.05 * k ** 1.5
            rr = (r + 0.22 * v * high) + out
            return rr * math.sin(a), -rr * math.cos(a), high * v
        return sheet("wall", point, n * 8, 5, M(what), closed=True)
    parts.append(wall(0.05, CROWN))
    inner = wall(-0.05, ("crownin", "#c98a1c"))
    inner.data.flip_normals()
    parts.append(inner)
    parts.append(put(ring(r + 0.03, 0.12, CROWN2, 30, 7), (0, 0, 0.08)))
    rim = []
    for i in range(n * 8):
        u = i / (n * 8)
        k = abs(((u * n) % 1.0) * 2 - 1)
        high = 0.62 + 1.05 * k ** 1.5
        rr = r + 0.22 * high
        rim.append((rr * math.sin(TAU * u), -rr * math.cos(TAU * u), high))
    parts.append(tube("rim", rim, 0.055, M(CROWN2), around=6, steps=1, closed=True))
    for i in range(n):
        a = TAU * i / n
        rr = r + 0.22 * 1.67
        parts.append(ball(0.20, (rr * math.sin(a), -rr * math.cos(a), 1.80), CROWN2, 12, 8))
        b = a + TAU / n / 2
        for turn, what, size in ((a, ("glowruby", "#ff5a6e"), 1.0), (b, CROWN2, 0.75)):
            parts.append(blob("jewel", (0.15 * size, 0.09, 0.20 * size), ((r + 0.15) * math.sin(turn), -(r + 0.15) * math.cos(turn), 0.42), M(what), rot=(0, 0, turn), around=10, rings=6))
    return parts


def arm(s):
    """Hangs from the shoulder (0, 0, 0) outwards and down; the mitten is about (2.2, 0, -2.7) away."""
    parts = [tube("arm", [(-0.5 * s, 0, 0.15), (0.45 * s, 0, -0.12), (1.15 * s, -0.05, -0.62), (1.62 * s, -0.08, -1.45), (1.85 * s, -0.08, -2.0)], [0.36, 0.34, 0.30, 0.27, 0.25], M(WOOD), around=9, steps=3, up=(0, 1, 0)),
             tube("twig", [(1.05 * s, -0.02, -0.50), (1.38 * s, 0.0, -0.18), (1.42 * s, 0.05, 0.14)], [0.18, 0.13, 0.09], M(WOOD2), around=7, steps=2, up=(0, 1, 0)),
             tube("twig", [(1.42 * s, -0.10, -1.05), (1.16 * s, -0.22, -1.36)], [0.15, 0.08], M(WOOD2), around=6, steps=1, up=(0, 1, 0))]
    for t in (-0.12, 0.12):  # bark
        parts.append(tube("bark", [(0.1 * s, -0.33, -0.02 + t), (0.9 * s, -0.33, -0.42 + t), (1.45 * s, -0.33, -1.2 + t)], 0.025, M(("bark", "#5a3622")), around=4, steps=2, up=(0, 1, 0)))
    hand = [put(spin([(CUFF, [(0.0, 0.50), (0.44, 0.50), (0.56, 0.36), (0.56, 0.12), (0.46, 0.0), (0.0, 0.0)])], 16), (0, 0, 0)),
            blob("hand", (0.68, 0.48, 0.92), (0.03 * s, 0, -0.75), M(MITTEN), around=18, rings=11),
            blob("thumb", (0.27, 0.27, 0.50), (-0.60 * s, -0.05, -0.55), M(MITTEN), rot=(0, 0.55 * s, 0), around=12, rings=8)]
    for i in range(9):
        a = TAU * i / 9
        hand.append(tube("rib", [(0.57 * math.cos(a), 0.57 * math.sin(a), 0.12), (0.57 * math.cos(a), 0.57 * math.sin(a), 0.37)], 0.035, M(MITTEN), around=4, steps=1, up=(1, 0, 0)))
    for part in hand:
        put(part, (1.94 * s, -0.08, -2.30), 0, 1, 0, 0.30 * -s)
        parts.append(part)
    return finish("king_arm_%s" % ("l" if s < 0 else "r"), parts)


def king_cape():
    def at(u, v, out=0.0):
        a = math.pi + (u * 2 - 1) * (1.12 + 0.10 * v)
        z = 6.35 - 4.0 * v + 0.10 * math.sin(u * 19) * v
        r = max(belly(max(z, 2.6)) + 0.16, 1.95) + 0.35 * v + 0.10 * math.sin(u * 23) * v ** 0.7 + out
        return r * math.sin(a), -r * math.cos(a), z
    parts = [sheet("cloak", lambda u, v: at(u, v), 40, 12, M(CLOAK))]
    lining = sheet("lining", lambda u, v: at(u, v, -0.06), 24, 8, M(CLOAK2))
    outside = sum(p.normal.dot(p.center) for p in parts[0].data.polygons)
    if outside < 0:
        parts[0].data.flip_normals()
    if sum(p.normal.dot(p.center) for p in lining.data.polygons) > 0:
        lining.data.flip_normals()
    parts.append(lining)
    edge = [at(0, v / 8) for v in range(9)] + [at(u / 16, 1) for u in range(1, 17)] + [at(1, 1 - v / 8) for v in range(1, 9)]
    parts.append(tube("fur", edge, [0.24 + 0.04 * (i % 2) for i in range(len(edge))], M(FUR), around=8, steps=1))
    collar = [at(u / 12, 0) for u in range(13)]
    collar = [(1.7, -1.45, 6.0)] + [(x, y, z + 0.08) for x, y, z in collar] + [(-1.7, -1.45, 6.0)] if collar[0][0] > 0 else [(-1.7, -1.45, 6.0)] + [(x, y, z + 0.08) for x, y, z in collar] + [(1.7, -1.45, 6.0)]
    parts.append(tube("collar", collar, [0.12] + [0.36 + 0.05 * (i % 2) for i in range(13)] + [0.12], M(FUR), around=9, steps=1))
    for i, (x, y, z) in enumerate(edge[::2]):
        k = 1.075
        parts.append(blob("spot", (0.07, 0.07, 0.10), (x * k, y * k, z), M(SPOT), around=6, rings=4))
    return finish("king_cape", parts, moves=lambda p: 0.8 * max(0.0, (4.6 - p.z) / 3.0))


def king_armor():
    parts = []

    def plate(a0, a1, z0, z1, out=0.30, what=ICE, point=0.0):
        """A plate of ice round the belly between two angles (0 = front): a darker rim behind, facets in front."""
        for grow, far, color, n in ((0.0, out, RIM, 6), (0.11, out + 0.12, what, 5)):
            def at(u, v):
                x = u * 2 - 1
                z = z0 + grow + (z1 - z0 - 2 * grow) * v - point * (1 - abs(x)) * (1 - v)
                a = a0 + grow / R + (a1 - a0 - 2 * grow / R) * u
                bump = 0.10 * math.sin(math.pi * u) * math.sin(math.pi * v) if color is not RIM else 0.0
                r = belly(z) + far + bump
                return r * math.sin(a), -r * math.cos(a), z
            part = sheet("plate", at, n, 4, M(color), flat=True)
            if sum(p.normal.x * p.center.x + p.normal.y * p.center.y for p in part.data.polygons) < 0:
                part.data.flip_normals()
            parts.append(part)
            if color is not RIM:  # a light facet over a corner
                def shine(u, v):
                    x, y, z = at(0.12 + 0.5 * u * (1 - 0.6 * v), 0.90 - 0.62 * v)
                    return x * 1.012, y * 1.012, z
                light = sheet("light", shine, 3, 3, M(ICE2), flat=True)
                if sum(p.normal.x * p.center.x + p.normal.y * p.center.y for p in light.data.polygons) < 0:
                    light.data.flip_normals()
                parts.append(light)
    for s in (-1, 1):
        plate(*sorted((0.02 * s, 1.15 * s)), 4.35, 6.0, 0.34)
        plate(*sorted((0.55 * s, 1.35 * s)), 2.75, 4.30, 0.26)
        for z, a in ((1.75, 0.0), (0.95, 0.05)):
            plate(*sorted(((0.72 - a) * s, (1.32 + a) * s)), z, z + 1.0, 0.34 + (1.75 - z) * 0.22, ICE if z > 1 else ("plate3", "#86cdee"))
        # shoulders
        for k, (dx, dz, size) in enumerate(((0.0, 0.0, 1.0), (0.42, -0.62, 0.86))):
            shell = spin([(RIM, [(1.12, -0.30), (1.16, -0.12)]), (ICE, [(1.06, -0.10), (0.96, 0.32), (0.58, 0.72), (0.0, 0.92)])], 7)
            parts.append(put(shell, ((2.95 + dx) * s, 0.0, 6.25 + dz), 0.2 * s, (size, size * 1.12, size), 0, 0.55 * s))
        parts.append(put(spin([(ICE2, [(0.34, 0.0), (0.20, 0.42), (0.0, 0.86)])], 5), (3.35 * s, 0, 6.98), 0, 1, 0, 0.42 * s))
        parts.append(tube("strap", [(1.95 * s, -2.05, 5.95), (2.3 * s, -1.0, 6.5), (2.5 * s, 0.0, 6.5)], 0.13, M(("strap", "#8a5a38")), around=6, steps=2))
    plate(-0.52, 0.52, 2.62, 4.45, 0.42, ICE, 0.0)
    belt = [((belly(2.72) + 0.36) * math.sin(a), -(belly(2.72) + 0.36) * math.cos(a), 2.72) for a in [TAU * i / 28 for i in range(28)]]
    parts.append(tube("belt", belt, 0.15, M(("strap", "#8a5a38")), around=6, steps=1, closed=True))
    return finish("king_armor", parts)


def king_fur():
    """A cuff of fur for the mitten while he wears the armour; in the place of the red one: (0, 0, 0) = the middle of that."""
    parts = []
    for i in range(12):
        a = TAU * i / 12
        parts.append(blob("fur", (0.26, 0.26, 0.30 + 0.04 * (i % 2)), (0.48 * math.cos(a), 0.48 * math.sin(a), 0.03 * (i % 3)), M(FUR), around=9, rings=6))
    return finish("king_fur", parts)


def king_slush():
    """Snow that slips down when the armour is off (for the whole king, under his feet too)."""
    parts = []
    for s in (-1, 1):
        for x, y, z, w, h in ((1.35, -1.9, 5.95, 0.75, 0.30), (1.95, -1.55, 5.55, 0.62, 0.42), (1.05, -2.35, 5.45, 0.32, 0.55), (1.75, -2.10, 5.05, 0.26, 0.50), (2.3, -0.7, 5.75, 0.70, 0.40), (2.2, 0.6, 5.8, 0.7, 0.4)):
            parts.append(blob("slush", (w, 0.42, h), (x * s, y, z), M(SNOW), rot=(0, 0, 0.5 * s), around=12, rings=7))
        for x, y, w, h in ((1.8, -1.5, 1.5, 0.28), (2.9, -0.9, 0.85, 0.20), (0.8, -2.2, 0.7, 0.16), (2.6, 0.9, 1.1, 0.22), (1.0, 1.8, 1.3, 0.2)):
            parts.append(blob("puddle", (w, w * 0.75, h), (x * s, y, 0.05), M(SNOW), around=14, rings=6))
    return finish("king_slush", parts)


def king_cap():
    """Slipping snow on the head, beside the crown; the head is (0, 0, 0)."""
    parts = [blob("cap", (0.95, 1.0, 0.40), (-1.0, -0.2, 1.75), M(SNOW), rot=(0, -0.55, 0), around=16, rings=8), blob("drip", (0.40, 0.34, 0.50), (-1.75, -0.75, 1.15), M(SNOW), around=12, rings=7),
             blob("drip", (0.30, 0.30, 0.36), (-1.15, -1.35, 1.35), M(SNOW), around=10, rings=6)]
    return finish("king_cap", parts)


# --- his island ---

ROCK, ROCK2, FROST = ("frost", "#a9d8ee"), ("frost2", "#c3e8f6"), ("frost3", "#86bfe0")
POST = ("post", "#a8713f")


def boulder(at, size, turn=0.0, cap=True):
    """A block of ice with hard edges and snow on it."""
    x, y, z = size
    parts = [put(spin([(FROST, [(1.10, -0.3), (1.02, 0.25)]), (ROCK, [(1.02, 0.25), (0.86, 0.80)]), (ROCK2, [(0.86, 0.80), (0.70, 1.0), (0.0, 1.0)])], 7), at, turn, (x, y, z))]
    for p in parts[0].data.polygons:
        p.use_smooth = False
    if cap:
        parts.append(blob("cap", (x * 0.86, y * 0.86, 0.26), (at[0], at[1], at[2] + z), M(SNOW), rot=(0, 0, turn), around=14, rings=7))
        for i in range(4):
            a = turn + i * 1.6
            parts.append(blob("cap", (x * 0.34, y * 0.34, 0.20), (at[0] + x * 0.68 * math.cos(a), at[1] + y * 0.68 * math.sin(a), at[2] + z - 0.10), M(SNOW), around=9, rings=6))
    return parts


def boss_rock():
    return finish("boss_rock", boulder((0, 0, 0), (1.25, 1.05, 1.25)) + boulder((1.15, -0.55, 0), (0.62, 0.55, 0.62), 1.0))


def boss_cube():
    """One big clear cube of ice, 1.5 m."""
    parts = [brick((1.5, 1.5, 1.5), (0, 0, 0.72), ("cube", "#d9f3fb"), 0.12), brick((1.52, 1.16, 1.16), (0, 0, 0.72), ("cubein", "#a9e0f3"), 0.10), brick((1.16, 1.52, 1.16), (0, 0, 0.72), ("cubein", "#a9e0f3"), 0.10),
             brick((1.12, 1.12, 1.52), (0, 0, 0.72), ("cubetop", "#ecfafd"), 0.10)]
    for i in range(8):
        a = TAU * i / 8
        parts.append(blob("snow", (0.42, 0.42, 0.13), (0.82 * math.cos(a), 0.82 * math.sin(a), 0.03), M(SNOW), around=9, rings=5))
    return finish("boss_cube", parts)


def boss_wall():
    """A low bent wall of ice with snow on it: 4.2 m along X, 1.0 thick, 1.3 high; bent round a place in front of it (-Y)."""
    parts = []

    def at(u, d, z):
        a = (u - 0.5) * 0.34
        r = 13.2 + d
        return r * math.sin(a), r * math.cos(a) - 13.05, z
    for d0, d1, z0, z1, what in ((-0.46, -0.40, -0.3, 1.05, ROCK), (0.46, 0.40, -0.3, 1.05, ROCK)):
        side = sheet("side", lambda u, v: at(u, d0 + (d1 - d0) * v, z0 + (z1 - z0) * v), 7, 2, M(what), flat=True)
        parts.append(side)
        if (sum(p.normal.y for p in side.data.polygons) < 0) != (d0 < 0):
            side.data.flip_normals()
    for u, s in ((0.0, -1), (1.0, 1)):
        end = sheet("end", lambda a, v: at(u, -0.46 + 0.92 * a, -0.3 + 1.35 * v), 1, 1, M(ROCK2), flat=True)
        if sum(p.normal.x for p in end.data.polygons) * s < 0:
            end.data.flip_normals()
        parts.append(end)
    parts.append(tube("snow", [at(u, 0, 1.06 + 0.05 * math.sin(u * 17)) for u in (-0.01, 0.12, 0.3, 0.5, 0.7, 0.88, 1.01)], [0.30, 0.42, 0.46, 0.43, 0.47, 0.42, 0.30], M(SNOW), around=9, steps=2, wide=1.25))
    for i in range(6):
        x, y, z = at((i + 0.5) / 6, -0.5, 0.0)
        parts.append(blob("foot", (0.44, 0.26, 0.16), (x, y, z), M(SNOW), around=9, rings=5))
    return finish("boss_wall", parts)


def jelly_stand():
    """A pink cushion on a golden stand with four feet, 1.7 m round, top at 1.1."""
    pink = [("jelly", "#ff86b8"), ("jelly2", "#ff6aa6")]
    parts = [spin([(GOLD, [(0.0, 0.26), (1.66, 0.26), (1.76, 0.32), (1.76, 0.42), (1.66, 0.48)]), (pink[1], [(1.60, 0.46), (1.66, 0.62)]), (pink[0], [(1.66, 0.62), (1.60, 0.80), (1.36, 0.98), (0.95, 1.08), (0.0, 1.12)])], 28)]
    parts.append(put(ring(0.98, 0.07, ("jellylight", "#ffb0d0"), 24, 5), (0, 0, 1.05)))
    for i in range(4):
        a = TAU * i / 4 + 0.78
        parts.append(tube("foot", [(1.45 * math.cos(a), 1.45 * math.sin(a), 0.34), (1.52 * math.cos(a), 1.52 * math.sin(a), 0.06)], 0.13, M(POST), around=8, steps=1, up=(1, 0, 0)))
        parts.append(blob("pad", (0.22, 0.22, 0.11), (1.54 * math.cos(a), 1.54 * math.sin(a), 0.07), M(("pad", "#54517e")), around=10, rings=6))
    parts.append(blob("shine", (0.34, 0.16, 0.05), (-0.62, -0.72, 0.985), M(("glowjelly", "#ffe3ef")), rot=(0.45, -0.3, -0.7), around=10, rings=5))
    return finish("jelly_stand", parts)


PERCH = 4.4


def perch(openings, name):
    """A round lookout of ice, 4.4 m, the top 2.0 high, with a railing that is open where the ramps come up (angles from +X, half width)."""
    parts = [spin([(FROST, [(PERCH + 0.05, -1.2), (PERCH + 0.05, 0.5)]), (ROCK, [(PERCH - 0.02, 0.5), (PERCH - 0.02, 1.45)]), (SNOW, [(PERCH + 0.14, 1.45), (PERCH + 0.22, 1.72), (PERCH + 0.05, 1.98), (PERCH - 0.35, 2.0)]), (("deck", "#bfe9f8"), [(PERCH - 0.55, 2.0), (0.0, 2.0)])], 36)]
    for i in range(16):
        a = TAU * i / 16 + 0.1
        r = PERCH + 0.12
        parts.append(tube("icicle", [(r * math.cos(a), r * math.sin(a), 1.6), (r * math.cos(a), r * math.sin(a), 1.12 - 0.35 * abs(math.sin(i * 2.3)))], [0.13, 0.015], M(("icicle", "#e4f7fd")), around=6, steps=1, up=(1, 0, 0)))
    for k in (-1.1, 0.3, 1.2):  # shine on the ice
        parts.append(put(brick((3.4, 0.24, 0.012), (0, 0, 2.005), ("deckshine", "#dcf5fc"), 0.0), (k, k * 0.8, 0), 0.7))

    def free(a):
        return all(abs((a - o + math.pi) % TAU - math.pi) > half for o, half in openings)
    count = 26
    r = 4.15
    lit = [free(TAU * i / count) for i in range(count)]
    for i in range(count):
        a = TAU * i / count
        if lit[i]:
            parts.append(tube("post", [(r * math.cos(a), r * math.sin(a), 1.95), (r * math.cos(a), r * math.sin(a), 2.72)], 0.10, M(POST), around=6, steps=1, up=(1, 0, 0)))
        if lit[i] and lit[(i + 1) % count]:
            ends = [TAU * (i + k) / count for k in (-0.12, 0.5, 1.12)]
            parts.append(tube("rail", [(r * math.cos(b), r * math.sin(b), 2.78) for b in ends], 0.15, M(SNOW), around=7, steps=1))
            parts.append(tube("rail", [(r * math.cos(b), r * math.sin(b), 2.40) for b in ends], 0.055, M(POST), around=5, steps=1))
    for o, half in openings:  # two short pillars beside every way up
        for s in (-1, 1):
            a = o + s * (half + 0.02)
            parts.append(put(spin([(ROCK, [(0.27, 0.0), (0.25, 0.85)]), (SNOW, [(0.36, 0.85), (0.32, 1.02), (0.0, 1.12)])], 10), (r * math.cos(a), r * math.sin(a), 1.95)))
    return finish(name, parts)


def perch_ramp():
    """Rises along +X from 0 to 2.0; 5.6 m long, 3.2 wide, low banks of snow on both sides."""
    parts = []
    h, w = 2.8, 1.6
    top = [(-h - 0.5, 0.0), (-h, 0.03), (h, 2.0)]
    verts = [(x, s * w, z) for x, z in top for s in (-1, 1)] + [(x, s * w, -0.6) for x, z in top for s in (-1, 1)]
    parts.append(_object("way", verts, [[0, 2, 3, 1], [2, 4, 5, 3]], M(("way", "#e9f5fc"))))
    parts.append(_object("side", verts, [[0, 6, 8, 2], [2, 8, 10, 4], [1, 3, 9, 7], [3, 5, 11, 9]], M(ROCK)))
    for s in (-1, 1):
        parts.append(tube("bank", [(-h - 0.4, s * (w + 0.1), 0.08), (-h * 0.4, s * w, 0.98), (h * 0.4, s * w, 1.62), (h, s * w, 2.18)], [0.22, 0.27, 0.27, 0.25], M(SNOW), around=8, steps=3))
    for x in (-1.6, -0.5, 0.6, 1.7):
        parts.append(brick((0.10, 2.3, 0.05), (x, 0, 1.0 + x * 2.0 / 5.6 + 0.005), ("track", "#c4e2f3"), 0.0))
    return finish("perch_ramp", parts)


def star(at, size, what=CROWN2):
    x, y, z = at
    pts = []
    for i in range(8):
        r = size if i % 2 == 0 else size * 0.30
        pts.append((x + r * math.sin(TAU * i / 8), y, z + r * math.cos(TAU * i / 8)))
    pts += [(x, y - size * 0.22, z), (x, y + size * 0.22, z)]
    obj = _object("star", pts, [[i, (i + 1) % 8, 8] for i in range(8)] + [[(i + 1) % 8, i, 9] for i in range(8)], M(what))
    if sum(p.normal.y for p in list(obj.data.polygons)[:8]) > 0:
        obj.data.flip_normals()
    for p in obj.data.polygons:
        p.use_smooth = False
    return obj


def throne():
    """The throne of ice and gold on round steps; front = -Y. About 8 wide, 9.5 high."""
    from shapes import crystal
    parts = [spin([(ROCK, [(4.0, -0.4), (4.0, 0.40)]), (ROCK2, [(4.0, 0.40), (3.4, 0.42)]), (ROCK, [(3.4, 0.42), (3.4, 0.85)]), (ROCK2, [(3.4, 0.85), (2.8, 0.87)]), (ROCK, [(2.8, 0.87), (2.8, 1.3)]), (ROCK2, [(2.8, 1.3), (0.0, 1.3)])], 26)]
    clear, light = ("throneice", "#a8def2"), ("throneice2", "#d2f1fa")
    parts += [brick((2.9, 2.4, 1.2), (0, 0.1, 1.9), clear, 0.10), brick((2.6, 2.3, 0.25), (0, -0.05, 2.6), light, 0.08), brick((2.8, 0.7, 4.0), (0, 1.25, 4.4), clear, 0.12), brick((2.2, 0.2, 3.3), (0, 0.86, 4.6), light, 0.08)]
    for s in (-1, 1):
        parts.append(brick((0.72, 2.5, 0.55), (1.72 * s, -0.05, 3.35), light, 0.10))
        parts.append(brick((0.62, 0.5, 1.9), (1.72 * s, -1.05, 2.3), GOLD, 0.08))
        parts.append(put(ring(0.30, 0.17, GOLD, 16, 7), (1.72 * s, -1.38, 3.42), 0, 1, math.pi / 2))
        parts.append(ball(0.16, (1.72 * s, -1.42, 3.42), CROWN2, 10, 6))
        parts.append(tube("frame", [(1.60 * s, 1.1, 2.6), (1.62 * s, 1.1, 4.8), (1.58 * s, 1.1, 6.1), (1.05 * s, 1.1, 6.85), (0, 1.1, 7.15)], 0.30, M(GOLD), around=9, steps=3, up=(0, 1, 0)))
        parts.append(put(ring(0.34, 0.18, GOLD, 16, 7), (1.72 * s, 0.95, 6.25), 0, 1, math.pi / 2))
        parts.append(star((1.75 * s, 1.1, 7.45), 0.58))
        parts.append(tube("stick", [(1.72 * s, 1.1, 6.5), (1.75 * s, 1.1, 7.1)], 0.07, M(GOLD), around=6, steps=1, up=(0, 1, 0)))
        parts.append(brick((0.7, 1.7, 0.55), (1.9 * s, -3.4, 0.35), light, 0.08))
        parts.append(brick((0.64, 1.0, 0.5), (1.7 * s, -2.8, 0.85), light, 0.08))
        for at, to, long_, wide in (((2.9 * s, 0.9, 0.5), (0.28 * s, 0.1, 1.0), 5.6, 0.62), ((3.5 * s, 0.1, 0.2), (0.45 * s, -0.1, 1.0), 2.9, 0.42), ((3.1 * s, 1.9, 0.2), (0.15 * s, 0.3, 1.0), 4.0, 0.5)):
            parts.append(crystal("crystal", at, to, long_, wide, M(("glowthrone", "#8fd9f2"))))
    parts.append(star((0, 0.66, 5.2), 0.62))
    for part in crown_parts():
        parts.append(put(part, tuple(0.92 * c + o for c, o in zip(part.location, (0, 1.1, 7.2))), 0, 0.92))
    return finish("throne", parts)


def icefall():
    """A frozen waterfall out of a rock with snow, and its pond: front = -Y, 7 wide, 5.6 high."""
    parts = []
    for at, size, turn in (((-2.0, 0.4, 0), (1.35, 1.3, 4.6), 0.3), ((2.0, 0.4, 0), (1.35, 1.3, 4.4), 1.1), ((0, 1.1, 0), (2.0, 1.2, 4.9), 0.0), ((-3.3, -0.2, 0), (0.95, 0.9, 2.3), 0.8), ((3.3, -0.1, 0), (0.95, 0.9, 1.9), 0.2), ((-2.7, -1.3, 0), (0.62, 0.6, 1.0), 0.0), ((2.6, -1.3, 0), (0.6, 0.6, 0.9), 1.0)):
        parts += boulder(at, size, turn)
    for x, y, z, w in ((-1.5, -0.3, 4.75, 1.0), (0, 0.0, 5.15, 1.3), (1.5, -0.3, 4.65, 1.0)):
        parts.append(blob("snow", (w, 0.85, 0.42), (x, y, z), M(SNOW), around=14, rings=7))

    def fall(u, v):
        x = (u - 0.5) * (1.9 + 0.5 * v)
        k = math.sin(math.pi * u)
        return x, -0.55 - 0.42 * k - 0.65 * v ** 2 + 0.08 * math.sin(u * 31), 4.6 - 4.55 * v
    for part in (sheet("fall", fall, 12, 9, M(("fall", "#7fe0ee"))),):
        if sum(p.normal.y for p in part.data.polygons) > 0:
            part.data.flip_normals()
        parts.append(part)
    for i in range(5):
        u = 0.12 + 0.19 * i
        parts.append(tube("stream", [(lambda p: (p[0], p[1] - 0.06, p[2]))(fall(u, v)) for v in (0.0, 0.3, 0.6, 0.95)], [0.09, 0.07, 0.08, 0.10], M(("stream", "#d5f8fc")), around=6, steps=2))
    pond = spin([(("pondrim", "#e6f8fd"), [(1.06, 0.0), (1.02, 0.06)]), (("pond", "#63cfe4"), [(0.96, 0.05), (0.0, 0.05)])], 22)
    parts.append(put(pond, (0, -2.2, 0), 0, (2.5, 1.6, 1.0)))
    for i in range(9):
        a = math.pi * i / 8
        parts.append(blob("foam", (0.36, 0.30, 0.26), (1.35 * math.cos(a), -1.35 - 0.42 * math.sin(a), 0.12), M(("foam", "#f2fdff")), around=9, rings=6))
    for i in range(7):
        x = -2.6 + 0.87 * i
        if abs(x) > 1.1:
            parts.append(tube("icicle", [(x, -0.95, 4.35), (x, -0.98, 3.5 - 0.4 * (i % 2))], [0.17, 0.02], M(("icicle", "#dff5fc")), around=6, steps=1, up=(1, 0, 0)))
    return finish("icefall", parts)


def boss_lake():
    """The round lake of ice with a big snowflake, 9.6 m; lies on the ground."""
    ice, ice2, white = ("lake", "#8ed6f1"), ("lake2", "#a4e0f5"), ("flake", "#dff6fd")

    def wavy(u, v, r0, r1):
        a = TAU * u
        r = (r0 + (r1 - r0) * v) * (1.0 + (0.018 * math.sin(a * 5) + 0.012 * math.sin(a * 9 + 1)) * (r0 + (r1 - r0) * v) / 9.6)
        return r * math.cos(a), r * math.sin(a), 0.05 if v < 1 or r1 < 9.5 else 0.02
    parts = [spin([(ice2, [(6.2, 0.05), (0.0, 0.05)])], 40)]
    for r0, r1, what in ((6.2, 9.0, ice), (9.0, 9.7, ("shore", "#cdeefa"))):
        part = sheet("lake", lambda u, v: wavy(u, v, r0, r1), 56, 1, M(what), closed=True)
        if sum(p.normal.z for p in part.data.polygons) < 0:
            part.data.flip_normals()
        parts.append(part)

    def bar(a, r0, r1, half, z=0.075, side=0.0):
        c, s = math.cos(a), math.sin(a)
        pts = [(r0, -half), (r1, -half), (r1 + half, 0), (r1, half), (r0, half)]
        return _object("bar", [(c * x - s * (y + side), s * x + c * (y + side), z) for x, y in pts], [[0, 1, 2, 3, 4]], M(white))
    for i in range(6):
        a = TAU * i / 6 + TAU / 4
        parts.append(bar(a, 0.6, 6.0, 0.34))
        for r, long_ in ((2.4, 1.3), (3.8, 1.7), (4.9, 1.0)):
            for t in (-1, 1):
                part = bar(0.0, 0.0, long_, 0.24, 0.074)
                parts.append(put(part, (r * math.cos(a), r * math.sin(a), 0), a + t * math.pi / 3))
        b = a + TAU / 12
        for r in (1.55,):
            parts.append(put(bar(0, -0.75, 0.55, 0.20, 0.073), (r * math.cos(b), r * math.sin(b), 0), b + math.pi / 2))
    for x, y, long_ in ((-6.4, 3.6, 3.0), (-7.2, 2.6, 2.0), (5.8, -4.4, 3.2), (7.0, -3.4, 1.8), (6.4, 4.4, 1.6)):  # shine
        parts.append(put(brick((long_, 0.22, 0.01), (0, 0, 0.066), ("lakeshine", "#d6f3fc"), 0.0), (x, y, 0), 0.6))
    return finish("boss_lake", parts)


def gem(name, color, light):
    """A round cut stone in a golden ring, looks to the front."""
    n = 10
    stone = spin([((name, color), [(0.50, 0.02), (0.46, 0.16), (0.30, 0.30)]), ((name + "l", light), [(0.30, 0.30), (0.0, 0.32)])], n)
    for p in stone.data.polygons:
        p.use_smooth = False
    parts = [ahead(stone, (0, 0, 0)), put(ring(0.52, 0.10, CROWN, 20, 6), (0, -0.02, 0), 0, 1, math.pi / 2), ball(0.06, (-0.14, -0.33, 0.14), ("glowshine", "#ffffff"), 7, 5)]
    return finish("king_gem_%s" % name[4:], parts)


def king_tiny():
    """In the end: small, happy, wants to be hugged. 1.7 m without the crown."""
    parts = [blob("belly", (0.62, 0.60, 0.60), (0, 0, 0.66), M(KING), around=24, rings=15), blob("head", (0.55, 0.53, 0.52), (0, 0, 1.52), M(KING), around=24, rings=15)]
    for s in (-1, 1):
        parts.append(blob("foot", (0.24, 0.30, 0.15), (0.30 * s, -0.14, 0.12), M(KING), around=12, rings=7))
        parts.append(blob("eye", (0.10, 0.06, 0.125), (0.20 * s, -0.475, 1.60), M(BLACK), rot=(0, 0, 0.35 * s), around=12, rings=8))
        parts.append(ball(0.036, (0.165 * s + 0.01, -0.535, 1.645), ("glowshine", "#ffffff"), 7, 5))
        parts.append(blob("cheek", (0.10, 0.04, 0.065), (0.345 * s, -0.405, 1.42), M(("cheek", "#ff9aa8")), rot=(0, 0, 0.75 * s), around=10, rings=6))
        parts.append(tube("brow", [(0.30 * s, -0.455, 1.80), (0.21 * s, -0.475, 1.835), (0.13 * s, -0.485, 1.81)], [0.012, 0.022, 0.012], M(BLACK), around=5, steps=2))
        parts.append(tube("arm", [(0.52 * s, 0, 0.92), (0.80 * s, -0.10, 1.02), (1.05 * s, -0.20, 1.26)], [0.055, 0.045, 0.035], M(WOOD), around=6, steps=2, up=(0, 1, 0)))
        for dx, dz in ((0.17, 0.03), (0.09, 0.17), (-0.05, 0.17)):
            parts.append(tube("finger", [(1.03 * s, -0.19, 1.23), ((1.05 + dx) * s, -0.22, 1.26 + dz)], [0.034, 0.02], M(WOOD), around=5, steps=1, up=(0, 1, 0)))
    parts.append(ahead(spin([(CARROT, [(0.0, -0.05), (0.07, -0.02), (0.065, 0.10), (0.03, 0.17), (0.0, 0.18)])], 9), (0, -0.50, 1.49)))
    parts.append(blob("mouth", (0.17, 0.06, 0.12), (0, -0.50, 1.31), M(("mouthline", "#7a2e3a")), around=14, rings=7))
    parts.append(blob("tongue", (0.10, 0.045, 0.055), (0, -0.53, 1.265), M(("tongue", "#ef6a72")), around=10, rings=6))
    for z, what in ((0.90, ("glowblue", "#3fb4f2")), (0.68, ("glowgold", "#ffc93a")), (0.46, ("glowred", "#f2486a"))):
        parts.append(blob("button", (0.075, 0.05, 0.075), (0, -0.60 * math.sqrt(max(0.1, 1 - ((z - 0.66) / 0.6) ** 2)), z), M(what), around=10, rings=6))
    return finish("king_tiny", parts)


# --- his things ---

def pout(z, size):
    """The grumpy face of the giant snowball."""
    parts = []
    for s in (-1, 1):
        parts.append(blob("rim", (0.27 * size, 0.10 * size, 0.29 * size), (0.36 * s * size, -0.93 * size, z + 0.20 * size), M(("eyerim", "#8fb4d0")), rot=(0, 0, 0.36 * s), around=16, rings=8))
        parts.append(blob("white", (0.24 * size, 0.12 * size, 0.26 * size), (0.36 * s * size, -0.945 * size, z + 0.20 * size), M(WHITE), rot=(0, 0, 0.36 * s), around=16, rings=8))
        parts.append(blob("dark", (0.11 * size, 0.06 * size, 0.13 * size), (0.32 * s * size, -1.055 * size, z + 0.17 * size), M(BLACK), around=12, rings=7))
        parts.append(tube("brow", [(0.68 * s * size, -0.86 * size, z + 0.60 * size), (0.42 * s * size, -1.00 * size, z + 0.54 * size), (0.14 * s * size, -1.08 * size, z + 0.36 * size)], [0.05 * size, 0.11 * size, 0.07 * size], M(BLACK), around=7, steps=2))
        parts.append(blob("puff", (0.30 * size, 0.20 * size, 0.25 * size), (0.60 * s * size, -0.82 * size, z - 0.22 * size), M(SNOW), rot=(0, 0, 0.6 * s), around=14, rings=8))
    parts.append(tube("mouth", [(-0.30 * size, -0.98 * size, z - 0.42 * size), (0, -1.03 * size, z - 0.26 * size), (0.30 * size, -0.98 * size, z - 0.42 * size)], [0.03 * size, 0.055 * size, 0.03 * size], M(("mouthline", "#33495e")), around=6, steps=4))
    return parts


def boss_ball():
    """The giant snowball; its middle is (0, 0, 0), radius 1.6."""
    parts = [lumpy(blob("ball", (1.6, 1.6, 1.6), (0, 0, 0), M(SNOW), around=28, rings=18), 0.012, 1.2)] + pout(0.0, 1.62)
    return finish("boss_ball", parts)


def snowman(shield):
    """A small helper, 1.5 m."""
    parts = [blob("belly", (0.46, 0.44, 0.44), (0, 0, 0.50), M(SNOW), around=18, rings=11), blob("head", (0.36, 0.35, 0.34), (0, 0, 1.18), M(SNOW), around=18, rings=11)]
    for s in (-1, 1):
        parts.append(blob("foot", (0.17, 0.21, 0.11), (0.22 * s, -0.10, 0.09), M(SNOW), around=10, rings=6))
        parts.append(blob("eye", (0.058, 0.04, 0.075), (0.13 * s, -0.315, 1.24), M(BLACK), around=9, rings=6))
        parts.append(ball(0.022, (0.115 * s, -0.355, 1.265), ("glowshine", "#ffffff"), 5, 4))
        brow_ = ((0.23, 1.38), (0.07, 1.31)) if not shield else ((0.20, 1.36), (0.10, 1.39))
        parts.append(tube("brow", [(x * s, -0.325, z) for x, z in brow_], [0.016, 0.028], M(BLACK), around=5, steps=1))
    parts.append(ahead(spin([(CARROT, [(0.0, -0.05), (0.062, -0.02), (0.05, 0.12), (0.0, 0.30)])], 8), (0, -0.33, 1.16)))
    parts.append(tube("smile", [(-0.13, -0.325, 1.05), (0, -0.345, 1.00), (0.15, -0.315, 1.07)], [0.012, 0.022, 0.012], M(("mouthline", "#33495e")), around=5, steps=3))
    if shield:
        big = spin([(RIM, [(0.60, -0.05), (0.66, 0.0), (0.60, 0.09)]), (ICE2, [(0.56, 0.07), (0.50, 0.05)]), (ICE, [(0.50, 0.05), (0.0, 0.12)])], 22)
        parts.append(put(big, (-0.10, -0.62, 0.66), 0, (1, 1.12, 1), math.pi / 2))
        for i in range(6):
            a = TAU * i / 6
            tip = (-0.10 + 0.40 * math.cos(a), -0.745, 0.66 + 0.45 * math.sin(a))
            parts.append(tube("flake", [(-0.10, -0.755, 0.66), tip], 0.036, M(WHITE), around=5, steps=1, up=(0, 1, 0)))
            for t in (-0.5, 0.5):
                parts.append(tube("flake", [(-0.10 + 0.24 * math.cos(a), -0.75, 0.66 + 0.27 * math.sin(a)), (-0.10 + 0.36 * math.cos(a + t), -0.745, 0.66 + 0.40 * math.sin(a + t))], 0.026, M(WHITE), around=4, steps=1, up=(0, 1, 0)))
        for s, x in ((-1, -0.58), (1, 0.42)):
            parts.append(tube("arm", [(0.40 * s, 0.0, 0.72), (x + 0.12 * s, -0.26, 0.62), (x, -0.62, 0.62)], [0.04, 0.035, 0.035], M(WOOD), around=6, steps=2))
    else:
        parts.append(put(spin([(("tin", "#8fa6b8"), [(0.37, 0.0), (0.40, 0.03), (0.37, 0.06), (0.28, 0.46)]), (("tin2", "#a9bfce"), [(0.28, 0.46), (0.0, 0.47)])], 16), (0.0, 0.02, 1.36), 0, 1, 0.0, -0.16))
        parts.append(tube("handle", [(-0.36, -0.06, 1.42), (-0.46, -0.10, 1.22), (-0.34, -0.20, 1.08), (-0.16, -0.32, 1.45)][:3], 0.018, M(("tin3", "#5f7689")), around=5, steps=3))
        parts.append(put(ring(0.33, 0.095, ORANGE, 18, 7), (0, 0, 0.92)))
        parts.append(tube("scarf", [(0.20, -0.32, 0.92), (0.24, -0.46, 0.74), (0.25, -0.47, 0.54)], [0.07, 0.10, 0.09], M(ORANGE), around=6, steps=2, up=(1, 0, 0), wide=1.0))
        for z in (0.70, 0.52, 0.34):
            parts.append(ball(0.045, (-0.02, -0.435 + abs(z - 0.5) * 0.12, z), BLACK, 8, 5))
        parts.append(tube("arm", [(-0.42, 0, 0.72), (-0.64, -0.06, 0.60), (-0.74, -0.08, 0.40)], [0.042, 0.035, 0.03], M(WOOD), around=6, steps=2, up=(0, 1, 0)))
        for dx, dz in ((-0.14, -0.05), (-0.02, -0.15), (0.10, -0.11)):
            parts.append(tube("finger", [(-0.74, -0.08, 0.42), (-0.74 + dx, -0.10, 0.40 + dz)], [0.026, 0.016], M(WOOD), around=5, steps=1, up=(0, 1, 0)))
        parts.append(tube("arm", [(0.42, 0, 0.74), (0.62, -0.05, 0.82), (0.72, -0.08, 1.02)], [0.042, 0.035, 0.03], M(WOOD), around=6, steps=2, up=(0, 1, 0)))
        parts.append(ball(0.17, (0.74, -0.09, 1.18), SNOW, 12, 8))
    return finish("imp_shield" if shield else "imp", parts)


def leaves(at, size=1.0):
    parts = []
    for dx, dy, tall in ((-0.42, 0.10, 1.05), (0.05, -0.05, 1.35), (0.52, 0.05, 1.0)):
        x, y, z = at
        tip = (x + dx * size, y + dy * size, z + tall * size)
        parts.append(tube("stem", [at, (x + dx * 0.35 * size, y, z + tall * 0.5 * size), tip], [0.10 * size, 0.07 * size, 0.03 * size], M(("stem", "#3f9a3e")), around=6, steps=2, up=(0, 1, 0)))
        for t, side in ((0.45, -1), (0.55, 1), (0.75, -1), (0.8, 1), (1.0, 0)):
            parts.append(blob("leaf", (0.19 * size, 0.055 * size, 0.24 * size), (x + (dx * t + 0.14 * side) * size, y + dy * t * size, z + tall * t * size), M(("leaf", "#5cbf4c")), rot=(0, 0.5 * side, 0), around=9, rings=6))
    return parts


def boss_carrot():
    """Flies to the front; the leaves are behind. 2.6 m long."""
    line = [(0.0, -1.25), (0.13, -1.0), (0.27, -0.5), (0.24, -0.46), (0.33, -0.1), (0.40, 0.3), (0.37, 0.34), (0.45, 0.72), (0.40, 0.98), (0.18, 1.10), (0.0, 1.10)]
    parts = [spin([(CARROT, line)], 16)]
    for z, r in ((-0.48, 0.262), (0.32, 0.39)):
        parts.append(put(ring(r, 0.022, CARROT2, 14, 4), (0, 0, z)))
    parts += leaves((0, 0, 1.05), 0.62)
    for part in parts:
        put(part, (0, 0, 0), 0, 1, -math.pi / 2)
    return finish("boss_carrot", parts)


def carrot_snow():
    """The splash of snow where the carrot sticks."""
    parts = []
    for i in range(11):
        a = TAU * i / 11 + 0.2 * math.sin(i * 3)
        r = 0.62 + 0.10 * math.sin(i * 5)
        parts.append(blob("snow", (0.27, 0.25, 0.20 + 0.10 * (i % 3)), (r * math.cos(a), r * math.sin(a), 0.10), M(SNOW), around=10, rings=6))
    return finish("carrot_snow", parts)


def boss_wave():
    """One heap of the ring of snow that rolls outwards (many stand in a circle); outwards = front. About 1.5 m wide, 0.75 high."""
    parts = [blob("snow", (0.62, 0.42, 0.42), (0, 0, 0.26), M(SNOW), around=14, rings=8), blob("snow", (0.40, 0.34, 0.34), (-0.45, 0.04, 0.44), M(SNOW), around=12, rings=7),
             blob("snow", (0.38, 0.32, 0.36), (0.36, 0.02, 0.50), M(SNOW), around=12, rings=7), blob("front", (0.74, 0.30, 0.16), (0, -0.40, 0.10), M(("wavefoot", "#bfe4f8")), around=12, rings=6),
             ball(0.12, (0.05, -0.12, 0.92), SNOW, 8, 5), ball(0.08, (-0.36, -0.28, 0.86), SNOW, 7, 5)]
    return finish("boss_wave", parts)


def cannon_barrel():
    """Turns round (0, 0, 0); the mouth points to the front."""
    blue, dark = ("cannonblue", "#3f8fdc"), ("cannondark", "#2a6db8")
    tube_ = spin([(dark, [(0.0, -1.42), (0.30, -1.38), (0.52, -1.18)]), (blue, [(0.62, -1.02), (0.66, -0.4)]), (GOLD, [(0.73, -0.40), (0.73, -0.18)]), (blue, [(0.62, -0.18), (0.58, 0.45)]), (GOLD, [(0.66, 0.45), (0.66, 0.65)]),
                  (blue, [(0.57, 0.65), (0.60, 1.20)]), (GOLD, [(0.76, 1.22), (0.82, 1.38), (0.76, 1.52), (0.60, 1.52)]), (("barrelin", "#5a4030"), [(0.56, 1.46), (0.50, 0.8), (0.0, 0.8)])], 22)
    parts = [ahead(tube_)]
    for i in range(8):
        a = TAU * i / 8
        for y, r in ((0.29, 0.75), (-0.55, 0.68)):
            parts.append(ball(0.045, (r * math.cos(a), y, r * math.sin(a)), YELLOW, 6, 4))
    for s in (-1, 1):
        parts.append(put(spin([(GOLD, [(0.0, 0.0), (0.24, 0.0), (0.24, 0.16), (0.14, 0.18)]), (blue, [(0.14, 0.18), (0.0, 0.20)])], 14), (0.60 * s, 0.05, 0), 0, 1, 0, math.pi / 2 * s))
        parts.append(tube("lever", [(0.30 * s, 1.05, 0.40), (0.34 * s, 1.25, 0.86), (0.36 * s, 1.52, 1.06)], 0.05, M(("cannonblue2", "#4f9ee6")), around=6, steps=2, up=(1, 0, 0)))
        parts.append(tube("grip", [(0.36 * s, 1.44, 1.03), (0.36 * s, 1.86, 1.16)], 0.095, M(("grip", "#8a5a38")), around=9, steps=1, up=(1, 0, 0)))
    return finish("cannon_barrel", parts)


def cannon_base():
    """Stands on the ground, the barrel turns at (0, 0, 1.25)."""
    blue = ("cannonblue", "#3f8fdc")
    parts = [brick((1.25, 1.7, 0.16), (0, 0.05, 0.56), blue, 0.04)]
    for s in (-1, 1):
        parts.append(tube("stand", [(0.66 * s, -0.62, 0.55), (0.70 * s, -0.10, 1.25)], 0.10, M(blue), around=6, steps=1, up=(1, 0, 0), wide=1.4))
        parts.append(tube("stand", [(0.66 * s, 0.72, 0.55), (0.70 * s, 0.14, 1.25)], 0.10, M(blue), around=6, steps=1, up=(1, 0, 0), wide=1.4))
        for y in (-0.62, 0.75):
            parts.append(put(spin([(GOLD, [(0.0, -0.09), (0.34, -0.09), (0.38, -0.05), (0.38, 0.05), (0.34, 0.09)]), (("wheel", "#d99a2c"), [(0.30, 0.09), (0.12, 0.07)]), (GOLD, [(0.12, 0.13), (0.0, 0.14)])], 18), (0.80 * s, y, 0.48), 0, 1, 0, math.pi / 2 * s))
        parts.append(tube("ski", [(0.80 * s, -1.28, 0.46), (0.80 * s, -1.42, 0.24), (0.80 * s, -1.05, 0.07), (0.80 * s, 0.0, 0.06), (0.80 * s, 1.15, 0.06), (0.80 * s, 1.35, 0.14)], 0.075, M(("ski", "#c98a3c")), around=6, steps=3, up=(1, 0, 0), wide=1.6))
    return finish("cannon_base", parts)


def boss_chest():
    """The royal chest, open and full."""
    wood, dark = ("chestwood", "#8a5636"), ("chestdark", "#6e4229")
    parts = [brick((2.1, 1.35, 0.95), (0, 0, 0.55), wood, 0.03), brick((1.86, 1.12, 0.10), (0, 0, 1.03), dark, 0.02)]
    for z in (0.35, 0.65):
        parts.append(brick((2.13, 1.38, 0.025), (0, 0, z), dark, 0.01))
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(brick((0.22, 0.22, 1.06), (1.0 * sx, 0.62 * sy, 0.55), GOLD, 0.03))
        parts.append(brick((0.14, 1.4, 0.16), (1.03 * sx, 0, 1.02), GOLD, 0.03))
        parts.append(tube("handle", [(1.08 * sx, -0.25, 0.70), (1.24 * sx, -0.18, 0.52), (1.24 * sx, 0.18, 0.52), (1.08 * sx, 0.25, 0.70)], 0.04, M(GOLD), around=6, steps=2))
    for sy in (-1, 1):
        parts.append(brick((2.1, 0.14, 0.16), (0, 0.66 * sy, 1.02), GOLD, 0.03))
        parts.append(brick((2.1, 0.14, 0.14), (0, 0.66 * sy, 0.10), GOLD, 0.03))
    parts.append(brick((0.42, 0.12, 0.44), (0, -0.72, 0.88), CROWN2, 0.04))
    parts.append(ball(0.07, (0, -0.79, 0.92), BLACK, 8, 5))
    # the lid, open
    lid = []

    def half(r, l0, l1, what):
        return sheet("lid", lambda u, v: (l0 + (l1 - l0) * v, r * math.cos(math.pi * u), r * math.sin(math.pi * u)), 12, 1, M(what))
    for r, l0, l1, what, inside in ((0.68, -1.02, 1.02, wood, False), (0.60, -1.0, 1.0, dark, True), (0.73, -1.07, -0.82, GOLD, False), (0.73, 0.82, 1.07, GOLD, False), (0.73, -0.14, 0.14, GOLD, False)):
        part = half(r, l0, l1, what)
        good = sum(p.normal.dot(p.center.__class__((0, p.center.y, p.center.z))) for p in part.data.polygons) > 0
        if good == inside:
            part.data.flip_normals()
        lid.append(part)
    for s in (-1, 1):
        n = 12
        pts = [(1.02 * s, 0.70 * math.cos(math.pi * i / n), 0.70 * math.sin(math.pi * i / n)) for i in range(n + 1)]
        face = _object("end", pts + [(x - 0.06 * s, y, z) for x, y, z in pts], [list(range(n + 1)), list(range(2 * n + 1, n, -1))], M(GOLD))
        lid.append(face)
    for part in lid:
        put(part, (0, 0.92, 1.42), 0, 1, -1.15)
    parts += lid
    k = 0
    for ring_, count, z in ((0.78, 13, 1.12), (0.52, 10, 1.22), (0.26, 6, 1.32), (0.0, 1, 1.40)):
        for i in range(count):
            a = TAU * i / count + ring_
            k += 1
            coin = spin([(("glowcoin", "#ffc93a"), [(0.0, -0.03), (0.17, -0.03), (0.19, 0.0), (0.17, 0.03)]), (("coin2", "#e9a020"), [(0.14, 0.03), (0.0, 0.03)])], 12)
            parts.append(put(coin, (ring_ * 1.12 * math.cos(a), ring_ * 0.62 * math.sin(a), z), a, 1, 0.35 * math.sin(k * 2.3), 0.35 * math.cos(k * 1.7)))
    for i in range(10):
        a = TAU * i / 10
        parts.append(blob("snow", (0.34, 0.26, 0.12), (1.15 * math.cos(a), 0.82 * math.sin(a), 0.03), M(SNOW), around=9, rings=5))
    return finish("boss_chest", parts)


if __name__ == "__main__":
    build({"king_body": king_body, "king_head": king_head, "king_eye": king_eye, "king_pupil": king_pupil, "king_brow_l": lambda: brow(-1), "king_brow_r": lambda: brow(1), "king_nose": king_nose,
           "king_mouth_grump": lambda: mouth("grump"), "king_mouth_oh": lambda: mouth("oh"), "king_mouth_smile": lambda: mouth("smile"), "king_crown": lambda: finish("king_crown", crown_parts()), "king_arm_l": lambda: arm(-1), "king_arm_r": lambda: arm(1),
           "king_cape": king_cape, "king_armor": king_armor, "king_gem_blue": lambda: gem("glowblue", "#2fa4ee", "#8fdcff"), "king_gem_gold": lambda: gem("glowgold", "#ffb51e", "#ffe38a"),
           "king_gem_red": lambda: gem("glowred", "#ee2f58", "#ff92a8"), "king_tiny": king_tiny, "boss_ball": boss_ball, "imp": lambda: snowman(False), "imp_shield": lambda: snowman(True),
           "boss_carrot": boss_carrot, "carrot_snow": carrot_snow, "boss_wave": boss_wave, "cannon_barrel": cannon_barrel, "cannon_base": cannon_base, "boss_chest": boss_chest, "king_fur": king_fur, "king_slush": king_slush, "king_cap": king_cap, "boss_rock": boss_rock,
           "boss_cube": boss_cube, "boss_wall": boss_wall, "jelly_stand": jelly_stand, "perch": lambda: perch([(0.0, 0.42)], "perch"), "perch_south": lambda: perch([(0.0, 0.42), (math.pi, 0.42), (math.pi / 2, 0.55)], "perch_south"),
           "perch_ramp": perch_ramp, "throne": throne, "icefall": icefall, "boss_lake": boss_lake})
