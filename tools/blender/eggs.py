"""Builds the penguin eggs (assets/models/egg.glb and egg_<rarity>.png). Run through tools/blender/build.sh.
The model holds the whole Egg, the pieces it breaks into (Shard00...) and three layers of cracks (Crack0..2) that follow
the edges of those pieces. All use one material: the game puts the picture of the current rarity on it."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapes import OUT, _object, export, material, reset, rgb  # noqa: E402

R, H, PEAR = 0.80, 1.05, 0.20
AROUND, RINGS = 84, 52
SHARDS = 17


def point(a, v, grow=1.0):
    t = math.pi * v
    rad = R * np.sin(t) * (1 + PEAR * np.cos(t)) * grow
    return np.stack([rad * np.sin(a), -rad * np.cos(a), -H * np.cos(t) * grow], axis=-1)


# --- pictures ---
SIZE = 512
U, V = np.meshgrid((np.arange(SIZE) + 0.5) / SIZE, (np.arange(SIZE) + 0.5) / SIZE)
A = (U - 0.5) * 2 * math.pi
P = point(A, V)
rng = np.random.default_rng(12)


def spread(count, gap):
    """Points spread over the egg, at least gap apart."""
    out = []
    for _ in range(4000):
        p = point(np.array(rng.uniform(-math.pi, math.pi)), np.array(math.acos(rng.uniform(-0.93, 0.93)) / math.pi))
        if all(np.linalg.norm(p - q) > gap for q in out):
            out.append(p)
            if len(out) == count:
                break
    return out


def mix(c, color, k):
    return c * (1 - k[..., None]) + np.array(rgb(color)) * k[..., None]


def soft(v):
    return np.clip(v, 0, 1)


def local(center):
    """Flat coordinates on the shell round a point."""
    n = center / np.linalg.norm(center)
    east = np.cross((0, 0, 1.0), n)
    east /= np.linalg.norm(east)
    d = P - center
    return d @ east, d @ np.cross(n, east), np.linalg.norm(d, axis=-1)


def common():  # cream with orange spots, as on the author's button
    c = np.ones(P.shape) * rgb("#fbf1da")
    for i, p in enumerate(spread(20, 0.42)):
        size = rng.uniform(0.08, 0.20)
        c = mix(c, ("#f9a65a", "#f7bf52", "#f28f58")[i % 3], soft((size - np.linalg.norm(P - p, axis=-1)) / 0.012))
    return c


def rare():  # blue with snowflakes
    k = V[..., None]
    c = np.array(rgb("#2f8fe6")) * (1 - k) + np.array(rgb("#7fd0ff")) * k
    for i, p in enumerate(spread(15, 0.50)):
        x, y, d = local(p)
        size = rng.uniform(0.15, 0.24)
        flake = np.zeros(d.shape)
        for arm in range(6):
            t = arm * math.pi / 3 + 0.2 * i
            along, across = x * math.cos(t) + y * math.sin(t), -x * math.sin(t) + y * math.cos(t)
            flake = np.maximum(flake, soft((0.016 - np.abs(across)) / 0.008) * (along > 0) * (along < size))
            twig = np.abs(np.abs(across) - (along - size * 0.55)) < 0.014
            flake = np.maximum(flake, twig * (along > size * 0.55) * (along < size * 0.85))
        c = mix(c, "#ffffff", flake * (d < size + 0.02))
    return c


def epic():  # purple with glowing swirls
    c = np.ones(P.shape) * rgb("#7b39c9")
    wave = np.sin(V * 26 + 1.6 * np.sin(A * 2) + 0.8 * np.sin(A * 3 + 1))
    c = mix(c, "#a25cf0", soft((wave - 0.1) / 0.15))
    for i, p in enumerate(spread(11, 0.58)):
        x, y, d = local(p)
        ang = np.arctan2(y, x)
        spiral = np.abs(((ang / (2 * math.pi) - d / 0.085) % 1) - 0.5) < 0.20
        c = mix(c, "#ff9df2", spiral * soft((0.21 - d) / 0.02))
    return c


def legendary():  # gold with diamonds
    k = soft(0.5 + 0.5 * np.sin(V * 9 + 0.5))[..., None]
    c = np.array(rgb("#ffb21f")) * (1 - k) + np.array(rgb("#ffe07a")) * k
    for line in (0.27, 0.73):
        c = mix(c, "#fff8dc", soft((0.018 - np.abs(V - line)) / 0.006))
        c = mix(c, "#e08a12", soft((0.006 - np.abs(np.abs(V - line) - 0.026)) / 0.003))
    for j in range(8):
        a0 = (j + 0.5) / 8 * 2 * math.pi - math.pi
        da = np.abs(A - a0)
        d = da / 0.27 + np.abs(V - 0.5) / 0.155
        c = mix(c, "#e08a12", soft((1.13 - d) / 0.03))
        c = mix(c, "#7fe6ff", soft((1.0 - d) / 0.03))
        c = mix(c, "#e4fbff", soft((0.55 - d) / 0.05) * (A < a0))
        for line in (0.16, 0.84):
            c = mix(c, "#ff6f61", soft((1 - np.hypot(da / 0.17, (V - line) / 0.035)) / 0.1))
    return c


def cosmic():  # the grand prize: a galaxy with a rainbow belt
    x, y = A * 0.9, (V - 0.5) * 3.4
    rad, ang = np.hypot(x, y), np.arctan2(y, x)
    c = np.ones(P.shape) * rgb("#1f1550")
    c = mix(c, "#5b2fc0", soft(0.5 + 0.5 * np.sin(P[..., 0] * 4 + 2 * np.sin(P[..., 2] * 3))) * 0.8)
    c = mix(c, "#ff7bd8", soft(np.sin(2 * ang + 6 * np.sqrt(rad + 0.05))) ** 2 * soft(1.5 - rad) * 0.9)
    c = mix(c, "#fff3c0", soft((0.34 - rad) / 0.25))
    belt = (V - 0.5 - 0.10 * np.sin(A * 2)) / 0.030
    for i, color in enumerate(("#ff5f6d", "#ff9a3c", "#ffd93b", "#5fd068", "#3fb7f0")):
        c = mix(c, color, soft((0.52 - np.abs(belt - (i - 2))) / 0.06) * soft((np.abs(A) - 0.95) / 0.3))
    for p in spread(130, 0.10):
        size = rng.uniform(0.008, 0.028)
        c = mix(c, "#ffffff", soft((size - np.linalg.norm(P - p, axis=-1)) / 0.006))
    return c


os.makedirs(OUT, exist_ok=True)
for name, paint in (("common", common), ("rare", rare), ("epic", epic), ("legendary", legendary), ("cosmic", cosmic)):
    pixels = np.ones((SIZE, SIZE, 4), np.float32)
    pixels[..., :3] = paint()
    image = bpy.data.images.new(name, SIZE, SIZE)
    image.pixels.foreach_set(pixels.ravel())
    image.filepath_raw = os.path.join(OUT, "egg_%s.png" % name)
    image.file_format = "PNG"
    image.save()

# --- the shell and its pieces ---
reset()
rng = np.random.default_rng(5)
SHELL, INSIDE, CRACK = material("shell", "#ffffff", 0.3), material("inside", "#fff4dc", 0.8), material("crack", "#4a3326", 0.9)
aa, vv = np.meshgrid(np.linspace(-math.pi, math.pi, AROUND + 1), np.linspace(0, 1, RINGS + 1))
grid = point(aa, vv)
inner = point(aa, vv, 0.955)
seeds = [point(np.array(0.05), np.array(0.62))]  # the piece in front falls out first: the penguin peeps through the hole
for _ in range(5000):
    p = point(np.array(rng.uniform(-math.pi, math.pi)), np.array(math.acos(rng.uniform(-0.97, 0.97)) / math.pi))
    if min(np.linalg.norm(p - q) for q in seeds) > 0.52 and len(seeds) < SHARDS:
        seeds.append(p)
seeds = np.array(seeds)
owner = np.zeros((RINGS, AROUND), int)
for i in range(RINGS):
    for j in range(AROUND):
        c = point(np.array((aa[i, j] + aa[i, j + 1]) / 2), np.array((vv[i, j] + vv[i + 1, j]) / 2))
        c = c + 0.05 * np.sin(c[[1, 2, 0]] * 17 + 1.0)  # ragged edges
        owner[i, j] = int(np.argmin(np.linalg.norm(seeds - c, axis=1)))


# the borders run in steps along the grid: smooth them, for the pieces and the cracks alike
near = {}
for i in range(RINGS):
    for j in range(AROUND):
        n = (j + 1) % AROUND
        steps = []
        if owner[i, j] != owner[i, n]:
            steps.append(((i, n), (i + 1, n)))
        if i + 1 < RINGS and owner[i, j] != owner[i + 1, j]:
            steps.append(((i + 1, j), (i + 1, n)))
        for p, q in steps:
            near.setdefault(p, set()).add(q)
            near.setdefault(q, set()).add(p)
for _ in range(2):
    old = grid.copy()
    for (i, j), others in near.items():
        grid[i, j] = old[i, j] * 0.4 + np.mean([old[o] for o in others], axis=0) * 0.6
    grid[:, AROUND] = grid[:, 0]
inner = grid * 0.955


def shell(name, cells, both):
    index, verts, uvs, faces, mats = {}, [], [], [], []

    def add(i, j, layer):
        key = (i, j, layer)
        if key not in index:
            index[key] = len(verts)
            verts.append(tuple((grid if layer == 0 else inner)[i, j]))
            uvs.append((j / AROUND, i / RINGS))
        return index[key]

    for i, j in cells:
        quad = ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))
        faces.append([add(*q, 0) for q in quad])
        mats.append(0)
        if both:
            faces.append([add(*q, 1) for q in reversed(quad)])
            mats.append(1)
            for (p, q), other in zip(zip(quad, quad[1:] + quad[:1]), ((i - 1, j), (i, (j + 1) % AROUND), (i + 1, j), (i, (j - 1) % AROUND))):
                if 0 <= other[0] < RINGS and owner[other] != owner[i, j]:
                    faces.append([add(*q, 0), add(*p, 0), add(*p, 1), add(*q, 1)])
                    mats.append(1)
    obj = _object(name, verts, faces, SHELL, uvs)
    obj.data.materials.append(INSIDE)
    for poly, m in zip(obj.data.polygons, mats):
        poly.material_index = m
    return obj


shell("Egg", [(i, j) for i in range(RINGS) for j in range(AROUND)], False)
for k in range(len(seeds)):
    cells = [(int(i), int(j)) for i, j in np.argwhere(owner == k)]
    if not cells:
        continue
    piece = shell("Shard%02d" % k, cells, True)
    middle = np.mean([v.co for v in piece.data.vertices], axis=0)
    for v in piece.data.vertices:  # each piece turns round its own middle
        v.co = [v.co[n] - middle[n] for n in range(3)]
    piece.location = middle

# cracks: ribbons along the borders of the pieces, the front ones first
borders = {}
for i in range(RINGS):
    for j in range(AROUND):
        n = (j + 1) % AROUND
        if owner[i, j] != owner[i, n]:
            borders.setdefault(tuple(sorted((owner[i, j], owner[i, n]))), []).append(((i, j + 1), (i + 1, j + 1)))
        if i + 1 < RINGS and owner[i, j] != owner[i + 1, j]:
            borders.setdefault(tuple(sorted((owner[i, j], owner[i + 1, j]))), []).append(((i + 1, j), (i + 1, j + 1)))


def rank(edges):
    m = np.mean([grid[e[0]] for e in edges], axis=0)
    return m[1] - 0.35 * m[2]  # towards the player and high up


order = sorted(borders.values(), key=rank)
cuts = (0, len(order) // 7, len(order) // 3, len(order))
for stage in range(3):
    verts, faces = [], []
    for edges in order[cuts[stage]:cuts[stage + 1]]:
        for a, b in edges:
            p, q = grid[a], grid[b]
            out = (p + q) / np.linalg.norm(p + q)
            side = np.cross(q - p, out)
            side *= 0.020 / max(np.linalg.norm(side), 1e-9)
            along = (q - p) * 0.18
            k = len(verts)
            verts += [tuple(p - along + side + out * 0.006), tuple(q + along + side + out * 0.006),
                      tuple(q + along - side + out * 0.006), tuple(p - along - side + out * 0.006)]
            faces.append((k + 3, k + 2, k + 1, k))
    crack = _object("Crack%d" % stage, verts, faces, CRACK)
    CRACK.use_backface_culling = False
export("egg")
