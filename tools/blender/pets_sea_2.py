"""More animal friends from the sea (docs/references/things_pets_2.jpg and _3.jpg): starfish, walrus, dolphin, jellyfish, narwhal and
seamonster -> assets/models/pets/<id>.glb. Made of the parts of pets_sea.py; long bodies bend with bones (rig).
Run: tools/blender/build.sh "pets_sea_2.py walrus dolphin" """
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pets_sea import HIDDEN, TAU, curve, eyes, leaf, over, pivot, skin, smooth, spot, step, stroke, whole  # noqa: E402
from shapes import blob, export, material, reset, rgb, sheet, tube  # noqa: E402


# --- parts ---

def base(p, color):
    return np.ones(p.shape[:-1] + (3,)) * np.array(rgb(color))


def mirror(p):
    """The same points with x to the left: marks on both sides at once."""
    return np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1)


def loft(name, rows, paint, across=30, along=20, size=512, rough=0.55, mat=None):
    """A body along Y from rows of (y, middle z, half width, half height); the seam runs along the belly."""
    rows = np.array(rows, float)
    t = np.concatenate([[0], np.cumsum(np.hypot(np.diff(rows[:, 0]), np.diff(rows[:, 2])))])
    t /= t[-1]
    fine = np.stack([smooth(np.linspace(0, 1, 200), t, rows[:, k]) for k in range(4)], -1)
    fine[:, 2:] = np.maximum(fine[:, 2:], 0)
    fine[[0, -1], 2:] = 0

    def point(u, v):
        y, zc, w, h = (np.interp(np.clip(v, 0, 1), np.linspace(0, 1, 200), fine[:, k]) for k in range(4))
        a = (np.asarray(u) - 0.5) * TAU
        return np.stack([w * np.sin(a), y, zc + h * np.cos(a)], -1)
    return skin(name, point, across, along, paint, size, rough, mat)


def turned(name, rows, paint, across=26, along=16, size=512, rough=0.6, mat=None):
    """A shape turned round an upright axis from rows of (z, middle y, half width, half depth); the seam is at the back."""
    rows = np.array(rows, float)
    t = np.concatenate([[0], np.cumsum(np.hypot(np.diff(rows[:, 0]), np.diff(rows[:, 2])))])
    t /= t[-1]
    fine = np.stack([smooth(np.linspace(0, 1, 200), t, rows[:, k]) for k in range(4)], -1)
    fine[:, 2:] = np.maximum(fine[:, 2:], 0)
    for end in (0, -1):
        if rows[end, 2] == 0:
            fine[end, 2:] = 0

    def point(u, v):
        z, yc, w, d = (np.interp(np.clip(v, 0, 1), np.linspace(0, 1, 200), fine[:, k]) for k in range(4))
        a = (np.asarray(u) - 0.5) * TAU
        return np.stack([w * np.sin(a), yc - d * np.cos(a), z], -1)
    return skin(name, point, across, along, paint, size, rough, mat)


def resize(k):
    """Makes the finished animal bigger or smaller."""
    for o in bpy.data.objects:
        o.location *= k
        if o.type in ("MESH", "ARMATURE"):
            o.data.transform(Matrix.Scale(k, 4))
    bpy.context.view_layer.update()


def rig(meshes, chains, soft=0.07):
    """One skeleton for painted meshes. chains: for every mesh [(bone, point), ..., (None, end)]; a chain may start with a bone that
    exists already. Every point follows the nearest place of its chain, handed over softly at the joints."""
    bones = bpy.data.objects.new("Rig", bpy.data.armatures.new("Rig"))
    bpy.context.collection.objects.link(bones)
    bpy.context.view_layer.objects.active = bones
    bpy.ops.object.mode_set(mode="EDIT")
    for chain in chains:
        before = None
        for (name, at), (_, to) in zip(chain[:-1], chain[1:]):
            bone = bones.data.edit_bones.get(name)
            if bone is None:
                bone = bones.data.edit_bones.new(name)
                bone.head, bone.tail = Vector(at), Vector(to)
                bone.parent = before
            before = bone
    bpy.ops.object.mode_set(mode="OBJECT")
    for mesh, chain in zip(meshes, chains):
        pts = np.array([at for _, at in chain], float)
        long = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
        co = np.array([v.co for v in mesh.data.vertices])
        best, along = np.full(len(co), 9.0), np.zeros(len(co))
        for k, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
            t = np.clip((co - a) @ (b - a) / np.dot(b - a, b - a), 0, 1)
            far = np.linalg.norm(co - a - t[:, None] * (b - a), axis=1)
            near = far < best
            best[near], along[near] = far[near], (long[k] + t * (long[k + 1] - long[k]))[near]
        left = np.ones(len(co))
        for k, (name, _) in enumerate(chain[:-1]):
            on = step(long[k + 1] - soft, long[k + 1] + soft, along) if k < len(chain) - 2 else np.zeros(len(co))
            weight, left = left * (1 - on), left * on
            group = mesh.vertex_groups.new(name=name)
            for i in np.nonzero(weight > 0.001)[0]:
                group.add([int(i)], float(weight[i]), "REPLACE")
        mesh.parent = bones
        mesh.modifiers.new("Rig", "ARMATURE").object = bones
    return bones


def group(name, parts, at=(0, 0, 0)):
    """An empty node that carries parts."""
    node = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(node)
    node.location = at
    for part in parts:
        part.parent = node
        part.location = Vector(part.location) - Vector(at)
    return node


def face_of(body):
    """The eyes were laid on this body: takes them off it."""
    return [o for o in bpy.data.objects if o.parent == body]


# --- the starfish ---

def starfish():
    # the outline: straight sides from the valleys to round tips
    tip, valley, round_ = 0.198, 0.128, 0.050
    deg = np.radians(np.arange(0, 360, 0.5))
    near = np.abs((deg + math.pi / 5) % (TAU / 5) - math.pi / 5)
    v0 = np.array((math.sin(math.pi / 5), math.cos(math.pi / 5))) * valley
    lean = math.atan2(v0[0], tip - v0[1])
    a = lean + math.asin(min(1, round_ / math.hypot(v0[0], tip - v0[1]))) - math.pi / 2
    touch = np.array((round_ * math.cos(a), tip - round_ * math.sin(a)))
    way = touch - v0
    ray = np.stack([np.sin(near), np.cos(near)], -1)
    side = (v0[0] * way[1] - v0[1] * way[0]) / (ray[:, 0] * way[1] - ray[:, 1] * way[0])
    cap = tip * np.cos(near) + np.sqrt(np.maximum(round_ ** 2 - (tip * np.sin(near)) ** 2, 0))
    r = np.where(near < math.atan2(touch[0], touch[1]), cap, side)
    kernel = np.exp(-(np.arange(-30, 31) / 9.0) ** 2)
    r = np.convolve(np.concatenate([r[-60:], r, r[:60]]), kernel / kernel.sum(), "same")[60:-60]
    line = np.stack([r * np.sin(deg), r * np.cos(deg)], -1)
    line = np.concatenate([line, line[:1]])
    d = np.diff(line, axis=0)
    bend = np.abs(np.diff(np.unwrap(np.arctan2(d[:, 1], d[:, 0])), append=0.0))
    bend[-1] = 0
    run = np.concatenate([[0], np.cumsum(np.hypot(*d.T) + 0.030 * bend)])  # more points at the round tips
    run /= run[-1]

    def point(u, v):
        t = np.pi * np.clip(np.asarray(v, float), 0, 1)
        u = np.asarray(u) % 1.0
        x, z = np.interp(u, run, line[:, 0]), np.interp(u, run, line[:, 1])
        out = np.sin(t) ** 0.85
        long = np.hypot(x, z)
        # a cushion: the ridge of every arm stands up
        return np.stack([x * out, -np.cos(t) * (0.090 - 0.10 * long * out ** 2 * 0.9), z * out + 0.205], -1)

    def paint(p, u, v):
        x, z = p[..., 0], p[..., 2] - 0.205
        c = base(p, "#fb9040")
        far = np.hypot(x, z)
        an = np.arctan2(x, z)
        an = np.abs((an + math.pi / 5) % (TAU / 5) - math.pi / 5)
        c = over(c, step(0.045, 0.0, far * np.sin(an)) * step(0.05, 0.16, far) * 0.55, "#ffb45e")
        c = over(c, step(0.10, 0.02, far) * 0.30, "#ffad5c")
        c = over(c, step(-0.02, 0.05, p[..., 1]) * 0.7, "#e2652c")
        c = over(c, step(0.72, 1.0, np.sin(np.pi * v)) * 0.65, "#e8682e")
        rng = np.random.RandomState(3)
        for k in range(46):  # freckles
            b, d = rng.uniform(0, TAU), rng.uniform(0.09, 0.22)
            w = rng.uniform(0.003, 0.0065)
            c = over(c, (1 - step(0.6, 1.3, np.hypot(x - d * math.sin(b), z - d * math.cos(b)) / w)) * 0.55, "#ffc27c")
        front = p[..., 1] < 0
        q = np.stack([np.abs(x), z], -1)
        c = over(c, (1 - step(0.5, 1.15, np.hypot((q[..., 0] - 0.100) / 0.027, (q[..., 1] + 0.030) / 0.019))) * front * 0.9, "#fb6f5e")
        top, low = -0.032 + 1.2 * x * x, -0.082 + 34.0 * x * x
        inside = step(0.0015, -0.0015, z - top) * step(-0.0015, 0.0015, z - low) * front * (np.abs(x) < 0.036)
        edge = step(0.0065, 0.0035, z - top) * step(-0.0065, -0.0035, z - low) * front * (np.abs(x) < 0.040) * step(0.012, 0.004, low - top)
        c = over(c, edge, "#8c2f1a")
        return over(c, inside * (1 - step(0.8, 1.1, np.hypot(x / 0.024, (z + 0.080) / 0.022))), "#f47d74")
    star = skin("Star", point, 70, 13, paint, 512, 0.6)
    eyes((0.060, -0.088, 0.250), (0.10, -1.0, 0.03), 0.031, 0.039, "#7a4424", "#2a160e", star, 0.06, "#7c2f16", 1.0)
    face = face_of(star)
    light = material("bump", "#ffc075", 0.5)
    bumps = []
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromObject(star, bpy.context.evaluated_depsgraph_get())
    for arm in range(5):
        a = arm * TAU / 5
        for d, w in ((0.118, 0.0125), (0.150, 0.0125), (0.178, 0.0105), (0.204, 0.0080)):
            if arm in (1, 4) and d < 0.12:
                continue
            x, z = d * math.sin(a), d * math.cos(a) + 0.205
            hit = tree.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)))[0]
            bumps.append(blob("bump", (w, w * 0.75, w), (x, hit.y, z), light, around=7, rings=4))
    brow = material("brow", "#b04f22", 0.6)
    for s in (1, -1):
        pts = []
        for x, z in ((0.050, 0.299), (0.063, 0.305), (0.077, 0.300)):
            pts.append((x * s, tree.ray_cast(Vector((x * s, -1, z)), Vector((0, 1, 0)))[0].y - 0.001, z))
        bumps.append(tube("brow", pts, [0.0025, 0.0045, 0.0025], brow, around=5, steps=2))
    star = whole("Star", [star] + bumps)
    bones = bpy.data.objects.new("Rig", bpy.data.armatures.new("Rig"))
    bpy.context.collection.objects.link(bones)
    bpy.context.view_layer.objects.active = bones
    bpy.ops.object.mode_set(mode="EDIT")
    root = bones.data.edit_bones.new("Root")
    root.head, root.tail = (0, 0, 0.205), (0, 0, 0.255)
    for i in range(5):
        a = i * TAU / 5
        bone = bones.data.edit_bones.new("Arm%d" % i)
        bone.head = (0.085 * math.sin(a), 0, 0.205 + 0.085 * math.cos(a))
        bone.tail = (0.24 * math.sin(a), 0, 0.205 + 0.24 * math.cos(a))
        bone.parent = root
    bpy.ops.object.mode_set(mode="OBJECT")
    middle = star.vertex_groups.new(name="Root")
    arms = [star.vertex_groups.new(name="Arm%d" % i) for i in range(5)]
    for v in star.data.vertices:
        x, z = v.co.x, v.co.z - 0.205
        a = math.atan2(x, z) % TAU
        i = int(round(a / (TAU / 5))) % 5
        w = float(step(0.085, 0.175, math.hypot(x, z) * math.cos(a - i * TAU / 5 if i or a < 3 else a - TAU)))
        middle.add([v.index], 1 - w, "REPLACE")
        if w > 0.001:
            arms[i].add([v.index], w, "REPLACE")
    star.parent = bones
    star.modifiers.new("Rig", "ARMATURE").object = bones
    group("Face", face)


# --- the walrus ---

def walrus():
    brown, dark, light = "#b48667", "#8c624b", "#d0a688"

    def body_paint(p, u, v):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        c = base(p, brown)
        c = over(c, step(0.30, 0.0, z) * 0.55, dark)
        c = over(c, spot(p, (0, -0.30, 0.20), (0.20, 0.20, 0.20), 0.8) * 0.75, light)
        for k in range(4):  # folds at the back of the neck
            c = over(c, (1 - step(0.004, 0.012, np.abs(y - 0.10 - 0.055 * k - 0.25 * (0.45 - z)))) * step(0.24, 0.36, z) * step(0.20, 0.08, np.abs(x)) * 0.45, dark)
        return c
    body = loft("Body", [(-0.31, .25, 0, 0), (-0.30, .25, .13, .14), (-0.23, .265, .225, .24), (-0.07, .265, .275, .268), (0.12, .225, .262, .228), (0.30, .17, .195, .172),
                         (0.45, .115, .125, .112), (0.55, .080, .075, .062), (0.60, .070, 0, 0)], body_paint, 28, 18, 256, 0.7)
    pivot(body, (0, 0.10, 0.10))

    def head_paint(p, u, v):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        c = base(p, brown)
        c = over(c, step(0.62, 0.80, z) * 0.45, light)
        c = over(c, spot(p, (-0.09, -0.28, 0.79), (0.045, 0.07, 0.035)) * 0.6, "#d8b8a5")
        c = over(c, step(0.44, 0.34, z) * (y < -0.05) * 0.45, light)
        q = mirror(p)
        c = over(c, spot(q, (0.200, -0.30, 0.540), (0.055, 0.09, 0.036), 0.7) * 0.9, "#ea8f82")
        return over(c, stroke(q[..., 0], z, curve([(0.088, 0.728), (0.112, 0.741), (0.138, 0.730)], 8), 0.0045) * (y < -0.1), "#5b3f33")
    head = turned("Head", [(0.22, -0.10, 0, 0), (0.24, -0.10, .14, .13), (0.33, -0.13, .215, .20), (0.47, -0.165, .236, .222), (0.60, -0.185, .232, .220), (0.71, -0.185, .185, .178),
                           (0.785, -0.18, .105, .10), (0.81, -0.18, 0, 0)], head_paint, 28, 17, 512, 0.65)
    pivot(head, (0, -0.10, 0.34), body)
    eyes((0.122, -0.375, 0.638), (0.48, -0.87, 0.03), 0.049, 0.060, "#8a5636", "#2a1710", head, 0.10, "#4a3026", 0.98)

    def cheek(s):
        def point(u, v):
            a, t = np.asarray(u) * TAU, np.pi * np.clip(np.asarray(v, float), 0, 1)
            return np.stack([s * (0.072 + 0.104 * np.sin(t) * np.cos(a)), -0.388 - 0.098 * np.sin(t) * np.sin(a), 0.515 - 0.090 * np.cos(t)], -1)
        return point

    def cheek_paint(p, u, v):
        c = base(p, "#dab394")
        c = over(c, step(0.52, 0.45, p[..., 2]) * 0.5, "#b98f71")
        for x, z in ((0.045, 0.535), (0.080, 0.548), (0.112, 0.535), (0.062, 0.508), (0.098, 0.508), (0.128, 0.505), (0.045, 0.480), (0.080, 0.478), (0.112, 0.478)):
            c = over(c, (1 - step(0.6, 1.2, np.hypot(np.abs(p[..., 0]) - x, p[..., 2] - z) / 0.0055)) * (p[..., 1] < -0.39), "#6b4a3c")
        return c
    left = skin("cheek", cheek(1), 14, 10, cheek_paint, 256, 0.65)
    face = [left, skin("cheek2", cheek(-1), 14, 10, None, mat=left.data.materials[0])]
    skin_, nose, ivory, hair = material("chin", "#b98c70", 0.7), material("nose", "#4f3a35", 0.35), material("ivory", "#fbf3dc", 0.35), material("hair", "#5a4034", 0.7)
    face.append(blob("chin", (0.080, 0.065, 0.050), (0, -0.370, 0.437), skin_, around=12, rings=7))
    face.append(blob("nose", (0.055, 0.036, 0.036), (0, -0.440, 0.592), nose, around=12, rings=7))
    face.append(blob("shine", (0.016, 0.006, 0.007), (-0.012, -0.470, 0.609), material("shine", "#a48a84", 0.3), around=8, rings=4))
    for s in (1, -1):
        face.append(tube("tusk", [(0.070 * s, -0.425, 0.475), (0.076 * s, -0.452, 0.400), (0.080 * s, -0.450, 0.320), (0.078 * s, -0.435, 0.262)], [0.030, 0.029, 0.023, 0.006], ivory, around=9, steps=4))
        for k in range(3):
            z = 0.545 - 0.032 * k
            face.append(tube("whisker", [(0.120 * s, -0.440, z), (0.195 * s, -0.465, z + 0.008 - 0.010 * k), (0.262 * s, -0.455, z - 0.012 - 0.022 * k)], [0.0042, 0.0034, 0.0016], hair, around=4, steps=2))
    pivot(whole("Muzzle", face), (0, -0.36, 0.52), head)

    def flipper_paint(p, u, v):
        c = base(p, brown)
        c = over(c, step(0.2, 0.9, v) * 0.35, dark)
        across = np.cos(u * TAU)
        for k in (-0.42, 0.0, 0.42):
            c = over(c, (1 - step(0.05, 0.12, np.abs(across - k))) * step(0.70, 0.80, v) * 0.85, "#5f4436")
        return c
    mat = None
    for s, n in ((1, "L"), (-1, "R")):
        arm = leaf("Flipper" + n, [(0.190 * s, -0.130, 0.250), (0.285 * s, -0.170, 0.135), (0.340 * s, -0.255, 0.045), (0.385 * s, -0.370, 0.026)], [0.075, 0.088, 0.088, 0.070], 0.050, mat, up=(0.6 * s, -0.25, 1), across=12, along=10, paint=None if mat else flipper_paint, size=256, round_=0.5)
        mat = arm.data.materials[0]
        pivot(arm, (0.205 * s, -0.135, 0.235), body)
        hind = leaf("Hind" + n, [(0.02 * s, 0.53, 0.070), (0.065 * s, 0.63, 0.045), (0.125 * s, 0.72, 0.030), (0.185 * s, 0.79, 0.028)], [0.050, 0.068, 0.080, 0.060], 0.030, mat, across=10, along=8)
        pivot(hind, (0.02 * s, 0.54, 0.070), body)
    resize(0.86)


# --- the dolphin ---

def dolphin():
    blue, deep, white = "#84aed2", "#6494bf", "#f3f7fa"
    belly = curve([(-0.60, 0.225), (-0.47, 0.235), (-0.33, 0.232), (-0.15, 0.185), (0.05, 0.150), (0.25, 0.180), (0.42, 0.235), (0.60, 0.270)], 40)

    def paint(p, u, v):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        c = base(p, blue)
        c = over(c, step(0.42, 0.60, z) * 0.5, "#9fc6e2")
        c = over(c, step(0.34, 0.18, z) * 0.5, deep)
        c = over(c, step(0.1, 0.6, y) * 0.35, deep)
        c = over(c, step(0.006, -0.006, z - np.interp(y, belly[:, 0], belly[:, 1])), white)
        c = over(c, step(0.14, 0.06, z) * 0.35, "#cfdde8")
        q = mirror(p)
        c = over(c, stroke(y, z, curve([(-0.47, 0.262), (-0.40, 0.258), (-0.345, 0.275), (-0.315, 0.312)], 14), 0.0060) * (q[..., 0] > 0.06), "#3a6794")
        c = over(c, spot(q, (0.235, -0.255, 0.318), (0.08, 0.050, 0.032), 0.7) * 0.85, "#f79a94")
        c = over(c, stroke(y, z, curve([(-0.355, 0.500), (-0.320, 0.515), (-0.285, 0.505)], 8), 0.0050) * (q[..., 0] > 0.1), "#467bad")
        c = over(c, spot(p, (-0.10, -0.38, 0.565), (0.05, 0.05, 0.05)) * 0.8, "#c2e2f8")
        return over(c, spot(p, (-0.15, -0.31, 0.565), (0.022, 0.022, 0.03)) * 0.8, "#c2e2f8")
    body = loft("Body", [(-0.52, .355, 0, 0), (-0.51, .355, .10, .11), (-0.455, .36, .180, .190), (-0.34, .365, .240, .248), (-0.16, .355, .262, .268), (0.02, .330, .240, .240),
                         (0.20, .305, .190, .186), (0.36, .290, .130, .126), (0.49, .288, .086, .082), (0.58, .292, .058, .052), (0.63, .296, 0, 0)], paint, 28, 24, 512, 0.45)
    eyes((0.195, -0.390, 0.400), (0.72, -0.69, 0.02), 0.056, 0.073, "#3f78a8", "#14263c", body, 0.10, "#2b4d70", 1.0)
    face = face_of(body)

    def beak(upper):
        def point(u, v):
            w = np.clip(np.asarray(v, float), 0, 1)
            y = (-0.40 if upper else -0.39) - (0.260 if upper else 0.232) * w
            end = np.sqrt(np.clip(1 - w ** 4.5, 0, 1))
            wide = (0.128 - 0.045 * w) * end
            wide = np.where(w >= 1, 0, wide)
            high = ((0.100 - 0.022 * w + 0.012 * np.sin(w * np.pi)) if upper else (0.066 - 0.014 * w)) * end
            a = np.asarray(u) * TAU
            half = np.where(a < np.pi, a, 0)
            z = 0.262 + 0.018 * w ** 2 + np.sin(half) ** 0.9 * (high if upper else -high)
            x = np.where(a < np.pi, np.cos(half), -1 + (a - np.pi) / np.pi * 2) * wide
            return np.stack([x, y, z], -1)
        return point

    def beak_paint(upper):
        def paint(p, u, v):
            c = base(p, "#90b8d9" if upper else white)
            if upper:
                c = over(c, step(0.30, 0.34, p[..., 2]) * 0.35, "#a9d3f2")
            else:
                c = over(c, step(0.235, 0.20, p[..., 2]) * 0.4, "#cfdde8")
            lip = np.minimum(np.abs(u), np.abs(u - 0.5))
            c = over(c, (1 - step(0.008, 0.020, lip)) * (u < 0.52), "#3a6794")
            return over(c, step(0.505, 0.52, u), "#b04a55")
        return paint
    top = skin("Beak", beak(True), 20, 9, beak_paint(True), 128, 0.45)
    jaw = skin("Jaw", beak(False), 20, 9, beak_paint(False), 128, 0.45)
    tongue = blob("tongue", (0.058, 0.095, 0.020), (0, -0.505, 0.268), material("tongue", "#f58a90", 0.45), around=10, rings=6)
    jaw = pivot(whole("Jaw", [jaw, tongue]), (0, -0.40, 0.255))
    jaw.data.transform(Matrix.Rotation(math.radians(13), 4, "X"))  # a little open: it laughs
    skin_ = material("fin", "#7aa5cb", 0.5)
    fins = [leaf("Dorsal", [(0, -0.04, 0.545), (0, 0.03, 0.655), (0, 0.13, 0.725), (0, 0.225, 0.720)], [0.125, 0.105, 0.070, 0.026], 0.034, skin_, up=(1, 0, 0), across=10, along=8)]
    for s in (1, -1):
        fins.append(leaf("half", [(-0.01 * s, 0.575, 0.292), (0.11 * s, 0.625, 0.300), (0.22 * s, 0.700, 0.305), (0.315 * s, 0.800, 0.300)], [0.060, 0.092, 0.084, 0.038], 0.030, skin_, across=9, along=8))
    flippers = []
    for s, n in ((1, "L"), (-1, "R")):
        fin = leaf("Flipper" + n, [(0.195 * s, -0.17, 0.225), (0.300 * s, -0.12, 0.135), (0.385 * s, -0.04, 0.060), (0.435 * s, 0.05, 0.020)], [0.062, 0.092, 0.082, 0.045], 0.034, skin_, up=(0.6 * s, 0, 1), across=10)
        flippers.append(pivot(fin, (0.215 * s, -0.165, 0.210)))
    body = whole("Body", [body] + fins)
    rig([body], [[("Root", (0, -0.30, 0.31)), ("B1", (0, 0.03, 0.31)), ("B2", (0, 0.22, 0.30)), ("B3", (0, 0.40, 0.29)), ("B4", (0, 0.56, 0.292)), (None, (0, 0.80, 0.30))]])
    # the beach ball it plays with, on the tip of the beak
    colours = [material("ball%d" % i, c, 0.35) for i, c in enumerate(("#f2503f", "#fff6e8", "#ffd23c", "#fff6e8", "#3f8fe0", "#fff6e8"))]
    ball = blob("Ball", (0.135, 0.135, 0.135), (0, 0, 0), colours[0], around=18, rings=10)
    for m in colours[1:]:
        ball.data.materials.append(m)
    for f in ball.data.polygons:
        f.material_index = int((math.atan2(f.center.y, f.center.x) / TAU % 1.0) * 6) % 6
    ball.location = (0, -0.625, 0.480)
    ball.scale = (HIDDEN,) * 3
    group("Front", face + [top, jaw, ball] + flippers)


# --- the jellyfish ---

def jellyfish():
    def paint(p, u, v):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        c = base(p, "#f7a8bf")
        c = over(c, step(0.50, 0.66, z) * 0.6, "#fcc8d6")
        c = over(c, step(0.44, 0.36, z) * 0.55, "#ec88a8")
        c = over(c, step(0.362, 0.352, z) * 0.9, "#d5688f")
        for at, r in (((-0.150, -0.135, 0.575), (0.050, 0.09, 0.028)), ((0.155, -0.125, 0.578), (0.042, 0.09, 0.024)), ((-0.213, -0.110, 0.520), (0.018, 0.06, 0.017)), ((0.222, -0.105, 0.515), (0.017, 0.06, 0.020)),
                      ((0.04, 0.12, 0.62), (0.06, 0.05, 0.05)), ((-0.12, 0.17, 0.56), (0.035, 0.06, 0.03))):
            c = over(c, spot(p, at, r, 0.35) * 0.9, "#ffe9f1")
        q = mirror(p)
        front = y < 0
        c = over(c, spot(q, (0.165, -0.20, 0.422), (0.036, 0.1, 0.018), 0.7) * 0.9, "#fb8587")
        c = over(c, stroke(q[..., 0], z, curve([(0.085, 0.545), (0.106, 0.556), (0.128, 0.548)], 8), 0.0042) * front, "#c65a8f")
        return over(c, stroke(x, z, curve([(-0.032, 0.434), (-0.018, 0.421), (0.0, 0.416), (0.018, 0.421), (0.032, 0.434)], 16), 0.0046) * front, "#8f2f58")
    bell = turned("Bell", [(0.345, 0, 0, 0), (0.338, 0, .16, .16), (0.345, 0, .235, .235), (0.375, 0, .268, .268), (0.43, 0, .274, .274), (0.50, 0, .254, .254), (0.575, 0, .198, .198),
                           (0.63, 0, .112, .112), (0.648, 0, 0, 0)], paint, 32, 20, 512, 0.25)
    pivot(bell, (0, 0, 0.35))
    eyes((0.112, -0.225, 0.480), (0.40, -0.91, 0.05), 0.047, 0.057, "#7c3a63", "#2c1226", bell, 0.08, "#8f2f58", 1.0)

    pink = material("frill", "#f394b3", 0.4)

    def ruffle(u, v):  # down outside, round the edge, up inside
        a = u * TAU
        wave = math.sin(a * 9)
        k, out, down = ((0.0, 0.0, 0.0), (0.45, 0.0, 0.0), (0.85, 0.004, 0.0), (1.0, 0.0, -0.007), (0.9, -0.012, -0.010), (0.3, -0.016, -0.004))[int(round(v * 5))]
        r = 0.216 + k * (0.056 + 0.010 * wave) + out
        return r * math.sin(a), -r * math.cos(a), 0.368 - 0.066 * k ** 1.5 + 0.015 * wave * k + down
    skirt = [sheet("Frill", ruffle, 72, 5, pink, closed=True)]
    pivot(whole("Frill", skirt), (0, 0, 0.35), bell)
    light, dim = material("arm", "#f5a5be", 0.35), material("arm2", "#e58aa8", 0.4)
    arms = []
    for i in range(9):
        a = TAU * (i + 0.5) / 9
        r = 0.165 if i % 2 == 0 else 0.115
        d, s = np.array((math.sin(a), -math.cos(a), 0)), np.array((math.cos(a), math.sin(a), 0))
        long = 0.33 if i % 2 == 0 else 0.29
        pts = []
        for k in range(7):
            t = k / 6
            curl = max(0.0, t - 0.72) ** 2
            pts.append(tuple(d * (r + 0.055 * t + 0.70 * curl + 0.022 * math.sin(t * 6.5 + i)) + s * 0.026 * math.sin(t * 5.5 + i * 2.1) + (0, 0, 0.345 - long * t + 0.55 * curl)))
        arms.append(tube("arm", pts, [0.024, 0.027, 0.026, 0.025, 0.023, 0.018, 0.005], light if i % 2 == 0 else dim, around=7, steps=2, up=tuple(d)))
    pivot(whole("Arms", arms), (0, 0, 0.35))


# --- the narwhal ---

def narwhal():
    blue, deep = "#93c3dc", "#699fc2"
    belly = curve([(-0.60, 0.10), (-0.44, 0.190), (-0.32, 0.235), (-0.12, 0.225), (0.08, 0.180), (0.28, 0.175), (0.42, 0.250), (0.56, 0.350), (0.70, 0.40)], 40)

    def paint(p, u, v):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        c = base(p, blue)
        c = over(c, step(0.52, 0.76, z) * 0.55, "#aed6e8")
        c = over(c, step(0.42, 0.18, z) * 0.55, deep)
        c = over(c, step(0.15, 0.65, y) * 0.45, deep)
        c = over(c, step(0.006, -0.006, z - np.interp(y, belly[:, 0], belly[:, 1])), "#f7eddb")
        c = over(c, step(0.14, 0.02, z) * step(0.4, 0.2, y) * 0.5, "#dfceb4")
        q = mirror(p)
        front = y < -0.2
        c = over(c, spot(q, (0.262, -0.37, 0.372), (0.055, 0.09, 0.034), 0.7) * 0.85, "#f7a19c")
        c = over(c, stroke(x, z, curve([(-0.088, 0.385), (-0.076, 0.370), (-0.040, 0.350), (0.0, 0.343), (0.040, 0.350), (0.076, 0.370), (0.088, 0.385)], 24), 0.0055) * front, "#2c587d")
        c = over(c, stroke(q[..., 0], z, curve([(0.125, 0.588), (0.152, 0.603), (0.180, 0.592)], 8), 0.0050) * front, "#4583ad")
        for at, r in (((0.20, 0.00, 0.700), 0.040), ((0.245, 0.09, 0.640), 0.024), ((0.14, 0.09, 0.725), 0.018), ((0.28, 0.02, 0.625), 0.014), ((-0.20, 0.04, 0.700), 0.034), ((-0.26, 0.10, 0.62), 0.022), ((-0.10, 0.16, 0.70), 0.020),
                      ((-0.28, -0.02, 0.63), 0.013), ((0.05, 0.22, 0.68), 0.022), ((0.18, 0.20, 0.62), 0.016), ((-0.17, 0.22, 0.61), 0.018)):
            c = over(c, spot(p, at, (r, r * 1.1, r), 0.3) * 0.75, "#b9e2f6")
        return over(c, spot(p, (-0.13, -0.32, 0.715), (0.055, 0.045, 0.035)) * 0.75, "#cfecfa")
    body = loft("Body", [(-0.50, .365, 0, 0), (-0.49, .365, .125, .13), (-0.43, .370, .230, .240), (-0.30, .380, .328, .335), (-0.10, .388, .380, .375), (0.09, .380, .345, .335), (0.26, .360, .250, .240),
                         (0.41, .372, .155, .148), (0.53, .425, .100, .094), (0.61, .490, .074, .066), (0.665, .535, 0, 0)], paint, 32, 24, 512, 0.5)
    eyes((0.190, -0.425, 0.455), (0.46, -0.88, 0.03), 0.062, 0.079, "#3f7ba6", "#13283d", body, 0.09, "#2c587d", 1.0)
    face = face_of(body)

    # the horn: a tooth with a spiral
    way = np.array((0, -0.33, 1.0)) / math.hypot(0.33, 1.0)
    foot, x_, y_ = np.array((0, -0.215, 0.690)), np.array((1.0, 0, 0)), np.cross(way, (1.0, 0, 0))

    def horn(u, v):
        a, w = np.asarray(u) * TAU, np.clip(np.asarray(v, float), 0, 1)
        turn = (w * 4.2 - np.asarray(u)) % 1.0
        r = 0.082 * (1 - w) ** 0.85 * (0.86 + 0.27 * np.sin(np.pi * turn) ** 0.7)
        r = np.where(w >= 1, 0, r)
        return foot + way * (w * 0.44)[..., None] + (x_ * np.cos(a)[..., None] + y_ * np.sin(a)[..., None]) * r[..., None]

    def horn_paint(p, u, v):
        turn = (v * 4.2 - u) % 1.0
        c = base(p, "#fbeccb")
        c = over(c, step(0.35, 0.9, turn) * 0.35, "#e9cf9d")
        return over(c, 1 - step(0.05, 0.13, np.minimum(turn, 1 - turn)), "#c39c66")
    spike = skin("Horn", horn, 12, 40, horn_paint, 256, 0.35)
    skin_ = material("fin", "#80b4d0", 0.55)
    fluke = [blob("root", (0.058, 0.050, 0.052), (0, 0.610, 0.505), skin_, around=10, rings=6)]
    for s in (1, -1):
        fluke.append(leaf("half", [(-0.01 * s, 0.61, 0.495), (0.115 * s, 0.655, 0.590), (0.235 * s, 0.710, 0.650), (0.330 * s, 0.785, 0.680)], [0.075, 0.115, 0.100, 0.045], 0.036, skin_, up=(0, -0.5, 1), across=9, along=8))
    flippers = []
    for s, n in ((1, "L"), (-1, "R")):
        fin = leaf("Flipper" + n, [(0.300 * s, -0.16, 0.210), (0.410 * s, -0.14, 0.130), (0.490 * s, -0.08, 0.060), (0.540 * s, 0.01, 0.025)], [0.062, 0.092, 0.088, 0.055], 0.038, skin_, up=(0.6 * s, 0, 1), across=10)
        flippers.append(pivot(fin, (0.325 * s, -0.155, 0.200)))
    body = whole("Body", [body] + fluke)
    rig([body], [[("Root", (0, -0.30, 0.38)), ("B1", (0, 0.10, 0.38)), ("B2", (0, 0.27, 0.37)), ("B3", (0, 0.43, 0.38)), ("B4", (0, 0.58, 0.44)), (None, (0, 0.78, 0.62))]])
    # a ring of little fish that it catches with the horn
    fish, tail, eye_ = material("fish", "#ff9a4d", 0.35), material("fish_tail", "#ffd05c", 0.4), material("fish_eye", "#2b2b36", 0.4)
    ring = []
    for i in range(6):
        a = i * TAU / 6
        there = Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((0.150, 0, 0)) @ Matrix.Rotation(-0.12, 4, "Z")
        for part in (blob("fish", (0.027, 0.058, 0.034), (0, 0, 0), fish, around=8, rings=6), blob("tail", (0.009, 0.030, 0.034), (0, 0.068, 0), tail, taper=0.8, around=6, rings=4),
                     blob("eye", (0.031, 0.008, 0.008), (0, -0.030, 0.008), eye_, around=5, rings=4)):
            part.data.transform(there)
            ring.append(part)
    ring = whole("Ring", ring)
    ring.scale = (HIDDEN,) * 3
    ring.location = tuple(foot + way * 0.16)
    group("Front", face + [spike, ring] + flippers)


# --- the sea monster ---

def seamonster():
    teal, deep, light, pale = "#4fbfae", "#349a90", "#77d8c4", "#b3ecd0"

    def spots(c, p, marks):
        for at, r in marks:
            c = over(c, spot(p, at, (r * 1.2, r * 1.3, r), 0.25) * 0.75, "#2f978e")
        return c

    def body_paint(p, u, v):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        c = base(p, teal)
        c = over(c, step(0.36, 0.52, z) * 0.4, light)
        c = over(c, step(0.26, 0.08, z) * 0.5, deep)
        edge = np.interp(y, [-0.4, -0.2, 0.0, 0.3, 0.6, 1.0], [0.5, 0.33, 0.130, 0.075, 0.09, 0.20])
        c = over(c, step(0.008, -0.008, z - edge) * step(0.20, 0.18, np.abs(x) - 0.15 * step(-0.2, 0.1, y)), pale)
        marks = [((s * 0.17, 0.02, 0.430), 0.040) for s in (1, -1)]
        for s in (1, -1):
            marks += [((s * 0.10, 0.12, 0.475), 0.024), ((s * 0.215, 0.13, 0.375), 0.026), ((s * 0.15, 0.21, 0.40), 0.020), ((s * 0.235, 0.00, 0.35), 0.017), ((s * 0.17, 0.30, 0.33), 0.022), ((s * 0.10, 0.36, 0.34), 0.016), ((s * 0.12, 0.46, 0.26), 0.018), ((s * 0.09, 0.58, 0.22), 0.013)]
        return spots(c, p, marks)
    body = loft("Body", [(-0.25, .235, 0, 0), (-0.24, .235, .10, .11), (-0.18, .242, .195, .205), (-0.06, .255, .265, .253), (0.10, .252, .272, .255), (0.29, .222, .215, .202), (0.47, .182, .150, .138),
                         (0.65, .160, .105, .098), (0.83, .178, .070, .068), (0.97, .235, .040, .042), (1.05, .290, 0, 0)], body_paint, 26, 24, 512, 0.55)
    line = curve([(0, 0.02, 0.145), (0, -0.155, 0.345), (0, -0.260, 0.57), (0, -0.265, 0.75), (0, -0.245, 0.90)], 60)
    run = np.linspace(0, 1, 60)

    def neck_point(u, v):
        w = np.clip(np.asarray(v, float), 0, 1)
        at = np.stack([np.interp(w, run, line[:, k]) for k in range(3)], -1)
        d = np.stack([np.interp(w, run[1:] - run[1] / 2, np.diff(line[:, k])) for k in range(3)], -1)
        d /= np.linalg.norm(d, axis=-1, keepdims=True)
        side = np.broadcast_to(np.array((1.0, 0, 0)), d.shape)
        front = np.cross(side, d)
        r = smooth(w, (0, 0.25, 0.5, 0.75, 1), (0.195, 0.205, 0.138, 0.108, 0.108))
        a = (np.asarray(u) - 0.5) * TAU
        return at + side * (np.sin(a) * r)[..., None] - front * (np.cos(a) * r * 1.02)[..., None]

    def neck_paint(p, u, v):
        c = base(p, teal)
        a = np.abs(u - 0.5) * 360
        # the belly side: down the throat
        front = np.minimum(a, 180) if neck_front else 180 - a
        c = over(c, step(0.36, 0.52, p[..., 2]) * step(0.85, 0.5, v) * 0.4, light)  # like the body
        c = over(c, step(0.26, 0.08, p[..., 2]) * 0.5, deep)
        c = over(c, step(56, 52, front) * step(1.0, 0.86, v), pale)
        for k, s in ((0.90, 26), (0.80, 40), (0.70, 24), (0.60, 42), (0.50, 28)):
            c = over(c, (1 - step(0.7, 1.15, np.hypot((180 - front - s) / 11, (v - k) / 0.026))) * 0.75, "#2f978e")
        return c
    probe = neck_point(np.array(0.5), np.array(0.6))
    neck_front = probe[1] < np.interp(0.6, run, line[:, 1])
    neck = skin("Neck", neck_point, 18, 16, neck_paint, 256, 0.55)
    at = np.array((0.0, -0.300, 0.985))

    def head_point(u, v):
        a, t = (np.asarray(u) - 0.5) * TAU, np.pi * np.clip(np.asarray(v, float), 0, 1)
        n = np.stack([np.sin(t) * np.sin(a), -np.sin(t) * np.cos(a), -np.cos(t)], -1)
        ahead = np.clip(-n[..., 1], 0, 1)
        snout = ahead ** 1.45 * step(0.80, -0.10, n[..., 2])
        size = np.stack([0.158 * (1 + 0.10 * snout), 0.150 * (1 + 0.66 * snout), 0.152 * (1 + 0.16 * snout)], -1)
        return at + n * size - np.stack([0 * snout, 0 * snout, 0.022 * snout], -1)

    def head_paint(p, u, v):
        x, y, z = p[..., 0], p[..., 1], p[..., 2] - at[2]
        c = base(p, teal)
        c = over(c, step(0.02, 0.13, z) * 0.45, light)
        c = over(c, step(-0.045, -0.12, z) * 0.35, deep)
        c = over(c, spot(p, (-0.055, -0.38, 1.115), (0.04, 0.045, 0.04)) * 0.7, "#a9ecdc")
        q = mirror(p)
        c = over(c, stroke(y, z, curve([(-0.62, -0.076), (-0.50, -0.083), (-0.43, -0.075), (-0.375, -0.050), (-0.355, -0.030)], 20), 0.0046) * (y < -0.34), "#1c6a68")
        c = over(c, spot(q, (0.150, -0.335, 0.945), (0.06, 0.036, 0.022), 0.7) * 0.9, "#f79f98")
        c = over(c, spot(q, (0.034, -0.555, 0.990), (0.0085, 0.05, 0.0095), 0.2), "#1f7a74")
        c = over(c, stroke(y, z, curve([(-0.400, 0.112), (-0.375, 0.114), (-0.345, 0.098)], 8), 0.0038) * (q[..., 0] > 0.05), "#26857d")
        for y0, z0, r in ((-0.20, 0.05, 0.016), (-0.185, 0.0, 0.013), (-0.21, 0.09, 0.012), (-0.175, -0.05, 0.011)):
            c = over(c, (1 - step(0.7, 1.15, np.hypot(y - y0, z - z0) / r)) * 0.75, "#2f978e")
        return c
    head = skin("Head", head_point, 26, 16, head_paint, 512, 0.5)
    pivot(head, (0, -0.250, 0.890))
    eyes((0.120, -0.405, 1.018), (0.64, -0.77, 0.03), 0.045, 0.057, "#2f7f8c", "#0f2b33", head, 0.10, "#195a58", 1.0)
    head.scale = (1.13,) * 3
    ridge, back = material("ridge", "#39a598", 0.55), []
    for k in range(12):
        y = 0.00 + 0.078 * k
        zc = np.interp(y, [-0.10, 0.10, 0.29, 0.47, 0.65, 0.83, 0.97], [0.258 + 0.255, 0.507, 0.424, 0.320, 0.258, 0.246, 0.277])
        w = float(np.interp(k, [0, 3, 6, 11], [0.052, 0.070, 0.050, 0.026]))
        back.append(blob("ridge", (0.020, w * 0.80, w), (0, y, zc), ridge, around=7, rings=5))
    for k in range(5):  # and up the neck
        w = 0.30 + 0.145 * k
        q = np.array([np.interp(w, run, line[:, i]) for i in range(3)])
        r = float(smooth(np.array(w), (0, 0.25, 0.5, 0.75, 1), (0.195, 0.205, 0.138, 0.108, 0.108)))
        d = np.array((0, 1.0, 0.0)) if w > 0.5 else np.array((0, 0.93, 0.36))
        back.append(blob("ridge", (0.016, 0.026, 0.040), tuple(q + d * r), ridge, around=7, rings=5))
    skin_ = material("fin", "#46b3a4", 0.55)
    fins = []
    for s, n in ((1, "L"), (-1, "R")):
        fins.append(pivot(leaf("Front" + n, [(0.205 * s, -0.13, 0.185), (0.320 * s, -0.12, 0.110), (0.430 * s, -0.05, 0.045), (0.510 * s, 0.05, 0.020)], [0.070, 0.095, 0.088, 0.050], 0.040, skin_, up=(0.5 * s, 0, 1), across=10, along=8), (0.225 * s, -0.13, 0.175)))
        fins.append(pivot(leaf("Back" + n, [(0.150 * s, 0.33, 0.150), (0.235 * s, 0.38, 0.090), (0.320 * s, 0.45, 0.040), (0.380 * s, 0.53, 0.020)], [0.055, 0.072, 0.066, 0.038], 0.032, skin_, up=(0.5 * s, 0, 1), across=9, along=7), (0.165 * s, 0.33, 0.140)))
    body = whole("Body", [body] + back[:12])
    neck = whole("Neck", [neck] + back[12:])
    points = [tuple(line[int(round(k * 59))]) for k in (0.0, 0.28, 0.52, 0.76, 1.0)]
    rig([body, neck], [[("Root", (0, -0.10, 0.25)), ("T1", (0, 0.22, 0.235)), ("T2", (0, 0.42, 0.19)), ("T3", (0, 0.62, 0.16)), ("T4", (0, 0.82, 0.178)), (None, (0, 1.05, 0.29))],
                       [("Root", points[0]), ("N1", points[1]), ("N2", points[2]), ("N3", points[3]), (None, points[4])]])
    group("Front", fins)


ALL = {"starfish": starfish, "walrus": walrus, "dolphin": dolphin, "jellyfish": jellyfish, "narwhal": narwhal, "seamonster": seamonster}
if __name__ == "__main__":
    for pet in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ALL):
        reset()
        ALL[pet]()
        export("pets/" + pet)
