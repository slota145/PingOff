"""Animal friends that live on the snow: crab, seal, bear, fox (assets/models/pets/<name>.glb, reference docs/references/things_pets.jpg).
Every part is a smooth shape made of joined balls and cones (solid), painted by vertex colours, so a part is one or two draw calls.
Moving parts are nodes with their pivot in the joint; the code that moves them: scripts/world/pets/. Eyes come with closed ones (ShutL,
ShutR: an arc squeezed to nothing until it is needed). Legs and paws of bear and fox are not children of the body: paws stay on the
snow and legs reach from the body to them. Bodies are cut in two with a ball between them (Body, Rear), so that they can bend.
Run: tools/blender/build.sh "pets_land.py [crab seal bear fox]". Blender axes: Z up, everything looks towards -Y; L is +X."""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapes import _object, blob, export, join, linear, material, parent, reset, tube  # noqa: E402

COLOR = "Color"


def color(code):
    return np.array(linear(code))


def mix(a, b, t):
    t = np.clip(np.asarray(t, float), 0, 1)[..., None]
    return np.asarray(a) * (1 - t) + np.asarray(b) * t


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# --- smooth shapes: functions of points (n, 3) -> distance to the surface ---

def ball(c, r, rot=None):
    """An ellipsoid; rot turns it (x, y, z angles)."""
    c, r = np.array(c, float), np.array([r] * 3 if isinstance(r, (int, float)) else r, float)
    turn = np.array(Matrix.Rotation(rot[2], 3, "Z") @ Matrix.Rotation(rot[1], 3, "Y") @ Matrix.Rotation(rot[0], 3, "X")) if rot else np.eye(3)

    def f(p):
        q = (p - c) @ turn
        k = np.linalg.norm(q / r, axis=1)
        g = np.linalg.norm(q / r ** 2, axis=1)
        return np.where(k < 1e-6, -r.min(), k * (k - 1) / np.maximum(g, 1e-9))
    return f


def cone(a, b, ra, rb, flat=None):
    """A rope from a to b with round ends; flat = (axis, factor) squeezes it across that direction."""
    a, b = np.array(a, float), np.array(b, float)

    def f(p):
        q, d = p - a, b - a
        t = np.clip(q @ d / (d @ d), 0, 1)
        off = q - t[:, None] * d
        if flat:
            n = np.array(flat[0], float) / np.linalg.norm(flat[0])
            off = off + (off @ n)[:, None] * n * (1 / flat[1] - 1)
        return np.linalg.norm(off, axis=1) - (ra + (rb - ra) * t)
    return f


def chain(points, radii, k=0.0, flat=None):
    return union([cone(points[i], points[i + 1], radii[i], radii[i + 1], flat) for i in range(len(points) - 1)], k)


def curve(points, radii, k=0.0, flat=None, steps=4):
    """A chain bent smoothly through the points."""
    q = np.column_stack([np.array(points, float), radii])
    out = []
    for i in range(len(q) - 1):
        a, b, c, d = q[max(i - 1, 0)], q[i], q[i + 1], q[min(i + 2, len(q) - 1)]
        out += [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in np.arange(steps) / steps]
    out.append(q[-1])
    return chain([o[:3] for o in out], [max(o[3], 0.002) for o in out], k, flat)


def union(shapes, k=0.03):
    def f(p):
        d = shapes[0](p)
        for s in shapes[1:]:
            e = s(p)
            if k > 0:
                h = np.maximum(k - np.abs(d - e), 0) / k
                d = np.minimum(d, e) - h * h * k / 4
            else:
                d = np.minimum(d, e)
        return d
    return f


def halves(f, at, radius, along=1):
    """The front and the back half of a body with a ball in the joint: they meet without a seam and can bend round it."""
    joint = ball(at, radius * 0.985)

    def front(p):
        y = p[:, along] - at[along]
        return np.minimum(np.maximum(f(p) + 0.012 * smooth(0.0, 0.03, y), y - 0.03), joint(p))

    def back(p):
        y = p[:, along] - at[along]
        return np.maximum(f(p) + 0.012 * smooth(0.0, 0.03, -y), -0.03 - y)
    return front, back


def gradient(f, p, e=0.002):
    g = np.stack([f(p + d) - f(p - d) for d in np.eye(3) * e], axis=1)
    return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)


def solid(name, f, paint, triangles, mat, low, high, cells=42, whole=None):
    """The surface of a shape inside the box low..high, with about so many triangles; paint(p, n) -> colours.
    whole = the uncut shape of a half: it gives the light on the seam."""
    low, high = np.array(low, float), np.array(high, float)
    h = (high - low).max() / cells
    size = np.ceil((high - low) / h).astype(int) + 2
    axes = [low[i] - h + np.arange(size[i] + 1) * h for i in range(3)]
    grid = np.stack(np.meshgrid(*axes, indexing="ij"), axis=-1)
    d = f(grid.reshape(-1, 3)).reshape(grid.shape[:3])
    inside = d < 0
    corners = sum(inside[i:size[0] + i, j:size[1] + j, k:size[2] + k].astype(int) for i in (0, 1) for j in (0, 1) for k in (0, 1))
    active = np.argwhere((corners > 0) & (corners < 8))
    index = -np.ones(size, int)
    index[tuple(active.T)] = np.arange(len(active))
    verts = low - h + (active + 0.5) * h
    for i in range(6):
        verts -= gradient(f, verts) * np.clip(f(verts), -h, h)[:, None] * 0.9
    faces = []
    for axis in range(3):
        u, v = (axis + 1) % 3, (axis + 2) % 3
        step = np.eye(3, dtype=int)
        a = inside[tuple(slice(0, -1) if i == axis else slice(None) for i in range(3))]
        b = inside[tuple(slice(1, None) if i == axis else slice(None) for i in range(3))]
        for c in np.argwhere(a != b):
            if c[u] == 0 or c[v] == 0 or c[u] >= size[u] or c[v] >= size[v]:
                continue
            quad = [index[tuple(c + w)] for w in (-step[u] - step[v], -step[v], (0, 0, 0), -step[u])]
            if min(quad) >= 0:
                faces.append(quad if a[tuple(c)] else quad[::-1])
    obj = _object(name, [tuple(q) for q in verts], [[int(i) for i in q] for q in faces], mat)
    now = 2 * len(faces)
    if now > triangles:
        less = obj.modifiers.new("less", "DECIMATE")
        less.ratio = triangles / now
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier="less")
    p = np.array([q.co for q in obj.data.vertices])
    for i in range(3):
        p -= gradient(f, p) * np.clip(f(p), -h / 2, h / 2)[:, None]
    obj.data.vertices.foreach_set("co", p.ravel())
    n = gradient(f, p, 0.004)
    if whole:
        n = np.where(np.abs(whole(p))[:, None] < 0.009, gradient(whole, p, 0.004), n)
    for q in obj.data.polygons:
        q.use_smooth = True
    obj.data.update()
    obj.data.use_auto_smooth = True
    obj.data.normals_split_custom_set_from_vertices([tuple(q) for q in n])
    tint(obj, paint(p, n))
    return obj


def tint(obj, colors):
    """Colours of all points: an array, or one colour."""
    layer = obj.data.color_attributes.get(COLOR) or obj.data.color_attributes.new(COLOR, "FLOAT_COLOR", "POINT")
    count = len(obj.data.vertices)
    rgba = np.ones((count, 4), np.float32)
    rgba[:, :3] = colors
    layer.data.foreach_set("color", rgba.ravel())
    return obj


def plain(obj, code):
    return tint(obj, color(code))


class Skin:
    """Finds places on finished parts, to paint cheeks and mouths exactly on the surface."""

    def __init__(self, *objects):
        self.trees = [(BVHTree.FromPolygons([v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]), o) for o in objects]

    def hit(self, start, way):
        """Point and normal where the ray meets the outside first."""
        best = None
        for tree, o in self.trees:
            at, n, i, far = tree.ray_cast(Vector(start), Vector(way))
            if at is not None and (best is None or far < best[2]):
                best = (np.array(at), np.array(n), far)
        return best

    def patch(self, at, way, outline, inner, outer, mat, up=(0, 0, 1), around=16, rings=3, lift=0.0035, curve=1.0, reach=0.3):
        """A painted spot: outline(angle) -> (sideways, up) in metres round the point at, thrown along way onto the surface."""
        way = np.array(way, float) / np.linalg.norm(way)
        side = np.cross(way, up)
        side /= np.linalg.norm(side)
        top = np.cross(side, way)
        verts, colors = [], []
        middle = self.hit(np.array(at) - way * reach, way)

        def put(x, y, t):
            got = self.hit(np.array(at) + side * x + top * y - way * reach, way)
            if got is None:
                got = middle
            verts.append(tuple(got[0] - way * lift))
            c = outer(np.array([got[0]]), np.array([got[1]]))[0] if callable(outer) else color(outer)
            colors.append(mix(color(inner), c, t ** curve))
        put(0, 0, 0.0)
        for r in range(1, rings + 1):
            for i in range(around):
                x, y = outline(2 * math.pi * i / around)
                put(x * r / rings, y * r / rings, r / rings)
        faces = [(0, 1 + i, 1 + (i + 1) % around) for i in range(around)]
        for r in range(rings - 1):
            for i in range(around):
                k = (i + 1) % around
                a, b = 1 + r * around, 1 + (r + 1) * around
                faces.append((a + i, b + i, b + k, a + k))
        o = _object("patch", verts, faces, mat)
        if sum(np.dot(np.array(q.normal), way) for q in o.data.polygons) > 0:
            o.data.flip_normals()
        return tint(o, np.array(colors))

    def line(self, points, radius, code, mat, way=(0, 1, 0), steps=2, around=4, reach=0.4):
        """A thin drawn line through points (x, y, z) thrown along way onto the surface."""
        way = np.array(way, float) / np.linalg.norm(way)
        out = []
        for p in points:
            got = self.hit(np.array(p) - way * reach, way)
            out.append(np.array(p) if got is None else got[0] - way * radius * 0.25)
        return plain(tube("line", out, [radius * 0.55] + [radius] * (len(out) - 2) + [radius * 0.55], mat, around=around, steps=steps, up=(0.01, -1, 0.02)), code)


def oval(w, h):
    return lambda a: (w * math.cos(a), h * math.sin(a))


def lens(w, h, deep, at, paint, mat, around=16, rings=4):
    """The front of a flat ball looking to -Y: a part of an eye."""
    verts, faces, colors = [], [], []
    verts.append((at[0], at[1] - deep, at[2]))
    colors.append(paint(0.0, 0.0))
    for r in range(1, rings + 1):
        t = math.sin(math.pi / 2 * r / rings)
        for i in range(around):
            a = 2 * math.pi * i / around
            x, z = t * math.cos(a), t * math.sin(a)
            verts.append((at[0] + w * x, at[1] - deep * math.sqrt(max(0.0, 1 - t * t)), at[2] + h * z))
            colors.append(paint(x, z))
    for i in range(around):
        k = (i + 1) % around
        faces.append((0, 1 + i, 1 + k))
        for r in range(rings - 1):
            a, b = 1 + r * around, 1 + (r + 1) * around
            faces.append((a + i, b + i, b + k, a + k))
    return tint(_object("lens", verts, faces, mat), np.array(colors))


FUR = SHINE = None


def seed():
    """A crumb of the other material hidden in an eye: Godot switches the vertex colours of a material on only when it is not the first
    one of some mesh. The fur gets this from the eyes, the shine from the noses."""
    return plain(_object("seed", [(0, 0.004, 0), (0.001, 0.004, 0), (0, 0.004, 0.001)], [(0, 1, 2)], FUR), "#ffffff")


def finish(name, parts, at=(0, 0, 0), to=None, frame=None):
    """Joins the parts (modelled round the pivot) into the node name."""
    for o in parts:
        if not o.data.use_auto_smooth:
            normals = [tuple(v.normal) for v in o.data.vertices]
            o.data.use_auto_smooth = True
            o.data.normals_split_custom_set_from_vertices(normals)
        o.data.auto_smooth_angle = math.pi
    join(parts[0], parts[1:])
    o = parts[0]
    o.name = o.data.name = name
    o.data.auto_smooth_angle = math.pi
    o.location = at
    if frame is not None:
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = Matrix(frame).to_quaternion()
    if to:
        parent(o, to)
    return o


def moved(o, at):
    o.data.transform(Matrix.Translation(at))
    return o


def eyes(skin, head, x, z, w, h, dark, light, white=None, lash=False, deep=0.35, lean=0.75, shut="#2c2630", start=-0.5, rim=(("#ffffff", 1.13),)):
    """Two big shiny eyes sitting on the head (EyeL, EyeR) and the closed ones (ShutL, ShutR). white = how much of it shows outside;
    rim = colours and sizes of the rings behind the iris."""
    black, blue = color(dark), color(light)

    def iris(px, pz):
        return mix(black, blue, smooth(0.05, 0.75, -pz + 0.1) * smooth(1.02, 0.80, math.hypot(px, pz)) * 0.95)
    for s, side in ((1, "L"), (-1, "R")):
        at, n, _far = skin.hit((s * x, start, z), (0, 1, 0))
        n = np.array([n[0] * lean, n[1], n[2] * 0.6])
        n /= np.linalg.norm(n)
        right = np.cross(-n, (0, 0, 1))
        right /= np.linalg.norm(right)
        up = np.cross(right, -n)
        frame = np.stack([right, -n, up], axis=1)
        parts = []
        d = w * deep
        for k, (ring, wide) in enumerate(rim if white is not None else ()):
            usual = wide == 1.13
            parts.append(lens(w * wide, h * (1.07 if usual else wide), d if usual else d * (0.55 - 0.2 * k), (s * w * white, 0.004 if usual else 0.0015 * k, 0), lambda a, b, ring=ring: color(ring), SHINE, around=15 if usual else 22, rings=2))
        parts.append(lens(w, h, d * 1.12, (0, -0.0015, 0), iris, SHINE, around=15, rings=4))
        glint = lambda a, b: color("#ffffff")  # noqa: E731
        parts.append(lens(w * 0.30, h * 0.27, 0.004, (-w * 0.30, -d * 0.98, h * 0.42), glint, SHINE, around=10, rings=2))
        parts.append(lens(w * 0.11, h * 0.10, 0.003, (w * 0.36, -d * 0.95, h * 0.30), glint, SHINE, around=7, rings=2))
        if lash:
            arc = [(s * w * 1.2 * math.cos(a), -d * 0.35, h * 1.12 * math.sin(a)) for a in np.linspace(2.5, 0.35, 7)]
            parts.append(plain(tube("lash", arc, [0.002, 0.005, 0.007, 0.008, 0.009, 0.009, 0.008], FUR, around=4, steps=1, up=(0, 1, 0)), "#20222e"))
            for a, long in ((0.62, 0.030), (0.30, 0.026)):
                q = np.array((s * w * 1.18 * math.cos(a), -d * 0.35, h * 1.1 * math.sin(a)))
                parts.append(plain(tube("lash", [q, q + np.array((s * long * 0.6, 0.004, long * 0.30)), q + np.array((s * long, 0.008, long * 0.75))], [0.007, 0.005, 0.0015], FUR, around=4, steps=1, up=(0, 1, 0)), "#20222e"))
        parts.append(seed())
        place = at + n * (d * 0.12)
        finish("Eye" + side, parts, place, head, frame)
        arc = [(w * 1.05 * math.cos(a), -d * 0.75 + abs(math.cos(a)) * d * 0.5, h * 0.62 * math.sin(a) + h * 0.32) for a in np.linspace(math.pi + 0.15, 2 * math.pi - 0.15, 7)]
        o = finish("Shut" + side, [plain(tube("shut", arc, [w * 0.10] + [w * 0.16] * 5 + [w * 0.10], FUR, around=5, steps=1, up=(0, 1, 0)), shut)], place, head, frame)
        o.scale = (1, 1, 0.001)


def enlarge(node, k):
    """A bigger head with everything on it."""
    node.data.transform(Matrix.Scale(k, 4))
    for o in node.children:
        o.data.transform(Matrix.Scale(k, 4))
        o.location *= k


def turn_round(root, at):
    """Moves the pivot of the body to its middle."""
    root.data.transform(Matrix.Translation(-Vector(at)))
    for o in root.children:
        o.location -= Vector(at)
    root.location = at


def tuft(at, way, long, wide, code, bend=(0, 0, 0), mat=None, around=4):
    """A lock of fur standing out of the surface."""
    at, way, bend = np.array(at, float), np.array(way, float), np.array(bend, float)
    way /= np.linalg.norm(way)
    o = tube("tuft", [at - way * long * 0.4, at + way * long * 0.45 + bend * 0.35, at + way * long + bend], [wide, wide * 0.72, 0.002], mat or FUR, around=around, steps=1)
    return plain(o, code) if isinstance(code, str) else tint(o, code)


# --- the animals ---

def crab():
    red, dark, light = color("#f0523f"), color("#c93a30"), color("#ff7a5c")

    def shell(p, n):
        return mix(mix(red, dark, 0.75 * smooth(0.25, 1.0, -n[:, 2])), light, 0.75 * smooth(0.55, 1.0, n[:, 2]))

    def limb(p, n):
        return mix(mix(red, dark, 0.7 * smooth(0.1, 1.0, -n[:, 2])), light, 0.6 * smooth(0.4, 1.0, n[:, 2]))
    mid = (0, 0, 0.170)
    f = ball(mid, (0.168, 0.125, 0.128))
    body = solid("Body", lambda p: f(p + np.array(mid)), lambda p, n: shell(p, n), 560, FUR, (-0.2, -0.15, -0.15), (0.2, 0.15, 0.15), 30)
    skin = Skin(body)
    belly = skin.patch((0, 0, -0.075), (0, 1, 0), lambda a: (0.092 * math.cos(a), 0.062 * math.sin(a) + (0.012 if math.sin(a) > 0 else 0.0)), "#ffc894", "#ffab78", FUR, around=22, rings=4, lift=0.006)
    parts = [body, belly]
    for s in (1, -1):
        parts.append(skin.patch((s * 0.088, 0, 0.036), (0, 1, 0), oval(0.026, 0.017), "#ff9a86", shell, FUR, around=12, rings=2, curve=1.6))
    parts.append(skin.line([(x, 0, 0.034 - 0.024 * math.cos(x / 0.038 * 1.35)) for x in np.linspace(-0.038, 0.038, 7)], 0.0052, "#6a1a1c", FUR))
    for x, z, w in ((-0.022, 0.083, 0.012), (0.004, 0.090, 0.008)):
        parts.append(skin.patch((x, -0.06, z), (0, 0.55, -1), oval(w, w * 0.6), "#ffc0ac", "#ff9a86", SHINE, up=(0, 0, 1), around=8, rings=1))
    root = finish("Body", parts, mid)
    for s, side in ((1, "L"), (-1, "R")):
        g = union([chain([(0, 0, -0.02), (s * 0.004, 0, 0.03), (s * 0.012, -0.004, 0.075)], [0.019, 0.0145, 0.018], 0.01), ball((s * 0.016, -0.006, 0.112), 0.056)], 0.018)
        stalk = finish("Stalk" + side, [solid("s", g, limb, 260, FUR, (-0.08, -0.07, -0.05), (0.08, 0.07, 0.18), 30)], (s * 0.066, -0.028, 0.092), root)

        def look(a, b):
            r = math.hypot(a, b)
            return mix(color("#2a100c"), color("#a4501f"), smooth(0.0, 0.8, -b + 0.05) * smooth(1.0, 0.75, r))
        c = (s * 0.016, -0.006, 0.112)
        w = 0.044
        white = lens(w, w, 0.032, (0, -0.030, 0), lambda a, b: color("#fffaf5"), SHINE, around=18, rings=4)
        iris = lens(w * 0.76, w * 0.84, 0.032, (-s * 0.004, -0.0335, 0.002), look, SHINE, around=16, rings=4)
        shine = lens(w * 0.26, w * 0.26, 0.004, (-s * 0.004 - 0.010, -0.0612, 0.016), lambda a, b: color("#ffffff"), SHINE, around=9, rings=2)
        finish("Eye" + side, [white, iris, shine, seed()], c, stalk)
        arc = [(w * 0.95 * math.cos(a), -0.0600 + abs(math.cos(a)) * 0.020, w * 0.6 * math.sin(a) + w * 0.25) for a in np.linspace(math.pi + 0.15, 2 * math.pi - 0.15, 7)]
        shut = finish("Shut" + side, [plain(tube("shut", arc, [0.004] + [0.0075] * 5 + [0.004], FUR, around=5, steps=1, up=(0, 1, 0)), "#6a1a1c")], c, stalk)
        shut.scale = (1, 1, 0.001)
        # the arm: two short links, then the claw with a jaw that opens
        arm = finish("Arm" + side, [solid("a", chain([(0, 0, 0), (s * 0.052, -0.012, 0.018)], [0.021, 0.029]), limb, 90, FUR, (-0.1, -0.06, -0.06), (0.1, 0.06, 0.07), 26)], (s * 0.142, -0.03, 0.015), root)
        fore = finish("Fore" + side, [solid("a", chain([(0, 0, 0), (s * 0.018, -0.006, 0.042)], [0.024, 0.030]), limb, 84, FUR, (-0.07, -0.06, -0.05), (0.07, 0.06, 0.09), 24)], (s * 0.062, -0.014, 0.026), arm)
        big = union([ball((s * 0.014, 0, 0.054), (0.062, 0.042, 0.058)), chain([(s * 0.034, 0, 0.055), (s * 0.050, 0, 0.110), (s * 0.040, 0, 0.158), (s * 0.018, 0, 0.196)], [0.046, 0.043, 0.026, 0.009], 0.01, ((0, 1, 0), 0.85)),
                     ball((s * 0.016, 0, 0.140), 0.011), ball((s * 0.010, 0, 0.110), 0.011)], 0.014)
        claw = finish("Claw" + side, [solid("c", big, limb, 420, FUR, (-0.10, -0.06, -0.03), (0.12, 0.06, 0.22), 40)], (s * 0.022, -0.006, 0.058), fore)
        small = union([chain([(0, 0, 0), (-s * 0.018, 0, 0.040), (-s * 0.006, 0, 0.090)], [0.023, 0.025, 0.009], 0.01, ((0, 1, 0), 0.9)), ball((s * 0.006, 0, 0.040), 0.009)], 0.012)
        finish("Pinch" + side, [solid("p", small, limb, 170, FUR, (-0.07, -0.05, -0.04), (0.07, 0.05, 0.12), 30)], (-s * 0.026, 0, 0.084), claw)
        for i, (x, y, z) in enumerate(((0.100, -0.072, -0.062), (0.138, -0.008, -0.040), (0.140, 0.056, -0.020))):
            leg = finish("Leg%d%s" % (i + 1, side), [solid("l", chain([(0, 0, 0), (s * 0.030, 0, 0.004), (s * 0.070, 0, 0)], [0.017, 0.023, 0.018], 0.01), limb, 64, FUR, (-0.1, -0.04, -0.04), (0.1, 0.04, 0.04), 24)], (s * x, y, z), root)
            finish("Shin%d%s" % (i + 1, side), [solid("l", chain([(0, 0, 0.003), (s * 0.006, 0, -0.030), (0, 0, -0.088)], [0.017, 0.019, 0.005], 0.01), limb, 64, FUR, (-0.04, -0.04, -0.11), (0.04, 0.04, 0.04), 24)], (s * 0.070, 0, 0), leg)


def seal():
    cream, shade, grey = color("#f1e7d3"), color("#cdbfa9"), color("#bdb5a8")

    def fur(p, n):
        return mix(cream, shade, 0.8 * smooth(0.1, 1.0, -n[:, 2]) + 0.12 * smooth(0.3, 0.9, np.abs(n[:, 0])))
    shape = union([ball((0, -0.06, 0.205), (0.215, 0.235, 0.205)), ball((0, -0.15, 0.29), (0.212, 0.175, 0.20)), ball((0, 0.16, 0.165), (0.165, 0.24, 0.150)),
                   cone((0, 0.22, 0.135), (0, 0.46, 0.075), 0.115, 0.048)], 0.10)
    joint = np.array((0, 0.10, 0.165))
    front, back = halves(shape, joint, 0.170)
    chest = solid("Body", front, fur, 500, FUR, (-0.26, -0.36, -0.02), (0.26, 0.30, 0.55), 40, shape)
    root = finish("Body", [chest])
    rear_f = lambda p: back(p + joint)  # noqa: E731
    rear = solid("Rear", rear_f, fur, 340, FUR, (-0.22, -0.06, -0.18), (0.22, 0.45, 0.2), 40, lambda p: shape(p + joint))
    skin = Skin(rear)
    spots = [skin.patch((x, y, 0.1), (-x * 2.5, 0, -1), oval(r, r * 1.3), "#d3cbbd", "#d9d1c4", FUR, up=(0, 1, 0), around=8, rings=1)
             for x, y, r in ((0.075, 0.035, 0.013), (0.105, 0.060, 0.012), (0.080, 0.085, 0.011), (0.112, 0.105, 0.012), (-0.075, 0.05, 0.013), (-0.10, 0.08, 0.012), (-0.07, 0.10, 0.011))]
    back_part = finish("Rear", [rear] + spots, joint, root)
    for s, side in ((1, "L"), (-1, "R")):
        fin = union([chain([(0, 0, 0), (s * 0.045, 0.085, -0.008), (s * 0.075, 0.175, -0.020)], [0.030, 0.045, 0.030], 0.02, ((0, 0, 1), 0.42)), cone((s * 0.02, 0.05, 0), (s * 0.035, 0.165, -0.018), 0.03, 0.026, ((0, 0, 1), 0.42))], 0.02)
        o = solid("f", fin, fur, 170, FUR, (-0.12, -0.05, -0.06), (0.12, 0.22, 0.05), 34)
        fs = Skin(o)
        lines = [fs.line([(s * (x0 * 0.7), 0.105, 0), (s * x0, 0.17, 0)], 0.0035, "#b9ae9c", FUR, way=(0, 0, -1), steps=1) for x0 in (0.045, 0.068)]
        finish("Tail" + side, [o] + lines, np.array((s * 0.022, 0.445, 0.072)) - joint, back_part)
        paw = union([chain([(0, 0, 0), (s * 0.068, -0.035, -0.075), (s * 0.128, -0.105, -0.118)], [0.070, 0.066, 0.046], 0.03, ((s * 0.55, 0.2, 0.85), 0.55)), ball((s * 0.124, -0.118, -0.118), (0.060, 0.070, 0.025), (0, 0, s * 0.4))], 0.03)
        o = solid("f", paw, fur, 210, FUR, (-0.22, -0.23, -0.17), (0.22, 0.10, 0.09), 38)
        fs = Skin(o)
        lines = [fs.line([(s * x0, -0.130, 0), (s * (x0 + 0.010), -0.166, 0)], 0.004, "#aa9c88", FUR, way=(0, 0, -1), steps=1) for x0 in (0.098, 0.122, 0.146)]
        finish("Flipper" + side, [o] + lines, (s * 0.150, -0.150, 0.150), root)
    neck = np.array((0, -0.13, 0.355))
    c = np.array((0, -0.20, 0.462)) - neck
    face = union([ball(c, (0.212, 0.195, 0.205)), ball(c + (0, -0.02, -0.075), (0.205, 0.180, 0.130)), ball(c + (0, -0.150, -0.065), (0.085, 0.060, 0.055))], 0.05)
    head = solid("Head", face, fur, 620, FUR, (-0.26, -0.36, -0.2), (0.26, 0.2, 0.36), 42)
    skin = Skin(head)
    parts = [head]
    muzzle = [plain(blob("m", (0.046, 0.034, 0.038), c + (s * 0.033, -0.196, -0.077), FUR, around=12, rings=8), "#b3aa9e") for s in (1, -1)]
    parts += muzzle + [plain(blob("chin", (0.030, 0.026, 0.020), c + (0, -0.186, -0.110), FUR, around=8, rings=6), "#e9e0d2")]
    parts.append(tint(blob("nose", (0.031, 0.020, 0.021), c + (0, -0.224, -0.047), SHINE, around=12, rings=8), color("#26262d")))
    skin2 = Skin(head, *muzzle)
    parts.append(skin2.line([c + q for q in ((0, 0, -0.062), (0, 0, -0.082), (0, 0, -0.098))], 0.004, "#4b433f", FUR, steps=2))
    for s in (1, -1):
        parts.append(skin2.line([c + q for q in ((0, 0, -0.098), (s * 0.020, 0, -0.110), (s * 0.042, 0, -0.106), (s * 0.060, 0, -0.094))], 0.004, "#4b433f", FUR, steps=2))
        parts.append(skin.patch(c + (s * 0.143, 0, -0.080), (0, 1, 0), oval(0.040, 0.030), "#ffb3ae", fur, FUR, around=14, rings=3, curve=1.3))
        parts.append(skin.patch(c + (s * 0.066, 0, 0.098), (0, 1, 0), oval(0.016, 0.012), "#b9b2a6", "#c4bdb1", FUR, around=10, rings=1))
        for k in range(3):
            q = c + (s * 0.062, -0.205, -0.070 - 0.012 * k)
            parts.append(plain(tube("whisker", [q, q + (s * 0.05, 0.002, 0.010 - 0.013 * k), q + (s * 0.098, 0.022, 0.004 - 0.026 * k)], [0.0030, 0.0025, 0.0010], FUR, around=3, steps=1), "#7a7068"))
            if k < 2:
                parts.append(plain(blob("dot", (0.0035,) * 3, c + (s * (0.046 + 0.012 * k), -0.227 + 0.006 * k, -0.068 - 0.010 * k), FUR, around=5, rings=4), "#5d554f"))
    node = finish("Head", parts, neck, root)
    eyes(skin, node, 0.092, c[2] + 0.006, 0.043, 0.052, "#0e1420", "#46618c", white=0.10)
    turn_round(root, joint)


def bear():
    cream, shade = color("#f6ead2"), color("#cdb794")

    def fur(p, n):
        return mix(cream, shade, 0.75 * smooth(0.0, 1.0, -n[:, 2]) + 0.10 * smooth(0.4, 1.0, np.abs(n[:, 0])))
    shape = union([ball((0, -0.09, 0.345), (0.190, 0.190, 0.180)), ball((0, 0.05, 0.340), (0.190, 0.260, 0.178)), ball((0, 0.17, 0.345), (0.205, 0.200, 0.190))], 0.08)
    joint = np.array((0, 0.05, 0.345))
    front, back = halves(shape, joint, 0.186)
    root = finish("Body", [solid("b", front, fur, 420, FUR, (-0.25, -0.34, 0.1), (0.25, 0.25, 0.6), 36, shape)])
    back_part = finish("Rear", [solid("r", lambda p: back(p + joint), fur, 300, FUR, (-0.25, -0.06, -0.22), (0.25, 0.36, 0.25), 36, lambda p: shape(p + joint))], joint, root)
    tail = [solid("t", ball((0, 0.035, 0.015), (0.050, 0.055, 0.050)), fur, 110, FUR, (-0.07, -0.05, -0.06), (0.07, 0.11, 0.08), 20)]
    tail += [tuft((x, 0.055, 0.045), (x * 6, 0.5, 0.9), 0.05, 0.022, "#f6ead2") for x in (-0.018, 0.018)]
    finish("Tail", tail, np.array((0, 0.355, 0.435)) - joint, back_part)
    for s, side in ((1, "L"), (-1, "R")):
        for end, y, r in (("F", -0.150, 0.0), ("B", 0.205, 0.004)):
            top = 0.27
            low = 0.075
            leg = solid("l", union([cone((0, 0, 0.0), (0, 0, -(top - low)), 0.092 + r, 0.074), ball((0, 0, 0.02), (0.095 + r, 0.10, 0.10))], 0.03), fur, 130, FUR, (-0.12, -0.12, -0.32), (0.12, 0.12, 0.14), 30)
            finish("Leg%s%s" % (end, side), [leg], (s * 0.112, y, top))
            paw = solid("p", union([ball((0, -0.022, -0.022), (0.086, 0.098, 0.052)), ball((0, 0, 0.01), 0.074)], 0.03), fur, 130, FUR, (-0.12, -0.15, -0.09), (0.12, 0.11, 0.10), 28)
            ps = Skin(paw)
            lines = [ps.line([(x, 0, 0.004), (x * 1.08, 0, -0.018), (x * 1.08, 0, -0.040)], 0.0052, "#a58a66", FUR, steps=1) for x in (-0.026, 0.026)]
            pads = [ps.patch((0, 0.0, 0), (0, 0, 1), oval(0.042, 0.033), "#c9a78c", "#c9a78c", FUR, up=(0, -1, 0), around=10, rings=1)]
            pads += [ps.patch((x, -0.062 + abs(x) * 0.35, 0), (0, 0, 1), oval(0.016, 0.018), "#c9a78c", "#c9a78c", FUR, up=(0, -1, 0), around=7, rings=1) for x in (-0.044, 0, 0.044)]
            finish("Paw%s%s" % (end, side), [paw] + lines + pads, (s * 0.112, y, low))
    neck = np.array((0, -0.17, 0.44))
    c = np.array((0, -0.255, 0.560)) - neck
    face = union([ball(c, (0.218, 0.190, 0.190)), ball(c + (0.075, -0.02, -0.070), (0.150, 0.150, 0.115)), ball(c + (-0.075, -0.02, -0.070), (0.150, 0.150, 0.115))], 0.06)
    head = solid("Head", face, fur, 520, FUR, (-0.28, -0.32, -0.12), (0.28, 0.16, 0.36), 42)
    skin = Skin(head)
    muzzle = solid("m", ball(c + (0, -0.158, -0.068), (0.086, 0.060, 0.072)), lambda p, n: mix(color("#e3cba6"), color("#c2a47c"), 0.8 * smooth(0.2, 1.0, -n[:, 2])), 180, FUR, c + (-0.1, -0.24, -0.15), c + (0.1, -0.08, 0.02), 26)
    ms = Skin(muzzle)
    parts = [head, muzzle, tint(blob("nose", (0.042, 0.026, 0.028), c + (0, -0.214, -0.036), SHINE, around=14, rings=8), color("#33251f"))]
    parts.append(plain(blob("shine", (0.014, 0.005, 0.006), c + (-0.008, -0.2365, -0.022), SHINE, around=8, rings=5), "#8a7468"))
    brown = "#4a3428"
    parts.append(ms.line([c + q for q in ((0, 0, -0.056), (0, 0, -0.074), (0, 0, -0.092))], 0.005, brown, FUR, steps=2))
    for s in (1, -1):
        parts.append(ms.line([c + q for q in ((0, 0, -0.092), (s * 0.016, 0, -0.105), (s * 0.036, 0, -0.103), (s * 0.050, 0, -0.084))], 0.005, brown, FUR, steps=2))
        parts.append(skin.patch(c + (s * 0.138, 0, -0.072), (0, 1, 0), oval(0.042, 0.031), "#ffb5a8", fur, FUR, around=14, rings=3, curve=1.3))
        parts.append(skin.line([c + q for q in ((s * 0.066, 0, 0.066), (s * 0.084, 0, 0.076), (s * 0.106, 0, 0.066))], 0.0075, "#dcc7a4", FUR, steps=3))
        for k, (x, z, long) in enumerate(((0.200, -0.085, 0.06), (0.178, -0.125, 0.05))):
            parts.append(tuft(c + (s * x, 0.0, z), (s * 0.42, 0.25, -1), long, 0.034, "#ecdcc0"))
    parts += [tuft(c + (x, -0.055, 0.178), (dx, -0.1, 1), long, 0.022, "#f6ead2", bend=(0.018, 0, -0.006)) for x, dx, long in ((-0.030, -0.35, 0.050), (0.0, 0.1, 0.065), (0.028, 0.6, 0.045))]
    node = finish("Head", parts, neck, root)
    for s, side in ((1, "L"), (-1, "R")):
        ear_f = ball((s * 0.018, 0, 0.035), (0.070, 0.036, 0.068))
        ear = solid("e", union([ear_f, cone((-s * 0.02, 0, -0.03), (0, 0, 0.0), 0.034, 0.034)], 0.03), fur, 150, FUR, (-0.1, -0.06, -0.08), (0.1, 0.06, 0.12), 26)
        inner = Skin(ear).patch((s * 0.018, 0, 0.034), (0, 1, 0), oval(0.043, 0.042), "#b89878", "#cfb496", FUR, around=14, rings=2, lift=0.004)
        hair = [tuft((s * 0.018 - s * 0.030 + x, -0.030, 0.002), (s * 0.25, -0.1, 1), 0.034, 0.012, "#f6ead2") for x in (0.0, s * 0.018)]
        finish("Ear" + side, [ear, inner] + hair, c + (s * 0.158, 0.01, 0.125), node)
    eyes(skin, node, 0.095, c[2] - 0.010, 0.038, 0.047, "#1d120f", "#6b4a3c", deep=0.45)
    turn_round(root, joint)


def fox():
    pale, white, shade, grey = color("#dadadd"), color("#fdfcfa"), color("#bbbcc3"), color("#7c8290")

    def fur(p, n):
        return mix(pale, shade, 0.85 * smooth(0.0, 1.0, -n[:, 2]) + 0.12 * smooth(0.4, 1.0, np.abs(n[:, 0])))
    shape = union([ball((0, -0.085, 0.275), (0.108, 0.120, 0.118)), ball((0, 0.03, 0.265), (0.100, 0.180, 0.098)), ball((0, 0.135, 0.270), (0.112, 0.115, 0.108))], 0.06)
    joint = np.array((0, 0.035, 0.266))
    front, back = halves(shape, joint, 0.103)
    parts = [solid("b", front, fur, 260, FUR, (-0.15, -0.24, 0.12), (0.15, 0.18, 0.42), 34, shape)]
    bib = solid("bib", union([ball((0, -0.150, 0.300), (0.092, 0.068, 0.100)), ball((0, -0.165, 0.245), (0.060, 0.048, 0.065))], 0.03), lambda p, n: mix(white, color("#d6d7dd"), smooth(0.2, 1.0, -n[:, 2])), 190, FUR, (-0.12, -0.25, 0.15), (0.12, -0.05, 0.43), 28)
    parts.append(bib)
    for z, r, count, lean in ((0.268, 0.088, 6, 0.35), (0.232, 0.062, 5, 0.15)):  # locks of the bib, in two rows
        parts += [tuft((r * math.sin(a), -0.146 - 0.062 * math.cos(a), z - 0.012 * math.cos(a)), (lean * math.sin(a), -lean * 0.6 * math.cos(a), -1), 0.058, 0.032, "#f8f8f8", around=3)
                  for a in np.linspace(-1.35, 1.35, count)]
    root = finish("Body", parts)
    back_part = finish("Rear", [solid("r", lambda p: back(p + joint), fur, 240, FUR, (-0.15, -0.06, -0.14), (0.15, 0.24, 0.16), 30, lambda p: shape(p + joint))], joint, root)

    def sock(p, n):
        return mix(fur(p, n), grey, smooth(-0.080, -0.105, p[:, 2]))
    for s, side in ((1, "L"), (-1, "R")):
        for end, y in (("F", -0.110), ("B", 0.140)):
            top, low = 0.215, 0.050
            limbs = [chain([(0, 0, 0.0), (0, 0, -0.09), (0, 0, -(top - low))], [0.052 if end == "F" else 0.056, 0.042, 0.040], 0.02), ball((0, 0, 0.01), (0.052, 0.062 if end == "F" else 0.078, 0.066))]
            leg = solid("l", union(limbs, 0.03), sock, 90, FUR, (-0.08, -0.09, -0.26), (0.08, 0.09, 0.10), 34)
            zig = [tuft((0.039 * math.sin(a), -0.039 * math.cos(a), -0.086), (0, 0, 1), 0.026, 0.018, grey, around=3) for a in np.linspace(0, 2 * math.pi, 6)[:-1]]
            finish("Leg%s%s" % (end, side), [leg] + zig, (s * 0.062, y, top))
            paw = solid("p", union([ball((0, -0.016, -0.018), (0.047, 0.060, 0.031)), ball((0, 0, 0.004), 0.037)], 0.02), lambda p, n: mix(grey, color("#6d768a"), 0.8 * smooth(0.0, 1.0, -n[:, 2])), 100, FUR, (-0.07, -0.09, -0.06), (0.07, 0.07, 0.06), 24)
            ps = Skin(paw)
            lines = [ps.line([(x, 0, 0.0), (x * 1.1, 0, -0.014), (x * 1.1, 0, -0.030)], 0.0036, "#4c5468", FUR, steps=1) for x in (-0.015, 0.015)]
            finish("Paw%s%s" % (end, side), [paw] + lines, (s * 0.062, y, low))
    # the tail in two pieces: grey at the root, a white brush at the end
    path = np.array([(0, 0, 0), (0, 0.075, 0.000), (0, 0.140, 0.045), (0, 0.165, 0.130), (0, 0.150, 0.215), (0, 0.170, 0.285), (0, 0.205, 0.335)])
    size = [0.028, 0.055, 0.084, 0.098, 0.090, 0.056, 0.004]
    brush = curve(path, size, 0.0)
    half = path[3]
    low_tail = lambda p: np.maximum(brush(p) + 0.010 * smooth(0, 0.03, p[:, 2] - half[2]), p[:, 2] - half[2] - 0.03)  # noqa: E731
    top_tail = lambda p: np.maximum(brush(p + half) + 0.010 * smooth(0, 0.03, -p[:, 2]), -0.03 - p[:, 2])  # noqa: E731
    tail_end = finish("Tail", [solid("t", low_tail, lambda p, n: mix(pale, shade, 0.8 * smooth(0.1, 1.0, -n[:, 2])), 190, FUR, (-0.12, -0.05, -0.10), (0.12, 0.30, 0.20), 32)], np.array((0, 0.225, 0.312)) - joint, back_part)
    tip = [solid("t", top_tail, lambda p, n: mix(white, color("#dcdde2"), 0.5 * smooth(0.3, 1.0, -n[:, 2])), 230, FUR, (-0.12, -0.13, -0.08), (0.12, 0.14, 0.23), 32)]
    tip += [tuft((0.086 * math.cos(a), 0.086 * math.sin(a), -0.002), (-0.12 * math.cos(a), -0.12 * math.sin(a), -1), 0.055, 0.034, "#fbfbfb", around=3) for a in np.linspace(0, 2 * math.pi, 8)[:-1]]
    tip += [tuft((0, 0.068, 0.10), (0, 1, 0.5), 0.034, 0.022, "#ffffff"), tuft((0, -0.045, 0.145), (0, -0.7, 0.8), 0.030, 0.02, "#ffffff")]
    finish("TailTip", tip, half, tail_end)
    neck = np.array((0, -0.135, 0.345))
    c = np.array((0, -0.175, 0.440)) - neck
    cheek = [cone(c + (s * 0.100, -0.01, -0.030), c + (s * 0.200, 0.012, -0.052), 0.080, 0.012) for s in (1, -1)]
    face = union([ball(c, (0.168, 0.145, 0.145)), ball(c + (0, -0.02, -0.055), (0.150, 0.130, 0.085)), ball(c + (0, -0.125, -0.058), (0.058, 0.058, 0.040))] + cheek, 0.05)

    def mask(p, n):
        q = p - c
        edge = -0.022 + 0.30 * np.maximum(np.abs(q[:, 0]) - 0.085, 0)
        low = smooth(0.012, -0.018, q[:, 2] - edge)
        return mix(fur(p, n), mix(white, color("#d8d9de"), 0.7 * smooth(0.35, 1.0, -n[:, 2])), low * smooth(0.10, 0.02, q[:, 1]))
    head = solid("Head", face, mask, 560, FUR, (-0.25, -0.26, -0.1), (0.25, 0.13, 0.28), 46)
    skin = Skin(head)
    parts = [head, tint(blob("nose", (0.023, 0.016, 0.017), c + (0, -0.186, -0.040), SHINE, around=12, rings=7), color("#22232c"))]
    ink = "#3b3f52"
    parts.append(skin.line([c + q for q in ((0, 0, -0.050), (0, 0, -0.060), (0, 0, -0.070))], 0.0034, ink, FUR, steps=2))
    for s in (1, -1):
        parts.append(skin.line([c + q for q in ((0, 0, -0.070), (s * 0.014, 0, -0.080), (s * 0.030, 0, -0.078), (s * 0.043, 0, -0.064))], 0.0036, ink, FUR, steps=2))
        parts.append(skin.patch(c + (s * 0.105, 0, -0.056), (0, 1, 0), oval(0.032, 0.020), "#ffc2c6", mask, FUR, around=14, rings=3, curve=1.3))
        parts.append(skin.patch(c + (s * 0.060, 0, 0.062), (0, 1, 0), lambda a, s=s: (0.017 * math.cos(a), 0.0085 * math.sin(a) + 0.003 * math.cos(a) * -s), "#ffffff", "#ffffff", FUR, around=10, rings=1))
        for x, y, z, way, long in ((0.176, 0.012, -0.068, (0.85, 0.1, -0.7), 0.040), (0.150, 0.010, -0.092, (0.6, 0.1, -0.9), 0.036)):
            parts.append(tuft(c + (s * x, y, z), (s * way[0] * 0.6, way[1] + 0.2, way[2] - 0.2), long * 0.85, 0.022, "#f4f7fd"))
    parts += [tuft(c + (x, -0.045, 0.134), (dx, -0.1, 1), long, 0.017, "#e6eaf3", bend=(0.014, 0, -0.004)) for x, dx, long in ((-0.018, -0.5, 0.026), (0.002, 0.1, 0.038), (0.020, 0.7, 0.024))]
    node = finish("Head", parts, neck, root)
    for s, side in ((1, "L"), (-1, "R")):
        ear_f = union([chain([(0, 0, -0.02), (s * 0.016, 0, 0.070), (s * 0.044, 0, 0.165)], [0.078, 0.057, 0.012], 0.02, ((0, 1, 0), 0.45))], 0)

        def coat(p, n):
            return mix(mix(pale, shade, 0.3 * smooth(0, 1, n[:, 1])), grey, np.maximum(smooth(0.105, 0.150, p[:, 2]), 0.75 * smooth(0.55, 0.95, s * n[:, 0]) * smooth(0.0, 0.06, p[:, 2])))
        ear = solid("e", ear_f, coat, 140, FUR, (-0.09, -0.05, -0.05), (0.09, 0.05, 0.2), 30)

        def inside(a):
            x, y = math.cos(a), math.sin(a)
            wide = 0.047 * (1 - 0.42 * (y + 1))
            return (s * 0.006 + x * wide + s * 0.017 * (y + 1), 0.054 * y)
        inner = Skin(ear).patch((s * 0.004, 0, 0.074), (0, 1, 0), inside, "#b9b6c4", "#eef0f5", FUR, around=14, rings=2, lift=0.004)
        hair = [tuft((s * x, -0.028, z), (s * dx, -0.25, 1), long, 0.014, "#ffffff") for x, z, dx, long in ((-0.030, 0.028, 0.35, 0.050), (-0.012, 0.022, 0.25, 0.062), (0.006, 0.020, 0.05, 0.045))]
        finish("Ear" + side, [ear, inner] + hair, c + (s * 0.108, 0.012, 0.100), node)
    eyes(skin, node, 0.074, c[2] + 0.000, 0.034, 0.041, "#0f1522", "#4a7196", white=0.12, lash=True)
    enlarge(node, 1.17)
    turn_round(root, joint)


def seal_ball():
    """The ball it balances on its nose; the pivot is in the middle."""
    colors = [color(c) for c in ("#ef4550", "#ffffff", "#ffc21f", "#ffffff", "#3f8fe0", "#ffffff")]
    verts, faces, paint = [], [], []
    for k in range(6):
        first = len(verts)
        for i in range(9):
            for j in range(4):
                a, t = (k + j / 3) * math.pi / 3, math.pi * i / 8
                verts.append((0.12 * math.sin(t) * math.cos(a), 0.12 * math.sin(t) * math.sin(a), -0.12 * math.cos(t)))
                paint.append(colors[k])
        for i in range(8):
            for j in range(3):
                a = first + i * 4 + j
                faces += ([(a, a + 1, a + 5)] if i > 0 else []) + ([(a, a + 5, a + 4)] if i < 7 else [])
    o = tint(_object("Ball", verts, faces, FUR), np.array(paint))
    o.data.normals_split_custom_set_from_vertices([tuple(np.array(v) / 0.12) for v in verts])
    o.data.use_auto_smooth = True
    crumb = seed()
    crumb.data.materials[0] = SHINE
    finish("Ball", [crumb, o])


ANIMALS = {"seal_ball": seal_ball, "crab": crab, "seal": seal, "bear": bear, "fox": fox}
if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else list(ANIMALS)
    for animal in names:
        reset()
        FUR, SHINE = material("fur", "#ffffff", 0.75), material("shine", "#ffffff", 0.12)
        FUR.use_backface_culling = SHINE.use_backface_culling = True
        ANIMALS[animal]()
        export("pets/" + animal)
