"""Cuts the new buildings of the town (site_town.py) into blocks, so that they can be knocked down like the old houses:
assets/models/site/c_{flats,icecream,pool,play,museum,fountain}.glb, one node for every block with its origin in the middle of its cell, and breaks.json
(where every block belongs, its colour). Every block gets a filling, so that it is never hollow.
Usage: tools/blender/build.sh "site_break.py [t_flats ...]" (after every change of site_town.py)"""
import json
import os
import struct
import sys

import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh  # noqa: E402
import bpy  # noqa: E402
import shapes  # noqa: E402
from site_clay import FOLDER, Clay, made, reset  # noqa: E402

CELL = 1.6
SMALL = 1.3   # less surface than that (m2): it goes with its neighbour
HOUSES = ["t_flats", "t_icecream", "t_pool", "t_play", "t_museum", "t_fountain"]
KINDS = {"paint": "soft", "paint_shine": "shine", "paint_glow": "glow"}


def read(path):
    """All triangles of a glb where they stand: (points, normals, colours, kind), Godot's axes. Water is left out."""
    data = open(path, "rb").read()
    size = struct.unpack("<I", data[12:16])[0]
    doc, blob = json.loads(data[20:20 + size]), data[28 + size:]

    def numbers(i):
        a = doc["accessors"][i]
        view = doc["bufferViews"][a["bufferView"]]
        kind = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}[a["componentType"]]
        wide = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
        out = np.frombuffer(blob, kind, a["count"] * wide, view.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, wide)
        return out / np.iinfo(kind).max if a.get("normalized") else out
    out = []

    def walk(i, at):
        node = doc["nodes"][i]
        at = at + np.array(node.get("translation", [0, 0, 0]))
        assert "rotation" not in node and "scale" not in node, node["name"]
        if node["name"] == "Water":
            return
        if "mesh" in node:
            for part in doc["meshes"][node["mesh"]]["primitives"]:
                p, n, c = [numbers(part["attributes"][k]) for k in ("POSITION", "NORMAL", "COLOR_0")]
                kind = KINDS[doc["materials"][part["material"]]["name"]]
                for t in numbers(part["indices"]).reshape(-1, 3):
                    out.append((np.hstack([p[t] + at, n[t], c[t][:, :3]]), kind))
        for k in node.get("children", []):
            walk(k, at)
    for i in doc["scenes"][0]["nodes"]:
        walk(i, np.zeros(3))
    return out


def cut(poly, axis, where):
    """A polygon (rows: place, normal, colour) in two: below and above."""
    off = poly[:, axis] - where
    if (off <= 1e-6).all():
        return poly, None
    if (off >= -1e-6).all():
        return None, poly
    low, high = [], []
    for i in range(len(poly)):
        a, b, da, db = poly[i], poly[(i + 1) % len(poly)], off[i], off[(i + 1) % len(poly)]
        if da <= 0:
            low.append(a)
        if da >= 0:
            high.append(a)
        if da * db < 0:
            q = a + (b - a) * (da / (da - db))
            low.append(q)
            high.append(q)
    return (np.array(low) if len(low) > 2 else None), (np.array(high) if len(high) > 2 else None)


def area(poly):
    p = poly[:, :3]
    return sum(np.linalg.norm(np.cross(p[i] - p[0], p[i + 1] - p[0])) / 2 for i in range(1, len(p) - 1))


def filling(points, pieces):
    """A lump a bit smaller than the block: what one sees where it has broken off. It stays behind walls, doors and windows (what balconies and frames stick out does not count)."""
    points = points.copy()
    for axis in range(3):
        for way in (-1, 1):
            walls = sorted((way * p[:, axis].mean(), area(p)) for p in pieces if way * p[:, 3 + axis].mean() > 0.8)
            whole = sum(a for _, a in walls)
            if whole < 0.25:
                continue
            some = 0.0
            for depth, a in walls:  # the innermost ones that are more than a trifle
                some += a
                if some > 0.08 * whole:
                    break
            points[:, axis] = way * np.minimum(way * points[:, axis], depth - 0.05)
    ways = np.array([(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) != (0, 0, 0)], float)
    far = points[np.unique(np.argmax(points @ ways.T, axis=0))]
    mid = (points.min(axis=0) + points.max(axis=0)) / 2
    lump = bmesh.new()
    for q in mid + (far - mid) * 0.95:
        lump.verts.new(q)
    bmesh.ops.convex_hull(lump, input=lump.verts)
    out = [[tuple(v.co) for v in f.verts] for f in lump.faces]
    normals = [tuple(f.normal) for f in lump.faces]
    lump.free()
    return out, normals


def broken(name):
    faces = read(os.path.join(FOLDER, name + ".glb"))
    every = np.vstack([f[0][:, :3] for f in faces])
    # what sticks out a bit (awnings, steps) stays with the outer blocks
    count = np.maximum(1, np.ceil((np.array([np.ptp(every[:, 0]), every[:, 1].max(), np.ptp(every[:, 2])]) - (1.0, 0.6, 1.0)) / CELL).astype(int))
    mid = [(every[:, 0].max() + every[:, 0].min()) / 2, 0, (every[:, 2].max() + every[:, 2].min()) / 2]
    start = [mid[0] - count[0] * CELL / 2, 0.0, mid[2] - count[2] * CELL / 2]
    cells = {}
    for poly, kind in faces:
        todo = [((), poly)]
        for axis in range(3):
            done = []
            for cell, rest in todo:
                for k in range(count[axis]):
                    if rest is None:
                        break
                    if k == count[axis] - 1:
                        done.append((cell + (k,), rest))
                        break
                    low, rest = cut(rest, axis, start[axis] + (k + 1) * CELL)
                    if low is not None:
                        done.append((cell + (k,), low))
            todo = done
        for cell, piece in todo:
            if area(piece) > 1e-6:
                cells.setdefault(cell, []).append((piece, kind))
    # crumbs go with the biggest neighbour, rather with one below
    much = {c: sum(area(p) for p, _ in f) for c, f in cells.items()}
    for c in sorted(cells, key=lambda q: much[q]):
        if much[c] >= SMALL:
            break
        near = [q for q in cells if q != c and sum(abs(a - b) for a, b in zip(q, c)) == 1]
        if near:
            best = max(near, key=lambda q: much[q] + 3.0 * (q[1] < c[1]))
            cells[best] += cells.pop(c)
            much[best] += much.pop(c)
    out, sides = {}, 0
    for c in sorted(cells):
        at = np.array([start[k] + (c[k] + 0.5) * CELL for k in range(3)])
        clay = Clay()
        points = np.vstack([p[:, :3] for p, _ in cells[c]])  # made() moves them to the middle

        def turned(q):  # Godot -> Blender
            return Vector((q[0], -q[2], q[1]))
        whole, color = 0.0, np.zeros(3)
        for piece, kind in cells[c]:
            clay.faces.append(([turned(q[:3]) for q in piece], [turned(q[3:6]).normalized() for q in piece], [np.clip(q[6:9], 0, 1) for q in piece], kind if kind == "shine" else "soft"))
            a = area(piece)
            whole += a
            color += a * piece[:, 6:9].mean(axis=0)
        color /= whole
        lump, normals = filling(points, [p for p, _ in cells[c]])
        for f, n in zip(lump, normals):
            clay.faces.append(([turned(q) for q in f], [turned(n)] * len(f), [np.clip(color * 0.72, 0, 1)] * len(f), "soft"))
        made("C_%d_%d_%d" % c, [clay.part()], tuple(turned(at)))
        srgb = [int(round(255 * (12.92 * x if x < 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055))) for x in color]
        out["%d_%d_%d" % c] = [round(float(x), 3) for x in at] + ["#%02x%02x%02x" % tuple(srgb)]
        sides += sum(len(f[0]) - 2 for f in clay.faces)
    print("model %s: %d blocks, %d triangles, %s" % (name, len(out), sides, count))
    return {"size": [int(x) for x in count], "blocks": out}


if __name__ == "__main__":
    path = os.path.join(FOLDER, "breaks.json")
    for one in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else HOUSES):
        reset()
        numbers = broken(one)
        bpy.context.view_layer.update()
        shapes.export("site/c_" + one[2:])
        known = json.load(open(path)) if os.path.exists(path) else {}
        known[one] = numbers
        with open(path, "w") as f:
            f.write("{\n" + ",\n".join("\t%s: %s" % (json.dumps(k), json.dumps(known[k])) for k in sorted(known)) + "\n}\n")
