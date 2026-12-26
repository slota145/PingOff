"""The concert stage (docs/references/island_2.jpg): an ice shell with snow on top, a truss with spotlights, drums and big speakers."""
import math

import numpy as np

from place_base import Land, beam, blob, box, ease, glow, material, tube, turned
from shapes import sheet

X, Z = -0.55, -0.75  # the middle of the round floor
FLOOR = 0.36
RIM, HIGH, DEEP = 2.55, 3.55, 2.15  # the inside of the shell: half width, height, depth
LEAN = 0.16  # the arch leans back, so that the player looks under it


def build():
    land = Land("stage")
    metal, black, rubber = material("metal", "#8c97a6", 0.5), material("black", "#3b4049", 0.7), material("rubber", "#24272e", 0.8)
    deck, side = material("deck", "#b8774a", 0.85), material("side", "#8f5734", 0.85)
    gold, red, skin = material("gold", "#f2bd3a", 0.28), material("red", "#d5402f", 0.5), material("skin", "#fbeed2", 0.7)
    x0, y0, g = X, -Z, float(land.height(X, Z))

    def shell(angle, back, grow=0.0):
        """angle 0..pi over the arch from the right to the left, back 0 = the rim .. 1 = the far end; grow = thickness."""
        f = back * math.pi / 2
        up = math.sin(angle) * math.cos(f) ** 0.8 * (HIGH + grow)
        return np.array((x0 + math.cos(angle) * math.cos(f) ** 0.8 * (RIM + grow), y0 - 0.35 + math.sin(f) * (DEEP + grow) + LEAN * up, g - 0.15 + up))

    # the ice outside: big flat faces; inside: smooth, darker towards the back
    rng = np.random.default_rng(4)
    bumps = rng.uniform(-0.10, 0.20, (14, 6))

    def front(u, v):  # the thick front edge: chipped ice, exact only where it meets the inside
        i, j = round(u * 13), round(v * 3)
        rough = bumps[i, j] if 0 < j else 0.0
        p = shell(math.pi * u, 0.0, 0.56 * v + 0.4 * rough)
        p[1] -= 0.30 * math.sin(v * 2.2) + rough
        return tuple(p)

    def outside(u, v):
        i, j = round(u * 13), round(v * 5)
        if j == 0:
            return front(u, 1.0)
        return tuple(shell(math.pi * u, v, 0.50 + (bumps[i, j] if 0 < j < 5 else 0.0)))
    ice = [material("ice_%d" % k, c, 0.5) for k, c in enumerate(("#a8e0f2", "#c4ecf8", "#8ed2ea"))]
    out = sheet("outside", outside, 13, 5, ice[0], flat=True)
    for m in ice[1:]:
        out.data.materials.append(m)
    for p in out.data.polygons:
        p.material_index = int(rng.integers(0, 3))
    inside = sheet("inside", lambda u, v: tuple(shell(math.pi * (1 - u), v)), 24, 9, material("in_0", "#a3dcf0", 0.7))
    for k, c in enumerate(("#86c8e4", "#6bb1d6", "#5599c4")):
        inside.data.materials.append(material("in_%d" % (k + 1), c, 0.7))
    for i, p in enumerate(inside.data.polygons):
        p.material_index = min(3, (i // 24) // 2)

    chips = sheet("front", front, 13, 3, material("rim", "#d9f5fc", 0.5), flat=True)
    chips.data.materials.append(ice[0])
    chips.data.materials.append(ice[1])
    for p in chips.data.polygons:
        p.material_index = int(rng.integers(0, 3))

    # snow lies on the roof, with a wavy edge that hangs over the front
    def snow(u, v):
        edge = 0.86 + 0.15 * math.sin(v * 9.0 + (2.0 if u < 0.5 else 0.0)) + 0.06 * math.sin(v * 23.0)
        a = math.pi / 2 + (u * 2 - 1) * (math.pi / 2 - edge)
        side = math.sqrt(max(0.0, 1 - abs(u * 2 - 1) ** 5))
        rounding = side * math.sqrt(max(0.0, 1 - (1 - min(1.0, v / 0.22)) ** 2.4))
        p = shell(a, max(0.0, v - 0.10) / 0.90 * 0.84, 0.36 + 0.46 * rounding + (0.10 * math.sin(u * 21.0) - 0.12 if v < 0.10 else 0.0))
        p[1] -= side * 0.34 * math.sin(min(1.0, v / 0.22) * math.pi) + (0.26 * side if v < 0.10 else 0.0)
        return tuple(p)
    sheet("roof", snow, 26, 14, land.snow)
    for x, z, s, tall in ((-3.40, -1.55, 0.58, 1.45), (-3.68, -0.72, 0.42, 0.80), (-2.85, -2.45, 0.60, 1.2), (2.42, -1.60, 0.52, 1.25), (2.66, -0.85, 0.36, 0.62)):  # loose blocks of ice
        p = land.at(x, z, -0.1)
        turned("block", [(s, 0), (s * 0.92, tall * 0.75), (s * 0.62, tall)], p, ice[1], 6, flat=True)
        blob("cap", (s * 0.70, s * 0.70, 0.12), (p[0], p[1], p[2] + tall), land.snow, around=10, rings=5)

    # the round floor of planks
    turned("side", [(2.12, -0.15), (2.12, FLOOR - 0.05)], (x0, y0, g), side, 40)
    turned("edge", [(2.18, FLOOR - 0.09), (2.20, FLOOR - 0.03), (2.16, FLOOR)], (x0, y0, g), deck, 40)
    planks = [material("plank_%d" % k, c, 0.85) for k, c in enumerate(("#c98a58", "#bd7d4d", "#d19663"))]
    for k in range(14):
        x = -2.02 + k * 0.311
        half = math.sqrt(max(0.05, 2.13 ** 2 - max(abs(x - 0.14), abs(x + 0.14)) ** 2))
        box((x0 + x, y0, g + FLOOR), (0.285, 2 * half, 0.05), planks[(k * 2) % 3], bevel=0.012)
    for k in range(18):
        a = math.pi + math.pi * k / 17
        box((x0 + 2.12 * math.cos(a), y0 + 2.12 * math.sin(a), g + 0.12), (0.03, 0.05, 0.34), deck, a + math.pi / 2, bevel=0)
    top = g + FLOOR + 0.025

    # the truss follows the arch: two tubes with a zigzag between them
    def truss(t, grow):
        return shell(math.pi * t, 0.0, grow) + np.array((0, 0.12, 0))
    for grow in (-0.12, -0.38):
        tube("truss", [tuple(truss(t, grow)) for t in np.linspace(0.02, 0.98, 13)], 0.035, metal, around=6, steps=2)
    zig = np.linspace(0.02, 0.98, 27)
    for i in range(26):
        beam(truss(zig[i], -0.12 if i % 2 else -0.38), truss(zig[i + 1], -0.38 if i % 2 else -0.12), 0.02, metal, 4)
    for k, t in enumerate((0.16, 0.33, 0.5, 0.67, 0.84)):  # spotlights: modelled looking down, the game aims them
        p = truss(t, -0.60)
        beam(truss(t, -0.36), p, 0.03, black, 6)
        can = turned("can", [(0.15, -0.20), (0.16, -0.18), (0.12, 0.04), (0.11, 0.16), (0.05, 0.22)], p, black, 12)
        ring = turned("ring", [(0.17, -0.21), (0.17, -0.14)], p, metal, 12)
        land.part("Spot%d" % (k + 1), [can, ring], tuple(p))

    # the drums; whoever plays sits behind them on a round stool
    dx, dy = x0 - 0.10, y0 + 0.30
    turned("stool", [(0.34, 0), (0.34, 0.24), (0.30, 0.30)], (dx, dy + 0.72, top), red, 16)

    def drum(at, radius, tall, tilt=(0.0, 0.0), skins="up"):
        up = np.array((math.sin(tilt[0]), -math.sin(tilt[1]), 1.0))
        up /= np.linalg.norm(up)
        if skins == "front":
            up = np.array((0, -1.0, 0))
        a, b = np.array(at) - up * tall / 2, np.array(at) + up * tall / 2
        return [beam(a, b, radius, red, 20), beam(b - up * 0.05, b + up * 0.012, radius * 1.06, gold, 20), beam(a - up * 0.01, a + up * 0.05, radius * 1.06, gold, 20),
                beam(b, b + up * 0.022, radius * 0.95, skin, 20)]
    kick = drum((dx, dy - 0.05, top + 0.36), 0.35, 0.40, skins="front")
    kick.append(blob("fish", (0.15, 0.012, 0.085), (dx - 0.02, dy - 0.275, top + 0.36), material("blue", "#3f8fd2", 0.6), around=12, rings=6))
    kick.append(blob("tail", (0.07, 0.012, 0.09), (dx + 0.15, dy - 0.275, top + 0.36), material("blue", "#3f8fd2", 0.6), around=8, rings=4))
    land.part("Kick", kick, (dx, dy, top + 0.36))
    drum((dx - 0.21, dy + 0.02, top + 0.84), 0.19, 0.22, (0.12, 0.35))
    drum((dx + 0.21, dy + 0.02, top + 0.84), 0.19, 0.22, (-0.12, 0.35))
    drum((dx - 0.66, dy + 0.12, top + 0.40), 0.25, 0.42)
    drum((dx + 0.64, dy + 0.12, top + 0.50), 0.23, 0.18, (0.0, 0.1))
    for x, y in ((-0.66, 0.12), (0.64, 0.12)):
        for k in range(3):
            a = 2 * math.pi * k / 3 + 0.5
            beam((dx + x + 0.12 * math.cos(a), dy + y + 0.12 * math.sin(a), top + 0.40), (dx + x + 0.27 * math.cos(a), dy + y + 0.27 * math.sin(a), top), 0.018, metal, 5)
    for name, x, y, h in (("CymbalL", -0.72, -0.18, 1.18), ("CymbalR", 0.74, -0.14, 1.30)):
        at = (dx + x, dy + y, top + h)
        beam((at[0], at[1], top), (at[0], at[1], at[2] + 0.06), 0.018, metal, 6)
        for k in range(3):
            a = 2 * math.pi * k / 3 + 0.2
            beam((at[0], at[1], top + 0.22), (at[0] + 0.17 * math.cos(a), at[1] + 0.17 * math.sin(a), top), 0.016, metal, 5)
        land.part(name, [turned("cymbal", [(0.27, -0.012), (0.27, 0.0), (0.10, 0.035), (0.06, 0.07), (0.01, 0.08)], at, gold, 18)], at)
    # the microphone, a little to the right
    mx, my = x0 + 0.95, y0 - 1.28
    turned("foot", [(0.17, 0), (0.17, 0.03), (0.03, 0.06)], (mx, my, top), black, 14)
    beam((mx, my, top), (mx, my, top + 0.82), 0.02, metal, 6)
    beam((mx, my, top + 0.80), (mx, my + 0.12, top + 0.98), 0.035, black, 8, 0.05)
    blob("mic", (0.075, 0.075, 0.085), (mx, my + 0.145, top + 1.02), metal, around=10, rings=6)
    tube("cable", [(mx, my, top + 0.03), (mx + 0.25, my + 0.15, top + 0.02), (mx + 0.35, my + 0.65, top + 0.02), (mx + 0.9, my + 0.9, top + 0.02)], 0.018, rubber, around=4, steps=4)

    # speakers as tall as a penguin: the membranes are parts and pulse
    grey = material("grey", "#5a616d", 0.6)
    for name, x, turn in (("L", -3.22, 0.22), ("R", 2.18, -0.22)):
        z = 0.62
        foot = land.at(x, z)
        box((foot[0], foot[1], foot[2] + 0.80), (0.92, 0.80, 1.70), black, turn, bevel=0.06)
        front = np.array((math.sin(turn), -math.cos(turn), 0))
        cones = []
        for h, r in ((0.52, 0.34), (1.24, 0.22)):
            c = np.array((foot[0], foot[1], foot[2] + h)) + front * 0.40
            beam(c - front * 0.03, c + front * 0.035, r * 1.14, grey, 20)
            cones += [beam(c, c + front * 0.055, r, rubber, 20, r * 0.94), beam(c + front * 0.05, c + front * 0.062, r * 0.72, grey, 18, r * 0.62),
                      blob("middle", (r * 0.34, r * 0.34, r * 0.34), c + front * 0.05, rubber, around=10, rings=6)]
        land.part("Membrane" + name, cones, tuple(np.array((foot[0], foot[1], foot[2] + 0.85)) + front * 0.40))
        blob("cap", (0.46, 0.40, 0.09), (foot[0], foot[1], foot[2] + 1.65), land.snow, rot=(0, 0, turn), around=14, rings=5)
        land.block(x, z, 0.48)
    land.block_box(X, -0.62, 6.0, 1.3)
    land.block(X, -0.95, 2.30)
    land.mark("drums", X - 0.10, Z - 1.02, FLOOR + 0.32)
    land.mark("song", X + 0.95, Z + 0.80, FLOOR + 0.03)
    land.mark("dance", X - 0.85, Z + 1.10, FLOOR + 0.03)
    land.mark("middle", X, Z, FLOOR)
    land.finish(care=(0.6, 2.75), tap=(X, Z, 1.6, 2.7))
