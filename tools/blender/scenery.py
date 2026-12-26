"""Builds the snowy bay behind the menu (assets/models/menu_bay.glb). Run through tools/blender/build.sh.
Blender axes: Z up, the camera looks from -Y."""
import math
import os
import random
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapes import _object, blob, export, material, reset  # noqa: E402

reset()
random.seed(7)
SNOW = material("snow", "#f4f9ff", 0.85)
ICE = material("ice", "#62cdee", 0.12)
RIM = material("rim", "#c9ecfa", 0.4)
PINE = material("pine", "#2f8f80", 0.9)
TRUNK = material("trunk", "#8a5a3c", 0.9)
BLOCK = material("block", "#dff0fb", 0.6)
DARK = material("dark", "#27466e", 0.9)
POND = (-2.6, 3.0, 2.3, 1.25)  # x, y, half width, half depth


def height(x, y):
    far = max(0.0, y - 4.5)
    hills = far * 0.30 + min(far, 5.0) * 0.28 * (math.sin(x * 0.33 + 1.0) + 0.6 * math.sin(x * 0.71 + y * 0.2))
    side = max(0.0, abs(x) - 5.5) * 0.16
    bumps = 0.05 * math.sin(x * 1.3 + y) * math.sin(y * 1.1)
    d = math.hypot((x - POND[0]) / POND[2], (y - POND[1]) / POND[3])
    dip = -0.35 * max(0.0, min(1.0, (1.12 - d) / 0.25))
    return min(hills, 5.0) + side + bumps * min(1.0, max(0.0, d - 1.0) * 3) + dip


nx, ny = 90, 64
verts, faces = [], []
for j in range(ny + 1):
    for i in range(nx + 1):
        x, y = -18 + 36 * i / nx, -6 + 28 * j / ny
        verts.append((x, y, height(x, y)))
for j in range(ny):
    for i in range(nx):
        a = j * (nx + 1) + i
        faces.append((a, a + 1, a + nx + 2, a + nx + 1))
_object("Ground", verts, faces, SNOW)
blob("Ice", (POND[2] * 1.05, POND[3] * 1.05, 0.04), (POND[0], POND[1], -0.12), ICE, around=40)
for i in range(26):  # a snowy bank around the ice
    a = 2 * math.pi * i / 26
    s = random.uniform(0.20, 0.34)
    blob("bank", (s * 1.5, s, s * 0.5), (POND[0] + math.cos(a) * POND[2] * 1.05, POND[1] + math.sin(a) * POND[3] * 1.08, -0.02),
         SNOW if i % 5 else RIM)

# igloo of snow blocks
gx, gy, R = 3.9, 4.4, 1.35
z0 = height(gx, gy) - 0.05
blob("igloo", (R * 0.96, R * 0.96, R * 0.96), (gx, gy, z0), DARK, around=24, rings=14)
for ring in range(6):
    lat = math.radians(7 + ring * 14.5)
    count = max(1, round(16 * math.cos(lat)))
    for k in range(count):
        a = 2 * math.pi * (k + 0.5 * (ring % 2)) / count
        w = math.pi * R * math.cos(lat) / count
        blob("block", (w * 1.0, 0.15, 0.185), (gx + R * math.cos(lat) * math.sin(a), gy - R * math.cos(lat) * math.cos(a), z0 + R * math.sin(lat)),
             BLOCK, rot=(-lat, 0, a), around=10, rings=6)
blob("top", (0.4, 0.4, 0.12), (gx, gy, z0 + R * 1.0), SNOW)
for i in range(9):  # the entrance
    a = math.pi * i / 8
    blob("arch", (0.17, 0.42, 0.17), (gx - 0.25 + 0.55 * math.cos(a), gy - R - 0.12, z0 + 0.12 + 0.62 * math.sin(a)), BLOCK, around=10, rings=6)
blob("door", (0.52, 0.1, 0.62), (gx - 0.25, gy - R - 0.25, z0 + 0.10), DARK)


def pine(x, y, s):
    z = height(x, y)
    blob("trunk", (0.10 * s, 0.10 * s, 0.4 * s), (x, y, z + 0.2 * s), TRUNK, around=8, rings=6)
    for k, (r, up) in enumerate(((0.72, 0.62), (0.56, 1.10), (0.38, 1.55))):
        blob("green", (r * s, r * s, 0.50 * s), (x, y, z + up * s), PINE, taper=0.75, axis=2, around=12)
        blob("cap", (r * 0.74 * s, r * 0.74 * s, 0.34 * s), (x, y, z + (up + 0.22) * s), SNOW, taper=0.7, axis=2, around=12)


for x, y, s in ((-7.0, 6.5, 1.3), (-5.6, 8.0, 1.1), (-8.6, 8.4, 1.6), (6.6, 6.6, 1.35), (7.9, 8.2, 1.6), (1.2, 9.0, 1.1), (2.3, 9.8, 1.4),
                (-1.6, 10.5, 1.2), (9.8, 6.4, 1.2), (-10.4, 6.6, 1.2), (5.4, 10.0, 1.3), (-3.6, 11.0, 1.5)):
    pine(x, y, s)

bpy.ops.object.select_all(action="SELECT")
bpy.context.view_layer.objects.active = bpy.data.objects["Ground"]
bpy.ops.object.join()
bpy.context.object.name = "Bay"
export("menu_bay")
