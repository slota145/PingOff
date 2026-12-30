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
GRID = 7      # so many points along a block tell what is solid
SMALL = 1.3   # less surface than that (m2): it goes with its neighbour
HOUSES = ["t_flats", "t_icecream", "t_pool", "t_play", "t_museum", "t_fountain",
          "t_fire", "t_windmill", "t_lighthouse", "t_castle", "t_rocket", "t_cupcake", "t_aquarium", "t_pizza", "t_wheel", "t_treehouse", "t_stars", "t_toys"]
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
                    out.append((np.hstack([p[t] + at, n[t], c[t][:, :3]]), "lit" if kind == "soft" and c.shape[1] > 3 and c[t][:, 3].max() < 0.5 else kind))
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


def inside(points, corners):
    """Which points lie inside the building: how often its skin goes round them (triangles x 3 x 3)."""
    out = []
    for p in points:
        a, b, c = (corners[:, k] - p for k in range(3))
        la, lb, lc = (np.sqrt((q * q).sum(axis=1)) for q in (a, b, c))
        det = (a * np.cross(b, c)).sum(axis=1)
        flat = la * lb * lc + (a * b).sum(axis=1) * lc + (b * c).sum(axis=1) * la + (c * a).sum(axis=1) * lb
        out.append(np.arctan2(det, flat).sum() / (2 * np.pi) > 0.5)
    return np.array(out)


def filling(low, corners):
    """A lump a bit smaller than the block: what one sees where it has broken off. It fills only what is solid; low = the lowest corner of the cell.
    Thin things (bars, flags, sails) get none."""
    line = np.linspace(0.04, CELL - 0.04, GRID)
    grid = np.array([(x, y, z) for x in line for y in line for z in line]) + low
    full = inside(grid, corners)
    if full.sum() < 8:
        return [], []

    def hull(points):
        lump = bmesh.new()
        for q in points:
            lump.verts.new(q)
        bmesh.ops.convex_hull(lump, input=lump.verts)
        out = [([tuple(v.co) for v in f.verts], tuple(f.normal)) for f in lump.faces]
        lump.free()
        return out
    ways = np.array([(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) != (0, 0, 0)], float)
    solid = grid[full]
    far = solid[np.unique(np.argmax(solid @ ways.T, axis=0))]

    def shrunk(points):
        mid = (points.min(axis=0) + points.max(axis=0)) / 2
        return hull(mid + (points - mid) * 0.94)
    faces = shrunk(far)
    if not full.all() and faces:
        t = [(a / 5, b / 5) for a in range(6) for b in range(6 - a)]
        spots = [np.array(f[0]) + (np.array(f[k]) - f[0]) * u + (np.array(f[k + 1]) - f[0]) * v for f, _ in faces for k in range(1, len(f) - 1) for u, v in t]
        if not inside(np.unique(np.round(spots, 3), axis=0), corners).all():  # a corner that goes in: the biggest box that fits
            cube, best = full.reshape(GRID, GRID, GRID), (0, None)
            spans = [(a, b) for a in range(GRID) for b in range(a + 1, GRID)]
            for x0, x1 in spans:
                for y0, y1 in spans:
                    plate = cube[x0:x1 + 1, y0:y1 + 1].all(axis=(0, 1))
                    for z0, z1 in spans:
                        size = (x1 - x0) * (y1 - y0) * (z1 - z0)
                        if size > best[0] and plate[z0:z1 + 1].all():
                            best = (size, (x0, x1, y0, y1, z0, z1))
            if best[1] is None:
                return [], []
            q = best[1]
            far = np.array([(line[q[i]], line[q[2 + k]], line[q[4 + m]]) for i in (0, 1) for k in (0, 1) for m in (0, 1)]) + low
            faces = shrunk(far)
    return [f for f, _ in faces], [n for _, n in faces]


def broken(name):
    faces = read(os.path.join(FOLDER, name + ".glb"))
    every = np.vstack([f[0][:, :3] for f in faces])
    # what sticks out a bit (awnings, steps) stays with the outer blocks
    count = np.maximum(1, np.ceil((np.array([np.ptp(every[:, 0]), every[:, 1].max(), np.ptp(every[:, 2])]) - (1.0, 0.6, 1.0)) / CELL).astype(int))
    mid = [(every[:, 0].max() + every[:, 0].min()) / 2, 0, (every[:, 2].max() + every[:, 2].min()) / 2]
    start = [mid[0] - count[0] * CELL / 2, 0.0, mid[2] - count[2] * CELL / 2]
    corners = np.array([f[0][:, :3] for f in faces])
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

        def turned(q):  # Godot -> Blender
            return Vector((q[0], -q[2], q[1]))
        whole, color = 0.0, np.zeros(3)
        for piece, kind in cells[c]:
            clay.faces.append(([turned(q[:3]) for q in piece], [turned(q[3:6]).normalized() for q in piece], [np.clip(q[6:9], 0, 1) for q in piece], kind if kind in ("shine", "lit") else "soft"))
            a = area(piece)
            whole += a
            color += a * piece[:, 6:9].mean(axis=0)
        color /= whole
        lump, normals = filling(at - CELL / 2, corners)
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
