"""What the things of the building site are made of (tools/blender/site_*.py): a lump of clay to which cheap shapes are added, every corner with its own
colour and normal, so that a block of 44 triangles looks round. It gives an ordinary part for made() of furniture_kit.py.

    c = Clay()
    c.box((0, 0, 0.5), (1, 1, 1), "#ffffff", 0.08)
    made("Body", [c.part()])"""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
from furniture_kit import _paint, linear, made, marker, mesh_of, look, mix, reset  # noqa: E402,F401

TAU = 2 * math.pi
SNOW, SNOW_LOW = "#fbfdff", "#c9dcf2"
FOLDER = os.path.join(shapes.OUT, "site")


def smooth(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


class Clay:
    def __init__(self, shade=None):
        self.faces = []     # (points, normals, colours, kind)
        self.shade = shade  # shade(point, normal, colour) -> colour, in the place where the thing stands
        self.m = Matrix.Identity(4)

    def at(self, where=(0, 0, 0), turn=(0, 0, 0), size=1.0):
        """What is added from now on is turned (x, y, z) and moved."""
        s = size if isinstance(size, (tuple, list)) else (size,) * 3
        self.m = Matrix.Translation(where) @ Matrix.Rotation(turn[2], 4, "Z") @ Matrix.Rotation(turn[1], 4, "Y") @ Matrix.Rotation(turn[0], 4, "X") @ Matrix.Diagonal((*s, 1))
        return self

    def face(self, points, color, normals=None, out=None, kind="soft"):
        """One face; normals = one for every point or None for a flat one; out = roughly where it looks (else: against the clock)."""
        p = [Vector(q) for q in points]
        flat = Vector((0, 0, 0))
        for i in range(1, len(p) - 1):
            flat += (p[i] - p[0]).cross(p[i + 1] - p[0])
        if flat.length < 1e-10:
            return self
        flat.normalize()
        n = [Vector(q).normalized() for q in normals] if normals is not None else None
        way = Vector(out) if out is not None else sum(n, Vector((0, 0, 0))) if n else flat
        colors = list(color) if isinstance(color, list) else [color] * len(p)
        if way.dot(flat) < 0:
            p.reverse()
            colors.reverse()
            flat = -flat
            if n:
                n.reverse()
        n = n or [flat] * len(p)
        turn = self.m.to_3x3().inverted().transposed()
        p, n = [self.m @ q for q in p], [(turn @ q).normalized() for q in n]
        if self.m.determinant() < 0:
            p, n, colors = p[::-1], n[::-1], colors[::-1]
        col = []
        for q, m, c in zip(p, n, colors):
            c = np.array(linear(c))
            col.append(np.clip(self.shade(q, m, c), 0, 1) if self.shade else c)
        self.faces.append((p, n, col, kind))
        return self

    def box(self, at, size, color, bevel=0.03, edge=None, skip=(), turn=None, kind="soft", under=None):
        """A block that looks round: 44 triangles, 12 with bevel=0. skip = sides nobody sees ("-x", "+z" ...); edge = the colour of the edges, under = of the bottom."""
        old = self.m
        if turn:
            self.m = self.m @ Matrix.Translation(at) @ Matrix.Rotation(turn[2], 4, "Z") @ Matrix.Rotation(turn[1], 4, "Y") @ Matrix.Rotation(turn[0], 4, "X")
            at = (0, 0, 0)
        h = np.array(size) / 2
        b = min(bevel, min(h) * 0.9)
        at = np.array(at, float)
        gone = {("xyz".index(s[1]), -1 if s[0] == "-" else 1) for s in skip}
        edge = color if edge is None else edge

        def corner(s, axis):
            """The point of the corner s which lies on the side of the axis."""
            q = np.array([s[k] * (h[k] - (0 if (k, s[k]) in gone else b)) for k in range(3)], float)
            q[axis] = s[axis] * h[axis]
            return tuple(at + q)

        def unit(axis, s):
            q = [0.0, 0.0, 0.0]
            q[axis] = s
            return tuple(q)
        for a in range(3):
            u, w = [k for k in range(3) if k != a]
            for s in (-1, 1):
                if (a, s) in gone:
                    continue
                pts = []
                for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    q = [0, 0, 0]
                    q[a], q[u], q[w] = s, i, j
                    pts.append(corner(q, a))
                self.face(pts, under if under is not None and a == 2 and s < 0 else color, out=unit(a, s), kind=kind)
        if b > 0:
            for a in range(3):  # edges along a
                u, w = [k for k in range(3) if k != a]
                for i in (-1, 1):
                    for j in (-1, 1):
                        if (u, i) in gone or (w, j) in gone:
                            continue
                        p, q = [0, 0, 0], [0, 0, 0]
                        p[a], p[u], p[w] = -1, i, j
                        q[a], q[u], q[w] = 1, i, j
                        self.face([corner(p, u), corner(q, u), corner(q, w), corner(p, w)], edge, [unit(u, i), unit(u, i), unit(w, j), unit(w, j)], kind=kind)
            for x in (-1, 1):
                for y in (-1, 1):
                    for z in (-1, 1):
                        if (0, x) in gone or (1, y) in gone or (2, z) in gone:
                            continue
                        self.face([corner((x, y, z), k) for k in range(3)], edge, [unit(0, x), unit(1, y), unit(2, z)], kind=kind)
        self.m = old
        return self

    def plate(self, outline, holes=(), y=0.0, color="#ffffff", out=(0, -1, 0), kind="soft"):
        """A flat plate in the plane X-Z with holes: lists of (x, z)."""
        loops = [[Vector((x, z, 0)) for x, z in ring] for ring in (outline, *holes)]
        flat = [p for ring in loops for p in ring]
        for t in tessellate_polygon(loops):
            self.face([(flat[i].x, y, flat[i].y) for i in t], color, out=out, kind=kind)
        return self

    def wall(self, outline, y0, y1, color, inside=False, round_=True, closed=True, kind="soft", sharp=50):
        """The side of a plate or of a hole (inside=True) from y0 to y1; soft where it turns by less than sharp degrees. color may be (front, back)."""
        n = len(outline)
        area = sum(outline[i][0] * outline[(i + 1) % n][1] - outline[(i + 1) % n][0] * outline[i][1] for i in range(n))
        s = (1 if area > 0 else -1) * (-1 if inside else 1)
        one, two = color if isinstance(color, tuple) else (color, color)
        norm = []
        for i in range(n):
            a, b = outline[i], outline[(i + 1) % n]
            norm.append(Vector((b[1] - a[1], 0, a[0] - b[0])).normalized() * s if (a[0] - b[0], a[1] - b[1]) != (0, 0) else Vector((0, 0, 1)))

        def soft(i, k):
            return (norm[i] + norm[k]).normalized() if round_ and norm[i].dot(norm[k]) > math.cos(math.radians(sharp)) else norm[i]
        for i in range(n if closed else n - 1):
            a, b = outline[i], outline[(i + 1) % n]
            na, nb = soft(i, (i - 1) % n), soft(i, (i + 1) % n)
            self.face([(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])], [one, one, two, two], [na, nb, nb, na], kind=kind)
        return self

    def block(self, outline, y0, y1, color, side=None, back=True, front=True, bevel=0.0, edge=None, kind="soft", holes=(), sharp=50):
        """A shape cut out of a board (x, z), from y0 (front) to y1; bevel = a soft front edge (and back edge, when it has a back)."""
        side = color if side is None else side
        a, b = y0, y1
        if bevel:
            inner = shrink(outline, bevel)
            for yy, y2, sign, on in ((y0, y0 + bevel, -1, front), (y1, y1 - bevel, 1, back)):
                if not on:
                    continue
                n = len(outline)
                turn = 1 if ring_area(outline) > 0 else -1
                for i in range(n):
                    k = (i + 1) % n
                    d = Vector((outline[k][1] - outline[i][1], 0, outline[i][0] - outline[k][0])).normalized() * turn
                    self.face([(inner[i][0], yy, inner[i][1]), (inner[k][0], yy, inner[k][1]), (outline[k][0], y2, outline[k][1]), (outline[i][0], y2, outline[i][1])], side if edge is None else edge,
                              [(0, sign, 0), (0, sign, 0), d, d], kind=kind)
            a, b = y0 + bevel if front else y0, y1 - bevel if back else y1
        else:
            inner = outline
        if front:
            self.plate(inner, holes, y0, color, kind=kind)
        if back:
            self.plate(inner, holes, y1, color, (0, 1, 0), kind=kind)
        self.wall(outline, a, b, side, kind=kind, sharp=sharp)
        for h in holes:
            self.wall(h, y0, y1, side, True, kind=kind, sharp=sharp)
        return self

    def lathe(self, profile, color, around=12, start=0.0, end=TAU, sharp=40, kind="soft", caps=True, deep=1.0):
        """Turned round Z: [(radius, height), ...] from the bottom to the top; color = one or a list with one for every strip."""
        n = len(profile)
        norm = []
        for i in range(n - 1):
            (r0, z0), (r1, z1) = profile[i], profile[i + 1]
            norm.append(Vector((z1 - z0, 0, r0 - r1)).normalized())

        def soft(i, k):
            return (norm[i] + norm[k]).normalized() if 0 <= k < n - 1 and norm[i].dot(norm[k]) > math.cos(math.radians(sharp)) else norm[i]

        def spin(q, a):
            return (q[0] * math.cos(a), q[0] * math.sin(a) * deep, q[2])
        for i in range(n - 1):
            col = color[i] if isinstance(color, list) else color
            (r0, z0), (r1, z1) = profile[i], profile[i + 1]
            n0, n1 = soft(i, i - 1), soft(i, i + 1)
            for k in range(around):
                a, b = (start + (end - start) * j / around for j in (k, k + 1))
                q = col(i, k) if callable(col) else col
                pts, ns = [(r0 * math.cos(a), r0 * math.sin(a) * deep, z0), (r0 * math.cos(b), r0 * math.sin(b) * deep, z0), (r1 * math.cos(b), r1 * math.sin(b) * deep, z1), (r1 * math.cos(a), r1 * math.sin(a) * deep, z1)], [spin(n0, a), spin(n0, b), spin(n1, b), spin(n1, a)]
                if r0 < 1e-6:
                    pts, ns = pts[1:], ns[1:]
                elif r1 < 1e-6:
                    pts, ns = pts[:3], ns[:3]
                self.face(pts, q, ns, kind=kind)
        if caps:
            for (r, z), up in ((profile[0], -1), (profile[-1], 1)):
                if r > 1e-6 and end - start > TAU - 0.01:
                    col = color[0 if up < 0 else -1] if isinstance(color, list) else color
                    self.face([(r * math.cos(TAU * k / around), r * math.sin(TAU * k / around) * deep, z) for k in range(around)], col(0, 0) if callable(col) else col, out=(0, 0, up), kind=kind)
        return self

    def ball(self, at, size, color, around=10, rings=6, kind="soft", rot=None, low=0.0, high=1.0):
        """low, high = the part of it from the bottom (0) to the top (1)."""
        size = (size,) * 3 if isinstance(size, (int, float)) else size
        old = self.m
        r = rot or (0, 0, 0)
        self.m = self.m @ Matrix.Translation(at) @ Matrix.Rotation(r[2], 4, "Z") @ Matrix.Rotation(r[1], 4, "Y") @ Matrix.Rotation(r[0], 4, "X") @ Matrix.Diagonal((*size, 1))
        a = [math.pi * (low + (high - low) * i / rings) for i in range(rings + 1)]
        self.lathe([(max(math.sin(t), 0) if 0 < t < math.pi - 1e-6 else 0.0, -math.cos(t)) for t in a], color, around, sharp=100, kind=kind, caps=low > 0 or high < 1)
        self.m = old
        return self

    def tube(self, points, radius, color, around=6, closed=False, caps=True, kind="soft", up=(0, 0, 1), steps=1, wide=1.0):
        """A pipe through the points (as they are; steps > 1 rounds the corners); radius = one or one for every point; color = one or a list for every span."""
        pts = [np.array(p, float) for p in points]
        rad = [radius] * len(pts) if isinstance(radius, (int, float)) else list(radius)
        colors = color
        if steps > 1:
            pts, rad, colors = _curve(pts, rad, color, steps, closed)
        n = len(pts)
        rows, sides = [], []
        for i in range(n):
            d = pts[(i + 1) % n] - pts[i - 1] if closed else pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]
            d /= max(np.linalg.norm(d), 1e-9)
            s = np.cross(d, up)
            if np.linalg.norm(s) < 0.05:
                s = np.cross(d, (0.3, 1.0, 0.1))
            s /= np.linalg.norm(s)
            t = np.cross(s, d)
            ring = [s * math.cos(TAU * j / around) + t * math.sin(TAU * j / around) for j in range(around)]
            rows.append([pts[i] + (s * math.cos(TAU * j / around) * wide + t * math.sin(TAU * j / around)) * rad[i] for j in range(around)])
            sides.append(ring)
        for i in range(n if closed else n - 1):
            k = (i + 1) % n
            col = colors[i % len(colors)] if isinstance(colors, list) else colors
            for j in range(around):
                m = (j + 1) % around
                self.face([rows[i][j], rows[i][m], rows[k][m], rows[k][j]], col, [sides[i][j], sides[i][m], sides[k][m], sides[k][j]], kind=kind)
        if caps and not closed:
            for i, d in ((0, pts[0] - pts[1]), (n - 1, pts[-1] - pts[-2])):
                if rad[i] > 0.004:
                    self.face(rows[i], (colors[0] if i == 0 else colors[-1]) if isinstance(colors, list) else colors, out=d, kind=kind)
        return self

    def stick(self, a, b, radius, color, around=6, end=None, caps=True, kind="soft"):
        return self.tube([a, b], [radius, radius if end is None else end], color, around, caps=caps, kind=kind)

    def snow(self, at, size, seed=0.0, around=12, turn=0.0, drip=0.17):
        """A lump of snow with a wavy border lying on something flat; size = half width, half depth, thickness."""
        old = self.m
        self.m = self.m @ Matrix.Translation(at) @ Matrix.Rotation(turn, 4, "Z")

        def edge(a, k, z):
            w = 1 + drip * math.sin(3 * a + seed) + drip * 0.35 * math.sin(5 * a + seed * 2.3)
            return Vector((size[0] * k * w * math.cos(a), size[1] * k * w * math.sin(a), z * size[2]))
        around += 4
        rows = [[edge(TAU * i / around, k, z) for i in range(around)] for k, z in ((1.0, 0.0), (0.97, 0.5), (0.66, 0.95))]
        top = Vector((0, 0, size[2] * 1.05))
        for i in range(around):
            k = (i + 1) % around
            a, b = Vector((math.cos(TAU * i / around), math.sin(TAU * i / around), 0)), Vector((math.cos(TAU * k / around), math.sin(TAU * k / around), 0))
            up = Vector((0, 0, 1))
            self.face([rows[0][i], rows[0][k], rows[1][k], rows[1][i]], [SNOW_LOW, SNOW_LOW, "#eaf3fc", "#eaf3fc"], [a, b, b + up * 0.6, a + up * 0.6])
            self.face([rows[1][i], rows[1][k], rows[2][k], rows[2][i]], ["#eaf3fc", "#eaf3fc", SNOW, SNOW], [a + up * 0.6, b + up * 0.6, up + b * 0.25, up + a * 0.25])
            self.face([rows[2][i], rows[2][k], top], SNOW, [up + a * 0.2, up + b * 0.2, up])
        self.m = old
        return self

    def piece(self, p, kind="soft"):
        """The triangles of a melted skin (football_keepers.py)."""
        for t, c in zip(p.t.tolist(), p.c):
            self.face([p.v[i] for i in t], tuple(c), [p.n[i] for i in t], kind=kind)
        return self

    def bands(self, outline, turn, wide, colors, y=0.0, shift=0.0, out=(0, -1, 0), kind="soft"):
        """A convex plate in the plane X-Z with slanting stripes: turn = the angle of the stripes, wide = the width of one."""
        way = Vector((math.cos(turn), math.sin(turn)))
        s = [Vector(q).dot(way) - shift for q in outline]
        for k in range(math.floor(min(s) / wide), math.ceil(max(s) / wide)):
            q = _clip(_clip(outline, way, k * wide + shift), -way, -(k + 1) * wide - shift)
            if len(q) > 2:
                self.face([(x, y, z) for x, z in q], colors[k % len(colors)], out=out, kind=kind)
        return self

    def count(self):
        return sum(len(f[0]) - 2 for f in self.faces)

    def part(self, name="clay"):
        """The ordinary Blender object: a part for made()."""
        seen, verts, faces, normals, colors = {}, [], [], [], []
        kinds, taken, alphas = [], {}, []
        still, spots = getattr(self, "still", None), []  # one number for every face, written where the game finds it (inside_kit.py)
        for index, (p, n, c, kind) in enumerate(self.faces):
            ring = []
            for q in p:
                key = (round(q.x, 5), round(q.y, 5), round(q.z, 5))
                if key not in seen:
                    seen[key] = len(verts)
                    verts.append(tuple(q))
                ring.append(seen[key])
            if len(set(ring)) < len(ring):
                keep = [i for i in range(len(ring)) if ring[i] != ring[i - 1]]
                if len(keep) < 3 or len({ring[i] for i in keep}) < len(keep):
                    continue
                ring, n, c = [ring[i] for i in keep], [n[i] for i in keep], [c[i] for i in keep]
            same = frozenset(ring)
            if same in taken:  # the back of a flag: Blender wants points of its own for it
                old, ring = ring, list(range(len(verts), len(verts) + len(ring)))
                verts += [verts[i] for i in old]
            taken[same] = len(faces)
            faces.append(ring)
            spots += [still[index] if still else 0.0] * len(ring)
            normals += [tuple(q) for q in n]
            colors += list(c)
            kinds.append("soft" if kind == "lit" else kind)
            alphas += [0.0 if kind == "lit" else 1.0] * len(ring)  # lit = glass that glows at night (assets/shaders/site_paint.gdshader)
        me = bpy.data.meshes.new(name)
        me.from_pydata(verts, [], faces)
        me.uv_layers.new(name="UVMap")
        if still:
            me.uv_layers[0].data.foreach_set("uv", [x for q in spots for x in (q, 0.0)])
        order = []
        for k in kinds:
            if k not in order:
                order.append(k)
        for k in order:
            me.materials.append(_paint(k))
        me.polygons.foreach_set("material_index", [order.index(k) for k in kinds])
        me.polygons.foreach_set("use_smooth", [True] * len(faces))
        layer = me.color_attributes.new("Color", "BYTE_COLOR", "CORNER")
        layer.data.foreach_set("color", [x for c, a in zip(colors, alphas) for x in (*c, a)])
        me.update()
        me.use_auto_smooth, me.auto_smooth_angle = True, math.pi
        me.normals_split_custom_set(normals)
        o = bpy.data.objects.new(name, me)
        bpy.context.collection.objects.link(o)
        return o


def _curve(pts, rad, color, steps, closed):
    n = len(pts)
    out, sizes, colors = [], [], []
    for i in range(n if closed else n - 1):
        q = [pts[(i + k) % n] if closed else pts[min(max(i + k, 0), n - 1)] for k in (-1, 0, 1, 2)]
        for k in range(steps):
            t = k / steps
            out.append(0.5 * (2 * q[1] + (q[2] - q[0]) * t + (2 * q[0] - 5 * q[1] + 4 * q[2] - q[3]) * t * t + (3 * q[1] - q[0] - 3 * q[2] + q[3]) * t ** 3))
            sizes.append(rad[i] * (1 - t) + rad[(i + 1) % n] * t)
            colors.append(color[i % len(color)] if isinstance(color, list) else color)
    if not closed:
        out.append(pts[-1])
        sizes.append(rad[-1])
    return out, sizes, colors


def _clip(q, way, low):
    """The part of a convex polygon where way * point > low."""
    out = []
    for i in range(len(q)):
        a, b = Vector(q[i - 1]), Vector(q[i])
        da, db = a.dot(way) - low, b.dot(way) - low
        if (da > 0) != (db > 0):
            out.append(tuple(a + (b - a) * (da / (da - db))))
        if db > 0:
            out.append(tuple(b))
    return out


def ring_area(q):
    return sum(q[i][0] * q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0] * q[i][1] for i in range(len(q))) / 2


def shrink(outline, by):
    """The outline moved inwards."""
    n, s = len(outline), 1 if ring_area(outline) > 0 else -1
    out = []
    for i in range(n):
        a, b, c = (Vector(outline[k % n]) for k in (i - 1, i, i + 1))
        d, e = (b - a).normalized(), (c - b).normalized()
        n0, n1 = Vector((-d.y, d.x)) * s, Vector((-e.y, e.x)) * s
        m = (n0 + n1)
        m = m / max(m.dot(m) / 2, 0.35)
        out.append(tuple(b + m * by))
    return out


def rect(x0, z0, x1, z1, cut=0.0):
    """A rectangle, its corners cut off."""
    if not cut:
        return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    return [(x0 + cut, z0), (x1 - cut, z0), (x1, z0 + cut), (x1, z1 - cut), (x1 - cut, z1), (x0 + cut, z1), (x0, z1 - cut), (x0, z0 + cut)]


def arch(x0, z0, x1, z1, n=6):
    """A door with a round top."""
    r, mid = (x1 - x0) / 2, (x0 + x1) / 2
    return [(x0, z0), (x1, z0)] + [(mid + r * math.cos(math.pi * k / n), z1 - r + r * math.sin(math.pi * k / n)) for k in range(n + 1)]


def disc(x, z, r, n=12, turn=0.0):
    return [(x + r * math.cos(TAU * k / n + turn), z + r * math.sin(TAU * k / n + turn)) for k in range(n)]


def build(things, extra=None):
    """Builds all or those named after "--"; writes the numbers into assets/models/site/things.json. extra = {id: more numbers}, filled while building."""
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    os.makedirs(FOLDER, exist_ok=True)
    path = os.path.join(FOLDER, "things.json")
    for one in names or things:
        reset()
        things[one]()
        bpy.context.view_layer.update()
        meshes = [o for o in bpy.data.objects if o.type == "MESH"]
        for o in meshes:
            if len(o.data.materials) > 2:
                print("Error: %s %s has %d surfaces" % (one, o.name, len(o.data.materials)))
        count = sum(len(p.vertices) - 2 for o in meshes for p in o.data.polygons)
        points = [o.matrix_world @ v.co for o in meshes for v in o.data.vertices]
        low, high = [min(p[i] for p in points) for i in range(3)], [max(p[i] for p in points) for i in range(3)]
        shapes.export("site/" + one)
        numbers = {"triangles": count, "size": [round(high[i] - low[i], 3) for i in (0, 2, 1)], "low": round(low[2], 3), "high": round(high[2], 3)}
        numbers.update((extra or {}).get(one, {}))
        known = json.load(open(path)) if os.path.exists(path) else {}
        known[one] = numbers
        with open(path, "w") as f:
            f.write("{\n" + ",\n".join("\t%s: %s" % (json.dumps(k), json.dumps(known[k])) for k in sorted(known)) + "\n}\n")
