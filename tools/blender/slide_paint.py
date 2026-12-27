"""What the painted climates of the belly slide share (slide_pirate.py, slide_candy.py): the ramp and the boost in another skin, signs with a fish,
snow and helpers. Everything here has painted points (furniture_kit.py), so a model needs only one to three materials.
Blender axes: Z up, the penguin slides towards +Y and sees the front (-Y) of everything."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
from arena import SHADE, SNOW, TAU, smooth, snow_shade  # noqa: E402
from furniture_kit import ball, blob, box, dye, look, made, mesh_of, mix, place, ring, rope, sheet, slab, soft, stick, turned  # noqa: E402,F401


def facing(o, way):
    """An open surface looks this way (a vector)."""
    if sum(np.dot(p.normal, way) * p.area for p in o.data.polygons) < 0:
        o.data.flip_normals()
    return o


def snow(size, at, around=10, rings=5, rot=(0, 0, 0), color=SNOW):
    """A soft heap; only its upper half costs anything."""
    o = blob("snow", size, at, look(color), rot=rot, around=around, rings=rings)
    return dye(o, snow_shade(at[2] - size[2] * 0.4, at[2] + size[2] * 0.7))


def ramp(top, stripe, side, side_dark, planks=9, bump=None):
    """The ramp of slide.py, point by point the same shape, with planks or icing on it. top, stripe: colours of the boards in turn."""
    def point(u, v):
        x = (u - 0.5) * 2
        edge = max(0.0, abs(x) - 0.86) / 0.14
        z = 1.1 * v ** 1.5
        return (x * (1.30 + 0.14 * edge + 0.06 * math.sin(v * 9 + x * 3) * edge), v * 4.5, z * (1 - edge * edge) - 0.03 + 0.05 * (1 - edge) * min(1, v * 8))
    parts = []
    for k in range(planks):  # each board has points of its own: sharp borders
        a, b = k / planks, (k + 1) / planks
        parts.append(dye(facing(sheet("board", lambda u, v: point(u, a + (b - a) * v), 16, 2, look((top, stripe)[k % 2])), (0, 0, 1)),
                         bump or (lambda p, n, c: mix(c, SNOW, 0.85 * smooth(1.02, 1.28, abs(p.x))))))

    def back(u, v):
        x = (u - 0.5) * 2
        return (x * 1.40, 4.5 - 0.10 * math.sin(math.pi * v), 1.12 * v * max(0.0, 1 - max(0.0, abs(x) - 0.86) / 0.14) ** 0.5)
    parts.append(dye(facing(sheet("back", back, 16, 4, look(side)), (0, 1, 0)), lambda p, n, c: mix(side_dark, c, p.z / 1.0)))
    for s in (-1, 1):
        for i in range(3):
            o = blob("side", (0.13, 0.75, 0.20 + 0.18 * i), (1.33 * s, 2.2 + i, 0.05 + 0.10 * i), look(side_dark if i % 2 else side), around=8, rings=6)
            parts.append(dye(o))
    return made("Ramp", parts)


def boost(frame, plate, arrow="#5ff4ff", knobs=None):
    """The glowing strip of slide.py, 2.4 x 1.8 m; the arrows glow (paint_glow)."""
    parts = [box((0, 0, 0.03), (2.36, 1.84, 0.06), frame, bevel=0.02, segments=1)]
    parts.append(dye(mesh_of("plate", [(-1.06, -0.8, 0.064), (1.06, -0.8, 0.064), (1.06, 0.8, 0.064), (-1.06, 0.8, 0.064)], [(0, 1, 2, 3)], look(plate, "glow"))))
    for x in (-0.62, 0.0, 0.62):
        for y in (-0.45, 0.20):
            w, d, t = 0.27, 0.27, 0.23
            o = mesh_of("arrow", [(x - w, y - d / 2, 0.075), (x, y + d / 2, 0.075), (x + w, y - d / 2, 0.075), (x + w, y - d / 2 + t, 0.075), (x, y + d / 2 + t, 0.075), (x - w, y - d / 2 + t, 0.075)],
                        [(0, 1, 4, 5), (1, 2, 3, 4)], look(arrow, "glow"))
            parts.append(dye(facing(o, (0, 0, 1))))
    for x in (-1.12, 1.12):
        for y in (-0.86, 0.86):
            parts.append(ball((x, y, 0.06), (0.09, 0.09, 0.05), knobs or frame, "shine", 8, 4))
    return made("Boost", parts)


BONES = [[(-0.50, 0.0), (-0.40, -0.13), (-0.22, -0.17), (-0.15, 0.0), (-0.22, 0.17), (-0.40, 0.13)],
         [(-0.17, -0.022), (0.10, -0.022), (0.10, 0.022), (-0.17, 0.022)], [(0.10, -0.022), (0.37, -0.022), (0.37, 0.022), (0.10, 0.022)],
         [(-0.06, -0.16), (-0.01, -0.17), (0.02, 0.0), (-0.03, 0.0)], [(-0.03, 0.0), (0.02, 0.0), (-0.01, 0.17), (-0.06, 0.16)],
         [(0.08, -0.13), (0.13, -0.14), (0.16, 0.0), (0.11, 0.0)], [(0.11, 0.0), (0.16, 0.0), (0.13, 0.14), (0.08, 0.13)],
         [(0.21, -0.09), (0.25, -0.10), (0.28, 0.0), (0.24, 0.0)], [(0.24, 0.0), (0.28, 0.0), (0.25, 0.10), (0.21, 0.09)],
         [(0.33, 0.0), (0.50, -0.16), (0.45, 0.0)], [(0.33, 0.0), (0.45, 0.0), (0.50, 0.16)]]
EYE = [(-0.38 + 0.045 * math.cos(a), 0.05 + 0.045 * math.sin(a)) for a in np.arange(6) * TAU / 6]


def bones(on, color, ground, way, kind="soft"):
    """The sign of our pirates, a fish bone: on(x, z, lift) -> a point of the cloth, x and z from -0.5 to 0.5; way = where it looks."""
    parts = []
    for shape, c, lift in [(q, color, 1) for q in BONES] + [(EYE, ground, 2)]:
        parts.append(dye(facing(mesh_of("bone", [on(x, z, lift) for x, z in shape], [tuple(range(len(shape)))], look(c, kind)), way)))
    return parts


def lighter(module):
    """The shapes a module of the battle uses, with fewer points: its things stand further away here."""
    module.blob = lambda *a, **k: blob(*a, **{**k, "around": min(k.get("around", 12), 7), "rings": 4})
    module.ball = lambda at, size, color, kind="soft", around=12, rings=8: ball(at, size, color, kind, min(around, 7), 4)
    module.rope = lambda points, radius, color, kind="soft", around=8, steps=3, closed=False, wide=1.0, up=(0, 0, 1): rope(points, radius, color, kind, min(around, 4), 1, closed, wide, up)
    module.ring = lambda middle, radius, thick, color, kind="soft", count=20, around=8, flat="z": ring(middle, radius, thick, color, kind, 8, 3, flat)
    module.sheet = lambda name, point, across, along, mat, **k: sheet(name, point, min(across, 9), min(along, 4), mat, **k)


def merged(names, keep=()):
    """These models get only one material (and those of keep): every material costs a draw call for each piece of the way."""
    for name in names:
        me = bpy.data.objects[name].data
        old = [m.name for m in me.materials]
        new = ["paint"] + [k for k in keep if k in old]
        slots = [new.index(old[p.material_index]) if old[p.material_index] in new else 0 for p in me.polygons]
        me.materials.clear()
        for k in new:
            me.materials.append(bpy.data.materials[k])
        me.polygons.foreach_set("material_index", slots)


def count():
    for o in bpy.data.objects:
        if o.type == "MESH":
            print("model   %s: %d, %d materials" % (o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), len(o.data.materials)))
