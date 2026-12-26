"""gold and lava (docs/references/penguins_8.jpg), robot and watermelon (penguins_10.jpg), bottle (penguin_bottle.jpg)."""
import math

import bpy
import numpy as np
from mathutils import Matrix

from penguin_base import lay, oval, plain, smooth
from shapes import blob, egg_point, egg_radius, join, linear, material, painted, parent, sheet, tube
from species.special import box, button, ribbon, set_uv, turned

FRONT = 7 / 20  # the front of a part that focus() paints sharper


# --- helpers ---

def spot(p, part, x, z):
    """The angle and height v of the place on the skin that is seen at (x, z) metres from the front."""
    shape = p.body_shape if part == "Body" else p.head_shape
    t = math.acos(max(-1.0, min(1.0, -z / shape[1])))
    return math.asin(max(-1.0, min(1.0, x / max(egg_radius(t, shape[0], shape[2], shape[3]), 1e-6)))), t / math.pi


def shining(mat, color, power):
    """Glows by itself."""
    node = mat.node_tree.nodes["Principled BSDF"]
    node.inputs["Emission Color"].default_value = (*linear(color), 1.0)
    node.inputs["Emission Strength"].default_value = power
    return mat


def skin(p, part, paint, rough=0.7, glow=0.0, share=0.5):
    """Another picture for the body or the head: its front gets a bigger share of it (0.35 = the same everywhere).
    paint(q, a, v) -> colours; with glow > 0 -> (colours, what glows)."""
    obj, name = p.parts[part], part.lower()
    shape = p.body_shape if part == "Body" else p.head_shape
    obj.data.materials.clear()
    bpy.data.materials.remove(bpy.data.materials[name])
    bpy.data.images.remove(bpy.data.images[name])
    done = []

    def picture(a, v):
        t = np.abs(a) / math.pi
        a = np.sign(a) * math.pi * np.where(t < share, t / share * FRONT, FRONT + (t - share) / (1 - share) * (1 - FRONT))
        done.append(paint(egg_point(a, v, *shape) / shape[0], a, v))
        return done[-1][0] if glow else done[-1]
    mat = painted(name, picture)
    node = mat.node_tree.nodes["Principled BSDF"]
    node.inputs["Roughness"].default_value = rough
    if glow:
        painted(name + "_glow", lambda a, v: done[-1][1])
        image = mat.node_tree.nodes.new("ShaderNodeTexImage")
        image.image = bpy.data.images[name + "_glow"]
        mat.node_tree.links.new(image.outputs["Color"], node.inputs["Emission Color"])
        node.inputs["Emission Strength"].default_value = glow
    obj.data.materials.append(mat)
    for loop in obj.data.uv_layers[0].data:
        t = abs(loop.uv[0] * 2 - 1)
        t = t / FRONT * share if t < FRONT + 1e-6 else share + (t - FRONT) / (1 - FRONT) * (1 - share)
        loop.uv[0] = 0.5 + math.copysign(t, loop.uv[0] - 0.5) / 2


def wing_skin(p, paint, rough=0.7, glow=0.0):
    """A picture on the outer side of both wings, seen from the side: paint(y, z) in metres (y = to the back, the wing hangs along -z)."""
    done = []

    def picture(a, v):
        done.append(paint((a / (2 * math.pi)) * 0.5 + 0.03, v * 0.8 - 0.7))
        return done[-1][0] if glow else done[-1]
    mat = painted("wing", picture, 256)
    node = mat.node_tree.nodes["Principled BSDF"]
    node.inputs["Roughness"].default_value = rough
    if glow:
        painted("wing_glow", lambda a, v: done[-1][1], 256)
        image = mat.node_tree.nodes.new("ShaderNodeTexImage")
        image.image = bpy.data.images["wing_glow"]
        mat.node_tree.links.new(image.outputs["Color"], node.inputs["Emission Color"])
        node.inputs["Emission Strength"].default_value = glow
    for tag in "LR":
        mesh = p.parts["Wing" + tag].data
        mesh.materials[0] = mat
        set_uv(p.parts["Wing" + tag], [((v.co.y - 0.03) / 0.5 + 0.5, (v.co.z + 0.7) / 0.8) for v in mesh.vertices])


def new_eyes(p, layers):
    """Other eyes in the same places. layers: (half width, half height), (x, y to the viewer, z), thickness, material; in units of the eye."""
    e = p.s["eye"]
    for side, tag in ((-1, "L"), (1, "R")):
        turn = p.s["eye_at"][0] * side
        c, n = math.cos(turn), math.sin(turn)
        discs = [blob("disc", (w * e, thick * e, h * e), ((x * c + y * n) * e, (x * n - y * c) * e, z * e), mat, rot=(0, 0, turn), around=22, rings=10)
                 for (w, h), (x, y, z), thick, mat in layers]
        join(discs[0], discs[1:])
        p.parts["Eye" + tag].data = discs[0].data
        bpy.data.objects.remove(discs[0])


def replace(p, part, objects):
    """Another shape for a wing or a foot."""
    join(objects[0], objects[1:])
    p.parts[part].data = objects[0].data
    bpy.data.objects.remove(objects[0])


def amber(p, white, iris, light, dark):
    """Big eyes with a coloured iris that is brighter at the bottom."""
    shine = material("shine", "#ffffff", 0.2)
    new_eyes(p, [((1.40, 1.58), (0, -0.10, 0), 0.35, colored("line", dark)), ((1.28, 1.46), (0, 0, 0), 0.35, white), ((1.02, 1.20), (0, 0.17, 0.02), 0.33, material("pupil", dark, 0.15)),
                 ((0.90, 1.06), (0, 0.24, -0.02), 0.32, iris), ((0.62, 0.45), (0, 0.30, -0.55), 0.29, light), ((0.64, 0.76), (0, 0.33, 0.08), 0.32, material("pupil", dark, 0.15)),
                 ((0.32, 0.36), (-0.32, 0.56, 0.50), 0.12, shine), ((0.14, 0.15), (0.38, 0.52, -0.42), 0.10, shine)])


def colored(name, color, rough=0.7):
    """Like material(), but also changes one that the skeleton has already made."""
    mat = material(name, color, rough)
    node = mat.node_tree.nodes["Principled BSDF"]
    node.inputs["Base Color"].default_value = (*linear(color), 1.0)
    node.inputs["Roughness"].default_value = rough
    return mat


def face_shape(p, grow=0.0, soft=0.022):
    """The light face of a penguin with a crisp edge; grow > 0: a little bigger, for a line round it."""
    x, z, front = np.abs(p[..., 0]), p[..., 2], p[..., 1] < 0.12
    return np.maximum(oval(x, z, 0.46, 0.13, 0.355 + grow, 0.49 + grow, soft), oval(x, z, 0.0, -0.42, 0.83 + grow, 0.42 + grow, soft)) * front


# --- gold ---

GOLD, HONEY, DEEP = "#e2a136", "#f8dc92", "#ad651c"


def gold_belly(p, a, v):
    c = plain(p, GOLD)
    aa = np.abs(a)
    for at, high, wide, tall, color, power in ((2.45, 0.60, 0.24, 0.20, "#fbe08a", 0.75), (1.75, 0.52, 0.16, 0.30, "#f0c258", 0.65), (math.pi, 0.45, 0.35, 0.30, "#eebc50", 0.5),
                                               (2.05, 0.35, 0.18, 0.30, DEEP, 0.40), (2.80, 0.80, 0.55, 0.10, DEEP, 0.45), (1.18, 0.45, 0.10, 0.40, DEEP, 0.45)):
        c = lay(c, color, np.exp(-((aa - at) / wide) ** 2 - ((v - high) / tall) ** 2) * power)  # reflections of a polished statue
    c = lay(c, DEEP, np.clip((0.25 - v) / 0.25, 0, 1) * 0.6)
    edge = 1.02 - 0.42 * np.clip((0.26 - v) / 0.26, 0, 1) ** 2 - 0.42 * np.clip((v - 0.60) / 0.40, 0, 1) ** 1.4
    c = lay(c, "#94611c", smooth(edge + 0.028 - aa, 0.02) * smooth(v - 0.05, 0.02))
    light = lay(plain(p, "#e3ae4c"), HONEY, np.clip((edge - aa) / 0.45, 0, 1) ** 0.7)
    light = lay(light, "#fff1c4", oval(p[..., 0], p[..., 2], -0.22, 0.25, 0.34, 0.42, 0.55) * 0.75)
    light = lay(light, "#dca94a", np.clip((0.26 - v) / 0.26, 0, 1) * 0.8)
    return lay(c, light, smooth(edge - aa, 0.02) * smooth(v - 0.06, 0.02))


def gold_head(p, a, v):
    c = plain(p, GOLD)
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    c = lay(c, "#f3c65c", np.exp(-((np.abs(a) - 1.9) / 0.35) ** 2 - ((v - 0.55) / 0.25) ** 2) * 0.7)
    c = lay(c, DEEP, np.clip((0.30 - v) / 0.3, 0, 1) * 0.7)
    c = lay(c, DEEP, np.exp(-((np.abs(a) - 1.20) / 0.16) ** 2 - ((v - 0.45) / 0.3) ** 2) * 0.45)
    c = lay(c, "#fff6cf", oval(x, z, -0.12, 0.70, 0.26, 0.17, 0.30) * (y < 0.1) * 0.9)
    c = lay(c, "#ffeeb0", oval(x, y, 0.10, 0.45, 0.34, 0.20, 0.30) * (z > 0.3) * 0.7)
    c = lay(c, "#94611c", face_shape(p, 0.022))
    face = lay(plain(p, "#fae09a"), "#e3b04e", np.clip((-0.35 - z) / 0.45, 0, 1) * 0.8)
    c = lay(c, face, face_shape(p))
    return lay(c, "#f6b765", oval(np.abs(x), z, 0.62, -0.20, 0.17, 0.10, 0.18) * (y < 0) * 0.8)


def leaf(at, along, out, long, wide, mat, bend=0.25):
    """A leaf pointed at both ends with a ridge in the middle, bent outwards."""
    d = np.array(along, float) / np.linalg.norm(along)
    n = np.array(out, float) - d * np.dot(out, d)
    n /= np.linalg.norm(n)
    side = np.cross(n, d)

    def point(u, v):
        a = 2 * math.pi * u
        w = wide * max(math.sin(math.pi * v ** 0.85), 0.03) ** 0.9
        return np.array(at) + d * long * v + side * math.cos(a) * w + n * (math.sin(a) * w * (0.34 if math.sin(a) > 0 else 0.15) + bend * long * v * v)
    return sheet("leaf", point, 6, 7, mat, closed=True, caps=True)


def dress_gold(p):
    skin(p, "Body", gold_belly, 0.24)
    skin(p, "Head", gold_head, 0.24)

    def wing(y, z):
        c = plain(np.zeros(y.shape + (3,)), GOLD)
        c = lay(c, "#fdeaa5", np.exp(-((y + 0.030) / 0.028) ** 2 - ((z + 0.17) / 0.16) ** 2) * 0.9)
        return lay(c, DEEP, np.clip((np.abs(y - 0.02) - 0.05) / 0.12, 0, 1) * 0.6 + np.clip((-0.45 - z) / 0.4, 0, 1) * 0.5)
    wing_skin(p, wing, 0.24)
    for name in ("beak", "jaw", "foot", "leg", "under"):
        material(name, GOLD).node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.24
    laurel, stem = material("laurel", "#e8b045", 0.3), material("stem", "#a8691f", 0.35)
    for name in ("body", "head", "wing", "beak", "jaw", "foot", "leg", "under", "laurel", "stem"):  # warm in the shade as well, not green from the blue sky
        shining(material(name, GOLD), "#c06a14", 0.16)
    amber(p, colored("white", "#fffdf5", 0.3), colored("iris", "#b8701a", 0.15), material("iris_light", "#f0ae3a", 0.15), "#3b1f0d")
    for side in (-1, 1):
        a, v = np.array(((0.80, 0.860), (1.05, 0.815), (1.35, 0.765), (1.75, 0.715), (2.30, 0.668), (2.75, 0.645), (3.13, 0.635))).T
        t = np.linspace(0, 1, 10)
        line = np.interp(t, np.linspace(0, 1, 7), a) * side, np.interp(t, np.linspace(0, 1, 7), v)
        places = [p.at("Head", *q, 0.012) for q in zip(*line)]
        p.add("Head", tube("stem", places, [0.008] + [0.012] * 9, stem, 6, 2))
        for i in range(9):
            out = p.normal("Head", line[0][i], line[1][i])
            ahead = places[max(i - 1, 0)] - places[i + 1]
            ahead /= np.linalg.norm(ahead)
            flat = np.array((out[0], out[1] - 0.25, 0.15))  # the upper leaves stand like a crown and face outwards
            flat /= np.linalg.norm(flat)
            for k, n in ((1, flat), (-1, out)):
                across = np.cross(ahead, n) * side * k
                way = ahead + across * (0.85 if i else 0.30 if k > 0 else 0.7) + n * (0.10 if k > 0 else 0.16)
                p.add("Head", leaf(places[i] + ahead * 0.016 * k + out * 0.004, way, n, 0.125 if k > 0 else 0.105, 0.033, laurel, 0.05))


# --- lava ---

ROCK = "#665858"


def stones(count, shape, seed):
    """Middles of the stones, spread evenly over the skin of a part (in units of its radius)."""
    rng = np.random.default_rng(seed)
    many = egg_point(rng.uniform(-math.pi, math.pi, 3000), np.arccos(rng.uniform(-1, 1, 3000)) / math.pi, *shape) / shape[0]
    chosen = [many[0]]
    for _ in range(count - 1):  # always the point farthest from the others
        far = np.min([np.linalg.norm(many - q, axis=1) for q in chosen], axis=0)
        chosen.append(many[np.argmax(far * rng.uniform(0.75, 1.0, len(far)))])
    return np.array(chosen)


def jagged(p):
    """Moves the points a little, so that cracks are not straight lines."""
    q = p[..., [1, 2, 0]] * 17
    return p + 0.016 * np.sin(q + 2 * np.sin(p[..., [2, 0, 1]] * 9)) + 0.007 * np.sin(q * 2.9 + 1)


def cracked(p, sites):
    """Colours of the stones and the distance to the nearest crack."""
    flat = jagged(p).reshape(-1, 3)
    d = ((flat[:, None, :] - sites[None]) ** 2).sum(-1)
    near = np.argsort(d, axis=1)[:, :2]
    row = np.arange(len(flat))
    gap = (d[row, near[:, 1]] - d[row, near[:, 0]]) / (2 * np.linalg.norm(sites[near[:, 1]] - sites[near[:, 0]], axis=1))
    rng = np.random.default_rng(5)
    tone, tilt = rng.uniform(0.86, 1.10, len(sites)), rng.normal(0, 0.45, (len(sites), 3))
    tilt[:, 2] += 0.55  # lit from above
    off = flat - sites[near[:, 0]]
    bright = tone[near[:, 0]] + (off * tilt[near[:, 0]]).sum(-1)
    # hewn: a few flat faces on every stone
    cuts = stones(110, (1.0, max(1.0, np.abs(sites[:, 2]).max()), 0.0, 0.9, 1.0), 2)
    face = np.argmin(((flat[:, None, :] - cuts[None]) ** 2).sum(-1), axis=1)
    bright = (bright + np.sin(face * 7.7 + near[:, 0] * 3.1) * 0.13 + 0.22 * np.exp(-((gap - 0.050) / 0.018) ** 2)) * (1 - 0.40 * np.exp(-(gap / 0.045) ** 2))
    c = (np.ones((len(flat), 3)) * plain(np.zeros(3), ROCK)) * bright[:, None]
    gap = gap * (1 + 0.35 * np.sin(flat @ np.array((5.0, 4.0, 7.0))))  # wider here, thinner there
    return np.clip(c, 0, 1).reshape(p.shape), gap.reshape(p.shape[:-1])


def some_dark(p, sites, share=0.3):
    """Which cracks have gone cold: 0 there, 1 where lava still flows."""
    flat = jagged(p).reshape(-1, 3)
    near = np.sort(np.argsort(((flat[:, None, :] - sites[None]) ** 2).sum(-1), axis=1)[:, :2], axis=1)
    return ((np.sin(near[:, 0] * 12.9 + near[:, 1] * 78.2) * 43758.5) % 1 > share).reshape(p.shape[:-1]).astype(float)


def hot(c, glow, gap, where, wide=0.021):
    """Fills the cracks with lava."""
    for color, reach, soft, power in (("#a83a16", wide * 2.2, 0.050, 0.55), ("#f5701c", wide, 0.016, 1.0), ("#ffc04a", wide * 0.42, 0.012, 0.9)):
        mask = smooth(reach - gap, soft) * power * where
        c, glow = lay(c, color, mask), lay(glow, color, mask)
    return c, glow


def lava_body(sites):
    def paint(p, a, v):
        c, gap = cracked(p, sites)
        x, z, front = p[..., 0], p[..., 2], p[..., 1] < 0
        c, glow = hot(c, np.zeros(c.shape), gap, some_dark(p, sites))
        # the belly: dark skin above, melting into bright magma below
        d = np.maximum(np.abs(x) / 0.74, 0) ** 2.6 + np.abs((z + 0.22) / np.where(z > -0.22, 0.86, 0.60)) ** 2.4
        ragged = 0.045 * np.abs(np.sin(np.arctan2(z + 0.2, np.abs(x)) * 4 + 0.6)) - 0.02
        inside = 1 - d ** (1 / 2.5) + ragged
        belly = smooth(inside, 0.02) * front
        heat = np.clip((0.22 - z) / 0.72 + 0.10 * np.sin(x * 7 + 2 * np.sin(z * 6)) + 0.45 * np.clip(0.18 - inside, 0, 1), 0, 1)
        magma = plain(p, "#4c3a3d")
        shine = np.zeros(c.shape)
        for color, start, soft in (("#84321f", 0.22, 0.60), ("#d94c1a", 0.54, 0.55), ("#f77a20", 0.84, 0.36), ("#ffb83c", 1.02, 0.22)):
            mask = smooth(heat - start, soft)
            magma, shine = lay(magma, color, mask), lay(shine, color, mask)
        rng = np.random.default_rng(4)
        for _ in range(15):
            sx, sz, size = rng.uniform(-0.55, 0.55), rng.uniform(-0.66, 0.05), rng.uniform(0.012, 0.034)
            mask = oval(x, z, sx, sz, size, size * 1.15, 0.02)
            magma, shine = lay(magma, "#ffd66a", mask), lay(shine, "#ffd66a", mask)
        c, glow = lay(c, magma, belly), lay(glow, shine, belly)
        rim = np.clip(1 - np.abs(inside) / 0.05, 0, 1) * front * smooth(0.45 - z, 0.2)
        c, glow = hot(c, glow, np.abs(inside) * 0.55, front * smooth(0.50 - z, 0.25))
        return lay(c, "#ff9a30", rim * 0.25), glow
    return paint


def lava_head(sites):
    def paint(p, a, v):
        c, gap = cracked(p, sites)
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        c, glow = hot(c, np.zeros(c.shape), gap, np.maximum(smooth(np.abs(a) - 1.15, 0.3), smooth(z - 0.62, 0.1)) * some_dark(p, sites, 0.2))
        c = lay(c, "#231d22", face_shape(p, 0.035))
        face = lay(plain(p, "#5b4547"), "#4a3f45", np.clip((-0.25 - z) / 0.5, 0, 1))
        face = lay(face, "#3b2e33", oval(np.abs(x), z, 0.44, 0.12, 0.30, 0.36, 0.25) * 0.65)
        c = lay(c, face, face_shape(p))
        cheek = oval(np.abs(x), z, 0.60, -0.17, 0.17, 0.09, 0.16) * (y < 0)
        c, glow = lay(c, "#e2622c", cheek * 0.85), lay(glow, "#c2481c", cheek * 0.4)
        # the crater round the flame
        r = np.hypot(x, y) + 0.05 * np.cos(5 * a) - 0.10 * np.clip(np.cos(a), 0, 1) ** 6
        for color, reach, soft in (("#d9501a", 0.36, 0.10), ("#ff9a2c", 0.30, 0.06), ("#ffdc6a", 0.24, 0.05)):
            mask = smooth(reach - r, soft) * (z > 0)
            c, glow = lay(c, color, mask), lay(glow, color, mask)
        return c, glow
    return paint


def fire(p):
    """Tongues of flame: yellow at the bottom, red at the tips."""
    def paint(a, v):
        u = a / math.pi
        c = plain(np.zeros(v.shape + (3,)), "#ffe27a")
        v = v + 0.07 * np.sin(u * 3 * math.pi)
        for color, start, soft in (("#ffc23c", 0.16, 0.10), ("#ff9226", 0.38, 0.10), ("#f4601e", 0.62, 0.10), ("#e2401c", 0.86, 0.10)):
            c = lay(c, color, smooth(v - start, soft))
        return c
    mat = painted("fire", paint, 64)
    node = mat.node_tree.nodes["Principled BSDF"]
    mat.node_tree.links.new(mat.node_tree.nodes["Image Texture"].outputs["Color"], node.inputs["Emission Color"])
    node.inputs["Emission Strength"].default_value = 0.75
    parts = []
    for x, y, high, wide, lean, sway in ((0, 0.01, 0.350, 0.125, 0.00, 0.050), (-0.085, 0.00, 0.200, 0.095, -0.045, 0.020), (0.085, 0.01, 0.225, 0.092, 0.050, -0.025),
                                         (0.02, -0.085, 0.165, 0.098, 0.020, -0.020), (-0.045, 0.095, 0.235, 0.100, -0.02, 0.030), (0.05, 0.135, 0.180, 0.085, 0.03, -0.02)):
        def point(u, v, x=x, y=y, high=high, wide=wide, lean=lean, sway=sway):
            a = 2 * math.pi * u
            w = wide * max(0.02, math.sin(math.pi * min(1, 0.30 + 0.70 * v)) ** 0.9 * (1 - 0.35 * v))
            return (x + math.cos(a) * w + lean * v + sway * math.sin(v * 5.0) * v, y + math.sin(a) * w * 0.85, -0.045 + (high + 0.045) * v)
        parts.append(sheet("tongue", point, 12, 9, mat, closed=True, caps=True))
        set_uv(parts[-1], [(i / 12, 0.02 + 0.96 * j / 9) for j in range(10) for i in range(12)])
    parts.append(blob("ember", (0.016, 0.012, 0.034), (-0.125, 0.0, 0.275), mat, rot=(0, 0.3, 0), taper=0.8, axis=2, around=8, rings=6))
    set_uv(parts[-1], [(0.2, 0.75)] * len(parts[-1].data.vertices))
    p.flame("", "Head", (0, 0.0, p.hr * 0.95 - 0.012), parts)


def dress_lava(p):
    body, head = stones(27, p.body_shape, 8), stones(19, p.head_shape, 3)
    skin(p, "Body", lava_body(body), 0.8, 0.45, 0.42)
    skin(p, "Head", lava_head(head), 0.8, 0.45, 0.42)
    lines = np.array(((0.03, 0.00), (-0.09, -0.15), (0.09, -0.19), (-0.02, -0.33), (0.15, -0.40), (0.06, -0.56)))

    def wing(y, z):
        c, gap = cracked(np.stack((y, 0 * y, z), -1) / 0.3, np.stack((lines[:, 0], 0 * lines[:, 0], lines[:, 1]), -1) / 0.3)
        return hot(c, np.zeros(c.shape), gap, 1.0, 0.030)
    wing_skin(p, wing, 0.8, 0.45)
    for tag in "LR":  # cracks on the inner side too
        p.parts["Wing" + tag].data.polygons.foreach_set("material_index", [0] * len(p.parts["Wing" + tag].data.polygons))
    shining(colored("arc_light", "#ffb545"), "#ffb545", 0.6)
    glow = shining(colored("iris", "#e8791a", 0.15), "#e8791a", 0.35)
    amber(p, shining(colored("white", "#ffab3a", 0.3), "#ffa02a", 0.30), glow, shining(material("iris_light", "#ffd050", 0.15), "#ffc040", 0.6), "#2a1210")
    fire(p)


# --- robot ---

PLATE, STEEL, SEAM, CYAN = "#efece6", "#b7c8d2", "#5d7892", "#54e6ee"


def seams(c, masks):
    for m in masks:
        c = lay(c, SEAM, m * 0.9)
    return c


def line(d, wide=0.011):
    return smooth(wide - np.abs(d), 0.012)


def robot_body(p, a, v):
    x, z, aa = p[..., 0], p[..., 2], np.abs(a)
    front = aa < math.pi / 2
    c = plain(p, PLATE)
    side, low = (aa > 0.95) & (aa < 2.25), z < -0.40
    c = lay(c, STEEL, (side | low) * 1.0)
    c = lay(c, "#ffffff", np.exp(-((aa - 2.7) / 0.2) ** 2 - ((z - 0.35) / 0.3) ** 2) * 0.8)
    c = lay(c, "#8fb0d0", np.clip((-0.45 - z) / 0.5, 0, 1) * 0.6)
    c = lay(c, "#dcebf8", np.exp(-((aa - 1.35) / 0.10) ** 2 - ((z - 0.1) / 0.5) ** 2) * 0.8)
    edge = 0.62 + 0.10 * np.clip(-z, 0, 1) - 0.22 * np.clip((-0.45 - z) / 0.40, 0, 1) ** 2
    cream = smooth(edge - aa, 0.02) * smooth(z + 0.90, 0.02)
    c = seams(c, (line((aa - 0.95) * 0.8), line((aa - 2.25) * 0.8), line(z + 0.40) * (aa > edge) * 1.0))
    c = lay(c, lay(plain(p, "#f5ead2"), "#d8c6a6", np.clip((-0.35 - z) / 0.6, 0, 1) * 0.8), cream)
    c = lay(c, "#fffaf0", oval(x, z, -0.28, 0.22, 0.10, 0.30, 0.2) * front * 0.7)
    return seams(c, (smooth(0.012 - np.abs(edge - aa) * 0.9, 0.012) * (z > -0.90), line(z - 0.24, 0.007) * (aa < edge) * 0.8))


def screen_edge(x, z):
    """Above zero inside of the screen (units of the radius of the head)."""
    return 1 - (np.abs(x / 0.80) ** 4.5 + np.abs((z + 0.12) / 0.47) ** 4.5) ** (1 / 4.5)


def robot_head(p, a, v):
    x, y, z, aa = p[..., 0], p[..., 1], p[..., 2], np.abs(a)
    c = plain(p, PLATE)
    c = lay(c, "#ffffff", np.exp(-((aa - 0.95) / 0.35) ** 2 - ((z - 0.55) / 0.2) ** 2) * 0.9)
    c = lay(c, "#b9cbdc", np.clip((-0.45 - z) / 0.5, 0, 1) * 0.8)
    strip = 0.42 + 0.10 * np.abs(y)
    blue = smooth(strip - np.abs(x), 0.015) * smooth(z - np.where(y < 0, 0.40, 0.34), 0.015)
    c = lay(c, STEEL, blue)
    c = seams(c, (line(strip - np.abs(x), 0.009) * (z > np.where(y < 0, 0.40, 0.34)), line(z - 0.34, 0.009) * (np.abs(x) < strip) * (y > 0),
                  line(y, 0.008) * (np.abs(x) > strip) * (y > -0.2)))
    d = screen_edge(x, z)
    glass = lay(plain(p, "#1d2f3b"), "#35505f", oval(x, z, -0.35, 0.45, 0.9, 0.45, 0.5) * 0.8)
    glass = lay(glass, "#6d8a98", (np.abs(x + 0.45 - (z * 0.55)) < 0.085) * smooth(d - 0.07, 0.03) * smooth(z - 0.06, 0.10) * 0.55)
    glass = lay(glass, "#2f7f8c", oval(np.abs(x), z, 0.45, -0.08, 0.34, 0.38, 0.3) * 0.45)
    return lay(c, glass, smooth(d, 0.02) * (y < 0))


def key(p, at):
    """The key turns round the axis of its shaft: a tilted middle stands between the body and the Spin part, because the game
    turns Spin parts round their own Z axis only."""
    mount = bpy.data.objects.new("KeyMount", None)
    bpy.context.collection.objects.link(mount)
    mount.location, mount.rotation_euler = at, (-math.pi / 2 + 0.06, 0, 0)
    parent(mount, p.parts["Body"])
    p.parts["KeyMount"] = mount
    gold, dark = material("brass", "#dca641", 0.3), material("brass_dark", "#a8742a", 0.4)
    parts = [turned("shaft", (0, 0, -0.03), (0, 0, 1), ((0, 0), (0, 0.19)), gold, (0.028, 0.026), up=(0, 1, 0), around=12),
             button("collar", (0, 0, 0.012), (0, 0, 1), 0.046, 0.030, dark, 14),
             blob("middle", (0.032, 0.070, 0.050), (0, 0, 0.190), gold, around=12)]
    parts += [tube("bow", [(0, side * 0.098 + 0.060 * math.cos(t), 0.240 + 0.060 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 12, endpoint=False)], 0.030, gold, 8, 2, closed=True, up=(1, 0, 0), wide=1.0)
              for side in (-1, 1)]
    p.spin("Key", "KeyMount", (0, 0, 0), parts)


def dress_robot(p):
    up = 0.055  # stands on legs
    p.body_z += up
    p.parts["Body"].location.z = p.body_z
    # a head wider than high
    low = 0.86
    p.head_shape = (p.hr, p.hr * 0.95 * low, *p.head_shape[2:])
    p.parts["Head"].data.transform(Matrix.Scale(low, 4, (0, 0, 1)))
    for o in p.on["Head"]:
        o.data.transform(Matrix.Translation((0, 0, (low - 1) * p.parts["Jaw"].location.z)))
    for part in ("EyeL", "EyeR", "HappyL", "HappyR", "Jaw"):
        p.parts[part].location.z *= low
    skin(p, "Body", robot_body, 0.32)
    skin(p, "Head", robot_head, 0.28)
    grey, dark, plate, blue = material("grey", "#adaeae", 0.35), material("dark", "#6b7078", 0.45), material("back", PLATE), material("blue", STEEL, 0.32)
    plate.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.32
    glow = shining(material("cyan", CYAN, 0.25), CYAN, 0.75)
    black, shine = material("pupil", "#10202a", 0.15), shining(material("shine", "#ffffff", 0.2), "#ffffff", 0.4)
    new_eyes(p, [((1.00, 1.28), (0, 0.02, 0), 0.30, glow), ((0.66, 0.92), (0, 0.16, 0), 0.26, black), ((0.25, 0.29), (-0.18, 0.38, 0.38), 0.10, shine),
                 ((0.11, 0.12), (0.22, 0.38, -0.42), 0.08, glow)])
    for tag in "LR":
        p.parts["Happy" + tag].data.materials[0] = glow

    # head: the frame of the screen, ears, antenna
    def frame(grow, out):
        ring = []
        for t in np.linspace(0, 2 * math.pi, 44, endpoint=False):
            c, s = math.cos(t), math.sin(t)
            k = (abs(c) ** 4.5 + abs(s) ** 4.5) ** (-1 / 4.5)
            ring.append(p.at("Head", *spot(p, "Head", c * k * (0.80 + grow) * p.hr, (s * k * (0.47 + grow) - 0.12) * p.hr), out))
        return ring
    p.add("Head", tube("frame", frame(0.035, 0.004), 0.021, material("frame", "#d2d3d0", 0.3), 8, 1, closed=True, up=(0, 1, 0)),
          tube("frame", frame(-0.012, 0.004), 0.009, dark, 5, 1, closed=True, up=(0, 1, 0)))
    for side in (-1, 1):
        at = np.array((side * (p.hr - 0.025), 0.01, -0.03))
        p.add("Head", button("ear", at, (side, 0, 0), 0.128, 0.062, grey, 24), button("ear", at + (side * 0.056, 0, 0), (side, 0, 0), 0.090, 0.022, material("frame", "#d2d3d0", 0.3), 22),
              box("slot", at + (side * 0.074, 0, 0), (side, 0, 0), (0.070, 0.010), 0.008, dark, up=(0, 0.7, 0.7), soft=0.003, around=12))
        for x, y in ((0.33, -0.27), (0.33, 0.30)):  # bolts of the blue plate
            z = 0.50 * p.hr
            r = egg_radius(math.acos(-z / p.head_shape[1]), *p.head_shape[:1], *p.head_shape[2:4])
            a = math.asin(side * x * p.hr / r) if y < 0 else math.pi - math.asin(side * x * p.hr / r)
            v = math.acos(-z / p.head_shape[1]) / math.pi
            p.add("Head", button("bolt", p.at("Head", a, v, -0.004), p.normal("Head", a, v), 0.014, 0.012, grey, 8))
    top = np.array((0, 0, p.head_shape[1] - 0.012))
    p.add("Head", turned("socket", top, (0, 0, 1), ((0, 0), (-0.004, 0.018), (-0.030, 0.034), (-0.060, 0.044)), grey, (0.084, 0.084), up=(0, 1, 0), around=20))
    p.sway("Antenna", "Head", top + (0, 0, 0.036), [turned("rod", (0, 0, 0), (0, 0, 1), ((0.022, 0), (0.014, 0.05), (0.011, 0.14)), grey, up=(0, 1, 0), around=10),
                                                    blob("ball", (0.052, 0.052, 0.052), (0, 0, 0.175), shining(material("ball", "#e23a3f", 0.2), "#e23a3f", 0.25), around=18, rings=12)])

    # body: neck, bolts, the light on the chest, the key
    p.add("Body", tube("neck", [(0.285 * math.sin(a), -0.270 * math.cos(a), 0.825 - p.body_z) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)], 0.036, dark, 8, 2, closed=True))
    for side in (-1, 1):
        for a, v in ((0.80, 0.76), (0.74, 0.27), (1.08, 0.33), (2.10, 0.33), (2.40, 0.33), (2.40, 0.74)):
            p.add("Body", button("bolt", p.at("Body", side * a, v, -0.004), p.normal("Body", side * a, v), 0.015, 0.013, grey, 8))
    at, out = p.at("Body", 0, 0.585, -0.012), p.normal("Body", 0, 0.585)
    p.add("Body", button("lamp", at, out, 0.118, 0.032, grey, 24), button("lamp", at + out * 0.022, out, 0.096, 0.016, dark, 22),
          blob("light", (0.080, 0.030, 0.080), at + out * 0.030, glow, around=18, rings=10), blob("shine", (0.018, 0.006, 0.015), at + out * 0.058 + (-0.025, 0, 0.028), shine, around=8, rings=6))
    back = p.at("Body", math.pi, 0.60, -0.004)
    p.add("Body", button("keyhole", back, (0, 1, 0), 0.066, 0.022, material("brass_dark", "#a8742a", 0.4), 18))
    key(p, back + (0, 0.012, 0))

    # wings with a shoulder and an elbow, legs and blocky feet
    for side, tag in ((-1, "L"), (1, "R")):
        x = side * 0.020
        d = (side * 0.10, 0.06, -1)

        def segment(name, z, size, profile, mat, x=x, d=d):
            return turned(name, np.array((x, 0, 0)) - np.array(d) * z, d, profile, mat, size, up=(0, 1, 0), around=18)
        arm = [blob("shoulder", (0.078, 0.104, 0.110), (x, 0, -0.015), blue, around=18, rings=12),
               segment("arm", 0.02, (0.070, 0.096), ((0, 0), (0, 0.17), (-0.02, 0.19)), blue),
               segment("elbow", -0.185, (0.062, 0.086), ((0, 0), (0.004, 0.012), (0.004, 0.044), (0, 0.056)), dark),
               segment("cuff", -0.225, (0.070, 0.100), ((-0.02, 0), (0.004, 0.010), (0.004, 0.050), (0, 0.17), (-0.004, 0.19)), plate),
               segment("seam", -0.405, (0.064, 0.094), ((0, 0), (0.0025, 0.004), (0.0025, 0.012), (0, 0.016)), dark),
               segment("hand", -0.412, (0.062, 0.092), ((0, 0), (-0.008, 0.06), (-0.024, 0.12), (-0.044, 0.165), (-0.060, 0.185)), blue),
               button("joint", (x + side * 0.066, 0, 0.0), (side, 0, 0.15), 0.052, 0.024, grey, 18),
               box("slot", (x + side * 0.090, 0, 0.004), (side, 0, 0.15), (0.040, 0.008), 0.005, dark, up=(0, 0.7, 0.7), soft=0.002, around=12)]
        replace(p, "Wing" + tag, arm)
        p.parts["Wing" + tag].location = (side * 0.395, 0.0, 0.705)
        foot = p.parts["Foot" + tag]
        orange, low = material("foot", p.s["foot_color"], 0.45), -foot.location.z + 0.002
        parts = [box("sole", (0, -0.005, low), (0, 0, 1), (0.118, 0.105), 0.085, orange, up=(0, 1, 0), soft=0.020)]
        parts += [box("toe", (i * 0.079, -0.125 + abs(i) * 0.012, low), (0, 0, 1), (0.037, 0.090), 0.066, orange, up=(0, 1, 0), soft=0.016) for i in (-1, 0, 1)]
        parts += [turned("leg", (-side * 0.01, 0.015, low + 0.07), (0, 0, 1), ((0, 0), (0, 0.16)), grey, (0.074, 0.074), up=(0, 1, 0), around=16),
                  button("bolt", (side * 0.060, 0.015, low + 0.115), (side, 0, 0), 0.026, 0.018, dark, 10)]
        replace(p, "Foot" + tag, parts)
        foot.location = (side * 0.200, -0.030, foot.location.z)
        foot.rotation_euler = (0, 0, 0.14 * side)


# --- watermelon ---

RIND, STRIPE, FLESH = "#83b847", "#2b6528", "#ef545a"


def stripes(a, z, count=13):
    """Dark ragged stripes from the stem to the bottom."""
    c = plain(np.zeros(a.shape + (3,)), RIND)
    c = lay(c, "#b2d873", np.clip(np.sin(count * a + 1.0) * np.sin(z * 9 + 3 * np.sin(2 * a)), 0, 1) * 0.35)
    wave = np.cos(count * (a + 0.050 * np.sin(z * 13 + 2 * np.sin(3 * a)) + 0.018 * np.sin(z * 37 + 5 * a)))
    ragged = 0.16 * np.sin(z * 29 + np.floor((a / (2 * math.pi) * count) + 0.5) * 2.4) + 0.10 * np.sin(z * 61 + 1.0)
    c = lay(c, "#4f9438", smooth(wave + ragged + 0.10, 0.25) * 0.85)
    return lay(c, STRIPE, smooth(wave + ragged - 0.12, 0.09))


def hollow(q):
    """The belly of the melon goes in under the chin."""
    k = np.clip((q[..., 2] + 0.05) / 0.26, 0, 1)
    k = 1 - 0.33 * k * k * (3 - 2 * k) * np.clip(-q[..., 1] / np.maximum(np.hypot(q[..., 0], q[..., 1]), 1e-6), 0, 1) ** 0.7
    return q * np.stack((k, k, np.ones(k.shape)), -1)


def melon_body(s):
    def paint(p, a, v):
        x, z = hollow(p * s["body"][0])[..., 0] / s["body"][0], p[..., 2]
        c = stripes(a, 0.09 + s["body"][1] + z * s["body"][0])
        c = c * (1 - 0.25 * np.clip((0.22 - v) / 0.22, 0, 1))[..., None]
        d = np.hypot(x / 0.79, (z - 0.02) / 0.76)
        front = p[..., 1] < 0
        for color, edge in (("#2f6e2c", 1.035), ("#b9d878", 1.0), ("#f3f3d2", 0.955), ("#f9b3a4", 0.885), (FLESH, 0.862)):
            c = lay(c, color, smooth(edge - d, 0.018) * front)
        ang = np.arctan2(z, x)
        c = lay(c, "#f98a86", np.clip(0.62 - d + 0.06 * np.sin(ang * 13) + 0.04 * np.sin(ang * 29), 0, 0.3) / 0.3 * 0.75 * front)
        return lay(c, "#dd3f49", np.clip(np.sin(ang * 17 + 9 * d) * np.sin(d * 31), 0, 1) * (d < 0.85) * (d > 0.5) * 0.25 * front)
    return paint


def melon_head(s):
    def paint(p, a, v):
        x, z, front = np.abs(p[..., 0]), p[..., 2], p[..., 1] < 0
        c = stripes(a, s["head_z"] + z * s["head"])
        c = lay(c, "#2f6e2c", face_shape(p, 0.020))
        c = lay(c, lay(plain(p, "#fdf2d6"), "#ead9b4", np.clip((-0.45 - z) / 0.4, 0, 1)), face_shape(p))
        brow = np.abs(np.hypot((x - 0.42) / 0.15, (z - 0.40) / 0.09) - 1) * 0.09
        c = lay(c, "#4a4038", smooth(0.012 - brow, 0.014) * (z > 0.445) * front)
        return lay(c, "#f7998f", oval(x, z, 0.60, -0.20, 0.17, 0.10, 0.16) * face_shape(p) * front * 0.8)
    return paint


def dress_melon(p):
    mesh = p.parts["Body"].data
    for v in mesh.vertices:
        v.co = hollow(np.array(v.co))
    mesh.update()
    skin(p, "Body", melon_body(p.s), 0.42, share=0.5)
    skin(p, "Head", melon_head(p.s), 0.42, share=0.5)

    def wing(y, z):
        return stripes((y - 0.02) * 1.9 / (1.1 + 0.6 * z) + 0.28, z + 0.3)
    wing_skin(p, wing, 0.42)
    seed = material("seed", "#2b1a16", 0.25)
    for i in range(11):
        t = math.radians(-210 + i * 24)
        a, v = spot(p, "Body", math.cos(t) * (0.55 + 0.10 * max(0, math.sin(t) + 0.2)) * p.r, math.sin(t) * 0.53 * p.r)
        at, n = hollow(p.at("Body", a, v)), p.normal("Body", a, v)
        p.add("Body", turned("seed", at - n * 0.006, n, ((0, 0), (-0.002, 0.009), (-0.012, 0.014)), seed, (0.0175, 0.029), up=(math.cos(t), 0, math.sin(t)), around=10))
    colored("tail", STRIPE)
    for o in p.on["Body"]:
        if o.name.startswith("tail"):
            o.data.materials[0] = material("tail", STRIPE)
    for side, tag in ((-1, "L"), (1, "R")):
        p.parts["Wing" + tag].location = (side * 0.475, 0, 0.90)
    green, vine = material("leaf", "#6fae3c", 0.6), material("vine", "#4f8a34", 0.6)
    stalk = [tube("stalk", [(0, 0, -0.02), (0.002, 0, 0.05), (0.018, 0, 0.11), (0.050, 0.0, 0.155), (0.095, 0.004, 0.170)], [0.034, 0.021, 0.017, 0.012, 0.009], vine, 9, 4)]
    curl = [(0.090, 0.004, 0.170), (0.135, 0.004, 0.160)]
    curl += [(0.120 + r * math.cos(t), 0.004 + 0.012 * k, 0.110 + r * math.sin(t)) for k, (r, t) in enumerate(((0.048, 0.5), (0.046, -0.5), (0.042, -1.5), (0.037, -2.6), (0.031, -3.7), (0.024, -4.8)))]
    stalk.append(tube("curl", curl, [0.009] * 6 + [0.007, 0.005], vine, 7, 4))

    ahead, across = np.array((-0.86, 0, 0.51)), np.array((0.51, 0, 0.86))

    def blade(u, v):  # three round lobes with a toothed edge, facing the front
        t = 2 * math.pi * u
        r = (0.062 + 0.016 * math.cos(3 * t) + 0.012 * math.cos(t) + 0.0045 * math.cos(12 * t)) * v
        q = ahead * (0.085 + r * math.cos(t) * 1.15) + across * r * math.sin(t)
        return q + (0, -0.012 - 3.0 * r * r + 0.10 * abs(r * math.sin(t)), 0.055)
    stalk += [sheet("blade", blade, 48, 3, green, closed=True, both=True),
              tube("vein", [ahead * k + (0, y, 0.055) for k, y in ((-0.02, 0.0), (0.05, -0.016), (0.09, -0.017), (0.145, -0.026))], [0.009, 0.007, 0.005, 0.003], vine, 6, 3)]
    for o in stalk:
        o.data.transform(Matrix.Scale(1.3, 4))
    p.sway("Stem", "Head", (0, 0, p.hr * 0.95 - 0.012), stalk)


# --- bottle ---

TEAL, DARK_TEAL, ORANGE = "#35b39c", "#1d7f7c", "#f0812c"
WINDOW = (0.262, 0.302, -0.040)  # half width, half height, height of its middle on the body, in metres
WATER = 0.060                    # the surface of the water, in the same space


def window_edge(x, z):
    """Above zero inside of the window (metres)."""
    return 1 - (np.abs(x / WINDOW[0]) ** 3.6 + np.abs((z - WINDOW[2]) / WINDOW[1]) ** 3.6) ** (1 / 3.6)


def plastic(p, a):
    c = plain(p, TEAL)
    for at, wide, color, power in ((0.98, 0.10, "#8fe3cf", 0.55), (1.45, 0.25, DARK_TEAL, 0.35), (2.2, 0.16, "#7fdcc6", 0.45), (2.9, 0.4, DARK_TEAL, 0.30)):
        c = lay(c, color, np.exp(-((np.abs(a) - at) / wide) ** 2) * power)
    return c


def bottle_body(r):
    def paint(p, a, v):
        x, z, front = p[..., 0] * r, p[..., 2] * r, p[..., 1] < 0
        c = lay(plastic(p, a), DARK_TEAL, np.clip((0.22 - v) / 0.22, 0, 1) * 0.7)
        d = window_edge(x, z)
        inside = lay(plain(p, "#d3e6f3"), "#f4fafe", oval(x, z, -0.10, 0.22, 0.10, 0.12, 0.12) * 0.8)
        water = lay(plain(p, "#b3e0ec"), "#6db4d4", np.clip((-0.10 - z) / 0.25, 0, 1) * 0.8)
        inside = lay(inside, water, smooth(WATER - 0.06 - z, 0.004))
        inside = lay(inside, "#4f93bf", oval(x, z, 0, -0.275, 0.13, 0.022, 0.012) * 0.6)
        inside = lay(inside, "#8cc6e2", oval(x, z, 0, -0.273, 0.075, 0.012, 0.010) * 0.8)
        inside = lay(inside, "#ffffff", (np.abs(np.abs(x + 0.02) - 0.165) < 0.014) * smooth(d - 0.12, 0.05) * 0.30)
        inside = lay(inside, "#6fa9c6", np.clip((0.10 - d) / 0.10, 0, 1) * 0.6)
        return lay(c, inside, smooth(d, 0.012) * front)
    return paint


def bottle_head(p, a, v):
    x, z, front = np.abs(p[..., 0]), p[..., 2], p[..., 1] < 0.10
    c = plastic(p, a)
    c = lay(c, "#c9f5ea", oval(p[..., 0], z, -0.50, 0.76, 0.16, 0.055, 0.05) * front * 0.85)

    def face(grow, soft):
        return np.maximum(oval(x, z, 0.46, 0.14, 0.355 + grow, 0.50 + grow, soft), oval(x, z, 0.0, -0.24, 0.84 + grow, 0.40 + grow, soft)) * front
    c = lay(c, "#1c6c6c", face(0.024, 0.02))
    white = lay(plain(p, "#fdf6e6"), "#cfd3dd", np.clip((-0.38 - z) / 0.26, 0, 1) * 0.6)
    c = lay(c, white, face(0.0, 0.022))
    return lay(c, "#f8a390", oval(x, z, 0.60, -0.12, 0.17, 0.11, 0.16) * front * 0.85)


def cap(p):
    """The screw cap with a drinking spout and a loop."""
    orange, deep, teal = material("cap", ORANGE, 0.4), material("cap_dark", "#c95f1b", 0.5), material("back", TEAL)
    z = p.hr * 0.95 - 0.045
    r = 0.272
    ribs = 38
    profile = ((0.0, 0.0), (0.004, 0.012), (0.004, 0.125), (-0.004, 0.142), (-0.018, 0.152), (-0.10, 0.158), (-r + 0.001, 0.160))

    def ribbed(u, v):
        grow, high = profile[round(v * 6)]
        k = round(u * ribs * 4) % 4
        a = 2 * math.pi * u
        rad = r + grow + (0.007 if k in (1, 2) and 1 <= round(v * 6) <= 2 else 0)
        return (rad * math.cos(a), rad * math.sin(a), z + 0.070 + high)
    p.add("Head", turned("neck", (0, 0, z - 0.03), (0, 0, 1), ((0, 0), (0, 0.11)), teal, (r - 0.012, r - 0.012), up=(0, 1, 0), around=32),
          tube("rim", [(r * 1.0 * math.cos(t), r * math.sin(t), z + 0.018) for t in np.linspace(0, 2 * math.pi, 20, endpoint=False)], 0.024, orange, 8, 2, closed=True),
          sheet("cap", ribbed, ribs * 4, 6, orange, closed=True, caps=True))
    top = z + 0.228
    foot, d = np.array((-0.060, 0, top - 0.02)), np.array((-0.20, -0.04, 1.0))
    p.add("Head", turned("spout", foot, d, ((0.012, 0), (0, 0.03), (-0.002, 0.095), (-0.012, 0.105), (-0.03, 0.106)), orange, (0.078, 0.078), up=(0, 1, 0), around=22),
          turned("spout", foot + d * 0.10, d, ((0, 0), (-0.008, 0.115), (-0.013, 0.122), (-0.022, 0.122), (-0.026, 0.112)), orange, (0.062, 0.062), up=(0, 1, 0), around=20),
          button("hole", foot + d * 0.2125, d, 0.037, 0.002, material("hole", "#8a3d12", 0.8), 14),
          turned("ring", foot + d * 0.092, d, ((0, 0), (0.003, 0.004), (0, 0.010)), deep, (0.070, 0.070), up=(0, 1, 0), around=20))
    p.add("Head", button("rivet", (0.095, 0, top - 0.004), (0, 0, 1), 0.052, 0.030, orange, 18),
          tube("loop", [(0.095, 0, top + 0.008), (0.170, 0, top + 0.018), (0.250, 0, top + 0.055), (0.340, 0, top + 0.050), (0.405, 0, top - 0.030), (0.400, 0, top - 0.125), (0.345, 0, top - 0.195),
                        (r - 0.01, 0, top - 0.212)], 0.038, orange, 10, 3, wide=0.45, up=(0, 1, 0)))


def strap(p):
    grey, orange, metal = material("webbing", "#4b4c56", 0.85), material("strap", "#f07f2c", 0.8), material("metal", "#5c606b", 0.35)

    def height(a):  # over its right shoulder and under the left wing
        return math.acos(-(0.187 - 0.238 * math.sin(a)) / p.h) / math.pi
    turns = np.linspace(-math.pi, math.pi, 33)
    way = [(a, height(a)) for a in turns]
    p.add("Body", ribbon(p, way, 0.044, 0.012, grey, 0.010, 2), ribbon(p, way, 0.027, 0.016, orange, 0.010, 2))

    def frame(a, wide=0.058, high=0.056):
        at, n = p.at("Body", a, height(a), 0.026), p.normal("Body", a, height(a))
        ahead = p.at("Body", a + 0.05, height(a + 0.05), 0.026) - at
        ahead /= np.linalg.norm(ahead)
        up = np.cross(n, ahead)
        ring = [at + ahead * x * wide + up * y * high for x, y in ((-1, -0.75), (-0.8, -1), (0.8, -1), (1, -0.75), (1, 0.75), (0.8, 1), (-0.8, 1), (-1, 0.75))]
        return [tube("buckle", ring, 0.0125, metal, 7, 2, closed=True, up=n), tube("bar", [at - up * high, at + n * 0.012, at + up * high], 0.010, metal, 6, 2)]
    p.add("Body", *frame(0.80), *frame(1.50, 0.034, 0.054), *frame(2.05, 0.034, 0.054))


def dress_bottle(p):
    skin(p, "Body", bottle_body(p.r), 0.25, share=0.6)
    skin(p, "Head", bottle_head, 0.25, share=0.6)
    material("back", TEAL).node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.25
    p.parts["Jaw"].rotation_euler = (0.72, 0, 0)  # always laughing
    rim = []
    for t in np.linspace(0, 2 * math.pi, 36, endpoint=False):
        c, s = math.cos(t), math.sin(t)
        k = (abs(c) ** 3.6 + abs(s) ** 3.6) ** (-1 / 3.6)
        rim.append(p.at("Body", *spot(p, "Body", c * k * WINDOW[0], s * k * WINDOW[1] + WINDOW[2]), 0.001))
    p.add("Body", tube("rim", rim, 0.013, material("window_rim", DARK_TEAL, 0.3), 7, 1, closed=True, up=(0, 1, 0)))
    ring, shine = material("bubble", "#7fbfe0", 0.2), material("shine", "#ffffff", 0.2)
    clear = material("bubble_light", "#cdeaf7", 0.1)
    for x, z, r in ((-0.125, -0.075, 0.026), (0.115, -0.215, 0.026), (0.135, 0.040, 0.019), (-0.080, -0.160, 0.013), (0.080, -0.150, 0.012), (0.165, -0.155, 0.011), (-0.165, -0.030, 0.012),
                    (-0.140, -0.215, 0.009), (0.040, -0.245, 0.008), (-0.060, -0.030, 0.009), (0.175, -0.060, 0.010), (0.120, 0.150, 0.013), (-0.02, -0.12, 0.008)):
        a, v = spot(p, "Body", x, z)
        at, n = p.at("Body", a, v), p.normal("Body", a, v)
        p.add("Body", button("bubble", at + n * 0.004, n, r, 0.008, ring, 10), button("bubble", at + n * 0.0105, n, r * 0.80, 0.003, clear, 8),
              button("shine", at + n * 0.013 + (-r * 0.3, 0, r * 0.3), n, r * 0.26, 0.002, shine, 5))

    # the surface of the water swings: a half disc (a disc, so that it stays in the window) that lies on the belly
    a, v = spot(p, "Body", 0, WATER)
    pivot = p.at("Body", a, v)

    def on_belly(x, z, out):
        return p.at("Body", *spot(p, "Body", x, WATER + z), out) - pivot

    def half(u, v):
        t = math.pi * (1 + u)
        x = 0.236 * math.cos(t)
        low = -math.sqrt(max(0.0, 0.236 ** 2 - x * x)) * 0.98
        return on_belly(x, low * (1 - v) + 0.004 * math.sin(x * 26) * v, 0.0075)

    def top(u, v):
        t = 2 * math.pi * u
        return on_belly(0.234 * math.cos(t) * v, 0.034 * math.sin(t) * v + 0.004 * math.sin(0.234 * math.cos(t) * v * 26), 0.0095)
    water = material("water", "#b3e0ec", 0.2)
    pieces = [sheet("water", half, 24, 6, water), sheet("surface", top, 28, 2, material("surface", "#e6f7fb", 0.15), closed=True)]
    for o in pieces:
        if sum(f.normal.y for f in o.data.polygons) > 0:
            o.data.flip_normals()
    p.sway("Water", "Body", pivot, pieces)
    cap(p)
    strap(p)


SPECIES = {
    "gold": dict(body=(0.415, 0.535, 0.20), head=0.365, head_z=1.33, top=1.76, back=GOLD, belly=HONEY, under="#cf9236", leg="#d59d3c", eye=0.058, eye_at=(0.50, 0.545),
                 beak=(0.115, 0.160, 0.082), beak_color="#e0ab42", jaw_color="#b9812c", foot_color="#e3b04a", wing=0.66, wing_wide=0.125, wing_out=0.66, tail_long=0.24, dress=dress_gold),
    "lava": dict(body=(0.475, 0.46, 0.16), full=0.74, head=0.415, head_z=1.13, top=1.86, back=ROCK, belly="#e2561a", under="#38323a", leg="#4a4245", cap=ROCK, face="#5b4547", light_arcs=True,
                 eye=0.064, eye_at=(0.50, 0.540), beak=(0.120, 0.155, 0.080), beak_color="#f07a26", jaw_color="#c9501c", foot_color="#cf5a26", wing=0.60, wing_wide=0.150, wing_out=0.80,
                 tail_long=0.23, dress=dress_lava),
    "robot": dict(tail_long=0, tail=0.13, body=(0.425, 0.375, 0.13), full=0.56, head=0.425, head_full=0.50, head_z=1.165, top=1.76, back=PLATE, belly="#f5ead2", under=STEEL,
                  eye=0.077, eye_at=(0.475, 0.470), beak=(0.104, 0.135, 0.072), beak_at=0.375, foot_color="#f0912f", wing=0.60, wing_out=0.50, dress=dress_robot),
    "watermelon": dict(tail_long=0, tail=0.15, body=(0.560, 0.560, 0.10), full=0.80, head=0.470, head_full=0.82, head_z=1.03, top=1.76, back=RIND, belly=FLESH, under="#ddd2a6", leg="#3f7a34", iris="#33333d",
                       eye=0.069, eye_at=(0.44, 0.550), beak=(0.125, 0.165, 0.074), beak_at=0.450, wing=0.56, wing_wide=0.135, wing_out=0.66, dress=dress_melon),
    "bottle": dict(body=(0.365, 0.470, 0.02), full=0.36, head=0.360, head_full=0.40, head_z=1.20, top=1.93, back=TEAL, belly="#9ed5ec", under="#2a9a8c", leg="#2a9a8c", iris="#7a4a35",
                   eye=0.065, eye_at=(0.48, 0.565), beak=(0.112, 0.125, 0.082), beak_at=0.460, wing=0.58, wing_wide=0.135, wing_out=0.95, tail_long=0.05, neck=0.975, dress=dress_bottle),
}
