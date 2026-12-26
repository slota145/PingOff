"""The excavation (docs/references/island_3.jpg): a dinosaur skeleton in an icy hollow. The skull with the jaw and the tail come alive."""
import math

import numpy as np

from mathutils import Matrix

from place_base import Land, beam, blob, box, ease, glow, material, tube
from shapes import sheet

TURN = math.radians(-52)  # the snout looks to the left and to the player
FLOOR = 0.34


def hollow(x, z):
    """1 on the icy floor, 0 on the snow."""
    x, z = np.asarray(x, float), np.asarray(z, float)
    a = np.arctan2(z + 0.85, x)
    r = np.hypot((x - 0.1) / 3.55, (z + 0.85) / 1.75) * (1 + 0.05 * np.sin(5 * a + 1.0) + 0.03 * np.sin(9 * a))
    return ease((1.10 - r) / 0.22)


def curve(points, t):
    """A smooth line through the points, t = 0..1."""
    p = np.array(points, float)
    u = min(max(t, 0.0), 1.0) * (len(p) - 1)
    i = min(int(u), len(p) - 2)
    u -= i
    a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]
    return 0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)


def moved(objects, turn, at):
    """Things modelled round zero, with the front to the player, go to their place."""
    m = Matrix.Translation(at) @ Matrix.Rotation(turn, 4, "Z")
    for o in objects:
        o.data.transform(m)
    return objects


def wall(land):
    """The ice wall with a thick snow cap: a strip round the back of the hollow."""
    ices = [material("wall%d" % i, c, 0.45) for i, c in enumerate(("#8fd0ea", "#a9dff2", "#c3ebf8", "#7cc2e2"))]
    line = [(-3.15, 0.05), (-3.10, -0.80), (-2.50, -1.60), (-1.4, -2.05), (0.0, -2.12), (1.3, -2.0), (2.1, -1.65)]
    across = 26

    def foot(u):
        p, q = curve(line, max(u - 0.01, 0)), curve(line, min(u + 0.01, 1))
        d = (q - p) / np.linalg.norm(q - p)
        return curve(line, u), np.array((d[1], -d[0]))  # the second one looks away from the hollow

    def high(u):
        return 0.55 + 2.0 * math.sin(math.pi * min(max((u + 0.02) / 1.10, 0), 1)) ** 0.75 + 0.10 * math.sin(u * 19)

    def face(u, v):
        p, out = foot(u)
        i = round(u * across)
        # broken ice: every second edge stands forward
        push = (0.10 if i % 2 else -0.06) + 0.05 * math.sin(i * 2.7 + v * 5)
        p = p + out * (v * 0.22 + push)
        return (p[0], -p[1], -0.45 + (high(u) + 0.40) * v)
    front = sheet("wall", face, across, 3, ices[0], flat=True)
    for m in ices[1:]:
        front.data.materials.append(m)
    for k, p in enumerate(front.data.polygons):
        p.material_index = (k * 7 + k // across * 3 + (k % 5 == 0)) % 4

    def cap(u, v):
        """A roll of snow: from the wavy lower edge over the top and down to the ground behind."""
        p, out = foot(u)
        h = high(u)
        end = min(1.0, min(u, 1 - u) / 0.07 + 0.25)
        drip = 0.26 + 0.13 * math.sin(u * 31) + 0.07 * math.sin(u * 53 + 1)
        path = [(-0.10, h - drip), (-0.27, h - drip + 0.05), (-0.27, h + 0.02), (-0.05, h + 0.24), (0.35, h + 0.25), (0.62, h * 0.72), (0.80, h * 0.3), (0.88, -0.35)]
        a, b = curve(path, v)
        a *= 0.55 + 0.45 * end
        return (p[0] + out[0] * a, -(p[1] + out[1] * a), b)
    sheet("cap", cap, 40, 13, land.snow)
    for u in (0.0, 1.0):  # round ends
        p, out = foot(u)
        h = high(u)
        c = p + out * 0.25
        blob("end", (0.52, 0.50, h * 0.72), (c[0], -c[1], h * 0.42), land.snow if u else ices[2], around=9 if not u else 14, rings=6)
        blob("end_snow", (0.50, 0.50, 0.24), (c[0], -c[1], h + 0.06), land.snow, around=14, rings=6)
    for u in np.linspace(0, 1, 10):
        p, out = foot(u)
        c = p + out * 0.30
        land.block(c[0], c[1], 0.42)
    return ices


def bone_line(points, bone, radius, around=6):
    return tube("bone", points, radius, bone, around=around, steps=2)


def limb(a, b, r, bone):
    """A cartoon bone: thin in the middle, a knob at both ends."""
    return [beam(a, b, r, bone, 7), blob("knob", (r * 1.75,) * 3, a, bone, around=8, rings=5), blob("knob", (r * 1.6,) * 3, b, bone, around=8, rings=5)]


def skull(land, bone, dark):
    """Modelled round the joint with the neck, the snout towards the player."""
    cuts = [(0.10, 0.10, 0.30, 0.10), (0.04, 0.36, 0.34, 0.27), (-0.22, 0.56, 0.38, 0.40), (-0.52, 0.60, 0.40, 0.45), (-0.82, 0.48, 0.27, 0.32),
            (-1.15, 0.41, 0.17, 0.25), (-1.48, 0.38, 0.14, 0.23), (-1.68, 0.29, 0.11, 0.17), (-1.74, 0.10, 0.10, 0.06)]

    def skin(u, v):
        y, w, z, h = curve(cuts, v)
        a = 2 * math.pi * u
        c, s = math.cos(a), math.sin(a)
        low = 0.72 if s < 0 else 1.0
        return (w * math.copysign(abs(c) ** 0.85, c), y, z + h * low * math.copysign(abs(s) ** 0.85, s))
    head = [sheet("skull", skin, 18, 16, bone, closed=True, caps=True)]
    jaw, eyes = [], []
    for s in (-1, 1):
        eye = np.array((s * 0.44, -0.70, 0.60))
        way = np.array((s * 0.62, -0.62, 0.48))
        way /= np.linalg.norm(way)
        side = np.cross(way, (0, 0, 1.0))
        side /= np.linalg.norm(side)
        up = np.cross(side, way)
        ring = [tuple(eye + way * 0.03 + (side * math.cos(a) + up * math.sin(a) * 1.08) * 0.215) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)]
        head.append(tube("rim", ring, 0.062, bone, around=6, steps=1, closed=True, up=tuple(way)))
        turn = (math.asin(way[2]), 0, math.atan2(way[0], -way[1]))
        head.append(blob("hole", (0.215, 0.12, 0.23), tuple(eye), dark, rot=(-turn[0], 0, turn[2]), around=14, rings=8))
        eyes.append(blob("light", (0.075, 0.05, 0.095), tuple(eye + way * 0.085 + up * 0.02), glow("eye", "#8ff4ff", 1.6), rot=(-turn[0], 0, turn[2]), around=10, rings=6))
        # a brow: friendly, a bit surprised
        head.append(tube("brow", [tuple(eye + way * 0.06 + side * (k * 0.17) + up * (0.30 + 0.05 * (1 - k * k))) for k in (-1, 0, 1)], 0.06, bone, around=6, steps=3))
        head.append(blob("cheek", (0.08, 0.17, 0.12), (s * 0.565, -0.30, 0.40), dark, around=10, rings=6))
        head.append(blob("nose", (0.055, 0.075, 0.05), (s * 0.17, -1.60, 0.27), dark, rot=(0.5, 0, 0), around=8, rings=5))
        for k in range(6):  # teeth of the upper jaw
            y = -0.86 - k * 0.15
            w = curve(cuts, (k * 0.36 + 4.1) / 8)[1]
            r = 0.062 if k % 2 else 0.05
            head.append(beam((s * (w - 0.055), y, 0.03), (s * (w - 0.06), y - 0.01, -0.13 - (0.05 if k == 4 else 0)), r, land.tooth, 6, end=0.012))
            if k < 5:
                jaw.append(beam((s * (w - 0.10), y - 0.07, -0.20), (s * (w - 0.09), y - 0.08, -0.06), 0.048, land.tooth, 6, end=0.012))
        jaw.append(tube("jaw", [(s * 0.44, -0.18, 0.02), (s * 0.47, -0.45, -0.17), (s * 0.40, -0.95, -0.25), (s * 0.33, -1.4, -0.26), (s * 0.16, -1.62, -0.24), (0, -1.66, -0.24)],
                        [0.10, 0.13, 0.115, 0.10, 0.10, 0.10], bone, around=8, steps=3))
        jaw.append(blob("hinge", (0.12, 0.12, 0.12), (s * 0.46, -0.18, 0.04), bone, around=8, rings=5))
    for x in (-0.10, 0.10):
        head.append(beam((x, -1.62, 0.02), (x, -1.63, -0.12), 0.052, land.tooth, 6, end=0.012))
    jaw.append(blob("chin", (0.32, 0.62, 0.05), (0, -0.98, -0.29), material("shade", "#b9a988", 0.8), around=12, rings=5))
    return head, jaw, eyes


def build():
    land = Land("dino", shape=lambda x, z, h: h - FLOOR * hollow(x, z), paint=lambda x, z: (hollow(x, z) * 0.85, "#a5d9ee"))
    bone, dark = material("bone", "#efe3c4", 0.7), material("dark", "#574b40", 0.9)
    land.tooth = material("tooth", "#fffaf0", 0.6)
    ices = wall(land)

    # --- the skeleton ---
    neck = np.array((-1.30, 0.62, 0.62))
    head, jaw, eyes = skull(land, bone, dark)
    moved(head + jaw + eyes, TURN, tuple(neck))
    hinge = Matrix.Rotation(TURN, 4, "Z") @ Matrix.Translation((0, -0.18, 0.03))
    skull_part = land.part("Skull", head, tuple(neck))
    land.part("Jaw", jaw, tuple(neck + np.array(hinge.translation)), skull_part)
    land.part("Eyes", eyes, tuple(neck + np.array((Matrix.Rotation(TURN, 4, "Z") @ Matrix.Translation((0, -0.7, 0.6))).translation)), skull_part)
    back = [(-1.36, 0.70, 0.88), (-1.02, 0.86, 1.10), (-0.45, 0.98, 1.36), (0.25, 1.00, 1.44), (0.95, 0.92, 1.30)]  # Blender points
    tail = [(0.95, 0.92, 1.30), (1.50, 0.78, 1.02), (2.05, 0.52, 0.66), (2.50, 0.16, 0.30), (2.82, -0.26, 0.08), (3.00, -0.68, 0.10), (3.02, -1.05, 0.26)]

    def vertebrae(line, count, big, small, first=0.0):
        out = [tube("spine", line, [big * 0.55 + (small * 0.5 - big * 0.55) * k / (len(line) - 1) for k in range(len(line))], bone, around=5, steps=2)]
        for i in range(count):
            t = first + (1 - first) * i / (count - 1)
            p, q = curve(line, t), curve(line, min(t + 0.02, 1)) - curve(line, max(t - 0.02, 0))
            d = q / np.linalg.norm(q)
            r = big + (small - big) * i / (count - 1)
            out.append(beam(tuple(p - d * r * 0.62), tuple(p + d * r * 0.62), r, bone, 8, end=r * 0.88))
            if r > 0.07:  # the little horn on top
                up = np.cross(np.cross(d, (0, 0, 1)), d)
                out.append(beam(tuple(p + up * r * 0.7), tuple(p + up * r * 2.25 + d * r * 0.7), r * 0.46, bone, 5, end=r * 0.2))
        return out
    vertebrae(back, 10, 0.165, 0.175)
    land.part("Tail", vertebrae(tail, 13, 0.165, 0.05, 0.06), tail[0])
    for i in range(6):  # ribs
        t = 0.30 + i * 0.105
        p = curve(back, t)
        size = (0.85, 1.0, 1.0, 0.92, 0.78, 0.6)[i]
        for s in (-1, 1):
            tube("rib", [(p[0], p[1], p[2]), (p[0] + 0.03, p[1] + s * 0.36 * size, p[2] - 0.10), (p[0] - 0.02, p[1] + s * 0.50 * size, p[2] - 0.45 * size),
                         (p[0] - 0.12, p[1] + s * 0.36 * size, p[2] - 0.86 * size), (p[0] - 0.18, p[1] + s * 0.16 * size, p[2] - 0.98 * size)],
                 [0.075, 0.07, 0.065, 0.055, 0.035], bone, around=6, steps=2)
    blob("hips", (0.30, 0.36, 0.20), (0.98, 0.92, 1.17), bone, around=12, rings=6)
    blob("breast", (0.26, 0.20, 0.10), (-0.55, 0.96, 0.42), bone, around=10, rings=5)
    floor = -FLOOR + 0.02
    for s in (-1, 1):
        mid = 0.92 + s * 0.36
        # hind leg: thigh forward, shin back, a big foot
        knee, heel = (0.62, mid + s * 0.22, 0.62), (1.10, mid + s * 0.26, 0.10)
        limb((1.02, mid - s * 0.06, 1.08), knee, 0.105, bone)
        limb(knee, heel, 0.085, bone)
        limb(heel, (0.80, mid + s * 0.28, floor + 0.12), 0.075, bone)
        for k in (-1, 0, 1):
            a, b = np.array((0.80, mid + s * 0.28, floor + 0.10)), np.array((0.44 + abs(k) * 0.05, mid + s * 0.28 + k * 0.23, floor + 0.05))
            beam(tuple(a), tuple(b), 0.062, bone, 6, end=0.055)
            beam(tuple(b), tuple(b + (b - a) * 0.45 + np.array((0, 0, -0.02))), 0.055, land.tooth, 6, end=0.01)
        # front leg
        mid = 0.90 + s * 0.40
        elbow, wrist = (-0.50, mid + s * 0.16, 0.42), (-0.86, mid + s * 0.18, 0.02)
        limb((-0.72, mid - s * 0.06, 0.92), elbow, 0.075, bone)
        limb(elbow, wrist, 0.062, bone)
        for k in (-1, 0, 1):
            a, b = np.array(wrist), np.array((wrist[0] - 0.24 + abs(k) * 0.04, wrist[1] + k * 0.15, floor + 0.07))
            beam(tuple(a), tuple(b), 0.048, bone, 6)
            beam(tuple(b), tuple(b + np.array((-0.11, k * 0.05, -0.04))), 0.044, land.tooth, 5, end=0.01)

    # --- the tools: a ladder against the wall, a shovel in the snow ---
    foot, top = np.array(land.at(3.05, -0.85, -0.05)), np.array((2.2, 1.85, 1.75))
    side = np.cross(top - foot, (0, 0, 1.0))
    side /= np.linalg.norm(side)
    wood = material("ladder", "#a5673c", 0.85)
    for s in (-1, 1):
        beam(tuple(foot + side * s * 0.30), tuple(top + side * s * 0.30 + (top - foot) * 0.04), 0.065, wood, 8)
    for k in range(6):
        p = foot + (top - foot) * (0.10 + k * 0.16)
        beam(tuple(p - side * 0.36), tuple(p + side * 0.36), 0.048, land.wood, 6)
    land.block(2.85, -1.2, 0.3)
    steel, stick = material("steel", "#8b95a3", 0.45), np.array((0.80, 0.42, 0.0))
    a = np.array(land.at(2.45, 2.55, 0.14))
    d = stick / np.linalg.norm(stick)
    n = np.array((-d[1], d[0], 0))
    b = a + d * 1.05 + np.array((0, 0, 0.20))
    beam(tuple(a), tuple(b), 0.045, wood, 8)
    tube("grip", [tuple(b), tuple(b + d * 0.13 + n * 0.14), tuple(b + d * 0.27 + n * 0.13), tuple(b + d * 0.27 - n * 0.13), tuple(b + d * 0.13 - n * 0.14)], 0.036, wood, around=6, steps=2, closed=True)
    sheet("blade", lambda u, v: tuple(a + d * (0.12 - v * 0.62) + n * (u - 0.5) * 0.46 * (1 - max(0, v - 0.55) ** 1.5 * 2.6) + np.array((0, 0, -0.10 * v + 0.10 * (2 * u - 1) ** 2 - 0.02))),
          6, 7, steel, both=True)
    land.block(2.7, 2.4, 0.3)

    # --- lumps of ice and little heaps where the penguins dig ---
    for x, z, r, h, k in ((-3.05, 1.00, 0.44, 0.55, 0), (-2.55, 1.62, 0.28, 0.28, 1), (2.75, -1.75, 0.30, 0.38, 1), (2.15, -1.35, 0.22, 0.2, 2)):
        p = land.at(x, z)
        o = blob("ice", (r, r * 0.92, h), (p[0], p[1], p[2] + h * 0.35), ices[k], rot=(0.15, 0.1, k + 0.4), around=6, rings=4)
        for q in o.data.polygons:
            q.use_smooth = False
        blob("ice_snow", (r * 0.72, r * 0.68, 0.11), (p[0], p[1], p[2] + h * 1.24), land.snow, around=10, rings=5)
        land.block(x, z, r)
    for i, (x, z) in enumerate(((-0.05, 1.35), (1.15, 2.05), (2.2, 1.1))):
        p = land.at(x, z)
        blob("heap", (0.40, 0.28, 0.19), (p[0] + 0.12, p[1] + 0.12, p[2]), land.snow, around=12, rings=6)
        blob("pit", (0.28, 0.19, 0.05), (p[0] - 0.12, p[1] - 0.14, p[2] + 0.02), ices[3], around=10, rings=4)
        if i != 1:  # something sticks out here already
            limb((p[0] + 0.10, p[1] + 0.15, p[2] + 0.08), (p[0] + 0.30, p[1] + 0.12, p[2] + 0.38), 0.045, bone)
        land.mark("dig%d" % i, x, z)
    # what they find
    find = [beam((-0.24, 0, 0), (0.24, 0, 0), 0.065, bone, 8)]
    for x in (-0.27, 0.27):
        for y in (-0.075, 0.075):
            find.append(blob("knob", (0.10, 0.095, 0.095), (x, 0, y), bone, around=10, rings=6))
    land.part("Bone", moved(find, 0, (0, 0.95, 0.2)), (0, 0.95, 0.2))

    for x, z, r in ((-2.0, -0.05, 0.95), (-1.3, -0.6, 0.7), (-0.3, -0.95, 0.95), (0.8, -0.95, 0.95), (1.7, -0.65, 0.45), (2.3, -0.3, 0.38), (2.7, 0.2, 0.3), (2.95, 0.75, 0.3)):
        land.block(x, z, r)
    for i, p in enumerate(back):
        land.points["back%d" % i] = [round(float(p[0]), 3), round(float(p[2]) + 0.06, 3), round(-float(p[1]), 3)]
    for i, p in enumerate(tail):
        land.points["tail%d" % i] = [round(float(p[0]), 3), round(float(p[2]) + 0.04, 3), round(-float(p[1]), 3)]
    land.mark("ladder", 3.45, -0.6)
    land.points["ladder_top"] = [2.15, 2.0, -2.0]
    land.finish(care=(-0.6, 2.7), tap=(-0.3, -0.7, 0.8, 2.9))
