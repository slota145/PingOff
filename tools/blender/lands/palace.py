"""The palace of ice (docs/references/island_3.jpg): walls of pale blue bricks, golden onion domes, a golden gate with a fish over it,
a royal blue carpet. The wings of the gate, the flags and the crown are parts."""
import math
import random

import numpy as np

from place_base import Land, beam, blob, box, material, tube, turned
from shapes import _object, sheet

FLOOR = 2.75  # of the balcony over the gate
ONION = [(0.80, 0.0), (0.95, 0.10), (1.03, 0.26), (1.02, 0.42), (0.90, 0.60), (0.66, 0.78), (0.38, 0.92), (0.17, 1.04), (0.09, 1.16)]


def build():
    # behind the towers nobody sees the fence, and penguins need the room
    land = Land("palace", fence_open=((-1.7, -3.9, 1.2), (1.7, -3.9, 1.2), (-3.3, -2.6, 0.62), (3.3, -2.6, 0.62)))
    rnd = random.Random(4)
    joint, stone = material("joint", "#8fc4e0", 0.6), material("pale", "#d3eefa", 0.6)
    brick = [material("brick%d" % i, c, 0.6) for i, c in enumerate(("#b9e1f4", "#a9d8ef", "#c9eaf8", "#b1ddf2"))]
    gold, old = material("gold", "#f5b52e", 0.26), material("old_gold", "#c98618", 0.5)
    night, blue, deep = material("night", "#2f5c93", 0.8), material("royal", "#2e5fd0", 0.8), material("hall", "#27477c", 0.9)
    y0 = float(land.height(0.0, 0.3)) - 0.02

    def bricks(quads):
        """quads: four corners each, seen from outside, a random shade for each group of them."""
        verts, faces, shades = [], [], []
        for group in quads:
            shade = rnd.randrange(4)
            for q in group:
                faces.append(list(range(len(verts), len(verts) + 4)))
                verts += q
                shades.append(shade)
        o = _object("bricks", verts, faces, brick[0])
        for m in brick[1:]:
            o.data.materials.append(m)
        for p, s in zip(o.data.polygons, shades):
            p.material_index = s
            p.use_smooth = False

    def flat_wall(a, b, low, high, row=0.21, long=0.44):
        """Bricks on an upright wall from a to b (x, z of the place), the outside on the right hand of the way."""
        a, b = np.array((a[0], -a[1])), np.array((b[0], -b[1]))
        size = np.linalg.norm(b - a)
        d = (b - a) / size
        out = np.array((d[1], -d[0])) * 0.014
        rows = max(1, round((high - low) / row))
        tall, group = (high - low) / rows, []
        for r in range(rows):
            s = -long / 2 * (r % 2)
            while s < size - 0.02:
                p, q = max(s, 0.0) + 0.012, min(s + long, size) - 0.012
                if q - p > 0.03:
                    z = y0 + low + r * tall
                    p, q = a + d * p + out, a + d * q + out
                    group.append([[(*p, z + 0.012), (*q, z + 0.012), (*q, z + tall - 0.012), (*p, z + tall - 0.012)]])
                s += long
        bricks(group)

    def block(x0, x1, z0, z1, low, high, sides="fwe"):
        """A piece of the building with bricks on the sides that are seen: f = front, w, e."""
        box(((x0 + x1) / 2, -(z0 + z1) / 2, y0 + (low + high) / 2), (x1 - x0, z1 - z0, high - low), joint, bevel=0)
        if "f" in sides:
            flat_wall((x0, z1), (x1, z1), max(low, 0), high)
        if "w" in sides:
            flat_wall((x0, z0), (x0, z1), max(low, 0), high)
        if "e" in sides:
            flat_wall((x1, z1), (x1, z0), max(low, 0), high)

    def teeth(a, b, high, size=0.24, thick=0.20, tall=0.24):
        """Battlements between two points (x, z), with a ledge under them."""
        a, b = np.array(a, float), np.array(b, float)
        long = np.linalg.norm(b - a)
        turn = -math.atan2(b[1] - a[1], b[0] - a[0])
        c = (a + b) / 2
        box((c[0], -c[1], y0 + high), (long + thick, thick + 0.06, 0.10), stone, turn, bevel=0)
        n = max(2, round(long / size / 1.9) + 1)
        for i in range(n):
            p = a + (b - a) * i / (n - 1)
            box((p[0], -p[1], y0 + high + 0.05 + tall / 2), (size, thick, tall), stone, turn, bevel=0)

    def dome(at, r, around=18):
        """A golden onion with a needle."""
        turned("collar", [(r * 0.86, -0.10), (r * 0.94, -0.04), (r * 0.94, 0.02), (r * 0.78, 0.07)], at, old, around)
        turned("dome", [(r * a, 0.05 + r * 1.18 * h) for a, h in ONION], at, gold, around)
        top = at[2] + 0.05 + r * 1.18 * 1.16
        k = r ** 0.6
        blob("ball", (0.11 * k, 0.11 * k, 0.11 * k), (at[0], at[1], top + 0.06 * k), gold, around=10, rings=6)
        beam((at[0], at[1], top + 0.05), (at[0], at[1], top + 0.72 * k), 0.052 * k, gold, 6, end=0.006)
        blob("ball", (0.06 * k, 0.06 * k, 0.06 * k), (at[0], at[1], top + 0.28 * k), gold, around=8, rings=5)
        return top

    def window(at, angle, w=0.13, h=0.30):
        """A pointed window on a wall that looks to angle; at = the middle of its sill."""
        out, side = np.array((math.cos(angle), math.sin(angle), 0)), np.array((-math.sin(angle), math.cos(angle), 0))
        for k, o, mat in ((1.45, 0.02, stone), (1.0, 0.045, night)):
            edge = [(-w * k, -w * (k - 1)), (w * k, -w * (k - 1)), (w * k, h), (w * k * 0.62, h + w * 0.95 * k), (0, h + w * 1.5 * k), (-w * k * 0.62, h + w * 0.95 * k), (-w * k, h)]
            o_ = _object("window", [tuple(np.array(at) + out * o + side * x + np.array((0, 0, z))) for x, z in edge], [list(range(7))], mat)
            o_.data.polygons[0].use_smooth = False

    def tower(x, z, r, high, look, low=0.0):
        """A round tower with bricks, a wide top with battlements' ring, windows and a dome; look = angles of the windows."""
        c = (x, -z, y0)
        turned("tower", [(r, low - 0.1), (r, high)], c, joint, 24)
        rows = round((high - low - 0.1) / 0.23)
        tall, group = (high - low - 0.1) / rows, []
        for k in range(rows):
            for i in range(12):
                cells = [2 * i + k % 2, 2 * i + 1 + k % 2]
                if math.sin((cells[1]) * math.pi / 12) > 0.55:
                    continue  # nobody sees the back
                part = []
                for j in cells:
                    a, b = j * math.pi / 12, (j + 1) * math.pi / 12
                    a, b = (a + 0.022 if j == cells[0] else a), (b - 0.022 if j == cells[1] else b)
                    p, q = [(c[0] + (r + 0.014) * math.cos(t), c[1] + (r + 0.014) * math.sin(t)) for t in (a, b)]
                    e = y0 + low + k * tall
                    part.append([(*p, e + 0.012), (*q, e + 0.012), (*q, e + tall - 0.012), (*p, e + tall - 0.012)])
                group.append(part)
        bricks(group)
        turned("rim", [(r, high - 0.14), (r * 1.16, high - 0.04), (r * 1.16, high + 0.08), (r * 0.9, high + 0.08)], c, stone, 18)
        for a in look:
            window((c[0] + r * math.cos(a), c[1] + r * math.sin(a), y0 + high - 0.78), a, 0.10, 0.26)
        return dome((c[0], c[1], y0 + high + 0.10), r * 1.16, 15)

    front = -math.pi / 2
    # --- walls and towers round the yard ---
    for s in (-1, 1):
        x0, x1 = sorted((s * 1.4, s * 2.7))
        block(x0, x1, -0.05, 0.25, -0.1, 1.55, "f")
        teeth((x0 + 0.15, 0.10), (x1 - 0.35 if s > 0 else x1 - 0.15, 0.10), 1.58)
        x0, x1 = sorted((s * 2.50, s * 2.80))
        block(x0, x1, -1.9, 0.1, -0.1, 1.55, "e" if s > 0 else "w")
        teeth((s * 2.65, -1.5), (s * 2.65, -0.35), 1.58)
        window((s * 2.05, -0.25, y0 + 0.62), front, 0.12, 0.30)
        tops = [((s * 2.68, 0.10), tower(s * 2.68, 0.10, 0.50, 2.25, (front, front + s * 1.0, front - s * 1.0))),
                ((s * 2.66, -1.80), tower(s * 2.66, -1.80, 0.43, 3.05, (front, front + s * 1.1)))]
        if s < 0:
            keep = tops
        else:
            keep += tops
    # --- the keep with the big dome ---
    block(-1.72, 1.72, -2.35, -0.72, -0.1, 3.60)
    teeth((-1.62, -0.82), (1.62, -0.82), 3.63, 0.27)
    for s in (-1, 1):
        teeth((s * 1.62, -2.25), (s * 1.62, -0.82), 3.63, 0.27)
        keep.append(((s * 1.72, -2.0), tower(s * 1.72, -2.0, 0.40, 4.50, (front, front + s * 0.9), 3.0)))
        window((s * 1.15, 0.72, y0 + 2.90), front, 0.13, 0.34)
    c = (0, 1.50, y0)
    turned("drum", [(1.04, 3.55), (1.04, 3.78), (0.94, 3.82), (0.94, 4.42)], c, brick[0], 28)
    turned("drum_rim", [(0.94, 4.36), (1.10, 4.46), (1.10, 4.58), (0.8, 4.58)], c, stone, 28)
    for k in range(-2, 3):
        a = front + k * 0.62
        window((0.93 * math.cos(a), 1.50 + 0.93 * math.sin(a), y0 + 3.90), a, 0.13, 0.25)
    keep.append(((0, -1.50), dome((0, 1.50, y0 + 4.64), 1.12, 26)))
    # the door to the balcony
    window((0, 0.72, y0 + FLOOR + 0.02), front, 0.36, 0.50)

    # --- the gatehouse: a real passage ---
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.75, s * 1.45))
        block(x0, x1, -0.75, 0.55, -0.1, 1.95, "f" + ("e" if s > 0 else "w"))
    block(-1.45, 1.45, -0.75, 0.55, 1.95, FLOOR)
    box((0, 0.60, y0 + 1.0), (1.5, 0.10, 2.1), deep, bevel=0)

    def arch(x):
        return 1.28 + 0.66 * math.sqrt(max(0.0, 1 - (x / 0.75) ** 2))
    sheet("over", lambda u, v: (1.5 * u - 0.75, -0.545, y0 + arch(1.5 * u - 0.75) * (1 - v) + 1.96 * v), 14, 1, brick[1], both=True)
    curve = [(-0.80, 0.02), (-0.80, 0.7), (-0.80, 1.28)] + [(-0.80 * math.cos(a), 1.28 + 0.71 * math.sin(a)) for a in np.linspace(0, math.pi, 9)[1:-1]] + [(0.80, 1.28), (0.80, 0.7), (0.80, 0.02)]
    tube("portal", [(x, -0.58, y0 + z) for x, z in curve], 0.105, gold, around=8, steps=2, up=(0, 1, 0))
    for s in (-1, 1):  # golden pillars with little onions
        box((s * 1.12, -0.62, y0 + 0.10), (0.42, 0.36, 0.24), old, bevel=0.04)
        box((s * 1.12, -0.60, y0 + 1.05), (0.30, 0.26, 1.75), stone, bevel=0.04)
        box((s * 1.12, -0.62, y0 + 1.98), (0.42, 0.36, 0.16), gold, bevel=0.04)
        dome((s * 1.12, -0.62, y0 + 2.12), 0.20, 9)
    # the golden board with the fish
    def board(grow, low):
        return [(-0.86 * grow, low), (0.86 * grow, low)] + [(0.86 * grow * math.cos(a), 2.32 + 0.66 * grow * math.sin(a)) for a in np.linspace(0, math.pi, 13)]
    for grow, low, y, mat in ((1.0, 2.0, 0.66, gold), (0.84, 2.10, 0.70, old), (0.78, 2.13, 0.72, gold)):
        edge = board(grow, low)
        n = len(edge)
        verts = [(x, -y, y0 + z) for x, z in edge] + [(x, -0.50, y0 + z) for x, z in edge]
        faces = [list(range(n))] + [[i, n + i, n + (i + 1) % n, (i + 1) % n] for i in range(n)] + [list(range(2 * n - 1, n - 1, -1))]
        o = _object("board", verts, faces, mat)
        for p in o.data.polygons:
            p.use_smooth = False
    fish = y0 + 2.47
    blob("fish", (0.29, 0.07, 0.17), (-0.05, -0.74, fish), old, around=14, rings=8)
    for a in (0.75, -0.75):
        blob("tail", (0.15, 0.05, 0.07), (0.30, -0.74, fish + 0.09 * math.copysign(1, a)), old, rot=(0, -a, 0), around=8, rings=6)
    blob("fin", (0.10, 0.04, 0.07), (-0.03, -0.75, fish + 0.17), old, around=8, rings=5)
    blob("eye", (0.032, 0.03, 0.032), (-0.21, -0.805, fish + 0.045), stone, around=8, rings=5)
    # parapet of the balcony
    teeth((-1.35, 0.47), (-0.95, 0.47), FLOOR + 0.02, 0.2, 0.16, 0.22)
    teeth((0.95, 0.47), (1.35, 0.47), FLOOR + 0.02, 0.2, 0.16, 0.22)
    for s in (-1, 1):
        teeth((s * 1.37, -0.6), (s * 1.37, 0.47), FLOOR + 0.02, 0.2, 0.16, 0.22)

    # --- the wings of the gate: golden bars ---
    for s, name in ((-1, "GateL"), (1, "GateR")):
        bars = [box((s * 0.03, -0.44, y0 + 0.98), (0.06, 0.07, 1.90), gold, bevel=0), box((s * 0.71, -0.44, y0 + 0.66), (0.06, 0.07, 1.26), gold, bevel=0)]
        for z in (0.08, 0.72, 1.26):
            bars.append(box((s * 0.37, -0.44, y0 + z), (0.70, 0.06, 0.07), gold, bevel=0))
        for x in (0.17, 0.31, 0.45, 0.59):
            bars.append(beam((s * x, -0.44, y0 + 0.05), (s * x, -0.44, y0 + arch(x) - 0.02), 0.024, gold, 5))
        bars.append(tube("bow", [(s * x, -0.44, y0 + arch(x) - 0.04) for x in (0.02, 0.25, 0.45, 0.62, 0.72)], 0.034, gold, around=5, steps=2, up=(0, 1, 0)))
        bars.append(blob("lock", (0.10, 0.04, 0.12), (s * 0.12, -0.48, y0 + 0.98), old, around=10, rings=6))
        land.part(name, bars, (s * 0.74, -0.44, y0))

    # --- flags on the walls ---
    for s, name in ((-1, "FlagL"), (1, "FlagR")):
        x, y = s * 2.05, -0.10
        beam((x, y, y0 + 1.6), (x, y, y0 + 2.95), 0.028, old, 6)
        blob("tip", (0.055, 0.055, 0.055), (x, y, y0 + 2.98), gold, around=8, rings=5)
        cloth = sheet("flag", lambda u, v: (x + 0.03 + 0.62 * u, y + 0.045 * math.sin(u * 6.0), y0 + 2.90 - 0.42 * v - 0.03 * math.sin(u * 5)),
                      8, 2, blue, both=True)
        stripe = sheet("stripe", lambda u, v: (x + 0.03 + 0.62 * u, y - 0.008 + 0.045 * math.sin(u * 6.0), y0 + 2.73 - 0.08 * v - 0.03 * math.sin(u * 5)), 8, 1, gold, both=False)
        land.part(name, [cloth, stripe], (x, y, y0 + 2.7))

    # --- the crown for the guests ---
    at = (0.0, 0.2, y0 + 0.6)
    crown = [sheet("crown", lambda u, v: (at[0] + (0.205 + 0.035 * v) * math.sin(2 * math.pi * u), at[1] - (0.205 + 0.035 * v) * math.cos(2 * math.pi * u),
                                          at[2] + v * (0.11 + 0.13 * abs(math.cos(3 * 2 * math.pi * u)) ** 1.5)), 24, 2, gold, closed=True, both=True)]
    ruby, pearl = material("ruby", "#e8324a", 0.5), material("pearl", "#5fd0ff", 0.5)
    crown.append(tube("band", [(at[0] + 0.212 * math.sin(a), at[1] - 0.212 * math.cos(a), at[2] + 0.02) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)], 0.032, gold, around=6, steps=1, closed=True))
    for k in range(6):
        a = math.pi * k / 3
        crown.append(blob("pearl", (0.032, 0.032, 0.032), (at[0] + 0.24 * math.sin(a), at[1] - 0.24 * math.cos(a), at[2] + 0.25), gold, around=6, rings=4))
        crown.append(blob("gem", (0.03, 0.03, 0.035), (at[0] + 0.232 * math.sin(a), at[1] - 0.232 * math.cos(a), at[2] + 0.085), (ruby, pearl)[k % 2], around=6, rings=4))
    land.part("Crown", crown, at)

    # --- the carpet ---
    def cloth_(x0, x1, z0, z1, up, mat):
        sheet("carpet", lambda u, v: land.at(x0 + (x1 - x0) * u, z0 + (z1 - z0) * v, up), 4 if x1 - x0 > 0.5 else 1, 12, mat).data.flip_normals()
    cloth_(-0.88, 0.88, 0.25, 3.45, 0.040, blue)
    for s in (-1, 1):
        x = sorted((s * 0.86, s * 0.74))
        cloth_(x[0], x[1], 0.25, 3.45, 0.048, gold)
    for k in range(12):
        x = -0.82 + k * 0.149
        beam(land.at(x, 3.44, 0.03), land.at(x, 3.60, 0.03), 0.028, gold, 5)

    land.block_box(0, -0.92, 4.2, 2.95)
    for s in (-1, 1):
        land.block_box(s * 2.2, -0.75, 1.9, 2.1)
        land.block(s * 2.66, -1.80, 0.42)
    for i, x in enumerate((-0.33, 0.33, -0.98, 0.98)):
        land.points["balcony%d" % i] = [x, round(y0 + FLOOR + 0.01, 3), 0.02 if i < 2 else -0.12]
    land.points["hall"] = [0.0, round(y0 + 0.02, 3), -0.1]
    land.points["gate"] = [0.0, round(y0 + 0.02, 3), 1.0]
    for i, (p, top) in enumerate(keep):
        land.points["dome%d" % i] = [round(p[0], 3), round(top - 0.3, 3), round(p[1], 3)]
    land.finish(care=(-1.9, 2.3), tap=(0.0, -0.8, 2.6, 2.9))
