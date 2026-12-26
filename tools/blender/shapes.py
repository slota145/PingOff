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


def painted(name, paint, size=512):
    """A material with a texture for lathe(): paint(a, v) gets the angle from the front and the height 0..1."""
    u, v = np.meshgrid((np.arange(size) + 0.5) / size, (np.arange(size) + 0.5) / size)
    pixels = np.ones((size, size, 4), dtype=np.float32)
    pixels[..., :3] = paint((u - 0.5) * 2 * math.pi, v)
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


def lathe(name, radius, half_height, pear, mat, depth=1.0, around=40, rings=22):
    """An egg turned around Z; pear > 0 makes the bottom wider. The seam of the texture is at the back."""
    verts, uvs, faces = [], [], []
    for i in range(rings + 1):
        t = math.pi * i / rings
        rad = radius * math.sin(t) * (1.0 + pear * math.cos(t))
        for j in range(around + 1):
            a = (j / around - 0.5) * 2 * math.pi
            verts.append((rad * math.sin(a), -rad * depth * math.cos(a), -half_height * math.cos(t)))
            uvs.append((j / around, i / rings))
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
    # the texture seam doubles a column of points: give it the smooth normals of an egg
    normals = []
    for i in range(rings + 1):
        t = math.pi * i / rings
        dr = radius * (math.cos(t) * (1 + pear * math.cos(t)) - pear * math.sin(t) ** 2)
        dz = half_height * math.sin(t)
        for j in range(n):
            a = (j / around - 0.5) * 2 * math.pi
            v = np.array((math.sin(a) * dz, -math.cos(a) * dz / depth, -dr))
            normals.append(tuple(v / max(np.linalg.norm(v), 1e-9)) if 0 < i < rings else (0, 0, -1 if i == 0 else 1))
    obj.data.use_auto_smooth = True
    obj.data.normals_split_custom_set_from_vertices(normals)
    return obj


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
