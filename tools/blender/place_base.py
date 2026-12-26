"""The ground of the places of the big island (docs/references/island*.jpg): a round piece of snow with a wavy edge, icy sides, a rope
fence and four gates for bridges. Every place is a function build() in tools/blender/lands/<name>.py, see lighthouse.py.

Coordinates of a place are (x, z) in metres round its middle, as in Godot: x right, z towards the camera; "up" is the height above
the snow. Blender wants (x, -z, height): at(x, z, up) gives that, and all shapes of shapes.py take such points.
Whatever is modelled between Land() and finish() lands in the file: things that move have to be made into a part(), all the rest
is joined into one. Penguins are 1.0-1.7 m tall and 0.8-1.1 m wide: doors, seats and paths have to fit them."""
import base64
import json
import math
import os

import bpy
import numpy as np

import shapes
from shapes import _object, blob, linear, material, reset, tube  # noqa: F401

RX, RZ = 5.3, 4.5  # half width and half depth of the land
WATER_Y = -0.62
GATES = {"w": (-RX, 0.0), "e": (RX, 0.0), "n": (0.0, -RZ), "s": (0.0, RZ)}
CELL = 0.3
STEP = 0.15


def ease(v):
    v = np.clip(v, 0, 1)
    return v * v * (3 - 2 * v)


def _outline(n=168):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    # a little squarer than an ellipse, with a wavy edge; calm where the bridges come
    calm = np.abs(np.sin(2 * a)) ** 0.7
    r = 1 + 0.03 * np.sin(12 * a) * calm + 0.035 * calm
    return np.stack([RX * r * np.cos(a), RZ * r * np.sin(a)], axis=1)


SHORE = _outline()


def distance(x, z):
    """Distance to the shore, positive on the ice."""
    x, z = np.asarray(x, float), np.asarray(z, float)
    best, inside = np.full(x.shape, 1e9), np.zeros(x.shape, bool)
    for a, b in zip(SHORE, np.roll(SHORE, -1, axis=0)):
        d = b - a
        t = np.clip(((x - a[0]) * d[0] + (z - a[1]) * d[1]) / (d @ d), 0, 1)
        best = np.minimum(best, np.hypot(x - a[0] - t * d[0], z - a[1] - t * d[1]))
        if a[1] != b[1]:
            inside ^= ((a[1] > z) != (b[1] > z)) & (x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) + a[0])
    return np.where(inside, best, -best)


# --- more shapes ---

def turned(name, profile, at, mat, around=20, flat=False):
    """A shape turned on a lathe: profile = [(radius, height), ...] from the bottom to the top (towers, domes, barrels, wheels)."""
    v, f = [], []
    for r, h in profile:
        for k in range(around):
            a = 2 * math.pi * k / around
            v.append((at[0] + r * math.cos(a), at[1] + r * math.sin(a), at[2] + h))
    for i in range(len(profile) - 1):
        for k in range(around):
            m = (k + 1) % around
            f.append((i * around + k, i * around + m, (i + 1) * around + m, (i + 1) * around + k))
    f.append(tuple(reversed(range(around))))
    f.append(tuple((len(profile) - 1) * around + k for k in range(around)))
    o = _object(name, v, f, mat)
    o.data.use_auto_smooth = True
    o.data.auto_smooth_angle = 0.0 if flat else math.radians(42)
    return o


def beam(a, b, radius, mat, around=8, end=None):
    """A round stick from a to b (Blender points); end = radius at b."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    s = np.cross(d, (0, 0, 1.0) if abs(d[2]) < 0.95 else (1.0, 0, 0))
    s /= np.linalg.norm(s)
    u = np.cross(s, d)
    v = [tuple(c + r * (math.cos(2 * math.pi * k / around) * s + math.sin(2 * math.pi * k / around) * u))
         for c, r in ((a, radius), (b, radius if end is None else end)) for k in range(around)]
    f = [(k, (k + 1) % around, around + (k + 1) % around, around + k) for k in range(around)]
    f += [tuple(reversed(range(around))), tuple(range(around, 2 * around))]
    o = _object("beam", v, shapes._outwards(v, [list(q) for q in f]), mat)
    o.data.use_auto_smooth = True
    o.data.auto_smooth_angle = math.radians(42)
    return o


def box(at, size, mat, turn=0.0, tilt=0.0, bevel=0.03):
    """A block with soft edges; at = its middle, size = whole width (x), depth (y), height (z); turn around the vertical axis,
    tilt around its own depth axis (a roof, a ramp), in radians."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=at, rotation=(0, tilt, turn))
    o = bpy.context.object
    o.scale = size
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if bevel:
        m = o.modifiers.new("b", "BEVEL")
        m.width = min(bevel, min(size) * 0.45)
        m.segments = 1
        bpy.ops.object.modifier_apply(modifier="b")
    o.data.materials.append(mat)
    return o


def glow(name, color, strength=0.8):
    """A shining material (lamps, lava, crystals)."""
    mat = material(name, color, 0.4)
    node = mat.node_tree.nodes["Principled BSDF"]
    node.inputs["Emission Color"].default_value = (*linear(color), 1)
    node.inputs["Emission Strength"].default_value = strength
    return mat


def _bake(o):
    """All plain colours of an object become one painted material: the phone draws it in one go. Shining, see-through, smooth
    (roughness under 0.3) and textured ones stay as they are."""
    me = o.data
    paint = bpy.data.materials.get("paint")
    if paint is None:
        paint = material("paint", "#ffffff", 0.8)
        node = paint.node_tree.nodes.new("ShaderNodeVertexColor")
        node.layer_name = "Color"
        paint.node_tree.links.new(node.outputs["Color"], paint.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    colors, plain, keep = [], [], []
    for mat in me.materials:
        node = mat.node_tree.nodes["Principled BSDF"]
        shining = node.inputs["Emission Strength"].default_value > 0 and sum(node.inputs["Emission Color"].default_value[:3]) > 0
        easy = not shining and node.inputs["Alpha"].default_value > 0.99 and node.inputs["Roughness"].default_value >= 0.3 \
            and not node.inputs["Base Color"].is_linked
        plain.append(easy)
        colors.append(tuple(node.inputs["Base Color"].default_value) if easy else (1, 1, 1, 1))
        keep.append(None if easy else mat)
    layer = me.color_attributes.new("Color", "BYTE_COLOR", "CORNER") if "Color" not in me.color_attributes else me.color_attributes["Color"]
    slots = [paint] + [m for m in dict.fromkeys(keep) if m]
    index = []
    for p in me.polygons:
        c = colors[p.material_index]
        for k in p.loop_indices:
            layer.data[k].color = c
        index.append(0 if plain[p.material_index] else slots.index(keep[p.material_index]))
    me.materials.clear()
    for m in slots:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", index)
    if not any(plain):
        me.materials.pop(index=0)
        me.polygons.foreach_set("material_index", [i - 1 for i in index])
    me.update()


class Land:
    def __init__(self, name, pools=(), hills=(), shape=None, paint=None, fence_open=()):
        """pools: holes with sea water [(x, z, radius)]; hills: soft hills [(x, z, half width, half depth, height)];
        shape(x, z, h) -> h changes the height of the snow (numpy arrays); paint(x, z) -> (how much 0..1, "#colour") colours the
        ground (sand, a rink, a path), or a list of such pairs; fence_open: places without a fence [(x, z, radius)]."""
        reset()
        self.name, self.pools, self.hills, self.shape, self.paint, self.fence_open = name, pools, hills, shape, paint, fence_open
        self.blocks, self.points, self.parts = [], {}, []
        self.wood, self.rope = material("wood", "#9a6038", 0.85), material("rope", "#c9a87a", 0.95)
        self.snow, self.ice = material("snow", "#f6faff", 0.85), material("ice", "#9fdcf0", 0.5)
        self.stone = material("stone", "#8d949d", 0.85)

    def height(self, x, z):
        x, z = np.asarray(x, float), np.asarray(z, float)
        d = distance(x, z)
        for px, pz, r in self.pools:
            d = np.minimum(d, np.hypot(x - px, z - pz) - r)
        h = -1.3 + 1.10 * ease((d + 0.16) / 0.24) + 0.20 * np.sin(np.clip(d / 0.4, 0, 1) * math.pi / 2)
        land = ease((d - 0.1) / 0.8)
        h += land * 0.04 * (np.sin(x * 1.1 + 0.5) * np.sin(z * 1.4) + 0.5 * np.sin(x * 2.3 + z * 1.7))
        for hx, hz, w, deep, tall in self.hills:
            h += land * tall * ease((1.18 - np.hypot((x - hx) / w, (z - hz) / deep)) / 0.85)
        return h if self.shape is None else self.shape(x, z, h)

    def at(self, x, z, up=0.0):
        """The Blender point so high above the ground."""
        return (x, -z, float(self.height(x, z)) + up)

    def block(self, x, z, radius):
        """Penguins do not walk here."""
        self.blocks.append((x, z, radius))

    def block_box(self, x, z, width, depth, turn=0.0):
        self.blocks.append((x, z, width / 2, depth / 2, turn))

    def mark(self, name, x, z, up=0.0):
        """A point for the script of the place: point("name")."""
        p = self.at(x, z, up)
        self.points[name] = [round(p[0], 3), round(p[2], 3), round(-p[1], 3)]

    def part(self, name, objects, pivot, parent=None):
        """Joins the objects into one that the game moves: node("Name"). pivot = the Blender point round which it turns."""
        o = self._join(list(objects), name)
        o.data.transform(__import__("mathutils").Matrix.Translation([-c for c in pivot]))
        o.location = pivot
        self.parts.append(o)
        if parent is not None:
            bpy.context.view_layer.update()
            o.parent = parent
            o.matrix_parent_inverse = parent.matrix_world.inverted()
        return o

    @staticmethod
    def _join(objects, name):
        bpy.ops.object.select_all(action="DESELECT")
        smooth = any(o.data.use_auto_smooth for o in objects)
        for o in objects:
            if smooth and not o.data.use_auto_smooth:
                o.data.use_auto_smooth, o.data.auto_smooth_angle = True, math.pi
            o.select_set(True)
        bpy.context.view_layer.objects.active = objects[0]
        if smooth:  # every piece keeps its own hard and soft edges
            for o in objects:
                bpy.context.view_layer.objects.active = o
                me = o.data
                if not me.has_custom_normals:
                    me.calc_normals_split()
                    me.normals_split_custom_set([tuple(loop.normal) for loop in me.loops])
                    me.auto_smooth_angle = math.pi
            bpy.context.view_layer.objects.active = objects[0]
        if len(objects) > 1:
            bpy.ops.object.join()
        o = objects[0]
        o.name = name
        o.data.name = name
        return o

    def _island(self):
        xs, zs = np.arange(-RX - 0.6, RX + 0.7, STEP), np.arange(-RZ - 0.6, RZ + 0.7, STEP)
        gx, gz = np.meshgrid(xs, zs)
        gh = self.height(gx, gz)
        used, verts, faces = {}, [], []

        def vertex(j, i):
            if (j, i) not in used:
                used[(j, i)] = len(verts)
                verts.append((float(gx[j, i]), float(-gz[j, i]), float(gh[j, i])))
            return used[(j, i)]
        for j in range(len(zs) - 1):
            for i in range(len(xs) - 1):
                if gh[j:j + 2, i:i + 2].max() > -1.25:
                    faces.append((vertex(j, i), vertex(j + 1, i), vertex(j + 1, i + 1), vertex(j, i + 1)))
        mat = material("island", "#ffffff", 0.8)
        island = _object("Island", verts, faces, mat)
        gradz, gradx = np.gradient(gh, STEP)
        steep = ease((np.hypot(gradx, gradz) - 1.0) / 1.6)[..., None]
        low = ease((-0.35 - gh) / 0.45)[..., None]
        t = np.maximum(steep, ease((-0.12 - gh) / 0.08)[..., None])
        snow, ice, deep = (np.array(linear(c)) for c in ("#f7faff", "#9fdcf0", "#4fb3d6"))
        top = np.broadcast_to(snow, gh.shape + (3,)).copy()
        if self.paint:
            layers = self.paint(gx, gz)
            for much, color in layers if isinstance(layers, list) else [layers]:
                much = np.clip(np.broadcast_to(much, gh.shape), 0, 1)[..., None]
                top = top * (1 - much) + np.array(linear(color)) * much
        c = top * (1 - t) + (ice * (1 - low) + deep * low) * t
        layer = island.data.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
        for (j, i), k in used.items():
            layer.data[k].color = (*c[j, i], 1.0)
        node = mat.node_tree.nodes.new("ShaderNodeVertexColor")
        node.layer_name = "Color"
        mat.node_tree.links.new(node.outputs["Color"], mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
        return island

    def _fence(self):
        posts = []
        for i, (x, z) in enumerate(SHORE):
            n = SHORE[(i + 1) % len(SHORE)] - SHORE[i - 1]
            q = np.array((x, z)) + np.array((-n[1], n[0])) / np.linalg.norm(n) * 0.42
            if any(np.hypot(q[0] - g[0], q[1] - g[1]) < 1.15 for g in GATES.values()) \
                    or any(np.hypot(q[0] - x_, q[1] - z_) < r for x_, z_, r in self.fence_open):
                continue
            if posts and (np.hypot(*(q - posts[-1])) < 1.2 or np.hypot(*(q - posts[0])) < 0.9):
                continue
            posts.append(q)
        for x, z in posts:
            y = float(self.height(x, z))
            beam((x, -z, y - 0.2), (x, -z, y + 0.72), 0.14, self.wood, 10)
            blob("cap", (0.15, 0.15, 0.06), (x, -z, y + 0.73), self.snow, around=10, rings=4)
            tube("ring", [(x + 0.155 * math.cos(a), -z + 0.155 * math.sin(a), y + 0.53) for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)], 0.036,
                 self.rope, around=4, steps=1, closed=True)
        for (x0, z0), (x1, z1) in zip(posts, posts[1:] + posts[:1]):
            if math.hypot(x1 - x0, z1 - z0) < 2.0:
                y0, y1 = float(self.height(x0, z0)) + 0.52, float(self.height(x1, z1)) + 0.52
                tube("line", [(x0 + (x1 - x0) * t, -(z0 + (z1 - z0) * t), y0 + (y1 - y0) * t - 0.8 * t * (1 - t)) for t in np.linspace(0, 1, 6)], 0.032,
                     self.rope, around=4, steps=1)
        return posts

    def finish(self, care=(0.0, 2.6), tap=(0.0, -0.5, 1.5, 2.4)):
        """care: where a penguin stands when the player looks after it (free snow in front). tap: what the finger may touch to start the
        fun: x, z, height of the middle and radius."""
        posts = self._fence()
        rest = [o for o in bpy.data.objects if o.type == "MESH" and o not in self.parts]
        things = self._join(rest, "Things")
        for o in [things] + self.parts:
            _bake(o)
        self._island()
        folder = os.path.join(shapes.OUT, "places")
        os.makedirs(folder, exist_ok=True)
        shapes.export("places/" + self.name)
        cx, cz = np.arange(-5.4, 5.5, CELL), np.arange(-4.5, 4.6, CELL)
        mx, mz = np.meshgrid(cx, cz)
        free = distance(mx, mz) > 0.6
        for x, z, r in self.pools:
            free &= np.hypot(mx - x, mz - z) > r + 0.6
        for b in self.blocks:
            if len(b) == 3:
                free &= np.hypot(mx - b[0], mz - b[1]) > b[2] + 0.25
            else:
                x, z, w, deep, turn = b
                c, s = math.cos(turn), math.sin(turn)
                dx, dz = (mx - x) * c - (mz - z) * s, (mx - x) * s + (mz - z) * c
                free &= (np.abs(dx) > w + 0.25) | (np.abs(dz) > deep + 0.25)
        for x, z in posts:
            free &= np.hypot(mx - x, mz - z) > 0.5
        ux, uz = np.meshgrid(np.arange(68) * 0.25 - 8.375, np.arange(56) * 0.25 - 6.875)
        d = distance(ux, uz)
        for x, z, r in self.pools:
            d = np.minimum(d, np.hypot(ux - x, uz - z) - r)
        data = {"cell": CELL, "origin": [float(cx[0]), float(cz[0])], "free": ["".join("1" if v else "0" for v in row) for row in free],
                "height": [[int(round(v * 100)) for v in row] for row in self.height(mx, mz)], "water": WATER_Y, "banks": [[list(care), list(care)]],
                "gates": {k: [g[0] * 0.84, g[1] * 0.82] for k, g in GATES.items()}, "tap": list(tap), "points": self.points,
                "shore": base64.b64encode((np.clip(1 + d / 3.0, 0, 1) * 255).astype(np.uint8).tobytes()).decode()}
        with open(os.path.join(folder, self.name + ".json"), "w") as out:
            json.dump(data, out, separators=(",", ":"))
        self._check(free, cx, cz, data["gates"], care)

    def _check(self, free, cx, cz, gates, care):
        """Prints the map (. = penguins may walk) and whether they get from the place for care to every gate."""
        def cell(p):
            return int(round((p[1] - cz[0]) / CELL)), int(round((p[0] - cx[0]) / CELL))
        print("\n".join("model |" + "".join("." if v else "#" for v in row) for row in free))
        start = cell(care)
        seen, queue = {start}, [start]
        while queue:
            j, i = queue.pop()
            for q in ((j + 1, i), (j - 1, i), (j, i + 1), (j, i - 1)):
                if 0 <= q[0] < free.shape[0] and 0 <= q[1] < free.shape[1] and free[q] and q not in seen:
                    seen.add(q)
                    queue.append(q)
        bad = ([] if free[start] else ["care"]) + [k for k, g in gates.items() if cell(g) not in seen]
        print("model %s: %d of %d free cells together, %s" % (self.name, len(seen), free.sum(), "Error: cannot reach %s" % bad if bad else "all gates reached"))
