"""Animal friends from the sea (docs/references/things_pets.jpg): whale, octopus, puffin and turtle -> assets/models/pets/<id>.glb.
Every moving part is a node with its origin in the joint; the arms of the octopus are bones (Arm<0-7><a-c>). Eyes are nodes that are
squeezed to blink, Joy... are the closed happy eyes: tiny until the game shows them. Colours are painted on the finished shape: paint(p, u, v).
Run: tools/blender/build.sh "pets_sea.py whale turtle" """
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapes import _object, blob, export, join, material, reset, rgb, tube  # noqa: E402

TAU = 2 * math.pi
HIDDEN = 0.001  # parts the game shows only now and then are this small


# --- painting ---

def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def over(c, mask, color):
    """Lays a colour over the picture where the mask is 1."""
    return c + (np.array(rgb(color)) - c) * np.clip(mask, 0, 1)[..., None]


def spot(p, at, size, soft=0.25):
    """1 inside an ellipsoid round a point (metres), with a soft edge."""
    d = np.sqrt(sum(((p[..., k] - at[k]) / size[k]) ** 2 for k in range(3)))
    return 1 - step(1 - soft, 1 + soft * 0.4, d)


def stroke(a, b, points, width, soft=0.5):
    """1 along a line through the points in the plane of the two coordinates a and b."""
    d = np.full(a.shape, 9.0)
    pts = np.array(points, float)
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        dx, dy = x1 - x0, y1 - y0
        t = np.clip(((a - x0) * dx + (b - y0) * dy) / (dx * dx + dy * dy), 0, 1)
        d = np.minimum(d, np.hypot(a - x0 - t * dx, b - y0 - t * dy))
    return 1 - step(width * (1 - soft), width * (1 + soft), d)


def curve(points, count=24):
    """A smooth line (Catmull-Rom) through 2D or 3D points."""
    p = np.array(points, float)
    out = []
    for s in np.linspace(0, len(p) - 1, count):
        i = min(int(s), len(p) - 2)
        t = s - i
        a, b, c, d = (p[min(max(i + k, 0), len(p) - 1)] for k in (-1, 0, 1, 2))
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out)


def picture(name, pixels, rough):
    size = pixels.shape[0]
    full = np.ones((size, size, 4), np.float32)
    full[..., :3] = np.clip(pixels, 0, 1)
    image = bpy.data.images.new(name, size, size)
    image.pixels.foreach_set(full.ravel())
    image.pack()
    mat = material(name, "#ffffff", rough)
    node = mat.node_tree.nodes.new("ShaderNodeTexImage")
    node.image = image
    mat.node_tree.links.new(node.outputs["Color"], mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    return mat


def skin(name, point, across, along, paint, size=256, rough=0.7, mat=None):
    """A closed shape from point(u, v) (arrays in, (..., 3) out; u round it, v from end to end) with its own painted picture."""
    if mat is None:
        u, v = np.meshgrid((np.arange(size) + 0.5) / size, (np.arange(size) + 0.5) / size)
        mat = picture(name.lower(), paint(point(u, v), u, v), rough)
    gu, gv = np.meshgrid(np.arange(across + 1) / across, np.arange(along + 1) / along)
    e = 1e-3
    safe = np.clip(gv, 0.01, 0.99)
    normal = np.cross(point(gu + e, safe) - point(gu - e, safe), point(gu, safe + e) - point(gu, safe - e)).reshape(-1, 3)
    normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-12)
    pts = point(gu, gv)
    ends = [np.ptp(pts[j], axis=0).max() < 1e-5 for j in (0, -1)]
    if ends[0]:
        normal[:across + 1] = normal[:across].mean(axis=0) / np.linalg.norm(normal[:across].mean(axis=0))
    if ends[1]:
        normal[-across - 1:] = normal[-across:].mean(axis=0) / np.linalg.norm(normal[-across:].mean(axis=0))
    n = across + 1
    faces = []
    for j in range(along):
        for i in range(across):
            quad = [j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i]
            if j == 0 and ends[0]:
                quad.pop(1)
            elif j == along - 1 and ends[1]:
                quad.pop(2)
            faces.append(quad)
    flat = pts.reshape(-1, 3)
    if np.sum(normal * (flat - flat.mean(axis=0))) < 0:
        faces, normal = [f[::-1] for f in faces], -normal
    obj = _object(name, [tuple(p) for p in flat], faces, mat, [(a, b) for a, b in zip(gu.ravel(), gv.ravel())])
    obj.data.use_auto_smooth = True
    obj.data.normals_split_custom_set_from_vertices([tuple(q) for q in normal])
    return obj


def smooth(t, keys, values):
    """Smooth values between keys."""
    keys, values = np.array(keys, float), np.array(values, float)
    m = np.gradient(values, keys)
    i = np.clip(np.searchsorted(keys, t, side="right") - 1, 0, len(keys) - 2)
    h = keys[i + 1] - keys[i]
    s = np.clip((t - keys[i]) / h, 0, 1)
    return (values[i] * (1 + 2 * s) * (1 - s) ** 2 + m[i] * h * s * (1 - s) ** 2
            + values[i + 1] * s * s * (3 - 2 * s) + m[i + 1] * h * s * s * (s - 1))


# --- parts ---

def pivot(obj, at, parent=None):
    """Moves the origin of a part to its joint (all shapes are modelled in the space of the whole animal)."""
    obj.data.transform(Matrix.Translation(-Vector(at)))
    obj.location = Vector(at) - (Vector(parent.matrix_world.translation) if parent else Vector())
    obj.parent = parent
    bpy.context.view_layer.update()
    return obj


def whole(name, parts):
    out = parts[0]
    if parts[1:]:
        join(out, parts[1:])
    out.name = name
    return out


def frame(at, look):
    """Turned round Z and X so that -Y looks there."""
    x, y, z = Vector(look).normalized()
    return Matrix.Translation(at) @ Matrix.Rotation(math.atan2(x, -y), 4, "Z") @ Matrix.Rotation(-math.asin(z), 4, "X")


def on_skin(obj, there, parent, up=0.0):
    """Lays a part that looks to -Y on the skin of its parent: every point keeps its height above the skin."""
    tree = BVHTree.FromObject(parent, bpy.context.evaluated_depsgraph_get())
    turn = there.to_3x3()
    way = turn @ Vector((0, 1, 0))
    root = Vector(parent.matrix_world.translation)
    for v in obj.data.vertices:
        start = there @ Vector((v.co.x, -0.3, v.co.z)) - root
        hit = tree.ray_cast(start, way)[0]
        if hit is not None:
            v.co.y += (hit - start).length - 0.3 - up
    obj.data.update()
    obj.matrix_world = there
    obj.location -= root
    obj.parent = parent
    bpy.context.view_layer.update()
    return obj


def eye_paint(iris, dark, side, tilt, white=1.0):
    """The big shiny eye of the pictures: white, a dark rim on top, a glowing iris, a pupil and two sparks."""
    def paint(x, z):
        c = np.ones(x.shape + (3,)) * np.array(rgb("#fffdfb"))
        d = np.hypot(x, z)
        c = over(c, step(0.35, 1.0, z) * 0.35, "#b9c4d6")
        px, pz = x - tilt * side, z + 0.02
        r = np.hypot(px / 0.70, pz / 0.80) / white
        c = over(c, 1 - step(0.96, 1.04, r), dark)
        c = over(c, (1 - step(0.80, 0.94, r)) * step(0.45, -0.55, pz), iris)
        c = over(c, 1 - step(0.50, 0.58, np.hypot(px / 0.70, (pz - 0.08) / 0.80) / white), "#14141f")
        c = over(c, 1 - step(0.24, 0.29, np.hypot(px + 0.20, pz - 0.36)), "#ffffff")
        c = over(c, 1 - step(0.08, 0.12, np.hypot(px - 0.24, pz + 0.34)), "#ffffff")
        return over(c, step(0.88 - 0.10 * np.clip(z, 0, 1), 0.97, d), "#33303a")
    return paint


def eye(name, wide, high, paint, size=96):
    """A shallow dome looking to -Y."""
    around, rings = 18, 4
    verts, faces = [(0.0, -wide * 0.24, 0.0)], []
    for r in range(1, rings + 1):
        t = r / rings * math.pi / 2
        verts += [(wide * math.sin(t) * math.cos(a), -wide * 0.24 * math.cos(t), high * math.sin(t) * math.sin(a)) for a in np.linspace(0, TAU, around, endpoint=False)]
    for i in range(around):
        k = (i + 1) % around
        faces.append((0, 1 + i, 1 + k))
        faces += [(1 + r * around + i, 1 + (r + 1) * around + i, 1 + (r + 1) * around + k, 1 + r * around + k) for r in range(rings - 1)]
    g = (np.arange(size) + 0.5) / size * 2.1 - 1.05
    x, z = np.meshgrid(g, g)
    mat = picture(name.lower(), paint(x, z), 0.12)
    node = mat.node_tree.nodes["Principled BSDF"]  # the eyes shine a little in the shade too
    mat.node_tree.links.new(node.inputs["Base Color"].links[0].from_socket, node.inputs["Emission Color"])
    node.inputs["Emission Strength"].default_value = 0.35
    return _object(name, verts, faces, mat, [(p[0] / wide / 2.1 + 0.5, p[2] / high / 2.1 + 0.5) for p in verts])


def joy(name, wide, high, mat):
    """The same eye closed with laughter: an arch."""
    pts = [(wide * x, -wide * 0.06, high * (0.55 - 1.0 * x * x)) for x in np.linspace(-0.95, 0.95, 7)]
    return whole(name, [tube(name, pts, [0.05 * wide, 0.13 * wide, 0.16 * wide, 0.17 * wide, 0.16 * wide, 0.13 * wide, 0.05 * wide], mat, around=5, steps=1)])


def eyes(at, look, wide, high, iris, dark, parent, tilt=0.12, line="#23263a", white=1.0):
    for side, s in ((-1, "R"), (1, "L")):  # L = the left side of the animal: +X, on the right of the picture
        there = frame((at[0] * side, at[1], at[2]), (look[0] * side, look[1], look[2]))
        on_skin(eye("Eye" + s, wide, high, eye_paint(iris, dark, side, tilt, white)), there, parent, 0.001)
        on_skin(joy("Joy" + s, wide, high, material("line", line, 0.6)), there, parent).scale = (HIDDEN,) * 3


def ends_first(w):
    """0..1 with more points at the rounded ends."""
    return 0.4 * w + 0.6 * (0.5 - 0.5 * np.cos(w * np.pi))


def leaf(name, points, widths, thick, mat, across=10, along=9, up=(0, 0, 1), paint=None, size=128, round_=0.55):
    """A flipper, a wing or a fluke: flat, with a rounded edge, along the points; widths are half widths."""
    path = curve(points, 33)
    keys = np.linspace(0, 1, len(widths))

    def point(u, v):
        w = np.clip(np.asarray(v, float), 0, 1)
        w = ends_first(w)
        at = np.stack([np.interp(w, np.linspace(0, 1, 33), path[:, k]) for k in range(3)], -1)
        d = np.stack([np.interp(w, np.linspace(0, 1, 32), np.diff(path[:, k])) for k in range(3)], -1)
        d /= np.linalg.norm(d, axis=-1, keepdims=True)
        side = np.cross(d, np.broadcast_to(np.array(up, float), d.shape))
        side /= np.linalg.norm(side, axis=-1, keepdims=True)
        top = np.cross(side, d)
        ends = np.sqrt(np.clip(1 - np.clip((w - 0.80) / 0.20, 0, 1) ** 2, 0, 1)) * np.sqrt(np.clip(1 - np.clip((0.10 - w) / 0.10, 0, 1) ** 2, 0, 1))
        half = smooth(w, keys, widths) * ends
        flat = smooth(w, (0, 0.5, 1), (thick, thick * 0.8, thick * round_)) * ends
        a = np.asarray(u) * TAU
        return at + side * (np.cos(a) * half)[..., None] + top * (np.sin(a) * flat)[..., None]
    return skin(name, point, across, along, paint, size, 0.7, mat if paint is None else None)


# --- the whale ---

def whale():
    profile = np.array([(-0.72, .44, 0, 0), (-0.705, .44, .15, .16), (-0.64, .455, .29, .28), (-0.50, .47, .40, .40), (-0.28, .485, .465, .465), (0.0, .475, .47, .46),
                        (0.25, .43, .385, .375), (0.45, .395, .27, .265), (0.60, .40, .17, .17), (0.70, .43, .11, .11), (0.74, .45, 0, 0)])
    t = np.concatenate([[0], np.cumsum(np.hypot(np.diff(profile[:, 0]), np.diff(profile[:, 2])))])
    t /= t[-1]

    def point(u, v):
        y, zc, w, h = (np.interp(np.clip(v, 0, 1), np.linspace(0, 1, 200), fine[:, k]) for k in range(4))
        a = (np.asarray(u) - 0.5) * TAU  # 0 = the top, the seam runs along the belly
        return np.stack([w * np.sin(a), y, zc + h * np.cos(a) * (1 - 0.04 * np.cos(a))], -1)
    fine = np.stack([smooth(np.linspace(0, 1, 200), t, profile[:, k]) for k in range(4)], -1)
    fine[:, 2:] = np.maximum(fine[:, 2:], 0)
    fine[[0, -1], 2:] = 0

    mouth = curve([(-0.80, 0.395), (-0.66, 0.405), (-0.54, 0.38), (-0.44, 0.335), (-0.35, 0.305), (-0.27, 0.315), (-0.225, 0.352)], 40)
    belly = curve([(-0.31, 0.305), (-0.13, 0.255), (0.05, 0.19), (0.22, 0.155), (0.38, 0.13), (0.50, 0.05), (0.8, 0.0)], 40)

    def paint(p, u, v):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        c = np.ones(x.shape + (3,)) * np.array(rgb("#4a88c8"))
        c = over(c, step(0.62, 0.98, z) * 0.55, "#74aedf")
        c = over(c, step(0.62, 0.20, z) * 0.6, "#3a78bd")
        edge = np.where(y < -0.31, np.interp(y, mouth[:, 0], mouth[:, 1]), np.interp(y, belly[:, 0], belly[:, 1]))
        under = step(0.004, -0.004, z - edge)
        cream = np.ones(c.shape) * np.array(rgb("#f8ecd2"))
        cream = over(cream, step(0.30, 0.02, z) * 0.6, "#e3cfae")
        a = np.arctan2(np.abs(x) + 1e-6, 0.60 - z)  # the folds run from the chin backwards
        for k in range(1, 6):
            cream = over(cream, (1 - step(0.010, 0.022, np.abs(a - 0.02 - 0.215 * k + 0.10 * (y + 0.3)))) * step(-0.70, -0.60, y) * step(0.55, 0.3, y) * 0.75, "#cdb591")
        c = c + (cream - c) * under[..., None]
        c = over(c, stroke(y, z, mouth, 0.010) * step(0.0, 0.08, np.abs(x) + (y < -0.5)), "#27496f")
        c = over(c, stroke(y, z, belly[2:], 0.006) * 0.55, "#2f659f")
        side = np.abs(x)
        q = np.stack([side, y, z], -1)
        c = over(c, spot(q, (0.47, -0.215, 0.405), (0.2, 0.062, 0.042), 0.6) * 0.85, "#f58f96")
        c = over(c, stroke(y, z, curve([(-0.40, 0.690), (-0.355, 0.718), (-0.31, 0.712)], 8), 0.008) * (side > 0.2), "#2a5a92")
        # light on the forehead, and freckles
        c = over(c, spot(p, (0.22, -0.40, 0.84), (0.10, 0.10, 0.09)) * 0.75, "#a9d6f7")
        c = over(c, spot(p, (0.32, -0.26, 0.80), (0.045, 0.040, 0.05)) * 0.75, "#a9d6f7")
        for at in ((-0.18, 0.02, 0.88), (-0.25, 0.09, 0.80), (-0.13, 0.12, 0.85), (-0.27, 0.00, 0.83), (-0.20, 0.20, 0.76), (0.16, 0.10, 0.86), (0.22, 0.16, 0.79), (0.12, 0.20, 0.80)):
            c = over(c, spot(p, at, (0.03, 0.026, 0.04)) * 0.6, "#7fbaf0")
        return over(c, spot(p, (0, -0.10, 0.95), (0.055, 0.045, 0.08), 0.2), "#1f3f66")
    body = pivot(skin("Body", point, 32, 22, paint, 512, 0.55), (0, 0, 0.42))
    eyes((0.385, -0.415, 0.525), (0.80, -0.60, 0.03), 0.088, 0.112, "#4d86b8", "#16263c", body, 0.10, "#16304e")
    blue, deep = material("blue", "#457fbe", 0.55), material("deep", "#3a74b4", 0.55)
    for s, n in ((1, "L"), (-1, "R")):
        fin = leaf("Flipper" + n, [(0.36 * s, -0.10, 0.26), (0.50 * s, -0.06, 0.18), (0.63 * s, 0.02, 0.10), (0.72 * s, 0.13, 0.05)], [0.075, 0.115, 0.115, 0.075], 0.045, deep, up=(0.5 * s, 0, 1))
        pivot(fin, (0.40 * s, -0.09, 0.24), body)
    tail = pivot(tube("Tail", [(0, 0.52, 0.395), (0, 0.66, 0.415), (0, 0.78, 0.475), (0, 0.86, 0.565)], [0.19, 0.135, 0.095, 0.072], blue, around=12, steps=3), (0, 0.55, 0.40), body)
    fluke = [blob("root", (0.075, 0.075, 0.075), (0, 0.865, 0.575), blue, around=10, rings=6)]
    for s in (1, -1):
        fluke.append(leaf("half", [(0.0, 0.85, 0.57), (0.15 * s, 0.89, 0.67), (0.31 * s, 0.95, 0.74), (0.43 * s, 1.04, 0.78)], [0.070, 0.130, 0.120, 0.055], 0.042, blue, up=(0, -0.5, 1), across=9))
    pivot(whole("Fluke", fluke), (0, 0.85, 0.56), tail)
    # the fountain, shown by the game now and then
    water, light = material("fountain", "#a7ddfa", 0.15), material("foam", "#e6f7ff", 0.2)
    spout = [tube("jet", [(0, 0, 0), (0, 0, 0.14), (0, 0, 0.27)], [0.030, 0.034, 0.05], water, around=8, steps=2, up=(0, 1, 0))]
    for a in np.linspace(0, TAU, 5, endpoint=False) + 0.3:
        d = np.array((math.cos(a), math.sin(a), 0))
        path = [d * 0.012 + (0, 0, 0.17), d * 0.055 + (0, 0, 0.30), d * 0.155 + (0, 0, 0.345), d * 0.215 + (0, 0, 0.27)]
        spout.append(tube("curl", [tuple(q) for q in path], [0.022, 0.036, 0.046, 0.026], water, around=7, steps=2))
        spout.append(blob("drop", (0.036, 0.036, 0.05), tuple(d * 0.10 + (0, 0, 0.46)), light, around=7, rings=5, taper=0.7, axis=2))
    fountain = whole("Fountain", spout)
    fountain.location = Vector((0, -0.10, 0.915)) - Vector((0, 0, 0.42))
    fountain.parent = body


# --- the octopus ---

ARM = (0.20, 0.17, 0.17)


def octopus():
    heights = (0.02, 0.05, 0.10, 0.16, 0.23, 0.32, 0.42, 0.51, 0.60, 0.68, 0.735, 0.765, 0.775)
    radii = (0.0, 0.12, 0.215, 0.205, 0.182, 0.188, 0.225, 0.246, 0.230, 0.180, 0.118, 0.055, 0.0)
    t = np.concatenate([[0], np.cumsum(np.hypot(np.diff(heights), np.diff(radii)))])
    t /= t[-1]

    def point(u, v):
        a = (np.asarray(u) - 0.5) * TAU
        z, r = smooth(np.clip(v, 0, 1), t, heights), np.maximum(smooth(np.clip(v, 0, 1), t, radii), 0)
        r = np.where((np.asarray(v) <= 0) | (np.asarray(v) >= 1), 0, r)
        return np.stack([r * np.sin(a), -r * np.cos(a), z], -1)

    def paint(p, u, v):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        c = np.ones(x.shape + (3,)) * np.array(rgb("#f77f4c"))
        c = over(c, step(0.40, 0.70, z) * 0.75, "#ffa566")
        c = over(c, step(0.30, 0.08, z) * 0.6, "#ea6440")
        c = over(c, spot(p, (-0.10, -0.14, 0.665), (0.055, 0.08, 0.035)) * 0.8, "#ffd3a8")
        c = over(c, spot(p, (-0.165, -0.13, 0.615), (0.022, 0.05, 0.018)) * 0.8, "#ffd3a8")
        for at, r in (((0.115, -0.13, 0.655), 0.036), ((0.165, -0.12, 0.60), 0.017), ((0.10, -0.17, 0.605), 0.014), ((0.18, -0.09, 0.57), 0.013),
                      ((0.05, 0.10, 0.70), 0.045), ((-0.12, 0.12, 0.64), 0.035), ((0.14, 0.13, 0.62), 0.024), ((-0.03, 0.18, 0.62), 0.020), ((-0.20, 0.03, 0.62), 0.020), ((-0.20, 0.06, 0.55), 0.013)):
            c = over(c, spot(p, at, (r * 1.15, r * 1.5, r)) * 0.75, "#ea6a3c")
        front = y < 0
        q = np.stack([np.abs(x), y, z], -1)
        c = over(c, spot(q, (0.150, -0.12, 0.348), (0.034, 0.1, 0.021), 0.6), "#ff8f86")
        c = over(c, stroke(np.abs(x), z, curve([(0.085, 0.545), (0.11, 0.560), (0.133, 0.550)], 8), 0.0055) * front, "#b8452c")
        # the open smile with a tongue
        top, low = 0.363 + 3.0 * x * x, 0.303 + 33.0 * x * x
        inside = step(0.002, -0.002, z - top) * step(-0.002, 0.002, z - low) * front * (np.abs(x) < 0.046)
        line = step(0.007, 0.003, z - top) * step(-0.007, -0.003, z - low) * front * (np.abs(x) < 0.046) * step(0.020, 0.005, low - top)
        c = over(c, line, "#7d2a22")
        return over(c, inside * spot(p, (0, -0.18, 0.312), (0.028, 0.1, 0.022), 0.2), "#f0807a")
    head = pivot(skin("Head", point, 28, 20, paint, 512, 0.6), (0, 0, 0.12))
    eyes((0.108, -0.18, 0.430), (0.44, -0.90, 0.0), 0.058, 0.070, "#8a4a2c", "#2c1710", head, 0.10, "#6b241c", 0.96)

    # one arm along +X, lying on the ground with the tip curled up; painted once for all
    length = sum(ARM)
    spine = curve([(0.085, 0, 0.115), (0.17, 0, 0.075), (0.27, 0, 0.062), (0.36, 0, 0.090), (0.41, 0, 0.165), (0.415, 0, 0.245), (0.455, 0, 0.295)], 60)
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(spine, axis=0), axis=1))])
    run /= run[-1]

    def arm_point(u, v):
        w = np.clip(np.asarray(v, float), 0, 1)
        w = ends_first(w)
        at = np.stack([np.interp(w, run, spine[:, k]) for k in range(3)], -1)
        d = np.stack([np.interp(w, run[1:] - run[1] / 2, np.diff(spine[:, k])) for k in range(3)], -1)
        d /= np.linalg.norm(d, axis=-1, keepdims=True)
        side = np.broadcast_to(np.array((0.0, 1.0, 0.0)), d.shape)
        top = np.cross(side, d)  # the suckers are below
        r = smooth(w, (0, 0.3, 0.6, 0.85, 1), (0.080, 0.070, 0.058, 0.043, 0.026)) * np.sqrt(np.clip(1 - np.clip((w - 0.92) / 0.08, 0, 1) ** 2, 0, 1))
        a = np.asarray(u) * TAU
        return at + side * (np.cos(a) * r)[..., None] + top * (np.sin(a) * r)[..., None]

    def arm_paint(p, u, v):
        c = np.ones(u.shape + (3,)) * np.array(rgb("#f27647"))
        c = over(c, step(0.0, 1.0, v) * 0.5, "#ff9463")
        for a, b, r in ((0.70, 0.30, 0.035), (0.80, 0.42, 0.028), (0.72, 0.53, 0.022), (0.82, 0.62, 0.018)):  # light on the top
            c = over(c, 1 - step(0.8, 1.2, np.hypot((u - a) / 1.7, v - b) / r), "#ffa877")
        under = 1 - step(0.165, 0.195, np.abs(u - 0.25))
        c = over(c, under, "#f9bfa4")
        for k in range(9):
            at, r = 0.12 + 0.098 * k, 0.040 - 0.0022 * k
            for s in (-1, 1):
                d = np.hypot((u - 0.25 - s * 0.072) / (1.55 + 0.10 * k), v - at - 0.02 * s) / r
                c = over(c, 1 - step(0.92, 1.08, d), "#e2836c")
                c = over(c, 1 - step(0.72, 0.86, d), "#ffd9c6")
                c = over(c, 1 - step(0.30, 0.42, d), "#e99a83")
        return c
    parts = []
    first = None
    for i in range(8):
        a = -math.pi / 2 + TAU * (i + 0.5) / 8
        arm = skin("arm", arm_point, 9, 15, arm_paint, 256, 0.6, None if first is None else first)
        first = arm.data.materials[0]
        arm.data.transform(Matrix.Rotation(a, 4, "Z"))
        parts.append(arm)
    joints = [np.interp(s, run, np.arange(60)) for s in (0.0, 0.36, 0.68, 1.0)]
    points = [np.array([np.interp(j, np.arange(60), spine[:, k]) for k in range(3)]) for j in joints]
    counts = [len(p.data.vertices) for p in parts]
    n = counts[0] // 16
    arms = whole("Arms", parts)
    rig = bpy.data.objects.new("Rig", bpy.data.armatures.new("Rig"))
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    for i in range(8):
        turn = Matrix.Rotation(-math.pi / 2 + TAU * (i + 0.5) / 8, 3, "Z")
        before = None
        for k, letter in enumerate("abc"):
            bone = rig.data.edit_bones.new("Arm%d%s" % (i, letter))
            bone.head, bone.tail = turn @ Vector(points[k]), turn @ Vector(points[k + 1])
            bone.parent = before
            before = bone
    bpy.ops.object.mode_set(mode="OBJECT")
    for i in range(8):
        for ring in range(16):
            v = float(ends_first(ring / 15))
            # smooth hand-over from bone to bone
            b1, b2 = float(step(0.36 - 0.13, 0.36 + 0.13, v)), float(step(0.68 - 0.12, 0.68 + 0.12, v))
            for letter, weight in (("a", 1 - b1), ("b", b1 * (1 - b2)), ("c", b1 * b2)):
                name = "Arm%d%s" % (i, letter)
                group = arms.vertex_groups.get(name) or arms.vertex_groups.new(name=name)
                if weight > 0.001:
                    group.add([sum(counts[:i]) + ring * n + j for j in range(n)], weight, "REPLACE")
    arms.parent = rig
    arms.modifiers.new("Rig", "ARMATURE").object = rig


# --- the puffin ---

BLACK, WHITE = "#34363f", "#fbfaf6"


def puffin():
    def round_(radius, half, middle, pear, back=0.0, full=0.9):
        def point(u, v):
            a, t = (np.asarray(u) - 0.5) * TAU, np.pi * np.clip(np.asarray(v, float), 0, 1)
            r = radius * np.sin(t) ** full * (1 + pear * np.cos(t))
            z = -half * np.cos(t)
            return np.stack([r * np.sin(a), -r * np.cos(a) + back * z, middle + z], -1)
        return point

    def body_paint(p, u, v):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        c = np.ones(x.shape + (3,)) * np.array(rgb(BLACK))
        c = over(c, step(0.20, 0.42, z) * 0.35, "#4a4d58")
        wide = smooth(z, (0.05, 0.10, 0.20, 0.30, 0.365, 0.39), (0.25, 0.20, 0.168, 0.136, 0.075, 0.0))
        front = step(-0.005, 0.005, wide - np.abs(x)) * (y < 0.03) * (z < 0.392)
        front = np.maximum(front, step(0.105, 0.085, z + 0.25 * np.clip(y, 0, 1)))  # white under the belly
        c = over(c, front, WHITE)
        return over(c, front * step(0.20, 0.06, z) * 0.35, "#c9cdd8")
    body = pivot(skin("Body", round_(0.190, 0.178, 0.240, 0.16, 0.12, 0.85), 24, 14, body_paint, 256), (0, 0, 0.07))
    shape = round_(0.183, 0.172, 0.52, 0.0)

    def head_paint(p, u, v):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        c = np.ones(x.shape + (3,)) * np.array(rgb(BLACK))
        c = over(c, step(0.55, 0.70, z) * 0.45, "#50535e")
        a = np.abs(u - 0.5) * 360
        up = z - 0.52
        cheek = np.hypot((a - 54) / np.where(a > 54, 52, 42), (up + 0.020) / np.where(up > -0.02, 0.112, 0.128))
        c = over(c, 1 - step(0.98, 1.02, cheek), WHITE)
        c = over(c, (1 - step(0.98, 1.02, cheek)) * step(-0.06, -0.14, up) * 0.4, "#c9cdd8")
        c = over(c, (1 - step(0.7, 1.15, np.hypot((a - 66) / 15, (up + 0.052) / 0.024))) * 0.9, "#f9b7ab")
        # the grey mark over the eye and the crease behind it
        wedge = step(0.0, 0.012, 0.086 - up) * step(1.5, -1.5, np.abs(a - 50) - (0.092 - up) * 260) * (up > 0.045)
        c = over(c, wedge, "#8f929f")
        return over(c, stroke((a - 50) * 0.0032, up, curve([(0.055, -0.008), (0.085, -0.020), (0.125, -0.017)], 8), 0.0035), "#565a68")
    head = pivot(skin("Head", shape, 28, 16, head_paint, 512), (0, -0.01, 0.40), body)
    eyes((0.124, -0.118, 0.532), (0.70, -0.70, 0.05), 0.042, 0.053, "#b0622f", "#3a1c10", head, 0.02, "#2b2b36", 1.18)

    # the beak: high and narrow, bent down at the tip; the upper and the lower half open at the corner of the mouth
    long = 0.175

    def beak(upper):
        def point(u, v):
            w = np.clip(np.asarray(v, float), 0, 1)
            reach = w
            y = -0.150 - long * reach
            top = 0.104 * np.sqrt(np.clip(1 - reach ** 2.3, 0, 1)) + 0.012 * np.sin(reach * np.pi)
            low = 0.080 * np.sqrt(np.clip(1 - reach ** 1.7, 0, 1))
            wide = 0.068 * np.clip(1 - reach, 0, 1) ** 0.55 + 0.002
            wide = np.where(w >= 1, 0, wide)
            middle = 0.488 - 0.050 * reach ** 2
            a = np.asarray(u) * np.pi * 2
            # half of an oval, closed by the flat inside of the mouth
            half = np.where(a < np.pi, a, 0)
            z = np.sin(half) * (top if upper else -low)
            x = np.where(a < np.pi, np.cos(half), -1 + (a - np.pi) / np.pi * 2) * wide
            return np.stack([x, y, middle + z], -1)
        return point

    def beak_paint(upper):
        def paint(p, u, v):
            x, y, z = p[..., 0], p[..., 1], p[..., 2]
            s = (-0.150 - y) / long + (z - 0.488) * (0.7 if upper else -0.9)  # the stripes bend with the beak
            c = np.ones(x.shape + (3,)) * np.array(rgb("#f8bb4a"))
            c = over(c, step(0.13, 0.15, s) * step(0.40, 0.38, s), "#5b6783")
            c = over(c, step(0.515, 0.535, s), "#f76a35")
            c = over(c, step(0.75, 1.05, s) * 0.5, "#e8492c")
            if upper:
                c = over(c, step(0.05, 0.075, z - 0.47) * step(0.53, 0.56, s) * 0.5, "#ffa15e")
            return over(c, step(0.51, 0.53, u), "#8e2f2a")
        return paint
    for upper, name in ((True, "Beak"), (False, "Jaw")):
        part = skin(name, beak(upper), 18, 9, beak_paint(upper), 256, 0.4)
        if upper:
            line = [(s * q, -0.150 - long * w, 0.4875 - 0.050 * w * w) for s, w, q in ((1, 0.0, 0.0715), (1, 0.3, 0.0585), (1, 0.6, 0.0432), (1, 0.85, 0.0262), (1, 1.0, 0.0), (-1, 0.85, 0.0262), (-1, 0.6, 0.0432), (-1, 0.3, 0.0585), (-1, 0.0, 0.0715))]
            rose = [blob("rose", (0.022, 0.018, 0.024), (0.077 * s, -0.146, 0.487), material("rose", "#f9b32e", 0.5), around=8, rings=6) for s in (1, -1)]
            part = whole(name, [part, tube("line", line, 0.0032, material("mouth", "#8e2f2a"), around=4, steps=2)] + rose)
        pivot(part, (0, -0.145, 0.488), head)
    fish = [blob("fish", (0.040, 0.105, 0.052), (0, 0, 0), material("fish", "#62a9e6", 0.3), around=10, rings=8),
            blob("belly", (0.034, 0.085, 0.038), (0, -0.005, -0.017), material("pale", "#e3f3fc", 0.3), around=10, rings=6),
            blob("tail", (0.012, 0.045, 0.060), (0, 0.125, 0), material("fin", "#3f7fc4", 0.4), taper=0.75, around=8, rings=5),
            blob("fin", (0.008, 0.035, 0.030), (0, 0.0, 0.050), material("fin", "#3f7fc4", 0.4), around=6, rings=5)]
    fish += [blob("eye", (0.006, 0.013, 0.013), (0.034 * s, -0.062, 0.010), material("line", "#2b2b36"), around=6, rings=4) for s in (1, -1)]
    fish = whole("Fish", fish)  # across the beak
    fish.rotation_euler = (0, 0, math.pi / 2)
    fish.location = Vector((0, -0.265, 0.455)) - Vector((0, -0.01, 0.40))
    fish.parent = head
    fish.scale = (HIDDEN,) * 3

    def wing_paint(p, u, v):
        c = np.ones(u.shape + (3,)) * np.array(rgb("#3a3c46"))
        c = over(c, step(0.5, 0.0, v) * 0.4, "#4d505c")
        for k in range(4):  # long feathers
            c = over(c, (1 - step(0.010, 0.022, np.abs(np.cos(u * TAU) * 0.5 - 0.30 + 0.17 * k))) * step(0.40 + 0.05 * k, 0.52 + 0.05 * k, v) * 0.9, "#22232b")
        return c
    for s, n in ((1, "L"), (-1, "R")):  # folded: along the side, the tip to the back
        wing = leaf("Wing" + n, [(0.150 * s, -0.030, 0.345), (0.190 * s, 0.005, 0.265), (0.185 * s, 0.070, 0.185), (0.150 * s, 0.150, 0.130)], [0.055, 0.086, 0.078, 0.038], 0.024, None, up=(s, 0, 0.3), across=10, paint=wing_paint)
        pivot(wing, (0.150 * s, -0.020, 0.340), body)
    black = material("tail", "#2c2e37")
    pivot(whole("Tail", [leaf("feather", [(0.012 * k, 0.125, 0.165), (0.03 * k, 0.185, 0.195), (0.05 * k, 0.235, 0.24 - 0.012 * abs(k))], [0.036, 0.040, 0.024], 0.014, black, across=8, along=5) for k in (-1, 0, 1)]), (0, 0.13, 0.17), body)
    orange, dark = material("feet", "#f98a2b", 0.55), material("web", "#e06a1c", 0.55)
    for s, n in ((1, "L"), (-1, "R")):
        x = 0.080 * s
        foot = [tube("leg", [(x, 0.0, 0.12), (x, 0.0, 0.015)], [0.020, 0.018], orange, around=7, steps=1, up=(0, 1, 0))]
        foot += [tube("toe", [(x, 0.005, 0.018), (x + 0.028 * k + 0.008 * s, -0.045, 0.018), (x + 0.050 * k + 0.012 * s, -0.095 + 0.012 * abs(k), 0.012)], [0.015, 0.016, 0.012], orange, around=6, steps=1) for k in (-1, 0, 1)]
        foot.append(blob("web", (0.044, 0.045, 0.010), (x + 0.008 * s, -0.045, 0.011), dark, around=10, rings=4))
        pivot(whole("Foot" + n, foot), (x, 0.0, 0.10))


# --- the turtle ---

def turtle():
    middle = np.array((0.0, 0.07, 0.125))
    size = np.array((0.240, 0.265, 0.265))

    def dome(u, v):
        a = np.asarray(u) * TAU
        t = np.clip(np.asarray(v, float), 0, 1)
        # the rim sticks out a little, above it rises the dome
        r = smooth(t, (0, 0.05, 0.12, 0.17, 0.35, 0.60, 0.82, 1), (0.90, 1.03, 1.03, 0.955, 0.84, 0.60, 0.31, 0.0))
        z = smooth(t, (0, 0.05, 0.12, 0.17, 0.35, 0.60, 0.82, 1), (-0.02, 0.03, 0.13, 0.21, 0.50, 0.80, 0.95, 1.0))
        r = np.where(t >= 1, 0, r)
        return middle + np.stack([size[0] * r * np.cos(a), size[1] * r * np.sin(a), size[2] * z], -1)
    # the middle of every plate, seen from above
    centres = [(0, -0.56), (0, -0.02), (0, 0.52)] + [(s * x, y) for s in (1, -1) for x, y in ((0.60, -0.62), (0.70, -0.24), (0.70, 0.22), (0.56, 0.66))]

    def shell_paint(p, u, v):
        x, y = (p[..., 0] - middle[0]) / size[0], (p[..., 1] - middle[1]) / size[1]
        z = (p[..., 2] - middle[2]) / size[2]
        d = np.sort(np.stack([np.hypot((x - cx) * (1.0 if cx else 0.95), (y - cy) * (1.0 if cx else 1.05)) - (0.05 if cx == 0 else 0) for cx, cy in centres], -1), axis=-1)
        line = 1 - step(0.035, 0.070, d[..., 1] - d[..., 0])
        c = np.ones(x.shape + (3,)) * np.array(rgb("#4b9f50"))
        c = over(c, step(0.40, 0.02, d[..., 0]), "#8ed070")
        c = over(c, step(0.3, 0.05, z) * 0.35, "#35803f")
        c = over(c, line, "#23643a")
        rim = step(0.163, 0.155, v)
        plates = np.abs(((u * 18 + 0.5) % 1) - 0.5)
        band = np.ones(c.shape) * np.array(rgb("#74bd5c"))
        band = over(band, step(0.10, 0.04, v) * 0.6, "#4d9a4c")
        band = over(band, 1 - step(0.035, 0.075, plates), "#2f7a40")
        c = c + (band - c) * rim[..., None]
        return over(c, 1 - step(0.010, 0.020, np.abs(v - 0.163)), "#2a6e3c")
    shell = skin("Shell", dome, 32, 13, shell_paint, 512, 0.55)
    under = blob("plastron", (0.210, 0.245, 0.085), (0, 0.065, 0.128), material("plastron", "#ecd59d", 0.8), around=20, rings=8)
    pivot(whole("Shell", [shell, under]), (0, 0.06, 0.12))
    shell = bpy.data.objects["Shell"]
    green, dark, light = "#8fcf5e", "#5fae49", "#b4e27c"

    # the neck is long enough to look around; the head sits at its end
    pivot(tube("Neck", [(0, -0.10, 0.125), (0, -0.19, 0.155), (0, -0.275, 0.220)], [0.105, 0.098, 0.090], material("neck", "#7fc055", 0.7), around=12, steps=3), (0, -0.13, 0.135), shell)
    neck = bpy.data.objects["Neck"]
    at, r = np.array((0.0, -0.325, 0.315)), np.array((0.160, 0.155, 0.152))

    def ball(u, v):
        a, t = (np.asarray(u) - 0.5) * TAU, np.pi * np.clip(np.asarray(v, float), 0, 1)
        n = np.stack([np.sin(t) * np.sin(a), -np.sin(t) * np.cos(a), -np.cos(t)], -1)
        muzzle = np.clip(-n[..., 1], 0, 1) ** 3 * np.clip(0.55 - n[..., 2] * 1.2, 0, 1)
        return at + n * r * (1 + 0.10 * muzzle[..., None]) * np.array((1, 1, 1))

    def head_paint(p, u, v):
        x, y, z = p[..., 0], p[..., 1] - at[1], p[..., 2] - at[2]
        c = np.ones(x.shape + (3,)) * np.array(rgb(green))
        c = over(c, step(-0.02, 0.12, z) * step(0.05, -0.12, y) * 0.8, light)
        c = over(c, step(-0.03, -0.12, z) * 0.45, "#69ad4a")
        rng = np.random.RandomState(4)
        for k in range(34):  # freckles on the crown and the back of the head
            a, h = rng.uniform(-math.pi, math.pi), rng.uniform(0.25, 1.0)
            q = np.array((math.sin(a) * math.sqrt(1 - h * h), -math.cos(a) * math.sqrt(1 - h * h), h)) * r
            if q[1] < -0.06 and q[2] < 0.115:
                continue
            w = rng.uniform(0.011, 0.020)
            c = over(c, spot(np.stack([x, y, z], -1), q, (w * 1.3, w * 1.2, w * 1.2), 0.2) * 0.85, dark)
        side = np.abs(x)
        c = over(c, spot(np.stack([side, y, z], -1), (0.112, -0.115, -0.052), (0.028, 0.05, 0.019), 0.6) * 0.9, "#f7a58d")
        smile = curve([(0.0, -0.064), (0.032, -0.073), (0.060, -0.068), (0.086, -0.054), (0.096, -0.040)], 16)
        c = over(c, stroke(side, z, smile, 0.0038) * (y < 0), "#33632f")
        return over(c, spot(np.stack([side, y, z], -1), (0.013, -0.14, -0.018), (0.0045, 0.06, 0.006), 0.2), "#33632f")
    head = pivot(skin("Head", ball, 26, 16, head_paint, 512, 0.6), (0, -0.26, 0.215), neck)
    eyes((0.092, -0.440, 0.330), (0.60, -0.80, 0.03), 0.046, 0.057, "#3f8a4a", "#12301f", head, 0.08, "#1f4a26")

    def flipper_paint(p, u, v):
        c = np.ones(u.shape + (3,)) * np.array(rgb("#86c757"))
        c = over(c, step(0.6, 1.0, v) * 0.4, light)
        for a, b, w in ((0.23, 0.30, 0.06), (0.33, 0.42, 0.055), (0.18, 0.47, 0.06), (0.28, 0.58, 0.065), (0.36, 0.67, 0.05), (0.17, 0.66, 0.05), (0.25, 0.78, 0.055), (0.33, 0.84, 0.04), (0.10, 0.38, 0.05), (0.42, 0.30, 0.05)):
            for m in (a, 1 - a):
                c = over(c, (1 - step(0.8, 1.15, np.hypot((u - m) / 1.1, v - b) / w)) * 0.85, dark)
        return c
    mat = None
    for s, n in ((1, "L"), (-1, "R")):
        front = leaf("Front" + n, [(0.120 * s, -0.115, 0.115), (0.205 * s, -0.165, 0.095), (0.290 * s, -0.175, 0.050), (0.365 * s, -0.130, 0.020)], [0.050, 0.074, 0.072, 0.042], 0.032, mat, up=(0.25 * s, 0, 1), across=10, paint=None if mat else flipper_paint)
        mat = front.data.materials[0]
        pivot(front, (0.145 * s, -0.120, 0.112), shell)
        back = leaf("Back" + n, [(0.105 * s, 0.215, 0.105), (0.165 * s, 0.275, 0.075), (0.220 * s, 0.330, 0.035), (0.245 * s, 0.380, 0.018)], [0.038, 0.052, 0.052, 0.030], 0.026, mat, up=(0.25 * s, 0, 1), across=10, along=6)
        pivot(back, (0.115 * s, 0.215, 0.100), shell)
    pivot(tube("Tail", [(0, 0.27, 0.11), (0, 0.335, 0.105), (0, 0.385, 0.125)], [0.032, 0.022, 0.006], material("neck", "#7fc055", 0.7), around=7, steps=2), (0, 0.28, 0.11), shell)


ALL = {"whale": whale, "octopus": octopus, "puffin": puffin, "turtle": turtle}
if __name__ == "__main__":  # pets_sea_2.py takes the parts from here
    for pet in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ALL):
        reset()
        ALL[pet]()
        export("pets/" + pet)
