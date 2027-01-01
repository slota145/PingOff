"""What the city of the heroes is built of (tools/blender/city_*.py, docs/references/hero_*.jpg): the clay of site_clay.py, and walls whose windows are
drawn by the game (assets/shaders/city_paint.gdshader), so that a tower with four hundred windows has a few hundred triangles.

A wall with windows: UV = how many windows from its left lower corner, the alpha of its points = the kind of window (STYLES). Plain things have alpha 1.
Every house also gives the game its solid shape: boxes [x0, y0, z0, x1, y1, z1] and rounds [x, z, r, y0, y1] in the axes of the game (y up, the front at +z).
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
from site_clay import SNOW, SNOW_LOW, TAU, Clay, arch, disc, made, mix, rect, reset, ring_area, shrink, smooth  # noqa: E402,F401
from furniture_kit import _paint  # noqa: E402

FOLDER = os.path.join(shapes.OUT, "city")
# square windows with frames, windows with round tops, tall strips, all of glass, shop windows
STYLES = {"square": 0.9, "arch": 0.8, "strip": 0.7, "glass": 0.6, "shop": 0.5}
GLASS, GLASS_DARK = "#7cc4dc", "#4f93b5"
WOOD, WOOD_DARK = "#b5793f", "#8a5630"
GOLD, GOLD_DARK = "#f5bd3f", "#cf8f22"
STONE, STONE_DARK, STONE_LIGHT = "#d9cbb2", "#b8a88c", "#f0e6d2"
RED, RED_DARK = "#d9473f", "#a93430"
SIDES = {"front": (0, -1), "back": (0, 1), "left": (-1, 0), "right": (1, 0)}


class Mason(Clay):
    """Clay with windows, and the solid shape of what it builds."""

    def __init__(self, shade=None):
        super().__init__(shade)
        self.glass = {}   # the number of a face -> (uv of its points, alpha)
        self.boxes, self.rounds = [], []

    def panes(self, points, across, up, style, color):
        """A wall with across x up windows: four points against the clock from the left lower one."""
        uv = {tuple(round(x, 4) for x in self.m @ Vector(p)): t for p, t in zip(points, ((0, 0), (across, 0), (across, up), (0, up)))}
        before = len(self.faces)
        self.face(points, color)
        if len(self.faces) > before:
            self.glass[before] = ([uv[tuple(round(x, 4) for x in p)] for p in self.faces[before][0]], STYLES[style])
        return self

    def solid(self, x0, y0, z0, x1, y1, z1):
        """In Blender's axes (the front is -y): nobody gets through here."""
        self.boxes.append([round(v, 2) for v in (min(x0, x1), z0, min(-y0, -y1), max(x0, x1), z1, max(-y0, -y1))])
        return self

    def solid_round(self, x, y, r, z0, z1):
        self.rounds.append([round(v, 2) for v in (x, -y, r, z0, z1)])
        return self

    def storey(self, x0, y0, x1, y1, z0, z1, color, style="square", wide=3.2, high=3.6, sides=("front", "back", "left", "right"), roof=None, edge=0.0, solid=True):
        """A block of a house with windows all round; edge = a stripe of wall left free at the corners."""
        ring = {"front": ((x0, y0), (x1, y0)), "right": ((x1, y0), (x1, y1)), "back": ((x1, y1), (x0, y1)), "left": ((x0, y1), (x0, y0))}
        for side, (a, b) in ring.items():
            a, b = Vector((*a, 0)), Vector((*b, 0))
            long = (b - a).length
            if side not in sides:
                self.face([a + Vector((0, 0, z0)), b + Vector((0, 0, z0)), b + Vector((0, 0, z1)), a + Vector((0, 0, z1))], color)
                continue
            d = (b - a) / long
            p, q = a + d * edge, b - d * edge
            self.panes([p + Vector((0, 0, z0)), q + Vector((0, 0, z0)), q + Vector((0, 0, z1)), p + Vector((0, 0, z1))],
                       max(1, round((long - 2 * edge) / wide)), max(1, round((z1 - z0) / high)), style, color)
            if edge:
                for u, v in ((a, p), (q, b)):
                    self.face([u + Vector((0, 0, z0)), v + Vector((0, 0, z0)), v + Vector((0, 0, z1)), u + Vector((0, 0, z1))], color)
        if roof:
            self.face([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], roof)
        if solid:
            self.solid(x0, y0, z0, x1, y1, z1)
        return self

    def belt(self, x0, y0, x1, y1, z, tall, out, color, top=None):
        """A cornice round a block, sticking out."""
        self.box(((x0 + x1) / 2, (y0 + y1) / 2, z + tall / 2), (x1 - x0 + 2 * out, y1 - y0 + 2 * out, tall), color, 0.0, skip=("-z",) if z < 0.05 else ())
        if top:
            self.face([(x0 - out, y0 - out, z + tall + 0.01), (x1 + out, y0 - out, z + tall + 0.01), (x1 + out, y1 + out, z + tall + 0.01), (x0 - out, y1 + out, z + tall + 0.01)], top)
        return self

    def flat_roof(self, x0, y0, x1, y1, z, wall, tall=1.0, thick=0.7, out=0.35, seed=0.0, floor="#eef4fb"):
        """A low wall round a flat roof, with a pillow of snow on it that hangs over the edge."""
        x0, y0, x1, y1 = x0 - out, y0 - out, x1 + out, y1 + out
        self.face([(x0 + thick, y0 + thick, z + 0.02), (x1 - thick, y0 + thick, z + 0.02), (x1 - thick, y1 - thick, z + 0.02), (x0 + thick, y1 - thick, z + 0.02)], floor)
        outer = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        inner = [(x0 + thick, y0 + thick), (x1 - thick, y0 + thick), (x1 - thick, y1 - thick), (x0 + thick, y1 - thick)]
        for i in range(4):
            k = (i + 1) % 4
            self.face([(*outer[i], z - 0.5), (*outer[k], z - 0.5), (*outer[k], z + tall), (*outer[i], z + tall)], wall)
            self.face([(*inner[k], z), (*inner[i], z), (*inner[i], z + tall), (*inner[k], z + tall)], mix(wall, "#4a5a86", 0.25))
        self.face([(*p, z - 0.5) for p in reversed(outer)], mix(wall, "#4a5a86", 0.4))
        self.snow_ring(outer, inner, z + tall, seed)
        return self

    def snow_ring(self, outer, inner, z, seed=0.0, thick=0.42, step=2.6, lip=0.30):
        """Snow along a closed edge (four corners, against the clock): soft, with a wavy border outside."""
        rows = []
        for i in range(4):
            a, b = Vector(outer[i]), Vector(outer[(i + 1) % 4])
            c, d = Vector(inner[i]), Vector(inner[(i + 1) % 4])
            n = max(2, round((b - a).length / step))
            way = (b - a).normalized()
            side = Vector((way.y, -way.x))
            for k in range(n):
                t = k / n
                p, q = a.lerp(b, t), c.lerp(d, t)
                if k == 0:
                    last = (Vector(outer[i]) - Vector(outer[i - 1])).normalized()
                    side_ = (side + Vector((last.y, -last.x))).normalized()
                else:
                    side_ = side
                drip = 0.28 + 0.20 * math.sin(k * 2.1 + seed + i * 1.7) + 0.10 * math.sin(k * 3.7 + seed * 2)
                out = Vector((side_.x, side_.y, 0))
                flat = lambda v, zz: Vector((v.x, v.y, zz))  # noqa: E731
                rows.append([(flat(p, z - drip) + out * lip * 0.8, out - Vector((0, 0, 0.4))), (flat(p, z + 0.1) + out * lip, out + Vector((0, 0, 0.3))),
                             (flat(p, z + thick) - out * 0.05, out * 0.4 + Vector((0, 0, 1))), (flat(q, z + thick * 0.9) + out * 0.08, -out * 0.4 + Vector((0, 0, 1))), (flat(q, z - 0.05) - out * 0.06, -out)])
        cols = (SNOW_LOW, "#e6f0fa", SNOW, SNOW, "#dbe8f6")
        for i, a in enumerate(rows):
            b = rows[(i + 1) % len(rows)]
            for k in range(4):
                self.face([a[k][0], b[k][0], b[k + 1][0], a[k + 1][0]], [cols[k], cols[k], cols[k + 1], cols[k + 1]], [a[k][1], b[k][1], b[k + 1][1], a[k + 1][1]])

    def cap(self, x0, y0, x1, y1, z, seed=0.0, thick=0.5):
        """A whole flat top covered with snow."""
        mid = ((x0 + x1) / 2, (y0 + y1) / 2)
        outer = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        inner = [(mid[0] + (x - mid[0]) * 0.5, mid[1] + (y - mid[1]) * 0.5) for x, y in outer]
        self.snow_ring(outer, inner, z, seed, thick)
        self.face([(x, y, z + thick * 0.9) for x, y in inner], SNOW)
        return self

    def awning(self, x0, x1, y, z, deep, color, stripes=True, drop=1.1, other="#fdf6ea"):
        """A striped roof over a shop window, at the front (towards -y)."""
        n = max(3, round((x1 - x0) / 1.1)) | 1
        for k in range(n):
            a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
            c = color if k % 2 == 0 or not stripes else other
            low = mix(c, "#4a3a5e", 0.15)
            self.face([(a, y - deep, z - drop), (b, y - deep, z - drop), (b, y, z), (a, y, z)], [low, low, c, c], [(0, -0.5, 0.8)] * 4)
            m = (a + b) / 2
            self.face([(a, y - deep, z - drop), (a, y - deep, z - drop - 0.35), (m, y - deep, z - drop - 0.6), (b, y - deep, z - drop - 0.35), (b, y - deep, z - drop)], c, out=(0, -1, 0))
        for x in (x0, x1):
            self.face([(x, y, z), (x, y - deep, z - drop), (x, y, z - drop)], mix(color, "#4a3a5e", 0.2), out=(-1 if x == x0 else 1, 0, 0))
        return self

    def door(self, x, y, wide=1.8, tall=2.9, color=WOOD, frame="#fff4e0", steps=0):
        """A door at the front."""
        self.box((x, y - 0.05, tall / 2 + 0.1), (wide + 0.6, 0.3, tall + 0.4), frame, 0.0, skip=("+y", "-z"))
        self.box((x, y - 0.12, tall / 2), (wide, 0.3, tall), color, 0.0, skip=("+y", "-z"))
        self.box((x, y - 0.30, tall * 0.62), (wide * 0.62, 0.06, tall * 0.46), GLASS, 0.0, skip=("+y",))
        for k in range(steps):
            self.box((x, y - 0.5 - 0.3 * (steps - k), 0.12 + 0.24 * k), (wide + 1.4, 1.0 + 0.6 * (steps - k), 0.24), STONE, 0.0, skip=("-z",))
        return self

    def chimney(self, x, y, z, color="#c9694e", tall=2.4, wide=1.5):
        self.box((x, y, z + tall / 2), (wide, wide, tall), color, 0.0, skip=("-z",))
        self.box((x, y, z + tall), (wide + 0.4, wide + 0.4, 0.35), mix(color, "#3a2a4e", 0.2), 0.0)
        self.box((x, y, z + tall + 0.3), (wide + 0.3, wide + 0.3, 0.28), SNOW, 0.1)
        self.solid(x - wide / 2, y - wide / 2, z, x + wide / 2, y + wide / 2, z + tall)
        return self

    def part(self, name="clay"):
        seen, verts, faces, normals, colors, alphas, uvs, kinds, taken = {}, [], [], [], [], [], [], [], set()
        for index, (p, n, c, kind) in enumerate(self.faces):
            uv, alpha = self.glass.get(index, ([(0, 0)] * len(p), 1.0))
            ring = []
            for q in p:
                key = (round(q.x, 4), round(q.y, 4), round(q.z, 4))
                if key not in seen:
                    seen[key] = len(verts)
                    verts.append(tuple(q))
                ring.append(seen[key])
            keep = [i for i in range(len(ring)) if ring[i] != ring[i - 1]]
            if len(keep) < 3 or len({ring[i] for i in keep}) < len(keep):
                continue
            ring = [ring[i] for i in keep]
            if frozenset(ring) in taken:
                ring = list(range(len(verts), len(verts) + len(ring)))
                verts += [tuple(p[i]) for i in keep]
            taken.add(frozenset(ring))
            faces.append(ring)
            normals += [tuple(n[i]) for i in keep]
            colors += [x for i in keep for x in (*c[i], alpha)]
            uvs += [x for i in keep for x in (uv[i][0], uv[i][1])]
            kinds.append(kind)
        me = bpy.data.meshes.new(name)
        me.from_pydata(verts, [], faces)
        me.uv_layers.new(name="UVMap")
        me.uv_layers[0].data.foreach_set("uv", uvs)
        order = sorted(set(kinds), key=lambda k: k != "soft")
        for k in order:
            me.materials.append(_paint(k))
        me.polygons.foreach_set("material_index", [order.index(k) for k in kinds])
        me.polygons.foreach_set("use_smooth", [True] * len(faces))
        layer = me.color_attributes.new("Color", "BYTE_COLOR", "CORNER")
        layer.data.foreach_set("color", colors)
        me.update()
        me.use_auto_smooth, me.auto_smooth_angle = True, math.pi
        me.normals_split_custom_set(normals)
        o = bpy.data.objects.new(name, me)
        bpy.context.collection.objects.link(o)
        return o


def build(things, file):
    """Builds all or those named after "--": things = {id: function -> Mason or [(name, clay, pivot), ...]}; numbers go into assets/models/city/<file>.json."""
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    os.makedirs(FOLDER, exist_ok=True)
    path = os.path.join(FOLDER, file + ".json")
    for one in names or things:
        if one not in things:
            continue
        reset()
        what = things[one]()
        parts = [("Body", what, (0, 0, 0))] if isinstance(what, Clay) else what
        for name, clay, pivot in parts:
            made(name, [clay.part()], pivot)
        bpy.context.view_layer.update()
        meshes = [o for o in bpy.data.objects if o.type == "MESH"]
        points = [o.matrix_world @ v.co for o in meshes for v in o.data.vertices]
        low, high = [min(p[i] for p in points) for i in range(3)], [max(p[i] for p in points) for i in range(3)]
        shapes.export("city/" + one)
        numbers = {"triangles": sum(len(p.vertices) - 2 for o in meshes for p in o.data.polygons), "size": [round(high[i] - low[i], 2) for i in (0, 2, 1)]}
        for name, clay, _ in parts:
            for key in ("boxes", "rounds"):
                if getattr(clay, key, None):
                    numbers[key] = numbers.get(key, []) + getattr(clay, key)
        known = json.load(open(path)) if os.path.exists(path) else {}
        known[one] = numbers
        with open(path, "w") as f:
            f.write("{\n" + ",\n".join("\t%s: %s" % (json.dumps(k), json.dumps(known[k])) for k in sorted(known)) + "\n}\n")
