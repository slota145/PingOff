"""Where a sticker lies on every kart: a thin skin pressed on the bonnet, both sides and the back, with the picture's corners at its corners, and where a tail
is mounted. Reads the finished karts, writes assets/models/kart/stickers.glb (a node for every kart) and looks.json (tail: x, y, z in the game).
tools/blender/build.sh kart_stickers.py   (after changing a kart)"""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
from shapes import reset  # noqa: E402

KARTS = "red sledge fish bath egg rocket pirate donut dino fire monster royal plow blocks log hover cake shell pumpkin".split()
SKIP = ("Wheel", "Steer", "Sway", "Spin", "Glow", "Glass")
GRID = 9
# where it looks (into the kart), what is up on the picture, half the size, where its middle may be: x, y, z from .. to (the front is -y)
SPOTS = {
    "bonnet": ((0, 0.45, -1), (0, 1, 0.4), 0.27, ((0, 0), (-2.0, -1.15), (2.2, 2.2))),
    "left": ((-1, 0, 0), (0, 0, 1), 0.23, ((2, 2), (-0.55, 0.75), (0.42, 0.85))),
    "right": ((1, 0, 0), (0, 0, 1), 0.23, ((-2, -2), (-0.55, 0.75), (0.42, 0.85))),
    "back": ((0, -1, 0), (0, 0, 1), 0.21, ((0, 0), (2.5, 2.5), (0.40, 0.95))),
}
# karts on which the search finds a poor place: (kart, spot) -> middle, or None for no sticker there
FIXED = {("rocket", "back"): None, ("pumpkin", "bonnet"): None}
# the tail stands on the back deck; by hand where something else is there
TAILS = {"log": [0.0, 1.14, -1.12]}


def pressed(tree, middle, way, up, half):
    """The skin: its points or None, and how flat the place is (small = good)."""
    way = Vector(way).normalized()
    right = way.cross(Vector(up)).normalized()
    top = right.cross(way)
    points, depth, tilt, missed = [], [], 0.0, 0
    for j in range(GRID):
        for i in range(GRID):
            u, v = 2 * i / (GRID - 1) - 1, 2 * j / (GRID - 1) - 1
            start = Vector(middle) + right * u * half + top * v * half
            start -= way * 3.0 if abs(way.z) > 0.5 else Vector()
            hit = tree.ray_cast(start, way, 9.0)
            if hit[0] is None:
                missed += 1
                points.append(None)
                continue
            points.append(hit[0] - way * 0.014)
            depth.append((hit[0] - Vector(middle)).dot(way))
            tilt += 1.0 + hit[1].dot(way)
    if missed or not depth:
        return points, 99.0
    # how far it is from a smooth bowed sheet
    d = np.array(depth).reshape(GRID, GRID)
    jumps = max(np.abs(np.diff(d, axis=0)).max(), np.abs(np.diff(d, axis=1)).max())
    return points, tilt / len(depth) + 6.0 * jumps + 0.6 * (d.max() - d.min())


def best(tree, spot, name):
    way, up, half, (xs, ys, zs) = SPOTS[spot]
    if (name, spot) in FIXED:
        middle = FIXED[(name, spot)]
        return (None, 0.0) if middle is None else pressed(tree, middle, way, up, half)
    found, score = None, 99.0
    for y in np.arange(ys[0], ys[1] + 0.01, 0.05):
        for z in np.arange(zs[0], zs[1] + 0.01, 0.075):
            points, bad = pressed(tree, (xs[0], y, z), way, up, half)
            bad += 0.15 * abs(y - 0.1) if spot in ("left", "right") else 0.0
            if bad < score:
                found, score = points, bad
    return found, score


def skin(all_points):
    verts, faces, corners = [], [], []
    for points in all_points:
        base = len(verts)
        verts += points
        corners += [(i / (GRID - 1), j / (GRID - 1)) for j in range(GRID) for i in range(GRID)]
        faces += [(base + j * GRID + i, base + j * GRID + i + 1, base + (j + 1) * GRID + i + 1, base + (j + 1) * GRID + i) for j in range(GRID - 1) for i in range(GRID - 1)]
    mesh = bpy.data.meshes.new("skin")
    mesh.from_pydata([tuple(v) for v in verts], [], faces)
    layer = mesh.uv_layers.new(name="UVMap")
    for loop in mesh.loops:
        layer.data[loop.index].uv = corners[loop.vertex_index]
    for p in mesh.polygons:
        p.use_smooth = True
    return mesh


def run():
    skins, tails = {}, {}
    folder = os.path.join(shapes.OUT, "kart")
    for name in KARTS:
        reset()
        bpy.ops.import_scene.gltf(filepath=os.path.join(folder, "car_%s.glb" % name))
        verts, faces = [], []
        for o in bpy.data.objects:
            if o.type == "MESH" and not o.name.startswith(SKIP):
                base = len(verts)
                verts += [o.matrix_world @ v.co for v in o.data.vertices]
                faces += [[base + i for i in p.vertices] for p in o.data.polygons]
        tree = BVHTree.FromPolygons(verts, faces)
        good = []
        for spot in SPOTS:
            points, score = best(tree, spot, name)
            print("model sticker", name, spot, "%.2f" % score)
            if points and score < (1.55 if spot == "bonnet" else 1.2):
                good.append([tuple(p) for p in points])
        skins[name] = good
        if name in TAILS:
            tails[name] = TAILS[name]
        else:
            tops = [(tree.ray_cast(Vector((x, y, 3)), Vector((0, 0, -1)))[0], y) for y in (0.95, 1.05, 1.15) for x in (-0.2, 0.0, 0.2)]
            tops = [(hit.z, y) for hit, y in tops if hit is not None]
            z = float(np.median([t[0] for t in tops]))
            tails[name] = [0.0, round(z - 0.02, 3), -1.05]
        print("model tail", name, tails[name])
    reset()
    for name in KARTS:
        if skins[name]:
            o = bpy.data.objects.new(name, skin(skins[name]))
            bpy.context.collection.objects.link(o)
    shapes.export("kart/stickers")
    with open(os.path.join(folder, "looks.json"), "w") as out:
        out.write("{\n" + ",\n".join('\t"%s": {"tail": %s}' % (k, json.dumps(tails[k])) for k in KARTS) + "\n}\n")


if __name__ == "__main__":
    run()
