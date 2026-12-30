"""Cuts the new buildings of the town (site_town.py) into blocks, so that they can be knocked down like the old houses:
assets/models/site/c_{flats,icecream,pool,play,museum,fountain}.glb, one node for every block with its origin in the middle of its cell, and breaks.json
(where every block belongs, its colour). Every cut is closed (site_solid.py) and the cells in the very middle become blocks of bricks (b_stuff, a 1 behind
the colour), so that a house is never hollow. i_<house>.glb: thick walls, floors and undersides for the parts on the hook of the crane.
Usage: tools/blender/build.sh "site_break.py [inside] [t_flats ...]" (inside = only i_<house>.glb; after every change of site_town.py)"""
import fcntl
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
from site_clay import FOLDER, Clay, linear, made, reset  # noqa: E402
from site_solid import BOARD, DEEP, STEP, UNDER, WALL, WOOD, WOOD_WALL, Solid, loops, shrunk, triangles  # noqa: E402

CELL = 1.6
FINE = round(CELL / STEP)
STUFF = "#e6b184"  # what houses are made of inside, with a bit of their own colour
SMALL = 1.3   # less surface than that (m2): it goes with its neighbour
HOUSES = ["t_flats", "t_icecream", "t_pool", "t_play", "t_museum", "t_fountain",
          "t_fire", "t_windmill", "t_lighthouse", "t_castle", "t_rocket", "t_cupcake", "t_aquarium", "t_pizza", "t_wheel", "t_treehouse", "t_stars", "t_toys"]
FACES, OWNER = {}, {}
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
    out, owner = [], []

    def walk(i, at, of):
        node = doc["nodes"][i]
        of = int(node["name"][4:]) if node["name"].startswith("Part") and node["name"][4:].isdigit() else of if node["name"][:4] != "Spin" else -1
        at = at + np.array(node.get("translation", [0, 0, 0]))
        assert "rotation" not in node and "scale" not in node, node["name"]
        if node["name"] == "Water":
            return
        if "mesh" in node:
            for part in doc["meshes"][node["mesh"]]["primitives"]:
                owner.extend([of] * (doc["accessors"][part["indices"]]["count"] // 3))
                p, n, c = [numbers(part["attributes"][k]) for k in ("POSITION", "NORMAL", "COLOR_0")]
                kind = KINDS[doc["materials"][part["material"]]["name"]]
                for t in numbers(part["indices"]).reshape(-1, 3):
                    out.append((np.hstack([p[t] + at, n[t], c[t][:, :3]]), "lit" if kind == "soft" and c.shape[1] > 3 and c[t][:, 3].max() < 0.5 else kind))
        for k in node.get("children", []):
            walk(k, at, of)
    for i in doc["scenes"][0]["nodes"]:
        walk(i, np.zeros(3), -1)
    OWNER[os.path.basename(path)[:-4]] = owner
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


def html(color):
    return "#%02x%02x%02x" % tuple(int(round(255 * (12.92 * x if x < 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055))) for x in np.clip(color, 0, 1))


def area(poly):
    p = poly[:, :3]
    return sum(np.linalg.norm(np.cross(p[i] - p[0], p[i + 1] - p[0])) / 2 for i in range(1, len(p) - 1))


def turned(q):  # Godot -> Blender
    return Vector((q[0], -q[2], q[1]))


def flat(clay, rings, axis, where, start, way, color, least=0.05):
    """A flat face across an axis that looks up or down it (way = 1 or -1)."""
    u, v = [k for k in range(3) if k != axis]
    n = np.zeros(3)
    n[axis] = way
    for t in triangles(rings, least):
        p = np.empty((3, 3))
        p[:, axis] = where
        for k in range(3):
            p[k, u], p[k, v] = start[u] + t[k][0] * STEP, start[v] + t[k][1] * STEP
        if np.dot(np.cross(p[1] - p[0], p[2] - p[0]), n) < 0:
            p = p[::-1]
        clay.faces.append(([turned(q) for q in p], [turned(n)] * 3, [np.array(color, float)] * 3, "soft"))


def parts_of(name):
    """Where the parts of a house begin and what box each has: [(origin, low, high)]."""
    data = open(os.path.join(FOLDER, name + ".glb"), "rb").read()
    doc = json.loads(data[20:20 + struct.unpack("<I", data[12:16])[0]])
    out = {}

    def box(node, at):
        at = at + np.array(node.get("translation", [0, 0, 0]))
        for part in doc["meshes"][node["mesh"]]["primitives"] if "mesh" in node else ():
            a = doc["accessors"][part["attributes"]["POSITION"]]
            yield at + a["min"]
            yield at + a["max"]
        for k in node.get("children", []):
            yield from box(doc["nodes"][k], at)
    for node in doc["nodes"]:
        if node["name"].startswith("Part") and node["name"][4:].isdigit():
            b = np.array(list(box(node, np.zeros(3))))
            out[int(node["name"][4:])] = (np.array(node.get("translation", [0, 0, 0]), float), b.min(axis=0), b.max(axis=0))
    return [out[k] for k in range(len(out))]


def insides(name):
    """Walls, floors and undersides of the parts, one node for every part with the same origin."""
    parts = parts_of(name)
    start = np.zeros(3)
    clays = [Clay() for _ in parts]

    def cut_of(k, ground, way):
        """The cut of this part alone just above (way 1) or below (-1) that height."""
        _, low, high = parts[k]
        some = []
        for (poly, _), of in zip(FACES[name], OWNER[name]):
            if of == k:
                half = cut(poly, 1, ground)[way > 0]
                if half is not None:
                    some += [half[[0, i, i + 1], :3] for i in range(1, len(half) - 1)]
        solid, y = Solid(np.array(some), ground), ground + 0.03 * way
        return solid.section(1, y, start, low, high)
    for k, (at, low, high) in enumerate(parts):
        under = cut_of(k, at[1], 1)
        flat(clays[k], loops(under.values()), 1, at[1] + 0.02, start, -1, linear(UNDER), 3.0)
        above = [q for q in parts[k + 1:] if q[0][1] > at[1] + 0.3 and q[0][1] < high[1] + 0.1]
        if not above:
            continue
        y = above[0][0][1] - 0.02
        whole = cut_of(k, y + 0.02, -1)
        room = shrunk(whole, WALL / STEP)
        hole = loops(room.values())
        flat(clays[k], loops(whole.values()) + [r[::-1] for r in hole], 1, y, start, 1, linear(WOOD_WALL))
        for ring in hole:
            for a, b in zip(ring, ring[1:] + ring[:1]):
                p = [np.array((q[0] * STEP, h, q[1] * STEP)) for q, h in ((a, y), (b, y), (b, y - DEEP), (a, y - DEEP))]
                n = np.array((-(b[1] - a[1]), 0, b[0] - a[0]), float)  # into the room
                if np.dot(np.cross(p[1] - p[0], p[2] - p[0]), n) < 0:
                    p = p[::-1]
                clays[k].faces.append(([turned(q) for q in p], [turned(n / np.linalg.norm(n))] * 4, [np.array(linear(WOOD_WALL)) * 0.86] * 4, "soft"))
        boards = {}
        for c, p in room.items():
            boards.setdefault(int(c[0] * STEP // BOARD), []).append(p)
        for b, some in boards.items():
            flat(clays[k], loops(some), 1, y - DEEP, start, 1, linear(WOOD[b % 2]))
    for k, clay in enumerate(clays):
        if clay.faces:
            made("Part%d" % k, [clay.part()], tuple(turned(parts[k][0])))
    print("model i_%s: %d parts, %d triangles" % (name[2:], len(parts), sum(len(f[0]) - 2 for c in clays for f in c.faces)))


def broken(name, solid):
    faces = FACES[name]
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
    home = {c: c for c in cells}
    much = {c: sum(area(p) for p, _ in f) for c, f in cells.items()}
    for c in sorted(cells, key=lambda q: much[q]):
        if much[c] >= SMALL:
            break
        near = [q for q in cells if q != c and sum(abs(a - b) for a, b in zip(q, c)) == 1]
        if near:
            best = max(near, key=lambda q: much[q] + 3.0 * (q[1] < c[1]))
            cells[best] += cells.pop(c)
            much[best] += much.pop(c)
            home = {a: best if b == c else b for a, b in home.items()}
    # the very middle: cells without any skin
    rest = [(x, y, z) for x in range(count[0]) for y in range(count[1]) for z in range(count[2]) if (x, y, z) not in home]
    middle = [c for c, yes in zip(rest, solid.inside([[start[k] + (c[k] + 0.5) * CELL for k in range(3)] for c in rest])) if yes]
    skin = sum(area(p) * p[:, 6:9].mean(axis=0) for p, _ in faces) / sum(area(p) for p, _ in faces)
    stuff = np.array(linear(STUFF)) * 0.72 + skin * 0.28
    lids = {c: Clay() for c in cells}
    low, high = every.min(axis=0), every.max(axis=0)
    for axis in range(3):
        u, v = [k for k in range(3) if k != axis]
        for k in range(0 if axis == 1 else 1, count[axis]):
            groups = {}
            for (i, j), p in solid.section(axis, start[axis] + k * CELL + (0.03 if k == 0 else 0), start, low, high).items():
                groups.setdefault((min(max(i // FINE, 0), count[u] - 1), min(max(j // FINE, 0), count[v] - 1)), []).append(p)
            for (i, j), some in groups.items():
                c = [0, 0, 0]
                c[u], c[v] = i, j
                pair = []
                for step in (k - 1, k):
                    c[axis] = step
                    pair.append(home.get(tuple(c)))
                if pair[0] == pair[1]:
                    continue
                rings = loops(some)
                for one, way in zip(pair, (1, -1)):
                    if one is not None:
                        flat(lids[one], rings, axis, start[axis] + k * CELL + (0.03 if k == 0 else 0), start, way, np.clip(stuff * (0.94 + 0.12 * (sum(one) % 2)), 0, 1))
    out, sides = {}, 0
    for c in sorted(cells):
        at = np.array([start[k] + (c[k] + 0.5) * CELL for k in range(3)])
        clay = Clay()
        whole, color = 0.0, np.zeros(3)
        for piece, kind in cells[c]:
            clay.faces.append(([turned(q[:3]) for q in piece], [turned(q[3:6]).normalized() for q in piece], [np.clip(q[6:9], 0, 1) for q in piece], kind if kind in ("shine", "lit") else "soft"))
            a = area(piece)
            whole += a
            color += a * piece[:, 6:9].mean(axis=0)
        color /= whole
        clay.faces += lids[c].faces
        made("C_%d_%d_%d" % c, [clay.part()], tuple(turned(at)))
        out["%d_%d_%d" % c] = [round(float(x), 3) for x in at] + [html(color)]
        sides += sum(len(f[0]) - 2 for f in clay.faces)
    for c in middle:
        out["%d_%d_%d" % c] = [round(float(start[k] + (c[k] + 0.5) * CELL), 3) for k in range(3)] + [html(stuff), 1]
    print("model %s: %d blocks, %d in the middle, %d triangles, %s" % (name, len(out), len(middle), sides, count))
    return {"size": [int(x) for x in count], "blocks": out}


if __name__ == "__main__":
    path = os.path.join(FOLDER, "breaks.json")
    asked = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for one in [q for q in asked if q != "inside"] or HOUSES:
        FACES[one] = read(os.path.join(FOLDER, one + ".glb"))
        reset()
        insides(one)
        bpy.context.view_layer.update()
        shapes.export("site/i_" + one[2:])
        if "inside" in asked:
            continue
        solid = Solid(np.array([f[0][:, :3] for f in FACES[one]]))
        reset()
        numbers = broken(one, solid)
        bpy.context.view_layer.update()
        shapes.export("site/c_" + one[2:])
        with open(path, "a+") as f:  # several of these may run at once
            fcntl.flock(f, fcntl.LOCK_EX)
            f.seek(0)
            known = json.loads(f.read() or "{}")
            known[one] = numbers
            f.truncate(0)
            f.write("{\n" + ",\n".join("\t%s: %s" % (json.dumps(k), json.dumps(known[k])) for k in sorted(known)) + "\n}\n")
