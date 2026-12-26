"""Renders the app icon: Kaniek in an egg (assets/icon.png, icon_front.png, icon_back.png for Android).
Temporary, until the painted icon arrives. Usage: blender --background --python tools/blender/icon.py"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapes import OUT, _object, material, reset  # noqa: E402

ASSETS = os.path.join(OUT, "..")
reset()
bpy.ops.import_scene.gltf(filepath=os.path.join(OUT, "penguin_kaniek.glb"))
for tag, side in (("L", -1), ("R", 1)):  # wings up!
    wing = bpy.data.objects["Wing" + tag]
    wing.rotation_mode = "XYZ"
    wing.rotation_euler = (0, -2.35 * side, 0)
    wing.location = (0.43 * side, -0.05, 0.72)
bpy.data.objects["Jaw"].rotation_mode = "XYZ"
bpy.data.objects["Jaw"].rotation_euler = (0.6, 0, 0)

shell = material("shell", "#fff3d6", 0.35)


def shell_part(name, low, high, zig, size=(0.66, 0.66, 0.72)):
    """A band of an egg between two heights (-1..1); the edge given by zig is broken."""
    around, rings = 72, 16
    verts, faces = [], []
    for i in range(rings + 1):
        for j in range(around):
            a = 2 * math.pi * j / around
            tooth = 0.10 * (abs((j * 12 / around) % 1 - 0.5) * 4 - 1) + 0.03 * math.sin(j * 1.7)
            lo, hi = low + (tooth if zig == "low" else 0), high + (tooth if zig == "high" else 0)
            t = max(-1.0, min(1.0, lo + (hi - lo) * i / rings))
            r = math.sqrt(1 - t * t)
            verts.append((size[0] * r * math.cos(a), size[1] * r * math.sin(a), size[2] * t))
    for i in range(rings):
        for j in range(around):
            k = (j + 1) % around
            faces.append((i * around + j, i * around + k, (i + 1) * around + k, (i + 1) * around + j))
    obj = _object(name, verts, faces, shell)
    mod = obj.modifiers.new("thick", "SOLIDIFY")
    mod.thickness = 0.035
    return obj


cup = shell_part("cup", -1.0, 0.05, "high")
cup.location = (0, 0, 0.42)
hat = shell_part("hat", 0.45, 1.0, "low", (0.40, 0.40, 0.42))
hat.location = (0.05, 0.0, 1.20)
hat.rotation_euler = (0.1, 0.22, 0)

scene = bpy.context.scene
world = bpy.data.worlds.new("w")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.75, 0.88, 1.0, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.75
for kind, at, power, color in (("AREA", (2.5, -3.5, 3.5), 170, (1, 0.94, 0.85)), ("AREA", (-3, -2, 1.5), 70, (0.7, 0.85, 1)),
                               ("AREA", (0, 3, 3), 140, (1, 1, 1))):
    light = bpy.data.lights.new("l", kind)
    light.energy, light.color, light.size = power, color, 2.0
    obj = bpy.data.objects.new("l", light)
    obj.location = at
    bpy.context.collection.objects.link(obj)
    aim = obj.constraints.new("TRACK_TO")
    aim.target = bpy.data.objects["Head"]
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.location = (0, -6, 0.98)
cam.rotation_euler = (math.radians(87.0), 0, 0)
cam.data.type = "ORTHO"
cam.data.ortho_scale = 2.4
bpy.context.collection.objects.link(cam)
scene.camera = cam
scene.render.engine = "CYCLES"
scene.cycles.samples = 48
scene.cycles.use_denoising = False
scene.render.film_transparent = True
scene.render.resolution_x = scene.render.resolution_y = 1024
scene.view_settings.view_transform = "Standard"
scene.render.filepath = os.path.join(ASSETS, "icon_front.png")
bpy.ops.render.render(write_still=True)
