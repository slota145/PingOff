"""Real penguin species: emperor, rockhopper, chick, gentoo (docs/references/penguins_1.jpg, penguins_2.jpg)."""
import math

import numpy as np
from mathutils import Matrix

from penguin_base import DEPTH, lay, oval, plain, smooth
from shapes import egg_point, material, rgb, tube

DARK = "#3b4250"
CREAM = "#faefd8"


# --- painting ---

def fluff(a, size, count=26):
    """Uneven little tufts for the edge of a colour."""
    return size * (0.6 * np.abs(np.sin(a * count / 2)) + 0.4 * np.abs(np.sin(a * count * 0.83 + 1.3)))


def brush(p, s, points, soft=0.03):
    """A stroke on both sides of the head through places (a, v, half width); the widths are in units of the head radius."""
    pts = np.array(points, float)
    t = np.linspace(0, len(pts) - 1, 60)
    path = np.stack([np.interp(t, range(len(pts)), pts[:, i]) for i in range(3)], axis=1)
    for _ in range(3):  # round the corners
        path[1:-1] = (path[:-2] + 2 * path[1:-1] + path[2:]) / 4
    line = egg_point(path[:, 0], path[:, 1], 1.0, 0.95, 0.08, s["head_full"], DEPTH)
    q = np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], axis=-1)
    best = np.full(p.shape[:2], -9.0)
    for i in range(len(line)):
        best = np.maximum(best, path[i, 2] - np.linalg.norm(q - line[i], axis=-1))
    return smooth(best, soft)


def suit(edge, tufts=0.03):
    """A dark back and a cream belly; edge = [(height v, angle of the edge)]."""
    def paint(p, a, v, s):
        c = plain(p, s["back"])
        side = np.interp(v, *zip(*edge)) - tufts * (v * 19 % 1.0) * (0.6 + 0.4 * np.sin(v * 40))
        c = lay(c, s["belly"], smooth(side - np.abs(a), 0.05) * smooth(v - 0.045, 0.03))
        return c * (1 - 0.10 * np.clip((0.30 - v) / 0.30, 0, 1))[..., None]
    return paint


def on_head(p, s):
    """Points of the body (in units of its radius) as points of the head: one stroke can run over both."""
    return (reshape(p * s["body"][0], s) + np.array((0, 0, 0.09 + s["body"][1] - s["head_z"]))) / s["head"]


# --- the shape: a neck and a tail pulled out of the egg of the body ---

def step(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def reshape(q, s):
    """Moves points of the body (metres): the neck reaches the sides and the back of the head, the tail grows out of the back."""
    r, h, _ = s["body"]
    q = np.array(q, float)
    x, y, z = q[..., 0], q[..., 1] / DEPTH, q[..., 2]
    a = np.abs(np.arctan2(x, -y))
    rad = np.hypot(x, y)
    neck, tip_y, tip_z = s["shape"]
    level = (z + 0.09 + h - s["head_z"]) / s["head"]  # 0 = the middle of the head
    want = s["head"] * 0.985 * (1 - step(level, -0.62, -0.05))
    gap = (want - rad) / 0.035
    push = 0.035 * np.log1p(np.exp(np.clip(gap, -30, 30))) * step(level, -2.8, -0.8) * step(a, 0.95, 1.9) * neck * (1 - step(level, -0.1, 0.2))
    k = 1 + push / np.maximum(rad, 1e-6)
    q[..., 0], q[..., 1] = q[..., 0] * k, q[..., 1] * k
    side = np.pi - a
    low = (z + h) / (2 * h)
    pull = np.exp(-(side / 0.34) ** 1.5) * np.where(low > 0.10, np.exp(-np.maximum(low - 0.10, 0) / 0.10), step(low, 0.0, 0.10))
    q[..., 1] += pull * (tip_y - 0.80 * r * DEPTH)
    q[..., 2] += pull * (tip_z - 0.09 - 0.20 * h) * (low > 0)
    return q


def finish(p):
    """Bends the body into its shape and turns the wings so that their broad side shows from the front."""
    mesh = p.parts["Body"].data
    points = reshape(np.array([v.co[:] for v in mesh.vertices]), p.s)
    for v, q in zip(mesh.vertices, points):
        v.co = q
    mesh.update()
    keys = [tuple(np.round(q, 5)) for q in points]
    total = {}
    for f in mesh.polygons:
        for i in f.vertices:
            total[keys[i]] = total.get(keys[i], 0) + np.array(f.normal) * f.area
    mesh.normals_split_custom_set_from_vertices([tuple(total[k] / max(np.linalg.norm(total[k]), 1e-9)) for k in keys])
    for side, tag in ((-1, "L"), (1, "R")):
        p.parts["Wing" + tag].data.transform(Matrix.Rotation(0.75 * side, 4, "Z"))


# --- emperor ---

emperor_suit = suit([(0.0, 0.9), (0.2, 1.25), (0.55, 1.20), (0.70, 1.02), (0.755, 0.98), (0.79, 1.25), (0.84, 1.55), (1.0, 1.8)], 0.0)


def emperor_ear(c, p, s):
    gold = lay(np.ones(p.shape) * rgb("#fff0c4"), "#ffd061", np.clip((p[..., 2] + 0.78) / 0.30, 0, 1))
    gold = lay(gold, "#f5a42a", np.clip((p[..., 2] + 0.40) / 0.36, 0, 1))
    return lay(c, gold, brush(p, s, [(1.60, 0.52, 0.25), (1.72, 0.42, 0.31), (1.66, 0.32, 0.27), (1.50, 0.23, 0.20), (1.15, 0.17, 0.14), (0.6, 0.10, 0.08), (0.0, 0.07, 0.08)]))


def emperor_body(p, a, v, s):
    c = emperor_ear(emperor_suit(p, a, v, s), on_head(p, s), s)
    light = smooth(1.05 - np.abs(a), 0.3) * smooth(c.max(axis=-1) - 0.62, 0.2)
    low = v + 0.055 * np.abs(a) ** 1.5  # the glow hangs down in the middle
    c = lay(c, "#ffdf83", light * np.clip((v - 0.055 * a * a - 0.575) / 0.12, 0, 1) ** 1.3)
    return lay(c, "#f7ab2f", light * np.clip((low - 0.10 * a * a - 0.69) / 0.08, 0, 1) * np.clip((1.15 - np.abs(a)) / 0.5, 0, 1))


def emperor_head(p, a, v, s):
    return emperor_ear(plain(p, s["back"]), p, s)


def bend(obj, start, length, drop):
    """Curves a beak down towards the tip."""
    for vert in obj.data.vertices:
        t = max(0.0, (start - vert.co.y) / length)
        vert.co.z -= drop * t * t


def emperor_dress(p):
    finish(p)
    length = p.s["beak"][1]
    start = p.at("Head", 0.0, p.s["beak_at"])[1]
    for o in p.on["Head"]:
        if o.name.startswith(("beak", "mouth")):
            bend(o, start, length, 0.030)
    bend(p.parts["Jaw"], 0.0, length, 0.030)


# --- rockhopper ---

def collar(p, a, reach, low):
    """The white line under the chin that climbs to the sides and ends in a point."""
    x = np.abs(a) / reach
    top = low + 0.34 * x ** 2 + fluff(a, 0.02)
    bottom = np.where(x > 0.55, low + 0.34 - 1.05 * (1 - x), -9.0)
    return smooth(top - p[..., 2], 0.03) * smooth(p[..., 2] - bottom, 0.03) * (x < 1)


def rockhopper_head(p, a, v, s):
    return lay(plain(p, s["back"]), s["belly"], collar(p, a, 1.35, COLLAR_LOW))


def feather(points, thick, mat, wide=1.5):
    """A soft, flat feather: thin at the root, round in the middle, thin at the end."""
    sizes = [thick * k for k in np.interp(np.linspace(0, 1, len(points)), (0, 0.45, 0.8, 1), (0.20, 1.0, 0.62, 0.14))]
    return tube("feather", points, sizes, mat, around=8, steps=4, wide=wide, up=(0, 1, 0))


def rockhopper_dress(p):
    finish(p)
    r = p.hr
    gold, shade = material("brow", "#f8d548", 0.75), material("brow_shade", "#e9b72f", 0.75)
    ink = material("crest", DARK)
    tips = [((1.38, 0.30, 0.98), gold), ((1.58, 0.45, 0.78), shade), ((1.62, 0.58, 0.54), gold), ((1.52, 0.60, 0.30), shade),
            ((1.36, 0.52, 0.10), gold), ((1.18, 0.36, 0.20), shade)]
    for side in (-1, 1):
        for i, (tip, mat) in enumerate(tips):
            k = i / (len(tips) - 1)
            skin = [p.at("Head", side * a, v, out) for a, v, out in
                    ((0.19, 0.570, 0.004), (0.42, 0.650 - 0.008 * k, 0.012), (0.72, 0.725 - 0.03 * k, 0.018), (1.02, 0.760 - 0.075 * k, 0.026))]
            end = np.array((side * tip[0], tip[1], tip[2])) * r
            middle = (skin[-1] + end) / 2 + np.array((0, 0, 0.09 * r))
            p.add("Head", feather(skin + [middle, end], 0.024, mat))
        for a, v, length, out in ((1.45, 0.80, 0.150, 1.0), (1.75, 0.83, 0.165, 0.85), (1.9, 0.76, 0.12, 1.1)):  # long ones behind the brows
            spike(p, ink, side * a, v, length, side * out)
    for a, v, length, lean in ((0, 0.90, 0.095, 0.0), (0.9, 0.88, 0.090, 0.35), (-0.9, 0.88, 0.090, -0.35), (1.5, 0.86, 0.105, 0.6), (-1.5, 0.86, 0.105, -0.6),
                               (3.14, 0.93, 0.15, 0.0), (2.3, 0.87, 0.16, 0.35), (-2.3, 0.87, 0.16, -0.35)):
        spike(p, ink, a, v, length, lean)


def spike(p, mat, a, v, length, lean, fat=1.0):
    """A dark feather of the crest: grows up and out, and is blown to the back."""
    root = p.at("Head", a, v, -0.025)
    way = np.array((lean, 0.45 + 0.35 * (abs(a) > 1.7), 1.0))
    way /= np.linalg.norm(way)
    points = [root, root + way * length * 0.55, root + way * length + np.array((0, 0.35, -0.02)) * length]
    p.add("Head", tube("spike", points, [0.026 * fat, 0.027 * fat, 0.005], mat, around=8, steps=5, wide=1.2, up=(0, 1, 0)))


# --- chick ---

def chick_body(p, a, v, s):
    c = plain(p, s["back"])
    edge = np.interp(v, (0, 0.25, 0.6, 0.8, 1), (0.85, 1.05, 0.98, 0.80, 0.7)) - 0.07 * np.abs(np.sin(v * 30))
    c = lay(c, s["belly"], smooth(edge - np.abs(a), 0.09))
    bib = v - 0.60 + fluff(a, 0.05, 22)  # the paler fluff on the chest
    c = lay(c, "#efe8df", smooth(bib, 0.05) * smooth(edge - np.abs(a), 0.09) * 0.8)
    return c * (1 - 0.12 * np.clip((0.35 - v) / 0.35, 0, 1))[..., None]


def chick_head(p, a, v, s):
    c = plain(p, s["cap"])
    a, z = np.abs(a), p[..., 2]  # ovals on the unrolled head, so that the face reaches the sides
    face = np.maximum(oval(a, z, 0.59, 0.12, 0.52, 0.52, 0.04), oval(a, z, 0.0, -0.40, 1.22, 0.44, 0.04))
    return lay(lay(c, s["face"], face), "#f6a99b", oval(a, z, 0.80, -0.31, 0.20, 0.10, 0.16) * face * 0.75)


def chick_dress(p):
    finish(p)
    down = material("cap", p.s["cap"])
    for a, length, lean in ((0.0, 0.105, 0.30), (-1.57, 0.092, -0.70), (1.57, 0.080, 1.1)):
        spike(p, down, a, 0.97, length, lean, 1.25)


# --- gentoo ---

def gentoo_head(p, a, v, s):
    return gentoo_band(lay(plain(p, s["back"]), s["belly"], collar(p, a, 1.5, COLLAR_LOW)), p, s)


def gentoo_band(c, p, s):
    return lay(c, s["belly"], brush(p, s, [(0.27, 0.60, 0.035), (0.36, 0.68, 0.07), (0.62, 0.745, 0.115), (1.05, 0.755, 0.145), (1.50, 0.68, 0.18), (1.78, 0.55, 0.20),
                                          (1.80, 0.40, 0.18), (1.60, 0.27, 0.15), (1.2, 0.17, 0.12), (0.7, 0.10, 0.08)]))


def gentoo_body(p, a, v, s):
    return gentoo_band(suit(COAT, 0.08)(p, a, v, s), on_head(p, s), s)


def rockhopper_body(p, a, v, s):
    q = on_head(p, s)
    return lay(suit(COAT, 0.08)(p, a, v, s), s["belly"], collar(q, a, 1.35, COLLAR_LOW) * (q[..., 2] > -1.0))


def gentoo_dress(p):
    finish(p)


COLLAR_LOW = -0.60
COAT = [(0.0, 0.9), (0.2, 1.12), (0.55, 1.10), (0.70, 0.95), (0.77, 0.80), (0.82, 1.15), (1.0, 1.3)]

# shape: how much neck, how far back the tip of the tail reaches and how high it is
SPECIES = {
    "emperor": dict(body=(0.43, 0.77, 0.24), full=0.95, head=0.295, head_z=1.65, back=DARK, belly=CREAM, light_arcs=True,
                    eye=0.042, eye_at=(0.58, 0.54), beak=(0.092, 0.28, 0.068), beak_at=0.43, beak_color="#444b59", jaw_color="#f0902c",
                    wing=0.80, wing_wide=0.150, wing_out=0.55, foot=1.15, shape=(1.0, 0.56, 0.16), tail_long=0,
                    paint_body=emperor_body, paint_head=emperor_head, dress=emperor_dress),
    "rockhopper": dict(body=(0.375, 0.50, 0.24), full=0.88, head=0.305, head_z=1.035, top=1.40, back=DARK, belly=CREAM, light_arcs=True,
                       eye=0.044, eye_at=(0.54, 0.525), iris="#5a2f22", beak=(0.100, 0.155, 0.086), beak_at=0.44, beak_color="#e2503a", jaw_color="#c93f30",
                       wing=0.58, shape=(0.8, 0.46, 0.155), wing_wide=0.130, wing_out=0.65, tail_long=0,
                       paint_body=rockhopper_body, paint_head=rockhopper_head, dress=rockhopper_dress),
    "chick": dict(body=(0.355, 0.335, 0.24), full=0.85, head=0.335, head_z=0.80, top=1.17, back="#9b9894", belly="#ddd2c5", under="#cfc3bc", cap="#46454a", face="#fdf7ea",
                  eye=0.054, eye_at=(0.50, 0.50), beak=(0.082, 0.120, 0.058), beak_at=0.42, beak_color="#57524f", jaw_color="#403b39",
                  wing=0.41, wing_wide=0.105, wing_out=0.85, foot=0.88, shape=(0.5, 0.43, 0.17), tail_long=0,
                  paint_body=chick_body, paint_head=chick_head, dress=chick_dress),
    "gentoo": dict(body=(0.39, 0.63, 0.24), full=0.92, head=0.285, head_z=1.33, back=DARK, belly=CREAM, light_arcs=True,
                   eye=0.041, eye_at=(0.56, 0.525), iris="#5a2f22", beak=(0.095, 0.24, 0.078), beak_at=0.435, beak_color="#ea5a3c", jaw_color="#d0452f",
                   wing=0.69, wing_wide=0.135, wing_out=0.58, foot=1.05, shape=(1.0, 0.52, 0.15), tail_long=0,
                   paint_body=gentoo_body, paint_head=gentoo_head, dress=gentoo_dress),
}
