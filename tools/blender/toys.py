"""Builds the toys of the shop (assets/models/toys.glb): Trampoline, Radio, Bubbles, Carousel, Cannon, and Stall (only for the
picture on the shop button). Each stands on the ground at its own origin, its front looks to -Y; moving parts are children:
TrampolineMat, CarouselTop, CannonBarrel. Run through tools/blender/build.sh."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapes import _object, blob, export, join, material, reset, sheet, tube  # noqa: E402

reset()
WOOD = material("wood", "#9a6038", 0.85)
SNOW = material("snow", "#f6faff", 0.85)
RED = material("red", "#f2503f", 0.4)
YELLOW = material("yellow", "#ffd23c", 0.4)
BLUE = material("blue", "#3f8fe0", 0.4)
NAVY = material("navy", "#2b4270", 0.5)
WHITE = material("white", "#ffffff", 0.5)
ORANGE = material("orange", "#ff9a2e", 0.4)
STEEL = material("steel", "#a9b7c8", 0.35)
TEAL = material("teal", "#49c9c0", 0.4)
PINK = material("pink", "#ff8fb8", 0.4)


def turned(name, profile, mat, around=28, colours=None):
    """A shape turned around Z from (radius, height) points; colours paints it in stripes like a tent."""
    p = np.array(profile, float)

    def point(u, v):
        k = v * (len(p) - 1)
        i = min(int(k), len(p) - 2)
        r, z = p[i] + (p[i + 1] - p[i]) * (k - i)
        a = 2 * math.pi * u
        return r * math.cos(a), r * math.sin(a), z
    o = sheet(name, point, around, len(p) - 1, mat, closed=True, caps=True)
    if colours:
        for c in colours:
            o.data.materials.append(c)
        for poly in o.data.polygons:
            c = poly.center
            poly.material_index = 1 + int((math.atan2(c.y, c.x) + math.pi) / (2 * math.pi) * around / 2 + 1e-4) % len(colours)
    return o


def box(size, at, mat, turn=0.0):
    c, s = math.cos(turn), math.sin(turn)
    v = [(at[0] + c * a * size[0] - s * b * size[1], at[1] + s * a * size[0] + c * b * size[1], at[2] + h * size[2])
         for h in (-1, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    o = _object("box", v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat)
    for p in o.data.polygons:
        p.use_smooth = False
    return o


def rounded(size, at, mat, soft=0.12):
    """A box with round edges."""
    o = box(size, at, mat)
    m = o.modifiers.new("soft", "BEVEL")
    m.width = soft
    m.segments = 4
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier="soft")
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.use_auto_smooth = True
    return o


def ring(radius, z, thick, mat, count=24):
    return tube("ring", [(radius * math.cos(2 * math.pi * k / count), radius * math.sin(2 * math.pi * k / count), z) for k in range(count)],
                thick, mat, around=8, steps=1, closed=True)


def made(name, parts, to=None, at=(0, 0, 0)):
    join(parts[0], parts[1:])
    parts[0].name = name
    parts[0].location = at
    if to:
        parts[0].parent = to
    return parts[0]


# --- trampoline: 0.8 m across the mat, 0.42 m high ---
legs = []
for k in range(6):
    a = 2 * math.pi * (k + 0.5) / 6
    legs.append(tube("leg", [(0.80 * math.cos(a), 0.80 * math.sin(a), 0.38), (0.86 * math.cos(a), 0.86 * math.sin(a), 0.0)], 0.05, STEEL, 8, 2))
pad = ring(0.82, 0.42, 0.115, RED)
for c in (YELLOW, BLUE):
    pad.data.materials.append(c)
for p in pad.data.polygons:
    p.material_index = int((math.atan2(p.center.y, p.center.x) + math.pi) / (2 * math.pi) * 12 + 1e-4) % 3
trampoline = made("Trampoline", [pad] + legs)
mat = turned("mat", [(0.0, 0.0), (0.76, 0.0), (0.76, 0.03), (0.0, 0.03)], NAVY)
star = _object("star", [(0, 0, 0.034)] + [((0.34 if k % 2 == 0 else 0.15) * math.sin(math.pi * k / 5), -(0.34 if k % 2 == 0 else 0.15) * math.cos(math.pi * k / 5), 0.034)
                                         for k in range(10)], [(0, k + 1, (k + 1) % 10 + 1) for k in range(10)], YELLOW)
made("TrampolineMat", [mat, star], trampoline, (0, 0, 0.40))

# --- radio: a big party box with two speakers ---
parts = [rounded((0.62, 0.24, 0.36), (0, 0, 0.44), RED, 0.13), rounded((0.66, 0.30, 0.05), (0, 0, 0.06), SNOW, 0.04)]
for x in (-0.34, 0.34):
    for w, y, m in ((0.225, -0.225, WHITE), (0.185, -0.245, NAVY), (0.085, -0.265, YELLOW)):
        parts.append(blob("speaker", (w, 0.045, w), (x, y, 0.42), m, around=20, rings=10))
parts.append(rounded((0.13, 0.03, 0.085), (0, -0.235, 0.62), TEAL, 0.025))
for x, m in ((-0.09, YELLOW), (0.0, WHITE), (0.09, BLUE)):
    parts.append(blob("knob", (0.035, 0.035, 0.035), (x, -0.25, 0.44), m, around=10, rings=6))
parts.append(tube("handle", [(-0.42, 0, 0.78), (-0.36, 0, 0.98), (0, 0, 1.02), (0.36, 0, 0.98), (0.42, 0, 0.78)], 0.045, WHITE, 8))
parts.append(tube("aerial", [(0.48, 0.08, 0.78), (0.74, 0.08, 1.42)], 0.016, STEEL, 6, 2))
parts.append(blob("tip", (0.045,) * 3, (0.74, 0.08, 1.42), YELLOW, around=10, rings=6))
made("Radio", parts)

# --- bubble machine: a jolly octopus-coloured pot with a big ring ---
parts = [turned("pot", [(0.30, 0.0), (0.40, 0.06), (0.44, 0.26), (0.36, 0.46), (0.26, 0.52)], TEAL),
         ring(0.27, 0.53, 0.05, WHITE), blob("soap", (0.25, 0.25, 0.05), (0, 0, 0.53), material("soap", "#d9f6ff", 0.1), around=20)]
for x in (-0.14, 0.14):
    parts.append(blob("eye", (0.085, 0.05, 0.10), (x, -0.385, 0.32), WHITE, around=14, rings=8))
    parts.append(blob("pupil", (0.045, 0.03, 0.055), (x, -0.43, 0.32), NAVY, around=12, rings=8))
parts.append(tube("smile", [(-0.10, -0.445, 0.20), (0, -0.462, 0.155), (0.10, -0.445, 0.20)], 0.018, NAVY, 6))
for x, m in ((-0.16, PINK), (0.18, YELLOW)):
    top = 0.98 if x < 0 else 0.86
    parts.append(tube("stick", [(x, 0.04, 0.48), (x * 1.25, 0.04, top - 0.14)], 0.028, m, 8, 2, up=(0, 1, 0)))
    parts.append(tube("loop", [(x * 1.25 + 0.15 * math.cos(2 * math.pi * k / 14), 0.04, top + 0.15 * math.sin(2 * math.pi * k / 14)) for k in range(14)],
                      0.028, m, 8, 1, closed=True, up=(0, 1, 0)))
made("Bubbles", parts)

# --- carousel: four seats (ice floes) 1.18 m from the middle, floor 0.30 m high ---
parts = [turned("base", [(1.72, 0.0), (1.72, 0.14), (1.60, 0.18), (0.0, 0.18)], BLUE, 36), ring(1.70, 0.13, 0.07, YELLOW, 36)]
carousel = made("Carousel", parts)
parts = [turned("floor", [(1.52, 0.0), (1.58, 0.05), (1.52, 0.10), (0.0, 0.10)], WHITE, 32),
         turned("pole", [(0.22, 0.08), (0.17, 0.30), (0.15, 2.0), (0.22, 2.36)], YELLOW, 20),
         turned("roof", [(1.66, 2.14), (1.72, 2.20), (1.10, 2.62), (0.45, 3.02), (0.05, 3.24)], RED, 24, (RED, WHITE)),
         blob("knob", (0.15,) * 3, (0, 0, 3.32), YELLOW, around=16, rings=10)]
for k in range(12):
    a = 2 * math.pi * (k + 0.5) / 12
    parts.append(blob("fringe", (0.20, 0.20, 0.16), (1.58 * math.cos(a), 1.58 * math.sin(a), 2.12), (YELLOW, BLUE)[k % 2], around=12, rings=8))
for k in range(4):
    a = 2 * math.pi * k / 4
    x, y = 1.12 * math.cos(a), 1.12 * math.sin(a)
    parts.append(blob("seat", (0.44, 0.44, 0.12), (x, y, 0.17), (PINK, TEAL, ORANGE, BLUE)[k], around=20, rings=8))
    b = a + math.pi / 4
    parts.append(tube("bar", [(1.36 * math.cos(b), 1.36 * math.sin(b), 0.08), (1.36 * math.cos(b), 1.36 * math.sin(b), 2.2)], 0.045, (RED, WHITE)[k % 2], 8, 2, up=(1, 0, 0)))
made("CarouselTop", parts, carousel, (0, 0, 0.19))

# --- cannon: the barrel points up when not turned; the pivot is 0.62 m high ---
parts = [rounded((0.36, 0.62, 0.10), (0, 0.05, 0.30), WOOD, 0.05)]
for x in (-1, 1):
    parts.append(rounded((0.07, 0.42, 0.20), (x * 0.52, 0, 0.50), WOOD, 0.05))
    for y in (-0.30, 0.38):
        wheel = [(0.27 * math.cos(2 * math.pi * k / 18), 0.27 * math.sin(2 * math.pi * k / 18)) for k in range(18)]
        parts.append(tube("tyre", [(x * 0.66, y + c, 0.30 + d) for c, d in wheel], 0.075, NAVY, 8, 1, closed=True, up=(1, 0, 0)))
        parts.append(blob("disc", (0.05, 0.23, 0.23), (x * 0.66, y, 0.30), YELLOW, around=18, rings=8))
        parts.append(blob("hub", (0.08, 0.07, 0.07), (x * 0.70, y, 0.30), RED, around=12, rings=6))
cannon = made("Cannon", parts)
parts = [turned("barrel", [(0.0, -0.52), (0.30, -0.46), (0.48, -0.25), (0.52, 0.0), (0.50, 0.70), (0.54, 1.02), (0.63, 1.12), (0.63, 1.20), (0.54, 1.22), (0.50, 1.10), (0.46, 0.2), (0.0, 0.1)], RED, 30),
         ring(0.525, 0.12, 0.05, YELLOW), ring(0.515, 0.62, 0.05, YELLOW), ring(0.605, 1.17, 0.062, YELLOW),
         tube("fuse", [(0, 0.44, -0.30), (0, 0.62, -0.34), (0, 0.70, -0.20)], 0.03, WHITE, 6)]
for k in range(5):
    a = 2 * math.pi * k / 5 - math.pi / 2
    x, y = math.cos(a), math.sin(a)
    parts.append(blob("dot", (0.10, 0.10, 0.10), (0.455 * x, 0.455 * y, 0.38), WHITE, around=12, rings=8))
made("CannonBarrel", parts, cannon, (0, 0, 0.66))

# --- the market stall ---
parts = [rounded((0.80, 0.36, 0.30), (0, 0, 0.30), WOOD, 0.05), rounded((0.90, 0.46, 0.06), (0, 0, 0.64), SNOW, 0.05)]
for x in (-0.78, 0.78):
    parts.append(tube("post", [(x, 0, 0.6), (x, 0, 1.55)], 0.05, WOOD, 8, 2, up=(1, 0, 0)))
for k in range(6):
    x = -0.80 + 0.32 * k
    m = (RED, WHITE)[k % 2]
    parts.append(sheet("awning", lambda u, v, x=x: (x - 0.16 + 0.32 * u, 0.42 - 0.98 * v, 1.90 - 0.50 * v ** 1.4), 2, 8, m, both=True))
    parts.append(blob("scallop", (0.16, 0.05, 0.15), (x, -0.56, 1.40), m, around=14, rings=8))
parts.append(blob("ball", (0.24,) * 3, (-0.42, -0.10, 0.92), BLUE, around=20, rings=12))
parts.append(blob("stripe", (0.246, 0.246, 0.09), (-0.42, -0.10, 0.92), YELLOW, around=20, rings=8))
parts.append(rounded((0.20, 0.20, 0.18), (0.36, -0.08, 0.88), PINK, 0.03))
parts.append(box((0.045, 0.205, 0.185), (0.36, -0.08, 0.88), WHITE))
for x in (-1, 1):
    parts.append(blob("bow", (0.11, 0.05, 0.07), (0.36 + x * 0.09, -0.08, 1.12), WHITE, rot=(0, x * 0.5, 0), around=12, rings=8))
made("Stall", parts)

# --- a note for the party ---
parts = [blob("note", (0.10, 0.05, 0.08), (0, 0, 0), WHITE, rot=(0, 0.35, 0), around=14, rings=8), tube("stem", [(0.085, 0, 0), (0.085, 0, 0.32)], 0.018, WHITE, 6, 2, up=(1, 0, 0)),
         tube("flag", [(0.085, 0, 0.32), (0.17, 0, 0.24), (0.19, 0, 0.14)], 0.024, WHITE, 6)]
made("Note", parts)
export("toys")
