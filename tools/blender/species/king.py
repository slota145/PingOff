"""The King, the rarest one (docs/references/penguin_king.jpg): a crown, a galaxy on the belly and a royal cape."""
import math

import bpy
import numpy as np

from penguin_base import lay, oval, plain, smooth
from shapes import blob, egg_point, material, painted, rgb, sheet, tube
from species.special import button, one_sided, paint_face, set_uv, turned

NIGHT, CREAM = "#38345a", "#f3e6cd"
GOLD, RED = "#f5b52e", "#c4262e"


# --- painting ---

def star(x, y, x0, y0, size):
    """A star with four thin rays."""
    d = np.sqrt(np.abs(x - x0) / size) + np.sqrt(np.abs(y - y0) / (size * 1.25))
    return np.clip((1.0 - d) * 5, 0, 1)


def galaxy(c, x, y, front):
    """x to the left of the penguin, y up, in units of the radius of the body. Gives the colours and what glows by itself."""
    rng = np.random.default_rng(7)
    x0, y0, lean = 0.0, -0.19, 0.30
    dx, dy = x - x0, y - y0
    e = (dx * math.cos(lean) + dy * math.sin(lean)) / 0.70
    n = (-dx * math.sin(lean) + dy * math.cos(lean)) / 0.53
    r, ang = np.hypot(e, n) + 1e-6, np.arctan2(n, e)
    cloud = np.clip((1.12 - r) / 0.50, 0, 1)
    cloud = cloud * cloud * (3 - 2 * cloud) * front
    sky = plain(np.zeros(x.shape + (3,)), "#8f7fc8")
    sky = lay(sky, "#51489a", np.clip(1.25 - r * 1.15, 0, 1))
    wave = 0.5 + 0.5 * np.sin(5 * e + 3 * np.sin(4 * n)) * np.sin(6 * n + 2 * np.sin(3 * e))
    sky = lay(sky, "#7466c0", wave * 0.35)
    glow = np.zeros(c.shape)

    def arm(turn, color, width, reach, power, wind=2.25):
        off = np.angle(np.exp(1j * (ang - turn - wind * np.log(r / 0.30))))
        across = off * r / math.hypot(1, wind)  # the real distance from the middle of the arm
        fade = np.clip((reach - r) / 0.35, 0, 1) * np.clip((r - 0.08) / 0.15, 0, 1)
        return np.exp(-(across / (width * (0.5 + r))) ** 2) * fade * power, color
    arms = []
    for half in (0, math.pi):
        arms += [arm(half + 0.35, "#4f9fcb", 0.085, 1.08, 0.80), arm(half + 0.35, "#86d3dc", 0.032, 1.02, 0.60),
                 arm(half + 1.75, "#a277cf", 0.085, 0.98, 0.85), arm(half + 1.75, "#e0abdf", 0.034, 0.92, 0.70)]
    for mask, color in arms:
        sky = lay(sky, color, mask)
        glow = lay(glow, color, mask * 0.8)
    for half in (0, math.pi):  # golden dust near the middle
        mask, color = arm(half + 1.75, "#ffe2b0", 0.045, 0.62, 0.9)
        sky = lay(sky, color, mask)
        mask, color = arm(half + 0.35, "#ffe9c0", 0.030, 0.50, 0.8)
        sky = lay(sky, color, mask)
    for size, power, color in ((0.36, 0.60, "#f7cfa6"), (0.20, 0.95, "#ffeec4"), (0.10, 1.0, "#fffbea")):
        mask = np.exp(-(r / size) ** 2) * power
        sky, glow = lay(sky, color, mask), lay(glow, color, mask)
    c = lay(c, sky, cloud)
    glow = glow * cloud[..., None]

    def shine(mask, color):
        nonlocal c, glow
        c, glow = lay(c, color, mask * front), lay(glow, color, mask * front)
    for i in range(260):  # dust along the arms and small stars
        rr = rng.uniform(0.16, 1.08) if i < 170 else rng.uniform(0.2, 1.2)
        way = rng.choice((0.35, 1.75)) + rng.choice((0, math.pi)) + 2.25 * math.log(rr / 0.30) + rng.normal(0, 0.13) if i < 170 else rng.uniform(0, 2 * math.pi)
        qe, qn = rr * math.cos(way) * 0.70, rr * math.sin(way) * 0.53
        sx, sy = x0 + qe * math.cos(lean) - qn * math.sin(lean), y0 + qe * math.sin(lean) + qn * math.cos(lean)
        size = rng.uniform(0.0045, 0.0075) if i < 170 else rng.uniform(0.006, 0.013)
        shine(np.clip(1.5 - np.hypot(x - sx, y - sy) / size, 0, 1), "#fff6e0" if i % 3 else "#d8fbff")
    for sx, sy, size, color in ((-0.44, 0.15, 0.115, "#ffe3a0"), (0.17, 0.27, 0.085, "#8ff0f4"), (0.53, 0.10, 0.110, "#8ff0f4"), (0.45, -0.42, 0.120, "#ffe3a0"),
                                (-0.36, -0.55, 0.085, "#8ff0f4"), (0.20, -0.50, 0.075, "#8ff0f4"), (-0.59, -0.27, 0.070, "#ffe3a0"), (0.58, -0.25, 0.050, "#8ff0f4"),
                                (-0.24, 0.12, 0.045, "#ffffff"), (0.02, 0.21, 0.045, "#ffffff"), (0.39, -0.22, 0.045, "#ffffff"), (-0.30, -0.06, 0.040, "#ffffff")):
        shine(oval(x, y, sx, sy, size * 0.55, size * 0.60, size) * 0.30, color)
        shine(star(x, y, sx, sy, size), color)
    return c, glow


def paint_body(p, a, v, s, glow=False):
    c = plain(p, NIGHT)
    edge = 1.10 - 0.34 * np.clip((0.24 - v) / 0.24, 0, 1) ** 2 - 0.30 * np.clip((v - 0.60) / 0.40, 0, 1) ** 1.5
    c = lay(c, CREAM, smooth(edge - np.abs(a), 0.022) * smooth(v - 0.045, 0.03))
    c = lay(c, c * np.array((0.84, 0.80, 0.84)), np.clip((-0.45 - p[..., 2]) / 0.6, 0, 1) * 0.8)
    c, light = galaxy(c, p[..., 0], p[..., 2], p[..., 1] < 0)
    return light if glow else c


def paint_head(p, a, v, s):
    return paint_face(p, NIGHT, CREAM, 0.022)


BREAK, SHARE = 7, 0.76  # the columns in front (7 of 20 on each side) get 76 % of the texture


def repaint(p, part, paint, shape, glow=0.0):
    """A sharper picture than the common one: 1024 px, most of them in front."""
    obj = p.parts[part]
    name = part.lower()
    obj.data.materials.clear()
    bpy.data.materials.remove(bpy.data.materials[name])
    bpy.data.images.remove(bpy.data.images[name])
    k = BREAK / 20

    def real(a):
        t = np.abs(a) / math.pi
        return np.sign(a) * math.pi * np.where(t < SHARE, t / SHARE * k, k + (t - SHARE) / (1 - SHARE) * (1 - k))

    def picture(shining):
        return lambda a, v: paint(egg_point(real(a), v, *shape) / shape[0], real(a), v, p.s, *((True,) if shining else ()))
    mat = painted(name, picture(False), 1024)
    if glow:
        tree = mat.node_tree
        painted("glow", picture(True), 1024)
        node = tree.nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images["glow"]
        skin = tree.nodes["Principled BSDF"]
        tree.links.new(node.outputs["Color"], skin.inputs["Emission Color"])
        skin.inputs["Emission Strength"].default_value = glow
    obj.data.materials.append(mat)
    for loop in obj.data.uv_layers[0].data:
        t = abs(loop.uv[0] * 2 - 1)
        t = t / k * SHARE if t < k + 1e-6 else SHARE + (t - k) / (1 - k) * (1 - SHARE)
        loop.uv[0] = 0.5 + math.copysign(t, loop.uv[0] - 0.5) / 2


# --- fur, crown, cape ---

def ermine():
    """White fur with dark spots; the picture repeats in both directions."""
    if "ermine" in bpy.data.materials:
        return bpy.data.materials["ermine"]
    rng = np.random.default_rng(3)

    def paint(a, v):
        u = a / (2 * math.pi) + 0.5
        c = plain(np.zeros(u.shape + (3,)), "#f4ead8")
        hair = sum(np.sin(2 * math.pi * (i * u + j * v) + o) for i, j, o in ((9, 4, 0), (-7, 9, 1), (13, -6, 2), (5, 14, 4))) / 4
        c = c * (1 - 0.05 * np.clip(hair, 0, 1))[..., None]
        for i in range(3):
            for j in range(3):
                x0, y0 = (i + j / 3 + rng.uniform(0.1, 0.3)) / 3, (j + rng.uniform(0.35, 0.65)) / 3
                dx, dy = (u - x0 + 0.5) % 1 - 0.5, (v - y0 + 0.5) % 1 - 0.5
                q, w = dx * 1.0 + dy * 0.35, dy - dx * 0.35
                ragged = 1 + 0.22 * np.sin(q * 160 + 2 * np.sin(w * 90))
                c = lay(c, "#5d5156", smooth(1 - np.hypot(q / 0.045, w / 0.060) * ragged, 0.35))
        return c
    mat = painted("ermine", paint, 256)
    mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.95
    return mat


def fur(points, radius, wide=1.0, up=(0, 0, 1), steps=3, around=12, lumps=0.09, repeat=0.42):
    """A fluffy rope with spots; one picture is `repeat` metres long."""
    o = tube("fur", points, radius, ermine(), around, steps, wide, up=up)
    xyz = np.array([v.co for v in o.data.vertices]).reshape(-1, around, 3)
    middle = xyz.mean(axis=1, keepdims=True)
    along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(middle[:, 0], axis=0), axis=1))])
    j = np.arange(around)[None]
    bump = 1 + lumps * (np.abs(np.sin(along[:, None] * 34 + np.sin(j * 2 * math.pi / around) * 1.6)) * 1.6 - 0.8)
    xyz = middle + (xyz - middle) * bump[..., None]
    o.data.vertices.foreach_set("co", xyz.ravel())
    uv = o.data.uv_layers[0].data
    for f in o.data.polygons:
        ring = [i % around for i in f.vertices]
        seam = len(ring) == 4 and max(ring) - min(ring) > 1
        for loop, i, k in zip(f.loop_indices, f.vertices, ring):
            uv[loop].uv = (along[i // around] / repeat, (around if seam and k == 0 else k) / around)
    o.data.update()
    return o


def crown(p):
    points, around, few = 8, 64, 4
    base, tilt = 0.268, -0.10
    middle = np.array((0, 0.012, p.hr * 0.95 * 0.665))

    def place(a, z, r):
        q = np.array((r * math.sin(a), -r * math.cos(a), z))
        y, z = q[1] * math.cos(tilt) - q[2] * math.sin(tilt), q[1] * math.sin(tilt) + q[2] * math.cos(tilt)
        return middle + (q[0], y, z)

    def tip(k):  # the front one is the tallest, then every second one
        return 0.330 if k == 0 else 0.285 if k % 2 == 0 else 0.260

    def edge(a):
        t = (a / (2 * math.pi) * points) % points
        k = round(t)
        return 0.158 + (tip(k % points) - 0.158) * max(0.0, 1 - 2 * abs(t - k)) ** 1.75

    def radius(z):
        return base + 0.022 + 0.24 * z + 0.35 * z * z

    def paint(a, v):  # soft vertical reflections, darker at the bottom
        c = plain(np.zeros(a.shape + (3,)), GOLD)
        u = a / (2 * math.pi) + 0.5
        for at, wide, color, power in ((0.10, 0.07, "#ffd75e", 0.75), (0.36, 0.05, "#ffd458", 0.55), (0.62, 0.08, "#ffda66", 0.8), (0.87, 0.05, "#ffd458", 0.6),
                                       (0.24, 0.05, "#dd8f1c", 0.5), (0.49, 0.05, "#dd8f1c", 0.4), (0.75, 0.05, "#dd8f1c", 0.55), (0.99, 0.05, "#dd8f1c", 0.4)):
            for wrap in (-1, 0, 1):
                c = lay(c, color, np.exp(-((u - at + wrap) / wide) ** 2) * power)
        return lay(c, "#d98a1c", np.clip(0.35 - v, 0, 1) * 1.2)
    shine = painted("crown", paint, 256)
    shine.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.28
    gold, rim = material("gold", GOLD, 0.25), material("rim", "#d8901f", 0.3)
    rows = 7
    uvs = [(i / around, j / rows) for j in range(rows + 1) for i in range(around + 1)]
    p.add("Head", sheet("crown", lambda u, v: place(2 * math.pi * u, v * edge(2 * math.pi * u), radius(v * edge(2 * math.pi * u))), around, rows, shine),
          sheet("inside", lambda u, v: place(2 * math.pi * u, (1 - v) * edge(2 * math.pi * u), radius((1 - v) * edge(2 * math.pi * u)) - 0.020), around, 3, material("inside", "#c07a1c", 0.4)))
    set_uv(p.on["Head"][-2], uvs)
    one_sided(shine, material("inside", GOLD))
    ring = np.linspace(0, 2 * math.pi, around, endpoint=False)
    p.add("Head", tube("edge", [place(a, edge(a), radius(edge(a)) - 0.010) for a in ring], 0.0125, gold, 5, 1, closed=True),
          tube("band", [place(a, 0.012, radius(0.0) + 0.004) for a in ring[::few]], 0.025, gold, 8, 3, closed=True),
          tube("band", [place(a, 0.043, radius(0.043) + 0.001) for a in ring[::few]], 0.008, rim, 4, 3, closed=True))
    ruby, blue, green = material("ruby", "#d81e55", 0.12), material("sapphire", "#2f86dc", 0.12), material("emerald", "#23a548", 0.12)
    white = material("sparkle", "#ffffff", 0.2)
    for k in range(points):
        a = 2 * math.pi * k / points
        size = 0.040 if k == 0 else 0.031
        p.add("Head", blob("ball", (size, size, size), place(a, tip(k) + size * 0.75, radius(tip(k)) - 0.008), gold, around=11, rings=7))
        big = k % 2 == 0
        stone = ruby if big else (blue if k in (1, 5) else green) if a > 0 else ruby
        z, w = 0.112 if big else 0.092, (0.046 if k == 0 else 0.038) if big else 0.026
        at, up = place(a, z, radius(z)), place(a, z + 0.01, radius(z + 0.01)) - place(a, z, radius(z))
        out = np.cross(place(a + 0.01, z, radius(z)) - at, up)
        out /= np.linalg.norm(out)
        p.add("Head", turned("setting", at - out * 0.012, out, ((0.012, 0), (0.012, 0.018), (0.004, 0.025)), rim, (w * 0.80, w), up=up, around=14),
              turned("gem", at, out, ((0, 0.008), (-w * 0.12, 0.020), (-w * 0.40, 0.028), (-w * 0.76, 0.032)), stone, (w * 0.80, w), up=up, around=14),
              turned("sparkle", at + out * 0.0265 + up * w * 38 + np.cross(up, out) * w * -26, out, ((0, 0), (-0.002, 0.004)), white, (w * 0.17, w * 0.24), up=up, around=8))


def cape(p):
    down = np.array((0, 0, p.body_z))
    red, dark = material("cape", RED, 0.75), material("cape_inside", "#8d1a28", 0.85)

    def collar(a):  # a = 0 at the clasp, pi at the back
        s = math.sin(a / 2)
        return np.array((0.385 * math.sin(a), -0.405 * math.cos(a) if abs(a) < math.pi / 2 else -0.365 * math.cos(a), 0.905 + 0.115 * math.sin(min(a, math.pi / 2)) ** 0.8 - 0.035 * s ** 8)) - down

    def hem(a):  # the edge of the mantle in front, over the shoulder
        k = min(1.0, a / (math.pi / 2))
        r = 0.425 + 0.085 * math.sin(math.pi / 2 * k)
        return np.array((r * math.sin(a), -r * 0.95 * math.cos(a), 0.880 - 0.050 * math.sin(math.pi * min(1, k * 1.15)) + 0.030 * k)) - down

    last = 1.80
    for side in (-1, 1):
        flip = np.array((side, 1, 1))

        def mantle(u, v, side=side):
            a = 0.10 + (last - 0.10) * (u if side > 0 else 1 - u)
            q = collar(a) * (1 - v) + hem(a) * v
            q[2] += 0.035 * math.sin(math.pi * v) * min(1, a)
            return q * (side, 1, 1)
        o = sheet("mantle", mantle, 14, 4, red, both=True)
        if o.data.polygons[30].normal.z < 0:
            o.data.flip_normals()
        p.add("Body", o)
        turns = np.linspace(0.08, last, 11)
        p.add("Body", fur([hem(a) * flip for a in turns], [0.018] + [0.034] * 2 + [0.038] * 8, up=(0, 0, 1), steps=2, around=9))
    ring = np.concatenate([np.linspace(0.05, math.pi, 13), np.linspace(math.pi, 2 * math.pi - 0.05, 13)[1:]])
    line, size = [], []
    for a in ring:
        b = min(a, 2 * math.pi - a)
        line.append(collar(b) * (1 if a <= math.pi else -1, 1, 1))
        size.append(0.026 + 0.066 * min(1.0, b / 0.9) ** 0.7)
    p.add("Body", fur(line, size, wide=0.72, steps=3, around=12))

    pivot = np.array((0, 0.36, 0.985)) - down

    def cloth(u, v):
        """The back of the cape: u from its right edge (-1) to the left one (+1), v from the neck to the ground."""
        s = max(0.0, (v - 0.14) / 0.86)
        a, b = u * 1.36, u * 1.08
        neck = np.array((0.375 * math.sin(a), 0.360 * math.cos(a), 1.000))
        back = np.array((0.500 * math.sin(a), 0.435 * math.cos(a), 0.905))
        low = np.array((0.655 * math.sin(b), 0.250 + 0.415 * math.cos(b), 0.105 + 0.045 * u * u))
        if v < 0.14:
            q = neck + (back - neck) * math.sin(v / 0.14 * math.pi / 2)
        else:
            q = back + (low - back) * np.array((s ** 0.85, s ** 1.1, s))
        fold = math.cos(u * 13.0) * 0.6 + math.cos(u * 21.0 + 1.0) * 0.3 * s
        q[:2] += np.array((math.sin(b), math.cos(b))) * fold * 0.060 * s ** 0.8
        q[2] += 0.018 * math.cos(u * 13.0) * s * s
        return q

    def paint(a, v):
        u, v = a / math.pi, 1 - v
        c = plain(np.zeros(u.shape + (3,)), RED)
        s = np.clip((v - 0.10) / 0.9, 0, 1)
        fold = np.cos(u * 13.0) * 0.6 + np.cos(u * 21.0 + 1.0) * 0.3 * s
        c = lay(c, "#8f1826", np.clip(-fold, 0, 1) * (0.25 + 0.75 * s))
        c = lay(c, "#dd3d3c", np.clip(fold, 0, 1) ** 2 * 0.6)
        c = lay(c, "#8f1826", np.clip(1 - v / 0.24, 0, 1) * 0.7)  # the shadow of the collar
        return lay(c, "#a81d28", smooth(v - 0.972, 0.01))
    across, along = 38, 12
    cloak = painted("cloak", paint, 512)
    cloak.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.75
    uvs = [(i / across, 1 - j / along) for j in range(along + 1) for i in range(across + 1)]
    o = sheet("cloak", lambda u, v: cloth(1 - 2 * u, v) - down - pivot, across, along, cloak, both=True)
    set_uv(o, uvs * 2)
    one_sided(cloak, dark, red)
    if o.data.polygons[across * 6 + across // 2].normal.y < 0:
        o.data.flip_normals()
    o.data.materials.append(dark)
    for f in o.data.polygons:
        f.material_index = 0 if f.index < across * along else 1
    edges = [fur([cloth(side, v) - down - pivot for v in np.linspace(0.14, 0.995, 12)], [0.036] * 11 + [0.030], wide=1.1, up=(side * 0.5, 1, 0), steps=2, around=9) for side in (-1, 1)]
    p.sway("Cape", "Body", pivot, [o] + edges)

    gold, rim = material("gold", GOLD, 0.25), material("rim", "#d8901f", 0.3)
    at, d = np.array((0, -0.440, 0.905)) - down, np.array((0, -1, 0.12))
    p.add("Body", button("clasp", at, d, 0.080, 0.042, rim, 22), tube("ring", [at + (0.066 * math.cos(t), -0.040 + 0.066 * math.sin(t) * 0.12, 0.066 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 16, endpoint=False)], 0.015, gold, 6, 2, closed=True, up=(0, 1, 0)),
          blob("dome", (0.046, 0.026, 0.046), at + d * 0.040, gold, around=16, rings=8))


def dress(p):
    repaint(p, "Body", paint_body, p.body_shape, 0.12)
    repaint(p, "Head", paint_head, p.head_shape)
    for tag, side in (("L", -1), ("R", 1)):  # the wings start under the cape
        p.parts["Wing" + tag].location = (side * 0.372, 0.0, 0.905)
    crown(p)
    cape(p)


SPECIES = {"king": dict(tail_long=0, body=(0.50, 0.55, 0.20), head=0.45, head_z=1.36, top=2.08, back=NIGHT, belly=CREAM, under="#cfc4c4", eye=0.069, eye_at=(0.49, 0.545),
                        beak=(0.130, 0.175, 0.082), beak_color="#f2952f", foot=1.18, wing=0.62, wing_wide=0.145, wing_out=0.70, tail=0.17,
                        paint_body=paint_body, paint_head=paint_head, dress=dress)}
