"""Makes the light twins of the penguins: assets/models/light/penguin_*.glb, for many penguins at once seen from about 6 m and farther.
Run through tools/blender/build.sh (penguins.py runs it by itself for everything it builds):
tools/blender/build.sh light.py            all of them (about 4 minutes)
tools/blender/build.sh "light.py kaniek"   only these

Reads the finished full model, so nothing has to be made by hand for a new species, and the full model stays as it is:
1. Paintings become colours of points: the skin is divided finer where the painting has an edge. Only a pattern repeated many times
   (a checked shirt) stays a picture.
2. Parts that never move by themselves are melted together: both eyes into one (EyeR and HappyR stay as empty nodes), and the
   smallest dangling things, when there are more than PARTS of them.
3. What nobody can see (the back of an eye in the head, the end of a tuft in the skin) is thrown away.
4. The rest is simplified to TRIANGLES triangles (MOST for the richest): again and again the point whose loss changes the shape and the
   colours least is moved onto its neighbour (quadric errors in the space x, y, z, r, g, b).
Points carry sRGB colours; alpha tells how rough or glowing they are (see scripts/world/penguin_light.gdshader).
Names, places and turns of the nodes are those of the full model: scripts/world/penguin.gd moves both.
"""
import json
import math
import os
import struct
import sys
import tempfile

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapes import OUT  # noqa: E402

TRIANGLES = 4000
MOST = 5000  # for those that would lose more than ROUGH metres
ROUGH = 0.008
# laughing eyes and things that come and go in tricks: not seen most of the time, so not counted above
HIDDEN_SHARE = 0.18
PARTS = 10  # draw calls at rest
COLOR = 0.13  # metres: a change from black to white is as bad as a shape wrong by so much
GLOW = 4.0  # the strongest glow alpha can tell
FINEST = 0.014  # metres: how finely a painting is followed
COARSE = 0.035  # no detail of a painting may hide between points so far apart
CARE = {"Eye": 2.6, "Happy": 1.5, "Head": 1.25, "Jaw": 1.2, "Hold": 1.4}  # more important than others
SINK = 0.007  # metres: what is nearly hidden goes so deep, or it would stick out through the coarser things over it
SOFT = 1.0  # how firmly the edge round thrown away triangles stays in its place
ENOUGH = 5  # rays that get out (of about 20): seen well; below 2: not seen
SOLID, GLASS, PICTURE = 0, 1, 2
TYPES = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
WIDE = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


# --- reading the full model ---

class Model:
    def __init__(self, path):
        with open(path, "rb") as file:
            raw = file.read()
        size = struct.unpack("<I", raw[12:16])[0]
        self.info = json.loads(raw[20:20 + size])
        self.data = raw[28 + size:]
        self.nodes = self.info["nodes"]
        self.above = {c: i for i, n in enumerate(self.nodes) for c in n.get("children", [])}
        self.pictures = {}
        self.kept = None  # the repeated picture: which, its size, roughness

    def numbers(self, index):
        a = self.info["accessors"][index]
        view = self.info["bufferViews"][a["bufferView"]]
        start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
        wide = WIDE[a["type"]]
        return np.frombuffer(self.data, TYPES[a["componentType"]], a["count"] * wide, start).reshape(-1, wide)

    def picture(self, texture):
        source = self.info["textures"][texture]["source"]
        if source not in self.pictures:
            view = self.info["bufferViews"][self.info["images"][source]["bufferView"]]
            start = view.get("byteOffset", 0)
            with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as file:
                file.write(self.data[start:start + view["byteLength"]])
            image = bpy.data.images.load(file.name)
            pixels = np.empty(image.size[0] * image.size[1] * 4, np.float32)
            image.pixels.foreach_get(pixels)
            self.pictures[source] = pixels.reshape(image.size[1], image.size[0], 4)[::-1].copy()  # rows from the top, as in glTF
            os.unlink(file.name)
        return self.pictures[source]

    def look(self, index):
        """What a material looks like: linear colours, pictures or None, glow, alpha, roughness."""
        m = self.info["materials"][index]
        p = m.get("pbrMetallicRoughness", {})
        base = p.get("baseColorFactor", [1, 1, 1, 1])
        power = m.get("extensions", {}).get("KHR_materials_emissive_strength", {}).get("emissiveStrength", 1.0)
        glow = np.array(m.get("emissiveFactor", [0, 0, 0]), float) * power
        return {
            "color": np.array(base[:3], float), "alpha": base[3] if m.get("alphaMode") == "BLEND" else 1.0,
            "glass": m.get("alphaMode") == "BLEND", "double": m.get("doubleSided", False), "source": p.get("baseColorTexture"), "glow": glow, "rough": p.get("roughnessFactor", 1.0),
            "picture": self.picture(p["baseColorTexture"]["index"]) if "baseColorTexture" in p else None,
            "glow_picture": self.picture(m["emissiveTexture"]["index"]) if "emissiveTexture" in m else None}


def matrix(node):
    m = np.eye(4)
    if "rotation" in node:
        x, y, z, w = node["rotation"]
        m[:3, :3] = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
    m[:3, :3] = m[:3, :3] * node.get("scale", [1, 1, 1])
    m[:3, 3] = node.get("translation", [0, 0, 0])
    return m


def to_linear(c):
    return np.where(c <= 0.04045, c / 12.92, ((np.maximum(c, 0) + 0.055) / 1.055) ** 2.4)


def to_srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def sample(picture, uv):
    high, wide = picture.shape[:2]
    x, y = uv[..., 0] * wide - 0.5, uv[..., 1] * high - 0.5
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = (x - i)[..., None], (y - j)[..., None]
    i0, i1, j0, j1 = i % wide, (i + 1) % wide, np.clip(j, 0, high - 1), np.clip(j + 1, 0, high - 1)
    return (picture[j0, i0] * (1 - fx) + picture[j0, i1] * fx) * (1 - fy) + (picture[j1, i0] * (1 - fx) + picture[j1, i1] * fx) * fy


def paint(look, uv):
    """The colours of points: r, g, b (sRGB), alpha as the shader wants it."""
    shape = uv.shape[:-1]
    color = np.ones(shape + (3,)) * look["color"]
    alpha = np.ones(shape) * look["alpha"]
    if look["picture"] is not None:
        found = sample(look["picture"], uv)
        color = color * to_linear(found[..., :3])
        if look["glass"]:
            alpha = alpha * found[..., 3]
    glow = np.ones(shape + (3,)) * look["glow"]
    if look["glow_picture"] is not None:
        glow = glow * to_linear(sample(look["glow_picture"], uv)[..., :3])
    if look["glass"]:
        return np.concatenate([to_srgb(color), alpha[..., None]], -1)
    if look["glow"].max() <= 0:
        return np.concatenate([to_srgb(color), np.full(shape + (1,), 0.49 * min(look["rough"], 1.0))], -1)
    both = color + glow
    both = both / np.maximum(1.0, both.max(-1, keepdims=True))
    k = glow.sum(-1) / np.maximum(both.sum(-1), 1e-4)
    return np.concatenate([to_srgb(both), (0.5 + 0.5 * np.clip(k / GLOW, 0, 1))[..., None]], -1)


# --- the parts ---

FIELDS = {"at": (3, 3), "out": (3, 3), "color": (3, 4), "painted": (), "kind": (), "double": ()}


class Soup:
    """Triangles with corners: places, normals, colours, and per triangle: painted, kind (SOLID, GLASS, PICTURE), seen from both sides."""

    def __init__(self, **fields):
        for name, shape in FIELDS.items():
            setattr(self, name, fields.get(name, np.zeros((0,) + shape, float if shape else int)))

    def changed(self, **fields):
        return Soup(**dict({name: getattr(self, name) for name in FIELDS}, **fields))

    def moved(self, m):
        out = self.out @ np.linalg.inv(m[:3, :3])
        return self.changed(at=self.at @ m[:3, :3].T + m[:3, 3], out=out / np.maximum(np.linalg.norm(out, axis=-1, keepdims=True), 1e-9))

    def chosen(self, which):
        return Soup(**{name: getattr(self, name)[which] for name in FIELDS})

    def turned(self):
        """The same seen from the back."""
        return self.changed(at=self.at[:, ::-1], out=-self.out[:, ::-1], color=self.color[:, ::-1])


def together(soups):
    return Soup(**{name: np.concatenate([getattr(s, name) for s in soups]) for name in FIELDS})


def finer(at, out, uv, look):
    """Divides triangles where the painting has edges. Neighbours decide the same for their common side (same ends, same colours)."""
    for _ in range(5):
        color = paint(look, uv)
        ends = [(0, 1), (1, 2), (2, 0)]
        cut = np.zeros((len(at), 3), bool)
        for k, (i, j) in enumerate(ends):
            long = np.linalg.norm(at[:, i] - at[:, j], axis=-1)
            bend = np.zeros(len(at))
            for t in (0.25, 0.5, 0.75):
                between = paint(look, uv[:, i] * (1 - t) + uv[:, j] * t)
                bend = np.maximum(bend, np.abs(between - color[:, i] * (1 - t) - color[:, j] * t).max(-1))
            cut[:, k] = (bend > 0.045) & (long > FINEST * 1.5) | (long > COARSE)
        if not cut.any():
            break

        def middle(a, k):
            return (a[:, ends[k][0]] + a[:, ends[k][1]]) / 2
        new = []
        corners = [(a, [a[:, 0], a[:, 1], a[:, 2], middle(a, 0), middle(a, 1), middle(a, 2)]) for a in (at, out, uv)]
        code = cut @ np.array([1, 2, 4])
        pieces = {0: [(0, 1, 2)], 1: [(0, 3, 2), (3, 1, 2)], 2: [(0, 1, 4), (0, 4, 2)], 4: [(0, 1, 5), (5, 1, 2)],
                  3: [(3, 1, 4), (0, 3, 4), (0, 4, 2)], 6: [(4, 2, 5), (0, 1, 4), (0, 4, 5)], 5: [(0, 3, 5), (3, 1, 2), (3, 2, 5)],
                  7: [(0, 3, 5), (3, 1, 4), (5, 4, 2), (3, 4, 5)]}
        for case, tris in pieces.items():
            which = code == case
            for tri in tris:
                new.append([np.stack([c[i][which] for i in tri], axis=1) for _, c in corners])
        at, out, uv = (np.concatenate([n[i] for n in new]) for i in range(3))
        out = out / np.maximum(np.linalg.norm(out, axis=-1, keepdims=True), 1e-9)
    return at, out, uv


def soup_of(model, node, pictures=True):
    """pictures: a pattern repeated many times stays a picture; otherwise it becomes colours of points like the rest."""
    soups = []
    for p in model.info["meshes"][node["mesh"]]["primitives"]:
        tri = model.numbers(p["indices"]).reshape(-1, 3).astype(int)
        look = model.look(p["material"])
        at = model.numbers(p["attributes"]["POSITION"])[tri].astype(float)
        out = model.numbers(p["attributes"]["NORMAL"])[tri].astype(float)
        uv = model.numbers(p["attributes"]["TEXCOORD_0"])[tri].astype(float) if "TEXCOORD_0" in p["attributes"] else np.zeros(at.shape[:2] + (2,))
        painted = look["picture"] is not None or look["glow_picture"] is not None
        kind = GLASS if look["glass"] else SOLID
        if pictures and painted and np.ptp(uv.reshape(-1, 2), axis=0).max() > 3.0:
            kind = PICTURE
            assert model.kept is None or model.kept[0] == look["source"], "only one repeated picture for a penguin"
            if model.kept is None:
                e = [at[:, k] - at[:, 0] for k in (1, 2)]
                f = [uv[:, k] - uv[:, 0] for k in (1, 2)]
                size = np.linalg.norm(np.cross(*e), axis=1).sum() / np.abs(f[0][:, 0] * f[1][:, 1] - f[0][:, 1] * f[1][:, 0]).sum()
                model.kept = (look["source"], math.sqrt(size) / COLOR, look["rough"])
            # places in the picture take the room of the colours, measured like them
            color = np.concatenate([uv * model.kept[1], np.zeros(uv.shape)], -1)
        else:
            if painted:
                at, out, uv = finer(at, out, uv, look)
            color = paint(look, uv)
        n = len(at)
        soups.append(Soup(at=at, out=out, color=color, painted=np.full(n, int(painted)), kind=np.full(n, kind), double=np.full(n, int(look["double"]))))
    return together(soups)


def pieces(s):
    """For every triangle: the piece it hangs together with (corners in one place with normals that are not opposite), and whether
    the same cloth is there once more, seen from the other side."""
    keys = np.round(s.at / 2e-5).astype(np.int64) @ np.array([1, 2097169, 4398050705407], dtype=np.int64)
    group = list(range(len(keys)))

    def top(i):
        while group[i] != i:
            group[i] = group[group[i]]
            i = group[i]
        return i
    spots = {}
    for i, k in np.ndindex(keys.shape):
        here = spots.setdefault(int(keys[i, k]), [])
        for o, j in here:
            if o @ s.out[i, k] > -0.5:
                group[top(i)] = top(j)
                break
        else:
            here.append((s.out[i, k], i))
    twice = np.array([all(any(o @ s.out[i, k] < -0.9 for o, _ in spots[int(keys[i, k])]) for k in range(3)) for i in range(len(keys))])
    return np.array([top(i) for i in range(len(keys))]), twice


AROUND = [np.array((math.sqrt(1 - z * z) * math.cos(a), z, math.sqrt(1 - z * z) * math.sin(a)))
          for z, a in ((1 - 2 * (i + 0.5) / 40, i * 2.39996) for i in range(40))]


def seen(s, covers, twice):
    """How many rays (up to ENOUGH) get out from the front of every triangle past everything opaque of the same part (and covers)."""
    walls = together([s.chosen(s.kind != GLASS)] + covers)
    tree = BVHTree.FromPolygons(walls.at.reshape(-1, 3).tolist(), np.arange(len(walls.at) * 3).reshape(-1, 3).tolist())
    out = np.zeros(len(s.at), int)
    flat = np.cross(s.at[:, 1] - s.at[:, 0], s.at[:, 2] - s.at[:, 0])
    flat /= np.maximum(np.linalg.norm(flat, axis=-1, keepdims=True), 1e-12)
    middles = s.at.mean(1) + flat * np.where(twice, 6e-3, 4e-4)[:, None]  # (the other side of a cloth is divided in another way)
    ways = np.array(AROUND)
    for i in range(len(out)):
        steep = ways @ flat[i]
        for k in np.argsort(-steep):
            if steep[k] < 0.05 or out[i] == ENOUGH:
                break
            out[i] += tree.ray_cast(middles[i], AROUND[k])[0] is None
    return out


def both_sides(s, covers):
    """The light penguin is painted from the front only: a cloth of one layer whose back can be seen gets a second one.
    Returns the triangles and how well each is seen."""
    piece, twice = pieces(s)
    front, back = seen(s, covers, twice), seen(s.turned(), covers, twice)
    area = np.linalg.norm(np.cross(s.at[:, 1] - s.at[:, 0], s.at[:, 2] - s.at[:, 0]), axis=1)
    more, inside_out = np.zeros(len(front), bool), np.zeros(len(front), bool)
    for p in np.unique(piece[(s.double == 1) & ~twice & (back > 1)]):
        mine = piece == p
        if area[mine & (back > 1)].sum() > 0.2 * area[mine].sum():
            more[mine] = True
            inside_out[mine] = area[mine & (front > 1)].sum() < 0.05 * area[mine].sum()
    return together([s.chosen(~inside_out), s.chosen(more).turned()]), np.concatenate([front[~inside_out], back[more]])


# --- simplifying ---

class Mesh:
    """All parts of a penguin with points used by many triangles."""

    def __init__(self):
        self.at, self.color, self.outs = [], [], []
        self.tri, self.part, self.solid, self.painted, self.kind, self.lost = [], [], [], [], [], []
        self.care, self.sight = [], []

    def add(self, s, part, care, sight):
        """Joins corners in the same place that look in a similar way. Triangles next to thrown away ones have soft borders."""
        spots = {}
        keys = np.round(s.at / 2e-5).astype(np.int64)
        for i in range(len(s.at)):
            row = []
            for k in range(3):
                key = (int(keys[i, k, 0]), int(keys[i, k, 1]), int(keys[i, k, 2]))
                found = -1
                for v in spots.setdefault(key, []):
                    if any(o @ s.out[i, k] > -0.5 for o, _ in self.outs[v]) and (
                            s.kind[i] != PICTURE or np.abs(self.color[v][0] / max(self.color[v][1], 1) - s.color[i, k]).max() < 0.05):
                        found = v
                        break
                if found < 0:
                    found = len(self.at)
                    spots[key].append(found)
                    self.at.append(s.at[i, k])
                    self.color.append([np.zeros(4), 0])
                    self.outs.append([])
                    self.care.append(care)
                    self.sight.append(0)
                self.sight[found] = max(self.sight[found], int(sight[i]))
                for o in self.outs[found]:
                    if o[0] @ s.out[i, k] / np.linalg.norm(o[0]) > 0.87:
                        o[1] += 1
                        o[0] = o[0] + s.out[i, k]
                        break
                else:
                    self.outs[found].append([s.out[i, k].copy(), 1])
                if s.painted[i]:
                    self.color[found][0] = self.color[found][0] + s.color[i, k]
                    self.color[found][1] += 1
                row.append(found)
            if len(set(row)) < 3:
                continue
            self.tri.append(row)
            self.part.append(part)
            self.solid.append(s.color[i, 0])
            self.painted.append(s.painted[i])
            self.kind.append(s.kind[i])
            self.lost.append(sight[i] < 2)

    def ready(self):
        self.at = np.array(self.at)
        for i, (c, n) in enumerate(self.color):
            self.color[i] = c / n if n else np.zeros(4)
        self.color = np.array(self.color)
        for name in ("tri", "part", "solid", "painted", "kind", "lost", "care", "sight"):
            setattr(self, name, np.array(getattr(self, name)))
        for outs in self.outs:
            for o in outs:
                o[0] = o[0] / max(np.linalg.norm(o[0]), 1e-9)
        self.painted = self.painted == 1
        deep = 1 - np.minimum(self.sight / ENOUGH, 1)
        self.at = self.at - np.array([o[0][0] for o in self.outs]) * (deep * SINK)[:, None]
        self.care = self.care * (1 - 0.5 * deep)
        # hidden triangles go, but the ring next to the visible ones stays: rays do not see everything
        shown = np.zeros(len(self.at), bool)
        shown[self.tri[~self.lost].ravel()] = True
        keep = shown[self.tri].any(1)
        self.soft = np.zeros(len(self.at), bool)
        self.soft[self.tri[~keep].ravel()] = True
        self.keep(keep)

    def keep(self, which):
        for name in ("tri", "part", "solid", "painted", "kind", "lost"):
            setattr(self, name, getattr(self, name)[which])


def quadrics(m):
    """The error of moving each point, as a sum over its triangles: planes in x y z (and colours for paintings), weighted by area."""
    n = len(m.at)
    full, line, rest, weight = np.zeros((n, 6, 6)), np.zeros((n, 6)), np.zeros(n), np.zeros(n)
    spot = np.concatenate([m.at, m.color[:, :3] * COLOR], 1)
    p = [spot[m.tri[:, k]] for k in range(3)]
    flat = [q * np.where(m.painted, 1.0, 0.0)[:, None] ** (np.arange(6) >= 3) for q in p]
    e1 = flat[1] - flat[0]
    e1 /= np.maximum(np.linalg.norm(e1, axis=1, keepdims=True), 1e-12)
    e2 = flat[2] - flat[0]
    e2 -= (e2 * e1).sum(1, keepdims=True) * e1
    e2 /= np.maximum(np.linalg.norm(e2, axis=1, keepdims=True), 1e-12)
    unit = np.tile(np.eye(6), (len(m.tri), 1, 1))
    unit[~m.painted, 3:] = 0
    cross = np.cross(p[1][:, :3] - p[0][:, :3], p[2][:, :3] - p[0][:, :3])
    area = np.linalg.norm(cross, axis=1) / 2
    normal = cross / np.maximum(area[:, None] * 2, 1e-12)

    def put(which, a, origin, w):
        b = -np.einsum("nij,nj->ni", a, origin)
        c = -np.einsum("ni,ni->n", b, origin)
        np.add.at(full, which, a * w[:, None, None])
        np.add.at(line, which, b * w[:, None])
        np.add.at(rest, which, c * w)
    a = unit - e1[:, :, None] * e1[:, None, :] - e2[:, :, None] * e2[:, None, :]
    for k in range(3):
        put(m.tri[:, k], a, flat[0], area)
        np.add.at(weight, m.tri[:, k], area)
    # borders: open ones and those between two colours; a wall stands on them
    side = np.concatenate([m.tri[:, [0, 1]], m.tri[:, [1, 2]], m.tri[:, [2, 0]]])
    owner = np.tile(np.arange(len(m.tri)), 3)
    key = np.sort(side, axis=1) @ np.array([n, 1])
    order = np.argsort(key, kind="stable")
    first = np.r_[True, key[order][1:] != key[order][:-1]]
    group = np.cumsum(first) - 1
    count = np.bincount(group)
    start = np.flatnonzero(first)
    a_, b_ = order[start], order[np.minimum(start + 1, len(order) - 1)]
    differ = (count == 2) & (np.abs(m.solid[owner[a_]] - m.solid[owner[b_]]).max(1) > 0.02) & ~(m.painted[owner[a_]] & m.painted[owner[b_]])
    edge = a_[(count == 1) | differ]
    along = m.at[side[edge, 1]] - m.at[side[edge, 0]]
    long = np.linalg.norm(along, axis=1)
    wall = np.cross(along, normal[owner[edge]])
    wall /= np.maximum(np.linalg.norm(wall, axis=1, keepdims=True), 1e-12)
    wall = np.concatenate([wall, np.zeros((len(wall), 3))], 1)
    soft = m.soft[side[edge]].all(1)
    for k in range(2):
        put(side[edge, k], wall[:, :, None] * wall[:, None, :], spot[side[edge, 0]], long * long * np.where(soft, SOFT, 1.0))
    return spot, full, line, rest, np.maximum(weight, 1e-12)


def simplify(m, target, group, most=0):
    """Takes points away until the triangles of the group (True per part) are few enough (or below most, when it begins to hurt). Returns the last error in metres."""
    spot, full, line, rest, weight = quadrics(m)
    n = len(m.at)
    error = 0.0
    banned, tries = {}, {}  # ways that did not work wait longer and longer

    def ban(way, turn):
        way = int(way)
        tries[way] = tries.get(way, 1) * 2
        banned[way] = turn + tries[way]
    for turn in range(400):
        mine = group[m.part]
        count = int(mine.sum())
        if os.environ.get("LIGHT_LOG") and turn % 20 == 0:
            print("  ", turn, count, len(banned), "%.4f" % error)
        if count <= target or count <= most and error > ROUGH:
            break
        tri = m.tri[mine]
        half = np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]], tri[:, [1, 0]], tri[:, [2, 1]], tri[:, [0, 2]]])
        half, used = np.unique(half @ np.array([n, 1]), return_counts=True)
        # points on an open edge move only along it, or a pinhole would grow
        edge = half[used == 1]
        open_ = np.zeros(n, bool)
        open_[edge // n] = True
        half = half[~open_[half // n] | (used == 1)]
        if banned:
            late = np.array([k for k, t in banned.items() if t > turn], dtype=np.int64)
            half = half[~np.isin(half, late)]
        if len(half) == 0:
            continue
        u, w = half // n, half % n
        to = spot[w]
        cost = np.einsum("ni,nij,nj->n", to, full[u] + full[w], to) + 2 * ((line[u] + line[w]) * to).sum(1) + rest[u] + rest[w]
        cost = np.maximum(cost, 0) / (weight[u] + weight[w]) * m.care[u] ** 2
        cost += 1e-5 * ((m.at[u] - m.at[w]) ** 2).sum(1)
        # the best way for every point
        order = np.lexsort((cost, u))
        best = order[np.r_[True, u[order][1:] != u[order][:-1]]]
        best = best[np.argsort(cost[best], kind="stable")]
        some = max(8, int(min(len(best) * 0.35, (count - target) / 2 + 4)))
        best = best[:some]
        rank = np.full(n, 1 << 60, dtype=np.int64)
        rank[u[best]] = np.arange(len(best))
        goal = np.full(n, -1)
        goal[u[best]] = w[best]
        # only one point of a triangle moves at a time
        least = rank[tri].min(1)
        fine = np.ones(n, bool)
        for k in range(3):
            fine[tri[:, k][rank[tri[:, k]] > least]] = False
        # nothing may turn over
        for k in range(3):
            v = tri[:, k]
            moving = np.flatnonzero((goal[v] >= 0) & fine[v])
            t = tri[moving]
            to_w = goal[v[moving]]
            stays = ~(t == to_w[:, None]).any(1)
            moving, t, to_w = moving[stays], t[stays], to_w[stays]
            old = m.at[t]
            new = old.copy()
            new[:, k] = m.at[to_w]
            na, nb = (np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]) for q in (old, new))
            la, lb = np.linalg.norm(na, axis=1), np.linalg.norm(nb, axis=1)
            longest = np.maximum(((new[:, 1] - new[:, 0]) ** 2).sum(1), np.maximum(((new[:, 2] - new[:, 0]) ** 2).sum(1), ((new[:, 2] - new[:, 1]) ** 2).sum(1)))
            bad = ((na * nb).sum(1) < 0.35 * la * lb) & (la > 1e-12) | (lb < 0.02 * longest)
            fine[v[moving[bad]]] = False
        ok = fine[u[best]]
        for b in best[~ok]:
            ban(half[b], turn)
        chosen = best[ok]
        if len(chosen) == 0:
            continue
        # the ends may have only the points over their common side in common, or the skin would stick together
        around = {}
        wanted = np.zeros(n, bool)
        wanted[u[chosen]] = True
        wanted[w[chosen]] = True
        for row in tri[wanted[tri].any(1)].tolist():
            for x in row:
                if wanted[x]:
                    around.setdefault(x, []).append(row)
        good = []
        for b in chosen:
            x, y = int(u[b]), int(w[b])
            common = {q for r in around[x] for q in r} & {q for r in around[y] for q in r}
            shared = {q for r in around[x] if y in r for q in r}
            if common == shared:
                good.append(b)
            else:
                ban(half[b], turn)
        if not good:
            continue
        good = np.array(good)
        error = max(error, math.sqrt(cost[good].max()))
        x, y = u[good], w[good]
        np.add.at(full, y, full[x])
        np.add.at(line, y, line[x])
        np.add.at(rest, y, rest[x])
        np.add.at(weight, y, weight[x])
        turned = np.arange(n)
        turned[x] = y
        m.tri = turned[m.tri]
        t = m.tri
        m.keep((t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 2] != t[:, 0]))
    return error


# --- writing ---

def corners(m, which):
    """The arrays of one surface."""
    tri = m.tri[which]
    p = m.at[tri]
    flat = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    points, index = {}, []
    for i, row in enumerate(tri):
        for v in row:
            outs = m.outs[v]
            out = outs[0][0] if len(outs) == 1 else max((o[0] for o in outs), key=lambda o: o @ flat[i])
            color = m.color[v] if m.painted[which][i] else m.solid[which][i]
            key = (int(v), tuple(np.round(out, 3).tolist()), tuple((np.round(color, 4) if m.kind[which][i] == PICTURE else np.clip(np.round(color * 255), 0, 255).astype(int)).tolist()))
            index.append(points.setdefault(key, len(points)))
    keys = list(points)
    return (m.at[[k[0] for k in keys]].astype(np.float32), np.array([k[1] for k in keys], np.float32),
            [k[2] for k in keys], np.array(index, np.uint16))


def write(path, nodes, scene, parts, model):
    """parts: per mesh a name and its surfaces [(arrays, kind)]."""
    data = bytearray()
    views, accessors, meshes = [], [], []

    def store(array, kind, wide, goal):
        while len(data) % 4:
            data.append(0)
        views.append({"buffer": 0, "byteOffset": len(data), "byteLength": array.nbytes, "target": goal})
        data.extend(array.tobytes())
        accessors.append({"bufferView": len(views) - 1, "componentType": kind, "count": array.size // WIDE[wide], "type": wide})
        return len(accessors) - 1
    for name, surfaces in parts:
        primitives = []
        for (at, out, color, index), kind in surfaces:
            out = out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-9).astype(np.float32)
            place = store(at, 5126, "VEC3", 34962)
            accessors[place].update(min=at.min(0).tolist(), max=at.max(0).tolist())
            use = {"POSITION": place, "NORMAL": store(out, 5126, "VEC3", 34962)}
            if kind == PICTURE:
                use["TEXCOORD_0"] = store((np.array(color)[:, :2] / model.kept[1]).astype(np.float32), 5126, "VEC2", 34962)
            else:
                use["COLOR_0"] = store(np.array(color, np.uint8), 5121, "VEC4", 34962)
                accessors[use["COLOR_0"]]["normalized"] = True
            primitives.append({"attributes": use, "indices": store(index, 5123, "SCALAR", 34963), "material": kind})
        meshes.append({"name": name, "primitives": primitives})
    materials, more = [{"name": "light"}, {"name": "glass"}], {}
    if model.kept:
        image = model.info["images"][model.info["textures"][model.kept[0]["index"]]["source"]]
        view = model.info["bufferViews"][image["bufferView"]]
        while len(data) % 4:
            data.append(0)
        views.append({"buffer": 0, "byteOffset": len(data), "byteLength": view["byteLength"]})
        data.extend(model.data[view.get("byteOffset", 0):view.get("byteOffset", 0) + view["byteLength"]])
        materials.append({"name": "picture", "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}, "metallicFactor": 0, "roughnessFactor": model.kept[2]}})
        more = {"textures": [{"source": 0}], "images": [{"bufferView": len(views) - 1, "mimeType": "image/png", "name": "light_picture"}]}
    while len(data) % 4:
        data.append(0)
    info = {"asset": {"version": "2.0", "generator": "tools/blender/light.py"}, "scene": 0, "scenes": scene, "nodes": nodes, "meshes": meshes,
            "materials": materials,
            "accessors": accessors, "bufferViews": views, "buffers": [{"byteLength": len(data)}], **more}
    text = json.dumps(info, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as file:
        file.write(struct.pack("<4sII", b"glTF", 2, 28 + len(text) + len(data)))
        file.write(struct.pack("<I4s", len(text), b"JSON") + text)
        file.write(struct.pack("<I4s", len(data), b"BIN\0") + data)


# --- one penguin ---

def melted(model, soups):
    """Which nodes give up moving by themselves: {node: where to}."""
    names = [x["name"] for x in model.nodes]
    out = {}
    calls = sum(len(np.unique(s.kind)) for i, s in soups.items()
                if not names[i].startswith("Happy") and not ("Prop" in names[i] and "0" not in names[i].split("Prop")[1][:6] and "Propeller" not in names[i])) - 1
    groups = {}
    for i in soups:
        name = names[i]
        if "Prop" in name or not (name.startswith("Sway") or name.startswith("Flame")) or name.startswith(("FlameWing", "FlameBuzz")):
            continue
        groups.setdefault(name[:-1] if name[-1] in "LR" and name[:-1] + "L" in names and name[:-1] + "R" in names else name, []).append(i)

    def size(items):
        reach = max(np.linalg.norm(soups[i].at.reshape(-1, 3), axis=1).max() for i in items)
        return reach * (0.4 if names[items[0]].startswith("Flame") else 1.0)
    for name in sorted(groups, key=lambda g: size(groups[g])):
        if calls <= PARTS:
            break
        for i in groups[name]:
            out[i] = model.above[i]
            calls -= 1
    for i in list(out):  # something may hang on a thing that is melted itself
        while out[i] in out:
            out[i] = out[out[i]]
    return out


def light(name):
    model = Model(os.path.join(OUT, "penguin_%s.glb" % name))
    nodes = model.nodes
    names = [x["name"] for x in nodes]
    soups = {i: soup_of(model, x) for i, x in enumerate(nodes) if "mesh" in x}
    before = sum(model.info["accessors"][p["indices"]]["count"] // 3 for q in model.info["meshes"] for p in q["primitives"])
    gone = melted(model, soups)
    # both eyes into the left one, which moves to the middle between them: blinking and turning over work on both at once
    for kind in ("Eye", "Happy"):
        a, b = names.index(kind + "L"), names.index(kind + "R")
        at, bt = (np.array(nodes[i]["translation"]) for i in (a, b))
        assert np.allclose(at[1:], bt[1:]) and np.allclose(at[0], -bt[0]) and "rotation" not in nodes[a], name + ": crooked eyes"
        for i, off in ((a, at[0]), (b, bt[0])):
            m = np.eye(4)
            m[0, 3] = off
            soups[i] = soups[i].moved(m)
        soups[a] = together([soups[a], soups.pop(b)])
        nodes[a]["translation"] = [0.0, float(at[1]), float(at[2])]
    for i, to in sorted(gone.items(), key=lambda g: -g[0]):
        m, up = np.eye(4), i
        while up != to:
            m = matrix(nodes[up]) @ m
            up = model.above[up]
        soups[to] = together([soups[to], soups.pop(i).moved(m)])
    # a melted node leaves the tree together with nothing: what hung on it moves up
    for i in gone:
        nodes[model.above[i]]["children"].remove(i)
        assert not [c for c in nodes[i].get("children", []) if c not in gone], names[i]
    mesh = Mesh()
    order = sorted(soups)
    head = soups[names.index("Head")]
    head_node = names.index("Head")
    for part, i in enumerate(order):
        s = soups[i]
        covers = []
        if names[i] == "EyeL":  # the back of the eyes is always in the head
            m = np.linalg.inv(matrix(nodes[i]))
            assert model.above[i] == head_node
            covers = [head.moved(m).chosen(head.kind != GLASS)]
        care = next((c for k, c in CARE.items() if names[i].startswith(k)), 1.0)
        s, sight = both_sides(s, covers)
        mesh.add(s, part, care, sight)
    mesh.ready()
    rare = np.array([names[i].startswith("Happy") or ("Prop" in names[i] and "scale" in nodes[i]) for i in order])
    props = sum(int((mesh.part == p).sum()) for p in np.flatnonzero(rare) if not names[order[p]].startswith("Happy"))
    error = simplify(mesh, TRIANGLES, ~rare, MOST)
    simplify(mesh, max(200, int(min(props * HIDDEN_SHARE + 200, 1200))), rare)
    # the file: the same nodes, without those that were melted
    left = {}
    parts, calls = [], 0
    for part, i in enumerate(order):
        surfaces = []
        mine = mesh.part == part
        kinds = np.where(mine, mesh.kind, -1)
        if names[i].startswith("FlameBuzz"):  # gauze with veins: all of it in one go
            mesh.solid[mine & (mesh.kind == SOLID), 3] = 1.0
            kinds[mine] = GLASS
        for kind in (SOLID, PICTURE, GLASS):
            if (kinds == kind).any():
                surfaces.append((corners(mesh, kinds == kind), kind))
        left[i] = len(parts)
        parts.append((names[i], surfaces))
        calls += 0 if rare[part] else len(surfaces)
    stay = [i for i in range(len(nodes)) if i not in gone]
    place = {i: k for k, i in enumerate(stay)}
    out = []
    for i in stay:
        x = {k: v for k, v in nodes[i].items() if k in ("name", "translation", "rotation", "scale")}
        if nodes[i].get("children"):
            x["children"] = [place[c] for c in nodes[i]["children"]]
        if i in left:
            x["mesh"] = left[i]
        out.append(x)
    write(os.path.join(OUT, "light", "penguin_%s.glb" % name), out, [{"nodes": [place[i] for i in model.info["scenes"][0]["nodes"]]}], parts, model)
    shown = int((~rare[mesh.part]).sum())
    print("model light %s: %d -> %d triangles (+ %d hidden), %d draw calls, error %.1f mm%s" % (
        name, before, shown, len(mesh.tri) - shown, calls, error * 1000, ", melted " + " ".join(names[i] for i in gone) if gone else ""), flush=True)


if __name__ == "__main__":
    chosen = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sorted(
        f[8:-4] for f in os.listdir(OUT) if f.startswith("penguin_") and f.endswith(".glb"))
    for one in chosen:
        light(one)
