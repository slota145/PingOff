"""More animal friends of the snow and the sky: hare, reindeer, owl, snowbunny, yeti, mammoth, dragonet, ponycorn, cloud, firefly
(assets/models/pets/<name>.glb, references docs/references/things_pets_2.jpg and _3.jpg). The way of building is the one of
pets_land.py: smooth solids painted by vertex colours, moving parts as nodes with the pivot in the joint, paws that stay on the snow.
Run: tools/blender/build.sh "pets_land_2.py [hare owl ...]". Blender axes: Z up, everything looks towards -Y; L is +X."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pets_land as land  # noqa: E402
from pets_land import (Skin, ball, chain, color, cone, curve, enlarge, eyes, finish, halves, mix, oval, plain, seed, smooth, solid, tint,  # noqa: E402
                       tuft, turn_round, union)
from shapes import _object, blob, export, linear, material, reset, sheet, tube  # noqa: E402

FUR = SHINE = None
SIDES = ((1, "L"), (-1, "R"))


def coat(top, under, dark=0.8, sides=0.12):
    """The usual fur: a darker belly, a little darker sides."""
    top, under = color(top), color(under)
    return lambda p, n: mix(top, under, dark * smooth(0.0, 1.0, -n[:, 2]) + sides * smooth(0.3, 1.0, np.abs(n[:, 0])))


def trunk(shape, joint, radius, fur, front_box, back_box, triangles=(260, 240), cells=34):
    """The body in two halves that bend round the joint: Body (the root) and its child Rear. Returns both with their skins."""
    joint = np.array(joint, float)
    front, back = halves(shape, joint, radius)
    chest = solid("b", front, fur, triangles[0], FUR, *front_box, cells, shape)
    rear_paint = lambda p, n: fur(p + joint, n)  # noqa: E731
    rear = solid("r", lambda p: back(p + joint), rear_paint, triangles[1], FUR, np.array(back_box[0]) - joint, np.array(back_box[1]) - joint, cells, lambda p: shape(p + joint))
    return chest, rear, joint


def smile(skin, c, z, wide, ink, thick=0.0036, lip=0.020, nose=True):
    """The small w-shaped mouth under a nose."""
    out = []
    if nose:
        out.append(skin.line([c + q for q in ((0, 0, z + lip), (0, 0, z + lip / 2), (0, 0, z))], thick, ink, FUR, steps=2))
    for s in (1, -1):
        out.append(skin.line([c + q for q in ((0, 0, z), (s * wide * 0.32, 0, z - wide * 0.24), (s * wide * 0.70, 0, z - wide * 0.20), (s * wide, 0, z + wide * 0.12))], thick, ink, FUR, steps=2))
    return out


def grin(skin, c, z, wide, deep, ink, thick=0.004):
    """One long curved line."""
    return skin.line([c + (x * wide, 0, z - deep * (1 - x * x)) for x in np.linspace(-1, 1, 7)], thick, ink, FUR, steps=2)


def cheeks(skin, c, x, z, size, fur, code="#ffb5ae"):
    return [skin.patch(c + (s * x, 0, z), (0, 1, 0), oval(*size), code, fur, FUR, around=14, rings=3, curve=1.3) for s in (1, -1)]


def brows(skin, c, x, z, wide, code, thick=0.005):
    return [skin.line([c + q for q in ((s * (x - wide), 0, z), (s * x, 0, z + wide * 0.45), (s * (x + wide), 0, z))], thick, code, FUR, steps=3) for s in (1, -1)]


def leaf(at, n, way, long, wide, out, code):
    """A lock of fur of nine triangles: flat, pointed, its root under the skin; the light on it is half the light of the skin."""
    at, n, d = np.array(at, float), np.array(n, float), np.array(way, float)
    n, d = n / np.linalg.norm(n), d / np.linalg.norm(d)
    side = np.cross(d, n)
    side = side / np.linalg.norm(side)
    top = np.cross(side, d)
    verts, normals = [], []
    for middle, w in ((at - n * wide * 0.55 - d * long * 0.30, 0.80), (at + n * wide * 0.02 + d * long * 0.30, 0.82)):
        for x, y in ((-1, -0.25), (1, -0.25), (0, 0.62)):
            verts.append(tuple(middle + side * x * w * wide + top * y * w * wide))
            q = top * 0.55 + n * 0.6 + side * x * 0.75
            normals.append(tuple(q / np.linalg.norm(q)))
    verts.append(tuple(at + n * (wide * 0.1 + long * out * 0.6) + d * long))
    normals.append(tuple((top + n) / np.linalg.norm(top + n)))
    faces = [(0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5), (3, 4, 6), (4, 5, 6), (5, 3, 6)]
    o = _object("leaf", verts, faces, FUR)
    o.data.update()
    middle = np.mean(verts, axis=0)
    if sum(np.dot(np.array(q.normal), np.array(q.center) - middle) for q in o.data.polygons) < 0:
        o.data.flip_normals()
    o.data.use_auto_smooth = True
    o.data.normals_split_custom_set_from_vertices(normals)
    return plain(o, code)


def pelt(skin, centre, ways, long, wide, code, down=(0, 0, -1), out=0.45, far=1.0):
    """Flat locks of fur growing out of the surface, where the rays from outside towards the centre along these ways meet it."""
    parts = []
    for i, way in enumerate(ways):
        way = np.array(way, float) / np.linalg.norm(way)
        got = skin.hit(np.array(centre) + way * far, -way)
        if got is None:
            continue
        at, n = got[:2]
        d = np.array(down, float) - n * np.dot(down, n) + np.cross(n, (0, 0, 1)) * 0.22 * math.sin(i * 3.7 + len(ways))
        d = d / max(np.linalg.norm(d), 1e-6) if np.linalg.norm(d) > 0.05 else n
        k = 1 + 0.20 * math.sin(i * 2.4 + 1)
        long_, w = long * k, wide * (1 + 0.12 * math.sin(i * 1.7))
        parts.append(leaf(at, n, d, long_, w, out, code[(i * 7 // 3) % len(code)] if isinstance(code, (list, tuple)) else code))
    return parts


def ring(count, tilt, start=0.0, end=2 * math.pi):
    """Ways round the vertical axis (0 = the front), looking so much up."""
    full = abs(end - start) > 6.2
    return [(math.sin(a) * math.cos(tilt), -math.cos(a) * math.cos(tilt), math.sin(tilt)) for a in (start + (end - start) * i / (count if full else count - 1) for i in range(count))]


def gem(at, way, long, wide, light="#e8faff", deep="#7fc4ea", sides=5, mat=None, waist=0.45, turn=0.3):
    """An ice crystal with hard, differently coloured facets."""
    at, way = np.array(at, float), np.array(way, float) / np.linalg.norm(way)
    x = np.cross(way, (0.31, 0.9, 0.2))
    x /= np.linalg.norm(x)
    y = np.cross(way, x)
    rings = [[at + way * long * h + (x * math.cos(a) + y * math.sin(a)) * wide * w for a in (turn + 2 * math.pi * i / sides for i in range(sides))] for h, w in ((-0.15, 0.7), (waist, 1.0))]
    top = at + way * long
    verts, faces, paint = [], [], []

    def face(points, colors):
        faces.append(list(range(len(verts), len(verts) + len(points))))
        verts.extend(tuple(p) for p in points)
        paint.extend(colors)
    a, b = color(light), color(deep)
    for i in range(sides):
        k = (i + 1) % sides
        t = 0.5 + 0.5 * math.sin(i * 2.3 + long * 40)
        face([rings[0][i], rings[0][k], rings[1][k], rings[1][i]], [mix(a, b, 0.55 + 0.45 * t)] * 2 + [mix(a, b, 0.35 * t)] * 2)
        face([rings[1][i], rings[1][k], top], [mix(a, b, 0.55 * (1 - t))] * 2 + [a])
    o = _object("gem", verts, faces, mat or SHINE)
    middle = np.mean(rings[0] + rings[1], axis=0)
    if sum(np.dot(np.array(q.normal), np.array(q.center) - middle) for q in o.data.polygons) < 0:
        o.data.flip_normals()
    o.data.update()
    o.data.use_auto_smooth = True
    o.data.normals_split_custom_set([tuple(q.normal) for q in o.data.polygons for _ in q.loop_indices])
    return tint(o, np.array(paint))


def spots(skin, places, way, code, size, up=(0, 1, 0), around=7):
    return [skin.patch(at, way, oval(size * k, size * k * 1.15), code, code, FUR, up=up, around=around, rings=1, lift=0.003) for at, k in places]


def four_legs(x, front, back, top, low, thick, foot, fur, foot_paint=None, triangles=(90, 100), haunch=1.0, lines=None, line_code="#8d8d99", split=0.35):
    """LegFL.. from the hips down and PawFL.. on the snow. thick = radii at the top, in the middle, at the paw; foot = radii of the paw."""
    foot_paint = foot_paint or fur
    for s, side in SIDES:
        for end, y in (("F", front), ("B", back)):
            k = haunch if end == "B" else 1.0
            long = top - low
            f = union([chain([(0, 0, 0), (0, 0, -long * 0.5), (0, 0, -long)], [thick[0] * k, thick[1], thick[2]], 0.02), ball((0, 0, 0.01), (thick[0] * k, thick[0] * 1.15 * k, thick[0] * 1.2 * k))], 0.03)
            box = thick[0] * 1.6 * k
            finish("Leg%s%s" % (end, side), [solid("l", f, fur, triangles[0], FUR, (-box, -box, -long - thick[2] * 1.5), (box, box, box), 34)], (s * x, y, top))
            g = union([ball((0, -foot[1] * 0.25, -low + foot[2]), foot), ball((0, 0, 0.004), thick[2] * 0.95)], 0.015)
            box = max(foot) * 1.4
            paw = solid("p", g, foot_paint, triangles[1], FUR, (-box, -box * 1.4, -low - 0.01), (box, box, thick[2] * 1.5), 26)
            ps = Skin(paw)
            marks = [ps.line([(q, 0, -low + foot[2] * 1.45), (q * 1.1, 0, -low + foot[2] * 0.9), (q * 1.1, 0, -low + foot[2] * 0.35)], foot[0] * 0.065, line_code, FUR, steps=1) for q in ((-foot[0] * split, foot[0] * split) if lines is None else lines)]
            finish("Paw%s%s" % (end, side), [paw] + marks, (s * x, y, low))


# --- the animals ---

def hare():
    fur = coat("#fbfaf7", "#c3c5d2", 0.8, 0.10)
    shape = union([ball((0, -0.050, 0.135), (0.084, 0.092, 0.088)), ball((0, 0.075, 0.128), (0.102, 0.112, 0.112)),
                   ball((0.066, 0.085, 0.088), (0.046, 0.080, 0.074)), ball((-0.066, 0.085, 0.088), (0.046, 0.080, 0.074))], 0.035)
    chest, rear, joint = trunk(shape, (0, 0.012, 0.132), 0.086, fur, ((-0.12, -0.17, 0.01), (0.12, 0.12, 0.27)), ((-0.14, -0.05, 0.0), (0.14, 0.21, 0.27)), (240, 380), 34)
    skin = Skin(chest)
    bib = pelt(skin, (0, -0.05, 0.15), ring(7, 0.25, -1.0, 1.0) + ring(6, -0.15, -0.8, 0.8), 0.040, 0.020, "#ffffff", out=0.35)
    root = finish("Body", [chest] + bib)
    back = finish("Rear", [rear], joint, root)
    tail = solid("t", union([ball((0, 0.030, 0.010), 0.043), ball((0, 0.050, 0.030), 0.030)], 0.02), coat("#ffffff", "#d3d6e2"), 90, FUR, (-0.06, -0.03, -0.05), (0.06, 0.10, 0.08), 20)
    finish("Tail", [tail] + pelt(Skin(tail), (0, 0.035, 0.012), [(1, 0.6, 0.2), (-1, 0.6, 0.2), (0.5, 1, 0.8), (-0.5, 1, 0.8), (0, 1, -0.3)], 0.020, 0.024, "#ffffff", down=(0, 0.6, 0.4), out=0.5), np.array((0, 0.170, 0.150)) - joint, back)
    four_legs(0.052, -0.085, 0.075, 0.105, 0.024, (0.036, 0.030, 0.027), (0.032, 0.042, 0.024), fur, None, (60, 84), 1.05, line_code="#a9a6ae")
    import bpy
    for _s, side in SIDES:  # the long hind feet
        o = bpy.data.objects["PawB" + side]
        for v in o.data.vertices:
            v.co.y = v.co.y * 1.55 - 0.012
            v.co.x *= 1.1
    neck = np.array((0, -0.075, 0.205))
    c = np.array((0, -0.108, 0.298)) - neck
    face = union([ball(c, (0.138, 0.122, 0.120)), ball(c + (0.052, -0.035, -0.045), (0.088, 0.086, 0.068)), ball(c + (-0.052, -0.035, -0.045), (0.088, 0.086, 0.068)), ball(c + (0, -0.108, -0.038), (0.044, 0.028, 0.032))], 0.03)
    head = solid("Head", face, fur, 560, FUR, (-0.18, -0.2, -0.08), (0.18, 0.12, 0.25), 42)
    skin = Skin(head)
    parts = [head, tint(blob("nose", (0.017, 0.011, 0.012), c + (0, -0.137, -0.020), SHINE, around=10, rings=6), color("#f58c98"))]
    parts += smile(skin, c, -0.052, 0.034, "#8b5a55", 0.0032, 0.020)
    parts += cheeks(skin, c, 0.094, -0.040, (0.029, 0.020), fur)
    parts += brows(skin, c, 0.054, 0.052, 0.011, "#cfccd2", 0.0036)
    for s in (1, -1):
        for k in range(3):
            q = c + (s * 0.098, -0.078, -0.034 - 0.010 * k)
            parts.append(plain(tube("whisker", [q, q + (s * 0.035, 0.0, 0.006 - 0.010 * k), q + (s * 0.068, 0.012, 0.002 - 0.019 * k)], [0.0024, 0.0020, 0.0009], FUR, around=3, steps=1), "#8d8790"))
    parts += [tuft(c + (x, -0.040, 0.108), (dx, -0.15, 1), 0.030, 0.014, "#ffffff", bend=(0.008, 0, -0.003)) for x, dx in ((-0.018, -0.5), (0.0, 0.1), (0.018, 0.6))]
    node = finish("Head", parts, neck, root)
    for s, side in SIDES:
        ear_f = chain([(0, 0, -0.02), (s * 0.010, 0, 0.055), (s * 0.026, 0.004, 0.120), (s * 0.038, 0.008, 0.165)], [0.029, 0.041, 0.037, 0.016], 0.02, ((0, 1, 0), 0.42))
        ear = solid("e", ear_f, coat("#fbfaf7", "#e2e1e8", 0.4), 220, FUR, (-0.09, -0.04, -0.05), (0.09, 0.05, 0.2), 36)
        inner = Skin(ear).patch((s * 0.017, 0, 0.080), (0, 1, 0), lambda a, s=s: (0.024 * math.cos(a) + s * 0.012 * math.sin(a), 0.068 * math.sin(a)), "#f28d95", "#fbc6c6", FUR, around=16, rings=3, lift=0.0055)
        finish("Ear" + side, [ear, inner], c + (s * 0.058, 0.012, 0.098), node)
    eyes(skin, node, 0.070, c[2] + 0.004, 0.0265, 0.034, "#241310", "#85503c", white=0.06)
    turn_round(root, joint)


def reindeer():
    brown, shade, cream = color("#c07c46"), color("#8f5630"), color("#f6e2c0")

    def fur(p, n):
        return mix(brown, shade, 0.8 * smooth(0.0, 1.0, -n[:, 2]) + 0.14 * smooth(0.3, 1.0, np.abs(n[:, 0])))

    def body_fur(p, n):
        belly = np.maximum(smooth(-0.45, -0.75, n[:, 2]), smooth(-0.62, -0.80, n[:, 1]) * smooth(0.10, -0.05, p[:, 1]) * smooth(0.50, 0.44, p[:, 2]))
        return mix(fur(p, n), cream, belly)
    shape = union([ball((0, -0.105, 0.375), (0.122, 0.128, 0.138)), ball((0, 0.03, 0.365), (0.112, 0.20, 0.112)), ball((0, 0.145, 0.375), (0.128, 0.125, 0.128))], 0.06)
    chest, rear, joint = trunk(shape, (0, 0.03, 0.367), 0.117, body_fur, ((-0.16, -0.26, 0.2), (0.16, 0.18, 0.55)), ((-0.16, -0.05, 0.2), (0.16, 0.30, 0.55)), (260, 250), 32)
    skin = Skin(chest)
    bib = pelt(skin, (0, -0.10, 0.40), ring(7, 0.15, -0.95, 0.95) + ring(5, -0.25, -0.75, 0.75) + ring(3, -0.55, -0.4, 0.4), 0.070, 0.038, "#f8e8ca", out=0.35)
    root = finish("Body", [chest] + bib)
    rs = Skin(rear)
    dots = []
    for s in (1, -1):
        places = [((s * 0.05, y, z), k) for y, z, k in ((0.03, 0.055, 1.0), (0.075, 0.085, 0.8), (0.105, 0.045, 1.05), (0.150, 0.075, 0.75), (0.065, 0.015, 0.75), (0.165, 0.030, 0.8), (0.125, 0.003, 0.7))]
        dots += spots(rs, places, (-s, 0, -0.55), "#f6dcb2", 0.0125)
    back = finish("Rear", [rear] + dots, joint, root)
    tail_f = curve([(0, -0.02, -0.01), (0, 0.035, 0.030), (0, 0.055, 0.085), (0, 0.045, 0.135)], [0.026, 0.038, 0.034, 0.005])
    tail = solid("t", tail_f, lambda p, n: mix(fur(p, n), cream, smooth(0.2, 0.7, n[:, 1])), 120, FUR, (-0.05, -0.06, -0.06), (0.05, 0.12, 0.15), 26)
    finish("Tail", [tail] + [tuft((x, 0.048, 0.105), (x * 9, 0.5, 1), 0.040, 0.018, "#c98a54") for x in (-0.014, 0.014)], np.array((0, 0.250, 0.425)) - joint, back)

    def hoof(p, n):
        return mix(color("#5a3a2a"), color("#33211a"), smooth(0.2, 1.0, -n[:, 2]))
    four_legs(0.068, -0.120, 0.150, 0.300, 0.042, (0.054, 0.038, 0.033), (0.039, 0.046, 0.034), fur, hoof, (84, 90), 1.18, lines=(0.0,), line_code="#1d120e")
    neck = np.array((0, -0.150, 0.470))
    c = np.array((0, -0.195, 0.605)) - neck
    snout = c + np.array((0, -0.135, -0.066))
    face = union([ball(c, (0.172, 0.155, 0.160)), ball(c + (0, -0.03, -0.055), (0.150, 0.135, 0.100)), ball(snout, (0.078, 0.070, 0.055))], 0.05)

    def mask(p, n):
        q = p - c
        round_eye = np.minimum(np.hypot(q[:, 0] - 0.078, (q[:, 2] - 0.002) * 0.82), np.hypot(q[:, 0] + 0.078, (q[:, 2] - 0.002) * 0.82))
        near = smooth(0.066, 0.050, round_eye)
        low = smooth(-0.038, -0.054, q[:, 2] + 0.10 * np.abs(q[:, 0])) * smooth(0.150, 0.125, np.abs(q[:, 0]))
        return mix(fur(p, n), mix(cream, color("#dcbb8c"), 0.7 * smooth(0.4, 1.0, -n[:, 2])), np.maximum(near, low) * smooth(0.0, -0.06, q[:, 1]))
    head = solid("Head", face, mask, 760, FUR, (-0.22, -0.28, -0.10), (0.22, 0.16, 0.34), 44)
    skin = Skin(head)
    parts = [head, tint(blob("nose", (0.036, 0.024, 0.025), snout + (0, -0.064, 0.030), SHINE, around=14, rings=8), color("#4a2b22"))]
    parts.append(plain(blob("shine", (0.012, 0.004, 0.005), snout + (-0.008, -0.085, 0.042), SHINE, around=8, rings=5), "#a98275"))
    parts += smile(skin, snout, -0.020, 0.044, "#4a2b22", 0.0042, 0.026)
    parts += cheeks(skin, c, 0.122, -0.066, (0.034, 0.023), mask, "#f79f92")
    parts += brows(skin, c, 0.068, 0.088, 0.014, "#8a5230", 0.0048)
    parts += [skin.line([c + (x, 0, z), c + (x * 1.05, 0, z + 0.016)], 0.0036, "#d99b62", FUR, steps=1) for x, z in ((-0.022, 0.112), (0.0, 0.106), (0.022, 0.112), (-0.011, 0.128), (0.011, 0.128))]
    parts += [tuft(c + (x, -0.045, 0.148), (dx, -0.25, 1), long, 0.026, "#b06c39", bend=(0.018, -0.01, -0.006)) for x, dx, long in ((-0.022, -0.5, 0.050), (0.004, 0.2, 0.065), (0.026, 0.8, 0.045))]

    def horn(p, n):
        return mix(mix(color("#efdfbf"), color("#c2a67c"), smooth(0.14, -0.02, p[:, 2] - 0.0)), color("#b99c72"), 0.5 * smooth(0.2, 1.0, -n[:, 2]))
    for s in (1, -1):
        antler = union([curve([(0, 0, -0.02), (s * 0.030, 0.010, 0.050), (s * 0.052, 0.014, 0.120), (s * 0.040, 0.004, 0.190)], [0.022, 0.021, 0.021, 0.018]),
                        curve([(s * 0.032, 0.010, 0.055), (s * 0.000, 0.000, 0.090), (-s * 0.006, -0.004, 0.130)], [0.018, 0.017, 0.015]),
                        curve([(s * 0.050, 0.014, 0.105), (s * 0.085, 0.012, 0.130), (s * 0.098, 0.008, 0.165)], [0.016, 0.016, 0.014])], 0.018)
        o = solid("a", antler, horn, 200, FUR, (-0.13, -0.04, -0.05), (0.13, 0.05, 0.22), 44)
        o.data.transform(__import__("mathutils").Matrix.Translation(tuple(c + (s * 0.070, 0.012, 0.142))))
        parts.append(o)
    node = finish("Head", parts, neck, root)
    for s, side in SIDES:
        ear_f = chain([(-s * 0.02, 0, -0.008), (s * 0.055, 0, 0.022), (s * 0.115, 0, 0.045), (s * 0.155, 0, 0.062)], [0.026, 0.047, 0.036, 0.008], 0.02, ((0, 1, 0), 0.45))
        ear = solid("e", ear_f, fur, 150, FUR, (-0.18, -0.04, -0.07), (0.18, 0.04, 0.12), 38)
        k = 0.38
        inner = Skin(ear).patch((s * 0.074, 0, 0.028), (0, 1, 0), lambda a, s=s: (s * (0.062 * math.cos(a) * math.cos(k) - 0.026 * math.sin(a) * math.sin(k)), 0.062 * math.cos(a) * math.sin(k) + 0.026 * math.sin(a) * math.cos(k)), "#f3c6a8", "#f8e2c4", FUR, around=14, rings=2, lift=0.003)
        finish("Ear" + side, [ear, inner], c + (s * 0.150, 0.020, 0.080), node)
    eyes(skin, node, 0.078, c[2] + 0.004, 0.034, 0.042, "#1f0f0a", "#7c4a2e", white=0.06)
    enlarge(node, 1.08)
    turn_round(root, joint)


def owl():
    fur = coat("#fcfbf8", "#c9cad2", 0.8, 0.10)
    grey = "#a9a5a8"
    mid = np.array((0, 0, 0.225))
    shape = union([ball((0, -0.010, -0.020), (0.172, 0.150, 0.165)), ball((0, 0.0, 0.09), (0.150, 0.132, 0.12))], 0.06)
    body = solid("Body", shape, fur, 520, FUR, (-0.2, -0.2, -0.22), (0.2, 0.2, 0.24), 38)
    skin = Skin(body)
    parts = [body]

    def mark(at, way, wide, code=grey, skin=skin):
        """A little smile-shaped feather edge, darkest in the middle."""
        verts = []
        way = np.array(way, float) / np.linalg.norm(way)
        side = np.cross(way, (0, 0, 1))
        for x, up, low in ((-1, 0.55, 0.45), (-0.5, 0.05, -0.35), (0, -0.10, -0.62), (0.5, 0.05, -0.35), (1, 0.55, 0.45)):
            for z in (up, low):
                got = skin.hit(np.array(at) + side * x * wide + np.array((0, 0, z * wide)) - way * 0.4, way)
                if got is None:
                    return None
                verts.append(tuple(got[0] - way * 0.0035))
        o = _object("mark", verts, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(4)], FUR)
        if sum(np.dot(np.array(q.normal), way) for q in o.data.polygons) > 0:
            o.data.flip_normals()
        return plain(o, code)
    for z, count, off in ((0.072, 5, 0.0), (0.020, 6, 0.0), (-0.035, 5, 0.0), (-0.088, 4, 0.0)):
        for a in np.linspace(-0.92, 0.92, count):
            way = (-math.sin(a), math.cos(a), 0.0)
            parts.append(mark((0, 0, z + 0.012 * math.cos(a * 3)), way, 0.0165))
    for z, count in ((0.060, 4), (0.010, 5), (-0.045, 4)):
        for a in np.linspace(-0.6, 0.6, count):
            parts.append(mark((0, 0, z), (-math.sin(a), -math.cos(a), 0.0), 0.0165))
    root = finish("Body", [p for p in parts if p], mid)
    neck = np.array((0, 0, 0.150))
    c = np.array((0, 0, 0.105))
    face = union([ball(c, (0.182, 0.165, 0.150)), ball(c + (0, 0, -0.045), (0.172, 0.155, 0.095))], 0.05)

    def disc(p, n):
        q = p - c
        rim = np.minimum(np.hypot(q[:, 0] - 0.074, q[:, 2] + 0.004), np.hypot(q[:, 0] + 0.074, q[:, 2] + 0.004))
        line = smooth(0.076, 0.088, rim) * smooth(0.104, 0.092, rim) * smooth(-0.02, -0.07, q[:, 1]) * smooth(-0.03, 0.03, q[:, 2])
        return mix(fur(p, n), color("#d9d7dc"), 0.75 * line)
    head = solid("Head", face, disc, 620, FUR, (-0.22, -0.2, -0.09), (0.22, 0.2, 0.28), 42)
    skin2 = Skin(head)
    parts = [head]
    for z, count, wide in ((0.108, 5, 0.42), (0.128, 4, 0.30)):  # small dashes on the forehead
        for a in np.linspace(-wide, wide, count):
            for turn in (0.0, math.pi):
                y = -1 if turn == 0 else 1
                parts.append(skin2.patch(c + (a * 0.2, 0, z), (0, -y, 0), oval(0.0052, 0.011), grey, grey, FUR, around=6, rings=1, lift=0.003))
    parts += cheeks(skin2, c, 0.120, -0.062, (0.030, 0.020), disc, "#ffc0b4")
    beak = tint(tube("beak", [c + (0, -0.135, -0.006), c + (0, -0.178, -0.026), c + (0, -0.186, -0.056), c + (0, -0.172, -0.080)], [0.019, 0.022, 0.015, 0.002], SHINE, around=8, steps=2, up=(1, 0, 0)), color("#f3b033"))
    parts.append(beak)
    parts += [tuft(c + (s * x, -0.145, -0.012 + z), (s * dx, -0.5, dz), 0.026, 0.010, "#ffffff", around=3) for s in (1, -1) for x, z, dx, dz in ((0.014, 0.012, 0.5, 0.9), (0.020, -0.004, 1, -0.2), (0.010, 0.016, 0.15, 1))]
    parts += pelt(skin2, c, [(s, -0.1, z) for s in (1, -1) for z in (0.62, 0.36, 0.10, -0.16, -0.42)], 0.040, 0.034, "#f7f6f5", out=0.5)
    node = finish("Head", parts, neck, root)
    eyes(skin2, node, 0.074, c[2] + 0.002, 0.037, 0.041, "#15100e", "#4a3a30", white=0.0, deep=0.30, lean=0.9, shut="#5a4a44", rim=(("#ffc629", 1.32), ("#6d4a22", 1.50)))
    for s, side in SIDES:
        # folded it hangs along the body, the outer face is +-X; spread it turns round the shoulder
        wing_f = union([chain([(0, 0, 0), (s * 0.018, 0.012, -0.09), (s * 0.010, 0.045, -0.20)], [0.062, 0.088, 0.040], 0.03, ((1, 0, 0), 0.36)),
                        cone((s * 0.016, 0.03, -0.10), (s * 0.006, 0.095, -0.235), 0.060, 0.016, ((1, 0, 0), 0.36))], 0.02)
        wing = solid("w", wing_f, coat("#f7f6f5", "#d5d5dc", 0.4), 250, FUR, (-0.07, -0.11, -0.28), (0.07, 0.15, 0.08), 40)
        ws = Skin(wing)
        marks = []
        for y, z in ((-0.030, -0.030), (0.020, -0.030), (-0.040, -0.075), (0.005, -0.080), (0.048, -0.080), (-0.018, -0.120), (0.030, -0.125), (0.075, -0.130), (0.030, -0.165), (0.068, -0.175)):
            for face_ in (1, -1):
                marks.append(mark((0, y, z), (-s * face_, 0, 0.0001), 0.0145, grey if face_ == 1 else "#c9c6ca", ws))
        feathers = [tuft((s * 0.008, y, z), (0, 0.45, -1), 0.060, 0.026, "#f1f0f1", around=4) for y, z in ((0.004, -0.195), (0.038, -0.210), (0.070, -0.218), (0.096, -0.200))]
        finish("Wing" + side, [wing] + [m for m in marks if m] + feathers, (s * 0.146, 0.000, 0.108), root)
        toes = [plain(chain_tube([(0, 0.004, 0.022), (x * 0.6, -0.030, 0.022), (x, -0.062, 0.012)], [0.014, 0.0145, 0.011]), "#f0ab2e") for x in (-0.030, 0.0, 0.030)]
        toes.append(plain(chain_tube([(0, 0.0, 0.020), (0, 0.040, 0.010)], [0.013, 0.009]), "#f0ab2e"))
        claws = [plain(tube("c", [(x, -0.060, 0.014), (x * 1.08, -0.078, 0.012), (x * 1.10, -0.086, 0.002)], [0.0085, 0.006, 0.001], SHINE, around=5, steps=1), "#3b3236") for x in (-0.030, 0.0, 0.030)]
        shank = plain(blob("s", (0.030, 0.030, 0.036), (0, 0.002, 0.048), FUR, around=8, rings=6), "#ecebee")
        finish("Foot" + side, [shank] + toes + claws, (s * 0.070, -0.010, 0.0))
    fan = [tuft((x, 0.0, 0), (x * 3.5, 1, -0.55), 0.115, 0.030, "#f1f0f2" if i % 2 else "#dddce1", around=4) for i, x in enumerate((-0.048, -0.024, 0.0, 0.024, 0.048))]
    finish("Tail", fan, (0, 0.120, -0.090), root)


def chain_tube(points, radii):
    return tube("t", points, radii, FUR, around=6, steps=2)


SNOW, COLD = "#fbfdff", "#a9cdec"


def snowbunny():
    fur = coat(SNOW, COLD, 0.85, 0.16)

    def lumpy(f, k=0.0035):
        return lambda p: f(p) + k * np.sin(p[:, 0] * 41 + 1) * np.sin(p[:, 1] * 37) * np.sin(p[:, 2] * 43 + 2)
    c = np.array((0, 0, 0.165))
    body = solid("Body", lumpy(ball((0, 0, 0), (0.155, 0.140, 0.142))), fur, 420, FUR, (-0.18, -0.17, -0.17), (0.18, 0.17, 0.17), 34)
    skin = Skin(body)
    parts = [body]
    for z in (0.052, -0.025):
        at = skin.hit((0, -0.5, z), (0, 1, 0))[0]
        parts.append(plain(blob("button", (0.018, 0.010, 0.018), at + (0, -0.003, 0), SHINE, around=10, rings=6), "#3a3d48"))
    finish("Body", parts, c)
    at = np.array((0, -0.012, 0.330))
    face = union([ball((0, 0, 0.025), (0.140, 0.126, 0.118)), ball((0.045, -0.02, -0.02), (0.090, 0.090, 0.075)), ball((-0.045, -0.02, -0.02), (0.090, 0.090, 0.075))], 0.04)
    head = solid("Head", lumpy(face, 0.002), fur, 480, FUR, (-0.17, -0.16, -0.12), (0.17, 0.15, 0.17), 36)
    skin = Skin(head)
    parts = [head]
    parts += smile(skin, np.zeros(3), -0.040, 0.030, "#5d7796", 0.0032, 0.016)
    parts += cheeks(skin, np.zeros(3), 0.092, -0.020, (0.028, 0.019), fur)
    nose = skin.hit((0, -0.5, 0.010), (0, 1, 0))[0]
    carrot = tube("carrot", [nose + (0, 0.015, 0), nose + (0.004, -0.030, 0.0), nose + (0.012, -0.075, -0.006), nose + (0.018, -0.098, -0.010)], [0.021, 0.0195, 0.010, 0.002], SHINE, around=9, steps=2, up=(0, 0, 1))
    parts.append(plain(carrot, "#f58a2a"))
    for y, r in ((-0.018, 0.0205), (-0.045, 0.0165)):  # rings of the carrot
        parts.append(plain(tube("r", [nose + (0.004 - y * 0.05 + r * math.cos(a), y, r * math.sin(a)) for a in np.linspace(0.5, 2.6, 5)], [0.001, 0.0022, 0.0022, 0.0022, 0.001], FUR, around=4, steps=1, up=(0, 1, 0)), "#d96a14"))
    node = finish("Head", parts, at)
    eyes(skin, node, 0.062, 0.036, 0.0225, 0.0245, "#23262f", "#4d5668", deep=0.5, shut="#3a4458")
    for s, side in SIDES:
        ear_f = chain([(0, 0, -0.02), (s * 0.012, 0, 0.050), (s * 0.026, 0, 0.100), (s * 0.034, 0, 0.130)], [0.029, 0.039, 0.036, 0.022], 0.02, ((0, 1, 0), 0.50))
        ear = solid("e", ear_f, fur, 220, FUR, (-0.09, -0.04, -0.05), (0.09, 0.04, 0.17), 34)
        inner = Skin(ear).patch((s * 0.017, 0, 0.068), (0, 1, 0), lambda a, s=s: (0.0215 * math.cos(a) + s * 0.010 * math.sin(a), 0.054 * math.sin(a)), "#a5cbe6", "#c9e2f3", FUR, around=14, rings=3, lift=0.005)
        finish("Ear" + side, [ear, inner], np.array((s * 0.062, 0.010, 0.120)), node)
        arm = solid("a", union([cone((0, 0, 0), (-s * 0.022, -0.048, -0.052), 0.034, 0.040)], 0), fur, 110, FUR, (-0.09, -0.12, -0.12), (0.09, 0.05, 0.05), 24)
        finish("Arm" + side, [arm], (s * 0.118, -0.062, 0.212))
        finish("Foot" + side, [solid("f", ball((0, -0.018, 0.004), (0.054, 0.066, 0.040)), fur, 110, FUR, (-0.08, -0.1, -0.05), (0.08, 0.06, 0.06), 22)], (s * 0.085, -0.095, 0.036))
    finish("Tail", [solid("t", union([ball((0, 0.02, 0), 0.044), ball((0.012, 0.040, 0.024), 0.026), ball((-0.014, 0.044, 0.004), 0.027)], 0.015), fur, 110, FUR, (-0.07, -0.04, -0.06), (0.07, 0.09, 0.07), 24)], (0, 0.132, 0.120))


def yeti():
    fur = coat("#fdfeff", "#b4cde6", 0.85, 0.14)
    skin_blue = coat("#93c9ea", "#5f9fce", 0.8, 0.10)
    white = ["#ffffff", "#f1f7fd", "#e4eef9"]
    mid = np.array((0, 0, 0.400))
    shape = union([ball((0, 0, -0.045), (0.265, 0.205, 0.225)), ball((0, 0, 0.12), (0.225, 0.180, 0.180))], 0.08)
    body = solid("Body", shape, fur, 380, FUR, (-0.3, -0.25, -0.3), (0.3, 0.25, 0.34), 34)
    skin = Skin(body)
    tummy = skin.patch((0, 0, 0.000), (0, 1, 0), lambda a: (0.150 * math.cos(a), 0.135 * math.sin(a)), "#cfeaf7", "#b4dcf0", FUR, around=26, rings=4, lift=0.004)
    parts = [body, tummy]
    parts += pelt(skin, (0, 0, 0.0), ring(13, -0.78), 0.10, 0.062, white, out=0.25)
    parts += pelt(skin, (0, 0, 0.0), ring(9, -0.30, 1.05, 5.23), 0.11, 0.062, white, out=0.30)
    parts += pelt(skin, (0, 0, 0.05), ring(8, 0.30, 1.0, 5.28), 0.11, 0.060, white, out=0.30)
    # the tummy in a ring of locks
    for a in np.linspace(0, 2 * math.pi, 15)[:-1]:
        got = skin.hit((0.158 * math.cos(a), -0.6, 0.146 * math.sin(a)), (0, 1, 0))
        parts.append(leaf(got[0], got[1], (-0.5 * math.cos(a), -0.1, -0.55 - 0.45 * math.sin(a)), 0.062, 0.040, 0.4, white[int(a * 3) % 3]))
    root = finish("Body", parts, mid)
    neck = np.array((0, 0, 0.235))
    c = np.array((0, -0.015, 0.175))
    head = solid("Head", union([ball(c, (0.262, 0.222, 0.238)), ball(c + (0, 0.01, -0.07), (0.272, 0.215, 0.170))], 0.05), fur, 320, FUR, (-0.32, -0.3, -0.12), (0.32, 0.26, 0.46), 32)
    hs = Skin(head)
    face = solid("face", ball(c + (0, -0.095, -0.030), (0.222, 0.158, 0.192)), skin_blue, 340, FUR, c + (-0.25, -0.28, -0.25), c + (0.25, 0.08, 0.19), 34)
    fs = Skin(face)
    parts = [head, face]
    parts += pelt(hs, c, ring(12, -0.55, 0.75, 5.53), 0.120, 0.064, white, out=0.35)
    parts += pelt(hs, c, ring(10, 0.0, 0.95, 5.33), 0.13, 0.066, white, out=0.40)
    parts += pelt(hs, c, ring(7, 0.60, 0.95, 5.33), 0.12, 0.062, white, out=0.45)
    for a in np.linspace(0, 2 * math.pi, 20)[:-1]:  # the ring of fur round the face
        x, z = math.cos(a), math.sin(a)
        at = c + (0.214 * x, -0.150 + 0.03 * abs(z), -0.030 + 0.190 * z)
        parts.append(leaf(at, (x * 0.6, -0.6, z * 0.6), (x * 0.9 - 0.1 * (z > 0), -0.42, z * 0.75 - 0.35), 0.080, 0.056, 0.25, white[int(a * 5) % 3]))
    parts += [leaf(c + (x, -0.165 + abs(x) * 0.2, 0.172), (0, -0.7, 0.7), (x * 2.2 + 0.10, -0.75, -0.50), 0.095, 0.050, 0.2, white[i % 3]) for i, x in enumerate((-0.10, -0.055, -0.01, 0.035, 0.08))]
    parts += [tuft(c + (x, -0.03, 0.222), (dx, -0.1, 1), long, 0.040, white[i % 3], bend=(0.02, 0, -0.01)) for i, (x, dx, long) in enumerate(((-0.055, -0.7, 0.070), (-0.018, -0.2, 0.095), (0.020, 0.3, 0.085), (0.055, 0.9, 0.065)))]
    f = c + (0, 0, -0.030)
    parts.append(tint(blob("nose", (0.034, 0.020, 0.024), f + (0, -0.252, 0.012), SHINE, around=12, rings=7), color("#4f86b8")))
    parts.append(grin(fs, f, -0.036, 0.078, 0.034, "#2f5a86", 0.0052))
    at = fs.hit(f + (0.052, -0.5, -0.050), (0, 1, 0))[0]
    parts.append(plain(tube("tooth", [at + (0, 0.004, -0.014), at + (0, -0.006, 0.004), at + (0.001, -0.006, 0.022)], [0.011, 0.010, 0.0015], SHINE, around=6, steps=1, up=(0, 1, 0)), "#ffffff"))
    parts += cheeks(fs, f, 0.142, -0.036, (0.034, 0.024), skin_blue, "#f6a9b4")
    parts += [fs.patch(f + (s * 0.086, 0, 0.108), (0, 1, 0), lambda a, s=s: (0.028 * math.cos(a), 0.011 * math.sin(a) - 0.007 * abs(math.cos(a))), "#ffffff", "#ffffff", FUR, around=12, rings=1, lift=0.007) for s in (1, -1)]
    for s in (1, -1):
        path = [c + q for q in ((s * 0.180, 0.0, 0.120), (s * 0.235, -0.005, 0.165), (s * 0.268, -0.010, 0.230), (s * 0.250, -0.012, 0.305))]
        horn = tube("horn", path, [0.052, 0.046, 0.032, 0.003], FUR, around=8, steps=3, up=(0, 1, 0))
        z = np.array([v.co.z for v in horn.data.vertices]) - c[2] - 0.12
        band = (np.floor(np.clip(z, 0, 1) / 0.034) % 2)[:, None]
        parts.append(tint(horn, color("#efe8d8") * (1 - band) + color("#cfc4ae") * band))
    node = finish("Head", parts, neck, root)
    eyes(fs, node, 0.090, f[2] + 0.044, 0.034, 0.043, "#0e1a30", "#4a78a8", white=0.04)
    for s, side in SIDES:
        arm_f = chain([(0, 0, 0), (s * 0.055, -0.005, -0.110), (s * 0.075, -0.020, -0.215)], [0.078, 0.082, 0.066], 0.02)
        arm = solid("a", arm_f, fur, 140, FUR, (-0.18, -0.12, -0.3), (0.18, 0.12, 0.11), 32)
        sk = Skin(arm)
        parts = [arm] + pelt(sk, (s * 0.055, -0.01, -0.12), ring(7, -0.55), 0.095, 0.054, white, out=0.3) + pelt(sk, (s * 0.045, 0, -0.08), ring(5, 0.1, *((0.3, 2.9) if s > 0 else (3.4, 6.0))), 0.095, 0.054, white, out=0.35)
        hand_f = union([ball((s * 0.078, -0.028, -0.275), (0.050, 0.042, 0.052))] + [cone((s * 0.078 + x, -0.036, -0.290), (s * 0.078 + x * 1.25, -0.046, -0.338), 0.0195, 0.016) for x in (-0.030, 0.0, 0.030)]
                       + [cone((s * 0.045, -0.045, -0.262), (s * 0.026, -0.068, -0.292), 0.019, 0.015)], 0.010)
        parts.append(solid("h", hand_f, skin_blue, 170, FUR, (-0.17, -0.12, -0.38), (0.17, 0.05, -0.2), 36))
        finish("Arm" + side, parts, (s * 0.212, 0.0, 0.165), root)
        leg_f = union([cone((0, 0, 0.13), (0, 0, 0.045), 0.092, 0.080)], 0)
        leg = solid("l", leg_f, fur, 100, FUR, (-0.13, -0.13, -0.06), (0.13, 0.13, 0.25), 24)
        foot_f = union([ball((0, -0.050, -0.022), (0.082, 0.108, 0.044))] + [ball((x, -0.142 + abs(x) * 0.35, -0.028), (0.027, 0.028, 0.026)) for x in (-0.050, 0.0, 0.050)], 0.012)
        foot = solid("f", foot_f, skin_blue, 160, FUR, (-0.12, -0.2, -0.08), (0.12, 0.09, 0.05), 32)
        locks = pelt(Skin(leg), (0, 0, 0.06), ring(7, -0.35), 0.075, 0.052, white, out=0.35)
        finish("Foot" + side, [leg, foot] + locks, (s * 0.120, 0.010, 0.065))


def mammoth():
    top, shade, light = color("#a9673c"), color("#6d3d24"), color("#bf7d4c")

    def fur(p, n):
        return mix(mix(top, shade, 0.85 * smooth(0.0, 1.0, -n[:, 2]) + 0.15 * smooth(0.3, 1.0, np.abs(n[:, 0]))), light, 0.5 * smooth(0.5, 1.0, n[:, 2]))
    locks = ["#a5623a", "#8f5230", "#b9764a"]
    shape = union([ball((0, -0.10, 0.415), (0.205, 0.190, 0.200)), ball((0, 0.06, 0.420), (0.205, 0.26, 0.205)), ball((0, 0.17, 0.395), (0.200, 0.185, 0.195))], 0.08)
    chest, rear, joint = trunk(shape, (0, 0.05, 0.415), 0.206, fur, ((-0.26, -0.34, 0.15), (0.26, 0.28, 0.68)), ((-0.26, -0.08, 0.15), (0.26, 0.40, 0.68)), (230, 210), 32)
    cs, rs = Skin(chest), Skin(rear)
    tufts = pelt(cs, (0, -0.10, 0.42), ring(5, -0.45, 0.5, 2.0) + ring(5, -0.45, -2.0, -0.5) + ring(3, 0.05, 0.9, 1.9) + ring(3, 0.05, -1.9, -0.9) + ring(4, -0.35, -0.5, 0.5), 0.150, 0.075, locks, out=0.18)
    root = finish("Body", [chest] + tufts)
    behind = np.array((0, 0.12, 0.42)) - joint
    tufts = pelt(rs, behind, ring(10, -0.42, 1.15, 5.13) + ring(7, 0.08, 1.35, 4.93) + ring(4, 0.60, 1.5, 4.78), 0.145, 0.075, locks, out=0.18)
    back = finish("Rear", [rear] + tufts, joint, root)
    tail = plain(tube("t", [(0, -0.02, 0.01), (0, 0.040, -0.030), (0, 0.075, -0.110), (0, 0.110, -0.150)], [0.026, 0.020, 0.015, 0.013], FUR, around=6, steps=2, up=(1, 0, 0)), "#8f5230")
    finish("Tail", [tail] + [tuft((0, 0.108, -0.150), (x, 0.75, -0.75 + y), 0.080, 0.026, "#5f3421") for x, y in ((0, 0), (-0.35, 0.1), (0.35, 0.1), (0, 0.5))], np.array((0, 0.345, 0.470)) - joint, back)

    def foot(p, n):
        return mix(top, shade, 0.35 + 0.5 * smooth(0.0, 1.0, -n[:, 2]))
    four_legs(0.122, -0.135, 0.185, 0.300, 0.075, (0.098, 0.086, 0.082), (0.092, 0.092, 0.068), fur, foot, (80, 84), 1.02, lines=())
    import bpy
    for name in ("FL", "FR", "BL", "BR"):
        leg, paw = bpy.data.objects["Leg" + name], bpy.data.objects["Paw" + name]
        ls, ps = Skin(leg), Skin(paw)
        more = pelt(ls, (0, 0, -0.10), ring(6, -0.25), 0.100, 0.066, locks, out=0.2)
        nails = []
        for a in (-0.62, 0.0, 0.62):
            at = ps.hit((math.sin(a) * 0.4, -math.cos(a) * 0.4, -0.052), (-math.sin(a), math.cos(a), 0))[0]
            nails.append(plain(blob("nail", (0.022, 0.012, 0.018), at + (0, 0, -0.004), SHINE, rot=(0, 0, a), around=6, rings=4), "#f0dcc0"))
        for o, extra in ((leg, more), (paw, nails)):
            land.join(o, extra)
    neck = np.array((0, -0.190, 0.545))
    c = np.array((0, -0.255, 0.665)) - neck
    face = union([ball(c, (0.205, 0.185, 0.205)), ball(c + (0, -0.06, -0.075), (0.165, 0.150, 0.120)), ball(c + (0, -0.165, -0.085), (0.080, 0.070, 0.080))], 0.06)
    head = solid("Head", face, fur, 520, FUR, (-0.26, -0.32, -0.16), (0.26, 0.2, 0.36), 38)
    skin = Skin(head)
    parts = [head]
    parts += cheeks(skin, c, 0.135, -0.075, (0.036, 0.026), fur, "#ef9a80")
    parts += brows(skin, c, 0.088, 0.072, 0.016, "#5f3421", 0.0055)
    parts += pelt(skin, c, ring(4, -0.35, 1.45, 2.6) + ring(4, -0.35, -2.6, -1.45), 0.120, 0.066, locks, out=0.3)
    mop = [(0, -0.35, 1.0, 0), (0.30, -0.45, 0.9, 1), (-0.30, -0.45, 0.9, 2), (0.55, -0.35, 0.8, 0), (-0.55, -0.35, 0.8, 1), (0.12, -0.75, 0.8, 2), (-0.14, -0.75, 0.8, 0), (0.38, -0.80, 0.75, 1), (-0.40, -0.80, 0.75, 2),
           (0.62, 0.05, 0.75, 1), (-0.62, 0.05, 0.75, 2), (0.30, 0.4, 0.9, 0), (-0.30, 0.4, 0.9, 1), (0, 0.6, 0.9, 2), (0, -0.55, 0.95, 1)]
    for x, y, z, k in mop:
        way = np.array((x, y, z)) / np.linalg.norm((x, y, z))
        got = skin.hit(c + way, -way)
        lean = np.array((x * 1.6, y * 1.3 if y < 0 else y, -0.45))
        parts.append(leaf(got[0], got[1], lean - got[1] * np.dot(lean, got[1]) * 0.8 + got[1] * 0.12, 0.150, 0.074, 0.10, ["#b06a3c", "#8d4e2c", "#c07a48"][k]))
    parts += [tuft(c + (x, -0.04, 0.200), (dx, -0.2, 1), 0.085, 0.045, ["#b06a3c", "#c07a48"][i % 2], bend=(0.03, 0, -0.01), around=4) for i, (x, dx) in enumerate(((-0.05, -0.8), (-0.01, -0.1), (0.04, 0.7)))]
    for s in (1, -1):
        path = [c + q for q in ((s * 0.095, -0.150, -0.125), (s * 0.125, -0.215, -0.185), (s * 0.150, -0.300, -0.185), (s * 0.150, -0.345, -0.125), (s * 0.130, -0.345, -0.070))]
        parts.append(plain(tube("tusk", path, [0.030, 0.032, 0.029, 0.021, 0.004], SHINE, around=8, steps=2, up=(1, 0, 0)), "#fff3dc"))
    node = finish("Head", parts, neck, root)
    for s, side in SIDES:
        ear_f = chain([(0, 0, 0), (s * 0.075, 0.020, 0.020), (s * 0.105, 0.028, -0.035), (s * 0.075, 0.020, -0.105)], [0.055, 0.092, 0.085, 0.030], 0.04, ((s * 0.25, 1, 0), 0.26))
        ear = solid("e", ear_f, fur, 190, FUR, (-0.22, -0.05, -0.16), (0.22, 0.08, 0.14), 40)
        inner = Skin(ear).patch((s * 0.092, 0, -0.018), (0, 1, 0), lambda a, s=s: (0.066 * math.cos(a) - s * 0.012 * math.sin(a), 0.078 * math.sin(a)), "#e79a84", "#c98264", FUR, around=16, rings=3, lift=0.007)
        rim = pelt(Skin(ear), (s * 0.085, 0.02, -0.01), [(s * math.cos(a), 0, math.sin(a)) for a in np.linspace(-0.5, -1.6, 4)], 0.060, 0.040, locks, down=(s * 0.3, 0, -1), out=0.2)
        finish("Ear" + side, [ear, inner] + rim, c + (s * 0.175, 0.030, 0.045), node)
    # the trunk: four links, each a child of the one before
    size = [0.074, 0.064, 0.054, 0.046, 0.042]
    last, places = node, [c + (0, -0.215, -0.095), (0, -0.045, -0.100), (0, -0.040, -0.085), (0, -0.045, -0.070)]
    ends = [places[1], places[2], places[3], (0, -0.050, -0.045)]
    bare = coat("#b9774c", "#7d4a2e", 0.8, 0.1)
    for i in range(4):
        f = cone((0, 0, 0), ends[i], size[i], size[i + 1])
        if i == 3:
            f = union([f, ball(np.array(ends[i]) + (0, -0.012, -0.008), (0.046, 0.032, 0.040), (0.7, 0, 0))], 0.015)
        o = [solid("t", f, bare, 96 if i < 3 else 140, FUR, (-0.1, -0.14, -0.19), (0.1, 0.1, 0.1), 32)]
        if i < 3:  # wrinkles
            sk = Skin(o[0])
            for t in (0.30, 0.75):
                q = np.array(ends[i]) * t
                r = size[i] * (1 - t) + size[i + 1] * t
                o.append(sk.line([q + (x * r, 0, 0.010 - 0.02 * abs(x)) for x in np.linspace(-0.75, 0.75, 5)], 0.0042, "#8d5535", FUR, way=(0, 0.75, -0.66) if i < 3 else (0, 1, 0), steps=1))
        else:
            tip = Skin(o[0])
            o += [tip.patch(np.array(ends[i]) + (s * 0.016, 0, -0.010), (0, 0.78, 0.62), oval(0.009, 0.014), "#6b2f28", "#8d4a3a", FUR, around=8, rings=1) for s in (1, -1)]
        last = finish("Trunk%d" % (i + 1), o, places[i], last)
    eyes(skin, node, 0.100, c[2] + 0.004, 0.034, 0.043, "#1f0f0a", "#7c4a2e", white=0.08)
    turn_round(root, joint)


def dragonet():
    sky, shade, pale = color("#a5d8f0"), color("#5fa3d0"), color("#e3f5fc")

    def scales(p, n):
        base = mix(sky, shade, 0.75 * smooth(0.0, 1.0, -n[:, 2]) + 0.22 * smooth(0.2, 1.0, n[:, 1]))
        return mix(base, pale, 0.45 * smooth(0.55, 1.0, n[:, 2]))
    mid = np.array((0, 0.02, 0.250))
    shape = union([ball((0, 0, -0.045), (0.158, 0.150, 0.150)), ball((0, -0.010, 0.080), (0.125, 0.115, 0.130))], 0.08)
    body = solid("Body", shape, scales, 360, FUR, (-0.2, -0.2, -0.22), (0.2, 0.2, 0.25), 34)
    skin = Skin(body)
    parts = [body, skin.patch((0, 0, -0.015), (0, 1, 0), lambda a: ((0.108 - 0.026 * math.sin(a)) * math.cos(a), 0.150 * math.sin(a)), "#e6f5fb", "#cfe9f5", FUR, around=20, rings=4, lift=0.005)]
    for z, w in ((0.085, 0.070), (0.040, 0.088), (-0.010, 0.100), (-0.062, 0.102), (-0.110, 0.088)):
        parts.append(skin.line([(x * w, 0, z - 0.014 * (1 - x * x)) for x in np.linspace(-1, 1, 5)], 0.0034, "#9cc9e2", FUR, steps=2, reach=0.4))
    parts += [gem((0, 0.118 - max(0, z - 0.02) * 0.25, z), (0, 1, 0.45), long, 0.022, sides=4) for z, long in ((0.120, 0.060), (0.045, 0.070), (-0.035, 0.066))]
    root = finish("Body", parts, mid)
    for s, side in SIDES:
        thigh = union([ball((s * 0.012, -0.010, 0.075), (0.078, 0.098, 0.098)), cone((s * 0.020, -0.02, 0.05), (s * 0.020, -0.045, -0.01), 0.055, 0.045)], 0.04)
        leg = solid("l", thigh, scales, 170, FUR, (-0.12, -0.15, -0.06), (0.12, 0.12, 0.2), 28)
        dots = spots(Skin(leg), [((s * 0.0, y, z), k) for y, z, k in ((-0.045, 0.125, 1.0), (-0.012, 0.142, 0.7), (-0.005, 0.105, 0.9), (0.030, 0.120, 0.6))], (-s, 0.25, -0.35), "#dff3fb", 0.0115, up=(0, 0, 1))
        foot_f = union([ball((s * 0.022, -0.060, -0.022), (0.058, 0.072, 0.032))] + [ball((s * 0.022 + x, -0.118 + abs(x) * 0.3, -0.028), (0.020, 0.024, 0.021)) for x in (-0.036, 0.0, 0.036)], 0.012)
        foot = solid("f", foot_f, scales, 150, FUR, (-0.1, -0.16, -0.07), (0.1, 0.03, 0.03), 28)
        claws = [plain(tube("c", [(s * 0.022 + x, -0.132 + abs(x) * 0.3, -0.020), (s * 0.022 + x * 1.08, -0.152 + abs(x) * 0.3, -0.028), (s * 0.022 + x * 1.1, -0.160 + abs(x) * 0.3, -0.043)], [0.0105, 0.008, 0.001], SHINE, around=5, steps=1), "#f6fcff") for x in (-0.036, 0.0, 0.036)]
        finish("Foot" + side, [leg, foot] + dots + claws, (s * 0.112, 0.000, 0.050))
        arm_f = union([chain([(0, 0, 0), (s * 0.030, -0.035, -0.060), (s * 0.008, -0.085, -0.088)], [0.045, 0.040, 0.030], 0.02), ball((s * 0.002, -0.095, -0.092), (0.030, 0.028, 0.026))], 0.02)
        arm = solid("a", arm_f, scales, 150, FUR, (-0.1, -0.15, -0.14), (0.1, 0.06, 0.06), 30)
        nails = [plain(tube("c", [(s * 0.002 + x, -0.112, -0.096), (s * 0.002 + x * 1.2, -0.126, -0.104), (s * 0.002 + x * 1.2, -0.130, -0.118)], [0.008, 0.006, 0.001], SHINE, around=5, steps=1), "#f6fcff") for x in (-0.020, 0.0, 0.020)]
        dots = spots(Skin(arm), [((s * 0.01, y, z), k) for y, z, k in ((-0.010, -0.010, 0.9), (-0.030, -0.032, 0.7), (0.006, -0.038, 0.6))], (-s, 0.3, -0.2), "#dff3fb", 0.0095, up=(0, 0, 1))
        finish("Arm" + side, [arm] + nails + dots, (s * 0.112, -0.035, 0.105), root)
        # the wing is spread to the side; three fingers and a skin with scallops between them
        root_p, elbow = np.array((0, 0, 0.0)), np.array((s * 0.090, 0.030, 0.105))
        tips = [np.array(q) for q in ((s * 0.300, 0.060, 0.060), (s * 0.240, 0.050, -0.055), (s * 0.135, 0.030, -0.110))]
        verts, faces, colors = [], [], []
        edge = [elbow + (tips[0] - elbow) * 0.0]

        def quad_sheet(a, b, hub, count=5):
            """The skin between two fingers from the hub: its outer edge hangs in."""
            first = len(verts)
            verts.append(tuple(hub))
            colors.append(color("#8cc6e6"))
            for r in (0.55, 1.0):
                for i in range(count):
                    t = i / (count - 1)
                    q = a * (1 - t) + b * t
                    sag = 1 - 0.20 * math.sin(math.pi * t) * r
                    verts.append(tuple(hub + (q - hub) * sag * r + np.array((0, 0.010 * math.sin(math.pi * t) * r, 0))))
                    colors.append(mix(color("#a9d8f0"), color("#d9f1fb"), r * 0.9 - 0.2))
            for i in range(count - 1):
                p, q = first + 1 + i, first + 1 + count + i
                faces.append((first, p, p + 1))
                faces.append((p, q, q + 1, p + 1))
        quad_sheet(tips[0], tips[1], elbow)
        quad_sheet(tips[1], tips[2], elbow)
        quad_sheet(tips[2], np.array((s * 0.010, 0.0, -0.060)), elbow)
        # the triangle by the body
        first = len(verts)
        verts += [tuple(root_p), tuple(elbow), (s * 0.010, 0.0, -0.060)]
        colors += [color("#8cc6e6")] * 3
        faces.append((first, first + 1, first + 2))
        count = len(verts)
        verts += verts
        colors += colors
        faces += [tuple(count + i for i in reversed(f)) for f in faces]
        web = tint(_object("web", verts, faces, FUR), np.array(colors))
        for p in web.data.polygons:
            p.use_smooth = True
        web.data.use_auto_smooth = True
        half = len(web.data.polygons) // 2
        web.data.normals_split_custom_set([(0, -1.0 if (q.normal.y < 0) else 1.0, 0.25) for q in web.data.polygons for _ in q.loop_indices])
        bones = [plain(tube("bone", [root_p, elbow * 0.6 + (0, 0, 0.012), elbow], [0.020, 0.016, 0.015], FUR, around=6, steps=2), "#7ab6da")]
        bones += [plain(tube("bone", [elbow, elbow * 0.45 + t * 0.55 + (0, 0, 0.018), t], [0.013, 0.009, 0.003], FUR, around=5, steps=2), "#7ab6da") for t in tips]
        bones.append(plain(tube("hook", [elbow, elbow + (s * 0.004, -0.006, 0.026), elbow + (s * 0.018, -0.008, 0.044)], [0.012, 0.008, 0.001], SHINE, around=5, steps=1), "#eefaff"))
        finish("Wing" + side, [web] + bones, (s * 0.060, 0.095, 0.085), root)
    # the tail in two links
    first_f = curve([(0, -0.02, 0.0), (0, 0.080, -0.055), (0, 0.170, -0.085)], [0.092, 0.074, 0.056])
    first = solid("t", first_f, scales, 170, FUR, (-0.12, -0.13, -0.17), (0.12, 0.24, 0.11), 30)
    tail = finish("Tail", [first] + [gem((0, y, z), (0, 0.35, 1), long, 0.019, sides=4) for y, z, long in ((0.055, 0.035, 0.055), (0.125, -0.005, 0.050))], (0, 0.115, -0.080), root)
    tip_f = curve([(0, 0, 0), (0, 0.090, -0.005), (0, 0.160, 0.040), (0, 0.195, 0.105)], [0.056, 0.042, 0.028, 0.019])
    tip = solid("t", tip_f, scales, 170, FUR, (-0.08, -0.07, -0.08), (0.08, 0.24, 0.14), 32)
    ice = [gem((0, 0.050, 0.040), (0, 0.2, 1), 0.044, 0.016, sides=4), gem((0, 0.110, 0.035), (0, -0.2, 1), 0.036, 0.014, sides=4)]
    ice += [gem((0, 0.195, 0.105), way, long, wide) for way, long, wide in (((0, 0.25, 1), 0.105, 0.027), ((0.55, 0.3, 0.9), 0.075, 0.020), ((-0.55, 0.3, 0.9), 0.075, 0.020), ((0, 0.95, 0.6), 0.070, 0.019))]
    finish("TailTip", [tip] + ice, (0, 0.170, -0.085), tail)
    neck = np.array((0, -0.030, 0.185))
    c = np.array((0, -0.035, 0.170))
    snout = c + np.array((0, -0.140, -0.055))
    face = union([ball(c, (0.182, 0.165, 0.158)), ball(c + (0, -0.04, -0.060), (0.158, 0.140, 0.095)), ball(snout, (0.098, 0.070, 0.056))], 0.05)
    head = solid("Head", face, scales, 500, FUR, (-0.24, -0.29, -0.08), (0.24, 0.18, 0.36), 42)
    skin = Skin(head)
    parts = [head]
    ink = "#3f7ba8"
    parts.append(skin.line([c + q for q in ((-0.108, 0, -0.058), (-0.085, 0, -0.080), (-0.045, 0, -0.094), (0, 0, -0.088), (0.045, 0, -0.094), (0.085, 0, -0.080), (0.108, 0, -0.058))], 0.0042, ink, FUR, steps=2))
    for s in (1, -1):
        parts.append(skin.patch(snout + (s * 0.030, 0, 0.022), (0, 1, 0), oval(0.0095, 0.0065), ink, "#5b9bc6", FUR, around=8, rings=1))
        at = skin.hit(c + (s * 0.060, -0.6, -0.094), (0, 1, 0))[0]
        parts.append(plain(tube("fang", [at + (0, 0.006, 0.006), at + (0, -0.002, -0.006), at + (0, 0.0, -0.022)], [0.008, 0.0075, 0.001], SHINE, around=6, steps=1, up=(0, 1, 0)), "#ffffff"))
        parts += spots(skin, [(c + (s * x, 0, z), k) for x, z, k in ((0.115, 0.055, 0.8), (0.090, 0.085, 0.6), (0.060, 0.105, 0.8), (0.132, 0.030, 0.5), (0.030, 0.120, 0.6))], (0, 1, 0), "#dff3fb", 0.0085, up=(0, 0, 1))
        # horns and spikes of ice
        parts.append(gem(c + (s * 0.095, 0.020, 0.115), (s * 0.42, 0.10, 1), 0.180, 0.044, waist=0.35))
        parts += [gem(c + (s * x, y, z), (s * dx, dy, dz), long, wide) for x, y, z, dx, dy, dz, long, wide in
                  ((0.150, 0.050, 0.070, 1, 0.5, 0.55, 0.100, 0.028), (0.165, 0.055, 0.010, 1, 0.55, 0.05, 0.100, 0.028), (0.155, 0.045, -0.050, 1, 0.5, -0.35, 0.080, 0.024))]
    parts += cheeks(skin, c, 0.132, -0.058, (0.032, 0.022), scales, "#f3b9c8") + brows(skin, c, 0.078, 0.078, 0.014, "#5f9fc8", 0.0042)
    parts += [gem(c + (0, y, z), (0, dy, 1), long, 0.024) for y, z, dy, long in ((-0.085, 0.128, -0.35, 0.062), (-0.020, 0.150, 0.0, 0.075), (0.055, 0.140, 0.45, 0.070), (0.120, 0.100, 1.1, 0.065))]
    parts += [gem(c + (0, 0.150, 0.030), (0, 1, 0.5), 0.060, 0.024), gem(c + (0, 0.140, -0.040), (0, 1, 0.2), 0.050, 0.020)]
    at = skin.hit(c + (0, -0.6, 0.066), (0, 1, 0))
    parts.append(gem(at[0] + (0, 0.008, 0), at[1], 0.020, 0.015, sides=4, waist=0.3, turn=0.0))
    node = finish("Head", parts, neck, root)
    eyes(skin, node, 0.080, c[2] + 0.010, 0.036, 0.044, "#0b2038", "#3aa0b8", white=0.10)


RAINBOW = ["#c7a0e8", "#f7a8c4", "#ffe39a", "#93dccb", "#a9b9f2"]


def lock(points, radii, code, wide=1.5, steps=2, up=(0, 0, 1)):
    o = tube("lock", points, radii, FUR, around=5, steps=steps, wide=wide, up=up)
    n = len(o.data.vertices)
    k = np.linspace(0, 1, n)
    return tint(o, mix(color(code), np.minimum(color(code) * 1.25 + 0.05, 1.0), 0.5 + 0.5 * np.sin(k * 7)))


def ponycorn():
    fur = coat("#fffdfb", "#cfc3dd", 0.75, 0.10)
    shape = union([ball((0, -0.095, 0.345), (0.125, 0.125, 0.135)), ball((0, 0.03, 0.335), (0.115, 0.19, 0.115)), ball((0, 0.135, 0.345), (0.132, 0.122, 0.130))], 0.06)
    chest, rear, joint = trunk(shape, (0, 0.025, 0.337), 0.119, fur, ((-0.16, -0.26, 0.17), (0.16, 0.18, 0.52)), ((-0.17, -0.05, 0.17), (0.17, 0.30, 0.52)), (250, 240), 32)
    root = finish("Body", [chest])
    back = finish("Rear", [rear], joint, root)
    gold = color("#ffcf5c")

    def hoof(p, n):
        t = 0.5 + 0.5 * np.sin(np.arctan2(p[:, 0], -p[:, 1]) * 2.0 + p[:, 2] * 30)
        return mix(mix(color("#ffd98a"), color("#e6a0d4"), t), color("#b98ae0"), 0.5 * smooth(0.2, 1.0, -n[:, 2]))
    four_legs(0.070, -0.108, 0.140, 0.270, 0.046, (0.056, 0.046, 0.045), (0.050, 0.052, 0.036), fur, hoof, (84, 90), 1.15, lines=())
    # the tail: five locks, in two links
    path = [np.array(q) for q in ((0, -0.01, 0), (0, 0.075, 0.045), (0, 0.145, 0.010), (0, 0.170, -0.080))]
    more = [np.array(q) for q in ((0, 0, 0.0), (0, 0.004, -0.075), (0, 0.040, -0.135), (0, 0.095, -0.130))]
    offs = [(-0.034, 0.012), (-0.017, 0.026), (0.0, 0.032), (0.018, 0.024), (0.034, 0.010)]
    up_locks, low_locks = [], []
    for i, (x, o) in enumerate(offs):
        up_locks.append(lock([p + (x * w, o * w, o * w) for p, w in zip(path, (0.25, 0.9, 1.2, 1.2))], [0.014, 0.026, 0.030, 0.029], RAINBOW[i], 1.25, up=(1, 0, 0)))
        low_locks.append(lock([p + (x * w, o * w, o * w) for p, w in zip(more, (1.2, 1.2, 1.0, 0.3 + 0.2 * i))], [0.029, 0.030, 0.024, 0.002], RAINBOW[i], 1.25, up=(1, 0, 0)))
    tail = finish("Tail", up_locks, np.array((0, 0.240, 0.400)) - joint, back)
    finish("TailTip", low_locks, path[-1], tail)
    neck = np.array((0, -0.135, 0.435))
    c = np.array((0, -0.185, 0.590)) - neck
    snout = c + np.array((0, -0.115, -0.072))
    shape = union([ball(c, (0.165, 0.150, 0.158)), ball(c + (0, -0.025, -0.055), (0.142, 0.130, 0.100)), ball(snout, (0.106, 0.082, 0.068)), cone(c + (0, 0.05, -0.08), (0, 0.01, -0.03), 0.095, 0.095)], 0.05)

    def nose(p, n):
        q = (p - snout - (0, -0.03, 0)) / (0.108, 0.10, 0.070)
        return mix(fur(p, n), mix(color("#ffc6cf"), color("#eba3b4"), 0.7 * smooth(0.2, 1.0, -n[:, 2])), smooth(1.10, 0.92, np.linalg.norm(q, axis=1)))
    head = solid("Head", shape, nose, 560, FUR, (-0.21, -0.26, -0.13), (0.21, 0.17, 0.34), 42)
    skin = Skin(head)
    parts = [head, grin(skin, snout, -0.012, 0.058, 0.024, "#9b5570", 0.0042)]
    parts += [skin.patch(snout + (s * 0.040, 0, 0.026), (0, 1, 0), oval(0.0075, 0.0105), "#c9748c", "#dd8fa3", FUR, around=8, rings=1) for s in (1, -1)]
    parts += cheeks(skin, c, 0.125, -0.045, (0.028, 0.020), nose, "#ffb0bd")
    parts += brows(skin, c, 0.078, 0.078, 0.013, "#d3b9d6", 0.0042)
    # the golden horn with a groove winding up
    h, way = c + (0, -0.085, 0.120), np.array((0, -0.16, 1.0)) / math.hypot(0.16, 1.0)
    verts, faces, paint = [], [], []
    rows, around, long = 20, 7, 0.200
    right, ahead = np.array((1.0, 0, 0)), np.cross((1.0, 0, 0), way)
    for i in range(rows + 1):
        t = i / rows
        for j in range(around):
            a = 2 * math.pi * j / around
            wave = math.cos(a + t * 19)
            r = 0.040 * (1 - t) ** 0.85 * (1 + 0.10 * wave) + 0.0015
            verts.append(tuple(h + way * (long * t - 0.02) + (right * math.cos(a) + ahead * math.sin(a)) * r))
            paint.append(mix(color("#ffe08a"), color("#c98a1e"), 0.75 * smooth(0.1, -0.8, wave)))
    for i in range(rows):
        for j in range(around):
            k = (j + 1) % around
            faces.append((i * around + j, i * around + k, (i + 1) * around + k, (i + 1) * around + j))
    o = _object("horn", verts, faces, SHINE)
    if sum(np.dot(np.array(q.normal), np.array(q.center) - h - way * 0.08) for q in o.data.polygons) < 0:
        o.data.flip_normals()
    parts.append(tint(o, np.array(paint)))
    # the mane: a fringe on both sides of the horn, a crest over the head and down the neck
    fringe = [((-0.012, -0.075, 0.150), (-0.070, -0.135, 0.128), (-0.125, -0.140, 0.085), (-0.172, -0.120, 0.075), 0),
              ((-0.004, -0.050, 0.158), (-0.070, -0.105, 0.148), (-0.130, -0.100, 0.110), (-0.175, -0.080, 0.090), 1),
              ((-0.010, -0.090, 0.145), (-0.050, -0.148, 0.112), (-0.092, -0.155, 0.074), (-0.130, -0.148, 0.055), 2),
              ((0.012, -0.075, 0.150), (0.060, -0.135, 0.128), (0.098, -0.140, 0.092), (0.112, -0.138, 0.062), 3),
              ((0.008, -0.050, 0.158), (0.078, -0.100, 0.148), (0.128, -0.100, 0.105), (0.146, -0.095, 0.066), 0)]
    parts += [lock([c + q for q in f[:4]], [0.022, 0.032, 0.027, 0.002], RAINBOW[f[4]], 1.3, up=(0, 1, 0.3)) for f in fringe]
    for i, x in enumerate((-0.030, 0.0, 0.030)):  # over the head
        parts.append(lock([c + q for q in ((x * 0.6, -0.055, 0.150), (x, 0.030, 0.172), (x, 0.120, 0.128), (x, 0.165, 0.030), (x, 0.160, -0.060))], [0.022, 0.032, 0.034, 0.032, 0.020], RAINBOW[(i + 1) % 5], 1.2, up=(1, 0, 0)))
    node = finish("Head", parts, neck, root)
    side_locks = []
    for i, (y, z, dx, long, code) in enumerate(((0.045, 0.115, 0.170, 0.24, 1), (0.075, 0.105, 0.160, 0.28, 2), (0.105, 0.085, 0.145, 0.32, 3), (0.135, 0.050, 0.115, 0.30, 0), (0.150, 0.010, 0.085, 0.25, 4))):
        top = c + (0.035, y, z + 0.035)
        side_locks.append(lock([top - top * 0 + (0, 0, 0), c + (dx, y + 0.005, z - 0.040), c + (dx + 0.012, y + 0.000, z - 0.10 - long * 0.25), c + (dx - 0.004, y - 0.010, z - long * 0.85), c + (dx + 0.022, y - 0.025, z - long)], [0.022, 0.034, 0.034, 0.026, 0.002], RAINBOW[code], 1.15, up=(1, 0, 0)))
    pivot = c + np.array((0.06, 0.09, 0.09))
    for o in side_locks:
        land.moved(o, tuple(-pivot))
    finish("Mane", side_locks, pivot, node)
    for s, side in SIDES:
        ear = solid("e", chain([(0, 0, -0.02), (s * 0.010, 0, 0.040), (s * 0.018, 0, 0.100)], [0.034, 0.037, 0.008], 0.02, ((0, 1, 0), 0.5)), fur, 120, FUR, (-0.06, -0.04, -0.06), (0.06, 0.04, 0.12), 28)
        inner = Skin(ear).patch((s * 0.009, 0, 0.034), (0, 1, 0), lambda a, s=s: ((0.021 - 0.009 * math.sin(a)) * math.cos(a) + s * 0.006 * math.sin(a), 0.040 * math.sin(a)), "#f58ea2", "#ffc3cb", FUR, around=12, rings=2, lift=0.003)
        finish("Ear" + side, [ear, inner], c + (s * 0.105, 0.015, 0.125), node)
    eyes(skin, node, 0.080, c[2] + 0.012, 0.034, 0.044, "#101c38", "#5a86c4", white=0.08, lash=True)
    turn_round(root, joint)


def shining(mat, code, strength):
    """A light of its own, so that it is not grey in the shade."""
    node = mat.node_tree.nodes["Principled BSDF"]
    node.inputs["Emission Color"].default_value = (*linear(code), 1.0)
    node.inputs["Emission Strength"].default_value = strength
    mat.use_backface_culling = True
    return mat


def cloud():
    shining(FUR, "#dbe9fb", 0.22)
    puffs = [((0, 0, 0.140), (0.215, 0.175, 0.190)), ((-0.215, 0.01, 0.075), (0.150, 0.140, 0.140)), ((0.220, 0.01, 0.070), (0.150, 0.140, 0.140)), ((-0.335, 0.02, -0.055), (0.122, 0.118, 0.118)),
             ((0.340, 0.02, -0.060), (0.122, 0.118, 0.118)), ((-0.200, 0.0, -0.155), (0.138, 0.135, 0.108)), ((0.0, -0.01, -0.175), (0.150, 0.150, 0.115)), ((0.200, 0.0, -0.155), (0.138, 0.135, 0.108)),
             ((0, -0.045, -0.02), (0.275, 0.160, 0.175)), ((-0.15, 0.10, 0.02), (0.15, 0.10, 0.14)), ((0.15, 0.10, 0.0), (0.15, 0.10, 0.15))]
    balls = [ball(at, r) for at, r in puffs]
    shape = union(balls, 0.022)

    def fluff(p, n):
        base = mix(color("#ffffff"), color("#bcd8f2"), smooth(0.15, 1.0, -n[:, 2] + 0.12))
        base = mix(base, color("#d8c4ee"), 0.75 * smooth(0.55, 1.0, -n[:, 2]))
        near = np.sort(np.stack([f(p) for f in balls]), axis=0)  # darker where two puffs meet
        return mix(base, color("#a9cdec"), 0.55 * smooth(0.028, 0.0, near[1] - near[0]) * smooth(0.10, 0.16, np.hypot(p[:, 0] * 0.6, p[:, 2])))
    body = solid("Body", shape, fluff, 1500, FUR, (-0.49, -0.25, -0.32), (0.49, 0.25, 0.36), 62)
    skin = Skin(body)
    o = np.zeros(3)
    parts = [body] + cheeks(skin, o, 0.158, -0.035, (0.040, 0.025), fluff, "#ffb3b8") + brows(skin, o, 0.128, 0.112, 0.018, "#9bbbd6", 0.0052)
    parts.append(plain(blob("shine", (0.004, 0.002, 0.004), (0, 0, 0), SHINE, around=4, rings=3), "#ffffff"))
    root = finish("Body", parts)
    at = skin.hit((0, -0.6, -0.030), (0, 1, 0))[0]
    # a laughing mouth: a half moon with a tongue, small when it only smiles

    def moon(w, h):
        return lambda a: (w * math.cos(a), h * math.sin(a) if math.sin(a) < 0 else 0.14 * h * math.sin(a))
    rim = skin.patch(at, (0, 1, 0), moon(0.050, 0.052), "#7a3440", "#7a3440", FUR, around=18, rings=2, lift=0.004)
    inside = skin.patch(at + (0, 0, -0.003), (0, 1, 0), moon(0.043, 0.044), "#a83f4c", "#8d3442", FUR, around=18, rings=2, lift=0.0065)
    tongue = skin.patch(at + (0, 0, -0.030), (0, 1, 0), oval(0.024, 0.013), "#ff8f8f", "#f47f84", FUR, around=12, rings=1, lift=0.009)
    mouth = []
    for q in (rim, inside, tongue):
        mouth.append(land.moved(q, tuple(-at)))
    finish("Mouth", mouth, at, root)
    eyes(skin, root, 0.120, 0.032, 0.036, 0.044, "#101a30", "#4a6f9a", deep=0.4, start=-0.6)
    for s, side in SIDES:
        arm_f = union([cone((0, 0, 0), (-s * 0.020, -0.050, 0.030), 0.050, 0.044), ball((-s * 0.040, -0.060, 0.060), 0.027), ball((-s * 0.005, -0.062, 0.070), 0.028), ball((s * 0.026, -0.052, 0.056), 0.025)], 0.014)
        arm = solid("a", arm_f, fluff, 190, FUR, (-0.09, -0.12, -0.06), (0.09, 0.06, 0.12), 30)
        finish("Arm" + side, [arm], (s * 0.170, -0.120, -0.110), root)


def firefly():
    dark, darker = color("#7a5230"), color("#4c3120")

    def cap(p, n):
        return mix(dark, darker, 0.75 * smooth(0.0, 1.0, -n[:, 2]))
    glow = shining(material("glow", "#ffe07a", 0.5), "#ffc93a", 0.8)
    warm = shining(material("warm", "#ffffff", 0.7), "#ffc23a", 0.28)
    pane = material("pane", "#fff3cf", 0.3)
    pane.blend_method = "BLEND"
    node = pane.node_tree.nodes["Principled BSDF"]
    node.inputs["Alpha"].default_value = 0.55
    node.inputs["Emission Color"].default_value = (*linear("#ffe9a8"), 1.0)
    node.inputs["Emission Strength"].default_value = 0.25
    bands = [plain(blob("shine", (0.004, 0.002, 0.004), (0, 0, 0), SHINE, around=4, rings=3), "#ffffff")]
    for t0, t1, bright in ((0.0, 0.32, False), (0.32, 0.52, True), (0.52, 0.72, False), (0.72, 0.86, True), (0.86, 1.0, False)):
        def point(u, v, t0=t0, t1=t1, bright=bright):
            t, a = t0 + (t1 - t0) * v, 2 * math.pi * u
            r = 0.073 * math.sin(math.pi * (0.14 + 0.86 * t)) ** 0.62 * (1.02 if bright else 1.0) + 0.001
            return (r * math.sin(a), 0.045 * t * t - r * math.cos(a), 0.045 - 0.195 * t + 0.25 * r * t * math.cos(a + math.pi))
        o = sheet("band", point, 18, 3 if t1 < 1 else 4, glow if bright else FUR, closed=True)
        for q in o.data.polygons:
            q.use_smooth = True
        if sum(np.dot(np.array(q.normal), (q.center[0], q.center[1] - 0.02, 0)) for q in o.data.polygons) < 0:
            o.data.flip_normals()
        bands.append(plain(o, "#ffffff") if bright else tint(o, mix(dark, darker, np.repeat(np.linspace(0, 0.8, len(o.data.vertices) // 18), 18))))
    root = finish("Body", bands[1:] + bands[:1], (0, 0, 0))
    c = np.array((0, -0.010, 0.065))
    neck = np.array((0, 0, 0.040))
    yellow = coat("#ffd95e", "#f0a93c", 0.7, 0.05)

    head = solid("Head", union([ball(c, (0.093, 0.084, 0.080)), ball(c + (0, -0.006, -0.022), (0.086, 0.078, 0.058))], 0.03), cap, 440, FUR, (-0.12, -0.12, -0.04), (0.12, 0.10, 0.17), 40)

    def heart(a):
        x, z = math.cos(a), math.sin(a)
        return (0.080 * x, 0.060 * z if z < 0 else 0.054 * z ** 0.75 - 0.020 * math.exp(-(x / 0.24) ** 2))
    mask = yellow
    face = Skin(head).patch(c + (0, 0, -0.004), (0, 1, 0), heart, "#ffdf6e", yellow, warm, around=30, rings=4, lift=0.0055)
    face.data.use_auto_smooth = True
    n = [Skin(head).hit(np.array(v.co) + (0, -0.3, 0), (0, 1, 0)) for v in face.data.vertices]
    face.data.normals_split_custom_set_from_vertices([tuple(q[1]) for q in n])
    skin = Skin(face)
    parts = [head, face, grin(skin, c, -0.026, 0.016, 0.009, "#6a3a1c", 0.0026)]
    parts += cheeks(skin, c, 0.054, -0.026, (0.016, 0.012), mask, "#ff9c86") + brows(skin, c, 0.036, 0.038, 0.007, "#a8702c", 0.0024)
    parts.append(plain(blob("shine", (0.003, 0.002, 0.003), c, SHINE, around=4, rings=3), "#ffffff"))
    node = finish("Head", parts, neck, root)
    eyes(skin, node, 0.040, c[2] + 0.004, 0.0185, 0.0225, "#1f0f0a", "#8a5530", white=0.06)
    for s, side in SIDES:
        path = [(0, 0, 0), (s * 0.010, -0.004, 0.045), (s * 0.036, -0.012, 0.068), (s * 0.058, -0.018, 0.058)]
        feeler = plain(tube("f", path, [0.0062, 0.005, 0.0045, 0.0045], FUR, around=6, steps=3, up=(0, 1, 0)), "#5a3a26")
        bulb = blob("bulb", (0.0135,) * 3, path[-1], glow, around=10, rings=7)
        tint(bulb, np.ones(3))
        finish("Feeler" + side, [feeler, bulb], c + (s * 0.030, -0.008, 0.072), node)
        for name, long, wide, tilt, at in (("Wing", 0.150, 0.046, 0.42, (s * 0.030, 0.046, 0.020)), ("Low", 0.095, 0.032, -0.22, (s * 0.030, 0.050, -0.002))):
            verts, faces = [(0, 0, 0)], []
            count = 15
            for i in range(count):
                a = 2 * math.pi * i / count
                x = long * (0.52 - 0.50 * math.cos(a))
                y = wide * math.sin(a) * (0.55 + 0.45 * x / long)
                verts.append((s * (x * math.cos(tilt) - y * math.sin(tilt)), 0.0, x * math.sin(tilt) + y * math.cos(tilt)))
            middle = np.mean(verts[1:], axis=0)
            verts[0] = tuple(middle)
            faces = [(0, 1 + i, 1 + (i + 1) % count) for i in range(count)]
            o = _object("w", verts, faces, pane)
            tint(o, np.ones(3))
            rim = plain(tube("rim", verts[1:], 0.0021, FUR, around=3, steps=1, closed=True, up=(0, 1, 0)), "#d9a441")
            veins = [plain(tube("vein", [np.array(verts[1]) * 0.1, np.array(verts[k]) * 0.55 + middle * 0.05, np.array(verts[k]) * 0.92], [0.0018, 0.0014, 0.0008], FUR, around=3, steps=1, up=(0, 1, 0)), "#eac36a") for k in (6, 8, 10)]
            finish(name + side, [rim, o] + veins, at, root)
        arm = plain(tube("a", [(0, 0, 0), (s * 0.016, -0.016, -0.022), (s * 0.010, -0.030, -0.046)], [0.0095, 0.0105, 0.009], FUR, around=7, steps=2), "#6a452b")
        finish("Arm" + side, [arm], (s * 0.050, -0.026, 0.002), root)
        leg = plain(tube("a", [(0, 0.006, 0.004), (s * 0.006, -0.016, -0.022), (s * 0.008, -0.022, -0.050)], [0.010, 0.0115, 0.0095], FUR, around=7, steps=2), "#6a452b")
        finish("Leg" + side, [leg], (s * 0.030, -0.012, -0.090), root)


ANIMALS = {"hare": hare, "reindeer": reindeer, "owl": owl, "snowbunny": snowbunny, "yeti": yeti, "mammoth": mammoth, "dragonet": dragonet, "ponycorn": ponycorn,
           "cloud": cloud, "firefly": firefly}
if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else list(ANIMALS)
    for animal in names:
        reset()
        FUR, SHINE = material("fur", "#ffffff", 0.75), material("shine", "#ffffff", 0.12)
        land.FUR, land.SHINE = FUR, SHINE
        FUR.use_backface_culling = SHINE.use_backface_culling = True
        ANIMALS[animal]()
        export("pets/" + animal)
