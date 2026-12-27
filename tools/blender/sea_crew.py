"""The crews of the rival ships (docs/references/sea_rivals.jpg, sea_creatures.jpg): assets/models/sea/crew_{gull,walrus,crab,fox,bear}.glb. Metres, Z up, the
front is -Y (in the game +Z), standing on z = 0. Nodes: Body (origin on the floor) with Head, ArmL (+X, the animal's own left) and ArmR in it, their origins in the
joints. Arms hang down in rest, so rotation.x = -PI / 2 stretches them forward and about -2.6 lifts them up, for all five kinds.
Every animal is a function (quality) -> {node: (heap, joint)}; sea_creatures.py puts simpler ones into boats. Usage: tools/blender/build.sh "sea_crew.py [kind ...]" """
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from football_keepers import OUT, grow, onto, sticker  # noqa: E402,F401
from kart_soft import A, TAU, Heap, ball, cone, cut, dots, ell, lin, melt, mix, node, rope, skin, slope, turn  # noqa: E402,F401
from shapes import reset  # noqa: E402

INK, GOLD, RED, BLUE = "#1b1a22", "#f4b93a", "#d8323a", "#2f63b8"
WOOD, WOOD_DARK, ROPE = "#b9793f", "#7d4a26", "#d9b57c"


# --- helpers ---

def body(f, low, high, step, target, color, paints=(), q=1.0, clip=None):
    return skin(f, low, high, step / max(q, 0.5) ** 0.5, int(target * q), color, paints, clip)


def eyes(f, x, z, r, heap, q=1.0, white=False, iris=None, tall=1.15, front=0.75, squint=0.0):
    """Two shiny eyes on the skin f, as seen from the front. white: with a white ball round the pupil."""
    for s in (-1, 1):
        at = onto(f, [s * x], [z])[0]
        n = slope(f, at[None])[0]
        n = n * (1 - front) + A((0, -1.0, 0)) * front
        yaw = math.atan2(n[0], -n[1])

        def disc(cx, cz, k):
            return lambda p: np.where(p[:, 1] < 0, np.hypot(p[:, 0] - cx * r, (p[:, 2] - cz * r) / tall) - k * r, 1.0)
        c = -0.10 * s
        paints = [(disc(-0.28, 0.38, 0.30), "#ffffff")]
        if white:
            paints = ([(disc(c, 0, 0.74), iris)] if iris else []) + [(disc(c, 0, 0.55 if iris else 0.66), INK), (disc(c - 0.22, 0.32, 0.22), "#ffffff")]
        elif iris:
            paints = [(lambda p: np.where(p[:, 1] < 0, np.hypot(p[:, 0], p[:, 2] + 0.30 * r) - 0.62 * r, 1.0), iris), (disc(0, 0, 0.45), INK)] + paints
        around, rings = (10, 6 - bool(iris)) if q > 0.6 else (8, 4)
        b = ball((0, 0, 0), (r, r * 0.5, r * tall), "#ffffff" if white else INK, None, around, rings, paints)
        keep = b.v[b.t].mean(1)[:, 1] < 0.05 * r     # nobody sees the back of an eye
        b.t, b.c = b.t[keep], b.c[keep]
        heap.pieces(b.moved(at + A((0, 0.12 * r, 0)), turn(0, squint * s, yaw)))


def lines(f, points, heap, thick=0.012, color=INK, both=True, count=6):
    """Drawn on the skin: a mouth, brows. Points (x, z), seen from the front; both: also mirrored."""
    for s in (-1, 1) if both else (1,):
        p = onto(f, [s * a for a, _ in points], [b for _, b in points])
        heap.pieces(rope(p, [thick * 0.5, thick, thick, thick * 0.5], color, count, 4, (0, 0, 1)))


def band(g, center, tilt, thick, color, q=1.0, around=3):
    """A rope lying round the skin g: the rolled edge of a bandana, a belt."""
    ring = []
    side = A((0, math.cos(tilt), -math.sin(tilt)))
    for a in np.linspace(0, TAU, 13 if q > 0.6 else 9)[:-1]:
        d = A((math.cos(a), 0, 0)) + side * math.sin(a)
        lo, hi = 0.0, 1.2
        for _ in range(18):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if g((A(center) + d * mid)[None])[0] < 0 else (lo, mid)
        ring.append(A(center) + d * lo)
    ring = ring + ring[:2]
    return rope(ring, thick, color, len(ring), around, (0, 0.05, 1))


def scarf_cloth(f, center, tilt, color, box, heap, q=1.0, up=0.02, dotted=None, target=170):
    """A bandana round a head: the part of the skin above a plane through center, a little thicker. tilt > 0: the back hangs lower."""
    n = A((0, math.sin(tilt), math.cos(tilt)))
    up = up if q > 0.6 else up * 2.2
    g = grow(f, up)
    clip = lambda p: -((p - A(center)) @ n)  # noqa: E731
    heap.pieces(body(g, box[0], box[1], 0.045, target, color, [], q, clip), field=None)
    if dotted and q > 0.6:
        heap.set(dots(g, dotted, "#ffffff", 0.004, 6))
    heap.pieces(band(g, center, tilt, 0.022, color, q))     # its rolled edge


def knot(at, color, heap, size=0.1, way=(0.9, 0.5, -0.4), spread=0.9):
    """The knot of a bandana with its two ends."""
    at, d = A(at, float), A(way, float) / np.linalg.norm(way)
    heap.pieces(ball(at, (size * 0.42,) * 3, color, None, 5, 3))
    side = np.cross(d, (0, 1.0, 0.2))
    side /= np.linalg.norm(side)
    for s in (-1, 1):
        e = d + side * s * spread * 0.5
        e /= np.linalg.norm(e)
        w = np.cross(e, (0, 1.0, 0)) * size * 0.75
        v = [at, at + e * size * 1.3 + w, at + e * size * 2.3, at + e * size * 1.5 - w, at + e * size * 1.1 + A((0, -0.35 * size, 0))]
        heap.faces(v, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], [color] * 5, "paint_both")


def hat(size=1.0, color="#34343f", edge=GOLD, q=1.0, sign="skull"):
    """A captain's hat round (0, 0, 0) = the middle of its hole, for a head of radius 1 * size; wide to the sides, turned up in front with a notch."""
    h = Heap()
    n = 28 if q > 0.6 else 16
    rows = [[], [], [], []]
    for i in range(n):
        a = TAU * i / n
        x, y = math.sin(a), -math.cos(a)      # a = 0: front
        wide = abs(x)
        up = (1 - wide ** 2.2)
        notch = math.exp(-((a if a < math.pi else a - TAU) / 0.26) ** 2)
        top = 0.12 + 0.95 * up * (1.0 if y < 0 else 0.9) - 0.42 * notch + 0.10 * math.exp(-((abs(math.sin(a / 2)) * 2 - 0.55) / 0.2) ** 2)
        out = 1.08 + 0.80 * wide ** 2.6
        rows[0].append((x * 0.92, y * 0.92, 0.02))
        rows[1].append((x * (1.05 + 0.35 * wide ** 2), y * 1.10, -0.10 + 0.18 * up - 0.10 * wide ** 3))
        rows[2].append((x * out, y * (1.24 + 0.06 * up), (0.55 * top + 0.1) - 0.28 * wide ** 3))
        rows[3].append((x * out * 1.02, y * (1.22 + 0.10 * up), top - 0.10 * wide ** 3))
    v = A(sum(rows, []))
    f = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(3) for i in range(n)]
    c = A([lin(color) * (0.72 if k == 0 else 0.9 if k == 1 else 1.0) for k in range(4) for _ in range(n)])
    h.faces(v, f, c, "paint_both", shade=0.4)
    h.pieces(ball((0, 0.02, 0.10), (0.97, 0.97, 0.92), color, None, 12 if q > 0.6 else 8, 6 if q > 0.6 else 4))
    rim = rows[3] + rows[3][:2]
    h.pieces(rope(rim, 0.075, edge, len(rim), 5 if q > 0.6 else 4, (0.3, 0.2, 1)))
    if sign == "skull" and q > 0.6:       # a fish bone, nothing scary
        y = -1.31
        h.pieces(rope([(-0.26, y - 0.02, 0.30), (0.24, y - 0.02, 0.30)], 0.035, GOLD, 3, 4, (0, 0, 1)), ball((-0.33, y, 0.30), (0.12, 0.04, 0.10), GOLD, None, 7, 4))
        for x, r in ((-0.10, 0.13), (0.03, 0.11), (0.15, 0.08)):
            h.pieces(rope([(x, y - 0.02, 0.30 - r), (x, y - 0.02, 0.30 + r)], 0.028, GOLD, 3, 4, (1, 0, 0)))
        h.faces([(0.20, y - 0.02, 0.30), (0.37, y - 0.02, 0.44), (0.33, y - 0.02, 0.30), (0.37, y - 0.02, 0.16)], [(0, 2, 1), (0, 3, 2)], [GOLD] * 4, "paint_both")
    elif sign == "buckle":
        w, y = 0.26, -1.36
        h.pieces(rope([(-w * 0.4, y, -0.02), (w, y, -0.02), (w, y - 0.03, 0.44), (-w, y - 0.03, 0.44), (-w, y, -0.02), (w * 0.4, y, -0.02)], 0.06, edge, 6, 4, (0, 1, 0.01)))
        h.faces([(-w, y + 0.03, 0.0), (w, y + 0.03, 0.0), (w, y, 0.42), (-w, y, 0.42)], [(0, 1, 2, 3)], ["#5a3620"] * 4, "paint_both")
    out = Heap()
    return out.set(h, size=size)


def moved(heap, by, rot=None):
    out = Heap()
    for kind, parts in heap.parts.items():
        for v, t, n, c in parts:
            v = v + A(by, float)
            out.put(kind, v if rot is None else v @ rot.T, t, n if rot is None else n @ rot.T, c)
    return out


def mirrored(heap):
    """The same on the other side (x -> -x)."""
    out = Heap()
    for kind, parts in heap.parts.items():
        for v, t, n, c in parts:
            out.put(kind, v * (-1, 1, 1), t[:, ::-1], n[:, ::-1] * (-1, 1, 1), c[:, ::-1])
    return out


def joined(parts, poses=None):
    """All nodes of an animal as one heap. poses: {node: rotation matrix round its joint}."""
    out = Heap()
    for name, (heap, joint) in parts.items():
        rot = (poses or {}).get(name)
        for kind, one in heap.parts.items():
            for v, t, n, c in one:
                if rot is not None:
                    v, n = (v - A(joint)) @ rot.T + A(joint), n @ rot.T
                out.put(kind, v, t, n, c)
    return out


def nodes(parts, size=1.0, tree=True):
    """The nodes of a model; places in Blender axes. tree: all others hang in the first one."""
    first, base = None, None
    for name, (heap, joint) in parts.items():
        own = A(joint, float) * size
        one = Heap().set(moved(heap, -A(joint, float)), size=size)
        at = own if first is None or not tree else own - base
        obj = node(name, one, (at[0], at[2], -at[1]), first if tree else None)
        if first is None:
            first, base = obj, own


def save(name):
    path = os.path.join(OUT, "sea", name + ".glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_yup=True, export_apply=False, export_animations=False)
    print("model sea/%s: %d triangles" % (name, sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH")))


# --- the kinds ---

def gull(q=1.0, cloth=RED, dotted=False, patch=False, laugh=True):
    white, grey, tip, beak = "#fbfbfd", "#a9b4c4", "#454d5c", "#ffb021"
    f = melt(0.10, ell((0, 0.02, 0.50), (0.295, 0.33, 0.33)), cone((0, -0.02, 0.60), (0, -0.07, 0.86), 0.20, 0.15), ell((0, 0.34, 0.42), (0.17, 0.22, 0.10), turn(rx=-0.35)))
    one = Heap()
    back = lambda p: 0.10 - p[:, 1] + 0.25 * np.abs(p[:, 2] - 0.45) + 0.9 * np.maximum(p[:, 2] - 0.72, 0)  # noqa: E731
    one.pieces(body(f, (-0.4, -0.45, 0.1), (0.4, 0.7, 1.05), 0.05, 270, white, [(back, grey), (lambda p: 0.44 - p[:, 1], tip)], q), field=f)
    for s in (-1, 1) if q > 0.4 else ():
        one.pieces(rope([(s * 0.13, 0.0, 0.24), (s * 0.13, -0.01, 0.03)], 0.028, beak, 2, 4, (1, 0, 0)))
        x = s * 0.14
        v = [(x, 0.07, 0.015), (x - 0.10, -0.16, 0.012), (x - 0.04, -0.13, 0.012), (x, -0.21, 0.012), (x + 0.04, -0.13, 0.012), (x + 0.10, -0.16, 0.012), (x, -0.02, 0.065)]
        one.faces(v, [(6, i, i + 1) for i in range(5)] + [(6, 5, 0)], [beak] * 7, "paint_both")
    neck = (0, -0.06, 0.84)
    g = melt(0.06, ell((0, -0.08, 1.02), (0.215, 0.225, 0.205)), cone((0, -0.05, 0.80), (0, -0.07, 0.95), 0.145, 0.16))
    two = Heap().pieces(body(g, (-0.3, -0.4, 0.6), (0.3, 0.25, 1.3), 0.045, 170, white, [], q), field=g)
    # beak: long above with a bent tip, open below
    two.pieces(rope([(0, -0.24, 1.00), (0, -0.36, 1.005), (0, -0.47, 0.975), (0, -0.515, 0.90)], [0.085, 0.066, 0.045, 0.012], beak, 6 if q > 0.6 else 4, 7 if q > 0.6 else 5))
    low = 0.14 if laugh else 0.03
    two.pieces(rope([(0, -0.23, 0.945), (0, -0.33, 0.945 - low * 0.75), (0, -0.42, 0.93 - low * 0.8)], [0.075, 0.052, 0.012], "#f59a17", 4, 6))
    if laugh:
        two.pieces(ball((0, -0.29, 0.935), (0.052, 0.085, 0.04), "#c8404a", None, 6, 4))
    eyes(g, 0.108, 1.045, 0.056, two, q, tall=1.25)
    box = ((-0.35, -0.45, 0.95), (0.35, 0.3, 1.35))
    marks = [(0.0, -0.25, 1.20, 0.028), (0.12, -0.18, 1.19, 0.028), (-0.12, -0.18, 1.19, 0.028), (0.06, -0.1, 1.25, 0.028), (-0.07, -0.08, 1.25, 0.028), (0.18, -0.04, 1.15, 0.028), (-0.18, -0.04, 1.15, 0.028)] if dotted else None
    scarf_cloth(g, (0, -0.08, 1.10), 0.22, cloth, box, two, q, dotted=marks, target=80)
    knot((0.20, 0.04, 1.07), cloth, two, 0.085, (0.8, 0.5, -0.3))
    if patch:
        at = onto(g, [0.105], [1.05])[0]
        two.pieces(ball(at, (0.07, 0.03, 0.065), "#22222a", turn(rz=0.35), 9, 4))
    wing_at = (0.245, 0.0, 0.70)
    w = melt(0.05, ell((0.30, 0.05, 0.53), (0.07, 0.16, 0.24), turn(rx=0.25, ry=-0.12)), *[ell((0.325, 0.07 + 0.085 * k, 0.29 + 0.045 * abs(k - 0.3)), (0.045, 0.052, 0.13), turn(rx=0.32 * k + 0.2)) for k in (-1, 0, 1)])
    left = Heap().pieces(body(w, (0.15, -0.2, 0.1), (0.45, 0.4, 0.85), 0.035, 170, grey, [(lambda p: p[:, 2] - 0.365, tip)], q), field=w)
    return {"Body": (one, (0, 0, 0)), "Head": (two, neck), "ArmL": (left, wing_at), "ArmR": (mirrored(left), (-wing_at[0], *wing_at[1:]))}


def walrus(q=1.0, cloth=RED, captain=False):
    skin_, light, puff = "#a87355", "#c0906e", "#e3bf9b"
    f = melt(0.18, ell((0, 0.05, 0.40), (0.57, 0.55, 0.60)), cone((0, 0.02, 0.75), (0, -0.05, 1.20), 0.42, 0.28), ell((0, 0.52, 0.20), (0.30, 0.42, 0.18)))
    f = cut(0.04, f, lambda p: -p[:, 2])
    belly = lambda p: np.maximum(np.hypot(p[:, 0] / 0.36, (p[:, 2] - 0.42) / 0.46) - 1, p[:, 1] + 0.1)  # noqa: E731
    one = Heap().pieces(body(f, (-0.7, -0.6, -0.06), (0.7, 1.05, 1.5), 0.08, 235, skin_, [(belly, light)], q), field=f)
    for s in (-1, 1):  # feet and tail
        one.pieces(ball((s * 0.27, -0.50, 0.06), (0.17, 0.22, 0.075), skin_, turn(rz=0.35 * s), 8, 4))
        one.pieces(ball((s * 0.17, 1.02, 0.12), (0.12, 0.22, 0.05), skin_, turn(rx=0.3, rz=-0.6 * s), 8, 4))
    # the red scarf
    ring = [(0.385 * math.sin(a), 0.0 - 0.375 * math.cos(a), 1.06 + 0.05 * math.cos(a) * -1) for a in np.linspace(0, TAU, 13)[:-1]]
    one.pieces(rope(ring + ring[:2], [0.075] * 3, cloth, 14, 4, (0, 0.05, 1)))
    one.faces([(-0.30, -0.33, 1.06), (0.30, -0.33, 1.06), (0.0, -0.56, 0.68), (0, -0.55, 0.92)], [(0, 3, 1), (0, 2, 3), (3, 2, 1)], [cloth] * 4, "paint_both")
    if captain:
        knot((0.34, 0.16, 1.05), cloth, one, 0.14, (1, 0.5, -0.1))
    neck = (0, -0.02, 1.14)
    g = melt(0.10, ell((0, -0.06, 1.40), (0.335, 0.325, 0.32)), cone((0, -0.02, 1.10), (0, -0.05, 1.3), 0.29, 0.31))
    muzzle = melt(0.05, ell((0.105, -0.34, 1.30), (0.155, 0.13, 0.125)), ell((-0.105, -0.34, 1.30), (0.155, 0.13, 0.125)))
    both = melt(0.05, g, muzzle)
    two = Heap().pieces(body(g, (-0.45, -0.5, 0.8), (0.45, 0.35, 1.8), 0.06, 160, skin_, [], q), field=both)
    two.pieces(body(muzzle, (-0.3, -0.52, 1.1), (0.3, -0.15, 1.5), 0.045, 130, puff, [], q), field=both)
    two.pieces(ball((0, -0.475, 1.395), (0.068, 0.045, 0.05), "#3a2a2a", None, 8, 5))
    for s in (-1, 1):
        two.pieces(rope([(s * 0.10, -0.40, 1.24), (s * 0.105, -0.43, 1.08), (s * 0.095, -0.42, 0.96)], [0.045, 0.038, 0.010], "#fff6e2", 4 if q > 0.6 else 3, 6 if q > 0.6 else 5))
    two.pieces(ball((0, -0.36, 1.20), (0.07, 0.07, 0.05), "#8a4038", None, 6, 4))
    if q > 0.6:
        for s in (-1, 1):
            for x, z in ((0.10, 1.34), (0.16, 1.31), (0.12, 1.27)):
                two.set(dots(muzzle, [(s * x, -0.5, z, 0.012)], "#8d6a50", 0.003, 4))
    eyes(g, 0.150, 1.475, 0.062, two, q, tall=1.15)
    lines(g, [(0.10, 1.575), (0.15, 1.59), (0.20, 1.57)] if not captain else [(0.07, 1.555), (0.14, 1.59), (0.215, 1.63)], two, 0.026 if captain else 0.018, "#6f4632", count=4)
    if captain:
        two.set(moved(hat(0.30, q=q), (0, 0, 0)), (0, 1.625, -0.02))
    else:
        scarf_cloth(g, (0, -0.06, 1.545), 0.20, cloth, ((-0.5, -0.5, 1.3), (0.5, 0.5, 1.85)), two, q, target=90)
        knot((0.29, 0.10, 1.50), cloth, two, 0.12, (0.8, 0.5, -0.3))
    arm_at = (0.40, -0.06, 0.92)
    w = melt(0.08, cone((0.40, -0.06, 0.90), (0.58, -0.14, 0.50), 0.13, 0.115), ell((0.61, -0.19, 0.36), (0.10, 0.15, 0.19), turn(ry=-0.15)))
    left = Heap().pieces(body(w, (0.2, -0.45, 0.1), (0.8, 0.2, 1.1), 0.05, 100, skin_, [], q), field=w)
    return {"Body": (one, (0, 0, 0)), "Head": (two, neck), "ArmL": (left, arm_at), "ArmR": (mirrored(left), (-arm_at[0], *arm_at[1:]))}


def crab(q=1.0, cloth="#2b4a8c"):
    red, dark, belly = "#ea4b2c", "#c2321d", "#ffc48c"
    f = melt(0.10, ell((0, 0, 0.50), (0.50, 0.36, 0.27)), ell((0, -0.05, 0.58), (0.40, 0.30, 0.23)))
    low = lambda p: p[:, 2] - 0.43 - 0.35 * np.abs(p[:, 0]) + 0.5 * np.maximum(p[:, 1] + 0.05, 0)  # noqa: E731
    one = Heap().pieces(body(f, (-0.6, -0.5, 0.15), (0.6, 0.5, 0.95), 0.055, 230, red, [(low, belly)], q), field=f,
                        soft=[((s * 0.28, -0.32, 0.55), (0.08, 0.1, 0.06), "#ff8d78") for s in (-1, 1)])
    # a laughing mouth
    grin = lambda x, z: np.maximum(np.hypot(x / 0.17, (z - 0.575) / 0.14) - 1, (z - 0.555 - 1.1 * x * x) * 6)  # noqa: E731
    one.pieces(sticker(f, grin, (-0.2, 0.2, 0.42, 0.62), 0.05, [(None, "#8e1f26"), (lambda x, z: np.hypot(x / 0.11, (z - 0.44) / 0.055) - 1, "#ff8d8d")], 0.008))
    if q > 0.6:
        one.set(dots(f, [(0.27, -0.1, 0.78, 0.045), (0.36, 0.04, 0.70, 0.035), (-0.30, -0.08, 0.77, 0.045), (-0.20, 0.10, 0.82, 0.05), (0.2, 0.14, 0.80, 0.04), (-0.38, 0.06, 0.68, 0.035)], "#ff8a5c", 0.004, 6))
    for s in (-1, 1):
        for k, y in enumerate((-0.14, 0.05, 0.22)):
            one.pieces(rope([(s * 0.38, y, 0.44), (s * 0.62, y * 1.5, 0.46), (s * 0.70, y * 1.9, 0.20), (s * 0.66, y * 2.1, 0.0)], [0.06, 0.055, 0.045, 0.012], red if k % 2 == 0 else dark, 4, 4, (0, 1, 0)))
    neck = (0, -0.05, 0.74)
    two = Heap()
    for s in (-1, 1):
        two.pieces(rope([(s * 0.13, -0.14, 0.70), (s * 0.15, -0.16, 0.95)], [0.055, 0.05], red, 2, 6, (0, 1, 0)))
        ball_f = ell((s * 0.155, -0.165, 1.02), (0.112, 0.105, 0.125))
        two.pieces(ball((s * 0.155, -0.15, 1.025), (0.125, 0.105, 0.135), red, None, 10 if q > 0.6 else 7, 6 if q > 0.6 else 4))
        e = Heap()
        eyes(ball_f, 0.155, 1.02, 0.093, e, q, True, tall=1.12, front=1.0)
        for kind, parts in e.parts.items():
            two.parts.setdefault(kind, []).append(parts[0 if s < 0 else 1])
    top = ell((0, -0.02, 0.62), (0.38, 0.31, 0.29))
    scarf_cloth(top, (0, 0.0, 0.775), 0.22, cloth, ((-0.5, -0.5, 0.5), (0.5, 0.5, 1.0)), two, q, target=80, dotted=[(0.0, -0.1, 0.9, 0.03), (0.15, 0.0, 0.86, 0.03), (-0.15, 0.0, 0.86, 0.03), (0.05, 0.12, 0.86, 0.03)])
    knot((0.25, 0.14, 0.78), cloth, two, 0.11, (0.7, 0.6, 0.1))
    arm_at = (0.42, -0.14, 0.58)
    left = Heap().pieces(rope([arm_at, (0.62, -0.20, 0.54), (0.68, -0.22, 0.40)], [0.075, 0.07, 0.065], red, 5, 6, (0, 1, 0)))
    claw_ = melt(0.04, ell((0.68, -0.22, 0.27), (0.13, 0.095, 0.15)), cone((0.75, -0.22, 0.20), (0.74, -0.22, 0.0), 0.085, 0.022), cone((0.59, -0.22, 0.17), (0.655, -0.22, 0.03), 0.05, 0.016))
    left.pieces(body(claw_, (0.45, -0.4, -0.06), (0.95, -0.05, 0.5), 0.036, 120, red, [(lambda p: p[:, 2] - 0.10, "#ffb08a")], q), field=claw_)
    return {"Body": (one, (0, 0, 0)), "Head": (two, neck), "ArmL": (left, arm_at), "ArmR": (mirrored(left), (-arm_at[0], *arm_at[1:]))}


def fox(q=1.0, cloth=RED):
    white, shade, coat, lining = "#fdfdff", "#dfe3f0", "#3c4a86", "#8a2f4e"
    f = melt(0.12, ell((0, 0.02, 0.46), (0.255, 0.23, 0.27)), cone((0, 0, 0.55), (0, -0.01, 0.85), 0.21, 0.15), *[cone((s * 0.12, 0, 0.30), (s * 0.13, -0.02, 0.08), 0.12, 0.085) for s in (-1, 1)],
             *[ell((s * 0.13, -0.08, 0.055), (0.095, 0.15, 0.06)) for s in (-1, 1)])
    vest = lambda p: np.maximum.reduce([0.36 - p[:, 2], p[:, 2] - 0.86, np.where(p[:, 1] < 0, 0.085 - np.abs(p[:, 0]) - 0.10 * (p[:, 2] - 0.5), -1.0)])  # noqa: E731
    one = Heap().pieces(body(f, (-0.35, -0.35, -0.02), (0.35, 0.35, 1.05), 0.045, 240, white, [(vest, coat)], q), field=f)
    one.pieces(band(f, (0, 0, 0.40), 0, 0.034, "#8b5530", q))
    one.pieces(rope([(-0.05, -0.285, 0.36), (0.05, -0.285, 0.36), (0.05, -0.285, 0.45), (-0.05, -0.285, 0.45), (-0.05, -0.285, 0.36), (0.05, -0.285, 0.36)], 0.013, GOLD, 6, 4, (0, 1, 0.01)))
    # a bushy tail
    tail = melt(0.10, cone((0.0, 0.20, 0.30), (0.14, 0.50, 0.40), 0.07, 0.17), ell((0.20, 0.60, 0.60), (0.18, 0.18, 0.27), turn(rx=0.1)), cone((0.2, 0.60, 0.7), (0.17, 0.50, 0.98), 0.13, 0.02))
    one.pieces(body(tail, (-0.2, 0.0, 0.1), (0.55, 0.95, 1.1), 0.06, 110, white, [], q), field=tail, soft=[((0.19, 0.55, 0.95), (0.18, 0.18, 0.14), "#c3cdea")])
    # the cape
    v, c = [], []
    for k, (z, r, out) in enumerate(((0.88, 0.17, 0.0), (0.66, 0.29, 0.04), (0.42, 0.35, 0.10), (0.20, 0.40, 0.14))):
        for i in range(7):
            a = math.radians(-105 + 35 * i)
            v.append((r * math.sin(a) * 1.05, r * math.cos(a) * 0.85 + out * math.cos(a), z + 0.03 * (k == 3) * (-1) ** i))
            c.append(lin(coat if k < 3 else GOLD))
    one.faces(v, [(k * 7 + i, (k + 1) * 7 + i, (k + 1) * 7 + i + 1, k * 7 + i + 1) for k in range(3) for i in range(6)], A(c), "paint_both", shade=0.3)
    ring = [(0.165 * math.sin(a), -0.01 - 0.165 * math.cos(a), 0.86) for a in np.linspace(0, TAU, 9)[:-1]]
    one.pieces(rope(ring + ring[:2], 0.045, lining, 10, 4, (0, 0.05, 1)))
    neck = (0, -0.02, 0.90)
    head = melt(0.10, ell((0, -0.03, 1.10), (0.265, 0.235, 0.225)), ell((0, -0.24, 1.035), (0.115, 0.15, 0.085)), *[ell((s * 0.17, -0.09, 1.03), (0.12, 0.13, 0.11)) for s in (-1, 1)])
    ears = [cone((s * 0.145, 0.0, 1.25), (s * 0.205, 0.02, 1.50), 0.095, 0.018) for s in (-1, 1)]
    g = melt(0.04, head, *ears)
    two = Heap().pieces(body(g, (-0.4, -0.45, 0.8), (0.4, 0.3, 1.6), 0.045, 300, white, [], q), field=g, soft=[((s * 0.19, -0.21, 1.03), (0.05, 0.08, 0.04), "#ffb9bf") for s in (-1, 1)])
    for s in (-1, 1):
        ear = onto(g, [s * 0.115, s * 0.200, s * 0.198], [1.29, 1.285, 1.43]) + (0, -0.012, 0)
        two.faces(ear, [(0, 1, 2)], ["#f2b0bd"] * 3, "paint_both")
    two.pieces(ball((0, -0.392, 1.06), (0.04, 0.03, 0.03), INK, None, 7, 4))
    lines(g, [(0.0, 1.005), (0.045, 0.99), (0.085, 1.005)], two, 0.009, "#584a5c", count=4)
    eyes(g, 0.108, 1.13, 0.060, two, q, iris="#4f9df0", tall=1.25)
    lines(g, [(0.07, 1.215), (0.115, 1.23), (0.155, 1.21)], two, 0.009, "#8b90a8", count=3)
    scarf_cloth(head, (0, -0.03, 1.215), 0.20, cloth, ((-0.4, -0.4, 1.0), (0.4, 0.4, 1.45)), two, q, 0.032, target=80)
    knot((0.20, 0.10, 1.20), cloth, two, 0.09, (0.8, 0.5, -0.3))
    arm_at = (0.185, -0.01, 0.78)
    w = melt(0.04, cone(arm_at, (0.31, -0.05, 0.50), 0.075, 0.068), ell((0.33, -0.065, 0.42), (0.075, 0.085, 0.085)))
    left = Heap().pieces(body(w, (0.05, -0.25, 0.25), (0.5, 0.15, 0.95), 0.04, 90, white, [(lambda p: 0.50 - p[:, 2], coat), (lambda p: np.abs(p[:, 2] - 0.51) - 0.022, GOLD)], q), field=w)
    return {"Body": (one, (0, 0, 0)), "Head": (two, neck), "ArmL": (left, arm_at), "ArmR": (mirrored(left), (-arm_at[0], *arm_at[1:]))}


def bear(q=1.0, cloth="#3b7fd4"):
    white, vest_ = "#fbfaf6", "#3f78c4"
    f = melt(0.14, ell((0, 0.02, 0.62), (0.47, 0.42, 0.46)), ell((0, 0, 0.98), (0.35, 0.30, 0.26)), *[cone((s * 0.21, 0, 0.32), (s * 0.24, -0.02, 0.14), 0.19, 0.155) for s in (-1, 1)],
             *[ell((s * 0.24, -0.10, 0.09), (0.17, 0.23, 0.10)) for s in (-1, 1)], ell((0, 0.44, 0.50), (0.10, 0.10, 0.10)))
    f = cut(0.03, f, lambda p: -p[:, 2])
    vest = lambda p: np.maximum.reduce([0.50 - p[:, 2], p[:, 2] - 1.12, np.where(p[:, 1] < 0, 0.17 - np.abs(p[:, 0]) - 0.12 * np.abs(p[:, 2] - 0.7), -1.0)])  # noqa: E731
    one = Heap().pieces(body(f, (-0.6, -0.55, -0.05), (0.6, 0.65, 1.3), 0.07, 380, white, [(vest, vest_)], q), field=f)
    one.pieces(band(f, (0, 0, 0.48), 0, 0.05, "#8b5530", q))
    w = 0.075
    y = -0.45
    one.pieces(rope([(-w, y, 0.41), (w, y, 0.41), (w, y, 0.54), (-w, y, 0.54), (-w, y, 0.41), (w, y, 0.41)], 0.018, GOLD, 6, 4, (0, 1, 0.01)))
    neck = (0, -0.02, 1.14)
    head = melt(0.10, ell((0, -0.03, 1.40), (0.335, 0.30, 0.30)), ell((0, -0.29, 1.325), (0.165, 0.15, 0.125)))
    ears = [ell((s * 0.27, 0.02, 1.635), (0.10, 0.065, 0.10)) for s in (-1, 1)]
    g = melt(0.05, head, *ears)
    inner = lambda p: np.where((p[:, 1] < 0) & (p[:, 2] > 1.62), np.hypot(np.abs(p[:, 0]) - 0.275, p[:, 2] - 1.65) - 0.055, 1.0)  # noqa: E731
    two = Heap().pieces(body(g, (-0.5, -0.55, 1.0), (0.5, 0.4, 1.85), 0.055, 300, white, [(inner, "#e8c9bd")], q), field=g, soft=[((s * 0.235, -0.25, 1.32), (0.06, 0.1, 0.05), "#ffc3bd") for s in (-1, 1)])
    two.pieces(ball((0, -0.43, 1.375), (0.065, 0.045, 0.047), INK, None, 8, 5))
    lines(g, [(0.0, 1.265), (0.06, 1.245), (0.115, 1.275)], two, 0.012, "#5a4a4a", count=4)
    eyes(g, 0.125, 1.45, 0.058, two, q, tall=1.2)
    lines(g, [(0.085, 1.545), (0.13, 1.56), (0.175, 1.54)], two, 0.012, "#a59c94", count=3)
    scarf_cloth(head, (0, -0.03, 1.545), 0.22, cloth, ((-0.5, -0.5, 1.3), (0.5, 0.5, 1.85)), two, q, 0.036, target=80)
    knot((0.27, 0.11, 1.52), cloth, two, 0.12, (0.8, 0.5, -0.3))
    arm_at = (0.33, -0.02, 1.05)
    w = melt(0.06, cone(arm_at, (0.53, -0.09, 0.68), 0.125, 0.115), ell((0.56, -0.12, 0.56), (0.125, 0.14, 0.135)))
    left = Heap().pieces(body(w, (0.1, -0.4, 0.3), (0.85, 0.2, 1.3), 0.05, 110, white, [(lambda p: 0.90 - p[:, 2] - 0.4 * (p[:, 0] - 0.4), vest_)], q), field=w)
    return {"Body": (one, (0, 0, 0)), "Head": (two, neck), "ArmL": (left, arm_at), "ArmR": (mirrored(left), (-arm_at[0], *arm_at[1:]))}


KINDS = {f.__name__: f for f in (gull, walrus, crab, fox, bear)}

if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for one in names or KINDS:
        reset()
        nodes(KINDS[one]())
        save("crew_" + one)
