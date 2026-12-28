"""domka, gocha, kacha (docs/references/penguins_16.jpg): three ladies, each of them dressed up in her own way."""
import math

import bpy
import numpy as np
from mathutils import Matrix

from penguin_base import face_mask, lay, oval, plain, smooth
from shapes import blob, join, material, painted, sheet, tube
from species import faces
from species.dressed import power, unit
from species.forest import daniel_glasses, moved, props
from species.friends import bow_folds, bow_half, glow, hair, hair_uv, hand, in_wing, outside, paint_front, smile, smooth_step
from species.heaven import heart
from species.heroes import curve, shift
from species.night import fringe
from species.special import turned
from species.wild import dark_wings

TAU = 2 * math.pi


# --- shared: painted faces ---

def lady_face(p, a, v, s):
    """The white face with eyeshadow round the eyes, rosy cheeks and thin brows: brow = (x, height, half width, slant, arch)."""
    c = plain(p, s.get("cap", s["back"]))
    x, z, front = np.abs(p[..., 0]), p[..., 2], p[..., 1] < 0.12
    if "rim" in s:
        c = lay(c, s["rim"], np.maximum(oval(x, z, 0.47, 0.12, 0.40, 0.53), oval(x, z, 0.0, -0.44, 0.87, 0.45)) * front * 0.7)
    face = face_mask(p)
    c = lay(c, s["belly"], face)
    if s.get("wide_face"):  # no dark rim next to the hair
        c = lay(c, s["belly"], oval(x, z, 0.66, -0.16, 0.34, 0.50) * front)
    ex, ez, wide, high = s["shadow_at"]
    lean = z - (x - ex) * 0.25
    c = lay(c, s["shadow"], oval(x, lean, ex, ez, wide, high, 0.13) * front * 0.85)
    c = lay(c, s.get("blush", "#f98d98"), oval(x, z, 0.62, -0.30, 0.18, 0.105, 0.17) * front * s.get("rosy", 0.65))
    bx, bz, half, slant, arch = s["brow"]
    t = (x - bx) / half
    line = smooth(s.get("brow_thick", 0.018) * np.sqrt(np.clip(1 - t * t, 0, 1)) - np.abs(z - bz + arch * t * t - slant * t), 0.012) * (np.abs(t) < 1)
    return lay(c, s.get("ink", "#4a3040"), line * front)


def lady_eyes(p, light, lid, lid_color, tilt=0.0, long=1.0, wing=1.0, arch=0.4):
    """Big round eyes in two tones of the iris under a painted lid that closes the ball down to the height lid (-1..1; arch = higher in the middle), with long lashes
    and a line that ends in a little wing. All of it belongs to the eye, so it blinks too. The laughing eye gets lashes as well."""
    e = p.s["eye"]
    ink, cover_ = material("lash", "#1d1822", 0.5), material("lid", lid_color, 0.45)
    white, black, shine = material("white", "#ffffff", 0.3), material("eye", "#15110f", 0.12), material("shine", "#ffffff", 0.2)
    ball, bulge = (1.30, 1.46), 0.36
    for side, tag in ((-1, "L"), (1, "R")):
        turn = p.s["eye_at"][0] * side
        c, n = math.cos(turn), math.sin(turn)

        def place(x, y, z):  # y = towards the viewer
            return np.array((x * c + y * n, x * n - y * c, z)) * e

        def disc(name, wide, high, thick, x, z, y, mat, around=20, rings=5):
            def point(u, v):
                a, t = -TAU * u, -0.6 + (math.pi / 2 + 0.599) * v
                return place(x + wide * math.cos(t) * math.cos(a), y + thick * math.sin(t), z + high * math.cos(t) * math.sin(a))
            return sheet(name, point, around, rings, mat, closed=True, caps=True)
        px, pz = -0.07 * side, -0.10
        y = bulge - 0.13
        parts = [disc("eye", 0.98, 1.10, 0.26, px, pz, y, material("iris_ring", p.s["iris"], 0.15)),
                 disc("line", ball[0] + 0.08, ball[1] + 0.08, 0.28, 0, 0, -0.10, material("line", "#4c4650")),
                 disc("white", *ball, bulge, 0, 0, 0, white),
                 disc("iris", 0.80, 0.86, 0.24, px, pz - 0.16, y + 0.09, glow(material("iris", light, 0.15), light, 0.10)),
                 disc("pupil", 0.55, 0.62, 0.15, px, pz - 0.02, y + 0.21, black, 16, 4),
                 disc("shine", 0.29, 0.32, 0.11, px - 0.30, pz + 0.30, y + 0.31, shine, 12, 4), disc("shine", 0.13, 0.14, 0.09, px + 0.36, pz - 0.46, y + 0.31, shine, 8, 3)]
        wide, high, deep = ball[0] + 0.12, ball[1] + 0.12, bulge + 0.40

        def brim(a):
            return lid + arch * math.cos(a) ** 2

        def edge(x, z, y):
            t = tilt * side
            return place(x * math.cos(t) - z * math.sin(t), y, x * math.sin(t) + z * math.cos(t))

        def cover(u, v):
            a = (u - 0.5) * math.pi
            low = brim(a)
            t = low + (0.999 - low) * math.sin(math.pi / 2 * v)
            r = math.sqrt(1 - t * t)
            return edge(wide * r * math.sin(a), high * t, deep * r * math.cos(a) - 0.05)

        def rim(a, out=1.02):  # a = -pi/2 at the beak .. pi/2 at the outer corner
            low = brim(a)
            r = math.sqrt(1 - low * low)
            return edge(side * wide * out * r * math.sin(a), high * low, deep * out * r * math.cos(a) - 0.05)
        line = [rim(a) for a in np.linspace(-math.pi / 2, math.pi / 2, 11)]
        corner = np.array((side * wide * math.sqrt(1 - lid * lid), high * lid))
        parts += [sheet("lid", cover, 14, 5, cover_), tube("line", line, [e * w for w in np.interp(range(11), (0, 3, 9, 10), (0.03, 0.09, 0.16, 0.13))], ink, 6, 1),
                  tube("wing", [edge(corner[0] * 0.92, corner[1], 0.10), edge(corner[0] + side * 0.28 * wing, corner[1] + 0.08, 0.0), edge(corner[0] + side * 0.66 * wing, corner[1] + 0.42 * wing, -0.10)],
                       [0.12 * e, 0.10 * e, 0.012 * e], ink, 6, 3)]
        for a, dx, dz in ((0.62, 0.22, 0.52), (0.98, 0.42, 0.52), (1.28, 0.56, 0.36)):
            q = rim(a)
            parts.append(tube("lash", [q, q + place(side * dx * 0.55 * long, 0.12, dz * 0.35 * long), q + place(side * dx * long, 0.04, dz * long)], [0.10 * e, 0.075 * e, 0.010 * e], ink, 5, 3))
        faces.new_mesh(p.parts["Eye" + tag], parts)
        closed = []
        for t, k in ((0.30, 1.25), (0.72, 1.0), (1.10, 0.8)):
            t = t if side > 0 else math.pi - t
            x, z = 1.24 * math.cos(t), 1.24 * math.sin(t) - 0.62
            closed.append(tube("lash", [place(x, 0.34, z), place(x + math.cos(t) * 0.26 * k, 0.38, z + math.sin(t) * 0.20 * k), place(x + math.cos(t) * 0.56 * k, 0.34, z + math.sin(t) * 0.56 * k)],
                               [0.11 * e, 0.08 * e, 0.012 * e], ink, 5, 3))
        join(p.parts["Happy" + tag], closed)


def hair_paint(base, dark, deep, light, shine):
    """Strands with shining bands (friends.hair() takes the material of this name)."""
    def paint(a, v):
        x = a / TAU + 0.5
        c = plain(np.zeros(a.shape + (3,)), base)
        c = lay(c, deep, np.clip(0.40 - v, 0, 1) * 1.2)
        streak = np.sin(TAU * x * 21 + 0.8 * np.sin(v * 7)) * 0.5 + np.sin(TAU * x * 35 + 1.3 * np.sin(v * 5 + 2)) * 0.5
        c = lay(c, dark, np.clip(streak - 0.25, 0, 1) * 0.70)
        c = lay(c, light, np.clip(-streak - 0.25, 0, 1) * 0.60)
        ragged = 0.040 * np.abs(np.sin(TAU * x * 13 + 1.0)) + 0.030 * np.abs(np.sin(TAU * x * 29))
        for at, wide, strong in ((0.80, 0.020, 0.62), (0.28, 0.016, 0.40)):
            c = lay(c, shine, smooth(wide + ragged - np.abs(v - at), 0.03) * strong * (0.40 + 0.60 * np.sin(TAU * x * 5 + 0.7) ** 2))
        return c
    mat = painted("hair", paint, 512)
    mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.40
    return mat


def crown(p, edge, out, around=56, rows=13):
    """The hair on the head: from edge(a), the height where it ends, up to the top. out(a, k) = how thick, k = 0 at the edge .. 1 at the top."""
    def point(u, v):
        a = (u - 0.5) * TAU
        low = edge(a)
        k = 0.0 if v < 0.5 / rows else (v - 1 / rows) / (1 - 1 / rows)
        return p.at("Head", a, low + (1 - low) * min(k, 0.9995), -0.006 if v < 0.5 / rows else out(a, k))
    top = hair_uv(sheet("hair", point, around, rows, hair()), around, rows, False)
    for loop in top.data.loops:  # the shining band lies at the same height all round
        j, i = divmod(loop.vertex_index, around + 1)
        low = edge((i / around - 0.5) * TAU)
        top.data.uv_layers["UVMap"].data[loop.index].uv[1] = 0.275 + 0.725 * (low + (1 - low) * j / rows)
    p.add("Head", top)


def tress(points, wide, thick, tone):
    """Like friends.lock(), but thick nearly to its tip: the ends curl."""
    line = curve(points, 5)
    turn = tone[0]
    out, across = np.array((math.sin(turn), -math.cos(turn), 0)), np.array((math.cos(turn), math.sin(turn), 0))
    n = len(line) - 1

    def point(u, v):
        i = round(v * n)
        t = TAU * u
        k = max(0.02, min(1.0, (v + 0.02) / 0.10) ** 0.5 * (1 - 0.35 * smooth_step((v - 0.35) / 0.4)) * max(0.0, 1 - max(0.0, (v - 0.70) / 0.30) ** 2.0) ** 0.8)
        way = unit(line[min(i + 1, n)] - line[max(i - 1, 0)])
        side = unit(across - way * np.dot(across, way))  # it stays as broad where it curls up
        front = unit(np.cross(way, side))
        front = front if front.dot(out) > 0 else -front
        return line[i] + side * math.cos(t) * wide * k + front * (math.sin(t) * thick * k - (math.cos(t) * wide * k) ** 2 / 0.70)
    return hair_uv(sheet("lock", point, 8, n, hair(), closed=True, caps=True), 8, n, True, tone[1], (0.70, 0.02))


def strand(root, turns, radius, z, wide, thick, side, tone):
    """A lock that falls beside the face: at the heights z it is so far from the middle (radius) at the angles turns; tone = part of the picture."""
    line = [np.array((r * math.sin(b * side), -r * 0.95 * math.cos(b), h)) - root for b, r, h in zip(turns, radius, z)]
    middle = sum(turns) / len(turns)
    return tress(line, wide, thick, (middle * side, tone))


def hair_top():
    """The same hair for the high strands: with a hat on they make room (scripts/world/wear_head.gd)."""
    mat = bpy.data.materials.get("hair_top")
    if mat is None:
        mat = hair().copy()
        mat.name = "hair_top"
    return mat


def swoosh(p, path, thick, tone):
    """A thick strand combed over the head: path = (angle, height, how far out, half width)."""
    line = curve(path, 3)
    at = [p.at("Head", a, min(v, 0.995), o) for a, v, o, _ in line]
    n = len(line) - 1

    def point(u, v):
        i = round(v * n)
        t = TAU * u
        k = max(0.02, min(1.0, (v + 0.03) / 0.16) ** 0.6 * max(0.0, 1 - max(0.0, (v - 0.72) / 0.28) ** 2.0) ** 0.8)
        way = unit(at[min(i + 1, n)] - at[max(i - 1, 0)])
        out = unit(p.normal("Head", line[i][0], min(line[i][1], 0.98)))
        side = unit(np.cross(way, out))
        front = np.cross(side, way)
        wide = line[i][3]
        return at[i] + side * math.cos(t) * wide * k + front * (math.sin(t) * thick * k - (math.cos(t) * wide * k) ** 2 / 0.60)
    p.add("Head", hair_uv(sheet("lock", point, 10, n, hair_top(), closed=True, caps=True), 10, n, True, tone, (1.0, 0.30)))


# --- domka: powder, pearls and a mirror ---

ROSE, BLUSH = "#f494a8", "#fde4e4"


def rose_body(p, a, v, s):
    c = paint_front(p, a, v, s)
    return lay(c, "#d9678a", np.clip((0.26 - v) / 0.26, 0, 1) * 0.28)


def pearls(p):
    mat = glow(material("pearl", "#fbf1ee", 0.12), "#ffe9ee", 0.10)

    def at(a):
        k = (1 - math.cos(a)) / 2
        return faces.skin(p, a, 0.862 + 0.105 * k ** 0.8, 0.020 + 0.008 * math.cos(a))
    fine = [at(a) for a in np.linspace(-math.pi, math.pi, 400)]
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(fine, axis=0), axis=1))])
    count = 34
    for i in range(count):
        q = at(float(np.interp(way[-1] * i / count, way, np.linspace(-math.pi, math.pi, 400))))
        size = 0.0355 + 0.005 * max(0.0, -q[1] / 0.40) ** 2
        p.add("Body", blob("pearl", (size, size, size), q, mat, around=10, rings=7))


def big_bow(p):
    satin, fold = material("bow", "#f4709a", 0.18), material("bow_fold", "#cf4a78", 0.3)
    things = [blob("knot", (0.046, 0.046, 0.050), (0, -0.012, 0), satin, around=14, rings=10)]
    for side in (-1, 1):
        half = [bow_half(side, 0.046, satin)] + bow_folds(side, fold)
        moved(half, Matrix.Diagonal((0.98, 1.0, 1.24, 1.0)))
        things += half
    n = unit(p.normal("Head", 0.62, 0.86))
    place = Matrix.Translation(p.at("Head", 0.62, 0.87, 0.030)) @ Matrix.Rotation(-0.16, 4, "Z") @ Matrix.Rotation(0.60, 4, "Y") @ Matrix.Rotation(-0.30, 4, "X") @ Matrix.Scale(1.42, 4)
    p.add("Head", *moved(things, place))
    return n


def golden_mirror(p):
    """(0, 0, 0) = where the wing holds it."""
    gold, deep = material("gold", "#e3ab3e", 0.22), material("gold_dark", "#b97c22", 0.35)
    glass, glint = glow(material("mirror", "#bfe3f4", 0.05), "#bfe6f8", 0.18), glow(material("glint", "#f4fcff", 0.1), "#ffffff", 0.25)
    middle = np.array((0, 0, 0.300))
    half, high = 0.108, 0.152
    ring = [middle + (math.sin(t) * half, 0, math.cos(t) * high) for t in np.linspace(0, TAU, 26, endpoint=False)]
    things = [tube("frame", ring, 0.0205, gold, 9, 1, closed=True, up=(0, 1, 0)),
              tube("groove", [middle + ((q - middle) * 0.90) + (0, -0.0135, 0) for q in ring], 0.0065, deep, 5, 1, closed=True, up=(0, 1, 0)),
              turned("glass", middle + (0, 0.010, 0), (0, -1, 0), ((0, 0), (0, 0.020)), glass, (half - 0.006, high - 0.006), around=26),
              tube("stick", [middle - (0, 0, high + 0.004), (0, 0, 0.085), (0, 0, -0.02), (0, 0, -0.105), (0, 0, -0.135)], [0.017, 0.021, 0.0165, 0.023, 0.012], gold, 9, 3, up=(0, 1, 0)),
              blob("knob", (0.024, 0.020, 0.020), middle - (0, 0, high + 0.010), deep, around=10, rings=6)]
    for x, wide in ((-0.030, 0.016), (0.018, 0.007)):  # reflections across the glass, on both sides
        for y in (-0.0112, 0.0112):
            things.append(sheet("glint", lambda u, v, x=x, y=y, wide=wide: middle + (x + (u - 0.5) * 2 * wide + (v - 0.5) * 0.110, y, (v - 0.5) * 0.190), 1, 1, glint, both=True))
    p.hold("Mirror", "R", in_wing(p, "R", 0.86) + np.array((0, -0.045, 0)), moved(things, Matrix.Rotation(0.13, 4, "Y") @ Matrix.Scale(1.25, 4)))


def thumb(p, tag, mat=None):
    """The wing closes round what it holds."""
    wing = p.parts["Wing" + tag]
    side = -1 if tag == "L" else 1
    join(wing, [blob("thumb", (0.056, 0.040, 0.046), in_wing(p, tag, 0.86) + np.array((-side * 0.006, -0.066, 0.004)), mat or wing.data.materials[0], rot=(0, 0, -side * 0.3), around=10, rings=6)])


def powder_puff(size, bow=True):
    """The fluffy pink powder puff with a bow: also flies in the battle (tools/blender/battle_ladies.py). Its middle is (0, 0, 0)."""
    fluff, light = material("puff", "#f8a9c4", 1.0), material("puff_light", "#fdd3df", 1.0)
    satin, fold = material("bow", "#f4709a", 0.18), material("bow_fold", "#cf4a78", 0.3)
    things = [blob("puff", (0.155, 0.150, 0.080), (0, 0, 0), light, around=14, rings=8)]
    for layer, (count, r, z, k) in enumerate(((13, 0.128, 0.014, 0.043), (12, 0.120, -0.034, 0.045), (8, 0.066, 0.056, 0.044))):
        for i in range(count):
            a = TAU * (i + 0.5 * (layer % 2)) / count
            things.append(blob("fluff", (k, k, k * 0.92), (math.sin(a) * r, -math.cos(a) * r, z), fluff if (i + layer) % 2 else light, around=8, rings=5))
    if bow:
        parts = [blob("knot", (0.038, 0.036, 0.040), (0, -0.010, 0), satin, around=10, rings=7)] + [bow_half(s, 0.038, satin) for s in (-1, 1)] + bow_folds(-1, fold) + bow_folds(1, fold)
        things += moved(parts, Matrix.Translation((0, -0.030, 0.105)) @ Matrix.Rotation(-0.90, 4, "X") @ Matrix.Scale(0.80, 4))
    return moved(things, Matrix.Scale(size, 4))


def wink(p):
    """Her left eye shut: a lid of skin over the whole eye, a bow and lashes. Seen only in tricks."""
    e, turn = p.s["eye"], p.s["eye_at"][0]
    c, n = math.cos(turn), math.sin(turn)
    ink, lid = material("lash", "#1d1822", 0.5), material("lid", "#e583b4", 0.45)

    def place(x, y, z):
        return np.array((x * c + y * n, x * n - y * c, z)) * e

    def cover(u, v):
        a, t = -TAU * u, -0.5 + (math.pi / 2 + 0.499) * v
        return place(1.46 * math.cos(t) * math.cos(a), 0.80 * math.sin(t), 0.02 + 1.62 * math.cos(t) * math.sin(a))
    line = [place(q[0], q[1], q[2]) for q in [(1.22 * x, 0.88 - 0.44 * x * x, 0.10 - 0.52 * (1 - x * x)) for x in np.linspace(-1, 1, 12)]]
    parts = [sheet("lid", cover, 20, 6, lid, closed=True, caps=True), tube("arc", line, [e * w for w in [0.05] + [0.15] * 9 + [0.17, 0.08]], ink, 6, 1)]
    for x, dx, dz in ((0.55, 0.22, -0.34), (0.82, 0.40, -0.26), (1.02, 0.55, -0.02)):
        q = (1.22 * x, 0.88 - 0.44 * x * x, 0.10 - 0.52 * (1 - x * x))
        parts.append(tube("lash", [place(*q), place(q[0] + dx * 0.6, q[1], q[2] + dz * 0.8), place(q[0] + dx, q[1] - 0.05, q[2] + dz * 0.8 + 0.12)], [0.11 * e, 0.08 * e, 0.012 * e], ink, 5, 3))
    props(p, "23", "Wink", "Head", p.at("Head", turn, p.s["eye_at"][1], -0.10 * e), parts)


def domka(p):
    lady_eyes(p, "#8d6cc0", 0.36, "#e583b4", 0.10, 1.1, 1.0, 0.46)
    smile(p, 0.12)
    dark_wings(p)
    hand(p, "R", 0.70)
    pearls(p)
    big_bow(p)
    golden_mirror(p)
    thumb(p, "R")
    # for her tricks: 1 = the powder puff, 2 and 3 = the wink, 3 = a kiss that flies away
    props(p, "1", "Puff", None, in_wing(p, "L", 0.90) + np.array((0, -0.02, 0)), moved(powder_puff(0.80), Matrix.Rotation(1.35, 4, "X")), hold="L")
    wink(p)
    red = glow(material("kiss", "#f2386f", 0.25), "#ff5c8d", 0.25)
    start = p.at("Head", 0.0, p.s["beak_at"], p.s["beak"][1] + 0.08)
    pivot = start + (0, 0.10, 1.10)  # it hangs on a long lever, so it flies away in a bow
    kiss = p.flap("Prop3Kiss", "Head", pivot, (1, 0, 0), [heart(start - pivot, (0, -1, 0), (0, 0, 1), 0.105, 0.052, red)])
    kiss.scale = (0.001, 0.001, 0.001)


# --- gocha: a sorceress in black ---

COAL, NIGHT_ROBE, SNOW = "#4a4558", "#37333f", "#f6f3fa"


def cut(p, low=0.44):
    """Where cloth lies: on the skin down to the hips, then it falls straight and gets wider: on(a, z, out, flare)."""
    def on(a, z, out=0.0, flare=0.0):
        q = faces.skin(p, a, z)
        far = math.hypot(q[0], q[1])
        if z < low:
            far = max(math.hypot(*faces.skin(p, a, h)[:2]) for h in np.linspace(max(z, 0.2), low, 7))
            far += flare * ((low - z) / low) ** 1.4
        return np.array((math.sin(a) * (far + out), -math.cos(a) * (far + out), z - p.body_z))
    return on


def gown(p):
    white, shade = material("gown", SNOW, 0.7), material("gown_fold", "#d5cce4", 0.8)
    black, edge = material("robe", NIGHT_ROBE, 0.55), material("robe_edge", "#544b66", 0.5)
    on = cut(p)

    def dress(u, v):
        a = (2 * u - 1) * 1.10
        z = 0.115 + (0.86 - 0.115) * v
        k = max(0.0, 1 - v / 0.55)
        return on(a, z + 0.010 * k * math.cos(a * 13), 0.012 + 0.014 * k * math.cos(a * 13), 0.050)
    p.add("Body", outside(sheet("gown", dress, 28, 11, white), (0, -1, 0)))
    p.add("Body", tube("hem", [dress(u, 0.004) for u in np.linspace(0, 1, 35)], 0.0085, shade, 5, 1))
    for a in (-0.36, -0.13, 0.12, 0.37):
        p.add("Body", tube("fold", [dress(0.5 + a * (1 - 0.35 * v), v) + (0, -0.002, 0) for v in np.linspace(0.02, 0.36 + 0.10 * abs(a), 6)], [0.007, 0.007, 0.006, 0.005, 0.003, 0.001], shade, 4, 1))

    def opening(z):
        return 0.70 + 0.10 * smooth_step((0.45 - z) / 0.35) - 0.05 * math.exp(-((z - 0.45) / 0.15) ** 2)

    def coat(u, v, more=0.0):
        z = 0.90 + (0.075 - 0.90) * v
        a0 = opening(z)
        a = a0 + (TAU - 2 * a0) * u
        k = max(0.0, (v - 0.42) / 0.58)
        back = max(0.0, -math.cos(a))
        return on(a, z, 0.030 + 0.012 * k * math.cos(a * 9) + more, 0.070 + 0.090 * back ** 1.5)
    o = outside(sheet("robe", coat, 46, 11, black), (0, 1, 0))
    border = [coat(0, v) for v in np.linspace(0.05, 1, 15)] + [coat(u, 1) for u in np.linspace(0, 1, 51)[1:]] + [coat(1, v) for v in np.linspace(1, 0.05, 15)[1:]]
    p.add("Body", o, tube("edge", border, 0.0115, edge, 4, 1))


def boa(p):
    """The collar of black feathers: a point on the chest, over the shoulders and round the back."""
    dark, mid, violet = material("boa", "#2a2731", 1.0), material("boa_light", "#47424f", 1.0), material("boa_violet", "#4d3a6e", 1.0)

    def height(a):
        b = min(abs(a), 1.0)
        return -(0.795 + 0.150 * b ** 1.1)

    def place(a, down, out):
        return faces.skin(p, a, -down, out)
    p.add("Body", *(fringe(place, lambda a, more=more: height(a) + more, long, out, teeth, mat, seed + 5, steps=2)
                    for seed, (more, long, out, teeth, mat) in enumerate(((0.052, 0.150, 0.080, 24, violet), (0.022, 0.150, 0.098, 23, dark), (-0.022, 0.125, 0.092, 21, mid)))))


def gloves(p):
    """Long black gloves; the tips glow violet with magic."""
    glove, tip, hem = material("glove", "#2a2732", 0.28), glow(material("glove_tip", "#7a4cc0", 0.35), "#8a55e0", 0.15), material("robe_edge", "#544b66", 0.5)
    long = p.s["wing"]
    for side, tag in ((-1, "L"), (1, "R")):
        wing = p.parts["Wing" + tag]
        mesh = wing.data
        first = len(mesh.materials)
        mesh.materials.append(glove)
        mesh.materials.append(tip)
        for f in mesh.polygons:
            t = (0.05 - f.center.z) / long
            f.material_index = first + 1 if t > 0.88 else first if t > 0.44 else 0
        middle, turn = in_wing(p, tag, 0.45), 0.50 * side
        ring = []
        for t in np.linspace(0, TAU, 20, endpoint=False):
            x, y = math.cos(t) * 0.050, math.sin(t) * p.s["wing_wide"] * 0.985
            ring.append(middle + np.array((x * math.cos(turn) - y * math.sin(turn), x * math.sin(turn) + y * math.cos(turn), 0.004 * math.sin(t))))
        join(wing, [tube("cuff", ring, 0.0125, hem, 4, 1, closed=True)])
    thumb(p, "L", tip)


def flame_shape(high, wide, sway, spin=0.0):
    """A drop of fire: round below, a curling tip."""
    def point(u, v):
        a = TAU * u
        z = -wide + (high + wide) * v ** 1.15
        w = math.sqrt(max(0.0, wide * wide - z * z)) if z < 0.45 * wide else 0.893 * wide * max(0.0, 1 - (z - 0.45 * wide) / (high - 0.45 * wide)) ** 1.35
        w = max(w, 0.0015)
        x = sway * math.sin(max(0.0, z / high) * 5.6) * max(0.0, z / high) ** 0.8
        q = np.array((x + math.cos(a) * w, math.sin(a) * w * 0.90, z))
        return np.array((q[0] * math.cos(spin) - q[1] * math.sin(spin), q[0] * math.sin(spin) + q[1] * math.cos(spin), q[2]))
    return point


def magic_flame(p):
    """Hovers over her wing: a clear violet flame, a lilac one inside and a white heart."""
    veil = glow(material("magic", "#9445f2", 0.3), "#8a3cf0", 0.8)
    veil.blend_method = "BLEND"
    veil.use_backface_culling = True
    veil.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.62
    inner, core = glow(material("magic_inner", "#d79bff", 0.3), "#cf8dff", 0.8), glow(material("magic_core", "#fff4ff", 0.3), "#fff0ff", 0.9)
    at = in_wing(p, "L", 0.90) + np.array((0, 0.0, 0))
    ball = p.hold("Magic", "L", at, [blob("heart", (0.047, 0.047, 0.047), (0, -0.030, 0.150), core, around=12, rings=8)])
    p.parts["HoldMagic"] = ball
    pivot = (0, 0, 0.150)
    p.flame("Magic", "HoldMagic", pivot, [
        sheet("veil", flame_shape(0.300, 0.098, 0.040), 14, 14, veil, closed=True, caps=True),
        sheet("inner", flame_shape(0.185, 0.066, 0.026), 12, 10, inner, closed=True, caps=True),
        blob("spark", (0.013, 0.011, 0.026), (0.082, 0, 0.175), inner, rot=(0, 0.3, 0), around=6, rings=5), blob("spark", (0.011, 0.010, 0.022), (-0.078, 0, 0.225), inner, rot=(0, -0.3, 0), around=6, rings=5),
        blob("spark", (0.009, 0.009, 0.020), (0.045, 0, 0.330), inner, around=6, rings=5)])


def moon(p):
    silver = material("silver", "#d9dbe8", 0.18)

    def at(a):
        return faces.skin(p, a, 0.925 + 0.105 * (abs(a) / 1.15) ** 1.35, 0.012)
    line = [at(a) for a in np.linspace(-1.15, 1.15, 37)]
    p.add("Body", tube("chain", line[::2], 0.0055, silver, 5, 1))
    for q in line[1::2]:
        p.add("Body", blob("bead", (0.0115, 0.0115, 0.0115), q, silver, around=5, rings=4))
    top = at(0) + (0, -0.010, -0.008)
    t = np.linspace(0.60, TAU - 0.60, 15)  # opens to her left, like the moon that grows
    path = [(0.040 * math.cos(k) - 0.004, -0.004, -0.054 + 0.044 * math.sin(k)) for k in t]
    p.sway("Moon", "Body", top, [tube("moon", path, [0.002 + 0.0150 * math.sin(math.pi * i / 14) ** 0.8 for i in range(15)], silver, 7, 1, up=(0, 1, 0)), tube("loop", [(0, 0, 0.004), (0, -0.003, -0.012)], 0.0065, silver, 6, 1)])


def waves(p, side, tag, ways):
    """Big wavy locks beside the face; way = ((angle, distance, height), ...), half width, thickness, part of the picture."""
    root = p.at("Head", 0.98 * side, 0.70, 0.0)
    p.sway("Hair" + tag, "Head", root, [strand(root, *zip(*[(a, r, z) for a, r, z in path]), wide, thick, side, tone) for path, wide, thick, tone in ways])


def raven_hair(p):
    """High and swept to both sides from a parting on her left, big waves over the shoulders and down to the middle of the back."""
    hair_paint("#2f2c3a", "#1e1b26", "#2a2238", "#443a60", "#7560ad")
    part = 0.34

    def edge(a):
        b = abs(a)
        front = 0.880 - 0.110 * smooth_step(abs(a - part) / 0.62)
        return front + (0.13 - front) * smooth_step((b - 0.64) / 0.36)

    def out(a, k):
        return 0.036 + 0.072 * smooth_step(k * 1.7) + 0.030 * max(0.0, -math.cos(a)) * math.sin(math.pi * k) + 0.007 * math.cos(a * 13) * (1 - k) - 0.034 * max(0.0, 1 - abs(a - part) / 0.20) * k ** 1.2
    crown(p, edge, out)
    # the high waves over the forehead: up from the parting, over, and down along the cheeks
    for path, thick, tone in (
            (((0.36, 0.915, 0.030, 0.060), (0.20, 0.955, 0.105, 0.095), (-0.14, 0.945, 0.150, 0.115), (-0.52, 0.875, 0.140, 0.112), (-0.82, 0.740, 0.104, 0.096), (-0.95, 0.565, 0.084, 0.080), (-0.93, 0.400, 0.096, 0.062)), 0.052, (0.10, 0.34)),
            (((0.12, 0.985, 0.060, 0.060), (-0.40, 0.955, 0.120, 0.105), (-0.86, 0.850, 0.128, 0.115), (-1.14, 0.700, 0.105, 0.105), (-1.28, 0.530, 0.092, 0.090), (-1.30, 0.370, 0.104, 0.060)), 0.046, (0.40, 0.64)),
            (((0.36, 0.915, 0.030, 0.050), (0.48, 0.940, 0.092, 0.078), (0.68, 0.880, 0.112, 0.090), (0.86, 0.740, 0.094, 0.084), (0.93, 0.550, 0.080, 0.074), (0.93, 0.400, 0.096, 0.060)), 0.048, (0.16, 0.36)),
            (((0.30, 0.985, 0.060, 0.055), (0.72, 0.930, 0.115, 0.098), (1.02, 0.810, 0.120, 0.105), (1.22, 0.650, 0.098, 0.095), (1.30, 0.490, 0.092, 0.080), (1.30, 0.350, 0.104, 0.055)), 0.044, (0.44, 0.66))):
        swoosh(p, path, thick, tone)

    # the long hair lies on the body, so the head turns inside it
    lift = p.s["head_z"] - p.body_z
    pivot = np.array((0, 0.27, lift + 0.14))
    locks = 7

    def curtain(u, v):
        x = 2 * u - 1
        wave = (1 - abs(2 * (locks * u % 1.0) - 1)) ** 0.7
        low = -0.600 - 0.150 * (1 - abs(x) ** 1.8) - 0.075 * wave + 0.020 * math.sin(u * 23)
        z = 0.19 + (low - 0.19) * v
        swing = math.sin(z * 14.5 + 1.3)  # the whole hair goes out and in
        half = 1.62 - 0.30 * smooth_step((-0.10 - z) / 0.50)
        a = math.pi + x * half + 0.060 * math.sin(z * 14.5 + 2.0 * abs(x)) * smooth_step(v * 1.5) * (1 if x > 0 else -1)
        r = np.interp(z, (-0.82, -0.66, -0.52, -0.38, -0.20, 0.0, 0.10, 0.20), (0.460, 0.485, 0.515, 0.520, 0.495, 0.458, 0.420, 0.330))
        r += 0.026 * wave * smooth_step(v * 1.6) + 0.032 * swing * smooth_step(v * 1.5) + 0.075 * smooth_step((v - 0.86) / 0.14)
        r -= 0.030 * max(0.0, (abs(x) - 0.80) / 0.20) ** 2
        return np.array((r * math.sin(a), -r * math.cos(a) * 0.95 + 0.012, z + lift)) - pivot
    across, along = 49, 17
    cloth = hair_uv(sheet("curtain", curtain, across, along, hair()), across, along, False, u=(0.75, 1.25), v=(0.80, 0.0))
    p.sway("CapeHair", "Body", pivot, [outside(cloth, (0, 1, 0))])
    # over the shoulders: out, in, and a curl that turns up at the end
    for side, tag in ((-1, "L"), (1, "R")):
        waves(p, side, tag, (
            (((0.98, 0.400, 0.16), (1.03, 0.482, 0.02), (1.10, 0.466, -0.13), (1.18, 0.505, -0.24), (1.26, 0.580, -0.315), (1.33, 0.640, -0.335), (1.40, 0.690, -0.300)), 0.092, 0.046, (0.08, 0.34)),
            (((1.22, 0.400, 0.17), (1.30, 0.505, 0.00), (1.40, 0.484, -0.17), (1.44, 0.535, -0.31), (1.48, 0.600, -0.41), (1.54, 0.660, -0.470), (1.62, 0.740, -0.445)), 0.112, 0.050, (0.36, 0.64))))


def portal(size):
    """A swirl of violet light that lies on the ground, round (0, 0, 0); a thick rim hides what is in it."""
    deep, ring_, light = glow(material("portal", "#3a1a78", 0.5), "#3b1690", 0.5), glow(material("portal_ring", "#9a4df5", 0.4), "#9a4df5", 0.9), glow(material("portal_light", "#e7c4ff", 0.4), "#e2b8ff", 1.0)
    things = [sheet("deep", lambda u, v: (math.sin(TAU * u) * 0.50 * max(v, 0.01), math.cos(TAU * u) * 0.50 * max(v, 0.01), 0.150 - 0.02 * v), 28, 3, deep, closed=True, both=True),
              tube("rim", [(math.sin(t) * 0.52, math.cos(t) * 0.52, 0.075) for t in np.linspace(0, TAU, 28, endpoint=False)], 0.085, ring_, 8, 1, closed=True)]
    for arm in range(5 if size > 1 else 0):  # a spiral like in a cup of cocoa
        line = [(math.sin(TAU * arm / 5 + k * 2.6) * (0.06 + 0.45 * k), math.cos(TAU * arm / 5 + k * 2.6) * (0.06 + 0.45 * k), 0.162) for k in np.linspace(0, 1, 12)]
        things.append(tube("arm", line, [0.010 + 0.020 * math.sin(math.pi * i / 11) for i in range(12)], light if arm % 2 else ring_, 5, 1, wide=1.5))
    return moved(things, Matrix.Diagonal((size, size, 1.0, 1.0)))


def gocha(p):
    lady_eyes(p, "#a673ea", 0.16, "#8b6cc4", 0.16, 0.95, 1.15, 0.26)
    smile(p, 0.07)
    dark_wings(p)
    gown(p)
    boa(p)
    gloves(p)
    moon(p)
    raven_hair(p)
    magic_flame(p)
    # the portal lies on the ground: it hangs on a foot, because a foot can stay there while everything else sinks into it
    foot = p.parts["FootL"]
    away = -np.array(foot.location)
    t = -foot.rotation_euler.z
    pivot = np.array((away[0] * math.cos(t) - away[1] * math.sin(t), away[0] * math.sin(t) + away[1] * math.cos(t), away[2] + 0.004))
    for state, size in (("1", 0.55), ("2", 1.12)):
        swirl = p.spin("Prop%sPortal" % state, "FootL", pivot, portal(size))
        swirl.scale = (0.001, 0.001, 0.001)


# --- kacha: the kitchen is where she is ---

TEAL, CREAM = "#4c9a9b", "#fbefd9"


def bob_hair(p):
    """A full round bob: a thick fringe swept from the parting on her left, wide at the cheeks, all tips flick outwards."""
    hair_paint("#e8b552", "#c98a2e", "#cf9236", "#f6d17c", "#fff0b8")
    part = 0.42

    def edge(a):
        d = a - part
        front = 0.850 - (0.180 * smooth_step(-d / 0.80) if d < 0 else 0.130 * smooth_step(d / 0.42))
        return front + (0.17 - front) * smooth_step((abs(a) - 0.80) / 0.34)

    def out(a, k):
        d = a - part
        return 0.036 + 0.070 * smooth_step(k * 1.7) + 0.045 * max(0.0, -math.cos(a) + 0.2) * math.sin(math.pi * k) + 0.007 * math.cos(a * 13) * (1 - k) - 0.030 * max(0.0, 1 - abs(d) / 0.18) * k ** 1.2
    crown(p, edge, out)
    locks = 9

    def bob(u, v):
        x = 2 * u - 1
        wave = (1 - abs(2 * (locks * u % 1.0) - 1)) ** 0.7
        low = -0.225 - 0.040 * wave + 0.012 * math.sin(u * 19)
        z = 0.20 + (low - 0.20) * v
        a = math.pi + x * (2.06 - 0.10 * smooth_step(v))
        r = float(np.interp(z, (-0.29, -0.20, -0.12, -0.03, 0.06, 0.14, 0.20), (0.470, 0.490, 0.522, 0.528, 0.500, 0.455, 0.390)))
        r += 0.022 * wave * smooth_step(v * 1.8) - 0.040 * max(0.0, (abs(x) - 0.86) / 0.14) ** 2
        flick = smooth_step((v - 0.80) / 0.20)
        return np.array(((r + 0.075 * flick * (0.4 + 0.6 * wave)) * math.sin(a), -(r + 0.075 * flick * (0.4 + 0.6 * wave)) * math.cos(a) * 0.95 + 0.008, z + 0.030 * flick * wave))
    across, along = 54, 12
    p.add("Head", outside(hair_uv(sheet("bob", bob, across, along, hair()), across, along, False, u=(0.70, 1.30), v=(0.93, 0.0)), (0, 1, 0)))
    for path, thick, tone in (
            (((0.44, 0.910, 0.030, 0.055), (0.26, 0.940, 0.100, 0.092), (-0.08, 0.905, 0.135, 0.118), (-0.44, 0.825, 0.130, 0.116), (-0.76, 0.715, 0.110, 0.100), (-0.98, 0.610, 0.100, 0.082), (-1.16, 0.560, 0.135, 0.055)), 0.054, (0.10, 0.34)),
            (((0.22, 0.985, 0.060, 0.060), (-0.36, 0.955, 0.115, 0.108), (-0.86, 0.850, 0.130, 0.120), (-1.16, 0.700, 0.128, 0.112), (-1.32, 0.550, 0.132, 0.090), (-1.42, 0.450, 0.165, 0.055)), 0.048, (0.40, 0.64)),
            (((0.44, 0.910, 0.030, 0.050), (0.58, 0.915, 0.088, 0.076), (0.78, 0.820, 0.108, 0.088), (0.95, 0.685, 0.104, 0.080), (1.06, 0.590, 0.108, 0.064), (1.18, 0.550, 0.140, 0.045)), 0.048, (0.16, 0.36)),
            (((0.40, 0.985, 0.060, 0.055), (0.80, 0.920, 0.112, 0.098), (1.08, 0.800, 0.128, 0.108), (1.26, 0.650, 0.128, 0.098), (1.38, 0.520, 0.135, 0.078), (1.46, 0.430, 0.165, 0.050)), 0.044, (0.44, 0.66))):
        swoosh(p, path, thick, tone)
    for side, tag in ((-1, "L"), (1, "R")):
        waves(p, side, tag, (
            (((0.98, 0.440, 0.10), (1.04, 0.485, 0.02), (1.09, 0.492, -0.08), (1.12, 0.505, -0.16), (1.18, 0.560, -0.205), (1.26, 0.640, -0.190)), 0.082, 0.042, (0.08, 0.34)),
            (((1.24, 0.440, 0.10), (1.32, 0.505, 0.01), (1.40, 0.520, -0.10), (1.44, 0.535, -0.19), (1.50, 0.600, -0.240), (1.59, 0.685, -0.220)), 0.098, 0.044, (0.36, 0.64))))


def cook_apron(p):
    cloth, seam, red = material("apron", "#f5e6c6", 0.9), material("apron_edge", "#dcc496", 0.9), material("heart", "#dd4a45", 0.6)
    thread = material("stitch", "#b08e5e", 0.9)
    top, hem, waist = 0.735, 0.190, 0.485

    def place(a, z, out=0.016):
        """The cloth lies on the chest and hangs straight down from the widest place of the belly."""
        q = faces.skin(p, a, z)
        far = math.hypot(q[0], q[1])
        if z < waist:
            far = max(math.hypot(*faces.skin(p, a, h)[:2]) for h in np.linspace(z, waist, 8))
        return np.array((math.sin(a) * (far + out), -math.cos(a) * (far + out), z - p.body_z))

    def half(z):  # half of its width as an angle
        return float(np.interp(z, (hem, waist, 0.62, top), (0.98, 0.93, 0.73, 0.66)))

    def bib(u, v, out=0.016):
        x = u * 2 - 1
        z = hem + (top - hem) * v
        return place(half(z) * x, z + 0.022 * x * x * (1 - v), out + 0.010 * (1 - v) ** 2 * math.cos(x * 9))
    p.add("Body", outside(sheet("apron", bib, 22, 14, cloth), (0, -1, 0)))
    border = [bib(0, v) for v in np.linspace(1, 0, 20)] + [bib(u, 0) for u in np.linspace(0, 1, 24)[1:-1]] + [bib(1, v) for v in np.linspace(0, 1, 20)] + [bib(u, 1) for u in np.linspace(1, 0, 14)[1:-1]]
    p.add("Body", tube("edge", border, 0.0085, seam, 5, 1, closed=True))

    def stitches(line, long=0.021, gap=0.017):
        line = np.array(line)
        way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
        at = lambda s: np.array([np.interp(s, way, line[:, k]) for k in range(3)])  # noqa: E731
        for i in range(int(way[-1] / (long + gap))):
            s = i * (long + gap) + gap
            if s + long < way[-1]:
                p.add("Body", tube("stitch", [at(s), at(s + long)], 0.0036, thread, 3, 1))
    b = 0.055
    stitches([bib(b, v, 0.018) for v in np.linspace(0.95, b, 24)] + [bib(u, b, 0.018) for u in np.linspace(b, 1 - b, 30)] + [bib(1 - b, v, 0.018) for v in np.linspace(b, 0.95, 24)]
             + [bib(u, 0.95, 0.018) for u in np.linspace(1 - b, b, 20)])

    def pocket(u, v, out=0.034):  # round at the bottom
        x = u * 2 - 1
        inside = 0.01 < v < 0.99 and abs(x) < 0.99
        return place(x * 0.415 * (1 - 0.24 * (1 - v) ** 3), 0.290 + 0.170 * v + 0.040 * x ** 4 * (1 - v), out if inside else 0.020)
    p.add("Body", sheet("pocket", pocket, 20, 8, cloth))
    rim = [pocket(0.0, v) for v in np.linspace(1, 0, 8)] + [pocket(u, 0.0) for u in np.linspace(0, 1, 18)[1:-1]] + [pocket(1.0, v) for v in np.linspace(0, 1, 8)]
    p.add("Body", tube("edge", rim + [pocket(u, 1.0) for u in np.linspace(1, 0, 12)[1:-1]], 0.0070, seam, 5, 1, closed=True))
    stitches([pocket(u, 0.84, 0.0345) for u in np.linspace(0.05, 0.95, 20)])
    stitches([pocket(0.07, v, 0.0345) for v in np.linspace(0.75, 0.3, 6)] + [pocket(u, 0.13, 0.0345) for u in np.linspace(0.14, 0.86, 18)] + [pocket(0.93, v, 0.0345) for v in np.linspace(0.3, 0.75, 6)])
    q = place(0.0, 0.600, 0.022)
    p.add("Body", heart(q, (0, -1, 0.08), (0, 0, 1), 0.064, 0.018, red, point=0.12))

    for side in (-1, 1):  # over the shoulders, together behind the neck
        path = [(side * a, z, o) for a, z, o in ((0.60, top - 0.012, 0.018), (0.66, 0.79, 0.016), (0.82, 0.850, 0.014), (1.20, 0.900, 0.016), (1.80, 0.920, 0.018), (2.50, 0.915, 0.018), (math.pi, 0.905, 0.018))]
        p.add("Body", ribbon_on(place, path, 0.020, 0.0075, cloth, 3))
    path = [(a, waist + 0.055 * math.sin((a - 0.9) / (TAU - 1.8) * math.pi) ** 0.8, 0.012) for a in np.linspace(0.90, TAU - 0.90, 14)]
    p.add("Body", ribbon_on(place, path, 0.021, 0.0085, cloth, 2))
    knot = place(math.pi, waist + 0.055, 0.026)
    parts = [blob("bow", (0.028, 0.024, 0.028), (0, 0, 0), cloth)]
    for side in (-1, 1):
        loop = [np.array((side * x, 0.012 + y, z)) for x, y, z in ((0.0, 0, 0), (0.070, 0.030, 0.056), (0.140, 0.045, 0.050), (0.150, 0.040, -0.010), (0.080, 0.022, -0.020))]
        parts.append(tube("bow", loop, 0.0105, cloth, around=6, steps=3, wide=2.5, closed=True, up=(side * -0.35, 0.2, 1)))
        parts.append(tube("bow", [np.array((0, 0.010, 0)), np.array((side * 0.036, 0.034, -0.085)), np.array((side * 0.070, 0.054, -0.165))], [0.010, 0.013, 0.015], cloth, around=6, steps=3, wide=1.9, up=(0, 1, 0)))
    p.sway("Bow", "Body", knot, parts)


def ribbon_on(place, path, width, thick, mat, steps=5):
    """A flat strip that lies on the skin: path = (a, z, how far above it)."""
    line = curve(path, steps)
    at = [place(*q) for q in line]
    n = len(line) - 1

    def point(u, v):
        i = round(v * n)
        a = line[i][0]
        e = 0.01
        out = unit(np.cross(place(a + e, line[i][1]) - place(a - e, line[i][1]), place(a, line[i][1] + e) - place(a, line[i][1] - e)))
        side = unit(np.cross(at[min(i + 1, n)] - at[max(i - 1, 0)], out))
        t = TAU * u
        return at[i] + side * power(math.cos(t), 0.5) * width + out * math.sin(t) * thick
    return sheet("strap", point, 8, n, mat, closed=True, caps=True)


def frying_pan(size=1.0):
    """(0, 0, 0) = the middle of its handle; it stands upright and opens to the front."""
    iron, inside, light = material("pan", "#37393f", 0.32), material("pan_inside", "#5c5f67", 0.45), material("pan_rim", "#7d8088", 0.28)
    wood, end = material("wood", "#9a5a34", 0.6), material("wood_dark", "#6b3b20", 0.7)
    middle = np.array((0, 0.022, 0.385))
    front = (0, -1.0, 0)
    things = [turned("pan", middle, front, ((-0.045, 0.0), (-0.030, 0.004), (0.0, 0.050), (0.004, 0.056), (0.0, 0.060)), iron, (0.200, 0.200), around=30),
              turned("inside", middle, front, ((-0.008, 0.0595), (-0.042, 0.022), (-0.055, 0.0150), (-0.199, 0.0140)), inside, (0.200, 0.200), around=30),
              tube("rim", [middle + (math.sin(t) * 0.197, -0.058, math.cos(t) * 0.197) for t in np.linspace(0, TAU, 30, endpoint=False)], 0.0085, light, 5, 1, closed=True, up=(0, 1, 0)),
              tube("groove", [middle + (math.sin(t) * 0.146, -0.0170, math.cos(t) * 0.146) for t in np.linspace(0, TAU, 20, endpoint=False)], 0.0035, light, 3, 1, closed=True, up=(0, 1, 0)),
              tube("neck", [middle + (0, -0.030, -0.185), (0, -0.004, 0.130), (0, 0, 0.085)], [0.030, 0.021, 0.020], iron, 9, 3, up=(0, 1, 0)),
              tube("handle", [(0, 0, 0.105), (0, 0, 0.09), (0, 0, 0.0), (0, 0, -0.12), (0, 0, -0.150)], [0.020, 0.0265, 0.025, 0.031, 0.020], wood, 10, 2, up=(0, 1, 0)),
              blob("hole", (0.011, 0.033, 0.015), (0, 0, -0.112), end, around=8, rings=6)]
    return moved(things, Matrix.Scale(size, 4))


def fried_egg(size, thick=1.0):
    """A sunny egg that lies flat round (0, 0, 0): also flies in the battle (tools/blender/battle_ladies.py)."""
    white, yolk, shine = material("egg_white", "#fffdf6", 0.25), glow(material("yolk", "#ffb21f", 0.15), "#ff9d10", 0.18), material("shine", "#ffffff", 0.2)
    brown = material("egg_edge", "#f3d9a4", 0.5)

    def edge(a):
        return 0.170 * (1 + 0.13 * math.sin(3 * a + 0.4) + 0.08 * math.sin(5 * a + 2.0) + 0.04 * math.sin(2 * a))

    def flat(u, v):
        a = TAU * u
        k, z = ((0.02, -0.010), (0.95, -0.012), (1.0, 0.002), (0.94, 0.016), (0.62, 0.021), (0.30, 0.026), (0.02, 0.028))[round(v * 6)]
        return (math.cos(a) * edge(a) * k, math.sin(a) * edge(a) * k, z * thick)
    things = [sheet("egg", flat, 34, 6, white, closed=True, caps=True), tube("edge", [(math.cos(a) * edge(a) * 0.99, math.sin(a) * edge(a) * 0.99, 0.001) for a in np.linspace(0, TAU, 34, endpoint=False)], 0.0085 * thick, brown, 5, 1, closed=True),
              blob("yolk", (0.076, 0.076, 0.052 * thick), (-0.012, 0.010, 0.028), yolk, around=16, rings=9), blob("shine", (0.018, 0.014, 0.007), (-0.040, 0.034, 0.028 + 0.040 * thick), shine, rot=(0.5, -0.5, 0), around=8, rings=5)]
    return moved(things, Matrix.Scale(size, 4))


def fried_egg_joined(size):
    parts = fried_egg(size)
    join(parts[0], parts[1:])
    return parts[0]


def lever(p, name, start, pivot, end):
    """An egg on an invisible lever: the channel "flame" (radians) throws it up. With a pivot it goes nearly straight up and comes back;
    with an end it flies in a bow and lies flat there."""
    turn = 0.0
    if pivot is None:
        flat = np.array((end[0] - start[0], end[1] - start[1], 0))
        far = np.linalg.norm(flat)
        way, rise = flat / far, end[2] - start[2]
        high = 0.55  # the middle of the circle is so far above the pan
        x = (far * far + rise * rise - 2 * high * rise) / (2 * far)
        pivot = start + way * x + (0, 0, high)
        turn = (math.atan2(-high, -x) % TAU) - math.atan2(rise - high, far - x)
        print("model lever %s: %.3f" % (name, turn))
    else:
        way = unit(pivot - start)
    axis = np.cross((0, 0, 1.0), way)
    egg = moved([fried_egg_joined(0.80)], Matrix.Translation(start - pivot) @ Matrix.Rotation(-turn, 4, axis))
    p.flap(name, "Body", pivot, axis, egg).scale = (0.001, 0.001, 0.001)


def kacha(p):
    lady_eyes(p, "#9a6236", 0.50, "#f0cdb0", 0.05, 0.75, 0.6, 0.44)
    smile(p, 0.14)
    dark_wings(p)
    hand(p, "L", 0.70)
    material("frame", "#8e2238", 0.22)
    daniel_glasses(p)
    bob_hair(p)
    cook_apron(p)
    at = in_wing(p, "L", 0.86) + np.array((0, -0.048, 0))
    lean = Matrix.Rotation(-0.16, 4, "Y")
    pan = p.hold("Prop0Pan", "L", at, moved(frying_pan(), lean))
    pan.name = "HoldProp0Pan"
    # the same pan held flat before her, for tricks: 1 = with an egg, 2 and 3 = the egg flies (on levers), 4 = the egg on her head
    level = Matrix.Translation((0.020, -0.030, 0)) @ Matrix.Rotation(math.pi + 0.60, 4, "Z") @ Matrix.Rotation(-math.pi / 2, 4, "X")
    props(p, "1234", "Flat", None, at, moved(frying_pan(), level), hold="L")
    props(p, "1", "Egg", None, at, moved([fried_egg_joined(0.80)], Matrix.Translation((0.237, -0.348, 0.006))), hold="L")
    pan_at = np.array((-0.287, -0.995, 0.276))  # where it is when she holds it so (scripts/world/tricks/ladies.gd), in the space of the body
    lever(p, "Prop2Egg", pan_at, pan_at + (1.1, 0, 0), None)
    lever(p, "Prop3Egg", pan_at, None, np.array((0.0, -0.050, p.s["head_z"] - p.body_z + 0.507)))
    props(p, "4", "Egg", "Head", (0, -0.050, 0.495), [fried_egg_joined(0.80)])
    thumb(p, "L")


SPECIES = {
    "domka": dict(body=(0.440, 0.500, 0.22), full=0.80, head=0.378, head_z=1.180, head_full=0.88, top=1.66, back=ROSE, belly=BLUSH, under="#fbcdd4", leg=ROSE, rim="#d96a8c", belly_edge=0.98,
                  eye=0.072, eye_at=(0.47, 0.535), iris="#43305e", beak=(0.112, 0.150, 0.068), beak_at=0.425, beak_color="#e8648a", jaw_color="#c94870",
                  foot=1.0, wing=0.60, wing_wide=0.130, wing_out=(0.80, 1.18), tail_long=0.20, neck=0.94,
                  shadow="#e98bbb", shadow_at=(0.485, 0.30, 0.20, 0.15), blush="#f78d9d", rosy=0.80, brow=(0.44, 0.565, 0.10, 0.01, 0.045), paint_body=rose_body, paint_head=lady_face, dress=domka),
    "gocha": dict(body=(0.312, 0.530, 0.08), full=0.84, head=0.366, head_z=1.300, top=1.77, back=COAL, belly=SNOW, under="#6a637e", leg=COAL, belly_edge=0.98,
                  eye=0.073, eye_at=(0.47, 0.520), iris="#5a2f96", beak=(0.096, 0.134, 0.065), beak_at=0.410, foot=0.98, wing=0.60, wing_wide=0.108, wing_out=(1.36, 0.62), tail_long=0.06, neck=0.92,
                  shadow="#8f72c6", shadow_at=(0.500, 0.27, 0.22, 0.17), blush="#f4b3c4", rosy=0.55, brow=(0.47, 0.545, 0.17, 0.060, 0.030), brow_thick=0.024, ink="#231f2c", wide_face=True,
                  paint_body=paint_front, paint_head=lady_face, dress=gocha),
    "kacha": dict(body=(0.462, 0.470, 0.18), full=0.76, head=0.388, head_z=1.095, top=1.58, back=TEAL, belly=CREAM, under="#f3e3c8", leg=TEAL, belly_edge=0.98,
                  eye=0.063, eye_at=(0.47, 0.525), iris="#4d2c1a", beak=(0.112, 0.155, 0.072), beak_at=0.420, foot=1.02, wing=0.60, wing_wide=0.138, wing_out=(1.20, 0.74), tail_long=0.24, neck=0.96,
                  shadow="#f6d8c2", shadow_at=(0.47, 0.30, 0.18, 0.12), blush="#f69a86", rosy=0.75, brow=(0.44, 0.535, 0.11, 0.0, 0.045), wide_face=True, paint_body=paint_front, paint_head=lady_face, dress=kacha),
}
