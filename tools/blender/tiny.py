"""Makes the tiny penguins of the penguin crowd: assets/models/flock/penguin_*.glb, for a hundred of them at once, drawn as one MultiMesh.
Run through tools/blender/build.sh: tiny.py (all, a few minutes) or "tiny.py kaniek king". Needs the full model only (see light.py, whose tools it borrows).

A whole penguin is one mesh with one material. Which part a point belongs to stands in its first UV: x = part (0 body, 1 and 2 feet, 3 and 4 wings,
5 head), y = the height of the joint; second UV: x and z of the joint. The shader assets/shaders/flock.gdshader moves the parts with it."""
import json
import os
import struct
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import light  # noqa: E402
from light import CARE, GLASS, SOLID, Mesh, Model, both_sides, corners, matrix, simplify, soup_of, together  # noqa: E402
from shapes import OUT  # noqa: E402

TRIANGLES = 620
MOST = 820  # for those with many small things
# materials so small or thin that they would only eat the triangles of everything else
LEAVE = {
    "domka": ("pearl", "gold_dark", "glint"),
    "gocha": ("silver", "robe_edge", "gown_fold", "boa_light", "boa_violet", "glove_tip", "magic_core", "hair_top", "lash", "iris_ring", "tongue", "mouth"),
    "kacha": ("stitch", "apron_edge", "pan", "pan_rim", "pan_inside", "wood", "wood_dark", "hair_top", "lash", "lid", "iris_ring", "tongue", "mouth"),
}
MORE = {"gocha": 1080, "kacha": 1080}  # long hair and layers of clothes
PARTS = {"FootL": 1, "FootR": 2, "WingL": 3, "WingR": 4, "Head": 5}


def tiny(name):
    model = Model(os.path.join(OUT, "penguin_%s.glb" % name))
    nodes = model.nodes
    names = [x["name"] for x in nodes]
    soups, joints = {}, {0: np.zeros(3)}
    before = 0
    for i, x in enumerate(nodes):
        if "mesh" not in x or names[i].startswith("Happy") or ("Prop" in names[i] and "scale" in x):
            continue
        if name in LEAVE:
            mesh = model.info["meshes"][x["mesh"]]
            mesh["primitives"] = [p for p in mesh["primitives"] if model.info["materials"][p["material"]]["name"] not in LEAVE[name]]
            if not mesh["primitives"]:
                continue
        s = soup_of(model, x, False)
        before += len(s.at)
        s = s.chosen((s.kind != GLASS) | (s.color[:, 0, 3] > 0.35))
        if not len(s.at):
            continue
        s.kind[:] = SOLID
        m, up, part = np.eye(4), i, 0
        while up is not None:
            m = matrix(nodes[up]) @ m
            if part == 0 and names[up] in PARTS:
                part = PARTS[names[up]]
            up = model.above.get(up)
        soups.setdefault(part, []).append((names[i], s.moved(m)))
    for i, x in enumerate(nodes):
        if names[i] in PARTS:
            m, up = np.eye(4), i
            while up is not None:
                m = matrix(nodes[up]) @ m
                up = model.above.get(up)
            joints[PARTS[names[i]]] = m[:3, 3]
    mesh, order = Mesh(), []
    for part, items in soups.items():
        for title, s in items:
            covers = [o for p, others in soups.items() for t, o in others if t != title and p in (part, 0)]
            s, sight = both_sides(s, covers)
            mesh.add(s, len(order), next((c for k, c in CARE.items() if title.startswith(k)), 1.0) * (1.5 if title.startswith("Eye") else 1.0), sight)
            order.append(part)
    mesh.ready()
    error = simplify(mesh, TRIANGLES, np.ones(len(order), bool), MORE.get(name, MOST))
    at, out, color, index, ones, twos = [], [], [], [], [], []
    count = 0
    for k, part in enumerate(order):
        if not (mesh.part == k).any():
            continue
        a, o, c, i = corners(mesh, mesh.part == k)
        at.append(a)
        out.append(o / np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-9))
        color.append(np.array(c, np.uint8))
        index.append(i.astype(int) + count)
        j = joints[part]
        ones.append(np.tile([part, j[1]], (len(a), 1)))
        twos.append(np.tile([j[0], j[2]], (len(a), 1)))
        count += len(a)
    at = np.concatenate(at).astype(np.float32)
    data, views, accessors = bytearray(), [], []

    def store(array, kind, wide, goal, **more):
        while len(data) % 4:
            data.append(0)
        views.append({"buffer": 0, "byteOffset": len(data), "byteLength": array.nbytes, "target": goal})
        data.extend(array.tobytes())
        accessors.append({"bufferView": len(views) - 1, "componentType": kind, "count": array.size // light.WIDE[wide], "type": wide, **more})
        return len(accessors) - 1
    use = {"POSITION": store(at, 5126, "VEC3", 34962, min=at.min(0).tolist(), max=at.max(0).tolist()),
           "NORMAL": store(np.concatenate(out).astype(np.float32), 5126, "VEC3", 34962),
           "COLOR_0": store(np.concatenate(color), 5121, "VEC4", 34962, normalized=True),
           "TEXCOORD_0": store(np.concatenate(ones).astype(np.float32), 5126, "VEC2", 34962),
           "TEXCOORD_1": store(np.concatenate(twos).astype(np.float32), 5126, "VEC2", 34962)}
    index = store(np.concatenate(index).astype(np.uint16), 5123, "SCALAR", 34963)
    while len(data) % 4:
        data.append(0)
    info = {"asset": {"version": "2.0", "generator": "tools/blender/tiny.py"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"name": "Penguin", "mesh": 0}],
            "meshes": [{"name": "Penguin", "primitives": [{"attributes": use, "indices": index, "material": 0}]}], "materials": [{"name": "tiny"}],
            "accessors": accessors, "bufferViews": views, "buffers": [{"byteLength": len(data)}]}
    text = json.dumps(info, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    folder = os.path.join(OUT, "flock")
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "penguin_%s.glb" % name), "wb") as file:
        file.write(struct.pack("<4sII", b"glTF", 2, 28 + len(text) + len(data)))
        file.write(struct.pack("<I4s", len(text), b"JSON") + text)
        file.write(struct.pack("<I4s", len(data), b"BIN\0") + data)
    print("model tiny %s: %d -> %d triangles, %d points, %d kB, error %.1f mm" % (name, before, len(mesh.tri), len(at), (len(text) + len(data)) // 1024, error * 1000), flush=True)


if __name__ == "__main__":
    chosen = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sorted(
        f[8:-4] for f in os.listdir(OUT) if f.startswith("penguin_") and f.endswith(".glb"))
    for one in chosen:
        tiny(one)
