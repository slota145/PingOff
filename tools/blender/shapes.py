"""Shared helpers of the Blender model scripts: smooth toy-like shapes, painted textures, glTF export."""
import math
import os

import bpy
import numpy as np

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../assets/models"))


def rgb(code):
    """"#rrggbb" as sRGB values 0..1."""
    return tuple(int(code[i:i + 2], 16) / 255.0 for i in (1, 3, 5))


def linear(code):
    """"#rrggbb" as linear values; a colour that is already linear stays."""
    if not isinstance(code, str):
        return code
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb(code))


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def material(name, color, rough=0.7):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        node = mat.node_tree.nodes["Principled BSDF"]
        node.inputs["Base Color"].default_value = (*linear(color), 1.0)
        node.inputs["Roughness"].default_value = rough
    return mat


def painted(name, paint, size=512, shape=None):
    """A material with a texture for lathe(): paint(a, v) gets the angle from the front and the height 0..1.
    With shape = (radius, half_height, pear, full, depth) it also gets the points of the surface: paint(a, v, p)."""
    u, v = np.meshgrid((np.arange(size) + 0.5) / size, (np.arange(size) + 0.5) / size)
    pixels = np.ones((size, size, 4), dtype=np.float32)
    a = (u - 0.5) * 2 * math.pi
    pixels[..., :3] = paint(a, v, egg_point(a, v, *shape)) if shape else paint(a, v)
    image = bpy.data.images.new(name, size, size)
    image.pixels.foreach_set(pixels.ravel())
    image.pack()
    mat = material(name, "#ffffff")
    node = mat.node_tree.nodes.new("ShaderNodeTexImage")
    node.image = image
    mat.node_tree.links.new(node.outputs["Color"], mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    return mat


def _object(name, verts, faces, mat, uvs=None):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    layer = mesh.uv_layers.new(name="UVMap")
    if uvs is not None:
        for loop in mesh.loops:
            layer.data[loop.index].uv = uvs[loop.vertex_index]
    for p in mesh.polygons:
        p.use_smooth = True
    mesh.materials.append(mat)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def egg_radius(t, radius, pear, full):
    """Radius of the egg shape at t = 0 (bottom) .. pi (top). full < 1 makes it fuller, more like a barrel."""
    return radius * np.sin(t) ** full * (1.0 + pear * np.cos(t))


def egg_point(a, v, radius, half_height, pear=0.0, full=1.0, depth=1.0):
    """The point of the egg shape at the angle a from the front (towards +X) and the height v = 0..1."""
    t = np.pi * np.clip(np.asarray(v, float), 0.0, 1.0)
    rad = egg_radius(t, radius, pear, full)
    return np.stack(np.broadcast_arrays(rad * np.sin(a), -rad * depth * np.cos(a), -half_height * np.cos(t)), axis=-1)


def egg_normal(a, v, radius, half_height, pear=0.0, full=1.0, depth=1.0):
    e = 1e-4
    v = np.clip(np.asarray(v, float), 0.002, 0.998)
    shape = (radius, half_height, pear, full, depth)
    n = np.cross(egg_point(a + e, v, *shape) - egg_point(a - e, v, *shape), egg_point(a, v + e, *shape) - egg_point(a, v - e, *shape))
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


def lathe(name, radius, half_height, pear, mat, depth=1.0, around=40, rings=22, full=1.0):
    """An egg turned around Z; pear > 0 makes the bottom wider. The seam of the texture is at the back."""
    shape = (radius, half_height, pear, full, depth)
    verts, uvs, faces, normals = [], [], [], []
    for i in range(rings + 1):
        for j in range(around + 1):
            a = (j / around - 0.5) * 2 * math.pi
            verts.append(tuple(egg_point(a, i / rings, *shape)))
            uvs.append((j / around, i / rings))
            # the texture seam doubles a column of points: give it the smooth normals of an egg
            normals.append(tuple(egg_normal(a, i / rings, *shape)) if 0 < i < rings else (0, 0, -1 if i == 0 else 1))
    n = around + 1
    for i in range(rings):
        for j in range(around):
            quad = [i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j]
            if i == 0:
                quad.pop(1)
            elif i == rings - 1:
                quad.pop(2)
            faces.append(quad)
    obj = _object(name, verts, faces, mat, uvs)
    obj.data.use_auto_smooth = True
    obj.data.normals_split_custom_set_from_vertices(normals)
    return obj


def _outwards(verts, faces):
    """Turns all faces of a closed shape so that they look outside."""
    volume = 0.0
    for f in faces:
        a = np.array(verts[f[0]])
        for i in range(1, len(f) - 1):
            volume += np.dot(a, np.cross(verts[f[i]], verts[f[i + 1]]))
    return faces if volume >= 0 else [f[::-1] for f in faces]


def sheet(name, point, across, along, mat, closed=False, caps=False, both=False, flat=False, uvs=None):
    """A surface from point(u, v) -> (x, y, z), u and v = 0..1. closed joins u=1 with u=0 (tubes, hats, hoops);
    caps closes both ends; both adds the back side (capes, hat brims); flat gives hard edges (crystals)."""
    n = across if closed else across + 1
    verts = [tuple(point(i / across, j / along)) for j in range(along + 1) for i in range(n)]
    faces = []
    for j in range(along):
        for i in range(across):
            k = (i + 1) % n
            faces.append([j * n + i, j * n + k, (j + 1) * n + k, (j + 1) * n + i])
    if caps:
        faces.append(list(range(n))[::-1])
        faces.append([along * n + i for i in range(n)])
    if closed:
        faces = _outwards(verts, faces)
    if both:
        count = len(verts)
        verts += verts
        faces += [[count + i for i in reversed(f)] for f in faces]
    obj = _object(name, verts, faces, mat)
    if flat:
        for p in obj.data.polygons:
            p.use_smooth = False
    return obj


def tube(name, points, radius, mat, around=10, steps=0, wide=1.0, closed=False, up=(0, 0, 1)):
    """A smooth rope through the points. radius: a number or one per point; wide stretches it sideways (a ribbon, a belt),
    where "sideways" is across both the rope and up. closed makes a ring."""
    pts = [np.array(p, float) for p in points]
    rad = [radius] * len(pts) if isinstance(radius, (int, float)) else list(radius)
    n = len(pts)
    spans = n if closed else n - 1
    steps = steps or max(2, 24 // spans)
    path, sizes = [], []
    for i in range(spans):
        q = [pts[(i + k) % n] if closed else pts[min(max(i + k, 0), n - 1)] for k in (-1, 0, 1, 2)]
        for k in range(steps):
            t = k / steps
            path.append(0.5 * (2 * q[1] + (q[2] - q[0]) * t + (2 * q[0] - 5 * q[1] + 4 * q[2] - q[3]) * t * t
                               + (3 * q[1] - q[0] - 3 * q[2] + q[3]) * t ** 3))
            sizes.append(rad[i] * (1 - t) + rad[(i + 1) % n] * t)
    if not closed:
        path.append(pts[-1])
        sizes.append(rad[-1])
    m = len(path)
    verts, faces = [], []
    for i in range(m):
        d = path[(i + 1) % m] - path[i - 1] if closed else path[min(i + 1, m - 1)] - path[max(i - 1, 0)]
        side = np.cross(d, up)
        side /= max(np.linalg.norm(side), 1e-9)
        top = np.cross(side, d)
        top /= max(np.linalg.norm(top), 1e-9)
        for j in range(around):
            a = 2 * math.pi * j / around
            verts.append(tuple(path[i] + (side * math.cos(a) * wide + top * math.sin(a)) * sizes[i]))
    for i in range(m if closed else m - 1):
        for j in range(around):
            k, i2 = (j + 1) % around, (i + 1) % m
            faces.append([i * around + j, i2 * around + j, i2 * around + k, i * around + k])
    if not closed:
        faces.append(list(range(around)))
        faces.append([(m - 1) * around + j for j in reversed(range(around))])
    return _object(name, verts, _outwards(verts, faces), mat)


def crystal(name, at, toward, length, width, mat, sides=6):
    """A gem with hard edges standing at a point: a prism with a pointed top."""
    d = np.array(toward, float) / np.linalg.norm(toward)
    x = np.cross(d, (0.3, 1.0, 0.2))
    x /= np.linalg.norm(x)
    y = np.cross(d, x)
    profile = ((0.0, 0.75), (0.62, 1.0), (1.0, 0.02))

    def point(u, v):
        k = v * 2
        i = min(int(k), 1)
        z = profile[i][0] + (profile[i + 1][0] - profile[i][0]) * (k - i)
        w = profile[i][1] + (profile[i + 1][1] - profile[i][1]) * (k - i)
        a = 2 * math.pi * u
        return np.array(at) + d * z * length + (x * math.cos(a) + y * math.sin(a)) * w * width
    return sheet(name, point, sides, 2, mat, closed=True, flat=True)


def blob(name, size, at, mat, rot=(0, 0, 0), taper=0.0, axis=1, around=12, rings=8):
    """An ellipsoid; taper narrows it towards -Y (axis=1, a beak) or +Z (axis=2, a feather)."""
    verts, faces = [], []
    ca = [(math.cos(r), math.sin(r)) for r in rot]
    for i in range(rings + 1):
        t = math.pi * i / rings
        for j in range(around):
            a = 2 * math.pi * j / around
            p = [math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), -math.cos(t)]
            if taper:
                k = 1.0 - taper * (1 - p[1] if axis == 1 else 1 + p[2]) / 2
                p = [p[0] * k, p[1], p[2] * k] if axis == 1 else [p[0] * k, p[1] * k, p[2]]
            x, y, z = (p[k] * size[k] for k in range(3))
            y, z = y * ca[0][0] - z * ca[0][1], y * ca[0][1] + z * ca[0][0]
            x, z = x * ca[1][0] + z * ca[1][1], -x * ca[1][1] + z * ca[1][0]
            x, y = x * ca[2][0] - y * ca[2][1], x * ca[2][1] + y * ca[2][0]
            verts.append((x + at[0], y + at[1], z + at[2]))
    for i in range(rings):
        for j in range(around):
            k = (j + 1) % around
            quad = [i * around + j, i * around + k, (i + 1) * around + k, (i + 1) * around + j]
            if i == 0:
                quad = [j, around + k, around + j]
            elif i == rings - 1:
                quad = [i * around + j, i * around + k, (i + 1) * around]
            faces.append(quad)
    return _object(name, verts, faces, mat)


def join(target, others):
    """Adds parts modelled around the target's own origin to the target."""
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT")
    for o in others:
        o.matrix_world = target.matrix_world
        o.select_set(True)
    target.select_set(True)
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.join()


def parent(child, to):
    child.parent = to


def export(name):
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + ".glb"), export_format="GLB", export_yup=True,
                              export_apply=True, export_animations=False, export_image_format="AUTO")
    triangles = sum(len(p.vertices) - 2 for o in bpy.data.objects if o.type == "MESH" for p in o.data.polygons)
    print("model %s: %d triangles" % (name, triangles))
